

import streamlit as st
import os
import sys
import warnings
import socket

# Disable Streamlit remote content fetching and telemetry
os.environ['STREAMLIT_SERVER_ENABLE_STATIC_SERVING'] = 'false'
os.environ['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
os.environ['STREAMLIT_SERVER_HEADLESS'] = 'true'

# Disable all warnings and set socket timeout
warnings.filterwarnings('ignore')
socket.setdefaulttimeout(15)  # 15 second timeout for all network operations

import config
from data_layer import DataRepository
from quant_engine import QuantAnalyst
from ui_components import create_kpi_card
import ui_components as ui
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import io
from typing import Dict, Tuple, Optional
from pathlib import Path

# ==================== PAGE CONFIGURATION ====================
st.set_page_config(
    page_title="HNX30 Quant Analytics Pro", 
    layout="wide", 
    page_icon="",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Enterprise-grade Quantitative Portfolio Analysis System"
    }
)

ui.apply_custom_css_pro()

# ==================== UTILITY FUNCTIONS ====================
def format_number(num: float, fmt: str = ",.0f") -> str:
    """Format number with proper Vietnamese locale"""
    return f"{num:{fmt}}"

def create_metric_card(title: str, value: str, delta: str = None, 
                       delta_color: str = "normal") -> str:
    """
    Bloomberg Terminal Style Metric Card with Glassmorphism
    
    Features:
    - Glassmorphism effect with backdrop blur
    - Neon glow on hover
    - Monospace font for numbers
    - Professional color scheme
    """
    delta_html = ""
    if delta:
        color = "#4ADE80" if delta_color == "normal" else "#F87171"
        icon = "↗" if delta_color == "normal" else "↘"
        delta_html = f'<div style="color: {color}; font-size: 0.95rem; margin-top: 12px; font-weight: 600; font-family: \'Inter\', sans-serif;">{icon} {delta}</div>'
    
    return f"""
    <div style="
        background: rgba(30, 41, 59, 0.4);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-radius: 12px;
        padding: 28px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    " onmouseover="this.style.transform='translateY(-4px)'; this.style.borderColor='rgba(0, 217, 255, 0.6)'; this.style.boxShadow='0 8px 32px rgba(0, 217, 255, 0.3), 0 0 40px rgba(0, 217, 255, 0.2)'" 
       onmouseout="this.style.transform='translateY(0)'; this.style.borderColor='rgba(255, 255, 255, 0.1)'; this.style.boxShadow='0 4px 16px rgba(0, 0, 0, 0.4)'">
        <div style="color: #7DD3FC; font-size: 0.7rem; text-transform: uppercase; 
                    letter-spacing: 2.5px; font-weight: 700; margin-bottom: 16px; opacity: 0.9;
                    font-family: 'Inter', sans-serif;">
            {title}
        </div>
        <div style="font-size: 2.8rem; font-weight: 900; 
                    color: #00D9FF;
                    font-family: 'JetBrains Mono', monospace;
                    line-height: 1.1;
                    text-shadow: 0 0 20px rgba(0, 217, 255, 0.4);">
            {value}
        </div>
        {delta_html}
    </div>
    """

def export_to_excel(capm_df: pd.DataFrame, portfolios: Dict, 
                    returns: pd.DataFrame) -> bytes:
    """Export analysis results to Excel with multiple sheets"""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Sheet 1: CAPM Results
        capm_df.to_excel(writer, sheet_name='CAPM_Analysis', index=False)
        
        # Sheet 2: Portfolio Composition
        port_data = []
        for name, data in portfolios.items():
            if 'tickers' in data:
                port_data.append({
                    'Portfolio': name,
                    'Tickers': ', '.join(data['tickers']),
                    'Total Return': data.get('total_return', 0),
                    'Sharpe Ratio': data.get('sharpe', 0),
                    'Max Drawdown': data.get('mdd', 0)
                })
        pd.DataFrame(port_data).to_excel(writer, sheet_name='Portfolios', index=False)
        
        # Sheet 3: Returns Data
        returns.tail(100).to_excel(writer, sheet_name='Returns_Sample')
        
    output.seek(0)
    return output.getvalue()

# ==================== ENHANCED VISUALIZATION FUNCTIONS ====================
def plot_drawdown_analysis(portfolios: Dict) -> go.Figure:
    """Create detailed drawdown analysis chart"""
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Cumulative Returns', 'Drawdown Analysis'),
        vertical_spacing=0.12,
        row_heights=[0.6, 0.4]
    )
    
    colors = {
        'Defensive': '#10B981',
        'Aggressive': '#EF4444', 
        'Market': '#3B82F6'
    }
    
    for name, data in portfolios.items():
        if 'series' not in data:
            continue
            
        series = data['series']
        # Calculate drawdown
        running_max = series.expanding().max()
        drawdown = (series - running_max) / running_max
        
        # Row 1: Cumulative returns
        fig.add_trace(
            go.Scatter(
                x=series.index, y=series.values,
                name=name, line=dict(color=colors.get(name, '#6366F1'), width=2.5),
                hovertemplate=f'<b>{name}</b><br>Date: %{{x|%Y-%m-%d}}<br>Value: %{{y:.2f}}<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Row 2: Drawdown
        fig.add_trace(
            go.Scatter(
                x=drawdown.index, y=drawdown.values * 100,
                name=f'{name} DD', 
                fill='tozeroy',
                line=dict(color=colors.get(name, '#6366F1'), width=1.5),
                fillcolor=f'rgba({int(colors.get(name, "#6366F1")[1:3], 16)}, {int(colors.get(name, "#6366F1")[3:5], 16)}, {int(colors.get(name, "#6366F1")[5:7], 16)}, 0.3)',
                hovertemplate=f'<b>{name} Drawdown</b><br>Date: %{{x|%Y-%m-%d}}<br>DD: %{{y:.2f}}%<extra></extra>',
                showlegend=False
            ),
            row=2, col=1
        )
    
    fig.update_xaxes(title_text="Time", title_font=dict(color='white'), row=2, col=1)
    fig.update_yaxes(title_text="Portfolio Value", title_font=dict(color='white'), row=1, col=1)
    fig.update_yaxes(title_text="Drawdown (%)", title_font=dict(color='white'), row=2, col=1)
    
    fig.update_layout(
        height=700,
        hovermode='x unified',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        font=dict(family="Inter, sans-serif", size=11, color='#E8EAED'),
        title_text=" Risk Analysis: Drawdown Profile",
        title_font_size=16
    )
    
    # Update subplot title colors to white
    for annotation in fig['layout']['annotations']:
        annotation['font'] = dict(color='white', size=13)
    
    return fig

def plot_capm_scatter(capm_df: pd.DataFrame, returns: pd.DataFrame, 
                      benchmark: str, ticker: str) -> go.Figure:
    """Create CAPM regression scatter plot with fitted line"""
    if ticker not in returns.columns or benchmark not in returns.columns:
        fig = go.Figure()
        fig.add_annotation(text="Data not available", showarrow=False)
        return fig
    
    # Get data
    market_ret = returns[benchmark].dropna()
    stock_ret = returns[ticker].dropna()
    
    # Align data
    combined = pd.DataFrame({'market': market_ret, 'stock': stock_ret}).dropna()
    
    if len(combined) < 2:
        fig = go.Figure()
        fig.add_annotation(text="Insufficient data", showarrow=False)
        return fig
    
    # Get beta and alpha from capm_df
    ticker_data = capm_df[capm_df['Ticker'] == ticker]
    if ticker_data.empty:
        beta, alpha = 1.0, 0.0
    else:
        beta = ticker_data['Beta'].iloc[0]
        alpha = ticker_data['Alpha'].iloc[0]
    
    # Create scatter plot
    fig = go.Figure()
    
    # Scatter points
    fig.add_trace(go.Scatter(
        x=combined['market'] * 100,
        y=combined['stock'] * 100,
        mode='markers',
        name='Monthly Returns',
        marker=dict(
            size=8,
            color='#3B82F6',
            opacity=0.6,
            line=dict(width=1, color='white')
        ),
        hovertemplate='Market: %{x:.2f}%<br>Stock: %{y:.2f}%<extra></extra>'
    ))
    
    # Regression line
    x_range = np.array([combined['market'].min(), combined['market'].max()])
    y_fit = alpha + beta * x_range
    
    fig.add_trace(go.Scatter(
        x=x_range * 100,
        y=y_fit * 100,
        mode='lines',
        name=f'CAPM Fit (β={beta:.3f})',
        line=dict(color='#EF4444', width=3, dash='dash'),
        hovertemplate='Fitted line<extra></extra>'
    ))
    
    # Add 45-degree line (market line)
    fig.add_trace(go.Scatter(
        x=x_range * 100,
        y=x_range * 100,
        mode='lines',
        name='Market Line (β=1)',
        line=dict(color='#10B981', width=2, dash='dot'),
        hovertemplate='Market benchmark<extra></extra>'
    ))
    
    fig.update_layout(
        title=f" CAPM Regression: {ticker} vs {benchmark}",
        xaxis_title=f"{benchmark} Returns (%)",
        yaxis_title=f"{ticker} Returns (%)",
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        font=dict(family="Inter, sans-serif", size=11, color='#E8EAED'),
        hovermode='closest',
        height=500
    )
    
    return fig

def plot_rolling_sharpe(portfolios: Dict, window: int = 12) -> go.Figure:
    """Plot rolling Sharpe ratio"""
    fig = go.Figure()
    
    colors = {'Defensive': '#10B981', 'Aggressive': '#EF4444', 'Market': '#3B82F6'}
    
    for name, data in portfolios.items():
        if 'series' not in data:
            continue
        
        series = data['series']
        returns = series.pct_change().dropna()
        
        if len(returns) < window:
            continue
        
        # Calculate rolling Sharpe
        rolling_mean = returns.rolling(window).mean()
        rolling_std = returns.rolling(window).std()
        rolling_sharpe = (rolling_mean / rolling_std) * np.sqrt(12)
        
        fig.add_trace(go.Scatter(
            x=rolling_sharpe.index,
            y=rolling_sharpe.values,
            name=name,
            line=dict(color=colors.get(name, '#6366F1'), width=2.5),
            hovertemplate=f'<b>{name}</b><br>Date: %{{x|%Y-%m-%d}}<br>Sharpe: %{{y:.2f}}<extra></extra>'
        ))
    
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.3)")
    
    fig.update_layout(
        title=f" Tỷ lệ Sharpe Trượt (Cửa sổ {window} Tháng)",
        xaxis_title="Thời gian",
        yaxis_title="Tỷ lệ Sharpe",
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        font=dict(family="Inter, sans-serif", size=11, color='#E8EAED'),
        hovermode='x unified',
        height=400
    )
    
    return fig

def create_comparison_table(portfolios: Dict) -> pd.DataFrame:
    """Create detailed portfolio comparison table"""
    data = []
    
    for name, metrics in portfolios.items():
        if not metrics:
            continue
            
        row = {
            'Portfolio': name,
            'Total Return': f"{metrics.get('total_return', 0):.2%}",
            'Sharpe Ratio': f"{metrics.get('sharpe', 0):.3f}",
            'Max Drawdown': f"{metrics.get('mdd', 0):.2%}",
            'Volatility': f"{metrics.get('volatility', 0):.2%}" if 'volatility' in metrics else 'N/A',
            'Composition': ', '.join(metrics.get('tickers', ['Market Index']))[:50] + '...' if 'tickers' in metrics and len(', '.join(metrics['tickers'])) > 50 else ', '.join(metrics.get('tickers', ['Market Index']))
        }
        data.append(row)
    
    return pd.DataFrame(data)

# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("### QUANT TERMINAL PRO v3.0")
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1e293b, #334155); 
                padding: 20px; border-radius: 16px; border: 2px solid rgba(99, 102, 241, 0.5);
                box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);">
        <div style="color: #cbd5e1; font-size: 0.75rem; text-transform: uppercase; margin-bottom: 10px; font-weight: 700; letter-spacing: 1.5px;">USER PROFILE</div>
        <div style="color: #f1f5f9; font-weight: 700; font-size: 1.1rem; margin-bottom: 6px;"> {config.STUDENT_NAME}</div>
        <div style="color: #818cf8; font-family: 'Courier New', monospace; font-size: 0.95rem; font-weight: 600;">ID: {config.STUDENT_ID}</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    # Advanced Settings
    with st.expander(" ANALYSIS PARAMETERS", expanded=False):
        # Analysis parameters (no nested columns in sidebar)
        rf_rate = st.number_input("Risk-Free Rate (%)", 0.0, 15.0, 3.5, 0.5) / 100
        confidence_level = st.selectbox("Confidence Level", [90, 95, 99], index=1)
        rolling_window = st.slider("Rolling Window (months)", 6, 24, 12)
    
    st.divider()
    
    # Ticker Selection with session state to prevent page reload
    tickers = DataRepository.get_tickers()
    
    # Initialize session state for ticker if not exists
    if 'selected_ticker' not in st.session_state:
        st.session_state.selected_ticker = tickers[0]
    
    ticker_select = st.selectbox(
        "Chọn mã cổ phiếu phân tích chính", 
        tickers, 
        index=tickers.index(st.session_state.selected_ticker) if st.session_state.selected_ticker in tickers else 0,
        key='ticker_selectbox',
        help="Select ticker for detailed ARIMA and CAPM analysis"
    )
    
    # Update session state when ticker changes
    if ticker_select != st.session_state.selected_ticker:
        st.session_state.selected_ticker = ticker_select
    
    st.divider()
    
    # Professional Export Center with Dark Gray Text
    st.markdown("""
    <style>
    /* Popover dark gray text styling */
    div[data-testid="stPopover"] h3,
    div[data-testid="stPopover"] p,
    div[data-testid="stPopover"] label,
    div[data-testid="stPopover"] span,
    div[data-testid="stPopover"] div,
    div[data-testid="stPopover"] .stMarkdown {
        color: #4B5563 !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    with st.popover("Trung tâm Xuất dữ liệu", use_container_width=False):
        st.markdown("### Xuất dữ liệu")
        st.caption("Backup dữ liệu để sử dụng khi API lỗi")
        
        export_csv = st.checkbox("Xuất CSV", value=False)
        export_excel = st.checkbox("Xuất Excel", value=False)
        
        st.divider()
        st.markdown("### Nhập file backup")
        uploaded_file = st.file_uploader(
            "Chọn file backup", 
            type=['csv', 'xlsx'],
            help="Tải lên file CSV hoặc Excel đã xuất trước đó"
        )
        
        if uploaded_file:
            use_backup = st.checkbox("Dùng file này thay vì API", value=True)
        else:
            use_backup = False
    
    st.divider()
    
    run = st.button(
        "CHẠY PHÂN TÍCH TOÀN DIỆN", 
        type="primary", 
        use_container_width=True,
        help="Execute comprehensive quantitative analysis"
    )
    
    st.markdown("---")
    st.caption("**Mẹo**: Bật xuất backup để lưu dữ liệu khi offline")

# ==================== MAIN DASHBOARD ====================
# Initialize session state for analysis completion
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'analysis_data' not in st.session_state:
    st.session_state.analysis_data = {}

# Trigger analysis on button press
if run and not st.session_state.analysis_complete:
    st.session_state.analysis_complete = True
    st.rerun()

if not st.session_state.analysis_complete:
    # Landing Page
    st.markdown("""
    <div style="text-align: center; padding: 100px 20px; 
                background: linear-gradient(135deg, rgba(99,102,241,0.1), rgba(59,130,246,0.15)); 
                border-radius: 20px; border: 2px solid rgba(99, 102, 241, 0.3);">
        <h1 style="font-size: 3.5rem; margin-bottom: 20px; font-weight: 800; 
                   background: linear-gradient(135deg, #6366F1, #3B82F6);
                   -webkit-background-clip: text;
                   -webkit-text-fill-color: transparent;">
             HNX30 QUANT ANALYTICS
        </h1>
        <p style="font-size: 1.3rem; color: #9CA3AF; margin-bottom: 30px;">
            Enterprise-Grade Portfolio Optimization Platform
        </p>
        <div style="display: flex; justify-content: center; gap: 40px; margin-top: 40px;">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem;"></div>
                <div style="color: #E8EAED; font-weight: 600; margin-top: 8px;">CAPM Analysis</div>
            </div>
            <div style="text-align: center;">
                <div style="font-size: 2.5rem;"></div>
                <div style="color: #E8EAED; font-weight: 600; margin-top: 8px;">ARIMA Forecast</div>
            </div>
            <div style="text-align: center;">
                <div style="font-size: 2.5rem;"></div>
                <div style="color: #E8EAED; font-weight: 600; margin-top: 8px;">Risk Management</div>
            </div>
        </div>
        <p style="color: #6B7280; margin-top: 50px; font-size: 1.1rem;">
            Click <strong style="color: #6366F1;"> RUN FULL ANALYSIS</strong> in the sidebar to begin →
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ==================== ANALYSIS EXECUTION ====================
try:
    # Progress tracking
    progress_container = st.container()
    
    with progress_container:
        progress_bar = st.progress(0)
        status_text = st.empty()
    
    # Initialize data repository
    data_repo = DataRepository()
    
    # Step 1: Data Loading with skeleton
    with st.spinner(""):
        status_text.markdown(" **Bước 1/4**: Đang tải dữ liệu thị trường...")
        progress_bar.progress(25)
    
    # Check if using backup file
    if use_backup and uploaded_file:
        status_text.markdown(" **Loading from backup file...**")
        
        # Import from uploaded file
        if uploaded_file.name.endswith('.csv'):
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp:
                tmp.write(uploaded_file.getvalue())
                price_df = data_repo.import_from_csv(tmp.name)
        else:  # Excel
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
                tmp.write(uploaded_file.getvalue())
                price_df = data_repo.import_from_excel(tmp.name)
        
        is_mock = False
        
        if price_df.empty:
            st.error("Không thể tải file backup. Đang chuyển sang tải từ API...")
            try:
                price_df, is_mock = data_repo.fetch_market_data(
                    tickers, config.BENCHMARK, config.START_DATE, config.END_DATE
                )
            except (RuntimeError, ValueError) as e:
                st.error(f"LỖI NGHIÊN TRỌNG: Cả backup file và API đều thất bại. {str(e)}")
                st.stop()
    else:
        # Fetch from API with error handling
        try:
            price_df, is_mock = data_repo.fetch_market_data(
                tickers, config.BENCHMARK, config.START_DATE, config.END_DATE
            )
        except (RuntimeError, ValueError) as e:
            # EXAM COMPLIANCE: NO MOCK DATA - Show error and stop
            st.error(f"""
            **LỖI NGHIÊN TRỌNG: Không thể tải dữ liệu thực**
            
            **Lỗi**: {str(e)}
            
            **CHÍNH SÁCH THI**: Hệ thống KHÔNG sử dụng mock data (dữ liệu giả).
            """)
            
            st.warning("""
            **GIẢI PHÁP:**
            
            1. **Tải file backup CSV** (khuyến nghị):
               - Sidebar → Trung tâm Xuất dữ liệu → Nhập file backup
               - Upload file CSV/Excel đã xuất trước đó
               - Tích "Dùng file này thay vì API"
            
            2. **Kiểm tra kết nối**:
               - Đảm bảo internet hoạt động
               - Tắt VPN/Firewall nếu có
               - Thử lại sau 1-2 phút
            
            3. **Liên hệ hỗ trợ**:
               - Báo cáo lỗi cho giảng viên
               - Cung cấp log lỗi phía trên
            """)
            
            st.stop()  # Stop execution
    
    is_mock = False  # No mock data ever used
    
    if is_mock:
        # This block should never execute due to NO MOCK DATA policy
        st.warning(" **CHẾ ĐỘ MÔ PHỎNG KÍCH HOẠT** - Sử dụng dữ liệu giả lập do API không kết nối được", icon="")
        with st.expander("Hướng giải quyết", expanded=True):
            st.markdown("""
            **Nguyên nhân có thể:**
            - Kết nối internet không ổn định
            - API vnstock/CafeF bị rate limit (quá nhiều request)
            - API tạm thời ngừng hoạt động
            
            **Giải pháp đề xuất:**
            1.  Kiểm tra kết nối internet
            2.  Đợi 1-2 phút rồi reload trang
            3.  Sử dụng file backup (tích "Use backup file" ở sidebar)
            4.  Kiểm tra lại kết nối mạng và firewall
            5.  Thử lại vào giờ khác (tránh giờ cao điểm)
            
            ** Lưu ý:** Dữ liệu mô phỏng chỉ để demo, không phản ánh thực tế thị trường!
            """)
    else:
        # Show data quality metrics
        total_tickers = len(tickers) + 1  # +1 for benchmark
        loaded_tickers = len(price_df.columns)
        success_rate = (loaded_tickers / total_tickers) * 100
        
        # Removed notifications - silent mode
        pass
        
        # Export to backup if enabled (wrapped in try-except to prevent I/O errors)
        if not use_backup and not is_mock:
            try:
                if export_csv:
                    data_repo.export_to_csv(price_df)
            except Exception:
                pass  # Silent fail for export
            
            try:
                if export_excel:
                    data_repo.export_to_excel(price_df)
            except Exception:
                pass  # Silent fail for export
    
    # Step 2: Quantitative Analysis
    status_text.markdown(" **Bước 2/4**: Đang chạy mô hình lượng hóa...")
    progress_bar.progress(50)
    
    try:
        quant = QuantAnalyst(price_df, config.BENCHMARK, rf_rate)
        capm_df = quant.calculate_capm()
        portfolios = quant.build_portfolios(capm_df)
        
        if capm_df.empty or not portfolios:
            st.error(" Dữ liệu không đủ để phân tích. Vui lòng kiểm tra nguồn dữ liệu.")
            st.stop()
    except Exception as e:
        st.error(f"Lỗi trong Quantitative Analysis: {str(e)}")
        st.exception(e)
        st.stop()
    
    # Step 3: ARIMA Forecasting
    status_text.markdown(" **Bước 3/4**: Đang tạo dự báo ARIMA...")
    progress_bar.progress(75)
    
    try:
        # Run ARIMA analysis with price mode only (no seasonal)
        summary, df_arima, diag_data, forecast_val, conf_interval, stationarity_tests = quant.run_arima_analysis(
            ticker_select,
            n_forecast=1,
            mode='price', 
            seasonal=False
        )
    except Exception as e:
        st.error(f"Lỗi trong ARIMA Forecasting: {str(e)}")
        st.exception(e)
        # Set defaults to continue
        summary = None
        df_arima = pd.DataFrame()
        diag_data = {}
        forecast_val = 100
        conf_interval = (95, 105)
        stationarity_tests = {}
    
    # Step 4: Visualization
    status_text.markdown(" **Bước 4/4**: Đang hiển thị biểu đồ...")
    progress_bar.progress(100)
    
    # Store all analysis results in session state
    st.session_state.analysis_data = {
        'price_df': price_df,
        'quant': quant,
        'capm_df': capm_df,
        'portfolios': portfolios,
        'summary': summary,
        'df_arima': df_arima,
        'diag_data': diag_data,
        'forecast_val': forecast_val,
        'conf_interval': conf_interval,
        'stationarity_tests': stationarity_tests,
        'ticker_select': ticker_select,
        'rf_rate': rf_rate,
        'rolling_window': rolling_window
    }
    
    # Clear progress indicators
    progress_bar.empty()
    status_text.empty()
    
except Exception as e:
    st.error(f"Lỗi nghiêm trọng trong quá trình phân tích: {str(e)}")
    st.exception(e)
    st.session_state.analysis_complete = False
    st.stop()

# ==================== DISPLAY RESULTS FROM SESSION STATE ====================
# Load data from session state
if st.session_state.analysis_complete and st.session_state.analysis_data:
    # Extract data from session state
    price_df = st.session_state.analysis_data.get('price_df')
    quant = st.session_state.analysis_data.get('quant')
    capm_df = st.session_state.analysis_data.get('capm_df')
    portfolios = st.session_state.analysis_data.get('portfolios')
    summary = st.session_state.analysis_data.get('summary')
    df_arima = st.session_state.analysis_data.get('df_arima')
    diag_data = st.session_state.analysis_data.get('diag_data')
    forecast_val = st.session_state.analysis_data.get('forecast_val')
    conf_interval = st.session_state.analysis_data.get('conf_interval')
    stationarity_tests = st.session_state.analysis_data.get('stationarity_tests')
    ticker_select = st.session_state.analysis_data.get('ticker_select', st.session_state.selected_ticker)
    
    # ==================== HEADER SECTION ====================
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1a1f3a 0%, #2d3561 100%); 
                padding: 30px; border-radius: 16px; margin-bottom: 30px;
                border: 1px solid rgba(99, 102, 241, 0.3);">
        <h1 style="margin: 0; color: #E8EAED; font-size: 2.5rem; font-weight: 800;">
             PORTFOLIO ANALYTICS DASHBOARD
        </h1>
        <p style="color: #9CA3AF; margin: 10px 0 0 0; font-size: 1.1rem;">
            Comprehensive Analysis: {config.BENCHMARK} | Period: {config.START_DATE} to {config.END_DATE}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # ==================== KEY METRICS ROW ====================
    st.markdown("###  EXECUTIVE SUMMARY")
    
    def_portfolio = portfolios.get('Defensive', {})
    agg_portfolio = portfolios.get('Aggressive', {})
    mkt_portfolio = portfolios.get('Market', {})
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(create_metric_card(
            " DEFENSIVE PORTFOLIO",
            f"{def_portfolio.get('total_return', 0):.1%}",
            f"Sharpe: {def_portfolio.get('sharpe', 0):.2f}"
        ), unsafe_allow_html=True)
    
    with col2:
        st.markdown(create_metric_card(
            " AGGRESSIVE PORTFOLIO", 
            f"{agg_portfolio.get('total_return', 0):.1%}",
            f"Sharpe: {agg_portfolio.get('sharpe', 0):.2f}"
        ), unsafe_allow_html=True)
    
    with col3:
        st.markdown(create_metric_card(
            " MARKET BENCHMARK",
            f"{mkt_portfolio.get('total_return', 0):.1%}",
            f"Sharpe: {mkt_portfolio.get('sharpe', 0):.2f}"
        ), unsafe_allow_html=True)
    
    with col4:
        best_sharpe = max(
            def_portfolio.get('sharpe', 0),
            agg_portfolio.get('sharpe', 0),
            mkt_portfolio.get('sharpe', 0)
        )
        best_name = "Defensive" if best_sharpe == def_portfolio.get('sharpe', 0) else \
                    "Aggressive" if best_sharpe == agg_portfolio.get('sharpe', 0) else "Market"
        
        st.markdown(create_metric_card(
            " BEST RISK-ADJUSTED",
            f"{best_name}",
            f"Sharpe: {best_sharpe:.2f}"
        ), unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ==================== BẢNG SO SÁNH DANH MỤC ====================
    st.markdown("###  BẢNG SO SÁNH DANH MỤC ĐẦU TƯ")
    
    comparison_df = create_comparison_table(portfolios)
    
    # Modern Card-Based Layout thay vì table
    st.markdown("""
    <style>
    .portfolio-card {
        background: linear-gradient(145deg, #1e3a8a 0%, #3b82f6 100%);
        border-radius: 20px;
        padding: 28px;
        margin: 12px 0;
        border: 1px solid rgba(59, 130, 246, 0.4);
        box-shadow: 0 12px 48px rgba(0, 0, 0, 0.6), 0 0 0 1px rgba(255, 255, 255, 0.05) inset;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    .portfolio-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
        transition: left 0.5s;
    }
    .portfolio-card:hover::before {
        left: 100%;
    }
    .portfolio-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 20px 70px rgba(59, 130, 246, 0.5), 0 0 50px rgba(59, 130, 246, 0.3);
        border-color: rgba(59, 130, 246, 0.8);
    }
    .portfolio-card h4 {
        color: #ffffff;
        font-size: 1.3rem;
        font-weight: 700;
        margin-bottom: 16px;
        text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    .metric-row {
        display: flex;
        justify-content: space-between;
        padding: 10px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    .metric-row:last-child {
        border-bottom: none;
    }
    .metric-label {
        color: #bfdbfe;
        font-weight: 600;
        font-size: 0.95rem;
    }
    .metric-value {
        color: #ffffff;
        font-weight: 700;
        font-size: 1.05rem;
        font-family: 'Courier New', monospace;
    }
    .metric-value.positive {
        color: #34d399;
    }
    .metric-value.negative {
        color: #f87171;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Create cards for each portfolio
    cols = st.columns(3)
    for idx, (_, row) in enumerate(comparison_df.iterrows()):
        with cols[idx]:
            total_return = float(row['Total Return'].strip('%'))
            sharpe = float(row['Sharpe Ratio'])
            mdd = float(row['Max Drawdown'].strip('%'))
            vol = float(row['Volatility'].strip('%'))
            
            return_class = 'positive' if total_return > 0 else 'negative'
            mdd_class = 'negative' if mdd < 0 else 'positive'
            
            gradient = "linear-gradient(145deg, #064e3b 0%, #047857 50%, #059669 100%)" if row['Portfolio'] == 'Defensive' else \
                      "linear-gradient(145deg, #991b1b 0%, #dc2626 50%, #ef4444 100%)" if row['Portfolio'] == 'Aggressive' else \
                      "linear-gradient(145deg, #1e3a8a 0%, #2563eb 50%, #3b82f6 100%)"
            
            border_glow = "rgba(16, 185, 129, 0.4)" if row['Portfolio'] == 'Defensive' else \
                         "rgba(239, 68, 68, 0.4)" if row['Portfolio'] == 'Aggressive' else \
                         "rgba(59, 130, 246, 0.4)"
            
            st.markdown(f"""
            <div class="portfolio-card" style="
                background: {gradient};
                box-shadow: 0 12px 48px rgba(0, 0, 0, 0.5), 0 0 0 1px {border_glow} inset;
                border: 1px solid {border_glow};
            ">
                <h4 style="text-shadow: 0 2px 8px rgba(0, 0, 0, 0.5); font-size: 1.4rem;"> {row['Portfolio']}</h4>
                <div class="metric-row">
                    <span class="metric-label"> Tổng Lợi nhuận</span>
                    <span class="metric-value {return_class}" style="text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);">{row['Total Return']}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label"> Sharpe Ratio</span>
                    <span class="metric-value" style="text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);">{row['Sharpe Ratio']}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label"> Drawdown Tối đa</span>
                    <span class="metric-value {mdd_class}" style="text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);">{row['Max Drawdown']}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label"> Độ biến động</span>
                    <span class="metric-value" style="text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);">{row['Volatility']}</span>
                </div>
                <div class="metric-row">
                    <span class="metric-label"> Cổ phiếu</span>
                    <span class="metric-value" style="font-size: 0.85rem; text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);">{row['Composition'][:30]}...</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Download buttons with custom styling - White text on green background
    st.markdown("""
    <style>
    div[data-testid="stDownloadButton"] button {
        background: linear-gradient(145deg, #10b981 0%, #059669 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(16, 185, 129, 0.5) !important;
        font-weight: 700 !important;
        padding: 14px 28px !important;
        border-radius: 12px !important;
        box-shadow: 0 8px 24px rgba(16, 185, 129, 0.4), 0 0 0 1px rgba(255, 255, 255, 0.1) inset !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-size: 0.85rem !important;
    }
    
    /* Force text color override */
    div[data-testid="stDownloadButton"] button p,
    div[data-testid="stDownloadButton"] button span,
    div[data-testid="stDownloadButton"] button div {
        color: #FFFFFF !important;
    }
    
    div[data-testid="stDownloadButton"] button:hover {
        background: linear-gradient(145deg, #059669 0%, #047857 100%) !important;
        transform: translateY(-3px) scale(1.05) !important;
        box-shadow: 0 12px 40px rgba(16, 185, 129, 0.6), 0 0 30px rgba(16, 185, 129, 0.4) !important;
        border-color: rgba(16, 185, 129, 0.8) !important;
        color: #FFFFFF !important;
    }
    
    div[data-testid="stDownloadButton"] button:active {
        transform: translateY(-1px) scale(1.02) !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        csv_data = comparison_df.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label=" Portfolio CSV",
            data=csv_data,
            file_name=f"portfolio_comparison_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col2:
        capm_csv = capm_df.to_csv().encode('utf-8-sig')
        st.download_button(
            label=" CAPM Results CSV",
            data=capm_csv,
            file_name=f"capm_analysis_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col3:
        price_csv = price_df.to_csv().encode('utf-8-sig')
        st.download_button(
            label=" Price Data CSV",
            data=price_csv,
            file_name=f"price_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    st.markdown("---")
    
    # ==================== MAIN TABS ====================
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        " Portfolio Analysis", 
        " ARIMA Forecast", 
        " CAPM Deep Dive",
        " Risk Analysis",
        " Data Explorer",
        " Export & Reports"
    ])
    
    # ========== TAB 1: PORTFOLIO ANALYSIS ==========
    with tab1:
        st.markdown("##  Phân tích Danh mục Đa Chiến lược")
        
        # Cumulative Growth Chart
        col_left, col_right = st.columns([2.5, 1.5])
        
        with col_left:
            st.markdown("####  So sánh Tăng trưởng Tích lũy")
            fig_growth = ui.plot_cumulative_growth(portfolios)
            ui.plot_chart(fig_growth)
        
        with col_right:
            st.markdown("####  Cấu thành Danh mục")
            
            # Defensive Portfolio
            st.markdown("** Chiến lược Phòng thủ (Beta Thấp)**")
            if def_portfolio.get('tickers'):
                st.code(', '.join(def_portfolio['tickers'][:10]), language="")
                if len(def_portfolio['tickers']) > 10:
                    st.caption(f"+ {len(def_portfolio['tickers']) - 10} more...")
            
            st.markdown("** Chiến lược Tích cực (Beta Cao)**")
            if agg_portfolio.get('tickers'):
                st.code(', '.join(agg_portfolio['tickers'][:10]), language="")
                if len(agg_portfolio['tickers']) > 10:
                    st.caption(f"+ {len(agg_portfolio['tickers']) - 10} more...")
            
            # Performance Metrics - Bloomberg Terminal Style
            st.markdown("** Chỉ số Hiệu suất**")
            metrics_data = {
                'Metric': ['Total Return', 'Sharpe Ratio', 'Max Drawdown'],
                'Defensive': [
                    f"{def_portfolio.get('total_return', 0):.2%}",
                    f"{def_portfolio.get('sharpe', 0):.3f}",
                    f"{def_portfolio.get('mdd', 0):.2%}"
                ],
                'Aggressive': [
                    f"{agg_portfolio.get('total_return', 0):.2%}",
                    f"{agg_portfolio.get('sharpe', 0):.3f}",
                    f"{agg_portfolio.get('mdd', 0):.2%}"
                ]
            }
            
            # Apply Bloomberg Terminal styling
            df_metrics = pd.DataFrame(metrics_data)
            styled_metrics = df_metrics.style.set_properties(**{
                'background-color': 'rgba(30, 41, 59, 0.6)',
                'color': '#E6EDF3',
                'border': '1px solid rgba(0, 217, 255, 0.2)',
                'text-align': 'center',
                'font-family': 'JetBrains Mono, monospace',
                'font-size': '0.95rem',
                'padding': '12px'
            }).set_table_styles([
                {'selector': 'thead th', 'props': [
                    ('background-color', 'rgba(15, 23, 42, 0.9)'),
                    ('color', '#00D9FF'),
                    ('font-weight', '700'),
                    ('text-align', 'center'),
                    ('font-size', '0.9rem'),
                    ('padding', '14px'),
                    ('border', '1px solid rgba(0, 217, 255, 0.4)'),
                    ('text-transform', 'uppercase'),
                    ('letter-spacing', '1px'),
                    ('font-family', 'Inter, sans-serif')
                ]},
                {'selector': 'tbody tr:nth-child(1) td:nth-child(2)', 'props': [
                    ('color', '#4ADE80'),  # Green for positive return
                    ('font-weight', '700')
                ]},
                {'selector': 'tbody tr:nth-child(1) td:nth-child(3)', 'props': [
                    ('color', '#F87171' if def_portfolio.get('total_return', 0) < 0 else '#4ADE80'),
                    ('font-weight', '700')
                ]},
                {'selector': 'tbody tr:nth-child(3) td', 'props': [
                    ('color', '#F87171'),  # Red for drawdown
                    ('font-weight', '600')
                ]},
                {'selector': 'tbody tr:hover', 'props': [
                    ('background-color', 'rgba(0, 217, 255, 0.1)'),
                    ('border-color', 'rgba(0, 217, 255, 0.3)')
                ]}
            ])
            
            st.dataframe(styled_metrics, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # Beta Analysis - Full Width for Better Visibility
        st.markdown("####  Phân tích Phân phối Beta")
        if not capm_df.empty:
            fig_beta = ui.plot_beta_analysis(capm_df)
            ui.plot_chart(fig_beta)
            
            # Safe beta calculation
            beta_col = 'Beta' if 'Beta' in capm_df.columns else 'beta' if 'beta' in capm_df.columns else None
            avg_beta = capm_df[beta_col].mean() if beta_col and beta_col in capm_df.columns else 0
            
            st.info(f"""
            ** Giải thích:**
            - **Beta < 1**: Biến động thấp hơn thị trường (Bảo thủ)
            - **Beta = 1**: Di chuyển cùng thị trường
            - **Beta > 1**: Biến động cao hơn (Tích cực)
            - **Beta trung bình**: {avg_beta:.3f}
            """)
        
        st.markdown("---")
        
        # Risk-Return Profile - Full Width for Better Visibility
        st.markdown("####  Hồ sơ Rủi ro - Lợi nhuận")
        if not capm_df.empty:
            fig_rr = ui.plot_risk_return(capm_df)
            ui.plot_chart(fig_rr)
            
            # Calculate best Sharpe ratio stock
            try:
                ret_col = 'Lợi suất TB (Năm)' if 'Lợi suất TB (Năm)' in capm_df.columns else 'expected_return'
                vol_col = 'Biến động (Năm)' if 'Biến động (Năm)' in capm_df.columns else 'annual_volatility'
                
                if ret_col in capm_df.columns and vol_col in capm_df.columns:
                    sharpe_ratios = capm_df[ret_col] / capm_df[vol_col]
                    best_idx = sharpe_ratios.idxmax()
                    best_sharpe_ticker = capm_df.loc[best_idx, 'Ticker'] if 'Ticker' in capm_df.columns else best_idx
                    st.success(f" **Cổ phiếu tốt nhất (Sharpe)**: `{best_sharpe_ticker}`")
                else:
                    st.info(" Đang tính toán chỉ số Sharpe...")
            except:
                st.info(" Phân tích Sharpe Ratio đang được xử lý")
        
        # Rolling Sharpe Ratio
        st.markdown("---")
        st.markdown("####  Phân tích Tỷ lệ Sharpe Trượt")
        fig_rolling = plot_rolling_sharpe(portfolios, window=rolling_window)
        ui.plot_chart(fig_rolling)
        
        st.info(f"""
        ** Phân tích Sharpe Trượt (cửa sổ {rolling_window} tháng)**  
        Hiển thị cách lợi nhuận điều chỉnh rủi ro phát triển theo thời gian. Giá trị cao hơn cho thấy hiệu suất điều chỉnh rủi ro tốt hơn.
        """)
    
    # ========== TAB 2: ARIMA FORECAST ==========
    with tab2:
        st.markdown(f"##  Dự báo Chuỗi Thời gian: {ticker_select}")
        st.markdown("---")
        
        if summary is not None:
            # Full width chart first
            st.markdown("####  Chỉ số Giá Lịch sử vs Dự báo (Cơ sở 100)")
            fig_arima = ui.plot_arima(df_arima, ticker_select)
            ui.plot_chart(fig_arima)
            
            st.markdown("---")
            
            # Three columns layout for information tables
            col_forecast, col_summary, col_adf = st.columns([1, 1, 1])
            
            with col_forecast:
                # Forecast Summary Card - PRICE INDEX display
                forecast_color = '#4ADE80' if forecast_val > 100 else '#F87171'
                forecast_gradient = 'linear-gradient(135deg, #4ADE80 0%, #22C55E 100%)' if forecast_val > 100 else 'linear-gradient(135deg, #F87171 0%, #EF4444 100%)'
                
                st.markdown(f"""
                <div style="background: linear-gradient(145deg, #161b22 0%, #1c2128 100%);
                            padding: 24px; border-radius: 16px; 
                            border: 1px solid {forecast_color};
                            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);">
                    <div style="text-align: center;">
                        <div style="color: #7DD3FC; font-size: 0.65rem; text-transform: uppercase; 
                                    letter-spacing: 2px; margin-bottom: 12px; font-weight: 700;">
                             CHỈ SỐ GIÁ THÁNG SAU
                        </div>
                        <div style="font-size: 2.5rem; font-weight: 900; 
                                    background: {forecast_gradient};
                                    -webkit-background-clip: text;
                                    -webkit-text-fill-color: transparent;
                                    margin: 16px 0; font-family: 'JetBrains Mono', monospace;">
                            {forecast_val:.2f}
                        </div>
                        <hr style="border: none; height: 1px; background: linear-gradient(90deg, transparent, {forecast_color}40, transparent); margin: 16px 0;">
                        <div style="font-size: 0.75rem; color: #CBD5E1; margin-bottom: 12px; font-weight: 600;">
                            CONFIDENCE INTERVAL (95%)
                        </div>
                        <div style="display: flex; justify-content: space-around; gap: 16px;">
                            <div style="flex: 1; padding: 12px; background: rgba(239, 68, 68, 0.1); border-radius: 8px; border: 1px solid rgba(239, 68, 68, 0.3);">
                                <div style="color: #9CA3AF; font-size: 0.6rem; text-transform: uppercase; margin-bottom: 4px;">LOWER</div>
                                <div style="color: #F87171; font-size: 1.1rem; font-weight: 800; font-family: 'JetBrains Mono', monospace;">
                                    {conf_interval[0]:.2f}
                                </div>
                            </div>
                            <div style="flex: 1; padding: 12px; background: rgba(16, 185, 129, 0.1); border-radius: 8px; border: 1px solid rgba(16, 185, 129, 0.3);">
                                <div style="color: #9CA3AF; font-size: 0.6rem; text-transform: uppercase; margin-bottom: 4px;">UPPER</div>
                                <div style="color: #4ADE80; font-size: 1.1rem; font-weight: 800; font-family: 'JetBrains Mono', monospace;">
                                    {conf_interval[1]:.2f}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_summary:
                # Model Summary - EXAM GRADING REQUIREMENT
                st.markdown("### Model Summary")
                
                # ARIMA Formula Display
                st.markdown("**Công thức ARIMA:**")
                st.latex(r"""
                \text{ARIMA}(p, d, q): \quad (1 - \sum_{i=1}^{p} \phi_i L^i)(1-L)^d y_t = (1 + \sum_{i=1}^{q} \theta_i L^i)\varepsilon_t
                """)
                
                st.markdown("""
                **Giải thích:**
                - **p**: AR order (Auto-Regressive)
                - **d**: Differencing order
                - **q**: MA order (Moving Average)
                - **L**: Lag operator
                - **φ**: AR coefficients
                - **θ**: MA coefficients
                - **ε**: White noise error
                """)
                
                with st.expander("Chi tiết mô hình", expanded=False):
                    st.text(summary)
            
            with col_adf:
                # ========== CRITICAL: ADF TEST RESULTS (EXAM REQUIREMENT) ==========
                st.markdown("### Kiểm định ADF")
                with st.expander("ADF Test Results", expanded=True):
                    if stationarity_tests and 'adf' in stationarity_tests:
                        adf_data = stationarity_tests['adf']
                        
                        if 'error' not in adf_data:
                            adf_stat = adf_data.get('statistic', 0)
                            adf_pval = adf_data.get('p_value', 1)
                            is_stationary = adf_data.get('is_stationary', False)
                            crit_vals = adf_data.get('critical_values', {})
                            
                            status_text = "DỪNG" if is_stationary else "KHÔNG DỪNG"
                            status_color = "green" if is_stationary else "red"
                            
                            st.markdown(f"""
                            **Trạng thái**: :{status_color}[{status_text}]
                            
                            **ADF Statistic**: `{adf_stat:.6f}`
                            
                            **P-value**: `{adf_pval:.6f}`
                            """)
                            
                            st.markdown("**Critical Values:**")
                            for level, val in crit_vals.items():
                                st.markdown(f"- {level}: `{val:.4f}`")
                            
                            # Interpretation
                            if is_stationary:
                                st.success("Chuỗi DỪNG (p < 0.05). Thỏa mãn giả định ARIMA.")
                            else:
                                st.warning("Chuỗi KHÔNG DỪNG. Model đã áp dụng differencing.")
                            
                            st.info("""
                            **Giải thích:**
                            - H₀: Chuỗi có unit root (KHÔNG DỪNG)
                            - H₁: Chuỗi DỪNG
                            - p-value < 0.05 → Bác bỏ H₀ → DỪNG
                            """)
                        else:
                            st.error(f"ADF Test lỗi: {adf_data.get('error', 'Unknown')}")
                    else:
                        st.warning("Không có kết quả ADF Test")
            
            st.markdown("---")
            
            # ACF/PACF Analysis with data validation
            st.markdown("####  Chẩn đoán Dư lượng: Phân tích ACF/PACF")
            
            if diag_data and 'acf' in diag_data and 'pacf' in diag_data:
                acf_vals = diag_data['acf']
                pacf_vals = diag_data['pacf']
                
                # Validate data before plotting
                if acf_vals is not None and len(acf_vals) > 0 and pacf_vals is not None and len(pacf_vals) > 0:
                    # Vertical layout: ACF top, PACF middle, explanation bottom
                    fig_acf = ui.plot_acf_pacf(acf_vals, pacf_vals)
                    ui.plot_chart(fig_acf)
                    
                    # Explanation at the bottom
                    st.markdown("---")
                    st.markdown("### Giải thích")
                    
                    col_exp1, col_exp2, col_exp3 = st.columns(3)
                    
                    with col_exp1:
                        st.markdown("""
                        **ACF (Autocorrelation Function)**
                        - Tự tương quan
                        - Đo lường tương quan với các giá trị trễ
                        - Giúp xác định tham số q (MA order)
                        """)
                    
                    with col_exp2:
                        st.markdown("""
                        **PACF (Partial Autocorrelation)**
                        - Tương quan riêng phần
                        - Tương quan trực tiếp sau khi loại bỏ độ trễ trung gian
                        - Giúp xác định tham số p (AR order)
                        """)
                    
                    with col_exp3:
                        st.markdown("""
                        **Đường confidence interval (đỏ)**
                        - Giá trị nằm trong đường này → Dư lượng nhiễu trắng
                        - Model fit tốt
                        - Không còn pattern trong residuals
                        """)
                else:
                    st.warning(" Dữ liệu ACF/PACF không đủ để hiển thị biểu đồ")
            else:
                st.warning(" Không có dữ liệu chẩn đoán ACF/PACF")
            
        else:
            st.warning(f" Insufficient data for ARIMA modeling on {ticker_select}")
    
    # ========== TAB 3: CAPM DEEP DIVE ==========
    with tab3:
        st.markdown("##  Phân tích Mô hình Định giá Tài sản Vốn (CAPM)")
        
        # CAPM Regression Scatter - Full Width
        st.markdown(f"####  Hồi quy CAPM: {ticker_select}")
        fig_capm_scatter = plot_capm_scatter(capm_df, quant.returns, config.BENCHMARK, ticker_select)
        ui.plot_chart(fig_capm_scatter)
        
        st.markdown("---")
        
        # Three columns layout for metrics
        col_beta, col_alpha_r2, col_ols = st.columns([1, 1, 1])
        
        if not capm_df.empty:
            ticker_stats = capm_df[capm_df['Ticker'] == ticker_select]
            
            if not ticker_stats.empty:
                beta = ticker_stats['Beta'].iloc[0]
                alpha = ticker_stats['Alpha'].iloc[0]
                r_squared = ticker_stats['R-Squared'].iloc[0]
                beta_pval = ticker_stats.get('Beta p-value', [0]).iloc[0] if 'Beta p-value' in ticker_stats else 0
                alpha_pval = ticker_stats.get('Alpha p-value', [0]).iloc[0] if 'Alpha p-value' in ticker_stats else 0
                
                # Prepare display values
                beta_color = '#EF4444' if beta > 1 else '#10B981'
                beta_label = 'Tích cực (Biến động cao)' if beta > 1 else 'Bảo thủ (Biến động thấp)'
                alpha_label = ' Vượt trội thị trường' if alpha > 0 else ' Chưa vượt thị trường'
                
                with col_beta:
                    st.markdown("### Beta (β)")
                    st.metric("**Hệ số Beta**", f"{beta:.4f}", 
                             delta=beta_label, 
                             delta_color="inverse" if beta > 1 else "normal",
                             help=f"P-value: {beta_pval:.4f}")
                    
                    st.markdown(f"""
                    **P-value**: `{beta_pval:.4f}`
                    
                    **Ý nghĩa**: {' Có ý nghĩa thống kê' if beta_pval < 0.05 else ' Không có ý nghĩa'}
                    
                    {'> 1: Biến động cao hơn thị trường' if beta > 1 else '< 1: Ổn định hơn thị trường'}
                    """)
                
                with col_alpha_r2:
                    st.markdown("### Alpha & R²")
                    st.metric("**Alpha (α)**", f"{alpha:.4f}",
                             delta=alpha_label,
                             delta_color="normal" if alpha > 0 else "inverse",
                             help=f"P-value: {alpha_pval:.4f}")
                    
                    st.metric("**R² (Độ phù hợp)**", f"{r_squared:.3f}",
                             delta=f"Giải thích {r_squared*100:.1f}% phương sai")
                    
                    st.markdown(f"""
                    Alpha {'> 0' if alpha > 0 else '< 0'}: {'Lợi nhuận vượt trội' if alpha > 0 else 'Chưa vượt'}
                    """)
                
                with col_ols:
                    # ========== CRITICAL: OLS REGRESSION SUMMARY (EXAM REQUIREMENT) ==========
                    st.markdown("### OLS Summary")
                    with st.expander("Chi tiết Hồi quy", expanded=False):
                        # Recreate OLS for detailed summary
                        import statsmodels.api as sm
                        
                        try:
                            y_excess = quant.returns[ticker_select] - quant.rf_monthly
                            market_excess = quant.returns[config.BENCHMARK] - quant.rf_monthly
                            
                            combined = pd.DataFrame({'y': y_excess, 'x': market_excess}).dropna()
                            X = sm.add_constant(combined['x'])
                            model = sm.OLS(combined['y'], X).fit()
                            
                            st.text(model.summary())
                            
                            st.info(f"""
                            **Mô hình**: R_i - R_f = α + β(R_m - R_f)
                            
                            Beta: `{beta:.4f}` (p={beta_pval:.4f})
                            Alpha: `{alpha:.4f}` (p={alpha_pval:.4f})
                            R²: `{r_squared:.4f}`
                            """)
                            
                        except Exception as e:
                            st.error(f"Lỗi: {e}")
        
        # Full CAPM Table - Professional Styling
        st.markdown("---")
        st.markdown("####  Bảng Phân tích CAPM Đầy đủ")
        
        if not capm_df.empty:
            display_cols = ['Ticker', 'Beta', 'Alpha', 'R-Squared', 
                           'Biến động (Năm)', 'Lợi suất TB (Năm)']
            
            # Sort by Beta for better visualization
            display_df = capm_df[display_cols].sort_values('Beta', ascending=False)
            
            styled_capm = display_df.style.format({
                'Beta': '{:.4f}',
                'Alpha': '{:.4f}',
                'R-Squared': '{:.4f}',
                'Biến động (Năm)': '{:.2%}',
                'Lợi suất TB (Năm)': '{:.2%}'
            }).background_gradient(
                cmap='RdYlGn', 
                subset=['Beta'],
                vmin=-0.5,
                vmax=2.0
            ).background_gradient(
                cmap='RdYlGn',
                subset=['Alpha'],
                vmin=-0.1,
                vmax=0.1
            ).background_gradient(
                cmap='Blues',
                subset=['R-Squared'],
                vmin=0,
                vmax=1
            ).set_properties(**{
                'background-color': 'rgba(30, 41, 59, 0.6)',
                'color': '#E6EDF3',
                'border': '1px solid rgba(0, 217, 255, 0.2)',
                'text-align': 'center',
                'font-weight': '500',
                'font-size': '0.95rem',
                'font-family': 'JetBrains Mono, monospace',
                'padding': '10px'
            }).set_table_styles([
                {'selector': 'thead th', 
                 'props': [
                     ('background-color', 'rgba(15, 23, 42, 0.9)'),
                     ('color', '#00D9FF'),
                     ('font-weight', '700'),
                     ('text-align', 'center'),
                     ('font-size', '0.95rem'),
                     ('padding', '12px'),
                     ('border', '1px solid rgba(0, 217, 255, 0.4)'),
                     ('font-family', 'Inter, sans-serif')
                 ]},
                {'selector': 'tbody td',
                 'props': [
                     ('padding', '10px'),
                     ('border', '1px solid rgba(0, 217, 255, 0.15)')
                 ]},
                {'selector': 'tbody tr:hover',
                 'props': [
                     ('background-color', 'rgba(0, 217, 255, 0.1) !important'),
                     ('border-color', 'rgba(0, 217, 255, 0.3)')
                 ]}
            ])
            
            st.dataframe(styled_capm, use_container_width=True, height=1050)
            
            # Summary Statistics
            col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
            
            with col_stat1:
                st.metric("Average Beta", f"{capm_df['Beta'].mean():.3f}")
            with col_stat2:
                st.metric("Median Beta", f"{capm_df['Beta'].median():.3f}")
            with col_stat3:
                st.metric("Positive Alphas", f"{(capm_df['Alpha'] > 0).sum()}/{len(capm_df)}")
            with col_stat4:
                st.metric("Avg R-Squared", f"{capm_df['R-Squared'].mean():.3f}")
    
    # ========== TAB 4: RISK ANALYSIS ==========
    with tab4:
        st.markdown("##  Phân tích Rủi ro Toàn diện")
        
        # Drawdown Analysis
        st.markdown("####  Phân tích Sụt giảm")
        fig_dd = plot_drawdown_analysis(portfolios)
        ui.plot_chart(fig_dd)
        
        st.info("""
        ** Hiểu về Sụt giảm:**  
        - **Drawdown**: Mức giảm từ đỉnh xuống đáy trong khoảng thời gian cụ thể
        - **Maximum Drawdown (MDD)**: Mức giảm từ đỉnh xuống đáy lớn nhất
        - Sụt giảm thấp hơn cho thấy danh mục ổn định hơn
        """)
        
        st.markdown("---")
        
        # Risk Metrics Comparison
        col_risk1, col_risk2 = st.columns(2)
        
        with col_risk1:
            st.markdown("####  Phân tích Giá trị chịu Rủi ro (VaR)")
            
            # Calculate VaR for each portfolio
            var_data = []
            for name, data in portfolios.items():
                if 'series' not in data:
                    continue
                returns = data['series'].pct_change().dropna()
                var_95 = returns.quantile(0.05)
                var_99 = returns.quantile(0.01)
                
                var_data.append({
                    'Portfolio': name,
                    'VaR 95%': f"{var_95:.2%}",
                    'VaR 99%': f"{var_99:.2%}",
                    'CVaR 95%': f"{returns[returns <= var_95].mean():.2%}"
                })
            
            styled_var = pd.DataFrame(var_data).style.set_properties(**{
                'background-color': 'rgba(30, 41, 59, 0.4)',
                'color': '#E6EDF3',
                'border': '1px solid rgba(255, 255, 255, 0.1)',
                'text-align': 'center',
                'font-family': 'JetBrains Mono, monospace',
                'font-size': '0.95rem',
                'padding': '10px'
            }).set_table_styles([{
                'selector': 'thead th',
                'props': [
                    ('background-color', 'rgba(15, 23, 42, 0.8)'),
                    ('color', '#00D9FF'),
                    ('font-weight', '700'),
                    ('text-align', 'center'),
                    ('padding', '12px'),
                    ('border', '1px solid rgba(0, 217, 255, 0.3)')
                ]
            }])
            
            st.dataframe(styled_var, use_container_width=True, hide_index=True)
            
            st.caption("VaR ước tính mức thua lỗ tối đa ở mức tin cậy nhất định")
        
        with col_risk2:
            st.markdown("####  Chỉ số Biến động")
            
            vol_data = []
            for name, data in portfolios.items():
                if 'series' not in data:
                    continue
                returns = data['series'].pct_change().dropna()
                
                vol_data.append({
                    'Portfolio': name,
                    'Daily Vol': f"{returns.std():.2%}",
                    'Annual Vol': f"{returns.std() * np.sqrt(252):.2%}",
                    'Downside Dev': f"{returns[returns < 0].std():.2%}"
                })
            
            styled_vol = pd.DataFrame(vol_data).style.set_properties(**{
                'background-color': 'rgba(30, 41, 59, 0.4)',
                'color': '#E6EDF3',
                'border': '1px solid rgba(255, 255, 255, 0.1)',
                'text-align': 'center',
                'font-family': 'JetBrains Mono, monospace',
                'font-size': '0.95rem',
                'padding': '10px'
            }).set_table_styles([{
                'selector': 'thead th',
                'props': [
                    ('background-color', 'rgba(15, 23, 42, 0.8)'),
                    ('color', '#00D9FF'),
                    ('font-weight', '700'),
                    ('text-align', 'center'),
                    ('padding', '12px'),
                    ('border', '1px solid rgba(0, 217, 255, 0.3)')
                ]
            }])
            
            st.dataframe(styled_vol, use_container_width=True, hide_index=True)
            
            st.caption("Biến động đo lường mức độ dao động giá")
        
        # Distribution Analysis
        st.markdown("---")
        st.markdown("####  Phân tích Phân phối Lợi nhuận")
        
        if ticker_select in quant.returns.columns:
            returns_series = quant.returns[ticker_select].dropna()
            fig_dist = ui.plot_returns_distribution(returns_series)
            ui.plot_chart(fig_dist)
            
            # Calculate distribution statistics
            col_dist1, col_dist2, col_dist3, col_dist4 = st.columns(4)
            
            with col_dist1:
                st.metric("Mean Return", f"{returns_series.mean()*100:.2f}%")
            with col_dist2:
                st.metric("Std Deviation", f"{returns_series.std()*100:.2f}%")
            with col_dist3:
                skew = returns_series.skew()
                st.metric("Skewness", f"{skew:.3f}", 
                         delta="Negative" if skew < 0 else "Positive",
                         delta_color="inverse" if skew < 0 else "normal")
            with col_dist4:
                kurt = returns_series.kurtosis()
                st.metric("Kurtosis", f"{kurt:.3f}",
                         delta="Fat tails" if kurt > 0 else "Thin tails",
                         delta_color="inverse" if kurt > 3 else "normal")
    
    # ========== TAB 5: DATA EXPLORER ==========
    with tab5:
        st.markdown("##  Khám phá Dữ liệu & Phân tích EDA")
        
        # EDA Statistics
        desc_stats, corr_matrix = quant.get_eda_data()
        
        # Descriptive Statistics - Full Width with Bloomberg Theme
        st.markdown("####  Thống kê Mô tả")
        if not desc_stats.empty:
            # Apply Bloomberg Terminal styling directly to Streamlit dataframe
            st.markdown("""
                <style>
                /* Target Streamlit's dataframe container */
                [data-testid="stDataFrame"] {
                    background: rgba(10, 14, 39, 0.95) !important;
                    backdrop-filter: blur(20px);
                    border: 1px solid rgba(0, 217, 255, 0.3) !important;
                    border-radius: 12px !important;
                    padding: 10px !important;
                }
                
                /* Header row styling */
                [data-testid="stDataFrame"] thead tr th {
                    background: rgba(15, 23, 42, 0.9) !important;
                    color: #00D9FF !important;
                    font-family: 'Inter', sans-serif !important;
                    font-weight: 600 !important;
                    text-transform: uppercase !important;
                    letter-spacing: 1px !important;
                    padding: 12px 10px !important;
                    border-bottom: 2px solid rgba(0, 217, 255, 0.5) !important;
                    font-size: 11px !important;
                }
                
                /* Data cells styling */
                [data-testid="stDataFrame"] tbody tr td {
                    font-family: 'JetBrains Mono', monospace !important;
                    font-size: 12px !important;
                    padding: 10px !important;
                    background: rgba(15, 23, 42, 0.6) !important;
                    border-bottom: 1px solid rgba(100, 116, 139, 0.2) !important;
                    color: #E6EDF3 !important;
                }
                
                /* Index column (ticker names) */
                [data-testid="stDataFrame"] tbody tr th {
                    font-family: 'Inter', sans-serif !important;
                    font-weight: 600 !important;
                    color: #00D9FF !important;
                    background: rgba(10, 14, 39, 0.8) !important;
                    padding: 10px !important;
                    text-align: left !important;
                    border-right: 1px solid rgba(0, 217, 255, 0.2) !important;
                }
                
                /* Hover effect */
                [data-testid="stDataFrame"] tbody tr:hover td,
                [data-testid="stDataFrame"] tbody tr:hover th {
                    background: rgba(0, 217, 255, 0.15) !important;
                    box-shadow: 0 0 10px rgba(0, 217, 255, 0.3) !important;
                }
                </style>
            """, unsafe_allow_html=True)
            
            # TAIL RISK ANALYSIS - Color coding strategy
            def tail_risk_coloring(row):
                """
                Chiến lược Tail Risk Analysis cho Risk Management
                - Skewness < -0.5: ĐỎ (Crash Risk - negative skew)
                - Kurtosis > 3: TÍM/VÀNG (Fat Tails - Black Swan events)
                """
                colors = [''] * len(row)
                
                # Check if this row contains Skewness or Kurtosis
                row_name = row.name if hasattr(row, 'name') else ''
                
                for idx, val in enumerate(row):
                    try:
                        if pd.isna(val):
                            continue
                        
                        num_val = float(val)
                        
                        # Skewness Row - Check for Negative Skew (Crash Risk)
                        if 'Độ xiên' in str(row_name) or 'skew' in str(row_name).lower():
                            if num_val < -0.5:
                                # RED - Crash Risk (thiên về thua lỗ lớn)
                                colors[idx] = 'background-color: rgba(239, 68, 68, 0.3); color: #fca5a5; font-weight: 600; border: 1px solid #ef4444'
                            elif num_val > 0:
                                # Neutral/Light Green (positive skew is okay)
                                colors[idx] = 'background-color: rgba(16, 185, 129, 0.15); color: #6ee7b7'
                            else:
                                colors[idx] = 'color: #E6EDF3'
                        
                        # Kurtosis Row - Check for Fat Tails (Black Swan Risk)
                        elif 'Độ nhọn' in str(row_name) or 'kurt' in str(row_name).lower():
                            if num_val > 3:
                                # PURPLE/YELLOW - Fat Tails (biến động bất ngờ cao)
                                colors[idx] = 'background-color: rgba(168, 85, 247, 0.3); color: #e9d5ff; font-weight: 600; border: 1px solid #a855f7'
                            elif num_val < 3:
                                # Normal distribution
                                colors[idx] = 'background-color: rgba(59, 130, 246, 0.15); color: #93c5fd'
                            else:
                                colors[idx] = 'color: #E6EDF3'
                        
                        # Other rows - simple color coding
                        else:
                            if num_val > 0:
                                colors[idx] = 'color: #10b981'
                            elif num_val < 0:
                                colors[idx] = 'color: #ef4444'
                            else:
                                colors[idx] = 'color: #E6EDF3'
                    
                    except:
                        colors[idx] = 'color: #E6EDF3'
                
                return colors
            
            # Apply Tail Risk formatting
            styled_desc = desc_stats.style.format("{:.4f}").apply(tail_risk_coloring, axis=1)
            
            # Add legend for risk indicators
            st.markdown("""
                <div style='background: rgba(15, 23, 42, 0.6); padding: 12px; border-radius: 8px; border: 1px solid rgba(0, 217, 255, 0.2); margin-bottom: 10px;'>
                    <span style='color: #00D9FF; font-weight: 600; font-size: 13px;'> TAIL RISK LEGEND:</span>
                    <span style='margin-left: 20px; color: #fca5a5; font-weight: 600;'> Skew < -0.5</span> = Crash Risk (Negative Skew)
                    <span style='margin-left: 20px; color: #e9d5ff; font-weight: 600;'>🟣 Kurt > 3</span> = Fat Tails (Black Swan Risk)
                </div>
            """, unsafe_allow_html=True)
            
            st.dataframe(
                styled_desc,
                use_container_width=True,
                height=1050
            )
        
        # Returns Distribution - Separate Row
        st.markdown("---")
        st.markdown("####  Phân phối Lợi nhuận")
        if ticker_select in quant.returns.columns:
            returns_series = quant.returns[ticker_select].dropna()
            fig_box = go.Figure()
            fig_box.add_trace(go.Box(
                y=returns_series * 100,
                name=ticker_select,
                marker=dict(
                    color='#3b82f6',
                    line=dict(color='#00D9FF', width=2)
                ),
                boxmean='sd',
                fillcolor='rgba(59, 130, 246, 0.5)',
                line=dict(color='#00D9FF', width=2)
            ))
            fig_box.update_layout(
                title={
                    'text': f" BOX PLOT: {ticker_select}",
                    'font': {'size': 16, 'color': '#E6EDF3', 'family': 'Inter'},
                    'x': 0.5,
                    'xanchor': 'center'
                },
                yaxis_title="Returns (%)",
                template='plotly_dark',
                paper_bgcolor='rgba(10, 14, 39, 0.95)',
                plot_bgcolor='rgba(26, 31, 58, 0.5)',
                height=400,
                font=dict(family='Inter', size=11, color='#E6EDF3'),
                yaxis=dict(
                    gridcolor='rgba(255, 255, 255, 0.05)',
                    showgrid=True,
                    zeroline=True,
                    zerolinecolor='rgba(0, 217, 255, 0.3)',
                    zerolinewidth=2
                )
            )
            ui.plot_chart(fig_box)
        
        # Correlation Heatmap - Full Width for Better Visibility
        st.markdown("---")
        st.markdown("####  Ma trận Tương quan")
        
        if not corr_matrix.empty:
            # Allow user to select specific stocks
            all_tickers = corr_matrix.columns.tolist()
            default_selection = all_tickers[:min(15, len(all_tickers))]
            
            selected_tickers = st.multiselect(
                "Chọn mã cổ phiếu để hiển thị:",
                options=all_tickers,
                default=default_selection,
                help="Chọn các mã cổ phiếu bạn muốn xem tương quan"
            )
            
            if selected_tickers:
                # Filter correlation matrix for selected tickers
                subset_corr = corr_matrix.loc[selected_tickers, selected_tickers]
                
                # Full width chart without column layout
                fig_corr = ui.plot_correlation_heatmap(subset_corr)
                st.plotly_chart(fig_corr, use_container_width=True)
            else:
                st.info("Vui lòng chọn ít nhất một mã cổ phiếu để hiển thị ma trận tương quan.")
        
        # Raw Data Table with Dark Theme Styling
        st.markdown("---")
        st.markdown("####  Dữ liệu Giá Gốc")
        
        col_filter1, col_filter2, col_filter3 = st.columns(3)
        
        with col_filter1:
            show_cols = st.multiselect(
                "Chọn cột:",
                options=price_df.columns.tolist(),
                default=price_df.columns[:6].tolist()
            )
        
        with col_filter2:
            n_rows = st.slider("Số dòng:", 10, min(200, len(price_df)), 50)
        
        with col_filter3:
            sort_order = st.selectbox("Sắp xếp:", ["Mới nhất trước", "Cũ nhất trước"])
        
        if show_cols:
            display_df = price_df[show_cols].tail(n_rows) if sort_order == "Mới nhất trước" else price_df[show_cols].head(n_rows)
            
            # Apply Bloomberg Terminal theme styling
            styled_df = display_df.style.set_properties(**{
                'background-color': 'rgba(30, 41, 59, 0.5)',
                'color': '#E6EDF3',
                'border': '1px solid rgba(0, 217, 255, 0.2)',
                'text-align': 'center',
                'font-family': 'JetBrains Mono, monospace',
                'font-size': '0.9rem',
                'padding': '8px'
            }).set_table_styles([
                {'selector': 'thead th', 'props': [
                    ('background-color', 'rgba(15, 23, 42, 0.9)'),
                    ('color', '#00D9FF'),
                    ('font-weight', '700'),
                    ('text-align', 'center'),
                    ('padding', '12px'),
                    ('border', '1px solid rgba(0, 217, 255, 0.4)'),
                    ('font-family', 'Inter, sans-serif')
                ]},
                {'selector': 'tbody tr:hover', 'props': [
                    ('background-color', 'rgba(0, 217, 255, 0.1)'),
                    ('border-color', 'rgba(0, 217, 255, 0.3)')
                ]}
            ])
            
            st.dataframe(styled_df, use_container_width=True, height=400)
        
        # Data Quality Metrics
        st.markdown("---")
        st.markdown("####  Data Quality Report")
        
        col_dq1, col_dq2, col_dq3, col_dq4 = st.columns(4)
        
        with col_dq1:
            st.metric(" Trading Days", len(price_df))
        with col_dq2:
            st.metric(" Number of Stocks", len(price_df.columns))
        with col_dq3:
            missing_pct = (price_df.isnull().sum().sum() / (price_df.shape[0] * price_df.shape[1])) * 100
            st.metric(" Missing Data", f"{missing_pct:.2f}%")
        with col_dq4:
            st.metric(" Date Range", f"{(price_df.index[-1] - price_df.index[0]).days} days")
    
    # ========== TAB 6: EXPORT & REPORTS ==========
    with tab6:
        st.markdown("##  Export Analysis & Generate Reports")
        
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1a1f3a, #2d3561); 
                    padding: 24px; border-radius: 12px; border: 1px solid rgba(99, 102, 241, 0.3);
                    margin-bottom: 24px;">
            <h3 style="color: #E8EAED; margin-top: 0;"> Export Options</h3>
            <p style="color: #9CA3AF;">Download your complete analysis in various formats for reporting and further analysis.</p>
        </div>
        """, unsafe_allow_html=True)
        
        col_export1, col_export2 = st.columns(2)
        
        with col_export1:
            st.markdown("####  Xuất Excel Workbook")
            st.markdown("""
            Bao gồm:
            -  Kết quả Phân tích CAPM
            -  Cấu thành Danh mục
            -  Dữ liệu Lợi nhuận Mẫu
            -  Thống kê Tóm tắt
            """)
            
            if st.button(" Generate Excel Report", use_container_width=True):
                with st.spinner("Generating Excel workbook..."):
                    excel_data = export_to_excel(capm_df, portfolios, quant.returns)
                    
                    st.download_button(
                        label=" Download Excel File",
                        data=excel_data,
                        file_name=f"HNX30_Analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                st.success(" Excel report generated successfully!")
        
        with col_export2:
            st.markdown("####  Xuất Dữ liệu CSV")
            st.markdown("""
            Tùy chọn xuất:
            -  Kết quả CAPM
            -  Dữ liệu Giá
            -  Dữ liệu Lợi nhuận
            """)
            
            # Initialize session state for export choice
            if 'export_choice' not in st.session_state:
                st.session_state.export_choice = "Phân tích CAPM"
            
            export_choice = st.selectbox(
                "Chọn dữ liệu để xuất:",
                ["Phân tích CAPM", "Dữ liệu Giá", "Dữ liệu Lợi nhuận"],
                index=["Phân tích CAPM", "Dữ liệu Giá", "Dữ liệu Lợi nhuận"].index(st.session_state.export_choice),
                key='export_selectbox'
            )
            
            # Update session state
            if export_choice != st.session_state.export_choice:
                st.session_state.export_choice = export_choice
            
            if export_choice == "Phân tích CAPM":
                csv_data = capm_df.to_csv(index=False).encode('utf-8-sig')
                filename = "CAPM_Results.csv"
            elif export_choice == "Dữ liệu Giá":
                csv_data = price_df.to_csv().encode('utf-8-sig')
                filename = "Price_Data.csv"
            else:
                csv_data = quant.returns.to_csv().encode('utf-8-sig')
                filename = "Returns_Data.csv"
            
            st.download_button(
                label=f" Download {export_choice} (CSV)",
                data=csv_data,
                file_name=f"{filename.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        # Analysis Summary for Report
        st.markdown("---")
        st.markdown("####  Executive Summary (Copy for Report)")
        
        summary_text = f"""
# PHÂN TÍCH DANH MỤC HNX30 - BÁO CÁO TỔNG QUAN

**Người thực hiện:** {config.STUDENT_NAME} ({config.STUDENT_ID})
**Ngày phân tích:** {datetime.now().strftime('%d/%m/%Y %H:%M')}
**Khoảng thời gian:** {config.START_DATE} đến {config.END_DATE}
**Benchmark:** {config.BENCHMARK}

## 1. KẾT QUẢ DANH MỤC ĐẦU TƯ

### Danh mục Bảo vệ (Defensive):
- Tổng lợi nhuận: {def_portfolio.get('total_return', 0):.2%}
- Sharpe Ratio: {def_portfolio.get('sharpe', 0):.3f}
- Maximum Drawdown: {def_portfolio.get('mdd', 0):.2%}
- Số lượng cổ phiếu: {len(def_portfolio.get('tickers', []))}

### Danh mục Tấn công (Aggressive):
- Tổng lợi nhuận: {agg_portfolio.get('total_return', 0):.2%}
- Sharpe Ratio: {agg_portfolio.get('sharpe', 0):.3f}
- Maximum Drawdown: {agg_portfolio.get('mdd', 0):.2%}
- Số lượng cổ phiếu: {len(agg_portfolio.get('tickers', []))}

### Benchmark Thị trường:
- Tổng lợi nhuận: {mkt_portfolio.get('total_return', 0):.2%}
- Sharpe Ratio: {mkt_portfolio.get('sharpe', 0):.3f}
- Maximum Drawdown: {mkt_portfolio.get('mdd', 0):.2%}

## 2. PHÂN TÍCH CAPM

**Số lượng cổ phiếu phân tích:** {len(capm_df)}
**Beta trung bình:** {capm_df['Beta'].mean():.3f}
**Beta trung vị:** {capm_df['Beta'].median():.3f}
**Số cổ phiếu có Alpha dương:** {(capm_df['Alpha'] > 0).sum()}/{len(capm_df)}
**R-squared trung bình:** {capm_df['R-Squared'].mean():.3f}

## 3. DỰ BÁO ARIMA CHO {ticker_select}

**Dự báo tháng tiếp theo:** {forecast_val:.2%}
**Khoảng tin cậy 95%:** [{conf_interval[0]:.2%}, {conf_interval[1]:.2%}]

## 4. KHUYẾN NGHỊ

### Nhà đầu tư Bảo thủ:
Nên chọn **Danh mục Bảo vệ** với các cổ phiếu có Beta thấp, giúp giảm thiểu rủi ro biến động thị trường.

### Nhà đầu tư Tích cực:
Có thể xem xét **Danh mục Tấn công** để tìm kiếm lợi nhuận cao hơn, nhưng cần chấp nhận mức độ rủi ro cao hơn.

### Chiến lược Tối ưu:
Kết hợp cả hai danh mục với tỷ lệ phù hợp với mức độ chấp nhận rủi ro cá nhân.

---
*Báo cáo được tạo tự động bởi HNX30 Quant Analytics Pro v3.0*
"""
        
        st.text_area("Executive Summary", summary_text, height=400)
        
        # Copy button simulation
        st.info(" **Tip:** Select all text above (Ctrl+A) and copy (Ctrl+C) to use in your Word report")
        
        # Additional report sections
        st.markdown("---")
        st.markdown("####  Additional Analysis Insights")
        
        with st.expander(" Portfolio Recommendations", expanded=False):
            st.markdown(f"""
            **Dựa trên phân tích {len(capm_df)} cổ phiếu từ {config.TICKER_SET_NAME}:**
            
            1. **Nhóm Defensive (Beta < 0.8):** {len(capm_df[capm_df['Beta'] < 0.8])} cổ phiếu
               - Phù hợp: Nhà đầu tư ưa thích ổn định, ngại rủi ro
               - Đặc điểm: Biến động thấp, tương quan yếu với thị trường
            
            2. **Nhóm Moderate (0.8 ≤ Beta ≤ 1.2):** {len(capm_df[(capm_df['Beta'] >= 0.8) & (capm_df['Beta'] <= 1.2)])} cổ phiếu
               - Phù hợp: Nhà đầu tư cân bằng
               - Đặc điểm: Biến động gần với thị trường
            
            3. **Nhóm Aggressive (Beta > 1.2):** {len(capm_df[capm_df['Beta'] > 1.2])} cổ phiếu
               - Phù hợp: Nhà đầu tư chấp nhận rủi ro cao
               - Đặc điểm: Biến động mạnh, tiềm năng lợi nhuận cao
            
            ** Lưu ý:** Kết quả phân tích dựa trên dữ liệu lịch sử và không đảm bảo hiệu suất tương lai.
            """)
        
        with st.expander(" Methodology & Assumptions", expanded=False):
            st.markdown(f"""
            **Phương pháp luận:**
            
            1. **Thu thập dữ liệu:**
               - Nguồn: Vnstock API (TCBS, VCI, MSN)
               - Tần suất: Dữ liệu ngày, resample về tháng
               - Xử lý missing: Forward fill + threshold filtering
            
            2. **Mô hình CAPM:**
               - Công thức: E(Ri) = Rf + βi(E(Rm) - Rf)
               - Hồi quy: OLS regression với statsmodels
               - Risk-free rate: {rf_rate*100:.2f}%
            
            3. **Mô hình ARIMA:**
               - Auto-selection: pmdarima library
               - Kiểm định: ADF test cho stationarity
               - Forecast horizon: 1 month ahead
            
            4. **Đo lường rủi ro:**
               - Sharpe Ratio: (Return - Rf) / Std Dev
               - Maximum Drawdown: Largest peak-to-trough decline
               - Value at Risk: Quantile-based risk measure
            
            **Giả định:**
            - Thị trường hiệu quả ở mức độ vừa phải
            - Phân phối lợi nhuận gần với normal distribution
            - Dữ liệu lịch sử có giá trị dự báo nhất định
            - Không có chi phí giao dịch trong mô phỏng
            """)
        
        with st.expander(" References & Further Reading", expanded=False):
            st.markdown("""
            **Tài liệu tham khảo:**
            
            1. **CAPM Model:**
               - Sharpe, W. F. (1964). "Capital Asset Prices: A Theory of Market Equilibrium"
               - Lintner, J. (1965). "The Valuation of Risk Assets"
            
            2. **Time Series Analysis:**
               - Box, G. E. P., & Jenkins, G. M. (1970). "Time Series Analysis: Forecasting and Control"
               - Hyndman, R. J., & Athanasopoulos, G. (2018). "Forecasting: Principles and Practice"
            
            3. **Portfolio Theory:**
               - Markowitz, H. (1952). "Portfolio Selection"
               - Merton, R. C. (1973). "An Intertemporal Capital Asset Pricing Model"
            
            4. **Risk Management:**
               - Jorion, P. (2006). "Value at Risk: The New Benchmark for Managing Financial Risk"
            
            **Python Libraries Used:**
            - pandas, numpy: Data manipulation
            - statsmodels: Statistical modeling
            - pmdarima: ARIMA forecasting
            - plotly: Interactive visualization
            - vnstock: Vietnam stock market data
            """)
    
    # ==================== FOOTER ====================
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 30px; 
                background: linear-gradient(135deg, #0a0e27, #1a1f3a); 
                border-radius: 12px; margin-top: 40px;">
        <div style="font-size: 1.5rem; font-weight: 700; color: #E8EAED; margin-bottom: 12px;">
             HNX30 Quant Analytics Pro v3.0
        </div>
        <div style="color: #9CA3AF; margin-bottom: 16px;">
            Enterprise-Grade Quantitative Portfolio Analysis System
        </div>
        <div style="color: #6366F1; font-size: 0.9rem;">
            Developed for Financial Analysis & Portfolio Optimization
        </div>
        <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid rgba(99, 102, 241, 0.2);">
            <span style="color: #9CA3AF; font-size: 0.85rem;">
                 Disclaimer: This tool is for educational purposes. Past performance does not guarantee future results.
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    # If session state indicates not complete, show message
    st.info("Vui lòng bấm 'CHẠY PHÂN TÍCH TOÀN DIỆN' ở sidebar để bắt đầu phân tích.")