# 책임 메모:
# - Day 4 self2에서 이력서 업로드와 맞춤 질문 생성을 확장할 자리입니다.
# - 오늘은 입력 영역과 TODO 위치만 표시합니다.
# - 면접 채팅 로직을 이 파일 안에 복사하지 않습니다.

import requests
import streamlit as st

BACKEND_RESUME_URL = "http://localhost:8000/resume/questions"

st.title("이력서 분석")
st.caption("Day 4 self2에서 이력서 업로드와 맞춤 질문 생성을 완성합니다.")

# 설정 페이지를 거치지 않고 진입해도 KeyError가 나지 않도록 기본값을 보장
DEFAULT_SETTINGS = {
    "model": "gpt-4o-mini",
    "temperature": 0.7,
    "system_prompt": "당신은 친절하지만 날카로운 면접 코치입니다. 답변의 좋은 점과 보완점을 함께 짚어줍니다.",
    "role_preset": "기술 면접",
}
settings = st.session_state.setdefault("settings", DEFAULT_SETTINGS.copy())

# st.file_uploader 입력
uploaded_file = st.file_uploader(
    "이력서 파일을 업로드하세요 (txt, md)",
    type=["txt", "md"],
    help="PDF 지원은 백엔드 파싱 구현 후 추가합니다.",
)

resume_text = ""
if uploaded_file is not None:
    resume_text = uploaded_file.read().decode("utf-8", errors="replace")
    with st.expander("업로드한 이력서 미리보기"):
        st.text(resume_text[:2000])

# 이력서 기반 질문 생성 요청 연결
if st.button("맞춤 면접 질문 생성", disabled=not resume_text):
    payload = {
        "resume_text": resume_text,
        "role_preset": settings["role_preset"],
    }
    try:
        with st.spinner("이력서를 분석하고 질문을 생성하는 중..."):
            response = requests.post(BACKEND_RESUME_URL, json=payload, timeout=120)
            response.raise_for_status()
            result = response.json()
    except requests.ConnectionError:
        st.error("백엔드 서버에 연결할 수 없습니다. uvicorn이 실행 중인지 확인하세요.")
    except requests.HTTPError as error:
        st.error(f"질문 생성 요청이 실패했습니다: {error}")
    else:
        st.session_state.resume_result = result

# Function Calling 확인 영역
result = st.session_state.get("resume_result")
if result:
    st.subheader("생성된 면접 질문")
    for index, question in enumerate(result.get("questions", []), start=1):
        st.markdown(f"**Q{index}.** {question}")

    tool_calls = result.get("tool_calls", [])
    with st.expander(f"Function Calling 호출 내역 ({len(tool_calls)}건)"):
        if tool_calls:
            for call in tool_calls:
                st.code(call, language="json")
        else:
            st.info("이번 요청에서는 도구 호출이 없었습니다.")