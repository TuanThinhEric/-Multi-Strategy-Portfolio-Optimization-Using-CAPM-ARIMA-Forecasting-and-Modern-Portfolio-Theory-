# quant_engine.py - ADVANCED QUANTITATIVE ANALYTICS ENGINE
"""
Enhanced version with statistical tests, p-values, and advanced metrics
Author: AI Assistant Pro
Version: 3.0 FIXED
"""

import pandas as pd
import numpy as np
import pmdarima as pm
import statsmodels.api as sm
from statsmodels.tsa.stattools import acf, pacf, adfuller, kpss
from statsmodels.stats.diagnostic import acorr_ljungbox
from scipy import stats
from typing import Dict, Tuple, Optional, List
import warnings
warnings.filterwarnings('ignore')

class QuantAnalyst:  # ← TÊN CLASS ĐÚNG
    """Advanced Quantitative Analyst with Statistical Testing"""
    
    def __init__(self, price_df: pd.DataFrame, benchmark_col: str, rf_rate: float = 0.04):
        """
        Initialize the Quant Engine
        
        Parameters:
        -----------
        price_df : pd.DataFrame
            Price data with datetime index
        benchmark_col : str
            Name of benchmark column
        rf_rate : float
            Annual risk-free rate
        """
        self.price_df = price_df
        self.benchmark = benchmark_col
        self.rf_rate = rf_rate
        self.rf_monthly = (1 + self.rf_rate)**(1/12) - 1
        
        # Calculate returns
        # CRITICAL FIX: Đảm bảo có data tháng hiện tại (chưa kết thúc)
        self.monthly_prices = self.price_df.resample('ME').last()
        
        # Nếu tháng hiện tại chưa trong monthly_prices, thêm vào
        last_date_in_monthly = self.monthly_prices.index[-1] if not self.monthly_prices.empty else pd.Timestamp('1900-01-01')
        last_date_in_raw = self.price_df.index[-1] if not self.price_df.empty else pd.Timestamp('1900-01-01')
        
        # Nếu raw data có tháng mới hơn monthly (tức tháng hiện tại chưa kết thúc)
        if last_date_in_raw > last_date_in_monthly:
            # Lấy data tháng hiện tại (chưa complete)
            current_month_data = self.price_df[self.price_df.index > last_date_in_monthly]
            if not current_month_data.empty:
                # Thêm row cuối cùng (data mới nhất) vào monthly_prices
                latest_row = current_month_data.iloc[[-1]]
                self.monthly_prices = pd.concat([self.monthly_prices, latest_row])
        
        self.returns = np.log(self.monthly_prices / self.monthly_prices.shift(1)).dropna()
        
        # Get valid tickers
        self.tickers = [col for col in self.returns.columns if col != self.benchmark]
        
    def get_eda_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Enhanced EDA with additional statistics
        
        Returns:
        --------
        Tuple of (descriptive_stats, correlation_matrix)
        """
        if not self.tickers: 
            return pd.DataFrame(), pd.DataFrame()
        
        returns_data = self.returns[self.tickers]
        
        # Comprehensive descriptive statistics
        desc_stats = returns_data.describe().T
        desc_stats['Skewness'] = returns_data.skew()
        desc_stats['Kurtosis'] = returns_data.kurtosis()
        desc_stats['Jarque-Bera'] = returns_data.apply(
            lambda x: stats.jarque_bera(x.dropna())[1]  # p-value
        )
        desc_stats['Sharpe (Annual)'] = (
            (returns_data.mean() - self.rf_monthly) / returns_data.std() * np.sqrt(12)
        )
        
        # Rename columns
        desc_stats = desc_stats.rename(columns={
            'count': 'Số quan sát',
            'mean': 'Trung bình',
            'std': 'Độ lệch chuẩn',
            'min': 'Tối thiểu',
            '25%': 'Q1 (25%)',
            '50%': 'Trung vị',
            '75%': 'Q3 (75%)',
            'max': 'Tối đa',
            'Skewness': 'Độ xiên',
            'Kurtosis': 'Độ nhọn',
            'Jarque-Bera': 'JB p-value',
            'Sharpe (Annual)': 'Sharpe Ratio'
        })
        
        # Correlation matrix
        corr_matrix = returns_data.corr()
        
        return desc_stats, corr_matrix
    
    def test_stationarity(self, series: pd.Series, title: str = "Series") -> Dict[str, any]:
        """
        Comprehensive stationarity tests with detailed output
        
        Parameters:
        -----------
        series : pd.Series
            Time series to test
        title : str
            Description for logging
            
        Returns:
        --------
        Dict with test results
        """
        results = {}
        
        # ADF Test (Augmented Dickey-Fuller)
        try:
            adf_result = adfuller(series.dropna(), autolag='AIC')
            results['adf'] = {
                'statistic': adf_result[0],
                'p_value': adf_result[1],
                'critical_values': adf_result[4],
                'is_stationary': adf_result[1] < 0.05,
                'interpretation': 'Stationary' if adf_result[1] < 0.05 else 'Non-stationary',
                'title': title
            }
        except Exception as e:
            results['adf'] = {'error': str(e)}
        
        # KPSS Test
        try:
            kpss_result = kpss(series.dropna(), regression='c', nlags='auto')
            results['kpss'] = {
                'statistic': kpss_result[0],
                'p_value': kpss_result[1],
                'critical_values': kpss_result[3],
                'is_stationary': kpss_result[1] > 0.05,
                'interpretation': 'Stationary' if kpss_result[1] > 0.05 else 'Non-stationary'
            }
        except Exception as e:
            results['kpss'] = {'error': str(e)}
        
        return results
    
    def calculate_capm(self) -> pd.DataFrame:  # ← METHOD NAME ĐÚNG (không có _advanced)
        """
        Enhanced CAPM with p-values and additional statistics
        
        Returns:
        --------
        DataFrame with CAPM results including statistical significance
        """
        if self.benchmark not in self.returns.columns:
            return pd.DataFrame()

        market_excess = self.returns[self.benchmark] - self.rf_monthly
        
        results = []
        
        for ticker in self.tickers:
            try:
                y_excess = self.returns[ticker] - self.rf_monthly
                
                # Align data
                combined = pd.DataFrame({
                    'y': y_excess, 
                    'x': market_excess
                }).dropna()
                
                if len(combined) < 12:
                    continue
                
                # OLS Regression
                X = sm.add_constant(combined['x'])
                model = sm.OLS(combined['y'], X).fit()
                
                # Calculate additional metrics
                tracking_error = (combined['y'] - combined['x']).std() * np.sqrt(12)
                information_ratio = (combined['y'].mean() - combined['x'].mean()) / (combined['y'] - combined['x']).std() * np.sqrt(12) if (combined['y'] - combined['x']).std() != 0 else 0
                
                results.append({
                    'Ticker': ticker,
                    'Beta': model.params['x'],
                    'beta': model.params['x'],
                    'Beta p-value': model.pvalues['x'],
                    'Beta Significant': model.pvalues['x'] < 0.05,
                    'Alpha': model.params['const'],
                    'alpha': model.params['const'],
                    'Alpha p-value': model.pvalues['const'],
                    'Alpha Significant': model.pvalues['const'] < 0.05,
                    'R-Squared': model.rsquared,
                    'Adj R-Squared': model.rsquared_adj,
                    'F-statistic': model.fvalue,
                    'F p-value': model.f_pvalue,
                    'Std Error Beta': model.bse['x'],
                    'Tracking Error': tracking_error,
                    'Information Ratio': information_ratio,
                    'annual_volatility': combined['y'].std() * np.sqrt(12),
                    'expected_return': combined['y'].mean() * 12,
                    'Biến động (Năm)': combined['y'].std() * np.sqrt(12),
                    'Lợi suất TB (Năm)': combined['y'].mean() * 12,
                    'Observations': len(combined)
                })
                
            except Exception as e:
                continue
        
        df_result = pd.DataFrame(results)
        return df_result.sort_values(by='Beta') if not df_result.empty else pd.DataFrame()
    
    def run_arima_analysis(self, ticker: str, n_forecast: int = 1, mode: str = 'price', seasonal: bool = False) -> Tuple:  # ← METHOD NAME ĐÚNG
        """
        Enhanced ARIMA with comprehensive diagnostics - FORECAST ON PRICE LEVEL
        
        Parameters:
        -----------
        ticker : str
            Stock ticker to analyze
        n_forecast : int
            Number of periods to forecast
            
        Returns:
        --------
        Tuple of (summary, forecast_df, diagnostics, forecast_value, conf_interval, stationarity_tests)
        """
        # Determine available price series (prefer resampled monthly prices)
        price_series = None

        # Prefer monthly_prices if available
        if hasattr(self, 'monthly_prices') and isinstance(self.monthly_prices, pd.DataFrame) and ticker in self.monthly_prices.columns:
            price_series = self.monthly_prices[ticker].dropna()

        # Fallback to raw price_df if present
        elif hasattr(self, 'price_df') and isinstance(self.price_df, pd.DataFrame) and ticker in self.price_df.columns:
            try:
                price_series = self.price_df[ticker].resample('ME').last().dropna()
            except Exception:
                price_series = self.price_df[ticker].dropna()

        # If no price series, try to reconstruct from log-returns (self.returns stores log-returns)
        elif hasattr(self, 'returns') and isinstance(self.returns, pd.DataFrame) and ticker in self.returns.columns:
            # reconstruct index starting from 100 using cumulative sum of log-returns
            lr = self.returns[ticker].dropna()
            if not lr.empty:
                price_series = 100.0 * np.exp(lr.cumsum())

        # If still no series or too short, return empty result
        if price_series is None or len(price_series) < 30:
            return None, pd.DataFrame(), {}, 0, [0, 0], {}

        # Normalize to base 100 for easier interpretation
        normalized_prices = (price_series / price_series.iloc[0]) * 100

        # Mode selection: 'price' forecasts price index directly; 'returns' forecasts log returns then maps back
        if mode not in {'price', 'returns'}:
            mode = 'price'

        if mode == 'returns' and hasattr(self, 'returns') and ticker in self.returns.columns:
            returns_series = self.returns[ticker].dropna()
            if len(returns_series) < 30:
                return None, pd.DataFrame(), {}, 0, [0, 0], {}
            series = returns_series  # model on log returns
        else:
            series = normalized_prices  # model on normalized price index
        
        # Stationarity tests - determine optimal differencing order
        stationarity_tests = {}
        d_order = None
        
        # Test original series
        result0 = self.test_stationarity(series, f"{ticker} - Original")
        stationarity_tests['d0'] = result0
        
        if result0.get('adf', {}).get('p_value', 1) > 0.05:
            # Not stationary, try d=1
            diff1 = series.diff().dropna()
            result1 = self.test_stationarity(diff1, f"{ticker} - Diff 1")
            stationarity_tests['d1'] = result1
            
            if result1.get('adf', {}).get('p_value', 1) > 0.05:
                # Still not stationary, use d=2
                diff2 = diff1.diff().dropna()
                result2 = self.test_stationarity(diff2, f"{ticker} - Diff 2")
                stationarity_tests['d2'] = result2
                d_order = 2
            else:
                d_order = 1
        else:
            d_order = 0
        
        # Store final stationarity test for display
        stationarity_tests['adf'] = stationarity_tests.get(f'd{d_order}', {}).get('adf', {})
        
        # Auto ARIMA with determined d order
        try:
            model = pm.auto_arima(
                series,
                start_p=0, start_q=0,
                max_p=5, max_q=5,
                d=d_order,  # Use determined differencing order
                test='adf',
                seasonal=seasonal,
                m=12 if seasonal else 1,
                stepwise=True,
                suppress_warnings=True,
                error_action='ignore',
                trace=False,  # Set to True for debugging
                max_order=10
            )
            
            # CRITICAL: Check p-values of coefficients
            pvalues = model.arima_res_.pvalues
            if not (pvalues < 0.05).all():
                # Warning: some coefficients not significant
                stationarity_tests['warning'] = 'Some coefficients have p-value >= 0.05'
            
        except Exception as e:
            return None, pd.DataFrame(), {}, 0, [0, 0], stationarity_tests
        
        # Forecast
        forecast_vals, conf_int = model.predict(
            n_periods=n_forecast,
            return_conf_int=True,
            alpha=0.05
        )
        
        # Historical fit
        future_index = pd.date_range(
            series.index[-1], 
            periods=n_forecast + 1, 
            freq='ME'
        )[1:]
        
        if mode == 'price':
            hist_df = pd.DataFrame({'actual': normalized_prices, 'forecast': np.nan})
            # In-sample forecast on price index
            try:
                hist_df.loc[normalized_prices.index, 'forecast'] = model.predict_in_sample()
            except:
                pass
            future_df = pd.DataFrame({'actual': np.nan, 'forecast': forecast_vals}, index=future_index)
            future_df['ci_lower'] = conf_int[:, 0]
            future_df['ci_upper'] = conf_int[:, 1]
            full_df = pd.concat([hist_df, future_df])
            first_forecast_val = forecast_vals[0]
            first_ci = conf_int[0]
        else:  # returns mode: map cumulative returns to price index path
            hist_df = pd.DataFrame({'actual': normalized_prices, 'forecast': np.nan})
            # In-sample returns forecast (optional) skipped for simplicity
            base_last = normalized_prices.iloc[-1]
            cum_returns = np.cumsum(forecast_vals)
            forecast_price_path = base_last * np.exp(cum_returns)
            # Transform CI bounds similarly (approximate)
            ci_lower_path = base_last * np.exp(np.cumsum(conf_int[:, 0]))
            ci_upper_path = base_last * np.exp(np.cumsum(conf_int[:, 1]))
            future_df = pd.DataFrame({
                'actual': np.nan,
                'forecast': forecast_price_path,
                'ci_lower': ci_lower_path,
                'ci_upper': ci_upper_path
            }, index=future_index)
            full_df = pd.concat([hist_df, future_df])
            first_forecast_val = forecast_price_path[0]
            first_ci = [ci_lower_path[0], ci_upper_path[0]]
        
        # Enhanced Diagnostics
        diagnostics = {}
        
        try:
            resid = model.resid()
            
            # ACF/PACF - Store only values, not confidence intervals
            acf_vals, acf_conf = acf(resid, nlags=20, alpha=0.05)
            pacf_vals, pacf_conf = pacf(resid, nlags=20, alpha=0.05)
            
            diagnostics['acf'] = acf_vals
            diagnostics['pacf'] = pacf_vals
            
            # Ljung-Box test for residual autocorrelation
            lb_test = acorr_ljungbox(resid, lags=10, return_df=True)
            diagnostics['ljung_box'] = {
                'statistics': lb_test['lb_stat'].values,
                'p_values': lb_test['lb_pvalue'].values,
                'is_white_noise': (lb_test['lb_pvalue'] > 0.05).all()
            }
            
            # Jarque-Bera test for normality
            jb_stat, jb_pval = stats.jarque_bera(resid)
            diagnostics['jarque_bera'] = {
                'statistic': jb_stat,
                'p_value': jb_pval,
                'is_normal': jb_pval > 0.05
            }
            
            # Residual statistics
            diagnostics['residuals'] = {
                'mean': resid.mean(),
                'std': resid.std(),
                'skewness': stats.skew(resid),
                'kurtosis': stats.kurtosis(resid)
            }
            
        except Exception as e:
            diagnostics['error'] = str(e)
        
        return (
            model.summary(),
            full_df,
            diagnostics,
            first_forecast_val,
            first_ci,
            stationarity_tests
        )
    
    def build_portfolios(self, capm_df: pd.DataFrame) -> Dict:  # ← METHOD NAME ĐÚNG
        """
        Enhanced portfolio construction with more metrics
        
        Parameters:
        -----------
        capm_df : pd.DataFrame
            CAPM results dataframe
            
        Returns:
        --------
        Dict with portfolio metrics
        """
        if capm_df.empty or len(capm_df) < 2:
            return {}
        
        # Select stocks
        n_select = min(5, len(capm_df) // 2)
        
        low_beta = capm_df.head(n_select)['Ticker'].tolist()
        high_beta = capm_df.tail(n_select)['Ticker'].tolist()
        
        def calculate_metrics(tickers):
            """Calculate comprehensive portfolio metrics"""
            if not tickers:
                return {}
            
            # Get returns
            if isinstance(tickers, list):
                ret = self.returns[tickers].mean(axis=1)
            else:
                ret = self.returns[tickers]
            
            # Cumulative returns
            cum_ret = (1 + ret).cumprod()
            
            # Basic metrics
            total_return = cum_ret.iloc[-1] - 1
            excess = ret - self.rf_monthly
            sharpe = (excess.mean() / excess.std() * np.sqrt(12)) if excess.std() != 0 else 0
            
            # Drawdown
            running_max = cum_ret.expanding().max()
            drawdown = (cum_ret - running_max) / running_max
            mdd = drawdown.min()
            
            # Additional metrics
            sortino_ratio = (excess.mean() / ret[ret < 0].std() * np.sqrt(12)) if len(ret[ret < 0]) > 0 and ret[ret < 0].std() != 0 else 0
            
            calmar_ratio = (total_return / abs(mdd)) if mdd != 0 else 0
            
            # Volatility
            volatility = ret.std() * np.sqrt(12)
            
            # Downside deviation
            downside_returns = ret[ret < 0]
            downside_deviation = downside_returns.std() * np.sqrt(12) if len(downside_returns) > 0 else 0
            
            # Value at Risk
            var_95 = ret.quantile(0.05)
            var_99 = ret.quantile(0.01)
            cvar_95 = ret[ret <= var_95].mean() if len(ret[ret <= var_95]) > 0 else var_95
            
            # Win rate
            win_rate = (ret > 0).sum() / len(ret)
            
            return {
                'total_return': total_return,
                'sharpe': sharpe,
                'sortino': sortino_ratio,
                'calmar': calmar_ratio,
                'mdd': mdd,
                'volatility': volatility,
                'downside_deviation': downside_deviation,
                'var_95': var_95,
                'var_99': var_99,
                'cvar_95': cvar_95,
                'win_rate': win_rate,
                'series': cum_ret,
                'returns': ret
            }
        
        portfolios = {
            "Defensive": {**calculate_metrics(low_beta), 'tickers': low_beta},
            "Aggressive": {**calculate_metrics(high_beta), 'tickers': high_beta},
            "Market": calculate_metrics(self.benchmark)
        }
        
        return portfolios
    
    def calculate_efficient_frontier(self, capm_df: pd.DataFrame, 
                                     n_portfolios: int = 100) -> pd.DataFrame:
        """
        Calculate efficient frontier points
        
        Parameters:
        -----------
        capm_df : pd.DataFrame
            CAPM results
        n_portfolios : int
            Number of random portfolios to generate
            
        Returns:
        --------
        DataFrame with efficient frontier data
        """
        if capm_df.empty or len(self.tickers) < 3:
            return pd.DataFrame()
        
        # Use available tickers
        available_tickers = [t for t in self.tickers if t in self.returns.columns][:20]  # Limit to 20 for performance
        
        if len(available_tickers) < 3:
            return pd.DataFrame()
        
        returns_data = self.returns[available_tickers]
        mean_returns = returns_data.mean() * 12  # Annualized
        cov_matrix = returns_data.cov() * 12  # Annualized
        
        results = []
        
        for _ in range(n_portfolios):
            # Random weights
            weights = np.random.random(len(available_tickers))
            weights /= weights.sum()
            
            # Portfolio metrics
            portfolio_return = np.dot(weights, mean_returns)
            portfolio_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
            sharpe = (portfolio_return - self.rf_rate) / portfolio_std if portfolio_std != 0 else 0
            
            results.append({
                'Return': portfolio_return,
                'Volatility': portfolio_std,
                'Sharpe': sharpe,
                'Weights': weights
            })
        
        return pd.DataFrame(results)