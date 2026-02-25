from binance_client import BinanceClient

client = BinanceClient()

symbol = "DOGEUSDT"
qty =65

print("Placing BUY test order...")

order = client.place_market_order(symbol, "BUY", qty)

print("Response:", order)
