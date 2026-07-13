import os
import html
from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit_shadcn_ui as ui
from dotenv import load_dotenv
from openai import OpenAI
from streamlit_mic_recorder import speech_to_text


# ========== 基础设置 ==========
load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

st.set_page_config(
    page_title="智能玩具导购机器人",
    page_icon="🧸",
    layout="wide"
)

def inject_global_css():
    st.markdown(
        """
        <style>
        /* ===== 整体页面背景 ===== */
        .stApp {
            background: linear-gradient(135deg, #fff7ed 0%, #f8fafc 42%, #eff6ff 100%);
        }

        /* ===== 主内容区域宽度和留白 ===== */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1280px;
        }

        /* ===== 页面主标题 ===== */
        h1 {
            font-weight: 900 !important;
            color: #0f172a !important;
            letter-spacing: -0.03em;
        }

        h2, h3 {
            color: #1e293b !important;
            font-weight: 800 !important;
        }

        p, div, span, label {
            font-family: "Microsoft YaHei", "PingFang SC", "Arial", sans-serif;
        }

        /* ===== 侧边栏 ===== */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #fffbeb 0%, #ffffff 100%);
            border-right: 1px solid #fde68a;
        }

        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: #92400e !important;
        }

        /* ===== 按钮统一样式 ===== */
        .stButton > button {
            border-radius: 14px !important;
            border: 1px solid #f59e0b !important;
            background: linear-gradient(135deg, #f97316 0%, #f59e0b 100%) !important;
            color: white !important;
            font-weight: 700 !important;
            padding: 0.65rem 1rem !important;
            box-shadow: 0 8px 18px rgba(249, 115, 22, 0.22);
            transition: all 0.15s ease-in-out;
        }

        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 12px 24px rgba(249, 115, 22, 0.30);
            border-color: #ea580c !important;
        }

        .stButton > button:active {
            transform: translateY(0px);
            box-shadow: 0 6px 14px rgba(249, 115, 22, 0.18);
        }

        /* ===== 输入框、选择框 ===== */
        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div,
        textarea {
            border-radius: 12px !important;
            border-color: #cbd5e1 !important;
            background-color: #ffffff !important;
        }

        /* ===== Slider 颜色 ===== */
        div[data-testid="stSlider"] div[role="slider"] {
            background-color: #f97316 !important;
        }

        /* ===== 提示框统一圆角 ===== */
        div[data-testid="stAlert"] {
            border-radius: 16px !important;
            border: 1px solid rgba(148, 163, 184, 0.25);
        }

        /* ===== Expander 商品卡片 ===== */
        div[data-testid="stExpander"] {
            border-radius: 18px !important;
            border: 1px solid #e2e8f0 !important;
            background: rgba(255, 255, 255, 0.88) !important;
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.06);
            overflow: hidden;
        }

        div[data-testid="stExpander"] summary {
            font-weight: 800 !important;
            color: #0f172a !important;
        }

        /* ===== 聊天气泡 ===== */
        div[data-testid="stChatMessage"] {
            border-radius: 18px !important;
            background: rgba(255, 255, 255, 0.88) !important;
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
            border: 1px solid #e2e8f0;
            padding: 0.4rem;
        }

        /* ===== 表格区域 ===== */
        div[data-testid="stDataFrame"] {
            border-radius: 18px !important;
            overflow: hidden;
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.06);
            border: 1px solid #e2e8f0;
        }

        /* ===== 分割线淡一点 ===== */
        hr {
            border-color: #e2e8f0 !important;
        }

        /* ===== 摄像头组件区域 ===== */
        div[data-testid="stCameraInput"] {
            border-radius: 18px;
            padding: 12px;
            background: rgba(255, 255, 255, 0.75);
            border: 1px solid #e2e8f0;
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
        }

        /* ===== 小屏适配 ===== */
        @media (max-width: 768px) {
            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }

            h1 {
                font-size: 1.8rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )


inject_global_css()

def inject_home_css():
    st.markdown(
        """
        <style>
        /* ===== 首页整体卡片区域 ===== */
        .home-entry-card {
            display: block;
            text-decoration: none !important;
            color: inherit !important;
            padding: 34px 32px;
            border-radius: 30px;
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid #e2e8f0;
            box-shadow: 0 18px 42px rgba(15, 23, 42, 0.09);
            min-height: 245px;
            margin-bottom: 24px;
            transition: all 0.18s ease;
            cursor: pointer;
        }

        .home-entry-card:hover {
            transform: translateY(-6px);
            box-shadow: 0 28px 58px rgba(15, 23, 42, 0.16);
            border-color: #fb923c;
            background: #ffffff;
        }

        .home-entry-card:active {
            transform: translateY(-2px);
        }

        .home-entry-card * {
            text-decoration: none !important;
        }

        .home-entry-icon {
            width: 76px;
            height: 76px;
            border-radius: 24px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 44px;
            background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 100%);
            border: 1px solid #fed7aa;
            margin-bottom: 18px;
        }

        .home-entry-title {
            font-size: 30px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 10px;
            letter-spacing: -0.03em;
        }

        .home-entry-desc {
            font-size: 16px;
            line-height: 1.85;
            color: #64748b;
        }

        .home-entry-tag {
            display: inline-block;
            margin-top: 18px;
            padding: 7px 13px;
            border-radius: 999px;
            background: #fff7ed;
            color: #9a3412;
            font-size: 13px;
            font-weight: 800;
            border: 1px solid #fed7aa;
        }

        .home-entry-card.blue .home-entry-icon {
            background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
            border-color: #bfdbfe;
        }

        .home-entry-card.blue .home-entry-tag {
            background: #eff6ff;
            color: #1d4ed8;
            border-color: #bfdbfe;
        }

        .home-entry-card.green .home-entry-icon {
            background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
            border-color: #bbf7d0;
        }

        .home-entry-card.green .home-entry-tag {
            background: #f0fdf4;
            color: #15803d;
            border-color: #bbf7d0;
        }

        .home-entry-card.red .home-entry-icon {
            background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
            border-color: #fecaca;
        }

        .home-entry-card.red .home-entry-tag {
            background: #fef2f2;
            color: #b91c1c;
            border-color: #fecaca;
        }

        /* ===== 热门玩具小列表卡片，保留之前的 ===== */
        .hot-toy-card {
            padding: 18px;
            border-radius: 22px;
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid #e2e8f0;
            box-shadow: 0 12px 28px rgba(15, 23, 42, 0.07);
            min-height: 210px;
            margin-bottom: 12px;
        }

        .hot-toy-name {
            font-size: 19px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 8px;
        }

        .hot-toy-meta {
            font-size: 13px;
            color: #64748b;
            line-height: 1.8;
        }

        .hot-toy-point {
            margin-top: 10px;
            padding: 10px 12px;
            border-radius: 14px;
            background: #fff7ed;
            border-left: 4px solid #f97316;
            color: #334155;
            font-size: 14px;
            line-height: 1.7;
        }

        /* ===== 购买行动按钮区 ===== */
        .purchase-action-wrap {
            margin-top: 24px;
            padding: 24px;
            border-radius: 28px;
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #e2e8f0;
            box-shadow: 0 18px 42px rgba(15, 23, 42, 0.08);
        }

        .purchase-action-title {
            font-size: 24px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 6px;
        }

        .purchase-action-subtitle {
            font-size: 14px;
            color: #64748b;
            margin-bottom: 18px;
        }

        .purchase-result-card {
            margin-top: 18px;
            padding: 22px 24px;
            border-radius: 24px;
            background: #fff7ed;
            border: 1px solid #fed7aa;
            box-shadow: 0 12px 30px rgba(249, 115, 22, 0.10);
        }

        .purchase-result-title {
            font-size: 21px;
            font-weight: 950;
            color: #9a3412;
            margin-bottom: 10px;
        }

        .purchase-result-text {
            font-size: 16px;
            color: #334155;
            line-height: 1.9;
        }

        .route-step {
            display: inline-block;
            padding: 7px 12px;
            margin: 4px 4px 4px 0;
            border-radius: 999px;
            background: #ffffff;
            border: 1px solid #fed7aa;
            color: #9a3412;
            font-weight: 800;
            font-size: 14px;
        }

        .fake-qr-box {
            width: 150px;
            height: 150px;
            border-radius: 18px;
            background:
                linear-gradient(90deg, #0f172a 10px, transparent 10px) 0 0 / 24px 24px,
                linear-gradient(#0f172a 10px, transparent 10px) 0 0 / 24px 24px,
                #ffffff;
            border: 10px solid #ffffff;
            box-shadow: 0 10px 26px rgba(15, 23, 42, 0.15);
            margin-top: 12px;
            margin-bottom: 12px;
        }

        .staff-status-card {
            padding: 16px 18px;
            border-radius: 18px;
            background: #f0fdf4;
            border: 1px solid #bbf7d0;
            color: #166534;
            font-size: 16px;
            font-weight: 800;
        }

        /* ===== 小玩语音总控 ===== */
        .xiaowan-panel {
            padding: 16px 18px;
            border-radius: 22px;
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #fed7aa;
            box-shadow: 0 12px 28px rgba(15, 23, 42, 0.08);
            margin-top: 14px;
            margin-bottom: 14px;
        }

        .xiaowan-title {
            font-size: 18px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 6px;
        }

        .xiaowan-text {
            font-size: 13px;
            color: #64748b;
            line-height: 1.7;
        }

        .xiaowan-awake {
            margin-top: 10px;
            padding: 10px 12px;
            border-radius: 16px;
            background: #f0fdf4;
            border: 1px solid #bbf7d0;
            color: #166534;
            font-size: 14px;
            font-weight: 800;
        }

        .xiaowan-sleep {
            margin-top: 10px;
            padding: 10px 12px;
            border-radius: 16px;
            background: #fff7ed;
            border: 1px solid #fed7aa;
            color: #9a3412;
            font-size: 14px;
            font-weight: 800;
        }

        /* ===== 商品详情页 ===== */
        .detail-page-header {
            margin-bottom: 22px;
        }

        .detail-page-title {
            font-size: 34px;
            font-weight: 950;
            color: #0f172a;
            letter-spacing: -0.03em;
            margin-bottom: 6px;
        }

        .detail-page-subtitle {
            font-size: 15px;
            color: #64748b;
        }

        .detail-main-card {
            padding: 30px;
            border-radius: 30px;
            background: rgba(255, 255, 255, 0.95);
            border: 1px solid #e2e8f0;
            box-shadow: 0 20px 48px rgba(15, 23, 42, 0.10);
            margin-bottom: 24px;
        }

        .detail-image-box {
            min-height: 380px;
            border-radius: 28px;
            background:
                radial-gradient(circle at 30% 20%, rgba(251, 146, 60, 0.24), transparent 30%),
                linear-gradient(180deg, #ffffff 0%, #fff7ed 100%);
            border: 1px solid #fed7aa;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            box-shadow: inset 0 0 0 8px rgba(255, 255, 255, 0.5);
        }

        .detail-image-icon {
            width: 160px;
            height: 160px;
            border-radius: 36px;
            background: #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 92px;
            border: 1px solid #fed7aa;
            box-shadow: 0 18px 36px rgba(249, 115, 22, 0.16);
            margin-bottom: 18px;
        }

        .detail-image-text {
            font-size: 16px;
            font-weight: 800;
            color: #9a3412;
        }

        .detail-info-title {
            font-size: 32px;
            font-weight: 950;
            color: #0f172a;
            line-height: 1.25;
            margin-bottom: 14px;
        }

        .detail-badge {
            display: inline-block;
            padding: 7px 13px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: 800;
            margin-right: 7px;
            margin-bottom: 8px;
        }

        .detail-badge.orange {
            background: #ffedd5;
            color: #9a3412;
            border: 1px solid #fed7aa;
        }

        .detail-badge.blue {
            background: #eff6ff;
            color: #1d4ed8;
            border: 1px solid #bfdbfe;
        }

        .detail-badge.gray {
            background: #f1f5f9;
            color: #334155;
            border: 1px solid #cbd5e1;
        }

        .detail-info-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 14px;
            margin-top: 20px;
            margin-bottom: 20px;
        }

        .detail-info-item {
            padding: 15px 16px;
            border-radius: 18px;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
        }

        .detail-info-label {
            font-size: 13px;
            color: #64748b;
            margin-bottom: 6px;
        }

        .detail-info-value {
            font-size: 17px;
            font-weight: 900;
            color: #0f172a;
        }

        .detail-section-card {
            padding: 22px;
            border-radius: 24px;
            background: rgba(255, 255, 255, 0.95);
            border: 1px solid #e2e8f0;
            box-shadow: 0 14px 32px rgba(15, 23, 42, 0.07);
            min-height: 190px;
        }

        .detail-section-title {
            font-size: 20px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 10px;
        }

        .detail-section-text {
            font-size: 15px;
            color: #475569;
            line-height: 1.8;
        }

        /* ===== 问机器人页面 ===== */
        .qa-page-title {
            font-size: 34px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 6px;
            letter-spacing: -0.03em;
        }

        .qa-page-subtitle {
            font-size: 15px;
            color: #64748b;
            margin-bottom: 22px;
        }

        .qa-panel-title {
            font-size: 22px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 12px;
        }

        .qa-status-card {
            padding: 18px;
            border-radius: 22px;
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid #e2e8f0;
            box-shadow: 0 12px 28px rgba(15, 23, 42, 0.07);
            margin-bottom: 16px;
        }

        .qa-status-label {
            font-size: 13px;
            color: #64748b;
            margin-bottom: 6px;
        }

        .qa-status-value {
            font-size: 20px;
            font-weight: 950;
            color: #0f172a;
        }

        .qa-tip-card {
            padding: 14px 16px;
            border-radius: 18px;
            background: #fff7ed;
            border-left: 5px solid #f97316;
            color: #475569;
            font-size: 14px;
            line-height: 1.75;
            margin-bottom: 18px;
        }

        .qa-chat-empty {
            padding: 28px;
            border-radius: 24px;
            background: rgba(255, 255, 255, 0.94);
            border: 1px dashed #cbd5e1;
            text-align: center;
            color: #64748b;
            font-size: 15px;
        }

        .qa-mini-card {
            padding: 14px;
            border-radius: 18px;
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #e2e8f0;
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.07);
            min-height: 205px;
            margin-bottom: 8px;
        }

        .qa-mini-icon {
            font-size: 34px;
            margin-bottom: 8px;
        }

        .qa-mini-name {
            font-size: 16px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 8px;
            line-height: 1.35;
        }

        .qa-mini-meta {
            font-size: 13px;
            color: #475569;
            line-height: 1.8;
        }

        .qa-mini-tag {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 999px;
            background: #ffedd5;
            color: #9a3412;
            font-size: 12px;
            font-weight: 800;
            margin-top: 8px;
        }
        /* ===== 大屏问机器人：入口页 / 回答页 ===== */
        .kiosk-qa-wrap {
            min-height: auto;
            display: flex;
            align-items: flex-start;
            justify-content: center;
            padding-top: 8px;
            padding-bottom: 18px;
        }

        .kiosk-qa-card {
            width: 100%;
            max-width: 980px;
            padding: 26px 34px;
            border-radius: 28px;
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #e2e8f0;
            box-shadow: 0 18px 42px rgba(15, 23, 42, 0.10);
        }

        .kiosk-qa-icon {
            width: 70px;
            height: 70px;
            border-radius: 22px;
            background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
            border: 1px solid #bbf7d0;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 40px;
            margin-bottom: 14px;
        }

        .kiosk-qa-title {
            font-size: 32px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 8px;
            letter-spacing: -0.04em;
        }

        .kiosk-qa-subtitle {
            font-size: 15px;
            color: #64748b;
            line-height: 1.7;
            margin-bottom: 0;
        }

        .kiosk-qa-input-panel {
            padding: 22px;
            border-radius: 24px;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            margin-top: 18px;
        }

        .kiosk-answer-wrap {
            max-width: 1100px;
            margin: 0 auto;
        }

        .kiosk-answer-card {
            padding: 30px 34px;
            border-radius: 30px;
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #e2e8f0;
            box-shadow: 0 22px 52px rgba(15, 23, 42, 0.10);
            margin-bottom: 20px;
        }

        .kiosk-question-label {
            font-size: 14px;
            font-weight: 800;
            color: #64748b;
            margin-bottom: 6px;
        }

        .kiosk-question-text {
            font-size: 22px;
            font-weight: 900;
            color: #0f172a;
            line-height: 1.6;
            margin-bottom: 18px;
        }

        .kiosk-answer-label {
            font-size: 14px;
            font-weight: 800;
            color: #16a34a;
            margin-bottom: 8px;
        }

        .kiosk-answer-text {
            font-size: 18px;
            color: #334155;
            line-height: 2.0;
        }

        .kiosk-follow-panel {
            padding: 22px 24px;
            border-radius: 26px;
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid #e2e8f0;
            box-shadow: 0 16px 36px rgba(15, 23, 42, 0.08);
            margin-top: 18px;
        }

        .kiosk-follow-title {
            font-size: 22px;
            font-weight: 950;
            color: #0f172a;
            margin-bottom: 10px;
        }

        .kiosk-small-note {
            font-size: 14px;
            color: #64748b;
            line-height: 1.7;
        }
        /* ===== 修复语音识别按钮被裁剪 ===== */
        iframe[title*="streamlit_mic_recorder"] {
            height: 80px !important;
            min-height: 80px !important;
        }

        div[data-testid="stIFrame"] {
            height: 80px !important;
            min-height: 80px !important;
            overflow: visible !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


inject_home_css()

# ========== 读取玩具知识库 ==========
@st.cache_data
def load_catalog():
    catalog_path = Path("data/mock_toy_catalog.csv")

    if not catalog_path.exists():
        return None

    df = pd.read_csv(catalog_path, encoding="utf-8-sig")

    df["age_min"] = df["age_min"].astype(int)
    df["age_max"] = df["age_max"].astype(int)
    df["price_min"] = df["price_min"].astype(int)
    df["price_max"] = df["price_max"].astype(int)

    return df


catalog = load_catalog()

if catalog is None:
    st.error("没有找到知识库文件：data/mock_toy_catalog.csv")
    st.stop()


# ========== 页面状态 ==========
if "mode" not in st.session_state:
    st.session_state.mode = "首页"
page_map = {
    "choose": "选购玩具",
    "recognize": "识别玩具",
    "qa": "提问咨询",
    "hot": "热门玩具"
}

page_param = st.query_params.get("page", None)

if isinstance(page_param, list):
    page_param = page_param[0]

if page_param in page_map:
    st.session_state.mode = page_map[page_param]
    st.query_params.clear()
    st.rerun()

if "filtered_result" not in st.session_state:
    st.session_state.filtered_result = None

if "guide_text" not in st.session_state:
    st.session_state.guide_text = ""

if "selected_demo_toy_id" not in st.session_state:
    st.session_state.selected_demo_toy_id = None

if "previous_mode" not in st.session_state:
    st.session_state.previous_mode = "首页"

if "selected_detail_toy_id" not in st.session_state:
    st.session_state.selected_detail_toy_id = None

if "recognized_toy_id" not in st.session_state:
    st.session_state.recognized_toy_id = None

if "recognition_status" not in st.session_state:
    st.session_state.recognition_status = "未开始"

if "voice_status" not in st.session_state:
    st.session_state.voice_status = "待机中"

if "voice_question" not in st.session_state:
    st.session_state.voice_question = ""

if "voice_answer" not in st.session_state:
    st.session_state.voice_answer = ""

if "qa_voice_question" not in st.session_state:
    st.session_state.qa_voice_question = ""

if "recognition_voice_question" not in st.session_state:
    st.session_state.recognition_voice_question = ""


if "qa_messages" not in st.session_state:
    st.session_state.qa_messages = []
if "qa_screen" not in st.session_state:
    st.session_state.qa_screen = "ask"
if "recognition_qa_messages" not in st.session_state:
    st.session_state.recognition_qa_messages = []

if "recognition_latest_answer" not in st.session_state:
    st.session_state.recognition_latest_answer = ""

if "recognition_latest_toy_ids" not in st.session_state:
    st.session_state.recognition_latest_toy_ids = []
if "recognition_intro_text" not in st.session_state:
    st.session_state.recognition_intro_text = ""

# ========== 小玩语音总控状态 ==========
if "xiaowan_awake" not in st.session_state:
    st.session_state.xiaowan_awake = False

if "xiaowan_feedback" not in st.session_state:
    st.session_state.xiaowan_feedback = "请先说：小玩 / 小玩你好 / 小玩小玩"

if "xiaowan_last_wake_text" not in st.session_state:
    st.session_state.xiaowan_last_wake_text = ""

if "xiaowan_last_command_text" not in st.session_state:
    st.session_state.xiaowan_last_command_text = ""

if "xiaowan_listen_count" not in st.session_state:
    st.session_state.xiaowan_listen_count = 0

if "purchase_action_type" not in st.session_state:
    st.session_state.purchase_action_type = ""

if "purchase_action_toy_id" not in st.session_state:
    st.session_state.purchase_action_toy_id = ""

if "purchase_action_source" not in st.session_state:
    st.session_state.purchase_action_source = ""

def get_toy_icon(category):
    icon_map = {
        "积木拼搭": "🧱",
        "益智认知": "🧩",
        "科学探索": "🔬",
        "艺术手工": "🎨",
        "车辆模型": "🚗",
        "毛绒陪伴": "🧸",
        "角色扮演": "🏠",
        "音乐玩具": "🎹",
        "运动户外": "🏀",
        "智能科技": "🤖",
    }

    return icon_map.get(category, "🎁")


def real_voice_input(label, key):
    text = speech_to_text(
        language="zh-CN",
        start_prompt=label,
        stop_prompt="停止识别",
        just_once=True,
        use_container_width=True,
        key=key
    )

    if text:
        text = text.strip()

    return text


def is_xiaowan_wake_word(text):
    text = text.strip().replace(" ", "")

    wake_words = [
        "小玩",
        "小玩你好",
        "小玩小玩",
        "你好小玩"
    ]

    for word in wake_words:
        if word in text:
            return True

    return False


def remove_xiaowan_wake_word(text):
    text = text.strip()

    wake_words = [
        "小玩你好",
        "小玩小玩",
        "你好小玩",
        "小玩"
    ]

    for word in wake_words:
        text = text.replace(word, "")

    return text.strip(" ，,。！!？?")


def get_current_toy_for_voice():
    # 商品详情页当前商品
    if st.session_state.selected_detail_toy_id:
        toy_data = catalog[catalog["product_id"] == st.session_state.selected_detail_toy_id]
        if len(toy_data) > 0:
            return toy_data.iloc[0]

    # 识别成功后的当前商品
    if st.session_state.recognized_toy_id:
        toy_data = catalog[catalog["product_id"] == st.session_state.recognized_toy_id]
        if len(toy_data) > 0:
            return toy_data.iloc[0]

    # 玩法演示页当前商品
    if st.session_state.selected_demo_toy_id:
        toy_data = catalog[catalog["product_id"] == st.session_state.selected_demo_toy_id]
        if len(toy_data) > 0:
            return toy_data.iloc[0]

    # 问机器人最近推荐过的商品
    for msg in reversed(st.session_state.qa_messages):
        if msg.get("role") == "assistant" and msg.get("toy_ids"):
            toy_id = msg["toy_ids"][0]
            toy_data = catalog[catalog["product_id"] == toy_id]
            if len(toy_data) > 0:
                return toy_data.iloc[0]

    return None


def handle_xiaowan_purchase_action(action_type):
    toy = get_current_toy_for_voice()

    if toy is None:
        st.session_state.xiaowan_feedback = "我还不知道您指的是哪一款玩具，请先识别或选择一个商品。"
        return

    toy_id = str(toy["product_id"])

    st.session_state.purchase_action_type = action_type
    st.session_state.purchase_action_toy_id = toy_id

    # 这里要和商品详情页 show_purchase_actions 的 key_prefix 对上
    st.session_state.purchase_action_source = f"detail_purchase_{toy_id}"

    st.session_state.previous_mode = st.session_state.mode
    st.session_state.selected_detail_toy_id = toy["product_id"]
    st.session_state.mode = "商品详情"

    if action_type == "route":
        st.session_state.xiaowan_feedback = f"小玩已为您打开 {toy['toy_name']} 的货架路线。"
    elif action_type == "staff":
        st.session_state.xiaowan_feedback = f"小玩已为您呼叫店员协助查找 {toy['toy_name']}。"
    elif action_type == "phone":
        st.session_state.xiaowan_feedback = f"小玩已为您生成 {toy['toy_name']} 的手机保存二维码。"

    st.session_state.xiaowan_awake = False
    st.rerun()


def handle_xiaowan_detail_action():
    toy = get_current_toy_for_voice()

    if toy is None:
        st.session_state.xiaowan_feedback = "请先选择、识别或推荐一款玩具，我再帮您打开详情。"
        return

    st.session_state.previous_mode = st.session_state.mode
    st.session_state.selected_detail_toy_id = toy["product_id"]
    st.session_state.mode = "商品详情"
    st.session_state.xiaowan_feedback = f"已打开 {toy['toy_name']} 的商品详情。"
    st.session_state.xiaowan_awake = False
    st.rerun()


def handle_xiaowan_demo_action():
    toy = get_current_toy_for_voice()

    if toy is None:
        st.session_state.xiaowan_feedback = "请先选择、识别或推荐一款玩具，我再为您播放玩法演示。"
        return

    st.session_state.previous_mode = st.session_state.mode
    st.session_state.selected_demo_toy_id = toy["product_id"]
    st.session_state.mode = "玩法演示"
    st.session_state.xiaowan_feedback = f"已打开 {toy['toy_name']} 的玩法演示。"
    st.session_state.xiaowan_awake = False
    st.rerun()


def handle_xiaowan_question(text):
    text = text.strip()

    if not text:
        st.session_state.xiaowan_feedback = "小玩没有听清楚，请再说一次。"
        return

    # 如果当前在识别成功页，就作为“识别后追问”
    if (
        st.session_state.mode == "识别玩具"
        and st.session_state.recognition_status == "识别成功"
        and st.session_state.recognized_toy_id
    ):
        toy_data = catalog[catalog["product_id"] == st.session_state.recognized_toy_id]

        if len(toy_data) > 0:
            toy = toy_data.iloc[0]
            submit_recognition_question(text, toy)
            st.session_state.xiaowan_feedback = "小玩已根据当前识别结果回答您的问题。"
            st.session_state.xiaowan_awake = False
            st.rerun()

    # 其他情况走普通问机器人
    st.session_state.mode = "提问咨询"
    st.session_state.qa_screen = "answer"
    submit_qa_question(text)

    st.session_state.xiaowan_feedback = "小玩已为您生成机器人回答。"
    st.session_state.xiaowan_awake = False
    st.rerun()


def handle_xiaowan_command(raw_text):
    text = raw_text.strip()

    if not text:
        st.session_state.xiaowan_feedback = "小玩没有听清楚，请再说一次。"
        return

    # 去掉唤醒词
    text = remove_xiaowan_wake_word(text)

    if not text:
        st.session_state.xiaowan_awake = True
        st.session_state.xiaowan_feedback = "小玩在，请说您的指令。"
        return

    # ========== 页面跳转类 ==========
    if "首页" in text or "主页" in text or "返回首页" in text or "回去" in text:
        st.session_state.mode = "首页"
        st.session_state.qa_screen = "ask"
        st.session_state.xiaowan_awake = False
        st.session_state.xiaowan_feedback = "已返回首页。"
        st.rerun()

    elif "摄像头" in text or "识别" in text or "拍照" in text:
        st.session_state.mode = "识别玩具"
        st.session_state.xiaowan_awake = False
        st.session_state.xiaowan_feedback = "已打开玩具识别页面，请将玩具放到摄像头前。"
        st.rerun()

    elif "热门" in text:
        st.session_state.mode = "热门玩具"
        st.session_state.xiaowan_awake = False
        st.session_state.xiaowan_feedback = "已打开热门玩具页面。"
        st.rerun()

    elif "帮我选" in text or "选玩具" in text:
        st.session_state.mode = "选购玩具"
        st.session_state.xiaowan_awake = False
        st.session_state.xiaowan_feedback = "已打开选购玩具页面。"
        st.rerun()

    elif "问机器人" in text or "提问" in text:
        st.session_state.mode = "提问咨询"
        st.session_state.qa_screen = "ask"
        st.session_state.xiaowan_awake = False
        st.session_state.xiaowan_feedback = "已打开问机器人页面。"
        st.rerun()

    # ========== 商品动作类 ==========
    elif "带我去货架" in text or "去货架" in text or "货架在哪里" in text or "货架位置" in text:
        handle_xiaowan_purchase_action("route")

    elif "呼叫店员" in text or "叫店员" in text or "找店员" in text or "工作人员" in text:
        handle_xiaowan_purchase_action("staff")

    elif "发送到手机" in text or "发到手机" in text or "二维码" in text or "扫码" in text:
        handle_xiaowan_purchase_action("phone")

    elif "查看详情" in text or "商品详情" in text or "详情页" in text:
        handle_xiaowan_detail_action()

    elif "玩法" in text or "演示" in text or "怎么玩" in text or "播放" in text:
        handle_xiaowan_demo_action()

    elif "重新识别" in text or "重新拍" in text:
        st.session_state.recognized_toy_id = None
        st.session_state.recognition_status = "未开始"
        st.session_state.recognition_qa_messages = []
        st.session_state.recognition_latest_answer = ""
        st.session_state.recognition_latest_toy_ids = []
        st.session_state.recognition_intro_text = ""
        st.session_state.mode = "识别玩具"
        st.session_state.xiaowan_awake = False
        st.session_state.xiaowan_feedback = "已准备重新识别，请重新拍摄玩具。"
        st.rerun()

    # ========== 其他全部当成问答 ==========
    else:
        handle_xiaowan_question(text)


# ========== 工具函数 ==========

def home_click_card(icon, title, desc, tag, page_key, color_class=""):
    st.markdown(
        f"""
        <a class="home-entry-card {color_class}" href="?page={page_key}" target="_self">
            <div class="home-entry-icon">{icon}</div>
            <div class="home-entry-title">{title}</div>
            <div class="home-entry-desc">{desc}</div>
            <div class="home-entry-tag">{tag}</div>
        </a>
        """,
        unsafe_allow_html=True
    )

def go_to_detail_page(toy):
    st.session_state.previous_mode = st.session_state.mode
    st.session_state.selected_detail_toy_id = toy["product_id"]
    st.session_state.mode = "商品详情"
    st.rerun()

def show_mini_toy_card(toy, button_key):
    icon = get_toy_icon(toy["category"])

    st.markdown(
        f"""
        <div class="qa-mini-card">
            <div class="qa-mini-icon">{icon}</div>
            <div class="qa-mini-name">{toy['toy_name']}</div>
            <div class="qa-mini-meta">
                <b>适龄：</b>{toy['age_min']} - {toy['age_max']} 岁<br>
                <b>价格：</b>{toy['price_min']} - {toy['price_max']} 元<br>
                <b>货架：</b>{toy['shelf_area']}
            </div>
            <div class="qa-mini-tag">{toy['category']}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(
        "查看详情",
        key=button_key,
        use_container_width=True
    ):
        go_to_detail_page(toy)


def get_shelf_route_text(shelf_area):
    shelf_area = str(shelf_area)

    if shelf_area.startswith("A区"):
        route = "从入口导购屏出发 → 向左前方走约 8 米 → 到达 A 区 → 查看对应货架"

    elif shelf_area.startswith("B区"):
        route = "从入口导购屏出发 → 向右前方走约 10 米 → 到达 B 区第二排 → 查看对应货架"

    elif shelf_area.startswith("C区"):
        route = "从入口导购屏出发 → 沿主通道直走约 12 米 → 到达 C 区 → 查看对应货架"

    elif shelf_area.startswith("D区"):
        route = "从入口导购屏出发 → 向右转进入互动玩具区 → 到达 D 区 → 查看对应货架"

    else:
        route = "从入口导购屏出发 → 按店内分区指示牌前往对应货架"

    return route


def show_purchase_actions(toy, key_prefix):
    toy_id = str(toy["product_id"])
    toy_name = str(toy["toy_name"])
    shelf_area = str(toy["shelf_area"])

    st.markdown(
        """
        <div class="purchase-action-wrap">
            <div class="purchase-action-title">🛒 下一步可以这样做</div>
            <div class="purchase-action-subtitle">
                您可以查看货架路线、呼叫店员协助，或把商品信息发送到手机。
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    action_col1, action_col2, action_col3 = st.columns(3)

    with action_col1:
        if st.button(
            "📍 带我去货架",
            key=f"{key_prefix}_route",
            use_container_width=True
        ):
            st.session_state.purchase_action_type = "route"
            st.session_state.purchase_action_toy_id = toy_id
            st.session_state.purchase_action_source = key_prefix
            st.rerun()

    with action_col2:
        if st.button(
            "👩‍💼 呼叫店员",
            key=f"{key_prefix}_staff",
            use_container_width=True
        ):
            st.session_state.purchase_action_type = "staff"
            st.session_state.purchase_action_toy_id = toy_id
            st.session_state.purchase_action_source = key_prefix
            st.rerun()

    with action_col3:
        if st.button(
            "📱 发送到手机",
            key=f"{key_prefix}_phone",
            use_container_width=True
        ):
            st.session_state.purchase_action_type = "phone"
            st.session_state.purchase_action_toy_id = toy_id
            st.session_state.purchase_action_source = key_prefix
            st.rerun()

    current_action = st.session_state.purchase_action_type
    current_toy_id = st.session_state.purchase_action_toy_id
    current_source = st.session_state.purchase_action_source

    if current_toy_id != toy_id:
        return

    if current_source != key_prefix:
        return

    safe_toy_name = html.escape(toy_name)
    safe_shelf_area = html.escape(shelf_area)

    if current_action == "route":
        route_text = get_shelf_route_text(shelf_area)
        safe_route_text = html.escape(route_text)

        st.markdown(
            f"""<div class="purchase-result-card">
<div class="purchase-result-title">📍 货架路线</div>
<div class="purchase-result-text">
<b>当前位置：</b>入口导购屏<br>
<b>目标商品：</b>{safe_toy_name}<br>
<b>目标货架：</b>{safe_shelf_area}<br><br>
<span class="route-step">出发</span>
<span class="route-step">沿主通道前进</span>
<span class="route-step">到达对应分区</span>
<span class="route-step">查看货架标签</span>
<br><br>
<b>路线说明：</b>{safe_route_text}
</div>
</div>""",
            unsafe_allow_html=True
        )

    elif current_action == "staff":
        st.markdown(
            f"""<div class="purchase-result-card">
<div class="purchase-result-title">👩‍💼 店员协助</div>
<div class="staff-status-card">
已向附近店员发送协助请求。
</div>
<div class="purchase-result-text" style="margin-top: 12px;">
店员将协助您查找：<b>{safe_toy_name}</b><br>
目标货架：<b>{safe_shelf_area}</b><br>
当前为演示流程，暂未接入真实店员呼叫系统。
</div>
</div>""",
            unsafe_allow_html=True
        )

    elif current_action == "phone":
        st.markdown(
            f"""<div class="purchase-result-card">
<div class="purchase-result-title">📱 发送到手机</div>
<div class="purchase-result-text">
请使用手机扫描下方二维码，保存商品信息和货架位置。<br>
<b>商品：</b>{safe_toy_name}<br>
<b>货架：</b>{safe_shelf_area}
</div>
<div class="fake-qr-box"></div>
<div class="purchase-result-text">
当前为二维码占位展示，后续可以替换为真实商品链接、短信发送或小程序页面。
</div>
</div>""",
            unsafe_allow_html=True
        )

def get_related_toys_for_question(question, qa_messages, limit=6):
    history_text_list = []

    for msg in qa_messages[-6:]:
        history_text_list.append(msg.get("content", ""))

    history_text = "\n".join(history_text_list)
    search_text = question + "\n" + history_text

    # 如果用户追问“这个、那个、哪个”，优先沿用上一轮推荐过的玩具
    previous_toy_ids = []
    for msg in reversed(qa_messages):
        if msg.get("role") == "assistant" and msg.get("toy_ids"):
            previous_toy_ids = msg.get("toy_ids")
            break

    followup_words = ["这个", "那个", "哪个", "它", "这款", "刚才", "更安全", "更便宜", "货架"]
    is_followup = any(word in question for word in followup_words)

    if is_followup and previous_toy_ids:
        matched = catalog[catalog["product_id"].isin(previous_toy_ids)]
        if len(matched) > 0:
            return matched.head(limit)

    common_keywords = [
        "恐龙", "积木", "磁力片", "小车", "工程车", "科学", "实验", "绘画",
        "娃娃", "机器人", "音乐", "拼图", "户外", "遥控", "毛绒", "篮球",
        "跳绳", "魔方", "电路", "天文", "火山", "考古", "生日", "亲子",
        "益智", "男孩", "女孩", "安全", "便宜"
    ]

    hit_keywords = []
    for kw in common_keywords:
        if kw in search_text:
            hit_keywords.append(kw)

    matched = catalog.copy()

    if hit_keywords:
        condition = pd.Series(False, index=matched.index)

        for kw in hit_keywords:
            condition = (
                condition |
                matched["toy_name"].str.contains(kw, na=False, regex=False) |
                matched["category"].str.contains(kw, na=False, regex=False) |
                matched["sub_category"].str.contains(kw, na=False, regex=False) |
                matched["interests"].str.contains(kw, na=False, regex=False) |
                matched["tags"].str.contains(kw, na=False, regex=False) |
                matched["selling_points"].str.contains(kw, na=False, regex=False)
            )

        matched = matched[condition]

    if len(matched) == 0 and previous_toy_ids:
        matched = catalog[catalog["product_id"].isin(previous_toy_ids)]

    if len(matched) == 0:
        matched = catalog.head(limit)

    return matched.head(limit)

def show_product_detail_page(toy):
    icon = get_toy_icon(toy["category"])

    def detail_info_item(label, value):
        st.markdown(
            f"""
            <div class="detail-info-item">
                <div class="detail-info-label">{label}</div>
                <div class="detail-info-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        """
        <div class="detail-page-header">
            <div class="detail-page-title">📦 商品详情</div>
            <div class="detail-page-subtitle">查看商品信息、玩法说明、安全提示和货架位置</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    img_col, info_col = st.columns([1, 1.25])

    with img_col:
        st.markdown(
            f"""
            <div class="detail-image-box">
                <div class="detail-image-icon">{icon}</div>
                <div class="detail-image-text">商品图片展示区</div>
                <div style="font-size: 13px; color: #c2410c; margin-top: 6px;">
                    后续可替换为真实图片
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with info_col:
        st.markdown(
            f"""
            <div class="detail-info-title">{toy['toy_name']}</div>

            <div style="margin-bottom: 14px;">
                <span class="detail-badge orange">{toy['category']}</span>
                <span class="detail-badge blue">{toy['sub_category']}</span>
                <span class="detail-badge gray">{toy['budget_level']}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

        info_row1_col1, info_row1_col2 = st.columns(2)

        with info_row1_col1:
            detail_info_item(
                "适合年龄",
                f"{toy['age_min']} - {toy['age_max']} 岁"
            )

        with info_row1_col2:
            detail_info_item(
                "价格范围",
                f"{toy['price_min']} - {toy['price_max']} 元"
            )

        info_row2_col1, info_row2_col2 = st.columns(2)

        with info_row2_col1:
            detail_info_item(
                "能力培养",
                toy["ability_focus"]
            )

        with info_row2_col2:
            detail_info_item(
                "货架位置",
                toy["shelf_area"]
            )

        st.markdown(
            f"""
            <div style="
                margin-top: 16px;
                padding: 16px 18px;
                border-radius: 18px;
                background: #fff7ed;
                border-left: 5px solid #f97316;
                color: #334155;
                line-height: 1.8;
                font-size: 15px;
            ">
                <b style="color:#9a3412;">推荐卖点：</b><br>
                {toy['selling_points']}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("")

        if st.button(
            "🎬 查看玩法演示",
            key=f"detail_page_demo_{toy['product_id']}",
            use_container_width=True
        ):
            st.session_state.previous_mode = "商品详情"
            st.session_state.selected_demo_toy_id = toy["product_id"]
            st.session_state.mode = "玩法演示"
            st.rerun()

    st.markdown("")

    section_col1, section_col2, section_col3 = st.columns(3)

    with section_col1:
        st.markdown(
            f"""
            <div class="detail-section-card">
                <div class="detail-section-title">🎮 玩法说明</div>
                <div class="detail-section-text">
                    {toy['demo_script']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with section_col2:
        st.markdown(
            f"""
            <div class="detail-section-card">
                <div class="detail-section-title">🛡️ 安全提示</div>
                <div class="detail-section-text">
                    {toy['safety_notes']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with section_col3:
        st.markdown(
            f"""
            <div class="detail-section-card">
                <div class="detail-section-title">📍 货架引导</div>
                <div class="detail-section-text">
                    这款商品位于：<br>
                    <b style="font-size: 18px; color: #ea580c;">{toy['shelf_area']}</b><br><br>
                    顾客可以根据货架位置前往对应区域查看实物。
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("")
    show_purchase_actions(
        toy,
        key_prefix=f"detail_purchase_{toy['product_id']}"
    )

def show_toy_card(toy):
    icon = get_toy_icon(toy["category"])

    img_col, info_col = st.columns([0.8, 1.6])

    with img_col:
        st.markdown(
            f"""
            <div style="
                border: 1px solid #e5e7eb;
                border-radius: 16px;
                padding: 24px;
                text-align: center;
                background: #f8fafc;
                min-height: 220px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
            ">
                <div style="font-size: 72px;">{icon}</div>
                <div style="font-size: 16px; font-weight: 600; margin-top: 12px;">
                    商品图片占位
                </div>
                <div style="font-size: 13px; color: #64748b; margin-top: 6px;">
                    后续可替换为真实商品图
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with info_col:
        st.markdown(f"### {toy['toy_name']}")
        st.write(f"**分类：** {toy['category']} / {toy['sub_category']}")
        st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
        st.write(f"**价格范围：** {toy['price_min']} - {toy['price_max']} 元")
        st.write(f"**能力培养：** {toy['ability_focus']}")
        st.write(f"**推荐理由：** {toy['selling_points']}")
        st.write(f"**安全提示：** {toy['safety_notes']}")
        st.write(f"**货架位置：** {toy['shelf_area']}")

    st.markdown("---")

    if st.button(
        "🎬 查看玩法演示",
        key=f"demo_{toy['product_id']}_{st.session_state.mode}"
    ):
        st.session_state.previous_mode = st.session_state.mode
        st.session_state.selected_demo_toy_id = toy["product_id"]
        st.session_state.mode = "玩法演示"
        st.rerun()

def generate_recognition_intro(toy):
    prompt = f"""
你是商场里的智能玩具导购机器人。现在摄像头已经识别出一个玩具，请你基于该玩具信息生成一段自然的现场讲解。

识别出的玩具信息：
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
能力培养：{toy['ability_focus']}
推荐卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
玩法说明：{toy['demo_script']}

回答要求：
1. 先说明你识别到了什么玩具。
2. 说明这个玩具适合什么孩子、能培养什么能力。
3. 简要介绍玩法或亮点。
4. 提醒一个安全或使用注意事项。
5. 告诉顾客货架位置。
6. 最后引导顾客可以继续追问，比如“有没有更便宜的”“哪个更安全”。
7. 语气亲切，像商场导购机器人，不要太长。
"""

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个专业、亲切、可信的中文玩具导购机器人。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content

def generate_guide_response(user_need, candidate_toys):
    toy_text_list = []

    for _, toy in candidate_toys.iterrows():
        toy_text = f"""
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
兴趣标签：{toy['interests']}
能力培养：{toy['ability_focus']}
卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
现场演示话术：{toy['demo_script']}
"""
        toy_text_list.append(toy_text)

    toys_text = "\n".join(toy_text_list)

    prompt = f"""
你是商场里的智能玩具导购机器人。

用户需求：
{user_need}

下面是系统从玩具清单中筛选出的候选玩具。
你只能基于这些候选玩具进行讲解，不能编造新玩具、品牌、库存或精确价格。

候选玩具：
{toys_text}

请生成一段自然的现场导购回答：
1. 先确认用户需求。
2. 推荐 2-3 个最合适的玩具。
3. 说明为什么适合。
4. 提醒安全注意事项。
5. 告诉用户货架位置。
6. 语气亲切、简洁，像商场导购机器人。
"""

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个专业、亲切、可信的中文玩具导购机器人。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


def answer_question_by_catalog(question):
    # 简单关键词匹配：先找和问题相关的玩具
    result = catalog.copy()

    matched = result[
        result["toy_name"].str.contains(question, na=False) |
        result["category"].str.contains(question, na=False) |
        result["sub_category"].str.contains(question, na=False) |
        result["interests"].str.contains(question, na=False) |
        result["tags"].str.contains(question, na=False)
    ]

    # 如果直接匹配不到，就给模型前 8 个代表商品做参考
    if len(matched) == 0:
        matched = catalog.head(8)

    context_list = []
    for _, toy in matched.head(6).iterrows():
        context_list.append(
            f"""
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
"""
        )

    context = "\n".join(context_list)

    prompt = f"""
你是智能玩具导购机器人。请只基于下面玩具清单信息回答用户问题。

用户问题：
{question}

相关玩具信息：
{context}

回答要求：
1. 不要编造清单外商品。
2. 如果信息不足，就说需要工作人员进一步确认。
3. 回答要简洁、自然，适合现场导购。
"""

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个基于商品清单回答问题的玩具导购机器人。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content

def answer_question_by_catalog_with_history(question, qa_messages):
    history_text_list = []

    for msg in qa_messages[-6:]:
        if msg["role"] == "user":
            history_text_list.append(f"用户：{msg['content']}")
        elif msg["role"] == "assistant":
            history_text_list.append(f"机器人：{msg['content']}")

    history_text = "\n".join(history_text_list)

    matched = get_related_toys_for_question(
        question=question,
        qa_messages=qa_messages,
        limit=8
    )

    context_list = []

    for _, toy in matched.head(8).iterrows():
        context_list.append(
            f"""
商品ID：{toy['product_id']}
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
兴趣标签：{toy['interests']}
能力培养：{toy['ability_focus']}
卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
"""
        )

    context = "\n".join(context_list)

    prompt = f"""
你是智能玩具导购机器人。请基于玩具清单和最近对话，连续回答用户问题。

最近对话：
{history_text if history_text else "暂无历史对话"}

用户当前问题：
{question}

相关玩具信息：
{context}

回答要求：
1. 如果用户说“这个、那个、哪个”，要结合最近对话理解。
2. 只能基于相关玩具信息回答，不要编造清单外商品。
3. 如果信息不足，就说需要工作人员进一步确认。
4. 回答要自然、简洁，适合商场现场导购。
5. 如果涉及购买或查找，要告诉用户货架位置。
6. 推荐商品时，优先推荐相关玩具信息中的商品。
"""

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个可以连续对话的中文玩具导购机器人。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    answer = response.choices[0].message.content
    toy_ids = matched.head(3)["product_id"].tolist()

    return answer, toy_ids

def get_related_toys_for_recognition_question(question, base_toy, limit=6):
    question = question.strip()

    base_category = base_toy["category"]
    base_sub_category = base_toy["sub_category"]
    base_price_min = int(base_toy["price_min"])
    base_price_max = int(base_toy["price_max"])
    base_age_min = int(base_toy["age_min"])
    base_age_max = int(base_toy["age_max"])

    matched = catalog.copy()

    # 先默认找同类玩具
    same_category = matched[
        (matched["category"] == base_category) |
        (matched["sub_category"] == base_sub_category)
    ]

    cheaper_words = ["便宜", "更便宜", "低价", "预算低", "价格低"]
    expensive_words = ["贵一点", "更好", "高级", "升级", "预算高"]
    safe_words = ["安全", "安全吗", "更安全"]
    similar_words = ["类似", "同类", "差不多", "还有没有", "推荐"]

    # 用户问更便宜的：优先同类中价格更低的
    if any(word in question for word in cheaper_words):
        cheaper = same_category[
            same_category["price_min"] < base_price_min
        ].sort_values(by="price_min", ascending=True)

        if len(cheaper) > 0:
            return cheaper.head(limit)

        # 如果同类没有更便宜的，就找全库价格更低的
        cheaper_all = matched[
            matched["price_min"] < base_price_min
        ].sort_values(by="price_min", ascending=True)

        if len(cheaper_all) > 0:
            return cheaper_all.head(limit)

    # 用户问升级/更好的：优先同类中价格稍高的
    if any(word in question for word in expensive_words):
        higher = same_category[
            same_category["price_max"] > base_price_max
        ].sort_values(by="price_max", ascending=True)

        if len(higher) > 0:
            return higher.head(limit)

    # 用户问安全：优先同类，并让模型根据 safety_notes 解释
    if any(word in question for word in safe_words):
        if len(same_category) > 0:
            return same_category.head(limit)

    # 用户问类似、还有没有：优先同类
    if any(word in question for word in similar_words):
        if len(same_category) > 0:
            return same_category.head(limit)

    # 如果问题里提到了关键词，就按关键词再检索一遍
    common_keywords = [
        "恐龙", "积木", "磁力片", "小车", "工程车", "科学", "实验", "绘画",
        "娃娃", "机器人", "音乐", "拼图", "户外", "遥控", "毛绒", "篮球",
        "跳绳", "魔方", "电路", "天文", "火山", "考古", "生日", "亲子",
        "益智", "男孩", "女孩"
    ]

    hit_keywords = []
    for kw in common_keywords:
        if kw in question:
            hit_keywords.append(kw)

    if hit_keywords:
        condition = pd.Series(False, index=matched.index)

        for kw in hit_keywords:
            condition = (
                condition |
                matched["toy_name"].str.contains(kw, na=False, regex=False) |
                matched["category"].str.contains(kw, na=False, regex=False) |
                matched["sub_category"].str.contains(kw, na=False, regex=False) |
                matched["interests"].str.contains(kw, na=False, regex=False) |
                matched["tags"].str.contains(kw, na=False, regex=False) |
                matched["selling_points"].str.contains(kw, na=False, regex=False)
            )

        keyword_matched = matched[condition]

        if len(keyword_matched) > 0:
            return keyword_matched.head(limit)

    # 默认返回同类玩具
    if len(same_category) > 0:
        return same_category.head(limit)

    # 实在没有，就返回适龄相近的玩具
    age_related = matched[
        (matched["age_min"] <= base_age_max) &
        (matched["age_max"] >= base_age_min)
    ]

    if len(age_related) > 0:
        return age_related.head(limit)

    return matched.head(limit)


def answer_recognition_question(question, base_toy, recognition_qa_messages):
    related_toys = get_related_toys_for_recognition_question(
        question=question,
        base_toy=base_toy,
        limit=8
    )

    history_text_list = []

    for msg in recognition_qa_messages[-6:]:
        if msg["role"] == "user":
            history_text_list.append(f"用户：{msg['content']}")
        elif msg["role"] == "assistant":
            history_text_list.append(f"机器人：{msg['content']}")

    history_text = "\n".join(history_text_list)

    related_text_list = []

    for _, toy in related_toys.head(8).iterrows():
        related_text_list.append(
            f"""
商品ID：{toy['product_id']}
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
能力培养：{toy['ability_focus']}
卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
"""
        )

    related_text = "\n".join(related_text_list)

    base_toy_text = f"""
当前识别出的玩具：
商品ID：{base_toy['product_id']}
玩具名称：{base_toy['toy_name']}
分类：{base_toy['category']} / {base_toy['sub_category']}
适合年龄：{base_toy['age_min']} - {base_toy['age_max']} 岁
价格范围：{base_toy['price_min']} - {base_toy['price_max']} 元
能力培养：{base_toy['ability_focus']}
卖点：{base_toy['selling_points']}
安全提示：{base_toy['safety_notes']}
货架位置：{base_toy['shelf_area']}
"""

    prompt = f"""
你是商场里的智能玩具导购机器人。用户刚刚通过摄像头识别出了一个玩具，请基于识别结果和玩具知识库回答用户追问。

{base_toy_text}

最近追问历史：
{history_text if history_text else "暂无历史追问"}

用户当前追问：
{question}

可参考的相关玩具：
{related_text}

回答要求：
1. 必须结合“当前识别出的玩具”回答。
2. 如果用户问“有没有更便宜的”，优先推荐价格更低或预算更友好的相关玩具。
3. 如果用户问“哪个更安全”，要结合 safety_notes 说明。
4. 只能基于给出的玩具信息回答，不能编造库存、品牌或清单外商品。
5. 回答要简洁自然，适合商场现场导购。
6. 如果推荐了其他玩具，要说明为什么适合，并告诉货架位置。
"""

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个可以基于摄像头识别结果继续追问的中文玩具导购机器人。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    answer = response.choices[0].message.content
    toy_ids = related_toys.head(3)["product_id"].tolist()

    return answer, toy_ids

def submit_recognition_question(question, base_toy):
    question = question.strip()

    if not question:
        st.warning("请先输入追问内容。")
        return

    st.session_state.recognition_qa_messages.append({
        "role": "user",
        "content": question
    })

    with st.spinner("机器人正在根据识别结果回答..."):
        answer, toy_ids = answer_recognition_question(
            question=question,
            base_toy=base_toy,
            recognition_qa_messages=st.session_state.recognition_qa_messages
        )

    st.session_state.recognition_qa_messages.append({
        "role": "assistant",
        "content": answer,
        "toy_ids": toy_ids
    })

    st.session_state.recognition_latest_answer = answer
    st.session_state.recognition_latest_toy_ids = toy_ids

def submit_qa_question(question):
    question = question.strip()

    if not question:
        st.warning("请先输入问题。")
        return

    st.session_state.voice_status = "回答中"

    st.session_state.qa_messages.append({
        "role": "user",
        "content": question
    })

    with st.spinner("机器人正在思考..."):
        answer, toy_ids = answer_question_by_catalog_with_history(
            question,
            st.session_state.qa_messages
        )

    st.session_state.qa_messages.append({
        "role": "assistant",
        "content": answer,
        "toy_ids": toy_ids
    })

    st.session_state.voice_status = "回答完成"

def submit_qa_question_and_show_answer(question):
    question = question.strip()

    if not question:
        st.warning("请先输入问题。")
        return

    submit_qa_question(question)

    st.session_state.qa_screen = "answer"

# ========== 左侧主菜单 ==========
st.sidebar.header("功能入口")

st.sidebar.write(f"当前功能：**{st.session_state.mode}**")

if st.sidebar.button("🏠 首页", use_container_width=True):
    st.session_state.mode = "首页"
    st.rerun()

if st.sidebar.button("🔍 识别玩具", use_container_width=True):
    st.session_state.mode = "识别玩具"
    st.rerun()

if st.sidebar.button("🎁 帮我选玩具", use_container_width=True):
    st.session_state.mode = "选购玩具"
    st.rerun()

if st.sidebar.button("💬 问机器人", use_container_width=True):
    st.session_state.mode = "提问咨询"
    st.session_state.qa_screen = "ask"
    st.session_state.voice_status = "待机中"
    st.rerun()

if st.sidebar.button("🔥 热门玩具", use_container_width=True):
    st.session_state.mode = "热门玩具"
    st.rerun()

# ========== 固定在侧边栏的小玩语音入口 ==========
st.sidebar.markdown("---")

with st.sidebar:
    if not st.session_state.xiaowan_awake:
        st.markdown("### 🎤 唤醒小玩")
        st.caption("请先说：小玩 / 小玩你好 / 小玩小玩")

        wake_text = real_voice_input(
            label="🎤 唤醒小玩",
            key=f"xiaowan_wake_{st.session_state.mode}_{st.session_state.xiaowan_listen_count}"
        )

        if wake_text:
            st.success(f"识别到：{wake_text}")

            if wake_text != st.session_state.xiaowan_last_wake_text:
                st.session_state.xiaowan_last_wake_text = wake_text

                if is_xiaowan_wake_word(wake_text):
                    command_after_wake = remove_xiaowan_wake_word(wake_text)

                    if not command_after_wake:
                        st.session_state.xiaowan_awake = True
                        st.session_state.xiaowan_feedback = "小玩在，请继续说您的指令。"
                        st.session_state.xiaowan_listen_count += 1
                        st.rerun()
                    else:
                        st.session_state.xiaowan_listen_count += 1
                        handle_xiaowan_command(wake_text)
                else:
                    st.session_state.xiaowan_feedback = "没有检测到唤醒词，请先说：小玩。"
                    st.session_state.xiaowan_listen_count += 1
                    st.rerun()

    else:
        st.markdown("### 🎙️ 小玩已唤醒")
        st.caption("请继续说指令，例如：打开摄像头、推荐恐龙玩具、带我去货架。")

        command_text = real_voice_input(
            label="🎙️ 请说指令",
            key=f"xiaowan_command_{st.session_state.mode}_{st.session_state.xiaowan_listen_count}"
        )

        if command_text:
            st.success(f"指令：{command_text}")

            if command_text != st.session_state.xiaowan_last_command_text:
                st.session_state.xiaowan_last_command_text = command_text
                st.session_state.xiaowan_listen_count += 1
                handle_xiaowan_command(command_text)

        if st.button("取消唤醒", use_container_width=True, key="cancel_xiaowan_awake"):
            st.session_state.xiaowan_awake = False
            st.session_state.xiaowan_feedback = "已取消唤醒。"
            st.session_state.xiaowan_listen_count += 1
            st.rerun()

    if st.session_state.xiaowan_feedback:
        st.info(st.session_state.xiaowan_feedback)
# ========== 首页 ==========
if st.session_state.mode == "首页":

    st.markdown(
        """
        <div style="height: 55px;"></div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        home_click_card(
            icon="🎁",
            title="帮我选玩具",
            desc="根据孩子年龄、预算、兴趣和购买用途，智能推荐合适的玩具。",
            tag="开始推荐",
            page_key="choose",
            color_class=""
        )

    with col2:
        home_click_card(
            icon="🔍",
            title="识别玩具",
            desc="拍摄玩具照片，识别商品信息，并查看对应的详情和玩法。",
            tag="打开摄像头",
            page_key="recognize",
            color_class="blue"
        )

    col3, col4 = st.columns(2)

    with col3:
        home_click_card(
            icon="💬",
            title="问机器人",
            desc="连续询问玩法、适龄、安全性、价格范围和货架位置。",
            tag="开始问答",
            page_key="qa",
            color_class="green"
        )

    with col4:
        home_click_card(
            icon="🔥",
            title="热门玩具",
            desc="快速浏览热门推荐，适合顾客不知道买什么时直接查看。",
            tag="查看热门",
            page_key="hot",
            color_class="red"
        )

# ========== 热门玩具 ==========
elif st.session_state.mode == "热门玩具":
    st.subheader("🔥 热门玩具")

    st.write("根据不同购买场景快速浏览玩具，点击商品可以进入详情页。")

    selected_tab = ui.tabs(
        options=["全部热门", "生日礼物", "科学探索", "亲子互动", "低龄安全"],
        default_value="全部热门",
        key="hot_toy_tabs"
    )

    if selected_tab == "全部热门":
        popular_toys = catalog.head(8)

    elif selected_tab == "生日礼物":
        popular_toys = catalog[
            catalog["purchase_scenarios"].str.contains("生日礼物", na=False)
        ].head(8)

    elif selected_tab == "科学探索":
        popular_toys = catalog[
            catalog["category"].str.contains("科学探索", na=False)
        ].head(8)

    elif selected_tab == "亲子互动":
        popular_toys = catalog[
            catalog["purchase_scenarios"].str.contains("亲子互动", na=False)
        ].head(8)

    elif selected_tab == "低龄安全":
        popular_toys = catalog[
            catalog["age_min"] <= 3
        ].head(8)

    else:
        popular_toys = catalog.head(8)

    if len(popular_toys) == 0:
        st.warning("当前分类下暂时没有匹配的热门玩具。")

    else:
        for row_start in range(0, len(popular_toys), 3):
            cols = st.columns(3)
            row_toys = popular_toys.iloc[row_start:row_start + 3]

            for col_index, (_, toy) in enumerate(row_toys.iterrows()):
                with cols[col_index]:
                    icon = get_toy_icon(toy["category"])

                    st.markdown(
                        f"""
                        <div class="hot-toy-card">
                            <div style="font-size: 34px; margin-bottom: 8px;">{icon}</div>
                            <div class="hot-toy-name">{toy['toy_name']}</div>
                            <div class="hot-toy-meta">
                                <b>分类：</b>{toy['category']} / {toy['sub_category']}<br>
                                <b>适龄：</b>{toy['age_min']} - {toy['age_max']} 岁<br>
                                <b>价格：</b>{toy['price_min']} - {toy['price_max']} 元<br>
                                <b>货架：</b>{toy['shelf_area']}
                            </div>
                            <div class="hot-toy-point">
                                {toy['selling_points']}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    if ui.button(
                        text="查看商品详情",
                        variant="outline",
                        class_name="w-full",
                        key=f"hot_detail_{selected_tab}_{toy['product_id']}"
                    ):
                        go_to_detail_page(toy)

# ========== 商品详情页 ==========
elif st.session_state.mode == "商品详情":
    toy_id = st.session_state.selected_detail_toy_id

    if toy_id is None:
        st.warning("还没有选择商品。")

        if st.button("返回首页"):
            st.session_state.mode = "首页"
            st.rerun()

    else:
        toy_data = catalog[catalog["product_id"] == toy_id]

        if len(toy_data) == 0:
            st.error("没有找到该商品信息。")

            if st.button("返回首页"):
                st.session_state.mode = "首页"
                st.rerun()

        else:
            toy = toy_data.iloc[0]

            top_col1, top_col2 = st.columns([1, 5])

            with top_col1:
                if st.button("← 返回", use_container_width=True, key=f"detail_back_{toy['product_id']}"):
                    st.session_state.mode = st.session_state.previous_mode
                    st.rerun()

            with top_col2:
                st.write("")

            show_product_detail_page(toy)

# ========== 玩法演示页面 ==========
elif st.session_state.mode == "玩法演示":
    st.subheader("🎬 玩法演示")

    toy_id = st.session_state.selected_demo_toy_id

    if toy_id is None:
        st.warning("还没有选择要演示的玩具。")

        if st.button("返回首页"):
            st.session_state.mode = "首页"
            st.rerun()

    else:
        toy_data = catalog[catalog["product_id"] == toy_id]

        if len(toy_data) == 0:
            st.error("没有找到该玩具的演示信息。")

            if st.button("返回首页"):
                st.session_state.mode = "首页"
                st.rerun()

        else:
            toy = toy_data.iloc[0]

            top_col1, top_col2 = st.columns([1, 1.3])

            with top_col1:
                icon = get_toy_icon(toy["category"])

                st.markdown(
                    f"""
                    <div style="
                        border: 1px solid #e5e7eb;
                        border-radius: 18px;
                        padding: 36px;
                        text-align: center;
                        background: #f8fafc;
                        min-height: 260px;
                        display: flex;
                        flex-direction: column;
                        justify-content: center;
                        align-items: center;
                    ">
                        <div style="font-size: 96px;">{icon}</div>
                        <div style="font-size: 18px; font-weight: 700; margin-top: 12px;">
                            {toy['toy_name']}
                        </div>
                        <div style="font-size: 14px; color: #64748b; margin-top: 6px;">
                            商品演示占位图
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with top_col2:
                st.markdown(f"## {toy['toy_name']}")
                st.write(f"**分类：** {toy['category']} / {toy['sub_category']}")
                st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
                st.write(f"**能力培养：** {toy['ability_focus']}")
                st.write(f"**货架位置：** {toy['shelf_area']}")

            st.divider()

            st.markdown("## ▶️ 图文玩法演示")

            st.info("当前版本暂无真实商品视频，先使用图文讲解替代。后续可替换为商品短视频或 3D 展示。")

            st.markdown(
                f"""
                <div style="
                    border: 1px solid #fed7aa;
                    border-radius: 18px;
                    padding: 22px;
                    background: #fff7ed;
                    margin-top: 12px;
                ">
                    <div style="font-size: 18px; font-weight: 800; margin-bottom: 10px;">
                        现场演示建议
                    </div>
                    <div style="font-size: 16px; line-height: 1.9;">
                        {toy['demo_script']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            show_purchase_actions(
                toy,
                key_prefix=f"demo_purchase_{toy['product_id']}"
            )

            back_col1, back_col2 = st.columns([1, 1])

            with back_col1:
                if st.button("返回上一页"):
                    st.session_state.mode = st.session_state.previous_mode
                    st.rerun()

            with back_col2:
                if st.button("返回首页"):
                    st.session_state.mode = "首页"
                    st.rerun()

# ========== 模块一：识别玩具 ==========
elif st.session_state.mode == "识别玩具":
    st.subheader("🔍 玩具识别")

    st.write("请将玩具放到摄像头前，拍照后系统会显示识别结果。")

    camera_col, result_col = st.columns([1, 1.2])

    with camera_col:
        st.markdown("## 📷 摄像头识别入口")

        camera_image = st.camera_input("请拍摄玩具照片")

        if camera_image is None:
            st.info("等待拍摄玩具照片。")

            if st.session_state.recognition_status == "识别成功":
                st.success("已存在上一次识别结果，可在右侧查看。")
        else:
            st.image(camera_image, caption="已拍摄的玩具照片", use_container_width=True)

            st.markdown("### 当前识别状态")
            st.write("状态：**等待确认模拟结果**")

            st.warning("当前演示版本暂未接入真实视觉模型，下面使用下拉框模拟识别结果。")

            simulated_toy_name = st.selectbox(
                "模拟识别结果",
                catalog["toy_name"].tolist(),
                key="simulated_toy_name"
            )

            confirm_col, fail_col = st.columns(2)

            with confirm_col:
                confirm_button = st.button("确认识别结果", key="confirm_recognition", use_container_width=True)

            with fail_col:
                fail_button = st.button("模拟识别失败", key="fail_recognition", use_container_width=True)

            if confirm_button:
                toy = catalog[catalog["toy_name"] == simulated_toy_name].iloc[0]

                st.session_state.recognized_toy_id = toy["product_id"]
                st.session_state.recognition_status = "识别成功"

                # 每次确认新的识别结果时，清空上一次识别问答和讲解
                st.session_state.recognition_qa_messages = []
                st.session_state.recognition_latest_answer = ""
                st.session_state.recognition_latest_toy_ids = []
                st.session_state.recognition_intro_text = ""
                st.session_state.voice_status = "待机中"

                st.success(f"已确认识别结果：{toy['toy_name']}")
            if fail_button:
                st.session_state.recognized_toy_id = None
                st.session_state.recognition_status = "识别失败"
                st.session_state.recognition_qa_messages = []
                st.session_state.recognition_latest_answer = ""
                st.session_state.recognition_latest_toy_ids = []
                st.session_state.recognition_intro_text = ""
                st.session_state.voice_status = "待机中"

                st.warning("已模拟识别失败。")

    with result_col:
        st.markdown("## 🧾 识别结果")

        if st.session_state.recognition_status == "未开始":
            st.info("请先在左侧拍摄玩具照片。")

        elif st.session_state.recognition_status == "识别失败":
            st.error("没有识别到明确玩具，请调整角度或重新拍摄。")

            st.write("可能原因：")
            st.write("- 玩具没有完全出现在画面中")
            st.write("- 光线过暗或反光明显")
            st.write("- 玩具和背景太接近")
            st.write("- 当前商品暂未录入识别库")

            retry_col, home_col = st.columns(2)

            with retry_col:
                if st.button("重新识别", key="retry_after_fail", use_container_width=True):
                    st.session_state.recognized_toy_id = None
                    st.session_state.recognition_status = "未开始"
                    st.session_state.recognition_qa_messages = []
                    st.session_state.recognition_latest_answer = ""
                    st.session_state.recognition_latest_toy_ids = []
                    st.session_state.recognition_intro_text = ""
                    st.session_state.voice_status = "待机中"

                    st.session_state.purchase_action_type = ""
                    st.session_state.purchase_action_toy_id = ""
                    st.session_state.purchase_action_source = ""

                    st.rerun()

            with home_col:
                if st.button("返回首页", key="back_home_after_fail", use_container_width=True):
                    st.session_state.recognized_toy_id = None
                    st.session_state.recognition_status = "未开始"
                    st.session_state.mode = "首页"
                    st.rerun()
                    
        elif st.session_state.recognition_status == "识别成功":
            toy_id = st.session_state.recognized_toy_id
            toy_data = catalog[catalog["product_id"] == toy_id]

            if len(toy_data) == 0:
                st.error("没有找到该玩具的信息。")
            else:
                toy = toy_data.iloc[0]

                st.success(f"识别成功：{toy['toy_name']}")

                st.markdown("## 商品详情")
                st.write(f"**商品名称：** {toy['toy_name']}")
                st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
                st.write(f"**推荐理由：** {toy['selling_points']}")
                st.write(f"**货架位置：** {toy['shelf_area']}")

                if st.button("进入商品详情页", key=f"recognized_detail_{toy['product_id']}", use_container_width=True):
                    go_to_detail_page(toy)

                show_purchase_actions(
                    toy,
                    key_prefix=f"recognition_purchase_{toy['product_id']}"
                )

                st.markdown("## 🤖 机器人讲解")

                if not st.session_state.recognition_intro_text:
                    with st.spinner("机器人正在生成识别讲解..."):
                        try:
                            intro_text = generate_recognition_intro(toy)
                            st.session_state.recognition_intro_text = intro_text

                        except Exception as e:
                            st.session_state.recognition_intro_text = ""
                            st.error("机器人讲解生成失败，请检查 DeepSeek API Key、网络或余额。")
                            st.write(e)

                if st.session_state.recognition_intro_text:
                    st.markdown(st.session_state.recognition_intro_text)

                st.divider()

                st.markdown("## 💬 识别后继续问机器人")
                st.caption("可以继续追问：有没有更便宜的？哪个更安全？有没有类似的？货架在哪里？")

                recognition_follow_col1, recognition_follow_col2 = st.columns([1, 1])

                with recognition_follow_col1:
                    st.markdown("### 🎤 语音追问")

                    recognition_voice_text = real_voice_input(
                        label="🎤 开始语音追问",
                        key=f"recognition_voice_real_{toy['product_id']}_{len(st.session_state.recognition_qa_messages)}"
                    )

                    if recognition_voice_text:
                        st.success(f"识别结果：{recognition_voice_text}")

                        last_key = f"last_recognition_voice_text_{toy['product_id']}"

                        if st.session_state.get(last_key) != recognition_voice_text:
                            st.session_state[last_key] = recognition_voice_text
                            submit_recognition_question(recognition_voice_text, toy)
                            st.session_state.voice_status = "回答完成"
                            st.rerun()

                with recognition_follow_col2:
                    st.markdown("### ⌨️ 文字追问")

                    with st.form("recognition_text_follow_form", clear_on_submit=True):
                        recognition_text_question = st.text_input(
                            "请输入追问内容",
                            placeholder="例如：有没有更便宜的？"
                        )

                        recognition_text_submitted = st.form_submit_button(
                            "提交追问",
                            use_container_width=True
                        )

                    if recognition_text_submitted:
                        submit_recognition_question(recognition_text_question, toy)
                        st.rerun()

                if st.session_state.recognition_latest_answer:
                    st.markdown("### 机器人回答")

                    safe_recognition_answer = html.escape(
                        st.session_state.recognition_latest_answer
                    ).replace("\n", "<br>")

                    st.markdown(
                        f"""
                <div class="kiosk-answer-card">
                    <div class="kiosk-answer-label">基于识别结果的回答</div>
                    <div class="kiosk-answer-text">
                        {safe_recognition_answer}
                    </div>
                </div>
                        """,
                        unsafe_allow_html=True
                    )

                    if st.session_state.recognition_latest_toy_ids:
                        related_toys = catalog[
                            catalog["product_id"].isin(st.session_state.recognition_latest_toy_ids)
                        ]

                        if len(related_toys) > 0:
                            st.markdown("### 相关玩具")

                            rec_card_cols = st.columns(min(len(related_toys), 3))

                            for i, (_, related_toy) in enumerate(related_toys.head(3).iterrows()):
                                with rec_card_cols[i]:
                                    button_key = f"recognition_card_{toy['product_id']}_{i}_{related_toy['product_id']}_{len(st.session_state.recognition_qa_messages)}"

                                    show_mini_toy_card(
                                        related_toy,
                                        button_key=button_key
                                    )

                if st.button("重新识别", key="reset_recognition"):
                    st.session_state.recognized_toy_id = None
                    st.session_state.recognition_status = "未开始"
                    st.session_state.recognition_qa_messages = []
                    st.session_state.recognition_latest_answer = ""
                    st.session_state.recognition_latest_toy_ids = []
                    st.session_state.recognition_intro_text = ""

                    st.session_state.purchase_action_type = ""
                    st.session_state.purchase_action_toy_id = ""
                    st.session_state.purchase_action_source = ""

                    st.session_state.voice_status = "待机中"
                    st.rerun()

        else:
            st.info("请在左侧确认识别结果。")

# ========== 模块二：选购玩具 ==========
elif st.session_state.mode == "选购玩具":
    st.subheader("🎁 选购玩具")

    left_col, right_col = st.columns([1, 1.3])

    with left_col:
        st.markdown("## 需求询问")

        child_age = st.slider(
            "孩子年龄",
            min_value=0,
            max_value=12,
            value=5,
            step=1
        )

        max_budget = st.slider(
            "最高预算 / 元",
            min_value=20,
            max_value=500,
            value=150,
            step=10
        )

        purpose = st.selectbox(
            "购买用途",
            ["生日礼物", "益智学习", "亲子互动", "日常玩具", "节日礼物", "户外活动"]
        )

        all_categories = sorted(catalog["category"].unique().tolist())

        selected_categories = st.multiselect(
            "玩具分类",
            all_categories,
            default=[]
        )

        interest_keyword = st.text_input(
            "兴趣关键词",
            placeholder="例如：恐龙、积木、小车、科学实验"
        )

        gender_preference = st.radio(
            "偏好",
            ["不限", "偏男孩", "偏女孩"]
        )

        filter_button = st.button("生成推荐结果")

    with right_col:
        st.markdown("## 推荐结果")

        if filter_button:
            result = catalog.copy()

            # 年龄筛选
            result = result[
                (result["age_min"] <= child_age) &
                (result["age_max"] >= child_age)
            ]

            # 预算筛选
            result = result[result["price_min"] <= max_budget]

            # 分类筛选
            if selected_categories:
                result = result[result["category"].isin(selected_categories)]

            # 兴趣关键词筛选
            if interest_keyword.strip():
                keyword = interest_keyword.strip()
                result = result[
                    result["interests"].str.contains(keyword, na=False) |
                    result["tags"].str.contains(keyword, na=False) |
                    result["toy_name"].str.contains(keyword, na=False)
                ]

            # 性别偏好筛选
            if gender_preference != "不限":
                result = result[
                    (result["gender_preference"] == gender_preference) |
                    (result["gender_preference"] == "不限")
                ]

            # 保存筛选结果
            st.session_state.filtered_result = result
            st.session_state.guide_text = ""

            # 如果筛选到商品，自动生成导购讲解
            if len(result) > 0:
                user_need = f"""
孩子年龄：{child_age} 岁
最高预算：{max_budget} 元
购买用途：{purpose}
分类选择：{', '.join(selected_categories) if selected_categories else '不限'}
兴趣关键词：{interest_keyword if interest_keyword else '未指定'}
偏好：{gender_preference}
"""

                with st.spinner("正在生成智能导购讲解..."):
                    try:
                        guide_text = generate_guide_response(
                            user_need=user_need,
                            candidate_toys=result.head(3)
                        )
                        st.session_state.guide_text = guide_text

                    except Exception as e:
                        st.session_state.guide_text = ""
                        st.error("智能导购讲解生成失败，请检查 DeepSeek API Key、网络或余额。")
                        st.write(e)

        result = st.session_state.filtered_result

        if result is None:
            st.info("请先填写左侧需求，然后点击“生成推荐结果”。")

        elif len(result) == 0:
            st.warning("暂时没有完全匹配的玩具，可以放宽预算、分类或兴趣关键词。")

        else:
            st.write(f"共找到 **{len(result)}** 个符合条件的玩具。")

            # 先显示 AI 导购讲解
            if st.session_state.guide_text:
                st.markdown("## 🤖 智能导购讲解")
                st.markdown(st.session_state.guide_text)
                st.divider()

            # 再显示商品候选
            st.markdown("## 📦 推荐商品详情")

            for _, toy in result.head(3).iterrows():
                with st.expander(f"{toy['toy_name']}", expanded=True):
                    st.write(f"**分类：** {toy['category']} / {toy['sub_category']}")
                    st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
                    st.write(f"**价格范围：** {toy['price_min']} - {toy['price_max']} 元")
                    st.write(f"**推荐理由：** {toy['selling_points']}")
                    st.write(f"**货架位置：** {toy['shelf_area']}")

                    if st.button(
                        "查看商品详情",
                        key=f"recommend_detail_{toy['product_id']}",
                        use_container_width=True
                    ):
                        go_to_detail_page(toy)
# ========== 模块三：提问咨询 ==========
elif st.session_state.mode == "提问咨询":

    # ========== 问机器人入口页 ==========
    if st.session_state.qa_screen == "ask":
        st.markdown('<div class="kiosk-qa-wrap">', unsafe_allow_html=True)

        st.markdown(
            """
            <div class="kiosk-qa-card">
                <div class="kiosk-qa-icon">💬</div>
                <div class="kiosk-qa-title">想了解什么玩具？</div>
                <div class="kiosk-qa-subtitle">
                    您可以询问玩具推荐、适合年龄、安全性、玩法、价格范围和货架位置。
                    例如：“有没有适合 5 岁孩子的恐龙玩具？”
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("</div>", unsafe_allow_html=True)

        input_col1, input_col2 = st.columns([1, 1])

        with input_col1:
            st.markdown(
                """
                <div class="kiosk-qa-input-panel">
                    <div style="font-size: 22px; font-weight: 950; color: #0f172a; margin-bottom: 8px;">
                        🎤 语音提问
                    </div>
                    <div class="kiosk-small-note">
                        点击按钮后，浏览器会调用麦克风进行真实语音识别。
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            voice_text = real_voice_input(
                label="🎤 开始语音提问",
                key="qa_first_voice_real"
            )

            if voice_text:
                st.success(f"识别结果：{voice_text}")

                last_key = "last_qa_first_voice_text"

                if st.session_state.get(last_key) != voice_text:
                    st.session_state[last_key] = voice_text
                    submit_qa_question_and_show_answer(voice_text)
                    st.rerun()

        with input_col2:
            st.markdown(
                """
                <div class="kiosk-qa-input-panel">
                    <div style="font-size: 22px; font-weight: 950; color: #0f172a; margin-bottom: 8px;">
                        ⌨️ 文字提问
                    </div>
                    <div class="kiosk-small-note">
                        输入问题后，系统会进入单独回答页。
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            with st.form("kiosk_first_text_form", clear_on_submit=True):
                text_question = st.text_input(
                    "请输入你的问题",
                    placeholder="例如：有没有适合作为生日礼物的玩具？"
                )

                submitted = st.form_submit_button("提交问题", use_container_width=True)

            if submitted:
                submit_qa_question_and_show_answer(text_question)
                st.rerun()

    # ========== 回答页 ==========
    elif st.session_state.qa_screen == "answer":
        st.markdown('<div class="kiosk-answer-wrap">', unsafe_allow_html=True)

        top_col1, top_col2, top_col3 = st.columns([1, 1, 1])

        with top_col1:
            if st.button("← 返回重新提问", use_container_width=True, key="kiosk_back_to_ask"):
                st.session_state.qa_screen = "ask"
                st.session_state.voice_status = "待机中"
                st.rerun()

        with top_col2:
            if st.button("清空对话", use_container_width=True, key="kiosk_clear_qa"):
                st.session_state.qa_messages = []
                st.session_state.qa_screen = "ask"
                st.session_state.voice_status = "待机中"
                st.rerun()

        with top_col3:
            if st.button("返回首页", use_container_width=True, key="kiosk_qa_home"):
                st.session_state.mode = "首页"
                st.session_state.qa_screen = "ask"
                st.rerun()

        assistant_items = [
            (idx, msg)
            for idx, msg in enumerate(st.session_state.qa_messages)
            if msg.get("role") == "assistant"
        ]

        if len(assistant_items) == 0:
            st.warning("还没有回答内容。")

            if st.button("去提问", use_container_width=True, key="kiosk_go_ask_empty"):
                st.session_state.qa_screen = "ask"
                st.rerun()

        else:
            latest_assistant_index, latest_assistant = assistant_items[-1]

            latest_user_question = ""

            for msg in reversed(st.session_state.qa_messages[:latest_assistant_index]):
                if msg.get("role") == "user":
                    latest_user_question = msg.get("content", "")
                    break

            safe_question = html.escape(latest_user_question)

            answer_text = latest_assistant.get("content", "")
            safe_answer = html.escape(answer_text).replace("\n", "<br>")

            st.markdown(
                f"""
            <div class="kiosk-answer-card">
                <div class="kiosk-question-label">用户问题</div>
                <div class="kiosk-question-text">{safe_question}</div>
            </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                f"""
            <div class="kiosk-answer-card">
                <div class="kiosk-answer-label">机器人回答</div>
                <div class="kiosk-answer-text">
                    {safe_answer}
                </div>
            </div>
                """,
                unsafe_allow_html=True
            )

            toy_ids = latest_assistant.get("toy_ids", [])

            if toy_ids:
                toy_cards = catalog[catalog["product_id"].isin(toy_ids)]

                if len(toy_cards) > 0:
                    st.markdown("### 相关玩具")

                    card_cols = st.columns(min(len(toy_cards), 3))

                    for i, (_, toy) in enumerate(toy_cards.head(3).iterrows()):
                        with card_cols[i]:
                            button_key = f"kiosk_qa_card_{latest_assistant_index}_{i}_{toy['product_id']}_{len(st.session_state.qa_messages)}"

                            show_mini_toy_card(
                                toy,
                                button_key=button_key
                            )

            st.markdown(
                """
                <div class="kiosk-follow-panel">
                    <div class="kiosk-follow-title">继续追问</div>
                    <div class="kiosk-small-note">
                        可以继续追问“哪个更安全？”、“货架在哪里？”、“有没有更便宜的？”。
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            follow_col1, follow_col2 = st.columns([1, 1])

            with follow_col1:
                st.markdown("### 🎤 语音追问")

                follow_voice_text = real_voice_input(
                    label="🎤 开始语音追问",
                    key=f"qa_follow_voice_real_{len(st.session_state.qa_messages)}"
                )

                if follow_voice_text:
                    st.success(f"识别结果：{follow_voice_text}")

                    last_key = "last_qa_follow_voice_text"

                    if st.session_state.get(last_key) != follow_voice_text:
                        st.session_state[last_key] = follow_voice_text
                        submit_qa_question_and_show_answer(follow_voice_text)
                        st.rerun()

            with follow_col2:
                st.markdown("### ⌨️ 文字追问")

                with st.form("kiosk_follow_text_form", clear_on_submit=True):
                    follow_text_question = st.text_input(
                        "请输入追问内容",
                        placeholder="例如：货架在哪里？"
                    )

                    follow_submitted = st.form_submit_button("提交追问", use_container_width=True)

                if follow_submitted:
                    submit_qa_question_and_show_answer(follow_text_question)
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)
