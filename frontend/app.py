import streamlit as st

from core.roles import ROLES, list_roles

st.set_page_config(
    page_title="AI 면접 코치",
    page_icon="🎤",
)
st.title("🎤 AI 면접 코치")
st.caption("면접 질문에 답변하고 AI 코치에게 피드백을 받아보세요.")


def initialize_messages() -> None:
    """면접 대화 기록이 없으면 초기 안내 메시지를 준비합니다."""
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "안녕하세요! AI 면접 코치입니다. 면접 유형을 선택하고 시작해보세요. 💪"
            }
        ]


initialize_messages()


st.write("면접관 유형 목록:")
st.code(list_roles())

def handle_user_input(user_text: str) -> None:
    """사용자 입력을 받아 메시지 목록에 저장합니다."""
    user_message = {"role": "user", "content": user_text}
    assistant_reply = "면접 답변을 확인했습니다. (임시 응답)"
    assistant_message = {"role": "assistant", "content": assistant_reply}
    
    st.session_state.messages.append(user_message)
    st.session_state.messages.append(assistant_message)

user_input = st.chat_input("면접 답변을 입력해 주세요.")
if user_input:
    handle_user_input(user_input)
    st.rerun()
    
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
            
with st.expander("면접 코치 설정 확인"):
    # 1. 역할 프리셋 키 목록
    st.write("역할 프리셋 목록:", list(ROLES.keys()))

    # 2. 현재 메시지 수
    st.write("현재 메시지 수:", len(st.session_state.messages))

    # 3. 시스템 프롬프트 첫 50자
    from core.roles import DEFAULT_ROLE_KEY
    default_role = ROLES[DEFAULT_ROLE_KEY]
    st.write("기본 역할 시스템 프롬프트 (50자):", default_role.system_prompt[:50])
    

# ============================
# day1-self2 TODO
# ============================
# TODO 1: 면접관 유형 사이드바 위젯 추가 (압박/편안/기술/인성 선택)
# TODO 2: 선택한 면접관 유형을 st.session_state에 저장하기
# TODO 3: st.write_stream 출력 흐름 연결 (임시 generator 사용)
# TODO 4: 면접 기록 (면접관 유형 + 질문 + 답변 + 코치 응답) 구조 설계
# ============================
