#!/usr/bin/env python3
"""
TapTheory Games — Daily App Store Sync
Queries Apple's public iTunes Lookup API for Alexander Jacobs (developer ID 6834683095):
  1. Marks any matching game in data/games.json as "live" once it appears on the App Store.
  2. Automatically adds any brand-new App Store release not yet in data/games.json
     using Apple's official title, description, icon, screenshots, and age rating.
  3. Generates QR SVGs (assets/media/<slug>/qr.svg) and rebuilds the static site via build.py.

Idempotent: if no new games or missing assets are detected, it exits with zero changes.
"""

from __future__ import annotations

import io
import json
import re
import subprocess
import urllib.request
from pathlib import Path

from PIL import Image, ImageOps

try:
    import qrcode
except ImportError:
    qrcode = None

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "games.json"
MEDIA_DIR = ROOT / "assets" / "media"
DEVELOPER_ID = "6834683095"
LOOKUP_URL = f"https://itunes.apple.com/lookup?id={DEVELOPER_ID}&entity=software"


def norm_title(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"^the\s+", "", s)
    s = re.sub(r"[^a-z0-9]+", "", s)
    return s


def slugify(s: str) -> str:
    base = s.split(":", 1)[0].strip() if len(s) > 22 and ":" in s else s
    slug = re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")
    return slug or "new-game"


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "TapTheorySiteSync/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_image(url: str) -> Image.Image:
    req = urllib.request.Request(url, headers={"User-Agent": "TapTheorySiteSync/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return Image.open(io.BytesIO(r.read()))


def save_webp(img: Image.Image, out_path: Path, max_w: int, max_h: int = 1400, square: bool = False) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = ImageOps.exif_transpose(img)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")
    if square:
        w, h = img.size
        s = min(w, h)
        img = img.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2))
        img = img.resize((max_w, max_w), Image.Resampling.LANCZOS)
    else:
        img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    img.save(out_path, "WEBP", quality=84, method=6)


def write_qr_svg(url: str, out_path: Path, slug: str) -> bool:
    if qrcode is None:
        return False
    out_path.parent.mkdir(parents=True, exist_ok=True)
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=1, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    m = qr.get_matrix()
    n = len(m)
    rects = [f"M{x},{y}h1v1h-1z" for y, row in enumerate(m) for x, cell in enumerate(row) if cell]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" '
        f'shape-rendering="crispEdges" role="img" aria-label="App Store QR code for {slug}">'
        f'<rect width="{n}" height="{n}" fill="#f5ebd6"/>'
        f'<path d="{" ".join(rects)}" fill="#060b16"/>'
        f"</svg>"
    )
    out_path.write_text(svg, encoding="utf-8")
    return True


def infer_category(item: dict) -> tuple[list[str], str]:
    text = f"{item.get('trackName', '')} {item.get('description', '')} {' '.join(item.get('genres', []))}".lower()
    if "kids" in text or "children" in text or "little hands" in text or "dragon" in text:
        return ["kids"], "For Kids"
    if any(k in text for k in ("mystery", "detective", "suspect", "manor", "case ", "witness", "thriller")):
        return ["mystery"], "Story & Mystery"
    if any(k in text for k in ("rage", "troll", "teacher", "never lift", "splat", "arcade")):
        return ["rage"], "Rage & Arcade"
    return ["puzzles"], "Calm Puzzle"


def ensure_assets_for_app(slug: str, item: dict, store_url: str, game_entry: dict) -> bool:
    changed = False
    out_dir = MEDIA_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    icon_webp = out_dir / "icon.webp"
    icon_png = out_dir / "icon-512.png"
    if (not icon_webp.exists() or not icon_png.exists()) and item.get("artworkUrl512"):
        im = fetch_image(item["artworkUrl512"])
        if not icon_webp.exists():
            save_webp(im.copy(), icon_webp, 256, square=True)
            changed = True
        if not icon_png.exists():
            im.resize((512, 512), Image.Resampling.LANCZOS).save(icon_png, "PNG", optimize=True)
            changed = True
        game_entry["icon"] = f"/assets/media/{slug}/icon.webp"
        game_entry["pressIcon"] = f"/assets/media/{slug}/icon-512.png"

    qr_path = out_dir / "qr.svg"
    if not qr_path.exists() and write_qr_svg(store_url, qr_path, slug):
        game_entry["qrCode"] = f"/assets/media/{slug}/qr.svg"
        changed = True
    elif qr_path.exists() and not game_entry.get("qrCode"):
        game_entry["qrCode"] = f"/assets/media/{slug}/qr.svg"
        changed = True

    if not game_entry.get("screenshots"):
        shots = []
        for idx, shot_url in enumerate(item.get("screenshotUrls", [])[:6], start=1):
            hi_url = shot_url.rsplit("/", 1)[0] + "/750x0w.jpg"
            try:
                s_img = fetch_image(hi_url)
            except Exception:
                s_img = fetch_image(shot_url)
            save_webp(s_img, out_dir / f"shot-{idx}.webp", 640, 1280)
            shots.append({"src": f"/assets/media/{slug}/shot-{idx}.webp", "caption": f"Gameplay {idx}"})
        if shots:
            game_entry["screenshots"] = shots
            changed = True

    return changed


def build_new_entry(slug: str, item: dict) -> dict:
    title = item.get("trackName", slug.replace("-", " ").title())
    short_title = title.split(":", 1)[0].strip() if ":" in title else title
    desc = (item.get("description") or "").strip()
    raw_paras = [p.strip() for p in re.split(r"\n\s*\n", desc) if p.strip() and not p.strip().startswith("•")]
    bullets = [line.lstrip("•-* ").strip() for line in desc.splitlines() if line.strip().startswith(("•", "- "))]
    first_para = raw_paras[0] if raw_paras else desc[:180]
    first_sentence = re.split(r"(?<=[.!?])\s+", first_para)[0].strip()
    cats, cat_label = infer_category(item)
    price = item.get("formattedPrice") or "Free"
    price_summary = "Free to start" if price.lower() == "free" else f"{price} · Mobile"

    return {
        "slug": slug,
        "title": title,
        "shortTitle": short_title,
        "tagline": first_sentence[:140],
        "status": "live",
        "categories": cats,
        "categoryLabel": cat_label,
        "appStoreId": str(item["trackId"]),
        "releaseDate": "Out Now",
        "ageRating": item.get("contentAdvisoryRating") or "4+",
        "priceSummary": price_summary,
        "craftStats": ["Mobile", "Offline friendly"],
        "accent": "#f0be5b",
        "summary": first_para[:260],
        "storyParagraphs": raw_paras[:3] if raw_paras else [desc[:400]],
        "highlights": bullets[:4] if bullets else ["Handcrafted mobile game by TapTheory Games", "Built to play anywhere"],
        "pills": ["Free to start" if price.lower() == "free" else price, "Plays offline"],
        "fairDealNote": "Designed to respect your time with intuitive controls and offline-friendly play.",
        "privacyPath": "/privacy.html",
        "supportPath": "/support.html",
        "icon": f"/assets/media/{slug}/icon.webp",
        "pressIcon": f"/assets/media/{slug}/icon-512.png",
        "qrCode": f"/assets/media/{slug}/qr.svg",
        "screenshots": [],
    }


def main() -> None:
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    studio = payload["studio"]
    games = payload["games"]
    pt = studio.get("appStoreProviderToken", "129796386")

    data = fetch_json(LOOKUP_URL)
    apps = [x for x in data.get("results", []) if x.get("wrapperType") == "software"]
    print(f"Fetched {len(apps)} live apps from Apple iTunes API")

    # Build lookup indexes for existing entries
    by_id = {str(g.get("appStoreId")): g for g in games if g.get("appStoreId")}
    by_norm = {}
    for g in games:
        by_norm[norm_title(g["title"])] = g
        by_norm[norm_title(g["shortTitle"])] = g
        by_norm[norm_title(g["slug"].replace("-", " "))] = g

    changed = False
    for item in apps:
        tid = str(item["trackId"])
        tname = item.get("trackName", "")
        store_url = f"https://apps.apple.com/app/apple-store/id{tid}?pt={pt}&ct=website&mt=8"

        match = by_id.get(tid) or by_norm.get(norm_title(tname)) or by_norm.get(norm_title(tname.split(":", 1)[0]))
        if match:
            if match.get("status") != "live":
                print(f"Promoting to LIVE: {match['title']} (id={tid})")
                match["status"] = "live"
                match["releaseDate"] = "Out Now"
                changed = True
            if str(match.get("appStoreId", "")) != tid:
                match["appStoreId"] = tid
                changed = True
            if ensure_assets_for_app(match["slug"], item, store_url, match):
                changed = True
        else:
            base_slug = slugify(tname)
            slug = base_slug
            existing_slugs = {g["slug"] for g in games}
            n = 2
            while slug in existing_slugs:
                slug = f"{base_slug}-{n}"
                n += 1
            print(f"Adding BRAND-NEW live game: {tname} -> /{slug}/ (id={tid})")
            entry = build_new_entry(slug, item)
            ensure_assets_for_app(slug, item, store_url, entry)
            games.append(entry)
            changed = True

    if changed:
        DATA_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        subprocess.run(["python3", str(ROOT / "scripts" / "build.py")], check=True)
        print("Updated data/games.json and rebuilt website!")
    else:
        print("Already in sync with App Store. No changes needed.")


if __name__ == "__main__":
    main()
