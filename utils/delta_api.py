import time
import hmac
import hashlib
import requests
from credentials import DELTA_API_KEY, DELTA_API_SECRET, SYMBOL

BASE_URL = "https://api.delta.exchange"


def _generate_signature(method, path, query_string="", body=""):

    timestamp = str(int(time.time()))

    message = timestamp + method + path + query_string + body

    signature = hmac.new(
        DELTA_API_SECRET.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()

    return signature, timestamp


# ================= PUBLIC PRICE =================

def get_live_price():
    try:
        response = requests.get(f"{BASE_URL}/v2/tickers")
        data = response.json()

        for item in data.get("result", []):
            if item["symbol"] == SYMBOL:
                return float(item["mark_price"])

        return None

    except Exception as e:
        print("Live price error:", e)
        return None


# ================= PRIVATE POSITION FETCH =================

def get_open_position():
    try:
        path = "/v2/positions"
        query_string = ""
        body = ""

        signature, timestamp = _generate_signature(
            "GET",
            path,
            query_string,
            body
        )

        headers = {
            "api-key": DELTA_API_KEY,
            "timestamp": timestamp,
            "signature": signature
        }

        url = BASE_URL + path
        response = requests.get(url, headers=headers)

        print("STATUS CODE:", response.status_code)
        print("RAW RESPONSE:", response.text)

        data = response.json()

        if "result" not in data:
            return None

        for pos in data["result"]:
            if pos["product_symbol"] == SYMBOL and float(pos["size"]) != 0:
                return {
                    "side": "BUY" if float(pos["size"]) > 0 else "SELL",
                    "qty": abs(float(pos["size"])),
                    "entry_price": float(pos["entry_price"])
                }

        return None

    except Exception as e:
        print("Position fetch error:", e)
        return None
