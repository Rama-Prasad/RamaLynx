import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
from config.credentials import BINANCE_API_KEY, BINANCE_SECRET_KEY, BASE_URL

SYMBOL = "DOGEUSDT"
SIDE = "SELL"
QUANTITY = 51  # Very small for test

def sign(query_string):
    return hmac.new(
        BINANCE_SECRET_KEY.encode(),
        query_string.encode(),
        hashlib.sha256
    ).hexdigest()

def place_order():
    endpoint = "/fapi/v1/order"
    timestamp = int(time.time() * 1000)

    params = {
        "symbol": SYMBOL,
        "side": SIDE,
        "type": "MARKET",
        "quantity": QUANTITY,
        "timestamp": timestamp
    }

    query_string = urlencode(params)
    signature = sign(query_string)

    headers = {
        "X-MBX-APIKEY": BINANCE_API_KEY
    }

    url = f"{BASE_URL}{endpoint}?{query_string}&signature={signature}"

    response = requests.post(url, headers=headers)

    print("STATUS:", response.status_code)
    print("RESPONSE:", response.json())

if __name__ == "__main__":
    place_order()
