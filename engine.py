import time
from binance_client import BinanceClient

SYMBOL = "DOGEUSDT"
QTY = 51

SL = 0.0015
TP = 0.0010

client = BinanceClient()

entry_price = None
current_position = 0   # +ve BUY, -ve SELL


# =========================
# OPEN POSITION
# =========================
def open_position(side):
    global entry_price, current_position

    if current_position != 0:
        print("Position already open")
        return

    price = client.get_price(SYMBOL)

    if not price:
        print("Price unavailable")
        return

    print(f"\nENTRY SIGNAL: {side}")
    print(f"Entry Price: {price}")

    order = client.place_market_order(SYMBOL, side, QTY)

    print("Binance Response:", order)

    # If Binance returns error
    if "code" in order:
        print("❌ Order Failed:", order)
        return

    entry_price = price

    if side == "BUY":
        current_position = QTY
    else:
        current_position = -QTY

    print("✅ Position Opened")


# =========================
# CLOSE POSITION
# =========================
def close_position():
    global current_position

    if current_position == 0:
        return

    side = "SELL" if current_position > 0 else "BUY"

    print("\nClosing position...")

    order = client.place_market_order(SYMBOL, side, QTY)

    print("Exit Response:", order)

    current_position = 0
    print("✅ Position Closed")


# =========================
# MONITOR SL / TP
# =========================
def monitor():
    global current_position, entry_price

    print("Monitoring Started...")

    while True:

        if current_position != 0:

            current_price = client.get_price(SYMBOL)

            if not current_price:
                time.sleep(2)
                continue

            print("Live Price:", current_price)

            # BUY
            if current_position > 0:
                if current_price <= entry_price - SL:
                    print("SL HIT")
                    close_position()

                elif current_price >= entry_price + TP:
                    print("TP HIT")
                    close_position()

            # SELL
            elif current_position < 0:
                if current_price >= entry_price + SL:
                    print("SL HIT")
                    close_position()

                elif current_price <= entry_price - TP:
                    print("TP HIT")
                    close_position()

        time.sleep(2)
