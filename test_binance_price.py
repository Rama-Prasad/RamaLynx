import requests
from config.credentials import BASE_URL, SYMBOL

def get_live_price():
    try:
        url = f"{BASE_URL}/fapi/v1/ticker/price"
        params = {"symbol": SYMBOL}
        response = requests.get(url, params=params)
        data = response.json()

        print("RAW RESPONSE:", data)

        if "price" in data:
            return float(data["price"])
        else:
            print("Invalid structure")
            return None

    except Exception as e:
        print("Error:", e)
        return None

if __name__ == "__main__":
    price = get_live_price()
    print("Live Price:", price)
