#!/usr/bin/env python3
"""Generate the static Scruple documentation website.

Run from the repository root of this docs project:

    python3 build.py

The generated site is self-contained (HTML/CSS/JS) and can be served with any
static file server, for example:

    python3 -m http.server 8080

Content lives in content/<slug>.py as HTML strings. The build adds heading
anchors, a per-page table of contents, a client-side search index, and shared
navigation.
"""

from __future__ import annotations

import hashlib
import html
import importlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT_DIR = ROOT / "content"
SITE_NAME = "Scruple Docs"
VERSION = "v0.1.0-alpha.1"
DOCS_URL = "https://docs.scruple.money"
WEBSITE_URL = "https://scruple.money"
EXPLORER_URL = "https://explorer.scruple.money"
GITHUB_URL = "https://github.com/scruple-money"
OG_IMAGE_URL = f"{DOCS_URL}/assets/og-image.png"
OG_IMAGE_ALT = "Scruple Documentation — Guides and references for the post-quantum XSL node, CPU miner, HD SQIsign wallet, multisig vaults, and JSON-RPC API."
ASSET_VERSIONS: dict[str, str] = {}


def asset_url(name: str) -> str:
    """Return a cache-busting URL for a generated asset."""
    version = ASSET_VERSIONS.get(name)
    return f"assets/{name}?v={version}" if version else f"assets/{name}"

NAV = [
    (
        "Start",
        [
            ("index", "Overview", "00"),
            ("getting-started", "Getting Started", "01"),
        ],
    ),
    (
        "Operate",
        [
            ("node", "Running a Node", "02"),
            ("mining", "Mining", "03"),
            ("gui", "Desktop GUI", "04"),
        ],
    ),
    (
        "Use",
        [
            ("wallet", "Wallet", "05"),
            ("multisig", "Multisig", "06"),
        ],
    ),
    (
        "Build",
        [
            ("rpc", "JSON-RPC API", "07"),
            ("cli", "CLI Reference", "08"),
            ("protocol", "Protocol", "09"),
        ],
    ),
    (
        "Reference",
        [
            ("security", "Security", "10"),
            ("faq", "FAQ & Troubleshooting", "11"),
        ],
    ),
]

ORDER = [slug for _, items in NAV for slug, _, _ in items]

PAGE_META = {
    "index": ("Scruple Documentation", "Post-quantum, CPU-mineable UTXO cryptocurrency."),
    "getting-started": ("Getting Started", "Build Scruple and run your first devnet node."),
    "node": ("Running a Node", "Operate a validating Scruple node safely."),
    "mining": ("Mining", "Solo-mine XSL with RandomX on CPU."),
    "gui": ("Desktop GUI", "Use the Scruple desktop wallet and embedded node."),
    "wallet": ("Wallet", "Create, recover, and spend from an HD SQIsign wallet."),
    "multisig": ("Multisig", "Native M-of-N xsl2 vaults and offline cosigning."),
    "rpc": ("JSON-RPC API", "Complete reference for the Scruple node RPC."),
    "cli": ("CLI Reference", "Every scruple and scruple-gui command."),
    "protocol": ("Protocol", "Consensus rules, wire format, and cryptography."),
    "security": ("Security", "Threat model, hardening, and operational checklist."),
    "faq": ("FAQ & Troubleshooting", "Answers and fixes for common problems."),
}

SLUG_RE = re.compile(r"[^a-z0-9]+")
HEADING_RE = re.compile(r'<h([23])(?: id="([^"]+)")?>(.*?)</h\1>', re.IGNORECASE | re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"\s+")


def slugify(text: str) -> str:
    text = html.unescape(TAG_RE.sub("", text))
    text = text.strip().lower()
    text = SLUG_RE.sub("-", text).strip("-")
    return text or "section"


def add_heading_ids(content: str) -> tuple[str, list[dict]]:
    toc: list[dict] = []
    used: dict[str, int] = {}

    def repl(match: re.Match) -> str:
        level = int(match.group(1))
        existing = match.group(2)
        inner = match.group(3).strip()
        if existing:
            slug = existing
            base = existing
        else:
            base = slugify(inner)
            used[base] = used.get(base, 0) + 1
            slug = base if used[base] == 1 else f"{base}-{used[base]}"
        toc.append({"level": level, "id": slug, "title": html.unescape(TAG_RE.sub("", inner)).strip()})
        return f'<h{level} id="{slug}">{inner}</h{level}>'

    return HEADING_RE.sub(repl, content), toc


def wrap_tables(content: str) -> str:
    # Wrap bare tables in a scrollable container, once.
    content = re.sub(r'(?<!<div class="table-wrap">)\s*<table>', '<div class="table-wrap"><table>', content)
    content = re.sub(r"</table>", "</table></div>", content)
    return content


def plain_text(fragment: str) -> str:
    text = TAG_RE.sub(" ", fragment)
    text = html.unescape(text)
    return SPACE_RE.sub(" ", text).strip()


def build_search_index(pages: dict) -> list[dict]:
    entries: list[dict] = []
    for slug in ORDER:
        page = pages[slug]
        content = page["content"]
        title = page["title"]
        # Split into heading-delimited sections.
        parts = re.split(r'(<h[23] id="[^"]+">.*?</h[23]>)', content, flags=re.IGNORECASE | re.DOTALL)
        current_id = ""
        current_heading = ""
        buffer = []
        for part in parts:
            m = re.match(r'<h[23] id="([^"]+)">(.*?)</h[23]>', part, re.IGNORECASE | re.DOTALL)
            if m:
                if buffer:
                    text = plain_text(" ".join(buffer))
                    if text:
                        entries.append({
                            "title": title,
                            "section": current_heading,
                            "url": f"{slug}.html" + (f"#{current_id}" if current_id else ""),
                            "text": text[:2400],
                            "badge": slug,
                        })
                current_id = m.group(1)
                current_heading = plain_text(m.group(2))
                buffer = [part]
            else:
                buffer.append(part)
        if buffer:
            text = plain_text(" ".join(buffer))
            if text:
                entries.append({
                    "title": title,
                    "section": current_heading,
                    "url": f"{slug}.html" + (f"#{current_id}" if current_id else ""),
                    "text": text[:2400],
                    "badge": slug,
                })
        # Always include a page-level entry so the page title itself is findable.
        entries.append({
            "title": title,
            "section": "",
            "url": f"{slug}.html",
            "text": page["description"] + " " + page["lead"],
            "badge": slug,
        })
    return entries


def render_toc(toc: list[dict]) -> str:
    if not toc:
        return ""
    items = []
    for item in toc:
        depth = "depth-3" if item["level"] == 3 else "depth-2"
        items.append(
            f'<li class="{depth}"><a href="#{item["id"]}">{html.escape(item["title"])}</a></li>'
        )
    return (
        '<aside class="toc" aria-label="On this page">'
        '<p class="toc-title">On this page</p>'
        '<ul class="toc-list">' + "".join(items) + "</ul></aside>"
    )


def render_sidebar(current: str) -> str:
    groups = []
    for label, items in NAV:
        links = []
        for slug, title, num in items:
            active = " active" if slug == current else ""
            current_attr = ' aria-current="page"' if slug == current else ""
            links.append(
                f'<li><a class="nav-link{active}" href="{slug}.html"{current_attr}>'
                f'<span class="num">{num}</span><span>{html.escape(title)}</span></a></li>'
            )
        groups.append(
            f'<div class="nav-group"><p class="nav-label">{html.escape(label)}</p>'
            f'<ul class="nav-list">{"".join(links)}</ul></div>'
        )
    return (
        '<aside class="sidebar" id="sidebar" aria-label="Documentation navigation">'
        '<div class="sidebar-head"><span>Scruple Docs</span>'
        '<button class="icon-btn close-btn" id="nav-close" type="button" aria-label="Close navigation">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
        '<path d="M6 6l12 12M18 6L6 18"/></svg></button></div>'
        + "".join(groups) +
        '<div class="sidebar-foot">'
        f'<p><strong>{VERSION}</strong><br>Mainnet candidate · alpha software</p>'
        '<p>Back up your 24-word phrase before receiving funds.</p>'
        '<p class="sidebar-links">'
        f'<a href="{WEBSITE_URL}" target="_blank" rel="noreferrer">Website ↗</a>'
        f'<a href="{EXPLORER_URL}" target="_blank" rel="noreferrer">Block explorer ↗</a>'
        f'<a href="{GITHUB_URL}" target="_blank" rel="noreferrer">GitHub ↗</a>'
        '</p>'
        '</div></aside>'
    )


def render_page_nav(slug: str) -> str:
    idx = ORDER.index(slug)
    prev_slug = ORDER[idx - 1] if idx > 0 else None
    next_slug = ORDER[idx + 1] if idx + 1 < len(ORDER) else None
    parts = []
    if prev_slug:
        parts.append(
            f'<a class="prev" href="{prev_slug}.html"><span class="dir">Previous</span>'
            f'{html.escape(PAGE_META[prev_slug][0])}</a>'
        )
    else:
        parts.append("<span></span>")
    if next_slug:
        parts.append(
            f'<a class="next" href="{next_slug}.html"><span class="dir">Next</span>'
            f'{html.escape(PAGE_META[next_slug][0])}</a>'
        )
    else:
        parts.append("<span></span>")
    return '<nav class="page-nav" aria-label="Page navigation">' + "".join(parts) + "</nav>"


def page_canonical_url(slug: str) -> str:
    return f"{DOCS_URL}/" if slug == "index" else f"{DOCS_URL}/{slug}.html"


def build_json_ld(slug: str, page: dict, canonical_url: str) -> str:
    org = {
        "@type": "Organization",
        "@id": f"{WEBSITE_URL}/#organization",
        "name": "Scruple",
        "url": f"{WEBSITE_URL}/",
        "logo": f"{DOCS_URL}/assets/icon-512.png",
        "sameAs": [GITHUB_URL, f"{WEBSITE_URL}/", f"{EXPLORER_URL}/"],
    }
    if slug == "index":
        payload = {
            "@context": "https://schema.org",
            "@graph": [
                org,
                {
                    "@type": "WebSite",
                    "@id": f"{DOCS_URL}/#website",
                    "url": f"{DOCS_URL}/",
                    "name": SITE_NAME,
                    "description": page["description"],
                    "publisher": {"@id": f"{WEBSITE_URL}/#organization"},
                },
            ],
        }
    else:
        payload = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "TechArticle",
                    "headline": page["title"],
                    "name": f'{page["title"]} — {SITE_NAME}',
                    "description": page["description"],
                    "url": canonical_url,
                    "image": OG_IMAGE_URL,
                    "inLanguage": "en",
                    "author": {"@type": "Organization", "name": "Scruple", "url": f"{WEBSITE_URL}/"},
                    "publisher": {
                        "@type": "Organization",
                        "name": "Scruple",
                        "logo": {"@type": "ImageObject", "url": f"{DOCS_URL}/assets/icon-512.png"},
                    },
                    "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": f"{DOCS_URL}/"},
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": f"{DOCS_URL}/"},
                        {"@type": "ListItem", "position": 2, "name": page["title"], "item": canonical_url},
                    ],
                },
            ],
        }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def layout(slug: str, page: dict) -> str:
    toc_html = render_toc(page["toc"])
    content = page["content"]
    title = page["title"]
    description = page["description"]
    lead = page["lead"]
    canonical_url = page_canonical_url(slug)
    og_type = "website" if slug == "index" else "article"
    full_title = (
        "Scruple Documentation — Post-Quantum CPU-Mined Currency (XSL / ℈)"
        if slug == "index"
        else f"{title} — {SITE_NAME}"
    )
    json_ld = build_json_ld(slug, page, canonical_url)
    if slug == "index":
        header_block = ""
    else:
        header_block = (
            f'<p class="page-kicker">{html.escape(title)}</p>'
            f'<h1>{html.escape(title)}</h1>'
            f'<p class="page-lead">{lead}</p>'
        )
    return f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="robots" content="index, follow">
<meta name="author" content="Scruple">
<meta name="theme-color" content="#070b0e">
<link rel="canonical" href="{html.escape(canonical_url)}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{html.escape(canonical_url)}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="{OG_IMAGE_URL}">
<meta property="og:image:secure_url" content="{OG_IMAGE_URL}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(OG_IMAGE_ALT)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(full_title)}">
<meta name="twitter:description" content="{html.escape(description)}">
<meta name="twitter:image" content="{OG_IMAGE_URL}">
<meta name="twitter:image:alt" content="{html.escape(OG_IMAGE_ALT)}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32x32.png" sizes="32x32" type="image/png">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png" sizes="180x180">
<link rel="manifest" href="site.webmanifest">
<script type="application/ld+json">{json_ld}</script>
<script>
(function () {{
  try {{
    var t = localStorage.getItem("scruple-docs-theme");
    if (t !== "light" && t !== "dark") {{
      t = window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
    }}
    document.documentElement.setAttribute("data-theme", t);
  }} catch (e) {{}}
}})();
</script>
<link rel="stylesheet" href="{asset_url("style.css")}">
<script src="{asset_url("search-index.js")}" defer></script>
<script src="{asset_url("app.js")}" defer></script>
</head>
<body>
<a class="skip-link" href="#content">Skip to content</a>
<header class="topbar">
  <button class="icon-btn hamburger" id="nav-open" type="button" aria-label="Open navigation" aria-expanded="false">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
  </button>
  <a class="brand" href="index.html"><span class="sigil">℈</span>Scruple <small>Docs</small></a>
  <span class="topbar-spacer"></span>
  <nav class="topbar-links" aria-label="Scruple sites">
    <a class="topbar-link" href="{WEBSITE_URL}" target="_blank" rel="noreferrer">Website <span aria-hidden="true">↗</span></a>
    <a class="topbar-link" href="{EXPLORER_URL}" target="_blank" rel="noreferrer">Explorer <span aria-hidden="true">↗</span></a>
  </nav>
  <button class="search-trigger" id="search-trigger" type="button" aria-label="Search documentation">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
    <span>Search documentation…</span><kbd>/</kbd>
  </button>
  <span class="version-pill"><span class="dot"></span>{VERSION}</span>
  <button class="icon-btn" id="theme-toggle" type="button" aria-label="Toggle theme"></button>
</header>
<div class="sidebar-scrim" id="sidebar-scrim"></div>
{render_sidebar(slug)}
<div class="layout">
  <main class="main" id="content">
    <div class="content-wrap">
      <article class="article">
        {header_block}
        {content}
        {render_page_nav(slug)}
        <footer class="doc-footer">
          <p>{SITE_NAME} · {VERSION} · Mainnet candidate</p>
          <p class="doc-footer-links">
            <a href="{WEBSITE_URL}" target="_blank" rel="noreferrer">scruple.money</a>
            <a href="{EXPLORER_URL}" target="_blank" rel="noreferrer">explorer.scruple.money</a>
            <a href="{GITHUB_URL}" target="_blank" rel="noreferrer">GitHub</a>
          </p>
          <p>Scruple is alpha software. Verify commands against <code>--help</code> and the protocol specification before relying on them.</p>
        </footer>
      </article>
      {toc_html}
    </div>
  </main>
</div>
<div class="search-overlay" id="search-overlay" aria-hidden="true">
  <div class="search-panel" role="dialog" aria-modal="true" aria-label="Search documentation">
    <div class="search-field">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
      <input id="search-input" type="search" placeholder="Search methods, commands, concepts…" autocomplete="off" spellcheck="false">
      <kbd>Esc</kbd>
      <button class="icon-btn" id="search-close" type="button" aria-label="Close search">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>
      </button>
    </div>
    <div class="search-results" id="search-results"></div>
    <div class="search-hint">↑ ↓ to navigate · Enter to open · / or Ctrl K to search</div>
  </div>
</div>
</body>
</html>
"""


def load_pages() -> dict:
    pages = {}
    for slug in ORDER:
        mod = importlib.import_module(f"content.{slug.replace('-', '_')}")
        content, toc = add_heading_ids(mod.CONTENT)
        content = wrap_tables(content)
        pages[slug] = {
            "title": mod.TITLE,
            "description": mod.DESCRIPTION,
            "lead": mod.LEAD,
            "content": content,
            "toc": toc,
        }
    return pages


def main() -> None:
    pages = load_pages()
    index = build_search_index(pages)
    search_js = (
        "window.SCRUPLE_SEARCH_INDEX = "
        + json.dumps(index, ensure_ascii=False, separators=(",", ":"))
        + ";\n"
    )
    for name in ("style.css", "app.js"):
        data = (ROOT / "assets" / name).read_bytes()
        ASSET_VERSIONS[name] = hashlib.sha256(data).hexdigest()[:10]
    ASSET_VERSIONS["search-index.js"] = hashlib.sha256(search_js.encode("utf-8")).hexdigest()[:10]

    for slug, page in pages.items():
        out = ROOT / f"{slug}.html"
        out.write_text(layout(slug, page), encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")
    (ROOT / "assets" / "search-index.js").write_text(search_js, encoding="utf-8")
    print(f"wrote assets/search-index.js ({len(index)} entries)")

    robots_txt = f"User-agent: *\nAllow: /\n\nSitemap: {DOCS_URL}/sitemap.xml\n"
    (ROOT / "robots.txt").write_text(robots_txt, encoding="utf-8")
    print("wrote robots.txt")

    sitemap_urls = []
    for slug in ORDER:
        loc = page_canonical_url(slug)
        priority = "1.0" if slug == "index" else "0.8"
        sitemap_urls.append(
            f"  <url>\n    <loc>{html.escape(loc)}</loc>\n    <changefreq>weekly</changefreq>\n    <priority>{priority}</priority>\n  </url>"
        )
    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(sitemap_urls)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")
    print(f"wrote sitemap.xml ({len(ORDER)} urls)")

    manifest = {
        "name": "Scruple Documentation",
        "short_name": "Scruple Docs",
        "description": "Documentation for Scruple (XSL / ℈): node, RandomX miner, HD SQIsign wallet, multisig, and JSON-RPC API.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#070b0e",
        "theme_color": "#070b0e",
        "icons": [
            {"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "assets/favicon.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
    }
    (ROOT / "site.webmanifest").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("wrote site.webmanifest")


if __name__ == "__main__":
    main()
