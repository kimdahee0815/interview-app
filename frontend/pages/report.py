from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st


def ensure_session_state() -> None:
    """면접 메시지 목록과 리포트용 세션 ID를 초기화한다."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())[:8]


def get_selected_conversation() -> dict[str, Any] | None:
    """리포트로 내보낼 현재 면접 대화를 반환한다."""
    messages = st.session_state.get("messages", [])

    if not messages:
        return None

    return {"title": "면접 세션", "messages": messages}


def calculate_message_stats(messages: list[dict[str, Any]]) -> dict[str, float | int]:
    """대화 기록에서 대시보드/리포트용 지표를 계산한다."""
    total_count = len(messages)
    user_count = sum(1 for m in messages if m.get("role") == "user")
    assistant_count = sum(1 for m in messages if m.get("role") == "assistant")

    assistant_lengths = [
        len(str(m.get("content", ""))) for m in messages if m.get("role") == "assistant"
    ]
    average_response_length = (
        sum(assistant_lengths) / len(assistant_lengths) if assistant_lengths else 0.0
    )

    assistant_ratio = assistant_count / total_count if total_count else 0.0
    safe_ratio = min(max(assistant_ratio, 0.0), 1.0)

    return {
        "total_count": total_count,
        "user_count": user_count,
        "assistant_count": assistant_count,
        "average_response_length": average_response_length,
        "assistant_ratio": safe_ratio,
    }


def render_final_dashboard(usage_summary: dict[str, Any]) -> None:
    """최종 제출 전 대화 통계를 대시보드로 표시한다."""
    left, middle, right = st.columns(3)
    left.metric("총 메시지", int(usage_summary.get("total_count", 0)))
    middle.metric("내 답변 수", int(usage_summary.get("user_count", 0)))
    right.metric("평균 코치 피드백 길이", f"{usage_summary.get('average_response_length', 0):.0f}자")

    chart_data = pd.DataFrame(
        {"메시지 수": [usage_summary.get("user_count", 0), usage_summary.get("assistant_count", 0)]},
        index=["내 답변", "AI 코치"],
    )
    st.bar_chart(chart_data)

    ratio = min(max(float(usage_summary.get("assistant_ratio", 0.0)), 0.0), 1.0)
    st.write("AI 코치 응답 비율")
    st.progress(ratio)


def build_interview_report(
    conversation: dict[str, Any],
    usage_summary: dict[str, Any],
    feedback_summary: dict[str, int] | None = None,
) -> str:
    """선택된 면접 세션을 마크다운 리포트 문자열로 만든다."""

    lines: list[str] = [f"# 면접 리포트 - {conversation.get('title', '면접 세션')}"]
    lines.append(f"- 생성 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")

    # 대화 내용 표
    lines.append("## 대화 내용")
    lines.append("")
    lines.append("| # | 역할 |       내용       |")
    lines.append("|---|------|------------------|")

    for i, msg in enumerate(conversation.get("messages", []), start=1):
        role = msg.get("role", "")
        content = str(msg.get("content", "")).replace("\n", " ")
        lines.append(f"| {i} | {role} | {content} |")

    lines.append("")

    # 피드백 요약
    if feedback_summary:
        lines.append("## 피드백 요약")
        for label, count in feedback_summary.items():
            lines.append(f"- {label}: {count}건")
        lines.append("")

    # 사용량(대화 통계) 요약
    lines.append("## 대화 통계 요약")
    lines.append(f"- 총 메시지 수: {usage_summary.get('total_count', 0)}")
    lines.append(f"- 내 답변 수: {usage_summary.get('user_count', 0)}")
    lines.append(f"- AI 코치 피드백 수: {usage_summary.get('assistant_count', 0)}")
    lines.append(f"- 평균 피드백 길이: {usage_summary.get('average_response_length', 0):.0f}자")
    lines.append("")

    # 9주차 완성 기능
    lines.append("## 9주차 완성 기능")
    lines.append("- 멀티 에이전트(분석/첨삭/최종본) 핸드오프 라우팅")
    lines.append("- SSE 기반 실시간 스트리밍 응답")
    lines.append("- 대화 통계 대시보드 및 리포트 다운로드")

    return "\n".join(lines)


def render_report_download(
    session_id: str,
    conversation: dict[str, Any] | None,
    usage_summary: dict[str, Any],
) -> None:
    """리포트 생성 조건을 확인하고 다운로드 버튼을 표시한다."""

    if not conversation:
        st.info("리포트를 만들 세션을 먼저 선택하세요.")
        return

    messages = conversation.get("messages", [])
    if not messages:
        st.warning("선택한 세션에 메시지가 없습니다.")
        return

    report_md = build_interview_report(conversation, usage_summary)

    st.download_button(
        "리포트 다운로드",
        data=report_md,
        file_name=f"interview_{session_id}.md",
        mime="text/markdown",
    )