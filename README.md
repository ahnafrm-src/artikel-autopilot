# 🚀 Infomalang Autopilot

Pipeline otomasi pembuatan draft artikel untuk **infomalang.com** — dari keyword di Google Sheets sampai draft siap review di WordPress, dengan notifikasi Telegram.

---

## Fitur

- Baca keyword berstatus `pending` dari Google Sheets
- Generate 5 pilihan judul via OpenAI — **kamu pilih sendiri di terminal**
- Generate outline otomatis dari judul terpilih
- Generate artikel ~700 kata sesuai kaidah EEAT SEO
- Upload langsung sebagai **draft** ke WordPress (tidak langsung publish)
- Update status otomatis di Google Sheets
- Notifikasi Telegram dengan link langsung ke WordPress editor
- Backup artikel tersimpan di folder `output/`
- Log harian tersimpan di folder `logs/`

---

## Struktur Proyek

```
infomalang-autopilot/
├── config/
│   ├── .env.example          # Template environment variables
│   ├── settings.py           # Load config dari .env
│   └── gsheet_credentials.json  # (kamu buat sendiri, lihat setup)
├── prompts/
│   ├── judul.txt             # Template prompt generate judul
│   ├── outline.txt           # Template prompt generate outline
│   └── artikel.txt           # Template prompt generate artikel
├── modules/
│   ├── sheets.py             # Baca & update Google Sheets
│   ├── ai_generator.py       # Generate konten via OpenAI API
│   ├── wordpress.py          # Upload draft ke WordPress REST API
│   └── telegram_notif.py     # Kirim notifikasi ke Telegram
├── logs/                     # Log harian (auto-dibuat)
├── output/                   # Backup artikel .txt (auto-dibuat)
├── main.py                   # Entry point — jalankan ini
├── requirements.txt
└── README.md
```

---

## Prasyarat

- Python 3.10+
- Akun OpenAI dengan API key (berbayar)
- Google Cloud project dengan Sheets API aktif
- WordPress dengan Application Passwords aktif
- Telegram bot (sudah punya)

---

## Setup Step-by-Step

### 1. Clone & Install Dependencies

```bash
git clone <repo-url>
cd infomalang-autopilot
pip install -r requirements.txt
```

### 2. Buat File `.env`

```bash
cp config/.env.example config/.env
```

Buka `config/.env` dan isi semua nilai yang dibutuhkan.

### 3. Setup Google Sheets API

1. Buka [Google Cloud Console](https://console.cloud.google.com/)
2. Buat project baru atau pilih yang sudah ada
3. Aktifkan **Google Sheets API** dan **Google Drive API**
4. Buat **Service Account** → download credentials JSON
5. Simpan file JSON ke `config/gsheet_credentials.json`
6. **Bagikan** spreadsheet kamu ke email service account (dengan akses Editor)

### 4. Setup Google Sheets (Format Kolom)

Spreadsheet kamu harus memiliki header berikut di baris pertama (nama bisa diubah di `.env`):

| keyword | status | judul_terpilih | url_draft |
|---------|--------|----------------|-----------|
| logika fallacy | pending | | |
| tips diet sehat | pending | | |

Nilai status yang digunakan script:
- `pending` → belum diproses
- `processing` → sedang diproses
- `drafted` → sudah jadi draft di WordPress
- `skipped` → dilewati manual
- `error` → ada error saat proses

### 5. Setup WordPress Application Password

1. Login ke WordPress admin
2. Pergi ke **Users → Profile**
3. Scroll ke bawah ke bagian **Application Passwords**
4. Buat password baru dengan nama "Autopilot"
5. Copy password (format: `xxxx xxxx xxxx xxxx xxxx xxxx`) ke `.env`

### 6. Cek Telegram Bot

Pastikan `TELEGRAM_BOT_TOKEN` dan `TELEGRAM_CHAT_ID` sudah benar di `.env`.

Untuk mendapatkan Chat ID, kirim pesan ke bot kamu lalu buka:
```
https://api.telegram.org/bot<TOKEN>/getUpdates
```

---

## Cara Pakai

```bash
python main.py
```

### Alur Interaksi di Terminal

```
🚀 INFOMALANG AUTOPILOT

⏳ Mengambil keyword dari Google Sheets...
📊 Ditemukan 3 keyword pending:
  - [2] logika fallacy
  - [3] tips diet sehat
  - [4] cara belajar coding

Mulai proses 3 keyword? [y/n]: y

============================================================
  KEYWORD: logika fallacy
============================================================

⏳ Membuat pilihan judul...

📋 Pilihan Judul:
  1. 5 Jenis Logika Fallacy yang Sering Digunakan dalam Debat
  2. Apa Itu Logika Fallacy? Panduan Lengkap untuk Pemula
  3. Cara Mengenali Logika Fallacy dalam Percakapan Sehari-hari
  4. 7 Logika Fallacy Paling Umum dan Cara Menghindarinya
  5. Logika Fallacy: Kesalahan Berpikir yang Harus Kamu Waspadai

➡️  Pilih nomor judul (atau ketik 0 untuk skip keyword ini): 2

✅ Judul terpilih: Apa Itu Logika Fallacy? Panduan Lengkap untuk Pemula

⏳ Membuat outline...
📐 Outline:
## Pengertian Logika Fallacy
## Jenis-Jenis Logika Fallacy
...

➡️  Lanjut generate artikel dengan outline ini? [y/n]: y

⏳ Menulis artikel (~700 kata)...
📄 Artikel selesai. Estimasi: 714 kata.
💾 Artikel disimpan ke: output/Apa Itu Logika Fallacy Panduan Lengkap untuk Pemula.txt

⏳ Mengupload draft ke WordPress...
✅ Draft berhasil dibuat!
   ID      : 1042
   Edit URL: https://infomalang.com/wp-admin/post.php?post=1042&action=edit

📲 Notifikasi Telegram terkirim.
```

---

## Kustomisasi Prompt

Semua prompt ada di folder `prompts/` dalam format `.txt`. Kamu bisa edit langsung tanpa menyentuh kode Python.

- `prompts/judul.txt` → instruksi generate judul
- `prompts/outline.txt` → instruksi generate outline
- `prompts/artikel.txt` → instruksi generate artikel (termasuk aturan EEAT, jumlah kata, dll)

Placeholder yang tersedia:
- `{keyword}` → dipakai di judul.txt
- `{judul}` → dipakai di outline.txt dan artikel.txt
- `{outline}` → dipakai di artikel.txt

---

## Troubleshooting

**Error: `gspread.exceptions.SpreadsheetNotFound`**
→ Pastikan spreadsheet sudah di-share ke email service account.

**Error: `401 Unauthorized` saat upload ke WordPress**
→ Cek `WP_USERNAME` dan `WP_APP_PASSWORD` di `.env`. Pastikan Application Password sudah dibuat di WordPress.

**Artikel tidak muncul di WordPress**
→ Cek apakah `WP_URL` sudah benar dan tanpa trailing slash duplikat.

**Notifikasi Telegram tidak masuk**
→ Pastikan bot sudah di-start (kirim `/start` ke bot kamu terlebih dahulu).

---

## Catatan Penting

- Script hanya membuat **draft**, tidak langsung publish. Review manual tetap diperlukan.
- Selalu cek kualitas artikel sebelum publish, terutama bagian fakta dan data.
- Jangan commit file `.env` dan `gsheet_credentials.json` ke Git — sudah ada di `.gitignore`.

---

## .gitignore yang Disarankan

```
config/.env
config/gsheet_credentials.json
logs/
output/
__pycache__/
*.pyc
.DS_Store
```
