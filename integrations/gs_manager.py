import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
import pytz

from credentials import GSHEET_URL, GSHEET_NAME

# ===== IST Timezone =====
IST = pytz.timezone("Asia/Kolkata")

# ===== Google Sheet Connection =====
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(
    "credentials.json",
    scopes=scope
)

client = gspread.authorize(creds)
sheet = client.open_by_key(GSHEET_URL).worksheet(GSHEET_NAME)


# ==============================
# ===== ENTRY FUNCTION =========
# ==============================

def log_entry(side, symbol, entry_price):

    entry_time = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")

    data = [
        entry_time,
        "",
        side,
        symbol,
        entry_price,
        ""
    ]

    sheet.update("A2:F2", [data])

    print("✅ Entry Logged to Google Sheet (IST)")


# ==============================
# ===== EXIT FUNCTION ==========
# ==============================

def log_exit(exit_price):

    exit_time = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")

    # Update exit values in row2
    sheet.update("B2", [[exit_time]])
    sheet.update("F2", [[exit_price]])

    print("✅ Exit Logged (IST)")

    # Read row2 data
    row2 = sheet.row_values(2)[:6]

    while len(row2) < 6:
        row2.append("")

    # Insert row at position 3 (push down)
    sheet.insert_row(row2, 3)

    # Clear row2
    sheet.batch_clear(["A2:F2"])

    print("✅ Row shifted down successfully")
