import requests
import pandas as pd
import time
import os
from datetime import datetime

# Create 'data' folder if it doesn't exist
os.makedirs("data", exist_ok=True)

# File paths
csv_file = os.path.join("data", "crypto_data_live.csv")
excel_file = os.path.join("data", "crypto_data_live.xlsx")

def scrape_coingecko():
    """Get crypto data from CoinGecko API"""
    url = "https://api.coingecko.com/api/v3/coins/markets"#CoinGecko(Public API)
    params = {
        'vs_currency': 'usd',
        'order': 'market_cap_desc',
        'per_page': 10,  # Show top 10 in terminal for readability
        'page': 1,
        'sparkline': 'false'
    }
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        crypto_data = []

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for coin in data:
            crypto_data.append({
                'Timestamp': timestamp,
                'Rank': coin.get('market_cap_rank', ''),
                'Coin Name': f"{coin.get('name', '')} ({coin.get('symbol', '').upper()})",
                'Current Price (USD)': coin.get('current_price', 0),
                '24h Change (%)': coin.get('price_change_percentage_24h', 0),
                'Market Cap (USD)': coin.get('market_cap', 0)
            })
        return crypto_data
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None


def append_to_files(crypto_data):
    """Append the latest data to CSV and Excel safely"""
    df_new = pd.DataFrame(crypto_data)

    # Append to CSV
    if os.path.exists(csv_file):
        df_new.to_csv(csv_file, mode='a', index=False, header=False)
    else:
        df_new.to_csv(csv_file, index=False)

    # Append to Excel safely
    for attempt in range(3):  # Retry 3 times if file is locked
        try:
            if os.path.exists(excel_file):
                df_existing = pd.read_excel(excel_file)
                df_combined = pd.concat([df_existing, df_new], ignore_index=True)
                df_combined.to_excel(excel_file, index=False)
            else:
                df_new.to_excel(excel_file, index=False)
            break
        except PermissionError:
            print(f"⚠️ Excel file is open. Please close it. Retrying in 5 seconds... (Attempt {attempt + 1}/3)")
            time.sleep(5)
    else:
        backup_name = f"data/crypto_data_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        print(f"❌ Could not access Excel file. Saving backup as {backup_name}")
        df_new.to_excel(backup_name, index=False)


def display_live_data(crypto_data):
    """Print a clean live table in terminal"""
    df = pd.DataFrame(crypto_data)
    print("\n" + "=" * 80)
    print(f"🕒 Live Crypto Prices — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    print(df[['Rank', 'Coin Name', 'Current Price (USD)', '24h Change (%)']].to_string(index=False))
    print("=" * 80)


def main():
    print("🚀 Starting live crypto tracker...\n")
    for i in range(5):  # Run 5 times (you can change to while True for continuous)
        crypto_data = scrape_coingecko()
        if crypto_data:
            display_live_data(crypto_data)
            append_to_files(crypto_data)
        else:
            print("⚠️ No data fetched this round.")
        time.sleep(10)  # Fetch every 10 seconds
    print("\n✅ Data collection complete.")


if __name__ == "__main__":
    main()
