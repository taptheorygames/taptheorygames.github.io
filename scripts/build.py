#!/usr/bin/env python3
"""
TapTheory Games — Static Site Generator (v2)
Reads data/games.json and generates:
  - index.html (studio home page: 3 Live + 3 In the Pipeline, Genre browsing, looping video previews, desktop QR)
  - <slug>/index.html (all 20 game showcase pages; never touches privacy/support subpages)
  - support.html (Studio Support Hub + complete Lighthouse Keeper FAQ)
  - press/index.html (Press & Creator Kit)
  - 404.html, sitemap.xml, robots.txt

Usage:
  python3 scripts/build.py
"""

from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "games.json"

APPLE_SVG = (
    '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
    '<path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M15.96 6.33c.67-.81 1.12-1.94 1-3.08-.96.04-2.13.64-2.82 1.45-.61.7-.115 1.85-1 2.96 1.07.08 2.16-.52 2.82-1.33z"/>'
    "</svg>"
)

QR_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/>'
    '<path d="M14 14h3v3h-3zM20 14v3h-1M14 20h3M20 20h1"/>'
    "</svg>"
)

ARROW_RIGHT_SVG = (
    '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4.5 10h11M11 5.5L15.5 10 11 14.5"/>'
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

MENU_SVG = (
    '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true">'
    '<path d="M4 7h16M4 12h16M4 17h16"/>'
    "</svg>"
)

EMBLEM_SVG = (
    '<svg class="brand-emblem" viewBox="0 0 64 64" fill="none" aria-hidden="true">'
    '<rect width="64" height="64" rx="16" fill="#0d1527"/>'
    '<rect x="1.5" y="1.5" width="61" height="61" rx="14.5" stroke="#f0be5b" stroke-opacity="0.38" stroke-width="1.5"/>'
    '<circle cx="32" cy="32" r="19" stroke="#f0be5b" stroke-opacity="0.28" stroke-width="1.25"/>'
    '<path d="M32 10L36.2 27.8L54 32L36.2 36.2L32 54L27.8 36.2L10 32L27.8 27.8L32 10Z" fill="#f0be5b"/>'
    '<circle cx="32" cy="32" r="4.2" fill="#0d1527"/>'
    "</svg>"
)


# Set in main(): when no game is "pipeline", the Coming Soon section and its links are left out.
HAS_PIPELINE = True


def e(val: str) -> str:
    return html.escape(str(val), quote=True)


def app_store_url(game: dict, studio: dict) -> str | None:
    app_id = game.get("appStoreId")
    if not app_id:
        return None
    pt = studio.get("appStoreProviderToken", "")
    if pt:
        return f"https://apps.apple.com/app/apple-store/id{app_id}?pt={pt}&ct=website&mt=8"
    return f"https://apps.apple.com/app/id{app_id}"


def status_badge(game: dict) -> str:
    st = game["status"]
    if st == "live":
        return '<span class="status-tag status-live">Out Now</span>'
    if st == "pipeline":
        return '<span class="status-tag status-pipeline">Coming Soon</span>'
    return '<span class="status-tag status-upcoming">Coming Soon</span>'


def render_head(
    title: str,
    description: str,
    canonical_path: str,
    studio: dict,
    og_image: str = "/assets/media/og-card.jpg",
    json_ld: dict | None = None,
) -> str:
    base = studio["url"].rstrip("/")
    canonical = base + canonical_path
    og_img_abs = base + og_image if og_image.startswith("/") else og_image
    ld_block = ""
    if json_ld:
        ld_block = f'\n<script type="application/ld+json">\n{json.dumps(json_ld, indent=2)}\n</script>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(canonical)}">
<meta name="theme-color" content="#060b16">
<meta property="og:site_name" content="{e(studio['name'])}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(og_img_abs)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{e(og_img_abs)}">
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400..600;1,9..144,400&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/studio.css">{ld_block}
</head>"""


def render_header(studio: dict, active: str = "") -> str:
    coming_soon_nav = '      <a href="/#pipeline">Coming Soon</a>\n' if HAS_PIPELINE else ""
    return f"""<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header">
  <div class="container nav-inner">
    <a class="brand-mark" href="/" aria-label="TapTheory Games home">
      {EMBLEM_SVG}
      <span class="brand-wordmark">
        <span class="brand-title">TapTheory</span>
        <span class="brand-sub">Games</span>
      </span>
    </a>
    <button id="nav-toggle" class="nav-toggle" type="button" aria-label="Toggle navigation" aria-expanded="false" aria-controls="nav-links">
      {MENU_SVG}
    </button>
    <nav id="nav-links" class="nav-links" aria-label="Primary">
      <a href="/#live-games"{' aria-current="page"' if active == 'games' else ''}>Out Now</a>
{coming_soon_nav}      <a href="/#story">Our Story</a>
      <a href="/press/"{' aria-current="page"' if active == 'press' else ''}>Press Kit</a>
      <a href="/support.html"{' aria-current="page"' if active == 'support' else ''}>Support</a>
      <a class="nav-cta" href="{e(studio['appStoreDeveloperUrl'])}" target="_blank" rel="noopener">
        {APPLE_SVG}
        <span>App Store</span>
      </a>
    </nav>
  </div>
</header>"""


def render_footer(studio: dict) -> str:
    coming_soon_foot = '        <a href="/#pipeline">Coming Soon</a>\n' if HAS_PIPELINE else ""
    soc = studio["socials"]
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <a class="brand-mark" href="/" aria-label="TapTheory Games home">
        {EMBLEM_SVG}
        <span class="brand-wordmark">
          <span class="brand-title">TapTheory</span>
          <span class="brand-sub">just 5 minutes</span>
        </span>
      </a>
      <div class="footer-links" aria-label="Footer navigation">
        <a href="/#live-games">Out Now</a>
{coming_soon_foot}        <a href="/#story">Our Story</a>
        <a href="/press/">Press Kit</a>
        <a href="/support.html">Support</a>
        <a href="/privacy.html">Privacy Policy</a>
        <a href="{e(soc['instagram']['url'])}" target="_blank" rel="noopener">Instagram</a>
        <a href="{e(soc['youtube']['url'])}" target="_blank" rel="noopener">YouTube</a>
        <!-- TikTok: currently @showmesomewhereclips — update to @taptheorygames after ~20 Dec 2026 rename -->
        <a href="{e(soc['tiktok']['url'])}" target="_blank" rel="noopener">TikTok</a>
      </div>
    </div>
    <div class="footer-bottom">
      <span>{e(studio.get('footerSignoff', 'new games and videos every week. see you at 2am.'))}</span>
      <span>© 2026 {e(studio['name'])} · <a href="mailto:{e(studio['email'])}">{e(studio['email'])}</a></span>
    </div>
  </div>
</footer>
<script src="/assets/studio.js" defer></script>"""


def render_home(studio: dict, categories: list[dict], games: list[dict]) -> str:
    live = [g for g in games if g["status"] == "live"]
    pipeline = [g for g in games if g["status"] == "pipeline"]
    public_games = live + pipeline

    # Hero interactive stage slides with real looping gameplay videos (up to 3 featured)
    hero_live = [g for g in live if g.get("featured")][:3] or live[:3]
    stage_slides = []
    stage_tabs = []
    for idx, g in enumerate(hero_live):
        active_cls = " is-active" if idx == 0 else ""
        poster = g["screenshots"][0]["src"]
        vid = g.get("video")
        store_link = app_store_url(g, studio)
        qr = g.get("qrCode")
        media_el = (
            f'<video data-loop-preview autoplay muted loop playsinline preload="metadata" poster="{e(poster)}" aria-label="{e(g["title"])} gameplay preview">'
            f'<source src="{e(vid)}" type="video/mp4">'
            f"</video>"
            f'<span class="video-badge">Gameplay</span>'
            if vid
            else f'<img src="{e(poster)}" alt="{e(g["title"])} gameplay screenshot">'
        )
        qr_btn = (
            f'<button type="button" class="btn btn-ghost btn-sm desktop-only" data-qr-src="{e(qr)}" data-qr-title="{e(g["title"])}">'
            f'{QR_SVG}<span>QR</span></button>'
            if qr
            else ""
        )
        stage_slides.append(f"""
          <div class="stage-slide{active_cls}">
            <div class="stage-phone">
              {media_el}
            </div>
            <div class="stage-meta">
              <span class="status-tag status-live">Out Now · iOS</span>
              <div class="stage-head">
                <img class="app-icon app-icon-sm" src="{e(g['icon'])}" alt="{e(g['title'])} icon" width="46" height="46">
                <h2>{e(g['title'])}</h2>
              </div>
              <p class="stage-tagline">{e(g['tagline'])}</p>
              <p class="stage-price">{e(g['priceSummary'])}</p>
              <div class="stage-cta-row">
                <a class="btn btn-primary btn-sm" href="{e(store_link)}" target="_blank" rel="noopener">
                  {APPLE_SVG}
                  <span>App Store</span>
                </a>
                <a class="btn btn-secondary btn-sm" href="/{e(g['slug'])}/">
                  <span>Details</span>
                </a>
                {qr_btn}
              </div>
            </div>
          </div>""")

        stage_tabs.append(f"""
          <button type="button" class="stage-tab{active_cls}" role="tab" aria-selected="{'true' if idx == 0 else 'false'}" id="stage-tab-{e(g['slug'])}">
            <img src="{e(g['icon'])}" alt="" width="36" height="36">
            <span class="stage-tab-text">
              <span class="stage-tab-title">{e(g['shortTitle'])}</span>
              <span class="stage-tab-cat">{e(g['categoryLabel'])}</span>
            </span>
          </button>""")

    # Category Browse Cards (All + 4 distinct genres)
    genre_cards = [
        f"""
        <button type="button" class="genre-card is-active" data-genre="all" aria-pressed="true">
          <div class="genre-card-top">
            <span class="genre-name">All Games</span>
            <span class="genre-count">{len(public_games)}</span>
          </div>
          <span class="genre-blurb">Every live release &amp; upcoming spotlight</span>
        </button>"""
    ]
    for cat in categories:
        count = sum(1 for g in public_games if cat["id"] in g["categories"])
        genre_cards.append(f"""
        <button type="button" class="genre-card" data-genre="{e(cat['id'])}" aria-pressed="false">
          <div class="genre-card-top">
            <span class="genre-name">{e(cat['label'])}</span>
            <span class="genre-count">{count}</span>
          </div>
          <span class="genre-blurb">{e(cat['blurb'])}</span>
        </button>""")

    # Section 1: Flagship Lead Card (Lighthouse Keeper) + Twin Cards (Runefall & One Job)
    lead = live[0]
    lead_store = app_store_url(lead, studio)
    lead_pills = "".join(f'<span class="pill">{e(p)}</span>' for p in lead["pills"])
    lead_stats = "".join(f"<span>{e(s)}</span>" for s in lead.get("craftStats", []))
    lead_cats = ",".join(lead["categories"])
    lead_qr = (
        f'<button type="button" class="btn btn-ghost btn-sm desktop-only" data-qr-src="{e(lead["qrCode"])}" data-qr-title="{e(lead["title"])}">'
        f'{QR_SVG}<span>Scan QR</span></button>'
        if lead.get("qrCode")
        else ""
    )
    lead_bg = lead.get("heroImage") or lead["screenshots"][0]["src"]
    if lead.get("video"):
        lead_phone_media = f"""
            <video data-loop-preview autoplay muted loop playsinline preload="metadata" poster="{e(lead['screenshots'][1]['src'])}" aria-label="{e(lead['title'])} gameplay clip">
              <source src="{e(lead['video'])}" type="video/mp4">
            </video>
            <span class="video-badge">Gameplay</span>"""
    else:
        lead_phone_media = f"""
            <img src="{e(lead['screenshots'][1]['src'])}" alt="{e(lead['screenshots'][1]['caption'])}" loading="lazy" style="width:100%;height:100%;object-fit:cover">"""

    flagship_html = f"""
      <article class="flagship-card reveal" data-categories="{e(lead_cats)}">
        <div class="flagship-media">
          <img class="flagship-media-bg" src="{e(lead_bg)}" alt="{e(lead['title'])}" loading="lazy">
          <div class="flagship-media-fade"></div>
          <div class="flagship-video-phone">
            {lead_phone_media}
          </div>
        </div>
        <div class="flagship-body">
          <span class="status-tag status-live">Flagship · Out Now</span>
          <div class="flagship-title-row">
            <img class="app-icon app-icon-md" src="{e(lead['icon'])}" alt="{e(lead['title'])} app icon" width="58" height="58" loading="lazy">
            <div>
              <h3>{e(lead['title'])}</h3>
              <p class="flagship-sub">{e(lead['categoryLabel'])}</p>
            </div>
          </div>
          <p class="craft-specs">{lead_stats}</p>
          <p class="flagship-desc">{e(lead['summary'])}</p>
          <div class="pill-row">{lead_pills}</div>
          <div class="flagship-actions">
            <a class="btn btn-primary" href="{e(lead_store)}" target="_blank" rel="noopener">
              {APPLE_SVG}
              <span>Download on App Store</span>
            </a>
            <a class="btn btn-secondary" href="/{e(lead['slug'])}/">
              <span>Explore Game</span>
              {ARROW_RIGHT_SVG}
            </a>
            {lead_qr}
          </div>
          <p class="android-note">Available on iOS · Android coming soon</p>
        </div>
      </article>"""

    twin_cards = []
    for g in live[1:]:
        g_store = app_store_url(g, studio)
        pills_html = "".join(f'<span class="pill">{e(p)}</span>' for p in g["pills"])
        stats_html = "".join(f"<span>{e(s)}</span>" for s in g.get("craftStats", []))
        g_cats = ",".join(g["categories"])
        g_qr = (
            f'<button type="button" class="btn btn-ghost btn-sm desktop-only" data-qr-src="{e(g["qrCode"])}" data-qr-title="{e(g["title"])}">'
            f'{QR_SVG}<span>QR</span></button>'
            if g.get("qrCode")
            else ""
        )
        shots = g.get("screenshots", [])
        left_shot = shots[0] if len(shots) > 0 else {"src": g["icon"], "caption": g["title"]}
        mid_shot = shots[1] if len(shots) > 1 else left_shot
        right_shot = shots[2] if len(shots) > 2 else mid_shot
        if g.get("video"):
            center_media = f"""
            <div class="live-card-video-frame">
              <video data-loop-preview autoplay muted loop playsinline preload="metadata" poster="{e(mid_shot['src'])}" aria-label="{e(g['title'])} gameplay clip">
                <source src="{e(g['video'])}" type="video/mp4">
              </video>
              <span class="video-badge">Gameplay</span>
            </div>"""
        else:
            center_media = f"""
            <div class="live-card-video-frame">
              <img src="{e(mid_shot['src'])}" alt="{e(mid_shot['caption'])}" loading="lazy" style="width:100%;height:100%;object-fit:cover">
            </div>"""
        twin_cards.append(f"""
        <article class="live-card reveal" data-categories="{e(g_cats)}">
          <div class="live-card-visual">
            <img class="phone-shot" src="{e(left_shot['src'])}" alt="{e(left_shot['caption'])}" loading="lazy">
            {center_media}
            <img class="phone-shot" src="{e(right_shot['src'])}" alt="{e(right_shot['caption'])}" loading="lazy">
          </div>
          <div class="live-card-content">
            <div class="flagship-title-row">
              <img class="app-icon app-icon-md" src="{e(g['icon'])}" alt="{e(g['title'])} app icon" width="58" height="58" loading="lazy">
              <div>
                <span class="status-tag status-live">Out Now</span>
                <h3>{e(g['title'])}</h3>
                <p class="flagship-sub">{e(g['categoryLabel'])}</p>
              </div>
            </div>
            <p class="craft-specs">{stats_html}</p>
            <p class="card-copy">{e(g['summary'])}</p>
            <div class="pill-row">{pills_html}</div>
            <div class="flagship-actions">
              <a class="btn btn-primary btn-sm" href="{e(g_store)}" target="_blank" rel="noopener">
                {APPLE_SVG}
                <span>Download on App Store</span>
              </a>
              <a class="btn btn-secondary btn-sm" href="/{e(g['slug'])}/">
                <span>Explore Game</span>
                {ARROW_RIGHT_SVG}
              </a>
              {g_qr}
            </div>
            <p class="android-note">Available on iOS · Android coming soon</p>
          </div>
        </article>""")

    # Section 2: 3 Curated Games In the Pipeline
    pipeline_cards = []
    for g in pipeline:
        p_cats = ",".join(g["categories"])
        shots_2 = g["screenshots"][:2]
        previews = "".join(
            f'<img class="preview-shot" src="{e(s["src"])}" alt="{e(s["caption"])}" loading="lazy">'
            for s in shots_2
        )
        stats_line = " · ".join(g.get("craftStats", [])[:2])
        pipeline_cards.append(f"""
        <a class="pipeline-card reveal" href="/{e(g['slug'])}/" data-categories="{e(p_cats)}">
          <div class="pipeline-visual">
            {previews}
          </div>
          <div class="pipeline-body">
            <span class="status-tag status-pipeline">Coming Soon</span>
            <div class="pipeline-head">
              <img class="app-icon app-icon-sm" src="{e(g['icon'])}" alt="{e(g['title'])} icon" width="46" height="46" loading="lazy">
              <div>
                <h3>{e(g['title'])}</h3>
                <span class="pipeline-cat">{e(g['categoryLabel'])}</span>
              </div>
            </div>
            <p class="pipeline-desc">{e(g['summary'])}</p>
            <div class="pipeline-foot">
              <span>{e(stats_line)}</span>
              <span class="link-more">Preview →</span>
            </div>
          </div>
        </a>""")

    soc = studio["socials"]
    org_ld = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": studio["name"],
        "url": studio["url"],
        "logo": studio["url"] + "/assets/favicon.svg",
        "email": studio["email"],
        "description": studio["subhead"],
        "sameAs": [
            soc["instagram"]["url"],
            soc["youtube"]["url"],
            soc["tiktok"]["url"],
            studio["appStoreDeveloperUrl"],
        ],
    }

    head = render_head(
        title="TapTheory Games: iPhone games for when you said 'just 5 minutes'",
        description='games for when you said "just 5 minutes" 🙃 it\'s been 40. small iPhone games that are very hard to put down.',
        canonical_path="/",
        studio=studio,
        json_ld=org_ld,
    )

    pipeline_fact = (
        f'          <div>\n            <span class="hero-fact-num">{len(pipeline)}</span>\n            <span class="hero-fact-label">coming soon</span>\n          </div>\n'
        if pipeline else ""
    )
    pipeline_section = f"""  <!-- Section 2: Coming Soon -->
  <section id="pipeline" class="section section-band">
    <div class="container">
      <div class="section-header">
        <div>
          <p class="section-kicker">02 · coming soon</p>
          <h2 class="section-title">next up</h2>
          <p class="section-lead">currently in the works — coming soon to iPhone.</p>
        </div>
      </div>

      <div class="pipeline-grid">
        {''.join(pipeline_cards)}
      </div>
    </div>
  </section>

""" if pipeline else ""

    return f"""{head}
<body>
{render_header(studio, active="games")}

<main id="main-content">
  <!-- Hero -->
  <section class="hero">
    <div class="container hero-grid">
      <div>
        <p class="hero-eyebrow">TapTheory Games</p>
        <h1 class="hero-title">games for when you said &ldquo;just 5 minutes&rdquo; 🙃<br><em>it&rsquo;s been 40.</em></h1>
        <p class="hero-copy">small iPhone games that are very hard to put down. pick your trap 👇</p>
        <div class="hero-actions">
          <a id="cta-explore-live" class="btn btn-primary" href="#live-games">
            <span>pick your trap</span>
            {ARROW_RIGHT_SVG}
          </a>
          <a id="cta-app-store-dev" class="btn btn-secondary" href="{e(studio['appStoreDeveloperUrl'])}" target="_blank" rel="noopener">
            {APPLE_SVG}
            <span>all games on the App Store</span>
          </a>
        </div>
        <p class="hero-platform-note">on iPhone · Android coming soon</p>
        <div class="hero-facts" aria-label="Studio highlights">
          <div>
            <span class="hero-fact-num">{len(live)}</span>
            <span class="hero-fact-label">live on the App Store</span>
          </div>
{pipeline_fact}          <div>
            <span class="hero-fact-num">2am</span>
            <span class="hero-fact-label">peak &ldquo;one more level&rdquo; hour</span>
          </div>
        </div>
      </div>

      <div id="hero-stage" class="hero-stage" aria-label="Featured live games">
        <div class="stage-frame">
          {''.join(stage_slides)}
        </div>
        <p class="stage-trio-label">tap a trap to preview</p>
        <div class="stage-switcher" role="tablist" aria-label="Choose featured live game">
          {''.join(stage_tabs)}
        </div>
      </div>
    </div>
  </section>

  <!-- Browse by Category -->
  <section id="categories" class="genre-strip-section" aria-label="Browse games by category">
    <div class="container">
      <div class="genre-strip-head">
        <p class="section-kicker" style="margin:0">browse by mood</p>
        <span class="android-note">pick a genre</span>
      </div>
      <div id="genre-grid" class="genre-grid" role="group" aria-label="Game categories">
        {''.join(genre_cards)}
      </div>
    </div>
  </section>

  <!-- Section 1: Out Now -->
  <section id="live-games" class="section">
    <div class="container">
      <div class="section-header">
        <div>
          <p class="section-kicker">01 · out now</p>
          <h2 class="section-title">live on the App Store</h2>
          <p class="section-lead">open one for five minutes. look up 40 minutes later. download on the App Store (Android coming soon).</p>
        </div>
        <a class="btn btn-ghost" href="{e(studio['appStoreDeveloperUrl'])}" target="_blank" rel="noopener">
          <span>App Store developer page</span>
          {ARROW_RIGHT_SVG}
        </a>
      </div>

      {flagship_html}

      <div class="live-twin-grid">
        {''.join(twin_cards)}
      </div>
    </div>
  </section>

{pipeline_section}  <!-- Section 3: Studio Story -->
  <section id="story" class="section">
    <div class="container">
      <div class="section-header">
        <div>
          <p class="section-kicker">{"03" if pipeline else "02"} · the studio</p>
          <h2 class="section-title">built for &ldquo;just one more&rdquo;</h2>
        </div>
      </div>

      <div class="story-grid">
        <div class="story-prose reveal">
          <p><strong>TapTheory Games is one developer — Alex — making small iPhone games in Abu Dhabi.</strong></p>
          <p>every game starts with one rule you get in three seconds. turn a mirror. tip a standing stone. follow one strict instruction. then that single rule keeps escalating until you catch yourself saying &ldquo;okay, one last level, then bed.&rdquo;</p>
          <p>no walls of text, no accounts to sign up for, and every game plays offline on flights, commutes, or at 2am.</p>
          <div class="story-signature">
            <div>
              <div class="sig-name">Alex · TapTheory Games</div>
              <div class="sig-role">Abu Dhabi</div>
            </div>
            <a class="btn btn-ghost" href="/press/">Press &amp; Fact Sheet →</a>
          </div>
        </div>

        <div class="promise-ledger reveal" aria-label="How the games work">
          <div class="promise-cell">
            <span class="promise-num">01</span>
            <h3>3-second rules</h3>
            <p>no manuals. tap once, see how it works, and you&rsquo;re already playing.</p>
          </div>
          <div class="promise-cell">
            <span class="promise-num">02</span>
            <h3>the &ldquo;5 minute&rdquo; trap</h3>
            <p>one more room. one more turn. one more clue, then bed. (sure.)</p>
          </div>
          <div class="promise-cell">
            <span class="promise-num">03</span>
            <h3>works offline</h3>
            <p>flights, trains, waiting rooms, 2am. no accounts needed.</p>
          </div>
          <div class="promise-cell">
            <span class="promise-num">04</span>
            <h3>never the same twice</h3>
            <p>escape rooms, falling stones, strict teachers, light beams. every game is its own thing.</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- Section 4: Social -->
  <section id="connect" class="section-tight">
    <div class="container">
      <div class="connect-band reveal">
        <div>
          <p class="section-kicker">follow along</p>
          <h2>new games and videos every week</h2>
          <p>see the puzzles, the fails, and what&rsquo;s launching next — see you at 2am.</p>
        </div>
        <div class="social-links">
          <a class="social-pill" href="{e(soc['instagram']['url'])}" target="_blank" rel="noopener">
            {INSTAGRAM_SVG}
            <span>Instagram<small>{e(soc['instagram']['handle'])}</small></span>
          </a>
          <a class="social-pill" href="{e(soc['youtube']['url'])}" target="_blank" rel="noopener">
            {YOUTUBE_SVG}
            <span>YouTube<small>{e(soc['youtube']['handle'])}</small></span>
          </a>
          <!-- TikTok: currently @showmesomewhereclips — update to @taptheorygames after ~20 Dec 2026 rename -->
          <a class="social-pill" href="{e(soc['tiktok']['url'])}" target="_blank" rel="noopener">
            {TIKTOK_SVG}
            <span>TikTok<small>daily game clips</small></span>
          </a>
          <a class="social-pill" href="mailto:{e(studio['email'])}">
            {MAIL_SVG}
            <span>Email Support<small>{e(studio['email'])}</small></span>
          </a>
        </div>
      </div>
    </div>
  </section>
</main>

{render_footer(studio)}
</body>
</html>
"""


def render_game_page(game: dict, studio: dict, all_games: list[dict]) -> str:
    store_link = app_store_url(game, studio)
    canonical_path = f"/{game['slug']}/"
    og_img = game.get("heroImage") or game["screenshots"][0]["src"]

    if game["status"] == "live" and store_link:
        cta_html = f"""
          <a id="game-download-btn" class="btn btn-primary" href="{e(store_link)}" target="_blank" rel="noopener">
            {APPLE_SVG}
            <span>Download on the App Store</span>
          </a>
          <button type="button" class="btn btn-secondary" data-copy-url="{e(studio['url'] + canonical_path)}">
            <span>Share Game Link</span>
          </button>"""
    else:
        cta_html = f"""
          <a class="btn btn-primary" href="/#live-games">
            <span>Play Our Live Games</span>
            {ARROW_RIGHT_SVG}
          </a>
          <a class="btn btn-secondary" href="{e(studio['socials']['instagram']['url'])}" target="_blank" rel="noopener">
            <span>Follow Launch Updates</span>
          </a>"""

    # Media gallery: live gameplay video first (if available) + clickable screenshots
    gallery_items = []
    if game.get("video"):
        gallery_items.append(f"""
          <div class="gallery-item">
            <div class="gallery-frame">
              <video data-loop-preview autoplay muted loop playsinline preload="metadata" poster="{e(game['screenshots'][0]['src'])}" aria-label="{e(game['title'])} gameplay preview">
                <source src="{e(game['video'])}" type="video/mp4">
              </video>
              <span class="video-badge">Gameplay</span>
            </div>
            <span class="gallery-caption">Live gameplay preview</span>
          </div>""")

    for idx, s in enumerate(game["screenshots"], start=1):
        gallery_items.append(f"""
          <button type="button" class="gallery-item" data-lightbox-src="{e(s['src'])}" data-lightbox-caption="{e(s['caption'])}" aria-label="Enlarge screenshot {idx}: {e(s['caption'])}">
            <div class="gallery-frame">
              <img src="{e(s['src'])}" alt="{e(game['title'])} — {e(s['caption'])}"{' fetchpriority="high"' if idx <= 2 else ' loading="lazy"'}>
            </div>
            <span class="gallery-caption">{e(s['caption'])}</span>
          </button>""")

    paragraphs_html = "".join(f"<p>{e(p)}</p>" for p in game["storyParagraphs"])
    highlights_html = "".join(f"<li>{e(h)}</li>" for h in game["highlights"])
    pills_html = "".join(f'<span class="pill">{e(p)}</span>' for p in game["pills"])

    # Desktop QR Code box for live games
    qr_box_html = ""
    if game.get("qrCode") and store_link:
        qr_box_html = f"""
        <div class="qr-box">
          <img src="{e(game['qrCode'])}" alt="Scan QR code to open {e(game['title'])} on the App Store" width="84" height="84">
          <div class="qr-box-text">
            <strong>Scan on your phone</strong>
            <span>Point your camera to open {e(game['shortTitle'])} on the App Store. Android coming soon.</span>
          </div>
        </div>"""

    # Related games: ONLY from public lineup (live + pipeline) so hidden games stay out of sight
    public_pool = [g for g in all_games if g["status"] in ("live", "pipeline") and g["slug"] != game["slug"]]
    game_cats = set(game.get("categories", []))
    public_pool.sort(key=lambda x: (0 if x["status"] == "live" else 1, 0 if (set(x["categories"]) & game_cats) else 1))
    related_cards = []
    for r in public_pool[:3]:
        related_cards.append(f"""
          <a class="compact-card" href="/{e(r['slug'])}/">
            <div class="compact-top">
              <img class="app-icon app-icon-sm" src="{e(r['icon'])}" alt="{e(r['title'])} icon" width="46" height="46" loading="lazy">
              <div>
                {status_badge(r)}
                <h3>{e(r['title'])}</h3>
              </div>
            </div>
            <p class="compact-copy">{e(r['tagline'])}</p>
            <div class="compact-foot">
              <span>{e(r['categoryLabel'])}</span>
              <span class="link-more">Explore →</span>
            </div>
          </a>""")

    game_ld = {
        "@context": "https://schema.org",
        "@type": "VideoGame",
        "name": game["title"],
        "description": game["summary"],
        "genre": game["categoryLabel"],
        "operatingSystem": "iOS",
        "applicationCategory": "Game",
        "publisher": {
            "@type": "Organization",
            "name": studio["name"],
            "url": studio["url"],
        },
        "image": studio["url"] + game["icon"],
        "url": studio["url"] + canonical_path,
    }
    if store_link:
        game_ld["downloadUrl"] = store_link

    head = render_head(
        title=f"{game['title']} · TapTheory Games",
        description=f"{game['tagline']} {game['priceSummary']}.",
        canonical_path=canonical_path,
        studio=studio,
        og_image=og_img,
        json_ld=game_ld,
    )

    return f"""{head}
<body>
{render_header(studio)}

<main id="main-content">
  <section class="game-hero">
    <div class="container">
      <a class="breadcrumb" href="/">← All TapTheory Games</a>
      <div class="game-hero-head">
        <img class="app-icon app-icon-lg" src="{e(game['icon'])}" alt="{e(game['title'])} app icon" width="84" height="84">
        <div>
          {status_badge(game)}
          <h1 class="game-hero-title">{e(game['title'])}</h1>
          <p class="game-hero-lede">{e(game['tagline'])}</p>
          <div class="hero-actions" style="margin-bottom:8px">
            {cta_html}
          </div>
          <p class="android-note">{'Available on iOS · Android coming soon' if game['status'] == 'live' else 'Coming to mobile (iOS &amp; Android)'}</p>
        </div>
      </div>

      <div class="game-facts-strip">
        <div class="fact-item">
          <span>Genre</span>
          <strong>{e(game['categoryLabel'])}</strong>
        </div>
        <div class="fact-item">
          <span>Platform</span>
          <strong>iOS · Android coming soon</strong>
        </div>
        <div class="fact-item">
          <span>Age Rating</span>
          <strong>{e(game['ageRating'])}</strong>
        </div>
        <div class="fact-item">
          <span>Status</span>
          <strong>{e(game['releaseDate'])}</strong>
        </div>
        <div class="fact-item">
          <span>Access</span>
          <strong>{e(game['priceSummary'])}</strong>
        </div>
      </div>
    </div>
  </section>

  <section class="gallery-section" aria-label="Game media">
    <div class="container">
      <p class="section-kicker">Preview &amp; Screenshots · Tap any image to enlarge</p>
      <div class="gallery-rail">
        {''.join(gallery_items)}
      </div>
    </div>
  </section>

  <section class="section-tight">
    <div class="container detail-grid">
      <div class="detail-prose">
        <h2>About {e(game['shortTitle'])}</h2>
        {paragraphs_html}
        <h2 style="margin-top:34px">Highlights</h2>
        <ul class="highlight-list">
          {highlights_html}
        </ul>
      </div>

      <aside class="fair-deal-panel" aria-label="Game details and support links">
        <h2>Good to Know</h2>
        <div class="pill-row">{pills_html}</div>
        <p>{e(game['fairDealNote'])}</p>
        {f'<a class="btn btn-primary" href="{e(store_link)}" target="_blank" rel="noopener">{APPLE_SVG}<span>Get on App Store</span></a>' if store_link else ''}
        {qr_box_html}
        <div class="panel-links">
          <a href="{e(game['supportPath'])}"><span>Game Support &amp; FAQ</span><span>→</span></a>
          <a href="{e(game['privacyPath'])}"><span>Privacy Policy</span><span>→</span></a>
          <a href="mailto:{e(studio['email'])}?subject={e(game['title'] + ' Support')}"><span>Email {e(studio['email'])}</span><span>→</span></a>
        </div>
      </aside>
    </div>
  </section>

  <section class="section-tight section-band">
    <div class="container">
      <div class="section-header" style="margin-bottom:28px">
        <div>
          <p class="section-kicker">More from TapTheory</p>
          <h2 class="section-title" style="font-size:clamp(24px,3vw,32px)">Keep exploring</h2>
        </div>
        <a class="btn btn-ghost" href="/">Back to Home →</a>
      </div>
      <div class="related-grid">
        {''.join(related_cards)}
      </div>
    </div>
  </section>
</main>

{render_footer(studio)}
</body>
</html>
"""


def render_support_hub(studio: dict, games: list[dict]) -> str:
    """Upgraded Studio Support Hub preserving every Lighthouse Keeper FAQ verbatim."""
    public_games = [g for g in games if g["status"] in ("live", "pipeline")]
    cards = []
    for g in public_games:
        href = "#lighthouse-faq" if g["slug"] == "lighthouse-keeper" else g["supportPath"]
        cards.append(f"""
        <a class="compact-card" href="{e(href)}">
          <div class="compact-top">
            <img class="app-icon app-icon-sm" src="{e(g['icon'])}" alt="{e(g['title'])} icon" width="46" height="46" loading="lazy">
            <div>
              {status_badge(g)}
              <h3>{e(g['title'])}</h3>
            </div>
          </div>
          <p class="compact-copy">{e(g['categoryLabel'])} · Support, restore purchases &amp; privacy</p>
          <div class="compact-foot">
            <span>{'Jump to FAQ below' if g['slug'] == 'lighthouse-keeper' else 'Open support page'}</span>
            <span class="link-more">Help →</span>
          </div>
        </a>""")

    head = render_head(
        title="Support · TapTheory Games",
        description="Player help, FAQs, purchase restoration, and contact support for Lighthouse Keeper: Mystery, Runefall, One Job: Strict Teacher, and other TapTheory Games titles.",
        canonical_path="/support.html",
        studio=studio,
    )

    return f"""{head}
<body>
{render_header(studio, active="support")}

<main id="main-content">
  <section class="game-hero">
    <div class="container">
      <a class="breadcrumb" href="/">← Back to TapTheory Games</a>
      <p class="hero-eyebrow">Player Support Hub</p>
      <h1 class="game-hero-title">How can we help?</h1>
      <p class="game-hero-lede">Need help, stuck on a level, or spotted a bug? Email <a href="mailto:{e(studio['email'])}">{e(studio['email'])}</a> with your phone model and what happened, and we'll reply as soon as we can.</p>
      <div class="hero-actions" style="margin-bottom:0">
        <a class="btn btn-primary" href="mailto:{e(studio['email'])}?subject=TapTheory%20Games%20Support">
          {MAIL_SVG}
          <span>Email {e(studio['email'])}</span>
        </a>
        <a class="btn btn-secondary" href="/privacy.html">
          <span>Studio Privacy Policy</span>
        </a>
      </div>
    </div>
  </section>

  <section class="section-tight">
    <div class="container">
      <div class="section-header" style="margin-bottom:28px">
        <div>
          <p class="section-kicker">Pick a Game</p>
          <h2 class="section-title" style="font-size:clamp(24px,3.2vw,34px)">Game support &amp; guides</h2>
        </div>
      </div>
      <div class="related-grid">
        {''.join(cards)}
      </div>
    </div>
  </section>

  <section id="lighthouse-faq" class="section-tight section-band">
    <div class="container">
      <div class="section-header" style="margin-bottom:28px">
        <div>
          <p class="section-kicker">Lighthouse Keeper: Mystery</p>
          <h2 class="section-title" style="font-size:clamp(24px,3.2vw,34px)">Common questions</h2>
        </div>
        <a class="btn btn-ghost" href="/lighthouse-keeper/">View Game Page →</a>
      </div>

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
          <p>Progress is saved on your phone. It stays when you close the game, but it is deleted if you uninstall the app or use Settings → Reset all progress.</p>
        </div>
        <div class="faq-item">
          <h3>How do I unlock Chapters 4–10?</h3>
          <p>Chapters 1–3 and the Night Watch are free. Finish Chapter 3, or tap a locked chapter on the map, to see the one-time purchase "The full story". It opens Chapters 4–10 and the Lantern Trials, and gives advert rewards without adverts. No subscription.</p>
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
    live = [g for g in games if g["status"] == "live"]
    pipeline = [g for g in games if g["status"] == "pipeline"]

    live_assets_html = []
    for g in live:
        store_link = app_store_url(g, studio)
        press_icon = g.get("pressIcon") or g["icon"]
        live_assets_html.append(f"""
        <div class="press-asset-item">
          <img class="app-icon app-icon-lg" src="{e(g['icon'])}" alt="{e(g['title'])} icon" width="84" height="84">
          <h3 style="margin:4px 0 0;font-family:var(--font-serif);font-weight:500">{e(g['title'])}</h3>
          <p style="margin:0;font-size:13.5px;color:var(--ink-secondary)">{e(g['tagline'])}</p>
          <div class="hero-actions" style="margin:6px 0 0;justify-content:center">
            <a class="btn btn-secondary btn-sm" href="{e(press_icon)}" download>Icon (512px)</a>
            <a class="btn btn-ghost btn-sm" href="/{e(g['slug'])}/">Screenshots</a>
            <a class="btn btn-ghost btn-sm" href="{e(store_link)}" target="_blank" rel="noopener">App Store</a>
          </div>
        </div>""")

    pipeline_list = ", ".join(g["title"] for g in pipeline)
    coming_soon_line = f"<p><strong>Coming soon:</strong> {e(pipeline_list)}.</p>" if pipeline else ""
    head = render_head(
        title="Press & Creator Kit · TapTheory Games",
        description='TapTheory Games fact sheet, logos, and icons for press and creators. games for when you said "just 5 minutes".',
        canonical_path="/press/",
        studio=studio,
    )

    return f"""{head}
<body>
{render_header(studio, active="press")}

<main id="main-content">
  <section class="game-hero">
    <div class="container">
      <a class="breadcrumb" href="/">← Back to TapTheory Games</a>
      <p class="hero-eyebrow">Press &amp; Creator Kit</p>
      <h1 class="game-hero-title">TapTheory Games Fact Sheet</h1>
      <p class="game-hero-lede">Everything reviewers, journalists, and mobile game creators need to cover TapTheory Games. Use our icons, screenshots, and studio share image in articles, reviews, and videos.</p>
      <div class="hero-actions" style="margin-bottom:0">
        <a class="btn btn-primary" href="mailto:{e(studio['email'])}?subject=Press%20%26%20Creator%20Inquiry%20%E2%80%94%20TapTheory%20Games">
          {MAIL_SVG}
          <span>Press &amp; Creator Inquiries</span>
        </a>
        <a class="btn btn-secondary" href="/assets/media/og-card.jpg" download>
          <span>Download Share Image (1200×630)</span>
        </a>
      </div>
    </div>
  </section>

  <section class="section-tight">
    <div class="container">
      <div class="press-facts">
        <div class="press-card">
          <h2>Studio Facts</h2>
          <p><strong>Studio Name:</strong> {e(studio['name'])}</p>
          <p><strong>Founder:</strong> {e(studio['founder'])} ({e(studio['sellerName'])})</p>
          <p><strong>Based in:</strong> {e(studio['location'])}, UAE</p>
          <p><strong>Platforms:</strong> iOS (Android coming soon)</p>
          <p><strong>Genres:</strong> Calm Puzzles, Rage &amp; Arcade, Story &amp; Mystery</p>
          <p><strong>Contact:</strong> <a href="mailto:{e(studio['email'])}">{e(studio['email'])}</a></p>
        </div>

        <div class="press-card">
          <h2>Official Bio</h2>
          <p><strong>One-liner:</strong> games for when you said &ldquo;just 5 minutes&rdquo; 🙃 it&rsquo;s been 40.</p>
          <p><strong>Short bio:</strong> Founded by Alex in Abu Dhabi, TapTheory Games makes small iPhone games built around one rule you learn in three seconds — and then can&rsquo;t put down at 2am.</p>
          {coming_soon_line}
        </div>
      </div>
    </div>
  </section>

  <section class="section-tight section-band">
    <div class="container">
      <div class="section-header" style="margin-bottom:28px">
        <div>
          <p class="section-kicker">Live Releases</p>
          <h2 class="section-title">Released Game Assets</h2>
          <p class="section-lead">Download high-resolution icons below, or open any game's dedicated page to browse screenshots and gameplay previews.</p>
        </div>
      </div>
      <div class="press-asset-grid">
        {''.join(live_assets_html)}
      </div>
    </div>
  </section>
</main>

{render_footer(studio)}
</body>
</html>
"""


def render_404(studio: dict) -> str:
    head = render_head(
        title="Page Not Found · TapTheory Games",
        description="The page you're looking for couldn't be found. Browse TapTheory Games on iPhone.",
        canonical_path="/404.html",
        studio=studio,
    )
    return f"""{head}
<body>
{render_header(studio)}
<main id="main-content" class="section">
  <div class="container" style="text-align:center;max-width:620px;padding:60px 24px">
    <p class="section-kicker">404 · Off the Map</p>
    <h1 class="section-title" style="margin-bottom:16px">wrong turn</h1>
    <p class="section-lead" style="margin:0 auto 30px">we couldn&rsquo;t find that page, but all our games on the App Store are right back home.</p>
    <div class="hero-actions" style="justify-content:center">
      <a class="btn btn-primary" href="/">Return Home</a>
      <a class="btn btn-secondary" href="/#live-games">Pick Your Trap</a>
    </div>
  </div>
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
    categories = payload["categories"]
    games = payload["games"]
    global HAS_PIPELINE
    HAS_PIPELINE = any(g["status"] == "pipeline" for g in games)

    # 1. Home page
    (ROOT / "index.html").write_text(render_home(studio, categories, games), encoding="utf-8")
    print("Built index.html")

    # 2. All 20 game landing pages (direct URLs work cleanly; only live + pipeline are public on home/sitemap)
    for g in games:
        g_dir = ROOT / g["slug"]
        g_dir.mkdir(parents=True, exist_ok=True)
        (g_dir / "index.html").write_text(render_game_page(g, studio, games), encoding="utf-8")
    print(f"Built {len(games)} game pages")

    # 3. Upgraded Studio Support Hub (preserves Lighthouse Keeper FAQ verbatim)
    (ROOT / "support.html").write_text(render_support_hub(studio, games), encoding="utf-8")
    print("Built support.html")

    # 4. Press Kit page
    press_dir = ROOT / "press"
    press_dir.mkdir(parents=True, exist_ok=True)
    (press_dir / "index.html").write_text(render_press_page(studio, games), encoding="utf-8")
    print("Built press/index.html")

    # 5. 404, sitemap, robots
    (ROOT / "404.html").write_text(render_404(studio), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(render_sitemap(studio, games), encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {studio['url'].rstrip('/')}/sitemap.xml\n",
        encoding="utf-8",
    )
    print("Built 404.html, sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
