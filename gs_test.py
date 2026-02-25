import gspread
from google.oauth2.service_account import Credentials

# ==== CONFIG ====
SHEET_ID = "1hQ6NlraR5Wpm9Cd9ZfUdsG-NsEgWi3SkQ49eFHkPnRU"
JSON_FILE = "credentials.json"

# ==== AUTH ====
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(JSON_FILE, scopes=scope)
client = gspread.authorize(creds)

# ==== CONNECT ====
sheet = client.open_by_key(SHEET_ID).sheet1

# ==== TEST WRITE ====
sheet.update("A2", [["RamaLynx Connected ✅"]])

print("Google Sheet Connected Successfully!")
