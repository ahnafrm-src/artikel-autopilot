import re
import requests
from requests.auth import HTTPBasicAuth
from config.settings import WP_URL, WP_USERNAME, WP_APP_PASSWORD


def _auth():
    return HTTPBasicAuth(WP_USERNAME, WP_APP_PASSWORD)


def _markdown_to_html(text: str) -> str:
    """
    Konversi markdown sederhana ke HTML WordPress.
    Hanya handle: ## Heading, **bold**, paragraf.
    """
    lines = text.splitlines()
    html_lines = []
    paragraph_buffer = []

    def flush_paragraph():
        if paragraph_buffer:
            para = " ".join(paragraph_buffer).strip()
            if para:
                html_lines.append(f"<p>{para}</p>")
            paragraph_buffer.clear()

    for line in lines:
        stripped = line.strip()

        if not stripped:
            flush_paragraph()
            continue

        if stripped.startswith("## "):
            flush_paragraph()
            heading_text = stripped[3:].strip()
            html_lines.append(f"<h2><strong>{heading_text}</strong></h2>")
            continue

        if stripped.startswith("# "):
            flush_paragraph()
            heading_text = stripped[2:].strip()
            html_lines.append(f"<h1>{heading_text}</h1>")
            continue

        # Hapus bold dari isi paragraf (sesuai instruksi: isi tidak boleh bold)
        stripped = re.sub(r"\*\*(.+?)\*\*", r"\1", stripped)
        stripped = re.sub(r"__(.+?)__", r"\1", stripped)

        paragraph_buffer.append(stripped)

    flush_paragraph()
    return "\n".join(html_lines)


def _pisahkan_artikel_dan_sumber(artikel_raw: str):
    """
    Pisahkan konten artikel dengan bagian SUMBER REFERENSI.
    Return (konten_artikel, sumber_teks)
    """
    if "SUMBER REFERENSI" in artikel_raw:
        parts = artikel_raw.split("SUMBER REFERENSI", 1)
        return parts[0].strip(), parts[1].strip()
    return artikel_raw.strip(), ""


def create_draft(judul: str, artikel_raw: str) -> dict:
    """
    Buat draft post di WordPress.
    Return dict dengan 'id', 'url', 'edit_url'.
    """
    konten_artikel, _ = _pisahkan_artikel_dan_sumber(artikel_raw)
    konten_html = _markdown_to_html(konten_artikel)

    endpoint = f"{WP_URL.rstrip('/')}/wp-json/wp/v2/posts"
    payload = {
        "title": judul,
        "content": konten_html,
        "status": "draft",
    }

    response = requests.post(endpoint, json=payload, auth=_auth())
    response.raise_for_status()

    data = response.json()
    post_id = data["id"]
    post_url = data["link"]
    edit_url = f"{WP_URL.rstrip('/')}/wp-admin/post.php?post={post_id}&action=edit"

    return {
        "id": post_id,
        "url": post_url,
        "edit_url": edit_url,
    }
