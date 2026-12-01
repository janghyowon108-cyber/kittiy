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
    @import url('[https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap](https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap)');

    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stApp {
        background: linear-gradient(160deg, #FFF7FA 0%, #FFEBF2 52%, #FFF3F7 100%);
        overflow-x: hidden;
    }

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

    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea >
