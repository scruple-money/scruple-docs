TITLE = "ScruplePay"
DESCRIPTION = "Self-hosted payment processor and hosted checkout server for Scruple (XSL / ℈) with watch-only cold wallets, optional 2FA hot wallets, REST API, HMAC webhooks, and native MCP server."
LEAD = "Open-source, self-hosted payment processor and hosted checkout server for accepting Scruple (XSL / ℈) directly against your own validating node."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">Dedicated ScruplePay portal</span>
  <p>ScruplePay has a dedicated microsite and full API reference at <a href="https://pay.scruple.money" target="_blank" rel="noopener noreferrer">pay.scruple.money</a> and source code at <a href="https://github.com/scruple-money/scruple-pay" target="_blank" rel="noopener noreferrer">github.com/scruple-money/scruple-pay</a>. This page summarizes deployment, wallet modes, webhooks, and MCP integration.</p>
</div>

<h2>What ScruplePay is</h2>

<p><strong>ScruplePay</strong> runs as a single Rust binary backed by SQLite (WAL mode) and a compiled Svelte 5 admin &amp; checkout UI, integrating with an embedded or external unmodified <code>scruple node --txindex</code>. Merchants can run strictly non-custodial watch-only cold storage with zero private keys on the server, or opt into a per-store encrypted HD hot wallet gated by mandatory TOTP 2FA.</p>

<div class="grid">
  <div class="card">
    <span class="tag">Checkout</span>
    <h4>Hosted checkout (<code>/i/:id</code>)</h4>
    <p>Offline QR codes (<code>scruple:&lt;addr&gt;?amount=&lt;xsl&gt;</code>), live Server-Sent Events (SSE) payment tracking, instant 0-conf settlement by default (configurable 0&ndash;12 confs), and double-spend warnings.</p>
  </div>
  <div class="card">
    <span class="tag">API &amp; Webhooks</span>
    <h4>REST API &amp; signed webhooks</h4>
    <p>Scoped Bearer API keys (<code>sp_...</code>), OpenAPI 3.1 spec at <code>/api/v1/openapi.json</code>, interactive docs at <code>/api/docs</code>, and HMAC-SHA256 webhooks with 8 exponential retries.</p>
  </div>
  <div class="card">
    <span class="tag">AI Agents</span>
    <h4>Native MCP server (<code>/mcp</code>)</h4>
    <p>Streamable HTTP JSON-RPC 2.0 endpoint letting AI agents create/inspect invoices, check node health, and manage webhooks without ever touching wallet seeds or send capabilities.</p>
  </div>
  <div class="card">
    <span class="tag">Security</span>
    <h4>TOTP 2FA &amp; SSRF hardening</h4>
    <p>RFC 6238 authenticator 2FA with atomic anti-replay, Argon2id passwords, CSRF protection, DNS-pinned SSRF-safe webhooks, and non-root containers.</p>
  </div>
</div>

<h2>Wallet modes</h2>

<p>Because post-quantum SQIsign has no homomorphic xpub or view-key derivation (and <code>scruple node</code> exposes zero wallet RPCs), ScruplePay supports three per-store wallet modes:</p>

<table>
<thead><tr><th>Mode</th><th>Server keys</th><th>Unique addr / invoice</th><th>Built-in Send / Sweep</th><th>Best for</th></tr></thead>
<tbody>
<tr><td><code>address_pool</code></td><td><strong>None (Cold / Watch-Only)</strong></td><td>Yes (pre-imported pool)</td><td>No</td><td>Production stores prioritizing cold-storage security (recommended).</td></tr>
<tr><td><code>static_address</code></td><td><strong>None (Cold / Watch-Only)</strong></td><td>No (unique amount enforced)</td><td>No</td><td>Treasury / native <code>v2</code> M-of-N multisig vaults (<code>xsl1z...</code>) &amp; low concurrency.</td></tr>
<tr><td><code>hot_wallet</code></td><td><strong>AES-256-GCM encrypted seed</strong></td><td>Yes (BIP-39 HD auto-derive)</td><td>Yes (<strong>Owner + live 2FA</strong>)</td><td>Zero-maintenance automatic address derivation &amp; operational balances.</td></tr>
</tbody>
</table>

<ul>
  <li><strong>Watch-only address pool:</strong> Generate offline <code>xsl1p...</code> addresses with <code>scruple wallet new</code> / <code>scruple wallet list --network mainnet</code> and import them in <strong>Admin &rarr; Wallet</strong>. ScruplePay validates Bech32m checksums, skips addresses already seen via <code>seen_addresses</code>, assigns one fresh address per invoice, and alerts below <code>low_pool_threshold</code> (default <code>20</code>).</li>
  <li><strong>Watch-only static / multisig vault:</strong> Receive directly into a single cold <code>xsl1p...</code> or native M-of-N <code>xsl1z...</code> vault. Concurrent active invoices on the same static address with identical <code>amount_grains</code> are rejected (<code>409 Conflict</code>) to guarantee unambiguous attribution.</li>
  <li><strong>Optional hot wallet:</strong> Derives fresh even HD receive addresses per invoice using the exact <code>scruple-hd-v1</code> scheme. Only the 64-byte master seed is stored (AES-256-GCM encrypted); signing keys are derived ephemerally into zeroized RAM and every send strictly requires store <code>owner</code>/<code>admin</code> privileges plus a live 6-digit TOTP code (recovery codes are never accepted for sends).</li>
</ul>

<h2>Quickstart (Docker Compose)</h2>

<p>The default Compose stack boots both an upstream validating <code>scruple node --txindex</code> (with internal-only RPC and shared mode-<code>0600</code> <code>.cookie</code>) and <code>scruple-pay</code>:</p>

<pre><code class="language-bash">git clone https://github.com/scruple-money/scruple-pay.git
cd scruple-pay
cp .env.example .env
# Edit .env to set SCRUPLEPAY_PUBLIC_URL (and SCRUPLE_NETWORK if using testnet/devnet)
docker compose up -d</code></pre>

<ol>
  <li>Confirm both containers are healthy with <code>docker compose ps</code>.</li>
  <li>Open <code>http://localhost:8080</code> (or your configured <code>SCRUPLEPAY_PUBLIC_URL</code>) to complete first-run admin setup and create a store.</li>
  <li>Configure a store wallet under <strong>Store &rarr; Wallet</strong>. If using a hot wallet, enable <strong>TOTP 2FA</strong> under <strong>Account Security</strong> (<code>/admin/security</code>) before sending coins.</li>
</ol>

<p>To connect to an existing external Scruple node (must run with <code>--txindex</code>, mutually exclusive with <code>--prune</code>), configure <code>SCRUPLE_RPC_URL</code> and mount <code>.cookie</code> (or set <code>SCRUPLE_RPC_TOKEN</code>) and run:</p>

<pre><code class="language-bash">docker compose -f docker-compose.external-node.yml up -d</code></pre>

<div class="callout danger">
  <span class="callout-title">Back up <code>.master_key</code> and your 24-word phrase</span>
  <p>On first boot, if <code>SCRUPLEPAY_MASTER_KEY</code> is unset, ScruplePay generates a 32-byte key in <code>&lt;SCRUPLEPAY_DATA_DIR&gt;/.master_key</code> (mode <code>0600</code>). Losing this master key makes AES-256-GCM encrypted hot-wallet seeds, TOTP secrets, webhook secrets, and external RPC tokens in <code>scruplepay.db</code> unreadable. If using a hot wallet, also keep an offline paper/metal backup of the 24-word BIP-39 phrase shown once at creation.</p>
</div>

<h2>REST API &amp; webhooks</h2>

<p>Create scoped Bearer API keys (<code>sp_...</code>) under <strong>Admin &rarr; API Keys</strong> with granular scopes: <code>store:read</code>, <code>invoices:read</code>, <code>invoices:write</code>, <code>webhooks:manage</code>, and <code>mcp:access</code>. Interactive docs live at <code>GET /api/docs</code> and the OpenAPI 3.1 schema at <code>GET /api/v1/openapi.json</code>.</p>

<pre><code class="language-bash"># Create an invoice (specify exact decimal amount_xsl or integer amount_grains &gt;= 5000)
curl -sS -X POST "https://pay.example.com/api/v1/stores/${STORE_ID}/invoices" \
  -H "Authorization: Bearer sp_your_api_key_here" \
  -H "Content-Type: application/json" \
  -d '{
    "amount_xsl": "2.5",
    "order_id": "ORD-1042",
    "description": "Mechanical Keyboard",
    "expiry_secs": 900,
    "redirect_url": "https://shop.example.com/orders/ORD-1042/thanks"
  }'</code></pre>

<p>Redirect customers to the returned <code>checkout_url</code> (<code>{SCRUPLEPAY_PUBLIC_URL}/i/{invoice_id}</code>). Invoices progress through <code>new</code> &rarr; <code>processing</code> &rarr; <code>settled</code> (at 0-conf by default unless <code>double_spend_detected</code> is true or <code>required_confirmations</code> is raised to 1&ndash;12), <code>expired</code>, or <code>invalid</code>.</p>

<h3>Webhook signature verification</h3>

<p>ScruplePay signs every webhook event (<code>invoice.created</code>, <code>invoice.processing</code>, <code>invoice.settled</code>, <code>invoice.expired</code>, <code>invoice.invalid</code>, <code>webhook.test</code>) using the endpoint's <code>whsec_...</code> secret and delivers up to 8 exponential retries (<code>0s</code>, <code>+30s</code>, <code>+2m</code>, <code>+10m</code>, <code>+30m</code>, <code>+2h</code>, <code>+6h</code>, <code>+12h</code>):</p>

<ul>
  <li><code>X-ScruplePay-Event</code> &mdash; event name (e.g. <code>invoice.settled</code>)</li>
  <li><code>X-ScruplePay-Delivery</code> &mdash; unique delivery ID (<code>whd_...</code>)</li>
  <li><code>X-ScruplePay-Timestamp</code> &mdash; Unix timestamp in seconds (reject stale timestamps, e.g. &gt; 300 s skew)</li>
  <li><code>X-ScruplePay-Sig</code> &mdash; <code>sha256=&lt;hex(HMAC-SHA256(secret, "{timestamp}.{raw_body}"))&gt;</code></li>
</ul>

<h2>Native MCP server (<code>/mcp</code>)</h2>

<p>ScruplePay exposes a Streamable HTTP Model Context Protocol server at <code>POST /mcp</code> authenticated with a Bearer key holding <code>mcp:access</code> plus the relevant domain scopes. MCP endpoints can never access wallet seeds or send coins.</p>

<pre><code class="language-json">{
  "mcpServers": {
    "scruplepay": {
      "type": "http",
      "url": "https://pay.example.com/mcp",
      "headers": {
        "Authorization": "Bearer sp_your_mcp_api_key_here"
      }
    }
  }
}</code></pre>

<table>
<thead><tr><th>MCP Tool</th><th>Required Scope</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>get_store_info</code></td><td><code>store:read</code></td><td>Store configuration, wallet mode, and address pool counts.</td></tr>
<tr><td><code>create_invoice</code></td><td><code>invoices:write</code></td><td>Create an invoice and return <code>checkout_url</code>, <code>payment_address</code>, and <code>payment_uri</code>.</td></tr>
<tr><td><code>get_invoice</code></td><td><code>invoices:read</code></td><td>Fetch invoice status, confirmations, and detected payments.</td></tr>
<tr><td><code>list_invoices</code></td><td><code>invoices:read</code></td><td>Filter and list store invoices by status or <code>order_id</code>.</td></tr>
<tr><td><code>get_node_and_wallet_status</code></td><td><code>store:read</code></td><td>Live Scruple node sync/height/network/dsproofs and wallet pool health.</td></tr>
<tr><td><code>list_webhooks</code></td><td><code>webhooks:manage</code></td><td>List store webhooks and delivery summary.</td></tr>
<tr><td><code>create_webhook</code></td><td><code>webhooks:manage</code></td><td>Register a webhook endpoint and return its signing secret.</td></tr>
<tr><td><code>test_webhook</code></td><td><code>webhooks:manage</code></td><td>Dispatch a signed <code>webhook.test</code> event immediately.</td></tr>
</tbody>
</table>
"""
