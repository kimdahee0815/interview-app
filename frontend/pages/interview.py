import uuid

import streamlit as st

from frontend.api_client import render_streaming_answer
from frontend.utils import filter_conversations, render_empty_interview_state, render_feedback_widget, show_api_error

# ── 세션 상태 초기화 ──
if "messages" not in st.session_state:
    st.session_state.messages = []

settings = st.session_state.get("settings", {})

st.title("면접 연습")
st.caption(f"현재 역할 프리셋: {settings.get('role_preset', '기술 면접')}")

with st.expander("현재 설정"):
    st.write("모델:", settings.get("model", "(설정 없음)"))
    st.write("temperature:", settings.get("temperature", "(설정 없음)"))

mode = st.radio("응답 모드", options=["single", "multi"], index=0, horizontal=True)

render_empty_interview_state(len(st.session_state.messages))

with st.expander("🔍 대화 검색"):
    keyword = st.text_input("키워드", placeholder="찾을 내용을 입력하세요")
    selected_roles = st.multiselect("역할 필터", options=["user", "assistant"], default=[])

    if keyword or selected_roles:
        results = filter_conversations(st.session_state.messages, keyword, selected_roles)
        st.caption(f"{len(results)}개 메시지 검색됨")
        for msg in results:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
    else:
        st.caption("키워드 또는 역할을 선택하면 대화를 검색합니다.")

# 저장된 대화 출력
for i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message["role"] == "assistant":
            render_feedback_widget(
                message_id=message.get("message_id", f"msg-{i}"),
                conversation_id=st.session_state.get("session_id", "default"),
                index=i,
            )

user_input = st.chat_input("면접 답변 또는 질문을 입력해 주세요.")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        placeholder.markdown("답변 생성 중...")
        status_placeholder = st.sidebar.empty()
        try:
            answer = render_streaming_answer(
                placeholder=placeholder, message=user_input, mode=mode, status_placeholder=status_placeholder
            )
        except Exception as error:
            placeholder.empty()
            show_api_error(error)
            answer = ""

    if answer:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "message_id": str(uuid.uuid4()),
            }
        )