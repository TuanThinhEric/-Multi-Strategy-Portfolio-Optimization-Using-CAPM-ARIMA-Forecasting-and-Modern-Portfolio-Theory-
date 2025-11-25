# ui_components_pro.py - ADVANCED VISUALIZATION COMPONENTS
"""
Professional-grade visualization library with interactive charts
Author: AI Assistant Pro
Version: 3.0
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple

# ==================== CSS STYLING ====================
def apply_custom_css_pro():
    """Professional Bloomberg Terminal Style - Glassmorphism & High Density"""
    st.markdown("""
    <style>
        /* ===== IMPORT PROFESSIONAL FONTS ===== */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');
        
        /* ===== HIDE STREAMLIT BRANDING ===== */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .stDeployButton {display: none;}
        
        /* ===== BLOOMBERG TERMINAL VARIABLES ===== */
        :root { 
            --bg-primary: #0A0E27;
            --bg-secondary: #0F1629;
            --bg-tertiary: #1A1F3A;
            --bg-card: rgba(22, 27, 34, 0.7);
            --bg-glass: rgba(30, 41, 59, 0.4);
            --text-primary: #E6EDF3;
            --text-secondary: #9CA3AF;
            --text-muted: #6B7280;
            --accent-neon: #00D9FF;
            --accent-green: #4ADE80;
            --accent-red: #F87171;
            --accent-amber: #FCD34D;
            --success: #10B981;
            --danger: #EF4444;
            --warning: #F59E0B;
            --border: rgba(48, 54, 61, 0.5);
            --border-glass: rgba(255, 255, 255, 0.1);
            --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.3);
            --shadow-md: 0 4px 16px rgba(0, 0, 0, 0.4);
            --shadow-lg: 0 8px 32px rgba(0, 0, 0, 0.5);
        }
        
        /* ===== BASE TYPOGRAPHY ===== */
        html, body, [class*="css"], .stMarkdown, p, div, span {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        }
        
        /* Numbers use Monospace for alignment */
        .metric-value, .stMetric [data-testid="stMetricValue"], 
        .dataframe, .stDataFrame, code, pre {
            font-family: 'JetBrains Mono', 'Roboto Mono', monospace !important;
        }
        
        /* ===== FLAT DESIGN - NO GRADIENTS ===== */
        .stApp { 
            background-color: #0E1117;
            background-image: none;
            color: var(--text-primary);
        }
        
        /* ===== SIDEBAR ===== */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, var(--bg-secondary), var(--bg-primary));
            border-right: 1px solid var(--border);
        }
        
        [data-testid="stSidebar"] h1, 
        [data-testid="stSidebar"] h2, 
        [data-testid="stSidebar"] h3 {
            color: var(--text-primary) !important;
        }
        
        /* ===== HEADERS ===== */
        h1, h2, h3, h4 { 
            color: var(--text-primary);
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        
        h1 { font-size: 2.5rem; }
        h2 { font-size: 2rem; }
        h3 { font-size: 1.5rem; }
        
        /* ===== GLASSMORPHISM CARDS - BLOOMBERG STYLE ===== */
        .metric-card {
            background: var(--bg-glass);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid var(--border-glass);
            border-radius: 12px;
            padding: 24px;
            box-shadow: var(--shadow-md);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .metric-card:hover {
            border-color: var(--accent-neon);
            box-shadow: 0 8px 32px rgba(0, 217, 255, 0.2), var(--shadow-lg);
            transform: translateY(-2px);
        }
        
        /* KPI Cards with glassmorphism */
        .kpi-card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 16px;
            box-shadow: none;
        }
        
        .kpi-title {
            font-size: 0.75rem;
            font-weight: 600;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 8px;
        }
        
        .kpi-value {
            font-size: 2rem;
            font-weight: 700;
            font-family: 'JetBrains Mono', monospace;
            color: var(--text-primary);
            line-height: 1;
            margin-bottom: 4px;
        }
        
        .kpi-delta {
            font-size: 0.875rem;
            font-weight: 500;
            color: var(--text-secondary);
        }
        
        .kpi-delta.positive { color: var(--accent-green); }
        .kpi-delta.negative { color: var(--accent-red); }
        
        /* ===== STAT CARDS ===== */
        .stat-card {
            background: rgba(21, 27, 61, 0.6);
            backdrop-filter: blur(10px);
            border-radius: 12px;
            padding: 20px;
            border: 1px solid rgba(99, 102, 241, 0.2);
            transition: all 0.3s;
        }
        
        .stat-card:hover {
            border-color: var(--accent-blue);
            background: rgba(21, 27, 61, 0.8);
        }
        
        .stat-label {
            font-size: 0.75rem;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 1.5px;
            font-weight: 600;
            margin-bottom: 8px;
        }
        
        .stat-value {
            font-size: 2.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-family: 'SF Mono', monospace;
            line-height: 1.2;
        }
        
        .stat-subtitle {
            font-size: 0.9rem;
            color: var(--text-secondary);
            margin-top: 8px;
        }
        
        /* ===== BADGES ===== */
        .badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .badge-success {
            background: rgba(16, 185, 129, 0.2);
            color: var(--success);
            border: 1px solid var(--success);
        }
        
        .badge-danger {
            background: rgba(239, 68, 68, 0.2);
            color: var(--danger);
            border: 1px solid var(--danger);
        }
        
        .badge-info {
            background: rgba(59, 130, 246, 0.2);
            color: var(--accent-blue);
            border: 1px solid var(--accent-blue);
        }
        
        /* ===== TABS ===== */
        .stTabs [data-baseweb="tab-list"] {
            gap: 24px;
            border-bottom: 2px solid rgba(99, 102, 241, 0.2);
            padding-bottom: 12px;
        }
        
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            font-weight: 600;
            color: var(--text-secondary);
            font-size: 1rem;
            padding: 12px 20px;
            border-radius: 8px 8px 0 0;
            transition: all 0.3s;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background: rgba(99, 102, 241, 0.1);
            color: var(--accent-purple);
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(59, 130, 246, 0.2));
            color: var(--accent-purple);
            border-bottom: 3px solid var(--accent-purple);
        }
        
        /* ===== SIDEBAR ===== */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0F1535 0%, #1A1F3A 100%);
            border-right: 1px solid rgba(99, 102, 241, 0.2);
        }
        
        section[data-testid="stSidebar"] .stButton > button {
            width: 100%;
            background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue));
            color: white;
            border: none;
            padding: 12px 24px;
            font-weight: 600;
            border-radius: 8px;
            transition: all 0.3s;
            box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
        }
        
        section[data-testid="stSidebar"] .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
        }
        
        /* ===== EXPANDER ===== */
        .streamlit-expanderHeader {
            background: rgba(21, 27, 61, 0.5);
            border-radius: 8px;
            font-weight: 600;
            color: var(--text-primary);
        }
        
        .streamlit-expanderHeader:hover {
            background: rgba(21, 27, 61, 0.8);
            border-color: var(--accent-blue);
        }
        
        .streamlit-expanderContent {
            background: rgba(15, 23, 42, 0.3);
            border-radius: 0 0 8px 8px;
            padding: 16px;
        }
        
        /* ===== DATAFRAME ===== */
        .dataframe {
            font-size: 0.9rem;
            border-radius: 12px;
            overflow: hidden;
        }
        
        .dataframe thead th {
            background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            text-align: center !important;
            padding: 14px 12px !important;
            text-transform: uppercase !important;
            font-size: 0.75rem !important;
            letter-spacing: 1px !important;
            border-bottom: 2px solid #60a5fa !important;
        }
        
        .dataframe tbody tr {
            transition: all 0.2s ease;
        }
        
        .dataframe tbody tr:hover {
            background: rgba(99, 102, 241, 0.15) !important;
            transform: scale(1.01);
            box-shadow: 0 2px 8px rgba(99, 102, 241, 0.2);
        }
        
        .dataframe tbody td {
            padding: 10px 12px !important;
            border-bottom: 1px solid rgba(75, 85, 99, 0.2) !important;
        }
        
        /* ===== ANIMATIONS ===== */
        @keyframes slideUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        @keyframes pulse {
            0%, 100% {
                opacity: 1;
            }
            50% {
                opacity: 0.7;
            }
        }
        
        .animate-slide-up {
            animation: slideUp 0.5s ease-out;
        }
        
        .animate-pulse {
            animation: pulse 2s ease-in-out infinite;
        }
        
        /* ===== SCROLLBAR ===== */
        ::-webkit-scrollbar {
            width: 10px;
            height: 10px;
        }
        
        ::-webkit-scrollbar-track {
            background: var(--bg-primary);
        }
        
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(180deg, var(--accent-blue), var(--accent-purple));
            border-radius: 10px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: linear-gradient(180deg, var(--accent-cyan), var(--accent-blue));
        }
        
        /* ===== HEADERS ===== */
        h1, h2, h3, h4, h5, h6 { 
            color: var(--text-primary) !important;
            font-weight: 700 !important;
            letter-spacing: -0.5px;
        }
        
        h1 { 
            font-size: 2.5rem !important;
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-blue));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        h2 { 
            font-size: 2rem !important;
            color: var(--accent-blue) !important;
        }
        
        h3 { font-size: 1.5rem !important; }
        
        /* ===== TABS ===== */
        .stTabs [data-baseweb="tab-list"] {
            gap: 16px;
            background: transparent;
            border-bottom: 2px solid rgba(99, 102, 241, 0.3);
            padding-bottom: 0;
        }
        
        .stTabs [data-baseweb="tab"] {
            background: linear-gradient(145deg, #161b22, #1c2128);
            border-radius: 16px 16px 0 0;
            padding: 16px 32px;
            color: var(--text-secondary);
            border: 1px solid rgba(99, 102, 241, 0.2);
            border-bottom: none;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            font-weight: 700;
            font-size: 1.05rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            position: relative;
            overflow: hidden;
        }
        
        .stTabs [data-baseweb="tab"]::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
            transition: left 0.5s;
        }
        
        .stTabs [data-baseweb="tab"]:hover::before {
            left: 100%;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background: linear-gradient(145deg, #1c2128, #22272e);
            color: #7dd3fc;
            transform: translateY(-4px);
            border-color: rgba(99, 102, 241, 0.5);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.3);
        }
        
        .stTabs [aria-selected="true"] {
            background: linear-gradient(145deg, #3b82f6 0%, #6366f1 50%, #8b5cf6 100%) !important;
            color: #ffffff !important;
            border-color: rgba(99, 102, 241, 0.8) !important;
            box-shadow: 0 8px 30px rgba(99, 102, 241, 0.5), 0 0 40px rgba(99, 102, 241, 0.3) !important;
            transform: translateY(-4px) scale(1.05);
        }
        
        /* ===== METRICS ===== */
        .stMetric {
            background: linear-gradient(145deg, #161b22, #1c2128);
            padding: 24px;
            border-radius: 20px;
            border: 1px solid rgba(99, 102, 241, 0.25);
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5), 0 0 0 1px rgba(99, 102, 241, 0.1) inset;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .stMetric:hover {
            border-color: rgba(99, 102, 241, 0.6);
            box-shadow: 0 20px 60px rgba(99, 102, 241, 0.3), 0 0 40px rgba(99, 102, 241, 0.15);
            transform: translateY(-6px) scale(1.02);
        }
        
        .stMetric label {
            color: #7dd3fc !important;
            text-transform: uppercase;
            letter-spacing: 2px;
            font-weight: 700 !important;
            font-size: 0.7rem !important;
        }
        
        .stMetric [data-testid="stMetricValue"] {
            background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 50%, #ec4899 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 2.5rem !important;
            font-weight: 900 !important;
            font-family: 'JetBrains Mono', monospace !important;
        }
        
        /* ===== BUTTONS ===== */
        .stButton button {
            background: linear-gradient(145deg, #3b82f6 0%, #6366f1 50%, #8b5cf6 100%);
            color: #ffffff !important;
            border: 1px solid rgba(99, 102, 241, 0.5);
            border-radius: 14px;
            padding: 14px 36px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            font-size: 0.9rem;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4), 0 0 0 1px rgba(255, 255, 255, 0.1) inset;
            position: relative;
            overflow: hidden;
        }
        
        .stButton button::before {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            width: 0;
            height: 0;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.3);
            transform: translate(-50%, -50%);
            transition: width 0.6s, height 0.6s;
        }
        
        .stButton button:hover::before {
            width: 300px;
            height: 300px;
        }
        
        .stButton button:hover {
            transform: translateY(-3px) scale(1.05);
            box-shadow: 0 12px 40px rgba(99, 102, 241, 0.6), 0 0 50px rgba(99, 102, 241, 0.4);
            background: linear-gradient(145deg, #60a5fa 0%, #a78bfa 50%, #c084fc 100%);
            border-color: rgba(99, 102, 241, 0.8);
        }
        
        .stButton button:active {
            transform: translateY(-1px) scale(1.02);
        }
        
        /* ===== INPUTS ===== */
        .stTextInput input, .stSelectbox select, .stNumberInput input {
            background: var(--bg-tertiary) !important;
            border: 1px solid var(--border) !important;
            border-radius: 10px !important;
            color: var(--text-primary) !important;
            padding: 12px !important;
        }
        
        .stTextInput input:focus, .stSelectbox select:focus {
            border-color: var(--accent-blue) !important;
            box-shadow: 0 0 0 2px rgba(88, 166, 255, 0.2) !important;
        }
        
        /* ===== INPUT LABELS ===== */
        .stTextInput label, .stSelectbox label, .stNumberInput label, 
        .stCheckbox label, .stRadio label {
            color: #E6EDF3 !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.3px !important;
        }
        
        /* ===== SLIDER STYLES ===== */
        .stSlider label {
            color: #E6EDF3 !important;
            font-size: 1.05rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.3px !important;
            margin-bottom: 12px !important;
        }
        
        .stSlider [data-testid="stTickBar"] {
            color: #C9D1D9 !important;
            font-size: 0.95rem !important;
            font-weight: 500 !important;
        }
        
        .stSlider [data-testid="stTickBarMin"],
        .stSlider [data-testid="stTickBarMax"] {
            color: #C9D1D9 !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
        }
        
        .stSlider [role="slider"] {
            background: linear-gradient(135deg, var(--accent-blue), var(--accent-purple)) !important;
        }
        
        .stSlider [data-baseweb="slider"] {
            background: rgba(88, 166, 255, 0.3) !important;
        }
        
        /* ===== DATAFRAMES ===== */
        .stDataFrame {
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
        }
        
        .stDataFrame thead th {
            background: var(--bg-tertiary) !important;
            color: var(--accent-cyan) !important;
            font-weight: 700 !important;
            border-bottom: 2px solid var(--accent-blue) !important;
        }
        
        .stDataFrame tbody tr:hover {
            background: rgba(88, 166, 255, 0.1) !important;
        }
        
        /* ===== ALERTS ===== */
        .stSuccess {
            background: rgba(63, 185, 80, 0.1) !important;
            border-left: 4px solid var(--success) !important;
            border-radius: 12px !important;
        }
        
        .stInfo {
            background: rgba(88, 166, 255, 0.1) !important;
            border-left: 4px solid var(--accent-blue) !important;
            border-radius: 12px !important;
        }
        
        .stWarning {
            background: rgba(255, 166, 87, 0.1) !important;
            border-left: 4px solid var(--warning) !important;
            border-radius: 12px !important;
        }
        
        .stError {
            background: rgba(248, 81, 73, 0.1) !important;
            border-left: 4px solid var(--danger) !important;
            border-radius: 12px !important;
        }
        
        /* ===== PROGRESS BAR ===== */
        .stProgress > div > div {
            background: linear-gradient(90deg, var(--accent-cyan), var(--accent-blue), var(--accent-purple));
            border-radius: 10px;
        }
        
        /* ===== PLOTLY CHARTS ===== */
        .js-plotly-plot {
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
        }
    </style>
    
    <script>
        // Save and restore scroll position when selectbox changes
        const SESSION_KEY = 'streamlit_scroll_position';
        
        // Save scroll position before any interaction
        function saveScrollPosition() {
            sessionStorage.setItem(SESSION_KEY, window.pageYOffset.toString());
        }
        
        // Restore scroll position after page reload
        function restoreScrollPosition() {
            const savedPosition = sessionStorage.getItem(SESSION_KEY);
            if (savedPosition) {
                window.scrollTo(0, parseInt(savedPosition));
            }
        }
        
        // Listen for scroll events
        let scrollTimeout;
        window.addEventListener('scroll', function() {
            clearTimeout(scrollTimeout);
            scrollTimeout = setTimeout(saveScrollPosition, 100);
        });
        
        // Restore on page load
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', restoreScrollPosition);
        } else {
            restoreScrollPosition();
        }
        
        // Also restore after Streamlit rerun
        window.addEventListener('load', function() {
            setTimeout(restoreScrollPosition, 100);
        });
    </script>
    """, unsafe_allow_html=True)


# ==================== ENHANCED CHART FUNCTIONS ====================
def setup_chart_layout(fig: go.Figure, title: str = "", height: int = 500):
    """Professional chart layout - Institutional Finance style"""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',  # Completely transparent
        font={'family': "Inter, sans-serif", 'size': 12, 'color': '#9CA3AF'},
        hovermode="x unified",
        margin=dict(l=10, r=10, t=40, b=10),  # Maximize chart area
        title={
            'text': title,
            'font': {'size': 16, 'color': '#E6EDF3', 'family': "Inter", 'weight': 600},
            'x': 0.02,
            'xanchor': 'left',
            'y': 0.98,
            'yanchor': 'top'
        },
        height=height,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            font=dict(size=11, color='#FFFFFF', family='Inter')
        )
    )
    
    # Minimal grid - Professional look
    fig.update_xaxes(
        showgrid=False,  # Remove vertical grid
        showline=True,
        linewidth=1,
        linecolor='#374151',
        zeroline=False,
        rangeslider_visible=False  # No range slider by default
    )
    
    fig.update_yaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='rgba(55, 65, 81, 0.3)',  # Very subtle horizontal grid
        showline=True,
        linewidth=1,
        linecolor='#374151',
        zeroline=True,
        zerolinecolor='rgba(156, 163, 175, 0.3)',
        zerolinewidth=1
    )


def plot_efficient_frontier(frontier_df: pd.DataFrame, portfolios: Dict) -> go.Figure:
    """Plot efficient frontier with portfolio positions"""
    fig = go.Figure()
    
    if frontier_df.empty:
        fig.add_annotation(text="Insufficient data for frontier", showarrow=False)
        return fig
    
    # Scatter of random portfolios
    fig.add_trace(go.Scatter(
        x=frontier_df['Volatility'],
        y=frontier_df['Return'],
        mode='markers',
        name='Random Portfolios',
        marker=dict(
            size=8,
            color=frontier_df['Sharpe'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Sharpe Ratio"),
            line=dict(width=0.5, color='white'),
            opacity=0.6
        ),
        hovertemplate='<b>Random Portfolio</b><br>Return: %{y:.2%}<br>Volatility: %{x:.2%}<extra></extra>'
    ))
    
    # Plot actual portfolios
    colors = {'Defensive': '#10B981', 'Aggressive': '#EF4444', 'Market': '#3B82F6'}
    
    for name, data in portfolios.items():
        if 'volatility' in data and 'total_return' in data:
            fig.add_trace(go.Scatter(
                x=[data['volatility']],
                y=[data['total_return']],
                mode='markers+text',
                name=name,
                marker=dict(
                    size=20,
                    color=colors.get(name, '#6366F1'),
                    symbol='star',
                    line=dict(width=2, color='white')
                ),
                text=[name],
                textposition='top center',
                textfont=dict(size=12, color=colors.get(name, '#6366F1')),
                hovertemplate=f'<b>{name}</b><br>Return: %{{y:.2%}}<br>Volatility: %{{x:.2%}}<extra></extra>'
            ))
    
    setup_chart_layout(fig, " Efficient Frontier Analysis")
    fig.update_xaxes(title_text="Volatility (Risk)")
    fig.update_yaxes(title_text="Expected Return")
    
    return fig


def plot_stationarity_tests(test_results: Dict) -> go.Figure:
    """Visualize stationarity test results"""
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('ADF Test Results', 'KPSS Test Results'),
        specs=[[{'type': 'indicator'}, {'type': 'indicator'}]]
    )
    
    # ADF Test
    if 'adf' in test_results and 'p_value' in test_results['adf']:
        adf_color = "green" if test_results['adf']['is_stationary'] else "red"
        fig.add_trace(go.Indicator(
            mode="number+delta",
            value=test_results['adf']['p_value'],
            title={'text': f"ADF p-value<br><span style='font-size:0.8em'>({test_results['adf']['interpretation']})</span>"},
            delta={'reference': 0.05, 'increasing': {'color': 'red'}, 'decreasing': {'color': 'green'}},
            domain={'x': [0, 0.5], 'y': [0, 1]},
            number={'valueformat': '.4f', 'font': {'size': 40, 'color': adf_color}}
        ), row=1, col=1)
    
    # KPSS Test
    if 'kpss' in test_results and 'p_value' in test_results['kpss']:
        kpss_color = "green" if test_results['kpss']['is_stationary'] else "red"
        fig.add_trace(go.Indicator(
            mode="number+delta",
            value=test_results['kpss']['p_value'],
            title={'text': f"KPSS p-value<br><span style='font-size:0.8em'>({test_results['kpss']['interpretation']})</span>"},
            delta={'reference': 0.05, 'increasing': {'color': 'green'}, 'decreasing': {'color': 'red'}},
            domain={'x': [0.5, 1], 'y': [0, 1]},
            number={'valueformat': '.4f', 'font': {'size': 40, 'color': kpss_color}}
        ), row=1, col=2)
    
    fig.update_layout(
        height=300,
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        font={'family': "Inter, sans-serif", 'color': '#E8EAED'}
    )
    
    return fig


def plot_diagnostics_panel(diagnostics: Dict) -> go.Figure:
    """Create comprehensive diagnostics panel"""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Ljung-Box Test (Residual Autocorrelation)',
            'Jarque-Bera Test (Normality)',
            'Residual Statistics',
            'Model Quality'
        ),
        specs=[
            [{'type': 'bar'}, {'type': 'indicator'}],
            [{'type': 'table'}, {'type': 'indicator'}]
        ]
    )
    
    # Ljung-Box
    if 'ljung_box' in diagnostics:
        lb = diagnostics['ljung_box']
        fig.add_trace(go.Bar(
            x=list(range(1, len(lb['p_values']) + 1)),
            y=lb['p_values'],
            name='p-values',
            marker_color=['green' if p > 0.05 else 'red' for p in lb['p_values']],
            hovertemplate='Lag %{x}<br>p-value: %{y:.4f}<extra></extra>'
        ), row=1, col=1)
        fig.add_hline(y=0.05, line_dash="dash", line_color="yellow", row=1, col=1)
    
    # Jarque-Bera
    if 'jarque_bera' in diagnostics:
        jb = diagnostics['jarque_bera']
        jb_color = "green" if jb['is_normal'] else "orange"
        fig.add_trace(go.Indicator(
            mode="gauge+number",
            value=jb['p_value'],
            title={'text': "Normality p-value"},
            gauge={
                'axis': {'range': [0, 1]},
                'bar': {'color': jb_color},
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': 0.05
                }
            }
        ), row=1, col=2)
    
    # Residual Stats
    if 'residuals' in diagnostics:
        res = diagnostics['residuals']
        fig.add_trace(go.Table(
            header=dict(values=['Statistic', 'Value']),
            cells=dict(values=[
                ['Mean', 'Std Dev', 'Skewness', 'Kurtosis'],
                [f"{res['mean']:.6f}", f"{res['std']:.6f}", 
                 f"{res['skewness']:.4f}", f"{res['kurtosis']:.4f}"]
            ])
        ), row=2, col=1)
    
    # Overall quality indicator
    is_good = (
        diagnostics.get('ljung_box', {}).get('is_white_noise', False) and
        diagnostics.get('jarque_bera', {}).get('is_normal', False)
    )
    
    fig.add_trace(go.Indicator(
        mode="number+delta",
        value=100 if is_good else 50,
        title={'text': "Model Quality Score"},
        delta={'reference': 75, 'valueformat': '.0f'},
        number={'suffix': "%", 'font': {'size': 50}},
        gauge={'axis': {'range': [0, 100]}}
    ), row=2, col=2)
    
    fig.update_layout(
        height=600,
        showlegend=False,
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)'
    )
    
    return fig


def plot_monte_carlo_simulation(returns: pd.Series, n_simulations: int = 1000, 
                                 n_days: int = 252) -> go.Figure:
    """Monte Carlo simulation for price paths"""
    fig = go.Figure()
    
    mean_return = returns.mean()
    std_return = returns.std()
    
    last_price = 100  # Normalized starting price
    
    for i in range(min(100, n_simulations)):  # Plot max 100 paths for performance
        prices = [last_price]
        for _ in range(n_days):
            shock = np.random.normal(mean_return, std_return)
            prices.append(prices[-1] * (1 + shock))
        
        fig.add_trace(go.Scatter(
            y=prices,
            mode='lines',
            line=dict(width=1, color='rgba(99, 102, 241, 0.1)'),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Add median path
    median_path = [last_price]
    for _ in range(n_days):
        median_path.append(median_path[-1] * (1 + mean_return))
    
    fig.add_trace(go.Scatter(
        y=median_path,
        mode='lines',
        name='Expected Path',
        line=dict(width=3, color='#10B981', dash='dash')
    ))
    
    setup_chart_layout(fig, " Monte Carlo Simulation (Price Paths)", 600)
    fig.update_xaxes(title_text="Trading Days")
    fig.update_yaxes(title_text="Price (Normalized to 100)")
    
    return fig


def create_kpi_card(title: str, value: str, subtitle: str = "", 
                    trend: str = "neutral", icon: str = "") -> str:
    """
    Bloomberg Terminal Style KPI Card with Glassmorphism
    
    Parameters:
    -----------
    title : str
        Card title (e.g., "Beta")
    value : str
        Main value to display (e.g., "1.24")
    subtitle : str
        Additional context (e.g., "High volatility")
    trend : str
        "up", "down", or "neutral"
    icon : str
        Emoji icon
        
    Returns:
    --------
    HTML string for st.markdown()
    """
    trend_colors = {
        "up": "#4ADE80",
        "down": "#F87171",
        "neutral": "#00D9FF"
    }
    trend_arrows = {
        "up": "↑",
        "down": "↓",
        "neutral": "→"
    }
    
    color = trend_colors.get(trend, trend_colors["neutral"])
    arrow = trend_arrows.get(trend, "")
    
    return f"""
    <div style="
        background: rgba(30, 41, 59, 0.4);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
        transition: all 0.3s ease;
        margin: 8px 0;
    " onmouseover="this.style.borderColor='{color}'; this.style.transform='translateY(-4px)'; this.style.boxShadow='0 8px 32px rgba(0, 217, 255, 0.3)'"
       onmouseout="this.style.borderColor='rgba(255,255,255,0.1)'; this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 16px rgba(0,0,0,0.4)'">
        <div style="color: #9CA3AF; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600; margin-bottom: 12px;">
            {icon} {title}
        </div>
        <div style="
            font-size: 2.8rem;
            font-weight: 800;
            color: {color};
            font-family: 'JetBrains Mono', monospace;
            line-height: 1;
            margin-bottom: 8px;
            text-shadow: 0 0 20px {color}40;
        ">
            {value} {arrow}
        </div>
        <div style="color: #6B7280; font-size: 0.85rem; margin-top: 8px;">
            {subtitle}
        </div>
    </div>
    """


def plot_cumulative_growth(portfolios: Dict) -> go.Figure:
    """
    Bloomberg Terminal Style Growth Chart with Range Slider & Enhanced Tooltips
    """
    fig = go.Figure()
    
    try:
        colors = {
            'Defensive': '#10b981',
            'Aggressive': '#ef4444', 
            'Market': '#3b82f6'
        }
        
        line_styles = {
            'Defensive': dict(width=3, dash='solid'),
            'Aggressive': dict(width=3, dash='solid'),
            'Market': dict(width=2, dash='dash')
        }
        
        has_data = False
        for name, data in portfolios.items():
            series_data = data.get('series')
            if series_data is None:
                series_data = data.get('prices')

            # FIX: Proper check for None/empty without ambiguous boolean
            try:
                if isinstance(series_data, pd.DataFrame):
                    series_data = series_data.iloc[:, 0]
                
                if series_data is None:
                    continue
                    
                clean_series = series_data.dropna()
                if len(clean_series) == 0:
                    continue
                first_value = clean_series.iloc[0]
                normalized = (clean_series / first_value) * 100
                
                # Calculate returns for hover
                returns = normalized.pct_change() * 100
                
                fig.add_trace(go.Scatter(
                    x=normalized.index,
                    y=normalized.values,
                    mode='lines',
                    name=name,
                    line=dict(color=colors.get(name, '#a78bfa'), **line_styles.get(name, dict(width=2))),
                    hovertemplate=(
                        f'<b style="color:{colors.get(name, "#fff")}">{name}</b><br>' +
                        '<b>Index:</b> %{y:.2f}<br>' +
                        '<b>Date:</b> %{x|%Y-%m-%d}<br>' +
                        '<b>Return:</b> %{customdata:.2f}%' +
                        '<extra></extra>'
                    ),
                    customdata=returns.values,
                    fill='tonexty' if name == 'Market' else None,
                    fillcolor=f'rgba({int(colors.get(name, "#3b82f6")[1:3], 16)}, {int(colors.get(name, "#3b82f6")[3:5], 16)}, {int(colors.get(name, "#3b82f6")[5:7], 16)}, 0.1)' if name == 'Market' else None
                ))
                has_data = True
            except Exception as e:
                continue
        
        if not has_data:
            fig.add_annotation(
                text=" Không có dữ liệu giá hợp lệ",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=18, color="#f87171", family="Inter")
            )
        
        # Bloomberg Terminal Layout
        fig.update_layout(
            title={
                'text': " CUMULATIVE GROWTH COMPARISON",
                'font': {'size': 20, 'color': '#E6EDF3', 'family': 'Inter'},
                'x': 0.5,
                'xanchor': 'center'
            },
            template='plotly_dark',
            paper_bgcolor='rgba(10, 14, 39, 0.95)',
            plot_bgcolor='rgba(26, 31, 58, 0.5)',
            height=550,
            hovermode='x unified',
            hoverlabel=dict(
                bgcolor='rgba(15, 23, 42, 0.95)',
                font_size=13,
                font_family='JetBrains Mono',
                bordercolor='#00D9FF'
            ),
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=1.02,
                xanchor='right',
                x=1,
                bgcolor='rgba(22, 27, 34, 0.8)',
                bordercolor='rgba(255, 255, 255, 0.1)',
                borderwidth=1,
                font=dict(size=12, family='Inter', color='#FFFFFF')
            ),
            # Range Selector - Consistent style với ARIMA chart
            xaxis=dict(
                title='Timeline',
                rangeselector=dict(
                    buttons=list([
                        dict(count=1, label='1M', step='month', stepmode='backward'),
                        dict(count=3, label='3M', step='month', stepmode='backward'),
                        dict(count=6, label='6M', step='month', stepmode='backward'),
                        dict(count=1, label='YTD', step='year', stepmode='todate'),
                        dict(count=1, label='1Y', step='year', stepmode='backward'),
                        dict(step='all', label='ALL')
                    ]),
                    bgcolor='rgba(30, 41, 59, 0.8)',
                    activecolor='#00D9FF',
                    font=dict(color='#E6EDF3', size=11),
                    x=0.01,
                    y=1.12,
                    xanchor='left',
                    yanchor='top'
                ),
                rangeslider=dict(visible=False),
                type='date',
                gridcolor='rgba(255, 255, 255, 0.05)',
                showgrid=True
            ),
            yaxis=dict(
                title='Portfolio Value (Base 100)',
                gridcolor='rgba(255, 255, 255, 0.05)',
                showgrid=True,
                zeroline=True,
                zerolinecolor='rgba(255, 255, 255, 0.2)',
                zerolinewidth=1
            ),
            font=dict(family='Inter', size=12, color='#E6EDF3')
        )
        
    except Exception as e:
        fig.add_annotation(text=f"Error: {str(e)}", showarrow=False)
    
    return fig


def plot_returns_distribution(returns: pd.Series) -> go.Figure:
    """Plot returns distribution histogram with error handling"""
    fig = go.Figure()
    
    try:
        if returns is None or len(returns) == 0:
            fig.add_annotation(text="No returns data available", showarrow=False)
            return fig
        
        # Remove NaN values
        clean_returns = returns.dropna()
        
        if len(clean_returns) == 0:
            fig.add_annotation(text="All returns are NaN", showarrow=False)
            return fig
        
        # Histogram with Bloomberg colors
        fig.add_trace(go.Histogram(
            x=clean_returns * 100,
            nbinsx=50,
            name='Returns',
            marker=dict(
                color='#3b82f6',  # Bloomberg blue
                line=dict(color='rgba(0, 217, 255, 0.5)', width=1)
            ),
            opacity=0.8
        ))
        
        # Add mean line (green if positive, red if negative)
        mean_val = clean_returns.mean() * 100
        mean_color = '#10b981' if mean_val >= 0 else '#ef4444'
        fig.add_vline(
            x=mean_val,
            line_dash="dash",
            line_color=mean_color,
            line_width=2,
            annotation_text=f"Mean: {mean_val:.2f}%",
            annotation_font=dict(size=11, color=mean_color, family='JetBrains Mono')
        )
        
        # Add zero line (cyan)
        fig.add_vline(
            x=0,
            line_dash="dot",
            line_color="#00D9FF",
            line_width=2,
            annotation_text="Zero",
            annotation_font=dict(size=11, color='#00D9FF', family='Inter')
        )
        
        # Bloomberg Terminal Layout
        fig.update_layout(
            title={
                'text': " RETURNS DISTRIBUTION",
                'font': {'size': 18, 'color': '#E6EDF3', 'family': 'Inter'},
                'x': 0.5,
                'xanchor': 'center'
            },
            template='plotly_dark',
            paper_bgcolor='rgba(10, 14, 39, 0.95)',
            plot_bgcolor='rgba(26, 31, 58, 0.5)',
            height=450,
            font=dict(family='Inter', size=11, color='#E6EDF3')
        )
        fig.update_xaxes(
            title_text="Returns (%)",
            gridcolor='rgba(255, 255, 255, 0.05)',
            showgrid=True
        )
        fig.update_yaxes(
            title_text="Frequency",
            gridcolor='rgba(255, 255, 255, 0.05)',
            showgrid=True
        )
        
    except Exception as e:
        fig.add_annotation(text=f"Error: {str(e)}", showarrow=False)
    
    return fig


def plot_correlation_heatmap(corr_matrix: pd.DataFrame) -> go.Figure:
    """Plot correlation heatmap with error handling"""
    fig = go.Figure()
    
    try:
        if corr_matrix is None or corr_matrix.empty:
            fig.add_annotation(text="No correlation data available", showarrow=False)
            return fig
        
        # Remove rows/columns with all NaN
        corr_clean = corr_matrix.dropna(how='all', axis=0).dropna(how='all', axis=1)
        
        if corr_clean.empty or len(corr_clean) == 0:
            fig.add_annotation(text="Insufficient data for correlation", showarrow=False)
            return fig
        
        fig.add_trace(go.Heatmap(
            z=corr_clean.values,
            x=corr_clean.columns,
            y=corr_clean.index,
            colorscale=[[0, '#ef4444'], [0.5, '#1e293b'], [1, '#10b981']],  # Red-Dark-Green
            zmid=0,
            zmin=-1,
            zmax=1,
            text=corr_clean.values,
            texttemplate='%{text:.2f}',
            textfont={"size": 9, "color": "#E6EDF3", "family": "JetBrains Mono"},
            colorbar=dict(
                title="Correlation",
                titlefont=dict(size=11, family='Inter', color='#E6EDF3'),
                tickfont=dict(size=10, family='JetBrains Mono', color='#E6EDF3'),
                bgcolor='rgba(15, 23, 42, 0.8)',
                bordercolor='rgba(0, 217, 255, 0.3)',
                borderwidth=1
            ),
            hovertemplate='<b>%{x} vs %{y}</b><br>Corr: %{z:.3f}<extra></extra>'
        ))
        
        # Bloomberg Terminal Layout
        fig.update_layout(
            title={
                'text': " CORRELATION MATRIX",
                'font': {'size': 18, 'color': '#E6EDF3', 'family': 'Inter'},
                'x': 0.5,
                'xanchor': 'center'
            },
            template='plotly_dark',
            paper_bgcolor='rgba(10, 14, 39, 0.95)',
            plot_bgcolor='rgba(26, 31, 58, 0.5)',
            height=600,
            font=dict(family='Inter', size=11, color='#E6EDF3')
        )
        fig.update_xaxes(side="bottom")
        fig.update_yaxes(autorange="reversed")
        
    except Exception as e:
        fig.add_annotation(text=f"Error: {str(e)}", showarrow=False)
    
    return fig


def plot_beta_analysis(capm_df: pd.DataFrame) -> go.Figure:
    """Đồ thị phân tích Beta với xử lý lỗi toàn diện"""
    fig = go.Figure()
    
    try:
        if capm_df is None or capm_df.empty:
            fig.add_annotation(
                text="Không có dữ liệu CAPM",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=18, color="#f87171", family="Arial")
            )
            setup_chart_layout(fig, " Phân tích Beta", 500)
            return fig
        
        # Ensure we have Ticker column
        if 'Ticker' not in capm_df.columns:
            capm_df = capm_df.reset_index()
            if 'index' in capm_df.columns:
                capm_df.rename(columns={'index': 'Ticker'}, inplace=True)
        
        # Find beta column (case-insensitive)
        beta_col = None
        for col in capm_df.columns:
            if col.lower() in ['beta', 'β']:
                beta_col = col
                break
        
        if beta_col is None:
            fig.add_annotation(
                text="Không tìm thấy cột Beta. Vui lòng kiểm tra dữ liệu CAPM.",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=16, color="#fbbf24", family="Arial")
            )
            setup_chart_layout(fig, " Phân tích Beta", 500)
            return fig
        
        # Clean data and convert to numeric
        clean_df = capm_df.dropna(subset=[beta_col, 'Ticker']).copy()
        clean_df['beta'] = pd.to_numeric(clean_df[beta_col], errors='coerce')
        clean_df = clean_df.dropna(subset=['beta'])  # Remove any NaN after conversion
        
        if clean_df.empty:
            fig.add_annotation(
                text="Tất cả giá trị Beta là NaN",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=16, color="#fbbf24")
            )
            setup_chart_layout(fig, " Phân tích Beta", 500)
            return fig
        
        # Sort by beta absolute value for better visualization
        clean_df = clean_df.sort_values('beta', ascending=True).head(20)
        
        # Bloomberg Terminal colors - Green/Blue/Red gradient
        colors = ['#10b981' if b < 0.8 else '#3b82f6' if b < 1.2 else '#f59e0b' if b < 1.5 else '#ef4444' 
                  for b in clean_df['beta']]
        
        fig.add_trace(go.Bar(
            x=clean_df['beta'],
            y=clean_df['Ticker'],
            orientation='h',
            marker=dict(
                color=colors,
                line=dict(color='rgba(0, 217, 255, 0.3)', width=1.5),
                opacity=0.85
            ),
            text=clean_df['beta'].apply(lambda x: f"{x:.2f}"),
            textposition='outside',
            textfont=dict(size=11, color='#E6EDF3', family='JetBrains Mono'),
            hovertemplate='<b style="color:#00D9FF">%{y}</b><br>Beta: %{x:.3f}<br>' +
                         '<i>Biến động: %{customdata}x thị trường</i><extra></extra>',
            customdata=clean_df['beta']
        ))
        
        # Add beta = 1 reference line (cyan neon)
        fig.add_vline(
            x=1,
            line_dash="dash",
            line_color="#00D9FF",
            line_width=2,
            annotation_text="Market (Beta = 1)",
            annotation_position="top",
            annotation_font=dict(size=12, color="#00D9FF", family='Inter')
        )
        
        # Add zones
        fig.add_vrect(
            x0=0, x1=0.8,
            fillcolor="#10b981", opacity=0.15,
            layer="below", line_width=0,
            annotation_text="DEFENSIVE", 
            annotation_position="top left",
            annotation_font=dict(color="#10b981", size=11, family='Inter')
        )
        fig.add_vrect(
            x0=1.2, x1=3,
            fillcolor="#ef4444", opacity=0.15,
            layer="below", line_width=0,
            annotation_text="AGGRESSIVE", 
            annotation_position="top right",
            annotation_font=dict(color="#ef4444", size=11, family='Inter')
        )
        
        # Bloomberg Terminal Layout
        fig.update_layout(
            title={
                'text': " BETA DISTRIBUTION ANALYSIS",
                'font': {'size': 18, 'color': '#E6EDF3', 'family': 'Inter'},
                'x': 0.5,
                'xanchor': 'center'
            },
            template='plotly_dark',
            paper_bgcolor='rgba(10, 14, 39, 0.95)',
            plot_bgcolor='rgba(26, 31, 58, 0.5)',
            height=600,
            font=dict(family='Inter', size=12, color='#E6EDF3'),
            hovermode='closest',
            hoverlabel=dict(
                bgcolor='rgba(15, 23, 42, 0.95)',
                font_size=13,
                font_family='JetBrains Mono',
                bordercolor='#00D9FF'
            )
        )
        
        # Set reasonable x-axis range
        max_beta = clean_df['beta'].abs().max()
        x_range = [-0.5, min(max_beta + 0.5, 2.5)]
        
        fig.update_xaxes(
            title_text="Beta Coefficient (β)", 
            title_font=dict(size=13, family='Inter'),
            range=x_range,
            gridcolor='rgba(255, 255, 255, 0.05)',
            showgrid=True
        )
        fig.update_yaxes(
            title_text="Ticker", 
            title_font=dict(size=13, family='Inter'),
            gridcolor='rgba(255, 255, 255, 0.05)',
            showgrid=True
        )
        
    except Exception as e:
        fig.add_annotation(text=f"Error: {str(e)}", showarrow=False)
    
    return fig


def plot_risk_return(capm_df: pd.DataFrame) -> go.Figure:
    """Đồ thị Rủi ro - Lợi nhuận với xử lý lỗi toàn diện"""
    fig = go.Figure()
    
    try:
        if capm_df is None or capm_df.empty:
            fig.add_annotation(
                text="Không có dữ liệu CAPM",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=18, color="#f87171", family="Arial")
            )
            setup_chart_layout(fig, " Hồ sơ Rủi ro - Lợi nhuận", 500)
            return fig
        
        # Ensure Ticker column
        if 'Ticker' not in capm_df.columns:
            capm_df = capm_df.reset_index()
            if 'index' in capm_df.columns:
                capm_df.rename(columns={'index': 'Ticker'}, inplace=True)
        
        # Smart column detection - try multiple variations
        vol_col = None
        ret_col = None
        
        # Priority order for column matching
        vol_keywords = ['annual_volatility', 'volatility', 'biến động', 'std', 'risk']
        ret_keywords = ['expected_return', 'return', 'lợi suất', 'expected', 'mean']
        
        for col in capm_df.columns:
            col_lower = str(col).lower()
            # Check volatility
            if vol_col is None:
                for keyword in vol_keywords:
                    if keyword in col_lower:
                        vol_col = col
                        break
            # Check return
            if ret_col is None:
                for keyword in ret_keywords:
                    if keyword in col_lower:
                        ret_col = col
                        break
        
        if vol_col is None or ret_col is None:
            fig.add_annotation(
                text=f"Thiếu cột dữ liệu.<br>Tìm thấy: {capm_df.columns.tolist()}<br>Cần: 'annual_volatility', 'expected_return'",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=13, color="#fbbf24", family="Arial")
            )
            setup_chart_layout(fig, " Hồ sơ Rủi ro - Lợi nhuận", 500)
            return fig
        
        # Clean and prepare data
        clean_df = capm_df.dropna(subset=[vol_col, ret_col, 'Ticker']).copy()
        clean_df['volatility'] = clean_df[vol_col]
        clean_df['return'] = clean_df[ret_col]
        
        if clean_df.empty:
            fig.add_annotation(
                text="Tất cả giá trị rủi ro-lợi nhuận là NaN",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=16, color="#fbbf24")
            )
            setup_chart_layout(fig, " Hồ sơ Rủi ro - Lợi nhuận", 500)
            return fig
        
        # Calculate Sharpe ratio for sizing and coloring
        clean_df['sharpe'] = (clean_df['return'] - 0.035) / clean_df['volatility']  # Assuming 3.5% risk-free rate
        
        # Size based on absolute Sharpe
        sizes = clean_df['sharpe'].abs() * 30 + 12
        sizes = sizes.clip(10, 40)  # Limit size range
        
        # Bloomberg color gradient: Green (high Sharpe) to Red (low Sharpe)
        colors = clean_df['sharpe']
        
        fig.add_trace(go.Scatter(
            x=clean_df['volatility'] * 100,
            y=clean_df['return'] * 100,
            mode='markers+text',
            text=clean_df['Ticker'],
            textposition='top center',
            textfont=dict(size=9, color='#E6EDF3', family='Inter'),
            marker=dict(
                size=sizes,
                color=colors,
                colorscale=[[0, '#ef4444'], [0.5, '#3b82f6'], [1, '#10b981']],  # Red-Blue-Green
                showscale=True,
                colorbar=dict(
                    title="Sharpe Ratio",
                    titlefont=dict(size=11, family='Inter', color='#E6EDF3'),
                    tickfont=dict(size=10, family='JetBrains Mono', color='#E6EDF3'),
                    bgcolor='rgba(15, 23, 42, 0.8)',
                    bordercolor='rgba(0, 217, 255, 0.3)',
                    borderwidth=1
                ),
                line=dict(color='rgba(0, 217, 255, 0.5)', width=1.5),
                opacity=0.85
            ),
            hovertemplate='<b style="color:#00D9FF">%{text}</b><br>' +
                         '<b>Return:</b> %{y:.2f}%<br>' +
                         '<b>Risk:</b> %{x:.2f}%<br>' +
                         '<b>Sharpe:</b> %{customdata:.3f}<extra></extra>',
            customdata=clean_df['sharpe']
        ))
        
        # Efficient frontier line (cyan neon)
        if len(clean_df) > 3:
            from scipy.interpolate import make_interp_spline
            sorted_df = clean_df.sort_values('volatility')
            if len(sorted_df) >= 4:
                try:
                    x_smooth = np.linspace(sorted_df['volatility'].min(), sorted_df['volatility'].max(), 100)
                    spl = make_interp_spline(sorted_df['volatility'].values, sorted_df['return'].values, k=3)
                    y_smooth = spl(x_smooth)
                    
                    fig.add_trace(go.Scatter(
                        x=x_smooth * 100,
                        y=y_smooth * 100,
                        mode='lines',
                        name='Efficient Frontier',
                        line=dict(color='#00D9FF', width=2, dash='dash'),
                        opacity=0.6,
                        hoverinfo='skip'
                    ))
                except:
                    pass
        
        # Bloomberg Terminal Layout
        fig.update_layout(
            title={
                'text': " RISK-RETURN PROFILE",
                'font': {'size': 18, 'color': '#E6EDF3', 'family': 'Inter'},
                'x': 0.5,
                'xanchor': 'center'
            },
            template='plotly_dark',
            paper_bgcolor='rgba(10, 14, 39, 0.95)',
            plot_bgcolor='rgba(26, 31, 58, 0.5)',
            height=550,
            font=dict(family='Inter', size=12, color='#E6EDF3'),
            hovermode='closest',
            hoverlabel=dict(
                bgcolor='rgba(15, 23, 42, 0.95)',
                font_size=13,
                font_family='JetBrains Mono',
                bordercolor='#00D9FF'
            ),
            showlegend=True,
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=1.02,
                xanchor='right',
                x=1,
                bgcolor='rgba(22, 27, 34, 0.8)',
                bordercolor='rgba(255, 255, 255, 0.1)',
                borderwidth=1,
                font=dict(size=11, family='Inter', color='#FFFFFF')
            )
        )
        fig.update_xaxes(
            title_text="Độ biến động hàng năm (%)",
            title_font=dict(size=14),
            gridcolor='rgba(255,255,255,0.1)'
        )
        fig.update_yaxes(
            title_text="Lợi nhuận kỳ vọng (%)",
            title_font=dict(size=14),
            gridcolor='rgba(255,255,255,0.1)'
        )
        
    except Exception as e:
        fig.add_annotation(text=f"Error: {str(e)}", showarrow=False)
    
    return fig


def plot_arima(forecast_df: pd.DataFrame, ticker: str) -> go.Figure:
    """Đồ thị Dự báo ARIMA với historical solid line và forecast dashed line"""
    fig = go.Figure()
    
    try:
        if forecast_df is None or forecast_df.empty:
            fig.add_annotation(
                text="Không có dữ liệu dự báo",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=16, color="#f87171")
            )
            setup_chart_layout(fig, f" Dự báo ARIMA - {ticker}", 500)
            return fig
        
        # Ensure index is DateTime (convert PeriodIndex if necessary)
        if isinstance(forecast_df.index, pd.PeriodIndex):
            forecast_df = forecast_df.copy()
            forecast_df.index = forecast_df.index.to_timestamp()
        
        # Giữ toàn bộ data - không crop (range selector sẽ xử lý)
        actual_data = forecast_df[forecast_df['actual'].notna()]
        forecast_data = forecast_df[forecast_df['forecast'].notna()]
        
        # Historical data (solid line) - Bloomberg blue
        if len(actual_data) > 0:
            fig.add_trace(go.Scatter(
                x=actual_data.index,
                y=actual_data['actual'],
                mode='lines',
                name='Historical Data',
                line=dict(color='#3b82f6', width=2.5),
                hovertemplate='<b style="color:#3b82f6">Historical</b><br>%{x|%Y-%m}: %{y:.2f}<extra></extra>'
            ))
        
        # Forecast data (dashed line) - Bloomberg green
        forecast_only = forecast_data[forecast_data['actual'].isna()]
        if len(forecast_only) > 0:
            # CRITICAL FIX: Thêm điểm nối từ historical data cuối cùng
            # Để tạo connection cho line chart (đặc biệt khi chỉ có 1 điểm forecast)
            if len(actual_data) > 0:
                last_actual_point = actual_data.iloc[-1]
                # Tạo DataFrame với điểm nối + forecast
                connection_data = pd.DataFrame({
                    'index': [last_actual_point.name] + list(forecast_only.index),
                    'forecast': [last_actual_point['actual']] + list(forecast_only['forecast'])
                })
                connection_data = connection_data.set_index('index')
                
                fig.add_trace(go.Scatter(
                    x=connection_data.index,
                    y=connection_data['forecast'],
                    mode='lines+markers',  # Thêm markers để thấy rõ điểm forecast
                    name='Forecast',
                    line=dict(color='#10b981', width=2.5, dash='dash'),
                    marker=dict(size=8, color='#10b981', symbol='diamond'),
                    hovertemplate='<b style="color:#10b981">Forecast</b><br>%{x|%Y-%m}: %{y:.2f}<extra></extra>'
                ))
            else:
                # Fallback: vẽ như cũ nếu không có actual data
                fig.add_trace(go.Scatter(
                    x=forecast_only.index,
                    y=forecast_only['forecast'],
                    mode='lines+markers',
                    name='Forecast',
                    line=dict(color='#10b981', width=2.5, dash='dash'),
                    marker=dict(size=8, color='#10b981', symbol='diamond'),
                    hovertemplate='<b style="color:#10b981">Forecast</b><br>%{x|%Y-%m}: %{y:.2f}<extra></extra>'
                ))
        
        # Confidence intervals (green fill)
        if 'ci_lower' in forecast_only.columns and 'ci_upper' in forecast_only.columns:
            # CRITICAL FIX: Thêm điểm nối cho CI bounds
            if len(actual_data) > 0:
                last_actual_point = actual_data.iloc[-1]
                last_actual_value = last_actual_point['actual']
                
                # Tạo CI bounds với điểm nối
                ci_index = [last_actual_point.name] + list(forecast_only.index)
                ci_upper_vals = [last_actual_value] + list(forecast_only['ci_upper'])
                ci_lower_vals = [last_actual_value] + list(forecast_only['ci_lower'])
                
                # Upper bound
                fig.add_trace(go.Scatter(
                    x=ci_index,
                    y=ci_upper_vals,
                    mode='lines',
                    name='CI Upper',
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo='skip'
                ))
                
                # Lower bound with fill
                fig.add_trace(go.Scatter(
                    x=ci_index,
                    y=ci_lower_vals,
                    mode='lines',
                    name='95% Confidence',
                    line=dict(width=0),
                    fillcolor='rgba(16, 185, 129, 0.15)',
                    fill='tonexty',
                    hovertemplate='<b>CI 95%</b><br>Low: %{y:.2f}<extra></extra>'
                ))
            else:
                # Fallback: vẽ như cũ
                fig.add_trace(go.Scatter(
                    x=forecast_only.index,
                    y=forecast_only['ci_upper'],
                    mode='lines',
                    name='CI Upper',
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo='skip'
                ))
                
                fig.add_trace(go.Scatter(
                    x=forecast_only.index,
                    y=forecast_only['ci_lower'],
                    mode='lines',
                    name='95% Confidence',
                    line=dict(width=0),
                    fillcolor='rgba(16, 185, 129, 0.15)',
                    fill='tonexty',
                    hovertemplate='<b>CI 95%</b><br>Low: %{y:.2f}<extra></extra>'
                ))
        
        # Tính toán các mốc thời gian cho range selector
        now = forecast_df.index.max() if not forecast_df.empty else pd.Timestamp.now()
        
        # Bloomberg Terminal Layout for ARIMA với Range Selector
        fig.update_layout(
            title={
                'text': f" ARIMA FORECAST - {ticker}",
                'font': {'size': 18, 'color': '#E6EDF3', 'family': 'Inter'},
                'x': 0.5,
                'xanchor': 'center'
            },
            template='plotly_dark',
            paper_bgcolor='rgba(10, 14, 39, 0.95)',
            plot_bgcolor='rgba(26, 31, 58, 0.5)',
            height=550,
            font=dict(family='Inter', size=12, color='#E6EDF3'),
            hovermode='x unified',
            hoverlabel=dict(
                bgcolor='rgba(15, 23, 42, 0.95)',
                font_size=13,
                font_family='JetBrains Mono',
                bordercolor='#00D9FF'
            ),
            # Range Selector với default view 2 năm gần nhất
            xaxis=dict(
                title_text="Timeline",
                rangeselector=dict(
                    buttons=list([
                        dict(count=1, label="1M", step="month", stepmode="backward"),
                        dict(count=3, label="3M", step="month", stepmode="backward"),
                        dict(count=6, label="6M", step="month", stepmode="backward"),
                        dict(count=1, label="YTD", step="year", stepmode="todate"),
                        dict(count=1, label="1Y", step="year", stepmode="backward"),
                        dict(count=2, label="2Y", step="year", stepmode="backward"),
                        dict(step="all", label="ALL")
                    ]),
                    bgcolor='rgba(30, 41, 59, 0.8)',
                    activecolor='#00D9FF',
                    font=dict(color='#E6EDF3', size=11),
                    x=0.01,
                    y=1.12,
                    xanchor='left',
                    yanchor='top'
                ),
                rangeslider=dict(visible=False),
                type='date',
                # FIXED: Default range 2 năm gần nhất (không bị override)
                range=[now - pd.DateOffset(years=2), now + pd.DateOffset(months=1)],
                gridcolor='rgba(255, 255, 255, 0.05)',
                showgrid=True
            ),
            yaxis=dict(
                title_text="Price Index (Base 100)",
                gridcolor='rgba(255, 255, 255, 0.05)',
                showgrid=True,
                zeroline=True,
                zerolinecolor='rgba(255, 255, 255, 0.2)'
            ),
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=1.02,
                xanchor='right',
                x=1,
                bgcolor='rgba(22, 27, 34, 0.8)',
                bordercolor='rgba(255, 255, 255, 0.1)',
                borderwidth=1,
                font=dict(size=11, family='Inter', color='#FFFFFF')
            )
        )
        
    except Exception as e:
        fig.add_annotation(text=f"Error: {str(e)}", showarrow=False)
    
    return fig


def plot_acf_pacf(acf_data: np.ndarray, pacf_data: np.ndarray) -> go.Figure:
    """Đồ thị ACF và PACF chuyên nghiệp - 2 panel layout với 3 decimal places"""
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(
            '<b>ACF - Tự Tương quan</b>',
            '<b>PACF - Tương quan Riêng phần</b>'
        ),
        horizontal_spacing=0.15
    )
    
    try:
        # Validate and provide helpful error messages
        if acf_data is None or len(acf_data) == 0:
            fig.add_annotation(
                text=" Không có dữ liệu ACF<br>Residuals không đủ để tính toán<br>Cần ít nhất 30 điểm dữ liệu",
                showarrow=False,
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                font=dict(size=12, color="#f87171")
            )
            setup_chart_layout(fig, " Phân tích ACF & PACF", 450)
            return fig
        
        if pacf_data is None or len(pacf_data) == 0:
            fig.add_annotation(
                text=" Không có dữ liệu PACF<br>Residuals không đủ để tính toán<br>Cần ít nhất 30 điểm dữ liệu",
                showarrow=False,
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                font=dict(size=12, color="#f87171")
            )
            setup_chart_layout(fig, " Phân tích ACF & PACF", 450)
            return fig
        
        # Calculate confidence interval
        conf_interval = 1.96 / np.sqrt(len(acf_data))
        
        # ACF plot with Bloomberg colors (cyan for significant, gray for insignificant)
        lags = list(range(len(acf_data)))
        acf_colors = ['#00D9FF' if abs(val) > conf_interval else '#475569' for val in acf_data]
        
        fig.add_trace(
            go.Bar(
                x=lags,
                y=acf_data,
                marker=dict(
                    color=acf_colors,
                    line=dict(color='rgba(0, 217, 255, 0.3)', width=1)
                ),
                name='ACF',
                text=[f'{val:.3f}' for val in acf_data],
                textposition='outside',
                textfont=dict(size=9, color='#E6EDF3', family='JetBrains Mono'),
                hovertemplate='<b>Lag</b>: %{x}<br><b>ACF</b>: %{y:.3f}<extra></extra>'
            ),
            row=1, col=1
        )
        
        # PACF plot with Bloomberg colors (cyan for significant, gray for insignificant)
        lags = list(range(len(pacf_data)))
        pacf_colors = ['#00D9FF' if abs(val) > conf_interval else '#475569' for val in pacf_data]
        
        fig.add_trace(
            go.Bar(
                x=lags,
                y=pacf_data,
                marker=dict(
                    color=pacf_colors,
                    line=dict(color='rgba(0, 217, 255, 0.3)', width=1)
                ),
                name='PACF',
                text=[f'{val:.3f}' for val in pacf_data],
                textposition='outside',
                textfont=dict(size=9, color='#E6EDF3', family='JetBrains Mono'),
                hovertemplate='<b>Lag</b>: %{x}<br><b>PACF</b>: %{y:.3f}<extra></extra>'
            ),
            row=1, col=2
        )
        
        # Add confidence interval lines (dashed red)
        for col in [1, 2]:
            fig.add_hline(
                y=conf_interval,
                line_dash="dash",
                line_color="#ef4444",
                line_width=2,
                row=1, col=col,
                annotation_text=f"CI 95% (+{conf_interval:.3f})" if col == 1 else "",
                annotation_position="top right",
                annotation_font=dict(size=10, color="#ef4444")
            )
            fig.add_hline(
                y=-conf_interval,
                line_dash="dash",
                line_color="#ef4444",
                line_width=2,
                row=1, col=col,
                annotation_text=f"CI 95% (-{conf_interval:.3f})" if col == 1 else "",
                annotation_position="bottom right",
                annotation_font=dict(size=10, color="#ef4444")
            )
        
        # Bloomberg Terminal Layout
        fig.update_layout(
            title={
                'text': " ACF & PACF DIAGNOSTICS",
                'font': {'size': 18, 'color': '#E6EDF3', 'family': 'Inter'},
                'x': 0.5,
                'xanchor': 'center'
            },
            template='plotly_dark',
            paper_bgcolor='rgba(10, 14, 39, 0.95)',
            plot_bgcolor='rgba(26, 31, 58, 0.5)',
            height=500,
            font=dict(family='Inter', size=11, color='#E6EDF3'),
            showlegend=False
        )
        
        # Update axes with Bloomberg styling
        fig.update_xaxes(
            title_text="Lag",
            gridcolor='rgba(255, 255, 255, 0.05)',
            showgrid=True,
            row=1, col=1
        )
        fig.update_xaxes(
            title_text="Lag",
            gridcolor='rgba(255, 255, 255, 0.05)',
            showgrid=True,
            row=1, col=2
        )
        fig.update_yaxes(
            title_text="Tương quan",
            gridcolor='rgba(255, 255, 255, 0.05)',
            showgrid=True,
            zeroline=True,
            zerolinecolor='rgba(255, 255, 255, 0.2)',
            row=1, col=1
        )
        fig.update_yaxes(
            title_text="Tương quan",
            gridcolor='rgba(255, 255, 255, 0.05)',
            showgrid=True,
            zeroline=True,
            zerolinecolor='rgba(255, 255, 255, 0.2)',
            row=1, col=2
        )
        
    except Exception as e:
        fig.add_annotation(text=f"Lỗi: {str(e)}", showarrow=False)
    
    return fig


def kpi_card(title: str, value: str, delta: Optional[str] = None) -> str:
    """Generate HTML for KPI card"""
    delta_html = f'<div class="stat-subtitle">{delta}</div>' if delta else ''
    
    return f"""
    <div class="metric-card">
        <div class="stat-label">{title}</div>
        <div class="stat-value">{value}</div>
        {delta_html}
    </div>
    """


def plot_chart(fig: go.Figure):
    """Display plotly chart in Streamlit"""
    st.plotly_chart(fig, use_container_width=True)


# Re-export for compatibility
__all__ = [
    'apply_custom_css_pro',
    'setup_chart_layout',
    'plot_efficient_frontier',
    'plot_stationarity_tests',
    'plot_diagnostics_panel',
    'plot_monte_carlo_simulation',
    'plot_cumulative_growth',
    'plot_returns_distribution',
    'plot_correlation_heatmap',
    'plot_beta_analysis',
    'plot_risk_return',
    'plot_arima',
    'plot_acf_pacf',
    'kpi_card',
    'plot_chart'
]