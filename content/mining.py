TITLE = "Mining"
DESCRIPTION = "Solo-mine Scruple XSL with RandomX on CPU, including continuous mode, Full-Memory mode, payout rotation, and external miner integration."
LEAD = "Mine XSL blocks with RandomX on CPU, using a local node template and per-block payout rotation."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">CPU-first proof-of-work</span>
  <p>Scruple uses RandomX with automatic epoch rotation. Validating nodes can run Light mode (~256 MB RAM); solo miners can enable Full-Memory mode (~2 GB shared dataset) for higher CPU hashrate on identical consensus rules. There are no ASIC-specific extensions.</p>
</div>

<h2>How solo mining works</h2>

<p>The miner requests a block template from a running node through <code>get_block_template</code>, initializes the RandomX dataset for the template's <code>seed_hash</code>, searches the 85-byte block header for a nonce meeting the target, and submits the solved block through <code>submit_block</code>. A background watcher polls <code>info</code> every 2 seconds to cancel stale templates when the tip changes, and refreshes the template every 45 seconds to pick up new mempool fees and keep timestamps fresh.</p>

<div class="grid">
  <div class="card"><h4>Template</h4><p>The node builds a coinbase paying the requested address, includes eligible mempool transactions, and returns the serialized block plus RandomX seed.</p></div>
  <div class="card"><h4>Search</h4><p>The miner hashes the header across worker threads until the RandomX hash is at or below the target.</p></div>
  <div class="card"><h4>Submit</h4><p>The solved block is submitted to the local node, validated, and accepted if it extends the active chain.</p></div>
  <div class="card"><h4>Payout</h4><p>With <code>--wallet</code>, each accepted block auto-labels its coin and rotates to the next unused even receive address.</p></div>
</div>

<h2>Quick start</h2>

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

<p>When a block is accepted, inspect it in the <a href="https://explorer.scruple.money" target="_blank" rel="noreferrer">block explorer</a> if you are mining on testnet.</p>

<div class="callout warn">
  <span class="callout-title">Auto-created wallets are unencrypted</span>
  <p>If <code>--wallet</code> points to a file that does not exist, the miner creates a new HD wallet and prints its 24-word phrase. Without a passphrase or <code>SCRUPLE_PASSPHRASE</code>, the file is unencrypted (mode <code>0600</code>) and a warning is printed. Create an encrypted wallet first with <code>wallet new --encrypt</code> if you plan to keep funds.</p>
</div>

<h2>Continuous mining</h2>

<p>For mainnet or testnet, use <code>--continuous</code> to run a long-lived miner with live hashrate reporting, stale-tip cancellation, and clean Ctrl-C shutdown.</p>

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

<h2>Mining flags</h2>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;mainnet|testnet|devnet&gt;</code></td><td>Used to resolve the default RPC port when <code>--rpc</code> is omitted.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td>Node JSON-RPC address. Defaults to <code>127.0.0.1:&lt;network RPC port&gt;</code>.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td>Reads <code>&lt;data-dir&gt;/.cookie</code> for authentication.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>Explicit cookie token or path to a cookie file, overriding <code>--data-dir</code>.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td>Use the wallet's next unused receive address and rotate payout addresses after each accepted block.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>Wallet passphrase. Prefer <code>SCRUPLE_PASSPHRASE</code> or the interactive prompt.</td></tr>
<tr><td><code>--to &lt;ADDRESS&gt;</code></td><td>Mine directly to an explicit <code>xsl1</code>/<code>xsl2</code> address. Overrides <code>--wallet</code>; no rotation.</td></tr>
<tr><td><code>--blocks &lt;N&gt;</code></td><td>Number of blocks to mine. Defaults to 1; in continuous mode it is a cap.</td></tr>
<tr><td><code>--continuous</code></td><td>Run the long-lived miner with a 2-second tip watcher and Ctrl-C shutdown.</td></tr>
<tr><td><code>--threads &lt;N&gt;</code></td><td>RandomX worker threads. Defaults to 1; practical values depend on CPU cores and cache.</td></tr>
<tr><td><code>--full-mem</code></td><td>Use the ~2 GB RandomX Full-Memory dataset shared across threads. Requires roughly 2.5 GB free RAM.</td></tr>
</tbody>
</table>

<h2>Payout address rotation</h2>

<p>When mining with <code>--wallet</code>, the miner selects the next unused even receive address, mines to it, and after each accepted block labels the coinbase and rotates to the next unused receive address. Rotation happens only after a block is accepted; stale-tip refreshes, rejected blocks, RPC errors, and clean shutdown without a found block do not burn a fresh address.</p>

<p>This is implemented in both the CLI (<code>scruple mine --wallet</code>) and the GUI miner. Mining to <code>--to &lt;ADDRESS&gt;</code> disables rotation and pays the same address every block.</p>

<div class="callout tip">
  <span class="callout-title">Mining to a vault</span>
  <p>You can mine directly to a native multisig vault with <code>--to xsl2:... </code> or a Bech32m v2 address. The coinbase output uses address version 2, so the vault can spend it later with the threshold cosigners.</p>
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
<tr><td><code>blocks</code></td><td>integer</td><td><span class="optional">optional</span></td><td>1–100. Defaults to 1.</td></tr>
<tr><td><code>threads</code></td><td>integer</td><td><span class="optional">optional</span></td><td>1–64. Defaults to 1.</td></tr>
<tr><td><code>full_mem</code></td><td>boolean</td><td><span class="optional">optional</span></td><td>Enable Full-Memory RandomX. Defaults to <code>false</code>.</td></tr>
</tbody>
</table>

<p>The result contains a <code>mined</code> array with height, hash, transaction count, byte size, hash count, threads, and mode for each accepted block. If another RPC mining call is already running, the node returns <code>another RPC mine operation is already in progress</code>.</p>

<div class="callout note">
  <span class="callout-title">Long-running calls</span>
  <p>The standard RPC client uses a 300-second read timeout. For high-difficulty mining, use a client that disables the timeout or use <code>scruple mine --continuous</code>, which manages templates and cancellation itself.</p>
</div>

<h2>External miner integration</h2>

<p>Any external miner can participate by implementing the template/submit flow. The node does not require a proprietary protocol; it exposes the serialized block and RandomX seed over JSON-RPC.</p>

<ol>
  <li>Call <code>get_block_template</code> with a reward <code>address</code> that matches the node's network.</li>
  <li>Decode <code>block_hex</code> into a block, or use <code>header_hex</code> plus <code>seed_hash</code>.</li>
  <li>Initialize RandomX with <code>seed_hash</code> and search the 85-byte header nonce until the hash meets <code>target_bits</code>.</li>
  <li>Replace the header with the solved header, serialize the block, and call <code>submit_block</code> with <code>block_hex</code>.</li>
  <li>If <code>became_tip</code> is <code>false</code>, the block was accepted but did not become the active tip; refresh the template and continue.</li>
</ol>

<p>See <a href="rpc.html#get_block_template"><code>get_block_template</code></a> and <a href="rpc.html#submit_block"><code>submit_block</code></a> for exact fields, limits, and examples.</p>

<h2>GUI mining</h2>

<p>The desktop GUI includes a RandomX solo miner in the Overview tab. It uses the same template/submit RPC flow and supports per-block rotating payout addresses when a wallet is open. See <a href="gui.html">Desktop GUI</a> for the walkthrough.</p>

<h2>Hardware and expectations</h2>

<table>
<thead><tr><th>Setup</th><th>Memory</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>Validating node only</td><td>~256 MB</td><td>RandomX Light mode is sufficient to validate blocks.</td></tr>
<tr><td>Solo mining, Light mode</td><td>~256 MB plus worker overhead</td><td>Lower hashrate; useful for devnet/testnet or low-power machines.</td></tr>
<tr><td>Solo mining, Full-Memory mode</td><td>~2.5 GB free RAM</td><td>Shared ~2 GB dataset across threads; significantly higher CPU hashrate.</td></tr>
<tr><td>Mainnet expectations</td><td>Varies</td><td>Initial mainnet target is ~1,048,577 expected RandomX hashes. At 300-second blocks, hashrate and luck determine time-to-first-block. Solo mining is probabilistic.</td></tr>
</tbody>
</table>

<div class="callout warn">
  <span class="callout-title">Do not oversubscribe memory</span>
  <p>Full-Memory mode allocates a large dataset. Running it on a machine with less than ~2.5 GB free RAM can cause swapping and dramatically reduce hashrate. Start with Light mode if unsure.</p>
</div>

<h2>Mining economics</h2>

<ul>
  <li>Each block pays a fixed <strong>1 XSL</strong> subsidy forever, plus transaction fees included in the block.</li>
  <li>There are no halvings and no premine. Annual issuance at 300-second blocks is roughly <strong>105,120 XSL</strong> if every block is found.</li>
  <li>Coinbase outputs mature after 24 blocks on mainnet, 6 on testnet, and 2 on devnet.</li>
  <li>Solo mining is a Poisson process. A high hashrate improves expected time-to-block but does not guarantee a block within a fixed window.</li>
  <li>Mempool fees are selected by the node template; mining with a synced node and a healthy mempool can add fee revenue.</li>
</ul>

<h2>Troubleshooting mining</h2>

<table>
<thead><tr><th>Symptom</th><th>Fix</th></tr></thead>
<tbody>
<tr><td><code>get_block_template failed: ... unauthorized</code></td><td>Stale or missing cookie. Re-read <code>&lt;data-dir&gt;/.cookie</code> or pass <code>--cookie</code>.</td></tr>
<tr><td><code>submit_block rejected (stale/orphan)</code></td><td>The tip changed while hashing. The continuous miner refreshes automatically; for custom miners, fetch a new template and retry.</td></tr>
<tr><td>RandomX initialization is slow</td><td>Full-Memory dataset initialization can take noticeable time. The miner prints an initialization message and continues.</td></tr>
<tr><td>Hashrate is low</td><td>Enable <code>--full-mem</code> if RAM allows, increase <code>--threads</code> up to physical cores, and avoid oversubscribing memory.</td></tr>
<tr><td>Wallet lock errors during mining</td><td>The continuous miner releases the wallet lock while hashing and briefly re-acquires it after a block to rotate the payout address. Concurrent sends may briefly contend; retry.</td></tr>
<tr><td>Mined balance is immature</td><td>Wait for coinbase maturity (24 mainnet blocks, 6 testnet, 2 devnet). <code>balance</code> reports mature and immature amounts separately.</td></tr>
</tbody>
</table>
"""
