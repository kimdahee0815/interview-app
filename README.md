# AI 면접 코치 웹앱

## 프로젝트 개요

8주차에 만든 CLI 기반 면접 코치를 Streamlit 프론트엔드 + FastAPI 백엔드 구조의 웹앱으로 전환한 프로젝트입니다. 사용자가 면접 답변을 입력하면 OpenAI Agents SDK 기반 멀티에이전트가 역할별로 질문과 피드백을 생성하고, 응답은 SSE(Server-Sent Events) 스트리밍으로 화면에 실시간 표시됩니다. 피드백 저장, 대화 검색, 대화 내역 내보내기 등 UX 완성 기능을 포함합니다.

## 실행 방법

```bash
# 1. 가상환경 활성화 (Windows)
uv venv
.venv\Scripts\activate

# 2. 의존성 설치
uv pip install -r requirements.txt   # 또는 uv sync (pyproject.toml 사용 시)

# 3. FastAPI 백엔드 실행 (프로젝트 루트에서)
uvicorn backend.main:app --reload --port 8000

# 4. 새 터미널에서 Streamlit 프론트엔드 실행
streamlit run frontend/app.py
```

* 백엔드: http://localhost:8000 (API 문서: http://localhost:8000/docs)
* 백엔드가 꺼져 있을 때:
  사이드바에 "FastAPI 연결 확인 필요"라는 빨간 경고와, "uvicorn 실행 여부와 8000번 포트를 확인하세요."라는 안내 문구가 표시됩니다.
* 프론트엔드: http://localhost:8501
* `.env` 파일에 `OPENAI_API_KEY`와 `BACKEND_URL`을 설정해야 합니다.

## 핵심 기능 5개

1. **SSE 실시간 스트리밍** - FastAPI `StreamingResponse`로 토큰 단위 응답을 전송하고, Streamlit `st.empty()` placeholder에 누적 표시
2. **멀티에이전트 라우팅** - Agents SDK 기반 triage 에이전트가 문의 유형에 따라 담당 에이전트로 핸드오프
3. **피드백 저장** - `st.feedback("thumbs")`로 AI 응답별 👍/👎를 수집해 `/feedback` 엔드포인트에 저장 (중복 제출 방지 포함)
4. **대화 검색** - 키워드(부분 일치) + 역할 필터를 조합한 대화 내역 검색
5. **대화 내보내기 & 대시보드** - 대화 기록을 Markdown으로 다운로드, 메시지 통계(총 건수, 역할별 비율, 평균 응답 길이) 시각화

## 기술 스택

| 구분            | 라이브러리                 | 버전    |
| --------------- | -------------------------- | ------- |
| 프론트엔드      | streamlit                  | 1.58.0  |
| 백엔드          | fastapi                    | 0.136.3 |
| 서버            | uvicorn                    | 0.49.0  |
| HTTP 클라이언트 | httpx                      | 0.28.1  |
| AI              | openai                     | 2.41.0  |
| AI              | agents (OpenAI Agents SDK) | 1.4.0   |
| 데이터 모델     | pydantic                   | 2.13.4  |
| 환경 변수       | python-dotenv              | 1.2.2   |

## Day 1~5 완성 과정

- **Day 1**: CLI 면접 코치를 `st.chat_input`/`st.chat_message` 기반 Streamlit 채팅 화면으로 전환하고 `session_state`로 대화를 유지했다.
- **Day 2**: FastAPI에 `POST /interview/stream` SSE 엔드포인트와 세션 API를 만들고 `[DONE]` 종료 신호까지 구현했다.
- **Day 3**: `api_client.py`로 프론트-백엔드를 연동하고 Agents SDK 기반 `/agents/stream` 멀티에이전트 모드를 추가했다.
- **Day 4**: `st.navigation`으로 면접/이력서/설정 멀티페이지를 구성하고 이력서 업로드 기반 질문 생성을 구현했다.
- **Day 5**: 로딩/에러 처리/피드백/검색 UX 유틸과 면접 리포트 다운로드, 최종 대시보드를 완성했다.

## Q9-1 수료 기준 확인

| 기준                             | 내용                                      | 확인                                                                                                                                                                        |
| -------------------------------- | ----------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ① 동시 실행                     | Streamlit(8501) + FastAPI(8000) 동시 실행 | ✅`streamlit run frontend/app.py` + `uvicorn backend.main:app --reload`                                                                                                 |
| ② SSE 면접 대화                 | SSE 스트리밍 면접 대화 동작               | ✅`/agents/stream` (SSE) → `api_client.render_streaming_answer` → `placeholder.markdown()`                                                                          |
| ③ 멀티에이전트 또는 이력서 질문 | 멀티에이전트 또는 이력서 기반 질문 1개+   | ✅`agents_router`의 triage/analyze/revise/final 핸드오프 + `/resume/questions` Function Calling                                                                         |
| ④ 멀티페이지 앱                 | 면접·이력서·설정 멀티페이지 구조        | ✅`st.navigation`으로 `pages/interview.py`, `pages/resume.py`, `pages/settings.py` 연결                                                                             |
| ⑤ UX 완성                       | 로딩/에러/피드백/검색 중 2개+ 동작        | ✅ 에러 처리(`show_api_error`/`check_backend_health`) + 피드백(`st.feedback("thumbs")` + `/feedback`) + 검색 (`filter_conversations`) + 로딩 (`답변 생성중...`) |
