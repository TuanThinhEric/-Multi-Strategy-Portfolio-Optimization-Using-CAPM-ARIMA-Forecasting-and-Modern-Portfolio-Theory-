"""
Fetch real data from API with hybrid source (vnstock + CafeF) and save to CSV backup
"""
import pandas as pd
from datetime import datetime, timedelta
from vnstock import Quote
import requests
import time

print("🚀 Đang tải dữ liệu từ API (Hybrid: vnstock + CafeF)...")
print("=" * 70)

# Time range - 5 years for complete analysis
end_date = datetime.now()
start_date = end_date - timedelta(days=5*365)

# HNX30 tickers - ALL 30 stocks
tickers = [
    'HNXINDEX', 'BCC', 'BVS', 'CAP', 'CEO', 'DTD', 'DVM', 'DXP', 'HLD', 'HUT',
    'IDC', 'L14', 'L18', 'LAS', 'LHC', 'MBS', 'NBC', 'PLC', 'PSI', 'PVC',
    'PVG', 'PVS', 'SHS', 'SLS', 'TDN', 'TIG', 'TNG', 'TVD', 'VC3', 'VCS', 'VIG'
]

def fetch_cafef_data(symbol, start_date, end_date):
    """Fetch from CafeF API"""
    try:
        url = "https://s.cafef.vn/Ajax/PageNew/DataHistory/PriceHistory.ashx"
        params = {
            'Symbol': symbol,
            'StartDate': start_date.strftime('%d/%m/%Y'),
            'EndDate': end_date.strftime('%d/%m/%Y'),
            'PageIndex': 1,
            'PageSize': 10000
        }
        
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
        
        if data.get('Data') and 'Data' in data['Data']:
            records = data['Data']['Data']
            df_data = []
            
            for record in records:
                try:
                    df_data.append({
                        'time': record.get('Ngay', ''),
                        'close': float(record.get('GiaDongCua', 0))
                    })
                except:
                    continue
            
            if df_data:
                df = pd.DataFrame(df_data)
                df['time'] = pd.to_datetime(df['time'], format='%d/%m/%Y', errors='coerce')
                df = df.dropna(subset=['time'])
                df = df.set_index('time').sort_index()
                return df['close']
        
        return None
    except:
        return None

# Fetch real data from API with hybrid strategy
data = {}
success_count = 0
fail_count = 0
source_stats = {'vnstock': 0, 'cafef': 0, 'hybrid': 0}

for i, ticker in enumerate(tickers, 1):
    print(f"[{i}/{len(tickers)}] {ticker:12s}", end=" ")
    
    is_index = 'INDEX' in ticker.upper()
    df_vnstock = None
    df_cafef = None
    
    # Try vnstock
    try:
        quote = Quote(symbol=ticker, source='VCI', show_log=False)
        df_vnstock = quote.history(
            start=start_date.strftime('%Y-%m-%d'),
            end=end_date.strftime('%Y-%m-%d'),
            interval='1D'
        )
        if df_vnstock is not None and not df_vnstock.empty and 'close' in df_vnstock.columns:
            df_vnstock = df_vnstock['close']
        else:
            df_vnstock = None
    except:
        df_vnstock = None
    
    # Try CafeF (skip for indices)
    if not is_index:
        try:
            df_cafef = fetch_cafef_data(ticker, start_date, end_date)
            time.sleep(0.3)  # Rate limit
        except:
            df_cafef = None
    
    # Choose best source
    vnstock_rows = len(df_vnstock) if df_vnstock is not None else 0
    cafef_rows = len(df_cafef) if df_cafef is not None else 0
    
    if vnstock_rows > 0 and cafef_rows > 0:
        if cafef_rows > vnstock_rows * 1.1:
            data[ticker] = df_cafef
            source_stats['cafef'] += 1
            print(f"✓ CafeF:   {cafef_rows:4d} rows (vnstock: {vnstock_rows:4d})")
        else:
            data[ticker] = df_vnstock
            source_stats['vnstock'] += 1
            print(f"✓ vnstock: {vnstock_rows:4d} rows")
        success_count += 1
    elif vnstock_rows > 0:
        data[ticker] = df_vnstock
        source_stats['vnstock'] += 1
        print(f"✓ vnstock: {vnstock_rows:4d} rows")
        success_count += 1
    elif cafef_rows > 0:
        data[ticker] = df_cafef
        source_stats['cafef'] += 1
        print(f"✓ CafeF:   {cafef_rows:4d} rows")
        success_count += 1
    else:
        print(f"✗ No data from both sources")
        fail_count += 1

# Create DataFrame with common index
df = pd.DataFrame(data)
df.index.name = 'Date'

# Save to CSV
output_path = "hnx30_raw_data.csv"

df.to_csv(output_path)

print("\n" + "=" * 70)
print(f"✅ CSV đã lưu: {output_path}")
print(f"   Kích thước: {df.shape[0]} rows x {df.shape[1]} columns")
if len(df) > 0 and isinstance(df.index[0], pd.Timestamp):
    print(f"   Thời gian: {df.index[0].date()} → {df.index[-1].date()}")
print(f"   Thành công: {success_count}/{len(tickers)} mã")
print(f"   Thất bại: {fail_count}/{len(tickers)} mã")
print(f"\n📊 Nguồn dữ liệu:")
print(f"   vnstock: {source_stats['vnstock']} mã")
print(f"   CafeF:   {source_stats['cafef']} mã")

# Show missing data statistics
if len(df.columns) > 0:
    print(f"\n📋 Thống kê thiếu dữ liệu:")
    missing_pct = (df.isna().sum() / len(df) * 100).sort_values(ascending=False)
    for stock, pct in missing_pct.head(10).items():
        if pct > 0:
            print(f"   {stock:12s}: {pct:5.1f}% thiếu ({df[stock].notna().sum():4d}/{len(df)} rows)")
print(f"   Cột: {', '.join(df.columns[:5])}..." if len(df.columns) > 5 else f"   Cột: {', '.join(df.columns)}")

# Show missing data statistics
missing_pct = (df.isna().sum() / len(df) * 100).sort_values(ascending=False)
print(f"\n📊 Missing Data Top 5:")
for stock, pct in missing_pct.head(5).items():
    print(f"   {stock}: {pct:.1f}%")
print("\nSample data:")
print(df.head())
print("\nThis file can be used when API fails during exam.")
