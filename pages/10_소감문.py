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
    .stApp {
        background: linear-gradient(160deg, #FFF7FA 0%, #FFEBF2 55%, #FFF3F7 100%);
        overflow-x: hidden;
    }

    .block-container {
        position: relative;
        z-index: 2;
        max-width: 720px;
        background: rgba(255, 255, 255, 0.78);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 166, 196, 0.5);
        border-radius: 26px;
        padding: 2.4rem 2.2rem;
        margin-top: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 18px 45px rgba(219, 112, 147, 0.12);
    }

    h1, h2, h3 {
        color: #B8336A !important;
    }

    @keyframes kittyDrift {
        0% {
            transform: translateY(0px) translateX(0px) rotate(-4deg);
        }
        50% {
            transform: translateY(-18px) translateX(8px) rotate(4deg);
        }
        100% {
            transform: translateY(0px) translateX(0px) rotate(-4deg);
        }
    }

    .kitty-bg-item {
        position: fixed;
        pointer-events: none;
        z-index: 1;
        opacity: 0.55;
        animation: kittyDrift ease-in-out infinite;
    }

    .kitty-pill {
        width: 44px;
        height: 44px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.9);
        border: 1.5px solid #F28BB0;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 19px;
        position: relative;
        box-shadow: 0 6px 16px rgba(223, 91, 140, 0.14);
    }

    .kitty-pill::after {
        content: "🎀";
        position: absolute;
        top: -8px;
        right: -5px;
        font-size: 13px;
    }
    </style>

    <div class="kitty-bg-item" style="top: 10%; left: 4%; animation-duration: 7s; animation-delay: 0s;">
        <div class="kitty-pill">🐱</div>
    </div>
    <div class="kitty-bg-item" style="top: 25%; right: 5%; animation-duration: 8.2s; animation-delay: 1.2s;">
        <div class="kitty-pill">🐱</div>
    </div>
    <div class="kitty-bg-item" style="top: 52%; left: 3.5%; animation-duration: 7.6s; animation-delay: 2.1s;">
        <div class="kitty-pill">🐱</div>
    </div>
    <div class="kitty-bg-item" style="top: 72%; right: 4.5%; animation-duration: 8.5s; animation-delay: 0.7s;">
        <div class="kitty-pill">🐱</div>
    </div>
    <div class="kitty-bg-item" style="top: 88%; left: 7%; animation-duration: 7.4s; animation-delay: 1.8s;">
        <div class="kitty-pill">🐱</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.title("소감문 작성")
st.caption("교육 주제, 글자 수, 단어를 고르면 소감문을 만들어줘.")

if "gemini_api" not in st.secrets or not str(st.secrets["gemini_api"]).strip():
    st.error("Streamlit Secrets에 `gemini_api`가 설정되어 있지 않아.")
    st.stop()

client = genai.Client(api_key=str(st.secrets["gemini_api"]).strip())

st.divider()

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

writing_style = st.selectbox(
    "소감문 말투 선택",
    options=[
        "단정한 문서형 (~했다, ~이다 체)",
        "공손한 구어체 (~했습니다, ~입니다 체)",
    ],
    index=0,
)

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
    "소감문에 넣을 단어를 선택해줘 (최소 5개 ~ 최대 20개)",
    options=word_options,
    default=["감사", "흥미", "즐거움", "안정감", "뿌듯함"],
    max_selections=20,
)

st.caption(f"선택한 단어: {len(chosen_words)}개 / 20개 (최소 5개 이상 선택)")

simple_note = st.text_area(
    "간단히 남길 소감 (선택 사항)",
    placeholder="예: 실습이 유익했고 배운 내용을 꼭 기억하고 싶다.",
    height=88,
)

if st.button("소감문 만들기", type="primary", use_container_width=True):
    if not edu_subject.strip():
        st.warning("어떤 교육의 소감문인지 입력해줘.")
    elif len(chosen_words) < 5:
        st.warning("단어를 최소 5개 이상 선택해줘.")
    else:
        note_text = simple_note.strip() if simple_note.strip() else "없음"
        words_text = ", ".join(chosen_words)

        prompt = (
            "너는 교육 소감문을 작성하는 도우미야. 아래 조건을 모두 지켜서 소감문 본문만 작성해줘.\n"
            f"- 교육 내용/주제: {edu_subject.strip()}\n"
            f"- 목표 글자 수: 공백 포함 약 {int(target_chars)}자 내외\n"
            f"- 문체: {writing_style}\n"
            f"- 필수 포함 단어: {words_text} (선택한 단어들을 문맥에 자연스럽게 모두 포함할 것)\n"
            f"- 사용자 간단 메모: {note_text}\n"
            "- 주의사항: 인사말이나 설명 없이 소감문 본문만 출력할 것."
        )

        with st.spinner("소감문을 작성하는 중이야..."):
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )
                generated_text = (response.text or "").strip()

                st.divider()
                st.subheader("완성된 소감문")
                st.text_area(
                    "결과물",
                    value=generated_text,
                    height=280,
                )
                st.caption(f"공백 포함 글자 수: {len(generated_text)}자")
            except Exception as err:
                st.error(f"소감문 생성 중 오류가 발생했어: {err}")
