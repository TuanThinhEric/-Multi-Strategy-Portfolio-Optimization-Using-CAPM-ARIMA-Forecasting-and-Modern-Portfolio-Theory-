
from datetime import datetime
from typing import Final, Optional, Tuple, List
import logging
import sys
import pandas as pd
import numpy as np
from pathlib import Path

# ==================== STUDENT INFO ====================
STUDENT_NAME: Final[str] = "Trần Lê Tuấn Thịnh"
STUDENT_ID: Final[str] = "K234141681"

# ==================== ANALYSIS PERIOD ====================
START_DATE: Final[str] = "2020-01-01"
END_DATE: Final[str] = "2025-11-11"

# ==================== MARKET CONFIG ====================
BENCHMARK: Final[str] = "HNXINDEX"
TICKER_SET_NAME: Final[str] = "HNX30"
DEFAULT_TICKER: Final[str] = "MBS"

# ==================== UI COLORS ====================
COLOR_BG: Final[str] = "#0E1117"
COLOR_UP: Final[str] = "#00FF7F"
COLOR_DOWN: Final[str] = "#FF4040"
COLOR_PRIMARY: Final[str] = "#6366F1"
COLOR_SUCCESS: Final[str] = "#10B981"
COLOR_ERROR: Final[str] = "#EF4444"
COLOR_WARNING: Final[str] = "#F59E0B"

# ==================== TICKER LIST ====================
# HNX30 Official List - 30 stocks (Updated Nov 2025)
HNX30_TICKERS: Final[list] = [
    'BCC', 'BVS', 'CAP', 'CEO', 'DTD', 'DVM', 'DXP', 'HLD', 'HUT', 'IDC',
    'L14', 'L18', 'LAS', 'LHC', 'MBS', 'NBC', 'PLC', 'PSI', 'PVC', 'PVG',
    'PVS', 'SHS', 'SLS', 'TDN', 'TIG', 'TNG', 'TVD', 'VC3', 'VCS', 'VIG'
]

# Fallback list for API failures (HNX30 only - exam requirement)
HNX30_DEFAULT: Final[list] = HNX30_TICKERS  # Alias for backward compatibility

# ==================== API CONFIGURATION ====================
API_TIMEOUT: Final[int] = 15  # seconds
RATE_LIMIT_INTERVAL: Final[float] = 1.0  # seconds between requests
MAX_RETRIES: Final[int] = 3
EXPONENTIAL_BACKOFF_BASE: Final[float] = 2.0
MAX_BACKOFF_TIME: Final[int] = 60  # seconds

# ==================== CACHE CONFIGURATION ====================
CACHE_DIR: Final[str] = ".cache"
CACHE_MAX_AGE_HOURS: Final[int] = 2  # Giảm xuống 2h để data fresh hơn
CACHE_FILE_FORMAT: Final[str] = "parquet"

# ==================== DATA VALIDATION ====================
MIN_DATA_POINTS: Final[int] = 30  # Minimum data points for analysis
MIN_DATA_COVERAGE: Final[float] = 0.4  # 40% minimum coverage
MAX_BETA_VALUE: Final[float] = 5.0  # Extreme beta threshold
MIN_BETA_VALUE: Final[float] = -2.0  # Extreme negative beta
MAX_ALPHA_VALUE: Final[float] = 1.0  # Extreme alpha threshold
MIN_R_SQUARED: Final[float] = 0.0  # Minimum R-squared
MAX_R_SQUARED: Final[float] = 1.0  # Maximum R-squared

# ==================== FINANCIAL CONSTANTS ====================
RISK_FREE_RATE_ANNUAL: Final[float] = 0.04  # 4% annual for Vietnam
TRADING_DAYS_PER_YEAR: Final[int] = 252
MONTHS_PER_YEAR: Final[int] = 12

# ==================== ARIMA CONFIGURATION ====================
ARIMA_MAX_P: Final[int] = 5
ARIMA_MAX_D: Final[int] = 2
ARIMA_MAX_Q: Final[int] = 5
ARIMA_DEFAULT_FORECAST_PERIODS: Final[int] = 1
ARIMA_CONFIDENCE_LEVEL: Final[float] = 0.95

# ==================== PORTFOLIO CONFIGURATION ====================
BETA_DEFENSIVE_THRESHOLD: Final[float] = 0.8
BETA_AGGRESSIVE_THRESHOLD: Final[float] = 1.2
MIN_PORTFOLIO_STOCKS: Final[int] = 3
MAX_PORTFOLIO_STOCKS: Final[int] = 15

# ==================== UI CONFIGURATION ====================
PROGRESS_UPDATE_INTERVAL: Final[float] = 0.1  # seconds
DEFAULT_CHART_HEIGHT: Final[int] = 500
DEFAULT_ROLLING_WINDOW: Final[int] = 12  # months

# ==================== ERROR MESSAGES ====================
ERROR_MSG_NO_DATA: Final[str] = "Không có dữ liệu để phân tích"
ERROR_MSG_INSUFFICIENT_DATA: Final[str] = "Dữ liệu không đủ cho phân tích (cần ít nhất {min} điểm dữ liệu)"
ERROR_MSG_API_TIMEOUT: Final[str] = "Timeout khi kết nối API sau {timeout}s"
ERROR_MSG_INVALID_TICKER: Final[str] = "Mã cổ phiếu không hợp lệ: {ticker}"
ERROR_MSG_INVALID_DATE: Final[str] = "Khoảng thời gian không hợp lệ: {start} đến {end}"
ERROR_MSG_NETWORK: Final[str] = "Lỗi kết nối mạng. Kiểm tra firewall hoặc VPN"

# ==================== SUCCESS MESSAGES ====================
SUCCESS_MSG_DATA_LOADED: Final[str] = "Tải dữ liệu thành công: {count}/{total} mã"
SUCCESS_MSG_ANALYSIS_COMPLETE: Final[str] = "Phân tích hoàn tất trong {duration:.1f}s"
SUCCESS_MSG_CACHE_HIT: Final[str] = "Sử dụng cache cho {ticker}"

# ==================== DATA SOURCES ====================
VNSTOCK_SOURCES: Final[list] = ['VCI']  # Primary vnstock source
CAFEF_BASE_URL: Final[str] = "https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx"
VNSTOCK_USER_AGENT: Final[str] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# ==================== EXPORT CONFIGURATION ====================
EXPORT_CSV_ENCODING: Final[str] = "utf-8-sig"
EXPORT_EXCEL_ENGINE: Final[str] = "openpyxl"
BACKUP_DIR: Final[str] = "data_backup"


# ==================== LOGGING CONFIGURATION ====================
class AppLogger:
    """Singleton logger for the application"""
    
    _instance: Optional[logging.Logger] = None
    
    @classmethod
    def get_logger(cls, name: str = "HNX30_Analytics") -> logging.Logger:
        """Get or create logger instance"""
        if cls._instance is None:
            cls._instance = cls._setup_logger(name)
        return cls._instance
    
    @classmethod
    def _setup_logger(cls, name: str) -> logging.Logger:
        """Configure logger with file and console handlers"""
        logger = logging.getLogger(name)
        logger.setLevel(logging.DEBUG)
        
        if logger.handlers:
            return logger
        
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.WARNING)
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger


logger = AppLogger.get_logger()


def log_error(message: str, exc_info: bool = True) -> None:
    """Log error with exception traceback"""
    logger.error(message, exc_info=exc_info)


def log_warning(message: str) -> None:
    """Log warning"""
    logger.warning(message)


def log_info(message: str) -> None:
    """Log info"""
    logger.info(message)


def log_debug(message: str) -> None:
    """Log debug"""
    logger.debug(message)


# ==================== VALIDATION ====================
class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class DataValidator:
    """Validates data quality and constraints"""
    
    @staticmethod
    def validate_ticker(ticker: str) -> bool:
        """Validate ticker symbol format"""
        if not ticker or not isinstance(ticker, str):
            raise ValidationError(ERROR_MSG_INVALID_TICKER.format(ticker=ticker))
        
        ticker = ticker.strip().upper()
        
        if not 2 <= len(ticker) <= 5:
            log_warning(f"Ticker {ticker} has unusual length: {len(ticker)}")
            return False
        
        if not ticker.isalnum():
            raise ValidationError(f"Ticker {ticker} contains invalid characters")
        
        return True
    
    @staticmethod
    def validate_date_range(start_date: str, end_date: str) -> Tuple[str, str]:
        """Validate and format date range"""
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        except ValueError as e:
            raise ValidationError(ERROR_MSG_INVALID_DATE.format(start=start_date, end=end_date)) from e
        
        if start_dt >= end_dt:
            raise ValidationError(f"Start date {start_date} must be before end date {end_date}")
        
        now = datetime.now()
        if end_dt > now:
            log_warning(f"End date {end_date} is in the future, adjusting to today")
            end_date = now.strftime('%Y-%m-%d')
        
        days_diff = (end_dt - start_dt).days
        if days_diff < 30:
            raise ValidationError(f"Date range too short: {days_diff} days (minimum 30 days)")
        
        log_debug(f"Validated date range: {start_date} to {end_date} ({days_diff} days)")
        return start_date, end_date
    
    @staticmethod
    def validate_series(series: pd.Series, min_points: int = MIN_DATA_POINTS) -> bool:
        """Validate time series data quality"""
        if series is None or series.empty:
            raise ValidationError("Series is empty")
        
        valid_points = series.dropna()
        if len(valid_points) < min_points:
            raise ValidationError(
                ERROR_MSG_INSUFFICIENT_DATA.format(min=min_points) + 
                f" (có {len(valid_points)})"
            )
        
        if (valid_points == 0).all():
            raise ValidationError("Series contains all zeros")
        
        if np.isinf(valid_points).any():
            log_warning(f"Series contains infinite values")
            return False
        
        if valid_points.std() == 0:
            log_warning(f"Series has zero variance")
            return False
        
        log_debug(f"Series validated: {len(valid_points)} valid points")
        return True
    
    @staticmethod
    def validate_capm_metrics(beta: float, alpha: float, r_squared: float) -> Tuple[float, float, float]:
        """Validate and sanitize CAPM metrics"""
        if np.isnan(beta) or np.isinf(beta):
            log_warning(f"Invalid beta: {beta}, setting to 1.0")
            beta = 1.0
        
        if np.isnan(alpha) or np.isinf(alpha):
            log_warning(f"Invalid alpha: {alpha}, setting to 0.0")
            alpha = 0.0
        
        if np.isnan(r_squared) or np.isinf(r_squared):
            log_warning(f"Invalid R-squared: {r_squared}, setting to 0.0")
            r_squared = 0.0
        
        if beta < MIN_BETA_VALUE or beta > MAX_BETA_VALUE:
            log_warning(f"Beta {beta:.2f} outside normal range [{MIN_BETA_VALUE}, {MAX_BETA_VALUE}]")
            beta = np.clip(beta, MIN_BETA_VALUE, MAX_BETA_VALUE)
        
        if abs(alpha) > MAX_ALPHA_VALUE:
            log_warning(f"Alpha {alpha:.4f} outside normal range [-{MAX_ALPHA_VALUE}, {MAX_ALPHA_VALUE}]")
            alpha = np.clip(alpha, -MAX_ALPHA_VALUE, MAX_ALPHA_VALUE)
        
        if not MIN_R_SQUARED <= r_squared <= MAX_R_SQUARED:
            log_warning(f"R-squared {r_squared:.3f} outside valid range [0, 1]")
            r_squared = np.clip(r_squared, MIN_R_SQUARED, MAX_R_SQUARED)
        
        return beta, alpha, r_squared
    
    @staticmethod
    def validate_dataframe(df: pd.DataFrame, required_cols: Optional[List[str]] = None) -> bool:
        """Validate DataFrame structure and content"""
        if df is None or df.empty:
            raise ValidationError("DataFrame is empty")
        
        if required_cols:
            missing_cols = set(required_cols) - set(df.columns)
            if missing_cols:
                raise ValidationError(f"Missing required columns: {missing_cols}")
        
        if df.index.duplicated().any():
            log_warning("DataFrame has duplicate index values")
            return False
        
        log_debug(f"DataFrame validated: {df.shape[0]} rows, {df.shape[1]} columns")
        return True