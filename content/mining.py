TITLE = "Mining"
DESCRIPTION = "Solo-mine or pool-mine Scruple XSL with RandomX on CPU, including continuous mode, Full-Memory mode, scruple-pool-v1 pool mining, multi-rig LAN setup, payout rotation, and external miner integration."
LEAD = "Mine XSL blocks on CPU with RandomX — solo against your own node, across multiple LAN rigs, or connected to an open scruple-pool-v1 mining pool."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">CPU-first proof-of-work</span>
  <p>Scruple uses RandomX with automatic 2,048-block epoch rotation. Validating nodes can run Light mode (~256 MB RAM); miners can enable Full-Memory mode (~2 GB shared dataset) for 5&ndash;10&times; higher CPU hashrate on identical consensus rules. There are no ASIC-specific extensions.</p>
</div>

<h2>Solo mining vs. pool mining</h2>

<div class="grid">
  <div class="card">
    <span class="tag">Solo</span>
    <h4>Solo mining (local node)</h4>
    <p>Mine directly against your own validating node via <code>get_block_template</code> and <code>submit_block</code>. Keep 100% of every 1 XSL block reward plus fees with zero pool fees and per-block payout address rotation. Best if you want full sovereignty or have meaningful hashrate.</p>
  </div>
  <div class="card">
    <span class="tag">Pool · New</span>
    <h4>Pool mining (<code>scruple-pool-v1</code>)</h4>
    <p>Connect <code>scruple mine --pool</code> or <code>scruple-gui</code> directly to any open <code>scruple-pool-v1</code> WebSocket pool without running a local node. Submit shares at lower pool difficulty for steadier payouts on laptops or single desktops.</p>
  </div>
</div>

<h2>Pool mining (<code>scruple-pool-v1</code>)</h2>

<p>Added in <strong>v0.0.6</strong>, Scruple includes a built-in, vendor-neutral <strong><code>scruple-pool-v1</code></strong> JSON-over-WebSocket pool client in both the CLI (<code>scruple mine</code>) and desktop app (<code>scruple-gui</code>). No local node or RPC cookie is required when mining to a pool: the pool supplies block templates, RandomX seed hashes, and disjoint 40-bit worker nonce ranges over <code>wss://</code>.</p>

<h3>CLI pool mining quickstart</h3>

<p>Point <code>--pool</code> at a <code>wss://</code> pool endpoint and provide your payout address with <code>--to</code> (or its alias <code>--address</code>), or pass <code>--wallet</code> to derive an address from your local wallet:</p>

<pre><code class="language-bash"># Mine to a scruple-pool-v1 pool with an explicit Bech32m payout address
./target/release/scruple mine \
  --network mainnet \
  --pool wss://pool.example.com/ws \
  --to xsl1p... \
  --worker laptop-01 \
  --threads 8 \
  --full-mem

# Or use a wallet file (uses the wallet's receive address)
./target/release/scruple mine \
  --network mainnet \
  --pool wss://pool.example.com/ws \
  --wallet ./wallet.json \
  --worker desktop-rig \
  --threads 8 \
  --full-mem</code></pre>

<ul>
  <li><code>--rpc</code> and <code>--cookie</code> are ignored in <code>--pool</code> mode because templates come from the pool over WebSocket.</li>
  <li><code>--blocks</code> conflicts with <code>--pool</code>; pool mining runs continuously until stopped with <code>Ctrl-C</code>.</li>
  <li>The client enforces strict <code>Welcome</code> protocol/network matching (rejecting cross-network pools), validates normative <code>share_difficulty</code>, supports live VarDiff via <code>set_difficulty</code>, and reconnects automatically with jittered backoff.</li>
</ul>

<div class="callout warn">
  <span class="callout-title">Prefer TLS (<code>wss://</code>) for remote pools</span>
  <p>Always prefer <code>wss://</code> over plaintext <code>ws://</code> on non-loopback endpoints. An on-path attacker on unencrypted <code>ws://</code> can tamper with block templates (<code>header_hex</code>) or rewrite your payout address in the <code>hello</code> handshake. Both the CLI and GUI warn when connecting to remote <code>ws://</code> URLs.</p>
</div>

<h3>Pool mining in the Desktop GUI</h3>

<p>In <code>scruple-gui</code>, the Overview Miner card includes a <strong>Solo Node | Pool Mining</strong> toggle. Pool mining lets you manage saved pool profiles (stored locally in <code>&lt;data-dir&gt;/pools.json</code> with zero hardcoded pool URLs), select a worker name and thread count, toggle 2 GB Full-Memory mode, and monitor live connection status, accepted/rejected shares, and current VarDiff share difficulty.</p>

<h3>Community mining pools</h3>

<p>Community-operated Scruple pools are tracked in the <a href="https://github.com/scruple-money/awesome-scruple#mining-pools" target="_blank" rel="noopener noreferrer">Awesome Scruple Directory</a>, including:</p>

<ul>
  <li><a href="https://pool.mycelium.social/" target="_blank" rel="noopener noreferrer">pool.mycelium.social</a> &mdash; Scruple (<code>XSL</code> / <code>℈</code>) PPLNS mining pool.</li>
  <li><a href="https://pool.shaving.kiwi/" target="_blank" rel="noopener noreferrer">pool.shaving.kiwi</a> &mdash; Shaving Kiwi Scruple (<code>XSL</code>) mining pool.</li>
</ul>

<div class="callout note">
  <span class="callout-title">Third-party pools &amp; decentralisation</span>
  <p>Community pools are operated independently of Scruple Core. Verify each pool's WebSocket URL, fee structure, payout threshold, and TLS certificate on its website, and avoid concentrating excessive network hashrate in a single pool.</p>
</div>

<h3><code>scruple-pool-v1</code> wire protocol</h3>

<p>Pool operators and third-party miner authors can implement the open <code>scruple-pool-v1</code> protocol (normative spec in <code>docs/pool-protocol.md</code> in the <code>scruple</code> repository). Messages are UTF-8 JSON WebSocket text frames (max recommended size <code>256 KiB</code>) tagged with <code>"type"</code> in <code>snake_case</code>.</p>

<table>
<thead><tr><th>Direction</th><th>Message <code>type</code></th><th>Purpose</th></tr></thead>
<tbody>
<tr><td>Client &rarr; Server</td><td><code>hello</code></td><td>First frame: declares <code>protocol: "scruple-pool-v1"</code>, payout <code>address</code>, <code>worker</code>, <code>agent</code>, and <code>reported_hps</code>.</td></tr>
<tr><td>Client &rarr; Server</td><td><code>submit</code></td><td>Submits a share with <code>req_id</code>, <code>job_id</code>, little-endian <code>u64</code> <code>nonce</code>, advisory <code>hash_hex</code>, and <code>reported_hps</code>.</td></tr>
<tr><td>Client &rarr; Server</td><td><code>ping</code></td><td>Keepalive carrying timestamp <code>ts</code> and updated <code>reported_hps</code>.</td></tr>
<tr><td>Server &rarr; Client</td><td><code>welcome</code></td><td>Handshake acknowledgement: <code>protocol</code>, <code>network</code> (<code>mainnet</code>/<code>testnet</code>/<code>devnet</code>), <code>share_difficulty</code>, and optional <code>pool_name</code>, <code>fee_bps</code>, <code>maturity</code>, <code>min_payout_grains</code>, <code>worker_id</code>.</td></tr>
<tr><td>Server &rarr; Client</td><td><code>job</code></td><td>Supplies <code>job_id</code>, <code>height</code>, 85-byte <code>header_hex</code> (170 hex chars), 32-byte RandomX <code>seed_hash</code>, <code>share_difficulty</code>, inclusive <code>[nonce_start, nonce_end]</code>, and <code>clean_jobs</code>.</td></tr>
<tr><td>Server &rarr; Client</td><td><code>set_difficulty</code></td><td>Pushes a live VarDiff <code>share_difficulty</code> update (&ge; 1) without cancelling in-flight nonces.</td></tr>
<tr><td>Server &rarr; Client</td><td><code>share_ack</code></td><td>Confirms share acceptance (<code>accepted</code>, <code>block_found</code>, <code>share_difficulty</code>, optional <code>pending_grains</code>, <code>paid_grains</code>, share counters, and <code>reason</code>).</td></tr>
<tr><td>Server &rarr; Client</td><td><code>pong</code></td><td>Keepalive reply with optional <code>pool_hps</code>, <code>workers</code>, and <code>pending_grains</code>.</td></tr>
<tr><td>Server &rarr; Client</td><td><code>error</code></td><td>Protocol or validation error with machine <code>code</code> and human-readable <code>message</code>.</td></tr>
</tbody>
</table>

<p>Normative target and hashing rules for <code>scruple-pool-v1</code>:</p>

<ul>
  <li><strong>Header &amp; nonce layout:</strong> <code>header_hex</code> is the exact 85-byte binary <code>BlockHeader</code>; the worker inserts its little-endian <code>u64</code> <code>nonce</code> at bytes <code>77..85</code> and iterates only within the inclusive range <code>[nonce_start, nonce_end]</code>.</li>
  <li><strong>Hash comparison:</strong> The 32-byte RandomX digest is interpreted as an unsigned 256-bit big-endian integer and meets a target iff <code>hash &lt;= target</code>.</li>
  <li><strong>Normative share target:</strong> <code>effective_share_target = max(difficulty_to_target(share_difficulty), bits_to_target(header.target_bits))</code>, ensuring any hash meeting network difficulty is always accepted as a valid share.</li>
  <li><strong>Pool trust boundary:</strong> Pools must independently re-serialize the header with the submitted <code>nonce</code> and recompute the RandomX hash against the job's <code>seed_hash</code>; <code>submit.hash_hex</code> is strictly advisory.</li>
  <li><strong>Handshake ordering:</strong> Clients ignore <code>job</code>, <code>set_difficulty</code>, <code>share_ack</code>, and <code>pong</code> frames received prior to a validated <code>welcome</code>.</li>
</ul>

<h2>How solo mining works</h2>

<p>The solo miner requests a block template from a running node through <code>get_block_template</code>, initializes the RandomX dataset for the template's <code>seed_hash</code>, searches the 85-byte block header for a nonce meeting the target, and submits the solved block through <code>submit_block</code>. A background watcher polls <code>info</code> every 2 seconds to cancel stale templates when the tip changes, and refreshes the template every 45 seconds to pick up new mempool fees and keep timestamps fresh.</p>

<div class="grid">
  <div class="card"><h4>Template</h4><p>The node builds a coinbase paying the requested address, includes eligible mempool transactions, randomizes the starting nonce, and returns the serialized block plus RandomX seed.</p></div>
  <div class="card"><h4>Search</h4><p>The miner hashes the header across worker threads until the RandomX hash is at or below the target.</p></div>
  <div class="card"><h4>Submit</h4><p>The solved block is submitted to the local node, validated, and accepted if it extends the active chain.</p></div>
  <div class="card"><h4>Payout</h4><p>With <code>--wallet</code>, each accepted block auto-labels its coin and rotates to the next unused even receive address.</p></div>
</div>

<h2>Solo mining quick start</h2>

<p>Start a node first, then run the miner against its RPC endpoint. The CLI reads <code>&lt;data-dir&gt;/.cookie</code> automatically.</p>

<pre><code class="language-bash"># Terminal 1: node
./target/release/scruple node \
  --network devnet \
  --data-dir ./data \
  --p2p 127.0.0.1:18333 \
  --rpc 127.0.0.1:18332

# Terminal 2: mine one block to a wallet
./target/release/scruple mine \
  --data-dir ./data \
  --rpc 127.0.0.1:18332 \
  --wallet ./wallet.json \
  --threads 2 \
  --blocks 1</code></pre>

<p>When a block is accepted, inspect it in the <a href="https://explorer.scruple.money" target="_blank" rel="noopener noreferrer">block explorer</a>.</p>

<div class="callout warn">
  <span class="callout-title">Auto-created wallets are unencrypted</span>
  <p>If <code>--wallet</code> points to a file that does not exist, the miner creates a new HD wallet and prints its 24-word phrase. Without a passphrase or <code>SCRUPLE_PASSPHRASE</code>, the file is unencrypted (mode <code>0600</code>) and a warning is printed. Create an encrypted wallet first with <code>wallet new --encrypt</code> if you plan to keep funds.</p>
</div>

<h2>Continuous solo mining</h2>

<p>For mainnet or testnet, use <code>--continuous</code> to run a long-lived miner with live hashrate reporting, stale-tip cancellation, automatic <code>.cookie</code> reload on HTTP 401 after node restarts, and clean Ctrl-C shutdown.</p>

<pre><code class="language-bash">./target/release/scruple mine \
  --continuous \
  --data-dir ./data \
  --rpc 127.0.0.1:18332 \
  --wallet ./wallet.json \
  --threads 8 \
  --full-mem</code></pre>

<p>Continuous mode prints periodic statistics to stderr, including height, hashrate, total hashes, and blocks found. On Ctrl-C it stops worker threads, joins the watcher, and prints a JSON summary:</p>

<pre><code class="language-json">{
  "blocks_found": 0,
  "total_hashes": 123456789,
  "stale_restarts": 0
}</code></pre>

<p><code>--blocks N</code> in continuous mode is an optional cap on accepted blocks; omit it to mine until stopped. In non-continuous mode, <code>--blocks</code> defaults to 1.</p>

<h2>Multi-rig LAN solo mining</h2>

<p>Multiple machines on a private LAN can solo-mine against a single full node without duplicating work:</p>

<ul>
  <li><strong>Randomized starting nonces:</strong> <code>get_block_template</code>, <code>scruple mine</code>, and <code>scruple-gui</code> randomize the 64-bit starting nonce per template so multiple rigs mining to the same payout address explore disjoint search spaces.</li>
  <li><strong>Persistent RPC tokens:</strong> Start the node with <code>--rpc-token &lt;TOKEN_OR_FILE&gt;</code> (or <code>SCRUPLE_RPC_TOKEN</code>, 32&ndash;512 printable ASCII characters) instead of a per-restart ephemeral cookie, and pass the same token to remote rigs.</li>
  <li><strong>Automatic cookie reload:</strong> Continuous miners automatically re-read <code>.cookie</code> on HTTP 401 when the node restarts.</li>
</ul>

<pre><code class="language-bash"># On the LAN node host (bind RPC to your private LAN IP only, never 0.0.0.0 on the internet)
./target/release/scruple node \
  --network mainnet \
  --data-dir ./mainnet-data \
  --rpc 192.168.1.10:18332 \
  --rpc-token /etc/scruple/rpc.token

# On each LAN mining rig
export SCRUPLE_RPC_TOKEN=$(cat /etc/scruple/rpc.token)
./target/release/scruple mine \
  --continuous \
  --network mainnet \
  --rpc 192.168.1.10:18332 \
  --to xsl1p... \
  --threads 8 \
  --full-mem</code></pre>

<h2>Mining flags</h2>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;mainnet|testnet|devnet&gt;</code></td><td>Resolves the default RPC port when <code>--rpc</code> is omitted, and enforces network matching in <code>--pool</code> mode.</td></tr>
<tr><td><code>--pool &lt;URL&gt;</code></td><td>Connect to a <code>scruple-pool-v1</code> mining pool WebSocket URL (<code>wss://</code> or <code>ws://</code>) instead of local node RPC.</td></tr>
<tr><td><code>--worker &lt;NAME&gt;</code></td><td>Worker name reported to the mining pool when <code>--pool</code> is enabled. Defaults to <code>default</code>.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td>Node JSON-RPC address (solo mode). Defaults to <code>127.0.0.1:&lt;network RPC port&gt;</code>. Ignored with <code>--pool</code>.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td>Reads <code>&lt;data-dir&gt;/.cookie</code> for solo RPC authentication.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>Explicit cookie/token or path to a cookie file (alias: <code>--rpc-cookie</code>), overriding <code>--data-dir</code>. Also reads <code>$SCRUPLE_RPC_TOKEN</code>.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td>Use the wallet's next unused receive address (rotates per accepted block in solo mode).</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>Wallet passphrase. Prefer <code>SCRUPLE_PASSPHRASE</code> or the interactive prompt.</td></tr>
<tr><td><code>--to &lt;ADDRESS&gt;</code></td><td>Explicit reward address (alias: <code>--address</code>; Bech32m <code>xsl1...</code> or legacy <code>xsl1:</code>/<code>xsl2:</code>). Overrides <code>--wallet</code>; no rotation.</td></tr>
<tr><td><code>--blocks &lt;N&gt;</code></td><td>Number of blocks to mine in solo mode (defaults to 1; cap in <code>--continuous</code>). Conflicts with <code>--pool</code>.</td></tr>
<tr><td><code>--continuous</code></td><td>Run the long-lived solo miner with a 2-second tip watcher and Ctrl-C shutdown.</td></tr>
<tr><td><code>--threads &lt;N&gt;</code></td><td>RandomX worker threads. Defaults to 1; practical values depend on CPU cores and L3 cache (~2 MB/thread).</td></tr>
<tr><td><code>--full-mem</code></td><td>Use the ~2 GB RandomX Full-Memory dataset shared across threads. Requires roughly 2.5 GB free RAM.</td></tr>
</tbody>
</table>

<h2>Payout address rotation</h2>

<p>When solo mining with <code>--wallet</code>, the miner selects the next unused even receive address, mines to it, and after each accepted block labels the coinbase and rotates to the next unused receive address. Rotation happens only after a block is accepted; stale-tip refreshes, rejected blocks, RPC errors, and clean shutdown without a found block do not burn a fresh address.</p>

<p>This is implemented in both the CLI (<code>scruple mine --wallet</code>) and the GUI solo miner. Mining to <code>--to &lt;ADDRESS&gt;</code> or mining to a pool pays the specified address without per-block rotation.</p>

<div class="callout tip">
  <span class="callout-title">Mining to a vault</span>
  <p>You can mine directly to a native multisig vault with <code>--to xsl1z...</code> (or legacy <code>xsl2:...</code>). The coinbase output uses address version 2, so the vault can spend it later with the threshold cosigners.</p>
</div>

<h2>RPC mining</h2>

<p>The <code>mine</code> RPC method performs a synchronous mining operation inside the node. It is convenient for scripts and small batches, but a single call holds a node-wide mining lock and can run for a long time on high-difficulty networks.</p>

<pre><code class="language-bash">COOKIE=$(cat ./data/.cookie)
curl -sS --max-time 0 http://127.0.0.1:18332 \
  -H "X-Scruple-Cookie: $COOKIE" \
  -H 'Content-Type: application/json' \
  -d '{
    "method": "mine",
    "params": {
      "address": "xsl1:&lt;64-hex&gt;",
      "blocks": 1,
      "threads": 4,
      "full_mem": false
    }
  }'</code></pre>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>address</code></td><td>string</td><td><span class="required">required</span></td><td>Reward address. Must match the node's active network.</td></tr>
<tr><td><code>blocks</code></td><td>integer</td><td><span class="optional">optional</span></td><td>1&ndash;100. Defaults to 1.</td></tr>
<tr><td><code>threads</code></td><td>integer</td><td><span class="optional">optional</span></td><td>1&ndash;64. Defaults to 1.</td></tr>
<tr><td><code>full_mem</code></td><td>boolean</td><td><span class="optional">optional</span></td><td>Enable Full-Memory RandomX. Defaults to <code>false</code>.</td></tr>
</tbody>
</table>

<p>The result contains a <code>mined</code> array with height, hash, transaction count, byte size, hash count, threads, and mode for each accepted block. If another RPC mining call is already running, the node returns <code>another RPC mine operation is already in progress</code>.</p>

<div class="callout note">
  <span class="callout-title">Long-running calls</span>
  <p>The standard RPC client uses a 300-second read timeout. For high-difficulty mining, use a client that disables the timeout or use <code>scruple mine --continuous</code>, which manages templates and cancellation itself.</p>
</div>

<h2>External miner integration</h2>

<p>Any external solo miner can participate by implementing the template/submit flow over node JSON-RPC, or connect to pools via <code>scruple-pool-v1</code>:</p>

<ol>
  <li>Call <code>get_block_template</code> with a reward <code>address</code> that matches the node's network.</li>
  <li>Decode <code>block_hex</code> into a block, or use <code>header_hex</code> plus <code>seed_hash</code>.</li>
  <li>Initialize RandomX with <code>seed_hash</code> and search the 85-byte header nonce until the hash meets <code>target_bits</code>.</li>
  <li>Replace the header with the solved header, serialize the block, and call <code>submit_block</code> with <code>block_hex</code>.</li>
  <li>If <code>became_tip</code> is <code>false</code>, the block was accepted but did not become the active tip; refresh the template and continue.</li>
</ol>

<p>See <a href="rpc.html#get_block_template"><code>get_block_template</code></a> and <a href="rpc.html#submit_block"><code>submit_block</code></a> for exact fields, limits, and examples.</p>

<h2>GUI mining</h2>

<p>The desktop GUI includes a RandomX miner in the Overview tab supporting both <strong>Solo Node</strong> (against the embedded node with per-block rotating payout addresses) and <strong>Pool Mining</strong> (via user-configured <code>scruple-pool-v1</code> profiles in <code>pools.json</code>). See <a href="gui.html">Desktop GUI</a> for the walkthrough.</p>

<h2>Hardware and expectations</h2>

<table>
<thead><tr><th>Setup</th><th>Memory</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>Validating node only</td><td>~256 MB</td><td>RandomX Light mode is sufficient to validate blocks.</td></tr>
<tr><td>Mining, Light mode</td><td>~256 MB plus worker overhead</td><td>Lower hashrate; useful for devnet/testnet or low-power machines.</td></tr>
<tr><td>Mining, Full-Memory mode</td><td>~2.5 GB free RAM</td><td>Shared ~2 GB dataset across threads; 5&ndash;10&times; higher CPU hashrate. Automatically attempts OS Large Pages when available.</td></tr>
<tr><td>Mainnet expectations</td><td>Varies</td><td>At 300-second blocks, solo mining is probabilistic; pool mining trades a small pool fee for lower payout variance.</td></tr>
</tbody>
</table>

<div class="callout warn">
  <span class="callout-title">Do not oversubscribe memory</span>
  <p>Full-Memory mode allocates a ~2 GB dataset. Running it on a machine with less than ~2.5 GB free RAM can cause swapping and dramatically reduce hashrate. Start with Light mode if unsure.</p>
</div>

<h2>Mining economics</h2>

<ul>
  <li>Each block pays a fixed <strong>1 XSL</strong> subsidy forever, plus transaction fees included in the block.</li>
  <li>There are no halvings and no premine. Annual issuance at 300-second blocks is roughly <strong>105,120 XSL</strong> if every block is found.</li>
  <li>Coinbase outputs mature after 24 blocks on mainnet, 6 on testnet, and 2 on devnet.</li>
  <li>Solo mining is a Poisson process; pool mining smooths variance across participating workers according to the pool's payout scheme (e.g., PPLNS).</li>
  <li>Mempool fees are selected by the node template; mining with a synced node and a healthy mempool can add fee revenue.</li>
</ul>

<h2>Troubleshooting mining</h2>

<table>
<thead><tr><th>Symptom</th><th>Fix</th></tr></thead>
<tbody>
<tr><td><code>get_block_template failed: ... unauthorized</code></td><td>Stale or missing cookie. Re-read <code>&lt;data-dir&gt;/.cookie</code>, pass <code>--cookie</code>, or configure a persistent <code>--rpc-token</code>.</td></tr>
<tr><td><code>submit_block rejected (stale/orphan)</code></td><td>The tip changed while hashing. The continuous miner refreshes automatically; for custom miners, fetch a new template and retry.</td></tr>
<tr><td>Pool disconnects or rejects <code>hello</code></td><td>Confirm <code>--network</code> matches the pool's network and that your <code>--to</code> address uses the matching Bech32m prefix (<code>xsl1</code> for mainnet, <code>txsl1</code> for testnet).</td></tr>
<tr><td>RandomX initialization is slow</td><td>Full-Memory dataset initialization takes several seconds on startup and epoch rotation. The miner prints an initialization message and continues.</td></tr>
<tr><td>Hashrate is low</td><td>Enable <code>--full-mem</code> if RAM allows, set <code>--threads</code> to physical cores (or ~L3 cache / 2 MB), and avoid oversubscribing memory.</td></tr>
<tr><td>Wallet lock errors during solo mining</td><td>The continuous miner releases the wallet lock while hashing and briefly re-acquires it after a block to rotate the payout address. Concurrent sends may briefly contend; retry.</td></tr>
<tr><td>Mined balance is immature</td><td>Wait for coinbase maturity (24 mainnet blocks, 6 testnet, 2 devnet). <code>balance</code> reports mature and immature amounts separately.</td></tr>
</tbody>
</table>
"""
