# TapTheory Games Website

Official website for **TapTheory Games** — hosted free on GitHub Pages at **https://taptheorygames.github.io/**.

## How it works

The catalogue is driven from [`data/games.json`](data/games.json).  
Running the zero-dependency Python builder regenerates the home page, all 20 game pages, the Studio Support Hub (`support.html`), Press Kit (`press/`), `404.html`, and `sitemap.xml` — while leaving `privacy.html`, `app-ads.txt`, and every per-game `/privacy/` and `/support/` page untouched.

```bash
python3 scripts/build.py
```

## Social campaign attribution (`?src=`)

Profile links on Instagram, TikTok and YouTube point at the hub with a source tag:

- `https://taptheorygames.github.io/?src=instagram` → every App Store link uses `ct=instagram-web`
- `?src=tiktok` → `ct=tiktok-web`, `?src=youtube` → `ct=youtube-web`
- No tag, or an unknown one → `ct=website` (unchanged)

`assets/studio.js` (section 9) does this at page load, keeps the source in `sessionStorage` so game pages opened from the hub keep the same token, and adds `pt`/`ct` to the developer-page links. When a source tag is present the hub also shows a "start with these" strip above the hero (One Job, Fallwise, Over Easy, Lighthouse Keeper). To change those four games, edit the `picks` list in that section. Nothing here needs `scripts/build.py`.

## Game statuses in `data/games.json`

- `"live"` — Featured at the top of the home page with App Store link, looping gameplay preview, and desktop QR code.
- `"pipeline"` — Shown in the 3-card **In the Pipeline** spotlight on the home page.
- `"hidden"` — Kept off the public home page & sitemap until close to release, while keeping its direct `/<slug>/`, `/privacy/`, and `/support/` URLs active for store review.

## Common 2-minute updates

### Launch a game (move from Pipeline/Hidden to Live)
1. Open [`data/games.json`](data/games.json) and find the game.
2. Set `"status": "live"`, `"releaseDate": "Out Now"`, and `"appStoreId": "<numeric Apple ID>"`.
3. *(Optional)* Add a muted MP4 preview at `assets/media/<slug>/preview.mp4` and QR SVG at `assets/media/<slug>/qr.svg`.
4. Run `python3 scripts/build.py`, commit, and push.

### Swap which 3 games appear in "In the Pipeline"
1. Set `"status": "pipeline"` on the 3 games you want to spotlight and `"status": "hidden"` on the rest.
2. Run `python3 scripts/build.py`, commit, and push.

### Update the TikTok link after renaming
1. Update `studio.socials.tiktok.url` in [`data/games.json`](data/games.json) to `https://www.tiktok.com/@taptheorygames`.
2. Run `python3 scripts/build.py`, commit, and push.
