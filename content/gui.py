TITLE = "Desktop GUI"
DESCRIPTION = "Use scruple-gui: an embedded full node, multi-wallet manager, RandomX miner, coin control, QR receive, and multisig cosigner."
LEAD = "A pure-Rust desktop wallet with an embedded full node, multi-wallet manager, miner, and multisig cosigner."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">Embedded node</span>
  <p><code>scruple-gui</code> embeds the full validating node in-process: P2P, cookie-authenticated JSON-RPC, redb storage, optional pruning, optional txindex, and the RandomX miner. It is not a light client; it validates and relays the chain itself.</p>
</div>

<h2>Launch</h2>

<pre><code class="language-bash">./target/release/scruple-gui \
  --network devnet \
  --data-dir ./data \
  --wallet ./wallet.json</code></pre>

<p>To manage multiple wallets in a directory instead of opening a direct wallet file:</p>

<pre><code class="language-bash">./target/release/scruple-gui \
  --network devnet \
  --data-dir ./data \
  --wallets ./data/wallets \
  --open my-wallet</code></pre>

<p>You can also choose an initial tab with <code>--tab</code>:</p>

<pre><code class="language-bash">./target/release/scruple-gui \
  --network devnet \
  --data-dir ./data \
  --wallet ./wallet.json \
  --tab miner</code></pre>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;mainnet|testnet|devnet&gt;</code></td><td>Network preset. Defaults to <code>mainnet</code>.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td>Embedded node data directory: chainstate, peers, cookie, and default wallets. Defaults to <code>./data</code>.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td>Open or create a direct wallet file.</td></tr>
<tr><td><code>--wallets &lt;PATH&gt;</code></td><td>Multi-wallet directory. Defaults to <code>&lt;data-dir&gt;/wallets</code>.</td></tr>
<tr><td><code>--open &lt;NAME&gt;</code></td><td>Open a wallet by name from <code>--wallets</code> on startup.</td></tr>
<tr><td><code>--tab &lt;NAME&gt;</code></td><td>Initial tab: <code>overview</code>, <code>activity</code>, <code>addresses</code>, <code>coins</code>, <code>send</code>, <code>receive</code>, <code>multisig</code>, or <code>node</code>.</td></tr>
<tr><td><code>--p2p &lt;ADDR&gt;</code></td><td>P2P bind address. Defaults to <code>127.0.0.1:&lt;network P2P port&gt;</code>.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td>Embedded RPC bind address. Defaults to <code>127.0.0.1:&lt;network RPC port&gt;</code>.</td></tr>
<tr><td><code>--external-addr &lt;IP:PORT&gt;</code></td><td>Public numeric address advertised to peers.</td></tr>
<tr><td><code>--peer &lt;ADDR&gt;</code></td><td>Repeatable explicit peer; bypasses subnet diversity for LAN clusters.</td></tr>
<tr><td><code>--seed &lt;HOST:PORT&gt;</code></td><td>Repeatable additional DNS/bootstrap seed.</td></tr>
<tr><td><code>--no-dns-seeds</code></td><td>Disable built-in DNS seed resolution.</td></tr>
<tr><td><code>--prune &lt;N&gt;</code></td><td>Keep only the most recent N full blocks (minimum 288).</td></tr>
<tr><td><code>--txindex</code></td><td>Enable the persistent transaction index. Mutually exclusive with <code>--prune</code>.</td></tr>
<tr><td><code>--rpc-cookie &lt;PATH&gt;</code></td><td>Mirror the generated RPC cookie to an additional path.</td></tr>
</tbody>
</table>

<h2>Wallet manager and seed wizard</h2>

<p>The GUI can manage multiple wallets in a directory and open them by name. The seed wizard supports creating a fresh wallet, recovering from a 24-word phrase, and generating from bring-your-own-entropy (BYOE) sources. Wallet encryption, lockfile protection, and HD receive/change separation match the CLI.</p>

<ul>
  <li><strong>Create:</strong> generates a 24-word phrase and shows it once for backup.</li>
  <li><strong>Recover:</strong> accepts a 24-word phrase and derives an initial gap of addresses.</li>
  <li><strong>SIP-0003 sub-seed wallets:</strong> opens isolated <code>xslsubA...</code> sub-seed wallets natively for both Saving (L1) and Spending (<code>EcashSession</code> opens its eCash sidecar via <code>CashWallet::from_sub_seed</code> with <code>sub_seed_64</code>, requiring no 24-word mnemonic; Backup Seed shows the slot index and a zeroized <code>xslsubA...</code> envelope instead of 24 words).</li>
  <li><strong>BYOE:</strong> dice rolls, coin flips, exact hex, or text, optionally mixed with OS RNG.</li>
  <li><strong>Encrypt:</strong> Argon2id + ChaCha20-Poly1305 at rest, with atomic <code>0600</code> writes.</li>
  <li><strong>Lock:</strong> an exclusive sidecar lock prevents concurrent CLI/GUI mutation.</li>
</ul>

<h2>Tabs</h2>

<div class="grid">
  <div class="card">
    <span class="tag">Overview</span>
    <h4>Overview &amp; Miner</h4>
    <p>Chain status, balance summary, and a live RandomX miner supporting both Solo Node (with per-block rotating payout addresses) and Pool Mining (<code>scruple-pool-v1</code>).</p>
  </div>
  <div class="card">
    <span class="tag">Activity</span>
    <h4>Activity</h4>
    <p>Chain-synced transaction history with mined, received, sent, self, and pending entries, plus a full transaction detail view.</p>
  </div>
  <div class="card">
    <span class="tag">Addresses</span>
    <h4>Addresses</h4>
    <p>Even receive and odd change address chains, inline labels, and address export.</p>
  </div>
  <div class="card">
    <span class="tag">Coins</span>
    <h4>Coins</h4>
    <p>UTXO list with freeze/unfreeze, labels, maturity state, and multi-select coin control.</p>
  </div>
  <div class="card">
    <span class="tag">Send</span>
    <h4>Send</h4>
    <p>Live mempool fee presets (Min/Normal/Priority), Send Max, exact byte/fee preview, and two-step confirmation.</p>
  </div>
  <div class="card">
    <span class="tag">Receive</span>
    <h4>Receive</h4>
    <p>Fresh unused even receive address with a QR code and optional label.</p>
  </div>
  <div class="card">
    <span class="tag">Multisig</span>
    <h4>Multisig / Cosign</h4>
    <p><code>xsl2:</code> vault derivation and <code>PartialTx</code> sign, merge, finalize, and broadcast.</p>
  </div>
  <div class="card">
    <span class="tag">Node</span>
    <h4>Node &amp; Peers</h4>
    <p>Genesis information, recent blocks, mempool, active peers, and the ban list.</p>
  </div>
</div>

<h2>Mining in the GUI</h2>

<p>The Overview Miner card includes a <strong>Solo Node | Pool Mining</strong> toggle. In <strong>Solo Node</strong> mode, it mines against the embedded node with thread selection, Light or Full-Memory mode, live hashrate, and per-block payout address rotation when a wallet is open. In <strong>Pool Mining</strong> mode, it connects to any user-configured <code>scruple-pool-v1</code> WebSocket pool stored in <code>&lt;data-dir&gt;/pools.json</code> (with live status, accepted/rejected shares, VarDiff share difficulty, and plaintext remote <code>ws://</code> warnings). See <a href="mining.html">Mining</a> for details.</p>

<div class="callout warn">
  <span class="callout-title">Full-Memory RAM</span>
  <p>Enabling Full-Memory mode allocates a ~2 GB RandomX dataset. Ensure the machine has roughly 2.5 GB free RAM before enabling it, especially while the embedded node and GUI are running.</p>
</div>

<h2>Sending with the GUI</h2>

<p>The Send tab uses a two-step flow:</p>

<ol>
  <li>Enter a recipient address, amount, and fee preference. The GUI shows an exact transaction preview with serialized bytes, inputs, outputs, change, and fee.</li>
  <li>Review and confirm, then broadcast. The wallet persists the pending spend before submitting so a crash cannot lose the double-spend lock.</li>
</ol>

<p>Fee presets are derived from the live mempool. <strong>Min</strong> uses the minimum relay rate, <strong>Normal</strong> targets a competitive rate, and <strong>Priority</strong> targets faster inclusion. Send Max sweeps selected or economical mature UTXOs into a single output with zero change.</p>

<h2>Coin control and labels</h2>

<p>The Coins tab supports freezing UTXOs, assigning labels, and selecting specific coins for a spend. Frozen coins are excluded from automatic selection and rejected by explicit coin control until unfrozen. Labels are stored in the wallet file and can be applied to addresses or outpoints.</p>

<h2>Receive and QR</h2>

<p>The Receive tab derives a fresh unused even receive address and renders a QR code. Verify the address on the receiving device and prefer Bech32m addresses with a network prefix and checksum. Legacy <code>xsl1:</code> hex addresses are also supported.</p>

<h2>Multisig in the GUI</h2>

<p>The Multisig / Cosign tab can derive a vault from cosigner public keys, create a <code>PartialTx</code>, add signatures from the open wallet, merge cosigner files, finalize the threshold, and broadcast. It follows the same canonical rules as the CLI. See <a href="multisig.html">Multisig</a>.</p>

<h2>Node and peer view</h2>

<p>The Node &amp; Peers tab shows genesis parameters, recent blocks, mempool contents, connected peers with direction and height, and the IP ban list. It is a read-only operational view; use the CLI or RPC for scripted control.</p>

<h2>Operational notes</h2>

<ul>
  <li>The GUI holds the wallet lock while a wallet is open. Close the wallet or the GUI before running mutating CLI commands on the same file.</li>
  <li>The embedded node writes <code>&lt;data-dir&gt;/.cookie</code> on startup. External scripts can use the same RPC endpoint while the GUI runs.</li>
  <li>RPC remains plaintext HTTP. Keep it on localhost unless you add a TLS proxy.</li>
  <li>Use <code>--network devnet</code> or <code>--network testnet</code> for experimentation; mainnet defaults are real funds.</li>
  <li>Back up the 24-word phrase, not just the wallet file.</li>
  <li>If the GUI fails to start on Wayland/X11, check the graphics drivers and the <code>eframe</code> backend; the CLI node has no GUI dependencies.</li>
</ul>
"""
