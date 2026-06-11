# interview_app/frontend/pages/interview.py
import requests
import streamlit as st

from frontend.api_client import stream_interview_agent

settings = st.session_state.get("settings", {})

st.title("면접 연습")
st.caption(f"현재 역할 프리셋: {settings.get('role_preset', '기술 면접')}")

# 이전 대화 기록 표시 (rerun되어도 대화가 유지되도록)
if "interview_messages" not in st.session_state:
    st.session_state.interview_messages = []

for message in st.session_state.interview_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# st.chat_input으로 면접 답변 또는 질문을 입력받기
if prompt := st.chat_input("면접 질문이나 답변을 입력하세요"):
    st.session_state.interview_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # 스트리밍 응답을 한 placeholder에 누적 표시
        placeholder = st.empty()
        accumulated = ""
        try:
            # stream_interview_agent 호출 위치
            for text_delta in stream_interview_agent(prompt):
                accumulated += text_delta
                placeholder.markdown(accumulated + "▌")  # 커서 효과
            placeholder.markdown(accumulated)
        except requests.ConnectionError:
            placeholder.error("백엔드 서버에 연결할 수 없습니다. uvicorn이 실행 중인지 확인하세요.")
        except Exception as error:
            placeholder.error(f"응답 생성 중 오류가 발생했습니다: {error}")
        else:
            st.session_state.interview_messages.append(
                {"role": "assistant", "content": accumulated}
            )