# Scruple Docs

A self-contained static documentation site for **Scruple** (XSL / ℈), a
post-quantum, CPU-mineable UTXO cryptocurrency.

The site is plain HTML, CSS, and JavaScript. There is no framework, no npm
install, and no runtime dependency beyond a static file server.

## Build

```bash
python3 build.py
```

This writes the HTML pages and `assets/search-index.js` from the content
modules in `content/`.

## Serve locally

```bash
python3 -m http.server 8080
```

Then open <http://127.0.0.1:8080/>.

Any static host works: GitHub Pages, Netlify, Cloudflare Pages, S3, nginx, or a
local file server. The generated pages use relative paths, so they also work
from a subdirectory.

## Deploy

The site is live at <https://docs.scruple.money> on a Proxmox LXC
(`scruple-docs`, CT 239, `192.168.0.78`) running nginx behind a Cloudflare
Tunnel. The project website is <https://scruple.money> and the testnet block
explorer is <https://explorer.scruple.money>. To rebuild and redeploy:

```bash
./deploy.sh
```

The script builds the site, copies it to `/opt/scruple-docs` on the container,
and reloads nginx. The container is unprivileged, starts on boot, and does not
expose any public ports; only the Cloudflare Tunnel can reach it.

## Project layout

| Path | Purpose |
| --- | --- |
| `build.py` | Static site generator: layout, navigation, TOC, search index |
| `content/index.py` | Landing page and documentation map |
| `content/getting_started.py` | Build and first-run devnet walkthrough |
| `content/node.py` | Node operation, networking, storage, deployment |
| `content/mining.py` | RandomX solo mining and external miners |
| `content/gui.py` | Desktop wallet and embedded node |
| `content/wallet.py` | HD wallet, encryption, coin control, sending |
| `content/multisig.py` | Native `xsl2:` vaults and offline cosigning |
| `content/rpc.py` | Full 17-method RPC reference |
| `content/cli.py` | Complete CLI command and flag reference |
| `content/protocol.py` | Consensus, wire format, PoW, LWMA, P2P |
| `content/security.py` | Threat model and hardening checklist |
| `content/faq.py` | Common errors, causes, and fixes |
| `assets/style.css` | Theme, layout, typography, responsive rules |
| `assets/app.js` | Theme toggle, mobile nav, search, copy buttons, TOC |

## Editing

Each content module defines:

```python
TITLE = "Page title"
DESCRIPTION = "Meta description for search engines and link previews."
LEAD = "One-sentence introduction shown under the page title."
CONTENT = r"""
  ...HTML...
"""
```

Use `<h2>` and `<h3>` for sections. The build automatically adds heading IDs and
builds the right-hand table of contents and search index. Explicit IDs such as
`<h2 id="method-name">` are preserved, which keeps RPC anchors stable.

Add a new page by:

1. Creating `content/<slug>.py` with the four fields above.
2. Adding the page to `NAV` and `PAGE_META` in `build.py`.
3. Running `python3 build.py`.

## Features

- Dark and light themes with system preference detection and a persisted choice
- Responsive layout with a collapsible mobile navigation drawer
- Client-side search over 280+ sections (`/` or `Ctrl+K`)
- Right-hand TOC with scrollspy and stable heading anchors
- Copy buttons on every code block
- No external fonts, scripts, or network requests

## Accuracy

The reference pages are based on the Scruple source at
<https://github.com/scruple-money/scruple>, including `src/rpc.rs`, `src/main.rs`,
`src/wallet.rs`, `src/p2p.rs`, `src/params.rs`, `SPEC.md`, and `README.md`.

Scruple is alpha software. Verify commands against `scruple --help` and the
protocol specification before relying on them, and never share a recovery
phrase, wallet passphrase, RPC cookie, or private key.
