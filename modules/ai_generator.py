import os
from openai import OpenAI
from config.settings import OPENROUTER_API_KEY, OPENROUTER_MODEL

client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
)

MIN_KATA = 650


def _load_prompt(filename: str) -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base_dir, "prompts", filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _chat(prompt: str) -> str:
    response = client.chat.completions.create(
        model=OPENROUTER_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        extra_headers={
            "HTTP-Referer": "https://infomalang.com",
            "X-Title": "Infomalang Autopilot",
        },
    )
    return response.choices[0].message.content.strip()


def generate_judul(keyword: str) -> list[str]:
    """
    Generate 5 pilihan judul dari keyword.
    Return list of string judul.
    """
    template = _load_prompt("judul.txt")
    prompt = template.replace("{keyword}", keyword)
    raw = _chat(prompt)

    judul_list = []
    for line in raw.splitlines():
        line = line.strip()
        if line and line[0].isdigit() and "." in line:
            # Format: "1. Judul artikel"
            judul = line.split(".", 1)[1].strip()
            if judul:
                judul_list.append(judul)

    return judul_list


def generate_outline(judul: str) -> str:
    """
    Generate outline/kerangka artikel dari judul.
    Return string outline dalam format markdown.
    """
    template = _load_prompt("outline.txt")
    prompt = template.replace("{judul}", judul)
    return _chat(prompt)


def generate_artikel(judul: str, outline: str) -> str:
    """
    Generate artikel lengkap dari judul dan outline.
    Jika kurang dari MIN_KATA, otomatis expand sampai 3x percobaan.
    """
    template = _load_prompt("artikel.txt")
    prompt = template.replace("{judul}", judul).replace("{outline}", outline)
    artikel = _chat(prompt)

    # ── Self-check: expand kalau kurang kata ──────────────────
    attempts = 0
    while len(artikel.split()) < MIN_KATA and attempts < 3:
        attempts += 1
        jumlah = len(artikel.split())
        print(f"  ⚠️  Artikel hanya {jumlah} kata, expand otomatis (percobaan {attempts}/3)...")

        prompt_expand = (
            f"Artikel berikut masih terlalu pendek ({jumlah} kata). "
            f"Lanjutkan dan perluas setiap sub bab yang ada agar total keseluruhan "
            f"mencapai minimal 700 kata. Jangan tambah sub bab baru, cukup perluas isi "
            f"paragraf yang sudah ada. Jangan tulis ulang dari awal.\n\n"
            f"Artikel saat ini:\n{artikel}"
        )
        artikel = _chat(prompt_expand)

    return artikel
