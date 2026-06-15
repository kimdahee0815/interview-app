from __future__ import annotations

import json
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


def get_messages() -> list[dict[str, Any]]:
    """세션 상태에서 대화 기록을 꺼낸다."""
    ensure_session_state()
    return st.session_state.messages


def calculate_message_stats(messages: list[dict[str, Any]]) -> dict[str, float | int]:
    """대화 기록에서 대시보드 지표를 계산한다."""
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


def render_final_dashboard(messages: list[dict[str, Any]]) -> None:
    """면접 대화 통계를 대시보드로 표시한다."""
    stats = calculate_message_stats(messages)

    left, middle, right = st.columns(3)
    left.metric("총 메시지", int(stats["total_count"]))
    middle.metric("내 답변 수", int(stats["user_count"]))
    right.metric("평균 코치 피드백 길이", f"{stats['average_response_length']:.0f}자")

    chart_data = pd.DataFrame(
        {"메시지 수": [stats["user_count"], stats["assistant_count"]]},
        index=["내 답변", "AI 코치"],
    )
    st.bar_chart(chart_data)

    st.write("AI 코치 응답 비율")
    st.progress(float(stats["assistant_ratio"]))


def message_to_markdown(message: dict[str, Any]) -> str:
    """대화 메시지 한 건을 마크다운 문단으로 변환한다."""
    role = str(message.get("role", "unknown"))
    content = str(message.get("content", "")).strip()
    return f"### {role}\n\n{content or '(내용 없음)'}"


def build_interview_report(messages: list[dict[str, Any]]) -> str:
    """면접 대화 기록을 마크다운 리포트로 변환한다."""
    exported_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    stats = calculate_message_stats(messages)

    lines = [
        "# 면접 리포트",
        "",
        f"- 생성 시각: {exported_at}",
        f"- 총 메시지 수: {stats['total_count']}",
        f"- 내 답변 수: {stats['user_count']}",
        f"- AI 코치 피드백 수: {stats['assistant_count']}",
        f"- 평균 피드백 길이: {stats['average_response_length']:.0f}자",
        "",
        "## 대화 내용",
        "",
    ]

    if not messages:
        lines.append("아직 저장된 대화가 없습니다.")
        return "\n".join(lines)

    for message in messages:
        lines.append(message_to_markdown(message))
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def export_messages_json(messages: list[dict[str, Any]]) -> str:
    """대화 목록을 JSON 문자열로 변환한다."""
    payload = {
        "exported_at": datetime.now().isoformat(timespec="seconds"),
        "message_count": len(messages),
        "messages": messages,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def render_report_download(session_id: str, messages: list[dict[str, Any]]) -> None:
    """대화 기록을 마크다운/JSON으로 다운로드할 수 있게 한다."""
    st.caption("API 키와 .env 값은 리포트에 포함되지 않습니다.")

    report_md = build_interview_report(messages)
    report_json = export_messages_json(messages)

    st.download_button(
        "마크다운 리포트 다운로드",
        data=report_md,
        file_name=f"interview_{session_id}.md",
        mime="text/markdown",
        disabled=not messages,
    )

    st.download_button(
        "JSON으로 다운로드",
        data=report_json,
        file_name=f"interview_{session_id}.json",
        mime="application/json",
        disabled=not messages,
    )

    if not messages:
        st.info("대화가 쌓이면 다운로드 버튼을 사용할 수 있습니다.")