# TapTheory Games Website

Official website for **TapTheory Games** — hosted free on GitHub Pages at **https://taptheorygames.github.io/**.

## How it works

The catalogue is driven from [`data/games.json`](data/games.json).  
Running the zero-dependency Python builder regenerates the home page, all 20 game pages, the Studio Support Hub (`support.html`), Press Kit (`press/`), `404.html`, and `sitemap.xml` — while leaving `privacy.html`, `app-ads.txt`, and every per-game `/privacy/` and `/support/` page untouched.

```bash
python3 scripts/build.py
```

## What each game brings to the page

These fields in `data/games.json` are optional. `defaults()` in `scripts/build.py` fills them in, so a game added by the daily App Store sync still looks right.

- `moods`: which mood buttons show it (`calm`, `think`, `rage`, `mystery`, `hands`, `kid`)
- `tagline`, `rule`, `firstMinute`: how it feels, what you do, and the first three things that happen
- `start`: what's included before the one-time purchase
- `playsOn`: the devices, when a game runs on more than iPhone
- A gameplay loop at `assets/media/<slug>/play.mp4` (silent, 560 px wide, 30 fps) with its first frame at `play.webp`. It is picked up by itself

In `studio`, `homeOrder` sets the order of the deck and the wall, and `bands` picks the games with a playable taste.

## Social campaign attribution (`?src=`)

Profile links on Instagram, TikTok and YouTube point at the hub with a source tag:

- `https://taptheorygames.github.io/?src=instagram` → every App Store link uses `ct=instagram`
- `?src=tiktok` → `ct=tiktok`, `?src=youtube` → `ct=youtube`
- No tag, or an unknown one → `ct=website` (unchanged)

`assets/studio.js` (section 1) does this at page load, keeps the source in `sessionStorage` so game pages opened from the hub keep the same token, and adds `pt`/`ct` to the developer-page links. When a source tag is present the hub also shows a "From the videos" strip above the hero (One Job, Over Easy, Lighthouse Keeper, Escape the Manor, Fallwise; Fallwise goes first once 2.0 is on sale). To change those games or which one comes first, edit the `picks` list in section 5. Nothing here needs `scripts/build.py`.

## Game statuses in `data/games.json`

- `"live"`: in the deck, on the wall and in the press kit, with its App Store link
- `"pipeline"`: in a "Coming soon" row on the home page
- `"hidden"`: off the home page and sitemap, while its own page, privacy and support addresses keep working

## Common 2-minute updates

### Launch a game (move from Pipeline/Hidden to Live)
1. Open [`data/games.json`](data/games.json) and find the game.
2. Set `"status": "live"`, `"releaseDate": "Out Now"`, and `"appStoreId": "<numeric Apple ID>"`.
3. *(Optional)* Add a muted MP4 preview at `assets/media/<slug>/play.mp4` and QR SVG at `assets/media/<slug>/qr.svg`.
4. Run `python3 scripts/build.py`, commit, and push.

### Swap which 3 games appear in "In the Pipeline"
1. Set `"status": "pipeline"` on the 3 games you want to spotlight and `"status": "hidden"` on the rest.
2. Run `python3 scripts/build.py`, commit, and push.

### Update the TikTok link after renaming
1. Update `studio.socials.tiktok.url` in [`data/games.json`](data/games.json) to `https://www.tiktok.com/@taptheorygames`.
2. Run `python3 scripts/build.py`, commit, and push.
