#!/usr/bin/env python3
"""Ambil GitHub Achievements asli dari halaman profil.

Achievements tidak tersedia lewat API, jadi halaman publik
github.com/<user>?tab=achievements dibaca langsung. Artwork badge
diperkecil ke 128px lalu disimpan di assets/achievements/, daftarnya di
assets/achievements.json. Kalau gagal mengambil, data terakhir dipakai.
"""

import io
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "assets", "achievements")
DATA = os.path.join(ROOT, "assets", "achievements.json")
UA = {"User-Agent": "Mozilla/5.0 (profile-achievements)"}


def get(url, xhr=False):
    headers = dict(UA, **({"X-Requested-With": "XMLHttpRequest"} if xhr else {}))
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read()


def fetch(login):
    page = get(f"https://github.com/{login}?tab=achievements").decode()
    found = []
    for m in re.finditer(r'data-achievement-slug="([^"]+)"(.*?)</summary>', page, re.S):
        slug, card = m.group(1), m.group(2)
        img = re.search(r'<img src="([^"]+)"', card).group(1)
        name = re.search(r"<h3[^>]*>\s*([^<]+?)\s*</h3>", card).group(1)
        detail = get(f"https://github.com/users/{login}/achievements/{slug}/detail", xhr=True).decode()
        tier = re.search(r'tier-count="(\d+)"', detail)
        when = re.search(r'datetime="([0-9-]{10})', detail)
        found.append({"slug": slug, "name": name, "tier": int(tier.group(1)) if tier else 1,
                      "unlocked": when.group(1) if when else "", "image": img})
    if not found:
        raise RuntimeError("tidak ada achievement di halaman")
    return found


def save_badge(slug, url):
    from PIL import Image
    im = Image.open(io.BytesIO(get(url))).convert("RGBA")
    im.thumbnail((128, 128), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, slug + ".png"), optimize=True)


def main():
    login = sys.argv[1] if len(sys.argv) > 1 else "AtokTajuddin"
    try:
        items = fetch(login)
        for a in items:
            save_badge(a["slug"], a.pop("image"))
        items.sort(key=lambda a: a["unlocked"])
        with open(DATA, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=2)
        print("achievements:", ", ".join(f"{a['name']} x{a['tier']}" for a in items))
    except Exception as exc:  # noqa: BLE001
        if os.environ.get("GITHUB_ACTIONS"):
            raise
        print("gagal ambil achievements (%s), pakai data terakhir" % exc)
    return 0


if __name__ == "__main__":
    sys.exit(main())
