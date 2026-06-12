# 책임 메모:
# - 앱 전체에서 공유할 모델, temperature, system_prompt, role_preset 값을 관리합니다.
# - API 키를 입력받지 않습니다.
# - 저장 버튼을 눌렀을 때만 st.session_state.settings를 갱신합니다.

import streamlit as st

MODEL_OPTIONS = ["gpt-5.4-nano", "gpt-4o-mini", "gpt-4o", "gpt-4.1-mini"]

ROLE_PRESETS = {
    "기술 면접": "기술 역량을 중심으로 질문합니다.",
    "인성 면접": "협업과 태도를 중심으로 질문합니다.",
    "임원 면접": "비전과 조직 기여도를 중심으로 질문합니다.",
}

DEFAULT_SETTINGS = {
    "model": "gpt-5.4-nano",
    "temperature": 0.7,
    "system_prompt": "당신은 친절하지만 날카로운 면접 코치입니다. 답변의 좋은 점과 보완점을 함께 짚어줍니다.",
    "role_preset": "기술 면접",
}


def ensure_settings() -> dict:
    """st.session_state.settings가 없으면 기본값으로 초기화하고 반환한다."""
    if "settings" not in st.session_state:
        st.session_state.settings = DEFAULT_SETTINGS.copy()
    return st.session_state.settings


st.title("설정")
st.caption("면접 코치 앱 전체에서 공유할 설정을 관리합니다.")

settings = ensure_settings()

# st.selectbox로 model을 선택
# 위젯은 session_state.settings에 직접 연결하지 않고 지역 변수로만 받는다.
# 저장 버튼을 누르기 전에는 기존 설정이 절대 바뀌지 않게 하기 위해서
selected_model = st.selectbox(
    "모델",
    MODEL_OPTIONS,
    index=MODEL_OPTIONS.index(settings["model"]) if settings["model"] in MODEL_OPTIONS else 0,
)

# st.slider로 temperature를 선택
selected_temperature = st.slider(
    "Temperature", min_value=0.0, max_value=2.0, value=settings["temperature"], step=0.1
)

# st.selectbox로 role_preset을 선택
preset_names = list(ROLE_PRESETS.keys())
selected_role = st.selectbox(
    "역할 프리셋",
    preset_names,
    index=preset_names.index(settings["role_preset"]) if settings["role_preset"] in preset_names else 0,
)
st.caption(f"프리셋 설명: {ROLE_PRESETS[selected_role]}")

# st.text_area로 system_prompt를 편집
selected_prompt = st.text_area(
    "시스템 프롬프트", value=settings["system_prompt"], height=120
)

if st.button("설정 저장"):
    # 버튼을 눌렀을 때만 st.session_state.settings를 갱신
    st.session_state.settings = {
        "model": selected_model,
        "temperature": selected_temperature,
        "role_preset": selected_role,
        "system_prompt": selected_prompt,
    }
    st.success("설정을 저장했습니다.")

with st.expander("현재 저장된 설정 확인"):
    st.json(st.session_state.settings)