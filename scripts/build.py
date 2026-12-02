#!/usr/bin/env python3
"""
TapTheory Games — Static Site Generator
Reads data/games.json and generates:
  - index.html (studio home page)
  - <slug>/index.html (all 20 game showcase pages; never touches privacy/support files)
  - press/index.html (press & creator kit)
  - 404.html
  - sitemap.xml & robots.txt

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
        return '<span class="status-tag status-live">Out Now · iPhone</span>'
    if st == "review":
        return '<span class="status-tag status-review">In Apple Review</span>'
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
      <a href="/#in-review">Coming Next</a>
      <a href="/#story">Our Story</a>
      <a href="/press/"{' aria-current="page"' if active == 'press' else ''}>Press Kit</a>
      <a href="/support.html">Support</a>
      <a class="nav-cta" href="{e(studio['appStoreDeveloperUrl'])}" target="_blank" rel="noopener">
        {APPLE_SVG}
        <span>App Store</span>
      </a>
    </nav>
  </div>
</header>"""


def render_footer(studio: dict) -> str:
    soc = studio["socials"]
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <a class="brand-mark" href="/" aria-label="TapTheory Games home">
        {EMBLEM_SVG}
        <span class="brand-wordmark">
          <span class="brand-title">TapTheory</span>
          <span class="brand-sub">Small games. Big ideas.</span>
        </span>
      </a>
      <div class="footer-links" aria-label="Footer navigation">
        <a href="/#live-games">Out Now</a>
        <a href="/#in-review">In Review</a>
        <a href="/#workshop">Workshop</a>
        <a href="/#story">Our Story</a>
        <a href="/press/">Press Kit</a>
        <a href="/support.html">Support</a>
        <a href="/privacy.html">Privacy Policy</a>
        <a href="{e(soc['instagram']['url'])}" target="_blank" rel="noopener">Instagram</a>
        <a href="{e(soc['youtube']['url'])}" target="_blank" rel="noopener">YouTube</a>
        <a href="{e(soc['tiktok']['url'])}" target="_blank" rel="noopener">TikTok</a>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© 2026 {e(studio['name'])} · Independent studio in {e(studio['location'])}.</span>
      <span>Contact: <a href="mailto:{e(studio['email'])}">{e(studio['email'])}</a></span>
    </div>
  </div>
</footer>
<script src="/assets/studio.js" defer></script>"""


def render_home(studio: dict, games: list[dict]) -> str:
    live = [g for g in games if g["status"] == "live"]
    review = [g for g in games if g["status"] == "review"]
    upcoming = [g for g in games if g["status"] == "upcoming"]

    # Hero interactive stage slides for the 3 live games
    stage_slides = []
    stage_tabs = []
    first_backdrop = live[0].get("heroImage") or live[0]["screenshots"][0]["src"]
    for idx, g in enumerate(live):
        active_cls = " is-active" if idx == 0 else ""
        shot = g["screenshots"][0]["src"]
        backdrop = g.get("heroImage") or shot
        store_link = app_store_url(g, studio)
        stage_slides.append(f"""
          <div class="stage-slide{active_cls}" data-backdrop="{e(backdrop)}">
            <div class="stage-phone">
              <img src="{e(shot)}" alt="{e(g['title'])} gameplay screenshot"{' fetchpriority="high"' if idx == 0 else ' loading="lazy"'}>
            </div>
            <div class="stage-meta">
              <span class="status-tag status-live">Out Now · iPhone</span>
              <div class="stage-head">
                <img class="app-icon app-icon-sm" src="{e(g['icon'])}" alt="{e(g['title'])} icon" width="48" height="48">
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
              </div>
            </div>
          </div>""")
        stage_tabs.append(f"""
          <button type="button" class="stage-tab{active_cls}" role="tab" aria-selected="{'true' if idx == 0 else 'false'}" id="stage-tab-{e(g['slug'])}">
            <img src="{e(g['icon'])}" alt="" width="30" height="30">
            <span>{e(g['shortTitle'])}</span>
          </button>""")

    # Section 1: Flagship Lead Card (Lighthouse Keeper) + Twin Cards (Runefall & One Job)
    lead = live[0]
    lead_store = app_store_url(lead, studio)
    lead_pills = "".join(f'<span class="pill">{e(p)}</span>' for p in lead["pills"])
    lead_thumbs = "".join(
        f'<img src="{e(s["src"])}" alt="{e(s["caption"])}" loading="lazy">'
        for s in lead["screenshots"][1:4]
    )
    flagship_html = f"""
      <article class="flagship-card reveal">
        <div class="flagship-media">
          <img class="flagship-media-bg" src="{e(lead['heroImage'])}" alt="Kestrel Rock painted lighthouse at night" loading="lazy">
          <div class="flagship-media-fade"></div>
          <div class="flagship-strip" aria-hidden="true">
            {lead_thumbs}
          </div>
        </div>
        <div class="flagship-body">
          <span class="status-tag status-live">Flagship · Out Now on iPhone</span>
          <div class="flagship-title-row">
            <img class="app-icon app-icon-md" src="{e(lead['icon'])}" alt="{e(lead['title'])} app icon" width="60" height="60" loading="lazy">
            <div>
              <h3>{e(lead['title'])}</h3>
              <p class="flagship-sub">{e(lead['categoryLabel'])} · {e(lead['releaseDate'])}</p>
            </div>
          </div>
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
          </div>
        </div>
      </article>"""

    twin_cards = []
    for g in live[1:]:
        g_store = app_store_url(g, studio)
        pills_html = "".join(f'<span class="pill">{e(p)}</span>' for p in g["pills"][:4])
        shots_preview = g["screenshots"][:3]
        bg_shot = shots_preview[0]["src"]
        phones_html = "".join(
            f'<img class="phone-shot" src="{e(s["src"])}" alt="{e(s["caption"])}" loading="lazy">'
            for s in shots_preview
        )
        twin_cards.append(f"""
        <article class="live-card reveal">
          <div class="live-card-visual">
            <img class="bg-blur" src="{e(bg_shot)}" alt="" aria-hidden="true" loading="lazy">
            {phones_html}
          </div>
          <div class="live-card-content">
            <div class="flagship-title-row">
              <img class="app-icon app-icon-md" src="{e(g['icon'])}" alt="{e(g['title'])} app icon" width="60" height="60" loading="lazy">
              <div>
                <span class="status-tag status-live">Out Now · iPhone</span>
                <h3>{e(g['title'])}</h3>
                <p class="flagship-sub">{e(g['categoryLabel'])}</p>
              </div>
            </div>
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
            </div>
          </div>
        </article>""")

    # Section 2: 5 Games in Apple Review
    review_cards = []
    for g in review:
        shots_2 = g["screenshots"][:2]
        bg_s = shots_2[0]["src"]
        previews = "".join(
            f'<img class="preview-shot" src="{e(s["src"])}" alt="{e(s["caption"])}" loading="lazy">'
            for s in shots_2
        )
        review_cards.append(f"""
        <a class="review-card reveal" href="/{e(g['slug'])}/">
          <div class="review-visual">
            <img class="bg-blur" src="{e(bg_s)}" alt="" aria-hidden="true" loading="lazy">
            {previews}
          </div>
          <div class="review-body">
            <span class="status-tag status-review">In Apple Review</span>
            <div class="review-head">
              <img class="app-icon app-icon-sm" src="{e(g['icon'])}" alt="{e(g['title'])} icon" width="48" height="48" loading="lazy">
              <div>
                <h3>{e(g['title'])}</h3>
                <span class="review-cat">{e(g['categoryLabel'])}</span>
              </div>
            </div>
            <p class="review-desc">{e(g['summary'])}</p>
            <div class="review-foot">
              <span>{e(g['priceSummary'].split('·')[0].strip())}</span>
              <span class="review-more">Preview →</span>
            </div>
          </div>
        </a>""")

    # Section 3: Workshop / Coming Soon (12 games with category filters)
    cat_counts = {
        "all": len(upcoming),
        "puzzles": sum(1 for g in upcoming if g["category"] == "puzzles"),
        "rage": sum(1 for g in upcoming if g["category"] == "rage"),
        "mystery": sum(1 for g in upcoming if g["category"] == "mystery"),
    }
    workshop_cards = []
    for g in upcoming:
        workshop_cards.append(f"""
        <a class="workshop-card reveal" href="/{e(g['slug'])}/" data-category="{e(g['category'])}">
          <div class="workshop-top">
            <img class="app-icon app-icon-sm" src="{e(g['icon'])}" alt="{e(g['title'])} icon" width="48" height="48" loading="lazy">
            <div>
              <h3>{e(g['title'])}</h3>
              <div class="workshop-meta">{e(g['categoryLabel'])}</div>
            </div>
          </div>
          <p class="workshop-copy">{e(g['tagline'])}</p>
          <div class="workshop-foot">
            <span>{e(g['priceSummary'].split('·')[0].strip())} · Offline</span>
            <span class="review-more">View →</span>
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
        title="TapTheory Games — Small games. Big ideas.",
        description="Independent mobile game studio crafting fair, offline puzzle, mystery, and arcade games for iPhone. Play Lighthouse Keeper: Mystery, Runefall, and One Job: Strict Teacher.",
        canonical_path="/",
        studio=studio,
        json_ld=org_ld,
    )

    return f"""{head}
<body>
{render_header(studio, active="games")}

<main id="main-content">
  <!-- Hero -->
  <section class="hero">
    <div class="container hero-grid">
      <div>
        <p class="hero-eyebrow">Independent iPhone Game Studio</p>
        <h1 class="hero-title">Small games.<br><em>Big ideas.</em></h1>
        <p class="hero-copy">{e(studio['subhead'])}</p>
        <div class="hero-actions">
          <a id="cta-explore-live" class="btn btn-primary" href="#live-games">
            <span>Explore Live Games</span>
            {ARROW_RIGHT_SVG}
          </a>
          <a id="cta-app-store-dev" class="btn btn-secondary" href="{e(studio['appStoreDeveloperUrl'])}" target="_blank" rel="noopener">
            {APPLE_SVG}
            <span>All Games on App Store</span>
          </a>
        </div>
        <div class="hero-facts" aria-label="Studio highlights">
          <div>
            <span class="hero-fact-num">{len(live)}</span>
            <span class="hero-fact-label">Out now on iPhone</span>
          </div>
          <div>
            <span class="hero-fact-num">{len(review)}</span>
            <span class="hero-fact-label">Waiting for Apple review</span>
          </div>
          <div>
            <span class="hero-fact-num">Zero</span>
            <span class="hero-fact-label">Subscriptions or energy timers</span>
          </div>
        </div>
      </div>

      <div id="hero-stage" class="hero-stage" aria-label="Featured live games">
        <div class="stage-frame">
          <div class="stage-backdrop" style="background-image:url('{e(first_backdrop)}')"></div>
          {''.join(stage_slides)}
        </div>
        <div class="stage-switcher" role="tablist" aria-label="Choose featured live game">
          {''.join(stage_tabs)}
        </div>
      </div>
    </div>
  </section>

  <!-- Section 1: Out Now -->
  <section id="live-games" class="section">
    <div class="container">
      <div class="section-header">
        <div>
          <p class="section-kicker">01 · Play Today</p>
          <h2 class="section-title">Out now on the App Store</h2>
          <p class="section-lead">Download free, play the opening chapters with zero strings attached, and unlock the full game with one simple purchase if it clicks.</p>
        </div>
        <a class="btn btn-ghost" href="{e(studio['appStoreDeveloperUrl'])}" target="_blank" rel="noopener">
          <span>Developer Page on App Store</span>
          {ARROW_RIGHT_SVG}
        </a>
      </div>

      {flagship_html}

      <div class="live-twin-grid">
        {''.join(twin_cards)}
      </div>
    </div>
  </section>

  <!-- Section 2: In Apple Review -->
  <section id="in-review" class="section section-band">
    <div class="container">
      <div class="section-header">
        <div>
          <p class="section-kicker">02 · Arriving Next</p>
          <h2 class="section-title">Waiting for Apple approval</h2>
          <p class="section-lead">Five finished games currently in App Store review — from a cosy 23-room mystery manor to a gentle bubble adventure for little hands.</p>
        </div>
      </div>

      <div class="review-grid">
        {''.join(review_cards)}
      </div>
    </div>
  </section>

  <!-- Section 3: In the Workshop -->
  <section id="workshop" class="section">
    <div class="container">
      <div class="section-header">
        <div>
          <p class="section-kicker">03 · Coming Soon</p>
          <h2 class="section-title">In the workshop</h2>
          <p class="section-lead">Near-launch titles currently in TestFlight and final polish — spanning clockwork physics, shadow courtyards, noir mysteries, and chaotic arcade challenges.</p>
        </div>
        <div id="workshop-filters" class="filter-bar" role="group" aria-label="Filter upcoming games by genre">
          <button type="button" class="filter-btn is-active" data-filter="all" aria-pressed="true">All ({cat_counts['all']})</button>
          <button type="button" class="filter-btn" data-filter="puzzles" aria-pressed="false">Calm Puzzles ({cat_counts['puzzles']})</button>
          <button type="button" class="filter-btn" data-filter="rage" aria-pressed="false">Rage &amp; Arcade ({cat_counts['rage']})</button>
          <button type="button" class="filter-btn" data-filter="mystery" aria-pressed="false">Story &amp; Mystery ({cat_counts['mystery']})</button>
        </div>
      </div>

      <div id="workshop-grid" class="workshop-grid">
        {''.join(workshop_cards)}
      </div>
    </div>
  </section>

  <!-- Section 4: Studio Story & Promise -->
  <section id="story" class="section section-band">
    <div class="container">
      <div class="section-header">
        <div>
          <p class="section-kicker">04 · The Studio</p>
          <h2 class="section-title">Built to respect your time</h2>
        </div>
      </div>

      <div class="story-grid">
        <div class="story-prose reveal">
          <p><strong>TapTheory Games is an independent studio run by one creator — Alex — out of Abu Dhabi.</strong> It started with a simple frustration: too many mobile games feel designed around timers, pop-ups, and dark patterns instead of a genuinely clever idea.</p>
          <p>Every game on this workbench begins with a single tactile rule you can grasp in three seconds without reading a manual. Turn a mirror. Topple a standing stone. Follow one strict instruction. Then we push that rule as far as it can go — checking every puzzle with a solver so a solution is always fair and earned.</p>
          <p>Whether you want ten quiet minutes with a cup of tea on a flight or a chaotic arcade laugh with friends, our goal is the same: small, memorable games you are genuinely glad to keep on your home screen.</p>
          <div class="story-signature">
            <div>
              <div class="sig-name">Alex · TapTheory Games</div>
              <div class="sig-role">Solo indie developer · Abu Dhabi</div>
            </div>
            <a class="btn btn-ghost" href="/press/">Read Press &amp; Fact Sheet →</a>
          </div>
        </div>

        <div class="promise-ledger reveal" aria-label="The TapTheory Promise">
          <div class="promise-cell">
            <span class="promise-num">01</span>
            <h3>Play first, buy once</h3>
            <p>Try opening chapters and daily puzzles free. One optional purchase unlocks the complete game forever. Never a subscription.</p>
          </div>
          <div class="promise-cell">
            <span class="promise-num">02</span>
            <h3>Built for offline</h3>
            <p>Flights, commutes, and quiet nights. No accounts to register, no forced logins, and your progress stays privately on your iPhone.</p>
          </div>
          <div class="promise-cell">
            <span class="promise-num">03</span>
            <h3>No dark patterns</h3>
            <p>No energy timers, no loot boxes, no fake countdowns, and no pay-to-win walls. Most titles have zero ads of any kind.</p>
          </div>
          <div class="promise-cell">
            <span class="promise-num">04</span>
            <h3>Original mechanics</h3>
            <p>Every title is crafted around its own fresh physical or logical verb — never a reskinned copycat.</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- Section 5: Follow & Support -->
  <section id="connect" class="section-tight">
    <div class="container">
      <div class="connect-band reveal">
        <div>
          <p class="section-kicker">Follow the Releases</p>
          <h2>Watch new worlds take shape</h2>
          <p>We share daily puzzle clips, launch announcements, and behind-the-scenes previews across our studio channels — or reach out directly anytime for player support or press inquiries.</p>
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
          <a class="social-pill" href="{e(soc['tiktok']['url'])}" target="_blank" rel="noopener">
            {TIKTOK_SVG}
            <span>TikTok<small>Daily game clips</small></span>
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

    # Primary CTA depends honestly on real launch status
    if game["status"] == "live" and store_link:
        cta_html = f"""
          <a id="game-download-btn" class="btn btn-primary" href="{e(store_link)}" target="_blank" rel="noopener">
            {APPLE_SVG}
            <span>Download on the App Store</span>
          </a>
          <button type="button" class="btn btn-secondary" data-copy-url="{e(studio['url'] + canonical_path)}">
            <span>Share Game Link</span>
          </button>"""
    elif game["status"] == "review":
        cta_html = f"""
          <a class="btn btn-primary" href="/#live-games">
            <span>Play Our Live Games Meanwhile</span>
            {ARROW_RIGHT_SVG}
          </a>
          <a class="btn btn-secondary" href="{e(studio['socials']['instagram']['url'])}" target="_blank" rel="noopener">
            <span>Follow Launch Updates</span>
          </a>"""
    else:
        cta_html = f"""
          <a class="btn btn-primary" href="/#live-games">
            <span>Explore Games Out Now</span>
            {ARROW_RIGHT_SVG}
          </a>
          <a class="btn btn-secondary" href="{e(studio['socials']['youtube']['url'])}" target="_blank" rel="noopener">
            <span>Watch Previews on YouTube</span>
          </a>"""

    # Screenshots gallery
    shots_html = []
    for idx, s in enumerate(game["screenshots"], start=1):
        shots_html.append(f"""
          <button type="button" class="gallery-item" data-lightbox-src="{e(s['src'])}" data-lightbox-caption="{e(s['caption'])}" aria-label="Enlarge screenshot {idx}: {e(s['caption'])}">
            <div class="gallery-frame">
              <img src="{e(s['src'])}" alt="{e(game['title'])} — {e(s['caption'])}"{' fetchpriority="high"' if idx <= 2 else ' loading="lazy"'}>
            </div>
            <span class="gallery-caption">{e(s['caption'])}</span>
          </button>""")

    paragraphs_html = "".join(f"<p>{e(p)}</p>" for p in game["storyParagraphs"])
    highlights_html = "".join(f"<li>{e(h)}</li>" for h in game["highlights"])
    pills_html = "".join(f'<span class="pill">{e(p)}</span>' for p in game["pills"])

    # Related games: prefer live games first, then same category, excluding self
    related = [g for g in all_games if g["slug"] != game["slug"]]
    related.sort(key=lambda x: (0 if x["status"] == "live" else 1 if x["status"] == "review" else 2, 0 if x["category"] == game["category"] else 1))
    related_cards = []
    for r in related[:3]:
        related_cards.append(f"""
          <a class="workshop-card" href="/{e(r['slug'])}/">
            <div class="workshop-top">
              <img class="app-icon app-icon-sm" src="{e(r['icon'])}" alt="{e(r['title'])} icon" width="48" height="48" loading="lazy">
              <div>
                {status_badge(r)}
                <h3 style="margin-top:6px">{e(r['title'])}</h3>
              </div>
            </div>
            <p class="workshop-copy">{e(r['tagline'])}</p>
            <div class="workshop-foot">
              <span>{e(r['categoryLabel'])}</span>
              <span class="review-more">Explore →</span>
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
      <div class="game-hero-layout">
        <div class="game-hero-head">
          <img class="app-icon app-icon-lg" src="{e(game['icon'])}" alt="{e(game['title'])} app icon" width="84" height="84">
          <div>
            {status_badge(game)}
            <h1 class="game-hero-title">{e(game['title'])}</h1>
            <p class="game-hero-lede">{e(game['tagline'])}</p>
            <div class="hero-actions" style="margin-bottom:0">
              {cta_html}
            </div>
          </div>
        </div>
      </div>

      <div class="game-facts-strip">
        <div class="fact-item">
          <span>Genre</span>
          <strong>{e(game['categoryLabel'])}</strong>
        </div>
        <div class="fact-item">
          <span>Platform</span>
          <strong>iPhone (iOS)</strong>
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
          <span>Model</span>
          <strong>{e(game['priceSummary'])}</strong>
        </div>
      </div>
    </div>
  </section>

  <section class="gallery-section" aria-label="Game screenshots">
    <div class="container">
      <p class="section-kicker">Screenshots · Tap any frame to enlarge</p>
      <div class="gallery-rail">
        {''.join(shots_html)}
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

      <aside class="fair-deal-panel" aria-label="Fair deal and support links">
        <h2>The Fair Deal</h2>
        <div class="pill-row">{pills_html}</div>
        <p>{e(game['fairDealNote'])}</p>
        {f'<a class="btn btn-primary" href="{e(store_link)}" target="_blank" rel="noopener">{APPLE_SVG}<span>Get on App Store</span></a>' if store_link else ''}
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
          <h2 class="section-title" style="font-size:clamp(24px,3vw,32px)">Keep exploring the studio</h2>
        </div>
        <a class="btn btn-ghost" href="/">View all games →</a>
      </div>
      <div class="workshop-grid">
        {''.join(related_cards)}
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
    review = [g for g in games if g["status"] == "review"]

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

    review_list = ", ".join(g["title"] for g in review)
    head = render_head(
        title="Press & Creator Kit · TapTheory Games",
        description="Official studio fact sheet, bios, logos, and high-resolution game icons for journalists, reviewers, and content creators covering TapTheory Games.",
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
      <p class="game-hero-lede">Everything reviewers, journalists, and mobile game creators need to cover TapTheory Games. Feel free to use our icons, screenshots, and studio bio freely in articles, reviews, and videos.</p>
      <div class="hero-actions" style="margin-bottom:0">
        <a class="btn btn-primary" href="mailto:{e(studio['email'])}?subject=Press%20Inquiry%20%E2%80%94%20TapTheory%20Games">
          {MAIL_SVG}
          <span>Contact for Review Codes</span>
        </a>
        <a class="btn btn-secondary" href="/assets/media/og-card.jpg" download>
          <span>Download Studio Banner (1200×630)</span>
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
          <p><strong>Platforms:</strong> iOS (iPhone)</p>
          <p><strong>Business Model:</strong> Free to start, single one-time unlock, offline play, no subscriptions or dark patterns</p>
          <p><strong>Press Contact:</strong> <a href="mailto:{e(studio['email'])}">{e(studio['email'])}</a></p>
        </div>

        <div class="press-card">
          <h2>Official Bio</h2>
          <p><strong>One-liner:</strong> TapTheory Games is a solo independent mobile game studio crafting fair, offline puzzle, mystery, and arcade games for iPhone.</p>
          <p><strong>Short bio:</strong> Founded by Alex in Abu Dhabi, TapTheory Games builds handcrafted iPhone games anchored in original mechanics you can learn in three seconds. Every title follows a simple fair-to-play promise: download free, play the opening chapters with zero timers or dark patterns, and unlock the full game once if you love it.</p>
          <p><strong>Coming next (in Apple review):</strong> {e(review_list)}.</p>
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
          <p class="section-lead">Download crisp icons below, or open any game's dedicated page to browse and save full screenshots.</p>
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
        description="The page you're looking for couldn't be found. Browse all TapTheory Games for iPhone.",
        canonical_path="/404.html",
        studio=studio,
    )
    return f"""{head}
<body>
{render_header(studio)}
<main id="main-content" class="section">
  <div class="container" style="text-align:center;max-width:620px;padding:60px 24px">
    <p class="section-kicker">404 · Off the Map</p>
    <h1 class="section-title" style="margin-bottom:16px">The lantern doesn't reach here</h1>
    <p class="section-lead" style="margin:0 auto 30px">We couldn't find that page, but all our live and upcoming iPhone games are right back at the harbour.</p>
    <div class="hero-actions" style="justify-content:center">
      <a class="btn btn-primary" href="/">Return Home</a>
      <a class="btn btn-secondary" href="/#live-games">Explore Live Games</a>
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
    games = payload["games"]

    # 1. Home page
    (ROOT / "index.html").write_text(render_home(studio, games), encoding="utf-8")
    print("Built index.html")

    # 2. All 20 game landing pages (never touches privacy/ or support/ files)
    for g in games:
        g_dir = ROOT / g["slug"]
        g_dir.mkdir(parents=True, exist_ok=True)
        (g_dir / "index.html").write_text(render_game_page(g, studio, games), encoding="utf-8")
    print(f"Built {len(games)} game pages")

    # 3. Press Kit page
    press_dir = ROOT / "press"
    press_dir.mkdir(parents=True, exist_ok=True)
    (press_dir / "index.html").write_text(render_press_page(studio, games), encoding="utf-8")
    print("Built press/index.html")

    # 4. 404, sitemap, robots
    (ROOT / "404.html").write_text(render_404(studio), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(render_sitemap(studio, games), encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {studio['url'].rstrip('/')}/sitemap.xml\n",
        encoding="utf-8",
    )
    print("Built 404.html, sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
