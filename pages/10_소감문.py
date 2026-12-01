import streamlit as st
from google import genai

st.set_page_config(
    page_title="키티 소감문 작성기",
    page_icon="🎀",
    layout="centered",
)

# 헬로키티 컨셉 연한 핑크 배경 및 떠다니는 키티 스타일
st.markdown(
    """
    <style>
    .stApp {
        background-color: #FFF0F5;
    }

    .block-container {
        background-color: rgba(255, 255, 255, 0.9);
        border: 2px solid #FFB6C1;
        border-radius: 24px;
        padding: 2rem;
        margin-top: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 6px 20px rgba(255, 105, 180, 0.15);
    }

    h1, h2, h3 {
        color: #C2185B;
    }

    @keyframes kittyFloatUp {
        0% {
            transform: translateY(105vh) rotate(0deg);
            opacity: 0;
        }
        15% {
            opacity: 0.85;
        }
        85% {
            opacity: 0.85;
        }
        100% {
            transform: translateY(-15vh) rotate(18deg);
            opacity: 0;
        }
    }

    .kitty-floater {
        position: fixed;
        bottom: -50px;
        pointer-events: none;
        z-index: 1;
        animation-name: kittyFloatUp;
        animation-timing-function: linear;
        animation-iteration-count: infinite;
    }

    .kitty-icon-box {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background-color: #FFFFFF;
        border: 2px solid #FF69B4;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        position: relative;
        box-shadow: 0 2px 8px rgba(255, 105, 180, 0.25);
    }

    .kitty-icon-box::after {
        content: "🎀";
        position: absolute;
        top: -8px;
        right: -5px;
        font-size: 13px;
    }
    </style>

    <div class="kitty-floater" style="left: 8%; animation-duration: 13s; animation-delay: 0s;">
        <div class="kitty-icon-box">🐱</div>
    </div>
    <div class="kitty-floater" style="left: 25%; animation-duration: 16s; animation-delay: 3s;">
        <div class="kitty-icon-box">🐱</div>
    </div>
    <div class="kitty-floater" style="left: 50%; animation-duration: 14s; animation-delay: 6s;">
        <div class="kitty-icon-box">🐱</div>
    </div>
    <div class="kitty-floater" style="left: 75%; animation-duration: 17s; animation-delay: 2s;">
        <div class="kitty-icon-box">🐱</div>
    </div>
    <div class="kitty-floater" style="left: 90%; animation-duration: 15s; animation-delay: 5s;">
        <div class="kitty-icon-box">🐱</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.title("🎀 키티 소감문 작성기")
st.write("교육 주제, 글자 수, 단어를 고르면 소감문을 만들어줘.")

# Streamlit Secrets에서 gemini_api 키 불러오기
if "gemini_api" not in st.secrets or not str(st.secrets["gemini_api"]).strip():
    st.error("Streamlit Secrets에 `gemini_api`가 설정되어 있지 않아. Secrets 설정을 확인해줘.")
    st.stop()

client = genai.Client(api_key=str(st.secrets["gemini_api"]).strip())

# 1. 교육 주제 및 글자 수 입력
edu_subject = st.text_input(
    "어떤 교육의 소감문인지 입력해줘",
    placeholder="예: 응급처치 및 심폐소생술 교육",
)

target_chars = st.number_input(
    "원하는 글자 수(공백 포함)를 입력해줘",
    min_value=100,
    max_value=3000,
    value=500,
    step=50,
)

# 말투 선택 (기본값: 단정한 문서형)
writing_style = st.selectbox(
    "소감문 말투를 선택해줘 (기본: 단정한 문서형)",
    options=[
        "단정한 문서형 (~했다, ~이다 체)",
        "공손한 구어체 (~했습니다, ~입니다 체)",
    ],
    index=0,
)

# 2. 단어 20개 (최소 5개 ~ 최대 20개 선택)
word_options = [
    "기쁨",
    "슬픔",
    "사랑",
    "감사",
    "희망",
    "용기",
    "행복",
    "화이팅",
    "감동",
    "흥미",
    "흥미로움",
    "즐거움",
    "행복함",
    "안락함",
    "안전함",
    "안정감",
    "안도감",
    "뿌듯함",
    "설렘",
    "성취감",
]

chosen_words = st.multiselect(
    "소감문에 넣을 단어를 최소 5개에서 최대 20개까지 골라줘",
    options=word_options,
    default=["감사", "흥미", "즐거움", "안정감", "뿌듯함"],
    max_selections=20,
)

st.caption(f"현재 선택한 단어 수: {len(chosen_words)}개 (최소 5개 필요)")

# 3. 선택 사항: 간단한 소감 입력칸
simple_note = st.text_area(
    "간단하게 남길 소감이 있으면 적어줘 (선택 사항)",
    placeholder="예: 실습이 재미있었고 다음에 꼭 다시 해보고 싶다.",
    height=90,
)

# 4. 소감문 생성 버튼
if st.button("소감문 만들기", type="primary", use_container_width=True):
    if not edu_subject.strip():
        st.warning("어떤 교육의 소감문인지 먼저 입력해줘.")
    elif len(chosen_words) < 5:
        st.warning("단어를 최소 5개 이상 선택해줘.")
    else:
        note_text = simple_note.strip() if simple_note.strip() else "없음"
