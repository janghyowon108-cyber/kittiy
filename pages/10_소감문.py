import streamlit as st
from google import genai

st.set_page_config(
    page_title="소감문 작성",
    page_icon="🎀",
    layout="centered",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* 은은한 블러쉬 핑크 그라데이션 배경 */
    .stApp {
        background: linear-gradient(160deg, #FFF7FA 0%, #FFEBF2 52%, #FFF3F7 100%);
        overflow-x: hidden;
    }

    /* 유리 질감의 메인 카드 */
    .block-container {
        position: relative;
        z-index: 2;
        max-width: 720px;
        background: rgba(255, 255, 255, 0.74);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 166, 196, 0.45);
        border-radius: 28px;
        padding: 2.6rem 2.4rem;
        margin-top: 2.2rem;
        margin-bottom: 2.5rem;
        box-shadow: 0 20px 50px rgba(219, 112, 147, 0.12);
    }

    h1 {
        color: #B8336A !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
        margin-bottom: 0.25rem !important;
    }

    h2, h3 {
        color: #C94A7C !important;
        font-weight: 600 !important;
    }

    /* 입력창 & 셀렉트박스 부드러운 핑크 톤 */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: rgba(255, 255, 255, 0.85) !important;
        border: 1px solid rgba(232, 138, 171, 0.4) !important;
        border-radius: 14px !important;
        color: #3A2630 !important;
    }

    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #E56B9A !important;
        box-shadow: 0 0 0 3px rgba(229, 107, 154, 0.14) !important;
    }

    /* 메인 버튼 */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #F27CA6 0%, #DF5B8C 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 16px !important;
        padding: 0.72rem 1.4rem !important;
        font-weight: 600 !important;
        box-shadow: 0 8px 20px rgba(223, 91, 140, 0.25) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }

    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 12px 24px rgba(223, 91, 140, 0.32) !important;
    }

    /* 배경에서 천천히 둥둥 떠다니는 키티 라인 아트 */
    @keyframes gentleDrift {
        0% {
            transform: translateY(0px) translateX(0px) rotate(-3deg);
        }
        50% {
            transform: translateY(-18px) translateX(10px) rotate(4deg);
        }
        100% {
            transform: translateY(0px) translateX(0px) rotate(-3deg);
        }
    }

    .kitty-float {
        position: fixed;
        pointer-events: none;
        z-index: 1;
        opacity: 0.52;
        animation: gentleDrift ease-in-out infinite;
    }
    </style>

    <!-- 미니멀 키티 SVG (왼쪽 귀 리본 포인트) -->
    <svg style="display:none;" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <g id="mini-kitty-svg">
          <!-- 고양이 얼굴 -->
          <path d="M18 22 C18 14, 24 10, 32 10 C40 10, 46 14, 46 22 C52 24, 55 29, 55 35 C55 44, 45 50, 32 50 C19 50, 9 44, 9 35 C9 29, 12 24, 18 22 Z"
                fill="#FFFFFF" stroke="#E57A9F" stroke-width="2"/>
          <!-- 왼쪽 귀 -->
          <path d="M16 20 L13 9 L24 13" fill="#FFFFFF" stroke="#E57A9F" stroke-width="2" stroke-linejoin="round"/>
          <!-- 오른쪽 귀 -->
          <path d="M48 20 L51 9 L40 13" fill="#FFFFFF" stroke="#E57A9F" stroke-width="2" stroke-linejoin="round"/>
          <!-- 눈 & 코 -->
          <circle cx="24" cy="33" r="2.2" fill="#5A3846"/>
          <circle cx="40" cy="33" r="2.2" fill="#5A3846"/>
          <ellipse cx="32" cy="37" rx="3" ry="2" fill="#F27CA6"/>
          <!-- 수염 -->
          <line x1="12" y1="32" x2="18" y2="33" stroke="#E57A9F" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="12" y1="37" x2="18" y2="37" stroke="#E57A9F" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="46" y1="33" x2="52" y2="32" stroke="#E57A9F" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="46" y1="37" x2="52" y2="37" stroke="#E57A9F" stroke-width="1.5" stroke-linecap="round"/>
          <!-- 왼쪽 귀 리본 -->
          <circle cx="43" cy="15" r="3.2" fill="#FF5C8D"/>
          <ellipse cx="38.5" cy="13.5" rx="3.5" ry="2.2" transform="rotate(-20 38.5 13.5)" fill="#FF7AA2"/>
          <ellipse cx="47.5" cy="16.5" rx="3.5" ry="2.2" transform="rotate(-20 47.5 16.5)" fill="#FF7AA2"/>
        </g>
      </defs>
    </svg>

    <svg class="kitty-float" width="64" height="60" viewBox="0 0 64 60" style="top: 9%; left: 4%; animation-duration: 7.5s; animation-delay: 0s;">
      <use href="#mini-kitty-svg"/>
    </svg>
    <svg class="kitty-float" width="54" height="50" viewBox="0 0 64 60" style="top: 22%; right: 5%; animation-duration: 8.8s; animation-delay: 1.5s;">
      <use href="#mini-kitty-svg"/>
    </svg>
    <svg class="kitty-float" width="58" height="54" viewBox="0 0 64 60" style="top: 49%; left: 3.5%; animation-duration: 9.2s; animation-delay: 2.8s;">
      <use href="#mini-kitty-svg"/>
    </svg>
    <svg class="kitty-float" width="62" height="58" viewBox="0 0 64 60" style="top: 67%; right: 4.5%; animation-duration: 8s; animation-delay: 0.9s;">
      <use href="#mini-kitty-svg"/>
    </svg>
    <svg class="kitty-float" width="52" height="48" viewBox="0 0 64 60" style="top: 86%; left: 7%; animation-duration: 7.8s; animation-delay: 2.1s;">
      <use href="#mini-kitty-svg"/>
    </svg>
    """,
    unsafe_allow_html=True,
)

st.title("소감문 작성")
st.caption("교육 주제, 분량, 단어를 고르면 조건에 맞춰 깔끔하게 작성해줘.")

# Streamlit Secrets에서 gemini_api 키 불러오기
if "gemini_api" not in st.secrets or not str(st.secrets["gemini_api"]).strip():
    st.error("Streamlit Secrets에 `gemini_api`가 설정되어 있지 않아. Secrets 설정을 확인해줘.")
    st.stop()

client = genai.Client(api_key=str(st.secrets["gemini_api"]).strip())

st.markdown("---")

# 1. 교육 주제 및 글자 수 입력
col1, col2 = st.columns([2.2, 1])
with col1:
    edu_subject = st.text_input(
        "어떤 교육의 소감문인지 입력해줘",
        placeholder="예: 응급처치 및 심폐소생술 교육",
    )
with col2:
    target_chars = st.number_input(
        "원하는 글자 수 (공백 포함)",
        min_value=100,
        max_value=3000,
        value=500,
        step=50,
    )

# 말투 선택 (기본값: 단정한 문서형)
writing_style = st.selectbox(
    "소감문 말투 선택",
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
    "희
