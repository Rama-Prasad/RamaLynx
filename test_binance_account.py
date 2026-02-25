import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
from config.credentials import BINANCE_API_KEY, BINANCE_SECRET_KEY, BASE_URL

def get_signature(query_string):
    return hmac.new(
        BINANCE_SECRET_KEY.encode(),
        query_string.encode(),
        hashlib.sha256
    ).hexdigest()

def test_account():
    try:
        endpoint = "/fapi/v2/account"
        timestamp = int(time.time() * 1000)

        params = {
            "timestamp": timestamp
        }

        query_string = urlencode(params)
        signature = get_signature(query_string)

        headers = {
            "X-MBX-APIKEY": BINANCE_API_KEY
        }

        url = f"{BASE_URL}{endpoint}?{query_string}&signature={signature}"

        response = requests.get(url, headers=headers)
        data = response.json()

        print("STATUS CODE:", response.status_code)
        print("RESPONSE:", data)

    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test_account()
