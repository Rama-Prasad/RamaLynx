import sys
import os

# Add RamaLynx root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, request
from core.trade_engine import process_signal, start_monitoring
import threading

app = Flask(__name__)


@app.route('/webhook', methods=['POST'])
def webhook():

    data = request.json
    print("Received:", data)

    symbol = data.get("symbol")
    signal = data.get("signal")

    process_signal(symbol, signal)

    return {"status": "ok"}


if __name__ == "__main__":

    # Start monitoring in background
    monitor_thread = threading.Thread(target=start_monitoring, daemon=True)
    monitor_thread.start()

    print("RamaLynx Server Starting...")
    print("Monitoring Started...")

    app.run(host="0.0.0.0", port=5000)
