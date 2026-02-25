import requests
from credentials import TG_TOKEN, TG_CHAT_ID

# ==============================
# 📤 TELEGRAM SEND FUNCTION
# ==============================

def send_pl_message(symbol, entry_price, exit_price, qty):
    try:
        entry_price = float(entry_price)
        exit_price = float(exit_price)
        qty = float(qty)

        # BUY side calculation (Long)
        pl = (exit_price - entry_price) * qty

        # Format with sign and 2 decimal
        sign = "+" if pl >= 0 else "-"
        pl_formatted = f"{sign}{abs(pl):.2f} USD"

        message = f"SYMBOL: {symbol}\nP/L: {pl_formatted}"

        url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
        payload = {
            "chat_id": TG_CHAT_ID,
            "text": message
        }

        response = requests.post(url, data=payload)

        if response.status_code == 200:
            print("✅ Telegram message sent successfully")
        else:
            print("❌ Telegram error:", response.text)

    except Exception as e:
        print("⚠ TG Error:", str(e))
