import json
import math
import random
import time
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# =====================================================================
# 1. 페이지 설정 및 밝아진 소프트 다크 테마 커스텀 CSS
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

html, body, [class*="css"] {
    font-family: 'Noto Sans KR', sans-serif;
    background-color: #22293A;
    color: #F1F5F9;
}
.stApp {
    background-color: #22293A;
    color: #F1F5F9;
}
header[data-testid="stHeader"] {
    background-color: rgba(34, 41, 58, 0.85) !important;
}
section[data-testid="stSidebar"] {
    background-color: #293246 !important;
    border-right: 1px solid #3D4A66;
}
.block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 2rem !important;
    max-width: 100% !important;
}

/* 상단 KPI 카드 */
.kpi-card {
    background: #2E384F;
    border: 1px solid #414F6E;
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.22);
}
.kpi-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
    font-weight: 600;
    color: #E2E8F0;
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
    background: #3E4B68;
    border-radius: 999px;
    margin-top: 8px;
    overflow: hidden;
}
.kpi-bar-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.4s ease;
}

/* 돌발 이벤트 배너 */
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
    background: linear-gradient(135deg, rgba(153, 27, 27, 0.60), rgba(46, 56, 79, 0.94));
    border: 1.5px solid #F43F5E;
}
.event-good {
    background: linear-gradient(135deg, rgba(6, 120, 87, 0.60), rgba(46, 56, 79, 0.94));
    border: 1.5px solid #10B981;
}
.event-warn {
    background: linear-gradient(135deg, rgba(146, 64, 14, 0.60), rgba(46, 56, 79, 0.94));
    border: 1.5px solid #F59E0B;
}
@keyframes pulseBorder {
    0%, 100% { box-shadow: 0 0 12px rgba(56, 189, 248, 0.15); }
    50% { box-shadow: 0 0 22px rgba(245, 158, 11, 0.35); }
}

/* 패널 카드 */
.panel-box {
    background: #2A3347;
    border: 1px solid #3E4B66;
    border-radius: 14px;
    padding: 16px;
}
.sub-card {
    background: #242C3E;
    border: 1px solid #38445E;
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 8px;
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
        "color": "#A855F7",
        "default_budget": 24,
        "desc": "GDP, 기업, 산업 생산, 고용, 실업률, 임금, 물가, 조세·재정 관리",
    },
    {
        "id": "transport",
        "num": "②",
        "name": "교통 시스템",
        "icon": "🚆",
        "color": "#38BDF8",
        "default_budget": 20,
        "desc": "광폭 도로망, 버스, 도시철도 관리; 혼잡도·통근시간·접근성 결정",
    },
    {
        "id": "healthcare",
        "num": "③",
        "name": "의료 시스템",
        "icon": "🏥",
        "color": "#F43F5E",
        "default_budget": 18,
        "desc": "종합병원, 응급의료센터, 보건소 운영; 병상 가동률·시민 건강 직결",
    },
    {
        "id": "safety",
        "num": "④",
        "name": "치안 및 안전 시스템",
        "icon": "🛡️",
        "color": "#F59E0B",
        "default_budget": 18,
        "desc": "경찰서, 소방본부, 재난안전센터 관리; 범죄율·화재피해·출동시간 결정",
    },
    {
        "id": "education",
        "num": "⑤",
        "name": "교육 및 연구 시스템",
        "icon": "🎓",
        "color": "#6366F1",
        "default_budget": 20,
        "desc": "초중고, 효원대, R&D 연구단지 관리; 장기 총요소생산성(A) 견인",
    },
    {
        "id": "power",
        "num": "⑥",
        "name": "전력 시스템",
        "icon": "⚡",
        "color": "#EAB308",
        "default_budget": 22,
        "desc": "발전소, 변전소, 스마트그리드 관리; 부족 시 대규모 정전 및 생산 차질",
    },
    {
        "id": "water",
        "num": "⑦",
        "name": "상하수도 시스템",
        "icon": "💧",
        "color": "#06B6D4",
        "default_budget": 18,
        "desc": "정수장, 배수망, 하수처리장 운영; 생활·공업용수 공급 및 수질 방어",
    },
    {
        "id": "environment",
        "num": "⑧",
        "name": "환경 및 폐기물 시스템",
        "icon": "♻️",
        "color": "#10B981",
        "default_budget": 20,
        "desc": "자원순환, 대기·수질오염 저감, 도시 녹지 및 공원 확충 담당",
    },
]

COUPLING_MATRIX = {
    "economy": [
        ("⑥ 전력 · ⑦ 상하수도", "부하 증가(▲)", "#FBBF24", "산업·상업 확장 시 전력·용수 소비 급증 → 미투자 시 정전·단수 위험"),
        ("⑧ 환경 및 폐기물", "오염·폐기물(▲)", "#FB7185", "공장 가동 확대가 대기오염과 산업폐기물을 유발(환경 예산으로 상쇄)"),
        ("② 교통 시스템", "통행량 증가(▲)", "#38BDF8", "고용·물류 확대로 광폭 간선도로의 출퇴근 통행량 압력 상승"),
        ("④ 치안 및 안전", "불평등·세수 연동", "#C084FC", "소득세·법인세율에 따른 지니계수 변화가 치안 수요와 세수에 영향"),
    ],
    "transport": [
        ("① 경제 시스템 (알론소 k)", "물류·접근성(▲)", "#34D399", "광폭 도로 소통 개선 및 통근 단축으로 도심 입찰지대 및 생산효율 상승"),
        ("⑧ 환경 및 폐기물", "배기가스 감소(▼)", "#34D399", "대중교통 분담률 상승 및 정체 완화로 도심 대기오염 저감"),
        ("③ 의료 · ④ 치안", "골든타임 확보", "#38BDF8", "도로 혼잡 완화로 구급차·소방차·순찰차 긴급 출동시간 단축"),
        ("⑤ 교육 및 연구", "산학 접근성(▲)", "#818CF8", "광역 교통망 확충으로 대학·연구단지 우수 인재 유입 촉진"),
    ],
    "healthcare": [
        ("① 경제 · 인구", "노동활력·정주(▲)", "#34D399", "안정적 병상 가동과 높은 의료 만족도가 인구 유입을 견인"),
        ("⑦ 상하수도 · ⑧ 환경", "공중보건 연동", "#22D3EE", "대기·수질 악화 시 호흡기·수인성 질환 급증으로 병상 포화 유발"),
        ("④ 치안 및 안전", "재난 응급의료", "#FBBF24", "대형 사고·화재 돌발 이벤트 발생 시 인명 피해를 최소화"),
        ("시민 행복도", "행복도 직결", "#FB7185", "병상 가동률 90% 초과 포화 시 시민 행복도가 급격히 하락"),
    ],
    "safety": [
        ("① 경제 시스템", "투자 신뢰도(▲)", "#34D399", "낮은 범죄율과 신속한 방재 체계로 상권·기업 활동 안정성 확보"),
        ("⑧ 환경 및 폐기물", "환경재난 차단(▼)", "#FBBF24", "공단·소각장 화재 예방으로 유독가스 누출 등 복합 재난 억제"),
        ("② 교통 시스템", "출동시간 연동", "#38BDF8", "긴급 출동시간은 안전 예산과 간선도로 혼잡도의 복합 함수로 결정"),
        ("사회 통합 (지니계수)", "갈등 완충(▲)", "#C084FC", "지니계수 상승 시 발생하는 범죄 압력을 치안 안전망으로 방어"),
    ],
    "education": [
        ("① 경제 (콥-더글라스 A)", "총요소생산성 A(▲)", "#34D399", "교육·R&D 투자가 장기 기술혁신(A)과 고부가가치 성장을 견인"),
        ("⑧ 환경 및 폐기물", "그린테크 혁신(▲)", "#2DD4BF", "친환경 공정·탄소저감 기술 개발로 산업 오염 배출 계수 완화"),
        ("② 교통 · ⑥ 전력", "캠퍼스 인프라 수요", "#818CF8", "대학·연구소 확장에 따른 통학 교통 및 연구장비 전력 수요 반영"),
        ("지니계수 완화", "계층이동 사다리(▲)", "#22D3EE", "공교육 강화와 과밀 학급 해소가 장기 소득 불평등을 완화"),
    ],
    "power": [
        ("① 경제 (GDP 가동률)", "정전 손실 방지", "#34D399", "안정적 전력 예비율 확보 시 첨단 산업·상업 지구 100% 정상 가동"),
        ("⑦ 상하수도 시스템", "정수·펌프 동력(▲)", "#38BDF8", "정수장과 하수처리장 24시간 가동을 위한 핵심 동력 공급"),
        ("⑧ 환경 및 폐기물", "발전 배출 관리", "#FBBF24", "전력 과부하 시 비상 발전 가동으로 대기오염이 추가 발생할 수 있음"),
        ("③ 의료 · ④ 치안", "생명안전망 유지", "#FB7185", "응급실·신호등·방재센터 무정전 전력 공급 유지"),
    ],
    "water": [
        ("⑧ 환경 및 폐기물", "수질·생태계 직결", "#22D3EE", "하수 처리율 상승이 하천 수질 등급과 도시 쾌적도를 개선"),
        ("① 경제 · 주거지역", "생활·공업용수", "#34D399", "인구·공단 확대 시 물 수요 증가 → 단수 시 행복도·생산성 동반 하락"),
        ("③ 의료 시스템", "수인성 질환 예방", "#FB7185", "깨끗한 상수도 보급으로 공중보건 수준 유지 및 의료 부하 경감"),
        ("⑥ 전력 시스템", "송배수 전력 연동", "#FBBF24", "상하수도 설비 증설 시 전력 소비량이 소폭 동반 증가"),
    ],
    "environment": [
        ("알론소 입찰지대 R(d)", "도시 지가 방어(▲)", "#34D399", "대기오염 감소와 녹지 확충이 시계탑 도심 및 주거지 가치를 상승시킴"),
        ("⑦ 상하수도 · ③ 의료", "환경보건 시너지", "#22D3EE", "폐기물 적기 처리와 공원 조성으로 수질 개선 및 시민 건강 증진"),
        ("① 경제 시스템", "친환경 정주 매력", "#FBBF24", "쾌적한 도시 환경이 고급 인재와 친환경 기업 유치를 촉진"),
        ("시민 행복도 & 인구", "정주만족도(▲)", "#A3E635", "녹지 비율과 청정 대기질이 시민 행복도와 인구 순유입에 직접 반영"),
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
        delta = round(eff["tfp
