from datetime import datetime
import pytz
from flask import Flask, request, jsonify
from binance.client import Client
import time
import requests
import math
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

# =========================
# CONFIG
# =========================

API_KEY = "IFxgsqBNbgxCJrYG8BYMeqgjvs1ap7hu6V1QhbMAoRuOZnWS1bFNSgTW3QfgBd6E"
API_SECRET = "I7Lp5fzSuIT1m6biJate3iTGVD6beTCZrDuAixuXUxIVpS4e8RJ4PqhD9Opd9N5B"

SYMBOL = "DOGEUSDT"
QTY = 60

SL_PERCENT = 0.85
TP_PERCENT = 0.25

# Telegram
TG_TOKEN = "6680388434:AAH1TrRkbThSk9Oqr-c1jxBapYWK2DIBHlA"
CHAT_ID = "751388538"

# Google Sheet
SHEET_ID = "1hQ6NlraR5Wpm9Cd9ZfUdsG-NsEgWi3SkQ49eFHkPnRU"
JSON_FILE = "credentials.json"

# =========================

client = Client(API_KEY, API_SECRET)
app = Flask(__name__)

current_position = 0   # 0=none, 1=buy, -1=sell
entry_price = 0
entry_time = None

# =========================
# GOOGLE SHEET CONNECT
# =========================

scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(JSON_FILE, scopes=scope)
gs_client = gspread.authorize(creds)
sheet = gs_client.open_by_key(SHEET_ID).sheet1

# =========================
# HELPER FUNCTIONS
# =========================
def get_ist_time():
    ist = pytz.timezone('Asia/Kolkata')
    return datetime.now(ist).strftime("%Y-%m-%d %H:%M:%S")

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": msg}
    requests.post(url, data=data)

def round_price(price):
    return round(price, 5)

def calculate_sl_tp(side, price):
    if side == "BUY":
        sl = price * (1 - SL_PERCENT/100)
        tp = price * (1 + TP_PERCENT/100)
    else:
        sl = price * (1 + SL_PERCENT/100)
        tp = price * (1 - TP_PERCENT/100)

    return round_price(sl), round_price(tp)

def log_entry_to_sheet(side, price):
    global entry_time
    entry_time = get_ist_time()
    sheet.update("A2:F2", [[entry_time, "", side, SYMBOL, price, ""]])

def log_exit_to_sheet(side, exit_price, pnl):
    global entry_time

    exit_time = get_ist_time()

    # shift rows
    rows = sheet.get_all_values()
    if len(rows) >= 3:
        sheet.insert_row(rows[2], 4)

    sheet.update("A3:F3", [[entry_time, exit_time, side, SYMBOL, entry_price, exit_price]])
    sheet.update("A2:F2", [["", "", "", "", "", ""]])

# =========================
# ENGINE
# =========================

def open_position(side):
    global current_position, entry_price

    if current_position != 0:
        return

    order = client.futures_create_order(
        symbol=SYMBOL,
        side=side,
        type="MARKET",
        quantity=QTY
    )

    time.sleep(1)
    price = float(client.futures_mark_price(symbol=SYMBOL)['markPrice'])

    entry_price = price
    current_position = 1 if side == "BUY" else -1

    log_entry_to_sheet(side, price)

    print(f"ENTRY {side} @ {price}")

def close_position(reason):
    global current_position, entry_price

    if current_position == 0:
        return

    side = "SELL" if current_position == 1 else "BUY"

    client.futures_create_order(
        symbol=SYMBOL,
        side=side,
        type="MARKET",
        quantity=QTY
    )

    time.sleep(1)
    exit_price = float(client.futures_mark_price(symbol=SYMBOL)['markPrice'])

    if current_position == 1:
        pnl = (exit_price - entry_price) * QTY * 85
    else:
        pnl = (entry_price - exit_price) * QTY * 85

    pnl = round(pnl, 2)

    send_telegram(f"EXIT {SYMBOL}\nP/L ₹ {pnl}")

    log_exit_to_sheet("BUY" if current_position==1 else "SELL", exit_price, pnl)

    current_position = 0
    entry_price = 0

    print("EXIT DONE")

def monitor():
    global current_position

    while True:
        if current_position != 0:
            price = float(client.futures_mark_price(symbol=SYMBOL)['markPrice'])

            sl, tp = calculate_sl_tp("BUY" if current_position==1 else "SELL", entry_price)

            if current_position == 1:
                if price <= sl or price >= tp:
                    close_position("SL/TP")
            else:
                if price >= sl or price <= tp:
                    close_position("SL/TP")

        time.sleep(2)

# =========================
# WEBHOOK
# =========================

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json

    if not data:
        return jsonify({"error": "No JSON"}), 400

    symbol = data.get("symbol")
    signal = data.get("signal")

    if symbol != SYMBOL:
        return jsonify({"status": "ignored"})

    if signal == "BUY" and current_position == 0:
        open_position("BUY")

    elif signal == "SELL" and current_position == 0:
        open_position("SELL")

    return jsonify({"status": "ok"})

# =========================

if __name__ == "__main__":
    import threading
    t = threading.Thread(target=monitor)
    t.start()
    app.run(host="0.0.0.0", port=5000)
