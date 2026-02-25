import time
from datetime import datetime
import pytz

from credentials import *

# ==============================
# Timezone (Always IST)
# ==============================

IST = pytz.timezone("Asia/Kolkata")

# ==============================
# Position State (Paper Mode)
# ==============================

current_position = None  # None / "BUY" / "SELL"
entry_price = None
quantity = 0
sl_price = None
tp_price = None


# ==============================
# Utility
# ==============================

def log(message):
    ist_time = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ist_time} IST] {message}")


# ==============================
# Entry Function
# ==============================

def open_position(side, price):

    global current_position, entry_price, quantity, sl_price, tp_price

    if current_position is not None:
        log("Position already open. Entry rejected.")
        return

    current_position = side
    entry_price = price
    quantity = FIXED_QTY

    if side == "BUY":
        sl_price = entry_price - FIXED_SL_POINTS
        tp_price = entry_price + FIXED_TP_POINTS
    else:
        sl_price = entry_price + FIXED_SL_POINTS
        tp_price = entry_price - FIXED_TP_POINTS

    log(f"ENTRY {side} @ {entry_price}")
    log(f"SL: {sl_price} | TP: {tp_price}")


# ==============================
# Exit Function
# ==============================

def close_position(reason, price):

    global current_position, entry_price, quantity, sl_price, tp_price

    if current_position is None:
        return

    if current_position == "BUY":
        pnl = (price - entry_price) * quantity
    else:
        pnl = (entry_price - price) * quantity

    log(f"EXIT ({reason}) @ {price}")
    log(f"PnL: {round(pnl, 2)}")

    current_position = None
    entry_price = None
    quantity = 0
    sl_price = None
    tp_price = None


# ==============================
# Monitor Loop
# ==============================

def monitor_position(get_price_function):

    global current_position

    while True:

        if current_position is None:
            time.sleep(MONITOR_INTERVAL)
            continue

        current_price = get_price_function()

        if current_position == "BUY":
            if current_price <= sl_price:
                close_position("SL HIT", current_price)
            elif current_price >= tp_price:
                close_position("TP HIT", current_price)

        elif current_position == "SELL":
            if current_price >= sl_price:
                close_position("SL HIT", current_price)
            elif current_price <= tp_price:
                close_position("TP HIT", current_price)

        time.sleep(MONITOR_INTERVAL)
