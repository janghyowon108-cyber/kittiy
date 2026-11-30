

import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="WEATHER UNIVERSE",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded"
)

KST = ZoneInfo("Asia/Seoul")
NOW = datetime.now(KST)

API_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0"
)

try:
    API_KEY = unquote(st.secrets["kma_api"])
except Exception:
    API_KEY = None

# ==========================================
# 2. 화면 디자인
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600;700;800&family=Noto+Sans+KR:wght@300;400;500;700;900&display=swap');

.stApp {
    background:
    radial-gradient(ellipse at 10% 10%, #263d78 0%, transparent 40%),
    radial-gradient(ellipse at 90% 30%, #542b80 0%, transparent 40%),
    linear-gradient(135deg, #080e26, #111b3c 55%, #17112f);
    color: white;
}

html, body, [class*="css"] {
    font-family: 'Noto Sans KR', sans-serif;
}

header {
    background: transparent !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

h1, h2, h3, p, label {
    color: white !important;
}

.hero {
    background: linear-gradient(
        135deg,
        rgba(95, 135, 255, 0.28),
        rgba(175, 90, 255, 0.18),
        rgba(40, 210, 230, 0.12)
    );
    border: 1px solid rgba(255,255,255,0.25);
    border-radius: 30px;
    padding: 35px;
    text-align: center;
    box-shadow: 0 15px 55px rgba(0,0,0,0.25);
    backdrop-filter: blur(20px);
}

.brand {
    font-family: 'Orbitron', sans-serif;
    letter-spacing: 5px;
    font-size: 17px;
    color: #a9c7ff;
    font-weight: 700;
}

.hero-temp {
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(65px, 10vw, 105px);
    font-weight: 800;
    line-height: 1.2;
    margin: 15px 0;
    background: linear-gradient(90deg, #ffffff, #8eeaff, #d8b5ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-weather {
    font-size: 26px;
    font-weight: 700;
}

.hero-date {
    color: #c3d3ff;
    font-size: 15px;
}

.weather-card {
    background: rgba(255,255,255,0.09);
    border: 1px solid rgba(255,255,255,0.17);
    border-radius: 22px;
    padding: 22px 12px;
    text-align: center;
    min-height: 155px;
    backdrop-filter: blur(15px);
    box-shadow: 0 10px 25px rgba(0,0,0,0.15);
}

.card-label {
    color: #b8caff;
    font-size: 14px;
}

.card-number {
    font-family: 'Orbitron', sans-serif;
    font-size: 32px;
    font-weight: 700;
    margin-top: 12px;
    color: white;
}

.section-title {
    font-size: 24px;
    font-weight: 900;
    margin-top: 35px;
    margin-bottom: 18px;
}

.forecast-card {
    background: linear-gradient(
        145deg,
        rgba(100,140,255,0.19),
        rgba(180,100,255,0.13)
    );
    border: 1px solid rgba(255,255,255,0.19);
    border-radius: 20px;
    padding: 19px 10px;
    text-align: center;
    min-height: 190px;
    margin-bottom: 10px;
}

.forecast-time {
    color: #bcd2ff;
    font-size: 14px;
    font-weight: 600;
}

.forecast-icon {
    font-size: 38px;
    margin: 12px 0;
}

.forecast-temp {
    font-family: 'Orbitron', sans-serif;
    font-size: 27px;
    font-weight: 700;
}

.forecast-desc {
    font-size: 13px;
    color: #d5dcff;
    margin-top: 8px;
}

.day-card {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 20px;
    padding: 18px;
    margin-bottom: 12px;
}

.stSelectbox label {
    color: #dce6ff !important;
    font-weight: 700;
}

.stSelectbox div[data-baseweb="select"] > div {
    background: #202b50;
    border: 1px solid #6579bb;
    border-radius: 12px;
    color: white;
}

.stButton button {
    border-radius: 14px;
    border: 1px solid #9e9cff;
    background: linear-gradient(90deg, #5865f2, #a45de7);
    color: white;
    font-weight: 700;
    height: 45px;
}

.stButton button:hover {
    border: 1px solid white;
    color: white;
    background: linear-gradient(90deg, #7388ff, #c16cff);
}

hr {
    border-color: rgba(255,255,255,0.18);
}

.footer {
    text-align: center;
    color: #9daed7;
    font-size: 12px;
    margin-top: 40px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. 지역 정보
# 기상청 격자 좌표 NX, NY
# ==========================================

REGIONS = {
    "서울특별시": {
        "종로구": (60, 127),
        "중구": (60, 127),
        "용산구": (60, 126),
        "성동구": (61, 127),
        "광진구": (62, 126),
        "동대문구": (61, 127),
        "중랑구": (62, 128),
        "성북구": (61, 127),
        "강북구": (61, 128),
        "도봉구": (61, 129),
        "노원구": (61, 129),
        "은평구": (59, 127),
        "서대문구": (59, 127),
        "마포구": (59, 127),
        "양천구": (58, 126),
        "강서구": (58, 126),
        "구로구": (58, 125),
        "금천구": (59, 124),
        "영등포구": (58, 126),
        "동작구": (59, 125),
        "관악구": (59, 125),
        "서초구": (61, 125),
        "강남구": (61, 126),
        "송파구": (62, 126),
        "강동구": (62, 126)
    },

    "인천광역시": {
        "중구": (54, 125),
        "동구": (55, 125),
        "미추홀구": (54, 124),
        "연수구": (55, 123),
        "남동구": (56, 124),
        "부평구": (55, 125),
        "계양구": (56, 126),
        "서구": (54, 126),
        "강화군": (50, 130),
        "옹진군": (53, 124)
    }
}

# ==========================================
# 4. API 요청 함수
# ==========================================

def api_request(endpoint, params):

    if not API_KEY:
        raise ValueError(
            "API 키를 찾을 수 없습니다. "
            "Streamlit Secrets의 kma_api 설정을 확인하세요."
        )

    params["serviceKey"] = API_KEY

    response = requests.get(
        f"{API_URL}/{endpoint}",
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    header = data.get("response", {}).get("header", {})

    if header.get("resultCode") != "00":
        raise ValueError(
            "기상청 API 오류: "
            + str(header.get("resultMsg", "알 수 없는 오류"))
        )

    return (
        data.get("response", {})
        .get("body", {})
        .get("items", {})
        .get("item", [])
    )


# ==========================================
# 5. 최신 단기예보 발표시간 찾기
# ==========================================

def get_base_time():

    now = datetime.now(KST)

    times = [2, 5, 8, 11, 14, 17, 20, 23]

    for hour in reversed(times):

        candidate = now.replace(
            hour=hour,
            minute=0,
            second=0,
            microsecond=0
        )

        if candidate <= now:
            return candidate.strftime("%Y%m%d"), candidate.strftime("%H00")

    yesterday = now - timedelta(days=1)

    return yesterday.strftime("%Y%m%d"), "2300"


# ==========================================
# 6. 현재 기온 가져오기
# ==========================================

@st.cache_data(ttl=600)
def get_current_weather(nx, ny):

    now = datetime.now(KST)

    # 초단기실황은 정시 자료 사용
    # 매시 10분 이후 자료 이용 권장

    obs_time = now.replace(
        minute=0,
        second=0,
        microsecond=0
    )

    if now.minute < 10:
        obs_time -= timedelta(hours=1)

    items = api_request(
        "getUltraSrtNcst",
        {
            "numOfRows": 1000,
            "pageNo": 1,
            "dataType": "JSON",
            "base_date": obs_time.strftime("%Y%m%d"),
            "base_time": obs_time.strftime("%H00"),
            "nx": nx,
            "ny": ny
        }
    )

    result = {}

    for item in items:
        result[item["category"]] = item["obsrValue"]

    return result


# ==========================================
# 7. 3일간 단기예보 가져오기
# ==========================================

@st.cache_data(ttl=600)
def get_forecast(nx, ny):

    base_date, base_time = get_base_time()

    items = api_request(
        "getVilageFcst",
        {
            "numOfRows": 1000,
            "pageNo": 1,
            "dataType": "JSON",
            "base_date": base_date,
            "base_time": base_time,
            "nx": nx,
            "ny": ny
        }
    )

    df = pd.DataFrame(items)

    if df.empty:
        raise ValueError("예보 데이터가 없습니다.")

    df["fcstDate"] = pd.to_datetime(
        df["fcstDate"],
        format="%Y%m%d"
    )

    df["fcstTime"] = df["fcstTime"].astype(str).str.zfill(4)

    df["value"] = pd.to_numeric(
        df["fcstValue"],
        errors="coerce"
    )

    pivot = df.pivot_table(
        index=["fcstDate", "fcstTime"],
        columns="category",
        values="value",
        aggfunc="first"
    ).reset_index()

    return pivot


# ==========================================
# 8. 날씨 아이콘 및 설명
# ==========================================

def weather_info(sky, pty):

    if pty is not None and not pd.isna(pty) and int(pty) > 0:

        pty = int(pty)

        if pty == 1:
            return "🌧️", "비"
        elif pty == 2:
            return "🌨️", "비 또는 눈"
        elif pty == 3:
            return "❄️", "눈"
        elif pty == 4:
            return "🌦️", "소나기"
        elif pty == 5:
            return "🌦️", "빗방울"
        elif pty == 6:
            return "🌨️", "빗방울 또는 눈날림"
        elif pty == 7:
            return "❄️", "눈날림"

    if sky is None or pd.isna(sky):
        return "🌤️", "날씨 정보 없음"

    sky = int(sky)

    if sky == 1:
        return "☀️", "맑음"
    elif sky == 3:
        return "🌤️", "구름 많음"
    elif sky == 4:
        return "☁️", "흐림"

    return "🌤️", "날씨 정보 없음"


# ==========================================
# 9. 예보 시간 자동 선택
# ==========================================

def find_nearest_forecast(df, target_date, target_hour):

    day_df = df[df["fcstDate"] == pd.Timestamp(target_date)]

    if day_df.empty:
        return None

    target_minutes = target_hour * 60

    day_df = day_df.copy()

    day_df["minutes"] = day_df["fcstTime"].apply(
        lambda x: int(x[:2]) * 60 + int(x[2:])
    )

    day_df["difference"] = (
        day_df["minutes"] - target_minutes
    ).abs()

    return day_df.sort_values("difference").iloc[0]


# ==========================================
# 10. 메인 화면
# ==========================================

st.markdown("""
<div style="text-align:center; margin-bottom:25px;">
    <div class="brand">✦ WEATHER UNIVERSE ✦</div>
    <h1 style="font-size:38px; font-weight:900;">
        오늘의 날씨를 탐험하다
    </h1>
    <p style="color:#bacaff;">
        KOREA WEATHER FORECAST · SEOUL & INCHEON
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 11. 지역 선택
# ==========================================

st.markdown(
    '<div class="section-title">📍 나의 날씨 탐험 지역</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    city = st.selectbox(
        "광역 지역",
        list(REGIONS.keys())
    )

with col2:
    district = st.selectbox(
        "상세 지역",
        list(REGIONS[city].keys())
    )

with col3:
    st.markdown("<br>", unsafe_allow_html=True)

    refresh = st.button(
        "🔄 날씨 새로고침",
        use_container_width=True
    )

if refresh:
    get_current_weather.clear()
    get_forecast.clear()

nx, ny = REGIONS[city][district]

st.markdown(
    f"""
    <div style="
        text-align:center;
        color:#c8d7ff;
        margin:12px 0 22px 0;
        font-size:17px;">
        🌌 현재 선택 지역 :
        <b>{city} {district}</b>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 12. 날씨 데이터 불러오기
# ==========================================

try:

    with st.spinner("✨ 기상청에서 날씨 정보를 불러오는 중..."):

        current = get_current_weather(nx, ny)

        forecast = get_forecast(nx, ny)

    today = datetime.now(KST).date()

    # 현재 기온
    current_temp = current.get("T1H")

    # 현재 기온 자료가 없으면 가장 가까운 예보 기온 사용
    if current_temp is None:

        nearest = find_nearest_forecast(
            forecast,
            today,
            NOW.hour
        )

        if nearest is not None and "TMP" in nearest:
            current_temp = nearest["TMP"]

    if current_temp is None or pd.isna(current_temp):
        raise ValueError("현재 기온 정보를 가져오지 못했습니다.")

    current_temp = float(current_temp)

    # 오늘의 최고/최저 기온
    today_df = forecast[
        forecast["fcstDate"] == pd.Timestamp(today)
    ]

    if today_df.empty:
        raise ValueError("오늘의 예보 데이터가 없습니다.")

    temps = today_df["TMP"].dropna()

    if temps.empty:
        raise ValueError("오늘 기온 데이터가 없습니다.")

    today_min = temps.min()
    today_max = temps.max()

    # 현재 날씨 아이콘
    current_sky = current.get("SKY")
    current_pty = current.get("PTY")

    icon, description = weather_info(
        current_sky,
        current_pty
    )

    # ======================================
    # 13. 메인 날씨 화면
    # ======================================

    st.markdown(
        f"""
        <div class="hero">
            <div class="brand">CURRENT WEATHER</div>
            <div class="hero-weather">{icon} {description}</div>
            <div class="hero-temp">{current_temp:.1f}°</div>
            <div class="hero-date">
                {NOW.strftime("%Y년 %m월 %d일 %H:%M")}
                <br>
                {city} {district}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # 최고 / 최저 / 현재
    c1, c2, c3 = st.columns(3)

    cards = [
        (c1, "🌡️ 현재 기온", f"{current_temp:.1f}°"),
        (c2, "🔥 오늘 최고", f"{today_max:.1f}°"),
        (c3, "🧊 오늘 최저", f"{today_min:.1f}°")
    ]

    for col, label, value in cards:

        with col:
            st.markdown(
                f"""
                <div class="weather-card">
                    <div class="card-label">{label}</div>
                    <div class="card-number">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # ======================================
    # 14. 3일간 아침 / 정오 / 저녁 예보
    # ======================================

    st.markdown(
        '<div class="section-title">🌅 앞으로 3일간의 날씨 여행</div>',
        unsafe_allow_html=True
    )

    forecast_times = [
        ("🌅 아침", 8),
        ("☀️ 정오", 12),
        ("🌙 저녁", 18)
    ]

    day_names = ["오늘", "내일", "모레"]

    chart_dates = []
    chart_temps = []

    for day_index in range(3):

        target_date = today + timedelta(days=day_index)

        st.markdown(
            f"""
            <div class="day-card">
                <div style="font-size:20px;font-weight:900;">
                    ✦ {day_names[day_index]}
                </div>
                <div style="color:#b9caff;font-size:13px;">
                    {target_date.strftime("%Y년 %m월 %d일")}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        columns = st.columns(3)

        for i, (time_name, target_hour) in enumerate(forecast_times):

            row = find_nearest_forecast(
                forecast,
                target_date,
                target_hour
            )

            with columns[i]:

                if row is None:

                    st.markdown(
                        """
                        <div class="forecast-card">
                            예보 자료 없음
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    continue

                temp = row.get("TMP")
                sky = row.get("SKY")
                pty = row.get("PTY")
                pop = row.get("POP")

                weather_icon, weather_text = weather_info(
                    sky,
                    pty
                )

                temp_text = (
                    f"{temp:.1f}°C"
                    if pd.notna(temp)
                    else "정보 없음"
                )

                pop_text = (
                    f"{int(pop)}%"
                    if pd.notna(pop)
                    else "-"
                )

                forecast_hour = row["fcstTime"]

                st.markdown(
                    f"""
                    <div class="forecast-card">
                        <div class="forecast-time">
                            {time_name}
                        </div>
                        <div class="forecast-icon">
                            {weather_icon}
                        </div>
                        <div class="forecast-temp">
                            {temp_text}
                        </div>
                        <div class="forecast-desc">
                            {weather_text}
                            <br>
                            강수확률 {pop_text}
                            <br>
                            예보시각 {forecast_hour[:2]}시
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if pd.notna(temp):
                    chart_dates.append(
                        f"{target_date.strftime('%m/%d')} {forecast_hour[:2]}시"
                    )
                    chart_temps.append(float(temp))

    # ======================================
    # 15. 기온 변화 그래프
    # ======================================

    st.markdown(
        '<div class="section-title">📈 3일간의 기온 변화 그래프</div>',
        unsafe_allow_html=True
    )

    if chart_temps:

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=chart_dates,
                y=chart_temps,
                mode="lines+markers",
                name="예상 기온",
                line=dict(
                    color="#79E7FF",
                    width=4,
                    shape="spline"
                ),
                marker=dict(
                    size=11,
                    color="#D4B5FF",
                    line=dict(
                        color="white",
                        width=2
                    )
                ),
                fill="tozeroy",
                fillcolor="rgba(95,150,255,0.12)"
            )
        )

        fig.update_layout(
            height=380,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                color="white",
                family="Noto Sans KR"
            ),
            xaxis=dict(
                title="예보 시간",
                showgrid=False,
                tickangle=-30
            ),
            yaxis=dict(
                title="기온 (℃)",
                gridcolor="rgba(255,255,255,0.12)"
            ),
            hovermode="x unified",
            margin=dict(l=20, r=20, t=25, b=65),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ======================================
    # 16. 안내 문구
    # ======================================

    st.markdown(
        """
        <div class="weather-card">
            <div style="font-size:20px;font-weight:900;">
                🌍 WEATHER INSIGHT
            </div>
            <p style="color:#c8d7ff;">
                기상청 공공데이터를 활용한 날씨 예보입니다.
                <br>
                실제 날씨와 예보는 달라질 수 있습니다.
                <br>
                예보 발표 시각 및 지역에 따라 제공되는 정보가
                달라질 수 있습니다.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="footer">
            WEATHER UNIVERSE ✦
            <br>
            DATA SOURCE : KOREA METEOROLOGICAL ADMINISTRATION
            <br>
            Designed with Streamlit
        </div>
        """,
        unsafe_allow_html=True
    )

except Exception as e:

    st.error("날씨 정보를 불러오지 못했습니다.")

    st.warning(
        "API 키, API 사용 승인 상태, 요청 한도 및 "
        "기상청 응답을 확인해 주세요."
    )

    with st.expander("오류 상세 내용 확인"):
        st.code(str(e))
