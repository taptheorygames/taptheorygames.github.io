#!/usr/bin/env python3
"""
TapTheory Games static site generator (v3)
Reads data/games.json and writes:
  index.html, <slug>/index.html for every game, support.html, press/index.html,
  404.html, sitemap.xml and robots.txt
It never touches privacy.html, app-ads.txt or the games' own privacy and support pages.

A game added by scripts/sync_appstore.py needs none of the newer fields (moods, rule, firstMinute,
start): defaults() fills them in. Put a gameplay loop at
assets/media/<slug>/play.mp4 with its first frame at play.webp and it is picked up by itself.

Usage: python3 scripts/build.py
"""

from __future__ import annotations

import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fresh(page: str) -> str:
    """Tag the style, script and gameplay loops with a short hash of their
    contents, so a returning visitor never sees a new page with old files."""
    def tag(m: re.Match) -> str:
        f = ROOT / m.group(1).lstrip("/")
        if not f.is_file():
            return m.group(0)
        return f"{m.group(1)}?v={hashlib.sha256(f.read_bytes()).hexdigest()[:8]}{m.group(2)}"
    return re.sub(r'(/assets/(?:studio\.(?:css|js)|media/[\w-]+/play\.(?:mp4|webp)))(["&])', tag, page)

DATA_PATH = ROOT / "data" / "games.json"

APPLE_SVG = (
    '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
    '<path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M15.96 6.33c.67-.81 1.12-1.94 1-3.08-.96.04-2.13.64-2.82 1.45-.61.7-.115 1.85-1 2.96 1.07.08 2.16-.52 2.82-1.33z"/>'
    "</svg>"
)

INSTAGRAM_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/>'
    "</svg>"
)

YOUTUBE_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="2.5" y="5" width="19" height="14" rx="4"/><polygon points="10,9 16,12 10,15" fill="currentColor" stroke="none"/>'
    "</svg>"
)

TIKTOK_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M9 12a4 4 0 1 0 4 4V4a5 5 0 0 0 5 5"/>'
    "</svg>"
)

MAIL_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 7l8.5 6 8.5-6"/>'
    "</svg>"
)

LOGO_SVG = (
    '<svg class="star" viewBox="0 0 64 64" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" '
    'd="M32 4L38.4 25.6L60 32L38.4 38.4L32 60L25.6 38.4L4 32L25.6 25.6ZM32 26.5A5.5 5.5 0 1 0 32 37.5A5.5 5.5 0 1 0 32 26.5Z"/></svg>'
)

THEME = "#121214"
MOOD_BY_CATEGORY = {"puzzles": "think", "rage": "rage", "mystery": "mystery", "kids": "kid"}


def e(val: object) -> str:
    return html.escape(str(val), quote=True)


def app_store_url(game: dict, studio: dict) -> str | None:
    app_id = game.get("appStoreId")
    if not app_id:
        return None
    pt = studio.get("appStoreProviderToken", "")
    if pt:
        return f"https://apps.apple.com/app/apple-store/id{app_id}?pt={pt}&ct=website&mt=8"
    return f"https://apps.apple.com/app/id{app_id}"


def size(src: str) -> str:
    """width and height attributes for one of our .webp files, so the page doesn't jump while it loads."""
    try:
        b = (ROOT / src.lstrip("/")).read_bytes()[:32]
    except OSError:
        return ""
    if b[12:16] == b"VP8 ":
        w, h = int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    elif b[12:16] == b"VP8L":
        n = int.from_bytes(b[21:25], "little")
        w, h = (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1
    elif b[12:16] == b"VP8X":
        w, h = int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
    else:
        return ""
    return f'width="{w}" height="{h}"'


def defaults(game: dict) -> dict:
    """Fill in everything the pages use, so a bare entry from the App Store sync still looks right."""
    g = dict(game)
    g.setdefault("moods", sorted({MOOD_BY_CATEGORY.get(c, "think") for c in g.get("categories", [])}) or ["think"])
    g.setdefault("rule", g["summary"])
    g.setdefault("firstMinute", [])
    g.setdefault("start", g.get("fairDealNote", ""))
    media = ROOT / "assets" / "media" / g["slug"]
    if (media / "play.mp4").exists():
        g["clip"] = f"/assets/media/{g['slug']}/play.mp4"
        g["poster"] = f"/assets/media/{g['slug']}/play.webp"
    else:
        shots = g.get("screenshots") or [{"src": g["icon"]}]
        g["clip"] = ""
        g["poster"] = shots[0]["src"]
    return g


def home_order(games: list[dict], studio: dict) -> list[dict]:
    order = {s: i for i, s in enumerate(studio.get("homeOrder", []))}
    live = [g for g in games if g["status"] == "live"]
    return sorted(live, key=lambda g: order.get(g["slug"], 999))


def store_button(g: dict, studio: dict, cls: str = "", label: str = "Get it on the App Store") -> str:
    url = app_store_url(g, studio)
    if not url:
        return ""
    return (
        f'<a class="btn {cls}" href="{e(url)}" target="_blank" rel="noopener" aria-label="{e(label)}: {e(g["title"])}">'
        f"{APPLE_SVG}<span>{e(label)}</span></a>"
    )


def qr(g: dict) -> str:
    if not g.get("qrCode"):
        return ""
    return (
        f'<div class="qr"><img src="{e(g["qrCode"])}" alt="QR code that opens {e(g["title"])} on the App Store" width="92" height="92" loading="lazy">'
        "<p>Point your iPhone camera here to open it on the App Store.</p></div>"
    )


def window(g: dict, eager: bool = False) -> str:
    """A short silent loop recorded from the real game, or a screenshot when there is no loop."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    if not g["clip"]:
        return f'<div class="win pic"><img src="{e(g["poster"])}" alt="{e(g["title"])} screenshot" {load}></div>'
    return (
        f'<div class="win"><video data-src="{e(g["clip"])}" muted loop playsinline preload="none" tabindex="-1" aria-hidden="true"></video>'
        f'<img class="still" src="{e(g["poster"])}" alt="{e(g["title"])} being played" {load}></div>'
    )


def tile(g: dict, studio: dict, big: bool = False) -> str:
    return f"""
    <article class="tile{' big' if big else ''}" data-moods="{e(' '.join(g['moods']))}">
      <a class="look" href="/{e(g['slug'])}/">{window(g)}<h3>{e(g['shortTitle'])}</h3></a>
      <p>{e(g['tagline'])}</p>{'<p class="start">' + e(g['start']) + '</p>' if big else ''}
      {store_button(g, studio, 'small', 'App Store') if g['status'] == 'live' else ''}
    </article>"""


def render_head(title: str, description: str, canonical_path: str, studio: dict, og_image: str = "/assets/media/og-card.jpg",
                json_ld: dict | None = None, preload: str = "") -> str:
    base = studio["url"].rstrip("/")
    canonical = base + canonical_path
    og = base + og_image if og_image.startswith("/") else og_image
    ld = f'\n<script type="application/ld+json">\n{json.dumps(json_ld, indent=2)}\n</script>' if json_ld else ""
    pre = f'\n<link rel="preload" as="image" href="{e(preload)}">' if preload else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(canonical)}">
<meta name="theme-color" content="{THEME}">
<meta property="og:site_name" content="{e(studio['name'])}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(og)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/bagel-fat-one.woff2" crossorigin>{pre}
<link rel="stylesheet" href="/assets/studio.css">{ld}
<script>document.documentElement.className="js"</script>
</head>"""


def render_header(studio: dict, active: str = "") -> str:
    def cur(name: str) -> str:
        return ' aria-current="page"' if active == name else ""

    return f"""<a class="skip" href="#main-content">Skip to content</a>
<header class="top">
  <a class="brand" href="/">{LOGO_SVG}<span>TapTheory Games</span></a>
  <nav aria-label="Main">
    <a href="/#live-games">Games</a>
    <a href="/support.html"{cur("support")}>Help</a>
  </nav>
</header>"""


def render_footer(studio: dict) -> str:
    soc = studio["socials"]
    return f"""<footer class="foot">
  <div class="wrap">
    <div class="follow">
      <h2>See the next one first</h2>
      <p>New games and new clips every week.</p>
      <p class="social">
        <a href="{e(soc['instagram']['url'])}" target="_blank" rel="noopener">{INSTAGRAM_SVG}<span>Instagram</span></a>
        <a href="{e(soc['youtube']['url'])}" target="_blank" rel="noopener">{YOUTUBE_SVG}<span>YouTube</span></a>
        <a href="{e(soc['tiktok']['url'])}" target="_blank" rel="noopener">{TIKTOK_SVG}<span>TikTok</span></a>
        <a href="mailto:{e(studio['email'])}">{MAIL_SVG}<span>Email</span></a>
      </p>
    </div>
    <nav aria-label="Footer">
      <a href="/">Home</a>
      <a href="/#live-games">All games</a>
      <a href="/#story">About the studio</a>
      <a href="/support.html">Help</a>
      <a href="/press/">Press kit</a>
      <a href="/privacy.html">Privacy</a>
      <a href="{e(studio['appStoreDeveloperUrl'])}" target="_blank" rel="noopener">App Store page</a>
    </nav>
    <p class="fine">© 2026 {e(studio['name'])}. <a href="mailto:{e(studio['email'])}">{e(studio['email'])}</a></p>
  </div>
</footer>
<script src="/assets/studio.js" defer></script>"""


# ---- Little tastes on the home page. They are made for the page, and each one says so. ----

TASTE_NOTE = '<p class="note">A small taste made for this page. The video shows the real game.</p>'


def _arrow(dx: int, dy: int, name: str, turn: int) -> str:
    return f'<button type="button" data-d="{dx},{dy}" aria-label="{name}"><i style="rotate:{turn}deg"></i></button>'


TASTES = {
    "fallwise": f"""
      <div class="taste" id="taste-fall">
        <h3>Get the crate to the bell</h3>
        <div class="room" aria-hidden="true"><i class="shelf"></i><i class="bell"></i><i class="crate"><b></b></i></div>
        <div class="pad" role="group" aria-label="Choose which way the crate falls">
          {_arrow(-1, -1, "Up and left", -45)}{_arrow(0, -1, "Up", 0)}{_arrow(1, -1, "Up and right", 45)}
          {_arrow(-1, 0, "Left", -90)}<span></span>{_arrow(1, 0, "Right", 90)}
          {_arrow(-1, 1, "Down and left", -135)}{_arrow(0, 1, "Down", 180)}{_arrow(1, 1, "Down and right", 135)}
        </div>
        <p class="say" role="status">Pick a direction. That way is down now.</p>
        {TASTE_NOTE}
      </div>""",
    "lighthouse-keeper": f"""
      <div class="taste" id="taste-light">
        <h3>Tap the mirrors to light the lamp</h3>
        <svg viewBox="0 0 360 300" role="group" aria-label="Three mirrors and a dark lighthouse">
          <path class="sea" d="M0 268q30-12 60 0t60 0 60 0 60 0 60 0 60 0v32H0z"/>
          <g class="house"><path fill="#fff3d6" d="M273 268l7-74h40l7 74z"/><path fill="#e2503f" d="M278 214l-2 20h48l-2-20zM275 246l-2 22h54l-2-22z"/><path fill="#101a40" d="M272 186h56v9h-56zM282 150l18-15 18 15z"/><rect class="lamp" x="285" y="150" width="30" height="36" rx="3"/></g>
          <path class="glow" d="M300 168L-30 40v256z"/>
          <path class="beam" d="M26 210"/>
          <circle cx="26" cy="210" r="13" fill="#ffd977"/><circle cx="26" cy="210" r="5" fill="#fff"/>
          <g class="mirrors"></g>
        </svg>
        <p class="say" role="status">The light comes in from the left.</p>
        {TASTE_NOTE}
      </div>""",
    "one-job": f"""
      <div class="taste" id="taste-job">
        <div class="paper">
          <p class="order" role="status">Tap the green button.</p>
          <div class="keys"></div>
        </div>
        {TASTE_NOTE}
      </div>""",
    "escape-the-manor": """
      <div class="taste" id="taste-manor">
        <h3>Take the candle and find three things</h3>
        <div class="dark">
          <img src="/assets/media/escape-the-manor/room.webp" alt="A painted study at night, with a portrait, a desk and an open drawer" width="880" height="880" loading="lazy">
          <i class="shade" aria-hidden="true"></i>
          <button type="button" data-n="The portrait" style="left:50%;top:25%" aria-label="Look at the portrait"></button>
          <button type="button" data-n="The letter" style="left:49%;top:66%" aria-label="Look at the letter"></button>
          <button type="button" data-n="The lock" style="left:50%;top:90%" aria-label="Look at the lock"></button>
        </div>
        <p class="say" role="status">Tap or drag to move the light.</p>
        <p class="note">A small taste made for this page, using a room from the game.</p>
      </div>""",
    "tapnetic": f"""
      <div class="taste" id="taste-magnet">
        <h3>Two taps to park the orb</h3>
        <div class="board"></div>
        <p class="say" role="status">Tap a magnet. It pulls whatever is in line with it.</p>
        {TASTE_NOTE}
      </div>""",
}


def band(g: dict, studio: dict, flip: bool) -> str:
    return f"""
  <section class="band{' flip' if flip else ''}" id="band-{e(g['slug'])}" aria-label="{e(g['title'])}">
    <div class="wrap">
      <div class="tell">
        <h2>{e(g['title'])}</h2>
        <p class="feel">{e(g['tagline'])}</p>
        <p>{e(g['summary'])}</p>
        <div class="act">{store_button(g, studio)}<a class="more" href="/{e(g['slug'])}/">More about it</a></div>
        <p class="start">{e(g['start'])}</p>
        {qr(g)}
      </div>
      {window(g)}
      {TASTES.get(g['slug'], '')}
    </div>
  </section>"""


def render_home(studio: dict, games: list[dict]) -> str:
    live = home_order(games, studio)
    by_slug = {g["slug"]: g for g in live}
    moods = [m for m in studio.get("moods", []) if any(m["id"] in g["moods"] for g in live)]
    first = live[0]
    bands = [by_slug[s] for s in studio.get("bands", []) if s in by_slug]
    soc = studio["socials"]

    org_ld = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": studio["name"],
        "url": studio["url"],
        "logo": studio["url"] + "/assets/favicon.svg",
        "email": studio["email"],
        "description": studio["subhead"],
        "sameAs": [soc["instagram"]["url"], soc["youtube"]["url"], soc["tiktok"]["url"], studio["appStoreDeveloperUrl"]],
    }
    deck = [
        {"slug": g["slug"], "name": g["title"], "feel": g["tagline"], "start": g["start"], "store": app_store_url(g, studio),
         "href": f"/{g['slug']}/", "moods": g["moods"], "clip": g["clip"], "poster": g["poster"],
         "icon": g["icon"], "qr": g.get("qrCode", "")}
        for g in live
    ]
    head = render_head(
        title="TapTheory Games: iPhone games for whatever mood you're in",
        description=f"{len(live)} small iPhone games. Pick how you feel, watch each one being played, and find the one you want.",
        canonical_path="/", studio=studio, json_ld=org_ld, preload=first["poster"],
    )
    pipeline = [g for g in games if g["status"] == "pipeline"]
    soon = f"""
  <section class="all" aria-label="Coming soon">
    <div class="wrap allhead"><h2>Coming soon</h2></div>
    <div class="wall four">{"".join(tile(g, studio) for g in pipeline)}</div>
  </section>
""" if pipeline else ""
    mood_btns = "".join(f'<button type="button" data-mood="{e(m["id"])}" aria-pressed="false">{e(m["label"])}</button>' for m in moods)
    filter_btns = "".join(f'<button type="button" data-filter="{e(m["id"])}" aria-pressed="false">{e(m["label"])}</button>' for m in moods)
    deck_json = json.dumps(deck, ensure_ascii=False).replace("</", "<\\/")

    return f"""{head}
<body class="home">
{render_header(studio, active="games")}

<main id="main-content">
  <section class="hero" aria-label="Find a game by mood">
    <div class="wrap">
      <div class="ask">
        <h1>What do you feel like playing?</h1>
        <div class="moods" role="group" aria-label="Pick a mood"><button type="button" data-mood="any" class="dice" aria-pressed="false">Surprise me</button>{mood_btns}</div>
      </div>
      <div class="deck" id="deck" role="group" aria-label="Games for your mood">
        <div class="cards">
          <div class="card c3" aria-hidden="true"></div>
          <div class="card c2" aria-hidden="true"></div>
          <div class="card c1">{window(first, eager=True)}</div>
        </div>
        <div class="turn">
          <button type="button" id="prev" aria-label="Previous game"><i style="rotate:-90deg"></i></button>
          <p id="count" aria-hidden="true"></p>
          <button type="button" id="next" aria-label="Next game"><i style="rotate:90deg"></i></button>
          <button type="button" class="hush" aria-pressed="false">Pause videos</button>
        </div>
      </div>
      <div class="pitch" id="pitch">
        <div class="who">
          <h2>{e(first['title'])}</h2>
          <p class="feel">{e(first['tagline'])}</p>
        </div>
        <div class="act">{store_button(first, studio)}<a class="more" href="/{e(first['slug'])}/">More about it</a></div>
        <p class="start">{e(first['start'])}</p>
        {qr(first)}
      </div>
    </div>
  </section>

  <aside class="droid" hidden>
    <div class="wrap">
      <p><strong>You're on Android, and these games are only on iPhone.</strong> You can still play the five little puzzles here, or send your pick to someone with an iPhone.</p>
      <button type="button" class="btn" data-share="{e(studio['url'])}/">Share the games</button>
    </div>
  </aside>

  <div class="intro wrap">
    <h2>Five to try with your thumb</h2>
    <p>Watch each one being played, then have a go right here.</p>
  </div>
{"".join(band(g, studio, i % 2 == 1) for i, g in enumerate(bands))}

  <section id="live-games" class="all" aria-label="All games">
    <div class="wrap allhead">
      <h2>All {len(live)} games, being played</h2>
      <div class="moods" role="group" aria-label="Show games by mood"><button type="button" data-filter="all" aria-pressed="true">Everything</button>{filter_btns}</div>
      <p class="tally" role="status"></p>
    </div>
    <div class="wall">{"".join(tile(g, studio, i == 0) for i, g in enumerate(live))}</div>
  </section>
{soon}
  <section id="story" class="story">
    <div class="wrap">
      <h2>One person makes all of these</h2>
      <div>
        <p>TapTheory Games is {e(studio['founder'])}, making small iPhone games in {e(studio['location'])}. Every game starts with one rule you can learn in a few seconds, and then the rule gets interesting.</p>
        <p>There's nothing to sign up for, and you can play offline on a flight, on a train or in a waiting room.</p>
        <p><a class="more" href="{e(studio['appStoreDeveloperUrl'])}" target="_blank" rel="noopener">See everything on the App Store</a></p>
      </div>
    </div>
  </section>
</main>

{render_footer(studio)}
<script type="application/json" id="games">{deck_json}</script>
</body>
</html>
"""


def render_game_page(g: dict, studio: dict, all_games: list[dict]) -> str:
    live = g["status"] == "live"
    path = f"/{g['slug']}/"
    og = g.get("heroImage") or g["screenshots"][0]["src"]
    store = app_store_url(g, studio) if live else None
    if store:
        cta = store_button(g, studio) + f'<button type="button" class="more" data-share="{e(studio["url"] + path)}">Share it</button>'
    else:
        cta = '<a class="btn" href="/#live-games"><span>See the games you can play now</span></a>'
    minute = ""
    if g["firstMinute"]:
        beats = "".join(f"<li>{e(b)}</li>" for b in g["firstMinute"])
        minute = f"""
  <section class="minute">
    <div class="wrap"><h2>Your first minute</h2><ol>{beats}</ol></div>
  </section>"""
    shots = "".join(
        f'<li><button type="button" data-shot="{e(s["src"])}"><img src="{e(s["src"])}" alt="{e(s["caption"])}" {size(s["src"])} loading="lazy"></button><p>{e(s["caption"])}</p></li>'
        for s in g["screenshots"]
    )
    facts = [
        ("Good for", ", ".join(m["label"].lower() for m in studio.get("moods", []) if m["id"] in g["moods"]).capitalize()),
        ("Kind of game", g["categoryLabel"]),
        ("Plays on", g.get("playsOn", "iPhone") if live else "Coming to iPhone"),
        ("Age rating", g["ageRating"]),
    ]
    facts_html = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in facts if b)
    mine = set(g["moods"])
    pool = [x for x in home_order(all_games, studio) if x["slug"] != g["slug"]]
    pool.sort(key=lambda x: -len(set(x["moods"]) & mine))
    ld = {
        "@context": "https://schema.org",
        "@type": "VideoGame",
        "name": g["title"],
        "description": g["summary"],
        "genre": g["categoryLabel"],
        "operatingSystem": "iOS",
        "applicationCategory": "Game",
        "publisher": {"@type": "Organization", "name": studio["name"], "url": studio["url"]},
        "image": studio["url"] + g["icon"],
        "url": studio["url"] + path,
    }
    if store:
        ld["downloadUrl"] = store
    head = render_head(
        title=f"{g['title']} · TapTheory Games", description=f"{g['tagline']} {g['start'] if live else g['summary']}",
        canonical_path=path, studio=studio, og_image=og, json_ld=ld, preload=g["poster"],
    )
    bar = ""
    if store:
        bar = f"""
<div class="bar"><img src="{e(g['icon'])}" alt="" width="44" height="44"><span>{e(g['shortTitle'])}</span>{store_button(g, studio, 'small', 'App Store')}</div>"""

    return f"""{head}
<body class="game">
{render_header(studio)}

<main id="main-content">
  <section class="hero solo">
    <div class="wrap">
      {window(g, eager=True)}
      <div class="pitch">
        <img class="icon" src="{e(g['icon'])}" alt="" width="76" height="76">
        <h1>{e(g['title'])}</h1>
        <p class="feel">{e(g['tagline'])}</p>
        <p>{e(g['rule'])}</p>
        <div class="act">{cta}</div>
        <p class="start">{e(g['start']) if live else 'Still being made.'}</p>
        {qr(g) if store else ''}
      </div>
    </div>
  </section>
  <aside class="droid" hidden>
    <div class="wrap"><p><strong>You're on Android, and this game is only on {'iPhone and iPad' if 'iPad' in g.get('playsOn', '') else 'iPhone'}.</strong> You can share it with someone who has one.</p></div>
  </aside>
{minute}
  <section class="shots" aria-label="Pictures from {e(g['title'])}">
    <ul tabindex="0" aria-label="Pictures, scroll sideways for more">{shots}</ul>
  </section>

  <section class="about">
    <div class="wrap">
      <div>
        <h2>What it's about</h2>
        {"".join(f"<p>{e(p)}</p>" for p in g['storyParagraphs'])}
        <ul>{"".join(f"<li>{e(h)}</li>" for h in g['highlights'])}</ul>
      </div>
      <div class="know">
        <h2>Good to know</h2>
        <p>{e(g['fairDealNote'])}</p>
        <dl>{facts_html}</dl>
        <p class="links"><a href="{e(g['supportPath'])}">Help with this game</a><a href="{e(g['privacyPath'])}">Privacy</a><a href="mailto:{e(studio['email'])}?subject={e(g['title'] + ' help')}">Email us</a></p>
      </div>
    </div>
  </section>

  <section class="all" aria-label="More games">
    <div class="wrap allhead"><h2>If this isn't the one</h2></div>
    <div class="wall four">{"".join(tile(r, studio) for r in pool[:4])}</div>
  </section>
</main>
{bar}
{render_footer(studio)}
</body>
</html>
"""


def render_support_hub(studio: dict, games: list[dict]) -> str:
    """Help page. Keeps every Lighthouse Keeper answer word for word."""
    rows = []
    for g in home_order(games, studio):
        href = "#lighthouse-faq" if g["slug"] == "lighthouse-keeper" else g["supportPath"]
        rows.append(f'<a href="{e(href)}"><img src="{e(g["icon"])}" alt="" width="52" height="52" loading="lazy"><span>{e(g["title"])}</span></a>')
    head = render_head(
        title="Help · TapTheory Games",
        description="Help for every TapTheory game: common questions, restoring a purchase, and how to reach us.",
        canonical_path="/support.html", studio=studio,
    )
    return f"""{head}
<body class="plain">
{render_header(studio, active="support")}

<main id="main-content">
  <section class="wrap lead">
    <h1>How can we help?</h1>
    <p>If you're stuck on a level or something looks broken, email <a href="mailto:{e(studio['email'])}">{e(studio['email'])}</a> with your phone model and what happened, and we'll reply as soon as we can.</p>
    <div class="act"><a class="btn" href="mailto:{e(studio['email'])}?subject=TapTheory%20Games%20Support">{MAIL_SVG}<span>Email us</span></a><a class="more" href="/privacy.html">Privacy policy</a></div>
  </section>

  <section class="wrap">
    <h2>Pick your game</h2>
    <div class="picks">{"".join(rows)}</div>
  </section>

  <section id="lighthouse-faq" class="faq">
    <div class="wrap">
      <h2>Lighthouse Keeper: Mystery</h2>
      <p><a class="more" href="/lighthouse-keeper/">About the game</a></p>
      <div class="faq-list">
        <div class="faq-item">
          <h3>I'm stuck on a puzzle</h3>
          <p>Tap <strong>Hint</strong> to see one piece to turn. Hints cost one lamp oil. You earn oil by finishing new puzzles, keeping the Night Watch, and from some achievements. You can also watch a short advert for +2 oil (with the full story, you get it without the advert, 3 times a day).</p>
        </div>
        <div class="faq-item">
          <h3>A gate has shut and I can't finish</h3>
          <p>In Chapter 5, lighting lamps in the wrong order can shut a gate for good. Tap <strong>Undo</strong> or <strong>Reset</strong> to try another order. Hints are free while you're shut out.</p>
        </div>
        <div class="faq-item">
          <h3>How does the tide work?</h3>
          <p>In Chapter 4, every move moves the tide. Mirrors with wave marks go under water, and light passes straight over them. Tap <strong>Wait</strong> to let the tide move without turning anything.</p>
        </div>
        <div class="faq-item">
          <h3>Will I lose my progress?</h3>
          <p>Progress is saved on your device. It stays when you close or update the game, but it is deleted if you uninstall the app or use Settings → Reset all progress. From version 2.0, a copy is also kept in your own iCloud, so the game can offer to bring it back.</p>
        </div>
        <div class="faq-item">
          <h3>How do I unlock the other chapters?</h3>
          <p>Chapters 1–3 and the Night Watch are free, and in version 2.0 the first three puzzles of Chapter 4 too. Tap a locked chapter on the map to see the one-time purchase "The full story". It opens every other chapter (4–12 in version 2.0, 4–10 in version 1.0) and the Lantern Trials, and gives advert rewards without adverts. No subscription. If you already own it, the new chapters of 2.0 are yours.</p>
        </div>
        <div class="faq-item">
          <h3>I bought the full story but it's locked again</h3>
          <p>On a new phone or after reinstalling, tap <strong>Restore purchase</strong> (in Settings, in the Keeper's Shop, or on the unlock card) while signed in with the same Apple Account. Refunds are handled by Apple at <a href="https://reportaproblem.apple.com" target="_blank" rel="noopener">reportaproblem.apple.com</a>.</p>
        </div>
        <div class="faq-item">
          <h3>Can I change my advert choices?</h3>
          <p>Yes: Settings → Privacy &amp; adverts. See our <a href="/privacy.html">Privacy Policy</a> for details.</p>
        </div>
        <div class="faq-item">
          <h3>Daily reminders</h3>
          <p>Turn them on or off in Settings → Daily reminder, or in your phone's notification settings.</p>
        </div>
      </div>
    </div>
  </section>
</main>

{render_footer(studio)}
</body>
</html>
"""


def render_press_page(studio: dict, games: list[dict]) -> str:
    live = home_order(games, studio)
    pipeline = [g for g in games if g["status"] == "pipeline"]
    items = []
    for g in live:
        clip = f'<a href="{e(g["clip"])}" download>Gameplay clip</a>' if g["clip"] else ""
        items.append(f"""
      <li><img src="{e(g['icon'])}" alt="" width="84" height="84" loading="lazy">
        <div><h3>{e(g['title'])}</h3><p>{e(g['tagline'])}</p>
        <p class="links"><a href="{e(g.get('pressIcon') or g['icon'])}" download>Icon</a>{clip}<a href="/{e(g['slug'])}/">Pictures</a><a href="{e(app_store_url(g, studio))}" target="_blank" rel="noopener">App Store</a></p></div></li>""")
    soon = f"<p><strong>Coming soon:</strong> {e(', '.join(g['title'] for g in pipeline))}.</p>" if pipeline else ""
    head = render_head(
        title="Press kit · TapTheory Games",
        description="Facts, icons, gameplay clips and pictures for anyone covering TapTheory Games.",
        canonical_path="/press/", studio=studio,
    )
    return f"""{head}
<body class="plain">
{render_header(studio, active="press")}

<main id="main-content">
  <section class="wrap lead">
    <h1>Press kit</h1>
    <p>Everything you need to write about or film a TapTheory game. You're welcome to use the icons, pictures and clips in articles, reviews and videos.</p>
    <div class="act"><a class="btn" href="mailto:{e(studio['email'])}?subject=Press%20question">{MAIL_SVG}<span>Ask us something</span></a><a class="more" href="/assets/media/og-card.jpg" download>Studio picture</a></div>
  </section>

  <section class="about">
    <div class="wrap">
      <div>
        <h2>In short</h2>
        <p>TapTheory Games makes small iPhone games built around one rule you can learn in a few seconds. {len(live)} are out now.</p>
        <p>It's one developer, {e(studio['founder'])}, working in {e(studio['location'])}.</p>
        {soon}
      </div>
      <div class="know">
        <h2>Facts</h2>
        <dl>
          <div><dt>Studio</dt><dd>{e(studio['name'])}</dd></div>
          <div><dt>Founder</dt><dd>{e(studio['founder'])} ({e(studio['sellerName'])})</dd></div>
          <div><dt>Based in</dt><dd>{e(studio['location'])}, UAE</dd></div>
          <div><dt>Plays on</dt><dd>iPhone</dd></div>
          <div><dt>Contact</dt><dd><a href="mailto:{e(studio['email'])}">{e(studio['email'])}</a></dd></div>
        </dl>
      </div>
    </div>
  </section>

  <section class="wrap kit">
    <h2>The games</h2>
    <ul>{"".join(items)}</ul>
  </section>
</main>

{render_footer(studio)}
</body>
</html>
"""


def render_404(studio: dict, games: list[dict]) -> str:
    head = render_head(title="Page not found · TapTheory Games", description="That page isn't here. The games are.", canonical_path="/404.html", studio=studio)
    return f"""{head}
<body class="plain">
{render_header(studio)}
<main id="main-content">
  <section class="wrap lead">
    <h1>That page isn't here</h1>
    <p>The games are, though. Here are four to start with.</p>
    <div class="act"><a class="btn" href="/"><span>Go to the front page</span></a></div>
  </section>
  <div class="wall four">{"".join(tile(g, studio) for g in home_order(games, studio)[:4])}</div>
</main>
{render_footer(studio)}
</body>
</html>
"""


def render_sitemap(studio: dict, games: list[dict]) -> str:
    base = studio["url"].rstrip("/")
    today = date.today().isoformat()
    urls = [
        f"{base}/",
        f"{base}/press/",
        f"{base}/support.html",
        f"{base}/privacy.html",
    ]
    for g in games:
        if g["status"] in ("live", "pipeline"):
            urls.append(f"{base}/{g['slug']}/")
    items = "\n".join(
        f"  <url><loc>{e(u)}</loc><lastmod>{today}</lastmod></url>" for u in urls
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{items}
</urlset>
"""


def main() -> None:
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    studio = payload["studio"]
    games = [defaults(g) for g in payload["games"]]

    (ROOT / "index.html").write_text(fresh(render_home(studio, games)), encoding="utf-8")
    for g in games:
        d = ROOT / g["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(fresh(render_game_page(g, studio, games)), encoding="utf-8")
    (ROOT / "support.html").write_text(fresh(render_support_hub(studio, games)), encoding="utf-8")
    (ROOT / "press").mkdir(exist_ok=True)
    (ROOT / "press" / "index.html").write_text(fresh(render_press_page(studio, games)), encoding="utf-8")
    (ROOT / "404.html").write_text(fresh(render_404(studio, games)), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(render_sitemap(studio, games), encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {studio['url'].rstrip('/')}/sitemap.xml\n", encoding="utf-8"
    )
    print(f"Built the home page, {len(games)} game pages, support, press, 404, sitemap and robots")


if __name__ == "__main__":
    main()
