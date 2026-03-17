import requests
from config.settings import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def send_message(text: str) -> bool:
    """
    Kirim pesan teks ke Telegram.
    Return True jika berhasil, False jika gagal.
    """
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[Telegram] Token atau Chat ID belum diset, skip notifikasi.")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except requests.RequestException as e:
        print(f"[Telegram] Gagal kirim notifikasi: {e}")
        return False


def notify_draft_selesai(keyword: str, judul: str, edit_url: str):
    text = (
        f"✅ <b>Draft Artikel Selesai</b>\n\n"
        f"📌 <b>Keyword:</b> {keyword}\n"
        f"📝 <b>Judul:</b> {judul}\n\n"
        f"🔗 <a href='{edit_url}'>Buka di WordPress Editor</a>\n\n"
        f"<i>Review dan publish jika sudah sesuai.</i>"
    )
    send_message(text)


def notify_error(keyword: str, error_msg: str):
    text = (
        f"❌ <b>Error saat proses artikel</b>\n\n"
        f"📌 <b>Keyword:</b> {keyword}\n"
        f"⚠️ <b>Error:</b> {error_msg}"
    )
    send_message(text)
