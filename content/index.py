TITLE = "Scruple Documentation"
DESCRIPTION = "Documentation for Scruple (XSL / ℈): a post-quantum, CPU-mineable UTXO cryptocurrency node, wallet, miner, and JSON-RPC API."
LEAD = "Post-quantum, CPU-mineable UTXO cryptocurrency."

CONTENT = r"""
<section class="hero">
  <p class="page-kicker">Scruple · XSL · ℈</p>
  <h1>Scruple <span class="accent">Documentation</span></h1>
  <p class="lead">A minimalist, post-quantum, CPU-mineable UTXO cryptocurrency written in pure Rust. Run a validating node, solo-mine XSL with RandomX, manage a 24-word SQIsign HD wallet, cosign native <code>xsl2:</code> vaults, and build against the cookie-authenticated JSON-RPC API.</p>
  <div class="hero-actions">
    <a class="btn primary" href="getting-started.html">Get started
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
    </a>
    <a class="btn" href="rpc.html">JSON-RPC reference</a>
    <a class="btn" href="protocol.html">Protocol specification</a>
    <a class="btn" href="https://explorer.scruple.money" target="_blank" rel="noreferrer">Block explorer ↗</a>
  </div>
  <div class="hero-meta">
    <span><span class="dot"></span>Ticker XSL · symbol ℈</span>
    <span><span class="dot"></span>1 XSL = 100,000,000 grains</span>
    <span><span class="dot"></span>5-minute RandomX blocks</span>
    <span><span class="dot"></span>SQIsign Round-3 Level 1</span>
  </div>
</section>

<div class="callout danger">
  <span class="callout-title">Alpha software</span>
  <p>Scruple is at <strong>v0.1.0-alpha.1</strong> and is a mainnet candidate. Treat it as experimental: back up your 24-word recovery phrase offline, test on <code>devnet</code> or <code>testnet</code> first, and do not put life-changing amounts on a single machine.</p>
</div>

<h2>Start here</h2>

<div class="grid three">
  <a class="card" href="getting-started.html">
    <span class="tag">Build</span>
    <h3>Build &amp; first node</h3>
    <p>Compile the workspace, create a wallet, and run a two-node devnet in a few minutes.</p>
  </a>
  <a class="card" href="node.html">
    <span class="tag">Operate</span>
    <h3>Run a node</h3>
    <p>Mainnet, testnet, and devnet presets, peer discovery, VPS deployment, pruning, and txindex.</p>
  </a>
  <a class="card" href="mining.html">
    <span class="tag">Mine</span>
    <h3>Solo &amp; pool mining</h3>
    <p>RandomX Light or Full-Memory CPU mining, open <code>scruple-pool-v1</code> pools, LAN rigs, and payout rotation.</p>
  </a>
  <a class="card" href="wallet.html">
    <span class="tag">Use</span>
    <h3>Wallet</h3>
    <p>HD SQIsign wallets, SIP-0003 sub-seeds, BYOE entropy, encryption, coin control, fee bumps, and safe sending.</p>
  </a>
  <a class="card" href="multisig.html">
    <span class="tag">Cosign</span>
    <h3>Multisig</h3>
    <p>Native M-of-N <code>xsl2:</code> vaults with offline JSON cosigning and threshold finalization.</p>
  </a>
  <a class="card" href="ecash.html">
    <span class="tag">eCash</span>
    <h3>eCash &amp; Wallet SDK</h3>
    <p>Instant, private <code>scashA...</code> bearer notes, SIP-0003 sub-seeds, prepared receive secrets, and Rust/Kotlin/TS SDKs.</p>
  </a>
  <a class="card" href="scruple-pay.html">
    <span class="tag">Merchants</span>
    <h3>ScruplePay</h3>
    <p>Self-hosted XSL payment processor with hosted checkout, cold/hot wallet modes, webhooks, and MCP.</p>
  </a>
  <a class="card" href="electrum.html">
    <span class="tag">Public RPC</span>
    <h3>Electrum &amp; Public RPC</h3>
    <p>Public JSON-RPC 2.0 / WebSocket endpoints at <code>electrum.scruple.money</code> and self-hosted <code>scruple-electrum</code>.</p>
  </a>
  <a class="card" href="rpc.html">
    <span class="tag">Build</span>
    <h3>Node JSON-RPC API</h3>
    <p>Every full-node RPC method, request and response schema, cookie auth, limits, and client examples.</p>
  </a>
</div>

<h2>Architecture at a glance</h2>

<div class="stat-grid">
  <div class="stat"><div class="v">1 XSL</div><div class="l">Fixed block subsidy</div></div>
  <div class="stat"><div class="v">300 s</div><div class="l">Target block time</div></div>
  <div class="stat"><div class="v">2,048</div><div class="l">RandomX epoch length</div></div>
  <div class="stat"><div class="v">15</div><div class="l">Max multisig keys</div></div>
</div>

<p>Scruple is designed around a deliberately small consensus surface: no general-purpose scripting VM, no <code>OP_RETURN</code>, no witness discount, and no premine. Every block pays a fixed <strong>1 XSL</strong> subsidy forever, with difficulty recalculated per block by a 60-block LWMA and proof-of-work performed with RandomX.</p>

<div class="grid">
  <div class="card">
    <span class="tag">Cryptography</span>
    <h4>Post-quantum signatures</h4>
    <p>SQIsign Round-3 Level 1 with 83-byte public keys and 176-byte compressed signatures. Address commitments and transaction IDs use domain-separated BLAKE3.</p>
  </div>
  <div class="card">
    <span class="tag">Consensus</span>
    <h4>Native M-of-N multisig</h4>
    <p><code>xsl2:</code> outputs support up to 15 cosigners and are enforced by the signature validator rather than a script interpreter.</p>
  </div>
  <div class="card">
    <span class="tag">Network</span>
    <h4>Isolated networks</h4>
    <p>Mainnet, testnet, and devnet use distinct P2P magic, ports, genesis seeds, and coinbase maturity. Cross-network peers reject immediately.</p>
  </div>
  <div class="card">
    <span class="tag">Operations</span>
    <h4>Embedded storage and RPC</h4>
    <p>A redb-backed chainstate, undo logs, optional pruning, an optional transaction index, and a cookie-authenticated HTTP JSON-RPC server.</p>
  </div>
</div>

<h2>Quickstart</h2>

<pre><code class="language-bash"># Build both binaries (headless node/CLI and desktop GUI)
cargo build --release --workspace

# Create an encrypted HD wallet; write down the 24-word phrase offline
./target/release/scruple wallet new --wallet ./wallet.json --encrypt

# Start a local devnet node (easy mining target)
./target/release/scruple node \
  --network devnet \
  --data-dir ./data \
  --p2p 127.0.0.1:18333 \
  --rpc 127.0.0.1:18332

# Mine a block to your wallet
./target/release/scruple mine \
  --data-dir ./data \
  --rpc 127.0.0.1:18332 \
  --wallet ./wallet.json \
  --threads 2 \
  --blocks 1

# Inspect chain status (reads ./data/.cookie automatically)
./target/release/scruple info --data-dir ./data --rpc 127.0.0.1:18332</code></pre>

<div class="callout tip">
  <span class="callout-title">Next step</span>
  <p>Follow the <a href="getting-started.html">Getting Started guide</a> for a complete two-node devnet, then read <a href="node.html">Running a Node</a> and <a href="rpc.html">JSON-RPC API</a> when you are ready to operate or build.</p>
</div>

<h2>Documentation map</h2>

<table>
<thead><tr><th>Guide</th><th>What it covers</th></tr></thead>
<tbody>
<tr><td><a href="getting-started.html">Getting Started</a></td><td>Requirements, build, devnet quickstart, first wallet, GUI launch.</td></tr>
<tr><td><a href="node.html">Running a Node</a></td><td>Network presets, ports, peer discovery, VPS/LAN setup, pruning, txindex, cookie lifecycle.</td></tr>
<tr><td><a href="mining.html">Mining</a></td><td>CLI and GUI solo mining, <code>scruple-pool-v1</code> pool mining, multi-rig LAN setup, RandomX modes, payout rotation.</td></tr>
<tr><td><a href="gui.html">Desktop GUI</a></td><td>Tabs, wallet manager, embedded node, solo/pool miner, send confirmation, coin control, multisig.</td></tr>
<tr><td><a href="wallet.html">Wallet</a></td><td>HD derivation, SIP-0003 sub-seeds, recovery, BYOE entropy, encryption, sending, fee bumps, rescan.</td></tr>
<tr><td><a href="multisig.html">Multisig</a></td><td><code>xsl2:</code> vault derivation, propose/sign/finalize workflow, pending spends.</td></tr>
<tr><td><a href="ecash.html">eCash (Scruple Mint)</a></td><td>Instant private <code>scashA...</code> payments, <code>scruple-cash</code> CLI, SIP-0003 sub-seeds, prepared receive secrets, Rust/Kotlin/TypeScript SDKs &amp; HTTP API.</td></tr>
<tr><td><a href="scruple-pay.html">ScruplePay</a></td><td>Self-hosted merchant checkout, watch-only &amp; 2FA hot wallets, REST API, HMAC webhooks, MCP server.</td></tr>
<tr><td><a href="electrum.html">Electrum &amp; Public RPC</a></td><td>Public <code>electrum.scruple.money</code> JSON-RPC 2.0 / WebSocket endpoints and self-hosted <code>scruple-electrum</code> indexer.</td></tr>
<tr><td><a href="rpc.html">JSON-RPC API</a></td><td>Full node RPC method reference, auth, envelopes, errors, limits, client examples.</td></tr>
<tr><td><a href="cli.html">CLI Reference</a></td><td>Every command and flag for <code>scruple</code> and <code>scruple-gui</code>.</td></tr>
<tr><td><a href="protocol.html">Protocol</a></td><td>Consensus constants, wire format, crypto, PoW, LWMA, genesis, transport.</td></tr>
<tr><td><a href="security.html">Security</a></td><td>Threat model, RPC hardening, backups, lockfiles, pruning caveats.</td></tr>
<tr><td><a href="faq.html">FAQ &amp; Troubleshooting</a></td><td>Common errors and fixes.</td></tr>
</tbody>
</table>

<h2>Scruple elsewhere</h2>

<div class="grid three">
  <a class="card" href="https://scruple.money" target="_blank" rel="noreferrer">
    <span class="tag">Website</span>
    <h3>scruple.money</h3>
    <p>The project overview: thesis, post-quantum cryptography, economics, fair launch, and node quickstart.</p>
  </a>
  <a class="card" href="https://explorer.scruple.money" target="_blank" rel="noreferrer">
    <span class="tag">Explorer</span>
    <h3>explorer.scruple.money</h3>
    <p>Inspect blocks, transactions, addresses, and the mempool on the live Scruple chain.</p>
  </a>
  <a class="card" href="https://pay.scruple.money" target="_blank" rel="noreferrer">
    <span class="tag">Payments</span>
    <h3>pay.scruple.money</h3>
    <p>ScruplePay self-hosted merchant payment processor, hosted checkout, webhooks, and MCP reference.</p>
  </a>
  <a class="card" href="electrum.html">
    <span class="tag">Public RPC</span>
    <h3>electrum.scruple.money</h3>
    <p>Public mainnet JSON-RPC 2.0 &amp; WebSocket Electrum endpoints for light wallets, extensions, and apps.</p>
  </a>
  <a class="card" href="https://talk.scruple.money" target="_blank" rel="noreferrer">
    <span class="tag">Forum</span>
    <h3>talk.scruple.money</h3>
    <p>Community Nostr relay and web forum gated by 5,000 grains of Scruple.</p>
  </a>
  <a class="card" href="https://github.com/scruple-money" target="_blank" rel="noreferrer">
    <span class="tag">Code</span>
    <h3>GitHub</h3>
    <p>Source code, releases, and issues for the node, mint, ScruplePay, Electrum indexer, and docs.</p>
  </a>
</div>

<h2>What Scruple is not</h2>

<ul>
  <li><strong>Not a smart-contract platform.</strong> There is no general-purpose VM and no <code>OP_RETURN</code>; outputs are fixed-format address commitments and amounts.</li>
  <li><strong>Not a GPU/ASIC-first chain.</strong> Proof-of-work is RandomX, optimized for CPUs, with automatic epoch rotation and no hard forks for seed changes.</li>
  <li><strong>Not inflationary in the usual sense.</strong> Emission is a fixed <strong>1 XSL per block</strong> forever, with no halving schedule and no premine.</li>
  <li><strong>Not a hosted service.</strong> The node, wallet, miner, and GUI are local binaries; the RPC server is plaintext HTTP and should stay bound to localhost unless you add TLS termination.</li>
</ul>
"""
