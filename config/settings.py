import os
from dotenv import load_dotenv

load_dotenv()

# OpenRouter
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct:free")

# Google Sheets
GSHEET_CREDENTIALS_FILE = os.getenv("GSHEET_CREDENTIALS_FILE", "config/gsheet_credentials.json")
GSHEET_SPREADSHEET_ID = os.getenv("GSHEET_SPREADSHEET_ID")
GSHEET_WORKSHEET_NAME = os.getenv("GSHEET_WORKSHEET_NAME", "Keywords")
GSHEET_COL_KEYWORD = os.getenv("GSHEET_COL_KEYWORD", "keyword")
GSHEET_COL_STATUS = os.getenv("GSHEET_COL_STATUS", "status")
GSHEET_COL_JUDUL = os.getenv("GSHEET_COL_JUDUL", "judul_terpilih")
GSHEET_COL_URL = os.getenv("GSHEET_COL_URL", "url_draft")

# WordPress
WP_URL = os.getenv("WP_URL")
WP_USERNAME = os.getenv("WP_USERNAME")
WP_APP_PASSWORD = os.getenv("WP_APP_PASSWORD")

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
