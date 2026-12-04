TITLE = "Getting Started"
DESCRIPTION = "Build Scruple from source, create a wallet, and run your first two-node devnet."
LEAD = "Build the workspace, create an HD wallet, and run a local two-node devnet in a few minutes."

CONTENT = r"""
<div class="callout warn">
  <span class="callout-title">Read this first</span>
  <p>Scruple is alpha software and a mainnet candidate. Start on <code>devnet</code> or <code>testnet</code>, back up your 24-word recovery phrase offline, and verify commands with <code>--help</code> before using real funds.</p>
</div>

<h2>Requirements</h2>

<table>
<thead><tr><th>Requirement</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>Operating system</td><td>Linux or macOS. Windows is expected to work through the Rust toolchain, but the GUI is tested primarily on Linux/Wayland/X11.</td></tr>
<tr><td>Rust toolchain</td><td>Stable Rust with Cargo. Build the workspace from the repository root.</td></tr>
<tr><td>RAM</td><td>~256 MB for a validating node in RandomX Light mode; at least ~2.5 GB free RAM for solo mining with <code>--full-mem</code>.</td></tr>
<tr><td>Disk</td><td>Depends on chain size and pruning policy. Archive nodes store raw blocks and undo logs; pruned nodes keep headers, UTXOs, and recent blocks.</td></tr>
<tr><td>Network</td><td>Outbound TCP for peer connections. Inbound TCP only if you want to accept peers. RPC should remain on localhost.</td></tr>
<tr><td>Build time</td><td>RandomX and SQIsign dependencies make the first release build relatively heavy. Use a release build for mining.</td></tr>
</tbody>
</table>

<h2>Build from source</h2>

<pre><code class="language-bash">cd /path/to/scruple
cargo build --release --workspace</code></pre>

<p>This produces two binaries:</p>

<table>
<thead><tr><th>Binary</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>./target/release/scruple</code></td><td>Headless full node, wallet CLI, multisig cosigner, solo miner controller, and genesis inspector. No GUI dependencies.</td></tr>
<tr><td><code>./target/release/scruple-gui</code></td><td>Pure-Rust <code>eframe</code>/<code>egui</code> desktop wallet with an embedded full node, multi-wallet manager, miner, coin control, QR receive, and multisig tab.</td></tr>
</tbody>
</table>

<p>For development builds, replace <code>--release</code> with a debug build, but expect mining and cryptographic operations to be much slower.</p>

<div class="callout note">
  <span class="callout-title">Verify the build</span>
  <p>Inspect the deterministic genesis block and RandomX Epoch-0 seed for a network. The printed values should match a running node's <code>info</code> output bit-for-bit.</p>
</div>

<pre><code class="language-bash">./target/release/scruple genesis --network devnet
./target/release/scruple --help
./target/release/scruple wallet --help
./target/release/scruple node --help</code></pre>

<h2>Create a wallet</h2>

<p>A new wallet is a deterministic HD wallet backed by a 24-word BIP-39 mnemonic. The phrase recovers every receive address (even HD indices) and every change address (odd HD indices) on the <code>scruple-hd-v1</code> scheme.</p>

<pre><code class="language-bash">./target/release/scruple wallet new \
  --wallet ./wallet.json \
  --encrypt</code></pre>

<p><code>--encrypt</code> prompts for a passphrase without echo and encrypts the wallet at rest with Argon2id and ChaCha20-Poly1305. You can also set <code>SCRUPLE_PASSPHRASE</code> for non-interactive runs; avoid <code>--passphrase</code> on the command line because it can leak through shell history and <code>ps</code>.</p>

<div class="callout danger">
  <span class="callout-title">Write down the phrase</span>
  <p>The 24-word phrase is printed once when the wallet is created. Store it offline on paper or metal. Anyone with the phrase can spend the funds. The wallet file alone is not enough if you lose the phrase and the file is damaged.</p>
</div>

<p>The command prints the first receive address, for example:</p>

<pre><code class="language-text">Created new SQIsign Level 1 HD wallet in ./wallet.json (encrypted (Argon2id + ChaCha20-Poly1305)):
  mnemonic: word1 word2 ... word24
  [0] xsl1:&lt;64-hex&gt;</code></pre>

<p>For a checksummed, network-scoped address, use <code>wallet list --network devnet</code> or the GUI. Bech32m addresses start with <code>dxsl1</code> on devnet, <code>txsl1</code> on testnet, and <code>xsl1</code> on mainnet.</p>

<h2>Run a two-node devnet</h2>

<p>Devnet uses the same consensus rules as mainnet but an easy initial target, so a laptop can mine blocks almost instantly. The default devnet P2P port is <code>18333</code> and the default RPC port is <code>18332</code>.</p>

<p>Open three terminals from the repository root.</p>

<h3>Terminal 1 — node 1</h3>

<pre><code class="language-bash">./target/release/scruple node \
  --network devnet \
  --data-dir ./n1 \
  --p2p 127.0.0.1:18333 \
  --rpc 127.0.0.1:18332</code></pre>

<p>The node writes a fresh RPC cookie to <code>./n1/.cookie</code> with mode <code>0600</code> on startup. The cookie is regenerated on every restart.</p>

<h3>Terminal 2 — node 2</h3>

<pre><code class="language-bash">./target/release/scruple node \
  --network devnet \
  --data-dir ./n2 \
  --p2p 127.0.0.1:18334 \
  --rpc 127.0.0.1:18335 \
  --seed 127.0.0.1:18333</code></pre>

<p><code>--seed</code> adds an explicit bootstrap peer. Explicit <code>--peer</code> and RPC <code>add_peer</code> targets bypass the <code>/16</code> outbound subnet diversity check, which is useful for LAN clusters.</p>

<h3>Terminal 3 — wallets, mining, and a transfer</h3>

<pre><code class="language-bash"># Create Alice and Bob wallets
./target/release/scruple wallet new --wallet alice.json
./target/release/scruple wallet new --wallet bob.json

# Mine 3 devnet blocks to Alice on node 1
./target/release/scruple mine \
  --data-dir ./n1 --rpc 127.0.0.1:18332 \
  --wallet alice.json --threads 2 --blocks 3

# Check that node 2 synced the blocks
./target/release/scruple info --data-dir ./n2 --rpc 127.0.0.1:18335

# Send 0.4 XSL from Alice to Bob at 1 grain/byte
./target/release/scruple send \
  --data-dir ./n1 --rpc 127.0.0.1:18332 \
  --wallet alice.json \
  --to &lt;BOB_XSL1_ADDRESS&gt; \
  --amount 0.4 --fee-rate 1

# Mine one confirmation block, then check Bob's balance on node 2
./target/release/scruple mine \
  --data-dir ./n1 --rpc 127.0.0.1:18332 \
  --wallet alice.json --blocks 1
./target/release/scruple balance \
  --data-dir ./n2 --rpc 127.0.0.1:18335 \
  --wallet bob.json</code></pre>

<div class="callout note">
  <span class="callout-title">Coinbase maturity</span>
  <p>Devnet coinbase maturity is 2 blocks; testnet is 6; mainnet is 24. A freshly mined coinbase output is <em>immature</em> until <code>spend_height &gt;= outpoint.height + coinbase_maturity</code>. The balance command reports mature, immature, and pending balances separately.</p>
</div>

<h2>Launch the desktop GUI</h2>

<p>The GUI embeds a full validating node in-process and can manage multiple wallets. It defaults to mainnet and localhost ports; use <code>--network devnet</code> for local testing.</p>

<pre><code class="language-bash">./target/release/scruple-gui \
  --network devnet \
  --data-dir ./data \
  --wallet ./wallet.json</code></pre>

<p>To use a multi-wallet directory instead of a direct wallet file:</p>

<pre><code class="language-bash">./target/release/scruple-gui \
  --network devnet \
  --data-dir ./data \
  --wallets ./data/wallets \
  --open my-wallet</code></pre>

<p>The GUI provides eight tabs: Overview &amp; Miner, Activity, Addresses, Coins, Send, Receive, Multisig / Cosign, and Node &amp; Peers. See <a href="gui.html">Desktop GUI</a> for a walkthrough.</p>

<h2>Common first-run issues</h2>

<table>
<thead><tr><th>Symptom</th><th>Fix</th></tr></thead>
<tbody>
<tr><td>Build fails on RandomX or SQIsign</td><td>Update the Rust toolchain, ensure a C/C++ toolchain and build essentials are installed, and rebuild with <code>cargo build --release --workspace</code>.</td></tr>
<tr><td><code>error: wallet file ... already exists</code></td><td><code>wallet new</code> derives the next address when the file exists. Use a different <code>--wallet</code> path to create a fresh wallet, or <code>wallet recover</code> for a new file.</td></tr>
<tr><td><code>unauthorized: missing or invalid RPC cookie</code></td><td>Read <code>&lt;data-dir&gt;/.cookie</code> again. The token rotates on every node restart.</td></tr>
<tr><td><code>transaction not found ... --txindex</code></td><td>Confirmed transaction lookups require an archive node started with <code>--txindex</code>. Mempool transactions are always available.</td></tr>
<tr><td><code>another RPC mine operation is already in progress</code></td><td>Only one synchronous RPC <code>mine</code> call runs at a time. Use the CLI continuous miner or wait for the current call.</td></tr>
<tr><td>GUI opens but shows no peers</td><td>Check the network preset, firewall, and seed settings. Devnet has no built-in DNS seeds; pass <code>--peer</code> or <code>--seed</code> explicitly.</td></tr>
</tbody>
</table>

<h2>Next steps</h2>

<div class="grid">
  <a class="card" href="node.html"><h3>Run a real node</h3><p>Mainnet/testnet presets, VPS setup, peer discovery, pruning, and txindex.</p></a>
  <a class="card" href="wallet.html"><h3>Learn the wallet</h3><p>Recovery, BYOE entropy, coin control, fee bumps, and safe sending.</p></a>
  <a class="card" href="mining.html"><h3>Start mining</h3><p>Continuous CPU solo mining, payout rotation, and external miner integration.</p></a>
  <a class="card" href="rpc.html"><h3>Build on RPC</h3><p>Authenticate, call every method, and understand limits and errors.</p></a>
</div>
"""
