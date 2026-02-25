import time
import requests
import pandas as pd

# ==============================
# CONFIG
# ==============================
SYMBOL = "SOLUSDT"
RESOLUTION = "5"   # 5 minute candles
LOOKBACK_HOURS = 6


# ==============================
# FETCH CANDLES FROM DELTA
# ==============================
def get_candles():
    end = int(time.time())
    start = end - (60 * 60 * LOOKBACK_HOURS)

    url = "https://api.delta.exchange/v2/history/candles"

    params = {
        "symbol": SYMBOL,
        "resolution": RESOLUTION,
        "start": start,
        "end": end
    }

    response = requests.get(url, params=params)
    data = response.json()

    if not data.get("success"):
        print("Error fetching candles:", data)
        return None

    return data["result"]


# ==============================
# CALCULATE ATR
# ==============================
def calculate_atr(candles, period=14):
    df = pd.DataFrame(candles)

    df["high"] = df["high"].astype(float)
    df["low"] = df["low"].astype(float)
    df["close"] = df["close"].astype(float)

    df["H-L"] = df["high"] - df["low"]
    df["H-PC"] = abs(df["high"] - df["close"].shift(1))
    df["L-PC"] = abs(df["low"] - df["close"].shift(1))

    df["TR"] = df[["H-L", "H-PC", "L-PC"]].max(axis=1)
    df["ATR"] = df["TR"].rolling(period).mean()

    return df["ATR"].iloc[-1]


# ==============================
# MAIN
# ==============================
if __name__ == "__main__":

    candles = get_candles()

    if candles:
        atr_value = calculate_atr(candles)
        print(f"\nATR ({RESOLUTION}m):", round(atr_value, 4))
    else:
        print("No candle data received.")
