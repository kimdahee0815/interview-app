from __future__ import annotations
from typing import Any

import httpx
import streamlit as st
from typing import Literal

def render_waiting_state(message: str) -> None:
    """면접 코치 응답 대기 상태를 화면에 표시한다."""
    with st.spinner(message):
        pass
    
def render_empty_interview_state(message_count: int) -> None:
    """아직 면접이 시작되지 않았을 때 첫 화면 안내를 표시한다."""
    placeholder = st.empty()
    if message_count == 0:
        placeholder.info("면접을 시작하려면 아래 입력창에 첫 답변이나 질문을 입력하세요.")

def render_streaming_answer(tokens) -> str:
    """수신 토큰을 하나의 placeholder에 누적 표시한다."""
    placeholder = st.empty() 
    answer = ""
    for token in tokens:
        answer += token
        placeholder.markdown(answer + "▌")  
    placeholder.markdown(answer)  
    return answer

def format_error_message(error: Exception) -> dict[str, str]:
    """프론트엔드에서 보여 줄 오류 메시지와 표시 수준을 만든다."""
    if isinstance(error, httpx.ConnectError):
        return {
            "level": "error",
            "message": "백엔드에 연결할 수 없습니다. 서버 실행 여부와 포트를 확인하세요."
        }
    if isinstance(error, httpx.ReadTimeout):
        return {
            "level": "warning",
            "message": "응답이 지연되고 있습니다. 잠시 후 다시 시도하세요."
        }
    if isinstance(error, httpx.HTTPStatusError):
        status_code = error.response.status_code
        if status_code == 404:
            return {"level": "error", "message": "요청한 경로를 찾을 수 없습니다. (404) URL을 확인하세요."}
        if status_code >= 500:
            return {"level": "error", "message": f"백엔드 내부 오류가 발생했습니다. ({status_code})"}
        return {"level": "warning", "message": f"요청이 거부되었습니다. ({status_code})"}
    return {"level": "error", "message": "알 수 없는 오류가 발생했습니다."}

def show_api_error(error: Exception) -> None:
    """오류 종류에 맞는 Streamlit 메시지를 표시한다."""
    formatted = format_error_message(error)
    if formatted["level"] == "warning":
        st.warning(formatted["message"])
    else:
        st.error(formatted["message"])

def check_backend_health(backend_url: str = "http://localhost:8000") -> bool:
    """FastAPI /health endpoint를 호출해 백엔드 생존 여부를 확인한다."""
    try:
        with httpx.Client(timeout=3.0) as client:
            response = client.get(f"{backend_url}/health")
            response.raise_for_status()
            return response.json().get("status") == "ok"
    except httpx.HTTPError:
        return False

Rating = Literal["up", "down"]

def ensure_feedback_state() -> None:
    """중복 제출을 막기 위한 feedback 상태 저장소를 준비한다."""
    if "submitted_feedback" not in st.session_state:
        st.session_state.submitted_feedback = set()


def thumb_to_rating(value: int) -> Rating:
    """st.feedback 선택 인덱스를 저장용 rating 문자열로 변환한다."""
    return "up" if value == 1 else "down"


def render_feedback_widget(message_id: str, conversation_id: str, index: int) -> None:
    """AI 응답에 대한 thumbs 피드백 입력 위치를 만든다."""
    ensure_feedback_state()

    widget_key = f"fb_{message_id}_{index}"
    already_submitted = message_id in st.session_state.submitted_feedback

    feedback_value = st.feedback("thumbs", key=widget_key, disabled=already_submitted)

    # 선택 전(None)이면 전송하지 않음 - 0(싫어요)도 유효한 값이므로 is not None으로 검사
    if feedback_value is None:
        return

    if already_submitted:
        st.caption("이미 저장된 피드백입니다.")
        return

    rating = thumb_to_rating(feedback_value)
    payload = {
        "conversation_id": conversation_id,
        "message_id": message_id,
        "rating": rating,
    }

    result = safe_post_feedback(payload)
    if result is not None:
        st.session_state.submitted_feedback.add(message_id)
        st.caption("피드백이 저장되었습니다.")


def safe_post_feedback(payload: dict[str, Any]) -> dict[str, Any] | None:
    """피드백 저장 요청을 보내고 사용자 친화적인 오류 메시지를 표시한다."""
    try:
        response = httpx.post(
            "http://localhost:8000/feedback",
            json=payload,
            timeout=5.0,
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as error:
        show_api_error(error)
        return None
            
def filter_conversations(
    messages: list[dict[str, str]],
    keyword: str,
    roles: list[str],
) -> list[dict[str, str]]:
    """대화 내역에서 조건에 맞는 메시지를 찾는다."""
    normalized_keyword = keyword.strip().lower()

    filtered: list[dict[str, str]] = []
    for message in messages:
        keyword_matches = (
            not normalized_keyword
            or normalized_keyword in message.get("content", "").lower()
        )
        role_matches = not roles or message["role"] in roles

        if keyword_matches and role_matches:
            filtered.append(message)

    return filtered

# TODO: fetch_usage()로 GET http://localhost:8000/usage를 호출하는 함수 위치
# TODO: st.metric으로 요청 수와 총 토큰을 표시하는 사이드바 위치
# TODO: st.bar_chart로 prompt vs completion 토큰 비율을 표시하는 위치
# TODO: st.progress로 일일 한도 소진율을 표시하는 위치
# → 이 네 위치는 day5-self2에서 render_final_dashboard()로 묶어 완성합니다.

# === Day 5 self1 완료 상태 ===
# [ ] render_waiting_state / render_empty_interview_state / render_streaming_answer 골격 작성
# [ ] format_error_message / show_api_error / check_backend_health 골격 작성
# [ ] render_feedback_widget / safe_post_feedback 골격 작성
# [ ] filter_conversations 골격 작성
# [ ] 대시보드 입력 위치 메모 완료

# === Day 5 self2 인계 항목 ===
# - 멀티 세션 관리: st.session_state.conversations + UUID 세션 관리 연결
# - 리포트 내보내기: frontend/report.py + st.download_button 완성
# - README 최종 작성: Q9-1 5개 기준 확인표 포함
# - 대시보드 완성: render_final_dashboard()로 대시보드 표시 묶기
