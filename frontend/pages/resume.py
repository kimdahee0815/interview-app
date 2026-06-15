# 책임 메모:
# - Day 4 self2에서 이력서 업로드와 맞춤 질문 생성을 확장할 자리입니다.
# - 오늘은 입력 영역과 TODO 위치만 표시합니다.
# - 면접 채팅 로직을 이 파일 안에 복사하지 않습니다.

"""
Day 4 self2 책임 메모
---------------------
- 이 파일이 담당하는 것:
    → 이력서 .txt 업로드, 텍스트 읽기, 맞춤 질문 생성 요청 준비,
    Function Calling 확인 데이터 표시, 질문 생성 대시보드.

- 이 파일이 담당하지 않는 것:
    → 면접 채팅 전체 화면 복사, API 키 입력, 8주차 agents 파일 수정.

- Day 5 self1로 넘길 값:
    → resume_file_name, resume_questions, resume_question_count, resume_step4b_done.
"""


import requests
import streamlit as st

BACKEND_RESUME_URL = "http://localhost:8000/resume/questions"
MIN_RESUME_LENGTH = 30   # 이보다 짧으면 질문 생성 요청을 보내지 않음
TARGET_QUESTION_COUNT = 10  # Step 4-B 목표 질문 수 (st.progress 기준)

settings = st.session_state.get("settings", {})

def read_resume_text(uploaded_file) -> str | None:
    """업로드된 이력서 파일에서 면접 질문 생성용 텍스트를 준비합니다."""
    # uploaded_file이 없는 경우를 먼저 처리
    if uploaded_file is None:
        return None

    # 업로드 객체는 곧바로 문자열이 아니므로 bytes를 읽어 decode한다
    try:
        resume_text = uploaded_file.read().decode("utf-8")
    except UnicodeDecodeError:
        st.error("utf-8로 읽을 수 없는 파일입니다. 텍스트 파일 인코딩을 확인하세요.")
        return None

    # 빈 텍스트나 너무 짧은 텍스트 확인
    resume_text = resume_text.strip()
    if not resume_text:
        st.warning("파일이 비어 있습니다. 내용이 있는 이력서를 업로드하세요.")
        return None
    if len(resume_text) < MIN_RESUME_LENGTH:
        st.warning(f"이력서가 너무 짧습니다({len(resume_text)}자). 최소 {MIN_RESUME_LENGTH}자 이상 필요합니다.")
        return None

    return resume_text

def build_resume_question_request(resume_text: str, question_count: int) -> dict:
    """이력서 기반 면접 질문 생성 요청 값을 만듭니다."""
    saved_settings = st.session_state.get("settings", {})
    return {
        "resume_text": resume_text,
        "model": saved_settings.get("model", "gpt-5.4-nano"),
        "system_prompt": saved_settings.get("system_prompt", ""),
        "question_count": question_count,
        "role_preset": saved_settings.get("role_preset", "기술 면접"),
    }
    
def request_resume_questions(request: dict) -> dict:
    """백엔드에 질문 생성을 요청하고, 백엔드가 없으면 임시 결과를 돌려준다."""
    try:
        response = requests.post(BACKEND_RESUME_URL, json=request, timeout=120)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        st.info("백엔드에 연결할 수 없어 임시 결과로 화면 흐름을 확인합니다.")
        return {
            "questions": [
                "프로젝트에서 FastAPI를 사용한 이유를 설명해 주세요.",
                "SSE 응답이 끊겼을 때 어떤 순서로 확인하겠습니까?",
            ],
            "tool_calls": [
                {
                    "name": "extract_resume_keywords",
                    "arguments": {"section": "projects"},
                    "result": {"keywords": ["FastAPI", "SSE", "Streamlit"]},
                }
            ],
        }
    
def render_function_call_result(result: dict) -> None:
    """질문 생성 결과와 도구 호출 확인 데이터를 분리해 표시합니다."""

    questions = result.get("questions", [])
    st.subheader("생성된 면접 질문")
    if questions:
        for index, question in enumerate(questions, start=1):
            st.markdown(f"**Q{index}.** {question}")
    else:
        st.warning("생성된 질문이 없습니다.")

    # 원본 결과 전체를 무조건 펼쳐 보이지 않도록 도구 호출 상세는 expander 안에 st.json으로 접어 둔다
    tool_calls = result.get("tool_calls", [])
    with st.expander(f"Function Calling 확인 데이터 ({len(tool_calls)}건)"):
        if tool_calls:
            st.json(tool_calls)
        else:
            # 도구 호출이 없는 경우도 실패가 아님
            st.caption("이번 요청에서는 도구 호출이 없었습니다. (호출 없음)")

def save_resume_question_state(file_name: str, questions: list[str]) -> None:
    """이력서 기반 질문 생성 결과를 세션 상태에 저장합니다."""
    # 파일명과 질문 목록 저장
    st.session_state.resume_file_name = file_name
    st.session_state.resume_questions = questions
    # 대시보드에서 쓸 질문 개수와 진행 상태
    st.session_state.resume_question_count = len(questions)
    # 질문이 비어 있으면 완료 상태를 True로 두지 않는다
    st.session_state.step4b_done = bool(questions)
    # Day 5 리포트 입력으로 넘길 확인 메모
    st.session_state.resume_question_memo = (
        f"{file_name} 기반으로 질문 {len(questions)}개 생성 "
        f"(모델: {st.session_state.get('settings', {}).get('model', 'gpt-5.4-nano')}, "
        f"프리셋: {st.session_state.get('settings', {}).get('role_preset', '기술 면접')})"
    )

def render_resume_dashboard() -> None:
    """이력서 기반 질문 생성 결과를 대시보드로 표시합니다."""
    questions = st.session_state.get("resume_questions", [])
    question_count = len(questions)

    # st.metric으로 생성 질문 수 표시
    col1, col2 = st.columns(2)
    col1.metric("생성된 질문 수", question_count)
    col2.metric("Step 4-B 완료", "완료" if st.session_state.get("step4b_done") else "미완료")

    # st.bar_chart로 질문 길이 분포 확인 (30자 이하 / 31~60자 / 60자 초과)
    if questions:
        distribution = {"30자 이하": 0, "31~60자": 0, "60자 초과": 0}
        for question in questions:
            length = len(question)
            if length <= 30:
                distribution["30자 이하"] += 1
            elif length <= 60:
                distribution["31~60자"] += 1
            else:
                distribution["60자 초과"] += 1
        st.bar_chart(distribution)
    else:
        st.caption("질문이 생성되면 길이 분포가 여기에 표시됩니다.")

    # st.progress로 목표 10문제 기준 완료 상태 표시
    progress_ratio = min(question_count / TARGET_QUESTION_COUNT, 1.0)
    st.progress(progress_ratio, text=f"목표 {TARGET_QUESTION_COUNT}문제 중 {question_count}개 생성")
    
# ===============================================================
# 화면 배치
# ===============================================================
st.title("이력서 분석")
st.caption(f"현재 질문 역할: {settings.get('role_preset', '기술 면접')}")

uploaded_file = st.file_uploader(
    "이력서 텍스트 파일을 업로드하세요",
    type=["txt"],
)

resume_text = read_resume_text(uploaded_file)

if resume_text:
    st.text_area("이력서 미리보기", value=resume_text[:1000], height=200, disabled=True)
else:
    st.info("utf-8 인코딩의 .txt 이력서 파일을 업로드하면 미리보기가 표시됩니다.")

question_count = st.number_input(
    "생성할 질문 수",
    min_value=3,
    max_value=10,
    value=5,
    step=1,
)

if st.button("이력서 기반 질문 생성"):
    if not resume_text:
        st.error("먼저 이력서 파일을 업로드하세요.")
    else:
        # request dict를 만들고
        request = build_resume_question_request(resume_text, int(question_count))
        # 백엔드 또는 임시 결과를 통해 result dict를 받는다
        result = request_resume_questions(request)
        questions = result.get("questions", [])
        # 결과를 session_state에 저장하고
        save_resume_question_state(uploaded_file.name, questions)
        # 질문 목록과 Function Calling 확인 데이터를 표시
        render_function_call_result(result)

st.divider()
render_resume_dashboard()

sample_result = {
    "questions": [
        "프로젝트에서 FastAPI를 사용한 이유를 설명해 주세요.",
        "SSE 응답이 끊겼을 때 어떤 순서로 확인하겠습니까?",
    ],
    "tool_calls": [
        {
            "name": "extract_resume_keywords",
            "arguments": {"section": "projects"},
            "result": {"keywords": ["FastAPI", "SSE", "Streamlit"]},
        }
    ],
}

render_function_call_result(sample_result)