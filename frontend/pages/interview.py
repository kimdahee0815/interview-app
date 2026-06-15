import streamlit as st

from frontend.api_client import render_streaming_answer 

# ── 세션 상태 초기화 ──
if "messages" not in st.session_state:
    st.session_state.messages = []

settings = st.session_state.get("settings", {})

st.title("면접 연습")
st.caption(f"현재 역할 프리셋: {settings.get('role_preset', '기술 면접')}")

# TODO 1: settings에서 model, temperature를 읽어 화면에 표시
with st.expander("현재 설정"):
    st.write("모델:", settings.get("model", "(설정 없음)"))
    st.write("temperature:", settings.get("temperature", "(설정 없음)"))
    
mode = st.radio("응답 모드", options=["single", "multi"], index=0, horizontal=True)

# ── 저장된 대화 출력 ──
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# TODO 2: st.chat_input으로 입력받기
user_input = st.chat_input("면접 답변 또는 질문을 입력해 주세요.")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        status_placeholder = st.sidebar.empty()
        answer = render_streaming_answer(
            placeholder=placeholder, message=user_input, mode=mode, status_placeholder=status_placeholder
        )

    st.session_state.messages.append({"role": "assistant", "content": answer})