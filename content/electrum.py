TITLE = "Electrum & Public RPC"
DESCRIPTION = "Connect to public Scruple Electrum JSON-RPC 2.0 / WebSocket endpoints (electrum.scruple.money) or self-host scruple-electrum for light wallets, browser extensions, and SPV apps."
LEAD = "Public JSON-RPC 2.0 / WebSocket endpoints at electrum.scruple.money and the self-hosted scruple-electrum indexer for light wallets and apps."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">Public JSON-RPC 2.0 vs. local node RPC</span>
  <p>A Scruple full node's built-in <a href="rpc.html">JSON-RPC API</a> uses a custom cookie-authenticated HTTP protocol intended strictly for localhost or private LANs. For public light wallets, mobile apps, browser extensions, and explorers, use <strong><code>scruple-electrum</code></strong>, which speaks standard <strong>JSON-RPC 2.0</strong> over HTTPS and WebSockets with batching, real-time push subscriptions, and off-node SQIsign pre-verification.</p>
</div>

<h2>Public endpoints (<code>electrum.scruple.money</code>)</h2>

<p>The public mainnet <code>scruple-electrum</code> endpoint is hosted at <strong><code>electrum.scruple.money</code></strong> with automatic TLS and CORS enabled for browser extensions and web apps.</p>

<table>
<thead><tr><th>Endpoint</th><th>Transport</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>wss://electrum.scruple.money/ws</code></td><td>WebSocket (JSON-RPC 2.0)</td><td><strong>Recommended</strong> for mobile wallets and extensions. Supports all query methods, batch arrays (up to 100 calls), and live push subscriptions.</td></tr>
<tr><td><code>https://electrum.scruple.money/</code></td><td>HTTPS <code>POST</code> (JSON-RPC 2.0)</td><td>Stateless single or batch JSON-RPC 2.0 requests with CORS headers. Subscription methods are rejected over HTTP.</td></tr>
<tr><td><code>https://electrum.scruple.money/health</code></td><td>HTTPS <code>GET</code></td><td>Readiness probe returning sync status, indexed height, node height, and tip hash.</td></tr>
</tbody>
</table>

<h3>Quick queries against <code>electrum.scruple.money</code></h3>

<pre><code class="language-bash"># 1. Check sync status and tip height
curl -sS https://electrum.scruple.money/health | jq .

# 2. Fetch network consensus parameters and server limits
curl -sS https://electrum.scruple.money/ \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"server.features","params":[]}' | jq .

# 3. Query mature, immature, and unconfirmed balance (in grains; 1 XSL = 100,000,000 grains)
curl -sS https://electrum.scruple.money/ \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"blockchain.address.get_balance","params":["xsl1p..."]}' | jq .

# 4. Batch multiple requests in a single HTTP POST or WebSocket frame
curl -sS https://electrum.scruple.money/ \
  -H 'Content-Type: application/json' \
  -d '[
    {"jsonrpc":"2.0","id":1,"method":"blockchain.estimatefee","params":[1]},
    {"jsonrpc":"2.0","id":2,"method":"mempool.get_fee_histogram","params":[]},
    {"jsonrpc":"2.0","id":3,"method":"blockchain.dsproof.list","params":[]}
  ]' | jq .</code></pre>

<div class="callout warn">
  <span class="callout-title">Public endpoint privacy &amp; rate limits</span>
  <p>Public Electrum endpoints are convenient for getting started, but querying addresses against a third-party server reveals which addresses belong to the same client IP, and public endpoints enforce per-IP rate limits (default <code>50 req/s</code> queries, <code>2 req/s</code> broadcasts, returning HTTP <code>429</code> / JSON-RPC <code>-32003</code>). For full privacy and zero rate limits, self-host <code>scruple-electrum</code> against your own node.</p>
</div>

<h2>What <code>scruple-electrum</code> is</h2>

<p><a href="https://github.com/scruple-money/scruple-electrum" target="_blank" rel="noopener noreferrer"><code>scruple-electrum</code></a> is a pure-Rust Electrum indexer and JSON-RPC 2.0 / WebSocket server built natively for Scruple's cryptographic and ledger primitives. It connects to an unmodified local <code>scruple</code> node over loopback HTTP RPC (automatically reloading <code>.cookie</code> on node restarts) and maintains its own persistent ACID <code>redb</code> index (<code>index.redb</code>) with per-block undo logs for atomic multi-block reorg rollbacks.</p>

<div class="grid">
  <div class="card">
    <span class="tag">Indexing</span>
    <h4>Sub-millisecond <code>redb</code> index</h4>
    <p>Indexes headers, active UTXOs, per-address UTXO sets, newest-first paginated history, raw transactions, and dual-root Merkle proofs without locking the full node.</p>
  </div>
  <div class="card">
    <span class="tag">Wallets</span>
    <h4>Fast HD wallet sync</h4>
    <p>Deterministic BLAKE3 status hashes (<code>scruple-electrum-status-v1</code>) let mobile wallets check 100+ derived addresses in one WebSocket batch.</p>
  </div>
  <div class="card">
    <span class="tag">Verification</span>
    <h4>SPV proofs &amp; 0-conf DSProofs</h4>
    <p>Serves dual-root Merkle proofs (<code>tx_branch</code> + <code>wt_root</code>) verifiable against 85-byte headers, FSS-RBF fee bumps, and live 0-conf double-spend proof alerts.</p>
  </div>
  <div class="card">
    <span class="tag">Hardening</span>
    <h4>Off-node SQIsign pre-verification</h4>
    <p>Validates transaction syntax, UTXOs, fees, dust, and full SQIsign signatures in worker threads before forwarding broadcasts to your full node.</p>
  </div>
</div>

<h2>Address formats &amp; status hashes</h2>

<p>All <code>blockchain.address.*</code> methods accept any of three address representations:</p>

<ul>
  <li><strong>Canonical 64-character lowercase hex <code>addr_hash</code></strong> (recommended for compact batching and privacy-neutral wire identifiers).</li>
  <li><strong>BIP-350 Bech32m address</strong> matching the server's active network (<code>xsl1p...</code> / <code>xsl1z...</code> on mainnet, <code>txsl1...</code> on testnet, <code>dxsl1...</code> on devnet). Network mismatches return error <code>-32006</code>.</li>
  <li><strong>Legacy unchecksummed hex address:</strong> <code>xsl1:&lt;64-hex&gt;</code> or <code>xsl2:&lt;64-hex&gt;</code>.</li>
</ul>

<p>Regardless of input format, WebSocket push notifications for <code>blockchain.address.subscribe</code> always emit the normalized 64-character lowercase hex <code>addr_hash</code> as <code>params[0]</code>, paired with a deterministic BLAKE3 status hash (<code>scruple-electrum-status-v1</code>) computed over sorted confirmed <code>(txid, height)</code> and unconfirmed <code>(txid, -1)</code> entries (or <code>null</code> if the address has never been seen).</p>

<h2>SPV dual-root Merkle proofs</h2>

<p>Scruple's 85-byte block header commits to both non-malleable <code>txid</code>s and full-witness <code>wtxid</code>s via <code>BLAKE3("scruple-block-root-v1" || tx_root || wt_root)</code>. Calling <code>blockchain.transaction.get_merkle</code> returns <code>{ block_height, pos, tx_branch, wt_root }</code>, allowing an SPV client to hash from <code>BLAKE3("scruple-merkle-leaf" || txid)</code> up through <code>tx_branch</code>, combine with <code>wt_root</code>, and confirm equality with <code>header.merkle_root</code>.</p>

<h2>JSON-RPC 2.0 method reference</h2>

<p>Parameters may be passed as canonical positional JSON arrays (shown below). See <code>PROTOCOL.md</code> in the <a href="https://github.com/scruple-money/scruple-electrum" target="_blank" rel="noopener noreferrer"><code>scruple-electrum</code> repository</a> for complete response schemas.</p>

<table>
<thead><tr><th>Method</th><th>Params</th><th>Transport</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>server.version</code></td><td><code>[client?, proto?]</code></td><td>HTTP / WS</td><td>Negotiate client/server version (returns <code>["scruple-electrum/0.1.0", "1.0"]</code>).</td></tr>
<tr><td><code>server.ping</code></td><td><code>[]</code></td><td>HTTP / WS</td><td>Keepalive / latency probe (returns <code>null</code>).</td></tr>
<tr><td><code>server.features</code></td><td><code>[]</code></td><td>HTTP / WS</td><td>Network consensus parameters, genesis hash, dust floor, maturity, and server batch/sub limits.</td></tr>
<tr><td><code>blockchain.headers.subscribe</code></td><td><code>[]</code></td><td>WS only</td><td>Return current tip header and push new tips (including reorgs).</td></tr>
<tr><td><code>blockchain.block.header</code></td><td><code>[height]</code></td><td>HTTP / WS</td><td>Fetch a single 85-byte <code>HeaderSummary</code> by height.</td></tr>
<tr><td><code>blockchain.block.headers</code></td><td><code>[start_height, count]</code></td><td>HTTP / WS</td><td>Fetch up to <code>2000</code> contiguous block headers for SPV header sync.</td></tr>
<tr><td><code>blockchain.address.subscribe</code></td><td><code>[address]</code></td><td>WS only</td><td>Return current <code>status_hash</code> (or <code>null</code>) and push updates on confirmed or mempool activity.</td></tr>
<tr><td><code>blockchain.address.unsubscribe</code></td><td><code>[address]</code></td><td>WS only</td><td>Cancel an active address subscription on the current WebSocket connection.</td></tr>
<tr><td><code>blockchain.address.get_balance</code></td><td><code>[address]</code></td><td>HTTP / WS</td><td>Confirmed (split into <code>confirmed_mature</code> + <code>confirmed_immature</code>) and signed <code>unconfirmed</code> mempool delta in grains.</td></tr>
<tr><td><code>blockchain.address.listunspent</code></td><td><code>[address]</code></td><td>HTTP / WS</td><td>All confirmed UTXOs with positional <code>outpoint</code>, <code>mature</code>, and <code>spent_in_mempool</code> flags.</td></tr>
<tr><td><code>blockchain.address.get_history</code></td><td><code>[address, offset?, limit?]</code></td><td>HTTP / WS</td><td>Paginated newest-first transaction history (unconfirmed first; default <code>limit=100</code>, max <code>1000</code>).</td></tr>
<tr><td><code>blockchain.address.get_mempool</code></td><td><code>[address]</code></td><td>HTTP / WS</td><td>Unconfirmed mempool transactions touching the address, including <code>double_spend_detected</code>.</td></tr>
<tr><td><code>blockchain.transaction.get</code></td><td><code>[tx_hash, verbose?]</code></td><td>HTTP / WS</td><td>Raw transaction hex (<code>verbose=false</code>) or decoded inputs, outputs, confirmations, and fee details.</td></tr>
<tr><td><code>blockchain.transaction.get_merkle</code></td><td><code>[tx_hash, height?]</code></td><td>HTTP / WS</td><td>Dual-root Merkle inclusion proof (<code>tx_branch</code> + <code>wt_root</code>) for a confirmed transaction.</td></tr>
<tr><td><code>blockchain.transaction.broadcast</code></td><td><code>[tx_hex, fast_fluff?]</code></td><td>HTTP / WS</td><td>Off-node SQIsign pre-verify and broadcast a signed transaction (optional Dandelion++ <code>fast_fluff</code>).</td></tr>
<tr><td><code>blockchain.transaction.bump</code></td><td><code>[bump_hex]</code></td><td>HTTP / WS</td><td>Pre-validate and broadcast an Ownership-Proven FSS-RBF <code>TxBump</code> bundle.</td></tr>
<tr><td><code>blockchain.estimatefee</code></td><td><code>[target_blocks?]</code></td><td>HTTP / WS</td><td>Estimated fee rate in grains/byte (default <code>1</code> block, clamped <code>1..=100</code>, floor <code>1.0</code>).</td></tr>
<tr><td><code>mempool.get_fee_histogram</code></td><td><code>[]</code></td><td>HTTP / WS</td><td>Mempool fee-rate histogram as <code>[[fee_rate, cumulative_bytes], ...]</code>.</td></tr>
<tr><td><code>blockchain.dsproof.list</code></td><td><code>[]</code></td><td>HTTP / WS</td><td>List all active 0-conf double-spend fraud proofs tracked by the node.</td></tr>
<tr><td><code>blockchain.dsproof.subscribe</code></td><td><code>[]</code></td><td>WS only</td><td>Return active DSProofs and stream real-time 0-conf double-spend alerts.</td></tr>
</tbody>
</table>

<h3>JSON-RPC 2.0 error codes</h3>

<table>
<thead><tr><th>Code</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><code>-32700</code> / <code>-32600</code></td><td>Parse error, invalid JSON-RPC 2.0 request, or subscription method called over HTTP.</td></tr>
<tr><td><code>-32601</code> / <code>-32602</code></td><td>Method not found or invalid parameters.</td></tr>
<tr><td><code>-32001</code></td><td>Resource not found (header, block, transaction, or Merkle proof).</td></tr>
<tr><td><code>-32002</code></td><td>Transaction or FSS-RBF bump rejected (validation or node policy failure).</td></tr>
<tr><td><code>-32003</code></td><td>Per-IP rate limit exceeded.</td></tr>
<tr><td><code>-32004</code></td><td>Server limit exceeded (batch size or max subscriptions per connection).</td></tr>
<tr><td><code>-32005</code></td><td>Upstream Scruple node unavailable or initial sync incomplete.</td></tr>
<tr><td><code>-32006</code></td><td>Invalid Scruple address or network mismatch.</td></tr>
</tbody>
</table>

<h2>Self-hosting <code>scruple-electrum</code></h2>

<p>Requires <strong>Rust 1.89+</strong> and a C/C++ build toolchain (<code>cmake</code>, <code>g++</code>/<code>clang</code>, <code>pkg-config</code>), or Docker.</p>

<pre><code class="language-bash"># 1. Build scruple-electrum from source
git clone https://github.com/scruple-money/scruple-electrum.git
cd scruple-electrum
cargo build --release

# 2. Ensure your local Scruple full node is running (unpruned recommended)
scruple node --network mainnet --data-dir /var/lib/scruple

# 3. Run scruple-electrum bound to loopback behind a TLS reverse proxy
./target/release/scruple-electrum \
  --network mainnet \
  --listen 127.0.0.1:50001 \
  --node-rpc 127.0.0.1:18332 \
  --node-data-dir /var/lib/scruple \
  --data-dir /var/lib/scruple-electrum \
  --trust-proxy</code></pre>

<h3>Key configuration flags</h3>

<p>Every flag has a matching <code>SCRUPLE_ELECTRUM_*</code> environment variable (CLI flags take precedence):</p>

<table>
<thead><tr><th>CLI Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network</code></td><td><code>mainnet</code></td><td>Active network (<code>mainnet</code>, <code>testnet</code>, or <code>devnet</code>).</td></tr>
<tr><td><code>--listen</code></td><td><code>127.0.0.1:50001</code></td><td>HTTP/WebSocket bind address. Keep on loopback behind Caddy/Nginx TLS.</td></tr>
<tr><td><code>--node-rpc</code></td><td><code>127.0.0.1:18332</code></td><td>Upstream Scruple node RPC (<code>28332</code> on testnet).</td></tr>
<tr><td><code>--node-data-dir</code></td><td>none</td><td>Node data dir for auto-reloading <code>.cookie</code> on HTTP 401.</td></tr>
<tr><td><code>--node-cookie</code></td><td>none</td><td>Explicit <code>.cookie</code> path or literal token (also checks <code>$SCRUPLE_RPC_TOKEN</code>).</td></tr>
<tr><td><code>--data-dir</code></td><td><code>./data-electrum</code></td><td>Directory storing persistent <code>index.redb</code>.</td></tr>
<tr><td><code>--max-connections</code></td><td><code>2048</code></td><td>Global concurrent connection cap (<code>--max-conns-per-ip</code> defaults to <code>32</code>).</td></tr>
<tr><td><code>--max-subs-per-conn</code></td><td><code>1000</code></td><td>Max active WebSocket subscriptions per client connection.</td></tr>
<tr><td><code>--max-batch-size</code></td><td><code>100</code></td><td>Max JSON-RPC 2.0 requests per batch array.</td></tr>
<tr><td><code>--rate-limit-rps</code> / <code>--broadcast-rps</code></td><td><code>50.0</code> / <code>2.0</code></td><td>Sustained per-IP token bucket rates for queries vs. broadcasts/bumps.</td></tr>
<tr><td><code>--trust-proxy</code></td><td><code>false</code></td><td>Trust <code>X-Forwarded-For</code> / <code>X-Real-IP</code> (enable only behind a reverse proxy).</td></tr>
<tr><td><code>--cors-origin</code></td><td><code>*</code></td><td>Allowed CORS origins (<code>*</code> or comma-separated list).</td></tr>
</tbody>
</table>

<div class="callout tip">
  <span class="callout-title">Production templates included</span>
  <p>The <code>deploy/</code> directory in <code>scruple-electrum</code> ships ready-to-use <code>Caddyfile</code> (automatic HTTPS + WSS and private-only <code>/metrics</code> ACL), hardened <code>systemd</code> service unit, <code>Dockerfile</code>, and <code>docker-compose.yml</code>.</p>
</div>
"""
