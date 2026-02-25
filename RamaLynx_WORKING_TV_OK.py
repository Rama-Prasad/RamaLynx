from flask import Flask, request, jsonify
from binance.client import Client
import time
import hmac
import hashlib
import requests

# =========================
# 🔐 API CONFIG
# =========================
API_KEY = "IFxgsqBNbgxCJrYG8BYMeqgjvs1ap7hu6V1QhbMAoRuOZnWS1bFNSgTW3QfgBd6E"
API_SECRET = "I7Lp5fzSuIT1m6biJate3iTGVD6beTCZrDuAixuXUxIVpS4e8RJ4PqhD9Opd9N5B"

SYMBOL = "DOGEUSDT"
QTY = 60

client = Client(API_KEY, API_SECRET)

app = Flask(__name__)

current_position = 0   # 0 = no position, 1 = long, -1 = short


# =========================
# 🔁 TIME SYNC FUNCTION
# =========================
def sync_time():
    server_time = client.futures_time()['serverTime']
    client.timestamp_offset = server_time - int(time.time() * 1000)


# =========================
# 🚀 ORDER FUNCTION
# =========================
def place_order(side):
    global current_position

    try:
        sync_time()

        order = client.futures_create_order(
            symbol=SYMBOL,
            side=side,
            type="MARKET",
            quantity=QTY
        )

        print("ORDER SUCCESS:", order)

        if side == "BUY":
            current_position = 1
        elif side == "SELL":
            current_position = -1

    except Exception as e:
        print("ORDER ERROR:", str(e))


# =========================
# 🌐 WEBHOOK
# =========================
@app.route('/webhook', methods=['POST'])
def webhook():
    global current_position

    try:
        data = request.get_json(force=True)
        print("Received:", data)

        if not data:
            return jsonify({"error": "No JSON"}), 400

        signal = data.get("signal")

        if not signal:
            return jsonify({"error": "No Signal"}), 400

        if signal == "BUY" and current_position == 0:
            place_order("BUY")

        elif signal == "SELL" and current_position == 0:
            place_order("SELL")

        else:
            print("Ignored signal")

        return jsonify({"status": "ok"}), 200

    except Exception as e:
        print("WEBHOOK ERROR:", str(e))
        return jsonify({"error": str(e)}), 400


# =========================
# ▶️ START SERVER
# =========================
if __name__ == "__main__":
    print("Monitoring Started...")
    app.run(host="0.0.0.0", port=5000, debug=False)
