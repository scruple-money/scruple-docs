TITLE = "Running a Node"
DESCRIPTION = "Operate a Scruple validating node: network presets, ports, peer discovery, VPS and LAN deployment, pruning, txindex, and RPC cookie security."
LEAD = "Run a full validating node, connect it to peers, and expose only the services you intend to expose."

CONTENT = r"""
<div class="callout warn">
  <span class="callout-title">Bind RPC to localhost</span>
  <p>The JSON-RPC server is plaintext HTTP authenticated by a rotating cookie. Keep <code>--rpc 127.0.0.1:18332</code> (or the testnet equivalent) unless you terminate TLS in front of it. Only expose the P2P port to the public internet.</p>
</div>

<h2>Network presets</h2>

<table>
<thead><tr><th>Network</th><th>P2P magic</th><th>Default P2P</th><th>Default RPC</th><th>Coinbase maturity</th><th>Initial target</th><th>DNS seeds</th></tr></thead>
<tbody>
<tr><td><code>mainnet</code></td><td><code>XSL1</code></td><td><code>18333</code></td><td><code>18332</code></td><td>24 blocks (~2 h)</td><td><code>0x1e0fffff</code></td><td><code>seed{1,2,3}.scruple.money:18333</code></td></tr>
<tr><td><code>testnet</code></td><td><code>XSLT</code></td><td><code>28333</code></td><td><code>28332</code></td><td>6 blocks (~30 m)</td><td><code>0x1f0fffff</code></td><td><code>seed{1,2,3}.testnet.scruple.money:28333</code></td></tr>
<tr><td><code>devnet</code></td><td><code>XSLD</code></td><td><code>18333</code></td><td><code>18332</code></td><td>2 blocks</td><td><code>0x200fffff</code></td><td>none</td></tr>
</tbody>
</table>

<p>Networks are isolated by genesis seed and P2P magic. A mainnet node will not sync with a testnet peer. The target block time is 300 seconds on all networks; testnet and devnet simply start at easier difficulty.</p>

<h2>Start a node</h2>

<h3>Mainnet</h3>

<pre><code class="language-bash">./target/release/scruple node \
  --network mainnet \
  --data-dir ./mainnet-data \
  --p2p 0.0.0.0:18333 \
  --rpc 127.0.0.1:18332 \
  --external-addr &lt;PUBLIC_IP&gt;:18333</code></pre>

<p>Binding P2P to <code>0.0.0.0</code> accepts inbound peers. <code>--external-addr</code> advertises a publicly reachable numeric <code>IP:port</code> in the P2P handshake so peers can gossip your node. Use a numeric IP, not a hostname; peer gossip rejects non-numeric hostnames to avoid SSRF and DNS amplification.</p>

<h3>Testnet</h3>

<pre><code class="language-bash">./target/release/scruple node \
  --network testnet \
  --data-dir ./testnet-data \
  --p2p 0.0.0.0:28333 \
  --rpc 127.0.0.1:28332 \
  --external-addr &lt;PUBLIC_IP&gt;:28333 \
  --txindex</code></pre>

<h3>Devnet</h3>

<pre><code class="language-bash">./target/release/scruple node \
  --network devnet \
  --data-dir ./devnet-data \
  --p2p 127.0.0.1:18333 \
  --rpc 127.0.0.1:18332</code></pre>

<p>Devnet has no built-in DNS seeds. For a local cluster, connect nodes explicitly with <code>--seed</code> or <code>--peer</code>.</p>

<h2>Node flags</h2>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;mainnet|testnet|devnet&gt;</code></td><td>Select consensus parameters, magic, ports, and DNS seeds. Defaults to <code>mainnet</code>.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td>Directory for <code>chain.redb</code>, <code>peers.json</code>, <code>.cookie</code>, and related state. Defaults to <code>./data</code>.</td></tr>
<tr><td><code>--p2p &lt;ADDR&gt;</code></td><td>TCP P2P bind address. Defaults to <code>127.0.0.1:&lt;network P2P port&gt;</code>.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td>HTTP JSON-RPC bind address. Defaults to <code>127.0.0.1:&lt;network RPC port&gt;</code>.</td></tr>
<tr><td><code>--external-addr &lt;IP:PORT&gt;</code></td><td>Public numeric address advertised in the P2P handshake. Essential on a VPS bound to <code>0.0.0.0</code>.</td></tr>
<tr><td><code>--peer &lt;ADDR&gt;</code></td><td>Repeatable explicit peer. Bypasses <code>/16</code> IPv4 and <code>/32</code> IPv6 outbound subnet diversity for LAN clusters.</td></tr>
<tr><td><code>--seed &lt;HOST:PORT&gt;</code></td><td>Repeatable additional DNS/bootstrap seed.</td></tr>
<tr><td><code>--no-dns-seeds</code></td><td>Disable built-in DNS seed resolution. Use for isolated LANs or offline clusters.</td></tr>
<tr><td><code>--prune &lt;N&gt;</code></td><td>Keep only the most recent N full blocks (minimum 288). Headers, UTXOs, and the seen-address index are retained.</td></tr>
<tr><td><code>--txindex</code></td><td>Maintain a persistent <code>txid -&gt; (height, tx_index)</code> index for confirmed <code>get_tx</code> lookups. Mutually exclusive with <code>--prune</code>.</td></tr>
<tr><td><code>--rpc-cookie &lt;PATH&gt;</code></td><td>Mirror the generated RPC cookie to an additional path with mode <code>0600</code>. The default <code>&lt;data-dir&gt;/.cookie</code> is always written.</td></tr>
</tbody>
</table>

<h2>Data directory</h2>

<table>
<thead><tr><th>Path</th><th>Contents</th></tr></thead>
<tbody>
<tr><td><code>&lt;data-dir&gt;/chain.redb</code></td><td>Embedded redb database: headers, height index, cumulative work, active UTXO set, raw blocks, undo logs, seen-address index, and optional tx index.</td></tr>
<tr><td><code>&lt;data-dir&gt;/.cookie</code></td><td>Fresh 32-byte random hex RPC token, regenerated on every node restart, mode <code>0600</code>.</td></tr>
<tr><td><code>&lt;data-dir&gt;/peers.json</code></td><td>Atomically persisted healthy peer addresses, mode <code>0600</code>, capped at 256 entries.</td></tr>
<tr><td><code>&lt;data-dir&gt;/wallets/</code></td><td>Default multi-wallet directory used by <code>scruple-gui --wallets</code>.</td></tr>
<tr><td><code>&lt;data-dir&gt;/pending-multisig.json</code></td><td>Tracked pending multisig outpoints created by <code>multisig propose</code>.</td></tr>
<tr><td><code>&lt;wallet&gt;.lock</code></td><td>Exclusive OS-level sidecar lock held while a wallet is open for mutation or signing.</td></tr>
</tbody>
</table>

<div class="callout note">
  <span class="callout-title">Restart behaviour</span>
  <p>On restart, metadata and UTXOs load directly from <code>chain.redb</code> without replaying the chain. The RPC cookie is replaced with a new random token, so external clients must re-read <code>.cookie</code> from disk instead of caching it across restarts.</p>
</div>

<h2>Peer discovery and connectivity</h2>

<p>Scruple discovers peers through built-in DNS seeds, explicit <code>--seed</code> entries, explicit <code>--peer</code> entries, and persisted <code>peers.json</code> addresses. DNS lookups expand all returned <code>A</code>/<code>AAAA</code> records and enforce outbound subnet diversity for untrusted peers.</p>

<table>
<thead><tr><th>Mechanism</th><th>Behaviour</th></tr></thead>
<tbody>
<tr><td>DNS seeds</td><td>Resolved on startup and periodically when isolated. Mainnet and testnet have built-in seeds; devnet does not.</td></tr>
<tr><td><code>--seed</code></td><td>Adds an explicit bootstrap target. Subject to the same diversity rules as DNS peers unless also passed as <code>--peer</code>.</td></tr>
<tr><td><code>--peer</code> / RPC <code>add_peer</code></td><td>Explicit operator target. Bypasses <code>/16</code> IPv4 and <code>/32</code> IPv6 diversity checks for LAN full-mesh clusters.</td></tr>
<tr><td><code>peers.json</code></td><td>Healthy non-banned peers are persisted atomically every 60 seconds and on clean shutdown, then reloaded on restart.</td></tr>
<tr><td>Peer gossip</td><td><code>GetPeers</code>/<code>Peers</code> exchange bounded address lists; misbehaving peers accrue a score and are banned at the threshold.</td></tr>
</tbody>
</table>

<h3>VPS deployment checklist</h3>

<ul>
  <li>Open only the P2P TCP port in the firewall (<code>18333</code> mainnet, <code>28333</code> testnet).</li>
  <li>Keep the RPC port closed or bound to <code>127.0.0.1</code>.</li>
  <li>Pass a numeric <code>--external-addr &lt;PUBLIC_IP&gt;:&lt;PORT&gt;</code>; do not use a DNS name.</li>
  <li>Run under a service manager with restart-on-failure and a dedicated unprivileged user.</li>
  <li>Back up the wallet file and recovery phrase separately from the chain database.</li>
  <li>Use <code>--txindex</code> for an explorer/archive node, or <code>--prune &lt;N&gt;</code> for a bounded-disk node, but not both.</li>
</ul>

<h3>Home-LAN cluster</h3>

<p>Machines on the same <code>/16</code> subnet can full-mesh using explicit peers. For an offline LAN, disable DNS seeds and connect each node to the others explicitly.</p>

<pre><code class="language-bash"># Node A
./target/release/scruple node \
  --network devnet --data-dir ./lan-a \
  --p2p 0.0.0.0:18333 --rpc 127.0.0.1:18332 \
  --external-addr 192.168.1.10:18333 \
  --peer 192.168.1.11:18333 --no-dns-seeds

# Node B
./target/release/scruple node \
  --network devnet --data-dir ./lan-b \
  --p2p 0.0.0.0:18334 --rpc 127.0.0.1:18335 \
  --external-addr 192.168.1.11:18334 \
  --peer 192.168.1.10:18333 --no-dns-seeds</code></pre>

<h2>Pruning and transaction index</h2>

<p>Two storage modes change what the node retains:</p>

<table>
<thead><tr><th>Mode</th><th>Retains</th><th>Trade-offs</th></tr></thead>
<tbody>
<tr><td><code>--prune &lt;N&gt;</code> (N &ge; 288)</td><td>All headers, the full active UTXO set, the seen-address index, and the most recent N full blocks plus undo logs.</td><td>Lower disk usage. Cannot reorg deeper than N blocks. Historical block bodies and confirmed tx lookups older than the window are unavailable.</td></tr>
<tr><td><code>--txindex</code></td><td>Raw blocks, undo logs, and a persistent txid index across tip extensions and reorgs.</td><td>Archive-style confirmed <code>get_tx</code> lookups. Mutually exclusive with <code>--prune</code>. Backfills from stored unpruned blocks on startup.</td></tr>
<tr><td>Default</td><td>Raw blocks and undo logs for the full chain, without a tx index.</td><td>Full block bodies are available, but confirmed <code>get_tx</code> requires <code>--txindex</code>.</td></tr>
</tbody>
</table>

<div class="callout warn">
  <span class="callout-title">Do not combine prune and txindex</span>
  <p><code>--txindex</code> cannot be combined with <code>--prune</code>. Pruned nodes discard historical block bodies that the transaction index would need. Choose one policy per data directory.</p>
</div>

<h2>RPC cookie and authentication</h2>

<p>On startup the node generates a fresh 32-byte random hex token, writes it to <code>&lt;data-dir&gt;/.cookie</code> with mode <code>0600</code>, and accepts it through either of these headers:</p>

<pre><code class="language-http">X-Scruple-Cookie: &lt;64-hex-token&gt;
Authorization: Basic &lt;base64("__cookie__:&lt;64-hex-token&gt;")&gt;</code></pre>

<p>The token is regenerated on every restart. Read it from disk at call time:</p>

<pre><code class="language-bash">COOKIE=$(cat ./mainnet-data/.cookie)
curl -sS http://127.0.0.1:18332 \
  -H "X-Scruple-Cookie: $COOKIE" \
  -H 'Content-Type: application/json' \
  -d '{"method":"info","params":{}}'</code></pre>

<p>See <a href="rpc.html">JSON-RPC API</a> for the full protocol, method reference, and client examples.</p>

<h2>Monitoring and shutdown</h2>

<pre><code class="language-bash"># Chain, mempool, peer, and storage status
./target/release/scruple info \
  --data-dir ./mainnet-data \
  --rpc 127.0.0.1:18332

# Recent headers
curl -sS http://127.0.0.1:18332 \
  -H "X-Scruple-Cookie: $(cat ./mainnet-data/.cookie)" \
  -H 'Content-Type: application/json' \
  -d '{"method":"get_headers","params":{"count":10}}'</code></pre>

<p><code>SIGINT</code> and <code>SIGTERM</code> trigger a clean shutdown: the node stops background threads, persists healthy peers to <code>peers.json</code>, and disconnects sessions. Avoid <code>SIGKILL</code> during a reorg or block write.</p>

<p>For a visual view of testnet blocks, transactions, and mempool activity, use the public <a href="https://explorer.scruple.money" target="_blank" rel="noreferrer">Scruple block explorer</a>.</p>

<h2>Troubleshooting</h2>

<table>
<thead><tr><th>Symptom</th><th>Likely cause and fix</th></tr></thead>
<tbody>
<tr><td>No peers after startup</td><td>Check the network preset, firewall, DNS, and seed settings. Devnet has no DNS seeds; pass <code>--peer</code> or <code>--seed</code>.</td></tr>
<tr><td>Peers connect then drop</td><td>Wrong network magic (mainnet/testnet/devnet mismatch), clock skew, or a banned IP. Check the node logs.</td></tr>
<tr><td>RPC returns 401</td><td>Missing or stale cookie. Re-read <code>&lt;data-dir&gt;/.cookie</code>; it rotates on restart.</td></tr>
<tr><td>RPC returns 405</td><td>The server accepts only <code>POST</code>. Send a JSON body with <code>Content-Length</code>.</td></tr>
<tr><td>RPC returns 413</td><td>The request body exceeds <code>2,065,536</code> bytes. Large block submissions are hex-encoded and can approach the limit.</td></tr>
<tr><td><code>get_tx</code> says transaction not found</td><td>The node is not running with <code>--txindex</code>, or the transaction is older than the prune window.</td></tr>
<tr><td>Cannot reorg deep enough</td><td><code>--prune N</code> limits reorg depth to N blocks. Increase N or run an archive node.</td></tr>
<tr><td>RPC bound to non-loopback</td><td>The node warns because RPC traffic is plaintext. Put a TLS reverse proxy in front, or use an SSH tunnel.</td></tr>
</tbody>
</table>
"""
