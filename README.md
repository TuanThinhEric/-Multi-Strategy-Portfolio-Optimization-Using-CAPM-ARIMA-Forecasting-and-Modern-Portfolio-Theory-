# HNX30 Quant Analytics Pro v3.0

Enterprise-Grade Quantitative Portfolio Analysis System for Vietnamese Stock Market (HNX30)

## 🎯 Tổng quan

Hệ thống phân tích định lượng chuyên nghiệp cho danh mục HNX30, tích hợp:
- ✅ **CAPM Analysis** - Mô hình định giá tài sản vốn
- ✅ **ARIMA Forecasting** - Dự báo chuỗi thời gian
- ✅ **Portfolio Optimization** - Tối ưu hóa danh mục đầu tư
- ✅ **Risk Management** - Quản lý rủi ro toàn diện
- ✅ **Bloomberg Terminal Theme** - Giao diện chuyên nghiệp

## 📋 Yêu cầu hệ thống

- **Python**: 3.8 trở lên
- **OS**: Windows/macOS/Linux
- **RAM**: Tối thiểu 4GB
- **Kết nối Internet**: Cần thiết để tải dữ liệu từ API

## 🚀 Cài đặt

### 1. Clone repository

```bash
git clone <repository-url>
cd "Cuối kì"
```

### 2. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 3. Chạy ứng dụng

```bash
streamlit run frontend.py
```

Ứng dụng sẽ mở tại: `http://localhost:8501`

## 📁 Cấu trúc dự án

```
Cuối kì/
├── frontend.py              # Giao diện chính Streamlit
├── data_layer.py            # Xử lý dữ liệu và pipeline chất lượng
├── quant_engine.py          # Các mô hình định lượng (CAPM, ARIMA)
├── ui_components.py         # Components UI và biểu đồ
├── config.py                # Cấu hình hệ thống
├── create_backup_csv.py     # Script tạo backup dữ liệu
├── data/                    # Dữ liệu đã xử lý
├── data_backup/             # File backup CSV
├── logs/                    # Log files
├── README.md                # Tài liệu này
└── requirements.txt         # Python dependencies
```

## 🎨 Tính năng chính

### 1. Portfolio Analysis
- **3 chiến lược danh mục**: Defensive, Aggressive, Market
- **Cumulative Growth Chart**: Theo dõi tăng trưởng theo thời gian
- **Beta Distribution**: Phân tích phân phối beta
- **Risk-Return Profile**: Biểu đồ rủi ro-lợi nhuận
- **Rolling Sharpe Ratio**: Sharpe ratio trượt

### 2. ARIMA Forecast
- **Auto ARIMA**: Tự động chọn tham số (p,d,q)
- **ADF Test**: Kiểm định tính dừng
- **ACF/PACF Analysis**: Phân tích tương quan
- **6-month Forecast**: Dự báo 6 tháng với confidence interval
- **2 chế độ**: Dự báo giá hoặc lợi suất

### 3. CAPM Deep Dive
- **Regression Analysis**: Hồi quy OLS
- **Beta & Alpha**: Hệ số beta và alpha với p-values
- **R-squared**: Độ phù hợp mô hình
- **Full CAPM Table**: Bảng phân tích đầy đủ 30 mã

### 4. Risk Analysis
- **Drawdown Analysis**: Phân tích sụt giảm
- **VaR & CVaR**: Value at Risk
- **Volatility Metrics**: Các chỉ số biến động
- **Distribution Analysis**: Phân tích phân phối lợi nhuận

### 5. Data Explorer
- **Descriptive Statistics**: Thống kê mô tả với Tail Risk highlighting
- **Correlation Heatmap**: Ma trận tương quan tương tác
- **Raw Data Table**: Dữ liệu giá gốc
- **Data Quality Report**: Báo cáo chất lượng dữ liệu

### 6. Export & Reports
- **Excel Workbook**: Xuất báo cáo Excel đầy đủ
- **CSV Export**: Xuất CAPM, giá, lợi nhuận
- **Executive Summary**: Tóm tắt báo cáo sao chép
- **Methodology Guide**: Tài liệu phương pháp luận

## 🔧 Cấu hình

Chỉnh sửa `config.py` để tùy chỉnh:

```python
# Thời gian phân tích
START_DATE = '2020-01-01'
END_DATE = '2025-11-21'

# Benchmark
BENCHMARK = 'HNXINDEX'

# Risk-free rate
RISK_FREE_RATE = 0.035  # 3.5%

# Danh sách mã HNX30
HNX30_TICKERS = ['BCC', 'BVS', 'CAP', ...]
```

## 📊 Pipeline xử lý dữ liệu

### 5-Layer Quality Pipeline:

1. **Layer 1**: Timeline Alignment - Căn chỉnh thời gian với benchmark
2. **Layer 2**: Liquidity Filter - Lọc thanh khoản (>20% missing → loại bỏ)
3. **Layer 3**: Corporate Action Adjustment - Điều chỉnh hành động doanh nghiệp
4. **Layer 4**: HNX Floor/Ceiling ±10% - Áp dụng luật sàn HNX
5. **Layer 5**: Forward Fill - Lấp đầy khoa học (limit=5)

## 🎯 Sử dụng

### Workflow cơ bản:

1. **Mở ứng dụng**: `streamlit run frontend.py`
2. **Sidebar settings**:
   - Chọn Risk-Free Rate
   - Chọn Confidence Level
   - Chọn Rolling Window
   - Chọn mã cổ phiếu phân tích
3. **Bấm "CHẠY PHÂN TÍCH TOÀN DIỆN"**
4. **Khám phá 6 tabs**:
   - Tab 1: Portfolio Analysis
   - Tab 2: ARIMA Forecast
   - Tab 3: CAPM Deep Dive
   - Tab 4: Risk Analysis
   - Tab 5: Data Explorer
   - Tab 6: Export & Reports

## 🐛 Xử lý sự cố

### Lỗi API Connection:
```
✓ Kiểm tra kết nối Internet
✓ Chờ 1-2 phút (rate limit)
✓ Sử dụng file backup CSV
```

## 📚 Tài liệu tham khảo

### Academic:
- Sharpe, W. F. (1964). "Capital Asset Prices: A Theory of Market Equilibrium"
- Box, G. E. P., & Jenkins, G. M. (1970). "Time Series Analysis"
- Markowitz, H. (1952). "Portfolio Selection"

### Libraries:
- [Streamlit Documentation](https://docs.streamlit.io/)
- [vnstock Documentation](https://vnstock.site/)
- [pmdarima Documentation](https://alkaline-ml.com/pmdarima/)
- [statsmodels Documentation](https://www.statsmodels.org/)

## ⚠️ Disclaimer

Hệ thống này được phát triển cho mục đích **giáo dục và nghiên cứu**.

- ❌ KHÔNG phải lời khuyên đầu tư
- ❌ KHÔNG đảm bảo lợi nhuận trong tương lai
- ✓ Dữ liệu lịch sử không đại diện cho kết quả tương lai
- ✓ Luôn tham khảo chuyên gia tài chính trước khi đầu tư

## 📝 License

MIT License - Tự do sử dụng cho mục đích học tập và nghiên cứu.

## 👨‍💻 Tác giả

Dự án cuối kỳ môn Gói phần mềm ứng dụng cho tài chính 1 - Trường Đại học Kinh tế - Luật
