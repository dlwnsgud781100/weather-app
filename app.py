import streamlit as st
import requests
import pandas as pd
import random
from streamlit_js_eval import get_geolocation

# 1. API 키 설정 (보안 규칙 준수)
API_KEY = st.secrets["WEATHER_API_KEY"]

# 페이지 설정
st.set_page_config(page_title="나만의 날씨 비서", page_icon="🌤️", layout="wide")

# CSS 스타일링
st.markdown("""
    <style>
    .main { background-color: #f9f9f9; }
    .stMetric { background-color: #ffffff; padding: 20px; border-radius: 15px; border: 1px solid #ddd; }
    h1 { font-size: 45px !important; color: #1E1E1E; font-weight: bold; }
    .stSelectbox label { font-size: 20px !important; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# --- 대한민국 상세 지역 데이터 ---
region_data = {
    "서울특별시": ["강남구", "강동구", "강북구", "강서구", "관악구", "광진구", "구로구", "금천구", "노원구", "도봉구", "동대문구", "동작구", "마포구", "서대문구", "서초구", "성동구", "성북구", "송파구", "양천구", "영등포구", "용산구", "은평구", "종로구", "중구", "중랑구"],
    "부산광역시": ["강서구", "금정구", "기장군", "남구", "동구", "동래구", "부산진구", "북구", "사상구", "사하구", "서구", "수영구", "연제구", "영도구", "중구", "해운대구"],
    "대구광역시": ["남구", "달서구", "달성군", "동구", "북구", "서구", "수성구", "중구", "군위군"],
    "인천광역시": ["강화군", "계양구", "미추홀구", "남동구", "동구", "부평구", "서구", "연수구", "옹진군", "중구"],
    "광주광역시": ["광산구", "남구", "동구", "북구", "서구"],
    "대전광역시": ["대덕구", "동구", "서구", "유성구", "중구"],
    "울산광역시": ["남구", "동구", "북구", "울주군", "중구"],
    "세종특별자치시": ["세종시"],
    "경기도": ["수원시", "고양시", "용인시", "성남시", "부천시", "화성시", "안산시", "남양주시", "안양시", "평택시", "시흥시", "파주시", "의정부시", "김포시", "광주시", "광명시", "군포시", "하남시", "오산시", "양주시", "이천시", "구리시", "의왕시", "포천시", "양평군", "여주시", "동두천시", "가평군", "과천시", "연천군"],
    "강원특별자치도": ["춘천시", "원주시", "강릉시", "동해시", "태백시", "속초시", "삼척시", "홍천군", "횡성군", "영월군", "평창군", "정선군", "철원군", "화천군", "양구군", "인제군", "고성군", "양양군"],
    "충청북도": ["청주시", "충주시", "제천시", "보은군", "옥천군", "영동군", "증평군", "진천군", "괴산군", "음성군", "단양군"],
    "충청남도": ["천안시", "공주시", "보령시", "아산시", "서산시", "논산시", "계룡시", "당진시", "금산군", "부여군", "서천군", "청양군", "홍성군", "예산군", "태안군"],
    "전라북도": ["전주시", "군산시", "익산시", "정읍시", "남원시", "김제시", "완주군", "진안군", "무주군", "장수군", "임실군", "순창군", "고창군", "부안군"],
    "전라남도": ["목포시", "여수시", "순천시", "나주시", "광양시", "담양군", "곡성군", "구례군", "고흥군", "보성군", "화순군", "장흥군", "강진군", "해남군", "영암군", "무안군", "함평군", "영광군", "장성군", "완도군", "진도군", "신안군"],
    "경상북도": ["포항시", "경주시", "김천시", "안동시", "구미시", "영주시", "영천시", "상주시", "문경시", "경산시", "의성군", "청송군", "영양군", "영덕군", "청도군", "고령군", "성주군", "칠곡군", "예천군", "봉화군", "울진군", "울릉군"],
    "경상남도": ["창원시", "진주시", "통영시", "사천시", "김해시", "밀양시", "거제시", "양산시", "의령군", "함안군", "창녕군", "고성군", "남해군", "하동군", "산청군", "함양군", "거창군", "합천군"],
    "제주특별자치도": ["제주시", "서귀포시"]
}

# --- 사이드바 ---
st.sidebar.title("📍 지역 선택")

# 라디오 버튼을 사용하여 GPS 혹은 지역 선택 중 하나만 활성화되도록 고정
mode = st.sidebar.radio("찾기 방법", ["직접 선택", "내 현재 위치(GPS)"])

if mode == "내 현재 위치(GPS)":
    loc = get_geolocation()
    if loc:
        query = f"{loc['coords']['latitude']},{loc['coords']['longitude']}"
        display_name = "현재 위치"
    else:
        st.sidebar.warning("GPS 수신 중... (브라우저 상단 권한 허용을 확인해 주세요)")
        query = "Seoul"
        display_name = "서울 (GPS 대기 중)"
else:
    region = st.sidebar.selectbox("1. 큰 지역 선택", options=list(region_data.keys()), index=0)
    detail = st.sidebar.selectbox(f"2. {region} 상세 선택", options=region_data[region], index=0)
    # API가 더 잘 이해하도록 '한국' 명칭을 붙여서 쿼리 생성
    query = f"{detail}, {region}, South Korea"
    display_name = f"{region} {detail}"

# --- 메인 화면 ---
st.title(f"🏠 {display_name} 날씨")

# --- 퀴즈 섹션 ---
with st.expander("💡 오늘의 상식 퀴즈 (정답을 쓰면 폭죽이 터져요!)"):
    quizzes = [
        {"q": "사람은 하루에 평균 물을 얼마나 마셔야 할까요? (숫자+L)", "a": "2L"},
        {"q": "대한민국의 국화(나라꽃)는 무엇인가요?", "a": "무궁화"},
        {"q": "북극곰의 피부색은 사실 무슨 색일까요?", "a": "검은색"},
        {"q": "태양계에서 가장 큰 행성은 무엇인가요?", "a": "목성"}
    ]
    if 'quiz_data' not in st.session_state:
        st.session_state.quiz_data = random.choice(quizzes)
    q_item = st.session_state.quiz_data
    u_ans = st.text_input(q_item["q"], key="quiz")
    if u_ans:
        if u_ans.strip().replace(" ", "") == q_item["a"].replace(" ", ""):
            st.balloons()
            st.success("정답입니다! 🥳")
        else:
            st.error("오답입니다. 다시 시도해 보세요! 🤔")

st.divider()

# --- WeatherAPI 호출 (상세 지역 검색 최적화) ---
# API 호출 시 명확한 검색을 위해 query를 전달
url = f"http://api.weatherapi.com/v1/forecast.json?key={API_KEY}&q={query}&days=1&lang=ko"
response = requests.get(url).json()

if "current" in response:
    curr = response["current"]
    astro = response["forecast"]["forecastday"][0]["astro"]
    
    cond_text = curr["condition"]["text"]
    # 날씨 아이콘 가져오기 (API에서 제공하는 이미지)
    icon_url = "https:" + curr["condition"]["icon"]

    col1, col2 = st.columns([1, 1])
    with col1:
        st.image(icon_url, width=100)
        st.write(f"### {cond_text}")
        st.markdown(f"<h1 style='font-size: 110px; margin: 0;'>{curr['temp_c']}°C</h1>", unsafe_allow_html=True)
        
        # 맞춤형 문구
        temp = curr['temp_c']
        if temp >= 30: st.error("🥵 너무 더워요! 시원한 물을 드세요.")
        elif temp <= 5: st.info("🥶 추운 날씨예요! 옷을 따뜻하게 입으세요.")
        else: st.success("😊 기분 좋은 날씨입니다. 행복한 하루 되세요!")

    with col2:
        st.write("### 🌡️ 상세 기상 정보")
        m1, m2 = st.columns(2)
        m1.metric("체감 온도", f"{curr['feelslike_c']}°C")
        m2.metric("습도", f"{curr['humidity']}%")
        m3, m4 = st.columns(2)
        m3.metric("자외선", f"{curr['uv']}")
        m4.metric("바람 세기", f"{curr['wind_kph']}km/h")

    st.divider()
    st.subheader("🌙 해와 달 정보")
    c1, c2, c3 = st.columns(3)
    c1.info(f"오늘 밤 달: {astro['moon_phase']}")
    c2.warning(f"일출 시각: {astro['sunrise']}")
    c3.warning(f"일몰 시각: {astro['sunset']}")
else:
    # 에러 메시지를 더 상세하게 표시
    st.error(f"'{display_name}' 지역의 날씨 정보를 찾을 수 없습니다. (API 메시지: {response.get('error', {}).get('message', '알 수 없는 오류')})")
    st.info("💡 팁: 잠시 기다려 주시거나, 다른 가까운 지역을 선택해 보세요.")