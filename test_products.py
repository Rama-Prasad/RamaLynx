import requests

url = "https://api.delta.exchange/v2/products"

response = requests.get(url)
data = response.json()

for p in data["result"]:
    if "SOL" in p["symbol"]:
        print("Symbol:", p["symbol"], " | ID:", p["id"])
