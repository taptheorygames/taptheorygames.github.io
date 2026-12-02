# TapTheory Games Website

Official website for **TapTheory Games** — hosted free on GitHub Pages at **https://taptheorygames.github.io/**.

## How it works

The entire catalogue is driven from one file: [`data/games.json`](data/games.json).  
Running the zero-dependency Python builder regenerates the home page, all 20 game showcase pages, the press kit, `404.html`, and `sitemap.xml` — while leaving every existing `privacy/`, `support/`, `privacy.html`, `support.html`, and `app-ads.txt` file untouched.

```bash
python3 scripts/build.py
```

## Common 2-minute updates

### Flip a game from "In Apple Review" to "Out Now"
1. Open [`data/games.json`](data/games.json) and find the game entry.
2. Change `"status": "review"` to `"status": "live"`.
3. Add `"appStoreId": "<numeric Apple ID>"` and update `"releaseDate"` (e.g. `"December 2026"`).  
   *(App Store buttons automatically include campaign tracking `?pt=129796386&ct=website&mt=8`.)*
4. Run `python3 scripts/build.py`, commit, and push.

### Update the TikTok link after renaming
1. Open [`data/games.json`](data/games.json) → `studio.socials.tiktok.url`.
2. Update the URL to `https://www.tiktok.com/@taptheorygames`.
3. Run `python3 scripts/build.py`, commit, and push.

## Preserved App Store & AdMob URLs

Never move or delete these existing paths:
- `/app-ads.txt`
- `/privacy.html` and `/support.html`
- `/<game>/privacy/`, `/<game>/privacy.html`, `/<game>/support/`, `/<game>/support.html`
- `/assets/site.css` and per-game CSS files in `/assets/`
