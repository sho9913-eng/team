import json
import math
import random
import time
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# =====================================================================
# 1. 페이지 설정 및 완전 밝은 라이트 테마(Bright Light Mode) 커스텀 CSS
# =====================================================================
st.set_page_config(
    page_title="효원시 운영 시뮬레이터 | 8대 시스템 자율 성장 도시",
    page_icon="🕰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap');

/* 브라우저/OS 다크모드 설정과 무관하게 전체 배경을 밝은 라이트 톤으로 강제 적용 */
:root {
    color-scheme: light !important;
}

html, body, [class*="css"],
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    font-family: 'Noto Sans KR', sans-serif;
    background-color: #F4F7FB !important;
    color: #0F172A !important;
}

header[data-testid="stHeader"] {
    background-color: rgba(244, 247, 251, 0.92) !important;
}

section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {
    background-color: #FFFFFF !important;
    border-right: 1px solid #DCE3EE !important;
    color: #0F172A !important;
}

/* 사이드바 및 본문 텍스트·위젯 라벨 가독성 보장 */
.stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5,
label, [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] p,
div[role="radiogroup"] label span, div[data-baseweb="tab-list"] button p {
    color: #1E293B !important;
}

/* 일반 버튼(Secondary) 밝은 스타일 & Primary 버튼 강조 */
button[kind="secondary"] {
    background-color: #F8FAFC !important;
    color: #0F172A !important;
    border: 1px solid #CBD5E1 !important;
}
button[kind="secondary"]:hover {
    background-color: #E2E8F0 !important;
    border-color: #94A3B8 !important;
}
button[kind="primary"] p, button[kind="primary"] span {
    color: #FFFFFF !important;
}

/* 셀렉트박스 등 입력창 밝은 배경 고정 */
div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border-color: #CBD5E1 !important;
}

.block-container {
    padding-top: 3.6rem !important;
    padding-bottom: 2rem !important;
    max-width: 100% !important;
}

/* 상단 KPI 카드 */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #DCE3EE;
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
}
.kpi-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
    font-weight: 700;
    color: #475569;
}
.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 24px;
    font-weight: 800;
    margin-top: 4px;
}
.kpi-bar-bg {
    width: 100%;
    height: 6px;
    background: #E2E8F0;
    border-radius: 999px;
    margin-top: 8px;
    overflow: hidden;
}
.kpi-bar-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.4s ease;
}

/* 돌발 이벤트 배너 (밝은 배경용 파스텔 강조) */
.event-banner {
    border-radius: 14px;
    padding: 14px 18px;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    animation: pulseBorder 2s infinite;
}
.event-danger {
    background: linear-gradient(135deg, #FFF1F2, #FFE4E6);
    border: 1.5px solid #F43F5E;
}
.event-good {
    background: linear-gradient(135deg, #ECFDF5, #D1FAE5);
    border: 1.5px solid #10B981;
}
.event-warn {
    background: linear-gradient(135deg, #FFFBEB, #FEF3C7);
    border: 1.5px solid #F59E0B;
}
@keyframes pulseBorder {
    0%, 100% { box-shadow: 0 2px 10px rgba(15, 23, 42, 0.06); }
    50% { box-shadow: 0 4px 18px rgba(245, 158, 11, 0.22); }
}

/* 패널 카드 */
.panel-box {
    background: #FFFFFF;
    border: 1px solid #DCE3EE;
    border-radius: 14px;
    padding: 16px;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
}
.sub-card {
    background: #FFFFFF;
    border: 1px solid #DCE3EE;
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 8px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
}
code {
    background-color: #EEF2FF !important;
    color: #3730A3 !important;
    padding: 1px 5px;
    border-radius: 4px;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# =====================================================================
# 2. 8대 시스템 정의, 상호작용 매트릭스 및 12종 돌발 이벤트 데이터
# =====================================================================
SYSTEM_DEFS = [
    {
        "id": "economy",
        "num": "①",
        "name": "경제 시스템",
        "icon": "🏙️",
        "color": "#9333EA",
        "default_budget": 24,
        "desc": "GDP, 기업, 산업 생산, 고용, 실업률, 임금, 물가, 조세·재정 관리",
    },
    {
        "id": "transport",
        "num": "②",
        "name": "교통 시스템",
        "icon": "🚆",
        "color": "#0284C7",
        "default_budget": 20,
        "desc": "광폭 도로망, 버스, 도시철도 관리; 혼잡도·통근시간·접근성 결정",
    },
    {
        "id": "healthcare",
        "num": "③",
        "name": "의료 시스템",
        "icon": "🏥",
        "color": "#E11D48",
        "default_budget": 18,
        "desc": "종합병원, 응급의료센터, 보건소 운영; 병상 가동률·시민 건강 직결",
    },
    {
        "id": "safety",
        "num": "④",
        "name": "치안 및 안전 시스템",
        "icon": "🛡️",
        "color": "#D97706",
        "default_budget": 18,
        "desc": "경찰서, 소방본부, 재난안전센터 관리; 범죄율·화재피해·출동시간 결정",
    },
    {
        "id": "education",
        "num": "⑤",
        "name": "교육 및 연구 시스템",
        "icon": "🎓",
        "color": "#4F46E5",
        "default_budget": 20,
        "desc": "초중고, 효원대, R&D 연구단지 관리; 장기 총요소생산성(A) 견인",
    },
    {
        "id": "power",
        "num": "⑥",
        "name": "전력 시스템",
        "icon": "⚡",
        "color": "#CA8A04",
        "default_budget": 22,
        "desc": "발전소, 변전소, 스마트그리드 관리; 부족 시 대규모 정전 및 생산 차질",
    },
    {
        "id": "water",
        "num": "⑦",
        "name": "상하수도 시스템",
        "icon": "💧",
        "color": "#0891B2",
        "default_budget": 18,
        "desc": "정수장, 배수망, 하수처리장 운영; 생활·공업용수 공급 및 수질 방어",
    },
    {
        "id": "environment",
        "num": "⑧",
        "name": "환경 및 폐기물 시스템",
        "icon": "♻️",
        "color": "#059669",
        "default_budget": 20,
        "desc": "자원순환, 대기·수질오염 저감, 도시 녹지 및 공원 확충 담당",
    },
]

COUPLING_MATRIX = {
    "economy": [
        ("⑥ 전력 · ⑦ 상하수도", "부하 증가(▲)", "#D97706", "산업·상업 확장 시 전력·용수 소비 급증 → 미투자 시 정전·단수 위험"),
        ("⑧ 환경 및 폐기물", "오염·폐기물(▲)", "#E11D48", "공장 가동 확대가 대기오염과 산업폐기물을 유발(환경 예산으로 상쇄)"),
        ("② 교통 시스템", "통행량 증가(▲)", "#0284C7", "고용·물류 확대로 광폭 간선도로의 출퇴근 통행량 압력 상승"),
        ("④ 치안 및 안전", "불평등·세수 연동", "#7C3AED", "소득세·법인세율에 따른 지니계수 변화가 치안 수요와 세수에 영향"),
    ],
    "transport": [
        ("① 경제 시스템 (알론소 k)", "물류·접근성(▲)", "#059669", "광폭 도로 소통 개선 및 통근 단축으로 도심 입찰지대 및 생산효율 상승"),
        ("⑧ 환경 및 폐기물", "배기가스 감소(▼)", "#059669", "대중교통 분담률 상승 및 정체 완화로 도심 대기오염 저감"),
        ("③ 의료 · ④ 치안", "골든타임 확보", "#0284C7", "도로 혼잡 완화로 구급차·소방차·순찰차 긴급 출동시간 단축"),
        ("⑤ 교육 및 연구", "산학 접근성(▲)", "#4F46E5", "광역 교통망 확충으로 대학·연구단지 우수 인재 유입 촉진"),
    ],
    "healthcare": [
        ("① 경제 · 인구", "노동활력·정주(▲)", "#059669", "안정적 병상 가동과 높은 의료 만족도가 인구 유입을 견인"),
        ("⑦ 상하수도 · ⑧ 환경", "공중보건 연동", "#0891B2", "대기·수질 악화 시 호흡기·수인성 질환 급증으로 병상 포화 유발"),
        ("④ 치안 및 안전", "재난 응급의료", "#D97706", "대형 사고·화재 돌발 이벤트 발생 시 인명 피해를 최소화"),
        ("시민 행복도", "행복도 직결", "#E11D48", "병상 가동률 90% 초과 포화 시 시민 행복도가 급격히 하락"),
    ],
    "safety": [
        ("① 경제 시스템", "투자 신뢰도(▲)", "#059669", "낮은 범죄율과 신속한 방재 체계로 상권·기업 활동 안정성 확보"),
        ("⑧ 환경 및 폐기물", "환경재난 차단(▼)", "#D97706", "공단·소각장 화재 예방으로 유독가스 누출 등 복합 재난 억제"),
        ("② 교통 시스템", "출동시간 연동", "#0284C7", "긴급 출동시간은 안전 예산과 간선도로 혼잡도의 복합 함수로 결정"),
        ("사회 통합 (지니계수)", "갈등 완충(▲)", "#7C3AED", "지니계수 상승 시 발생하는 범죄 압력을 치안 안전망으로 방어"),
    ],
    "education": [
        ("① 경제 (콥-더글라스 A)", "총요소생산성 A(▲)", "#059669", "교육·R&D 투자가 장기 기술혁신(A)과 고부가가치 성장을 견인"),
        ("⑧ 환경 및 폐기물", "그린테크 혁신(▲)", "#0D9488", "친환경 공정·탄소저감 기술 개발로 산업 오염 배출 계수 완화"),
        ("② 교통 · ⑥ 전력", "캠퍼스 인프라 수요", "#4F46E5", "대학·연구소 확장에 따른 통학 교통 및 연구장비 전력 수요 반영"),
        ("지니계수 완화", "계층이동 사다리(▲)", "#0891B2", "공교육 강화와 과밀 학급 해소가 장기 소득 불평등을 완화"),
    ],
    "power": [
        ("① 경제 (GDP 가동률)", "정전 손실 방지", "#059669", "안정적 전력 예비율 확보 시 첨단 산업·상업 지구 100% 정상 가동"),
        ("⑦ 상하수도 시스템", "정수·펌프 동력(▲)", "#0284C7", "정수장과 하수처리장 24시간 가동을 위한 핵심 동력 공급"),
        ("⑧ 환경 및 폐기물", "발전 배출 관리", "#D97706", "전력 과부하 시 비상 발전 가동으로 대기오염이 추가 발생할 수 있음"),
        ("③ 의료 · ④ 치안", "생명안전망 유지", "#E11D48", "응급실·신호등·방재센터 무정전 전력 공급 유지"),
    ],
    "water": [
        ("⑧ 환경 및 폐기물", "수질·생태계 직결", "#0891B2", "하수 처리율 상승이 하천 수질 등급과 도시 쾌적도를 개선"),
        ("① 경제 · 주거지역", "생활·공업용수", "#059669", "인구·공단 확대 시 물 수요 증가 → 단수 시 행복도·생산성 동반 하락"),
        ("③ 의료 시스템", "수인성 질환 예방", "#E11D48", "깨끗한 상수도 보급으로 공중보건 수준 유지 및 의료 부하 경감"),
        ("⑥ 전력 시스템", "송배수 전력 연동", "#D97706", "상하수도 설비 증설 시 전력 소비량이 소폭 동반 증가"),
    ],
    "environment": [
        ("알론소 입찰지대 R(d)", "도시 지가 방어(▲)", "#059669", "대기오염 감소와 녹지 확충이 시계탑 도심 및 주거지 가치를 상승시킴"),
        ("⑦ 상하수도 · ③ 의료", "환경보건 시너지", "#0891B2", "폐기물 적기 처리와 공원 조성으로 수질 개선 및 시민 건강 증진"),
        ("① 경제 시스템", "친환경 정주 매력", "#D97706", "쾌적한 도시 환경이 고급 인재와 친환경 기업 유치를 촉진"),
        ("시민 행복도 & 인구", "정주만족도(▲)", "#16A34A", "녹지 비율과 청정 대기질이 시민 행복도와 인구 순유입에 직접 반영"),
    ],
}

SUDDEN_EVENTS = [
    {
        "id": "heatwave",
        "title": "🔥 기록적 폭염 및 냉방 전력 대란",
        "type": "danger",
        "guard_sys": "power",
        "target_zone": "power_plant",
        "desc": "연일 38도를 웃도는 폭염으로 도심 냉방 전력과 생활용수 수요가 폭증했습니다.",
        "effects": {"power_demand": 135, "water_demand": 70, "happiness": -5, "air_pol": 5},
    },
    {
        "id": "heavy_rain",
        "title": "🌧️ 국지성 집중호우 및 하수 역류",
        "type": "danger",
        "guard_sys": "water",
        "target_zone": "water_plant",
        "desc": "시간당 90mm 폭우로 저지대 배수가 지연되고 간선도로 교통 혼잡과 복구 비용이 발생했습니다.",
        "effects": {"budget": -48, "congestion": 14, "water_treat": -7, "happiness": -4},
    },
    {
        "id": "ai_anchor",
        "title": "🚀 글로벌 AI·반도체 앵커기업 효원시 유치!",
        "type": "good",
        "guard_sys": "education",
        "target_zone": "off",
        "desc": "효원시의 R&D 인프라를 높이 평가한 글로벌 테크 기업이 대규모 연구·생산 거점을 설립합니다!",
        "effects": {"gdp": 0.34, "unemp": -0.6, "pop": 3200, "power_demand": 65, "budget": 55},
    },
    {
        "id": "flu_wave",
        "title": "🦠 신종 호흡기 감염병 지역 유행",
        "type": "danger",
        "guard_sys": "healthcare",
        "target_zone": "hospital",
        "desc": "환절기 신종 호흡기 바이러스 확산으로 종합병원 병상 가동률이 급등하고 소비가 위축됩니다.",
        "effects": {"bed_usage": 16, "happiness": -6, "gdp": -0.12, "budget": -32},
    },
    {
        "id": "factory_fire",
        "title": "🏭 북동 공업단지 대형 화재·유증기 사고",
        "type": "danger",
        "guard_sys": "safety",
        "target_zone": "ind",
        "desc": "외곽 물류·화학 공장에서 화재가 발생해 소방본부가 긴급 출동했으며 대기오염이 일시 급등했습니다.",
        "effects": {"fire_damage": 22, "air_pol": 12, "budget": -40, "happiness": -5},
    },
    {
        "id": "green_patent",
        "title": "🎓 효원대 연구진 차세대 탄소포집 기술 쾌거",
        "type": "good",
        "guard_sys": "education",
        "target_zone": "campus",
        "desc": "산학협력 연구단지가 친환경 공정 특허를 상용화하여 총요소생산성(A)과 대기질이 동시 개선됩니다!",
        "effects": {"tfp_a": 0.06, "air_pol": -9, "gdp": 0.18, "happiness": 4},
    },
    {
        "id": "clocktower_fest",
        "title": "🎪 중앙 시계탑 광장 국제 야시장·문화축제 대성황",
        "type": "good",
        "guard_sys": "transport",
        "target_zone": "clocktower",
        "desc": "시계탑 광장을 중심으로 열린 야간 축제가 대성공을 거두며 관광 세수와 시민 행복도가 크게 올랐습니다!",
        "effects": {"happiness": 7, "budget": 62, "gdp": 0.14, "congestion": 6},
    },
    {
        "id": "pipe_burst",
        "title": "🔧 노후 광역 상수도관 파열 사고",
        "type": "warn",
        "guard_sys": "water",
        "target_zone": "water_plant",
        "desc": "간선 도로 지하 노후 상수도관이 파열되어 긴급 복구 예산이 투입되고 급수량이 일시 감소했습니다.",
        "effects": {"water_supply": -95, "budget": -35, "congestion": 8, "happiness": -3},
    },
    {
        "id": "green_grant",
        "title": "🌿 국가 '스마트 그린시티' 공모사업 최종 선정!",
        "type": "good",
        "guard_sys": "environment",
        "target_zone": "park",
        "desc": "효원시의 친환경 도시계획이 최우수 평가를 받아 대규모 국비 보조금과 생태공원 확충 지원을 받습니다.",
        "effects": {"budget": 115, "green_ratio": 2.8, "air_pol": -7, "happiness": 5},
    },
    {
        "id": "stagflation",
        "title": "📉 국제 원자재·에너지 공급망 충격",
        "type": "warn",
        "guard_sys": "economy",
        "target_zone": "com",
        "desc": "글로벌 원자재 가격 급등으로 도시 물가가 상승하고 기업 생산 비용 부담이 커졌습니다.",
        "effects": {"inflation": 1.4, "gdp": -0.15, "unemp": 0.5, "happiness": -4},
    },
    {
        "id": "gtx_open",
        "title": "🚇 광역 급행철도(효원 중앙역) 조기 개통 효과",
        "type": "good",
        "guard_sys": "transport",
        "target_zone": "clocktower",
        "desc": "시계탑 도심과 외곽을 잇는 광역 급행망 개통으로 통근시간이 단축되고 청년 인구가 유입됩니다!",
        "effects": {"congestion": -12, "transit_rate": 9, "pop": 4100, "happiness": 5},
    },
    {
        "id": "cyber_grid",
        "title": "🚨 스마트 전력·치안망 사이버 해킹 시도 발생",
        "type": "warn",
        "guard_sys": "safety",
        "target_zone": "safety_hq",
        "desc": "도시 관제망을 노린 해킹 공격이 감지되었습니다. 치안·안전 예산 수준에 따라 방어 성패가 갈립니다.",
        "effects": {"crime_rate": 0.6, "power_supply": -70, "budget": -28, "happiness": -3},
    },
]

# =====================================================================
# 3. 15x15 광폭 도로 + 중앙 시계탑 고정 맵 생성 및 상태 초기화
# =====================================================================
GRID_N = 15
MID = 7  # 정중앙 (7, 7) 시계탑 고정


def is_wide_road(r: int, c: int) -> bool:
    """2타일 폭의 왕복 4차선 광폭 간선도로 판별 (행 3,4 / 10,11 및 열 3,4 / 10,11)"""
    return r in (3, 4, 10, 11) or c in (3, 4, 10, 11)


def init_city_blocks():
    blocks = []
    fixed_landmarks = {
        (MID, MID): ("clocktower", 3, True),
        (MID - 1, MID): ("plaza", 2, True),
        (MID + 1, MID): ("plaza", 2, True),
        (MID, MID - 1): ("plaza", 2, True),
        (MID, MID + 1): ("plaza", 2, True),
        (1, 1): ("power_plant", 3, True),
        (13, 13): ("water_plant", 3, True),
        (5, 1): ("hospital", 3, True),
        (1, 5): ("safety_hq", 3, True),
        (13, 1): ("campus", 3, True),
    }

    for r in range(GRID_N):
        row = []
        for c in range(GRID_N):
            dist = round(math.hypot(r - MID, c - MID), 1)

            if (r, c) in fixed_landmarks:
                kind, lv, locked = fixed_landmarks[(r, c)]
            elif is_wide_road(r, c):
                kind, lv, locked = "road", 0, True
            elif 5 <= r <= 9 and 5 <= c <= 9:
                if r in (5, 9) and c in (5, 9):
                    kind, lv, locked = "off", 2, False
                else:
                    kind, lv, locked = "com", 2, False
            elif r <= 2 and c >= 12:
                kind, lv, locked = "ind", 2, False
            elif r >= 12 and c <= 2:
                kind, lv, locked = ("park" if (r + c) % 3 == 0 else "off"), 2, False
            elif (r, c) in [(0, 7), (7, 14), (14, 7), (7, 0), (2, 2), (12, 12)]:
                kind, lv, locked = "park", 1, False
            else:
                kind, lv, locked = "res", (2 if dist < 6.2 else 1), False

            row.append({"r": r, "c": c, "kind": kind, "lv": lv, "dist": dist, "locked": locked})
        blocks.append(row)
    return blocks


def create_initial_state():
    budgets = {s["id"]: s["default_budget"] for s in SYSTEM_DEFS}
    return {
        "year": 2026,
        "turn": 1,
        "income_tax": 18,
        "corp_tax": 20,
        "budgets": budgets,
        "selected_sys": "economy",
        "map_view": "default",
        "show_labels": True,
        "auto_run": False,
        "auto_interval": 3.0,
        "auto_policy_drift": True,
        "event_prob": 38,
        "last_event": None,
        "event_logs": [
            {
                "year": 2026,
                "title": "🕰️ 효원시 8대 운영 시스템 가동 시작",
                "type": "good",
                "impact_str": "중앙 시계탑 광장 기준 도시 시뮬레이션 개시",
            }
        ],
        "population": 154230,
        "pop_growth": 1.2,
        "gdp": 4.25,
        "gdp_growth": 3.4,
        "tfp_a": 1.05,
        "unemployment": 3.8,
        "inflation": 2.3,
        "avg_income": 4850,
        "gini": 0.320,
        "budget": 854,
        "budget_delta": -12,
        "happiness": 72,
        "sys_metrics": {
            "transport": {"commute_min": 32, "congestion": 44, "transit_rate": 56},
            "healthcare": {"access": 82, "bed_usage": 73, "satisfaction": 78},
            "safety": {"crime_rate": 2.1, "fire_damage": 13, "dispatch_min": 5.1},
            "education": {"access": 84, "crowding": 51, "edu_level": 79},
            "power": {"supply": 1140, "demand": 980, "stability": 97, "blackout": False},
            "water": {"supply": 870, "demand": 740, "treatment_rate": 94, "outage": False},
            "environment": {"waste_rate": 89, "air_pollution": 43, "water_quality": 79, "green_ratio": 25.0},
        },
        "map_blocks": init_city_blocks(),
        "history": [
            {
                "year": 2026,
                "population": 154230,
                "gdp": 4.25,
                "budget": 854,
                "happiness": 72,
                "pollution": 43,
            }
        ],
    }


if "sim" not in st.session_state:
    st.session_state.sim = create_initial_state()


# =====================================================================
# 4. 돌발 이벤트 처리, 자율 정책 변동 및 5대 거시경제 턴 진행 엔진
# =====================================================================
def trigger_sudden_event(sim: dict, forced: bool = False):
    if not forced and random.randint(1, 100) > sim["event_prob"]:
        sim["last_event"] = None
        return

    ev = random.choice(SUDDEN_EVENTS)
    guard_id = ev["guard_sys"]
    guard_budget = sim["budgets"].get(guard_id, 20)

    neg_scale = max(0.55, min(1.30, 1.22 - (guard_budget - 15) * 0.025))
    pos_scale = max(0.85, min(1.28, 0.90 + (guard_budget - 15) * 0.015))

    eff = ev["effects"]
    impacts = []
    m = sim["sys_metrics"]

    if "gdp" in eff:
        delta = round(eff["gdp"] * (pos_scale if eff["gdp"] > 0 else neg_scale), 2)
        sim["gdp"] = max(1.2, round(sim["gdp"] + delta, 2))
        impacts.append(f"GDP {delta:+.2f}조")

    if "budget" in eff:
        delta = int(round(eff["budget"] * (pos_scale if eff["budget"] > 0 else neg_scale)))
        sim["budget"] += delta
        sim["budget_delta"] += delta
        impacts.append(f"재정 {delta:+d}억")

    if "happiness" in eff:
        delta = int(round(eff["happiness"] * (pos_scale if eff["happiness"] > 0 else neg_scale)))
        sim["happiness"] = max(15, min(99, sim["happiness"] + delta))
        impacts.append(f"행복도 {delta:+d}%p")

    if "pop" in eff:
        delta = int(round(eff["pop"] * pos_scale))
        sim["population"] = max(50000, sim["population"] + delta)
        impacts.append(f"인구 {delta:+,d}명")

    if "tfp_a" in eff:
        delta = round(eff["tfp_a"] * pos_scale, 3)
        sim["tfp_a"] = min(1.75, round(sim["tfp_a"] + delta, 3))
        impacts.append(f"생산성(A) +{delta:.2f}")

    if "unemp" in eff:
        delta = round(eff["unemp"] * (neg_scale if eff["unemp"] > 0 else pos_scale), 1)
        sim["unemployment"] = max(1.8, min(14.0, round(sim["unemployment"] + delta, 1)))
        impacts.append(f"실업률 {delta:+.1f}%p")

    if "inflation" in eff:
        delta = round(eff["inflation"] * neg_scale, 1)
        sim["inflation"] = max(0.5, min(12.0, round(sim["inflation"] + delta, 1)))
        impacts.append(f"물가 {delta:+.1f}%p")

    if "power_demand" in eff:
        delta = int(round(eff["power_demand"] * neg_scale))
        m["power"]["demand"] += delta
        impacts.append(f"전력수요 +{delta}")

    if "power_supply" in eff:
        delta = int(round(eff["power_supply"] * neg_scale))
        m["power"]["supply"] = max(500, m["power"]["supply"] + delta)
        impacts.append(f"발전공급 {delta:+d}")

    if "water_demand" in eff:
        delta = int(round(eff["water_demand"] * neg_scale))
        m["water"]["demand"] += delta
        impacts.append(f"물수요 +{delta}")

    if "water_supply" in eff:
        delta = int(round(eff["water_supply"] * neg_scale))
        m["water"]["supply"] = max(450, m["water"]["supply"] + delta)
        impacts.append(f"상수공급 {delta:+d}")

    if "water_treat" in eff:
        delta = int(round(eff["water_treat"] * neg_scale))
        m["water"]["treatment_rate"] = max(45, min(99, m["water"]["treatment_rate"] + delta))
        impacts.append(f"하수처리 {delta:+d}%p")

    if "congestion" in eff:
        delta = int(round(eff["congestion"] * (neg_scale if eff["congestion"] > 0 else pos_scale)))
        m["transport"]["congestion"] = max(15, min(96, m["transport"]["congestion"] + delta))
        impacts.append(f"교통혼잡 {delta:+d}%p")

    if "transit_rate" in eff:
        delta = int(round(eff["transit_rate"] * pos_scale))
        m["transport"]["transit_rate"] = max(25, min(90, m["transport"]["transit_rate"] + delta))
        impacts.append(f"대중교통 +{delta}%p")

    if "bed_usage" in eff:
        delta = int(round(eff["bed_usage"] * neg_scale))
        m["healthcare"]["bed_usage"] = max(40, min(100, m["healthcare"]["bed_usage"] + delta))
        impacts.append(f"병상가동 +{delta}%p")

    if "fire_damage" in eff:
        delta = int(round(eff["fire_damage"] * neg_scale))
        m["safety"]["fire_damage"] = min(90, m["safety"]["fire_damage"] + delta)
        impacts.append(f"화재피해 +{delta}억")

    if "crime_rate" in eff:
        delta = round(eff["crime_rate"] * neg_scale, 1)
        m["safety"]["crime_rate"] = min(9.0, round(m["safety"]["crime_rate"] + delta, 1))
        impacts.append(f"범죄율 +{delta:.1f}")

    if "air_pol" in eff:
        delta = int(round(eff["air_pol"] * (neg_scale if eff["air_pol"] > 0 else pos_scale)))
        m["environment"]["air_pollution"] = max(10, min(96, m["environment"]["air_pollution"] + delta))
        impacts.append(f"대기오염 {delta:+d}%p")

    if "green_ratio" in eff:
        delta = round(eff["green_ratio"] * pos_scale, 1)
        m["environment"]["green_ratio"] = min(50.0, round(m["environment"]["green_ratio"] + delta, 1))
        impacts.append(f"녹지비율 +{delta:.1f}%p")

    m["power"]["stability"] = max(35, min(100, round((m["power"]["supply"] / max(1, m["power"]["demand"])) * 96)))
    m["power"]["blackout"] = m["power"]["demand"] > m["power"]["supply"] * 1.04
    m["water"]["outage"] = m["water"]["demand"] > m["water"]["supply"] * 1.05

    guard_name = next((s["name"] for s in SYSTEM_DEFS if s["id"] == guard_id), guard_id)
    mitigation_note = (
        f"({guard_name} 예산 {guard_budget}억 투입으로 대응력 발휘)"
        if guard_budget >= 23
        else f"({guard_name} 예산 {guard_budget}억 — 확충 시 피해 경감 가능)"
    )

    event_record = {
        "year": sim["year"],
        "title": ev["title"],
        "type": ev["type"],
        "desc": f"{ev['desc']} {mitigation_note}",
        "target_zone": ev["target_zone"],
        "impact_str": " · ".join(impacts),
    }
    sim["last_event"] = event_record
    sim["event_logs"].insert(0, event_record)
    sim["event_logs"] = sim["event_logs"][:20]


def apply_autonomous_policy_drift(sim: dict):
    b = sim["budgets"]
    m = sim["sys_metrics"]

    chosen_keys = random.sample(list(b.keys()), k=3)
    for k in chosen_keys:
        drift = random.choice([-2, -1, 1, 2, 3])
        b[k] = max(7, min(42, b[k] + drift))

    if m["power"]["stability"] < 85:
        b["power"] = min(45, b["power"] + 2)
    if m["environment"]["air_pollution"] > 58:
        b["environment"] = min(45, b["environment"] + 2)
    if m["transport"]["congestion"] > 65:
        b["transport"] = min(45, b["transport"] + 2)
    if sim["budget"] < 250 and random.random() < 0.5:
        sim["income_tax"] = min(35, sim["income_tax"] + 1)
    elif sim["budget"] > 1400 and random.random() < 0.4:
        sim["corp_tax"] = max(12, sim["corp_tax"] - 1)


def evolve_city_blocks(sim: dict):
    b = sim["budgets"]
    for r in range(GRID_N):
        for c in range(GRID_N):
            cell = sim["map_blocks"][r][c]
            if cell["locked"]:
                continue

            if b["environment"] >= 30 and cell["kind"] == "ind" and random.random() < 0.12:
                cell["kind"] = "park"
                cell["lv"] = 1
            elif b["economy"] >= 29 and cell["kind"] == "res" and r <= 5 and c >= 12 and random.random() < 0.14:
                cell["kind"] = "ind"
                cell["lv"] = 2
            elif b["education"] >= 27 and cell["kind"] == "com" and cell["dist"] <= 2.9 and random.random() < 0.16:
                cell["kind"] = "off"
                cell["lv"] = min(3, cell["lv"] + 1)
            elif sim["pop_growth"] > 0.4 and cell["kind"] == "res" and random.random() < 0.24:
                cell["lv"] = min(3, cell["lv"] + 1)
            elif sim["gdp_growth"] > 1.8 and cell["kind"] in ("com", "off") and random.random() < 0.22:
                cell["lv"] = min(3, cell["lv"] + 1)
            elif sim["gdp_growth"] < -1.0 and cell["lv"] > 1 and random.random() < 0.10:
                cell["lv"] = max(1, cell["lv"] - 1)


def advance_turn(is_auto: bool = False):
    sim = st.session_state.sim
    sim["year"] += 1
    sim["turn"] += 1

    if is_auto and sim["auto_policy_drift"]:
        apply_autonomous_policy_drift(sim)

    b = sim["budgets"]
    m = sim["sys_metrics"]
    t_inc = sim["income_tax"] / 100.0
    t_corp = sim["corp_tax"] / 100.0

    # [공식 1] 콥-더글라스 생산함수
    edu_delta = (b["education"] - 20) * 0.0035
    sim["tfp_a"] = max(0.75, min(1.75, round(sim["tfp_a"] + edu_delta, 3)))

    labor_l = max(0.6, sim["population"] / 154230.0)
    capital_k = max(
        0.6,
        1.0
        + (b["economy"] - 20) * 0.014
        + (b["transport"] - 20) * 0.008
        + (b["power"] - 20) * 0.007
        - max(0.0, t_corp - 0.22) * 0.8,
    )
    blackout_penalty = 0.91 if m["power"]["blackout"] else 1.0
    market_noise = random.uniform(-0.04, 0.05)
    raw_y = sim["tfp_a"] * (capital_k ** 0.3) * (labor_l ** 0.7) * 4.25 * blackout_penalty * (1.0 + market_noise * 0.3)

    # [공식 2] 래퍼 곡선 & 케인즈 재정승수
    total_expense = sum(b.values())
    delta_g = (total_expense - 160.0) / 100.0
    mpc = max(0.45, 0.82 - t_inc * 0.5)
    keynes_mult = 1.0 / (1.0 - mpc * (1.0 - t_inc))
    fiscal_stimulus = delta_g * keynes_mult * 0.35

    next_gdp = max(1.4, round(raw_y * 0.75 + sim["gdp"] * 0.25 + fiscal_stimulus, 2))
    sim["gdp_growth"] = round(((next_gdp - sim["gdp"]) / max(0.1, sim["gdp"])) * 100.0, 2)
    sim["gdp"] = next_gdp

    laffer_corp = max(0.35, 1.0 - 1.35 * (t_corp ** 2))
    corp_rev = sim["gdp"] * 10000 * (t_corp * 0.32) * laffer_corp
    inc_rev = sim["gdp"] * 10000 * (t_inc * 0.28) * (1.0 - 0.6 * (t_inc ** 2))
    total_tax_rev = int(round(corp_rev + inc_rev))

    sim["budget_delta"] = total_tax_rev - total_expense
    sim["budget"] = max(-800, sim["budget"] + sim["budget_delta"])

    # [공식 3] 오쿤의 법칙 & 필립스 곡선
    delta_unemp = -0.32 * (sim["gdp_growth"] - 2.8)
    sim["unemployment"] = max(1.8, min(14.0, round(sim["unemployment"] + delta_unemp, 1)))
    sim["inflation"] = max(
        0.5,
        min(
            11.5,
            round(
                sim["inflation"] * 0.55
                + (2.2 - 0.55 * (sim["unemployment"] - 4.2)) * 0.45
                + (total_expense - 165) * 0.008,
                1,
            ),
        ),
    )
    sim["avg_income"] = max(2500, int(round(sim["avg_income"] * (1.0 + max(-0.02, sim["gdp_growth"] * 0.008)))))

    # [공식 5] 지니계수
    equity_push = ((b["healthcare"] - 18) + (b["education"] - 18) + (b["safety"] - 18)) * 0.0009 + (t_inc - 0.18) * 0.03
    sim["gini"] = max(0.240, min(0.540, round(sim["gini"] - equity_push, 3)))

    # 8대 시스템 지표 갱신
    traffic_load = (b["economy"] - 20) * 0.35 + sim["pop_growth"] * 1.6 - (b["transport"] - 20) * 0.8 + random.uniform(-2, 2)
    congestion = max(16, min(95, int(round(m["transport"]["congestion"] + traffic_load))))
    transit_rate = max(25, min(90, int(round(m["transport"]["transit_rate"] + (b["transport"] - 20) * 0.65 - (b["economy"] - 24) * 0.15))))
    commute_min = max(16, min(75, int(round(20 + congestion * 0.35 - transit_rate * 0.08))))

    bed_usage = max(
        40,
        min(
            100,
            int(
                round(
                    m["healthcare"]["bed_usage"]
                    + sim["pop_growth"] * 1.4
                    - (b["healthcare"] - 18) * 0.7
                    + (m["environment"]["air_pollution"] - 45) * 0.12
                )
            ),
        ),
    )
    health_access = max(45, min(99, int(round(63 + b["healthcare"] * 0.85 - max(0, bed_usage - 80) * 0.5))))
    health_sat = max(30, min(98, int(round(health_access * 0.65 + (100 - max(0, bed_usage - 75)) * 0.35))))

    gini_penalty = max(0.0, (sim["gini"] - 0.38) * 32.0)
    crime_rate = max(0.5, min(8.5, round(m["safety"]["crime_rate"] + gini_penalty * 0.14 - (b["safety"] - 18) * 0.045, 1)))
    fire_damage = max(2, min(85, int(round(m["safety"]["fire_damage"] - (b["safety"] - 18) * 0.6 + (b["economy"] - 24) * 0.35))))
    dispatch_min = max(2.5, min(14.0, round(3.6 + congestion * 0.04 - b["safety"] * 0.045, 1)))

    edu_crowding = max(24, min(95, int(round(64 + sim["pop_growth"] * 2.0 - (b["education"] - 20) * 0.8))))
    edu_access = max(50, min(99, int(round(65 + b["education"] * 0.8))))
    edu_level = max(45, min(99, int(round(52 + sim["tfp_a"] * 22 + (100 - edu_crowding) * 0.15))))

    power_demand = int(round(980 * (sim["population"] / 154230.0) * (0.65 + 0.35 * (sim["gdp"] / 4.25)) + (b["water"] - 18) * 6))
    power_supply = max(600, int(round(m["power"]["supply"] + (b["power"] - 22) * 24 + (16 if b["power"] >= 20 else -10))))
    power_stability = max(35, min(100, int(round((power_supply / max(1, power_demand)) * 96))))
    blackout = power_demand > power_supply * 1.04

    water_demand = int(round(740 * (sim["population"] / 154230.0) + max(0, b["economy"] - 20) * 8))
    water_supply = max(500, int(round(m["water"]["supply"] + (b["water"] - 18) * 18 + (12 if b["water"] >= 18 else -8))))
    treatment_rate = max(50, min(99, int(round(68 + b["water"] * 0.95 + b["environment"] * 0.35 - max(0, water_demand - water_supply) * 0.05))))
    outage = water_demand > water_supply * 1.05

    waste_rate = max(55, min(99, int(round(66 + b["environment"] * 0.85 + b["water"] * 0.25 - max(0, b["economy"] - 24) * 0.4))))
    air_pol = max(
        10,
        min(
            95,
            int(
                round(
                    m["environment"]["air_pollution"]
                    + max(0, b["economy"] - 22) * 0.65
                    - (b["environment"] - 20) * 1.15
                    - (b["transport"] - 20) * 0.35
                    + (6 if blackout else 0)
                )
            ),
        ),
    )
    water_quality = max(25, min(98, int(round(treatment_rate * 0.55 + (100 - air_pol) * 0.25 + b["environment"] * 0.25))))
    green_ratio = max(10.0, min(48.0, round(m["environment"]["green_ratio"] + (b["environment"] - 20) * 0.25 - max(0, b["economy"] - 26) * 0.12, 1)))

    sim["sys_metrics"] = {
        "transport": {"commute_min": commute_min, "congestion": congestion, "transit_rate": transit_rate},
        "healthcare": {"access": health_access, "bed_usage": bed_usage, "satisfaction": health_sat},
        "safety": {"crime_rate": crime_rate, "fire_damage": fire_damage, "dispatch_min": dispatch_min},
        "education": {"access": edu_access, "crowding": edu_crowding, "edu_level": edu_level},
        "power": {"supply": power_supply, "demand": power_demand, "stability": power_stability, "blackout": blackout},
        "water": {"supply": water_supply, "demand": water_demand, "treatment_rate": treatment_rate, "outage": outage},
        "environment": {"waste_rate": waste_rate, "air_pollution": air_pol, "water_quality": water_quality, "green_ratio": green_ratio},
    }

    gini_drag = max(0.0, (sim["gini"] - 0.38) * 135.0)
    util_penalty = (10 if blackout else 0) + (8 if outage else 0)
    happy_target = (
        62
        + (health_sat - 75) * 0.25
        + (100 - congestion) * 0.15
        + (100 - air_pol) * 0.28
        + (edu_level - 75) * 0.12
        - crime_rate * 2.1
        - gini_drag
        - util_penalty
    )
    sim["happiness"] = max(18, min(98, int(round(sim["happiness"] * 0.4 + happy_target * 0.6))))

    pop_rate = 0.35 + (sim["happiness"] - 65) * 0.042 + (sim["gdp_growth"] - 2.0) * 0.2 - (0.5 if (blackout or outage) else 0.0)
    sim["pop_growth"] = max(-2.5, min(4.2, round(pop_rate, 2)))
    sim["population"] = max(50000, int(round(sim["population"] * (1.0 + sim["pop_growth"] / 100.0))))

    trigger_sudden_event(sim, forced=False)
    evolve_city_blocks(sim)

    sim["history"].append(
        {
            "year": sim["year"],
            "population": sim["population"],
            "gdp": sim["gdp"],
            "budget": sim["budget"],
            "happiness": sim["happiness"],
            "pollution": sim["sys_metrics"]["environment"]["air_pollution"],
        }
    )
    sim["history"] = sim["history"][-20:]


# =====================================================================
# 5. 2.5D 아이소메트릭 HTML5 캔버스 렌더러 (밝은 주간 라이트 테마 버전)
# =====================================================================
MAP_HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Noto Sans KR', sans-serif; }
    body { background: #F4F7FB; color: #0F172A; overflow: hidden; }
    #wrap {
      position: relative;
      width: 100%;
      height: 590px;
      background: radial-gradient(circle at 50% 42%, #FFFFFF 0%, #E8F0FA 65%, #D6E4F5 100%);
      border: 1px solid #CBD5E1;
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
    }
    canvas { width: 100%; height: 100%; display: block; cursor: crosshair; }
    .legend {
      position: absolute;
      top: 12px;
      left: 12px;
      background: rgba(255, 255, 255, 0.93);
      backdrop-filter: blur(10px);
      border: 1px solid #CBD5E1;
      border-radius: 12px;
      padding: 10px 13px;
      font-size: 11px;
      line-height: 1.55;
      pointer-events: none;
      box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08);
    }
    .legend-title { font-weight: 800; color: #0F172A; margin-bottom: 4px; font-size: 12px; }
    .leg-row { display: flex; align-items: center; gap: 7px; color: #334155; font-weight: 500; }
    .swatch { width: 11px; height: 11px; border-radius: 3px; display: inline-block; border: 1px solid rgba(15,23,42,0.25); }
    .clock-badge {
      position: absolute;
      top: 12px;
      right: 12px;
      background: rgba(255, 255, 255, 0.95);
      border: 1.5px solid #F59E0B;
      border-radius: 10px;
      padding: 7px 12px;
      font-size: 12px;
      color: #B45309;
      font-weight: 800;
      pointer-events: none;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
    }
    #tooltip {
      display: none;
      position: absolute;
      z-index: 30;
      pointer-events: none;
      background: rgba(255, 255, 255, 0.97);
      border: 1.5px solid #0284C7;
      border-radius: 10px;
      padding: 9px 12px;
      font-size: 12px;
      box-shadow: 0 10px 25px rgba(15, 23, 42, 0.16);
      min-width: 210px;
    }
    .ai-card {
      position: absolute;
      bottom: 12px;
      right: 12px;
      width: 350px;
      max-width: calc(100% - 24px);
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(12px);
      border: 1.5px solid #38BDF8;
      border-radius: 14px;
      padding: 11px 14px;
      font-size: 11.5px;
      line-height: 1.5;
      color: #1E293B;
      pointer-events: none;
      box-shadow: 0 6px 18px rgba(15, 23, 42, 0.10);
    }
  </style>
</head>
<body>
  <div id="wrap">
    <canvas id="cityCanvas"></canvas>

    <div class="legend">
      <div class="legend-title">🗺️ 효원시 구역 &amp; 랜드마크 식별 범례</div>
      <div class="leg-row"><span class="swatch" style="background:#F59E0B"></span>중앙 시계탑 광장 (정중앙 고정 · d=0)</div>
      <div class="leg-row"><span class="swatch" style="background:#64748B"></span>왕복 4차선 광폭 대로 (2타일 폭 · 황색 중앙선)</div>
      <div class="leg-row"><span class="swatch" style="background:#38BDF8"></span>상업 지구 (네온 유리 타워 · 🛍️)</div>
      <div class="leg-row"><span class="swatch" style="background:#818CF8"></span>업무·R&amp;D 지구 (초고층 첨탑 오피스 · 🏢)</div>
      <div class="leg-row"><span class="swatch" style="background:#FCA5A5"></span>주거 지구 (테라코타 박공지붕 단지 · 🏘️)</div>
      <div class="leg-row"><span class="swatch" style="background:#FB923C"></span>공업·물류 단지 (쌍굴뚝 공장 · 🏭)</div>
      <div class="leg-row"><span class="swatch" style="background:#FACC15"></span>발전소(⚡) · 정수장(💧) · 병원(🏥) · 안전(🛡️) · 대학(🎓)</div>
      <div class="leg-row"><span class="swatch" style="background:#22C55E"></span>생태 공원·녹지 (수목 &amp; 연못 · 🌳)</div>
    </div>

    <div class="clock-badge">
      🕰️ 중앙 시계탑: __YEAR__년 (__TURN__년차) | GDP __GDP__조
    </div>

    <div id="tooltip">
      <div id="ttTitle" style="font-weight:800;color:#0F172A;margin-bottom:2px;"></div>
      <div id="ttZone" style="font-size:11px;color:#0284C7;font-weight:700;margin-bottom:3px;"></div>
      <div id="ttDesc" style="font-size:11px;color:#334155;"></div>
    </div>

    <div class="ai-card" id="aiOverlay"></div>
  </div>

  <script>
    const DATA = __DATA_JSON__;
    const GRID_N = 15;
    const MID = 7;
    const canvas = document.getElementById('cityCanvas');
    const ctx = canvas.getContext('2d');
    const wrap = document.getElementById('wrap');

    let tick = 0;
    let hoverTile = null;

    // 밝은 주간 맵에서 구역이 한눈에 구분되는 파스텔 바닥 패드 & 선명한 경계선
    const ZONE_PAD = {
      clocktower: { fill: '#FEF3C7', stroke: '#D97706' },
      plaza:      { fill: '#E0F2FE', stroke: '#0284C7' },
      com:        { fill: '#DBEAFE', stroke: '#2563EB' },
      off:        { fill: '#E0E7FF', stroke: '#4F46E5' },
      res:        { fill: '#FFE4E6', stroke: '#E11D48' },
      ind:        { fill: '#FFEDD5', stroke: '#EA580C' },
      park:       { fill: '#DCFCE7', stroke: '#16A34A' },
      power_plant:{ fill: '#FEF9C3', stroke: '#CA8A04' },
      water_plant:{ fill: '#CFFAFE', stroke: '#0891B2' },
      hospital:   { fill: '#FCE7F3', stroke: '#E11D48' },
      safety_hq:  { fill: '#FEF3C7', stroke: '#D97706' },
      campus:     { fill: '#EDE9FE', stroke: '#6D28D9' }
    };

    const baseSpeed = Math.max(0.008, 0.032 - (DATA.metrics.transport.congestion / 100) * 0.02);
    const cars = [];
    const laneConfigs = [
      { horiz: true,  lane: 3,  dir:  1 },
      { horiz: true,  lane: 4,  dir: -1 },
      { horiz: true,  lane: 10, dir:  1 },
      { horiz: true,  lane: 11, dir: -1 },
      { horiz: false, lane: 3,  dir:  1 },
      { horiz: false, lane: 4,  dir: -1 },
      { horiz: false, lane: 10, dir:  1 },
      { horiz: false, lane: 11, dir: -1 },
    ];
    const carColors = ['#38BDF8', '#FACC15', '#FB7185', '#34D399', '#FFFFFF', '#C084FC'];
    laneConfigs.forEach((cfg, idx) => {
      for (let k = 0; k < 3; k++) {
        cars.push({
          horiz: cfg.horiz,
          lane: cfg.lane,
          dir: cfg.dir,
          pos: (k * 5 + idx * 1.7) % GRID_N,
          speed: baseSpeed * (0.85 + (k % 3) * 0.18),
          color: carColors[(idx + k) % carColors.length]
        });
      }
    });

    function updateOverlayText() {
      const m = DATA.metrics;
      const el = document.getElementById('aiOverlay');
      if (DATA.lastEvent) {
        const c = DATA.lastEvent.type === 'good' ? '#059669' : (DATA.lastEvent.type === 'danger' ? '#E11D48' : '#D97706');
        el.innerHTML = `<div style="font-weight:800;color:${c};margin-bottom:3px;">⚡ 돌발 이벤트: ${DATA.lastEvent.title}</div>` +
                       `<div style="color:#334155;font-weight:500;">${DATA.lastEvent.impact_str}</div>`;
        return;
      }
      if (m.power.blackout) {
        el.innerHTML = `<b style="color:#E11D48;">[⚡ 정전 경보]</b> 전력 수요(${m.power.demand})가 공급(${m.power.supply})을 초과했습니다! ⑥ 전력 예산을 즉시 확충하세요.`;
      } else if (m.environment.air_pollution > 58) {
        el.innerHTML = `<b style="color:#D97706;">[🌿 대기오염 주의]</b> 대기오염도(${m.environment.air_pollution}%) 상승으로 도심 지가와 행복도가 압박받고 있습니다.`;
      } else if (m.transport.congestion > 65) {
        el.innerHTML = `<b style="color:#D97706;">[🚆 광폭 대로 정체]</b> 혼잡도(${m.transport.congestion}%), 평균 통근 ${m.transport.commute_min}분입니다. ② 교통 투자를 늘리세요.`;
      } else {
        el.innerHTML = `<b style="color:#059669;">[🤖 AI 보좌관 진단: 정상]</b> 중앙 시계탑 도심과 8대 인프라(전력 ${m.power.stability}%, 하수처리 ${m.water.treatment_rate}%)가 안정적으로 운영 중입니다.`;
      }
    }
    updateOverlayText();

    function resize() {
      const dpr = window.devicePixelRatio || 1;
      canvas.width = wrap.clientWidth * dpr;
      canvas.height = wrap.clientHeight * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    window.addEventListener('resize', resize);
    resize();

    function getLayout() {
      const W = wrap.clientWidth;
      const H = wrap.clientHeight;
      const maxTwByHeight = (H - 120) / 7.5;
      const tw = Math.min(50, maxTwByHeight, Math.max(30, W / 18.0));
      const th = tw * 0.50;
      const gridPixelH = 15 * th;
      const ox = W * 0.50;
      const oy = Math.max(72, (H - gridPixelH) / 2 + 18);
      return { W, H, tw, th, ox, oy };
    }

    function toIso(r, c, L) {
      return {
        x: L.ox + (c - r) * (L.tw / 2),
        y: L.oy + (c + r) * (L.th / 2)
      };
    }

    function drawDiamond(x, y, w, h, fill, stroke, lineW = 1) {
      ctx.beginPath();
      ctx.moveTo(x, y - h / 2);
      ctx.lineTo(x + w / 2, y);
      ctx.lineTo(x, y + h / 2);
      ctx.lineTo(x - w / 2, y);
      ctx.closePath();
      if (fill) { ctx.fillStyle = fill; ctx.fill(); }
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lineW; ctx.stroke(); }
    }

    function drawBox(cx, cy, w, h, height, topC, leftC, rightC, winStyle = null) {
      const hw = w / 2;
      const hh = h / 2;

      ctx.beginPath();
      ctx.moveTo(cx - hw, cy);
      ctx.lineTo(cx, cy + hh);
      ctx.lineTo(cx, cy + hh - height);
      ctx.lineTo(cx - hw, cy - height);
      ctx.closePath();
      ctx.fillStyle = leftC;
      ctx.fill();
      ctx.strokeStyle = 'rgba(30,41,59,0.32)';
      ctx.lineWidth = 0.8;
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(cx, cy + hh);
      ctx.lineTo(cx + hw, cy);
      ctx.lineTo(cx + hw, cy - height);
      ctx.lineTo(cx, cy + hh - height);
      ctx.closePath();
      ctx.fillStyle = rightC;
      ctx.fill();
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(cx, cy - hh - height);
      ctx.lineTo(cx + hw, cy - height);
      ctx.lineTo(cx, cy + hh - height);
      ctx.lineTo(cx - hw, cy - height);
      ctx.closePath();
      ctx.fillStyle = topC;
      ctx.fill();
      ctx.stroke();

      if (winStyle && height >= 16) {
        ctx.fillStyle = winStyle;
        const floors = Math.floor(height / 7);
        for (let f = 1; f < floors; f++) {
          const wy = cy - f * 6.5;
          ctx.fillRect(cx - hw * 0.58, wy, 2.3, 2.2);
          ctx.fillRect(cx - hw * 0.22, wy + 1.5, 2.3, 2.2);
          ctx.fillRect(cx + hw * 0.20, wy + 1.5, 2.3, 2.2);
          ctx.fillRect(cx + hw * 0.50, wy, 2.3, 2.2);
        }
      }
    }

    function drawPitchedRoof(cx, cy, w, h, baseHeight, roofH, leftRoofC, rightRoofC) {
      const hw = w / 2;
      const hh = h / 2;
      const yTop = cy - baseHeight;
      const ridgeY = yTop - roofH;

      ctx.beginPath();
      ctx.moveTo(cx - hw, yTop);
      ctx.lineTo(cx, yTop + hh);
      ctx.lineTo(cx, ridgeY + hh * 0.25);
      ctx.lineTo(cx - hw * 0.3, ridgeY - hh * 0.25);
      ctx.closePath();
      ctx.fillStyle = leftRoofC;
      ctx.fill();

      ctx.beginPath();
      ctx.moveTo(cx, yTop + hh);
      ctx.lineTo(cx + hw, yTop);
      ctx.lineTo(cx + hw * 0.3, ridgeY - hh * 0.25);
      ctx.lineTo(cx, ridgeY + hh * 0.25);
      ctx.closePath();
      ctx.fillStyle = rightRoofC;
      ctx.fill();
    }

    function drawBadge(cx, cy, text, borderColor = '#94A3B8', textColor = '#0F172A') {
      ctx.font = 'bold 10px "Noto Sans KR", sans-serif';
      const tw = ctx.measureText(text).width + 10;
      ctx.fillStyle = 'rgba(255, 255, 255, 0.94)';
      ctx.beginPath();
      ctx.roundRect(cx - tw / 2, cy - 14, tw, 15, 5);
      ctx.fill();
      ctx.strokeStyle = borderColor;
      ctx.lineWidth = 1.3;
      ctx.stroke();
      ctx.fillStyle = textColor;
      ctx.textAlign = 'center';
      ctx.fillText(text, cx, cy - 3);
    }

    function drawCentralClockTower(cx, cy, tw, th) {
      ctx.beginPath();
      ctx.ellipse(cx, cy, tw * 0.56, th * 0.56, 0, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(217, 119, 6, 0.65)';
      ctx.lineWidth = 2;
      ctx.stroke();

      drawBox(cx, cy + 3, tw * 0.92, th * 0.92, 7, '#FFFFFF', '#E2E8F0', '#CBD5E1');
      drawBox(cx, cy - 4, tw * 0.62, th * 0.62, 26, '#F59E0B', '#D97706', '#B45309', 'rgba(255,251,235,0.9)');
      drawBox(cx, cy - 30, tw * 0.42, th * 0.42, 26, '#FBBF24', '#D97706', '#92400E');

      [-5, 5].forEach((offsetX, i) => {
        const dialY = cy - 43;
        ctx.beginPath();
        ctx.arc(cx + offsetX, dialY, 4.8, 0, Math.PI * 2);
        ctx.fillStyle = '#FFFFFF';
        ctx.fill();
        ctx.strokeStyle = '#78350F';
        ctx.lineWidth = 1.2;
        ctx.stroke();

        const ang = (tick * 0.04 + i) % (Math.PI * 2);
        ctx.beginPath();
        ctx.moveTo(cx + offsetX, dialY);
        ctx.lineTo(cx + offsetX + Math.cos(ang) * 3.3, dialY + Math.sin(ang) * 3.3);
        ctx.strokeStyle = '#0F172A';
        ctx.lineWidth = 1.1;
        ctx.stroke();
      });

      const baseY = cy - 56;
      const topY = cy - 78;
      ctx.beginPath();
      ctx.moveTo(cx, topY);
      ctx.lineTo(cx - tw * 0.20, baseY);
      ctx.lineTo(cx, baseY + th * 0.18);
      ctx.closePath();
      ctx.fillStyle = '#14B8A6';
      ctx.fill();

      ctx.beginPath();
      ctx.moveTo(cx, topY);
      ctx.lineTo(cx + tw * 0.20, baseY);
      ctx.lineTo(cx, baseY + th * 0.18);
      ctx.closePath();
      ctx.fillStyle = '#0F766E';
      ctx.fill();

      ctx.beginPath();
      ctx.arc(cx, topY - 2, 2.5, 0, Math.PI * 2);
      ctx.fillStyle = '#F59E0B';
      ctx.fill();
    }

    function render() {
      tick++;
      const L = getLayout();
      ctx.clearRect(0, 0, L.W, L.H);

      const view = DATA.mapView;
      const cong = DATA.metrics.transport.congestion;
      const blackout = DATA.metrics.power.blackout;
      const evZone = DATA.lastEvent ? DATA.lastEvent.target_zone : null;

      for (let r = 0; r < GRID_N; r++) {
        for (let c = 0; c < GRID_N; c++) {
          const cell = DATA.blocks[r][c];
          const { x, y } = toIso(r, c, L);
          const isHover = hoverTile && hoverTile.r === r && hoverTile.c === c;

          if (cell.kind === 'road') {
            let roadColor = '#64748B';
            if (view === 'traffic') {
              roadColor = cong > 65 ? '#EF4444' : (cong > 45 ? '#F59E0B' : '#10B981');
            }
            drawDiamond(x, y, L.tw, L.th, roadColor, isHover ? '#0284C7' : roadColor, isHover ? 2.2 : 0.6);

            const isInter = (r === 3 || r === 4 || r === 10 || r === 11) && (c === 3 || c === 4 || c === 10 || c === 11);
            if (!isInter) {
              ctx.strokeStyle = 'rgba(255, 255, 255, 0.72)';
              ctx.setLineDash([3, 4]);
              ctx.lineWidth = 1;
              ctx.beginPath();
              if (r === 3 || r === 4 || r === 10 || r === 11) {
                const p1 = toIso(r, c - 0.4, L);
                const p2 = toIso(r, c + 0.4, L);
                ctx.moveTo(p1.x, p1.y);
                ctx.lineTo(p2.x, p2.y);
              } else {
                const p1 = toIso(r - 0.4, c, L);
                const p2 = toIso(r + 0.4, c, L);
                ctx.moveTo(p1.x, p1.y);
                ctx.lineTo(p2.x, p2.y);
              }
              ctx.stroke();
              ctx.setLineDash([]);
            } else {
              ctx.fillStyle = 'rgba(255, 255, 255, 0.45)';
              ctx.fillRect(x - 4, y - 1.5, 8, 3);
            }
            continue;
          }

          let pad = ZONE_PAD[cell.kind] || { fill: '#F1F5F9', stroke: '#94A3B8' };
          if (view === 'utilities') {
            pad = (cell.kind === 'power_plant') ? { fill: '#FEF08A', stroke: '#CA8A04' }
                : (cell.kind === 'water_plant') ? { fill: '#A5F3FC', stroke: '#0891B2' }
                : { fill: '#F1F5F9', stroke: '#CBD5E1' };
          } else if (view === 'civic') {
            pad = ['hospital', 'safety_hq', 'campus'].includes(cell.kind)
                ? { fill: '#FCE7F3', stroke: '#E11D48' }
                : { fill: '#F1F5F9', stroke: '#CBD5E1' };
          } else if (view === 'env') {
            pad = (cell.kind === 'ind') ? { fill: '#FECACA', stroke: '#DC2626' }
                : (cell.kind === 'park') ? { fill: '#BBF7D0', stroke: '#16A34A' }
                : { fill: '#F1F5F9', stroke: '#CBD5E1' };
          }

          let strokeC = isHover ? '#0F172A' : pad.stroke;
          let strokeW = isHover ? 2.4 : 1.25;
          if (evZone && cell.kind === evZone && (tick % 40 < 22)) {
            strokeC = '#E11D48';
            strokeW = 2.6;
          }

          drawDiamond(x, y, L.tw, L.th, '#E2E8F0', 'rgba(148,163,184,0.65)', 0.8);
          drawDiamond(x, y, L.tw * 0.88, L.th * 0.88, pad.fill, strokeC, strokeW);
        }
      }

      // 광폭 4차선 도로 황색 중앙선
      ctx.strokeStyle = '#FACC15';
      ctx.lineWidth = 2.0;
      [3.5, 10.5].forEach((midLane) => {
        let s1 = toIso(midLane, -0.4, L);
        let e1 = toIso(midLane, GRID_N - 0.6, L);
        ctx.beginPath(); ctx.moveTo(s1.x, s1.y); ctx.lineTo(e1.x, e1.y); ctx.stroke();

        let s2 = toIso(-0.4, midLane, L);
        let e2 = toIso(GRID_N - 0.6, midLane, L);
        ctx.beginPath(); ctx.moveTo(s2.x, s2.y); ctx.lineTo(e2.x, e2.y); ctx.stroke();
      });

      const winLit = blackout ? 'rgba(100,116,139,0.35)' : 'rgba(255, 255, 255, 0.82)';

      for (let r = 0; r < GRID_N; r++) {
        for (let c = 0; c < GRID_N; c++) {
          const cell = DATA.blocks[r][c];
          if (cell.kind === 'road') continue;
          const { x, y } = toIso(r, c, L);

          if (cell.kind === 'clocktower') {
            drawCentralClockTower(x, y, L.tw, L.th);
          }
          else if (cell.kind === 'plaza') {
            drawBox(x, y, L.tw * 0.56, L.th * 0.56, 4, '#38BDF8', '#0284C7', '#0369A1');
            const jet = 3 + Math.sin(tick * 0.12 + r + c) * 2;
            ctx.beginPath();
            ctx.arc(x, y - 5 - jet, 2.6, 0, Math.PI * 2);
            ctx.fillStyle = '#0284C7';
            ctx.fill();
          }
          else if (cell.kind === 'park') {
            ctx.beginPath();
            ctx.ellipse(x + 3, y + 1, L.tw * 0.18, L.th * 0.18, 0, 0, Math.PI * 2);
            ctx.fillStyle = '#38BDF8';
            ctx.fill();
            [[-7, -3, 6.5, '#22C55E'], [4, -6, 7.5, '#16A34A'], [-1, -9, 5.8, '#15803D']].forEach(([dx, dy, rad, col]) => {
              ctx.beginPath();
              ctx.arc(x + dx, y + dy, rad, 0, Math.PI * 2);
              ctx.fillStyle = col;
              ctx.fill();
            });
          }
          else if (cell.kind === 'res') {
            const bh = 9 + cell.lv * 8;
            drawBox(x, y, L.tw * 0.58, L.th * 0.58, bh, '#FFFFFF', '#F1F5F9', '#CBD5E1', 'rgba(56,189,248,0.45)');
            drawPitchedRoof(x, y, L.tw * 0.62, L.th * 0.62, bh, 8, '#EF4444', '#B91C1C');
          }
          else if (cell.kind === 'com') {
            const bh = 14 + cell.lv * 10;
            drawBox(x, y, L.tw * 0.64, L.th * 0.64, bh, '#7DD3FC', '#0284C7', '#0369A1', winLit);
            drawBox(x, y - bh, L.tw * 0.44, L.th * 0.44, 5, '#F472B6', '#EC4899', '#BE185D');
          }
          else if (cell.kind === 'off') {
            const bh = 22 + cell.lv * 13;
            drawBox(x, y, L.tw * 0.60, L.th * 0.60, bh, '#A5B4FC', '#4F46E5', '#3730A3', winLit);
            drawBox(x, y - bh, L.tw * 0.36, L.th * 0.36, 7, '#C7D2FE', '#6366F1', '#4338CA');
            ctx.beginPath();
            ctx.moveTo(x, y - bh - 7);
            ctx.lineTo(x, y - bh - 18);
            ctx.strokeStyle = '#4338CA';
            ctx.lineWidth = 1.5;
            ctx.stroke();
          }
          else if (cell.kind === 'ind') {
            const bh = 12 + cell.lv * 6;
            drawBox(x, y, L.tw * 0.68, L.th * 0.68, bh, '#FDBA74', '#EA580C', '#C2410C');
            drawBox(x - 5, y - bh, 5, 3, 10, '#64748B', '#475569', '#334155');
            drawBox(x + 5, y - bh, 5, 3, 8, '#64748B', '#475569', '#334155');
            const sy = y - bh - 12 - ((tick * 0.35 + r * 5) % 13);
            ctx.beginPath();
            ctx.arc(x - 5, sy, 3.2, 0, Math.PI * 2);
            ctx.fillStyle = 'rgba(100, 116, 139, 0.42)';
            ctx.fill();
          }
          else if (cell.kind === 'power_plant') {
            drawBox(x, y, L.tw * 0.72, L.th * 0.72, 16, '#FDE047', '#CA8A04', '#A16207');
            drawBox(x - 4, y - 16, L.tw * 0.35, L.th * 0.35, 13, '#FEF08A', '#EAB308', '#A16207');
            if (DATA.showLabels) drawBadge(x, y - 34, '⚡ 발전소', '#CA8A04', '#854D0E');
          }
          else if (cell.kind === 'water_plant') {
            drawBox(x, y, L.tw * 0.72, L.th * 0.72, 12, '#67E8F9', '#0891B2', '#0E7490');
            ctx.beginPath();
            ctx.ellipse(x, y - 13, L.tw * 0.22, L.th * 0.22, 0, 0, Math.PI * 2);
            ctx.fillStyle = '#0284C7';
            ctx.fill();
            if (DATA.showLabels) drawBadge(x, y - 24, '💧 정수장', '#0891B2', '#155E75');
          }
          else if (cell.kind === 'hospital') {
            drawBox(x, y, L.tw * 0.66, L.th * 0.66, 26, '#FFFFFF', '#F1F5F9', '#CBD5E1', 'rgba(56,189,248,0.45)');
            ctx.fillStyle = '#EF4444';
            ctx.fillRect(x - 4, y - 28, 8, 2.6);
            ctx.fillRect(x - 1.3, y - 30.7, 2.6, 8);
            if (DATA.showLabels) drawBadge(x, y - 36, '🏥 종합병원', '#E11D48', '#9F1239');
          }
          else if (cell.kind === 'safety_hq') {
            drawBox(x, y, L.tw * 0.66, L.th * 0.66, 22, '#FBBF24', '#1D4ED8', '#1E3A8A', winLit);
            ctx.beginPath();
            ctx.arc(x, y - 25, 3, 0, Math.PI * 2);
            ctx.fillStyle = (tick % 24 < 12) ? '#EF4444' : '#3B82F6';
            ctx.fill();
            if (DATA.showLabels) drawBadge(x, y - 32, '🛡️ 안전본부', '#D97706', '#92400E');
          }
          else if (cell.kind === 'campus') {
            drawBox(x, y, L.tw * 0.70, L.th * 0.70, 18, '#818CF8', '#4338CA', '#312E81', winLit);
            ctx.beginPath();
            ctx.arc(x, y - 19, 6, Math.PI, 0);
            ctx.fillStyle = '#10B981';
            ctx.fill();
            if (DATA.showLabels) drawBadge(x, y - 30, '🎓 대학·R&D', '#4F46E5', '#312E81');
          }
        }
      }

      if (DATA.showLabels) {
        const zoneAnchors = [
          [1, 13, '🏭 공업특구', '#EA580C'],
          [6, 6,  '🛍️ 도심상업', '#0284C7'],
          [9, 5,  '🏢 업무·R&D', '#4F46E5'],
          [1, 8,  '🏘️ 북부주거', '#E11D48'],
          [13, 8, '🏘️ 남부주거', '#E11D48'],
        ];
        zoneAnchors.forEach(([zr, zc, label, col]) => {
          const p = toIso(zr, zc, L);
          drawBadge(p.x, p.y - 44, label, col, '#0F172A');
        });
      }

      const ct = toIso(MID, MID, L);
      drawBadge(ct.x, ct.y - 84, '🕰️ 효원시 중앙 시계탑 (중심 고정)', '#D97706', '#92400E');

      cars.forEach((car) => {
        car.pos = (car.pos + car.speed * car.dir + GRID_N) % GRID_N;
        const r = car.horiz ? car.lane : car.pos;
        const c = car.horiz ? car.pos : car.lane;
        const { x, y } = toIso(r, c, L);

        ctx.beginPath();
        ctx.ellipse(x, y - 1.8, 3.4, 2.2, 0, 0, Math.PI * 2);
        ctx.fillStyle = car.color;
        ctx.fill();
        ctx.strokeStyle = '#0F172A';
        ctx.lineWidth = 0.7;
        ctx.stroke();
      });

      requestAnimationFrame(render);
    }
    requestAnimationFrame(render);

    const INFO_MAP = {
      clocktower: ['🕰️ 효원시 중앙 시계탑', '도심 중심점 (고정 랜드마크)', '알론소 입찰지대 기준점(d=0) · 시민 광장 및 상권 중심'],
      plaza:      ['⛲ 시계탑 중앙 분수광장', '중앙 광장 구역 (고정)', '시민 휴식처 및 문화축제 개최 공간'],
      road:       ['🛣️ 왕복 4차선 광폭 간선대로', '② 교통 시스템 인프라', `현재 도로 혼잡도 ${DATA.metrics.transport.congestion}% · 통근 ${DATA.metrics.transport.commute_min}분`],
      com:        ['🛍️ 도심 상업 타워', '상업 지구 (Commercial)', '쇼핑몰·음식점·서비스업 밀집 구역'],
      off:        ['🏢 첨단 업무·R&D 빌딩', '업무·연구 지구 (Office & R&D)', '기업 본사 및 지식산업 오피스 구역'],
      res:        ['🏘️ 효원 주거 단지', '주거 지구 (Residential)', '테라코타 지붕 아파트 및 정주 생활권'],
      ind:        ['🏭 스마트 공업·물류 단지', '공업 지구 (Industrial)', '지역 GDP 생산 거점 · 환경오염 관리 필요'],
      park:       ['🌳 도시 생태공원·녹지', '녹지 구역 (Green Zone)', `대기 정화 및 녹지 비율(${DATA.metrics.environment.green_ratio}%) 기여`],
      power_plant:['⚡ 효원 복합 발전·변전소', '⑥ 전력 시스템 핵심 거점', `발전 ${DATA.metrics.power.supply} / 수요 ${DATA.metrics.power.demand} (안정성 ${DATA.metrics.power.stability}%)`],
      water_plant:['💧 효원 정수·하수처리장', '⑦ 상하수도 핵심 거점', `상수공급 ${DATA.metrics.water.supply} · 하수처리율 ${DATA.metrics.water.treatment_rate}%`],
      hospital:   ['🏥 효원 권역 종합병원', '③ 의료 시스템 핵심 거점', `병상 가동률 ${DATA.metrics.healthcare.bed_usage}% · 의료 만족도 ${DATA.metrics.healthcare.satisfaction}%`],
      safety_hq:  ['🛡️ 치안·소방 통합안전본부', '④ 치안·안전 핵심 거점', `범죄율 ${DATA.metrics.safety.crime_rate} · 평균 출동 ${DATA.metrics.safety.dispatch_min}분`],
      campus:     ['🎓 효원대학교·산학연구단지', '⑤ 교육·연구 핵심 거점', `교육수준 ${DATA.metrics.education.edu_level}점 · 총요소생산성 A 견인`],
    };

    canvas.addEventListener('mousemove', (e) => {
      const rect = canvas.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      const L = getLayout();

      const dx = mx - L.ox;
      const dy = my - L.oy;
      const c = Math.round((dx / (L.tw / 2) + dy / (L.th / 2)) / 2);
      const r = Math.round((dy / (L.th / 2) - dx / (L.tw / 2)) / 2);

      const tip = document.getElementById('tooltip');
      if (r >= 0 && r < GRID_N && c >= 0 && c < GRID_N) {
        hoverTile = { r, c };
        const cell = DATA.blocks[r][c];
        const info = INFO_MAP[cell.kind] || ['도시 구역', '일반', ''];
        const r0 = Math.max(50, Math.round(115 + DATA.budgets.transport * 1.1 + DATA.budgets.economy * 0.8 - DATA.metrics.environment.air_pollution * 0.65));
        const localRent = Math.max(15, Math.round(r0 - cell.dist * 7.5));

        document.getElementById('ttTitle').textContent = cell.lv > 0 && ['res','com','off','ind'].includes(cell.kind)
          ? `${info[0]} (${cell.lv}단계)` : info[0];
        document.getElementById('ttZone').textContent = `${info[1]} | 시계탑 거리 d=${cell.dist} · 지대 R=${localRent}`;
        document.getElementById('ttDesc').textContent = info[2];

        tip.style.left = `${Math.min(L.W - 245, mx + 15)}px`;
        tip.style.top = `${Math.max(12, my - 12)}px`;
        tip.style.display = 'block';
      } else {
        hoverTile = null;
        tip.style.display = 'none';
      }
    });

    canvas.addEventListener('mouseleave', () => {
      hoverTile = null;
      document.getElementById('tooltip').style.display = 'none';
    });
  </script>
</body>
</html>
"""


def build_isometric_map_html(sim: dict) -> str:
    payload = {
        "year": sim["year"],
        "turn": sim["turn"],
        "mapView": sim["map_view"],
        "showLabels": sim["show_labels"],
        "blocks": sim["map_blocks"],
        "metrics": sim["sys_metrics"],
        "budgets": sim["budgets"],
        "gdp": sim["gdp"],
        "happiness": sim["happiness"],
        "lastEvent": sim["last_event"],
    }
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    return (
        MAP_HTML_TEMPLATE.replace("__DATA_JSON__", data_json)
        .replace("__YEAR__", str(sim["year"]))
        .replace("__TURN__", str(sim["turn"]))
        .replace("__GDP__", f"{sim['gdp']:.2f}")
    )


# =====================================================================
# 6. 좌측 사이드바 컨트롤러
# =====================================================================
sim = st.session_state.sim

with st.sidebar:
    sidebar_header = (
        '<div style="text-align:center; padding-bottom:6px;">'
        '<span style="background:#ECFDF5; border:1px solid #10B981; '
        'color:#047857; font-size:10px; font-weight:800; padding:2px 9px; border-radius:999px;">'
        "● 8-SYSTEM AUTONOMOUS ENGINE</span>"
        '<h2 style="margin:6px 0 2px 0; color:#0F172A; font-weight:800; font-size:21px;">효원시 운영 시뮬레이터</h2>'
        f'<div style="font-size:12px; color:#475569;">현재: <b style="color:#0F172A;">{sim["year"]}년 ({sim["turn"]}년차)</b> '
        f'| Gini: <b style="color:#0284C7;">{sim["gini"]:.3f}</b></div></div>'
    )
    st.markdown(sidebar_header, unsafe_allow_html=True)

    c_btn1, c_btn2 = st.columns([2, 1])
    with c_btn1:
        if st.button("⏩ NEXT TURN [1년 진행]", use_container_width=True, type="primary"):
            advance_turn(is_auto=False)
            st.rerun()
    with c_btn2:
        if st.button("🔄 초기화", use_container_width=True):
            st.session_state.sim = create_initial_state()
            st.rerun()

    st.markdown("---")
    st.markdown("##### 🤖 자율 시뮬레이션 & 돌발 이벤트")

    sim["auto_run"] = st.toggle("랜덤 자율 시뮬레이션 자동 실행", value=sim["auto_run"])
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        sim["auto_interval"] = st.slider("진행 주기(초)", 1.0, 8.0, float(sim["auto_interval"]), 0.5)
    with col_a2:
        sim["event_prob"] = st.slider("돌발 확률(%)", 0, 100, int(sim["event_prob"]), 5)

    sim["auto_policy_drift"] = st.checkbox(
        "🎲 AI 의회 자율 예산·세율 미세 변동",
        value=sim["auto_policy_drift"],
        help="켜두면 자동 진행 시 도시 병목과 랜덤 성향에 따라 예산·세율이 스스로 조정됩니다.",
    )

    if st.button("⚡ 돌발 이벤트 지금 즉시 발생!", use_container_width=True):
        trigger_sudden_event(sim, forced=True)
        st.rerun()

    st.markdown("---")
    st.markdown("##### ⚖️ 조세 정책 (래퍼 곡선 & 지니계수)")
    t_col1, t_col2 = st.columns(2)
    with t_col1:
        sim["income_tax"] = st.slider("소득세율(%)", 5, 45, int(sim["income_tax"]))
    with t_col2:
        sim["corp_tax"] = st.slider("법인세율(%)", 8, 40, int(sim["corp_tax"]))

    st.markdown("---")
    total_alloc = sum(sim["budgets"].values())
    st.markdown(f"##### 🏛️ 8대 운영 시스템 예산 (`합계: {total_alloc}억`)")

    for s in SYSTEM_DEFS:
        sid = s["id"]
        cur_val = int(sim["budgets"][sid])
        tag = "확대" if cur_val >= 28 else ("표준" if cur_val >= 15 else "긴축")
        sim["budgets"][sid] = st.slider(
            f"{s['icon']} {s['num']} {s['name']} [{cur_val}억·{tag}]",
            min_value=5,
            max_value=45,
            value=cur_val,
            key=f"slider_{sid}_{sim['turn']}" if sim["auto_run"] else f"slider_{sid}",
        )


# =====================================================================
# 7. 메인 상단 5대 KPI 바 & 돌발 이벤트 속보 배너
# =====================================================================
m = sim["sys_metrics"]
util_score = int(round((m["power"]["stability"] + m["water"]["treatment_rate"]) / 2))
pol = m["environment"]["air_pollution"]

kpi_cols = st.columns(5)

pop_sign = "+" if sim["pop_growth"] >= 0 else ""
pop_color = "#059669" if sim["pop_growth"] >= 0 else "#E11D48"
kpi_cols[0].markdown(
    f'<div class="kpi-card">'
    f'<div class="kpi-header"><span>👥 인구</span><span style="color:{pop_color};font-family:monospace;">({pop_sign}{sim["pop_growth"]}%)</span></div>'
    f'<div class="kpi-value" style="color:#0284C7;">{sim["population"]:,}</div>'
    f'<div class="kpi-bar-bg"><div class="kpi-bar-fill" style="width:{min(100, int(sim["population"]/2800))}%;background:#0284C7;"></div></div>'
    f"</div>",
    unsafe_allow_html=True,
)

b_sign = "+" if sim["budget_delta"] >= 0 else ""
b_delta_col = "#059669" if sim["budget_delta"] >= 0 else "#E11D48"
b_val_col = "#059669" if sim["budget"] >= 400 else ("#D97706" if sim["budget"] >= 0 else "#E11D48")
kpi_cols[1].markdown(
    f'<div class="kpi-card">'
    f'<div class="kpi-header"><span>💰 재정 (수지)</span><span style="color:{b_delta_col};font-family:monospace;">({b_sign}{sim["budget_delta"]}억)</span></div>'
    f'<div class="kpi-value" style="color:{b_val_col};">{sim["budget"]:,}억</div>'
    f'<div class="kpi-bar-bg"><div class="kpi-bar-fill" style="width:{max(6, min(100, int(sim["budget"]/15)))}%;background:{b_val_col};"></div></div>'
    f"</div>",
    unsafe_allow_html=True,
)

h_status = "매우만족" if sim["happiness"] >= 75 else ("양호" if sim["happiness"] >= 58 else "주의")
kpi_cols[2].markdown(
    f'<div class="kpi-card">'
    f'<div class="kpi-header"><span>😊 시민 행복도</span><span style="color:#B45309;">({h_status})</span></div>'
    f'<div class="kpi-value" style="color:#D97706;">{sim["happiness"]}%</div>'
    f'<div class="kpi-bar-bg"><div class="kpi-bar-fill" style="width:{sim["happiness"]}%;background:#F59E0B;"></div></div>'
    f"</div>",
    unsafe_allow_html=True,
)

if m["power"]["blackout"] or m["water"]["outage"]:
    u_status = "정전경보!" if m["power"]["blackout"] else "단수경보!"
    u_col = "#E11D48"
else:
    u_status = "안정" if util_score >= 85 else "보통"
    u_col = "#059669"
kpi_cols[3].markdown(
    f'<div class="kpi-card">'
    f'<div class="kpi-header"><span>⚡💧 전력/수도 안정성</span><span style="color:{u_col};">({u_status})</span></div>'
    f'<div class="kpi-value" style="color:{u_col};">{util_score}%</div>'
    f'<div class="kpi-bar-bg"><div class="kpi-bar-fill" style="width:{util_score}%;background:{u_col};"></div></div>'
    f"</div>",
    unsafe_allow_html=True,
)

if pol <= 38:
    p_status, p_col = "쾌적", "#059669"
elif pol <= 62:
    p_status, p_col = "보통", "#D97706"
else:
    p_status, p_col = "오염위험", "#E11D48"
kpi_cols[4].markdown(
    f'<div class="kpi-card">'
    f'<div class="kpi-header"><span>🌿 환경오염도</span><span style="color:{p_col};">({p_status})</span></div>'
    f'<div class="kpi-value" style="color:{p_col};">{pol}%</div>'
    f'<div class="kpi-bar-bg"><div class="kpi-bar-fill" style="width:{pol}%;background:{p_col};"></div></div>'
    f"</div>",
    unsafe_allow_html=True,
)

st.write("")

if sim["last_event"]:
    ev = sim["last_event"]
    cls_map = {"danger": "event-danger", "good": "event-good", "warn": "event-warn"}
    badge_label = (
        "🚨 긴급 재난·위기 속보"
        if ev["type"] == "danger"
        else ("🎉 도시 호재 속보" if ev["type"] == "good" else "⚠️ 도시 운영 주의보")
    )
    badge_col = "#BE123C" if ev["type"] == "danger" else ("#047857" if ev["type"] == "good" else "#B45309")
    st.markdown(
        f'<div class="event-banner {cls_map.get(ev["type"], "event-warn")}">'
        f"<div>"
        f'<div style="font-size:11px; font-weight:800; color:{badge_col}; letter-spacing:0.5px;">{badge_label} ({ev["year"]}년 발생)</div>'
        f'<div style="font-size:17px; font-weight:800; color:#0F172A; margin-top:2px;">{ev["title"]}</div>'
        f'<div style="font-size:12.5px; color:#334155; margin-top:3px;">{ev["desc"]}</div>'
        f"</div>"
        f'<div style="background:#FFFFFF; border:1px solid #CBD5E1; padding:8px 14px; border-radius:10px; font-family:monospace; font-size:12px; font-weight:700; color:#0369A1; white-space:nowrap;">'
        f'{ev["impact_str"]}</div></div>',
        unsafe_allow_html=True,
    )

# =====================================================================
# 8. 중앙 2.5D 아이소메트릭 맵 툴바 및 렌더링
# =====================================================================
toolbar_c1, toolbar_c2, toolbar_c3 = st.columns([2.8, 3.8, 1.4])
with toolbar_c1:
    auto_badge = "🟢 자율 시뮬레이션 실행 중" if sim["auto_run"] else "⚪ 수동 제어 모드"
    st.markdown(f"#### 🏙️ 효원시 2.5D 맵 (`{auto_badge}`)")
with toolbar_c2:
    view_options = {
        "default": "기본 구역 뷰",
        "traffic": "교통·광폭도로 혼잡",
        "utilities": "전력·상하수도 거점",
        "civic": "치안·의료·교육 거점",
        "env": "환경·오염·녹지",
    }
    selected_view = st.radio(
        "맵 뷰 모드",
        options=list(view_options.keys()),
        format_func=lambda k: view_options[k],
        index=list(view_options.keys()).index(sim["map_view"]),
        horizontal=True,
        label_visibility="collapsed",
    )
    sim["map_view"] = selected_view
with toolbar_c3:
    sim["show_labels"] = st.checkbox("🏷️ 구역·건물 라벨 표시", value=sim["show_labels"])

components.html(build_isometric_map_html(sim), height=605, scrolling=False)

# =====================================================================
# 9. 하단 4대 분석 탭
# =====================================================================
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "① 도시 전경 & 8대 시스템 연동",
        "② 8대 시스템 상세 통계",
        "③ AI 보좌관 브리핑 & 돌발 이벤트 기록",
        "④ 10년 미래 시나리오 비교",
    ]
)

with tab1:
    col_l, col_r = st.columns([2, 1])
    with col_l:
        sys_names = {s["id"]: f"{s['num']} {s['name']} ({s['icon']})" for s in SYSTEM_DEFS}
        chosen_sys = st.selectbox(
            "상호작용을 확인할 시스템을 선택하세요",
            options=list(sys_names.keys()),
            format_func=lambda k: sys_names[k],
            index=list(sys_names.keys()).index(sim["selected_sys"]),
        )
        sim["selected_sys"] = chosen_sys

        c_grid1, c_grid2 = st.columns(2)
        for idx, (target, direction, color_hex, desc) in enumerate(COUPLING_MATRIX[chosen_sys]):
            target_col = c_grid1 if idx % 2 == 0 else c_grid2
            target_col.markdown(
                f'<div class="sub-card">'
                f'<div style="display:flex;justify-content:space-between;font-weight:700;font-size:13px;">'
                f'<span style="color:#0F172A;">{target}</span>'
                f'<span style="color:{color_hex};font-size:11.5px;">{direction}</span></div>'
                f'<div style="font-size:12px;color:#334155;margin-top:5px;line-height:1.5;">{desc}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )

    with col_r:
        alonso_r0 = max(50, round(115 + sim["budgets"]["transport"] * 1.1 + sim["budgets"]["economy"] * 0.8 - pol * 0.65))
        alonso_k = round(1.2 + sim["budgets"]["transport"] * 0.04, 2)
        gini_note = "갈등 임계(0.40) 초과!" if sim["gini"] > 0.40 else "안정 범위 유지"
        gini_col = "#E11D48" if sim["gini"] > 0.40 else "#059669"

        st.markdown(
            f'<div class="panel-box">'
            f'<div style="font-weight:800;color:#B45309;font-size:14px;margin-bottom:10px;">📐 실시간 5대 도시·거시경제 공식 현황</div>'
            f'<div style="font-size:12.5px;line-height:1.85;color:#1E293B;">'
            f'• <b>콥-더글라스 생산함수:</b> A = <code>{sim["tfp_a"]:.3f}</code>, GDP = <code>{sim["gdp"]:.2f}조</code> ({sim["gdp_growth"]:+.2f}%)<br/>'
            f'• <b>래퍼 곡선·재정승수:</b> 소득세 <code>{sim["income_tax"]}%</code> · 법인세 <code>{sim["corp_tax"]}%</code> (수지 <code>{sim["budget_delta"]:+d}억</code>)<br/>'
            f'• <b>오쿤·필립스 곡선:</b> 실업률 <code>{sim["unemployment"]}%</code> · 물가상승률 <code>{sim["inflation"]}%</code><br/>'
            f'• <b>알론소 입찰지대 R(0):</b> 시계탑 도심 지가 <code>{alonso_r0}.0</code> (접근계수 k=<code>{alonso_k}</code>)<br/>'
            f'• <b>지니계수(형평성):</b> <code>{sim["gini"]:.3f}</code> <span style="color:{gini_col};font-weight:700;">({gini_note})</span>'
            f"</div></div>",
            unsafe_allow_html=True,
        )

with tab2:
    t2_left, t2_right = st.columns([1.6, 1.2])
    with t2_left:
        rows = [
            {
                "시스템": "① 경제 시스템",
                "예산": f"{sim['budgets']['economy']}억",
                "핵심 지표 1": f"GDP {sim['gdp']:.2f}조",
                "핵심 지표 2": f"실업률 {sim['unemployment']}%",
                "핵심 지표 3": f"평균소득 {sim['avg_income']:,}만",
                "상태": "🟢 성장" if sim["gdp_growth"] >= 1.5 else "🟡 둔화",
            },
            {
                "시스템": "② 교통 시스템",
                "예산": f"{sim['budgets']['transport']}억",
                "핵심 지표 1": f"통근 {m['transport']['commute_min']}분",
                "핵심 지표 2": f"혼잡도 {m['transport']['congestion']}%",
                "핵심 지표 3": f"대중교통 {m['transport']['transit_rate']}%",
                "상태": "🟢 원활" if m["transport"]["congestion"] < 65 else "🔴 정체",
            },
            {
                "시스템": "③ 의료 시스템",
                "예산": f"{sim['budgets']['healthcare']}억",
                "핵심 지표 1": f"접근성 {m['healthcare']['access']}%",
                "핵심 지표 2": f"병상가동 {m['healthcare']['bed_usage']}%",
                "핵심 지표 3": f"만족도 {m['healthcare']['satisfaction']}%",
                "상태": "🟢 충분" if m["healthcare"]["bed_usage"] < 90 else "🔴 포화",
            },
            {
                "시스템": "④ 치안 및 안전",
                "예산": f"{sim['budgets']['safety']}억",
                "핵심 지표 1": f"범죄율 {m['safety']['crime_rate']}",
                "핵심 지표 2": f"화재피해 {m['safety']['fire_damage']}억",
                "핵심 지표 3": f"출동 {m['safety']['dispatch_min']}분",
                "상태": "🟢 안전" if m["safety"]["crime_rate"] < 3.5 else "🔴 경계",
            },
            {
                "시스템": "⑤ 교육 및 연구",
                "예산": f"{sim['budgets']['education']}억",
                "핵심 지표 1": f"접근성 {m['education']['access']}%",
                "핵심 지표 2": f"과밀도 {m['education']['crowding']}%",
                "핵심 지표 3": f"교육수준 {m['education']['edu_level']}점",
                "상태": "🟢 양호" if m["education"]["crowding"] < 75 else "🟡 과밀",
            },
            {
                "시스템": "⑥ 전력 시스템",
                "예산": f"{sim['budgets']['power']}억",
                "핵심 지표 1": f"발전 {m['power']['supply']}",
                "핵심 지표 2": f"수요 {m['power']['demand']}",
                "핵심 지표 3": f"안정성 {m['power']['stability']}%",
                "상태": "🔴 정전경보" if m["power"]["blackout"] else "🟢 안정",
            },
            {
                "시스템": "⑦ 상하수도 시스템",
                "예산": f"{sim['budgets']['water']}억",
                "핵심 지표 1": f"공급 {m['water']['supply']}",
                "핵심 지표 2": f"소비 {m['water']['demand']}",
                "핵심 지표 3": f"하수처리 {m['water']['treatment_rate']}%",
                "상태": "🔴 단수경보" if m["water"]["outage"] else "🟢 정상",
            },
            {
                "시스템": "⑧ 환경 및 폐기물",
                "예산": f"{sim['budgets']['environment']}억",
                "핵심 지표 1": f"폐기물 {m['environment']['waste_rate']}%",
                "핵심 지표 2": f"대기오염 {m['environment']['air_pollution']}%",
                "핵심 지표 3": f"녹지 {m['environment']['green_ratio']}%",
                "상태": "🟢 쾌적" if m["environment"]["air_pollution"] < 60 else "🔴 오염주의",
            },
        ]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with t2_right:
        hist_df = pd.DataFrame(sim["history"]).set_index("year")
        st.markdown("**📈 연도별 GDP(조원) & 시민 행복도(%) 추이**")
        st.line_chart(hist_df[["gdp", "happiness"]], height=260)

with tab3:
    t3_left, t3_right = st.columns([1.3, 1.3])
    with t3_left:
        st.markdown("##### 🤖 AI 수석 보좌관 병목 진단 & 원클릭 예산 프리셋")
        alerts = []
        if m["power"]["blackout"] or m["power"]["stability"] < 82:
            alerts.append(("🔴 ⑥ 전력 시스템 과부하 위험", f"전력 수요({m['power']['demand']})가 발전량({m['power']['supply']})에 육박합니다. 정전 시 GDP가 9% 감소하므로 전력 예산을 증액하세요."))
        if m["water"]["outage"] or m["water"]["treatment_rate"] < 80:
            alerts.append(("🔴 ⑦ 상하수도 수급·하수처리 경고", f"하수처리율({m['water']['treatment_rate']}%) 방어를 위해 상하수도 및 환경 예산을 확충하세요."))
        if pol > 58:
            alerts.append(("🟡 ⑧ 대기오염 심화 및 지가 하락", f"대기오염도({pol}%)가 높아 도심 입찰지대와 행복도를 낮추고 있습니다."))
        if m["transport"]["congestion"] > 65:
            alerts.append(("🟡 ② 광폭 간선도로 정체 심화", f"혼잡도 {m['transport']['congestion']}%, 통근시간 {m['transport']['commute_min']}분입니다. 대중교통 투자가 시급합니다."))
        if not alerts:
            alerts.append(("🟢 8대 운영 시스템 균형 달성", f"현재 전력({m['power']['stability']}%), 하수처리({m['water']['treatment_rate']}%), 경제 성장(GDP {sim['gdp']:.2f}조)이 조화롭게 유지되고 있습니다."))

        for title, msg in alerts:
            st.markdown(
                f"<div class='sub-card'><b style='color:#0F172A;'>{title}</b><div style='font-size:12px;color:#334155;margin-top:4px;'>{msg}</div></div>",
                unsafe_allow_html=True,
            )

        p_c1, p_c2 = st.columns(2)
        with p_c1:
            if st.button("⚖️ 8대 시스템 균형 성장 프리셋", use_container_width=True):
                sim["budgets"] = {
                    "economy": 24, "transport": 22, "healthcare": 20, "safety": 20,
                    "education": 22, "power": 24, "water": 20, "environment": 22,
                }
                sim["income_tax"], sim["corp_tax"] = 18, 19
                st.rerun()
        with p_c2:
            if st.button("🌱 친환경·R&D 고도화 프리셋", use_container_width=True):
                sim["budgets"] = {
                    "economy": 22, "transport": 24, "healthcare": 21, "safety": 19,
                    "education": 27, "power": 25, "water": 22, "environment": 29,
                }
                sim["income_tax"], sim["corp_tax"] = 19, 18
                st.rerun()

    with t3_right:
        st.markdown("##### ⚡ 효원시 돌발 이벤트 타임라인 로그")
        for log in sim["event_logs"][:6]:
            tag_col = "#059669" if log["type"] == "good" else ("#E11D48" if log["type"] == "danger" else "#D97706")
            st.markdown(
                f'<div class="sub-card" style="border-left: 3.5px solid {tag_col};">'
                f'<div style="display:flex;justify-content:space-between;font-size:12.5px;font-weight:700;">'
                f'<span style="color:#0F172A;">[{log["year"]}년] {log["title"]}</span>'
                f'<span style="color:{tag_col};font-family:monospace;font-size:11px;">{log["impact_str"]}</span>'
                f"</div></div>",
                unsafe_allow_html=True,
            )

with tab4:
    scenarios = {
        "1. 기업·산업 부양 중심 고성장 시나리오": (0.36, -0.2, 2.4, "경제·전력·교통 투자를 극대화해 GDP와 일자리를 빠르게 늘리지만 환경오염 관리가 핵심 과제가 됩니다."),
        "2. 환경·상하수도·녹지 집중 친환경 시나리오": (0.16, 1.7, -2.6, "환경·상하수도·생태공원을 대폭 확충하여 대기오염을 낮추고 시민 정주 행복도를 끌어올립니다."),
        "3. 교육·R&D·의료·치안 균형 복지 시나리오": (0.28, 1.9, -0.7, "총요소생산성(A)과 사회안전망을 동시에 강화해 불평등(지니계수) 완화와 중장기 성장을 달성합니다."),
        "4. 광폭 교통망·스마트 전력 인프라 확충 시나리오": (0.24, 1.1, -0.9, "광역 급행 교통망과 전력 예비율을 선제 확보해 정전 리스크와 통근 병목을 해소합니다."),
    }
    chosen_sc = st.selectbox("비교할 10년 정책 시나리오를 선택하세요", list(scenarios.keys()))
    gdp_s, hap_s, pol_s, sc_desc = scenarios[chosen_sc]
    st.caption(sc_desc)

    proj_rows = []
    for y in range(11):
        proj_rows.append(
            {
                "연도": f"{sim['year'] + y}년",
                "예상 행복도(%)": max(20, min(98, round(sim["happiness"] + hap_s * y))),
                "예상 환경오염도(%)": max(10, min(95, round(pol + pol_s * y))),
                "예상 GDP(×10조 스케일)": round((sim["gdp"] + gdp_s * y) * 10, 1),
            }
        )
    proj_df = pd.DataFrame(proj_rows).set_index("연도")
    st.line_chart(proj_df, height=250)

# =====================================================================
# 10. 자율 시뮬레이션(Auto-Run) 자동 루프 트리거
# =====================================================================
if sim["auto_run"]:
    time.sleep(float(sim["auto_interval"]))
    advance_turn(is_auto=True)
    st.rerun()
