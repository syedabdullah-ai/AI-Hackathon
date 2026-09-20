import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import io
import os
import re
import json
from io import BytesIO
from datetime import datetime
import base64
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=Path(__file__).with_name(".env"), override=True)
except Exception:
    pass

try:
    import requests
except Exception:
    requests = None

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="Data Analysis Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- CUSTOM CSS --------------------
def load_css():
    st.markdown("""
    <style>
        /* ---------- GLOBAL ---------- */
        .stApp {
            background-image:
                radial-gradient(circle at top left, rgba(108,140,255,0.22), transparent 28%),
                radial-gradient(circle at 82% 10%, rgba(167,139,250,0.16), transparent 24%),
                linear-gradient(135deg, #0d1426 0%, #0b0e17 45%, #140f24 100%);
            background-attachment: fixed;
            font-family: 'Inter', sans-serif;
        }
        .main > div {
            padding: 0 1rem;
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.2rem;
            max-width: 1400px;
            animation: pageFadeIn 0.7s ease both;
        }
        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(8, 12, 22, 0.98), rgba(17, 23, 39, 0.96));
            border-right: 1px solid rgba(167, 139, 250, 0.2);
        }
        section[data-testid="stSidebar"] > div {
            padding-top: 0.8rem;
        }
        .sidebar-card {
            background: linear-gradient(135deg, rgba(21, 29, 50, 0.94), rgba(15, 20, 35, 0.9));
            border: 1px solid rgba(108, 140, 255, 0.18);
            border-radius: 16px;
            padding: 0.9rem;
            margin-bottom: 0.8rem;
            box-shadow: 0 10px 24px rgba(0,0,0,0.18);
        }
        .sidebar-section-title {
            font-size: 0.95rem;
            font-weight: 700;
            color: #f4f7ff;
            margin-bottom: 0.35rem;
        }
        .sidebar-list-item {
            color: #9fb0d7;
            font-size: 0.86rem;
            margin-bottom: 0.35rem;
            line-height: 1.45;
        }
        .stButton > button, .stDownloadButton > button {
            transition: transform 0.25s ease, box-shadow 0.25s ease, filter 0.25s ease;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            transform: translateY(-2px);
            filter: brightness(1.05);
        }
        .stTextInput > div > div > input:focus, .stSelectbox > div > div > div:focus-within {
            border-color: rgba(108,140,255,0.55);
            box-shadow: 0 0 0 3px rgba(108,140,255,0.14);
            outline: none;
        }
        [data-testid="stFileUploader"] > div:hover {
            transform: translateY(-2px);
            border-color: rgba(108,140,255,0.45);
        }
        /* Cards */
        .css-1r6slb0, .css-1v3fvcr, .css-1d391kg {
            background: rgba(19, 26, 43, 0.74) !important;
            backdrop-filter: blur(14px);
            border: 1px solid rgba(42, 58, 92, 0.38);
            border-radius: 20px;
            box-shadow: 0 18px 40px -16px rgba(0,0,0,0.65);
        }
        /* Buttons */
        .stButton button {
            background: linear-gradient(135deg, #6c8cff, #a78bfa);
            color: white;
            border: none;
            border-radius: 14px;
            font-weight: 600;
            transition: all 0.3s ease;
            box-shadow: 0 6px 20px rgba(108,140,255,0.3);
        }
        .stButton button:hover {
            transform: translateY(-2px) scale(1.02);
            box-shadow: 0 10px 30px rgba(108,140,255,0.5);
        }
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: rgba(19, 26, 43, 0.82);
            border-radius: 16px;
            padding: 6px;
            border: 1px solid rgba(42,58,92,0.4);
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.04);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 12px;
            padding: 10px 24px;
            font-weight: 600;
            color: #8899bb;
            transition: 0.3s;
        }
        .stTabs [data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(135deg, #6c8cff, #a78bfa);
            color: white;
            box-shadow: 0 6px 24px rgba(108,140,255,0.3);
        }
        /* Headers */
        h1, h2, h3 {
            font-weight: 700;
            letter-spacing: -0.02em;
        }
        .glow-text {
            background: linear-gradient(135deg, #6c8cff, #a78bfa, #ff7eb3);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        /* Metrics */
        .metric-card {
            background: rgba(19,26,43,0.6);
            border-radius: 16px;
            padding: 16px 20px;
            border: 1px solid rgba(42,58,92,0.3);
            transition: 0.3s;
        }
        .metric-card {
            animation: cardFadeIn 0.6s ease both;
        }
        .metric-card:hover {
            border-color: #6c8cff;
            transform: translateY(-4px);
            box-shadow: 0 12px 32px rgba(0,0,0,0.4);
        }
        .analysis-panel {
            background: rgba(19,26,43,0.66);
            border: 1px solid rgba(42,58,92,0.36);
            border-radius: 18px;
            padding: 1rem 1.1rem;
            margin-top: 0.85rem;
            box-shadow: 0 12px 30px rgba(0,0,0,0.2);
            animation: panelSlideIn 0.55s ease both;
        }
        .panel-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #f2f6ff;
            margin-bottom: 0.55rem;
        }
        .panel-subtitle {
            color: #8ea0c7;
            font-size: 0.92rem;
            margin-bottom: 0.8rem;
        }
        .info-pill {
            display: inline-block;
            padding: 0.35rem 0.6rem;
            margin-right: 0.4rem;
            margin-bottom: 0.4rem;
            border-radius: 999px;
            background: rgba(108,140,255,0.12);
            color: #d8e3ff;
            font-size: 0.8rem;
            border: 1px solid rgba(108,140,255,0.2);
        }
        .insight-card {
            background: linear-gradient(135deg, rgba(108,140,255,0.12), rgba(167,139,250,0.1));
            border: 1px solid rgba(108,140,255,0.22);
            border-radius: 16px;
            padding: 1rem;
            height: 100%;
        }
        .insight-title {
            font-size: 0.9rem;
            color: #aebbd7;
            margin-bottom: 0.35rem;
            font-weight: 600;
        }
        .insight-value {
            font-size: 1.15rem;
            font-weight: 700;
            color: #f5f8ff;
            margin-bottom: 0.25rem;
        }
        .insight-desc {
            font-size: 0.85rem;
            color: #8fa2c9;
        }
        .health-score {
            font-size: 2.2rem;
            font-weight: 800;
            background: linear-gradient(135deg, #6c8cff, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        .health-bar {
            height: 8px;
            background: rgba(255,255,255,0.08);
            border-radius: 999px;
            overflow: hidden;
            margin-top: 0.55rem;
        }
        .health-bar > div {
            height: 100%;
            border-radius: inherit;
            background: linear-gradient(90deg, #6c8cff, #a78bfa);
        }
        .recommendation-card {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(108,140,255,0.18);
            border-radius: 14px;
            padding: 0.8rem 0.9rem;
            margin-bottom: 0.6rem;
        }
        .recommendation-icon {
            color: #8fb8ff;
            font-weight: 700;
            margin-right: 0.35rem;
        }
        .story-card {
            background: linear-gradient(135deg, rgba(108,140,255,0.14), rgba(167,139,250,0.1));
            border: 1px solid rgba(108,140,255,0.22);
            border-radius: 16px;
            padding: 1rem 1.1rem;
            margin-bottom: 0.8rem;
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.04);
        }
        .story-text {
            color: #e9f0ff;
            line-height: 1.6;
            font-size: 0.95rem;
        }
        .section-hero {
            background: linear-gradient(135deg, rgba(108,140,255,0.16), rgba(167,139,250,0.11));
            border: 1px solid rgba(108,140,255,0.24);
            border-radius: 16px;
            padding: 0.8rem 0.95rem;
            margin-bottom: 0.7rem;
        }
        .section-hero-title {
            font-size: 0.95rem;
            font-weight: 700;
            color: #f4f7ff;
        }
        .section-hero-subtitle {
            font-size: 0.82rem;
            color: #9fb0d7;
            margin-top: 0.2rem;
        }
        .qa-card {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(108,140,255,0.16);
            border-radius: 14px;
            padding: 0.8rem 0.9rem;
            margin-bottom: 0.7rem;
        }
        .prompt-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin: 0.4rem 0 0.8rem;
        }
        .prompt-chip {
            display: inline-block;
            padding: 0.38rem 0.62rem;
            border-radius: 999px;
            background: rgba(108,140,255,0.12);
            border: 1px solid rgba(108,140,255,0.18);
            color: #dce8ff;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .tip-card {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(108,140,255,0.16);
            border-radius: 14px;
            padding: 0.8rem 0.9rem;
            margin-top: 0.7rem;
            color: #dce8ff;
        }
        .empty-state-card {
            background: linear-gradient(135deg, rgba(108,140,255,0.12), rgba(167,139,250,0.08));
            border: 1px solid rgba(108,140,255,0.24);
            border-radius: 20px;
            padding: 1.2rem 1.3rem;
            margin-top: 0.8rem;
            box-shadow: 0 12px 30px rgba(0,0,0,0.16);
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }
        .empty-state-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 16px 36px rgba(0,0,0,0.2);
        }
        .step-badge {
            display: inline-block;
            margin: 0.3rem 0.35rem 0.3rem 0;
            padding: 0.34rem 0.6rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.07);
            border: 1px solid rgba(255,255,255,0.1);
            color: #dce8ff;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .chart-shell {
            background: linear-gradient(135deg, rgba(108,140,255,0.08), rgba(167,139,250,0.06));
            border: 1px solid rgba(108,140,255,0.18);
            border-radius: 18px;
            padding: 0.85rem;
            margin-top: 0.5rem;
        }
        .metric-value {
            font-size: 2.2rem;
            font-weight: 800;
            background: linear-gradient(135deg, #6c8cff, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        /* Upload zone */
        .upload-zone {
            border: 2px dashed rgba(108,140,255,0.4);
            border-radius: 20px;
            padding: 3rem 1rem;
            text-align: center;
            background: rgba(19,26,43,0.4);
            transition: 0.3s;
            cursor: pointer;
        }
        .upload-zone:hover {
            border-color: #6c8cff;
            background: rgba(108,140,255,0.05);
            transform: scale(1.01);
        }
        /* Answer boxes */
        .answer-box {
            background: rgba(108,140,255,0.06);
            border-left: 4px solid #6c8cff;
            border-radius: 12px;
            padding: 16px 20px;
            margin: 10px 0;
            animation: fadeIn 0.6s ease;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes floatGlow {
            0%, 100% { transform: translateY(0px) scale(1); opacity: 0.7; }
            50% { transform: translateY(-16px) scale(1.08); opacity: 1; }
        }
        @keyframes pulse {
            0%, 100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(108,140,255,0.12); }
            50% { transform: scale(1.02); box-shadow: 0 0 0 6px rgba(108,140,255,0.02); }
        }
        @keyframes cardFadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes panelSlideIn {
            from { opacity: 0; transform: translateY(12px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes heroRise {
            from { opacity: 0; transform: translateY(-8px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes pageFadeIn {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes pulseDot {
            0% { box-shadow: 0 0 0 0 rgba(74,222,128,0.35); }
            70% { box-shadow: 0 0 0 8px rgba(74,222,128,0); }
            100% { box-shadow: 0 0 0 0 rgba(74,222,128,0); }
        }
        /* Dark/Light toggle (manual) */
        .theme-toggle {
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(19,26,43,0.8);
            padding: 6px 14px 6px 10px;
            border-radius: 100px;
            border: 1px solid rgba(42,58,92,0.4);
            cursor: pointer;
            transition: 0.3s;
        }
        .theme-toggle:hover {
            border-color: #6c8cff;
        }
        /* Scrollbar */
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: #0b0e17; }
        ::-webkit-scrollbar-thumb { background: #6c8cff; border-radius: 10px; }
        /* Chart container */
        .chart-box {
            background: rgba(19,26,43,0.64);
            border-radius: 18px;
            padding: 16px;
            border: 1px solid rgba(42,58,92,0.32);
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.04), 0 10px 24px rgba(0,0,0,0.16);
        }
        /* Widget polish */
        [data-testid="stFileUploader"] > div {
            background: rgba(19,26,43,0.65);
            border: 1px solid rgba(108,140,255,0.25);
            border-radius: 16px;
            padding: 0.35rem;
        }
        .stTextInput > div > div > input,
        .stSelectbox > div > div > div {
            background: rgba(19,26,43,0.7);
            border: 1px solid rgba(42,58,92,0.45);
            border-radius: 12px;
            color: #f5f7ff;
        }
        .stDataFrame, .stTable {
            border-radius: 14px;
            overflow: hidden;
        }
        /* Hero / action cards */
        .hero-card {
            background: linear-gradient(135deg, rgba(108,140,255,0.18), rgba(167,139,250,0.16));
            border: 1px solid rgba(108,140,255,0.35);
            border-radius: 24px;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1rem;
            box-shadow: 0 18px 35px rgba(0,0,0,0.25);
            position: relative;
            overflow: hidden;
            animation: heroRise 0.7s ease both;
        }
        .hero-card::before {
            content: "";
            position: absolute;
            inset: -30% 60% auto auto;
            width: 220px;
            height: 220px;
            background: radial-gradient(circle, rgba(255,255,255,0.16), transparent 70%);
            animation: floatGlow 6s ease-in-out infinite;
            pointer-events: none;
        }
        .hero-badge {
            display: inline-block;
            padding: 6px 12px;
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 999px;
            color: #c8d4ff;
            font-size: 0.8rem;
            font-weight: 600;
            margin-bottom: 0.7rem;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            margin-bottom: 0.35rem;
        }
        .hero-subtitle {
            color: #aab7d1;
            font-size: 1rem;
        }
        .action-card {
            background: rgba(19,26,43,0.72);
            border: 1px solid rgba(42,58,92,0.45);
            border-radius: 18px;
            padding: 1rem 1.2rem;
            margin-bottom: 1rem;
            position: relative;
            overflow: hidden;
        }
        .action-card::after {
            content: "";
            position: absolute;
            inset: auto auto -20px -20px;
            width: 90px;
            height: 90px;
            background: radial-gradient(circle, rgba(108,140,255,0.22), transparent 70%);
            pointer-events: none;
        }
        .section-title {
            font-size: 1rem;
            font-weight: 700;
            color: #f2f6ff;
            margin-bottom: 0.2rem;
        }
        .section-subtitle {
            color: #8ea0c7;
            font-size: 0.95rem;
        }
        .upload-card {
            background: rgba(19,26,43,0.6);
            border: 1px solid rgba(42,58,92,0.35);
            border-radius: 22px;
            padding: 1rem 1rem 0.8rem;
            margin-bottom: 1rem;
            box-shadow: 0 16px 38px rgba(0,0,0,0.2);
            animation: cardFadeIn 0.7s ease both;
            transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        }
        .upload-card:hover {
            transform: translateY(-2px);
            border-color: rgba(108,140,255,0.4);
            box-shadow: 0 18px 42px rgba(0,0,0,0.24);
        }
        .pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.6rem;
            margin: 0.8rem 0 1rem;
        }
        .workflow-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.75rem;
            margin-top: 0.9rem;
        }
        .workflow-card {
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 16px;
            padding: 0.8rem 0.9rem;
            backdrop-filter: blur(8px);
            transition: transform 0.25s ease, border-color 0.25s ease;
        }
        .workflow-card:hover {
            transform: translateY(-2px);
            border-color: rgba(108,140,255,0.3);
        }
        .feature-strip {
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
            margin-top: 0.8rem;
        }
        .feature-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.38rem 0.7rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.09);
            color: #dbe8ff;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .workflow-icon {
            font-size: 1.1rem;
            margin-bottom: 0.35rem;
        }
        .workflow-title {
            font-size: 0.9rem;
            font-weight: 700;
            color: #f4f7ff;
            margin-bottom: 0.2rem;
        }
        .workflow-text {
            font-size: 0.8rem;
            color: #9fb0d7;
            line-height: 1.4;
        }
        .pill {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.42rem 0.7rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(255,255,255,0.09);
            color: #dce7ff;
            font-size: 0.84rem;
            font-weight: 600;
            transition: transform 0.25s ease, border-color 0.25s ease;
        }
        .pill:hover {
            transform: translateY(-2px);
            border-color: rgba(108,140,255,0.45);
        }
        .status-ribbon {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            margin-top: 0.6rem;
            padding: 0.4rem 0.7rem;
            border-radius: 999px;
            background: rgba(108,140,255,0.12);
            border: 1px solid rgba(108,140,255,0.22);
            color: #dbe8ff;
            font-size: 0.8rem;
            font-weight: 700;
            animation: pulse 2.2s ease-in-out infinite;
        }
        .status-ribbon.status-success {
            background: rgba(34, 197, 94, 0.18);
            border-color: rgba(74, 222, 128, 0.48);
            color: #bbf7d0;
        }
        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #4ade80;
            animation: pulseDot 1.8s infinite;
        }
        .stDownloadButton button {
            background: linear-gradient(135deg, #6c8cff, #a78bfa);
            color: white;
            border: none;
            border-radius: 12px;
            font-weight: 600;
        }
        /* Responsive */
        @media (max-width: 600px) {
            .metric-value { font-size: 1.6rem; }
            .hero-title { font-size: 1.6rem; }
            .workflow-grid { grid-template-columns: 1fr; }
        }
    </style>
    """, unsafe_allow_html=True)

load_css()

# -------------------- SESSION STATE --------------------
if 'df' not in st.session_state:
    st.session_state.df = None
if 'loaded' not in st.session_state:
    st.session_state.loaded = False
if 'qa_answers' not in st.session_state:
    st.session_state.qa_answers = {}
if 'chart_type' not in st.session_state:
    st.session_state.chart_type = 'Bar Chart'
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'

# -------------------- SAMPLE DATA GENERATOR --------------------
def generate_sample_data():
    np.random.seed(42)
    categories = ['Electronics', 'Clothing', 'Books', 'Home', 'Toys']
    cities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix']
    data = {
        'Product': [f'Product {i}' for i in range(1, 101)],
        'Category': np.random.choice(categories, 100),
        'Sales': np.random.randint(200, 2000, 100),
        'Quantity': np.random.randint(1, 50, 100),
        'City': np.random.choice(cities, 100),
        'Customer_Age': np.random.randint(18, 70, 100)
    }
    return pd.DataFrame(data)

# -------------------- DATA LOADING --------------------
def normalize_column_name(name):
    return re.sub(r'[^a-z0-9]+', '_', str(name).strip().lower()).strip('_')


def find_column_like(df, keywords):
    for col in df.columns:
        col_lower = normalize_column_name(col)
        if all(keyword in col_lower for keyword in [normalize_column_name(k) for k in keywords]):
            return col
    return None


def read_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return None

    name = (uploaded_file.name or "").lower()
    data_bytes = uploaded_file.getvalue()

    try:
        if name.endswith('.csv'):
            return pd.read_csv(BytesIO(data_bytes))
        if name.endswith(('.xlsx', '.xls')):
            return pd.read_excel(BytesIO(data_bytes))
        if name.endswith('.json'):
            payload = json.loads(data_bytes.decode('utf-8', errors='ignore'))
            if isinstance(payload, list):
                return pd.DataFrame(payload)
            if isinstance(payload, dict):
                if isinstance(payload.get('data'), list):
                    return pd.DataFrame(payload['data'])
                return pd.DataFrame([payload])
            return pd.DataFrame({'content': [str(payload)]})
        if name.endswith(('.txt', '.md', '.log')):
            text = data_bytes.decode('utf-8', errors='ignore')
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return pd.DataFrame(parsed)
                if isinstance(parsed, dict):
                    return pd.DataFrame([parsed])
            except Exception:
                pass
            return pd.DataFrame({'content': [text]})
        if name.endswith('.parquet'):
            return pd.read_parquet(BytesIO(data_bytes))
    except Exception as e:
        st.error(f"Unable to read {uploaded_file.name}: {e}")
        return None

    st.warning(f"Unsupported file type: {uploaded_file.name}")
    return None


def load_data(uploaded_file):
    if uploaded_file is not None:
        df = read_uploaded_file(uploaded_file)
        if df is not None:
            st.session_state.df = df
            st.session_state.loaded = True
            st.session_state.file_name = uploaded_file.name
            st.session_state.file_type = (uploaded_file.name or '').split('.')[-1].lower()
            return df
        return None

    if st.session_state.df is None:
        st.session_state.df = generate_sample_data()
        st.session_state.loaded = True
        st.session_state.file_name = 'sample_data.csv'
        st.session_state.file_type = 'sample'
    return st.session_state.df

# -------------------- STATISTICS --------------------
def find_age_column(df):
    for col in df.columns:
        if re.search(r'(^|[^a-z])age([^a-z]|$)', str(col), flags=re.IGNORECASE):
            return col
    return None


def get_stats(df):
    stats = {
        'Rows': df.shape[0],
        'Columns': df.shape[1],
        'Missing': int(df.isnull().sum().sum()),
        'Numerical': len(df.select_dtypes(include=np.number).columns),
        'Categorical': len(df.select_dtypes(exclude=np.number).columns)
    }
    return stats


def get_numeric_summary(df):
    num_cols = df.select_dtypes(include=np.number).columns
    if len(num_cols) == 0:
        return pd.DataFrame()
    return df[num_cols].describe().T


def get_smart_insights(df):
    insights = []

    category_col = find_column_like(df, ['category'])
    if category_col:
        top_category = df[category_col].value_counts().idxmax()
        top_category_count = df[category_col].value_counts().max()
        insights.append(("Top category", f"{top_category} ({top_category_count})", "Most frequent segment"))

    sales_col = find_column_like(df, ['sales'])
    product_col = find_column_like(df, ['product'])
    if sales_col:
        numeric_sales = pd.to_numeric(df[sales_col], errors='coerce').dropna()
        if not numeric_sales.empty:
            top_index = numeric_sales.idxmax()
            top_sales = float(numeric_sales.max())
            top_product = df.loc[top_index, product_col] if product_col and product_col in df.columns else "N/A"
            insights.append(("Best seller", f"{top_product} • {top_sales:.0f}", "Highest sales performer"))

    city_col = find_column_like(df, ['city'])
    if city_col:
        top_city = df[city_col].value_counts().idxmax()
        insights.append(("Top city", top_city, "Most active region"))

    age_col = find_age_column(df)
    if age_col:
        age_values = pd.to_numeric(df[age_col], errors='coerce').dropna()
        if not age_values.empty:
            age_range = f"{int(age_values.min())}–{int(age_values.max())}"
            insights.append(("Age range", age_range, "Age spread"))

    missing_ratio = df.isnull().mean().mean()
    health_score = max(0, min(100, int(round(100 - (missing_ratio * 100)))))
    health_label = "Excellent" if health_score >= 90 else "Good" if health_score >= 75 else "Needs review"

    return insights, health_score, health_label


def get_recommendations(df):
    recommendations = []

    category_col = find_column_like(df, ['category'])
    sales_col = find_column_like(df, ['sales'])
    city_col = find_column_like(df, ['city'])

    if category_col and sales_col:
        category_sales = df.groupby(category_col)[sales_col].sum().sort_values(ascending=False)
        if not category_sales.empty:
            top_category = category_sales.index[0]
            recommendations.append(f"Focus on {top_category} because it drives the strongest sales volume.")

    if city_col and sales_col:
        city_sales = df.groupby(city_col)[sales_col].sum().sort_values(ascending=False)
        if not city_sales.empty:
            top_city = city_sales.index[0]
            recommendations.append(f"{top_city} looks like your strongest market and may deserve more attention.")

    if df.isnull().sum().sum() > 0:
        recommendations.append("Missing values are present; cleaning them will improve the reliability of your analysis.")

    if len(recommendations) == 0:
        recommendations.append("Your data looks balanced, so you can move straight to deeper analysis.")

    return recommendations


def get_data_story(df):
    parts = []
    category_col = find_column_like(df, ['category'])
    if category_col:
        top_category = df[category_col].value_counts().idxmax()
        parts.append(f"The dataset is led by {top_category}, which appears most often.")

    sales_col = find_column_like(df, ['sales'])
    if sales_col:
        avg_sales = pd.to_numeric(df[sales_col], errors='coerce').dropna().mean()
        parts.append(f"Average sales are about {avg_sales:,.0f}, giving a sense of the typical transaction size.")

    city_col = find_column_like(df, ['city'])
    if city_col:
        top_city = df[city_col].value_counts().idxmax()
        parts.append(f"{top_city} contributes the largest share of records.")

    if not parts:
        parts.append("This dataset contains a rich mix of values ready for exploration.")
    return " ".join(parts)


# -------------------- AI / Q&A ENGINE --------------------
def _groq_request(messages, max_tokens=1200, temperature=0.15):
    """Groq OpenAI-compatible API. The key is read only from .env."""
    if requests is None:
        return None, "The requests package is not installed."

    key = os.getenv("GROQ_API_KEY", "").strip().strip('"').strip("'")
    if not key or key in {"your_new_groq_key_here", "your_key_here"}:
        return None, "GROQ_API_KEY is missing or still a placeholder in .env."

    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max(16, int(max_tokens)),
            },
            timeout=60,
        )
        if r.ok:
            data = r.json()
            return data["choices"][0]["message"]["content"].strip(), None

        try:
            msg = r.json().get("error", {}).get("message", r.text)
        except Exception:
            msg = r.text
        return None, f"Groq API error {r.status_code}: {msg}"
    except Exception as exc:
        return None, f"Could not reach Groq: {exc}"


def check_ai_connection():
    text, error = _groq_request(
        [{"role": "user", "content": "Reply with exactly OK."}],
        max_tokens=16,
        temperature=0,
    )
    return bool(text), (error or "AI connected successfully.")


def _column_profile(df):
    """Compact but rich schema for AI planning."""
    items = []
    for col in df.columns:
        s = df[col]
        item = {
            "name": str(col),
            "dtype": str(s.dtype),
            "missing": int(s.isna().sum()),
            "unique": int(s.nunique(dropna=True)),
        }

        if pd.api.types.is_numeric_dtype(s):
            clean = pd.to_numeric(s, errors="coerce").dropna()
            item["kind"] = "numeric"
            if not clean.empty:
                item.update({
                    "min": float(clean.min()),
                    "max": float(clean.max()),
                    "mean": float(clean.mean()),
                    "median": float(clean.median()),
                })
        elif pd.api.types.is_datetime64_any_dtype(s):
            item["kind"] = "datetime"
            item["min"] = str(s.min()) if s.notna().any() else None
            item["max"] = str(s.max()) if s.notna().any() else None
        else:
            # Detect date-like text without changing the dataframe.
            parsed = pd.to_datetime(s, errors="coerce")
            if parsed.notna().mean() >= 0.70 and parsed.notna().sum() >= 3:
                item["kind"] = "datetime"
                item["min"] = str(parsed.min())
                item["max"] = str(parsed.max())
            else:
                item["kind"] = "categorical/text"
                item["top_values"] = s.dropna().astype(str).value_counts().head(12).to_dict()
        items.append(item)

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "columns_info": items,
    }


def dataframe_context(df):
    return _column_profile(df)


def _json_from_openai(question, df):
    """AI creates a structured plan; Pandas performs every calculation."""
    schema = dataframe_context(df)
    system = """
You are the query-planning brain of a generic data-analysis application.
The uploaded dataset can have ANY columns and any domain.

Return ONLY valid JSON:
{
  "answerable": true,
  "intent": "summary|count|aggregate|groupby|filter|sort|correlation|missing|unique|duplicate|trend|comparison|describe|unsupported",
  "columns": [],
  "group_by": [],
  "metric": null,
  "aggregation": null,
  "filters": [],
  "sort": null,
  "limit": 10,
  "notes": ""
}

Rules:
- Use exact column names from the supplied schema.
- NEVER invent a column.
- "columns" and "group_by" MUST always be JSON arrays, never null.
- "filters" MUST always be a JSON array, never null.
- For a numeric average/total/min/max/median/std use metric + aggregation.
- For highest/lowest/best/worst use metric + sort and, when useful, group_by.
- For category/frequency questions use group_by + count.
- For "how many rows" use count.
- For relationship questions use correlation with exactly two numeric columns.
- For trends use one date column in columns and one numeric metric.
- If the data cannot answer the question, answerable=false and intent=unsupported.
- Do not calculate the answer yourself. Only make the plan.
"""
    user = json.dumps({"question": question, "dataset": schema}, ensure_ascii=False, default=str)
    text, error = _groq_request(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        max_tokens=1000,
        temperature=0,
    )
    if not text:
        st.session_state.ai_error = error
        return None

    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I)
    try:
        plan = json.loads(cleaned)
    except Exception:
        match = re.search(r"\{.*\}", cleaned, flags=re.S)
        if not match:
            st.session_state.ai_error = "AI returned an invalid analysis plan."
            return None
        try:
            plan = json.loads(match.group(0))
        except Exception:
            st.session_state.ai_error = "AI returned invalid JSON."
            return None

    # Normalize nullable fields so the executor can never iterate over None.
    plan["columns"] = plan.get("columns") or []
    plan["group_by"] = plan.get("group_by") or []
    plan["filters"] = plan.get("filters") or []
    plan["limit"] = plan.get("limit") or 10
    return plan


def _safe_filter(series, operator, value):
    if operator == "contains":
        return series.astype(str).str.contains(str(value), case=False, na=False)

    numeric_series = pd.to_numeric(series, errors="coerce")
    numeric_value = pd.to_numeric(pd.Series([value]), errors="coerce").iloc[0]
    use_numeric = pd.notna(numeric_value) and numeric_series.notna().sum() > 0
    left = numeric_series if use_numeric else series.astype(str)
    right = numeric_value if use_numeric else str(value)

    return {
        "==": left == right,
        "!=": left != right,
        ">": left > right,
        ">=": left >= right,
        "<": left < right,
        "<=": left <= right,
    }.get(operator, pd.Series(True, index=series.index))


def _execute_plan(df, plan):
    """Execute the plan on the COMPLETE dataframe."""
    if not isinstance(plan, dict) or not plan.get("answerable", False):
        return None

    valid = {str(c): c for c in df.columns}
    columns = [valid[c] for c in (plan.get("columns") or []) if c in valid]
    groups = [valid[c] for c in (plan.get("group_by") or []) if c in valid]
    metric_name = plan.get("metric")
    metric = valid.get(metric_name) if metric_name else None
    work = df.copy()

    for f in (plan.get("filters") or []):
        if not isinstance(f, dict):
            continue
        c = valid.get(str(f.get("column")))
        if c is not None:
            work = work[_safe_filter(
                work[c],
                str(f.get("operator", "==")),
                f.get("value")
            )]

    intent = str(plan.get("intent", "")).lower()
    agg = plan.get("aggregation")
    try:
        limit = max(1, min(int(plan.get("limit", 10) or 10), 100))
    except Exception:
        limit = 10

    if intent in {"summary", "describe"}:
        numeric = df.select_dtypes(include=np.number)
        return {
            "kind": "summary",
            "rows": len(df),
            "columns": len(df.columns),
            "missing": int(df.isna().sum().sum()),
            "duplicates": int(df.duplicated().sum()),
            "numeric_summary": numeric.describe().round(4).to_dict() if not numeric.empty else {},
        }

    if intent == "missing":
        missing = df.isna().sum().sort_values(ascending=False)
        return {
            "kind": "missing",
            "data": {str(k): int(v) for k, v in missing.items() if v > 0}
        }

    if intent == "duplicate":
        return {"kind": "metric", "label": "duplicate rows", "value": int(df.duplicated().sum())}

    if intent == "unique":
        return {
            "kind": "unique",
            "data": {str(c): int(df[c].nunique(dropna=True)) for c in columns}
        }

    if intent == "correlation":
        if len(columns) < 2:
            nums = df.select_dtypes(include=np.number).columns.tolist()
            columns = nums[:2]
        if len(columns) < 2:
            return {"kind": "error", "message": "At least two numeric columns are required."}
        a, b = columns[:2]
        pair = pd.DataFrame({
            "a": pd.to_numeric(work[a], errors="coerce"),
            "b": pd.to_numeric(work[b], errors="coerce")
        }).dropna()
        if len(pair) < 2:
            return {"kind": "error", "message": "Not enough valid numeric rows for correlation."}
        return {
            "kind": "metric",
            "label": f"correlation between {a} and {b}",
            "value": float(pair["a"].corr(pair["b"])),
        }

    if intent == "trend":
        if not columns or metric is None:
            return {"kind": "error", "message": "A date column and numeric metric are required."}
        date_col = columns[0]
        temp = work[[date_col, metric]].copy()
        temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
        temp[metric] = pd.to_numeric(temp[metric], errors="coerce")
        temp = temp.dropna().sort_values(date_col)
        if temp.empty:
            return {"kind": "error", "message": "No usable date/metric values were found."}
        first, last = temp.iloc[0], temp.iloc[-1]
        return {
            "kind": "trend",
            "date_column": str(date_col),
            "metric": str(metric),
            "start": str(first[date_col]),
            "end": str(last[date_col]),
            "start_value": float(first[metric]),
            "end_value": float(last[metric]),
            "change": float(last[metric] - first[metric]),
        }

    if metric is not None:
        values = pd.to_numeric(work[metric], errors="coerce")

        if groups:
            temp = pd.DataFrame({
                "_metric": values,
                "_group": work[groups].astype(str).agg(" | ".join, axis=1)
            })

            if agg == "mean":
                result = temp.groupby("_group")["_metric"].mean()
            elif agg == "median":
                result = temp.groupby("_group")["_metric"].median()
            elif agg == "sum":
                result = temp.groupby("_group")["_metric"].sum()
            elif agg == "min":
                result = temp.groupby("_group")["_metric"].min()
            elif agg == "max":
                result = temp.groupby("_group")["_metric"].max()
            elif agg == "std":
                result = temp.groupby("_group")["_metric"].std()
            else:
                result = temp.groupby("_group")["_metric"].count()

            ascending = plan.get("sort") != "desc"
            result = result.dropna().sort_values(ascending=ascending).head(limit)
            return {
                "kind": "grouped",
                "groups": [str(x) for x in groups],
                "metric": str(metric),
                "aggregation": agg or "count",
                "data": {str(k): float(v) for k, v in result.items()},
            }

        clean = values.dropna()
        if clean.empty:
            return {"kind": "error", "message": f"{metric} has no usable numeric values."}

        if agg == "mean":
            value = clean.mean()
        elif agg == "median":
            value = clean.median()
        elif agg == "sum":
            value = clean.sum()
        elif agg == "min":
            value = clean.min()
        elif agg == "max":
            value = clean.max()
        elif agg == "std":
            value = clean.std()
        elif agg == "count":
            value = clean.count()
        else:
            # For highest/lowest/best/worst without an aggregation.
            ascending = plan.get("sort") == "asc"
            ranked = work.assign(_value=values).dropna(subset=["_value"]).sort_values(
                "_value", ascending=ascending
            ).head(limit)
            show = list(dict.fromkeys((groups or columns) + [metric]))
            show = [c for c in show if c in ranked.columns]
            if not show:
                show = [metric]
            return {
                "kind": "table",
                "columns": [str(c) for c in show],
                "data": json.loads(ranked[show].to_json(orient="records", date_format="iso"))
            }

        return {
            "kind": "metric",
            "label": f"{agg} of {metric}",
            "value": float(value),
        }

    if groups:
        result = work.groupby(groups, dropna=False).size().sort_values(ascending=False).head(limit)
        return {
            "kind": "grouped_count",
            "groups": [str(x) for x in groups],
            "data": {str(k): int(v) for k, v in result.items()}
        }

    if intent == "count":
        return {"kind": "metric", "label": "row count", "value": int(len(work))}

    return None


def _format_evidence(question, evidence):
    """Use AI to turn computed evidence into a natural ChatGPT-style answer."""
    if evidence is None:
        return None
    if evidence.get("kind") == "error":
        return evidence.get("message")

    prompt = f"""
Answer the user's data question naturally and clearly.

IMPORTANT:
- The evidence below was calculated directly from the COMPLETE uploaded dataframe.
- Do not invent numbers.
- Do not mention internal APIs, prompts, plans, or JSON.
- If the evidence is insufficient, say so honestly.
- Give a concise but useful explanation.

Question:
{question}

Computed evidence:
{json.dumps(evidence, ensure_ascii=False, default=str)}
"""
    text, error = _groq_request(
        [
            {"role": "system", "content": "You are a precise data analyst."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=1000,
        temperature=0.2,
    )
    if text:
        return text
    # Do not lose a valid calculated answer if the second AI call fails.
    return _local_evidence_answer(evidence)


def _local_evidence_answer(evidence):
    kind = evidence.get("kind")
    if kind == "summary":
        return (
            f"The dataset contains **{evidence['rows']:,} rows** and **{evidence['columns']:,} columns**. "
            f"It has **{evidence['missing']:,} missing values** and **{evidence['duplicates']:,} duplicate rows**."
        )
    if kind == "metric":
        value = evidence.get("value")
        if isinstance(value, float):
            value_text = f"{value:,.4f}"
        else:
            value_text = f"{value:,}"
        return f"**{evidence.get('label', 'Result')}:** {value_text}"
    if kind == "missing":
        data = evidence.get("data", {})
        return "There are no missing values." if not data else "Missing values:\n\n" + "\n".join(
            f"- **{k}**: {v:,}" for k, v in data.items()
        )
    if kind == "unique":
        return "\n".join(f"- **{k}**: {v:,} unique values" for k, v in evidence["data"].items())
    if kind in {"grouped", "grouped_count"}:
        label = evidence.get("aggregation", "count")
        return f"**{label.title()} by {', '.join(evidence.get('groups', []))}:**\n\n" + "\n".join(
            f"- **{k}**: {v:,.2f}" if isinstance(v, float) else f"- **{k}**: {v:,}"
            for k, v in evidence["data"].items()
        )
    if kind == "correlation":
        return f"**{evidence['label']}:** {evidence['value']:.4f}"
    if kind == "trend":
        return (
            f"From **{evidence['start']}** to **{evidence['end']}**, "
            f"**{evidence['metric']}** changed by **{evidence['change']:,.2f}**."
        )
    if kind == "table":
        return "Here are the highest/lowest matching rows based on the selected metric."
    return "I calculated the result from the uploaded dataset."


def get_ai_answer(df, question):
    plan = _json_from_openai(question, df)
    if plan is None:
        return None
    evidence = _execute_plan(df, plan)
    if evidence is None:
        return None
    return _format_evidence(question, evidence)


def _numeric_columns(df):
    return df.select_dtypes(include=np.number).columns.tolist()


def _categorical_columns(df):
    return [
        c for c in df.columns
        if not pd.api.types.is_numeric_dtype(df[c])
        and not pd.api.types.is_datetime64_any_dtype(df[c])
    ]


def _date_columns(df):
    dates = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
    for c in df.columns:
        if c in dates or pd.api.types.is_numeric_dtype(df[c]):
            continue
        parsed = pd.to_datetime(df[c], errors="coerce")
        if parsed.notna().mean() >= 0.70 and parsed.notna().sum() >= 3:
            dates.append(c)
    return list(dict.fromkeys(dates))


def _best_category(df):
    for c in _categorical_columns(df):
        n = df[c].nunique(dropna=True)
        if 1 < n <= min(30, max(5, len(df) // 2)):
            return c
    return None


def _local_generic_answer(df, question):
    q = question.lower().strip()

    if any(x in q for x in ["missing", "null", "empty values", "na values"]):
        missing = df.isna().sum()
        missing = missing[missing > 0]
        if missing.empty:
            return "There are **no missing values** in the dataset."
        return "Missing values:\n\n" + "\n".join(f"- **{c}**: {int(v):,}" for c, v in missing.items())

    if "duplicate" in q:
        return f"The dataset contains **{int(df.duplicated().sum()):,} duplicate rows**."

    if any(x in q for x in ["how many rows", "number of rows", "row count"]):
        return f"The dataset contains **{len(df):,} rows**."

    if any(x in q for x in ["how many columns", "number of columns", "column count"]):
        return f"The dataset contains **{len(df.columns):,} columns**."

    return None


def answer_question(df, question):
    st.session_state.ai_error = None
    q = (question or "").strip()
    if not q:
        return "Please ask a question about the data."

    local = _local_generic_answer(df, q)
    if local:
        return local

    answer = get_ai_answer(df, q)
    if answer:
        return answer

    reason = st.session_state.get("ai_error")
    if reason:
        return (
            "I couldn't complete the AI-assisted analysis.\n\n"
            f"**Reason:** {reason}\n\n"
            "The local analyzer can still answer basic dataset-quality and count questions."
        )

    return (
        "I couldn't safely answer that from the dataset. "
        "Try asking about a column, average/total, highest/lowest, counts, "
        "missing values, duplicates, correlation, filters, or trends."
    )


# -------------------- GENERIC DASHBOARD INSIGHTS --------------------
def get_smart_insights(df):
    insights = []

    cats = _categorical_columns(df)
    nums = _numeric_columns(df)
    dates = _date_columns(df)

    if cats:
        c = _best_category(df) or cats[0]
        vc = df[c].value_counts(dropna=False)
        if not vc.empty:
            insights.append(("Top segment", f"{vc.index[0]}", f"Most frequent value in {c}"))

    if nums:
        # Most variable numeric column.
        variability = {}
        for c in nums:
            s = pd.to_numeric(df[c], errors="coerce").dropna()
            variability[c] = float(s.std()) if len(s) > 1 else 0
        var_col = max(variability, key=variability.get)
        insights.append(("Most variable", str(var_col), "Largest standard deviation"))

        # Largest average numeric metric.
        means = {}
        for c in nums:
            s = pd.to_numeric(df[c], errors="coerce").dropna()
            if not s.empty:
                means[c] = float(s.mean())
        if means:
            mean_col = max(means, key=means.get)
            insights.append(("Highest average", f"{mean_col}: {means[mean_col]:,.2f}", "Largest numeric mean"))

    if dates:
        d = pd.to_datetime(df[dates[0]], errors="coerce").dropna()
        if not d.empty:
            insights.append(("Date span", f"{d.min().date()} → {d.max().date()}", f"Detected from {dates[0]}"))

    missing_ratio = float(df.isna().mean().mean()) if len(df.columns) else 0
    health_score = max(0, min(100, int(round(100 - missing_ratio * 100))))
    health_label = "Excellent" if health_score >= 90 else "Good" if health_score >= 75 else "Needs review"

    return insights[:4], health_score, health_label


def get_recommendations(df):
    recommendations = []
    missing_total = int(df.isna().sum().sum())
    duplicates = int(df.duplicated().sum())
    nums = _numeric_columns(df)
    cats = _categorical_columns(df)

    if missing_total:
        recommendations.append(
            f"Review the **{missing_total:,} missing values** before making important decisions."
        )
    else:
        recommendations.append("No missing values were detected, so the dataset is ready for deeper analysis.")

    if duplicates:
        recommendations.append(f"Check **{duplicates:,} duplicate rows** and decide whether they should be removed.")

    if nums:
        high_var = max(
            nums,
            key=lambda c: pd.to_numeric(df[c], errors="coerce").dropna().std()
            if pd.to_numeric(df[c], errors="coerce").dropna().size > 1 else 0
        )
        recommendations.append(f"Explore **{high_var}** because it has the highest spread among numeric columns.")

    if cats:
        c = _best_category(df) or cats[0]
        recommendations.append(f"Compare the most frequent groups in **{c}** to find concentration or imbalance.")

    if not recommendations:
        recommendations.append("The dataset is ready for deeper analysis.")

    return recommendations[:4]


def get_data_story(df):
    nums = _numeric_columns(df)
    cats = _categorical_columns(df)
    dates = _date_columns(df)
    parts = [f"This dataset contains {len(df):,} rows across {len(df.columns):,} columns."]

    if nums:
        c = nums[0]
        s = pd.to_numeric(df[c], errors="coerce").dropna()
        if not s.empty:
            parts.append(f"The numeric field **{c}** ranges from {s.min():,.2f} to {s.max():,.2f}, with an average of {s.mean():,.2f}.")

    if cats:
        c = _best_category(df) or cats[0]
        vc = df[c].value_counts(dropna=True)
        if not vc.empty:
            parts.append(f"The most frequent value in **{c}** is **{vc.index[0]}**.")

    if dates:
        d = pd.to_datetime(df[dates[0]], errors="coerce").dropna()
        if not d.empty:
            parts.append(f"A time field **{dates[0]}** spans from {d.min().date()} to {d.max().date()}.")

    if not nums and not cats:
        parts.append("The dataset does not contain enough structured numeric/category fields for richer automatic insights.")

    return " ".join(parts)


# -------------------- GENERIC CHART GENERATION --------------------
def generate_chart(df, chart_type):
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.set_style("darkgrid")

    nums = _numeric_columns(df)
    cat = _best_category(df)
    dates = _date_columns(df)

    if chart_type == "Bar Chart":
        if cat:
            counts = df[cat].value_counts().head(15)
            sns.barplot(
                x=counts.index.astype(str),
                y=counts.values,
                palette="viridis",
                ax=ax,
                hue=counts.index.astype(str),
                dodge=False,
                legend=False
            )
            ax.set_title(f"{cat} Distribution", fontsize=14, fontweight="bold")
            ax.set_xlabel(cat)
            ax.set_ylabel("Count")
        elif nums:
            c = nums[0]
            vals = pd.to_numeric(df[c], errors="coerce").dropna().head(15)
            sns.barplot(x=vals.index.astype(str), y=vals.values, ax=ax)
            ax.set_title(f"{c} Values")
            ax.set_xlabel("Row")
            ax.set_ylabel(c)
        else:
            ax.text(.5, .5, "No suitable data for bar chart", ha="center", va="center")

    elif chart_type == "Pie Chart":
        if cat:
            counts = df[cat].value_counts().head(8)
            ax.pie(
                counts.values,
                labels=counts.index.astype(str),
                autopct="%1.1f%%",
                startangle=90,
                colors=sns.color_palette("pastel", len(counts))
            )
            ax.set_title(f"{cat} Distribution")
        else:
            ax.text(.5, .5, "No categorical column for pie chart", ha="center", va="center")

    elif chart_type == "Histogram":
        if nums:
            c = nums[0]
            values = pd.to_numeric(df[c], errors="coerce").dropna()
            sns.histplot(values, bins=20, kde=True, color="#6c8cff", ax=ax)
            ax.set_title(f"Distribution of {c}")
            ax.set_xlabel(c)
            ax.set_ylabel("Frequency")
        else:
            ax.text(.5, .5, "No numeric column for histogram", ha="center", va="center")

    elif chart_type == "Scatter Plot":
        if len(nums) >= 2:
            x, y = nums[:2]
            sns.scatterplot(data=df, x=x, y=y, ax=ax)
            ax.set_title(f"{y} vs {x}")
        else:
            ax.text(.5, .5, "Need at least two numeric columns", ha="center", va="center")

    else:
        if dates and nums:
            date_col, metric = dates[0], nums[0]
            temp = df[[date_col, metric]].copy()
            temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
            temp[metric] = pd.to_numeric(temp[metric], errors="coerce")
            temp = temp.dropna().sort_values(date_col)
            if len(temp) > 60:
                temp["_period"] = temp[date_col].dt.to_period("M").dt.to_timestamp()
                temp = temp.groupby("_period", as_index=False)[metric].sum()
                xcol = "_period"
            else:
                xcol = date_col
            sns.lineplot(data=temp, x=xcol, y=metric, marker="o", ax=ax)
            ax.set_title(f"{metric} Trend over Time")
            ax.set_xlabel(date_col)
            ax.set_ylabel(metric)
        else:
            ax.text(.5, .5, "Need a date and numeric column for a line chart", ha="center", va="center")

    plt.tight_layout()
    return fig


def safe_generate_chart(df, chart_type):
    try:
        return generate_chart(df, chart_type)
    except Exception as e:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.text(.5, .5, f"Unable to generate chart: {type(e).__name__}", ha="center", va="center")
        ax.set_title("Chart generation error")
        plt.tight_layout()
        return fig


def get_chart_explanation(df, chart_type):
    nums = _numeric_columns(df)
    cats = _categorical_columns(df)
    dates = _date_columns(df)

    if chart_type in ("Bar Chart", "Pie Chart") and cats:
        c = _best_category(df) or cats[0]
        vc = df[c].value_counts(dropna=True)
        if not vc.empty:
            pct = vc.iloc[0] / max(len(df), 1) * 100
            return f"**{vc.index[0]}** is the most frequent value in **{c}**, representing about **{pct:.1f}%** of records."

    if chart_type == "Histogram" and nums:
        c = nums[0]
        s = pd.to_numeric(df[c], errors="coerce").dropna()
        return f"**{c}** ranges from **{s.min():,.2f}** to **{s.max():,.2f}**, with an average of **{s.mean():,.2f}**."

    if chart_type == "Scatter Plot" and len(nums) >= 2:
        a, b = nums[:2]
        corr = df[[a, b]].corr().iloc[0, 1]
        return f"The relationship between **{a}** and **{b}** has a Pearson correlation of **{corr:.3f}**."

    if chart_type == "Line Chart" and dates and nums:
        return f"The chart shows how **{nums[0]}** changes over **{dates[0]}**."

    return "This chart provides a visual summary of the strongest patterns available in the uploaded data."


# -------------------- UI LAYOUT --------------------
st.markdown("""
<div class="hero-card">
    <div class="hero-badge">✨ Interactive analytics workspace</div>
    <div class="hero-title">Data Analysis Assistant</div>
    <div class="hero-subtitle">
        Upload a CSV, ask questions, generate charts, and uncover insights in a polished workspace.
    </div>
    <div class="status-ribbon"><span class="status-dot"></span> Live insights ready · AI-assisted analysis</div>
    <div class="pill-row">
        <span class="pill">📁 CSV Upload</span>
        <span class="pill">❓ Natural Q&A</span>
        <span class="pill">📈 Instant Charts</span>
        <span class="pill">📊 Clear Insights</span>
    </div>
    <div class="feature-strip">
        <span class="feature-pill">⚡ Instant insights</span>
        <span class="feature-pill">💬 Smart Q&A</span>
        <span class="feature-pill">📤 Export-ready visuals</span>
    </div>
    <div class="workflow-grid">
        <div class="workflow-card">
            <div class="workflow-icon">📂</div>
            <div class="workflow-title">Smart upload</div>
            <div class="workflow-text">Bring CSV, Excel, JSON, TXT, MD, LOG, or Parquet data and start exploring.</div>
        </div>
        <div class="workflow-card">
            <div class="workflow-icon">💬</div>
            <div class="workflow-title">Ask anything</div>
            <div class="workflow-text">Ask natural-language questions about any columns in your dataset.</div>
        </div>
        <div class="workflow-card">
            <div class="workflow-icon">✨</div>
            <div class="workflow-title">Share insights</div>
            <div class="workflow-text">Generate charts and export polished visuals in one click.</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="action-card">
    <div class="section-title">Start exploring your data</div>
    <div class="section-subtitle">Choose a CSV file or launch the built-in sample dataset to begin.</div>
</div>
""", unsafe_allow_html=True)

# Uploader and sidebar controls
st.markdown("<div class='upload-card'>", unsafe_allow_html=True)
st.markdown("<div class='section-title'>Upload your dataset</div>", unsafe_allow_html=True)
st.markdown("<div class='section-subtitle' style='margin-bottom: 0.8rem;'>Upload CSV, Excel, JSON, TXT, MD, LOG, or Parquet data. The assistant automatically adapts to your columns.</div>", unsafe_allow_html=True)
st.markdown("<div class='tip-card'>💡 Tip: the sidebar now includes data controls, quick prompts, and next-step guidance so the workspace feels more organized.</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div class='sidebar-card'>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-section-title'>🧭 Workspace controls</div>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-list-item'>Use this panel to upload data, switch dataset modes, and keep the app tidy.</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='sidebar-card'>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-section-title'>📁 Data source</div>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Upload Dataset", type=['csv', 'xlsx', 'xls', 'json', 'txt', 'md', 'log', 'parquet'], label_visibility="collapsed")
    st.caption("Supported: CSV, Excel, JSON, TXT/MD/LOG, Parquet")
    if os.getenv("GROQ_API_KEY", "").strip():
        st.markdown("<div class='status-ribbon'><span class='status-dot'></span> Groq AI key loaded from .env</div>", unsafe_allow_html=True)
    else:
        st.warning("Add GROQ_API_KEY to .env for AI Q&A.")
    if st.button("🔌 Test AI Connection", width="stretch"):
        ok, msg = check_ai_connection()
        if ok:
            st.markdown(
                "<div class='status-ribbon status-success'><span class='status-dot'></span> API connected successfully</div>",
                unsafe_allow_html=True,
            )
        else:
            st.error(msg)
    if st.button("🧪 Use Sample Data", width="stretch"):
        st.session_state.df = generate_sample_data()
        st.session_state.loaded = True
        st.rerun()
    if st.button("🧹 Clear View", width="stretch"):
        st.session_state.df = None
        st.session_state.loaded = False
        st.session_state.qa_answers = {}
        st.session_state.chart_type = 'Bar Chart'
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='sidebar-card'>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-section-title'>💡 Starter prompts</div>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-list-item'>• Give me a complete overview of this dataset.</div>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-list-item'>• Which numeric column has the highest average?</div>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-list-item'>• Are there missing or duplicate rows?</div>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-list-item'>• What is the relationship between the numeric columns?</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# Load data
if uploaded_file is not None:
    df = load_data(uploaded_file)
    if df is not None:
        st.session_state.df = df
        st.session_state.loaded = True
else:
    if st.session_state.df is None:
        st.session_state.df = generate_sample_data()
    df = st.session_state.df

if st.session_state.loaded and df is not None:
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📋 Overview", "🔍 Data Summary", "❓ Q&A", "📈 Chart & Explanation"])

    with tab1:
        stats = get_stats(df)
        insights, health_score, health_label = get_smart_insights(df)
        st.markdown("<div class='section-hero'>", unsafe_allow_html=True)
        st.markdown("<div class='section-hero-title'>📊 Overview dashboard</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-hero-subtitle'>A polished snapshot of your dataset structure, health, and key signals.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>📊 Quick overview</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>A fast snapshot of your dataset structure and quality.</div>", unsafe_allow_html=True)
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.markdown(f"<div class='metric-card'><div style='font-size:0.9rem; color:#8899bb;'>Rows</div><div class='metric-value'>{stats['Rows']}</div></div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div class='metric-card'><div style='font-size:0.9rem; color:#8899bb;'>Columns</div><div class='metric-value'>{stats['Columns']}</div></div>", unsafe_allow_html=True)
        with col3:
            st.markdown(f"<div class='metric-card'><div style='font-size:0.9rem; color:#8899bb;'>Missing</div><div class='metric-value'>{stats['Missing']}</div></div>", unsafe_allow_html=True)
        with col4:
            st.markdown(f"<div class='metric-card'><div style='font-size:0.9rem; color:#8899bb;'>Numerical</div><div class='metric-value'>{stats['Numerical']}</div></div>", unsafe_allow_html=True)
        with col5:
            st.markdown(f"<div class='metric-card'><div style='font-size:0.9rem; color:#8899bb;'>Categorical</div><div class='metric-value'>{stats['Categorical']}</div></div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>✨ Smart insights</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>Auto-generated highlights make your dataset easier to understand at a glance.</div>", unsafe_allow_html=True)
        health_col, insights_col = st.columns([1, 2])
        with health_col:
            st.markdown(f"""
            <div class='insight-card'>
                <div class='insight-title'>Data quality</div>
                <div class='health-score'>{health_score}</div>
                <div class='insight-desc'>{health_label} · cleaner than most starter datasets</div>
                <div class='health-bar'><div style='width: {health_score}%;'></div></div>
            </div>
            """, unsafe_allow_html=True)
        with insights_col:
            insight_cols = st.columns(2)
            for idx, (title, value, desc) in enumerate(insights[:4]):
                with insight_cols[idx % 2]:
                    st.markdown(f"""
                    <div class='insight-card' style='margin-bottom: 0.7rem;'>
                        <div class='insight-title'>{title}</div>
                        <div class='insight-value'>{value}</div>
                        <div class='insight-desc'>{desc}</div>
                    </div>
                    """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>📖 Data story</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>A plain-language summary of what your dataset is saying.</div>", unsafe_allow_html=True)
        story = get_data_story(df)
        st.markdown(f"<div class='story-card'><div class='story-text'>{story}</div></div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>🎯 Actionable recommendations</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>The app turns your data into practical next steps.</div>", unsafe_allow_html=True)
        recommendations = get_recommendations(df)
        for item in recommendations:
            st.markdown(f"<div class='recommendation-card'><span class='recommendation-icon'>➜</span>{item}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>📌 Data types</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>Understand what kind of information each column contains.</div>", unsafe_allow_html=True)
        dtype_df = pd.DataFrame(df.dtypes.reset_index())
        dtype_df.columns = ['Column', 'Data Type']
        st.dataframe(dtype_df, width="stretch", hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with tab2:
        st.markdown("<div class='section-hero'>", unsafe_allow_html=True)
        st.markdown("<div class='section-hero-title'>🔍 Deep data summary</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-hero-subtitle'>Explore the stats and preview the data in a cleaner, more insightful layout.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>📊 Descriptive statistics</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>Key statistical insights from the numeric columns in your dataset.</div>", unsafe_allow_html=True)
        num_summary = get_numeric_summary(df)
        if not num_summary.empty:
            st.dataframe(num_summary, width="stretch")
        else:
            st.info("No numeric columns for summary.")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>🔎 Data preview</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>Preview the first rows of your dataset in a cleaner table layout.</div>", unsafe_allow_html=True)
        st.dataframe(df.head(10), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with tab3:
        st.markdown("<div class='section-hero'>", unsafe_allow_html=True)
        st.markdown("<div class='section-hero-title'>❓ Q&A assistant</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-hero-subtitle'>Ask practical questions and get instant answers from your data.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>❓ Ask a question</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>Try one of the sample questions below or ask your own.</div>", unsafe_allow_html=True)
        st.markdown("<div class='prompt-row'>", unsafe_allow_html=True)
        st.markdown("<span class='prompt-chip'>📌 Sales</span>", unsafe_allow_html=True)
        st.markdown("<span class='prompt-chip'>👥 Customers</span>", unsafe_allow_html=True)
        st.markdown("<span class='prompt-chip'>🏙️ Cities</span>", unsafe_allow_html=True)
        st.markdown("<span class='prompt-chip'>🧺 Categories</span>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        questions = [
            "Give me a complete overview of this dataset.",
            "Which numeric column has the highest average?",
            "Are there missing values or duplicate rows?",
            "What is the relationship between the numeric columns?"
        ]
        for i, q in enumerate(questions):
            with st.container():
                st.markdown(f"<div class='qa-card'>", unsafe_allow_html=True)
                col1, col2 = st.columns([5, 1])
                with col1:
                    st.markdown(f"**Q{i+1}:** {q}")
                with col2:
                    if st.button(f"Ask #{i+1}", key=f"q_{i}", width="stretch"):
                        ans = answer_question(df, q)
                        st.session_state.qa_answers[q] = ans
                        st.rerun()
                if q in st.session_state.qa_answers:
                    st.markdown(f"**A:** {st.session_state.qa_answers[q]}")
                st.markdown("</div>", unsafe_allow_html=True)

        custom_q = st.text_input("Or type your own question:", placeholder="e.g., What is the average sales?")
        if custom_q and st.button("Ask Custom", width="stretch"):
            ans = answer_question(df, custom_q)
            st.session_state.qa_answers[custom_q] = ans
            st.rerun()
        if custom_q in st.session_state.qa_answers:
            st.markdown(f"**A:** {st.session_state.qa_answers[custom_q]}")
        st.markdown("</div>", unsafe_allow_html=True)

    with tab4:
        st.markdown("<div class='section-hero'>", unsafe_allow_html=True)
        st.markdown("<div class='section-hero-title'>📈 Visual insights</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-hero-subtitle'>Turn your data into clear visuals and meaningful explanations.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<div class='analysis-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>📈 Generate chart</div>", unsafe_allow_html=True)
        st.markdown("<div class='panel-subtitle'>Choose a chart type and turn your data into a visual story.</div>", unsafe_allow_html=True)
        st.markdown("<div class='tip-card'>💡 Tip: use bar charts for category counts, histograms for sales distributions, and scatter plots for relationships.</div>", unsafe_allow_html=True)
        chart_type = st.selectbox(
            "Choose chart type",
            ['Bar Chart', 'Pie Chart', 'Histogram', 'Scatter Plot', 'Line Chart'],
            index=0
        )
        if st.button("Generate Chart", width="stretch"):
            st.session_state.chart_type = chart_type
            st.rerun()

        if st.session_state.chart_type:
            fig = safe_generate_chart(df, st.session_state.chart_type)
            st.markdown("<div class='chart-shell'>", unsafe_allow_html=True)
            st.markdown("<div class='chart-box'>", unsafe_allow_html=True)
            st.pyplot(fig)
            st.markdown("</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            chart_file_name = f"chart_{timestamp}.png"
            charts_dir = os.path.join(os.path.dirname(__file__), 'charts')
            os.makedirs(charts_dir, exist_ok=True)
            chart_path = os.path.join(charts_dir, chart_file_name)
            fig.savefig(chart_path, format='png', dpi=150, bbox_inches='tight')

            buf = io.BytesIO()
            fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
            buf.seek(0)
            st.download_button(
                label="⬇️ Download Chart as PNG",
                data=buf,
                file_name=chart_file_name,
                mime="image/png"
            )
            st.caption(f"Saved to: {chart_path}")

            st.markdown("<div class='panel-title' style='margin-top: 1rem;'>📝 Chart explanation</div>", unsafe_allow_html=True)
            explanation = get_chart_explanation(df, st.session_state.chart_type)
            st.markdown(f"<div class='answer-box' style='border-left-color:#6c8cff;'>{explanation}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="empty-state-card">
        <div class="section-title">👋 Ready to explore your data?</div>
        <div class="section-subtitle" style="margin-bottom: 0.7rem;">Upload a CSV file, try the sample dataset, or clear the current view to start fresh.</div>
        <div>
            <span class="step-badge">1. Upload CSV</span>
            <span class="step-badge">2. Review insights</span>
            <span class="step-badge">3. Ask questions</span>
            <span class="step-badge">4. Generate charts</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.caption("✨ Data Analysis Challenge · Hackathon 2026")