TITLE = "FAQ & Troubleshooting"
DESCRIPTION = "Answers and fixes for common Scruple problems: RPC 401s, txindex and pruning conflicts, wallet locks and passphrases, immature coinbase, missing balances, mining issues, multisig errors, and GUI startup."
LEAD = "Fast answers for the errors and operational problems you are most likely to hit."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">Start with the exact error</span>
  <p>Most fixes depend on the exact message. Run commands with <code>RUST_BACKTRACE=1</code> only when you need a developer trace, and redact wallet paths, cookies, and recovery phrases before sharing logs.</p>
</div>

<h2>Quick diagnosis</h2>

<table>
<thead><tr><th>Symptom</th><th>Likely cause</th><th>First fix</th></tr></thead>
<tbody>
<tr><td><code>401 unauthorized</code></td><td>Stale or missing RPC cookie</td><td>Re-read <code>&lt;data-dir&gt;/.cookie</code>; confirm the node did not restart</td></tr>
<tr><td><code>connection refused</code></td><td>Node not running, wrong port, or RPC bound elsewhere</td><td>Check the node log and the <code>--rpc</code> bind address</td></tr>
<tr><td>Node stuck at height 0</td><td>No peers, firewall, wrong network, or DNS failure</td><td>Add a reachable <code>--seed</code> or <code>--peer</code>; check the P2P port</td></tr>
<tr><td>Balance is zero</td><td>Wallet not synced, wrong wallet, or missing rescan</td><td>Confirm node height, run <code>wallet rescan</code>, check the receive address</td></tr>
<tr><td>Coins cannot be spent</td><td>Immature coinbase or pending outgoing lock</td><td>Wait for maturity; inspect pending transactions</td></tr>
<tr><td>Wallet will not open</td><td>Another process holds the lock, or wrong passphrase</td><td>Close the other process; verify the passphrase</td></tr>
<tr><td>Mining finds nothing</td><td>Low hash rate, high difficulty, or stale templates</td><td>Check H/s, use <code>--continuous</code>, verify the tip is advancing</td></tr>
<tr><td><code>--txindex</code> error</td><td>Combined with <code>--prune</code> or a pruned database</td><td>Use one or the other; archive mode for txindex</td></tr>
<tr><td>Address rejected</td><td>Checksum, network mismatch, or legacy typo</td><td>Use the correct Bech32m address for the active network</td></tr>
</tbody>
</table>

<h2>Node startup and sync</h2>

<h3>The node exits immediately or cannot bind a port</h3>

<p>Check whether another process is using the P2P or RPC port, or whether a previous node is still running against the same data directory.</p>

<pre><code class="language-bash">ss -ltnp | grep -E '18332|18333|28332|28333'
ps aux | grep '[s]cruple'</code></pre>

<ul>
  <li>Stop the old process or choose different <code>--p2p</code> and <code>--rpc</code> ports.</li>
  <li>Only one node process should open a given data directory at a time. The redb database is not a multi-writer coordination layer.</li>
  <li>Check that the data directory is writable by the user running the node.</li>
  <li>On a VPS, confirm the firewall allows the P2P port if you expect inbound peers. RPC should stay closed.</li>
</ul>

<h3><code>genesis hash mismatch: database has ..., expected ...</code></h3>

<p>The data directory was created for a different network. Each network has its own genesis block, so a mainnet database cannot be opened as testnet or devnet.</p>

<pre><code class="language-bash"># Use a separate data directory per network
scruple node --network mainnet --data-dir ./mainnet-data
scruple node --network testnet --data-dir ./testnet-data
scruple node --network devnet  --data-dir ./devnet-data</code></pre>

<p>Do not delete the old database unless you are sure it contains nothing you need. Chain data can be re-synced, but wallet files are separate and must be backed up.</p>

<h3>The node has no peers or stays at height 0</h3>

<ul>
  <li><strong>Wrong network or port.</strong> Mainnet uses P2P <code>18333</code>; testnet uses <code>28333</code>. A testnet node will not peer with mainnet nodes.</li>
  <li><strong>Firewall or NAT.</strong> Outbound TCP must be allowed. For inbound peers, forward the P2P port and advertise a numeric <code>--external-addr</code>.</li>
  <li><strong>DNS seeds unavailable.</strong> Add an explicit <code>--seed host:port</code> or <code>--peer ip:port</code> that you trust.</li>
  <li><strong>Devnet has no built-in DNS seeds.</strong> Connect devnet nodes explicitly with <code>--seed</code> or <code>--peer</code>.</li>
  <li><strong>Private LAN.</strong> Use <code>--no-dns-seeds</code> and explicit peers; explicit peers bypass subnet diversity.</li>
</ul>

<pre><code class="language-bash"># Example: connect a second devnet node to the first
scruple node --network devnet \
  --data-dir ./n2 \
  --p2p 127.0.0.1:18334 \
  --rpc 127.0.0.1:18335 \
  --seed 127.0.0.1:18333</code></pre>

<h3><code>clock_skew_warnings</code> keeps increasing</h3>

<p>Headers or blocks are arriving with timestamps more than 1,200 seconds in the future relative to the local clock. Check the host time and timezone.</p>

<pre><code class="language-bash">timedatectl status
sudo systemctl restart systemd-timesyncd   # or your NTP service</code></pre>

<p>Mild skew is recorded as a warning rather than an immediate ban, but a badly wrong clock prevents your own blocks from being accepted and can make the chain appear stuck.</p>

<h3>The node uses too much disk</h3>

<ul>
  <li>Run with <code>--prune 2000</code> or higher to keep only recent full blocks. The minimum is 288.</li>
  <li>Pruning keeps all headers, the active UTXO set, and the ever-seen address index.</li>
  <li>Do not combine pruning with <code>--txindex</code>; the index needs historical block bodies.</li>
  <li>Archive nodes and explorers should stay unpruned.</li>
</ul>

<h3><code>--prune ... is too small</code></h3>

<p>The minimum prune depth is 288 blocks. Deeper reorgs would be impossible below that window. Use a larger value for production:</p>

<pre><code class="language-bash">scruple node --prune 2000 --data-dir ./data</code></pre>

<h3><code>--txindex cannot be combined with --prune</code></h3>

<p>These options are mutually exclusive. The txindex needs the historical block bodies that pruning discards.</p>

<pre><code class="language-bash"># Explorer or archive node
scruple node --txindex --data-dir ./explorer-data

# Space-constrained node
scruple node --prune 2000 --data-dir ./data</code></pre>

<p>If an existing database was already pruned, enabling txindex later will fail because the old blocks are gone. Re-sync into a fresh archive data directory instead.</p>

<h2>RPC problems</h2>

<h3><code>401 Unauthorized</code> / <code>unauthorized: missing or invalid RPC cookie</code></h3>

<p>The cookie rotates on every node restart. A token that worked before a restart is now invalid.</p>

<pre><code class="language-bash"># Read the current token
COOKIE=$(cat ./data/.cookie)

curl -sS http://127.0.0.1:18332 \
  -H "X-Scruple-Cookie: $COOKIE" \
  -H 'Content-Type: application/json' \
  -d '{"method":"info","params":{}}'</code></pre>

<ul>
  <li>Confirm the <code>--data-dir</code> matches the running node. A different directory has a different cookie.</li>
  <li>Confirm the <code>--rpc</code> port and network. Testnet defaults to <code>28332</code>.</li>
  <li>Check the cookie file mode and ownership. The node writes <code>0600</code>; a different user cannot read it.</li>
  <li>If using HTTP Basic, the username is literally <code>__cookie__</code> and the password is the token.</li>
  <li>Do not cache the token in a long-running script without a re-read on 401.</li>
</ul>

<h3><code>405 Method Not Allowed</code></h3>

<p>The RPC accepts <code>POST</code> only. A browser address bar or <code>curl</code> without <code>-d</code> sends <code>GET</code>.</p>

<pre><code class="language-bash">curl -sS -X POST http://127.0.0.1:18332 \
  -H "X-Scruple-Cookie: $(cat ./data/.cookie)" \
  -H 'Content-Type: application/json' \
  -d '{"method":"info","params":{}}'</code></pre>

<h3><code>413 Payload Too Large</code></h3>

<p>The request body exceeds 2,065,536 bytes. Block submissions are the usual cause. The serialized block must be at most 1,000,000 bytes; its hex encoding is at most 2,000,000 characters. Split large batches into separate calls.</p>

<h3><code>'params' must be a JSON object</code></h3>

<p>Scruple does not accept positional parameter arrays. Send an object, or omit <code>params</code> entirely.</p>

<pre><code class="language-json">{"method": "get_block", "params": {"height": 0}}</code></pre>

<h3><code>transaction not found in mempool</code></h3>

<p>The full message is <code>transaction not found in mempool; start the node with --txindex to look up confirmed transactions</code>. The transaction is not in the mempool, and confirmed lookups need the persistent transaction index. Restart the node with <code>--txindex</code> on an unpruned data directory.</p>

<pre><code class="language-bash">scruple node --txindex --data-dir ./explorer-data</code></pre>

<p>Mempool transactions are always available, even without the index. If the transaction was confirmed long ago on a pruned node, you cannot recover it from that node's local data.</p>

<h3>The RPC call times out during <code>mine</code></h3>

<p>The <code>mine</code> method is synchronous and can run for a long time at mainnet difficulty. The built-in client defaults to 300 seconds; a generic HTTP client may give up sooner.</p>

<ul>
  <li>Raise the client timeout for the call.</li>
  <li>Prefer <code>scruple mine --continuous</code> for long sessions; it watches the tip and cancels stale templates.</li>
  <li>Only one RPC mine operation can hold the node-wide mining lock at a time. A second call fails with <code>another RPC mine operation is already in progress</code>.</li>
</ul>

<h3><code>connection refused</code> from a CLI command</h3>

<ul>
  <li>Start the node first, or check that it is still running.</li>
  <li>Pass the correct <code>--rpc</code> address and <code>--network</code>; testnet uses port <code>28332</code>.</li>
  <li>If the node is remote, bind RPC to a reachable interface behind a firewall or TLS proxy. Do not expose it directly to the internet.</li>
</ul>

<h2>Wallet problems</h2>

<h3><code>wallet is encrypted; passphrase required</code></h3>

<p>Supply the passphrase interactively, through <code>SCRUPLE_PASSPHRASE</code>, or with the command's passphrase option. Prefer the prompt or environment variable so the passphrase does not appear in shell history.</p>

<pre><code class="language-bash">export SCRUPLE_PASSPHRASE='your long passphrase'
scruple balance --wallet ./wallet.json --data-dir ./data</code></pre>

<h3><code>decryption failed (wrong passphrase or corrupted wallet file)</code></h3>

<ul>
  <li>Re-enter the passphrase carefully. Keyboard layout and trailing whitespace matter.</li>
  <li>Restore the wallet file from a backup or recover from the 24-word phrase.</li>
  <li>Do not repeatedly overwrite the file while troubleshooting. Make a copy first.</li>
  <li>If the file was partially copied or edited, the AEAD tag will fail. A JSON-valid file is not necessarily decryptable.</li>
</ul>

<h3><code>wallet file ... is already open in another process</code></h3>

<p>Close the GUI or the other CLI process. The lock is an OS advisory lock on <code>&lt;wallet&gt;.lock</code> and is released automatically on exit or crash.</p>

<ul>
  <li>Do not delete the lock file while a process is running.</li>
  <li>A leftover <code>.lock</code> file after a crash is harmless; the OS lock is gone.</li>
  <li>Do not run the same wallet from two machines. The lock only coordinates processes on one host.</li>
</ul>

<h3><code>wallet file ... already exists; refusing to overwrite it</code></h3>

<p><code>wallet new</code> and <code>wallet recover</code> will not overwrite an existing file. Choose a new path or move the old wallet aside after backing it up.</p>

<pre><code class="language-bash">scruple wallet new --wallet ./wallet-2.json --encrypt</code></pre>

<h3>The balance is zero or history is missing</h3>

<ul>
  <li><strong>Node not synced.</strong> Check <code>scruple info</code> and compare the height with a trusted source.</li>
  <li><strong>Wrong wallet or network.</strong> A testnet wallet will not show mainnet coins, and vice versa.</li>
  <li><strong>Address gap.</strong> Run <code>wallet rescan</code> against a synced node. It checks the UTXO set and the ever-seen address index, expanding past the gap limit.</li>
  <li><strong>Pruned history.</strong> The ever-seen index survives pruning, but old confirmed history may not be reconstructible from a pruned node.</li>
  <li><strong>Pending outgoing locks.</strong> Coins already spent by a broadcast transaction are excluded from spendable balance until confirmation.</li>
</ul>

<pre><code class="language-bash">scruple info --data-dir ./data
scruple wallet rescan --data-dir ./data --wallet ./wallet.json --gap-limit 20
scruple balance --data-dir ./data --wallet ./wallet.json</code></pre>

<h3>Balance shows <code>immature</code></h3>

<p>Coinbase outputs need maturity before they can be spent: 24 blocks on mainnet, 6 on testnet, and 2 on devnet. The balance command separates mature, immature, and pending amounts. Wait for more blocks; there is no override.</p>

<p>If you try to spend one explicitly, the wallet reports <code>selected coin {height}:{tx_index}:{out_index} is an immature coinbase UTXO and cannot be spent yet</code>.</p>

<h3><code>insufficient spendable funds</code> or <code>insufficient mature funds</code></h3>

<ul>
  <li>Some coins are immature coinbase outputs. Wait for maturity.</li>
  <li>Some coins are locked by pending outgoing transactions. Wait for confirmation or review the pending state.</li>
  <li>Coin control may be selecting too few UTXOs. Add more <code>--coin</code> entries or remove restrictions.</li>
  <li>The amount plus fee may exceed the selected total. Reduce the amount or use <code>--send-max</code>.</li>
  <li>Dust-sized UTXOs may be uneconomical to spend at the chosen fee rate.</li>
</ul>

<h3><code>send amount ... is below dust floor 5000</code></h3>

<p>The consensus minimum output is 1 grain, but mempool and wallet policy reject outputs below 5,000 grains. Send a larger amount or sweep with <code>--send-max</code>.</p>

<h3>The transaction is stuck unconfirmed</h3>

<p>Use Ownership-Proven FSS-RBF to raise the fee:</p>

<pre><code class="language-bash">scruple bump-fee \
  --data-dir ./data \
  --wallet ./wallet.json \
  --txid <64-HEX-TXID> \
  --fee-rate 2</code></pre>

<ul>
  <li>The new fee rate must exceed the original by at least 1 grain per byte.</li>
  <li>Recipient outputs must be preserved. Reducing your own change requires a valid shrink proof; the wallet builds it automatically.</li>
  <li>Only unconfirmed mempool transactions can be bumped. A confirmed transaction is final.</li>
  <li>If the original transaction is genuinely dead, <code>wallet clear-pending</code> can release local locks. Do not use it while the transaction might still be mined.</li>
</ul>

<h3>Address checksum or network errors</h3>

<table>
<thead><tr><th>Error</th><th>Cause</th><th>Fix</th></tr></thead>
<tbody>
<tr><td><code>invalid Bech32m address checksum (possible typo)</code></td><td>One or more characters are wrong</td><td>Re-copy the address; do not retype from memory</td></tr>
<tr><td><code>address network mismatch: address is for Testnet ..., but active network is Mainnet ...</code></td><td>Wrong network address</td><td>Use <code>--network testnet</code> or the mainnet address</td></tr>
<tr><td>Legacy address warning</td><td><code>xsl1:</code>/<code>xsl2:</code> has no checksum</td><td>Prefer Bech32m <code>xsl1p...</code>/<code>xsl1z...</code></td></tr>
<tr><td><code>addr hash must be 32 bytes</code></td><td>Malformed legacy hex</td><td>Provide exactly 64 hex characters</td></tr>
</tbody>
</table>

<h3>The wallet cannot derive the next address</h3>

<p>If the wallet has skipped too many already-used indices, it reports an HD derivation limit error. Run a rescan so the wallet learns which indices are used, or recover from the mnemonic into a fresh wallet file.</p>

<h2>Mining problems</h2>

<h3>Mining runs but finds no blocks</h3>

<ul>
  <li><strong>Difficulty is high.</strong> Mainnet starts at <code>0x1e0fffff</code>. A single CPU may take a long time; check the reported H/s.</li>
  <li><strong>Wrong network.</strong> Mining devnet while expecting mainnet rewards will not work.</li>
  <li><strong>Node is not synced.</strong> A template built on a stale tip is wasted. Use <code>--continuous</code> so the miner watches the tip.</li>
  <li><strong>Payout address invalid.</strong> The address must match the node's active network.</li>
  <li><strong>Hashrate too low.</strong> Add threads or enable <code>--full-mem</code> if you have enough RAM.</li>
</ul>

<h3>The miner stops or restarts repeatedly</h3>

<ul>
  <li>Check for <code>another RPC mine operation is already in progress</code>. Only one synchronous RPC mine runs at a time.</li>
  <li>Check free RAM. <code>--full-mem</code> needs roughly 2 GB for the shared RandomX dataset plus headroom; a machine with 2 GB total may be killed by the OOM killer.</li>
  <li>Check the node log for <code>node is shutting down</code> or peer/chain errors.</li>
  <li>Verify the RPC cookie is current; a restart invalidates it.</li>
</ul>

<h3>Mined coins do not appear in the balance</h3>

<ul>
  <li>Coinbase outputs are immature for 24 blocks on mainnet (6 testnet, 2 devnet).</li>
  <li>Confirm the miner is paying the wallet you are checking. <code>scruple mine --wallet</code> rotates receive addresses; <code>--to</code> pays a fixed address.</li>
  <li>Rescan the wallet if it was created after the blocks were mined, or if the gap limit was exceeded.</li>
  <li>Check that the node is on the same network and data directory as the miner.</li>
</ul>

<h3>Full-memory mode is slow to start</h3>

<p>The RandomX dataset is large and is initialised once, then shared across worker threads. Startup can take several seconds. Light mode uses much less memory but is slower per hash. Choose based on available RAM and whether you are validating or mining.</p>

<h2>Multisig problems</h2>

<h3>The derived vault address differs between cosigners</h3>

<ul>
  <li>Public keys must be the same 83-byte keys and must be sorted in strictly ascending lexicographical order. The CLI sorts them canonically; hand-built tooling must do the same.</li>
  <li>All cosigners must use the same threshold and the same key set. A single wrong key produces a different address.</li>
  <li>Compare the full <code>xsl2:</code> or Bech32m address out-of-band, not just a prefix.</li>
</ul>

<h3><code>invalid multisig parameters</code></h3>

<ul>
  <li><code>1 &lt;= threshold &lt;= n &lt;= 15</code>.</li>
  <li>Keys must not be duplicated.</li>
  <li>Keys must be exactly 83 bytes (166 hex characters).</li>
  <li>Signer indices must be below <code>n</code> and strictly ascending.</li>
</ul>

<h3><code>no matching cosigner key</code> or a signature is not added</h3>

<ul>
  <li>The wallet does not contain a private key for any public key in the vault. Use the wallet that owns one of the cosigner keys.</li>
  <li>Check the derivation index. <code>wallet pubkey --index N</code> prints the key at a specific index; the default is 0.</li>
  <li>If the wallet is encrypted, supply the passphrase.</li>
</ul>

<h3>The vault spend says not enough signatures</h3>

<p>Finalisation requires at least the threshold number of valid signatures from distinct cosigners. Sign with another cosigner, or verify that earlier signatures were made over the same <code>PartialTx</code>. Rebuilding the proposal invalidates prior signatures.</p>

<h3><code>selected vault coin {height}:{tx_index}:{out_index} is immature</code></h3>

<p>Coinbase outputs mined directly to a vault follow the same maturity rules. Wait for 24 blocks on mainnet, 6 on testnet, or 2 on devnet.</p>

<h3>The proposal refuses a UTXO because it is pending</h3>

<p>Pending multisig outpoints are tracked in <code>&lt;data-dir&gt;/pending-multisig.json</code> to prevent accidental double spends. If an earlier draft was abandoned, pass <code>--ignore-pending</code> or exclude the outpoint explicitly. Confirm that the old transaction is truly dead first.</p>

<h2>GUI problems</h2>

<h3>The GUI does not start on a server</h3>

<p><code>scruple-gui</code> is an <code>eframe</code>/<code>egui</code> desktop application and needs a graphical session. On a headless VPS, use the CLI node, wallet, and miner instead. X11 forwarding may work but is not a good production setup.</p>

<h3>The wallet manager is empty</h3>

<ul>
  <li>By default the GUI looks in <code>&lt;data-dir&gt;/wallets</code>. Pass <code>--wallets &lt;path&gt;</code> to point at a different directory.</li>
  <li>Pass <code>--wallet &lt;file&gt;</code> to open a specific wallet directly.</li>
  <li>Create or import a wallet from the manager; an empty directory is expected on first launch.</li>
</ul>

<h3>A wallet will not open in the GUI</h3>

<ul>
  <li>Close any CLI process using the same wallet. The GUI takes the same lock.</li>
  <li>If the wallet is encrypted, enter the passphrase. A wrong passphrase produces a decryption failure, not a silent empty wallet.</li>
  <li>Check file permissions and that the file is a wallet, not a chain database or a backup of something else.</li>
</ul>

<h3>Tabs show no activity or balances</h3>

<p>The GUI embeds a full node. Wait for it to sync, or check the Node tab for height and peer count. A wallet rescan is separate from chain sync. If the node is isolated, transactions and balances will not update.</p>

<h2>Security and operations</h2>

<h3>I exposed RPC to the internet. What now?</h3>

<ol>
  <li>Stop the node or firewall the RPC port immediately.</li>
  <li>Restart the node so the cookie rotates, then re-read the new cookie locally.</li>
  <li>Review the data directory, logs, peers, and wallet for unexpected changes.</li>
  <li>If the wallet was unlocked on that host, treat the keys as potentially compromised and move funds to a new wallet.</li>
  <li>Bind RPC to localhost and use a TLS reverse proxy with additional authentication if remote access is required.</li>
</ol>

<h3>I leaked my recovery phrase</h3>

<p>Create a new wallet and sweep all funds to it. Changing the passphrase or deleting the old wallet file does not help: the phrase still derives the same keys. Assume any coins at any derived index are at risk until moved.</p>

<h3>Can I delete the data directory to save space?</h3>

<p>You can re-sync chain data from peers, but the data directory also contains the RPC cookie, peer state, and possibly pending multisig state. Wallet files are usually stored elsewhere, but confirm before deleting anything. Never delete a wallet or its only backup.</p>

<h3>How do I report a bug?</h3>

<p>Collect the version, network, command, exact error, and a minimal reproduction. Redact the recovery phrase, wallet passphrase, cookie, private keys, and any personal paths. If the issue is a crash, include the backtrace and the relevant log lines.</p>

<pre><code class="language-bash">scruple --version
scruple info --data-dir ./data
RUST_BACKTRACE=1 scruple &lt;command&gt;</code></pre>

<h2>Still stuck?</h2>

<ul>
  <li>Re-read the exact error and the command's <code>--help</code>. Flags change between builds.</li>
  <li>Try the smallest possible reproduction on devnet with a fresh data directory and a fresh wallet.</li>
  <li>Check that the node and client are on the same network and that the cookie is current.</li>
  <li>Run the test suite if you are building from source: <code>cargo test --release --workspace</code>.</li>
  <li>Do not share secrets. A support helper never needs your 24-word phrase or wallet passphrase.</li>
</ul>
"""
