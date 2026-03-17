import os
import pickle
import gspread
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from config.settings import (
    GSHEET_CREDENTIALS_FILE,
    GSHEET_SPREADSHEET_ID,
    GSHEET_WORKSHEET_NAME,
    GSHEET_COL_KEYWORD,
    GSHEET_COL_STATUS,
    GSHEET_COL_JUDUL,
    GSHEET_COL_URL,
)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

TOKEN_FILE = "config/token.pickle"


def _get_worksheet():
    creds = None

    # Load token yang sudah ada
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as f:
            creds = pickle.load(f)

    # Kalau token expired atau belum ada, minta login ulang
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                GSHEET_CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Simpan token supaya tidak perlu login lagi next run
        with open(TOKEN_FILE, "wb") as f:
            pickle.dump(creds, f)

    client = gspread.authorize(creds)
    spreadsheet = client.open_by_key(GSHEET_SPREADSHEET_ID)
    return spreadsheet.worksheet(GSHEET_WORKSHEET_NAME)


def get_pending_keywords():
    """
    Ambil semua baris dengan status 'pending' dari spreadsheet.
    Return list of dict: [{"row": int, "keyword": str}, ...]
    """
    ws = _get_worksheet()
    records = ws.get_all_records()
    pending = []
    for i, row in enumerate(records, start=2):
        status = str(row.get(GSHEET_COL_STATUS, "")).strip().lower()
        keyword = str(row.get(GSHEET_COL_KEYWORD, "")).strip()
        if status == "pending" and keyword:
            pending.append({"row": i, "keyword": keyword})
    return pending


def update_status(row_number: int, status: str, judul: str = None, url: str = None):
    """
    Update status (dan opsional judul + URL) pada baris tertentu.
    """
    ws = _get_worksheet()
    headers = ws.row_values(1)

    def col_index(col_name):
        try:
            return headers.index(col_name) + 1
        except ValueError:
            return None

    status_col = col_index(GSHEET_COL_STATUS)
    if status_col:
        ws.update_cell(row_number, status_col, status)

    if judul:
        judul_col = col_index(GSHEET_COL_JUDUL)
        if judul_col:
            ws.update_cell(row_number, judul_col, judul)

    if url:
        url_col = col_index(GSHEET_COL_URL)
        if url_col:
            ws.update_cell(row_number, url_col, url)
