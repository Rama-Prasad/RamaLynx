import hmac
import hashlib
import requests
from urllib.parse import urlencode
from config.credentials import BINANCE_API_KEY, BINANCE_SECRET_KEY, BASE_URL


class BinanceClient:

    def __init__(self):
        self.api_key = BINANCE_API_KEY
        self.secret_key = BINANCE_SECRET_KEY
        self.base_url = BASE_URL

    # ----------------------------
    # SERVER TIME SYNC (IMPORTANT)
    # ----------------------------
    def _get_server_time(self):
        url = f"{self.base_url}/fapi/v1/time"
        response = requests.get(url)
        data = response.json()
        return data["serverTime"]

    # ----------------------------
    # SIGNATURE
    # ----------------------------
    def _sign(self, query_string):
        return hmac.new(
            self.secret_key.encode(),
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()

    # ----------------------------
    # GET LIVE PRICE
    # ----------------------------
    def get_price(self, symbol):
        url = f"{self.base_url}/fapi/v1/ticker/price"
        params = {"symbol": symbol}
        response = requests.get(url, params=params)
        data = response.json()

        if "price" in data:
            return float(data["price"])

        print("Price error:", data)
        return None

    # ----------------------------
    # GET CURRENT POSITION
    # ----------------------------
    def get_position(self, symbol):
        endpoint = "/fapi/v2/positionRisk"

        timestamp = self._get_server_time()

        params = {
            "timestamp": timestamp
        }

        query_string = urlencode(params)
        signature = self._sign(query_string)

        headers = {
            "X-MBX-APIKEY": self.api_key
        }

        url = f"{self.base_url}{endpoint}?{query_string}&signature={signature}"

        response = requests.get(url, headers=headers)
        data = response.json()

        for pos in data:
            if pos["symbol"] == symbol:
                return float(pos["positionAmt"])

        return 0

    # ----------------------------
    # PLACE MARKET ORDER
    # ----------------------------
    def place_market_order(self, symbol, side, quantity):

        endpoint = "/fapi/v1/order"

        timestamp = self._get_server_time()

        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
            "timestamp": timestamp
        }

        query_string = urlencode(params)
        signature = self._sign(query_string)

        headers = {
            "X-MBX-APIKEY": self.api_key
        }

        url = f"{self.base_url}{endpoint}?{query_string}&signature={signature}"

        response = requests.post(url, headers=headers)

        return response.json()
