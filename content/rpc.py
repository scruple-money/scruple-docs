TITLE = "JSON-RPC API"
DESCRIPTION = "Complete reference for the Scruple node JSON-RPC API: transport, cookie authentication, every method, request and response schemas, errors, limits, and client examples."
LEAD = "A complete reference for the Scruple node's cookie-authenticated HTTP JSON-RPC API."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">Custom JSON-RPC, not JSON-RPC 2.0</span>
  <p>Scruple's full node uses a small custom envelope: <code>{"method":"...","params":{...}}</code> in, <code>{"ok":true,"result":...}</code> or <code>{"ok":false,"error":"..."}</code> out. There is no <code>jsonrpc</code> field and no request <code>id</code>. Every method takes a JSON object (or <code>null</code>) as <code>params</code>, never a positional array.</p>
</div>

<div class="callout tip">
  <span class="callout-title">Looking for a public JSON-RPC 2.0 / WebSocket endpoint?</span>
  <p>The full-node RPC below is cookie-authenticated plaintext HTTP intended for localhost or private LANs. For public light-wallet queries, WebSocket subscriptions, or browser extensions without running a node, use <a href="electrum.html">Electrum &amp; Public RPC</a> at <code>https://electrum.scruple.money/</code> and <code>wss://electrum.scruple.money/ws</code>.</p>
</div>

<h2>Transport</h2>

<table>
<thead><tr><th>Property</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Protocol</td><td>HTTP/1.1, plaintext (no built-in TLS)</td></tr>
<tr><td>Method</td><td><code>POST</code> only. Anything else returns <code>405 Method Not Allowed</code>.</td></tr>
<tr><td>Path</td><td>Any path; the server does not route on the URL. Use <code>/</code>.</td></tr>
<tr><td>Content type</td><td><code>application/json</code> recommended. The server parses the body as JSON regardless of the header.</td></tr>
<tr><td>Content length</td><td>Send an accurate <code>Content-Length</code>. Transfer-Encoding is rejected.</td></tr>
<tr><td>Connection</td><td>The server responds with <code>Connection: close</code>; do not reuse the socket.</td></tr>
<tr><td>Default bind</td><td><code>127.0.0.1:18332</code> mainnet/devnet, <code>127.0.0.1:28332</code> testnet.</td></tr>
<tr><td>Concurrency</td><td>Up to 64 concurrent RPC connections.</td></tr>
</tbody>
</table>

<p>Because the API is plaintext HTTP, keep the listener on localhost or place it behind a TLS-terminating reverse proxy. The node prints a warning if RPC is bound to a non-loopback address.</p>

<h2>Authentication</h2>

<p>Every request must present the node's current RPC cookie in one of two forms:</p>

<pre><code class="language-http">X-Scruple-Cookie: &lt;64-hex-token&gt;
Authorization: Basic &lt;base64("__cookie__:&lt;64-hex-token&gt;")&gt;</code></pre>

<p>The token is generated from 32 random bytes on every node startup and written to <code>&lt;data-dir&gt;/.cookie</code> with mode <code>0600</code>. An optional <code>--rpc-cookie &lt;PATH&gt;</code> mirror is written with the same mode. For multi-rig LAN setups or long-lived services that need a stable secret across node restarts, start the node with <code>--rpc-token &lt;TOKEN_OR_FILE&gt;</code> (or set <code>SCRUPLE_RPC_TOKEN</code>, 32&ndash;512 printable ASCII characters). The node uses constant-time comparison.</p>

<div class="callout warn">
  <span class="callout-title">The cookie rotates on every restart</span>
  <p>Do not cache the token across node restarts. Re-read <code>&lt;data-dir&gt;/.cookie</code> when a request returns <code>401 Unauthorized</code>. A stale token produces <code>unauthorized: missing or invalid RPC cookie</code>.</p>
</div>

<pre><code class="language-bash">COOKIE=$(cat ./data/.cookie)

# Header form
curl -sS http://127.0.0.1:18332 \
  -H "X-Scruple-Cookie: $COOKIE" \
  -H 'Content-Type: application/json' \
  -d '{"method":"info","params":{}}'

# HTTP Basic form
curl -sS http://127.0.0.1:18332 \
  -u "__cookie__:$COOKIE" \
  -H 'Content-Type: application/json' \
  -d '{"method":"info","params":{}}'</code></pre>

<h2>Request and response envelope</h2>

<p>A request is a JSON object with a <code>method</code> string and an optional <code>params</code> object. Omitting <code>params</code> is equivalent to <code>{}</code>. A non-object, non-null <code>params</code> is rejected with <code>'params' must be a JSON object</code>.</p>

<pre><code class="language-json">{
  "method": "get_block",
  "params": {
    "height": 0,
    "verbose": true
  }
}</code></pre>

<p>A successful response has <code>ok: true</code> and a <code>result</code> field. A method-level failure has <code>ok: false</code> and an <code>error</code> string. Method-level failures still use HTTP <code>200 OK</code>; only transport and authentication failures use non-200 status codes.</p>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "height": 0,
    "hash": "BLOCK_HASH",
    "tx_count": 1
  }
}</code></pre>

<pre><code class="language-json">{
  "ok": false,
  "error": "missing required 'addr_hashes' array (pass an explicit list of 64-char hex address hashes)"
}</code></pre>

<p>Examples in this reference use uppercase placeholders such as <code>TIP_HASH</code>, <code>TXID</code>, and <code>ADDR_HASH</code> where a real 64-character hex value would appear.</p>

<h2>Method index</h2>

<table>
<thead><tr><th>Method</th><th>Purpose</th><th>Key parameters</th></tr></thead>
<tbody>
<tr><td><a href="#info"><code>info</code></a></td><td>Chain, mempool, storage, peer, and network status.</td><td>none</td></tr>
<tr><td><a href="#seen_addresses"><code>seen_addresses</code></a></td><td>Which address hashes have ever been seen on-chain or in the mempool.</td><td><code>addr_hashes</code></td></tr>
<tr><td><a href="#utxos"><code>utxos</code></a></td><td>Spendable UTXOs for a set of address hashes.</td><td><code>addr_hashes</code></td></tr>
<tr><td><a href="#address_history"><code>address_history</code></a></td><td>Paginated transaction history for a set of address hashes.</td><td><code>addr_hashes</code>, <code>limit</code>, <code>offset</code>, <code>include_mempool</code></td></tr>
<tr><td><a href="#mempool"><code>mempool</code></a></td><td>Current mempool summary and transaction list.</td><td>none</td></tr>
<tr><td><a href="#get_tx"><code>get_tx</code></a></td><td>Decoded transaction lookup by txid.</td><td><code>txid</code></td></tr>
<tr><td><a href="#get_headers"><code>get_headers</code></a></td><td>Paginated block headers.</td><td><code>from_height</code>, <code>count</code></td></tr>
<tr><td><a href="#get_block"><code>get_block</code></a></td><td>Block by height or hash, optionally with decoded transactions.</td><td><code>height</code> or <code>hash</code>, <code>verbose</code></td></tr>
<tr><td><a href="#get_block_template"><code>get_block_template</code></a></td><td>Build a mining template and RandomX seed.</td><td><code>address</code></td></tr>
<tr><td><a href="#submit_block"><code>submit_block</code></a></td><td>Submit a solved serialized block.</td><td><code>block_hex</code></td></tr>
<tr><td><a href="#submit_tx"><code>submit_tx</code></a></td><td>Validate, accept, and relay a serialized transaction.</td><td><code>tx_hex</code>, <code>fast_fluff</code></td></tr>
<tr><td><a href="#bump_tx"><code>bump_tx</code></a></td><td>Submit an Ownership-Proven FSS-RBF fee bump.</td><td><code>bump_hex</code></td></tr>
<tr><td><a href="#dsproofs"><code>dsproofs</code></a></td><td>List active 0-conf double-spend proofs.</td><td>none</td></tr>
<tr><td><a href="#mine"><code>mine</code></a></td><td>Synchronously mine blocks inside the node.</td><td><code>address</code>, <code>blocks</code>, <code>threads</code>, <code>full_mem</code></td></tr>
<tr><td><a href="#add_peer"><code>add_peer</code></a></td><td>Add an explicit peer.</td><td><code>peer</code> or <code>address</code></td></tr>
<tr><td><a href="#peers"><code>peers</code></a></td><td>Detailed connected-peer metadata.</td><td>none</td></tr>
<tr><td><a href="#ban_list"><code>ban_list</code></a></td><td>Current IP ban list.</td><td>none</td></tr>
</tbody>
</table>

<h2>Common data types</h2>

<h3>Amounts and hashes</h3>

<ul>
  <li>All amounts are integer <strong>grains</strong>. <code>1 XSL = 100,000,000 grains</code>.</li>
  <li><code>txid</code>, <code>wtxid</code>, <code>hash</code>, <code>prev_hash</code>, <code>merkle_root</code>, and <code>addr_hash</code> are 64-character lowercase hex strings (32 bytes).</li>
  <li><code>addr_hash</code> is the 32-byte address commitment, not the Bech32m or legacy address string. A wallet derives it from the address or public key.</li>
  <li>Outpoints are compact chain positions: <code>{"height": u64, "tx_index": u32, "out_index": u32}</code>.</li>
</ul>

<h3>OutPoint, Output, and UTXO</h3>

<table>
<thead><tr><th>Object</th><th>Fields</th></tr></thead>
<tbody>
<tr><td><code>OutPoint</code></td><td><code>height</code> (u64), <code>tx_index</code> (u32), <code>out_index</code> (u32).</td></tr>
<tr><td><code>Output</code></td><td><code>addr_version</code> (1 or 2), <code>addr_hash</code> (64-hex), <code>amount</code> (grains).</td></tr>
<tr><td><code>Utxo</code></td><td><code>txid</code> (creating transaction), <code>output</code> (Output), <code>is_coinbase</code> (bool).</td></tr>
<tr><td><code>SpendableUtxo</code></td><td><code>outpoint</code>, <code>utxo</code>, <code>mature</code> (bool). <code>mature</code> is evaluated at the next block height.</td></tr>
</tbody>
</table>

<h3>Decoded inputs and outputs</h3>

<p><code>get_tx</code> and verbose <code>get_block</code> return decoded inputs and outputs:</p>

<table>
<thead><tr><th>Decoded input field</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><code>height</code>, <code>tx_index</code>, <code>out_index</code></td><td>The spent outpoint.</td></tr>
<tr><td><code>amount</code></td><td>Previous output amount in grains, or <code>null</code> if the prevout could not be resolved (for example on a pruned node).</td></tr>
<tr><td><code>address</code></td><td>Legacy <code>xsl1:</code>/<code>xsl2:</code> address string for the prevout, or <code>null</code>.</td></tr>
<tr><td><code>addr_version</code>, <code>addr_hash</code></td><td>Version and 32-byte commitment, or <code>null</code>.</td></tr>
</tbody>
</table>

<table>
<thead><tr><th>Decoded output field</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td>Output index within the transaction.</td></tr>
<tr><td><code>address</code></td><td>Legacy address string.</td></tr>
<tr><td><code>addr_version</code></td><td><code>1</code> single-key or <code>2</code> multisig.</td></tr>
<tr><td><code>addr_hash</code></td><td>32-byte address commitment, 64-hex.</td></tr>
<tr><td><code>amount</code></td><td>Amount in grains.</td></tr>
</tbody>
</table>

<h3>Peer and ban objects</h3>

<table>
<thead><tr><th><code>PeerInfo</code></th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><code>id</code></td><td>Internal session id.</td></tr>
<tr><td><code>addr</code></td><td>Display address of the session.</td></tr>
<tr><td><code>advertised_addr</code></td><td>Address the peer advertised, if any.</td></tr>
<tr><td><code>direction</code></td><td><code>"inbound"</code> or <code>"outbound"</code>.</td></tr>
<tr><td><code>best_height</code></td><td>Peer's best known height.</td></tr>
<tr><td><code>misbehavior_score</code></td><td>Accumulated misbehavior score.</td></tr>
<tr><td><code>connected_secs</code>, <code>last_seen_secs</code></td><td>Session timing in seconds.</td></tr>
<tr><td><code>rtt_ms</code></td><td>Round-trip time estimate in milliseconds, if known.</td></tr>
</tbody>
</table>

<table>
<thead><tr><th><code>BanInfo</code></th><th>Meaning</th></tr></thead>
<tbody>
<tr><td><code>ip</code></td><td>Banned IP address.</td></tr>
<tr><td><code>score</code></td><td>Misbehavior score at ban time.</td></tr>
<tr><td><code>reason</code></td><td>Human-readable ban reason.</td></tr>
<tr><td><code>banned_at</code>, <code>expires_at</code></td><td>Unix timestamps.</td></tr>
<tr><td><code>remaining_secs</code></td><td>Seconds until the ban expires.</td></tr>
</tbody>
</table>

<h2 id="info">info</h2>

<p>Returns a snapshot of chain, mempool, storage, peer, and network state. It takes no parameters and is the cheapest health check.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td>—</td><td>—</td><td>—</td><td>No parameters. Send <code>{}</code> or omit <code>params</code>.</td></tr>
</tbody>
</table>

<table>
<thead><tr><th>Result field</th><th>Type</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>height</code></td><td>u64</td><td>Active chain height.</td></tr>
<tr><td><code>header_height</code></td><td>u64</td><td>Highest known header height.</td></tr>
<tr><td><code>tip_hash</code></td><td>64-hex</td><td>Active tip block hash.</td></tr>
<tr><td><code>genesis_hash</code></td><td>64-hex</td><td>Network genesis hash.</td></tr>
<tr><td><code>mempool_len</code></td><td>usize</td><td>Number of mempool transactions.</td></tr>
<tr><td><code>mempool_bytes</code></td><td>usize</td><td>Total serialized mempool bytes.</td></tr>
<tr><td><code>utxo_count</code></td><td>usize</td><td>Active UTXO count.</td></tr>
<tr><td><code>pruned_below_height</code></td><td>u64</td><td>Blocks below this height have been pruned; <code>0</code> when unpruned.</td></tr>
<tr><td><code>next_target_bits</code></td><td>string</td><td>Next block's compact target, formatted <code>0x........</code>.</td></tr>
<tr><td><code>peers</code></td><td>array&lt;string&gt;</td><td>Known peer addresses.</td></tr>
<tr><td><code>connected_peers</code></td><td>usize</td><td>Active sessions.</td></tr>
<tr><td><code>ban_count</code></td><td>usize</td><td>Current bans.</td></tr>
<tr><td><code>network</code></td><td>string</td><td><code>mainnet</code>, <code>testnet</code>, or <code>devnet</code>.</td></tr>
<tr><td><code>coinbase_maturity</code></td><td>u64</td><td>Coinbase maturity for the active network.</td></tr>
<tr><td><code>block_reward</code></td><td>u64</td><td>Fixed block subsidy in grains (<code>100000000</code>).</td></tr>
<tr><td><code>dust_floor</code></td><td>u64</td><td>Non-consensus relay/wallet dust floor in grains (<code>5000</code>).</td></tr>
<tr><td><code>txindex</code></td><td>bool</td><td>Whether the persistent transaction index is enabled.</td></tr>
<tr><td><code>clock_skew_warnings</code></td><td>u64</td><td>Headers/blocks rejected as too far in the future.</td></tr>
<tr><td><code>dsproof_count</code></td><td>usize</td><td>Active 0-conf double-spend proofs.</td></tr>
</tbody>
</table>

<pre><code class="language-bash">curl -sS http://127.0.0.1:18332 \
  -H "X-Scruple-Cookie: $(cat ./data/.cookie)" \
  -H 'Content-Type: application/json' \
  -d '{"method":"info","params":{}}'</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "height": 12345,
    "header_height": 12345,
    "tip_hash": "TIP_HASH",
    "genesis_hash": "GENESIS_HASH",
    "mempool_len": 3,
    "mempool_bytes": 1042,
    "utxo_count": 20001,
    "pruned_below_height": 0,
    "next_target_bits": "0x1e0fffff",
    "peers": ["203.0.113.10:18333"],
    "connected_peers": 1,
    "ban_count": 0,
    "network": "mainnet",
    "coinbase_maturity": 24,
    "block_reward": 100000000,
    "dust_floor": 5000,
    "txindex": true,
    "clock_skew_warnings": 0,
    "dsproof_count": 0
  }
}</code></pre>

<h2 id="seen_addresses">seen_addresses</h2>

<p>Given a set of 32-byte address hashes, returns the subset that has ever been confirmed on-chain (including spent or pruned outputs) or is currently present in the mempool. This is how HD wallets recover used addresses beyond a gap without relying on UTXO presence alone.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>addr_hashes</code></td><td>array&lt;64-hex&gt;</td><td><span class="required">required</span></td><td>Address hashes to test. Maximum 1,000 entries. An empty array returns <code>[]</code>.</td></tr>
</tbody>
</table>

<p>Result: an array of the 64-hex hashes that were seen. Omitting <code>addr_hashes</code> or passing <code>null</code> is an error; the method never dumps the full seen-address set.</p>

<pre><code class="language-json">{
  "method": "seen_addresses",
  "params": {
    "addr_hashes": ["ADDR_HASH_A", "ADDR_HASH_B"]
  }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": ["ADDR_HASH_A"]
}</code></pre>

<h2 id="utxos">utxos</h2>

<p>Returns spendable UTXOs for a set of address hashes. Coinbase outputs include a <code>mature</code> flag evaluated against the next block height. The node never returns the full UTXO set in one call.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>addr_hashes</code></td><td>array&lt;64-hex&gt;</td><td><span class="required">required</span></td><td>Address hashes to query. Maximum 1,000 entries. An empty array returns <code>[]</code>.</td></tr>
</tbody>
</table>

<pre><code class="language-json">{
  "method": "utxos",
  "params": {
    "addr_hashes": ["ADDR_HASH"]
  }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": [
    {
      "outpoint": { "height": 12345, "tx_index": 1, "out_index": 0 },
      "utxo": {
        "txid": "TXID",
        "output": {
          "addr_version": 1,
          "addr_hash": "ADDR_HASH",
          "amount": 100000000
        },
        "is_coinbase": false
      },
      "mature": true
    }
  ]
}</code></pre>

<h2 id="address_history">address_history</h2>

<p>Returns paginated wallet-style history for a set of address hashes. Mempool entries are returned first, then confirmed entries scanned newest-to-oldest. Each entry reports the signed net movement for the queried addresses, the fee when every input could be resolved, and decoded wallet/external outputs.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>addr_hashes</code></td><td>array&lt;64-hex&gt;</td><td><span class="optional">optional</span></td><td>Address hashes to match. Maximum 1,000. If omitted or empty, the result is <code>[]</code>.</td></tr>
<tr><td><code>include_mempool</code></td><td>bool</td><td><span class="optional">optional</span></td><td>Include unconfirmed mempool entries. Defaults to <code>true</code>.</td></tr>
<tr><td><code>limit</code></td><td>integer</td><td><span class="optional">optional</span></td><td>Page size 1–1,000. Defaults to <code>100</code>.</td></tr>
<tr><td><code>offset</code></td><td>integer</td><td><span class="optional">optional</span></td><td>Entries to skip. Defaults to <code>0</code>.</td></tr>
</tbody>
</table>

<table>
<thead><tr><th>Entry field</th><th>Type</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>txid</code></td><td>64-hex</td><td>Transaction id.</td></tr>
<tr><td><code>direction</code></td><td>string</td><td><code>mined</code>, <code>received</code>, <code>sent</code>, or <code>self</code>.</td></tr>
<tr><td><code>amount</code></td><td>i64</td><td>Signed net movement in grains. Positive for mined/received, negative for sent/self.</td></tr>
<tr><td><code>fee</code></td><td>u64</td><td>Full transaction fee in grains, or <code>0</code> when inputs are unresolved or the transaction is coinbase.</td></tr>
<tr><td><code>block_height</code></td><td>u64|null</td><td>Confirmation height, or <code>null</code> for mempool.</td></tr>
<tr><td><code>timestamp</code></td><td>u64|null</td><td>Block timestamp, or <code>null</code> for mempool.</td></tr>
<tr><td><code>confirmations</code></td><td>u64</td><td>Confirmations; <code>0</code> for mempool.</td></tr>
<tr><td><code>coinbase</code></td><td>bool</td><td>Whether the transaction is a coinbase.</td></tr>
<tr><td><code>wallet_outputs</code></td><td>array</td><td>Outputs paying the queried addresses: <code>out_index</code>, <code>addr_hash</code>, <code>amount</code>.</td></tr>
<tr><td><code>wallet_inputs</code></td><td>array</td><td>Inputs spending the queried addresses: <code>outpoint</code>, <code>addr_hash</code>, <code>amount</code>.</td></tr>
<tr><td><code>external_outputs</code></td><td>array</td><td>Outputs paying other addresses.</td></tr>
<tr><td><code>raw_hex</code></td><td>string</td><td>Serialized transaction hex.</td></tr>
</tbody>
</table>

<pre><code class="language-json">{
  "method": "address_history",
  "params": {
    "addr_hashes": ["ADDR_HASH"],
    "include_mempool": true,
    "limit": 50,
    "offset": 0
  }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": [
    {
      "txid": "TXID",
      "direction": "received",
      "amount": 40000000,
      "fee": 312,
      "block_height": 12345,
      "timestamp": 1796256300,
      "confirmations": 7,
      "coinbase": false,
      "wallet_outputs": [
        { "out_index": 1, "addr_hash": "ADDR_HASH", "amount": 40000000 }
      ],
      "wallet_inputs": [],
      "external_outputs": [
        { "out_index": 0, "addr_hash": "OTHER_HASH", "amount": 12345678 }
      ],
      "raw_hex": "0100..."
    }
  ]
}</code></pre>

<div class="callout note">
  <span class="callout-title">History on pruned nodes</span>
  <p>Confirmed history is scanned from stored block bodies and undo prevouts. A pruned node cannot reconstruct history for blocks older than its prune window. For full historical address history, run an unpruned node.</p>
</div>

<h2 id="mempool">mempool</h2>

<p>Returns a summary of the current mempool and one entry per transaction. It takes no parameters.</p>

<table>
<thead><tr><th>Result field</th><th>Type</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>count</code></td><td>usize</td><td>Number of transactions.</td></tr>
<tr><td><code>bytes</code></td><td>usize</td><td>Total serialized bytes.</td></tr>
<tr><td><code>txs</code></td><td>array</td><td>Entries with <code>txid</code>, <code>fee</code>, <code>bytes</code>, <code>fee_per_byte</code>, <code>inputs</code>, and <code>outputs</code> counts.</td></tr>
</tbody>
</table>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "count": 1,
    "bytes": 412,
    "txs": [
      {
        "txid": "TXID",
        "fee": 412,
        "bytes": 412,
        "fee_per_byte": 1.0,
        "inputs": 1,
        "outputs": 2
      }
    ]
  }
}</code></pre>

<h2 id="get_tx">get_tx</h2>

<p>Looks up a transaction by txid. Mempool transactions are always available. Confirmed transactions require the node to be running with <code>--txindex</code>.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>txid</code></td><td>64-hex</td><td><span class="required">required</span></td><td>Transaction id.</td></tr>
</tbody>
</table>

<table>
<thead><tr><th>Result field</th><th>Type</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>txid</code>, <code>wtxid</code></td><td>64-hex</td><td>Non-malleable txid and witness txid.</td></tr>
<tr><td><code>status</code></td><td>string</td><td><code>mempool</code> or <code>confirmed</code>.</td></tr>
<tr><td><code>confirmations</code></td><td>u64</td><td>Confirmations; <code>0</code> for mempool.</td></tr>
<tr><td><code>block_height</code>, <code>block_hash</code>, <code>tx_index</code>, <code>timestamp</code></td><td>mixed</td><td>Confirmation location, or <code>null</code> for mempool.</td></tr>
<tr><td><code>is_coinbase</code></td><td>bool</td><td>Coinbase transaction flag.</td></tr>
<tr><td><code>bytes</code></td><td>usize</td><td>Serialized size.</td></tr>
<tr><td><code>fee</code></td><td>u64|null</td><td>Fee in grains when inputs are resolvable.</td></tr>
<tr><td><code>fee_per_byte</code></td><td>f64|null</td><td>Fee rate.</td></tr>
<tr><td><code>double_spend_detected</code></td><td>bool</td><td>True for a mempool transaction with an active double-spend proof.</td></tr>
<tr><td><code>inputs</code>, <code>outputs</code></td><td>array</td><td>Decoded inputs and outputs (see common data types).</td></tr>
<tr><td><code>raw_hex</code></td><td>string</td><td>Serialized transaction hex.</td></tr>
</tbody>
</table>

<pre><code class="language-json">{
  "method": "get_tx",
  "params": { "txid": "TXID" }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "txid": "TXID",
    "wtxid": "WTXID",
    "status": "confirmed",
    "confirmations": 12,
    "block_height": 12345,
    "block_hash": "BLOCK_HASH",
    "tx_index": 1,
    "timestamp": 1796256300,
    "is_coinbase": false,
    "bytes": 412,
    "fee": 412,
    "fee_per_byte": 1.0,
    "double_spend_detected": false,
    "inputs": [
      {
        "height": 12300,
        "tx_index": 1,
        "out_index": 0,
        "amount": 100000000,
        "address": "xsl1:ADDR_HASH",
        "addr_version": 1,
        "addr_hash": "ADDR_HASH"
      }
    ],
    "outputs": [
      {
        "index": 0,
        "address": "xsl1:OTHER_HASH",
        "addr_version": 1,
        "addr_hash": "OTHER_HASH",
        "amount": 40000000
      }
    ],
    "raw_hex": "0100..."
  }
}</code></pre>

<div class="callout note">
  <span class="callout-title">No txindex, no confirmed lookup</span>
  <p>If the transaction is not in the mempool and <code>--txindex</code> is disabled, the error explains that the node must be started with <code>--txindex</code> to look up confirmed transactions.</p>
</div>

<h2 id="get_headers">get_headers</h2>

<p>Returns a page of active-chain headers. Omitting <code>from_height</code> returns the most recent <code>count</code> headers ending at the tip.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>from_height</code></td><td>u64</td><td><span class="optional">optional</span></td><td>First height to return. Defaults to the last <code>count</code> headers ending at the tip.</td></tr>
<tr><td><code>count</code></td><td>u64</td><td><span class="optional">optional</span></td><td>Number of headers, 1–2,000. Defaults to <code>100</code>.</td></tr>
</tbody>
</table>

<p>Result: <code>{ "tip_height": u64, "headers": [...] }</code>. Each header has <code>height</code>, <code>hash</code>, <code>prev_hash</code>, <code>merkle_root</code>, <code>timestamp</code>, <code>target_bits</code> (<code>0x........</code>), <code>nonce</code>, <code>work</code> (32-byte big-endian work as 64-hex), <code>tx_count</code>, and <code>bytes</code>.</p>

<pre><code class="language-json">{
  "method": "get_headers",
  "params": { "from_height": 0, "count": 2 }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "tip_height": 12345,
    "headers": [
      {
        "height": 0,
        "hash": "GENESIS_HASH",
        "prev_hash": "GENESIS_COMMITMENT",
        "merkle_root": "MERKLE_ROOT",
        "timestamp": 1796256000,
        "target_bits": "0x1e0fffff",
        "nonce": 0,
        "work": "WORK_HEX",
        "tx_count": 1,
        "bytes": 145
      }
    ]
  }
}</code></pre>

<h2 id="get_block">get_block</h2>

<p>Returns a block by height or hash. By default the result includes metadata, txids, and raw block hex. Set <code>verbose: true</code> to include decoded transactions with resolved inputs and fees.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>height</code></td><td>u64</td><td><span class="optional">optional</span></td><td>Block height. Provide this or <code>hash</code>.</td></tr>
<tr><td><code>hash</code></td><td>64-hex</td><td><span class="optional">optional</span></td><td>Block hash. Provide this or <code>height</code>.</td></tr>
<tr><td><code>verbose</code></td><td>bool</td><td><span class="optional">optional</span></td><td>Include decoded <code>txs</code>. Defaults to <code>false</code>.</td></tr>
</tbody>
</table>

<p>Result fields: <code>height</code>, <code>hash</code>, <code>prev_hash</code>, <code>merkle_root</code>, <code>timestamp</code>, <code>target_bits</code>, <code>nonce</code>, <code>tx_count</code>, <code>bytes</code>, <code>txids</code>, and <code>raw_hex</code>. With <code>verbose</code>, <code>txs</code> contains <code>txid</code>, <code>wtxid</code>, <code>tx_index</code>, <code>is_coinbase</code>, <code>bytes</code>, <code>fee</code>, <code>fee_per_byte</code>, <code>inputs</code>, and <code>outputs</code>.</p>

<pre><code class="language-json">{
  "method": "get_block",
  "params": { "height": 0, "verbose": true }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "height": 0,
    "hash": "GENESIS_HASH",
    "prev_hash": "GENESIS_COMMITMENT",
    "merkle_root": "MERKLE_ROOT",
    "timestamp": 1796256000,
    "target_bits": "0x1e0fffff",
    "nonce": 0,
    "tx_count": 1,
    "bytes": 145,
    "txids": ["GENESIS_TXID"],
    "raw_hex": "0100...",
    "txs": [
      {
        "txid": "GENESIS_TXID",
        "wtxid": "GENESIS_WTXID",
        "tx_index": 0,
        "is_coinbase": true,
        "bytes": 60,
        "fee": 0,
        "fee_per_byte": 0.0,
        "inputs": [],
        "outputs": []
      }
    ]
  }
}</code></pre>

<p>On a pruned node, requesting a block below <code>pruned_below_height</code> returns an error explaining that the block has been pruned. Verbose decoding may return <code>null</code> input amounts/addresses when prevouts are unavailable.</p>

<h2 id="get_block_template">get_block_template</h2>

<p>Builds a candidate block paying the supplied address and returns everything a miner needs: the serialized block, the header, the compact target, and the RandomX seed hash.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>address</code></td><td>string</td><td><span class="required">required</span></td><td>Reward address. Must match the node's active network. Bech32m or legacy <code>xsl1:</code>/<code>xsl2:</code> forms are accepted.</td></tr>
</tbody>
</table>

<table>
<thead><tr><th>Result field</th><th>Type</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>height</code></td><td>u64</td><td>Candidate block height.</td></tr>
<tr><td><code>prev_hash</code></td><td>64-hex</td><td>Parent block hash.</td></tr>
<tr><td><code>merkle_root</code></td><td>64-hex</td><td>Dual Merkle root.</td></tr>
<tr><td><code>timestamp</code></td><td>u64</td><td>Candidate timestamp.</td></tr>
<tr><td><code>target_bits</code></td><td>string</td><td>Compact target as <code>0x........</code>.</td></tr>
<tr><td><code>target_bits_u32</code></td><td>u32</td><td>Compact target as an integer.</td></tr>
<tr><td><code>seed_hash</code></td><td>64-hex</td><td>RandomX seed hash for this height.</td></tr>
<tr><td><code>tx_count</code></td><td>usize</td><td>Transactions in the template.</td></tr>
<tr><td><code>header_hex</code></td><td>string</td><td>Serialized 85-byte header.</td></tr>
<tr><td><code>block_hex</code></td><td>string</td><td>Serialized block, ready to solve and submit.</td></tr>
</tbody>
</table>

<pre><code class="language-json">{
  "method": "get_block_template",
  "params": { "address": "xsl1:ADDR_HASH" }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "height": 12346,
    "prev_hash": "TIP_HASH",
    "merkle_root": "MERKLE_ROOT",
    "timestamp": 1796256300,
    "target_bits": "0x1e0fffff",
    "target_bits_u32": 504627199,
    "seed_hash": "SEED_HASH",
    "tx_count": 4,
    "header_hex": "0100...",
    "block_hex": "0100..."
  }
}</code></pre>

<h2 id="submit_block">submit_block</h2>

<p>Submits a solved serialized block to the node. The node validates the header, proof-of-work, Merkle root, timestamp, difficulty, coinbase, and all transactions before accepting it.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>block_hex</code></td><td>string</td><td><span class="required">required</span></td><td>Hex-encoded serialized block. Raw block must be at most 1,000,000 bytes; hex string at most 2,000,000 characters.</td></tr>
</tbody>
</table>

<p>Result: <code>height</code>, <code>hash</code>, and <code>became_tip</code>. A block can be accepted but not become the active tip if it extends a side branch; refresh the template and continue.</p>

<pre><code class="language-json">{
  "method": "submit_block",
  "params": { "block_hex": "0100..." }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "height": 12346,
    "hash": "BLOCK_HASH",
    "became_tip": true
  }
}</code></pre>

<h2 id="submit_tx">submit_tx</h2>

<p>Validates a serialized transaction, adds it to the mempool if it passes consensus and policy checks, and relays it. By default the transaction originates in the Dandelion++ stem phase; <code>fast_fluff: true</code> immediately fluff-broadcasts it.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>tx_hex</code></td><td>string</td><td><span class="required">required</span></td><td>Hex-encoded serialized transaction. Raw transaction must be at most 100,000 bytes.</td></tr>
<tr><td><code>fast_fluff</code></td><td>bool</td><td><span class="optional">optional</span></td><td>Bypass the stem phase and fluff immediately. Defaults to <code>false</code>.</td></tr>
</tbody>
</table>

<p>Result: <code>txid</code>, <code>fee</code>, <code>bytes</code>, and <code>fast_fluff</code>. Policy failures (dust, fee rate, mempool limits, double spends, invalid signatures) return <code>ok: false</code> with the reason.</p>

<pre><code class="language-json">{
  "method": "submit_tx",
  "params": {
    "tx_hex": "0100...",
    "fast_fluff": true
  }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "txid": "TXID",
    "fee": 412,
    "bytes": 412,
    "fast_fluff": true
  }
}</code></pre>

<h2 id="bump_tx">bump_tx</h2>

<p>Submits an Ownership-Proven FSS-RBF <code>TxBump</code> to replace one or more conflicting mempool transactions with a higher-fee transaction. The bump must strictly raise the fee rate and total fee, preserve recipient outputs, and attach shrink proofs for any output it reduces or removes.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>bump_hex</code></td><td>string</td><td><span class="required">required</span></td><td>Hex-encoded serialized <code>TxBump</code>. Maximum 116,384 bytes (100,000-byte transaction plus up to four 4,096-byte shrink proofs).</td></tr>
</tbody>
</table>

<p>Result: <code>txid</code>, <code>fee</code>, <code>bytes</code>, and <code>replaced_txids</code>. Rejections include insufficient fee increase, missing/extra shrink proofs, unauthorized output changes, or a conflicting transaction that is not replaceable.</p>

<pre><code class="language-json">{
  "method": "bump_tx",
  "params": { "bump_hex": "0100..." }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "txid": "NEW_TXID",
    "fee": 900,
    "bytes": 420,
    "replaced_txids": ["OLD_TXID"]
  }
}</code></pre>

<h2 id="dsproofs">dsproofs</h2>

<p>Lists active 0-conf double-spend proofs. When a node detects a valid conflicting spend that is not an authorized FSS-RBF replacement, it rejects the conflict, records a compact proof, and exposes it here and via <code>get_tx</code>'s <code>double_spend_detected</code> flag.</p>

<p>Result: an array of objects with <code>outpoint</code> formatted as <code>"height:tx_index:out_index"</code>, <code>original_txid</code>, and <code>conflicting_txid</code>.</p>

<pre><code class="language-json">{
  "ok": true,
  "result": [
    {
      "outpoint": "12345:1:0",
      "original_txid": "ORIGINAL_TXID",
      "conflicting_txid": "CONFLICTING_TXID"
    }
  ]
}</code></pre>

<h2 id="mine">mine</h2>

<p>Synchronously mines one or more blocks inside the node using the RandomX miner. This is convenient for scripts and small batches, but it holds a node-wide mining lock and can run for a long time on high-difficulty networks.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>address</code></td><td>string</td><td><span class="required">required</span></td><td>Reward address, matching the active network.</td></tr>
<tr><td><code>blocks</code></td><td>integer</td><td><span class="optional">optional</span></td><td>Number of blocks, 1–100. Defaults to <code>1</code>.</td></tr>
<tr><td><code>threads</code></td><td>integer</td><td><span class="optional">optional</span></td><td>Worker threads, 1–64. Defaults to <code>1</code>.</td></tr>
<tr><td><code>full_mem</code></td><td>bool</td><td><span class="optional">optional</span></td><td>Use RandomX Full-Memory mode. Defaults to <code>false</code>.</td></tr>
</tbody>
</table>

<p>Result: <code>{ "mined": [ { "height", "hash", "txs", "bytes", "hashes", "threads", "full_mem" } ] }</code>. If another RPC mining operation is in progress, the method returns an error instead of queueing.</p>

<pre><code class="language-json">{
  "method": "mine",
  "params": {
    "address": "xsl1:ADDR_HASH",
    "blocks": 1,
    "threads": 4,
    "full_mem": false
  }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": {
    "mined": [
      {
        "height": 12346,
        "hash": "BLOCK_HASH",
        "txs": 1,
        "bytes": 145,
        "hashes": 1048576,
        "threads": 4,
        "full_mem": false
      }
    ]
  }
}</code></pre>

<div class="callout warn">
  <span class="callout-title">Client timeouts</span>
  <p>A synchronous <code>mine</code> call can exceed a typical HTTP client timeout. The built-in RPC client defaults to 300 seconds; for mainnet mining, prefer <code>scruple mine --continuous</code>, which manages templates and stale-tip cancellation.</p>
</div>

<h2 id="add_peer">add_peer</h2>

<p>Adds an explicit peer to the node. Explicit peers bypass the outbound <code>/16</code> IPv4 and <code>/32</code> IPv6 subnet diversity checks, which is useful for LAN clusters. Gossiped and DNS peers remain diversity-enforced.</p>

<table>
<thead><tr><th>Parameter</th><th>Type</th><th>Required</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>peer</code></td><td>string</td><td><span class="required">required*</span></td><td>Peer address as <code>host:port</code>. Alias: <code>address</code>.</td></tr>
<tr><td><code>address</code></td><td>string</td><td><span class="required">required*</span></td><td>Alias for <code>peer</code>.</td></tr>
</tbody>
</table>

<p>* Provide either <code>peer</code> or <code>address</code>.</p>

<pre><code class="language-json">{
  "method": "add_peer",
  "params": { "peer": "192.168.1.11:18333" }
}</code></pre>

<pre><code class="language-json">{
  "ok": true,
  "result": { "peer": "192.168.1.11:18333", "added": true }
}</code></pre>

<h2 id="peers">peers</h2>

<p>Returns detailed metadata for currently connected peers. It takes no parameters. See <code>PeerInfo</code> in common data types for field meanings.</p>

<pre><code class="language-json">{
  "ok": true,
  "result": [
    {
      "id": 1,
      "addr": "203.0.113.10:18333",
      "advertised_addr": "203.0.113.10:18333",
      "direction": "outbound",
      "best_height": 12345,
      "misbehavior_score": 0,
      "connected_secs": 600,
      "last_seen_secs": 2,
      "rtt_ms": 42
    }
  ]
}</code></pre>

<h2 id="ban_list">ban_list</h2>

<p>Returns the current IP ban list. It takes no parameters. Bans expire automatically; <code>remaining_secs</code> reports the time left.</p>

<pre><code class="language-json">{
  "ok": true,
  "result": [
    {
      "ip": "198.51.100.7",
      "score": 120,
      "reason": "invalid header",
      "banned_at": 1796256000,
      "expires_at": 1796259600,
      "remaining_secs": 3600
    }
  ]
}</code></pre>

<h2>Errors</h2>

<h3>HTTP status codes</h3>

<table>
<thead><tr><th>Status</th><th>When</th><th>Body</th></tr></thead>
<tbody>
<tr><td><code>200 OK</code></td><td>Request parsed. Check <code>ok</code> for method success or failure.</td><td><code>RpcResponse</code> envelope.</td></tr>
<tr><td><code>400 Bad Request</code></td><td>Malformed request line or headers, duplicate/invalid <code>Content-Length</code>, unsupported <code>Transfer-Encoding</code>, truncated body, or malformed JSON.</td><td><code>{"ok":false,"error":"..."}</code></td></tr>
<tr><td><code>401 Unauthorized</code></td><td>Missing or invalid cookie. Includes <code>WWW-Authenticate: Basic realm="scruple-rpc"</code>.</td><td><code>{"ok":false,"error":"unauthorized: missing or invalid RPC cookie"}</code></td></tr>
<tr><td><code>405 Method Not Allowed</code></td><td>Anything other than <code>POST</code>. Includes <code>Allow: POST</code>.</td><td><code>{"ok":false,"error":"only POST is allowed"}</code></td></tr>
<tr><td><code>408 Request Timeout</code></td><td>The request exceeded the 15-second deadline or a socket timeout.</td><td><code>{"ok":false,"error":"request timed out"}</code></td></tr>
<tr><td><code>413 Payload Too Large</code></td><td><code>Content-Length</code> exceeds 2,065,536 bytes.</td><td><code>{"ok":false,"error":"RPC request body exceeds limit (...)"}</code></td></tr>
<tr><td><code>431 Request Header Fields Too Large</code></td><td>More than 64 header lines or a header line over 8 KB.</td><td><code>{"ok":false,"error":"HTTP headers exceed size limit"}</code></td></tr>
</tbody>
</table>

<h3>Common method errors</h3>

<table>
<thead><tr><th>Error text</th><th>Cause</th></tr></thead>
<tbody>
<tr><td><code>'params' must be a JSON object</code></td><td><code>params</code> was an array, string, number, or boolean.</td></tr>
<tr><td><code>unknown RPC method: ...</code></td><td>Method name typo or unsupported method.</td></tr>
<tr><td><code>missing required 'addr_hashes' array ...</code></td><td><code>seen_addresses</code> or <code>utxos</code> called without the filter.</td></tr>
<tr><td><code>'addr_hashes' exceeds maximum length ...</code></td><td>More than 1,000 address hashes in one call.</td></tr>
<tr><td><code>'addr_hashes' entries must be 32 bytes ...</code></td><td>An entry is not 64 hex characters.</td></tr>
<tr><td><code>missing 'txid'</code> / <code>txid must be 32 bytes ...</code></td><td>Bad or missing transaction id.</td></tr>
<tr><td><code>transaction not found ... --txindex</code></td><td>Confirmed lookup on a node without <code>--txindex</code>.</td></tr>
<tr><td><code>provide either 'height' or 'hash'</code></td><td><code>get_block</code> called with neither selector.</td></tr>
<tr><td><code>block at height ... has been pruned</code></td><td>Requested block is below the prune window.</td></tr>
<tr><td><code>missing address</code></td><td><code>get_block_template</code> or <code>mine</code> called without a reward address.</td></tr>
<tr><td><code>'blocks' must be an integer between 1 and 100</code></td><td>Invalid <code>mine</code> block count.</td></tr>
<tr><td><code>'threads' must be an integer between 1 and 64</code></td><td>Invalid <code>mine</code> thread count.</td></tr>
<tr><td><code>another RPC mine operation is already in progress</code></td><td>A concurrent synchronous <code>mine</code> call holds the node mining lock.</td></tr>
<tr><td><code>node is shutting down</code></td><td>The node received a shutdown signal while mining.</td></tr>
<tr><td><code>missing 'peer' address</code></td><td><code>add_peer</code> called without <code>peer</code> or <code>address</code>.</td></tr>
<tr><td><code>block_hex exceeds 1 MB hard limit ...</code></td><td>Serialized block exceeds 1,000,000 bytes.</td></tr>
<tr><td><code>tx_hex exceeds MAX_TX_SIZE ...</code></td><td>Serialized transaction exceeds 100,000 bytes.</td></tr>
<tr><td><code>bump_hex exceeds MAX_TX_BUMP_LEN ...</code></td><td>Serialized bump exceeds 116,384 bytes.</td></tr>
</tbody>
</table>

<h2>Limits and timeouts</h2>

<table>
<thead><tr><th>Limit</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Request body</td><td>2,065,536 bytes (2 &times; 1,000,000 block bytes + 65,536 JSON overhead)</td></tr>
<tr><td>Header lines</td><td>64</td></tr>
<tr><td>Header line length</td><td>8,192 bytes</td></tr>
<tr><td>Read / write timeout</td><td>10 seconds each</td></tr>
<tr><td>Request deadline</td><td>15 seconds</td></tr>
<tr><td>Concurrent connections</td><td>64</td></tr>
<tr><td><code>addr_hashes</code> per call</td><td>1,000</td></tr>
<tr><td><code>address_history</code> page size</td><td>1–1,000, default 100</td></tr>
<tr><td><code>get_headers</code> count</td><td>1–2,000, default 100</td></tr>
<tr><td><code>mine</code> blocks / threads</td><td>1–100 blocks / 1–64 threads</td></tr>
<tr><td>Block size</td><td>1,000,000 serialized bytes</td></tr>
<tr><td>Transaction size</td><td>100,000 serialized bytes</td></tr>
<tr><td>TxBump size</td><td>116,384 serialized bytes</td></tr>
</tbody>
</table>

<h2>Client examples</h2>

<h3>curl</h3>

<pre><code class="language-bash">COOKIE=$(cat ./data/.cookie)
curl -sS http://127.0.0.1:18332 \
  -H "X-Scruple-Cookie: $COOKIE" \
  -H 'Content-Type: application/json' \
  -d '{
    "method": "get_block",
    "params": { "height": 0, "verbose": true }
  }'</code></pre>

<h3>Python (standard library)</h3>

<pre><code class="language-python">import json
import urllib.request
from pathlib import Path

RPC_URL = "http://127.0.0.1:18332"
COOKIE = Path("./data/.cookie").read_text().strip()


def call(method, params=None):
    body = json.dumps({"method": method, "params": params or {}}).encode()
    req = urllib.request.Request(
        RPC_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Scruple-Cookie": COOKIE,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if not payload.get("ok"):
        raise RuntimeError(payload.get("error", "RPC error"))
    return payload["result"]


info = call("info")
print(info["height"], info["network"])
print(call("get_headers", {"count": 3}))</code></pre>

<h3>Node.js (fetch)</h3>

<pre><code class="language-javascript">import fs from "node:fs";

const RPC_URL = "http://127.0.0.1:18332";
const cookie = fs.readFileSync("./data/.cookie", "utf8").trim();

async function call(method, params = {}) {
  const res = await fetch(RPC_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Scruple-Cookie": cookie,
    },
    body: JSON.stringify({ method, params }),
  });
  const payload = await res.json();
  if (!payload.ok) throw new Error(payload.error);
  return payload.result;
}

console.log(await call("info"));</code></pre>

<h3>Rust (library client)</h3>

<pre><code class="language-rust">use scruple::rpc::call_rpc;

fn main() -&gt; Result&lt;(), String&gt; {
    let cookie = std::fs::read_to_string("./data/.cookie").map_err(|e| e.to_string())?;
    let info = call_rpc(
        "127.0.0.1:18332",
        "info",
        serde_json::json!({}),
        Some(cookie.trim()),
    )?;
    println!("{info:#}");
    Ok(())
}</code></pre>

<h2>Block explorer recipe</h2>

<p>An explorer needs an archive-style node with the transaction index enabled:</p>

<pre><code class="language-bash">./target/release/scruple node \
  --network mainnet \
  --data-dir ./explorer-data \
  --rpc 127.0.0.1:18332 \
  --txindex</code></pre>

<ol>
  <li>Call <code>info</code> and confirm <code>txindex: true</code> and the current <code>height</code>.</li>
  <li>Page headers with <code>get_headers</code> (<code>from_height</code>, <code>count</code> up to 2,000).</li>
  <li>Fetch a block with <code>get_block</code> and <code>verbose: true</code> for decoded transactions and fees.</li>
  <li>Link transactions to a detail page with <code>get_tx</code>; confirmed lookups use the tx index.</li>
  <li>For wallet history, call <code>address_history</code> with the wallet's address hashes, paginating with <code>limit</code> and <code>offset</code>.</li>
  <li>For HD discovery, batch address hashes through <code>seen_addresses</code> and <code>utxos</code> (1,000 per call).</li>
</ol>

<p>The public <a href="https://explorer.scruple.money" target="_blank" rel="noreferrer">Scruple block explorer</a> implements this recipe against a testnet node.</p>

<div class="callout note">
  <span class="callout-title">Address hashes, not addresses</span>
  <p>The RPC filters use 32-byte <code>addr_hash</code> values. Decode a Bech32m address to its version and hash, or ask a wallet for the hash. Do not pass a full <code>xsl1:</code> string to <code>addr_hashes</code>.</p>
</div>

<h2>Implementation notes and review findings</h2>

<p>The following behaviours are worth knowing when integrating. They reflect the current implementation and are part of the documented contract unless the code changes.</p>

<ul>
  <li><strong>Not JSON-RPC 2.0.</strong> There is no <code>jsonrpc</code> version field and no request <code>id</code>; responses are correlated by connection order. Use one request per connection.</li>
  <li><strong>Method errors use HTTP 200.</strong> Always check the <code>ok</code> boolean, not just the HTTP status.</li>
  <li><strong>Confirmed <code>get_tx</code> requires <code>--txindex</code>.</strong> Mempool lookups work on any node; confirmed lookups need the index. <code>--txindex</code> and <code>--prune</code> are mutually exclusive.</li>
  <li><strong><code>address_history</code> with no filter returns <code>[]</code>.</strong> It does not dump all history. Supply <code>addr_hashes</code> explicitly.</li>
  <li><strong><code>utxos</code> and <code>seen_addresses</code> require an explicit filter.</strong> This prevents accidental full-UTXO-set or full-address-index dumps.</li>
  <li><strong><code>mine</code> is synchronous and globally serialized.</strong> A second concurrent call fails with a lock error. Long calls need a client timeout above the expected mining time.</li>
  <li><strong><code>get_block</code> by hash derives the height from the coinbase transaction.</strong> Valid blocks always have a coinbase first; a malformed block would yield a null height rather than a guessed value.</li>
  <li><strong><code>get_block_template</code> validates the address against the active network.</strong> A testnet Bech32m address on a mainnet node is rejected before template construction.</li>
  <li><strong><code>submit_tx</code> defaults to Dandelion++ stem relay.</strong> Use <code>fast_fluff: true</code> for immediate fluff broadcast in 0-conf point-of-sale flows.</li>
  <li><strong><code>add_peer</code> bypasses subnet diversity.</strong> This is intentional for LAN clusters; gossiped and DNS peers remain diversity-enforced.</li>
  <li><strong>The cookie rotates on every restart.</strong> Cache the file path, not the token. Re-read on 401.</li>
  <li><strong>The RPC listener is plaintext HTTP.</strong> Bind localhost or terminate TLS in front of it; do not expose it directly to an untrusted network.</li>
</ul>
"""
