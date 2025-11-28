import json
import math
import os
from typing import List, Optional, Tuple

import streamlit as st
import pandas as pd


st.set_page_config(page_title="푸드메이트", page_icon="🍱", layout="wide")


# 데이터 파일 경로
FOODS_FILE = "foods_data.csv"
RESTAURANTS_FILE = "restaurants_data.csv"


def split_keywords(raw_text: str) -> List[str]:
    """Return a list of trimmed keywords split by comma or whitespace."""
    if not raw_text:
        return []

    normalized = raw_text.replace(" ", ",")
    return [token.strip() for token in normalized.split(",") if token.strip()]


# 데이터 로드 함수
def load_foods() -> pd.DataFrame:
    """음식 데이터를 CSV에서 로드하거나 기본 데이터 반환"""
    if os.path.exists(FOODS_FILE):
        try:
            df = pd.read_csv(FOODS_FILE)
            # 리스트 컬럼 복원
            for col in ["mood", "weather", "allergens"]:
                if col in df.columns:
                    df[col] = df[col].apply(lambda x: json.loads(x) if pd.notna(x) and x != "" else [])
            return df
        except Exception as e:
            st.error(f"데이터 로드 오류: {e}")
            return get_default_foods()
    return get_default_foods()


def load_restaurants() -> pd.DataFrame:
    """음식점 데이터를 CSV에서 로드하거나 기본 데이터 반환"""
    if os.path.exists(RESTAURANTS_FILE):
        try:
            return pd.read_csv(RESTAURANTS_FILE)
        except Exception as e:
            st.error(f"데이터 로드 오류: {e}")
            return get_default_restaurants()
    return get_default_restaurants()


def get_default_foods() -> pd.DataFrame:
    """기본 음식 데이터"""
    return pd.DataFrame([
        {"menu": "비빔밥", "mood": ["활기찬", "평범한"], "weather": ["맑음", "흐림"], "cuisine": "한식", "price": 8500, "rating": 4.6, "allergens": ["계란", "고추"]},
        {"menu": "마라탕", "mood": ["매운게 땡기는", "지친"], "weather": ["추움", "흐림"], "cuisine": "중식", "price": 13000, "rating": 4.2, "allergens": ["땅콩", "후추"]},
        {"menu": "포케", "mood": ["건강하게"], "weather": ["맑음", "더움"], "cuisine": "샐러드", "price": 12000, "rating": 4.5, "allergens": ["생선", "견과류"]},
        {"menu": "초밥", "mood": ["특별한", "평범한"], "weather": ["맑음", "비"], "cuisine": "일식", "price": 18000, "rating": 4.8, "allergens": ["생선", "갑각류"]},
        {"menu": "치킨 샐러드", "mood": ["가볍게", "건강하게"], "weather": ["맑음", "더움"], "cuisine": "샐러드", "price": 9500, "rating": 4.3, "allergens": ["계란"]},
        {"menu": "김치찌개", "mood": ["든든하게", "지친"], "weather": ["추움", "비"], "cuisine": "한식", "price": 9000, "rating": 4.4, "allergens": ["돼지고기", "고추"]},
    ])


def get_default_restaurants() -> pd.DataFrame:
    """기본 음식점 데이터"""
    return pd.DataFrame([
        {"menu": "비빔밥", "name": "맛있는 비빔밥집", "lat": 37.5665, "lon": 126.978, "rating": 4.5, "distance_km": 0.6},
        {"menu": "비빔밥", "name": "한식당 비빔", "lat": 37.565, "lon": 126.982, "rating": 4.3, "distance_km": 1.2},
        {"menu": "마라탕", "name": "사천 마라", "lat": 37.564, "lon": 126.976, "rating": 4.1, "distance_km": 0.9},
        {"menu": "포케", "name": "헬시 포케", "lat": 37.567, "lon": 126.974, "rating": 4.6, "distance_km": 0.5},
        {"menu": "초밥", "name": "스시하나", "lat": 37.568, "lon": 126.979, "rating": 4.7, "distance_km": 0.7},
        {"menu": "초밥", "name": "스시마을", "lat": 37.569, "lon": 126.977, "rating": 4.5, "distance_km": 1.1},
        {"menu": "치킨 샐러드", "name": "그린샐러드", "lat": 37.563, "lon": 126.981, "rating": 4.2, "distance_km": 0.8},
        {"menu": "김치찌개", "name": "김치의 정석", "lat": 37.562, "lon": 126.983, "rating": 4.4, "distance_km": 0.4},
    ])


def save_foods(df: pd.DataFrame):
    """음식 데이터를 CSV로 저장"""
    df_save = df.copy()
    # 리스트 컬럼을 JSON 문자열로 변환
    for col in ["mood", "weather", "allergens"]:
        if col in df_save.columns:
            df_save[col] = df_save[col].apply(lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, list) else "[]")
    df_save.to_csv(FOODS_FILE, index=False, encoding="utf-8-sig")


def save_restaurants(df: pd.DataFrame):
    """음식점 데이터를 CSV로 저장"""
    df.to_csv(RESTAURANTS_FILE, index=False, encoding="utf-8-sig")


def filter_foods(foods_df: pd.DataFrame, moods: List[str], weather: str, budget: Tuple[int, int], cuisine: str, allergies: List[str]) -> pd.DataFrame:
    data = foods_df.copy()

    if "cuisine" not in data.columns:
        if "요리" in data.columns:
            data = data.rename(columns={"요리": "cuisine"})
        else:
            data["cuisine"] = "상관없음"

    # 알레르기는 필수 필터링 (안전을 위해)
    if allergies:
        data = data[~data["allergens"].apply(lambda allergen_list: any(a in allergen_list for a in allergies))]

    if data.empty:
        return data
    
    # 모든 조건을 엄격하게 필터링
    
    # 1. 음식 종류 필터링 (엄격하게 - 정확히 일치하는 것만)
    if cuisine and cuisine != "상관없음":
        data = data[data["cuisine"] == cuisine].copy()
        if data.empty:
            return data
    
    # 2. 기분 필터링 (엄격하게 - 선택한 기분이 포함된 것만)
    if moods:
        data = data[data["mood"].apply(lambda mood_options: any(m in mood_options for m in moods))].copy()
        if data.empty:
            return data
    
    # 3. 날씨 필터링 (엄격하게 - 선택한 날씨가 포함된 것만)
    if weather:
        weather_conditions = [w.strip() for w in weather.split(",") if w.strip()]
        if weather_conditions:
            data = data[data["weather"].apply(
                lambda weathers: any(w in weathers for w in weather_conditions)
            )].copy()
            if data.empty:
                return data
    
    # 4. 예산 필터링 (엄격하게 - 예산 범위 내의 것만)
    min_price, max_price = budget
    data = data[(data["price"] >= min_price) & (data["price"] <= max_price)].copy()
    if data.empty:
        return data
    
    # 점수 계산 (정렬용)
    data["score"] = 0
    data["score"] += data["rating"] * 2  # 평점이 높을수록 좋음
    data["score"] += (max_price - data["price"]) / 1000  # 가격이 낮을수록 좋음 (같은 평점일 때)
    
    # 점수 기준으로 정렬 (높은 점수 순)
    data = data.sort_values(by="score", ascending=False)
    
    # 상위 3개만 반환
    return data[["menu", "mood", "weather", "cuisine", "price", "rating", "allergens"]].head(3)


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """하버사인 공식을 사용하여 두 지점 간의 거리를 계산 (km)"""
    R = 6371  # 지구 반지름 (km)
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


def get_restaurants(restaurants_df: pd.DataFrame, menu: str, limit: int = 5) -> pd.DataFrame:
    """메뉴에 해당하는 음식점을 반환하고, 거리 기준으로 정렬"""
    data = restaurants_df[restaurants_df["menu"] == menu].copy()
    
    if data.empty:
        return data
    
    # 거리 기준으로 정렬
    if "distance_km" in data.columns:
        data.sort_values(by="distance_km", inplace=True)
    # 상위 N개만 반환
    data = data.head(limit)
    
    return data


def reset_recommendations():
    st.session_state.pop("recommendations", None)
    st.session_state.pop("selected_menu", None)


# 데이터 로드
FOODS = load_foods()
RESTAURANTS = load_restaurants()

# 세션 상태 초기화
if "foods_data" not in st.session_state:
    st.session_state["foods_data"] = FOODS.copy()
if "restaurants_data" not in st.session_state:
    st.session_state["restaurants_data"] = RESTAURANTS.copy()
else:
    # CSV 파일이 변경되었을 수 있으므로 다시 로드하여 동기화
    if os.path.exists(RESTAURANTS_FILE):
        try:
            csv_data = pd.read_csv(RESTAURANTS_FILE)
            # 세션 상태와 CSV 데이터의 행 수가 다르면 업데이트
            if len(csv_data) != len(st.session_state["restaurants_data"]):
                st.session_state["restaurants_data"] = csv_data.copy()
            # 또는 데이터 내용이 다를 수 있으므로 항상 최신 데이터로 업데이트
            st.session_state["restaurants_data"] = csv_data.copy()
        except Exception:
            # CSV 로드 실패 시 기존 세션 상태 유지
            pass

# 탭 생성
tab1, tab2 = st.tabs(["🍽️ 음식 추천", "⚙️ 데이터 관리"])

with tab1:
    st.markdown("""# **오늘 뭐 먹지** 🍽️
    맞춤형 AI 추천으로 지금 가장 잘 어울리는 음식을 찾아보세요!
    """)

    with st.sidebar:
        st.header("내 상황 입력")
        mood_raw = st.text_input("현재 기분", placeholder="예: 활기찬, 지친, 건강하게")
        
        # 날씨 선택 (2단계: 계절 -> 세부 날씨)
        st.subheader("날씨 선택")
        season = st.selectbox("1. 계절", ["상관없음", "봄", "여름", "가을", "겨울"], key="season_select")
        
        detail_weather_options = [
            "상관없음", "맑음", "흐림", "비", "눈", "바람", "안개", 
            "추움", "더움", "시원함", "따뜻함", "습함", "건조함",
            "장마", "폭염", "한파"
        ]
        detail_weather = st.selectbox("2. 세부 날씨", detail_weather_options, key="detail_weather_select")
        
        # 날씨 조합
        weather_list = []
        if season != "상관없음":
            weather_list.append(season)
        if detail_weather != "상관없음":
            weather_list.append(detail_weather)
        weather = ",".join(weather_list) if weather_list else ""
        
        # 음식 종류 선택지 확장 (기본값 + 데이터에서 동적으로 가져오기)
        default_cuisines = [
            "상관없음", "한식", "중식", "일식", "양식", "이탈리안", "프랑스식", 
            "멕시칸", "태국식", "인도식", "베트남식", "샐러드", "패스트푸드", 
            "치킨", "피자", "햄버거", "떡볶이", "라면", "국수", "면류", 
            "분식", "디저트", "카페", "술집", "고기집", "해산물", "회", 
            "스시", "돈까스", "우동", "라멘", "파스타", "스테이크", "브런치"
        ]
        data_cuisines = sorted(st.session_state["foods_data"]["cuisine"].unique().tolist())
        cuisine_list = default_cuisines + [c for c in data_cuisines if c not in default_cuisines]
        cuisine = st.selectbox("선호 음식 종류", cuisine_list)
        
        budget = st.slider("식사 예산 (원)", min_value=5000, max_value=30000, value=(8000, 15000), step=1000)
        allergies_raw = st.text_input("알레르기 정보", placeholder="쉼표로 구분: 땅콩, 계란")
        allergies = [item.strip() for item in allergies_raw.split(",") if item.strip()]
        moods = split_keywords(mood_raw)

        cols = st.columns(2)
        if cols[0].button("추천 받기", use_container_width=True):
            recs = filter_foods(st.session_state["foods_data"], moods, weather, budget, cuisine, allergies)
            # 조건에 맞지 않아도 무조건 추천 (전체 데이터에서 추천)
            if recs.empty:
                st.info("조건에 정확히 맞는 메뉴가 없어 전체 메뉴 중에서 추천해드립니다!")
                # 알레르기만 제외하고 전체 추천
                all_foods = st.session_state["foods_data"].copy()
                if allergies:
                    all_foods = all_foods[~all_foods["allergens"].apply(
                        lambda allergen_list: any(a in allergen_list for a in allergies)
                    )]
                if all_foods.empty:
                    # 알레르기로 인해 모든 음식이 제외된 경우 알레르기 무시하고 추천
                    all_foods = st.session_state["foods_data"].copy()
                    st.warning("알레르기 정보로 인해 모든 메뉴가 제외되어 알레르기 정보를 무시하고 추천합니다.")
                recs = all_foods.head(3)  # 최대 3개 추천
            
            st.session_state["recommendations"] = recs
            st.session_state["selected_menu"] = recs.iloc[0]["menu"]
            st.success("맞춤 추천 3개를 준비했습니다! 아래에서 확인해보세요.")

        if cols[1].button("다시 시도", use_container_width=True):
            reset_recommendations()
            st.info("입력 값을 조정하고 다시 추천을 받아보세요.")


    recommendations = st.session_state.get("recommendations")
    selected_menu = st.session_state.get("selected_menu")

    if recommendations is not None:
        st.subheader("추천 메뉴")

        display_df = recommendations[["menu", "cuisine", "price", "rating"]]
        st.dataframe(display_df.rename(columns={"menu": "메뉴", "cuisine": "종류", "price": "가격", "rating": "평점"}), use_container_width=True)

        avg_rating = round(display_df["rating"].mean(), 2)
        st.metric(label="추천 메뉴 평균 평점", value=f"{avg_rating} / 5.0")

        menu_list = display_df["menu"].tolist()
        if selected_menu in menu_list:
            default_index = menu_list.index(selected_menu)
        else:
            default_index = 0

        selected_menu = st.selectbox(
            "상세 정보를 보고 싶은 메뉴를 선택하세요",
            menu_list,
            index=default_index,
        )
        st.session_state["selected_menu"] = selected_menu

        st.divider()
        
        # 음식점 가져오기 (여러 개, 최대 5개)
        restaurant_df = get_restaurants(st.session_state["restaurants_data"], selected_menu, limit=5)
    
        if restaurant_df.empty:
            st.warning(f"'{selected_menu}' 메뉴를 제공하는 음식점을 찾을 수 없습니다.")
        else:
            st.success(f"`{selected_menu}` 메뉴를 맛볼 수 있는 근처 음식점 {len(restaurant_df)}곳을 추천합니다!")

            # 거리 정보 포맷팅
            display_restaurants = restaurant_df[["name", "rating", "distance_km"]].copy()
            display_restaurants["거리"] = display_restaurants["distance_km"].apply(lambda x: f"{x:.2f} km")
            display_restaurants = display_restaurants[["name", "rating", "거리"]].rename(
                columns={"name": "음식점", "rating": "평점"}
            )
            
            st.dataframe(display_restaurants, use_container_width=True)

            # 지도 표시
            map_data = restaurant_df[["lat", "lon"]].rename(columns={"lat": "latitude", "lon": "longitude"})
            st.map(map_data)
    else:
        st.info("왼쪽 사이드바에서 정보를 입력하고 `추천 받기` 버튼을 눌러주세요.")

with tab2:
    st.markdown("""# **데이터 관리** ⚙️
    음식과 음식점 데이터를 추가, 수정, 삭제할 수 있습니다.
    """)
    
    sub_tab1, sub_tab2 = st.tabs(["🍽️ 음식 관리", "🏪 음식점 관리"])
    
    with sub_tab1:
        st.subheader("음식 데이터 관리")
        
        # 음식 데이터 표시
        st.dataframe(st.session_state["foods_data"], use_container_width=True)
        
        st.divider()
        st.subheader("새 음식 추가")
        
        with st.form("add_food_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_menu = st.text_input("메뉴명 *")
                cuisine_options = [
                    "한식", "중식", "일식", "양식", "이탈리안", "프랑스식", 
                    "멕시칸", "태국식", "인도식", "베트남식", "샐러드", "패스트푸드", 
                    "치킨", "피자", "햄버거", "떡볶이", "라면", "국수", "면류", 
                    "분식", "디저트", "카페", "술집", "고기집", "해산물", "회", 
                    "스시", "돈까스", "우동", "라멘", "파스타", "스테이크", "브런치", "기타"
                ]
                new_cuisine = st.selectbox("음식 종류 *", cuisine_options)
                new_price = st.number_input("가격 (원) *", min_value=0, value=10000)
                new_rating = st.number_input("평점 (1-5) *", min_value=1.0, max_value=5.0, value=4.0, step=0.1)
            with col2:
                new_mood = st.text_input("기분 (쉼표로 구분) *", placeholder="예: 활기찬, 평범한")
                new_weather = st.text_input(
                    "날씨 (쉼표로 구분) *", 
                    placeholder="예: 맑음, 흐림, 비, 눈, 봄, 여름 등",
                    help="맑음, 흐림, 비, 눈, 바람, 안개, 추움, 더움, 시원함, 따뜻함, 습함, 건조함, 봄, 여름, 가을, 겨울, 장마, 폭염, 한파 등"
                )
                new_allergens = st.text_input("알레르기 (쉼표로 구분)", placeholder="예: 계란, 고추")
            
            if st.form_submit_button("음식 추가"):
                if new_menu and new_cuisine and new_price and new_rating and new_mood and new_weather:
                    new_row = pd.DataFrame([{
                        "menu": new_menu,
                        "mood": split_keywords(new_mood),
                        "weather": split_keywords(new_weather),
                        "cuisine": new_cuisine,
                        "price": int(new_price),
                        "rating": float(new_rating),
                        "allergens": split_keywords(new_allergens) if new_allergens else []
                    }])
                    st.session_state["foods_data"] = pd.concat([st.session_state["foods_data"], new_row], ignore_index=True)
                    save_foods(st.session_state["foods_data"])
                    st.success(f"'{new_menu}' 음식이 추가되었습니다!")
                    st.rerun()
                else:
                    st.error("필수 항목을 모두 입력해주세요.")
        
        st.divider()
        st.subheader("음식 삭제")
        menu_to_delete = st.selectbox("삭제할 메뉴 선택", st.session_state["foods_data"]["menu"].tolist())
        if st.button("삭제", type="primary"):
            st.session_state["foods_data"] = st.session_state["foods_data"][st.session_state["foods_data"]["menu"] != menu_to_delete].reset_index(drop=True)
            save_foods(st.session_state["foods_data"])
            st.success(f"'{menu_to_delete}' 음식이 삭제되었습니다!")
            st.rerun()
    
    with sub_tab2:
        st.subheader("음식점 데이터 관리")
        
        # 음식점 데이터 표시
        st.dataframe(st.session_state["restaurants_data"], use_container_width=True)
        
        st.divider()
        st.subheader("새 음식점 추가")
        
        with st.form("add_restaurant_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_restaurant_menu = st.selectbox("메뉴 *", st.session_state["foods_data"]["menu"].tolist())
                new_restaurant_name = st.text_input("음식점명 *")
                new_restaurant_rating = st.number_input("평점 (1-5) *", min_value=1.0, max_value=5.0, value=4.0, step=0.1)
            with col2:
                new_restaurant_lat = st.number_input("위도 *", value=37.5665, format="%.6f")
                new_restaurant_lon = st.number_input("경도 *", value=126.9780, format="%.6f")
                new_restaurant_distance = st.number_input("거리 (km)", min_value=0.0, value=1.0, step=0.1)
            
            if st.form_submit_button("음식점 추가"):
                if new_restaurant_menu and new_restaurant_name and new_restaurant_lat and new_restaurant_lon:
                    new_row = pd.DataFrame([{
                        "menu": new_restaurant_menu,
                        "name": new_restaurant_name,
                        "lat": float(new_restaurant_lat),
                        "lon": float(new_restaurant_lon),
                        "rating": float(new_restaurant_rating),
                        "distance_km": float(new_restaurant_distance)
                    }])
                    st.session_state["restaurants_data"] = pd.concat([st.session_state["restaurants_data"], new_row], ignore_index=True)
                    save_restaurants(st.session_state["restaurants_data"])
                    st.success(f"'{new_restaurant_name}' 음식점이 추가되었습니다!")
                    st.rerun()
                else:
                    st.error("필수 항목을 모두 입력해주세요.")
        
        st.divider()
        st.subheader("음식점 삭제")
        restaurant_to_delete = st.selectbox("삭제할 음식점 선택", st.session_state["restaurants_data"]["name"].tolist(), key="restaurant_delete")
        if st.button("삭제", type="primary", key="delete_restaurant"):
            st.session_state["restaurants_data"] = st.session_state["restaurants_data"][st.session_state["restaurants_data"]["name"] != restaurant_to_delete].reset_index(drop=True)
            save_restaurants(st.session_state["restaurants_data"])
            st.success(f"'{restaurant_to_delete}' 음식점이 삭제되었습니다!")
            st.rerun()


