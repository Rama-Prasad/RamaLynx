import time
from core.position_engine import open_position, close_position, check_exit
from credentials import SYMBOL, FIXED_QTY
from utils.delta_api import get_live_price, get_open_position

current_position = None


def process_signal(symbol, signal):

    global current_position

    print(f"Processing: {symbol} - {signal}")

    if symbol != SYMBOL:
        print("Ignored: Different symbol")
        return

    if current_position is None:
        entry_price = get_live_price()

        if entry_price is None:
            print("Live price failed.")
            return

        open_position(signal, entry_price, FIXED_QTY)
        current_position = signal
        return

    if current_position == signal:
        print("Duplicate rejected")
        return

    close_position()
    current_position = None


def start_monitoring():

    global current_position

    print("Monitoring Started...")

    while True:

        # --- Manual Position Detection ---
        delta_position = get_open_position()

        if delta_position and current_position is None:

            print("Manual position detected from Delta")

            open_position(
                delta_position["side"],
                delta_position["entry_price"],
                delta_position["qty"]
            )

            current_position = delta_position["side"]

        # --- SL/TP Check ---
        if current_position:

            current_price = get_live_price()

            if current_price:
                check_exit(current_price)

        time.sleep(2)
