import streamlit as st
from google import genai
from google.genai import types

# 페이지 기본 설정
st.set_page_config(
    page_title="키티의 소감문 작성기 🎀",
    page_icon="🎀",
    layout="centered"
)

# 헬로키티 컨셉 CSS (연한 핑크 배경 + 둥둥 떠다니는 키티 애니메이션)
kitty_style = """
<style>
/* 전체 배경 연한 핑크색 */
.stApp {
    background-color: #FFF0F5;
    background-image: radial-gradient(#FFD1DC 1px, transparent 1px);
    background-size: 20px 20px;
}

/* 메인 컨텐츠 카드 디자인 */
.block-container {
    background-color: rgba(255, 255, 255, 0.88);
    border-radius: 25px;
    padding: 2.5rem 2rem;
    box-shadow: 0 8px 24px rgba(255, 105, 180, 0.18);
    border: 2px solid #FFB6C1;
    margin-top: 2rem;
    margin-bottom: 2rem;
}

/* 제목 및 텍스트 포인트 컬러 */
h1, h2, h3 {
    color: #D81B60 !important;
    font-family: 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
}

/* 버튼 스타일링 */
.stButton > button {
    background-color: #FF69B4 !important;
    color: white !important;
    border-radius: 20px !important;
    border: 2px solid #FF1493 !important;
    font-weight: bold !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.3s ease !important;
}
.stButton > button:hover {
    background-color: #FF1493 !important;
    transform: scale(1.03);
}

/* 떠다니는 키티 애니메이션 */
@keyframes floatKitty {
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
        transform: translateY(-15vh) rotate(20deg);
        opacity: 0;
    }
}

.floating-kitty {
    position: fixed;
    bottom: -60px;
    z-index: 9999;
    pointer-events: none;
    animation: floatKitty linear infinite;
    user-select: none;
}

.kitty-badge {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    background: white;
    border: 2px solid #FF69B4;
    border-radius: 50%;
    width: 42px;
    height: 42px;
    justify-content: center;
    box-shadow: 0 3px 8px rgba(255, 105, 180, 0.3);
    font-size: 18px;
    position: relative;
}
.kitty-badge::before {
    content: "🎀";
    position: absolute;
    top: -8px;
    right: -4px;
    font-size: 14px;
}
</style>

<!-- 화면에 작게 떠다니는 키티 요소들 -->
<div class="floating-kitty" style="left: 6%; animation-duration: 13s; animation-delay: 0s;"><div class="kitty-badge">🐱</div></div>
<div class="floating-kitty" style="left: 22%; animation-duration: 16s; animation-delay: 3s;"><div class="kitty-badge">🐱</div></div>
<div class="floating-kitty" style="left: 48%; animation-duration: 14s; animation-delay: 6s;"><div class="kitty-badge">🐱</div></div>
<div class="floating-kitty" style="left: 74%; animation-duration: 17s; animation-delay: 2s;"><div class="kitty-badge">🐱</div></div>
<div class="floating-kitty" style="left: 90%; animation-duration: 15s; animation-delay: 5s;"><div class="kitty-badge">🐱</div></div>
"""
st.markdown(kitty_style, unsafe_allow_html=True)

# 타이틀 영역
st.title("🎀 키티의 AI 소감문 작성기")
st.caption("교육 주제와 원하는 단어를 고르면, 예쁘고 자연스러운 소감문을 만들어줄게!")

# Gemini API 클라이언트 초기화 (Streamlit Secrets 연동)
try:
    api_key = st.secrets["gemini_api"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error("⚠️ Streamlit Secrets에 `gemini_api` 키가 설정되지 않았습니다. Settings -> Secrets에서 확인해주세요.")
    st.stop()

st.divider()

# 1. 교육 주제 및 글자 수 입력
col1, col2 = st.columns([2, 1])
with col1:
    edu_topic = st.text_input(
        "📚 어떤 교육에 대한 소감문인가요?",
        placeholder="예: 심폐소생술 안전 교육, 진로 탐색 특강 등"
    )
with col2:
    char_limit = st.number_input(
        "✍️ 희망 글자 수 (공백 포함)",
        min_value=100,
        max_value=3000,
        value=500,
        step=50
    )

# 어투 선택 (기본값: 1번 문서형)
tone_option = st.selectbox(
    "🗣️ 소감문 말투 선택 (기본: 단정한 문서형)",
    options=[
        "단정한 문서형 (~했다, ~이다 체 / 과제·보고서용)",
        "공손한 발표형 (~했습니다, ~입니다 체 / 일반 소감문용)",
        "부드러운 수필형 (~했다, ~인 것 같다 체 / 감성적인 글)"
    ],
    index=0
)

# 2. 소감문에 들어갈 단어 20개 (중복 제거 및 보완)
word_list = [
    "기쁨", "슬픔", "사랑", "감사", "희망",
    "용기", "행복", "화이팅", "감동", "흥미",
    "흥미로움", "즐거움", "행복함", "안락함", "안전함",
    "안정감", "안도감", "뿌듯함", "설렘", "성취감"
]

selected_words = st.multiselect(
    "🎀 소감문에 꼭 들어갈 단어를 선택하세요 (최소 5개 ~ 최대 20개)",
    options=word_list,
    default=["감사", "감동", "흥미", "즐거움", "뿌듯함"],
    max_selections=20
)

# 현재 선택 개수 안내
word_count = len(selected_words)
if word_count < 5:
    st.warning(f"현재 {word_count}개 선택됨 — 최소 5개 이상 선택해야 소감문을 만들 수 있어요!")
else:
    st.success(f"현재 {word_count}개 선택됨 (작성 가능 🎀)")

# 3. 선택적 한 줄 소감 입력
optional_thought = st.text_area(
    "💭 간단하게 느낀 점이나 꼭 넣고 싶은 내용 (선택 사항)",
    placeholder="예: 실습 시간이 가장 기억에 남았고, 앞으로 배운 내용을 잘 활용하고 싶다.",
    height=90
)

st.write("")

# 4. 소감문 생성 버튼 및 결과 출력
if st.button("🎀 소감문 생성하기", use_container_width=True):
    if not edu_topic.strip():
        st.error("교육 주제를 입력해주세요!")
    elif word_count < 5:
        st.error("단어를 최소 5개 이상 선택해주세요!")
    else:
        with st.spinner("키티가 열심히 소감문을 작성하고 있어요... 🎀"):
            try:
                prompt = f"""
다음 조건에 맞춰 완성도 높은 교육 소감문을 작성해줘.

1. 교육 주제: {edu_topic}
2. 목표 글자 수: 공백 포함 약 {char_limit}자 내외 (너무 짧거나 길지 않게 분량을 꼭 맞춰줘)
3. 작성 말투: {tone_option}
4. 필수 포함 단어 (아래 단어들을 문맥에 맞게 자연스럽게 모두 포함할 것):
   {', '.join(selected_words)}
5. 사용자 추가 메모(선택 입력): {optional_thought if optional_thought.strip() else "없음"}

[작성 규칙]
- 제목이나 불필요한 인사말("네, 작성해드리겠습니다" 등) 없이 바로 소감문 본문만 출력할 것.
- 선택한 단어들이 어색하게 나열되지 않고 글의 흐름 속에 자연스럽게 녹아들도록 작성할 것.
- 문단 나누기를 적절히 활용해 읽기 편하게 구성할 것.
"""
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
