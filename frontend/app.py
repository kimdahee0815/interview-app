import time
import json
import streamlit as st
from frontend.utils import check_backend_health, format_error_message
from backend.roles import DEFAULT_ROLE_KEY, ROLES, get_role, list_roles
from frontend.pages.report import (
    ensure_session_state,
    get_selected_conversation,
    calculate_message_stats,
    render_final_dashboard,
    render_report_download,
    render_session_switcher,
)

st.set_page_config(
    page_title="AI 면접 코치",
    page_icon="🎤",
    layout="wide"
)
st.title("🎤 AI 면접 코치")
st.caption("면접 질문에 답변하고 AI 코치에게 피드백을 받아보세요.")

# =====================
# 함수 정의
# =====================
def initialize_session() -> None:
    """최초 1회 session_state 초기화"""
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "안녕하세요! AI 면접 코치입니다. 면접 유형을 선택하고 시작해보세요. 💪"
            }
        ]
    # selected_role도 여기서 초기화 - sidebar보다 먼저 실행되어 타이밍 문제 방지
    if "selected_role" not in st.session_state:
        st.session_state.selected_role = DEFAULT_ROLE_KEY


def get_interviewer_options() -> dict[str, str]:
    return {key: role.name for key, role in ROLES.items()}


def get_system_prompt(role_key: str) -> str:
    return get_role(role_key).system_prompt


def generate_coach_reply(user_text: str, role_key: str) -> str:
    role = get_role(role_key)
    return (
        f"[{role.name}] 다음 관점으로 피드백합니다: {role.system_prompt[:30]}...\n"
        f"입력하신 내용 '{user_text[:20]}...' 을 검토했습니다."
    )


def fake_stream_generator(reply_text: str):
    """실제 API 없이 st.write_stream 동작을 확인하는 임시 generator"""
    for word in reply_text.split():
        time.sleep(0.08)
        yield word + " "

def build_pages():
    """면접 코치 앱의 세 페이지를 등록하고 실행합니다."""
    interview_page = st.Page("pages/interview.py", title="면접 연습", icon="🎤", default=True)
    resume_page = st.Page("pages/resume.py", title="이력서 분석", icon="📄")
    settings_page = st.Page("pages/settings.py", title="설정", icon="⚙️")

    pg = st.navigation(
        {
            "면접 코치": [interview_page, resume_page],
            "관리": [settings_page],
        }
    )

    pg.run()



# =====================
# 초기화 — 가장 먼저 실행
# =====================
initialize_session()
ensure_session_state()
build_pages()

# =====================
# 사이드바
# =====================
options = get_interviewer_options()
keys = list(options.keys())

with st.sidebar:
    render_session_switcher()
    st.header("면접관 설정")

    st.selectbox(
        "면접관 유형 선택",
        options=keys,
        format_func=lambda k: options[k],
        key="selected_role",                          
        index=keys.index(st.session_state.selected_role),
    )

    st.caption(f"현재: {options[st.session_state.selected_role]}")

    st.divider()
    st.subheader("Day2 입력 준비 상태")

    messages = st.session_state.get("messages", [])

    st.write("면접관 유형:", st.session_state.selected_role)
    st.write("메시지 수:", len(messages))

    user_msgs = [m for m in messages if m["role"] == "user"]
    if user_msgs:
        st.write("마지막 질문:", user_msgs[-1]["content"][:50])

    assistant_msgs = [m for m in messages if m["role"] == "assistant"]
    if assistant_msgs:
        st.write("마지막 응답:", assistant_msgs[-1]["content"][:50])

    interview_record = {
        "role": st.session_state.selected_role,
        "message_count": len(messages),
        "ready_for_day2": len(messages) >= 2,
    }
    st.json(interview_record)

    st.download_button(
        label="📥 면접 기록 다운로드",
        data=json.dumps(messages, ensure_ascii=False, indent=2),
        file_name="interview_log.json",
        mime="application/json",
    )
    
    if check_backend_health():
        st.success("FastAPI 연결 정상")
    else:
        st.error("FastAPI 연결 확인 필요")
        st.caption("uvicorn 실행 여부와 8000번 포트를 확인하세요.")
        
    conversation = get_selected_conversation()
    session_id = st.session_state.get("session_id", "default")

    messages = st.session_state.get("messages", [])
    usage_summary = calculate_message_stats(messages)

    render_final_dashboard(usage_summary)
    render_report_download(session_id, conversation, usage_summary)


# =====================
# 설정 확인 expander
# =====================
# st.write("면접관 유형 목록:")
# st.code(list_roles())

# with st.expander("면접 코치 설정 확인"):
#     st.write("역할 프리셋 목록:", list(ROLES.keys()))
#     st.write("현재 메시지 수:", len(st.session_state.messages))
#     st.write("선택된 역할:", st.session_state.selected_role)
#     st.write("시스템 프롬프트 (50자):", get_system_prompt(st.session_state.selected_role)[:50])

# =====================
# 채팅 입력 + st.write_stream
# =====================
#user_input = st.chat_input("면접 답변을 입력해 주세요.")

# if user_input:
#     # 1. user 메시지 저장
#     st.session_state.messages.append({"role": "user", "content": user_input})

#     # 2. 선택된 면접관 유형으로 임시 응답 생성
#     reply_text = generate_coach_reply(user_input, st.session_state.selected_role)

#     # 3. 스트리밍 출력 - 반환값을 반드시 변수에 받는다
#     with st.chat_message("assistant"):
#         response_text = st.write_stream(fake_stream_generator(reply_text))

#     # 4. 스트리밍 완료 후 저장
#     st.session_state.messages.append({"role": "assistant", "content": response_text})

#     st.rerun()


