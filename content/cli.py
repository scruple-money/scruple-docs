TITLE = "CLI Reference"
DESCRIPTION = "Every scruple and scruple-gui command and flag: wallet, multisig, node, genesis, info, mine, balance, send, bump-fee, and GUI options."
LEAD = "Every command and flag for the headless scruple binary and the scruple-gui desktop app."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">Help is authoritative</span>
  <p>This page mirrors the current CLI. Run <code>scruple &lt;command&gt; --help</code> or <code>scruple-gui --help</code> to confirm flags for your build.</p>
</div>

<h2>Global shape</h2>

<pre><code class="language-text">scruple &lt;COMMAND&gt; [OPTIONS]
scruple wallet &lt;ACTION&gt; [OPTIONS]
scruple multisig &lt;ACTION&gt; [OPTIONS]
scruple-gui [OPTIONS]</code></pre>

<p>Common options such as <code>--network</code>, <code>--rpc</code>, <code>--data-dir</code>, and <code>--cookie</code> appear on client commands. The node itself uses <code>--p2p</code>, <code>--rpc</code>, <code>--external-addr</code>, <code>--peer</code>, <code>--seed</code>, <code>--prune</code>, and <code>--txindex</code>.</p>

<h2>Environment variables</h2>

<table>
<thead><tr><th>Variable</th><th>Used by</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>SCRUPLE_PASSPHRASE</code></td><td>Wallet, send, mine, multisig sign</td><td>Non-interactive wallet passphrase. Preferred over <code>--passphrase</code>.</td></tr>
<tr><td><code>SCRUPLE_RPC_TOKEN</code></td><td>Node, GUI, and RPC client commands</td><td>Persistent RPC authentication token (32&ndash;512 ASCII chars) for LAN/headless setups.</td></tr>
</tbody>
</table>

<h2>scruple wallet</h2>

<h3>wallet new</h3>

<p>Create a new HD wallet, or derive the next receive address if the wallet file already exists.</p>

<pre><code class="language-text">scruple wallet new [OPTIONS]</code></pre>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Wallet file path.</td></tr>
<tr><td><code>--encrypt</code></td><td>off</td><td>Prompt for a passphrase and encrypt at rest.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Encryption passphrase. Discouraged; use <code>--encrypt</code> or the environment variable.</td></tr>
<tr><td><code>--entropy-dice &lt;ROLLS&gt;</code></td><td>none</td><td>BYOE dice rolls (<code>1</code>–<code>6</code>).</td></tr>
<tr><td><code>--entropy-coins &lt;FLIPS&gt;</code></td><td>none</td><td>BYOE coin flips (<code>0</code>/<code>1</code>/<code>H</code>/<code>T</code>).</td></tr>
<tr><td><code>--entropy-hex &lt;HEX&gt;</code></td><td>none</td><td>BYOE exact 64-character hex (32 bytes).</td></tr>
<tr><td><code>--entropy-text &lt;TEXT&gt;</code></td><td>none</td><td>BYOE arbitrary text.</td></tr>
<tr><td><code>--no-mix-os-rng</code></td><td>off</td><td>Do not mix 32 bytes of OS RNG with BYOE input. Requires a BYOE flag.</td></tr>
</tbody>
</table>

<h3>wallet recover</h3>

<p>Recover a deterministic HD wallet from a 24-word BIP-39 mnemonic. The destination must not already exist.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--mnemonic &lt;WORDS&gt;</code></td><td>prompt</td><td>Recovery phrase. Omit to be prompted without shell history.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Destination wallet file. Must not exist.</td></tr>
<tr><td><code>--encrypt</code></td><td>off</td><td>Prompt for a passphrase and encrypt at rest.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Encryption passphrase. Discouraged.</td></tr>
<tr><td><code>--gap-limit &lt;N&gt;</code></td><td>20</td><td>Initial receive addresses to derive.</td></tr>
</tbody>
</table>

<h3>wallet rescan</h3>

<p>Rescan a running node's UTXO set and ever-seen address index to discover used receive and change addresses.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>mainnet</td><td>Used to resolve the default RPC port.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:&lt;port&gt;</code></td><td>Node RPC address.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Reads <code>.cookie</code> from this directory.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>none</td><td>Explicit cookie token or file path.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Wallet to rescan.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
<tr><td><code>--gap-limit &lt;N&gt;</code></td><td>20</td><td>Consecutive unused addresses to scan past the highest used index.</td></tr>
</tbody>
</table>

<h3>wallet clear-pending</h3>

<p>Clear local pending outgoing UTXO locks and pending raw transactions. Use only when a broadcast transaction is known to be dead.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Wallet file.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
</tbody>
</table>

<h3>wallet list</h3>

<p>List derived receive/change addresses, wallet type (<code>HD</code>, <code>HD-subseed(index=N)</code>, or <code>legacy</code>), encryption status, key count, pending outgoing UTXOs, and recent local transactions.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>none</td><td>Also print checksummed Bech32m addresses for the network.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Wallet file.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
</tbody>
</table>

<h3>wallet pubkey</h3>

<p>Print the 83-byte SQIsign public key hex (166 characters) for a wallet index, for multisig coordination.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Wallet file.</td></tr>
<tr><td><code>--index &lt;N&gt;</code></td><td>0</td><td>HD address index, or 0-based position for legacy wallets.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
</tbody>
</table>

<h3>wallet derive-subseed</h3>

<p>Derive a SIP-0003 one-way <code>xslsubA...</code> sub-seed envelope from a primary mnemonic-backed wallet (alias: <code>derive-sub-seed</code>). Writes only the 105-character token to stdout for piping and a security notice to stderr. Refuses <code>--index 0</code> and refuses sub-seed or legacy wallets.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Primary mnemonic-backed wallet file.</td></tr>
<tr><td><code>--index &lt;N&gt;</code></td><td>required</td><td>Child sub-seed slot index (must be <code>&gt;= 1</code>; <code>0</code> is rejected).</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged; prefer <code>SCRUPLE_PASSPHRASE</code> or the prompt.</td></tr>
</tbody>
</table>

<h3>wallet import-subseed</h3>

<p>Create or recover an isolated SIP-0003 sub-seed wallet from a checksummed 105-character <code>xslsubA...</code> envelope (aliases: <code>from-subseed</code>, <code>from-sub-seed</code>). Reads from stdin/echo-disabled prompt by default and refuses to overwrite an existing wallet file. Imported sub-seed wallets work natively with both L1 commands and <code>scruple ecash</code> (no 24-word mnemonic required).</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--subseed &lt;TOKEN&gt;</code></td><td>stdin / prompt</td><td>SIP-0003 <code>xslsubA...</code> envelope. Omit or pass <code>-</code> to read from stdin/prompt; passing inline emits a warning.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Destination wallet file. Must not exist.</td></tr>
<tr><td><code>--encrypt</code></td><td>off</td><td>Prompt for a passphrase and encrypt the sub-seed wallet at rest.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Encryption passphrase. Discouraged.</td></tr>
<tr><td><code>--gap-limit &lt;N&gt;</code></td><td>1</td><td>Initial HD receive addresses to pre-derive (run <code>wallet rescan</code> to discover deeper history).</td></tr>
</tbody>
</table>

<h2>scruple multisig</h2>

<h3>multisig address</h3>

<p>Derive a canonical M-of-N <code>xsl2:</code> vault address from N cosigner public keys.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--threshold &lt;M&gt;</code></td><td>required</td><td>Required signatures, <code>1 &lt;= M &lt;= N &lt;= 15</code>.</td></tr>
<tr><td><code>--pubkey &lt;HEX&gt;</code></td><td>required, repeatable</td><td>83-byte SQIsign public key (166 hex chars).</td></tr>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>none</td><td>Emit Bech32m for the network instead of legacy <code>xsl2:</code> hex.</td></tr>
</tbody>
</table>

<h3>multisig propose</h3>

<p>Build an unsigned <code>PartialTx</code> JSON for offline cosigning.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>mainnet</td><td>Default RPC port resolution.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:&lt;port&gt;</code></td><td>Node RPC address.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Reads <code>.cookie</code> and writes <code>pending-multisig.json</code>.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>none</td><td>Explicit cookie token or file path.</td></tr>
<tr><td><code>--threshold &lt;M&gt;</code></td><td>required</td><td>Vault threshold.</td></tr>
<tr><td><code>--pubkey &lt;HEX&gt;</code></td><td>required, repeatable</td><td>Cosigner public keys.</td></tr>
<tr><td><code>--to &lt;ADDR&gt;</code></td><td>required</td><td>Recipient address.</td></tr>
<tr><td><code>--amount &lt;XSL&gt;</code></td><td>none</td><td>Amount in XSL; omit with <code>--send-max</code>.</td></tr>
<tr><td><code>--send-max</code></td><td>off</td><td>Sweep selected/mature vault UTXOs minus fee.</td></tr>
<tr><td><code>--fee-rate &lt;GR/B&gt;</code></td><td>1</td><td>Fee rate in grains per serialized byte.</td></tr>
<tr><td><code>--fee &lt;XSL&gt;</code></td><td>none</td><td>Explicit fee override, floored at bytes &times; rate.</td></tr>
<tr><td><code>--out &lt;PATH&gt;</code></td><td>required</td><td>Unsigned <code>PartialTx</code> output path.</td></tr>
<tr><td><code>--coin &lt;H:T:O&gt;</code></td><td>none, repeatable</td><td>Explicit vault UTXO selection.</td></tr>
<tr><td><code>--exclude &lt;H:T:O&gt;</code></td><td>none, repeatable</td><td>Outpoints to exclude.</td></tr>
<tr><td><code>--ignore-pending</code></td><td>off</td><td>Ignore tracked pending multisig outpoints.</td></tr>
</tbody>
</table>

<h3>multisig sign</h3>

<p>Offline-sign a <code>PartialTx</code> JSON with any matching SQIsign cosigner key(s) in a local wallet.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--in &lt;PATH&gt;</code></td><td>required</td><td>Input <code>PartialTx</code> JSON.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Cosigner wallet.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
<tr><td><code>--out &lt;PATH&gt;</code></td><td>input path</td><td>Updated JSON output path.</td></tr>
</tbody>
</table>

<h3>multisig finalize</h3>

<p>Verify threshold signatures, assemble the canonical transaction, and optionally broadcast.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--in &lt;PATH&gt;</code></td><td>required</td><td>Signed <code>PartialTx</code> JSON.</td></tr>
<tr><td><code>--broadcast</code></td><td>off</td><td>Broadcast via <code>submit_tx</code>.</td></tr>
<tr><td><code>--fast-fluff</code></td><td>off</td><td>Bypass Dandelion++ stem delay.</td></tr>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>mainnet</td><td>Default RPC port resolution.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:&lt;port&gt;</code></td><td>Node RPC address.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Reads <code>.cookie</code> when broadcasting.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>none</td><td>Explicit cookie token or file path.</td></tr>
</tbody>
</table>

<h2>scruple node</h2>

<p>Run a full validating node with P2P, JSON-RPC, redb storage, and optional pruning or txindex.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;mainnet|testnet|devnet&gt;</code></td><td>mainnet</td><td>Network preset.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Chainstate, peers, cookie, and related state.</td></tr>
<tr><td><code>--p2p &lt;ADDR&gt;</code></td><td><code>127.0.0.1:&lt;P2P port&gt;</code></td><td>TCP P2P bind address.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:&lt;RPC port&gt;</code></td><td>HTTP JSON-RPC bind address.</td></tr>
<tr><td><code>--external-addr &lt;IP:PORT&gt;</code></td><td>none</td><td>Public numeric address advertised in P2P HELLO.</td></tr>
<tr><td><code>--peer &lt;ADDR&gt;</code></td><td>none, repeatable</td><td>Explicit peer; bypasses subnet diversity.</td></tr>
<tr><td><code>--seed &lt;HOST:PORT&gt;</code></td><td>none, repeatable</td><td>Additional DNS/bootstrap seed.</td></tr>
<tr><td><code>--no-dns-seeds</code></td><td>off</td><td>Disable built-in DNS seeds.</td></tr>
<tr><td><code>--prune &lt;N&gt;</code></td><td>none</td><td>Keep the most recent N full blocks (minimum 288).</td></tr>
<tr><td><code>--txindex</code></td><td>off</td><td>Persistent confirmed-tx index. Mutually exclusive with <code>--prune</code>.</td></tr>
<tr><td><code>--rpc-cookie &lt;PATH&gt;</code></td><td>none</td><td>Mirror the RPC cookie to an extra path.</td></tr>
<tr><td><code>--rpc-token &lt;TOKEN|PATH&gt;</code></td><td>none</td><td>Use a persistent RPC token (or file path) instead of rotating random cookies per restart.</td></tr>
</tbody>
</table>

<h2>scruple genesis</h2>

<p>Print the deterministic genesis block, genesis commitment, hash, and RandomX Epoch-0 seed for a network.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;mainnet|testnet|devnet&gt;</code></td><td>mainnet</td><td>Network to inspect.</td></tr>
</tbody>
</table>

<h2>scruple info</h2>

<p>Query live chain status from a running node. Reads <code>&lt;data-dir&gt;/.cookie</code> automatically.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>none</td><td>Resolve the default RPC port.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:18332</code></td><td>Node RPC address.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Reads <code>.cookie</code> from this directory.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>none</td><td>Explicit cookie token or file path. Alias: <code>--rpc-cookie</code>.</td></tr>
</tbody>
</table>

<h2>scruple mine</h2>

<p>Mine RandomX blocks on a running node or connected to a <code>scruple-pool-v1</code> mining pool. See <a href="mining.html">Mining</a> for solo, LAN, and pool workflows.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>none</td><td>Resolve the default RPC port and validate pool network matching.</td></tr>
<tr><td><code>--pool &lt;URL&gt;</code></td><td>none</td><td>Connect to an external <code>scruple-pool-v1</code> WebSocket pool (<code>wss://</code> or <code>ws://</code>) instead of local node RPC.</td></tr>
<tr><td><code>--worker &lt;NAME&gt;</code></td><td><code>default</code></td><td>Worker name reported to the mining pool when <code>--pool</code> is enabled.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:18332</code></td><td>Node RPC address (ignored in <code>--pool</code> mode).</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Reads <code>.cookie</code> in solo mode.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>none</td><td>Explicit cookie/token or file path (alias: <code>--rpc-cookie</code>; also checks <code>$SCRUPLE_RPC_TOKEN</code>).</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td>none</td><td>Mine to the wallet's next unused receive address (rotates per block in solo mode).</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
<tr><td><code>--to &lt;ADDR&gt;</code></td><td>none</td><td>Explicit reward address (alias: <code>--address</code>); overrides <code>--wallet</code>, no rotation.</td></tr>
<tr><td><code>--blocks &lt;N&gt;</code></td><td>1</td><td>Blocks to mine in solo mode (optional cap in <code>--continuous</code>). Conflicts with <code>--pool</code>.</td></tr>
<tr><td><code>--continuous</code></td><td>off</td><td>Long-lived solo miner with 2-second tip watcher and Ctrl-C shutdown.</td></tr>
<tr><td><code>--threads &lt;N&gt;</code></td><td>1</td><td>RandomX worker threads.</td></tr>
<tr><td><code>--full-mem</code></td><td>off</td><td>RandomX Full-Memory mode (~2 GB dataset).</td></tr>
</tbody>
</table>

<h2>scruple balance</h2>

<p>Show mature, immature, and pending outgoing balances for a wallet.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>none</td><td>Resolve the default RPC port.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:18332</code></td><td>Node RPC address.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Reads <code>.cookie</code>.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>none</td><td>Explicit cookie token or file path.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Wallet file.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
</tbody>
</table>

<h2>scruple send</h2>

<p>Build, sign, and broadcast a single-recipient or multi-recipient transaction.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>none</td><td>Resolve the default RPC port and network-scoped addresses.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:18332</code></td><td>Node RPC address.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Reads <code>.cookie</code>.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>none</td><td>Explicit cookie token or file path.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Wallet file.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
<tr><td><code>--to &lt;ADDR&gt;</code></td><td>required</td><td>Recipient. Repeat as <code>&lt;addr&gt;=&lt;XSL&gt;</code> for a batch.</td></tr>
<tr><td><code>--amount &lt;XSL&gt;</code></td><td>none</td><td>Amount for single-recipient mode.</td></tr>
<tr><td><code>--send-max</code></td><td>off</td><td>Sweep selected/economical mature UTXOs minus fee.</td></tr>
<tr><td><code>--fit-max</code></td><td>off</td><td>With <code>--send-max</code>, sweep the maximum batch that fits in one transaction.</td></tr>
<tr><td><code>--fast-fluff</code></td><td>off</td><td>Bypass Dandelion++ stem delay.</td></tr>
<tr><td><code>--fee-rate &lt;GR/B&gt;</code></td><td>1</td><td>Fee rate in grains per serialized byte. Minimum 1.</td></tr>
<tr><td><code>--fee &lt;XSL&gt;</code></td><td>none</td><td>Explicit fee override, floored at bytes &times; rate.</td></tr>
<tr><td><code>--coin &lt;H:T:O&gt;</code></td><td>none, repeatable</td><td>Explicit UTXO selection.</td></tr>
</tbody>
</table>

<h2>scruple bump-fee</h2>

<p>Bump the fee of a stuck unconfirmed transaction with Ownership-Proven FSS-RBF.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>none</td><td>Resolve the default RPC port.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:18332</code></td><td>Node RPC address.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Reads <code>.cookie</code>.</td></tr>
<tr><td><code>--cookie &lt;HEX|PATH&gt;</code></td><td>none</td><td>Explicit cookie token or file path.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td><code>./wallet.json</code></td><td>Wallet file.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>none</td><td>Wallet passphrase. Discouraged.</td></tr>
<tr><td><code>--txid &lt;64-HEX&gt;</code></td><td>required</td><td>Stuck unconfirmed transaction id.</td></tr>
<tr><td><code>--fee-rate &lt;GR/B&gt;</code></td><td>required</td><td>Target new fee rate; must exceed the original by at least 1 grain/byte.</td></tr>
</tbody>
</table>

<h2>scruple-gui</h2>

<p>Launch the desktop wallet and embedded node. See <a href="gui.html">Desktop GUI</a> for the tab walkthrough.</p>

<table>
<thead><tr><th>Flag</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--network &lt;mainnet|testnet|devnet&gt;</code></td><td>mainnet</td><td>Network preset.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td><code>./data</code></td><td>Embedded node data directory.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td>none</td><td>Open or create a direct wallet file.</td></tr>
<tr><td><code>--wallets &lt;PATH&gt;</code></td><td><code>&lt;data-dir&gt;/wallets</code></td><td>Multi-wallet directory.</td></tr>
<tr><td><code>--open &lt;NAME&gt;</code></td><td>none</td><td>Open a wallet by name from <code>--wallets</code>.</td></tr>
<tr><td><code>--tab &lt;NAME&gt;</code></td><td>overview</td><td>Initial tab: <code>overview</code>, <code>activity</code>, <code>addresses</code>, <code>coins</code>, <code>send</code>, <code>receive</code>, <code>multisig</code>, <code>node</code>.</td></tr>
<tr><td><code>--p2p &lt;ADDR&gt;</code></td><td><code>127.0.0.1:&lt;P2P port&gt;</code></td><td>P2P bind address.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td><code>127.0.0.1:&lt;RPC port&gt;</code></td><td>RPC bind address.</td></tr>
<tr><td><code>--external-addr &lt;IP:PORT&gt;</code></td><td>none</td><td>Public numeric address advertised to peers.</td></tr>
<tr><td><code>--peer &lt;ADDR&gt;</code></td><td>none, repeatable</td><td>Explicit peer; bypasses subnet diversity.</td></tr>
<tr><td><code>--seed &lt;HOST:PORT&gt;</code></td><td>none, repeatable</td><td>Additional DNS/bootstrap seed.</td></tr>
<tr><td><code>--no-dns-seeds</code></td><td>off</td><td>Disable built-in DNS seeds.</td></tr>
<tr><td><code>--prune &lt;N&gt;</code></td><td>none</td><td>Keep the most recent N full blocks (minimum 288).</td></tr>
<tr><td><code>--txindex</code></td><td>off</td><td>Persistent tx index. Mutually exclusive with <code>--prune</code>.</td></tr>
<tr><td><code>--rpc-cookie &lt;PATH&gt;</code></td><td>none</td><td>Mirror the RPC cookie to an extra path.</td></tr>
<tr><td><code>--rpc-token &lt;TOKEN|PATH&gt;</code></td><td>none</td><td>Use a persistent RPC token (or file path) instead of rotating random cookies per restart.</td></tr>
</tbody>
</table>

<h2>Exit behaviour</h2>

<ul>
  <li>Successful commands exit with status <code>0</code>.</li>
  <li>Errors print <code>error: ...</code> to stderr and exit with status <code>1</code>.</li>
  <li>The node handles <code>SIGINT</code> and <code>SIGTERM</code> for a clean shutdown and peer persistence.</li>
  <li>The continuous miner handles Ctrl-C cleanly and prints a final JSON statistics summary.</li>
</ul>
"""
