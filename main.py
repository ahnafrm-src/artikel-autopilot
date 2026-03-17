"""
infomalang-autopilot — main.py
Pipeline otomasi pembuatan artikel draft untuk infomalang.com

Alur:
1. Ambil keyword berstatus 'pending' dari Google Sheets
2. Generate 5 pilihan judul via OpenAI
3. Tampilkan ke terminal, user pilih satu
4. Generate outline dari judul terpilih
5. Generate artikel dari outline
6. Upload sebagai draft ke WordPress
7. Update status di Google Sheets
8. Kirim notifikasi ke Telegram
"""

import sys
import logging
import os
from datetime import datetime

from modules.sheets import get_pending_keywords, update_status
from modules.ai_generator import generate_judul, generate_outline, generate_artikel
from modules.wordpress import create_draft
from modules.telegram_notif import notify_draft_selesai, notify_error

# ── Setup logging ──────────────────────────────────────────────────────────────
os.makedirs("logs", exist_ok=True)
log_filename = f"logs/{datetime.now().strftime('%Y-%m-%d')}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_filename, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)


# ── Helper: input dengan validasi ─────────────────────────────────────────────
def pilih_dari_list(prompt: str, jumlah: int) -> int:
    while True:
        try:
            pilihan = int(input(prompt))
            if 1 <= pilihan <= jumlah:
                return pilihan
            print(f"  Masukkan angka antara 1 dan {jumlah}.")
        except ValueError:
            print("  Input tidak valid. Masukkan angka.")


def konfirmasi(prompt: str) -> bool:
    while True:
        jawab = input(prompt + " [y/n]: ").strip().lower()
        if jawab in ("y", "yes"):
            return True
        if jawab in ("n", "no"):
            return False
        print("  Ketik 'y' atau 'n'.")


# ── Pipeline per keyword ───────────────────────────────────────────────────────
def proses_keyword(item: dict):
    row = item["row"]
    keyword = item["keyword"]

    print(f"\n{'='*60}")
    print(f"  KEYWORD: {keyword}")
    print(f"{'='*60}")

    # --- Step 1: Generate judul ---
    print("\n⏳ Membuat pilihan judul...")
    update_status(row, "processing")

    try:
        judul_list = generate_judul(keyword)
    except Exception as e:
        log.error(f"[{keyword}] Gagal generate judul: {e}")
        update_status(row, "error")
        notify_error(keyword, f"Generate judul gagal: {e}")
        return

    if not judul_list:
        log.error(f"[{keyword}] Tidak ada judul yang berhasil di-parse.")
        update_status(row, "error")
        return

    print("\n📋 Pilihan Judul:")
    for i, judul in enumerate(judul_list, 1):
        print(f"  {i}. {judul}")

    nomor = pilih_dari_list("\n➡️  Pilih nomor judul (atau ketik 0 untuk skip keyword ini): ", len(judul_list))

    if nomor == 0:
        print("  Keyword dilewati.")
        update_status(row, "skipped")
        return

    judul_terpilih = judul_list[nomor - 1]
    print(f"\n✅ Judul terpilih: {judul_terpilih}")

    # --- Step 2: Generate outline ---
    print("\n⏳ Membuat outline...")
    try:
        outline = generate_outline(judul_terpilih)
    except Exception as e:
        log.error(f"[{keyword}] Gagal generate outline: {e}")
        update_status(row, "error")
        notify_error(keyword, f"Generate outline gagal: {e}")
        return

    print("\n📐 Outline:")
    print(outline)

    if not konfirmasi("\n➡️  Lanjut generate artikel dengan outline ini?"):
        print("  Proses dibatalkan untuk keyword ini.")
        update_status(row, "pending")
        return

    # --- Step 3: Generate artikel ---
    print("\n⏳ Menulis artikel (~700 kata)...")
    try:
        artikel = generate_artikel(judul_terpilih, outline)
    except Exception as e:
        log.error(f"[{keyword}] Gagal generate artikel: {e}")
        update_status(row, "error")
        notify_error(keyword, f"Generate artikel gagal: {e}")
        return

    # Hitung estimasi kata
    jumlah_kata = len(artikel.split())
    print(f"\n📄 Artikel selesai. Estimasi: {jumlah_kata} kata.")

    # Simpan artikel ke file output sebagai backup
    os.makedirs("output", exist_ok=True)
    safe_judul = "".join(c if c.isalnum() or c in " -_" else "" for c in judul_terpilih)[:50]
    output_path = f"output/{safe_judul}.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"KEYWORD: {keyword}\n")
        f.write(f"JUDUL: {judul_terpilih}\n")
        f.write(f"{'='*60}\n\n")
        f.write(artikel)
    print(f"💾 Artikel disimpan ke: {output_path}")

    # --- Step 4: Upload ke WordPress ---
    print("\n⏳ Mengupload draft ke WordPress...")
    try:
        wp_result = create_draft(judul_terpilih, artikel)
    except Exception as e:
        log.error(f"[{keyword}] Gagal upload ke WordPress: {e}")
        update_status(row, "error")
        notify_error(keyword, f"Upload WordPress gagal: {e}")
        return

    print(f"✅ Draft berhasil dibuat!")
    print(f"   ID      : {wp_result['id']}")
    print(f"   Edit URL: {wp_result['edit_url']}")

    # --- Step 5: Update Sheets ---
    update_status(row, "drafted", judul=judul_terpilih, url=wp_result["edit_url"])
    log.info(f"[{keyword}] Selesai → draft ID {wp_result['id']}")

    # --- Step 6: Notifikasi Telegram ---
    notify_draft_selesai(keyword, judul_terpilih, wp_result["edit_url"])
    print("\n📲 Notifikasi Telegram terkirim.")


# ── Entry point ────────────────────────────────────────────────────────────────
def main():
    print("\n🚀 INFOMALANG AUTOPILOT")
    print("   Otomasi pembuatan draft artikel\n")

    print("⏳ Mengambil keyword dari Google Sheets...")
    try:
        pending = get_pending_keywords()
    except Exception as e:
        log.error(f"Gagal konek ke Google Sheets: {e}")
        print(f"\n❌ Error: {e}")
        sys.exit(1)

    if not pending:
        print("✅ Tidak ada keyword berstatus 'pending'. Selesai.")
        return

    print(f"📊 Ditemukan {len(pending)} keyword pending:\n")
    for item in pending:
        print(f"  - [{item['row']}] {item['keyword']}")

    if not konfirmasi(f"\nMulai proses {len(pending)} keyword?"):
        print("Dibatalkan.")
        return

    selesai = 0
    for item in pending:
        try:
            proses_keyword(item)
            selesai += 1
        except KeyboardInterrupt:
            print("\n\n⚠️  Dihentikan oleh user (Ctrl+C).")
            break
        except Exception as e:
            log.exception(f"Unhandled error pada keyword '{item['keyword']}': {e}")
            print(f"\n❌ Error tidak terduga: {e}")
            if not konfirmasi("Lanjut ke keyword berikutnya?"):
                break

    print(f"\n{'='*60}")
    print(f"  Selesai. {selesai}/{len(pending)} keyword diproses.")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
