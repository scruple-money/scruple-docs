TITLE = "Wallet"
DESCRIPTION = "Create, recover, isolate with SIP-0003 sub-seeds, and spend from a Scruple HD SQIsign wallet: BIP-39 mnemonics, BYOE entropy, encryption, coin control, fee bumps, and rescan."
LEAD = "Create a deterministic post-quantum HD wallet, protect it at rest, and spend safely with explicit coin control."

CONTENT = r"""
<div class="callout danger">
  <span class="callout-title">The phrase is the wallet</span>
  <p>A single 24-word BIP-39 mnemonic deterministically recovers every receive and change address. Write it down offline before receiving funds. If you lose both the phrase and every copy of the wallet file, the funds are unrecoverable.</p>
</div>

<h2>HD wallet model</h2>

<p>Scruple wallets are deterministic HD wallets built on SQIsign Round-3 Level 1:</p>

<ol>
  <li>A 24-word BIP-39 mnemonic yields a 64-byte master seed.</li>
  <li>For each index, <code>child_seed = BLAKE3("scruple-hd-v1" || master_seed_64 || index_u32_le)</code>.</li>
  <li>The child seed initializes <code>ChaCha20Rng</code>, which deterministically derives an SQIsign keypair.</li>
  <li>Even indices <code>0, 2, 4, ...</code> are external receive addresses. Odd indices <code>1, 3, 5, ...</code> are internal change addresses.</li>
  <li>New receive addresses skip indices already used on-chain, and rescan uses a gap limit (<code>DEFAULT_GAP_LIMIT = 20</code>) plus the node's ever-seen address index to discover spent addresses.</li>
</ol>

<table>
<thead><tr><th>Property</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Mnemonic length</td><td>24 words (256-bit entropy)</td></tr>
<tr><td>Master seed</td><td>64 bytes from BIP-39</td></tr>
<tr><td>HD domain</td><td><code>scruple-hd-v1</code></td></tr>
<tr><td>Receive indices</td><td>Even: <code>0, 2, 4, ...</code></td></tr>
<tr><td>Change indices</td><td>Odd: <code>1, 3, 5, ...</code></td></tr>
<tr><td>Default gap limit</td><td>20 consecutive unused addresses</td></tr>
<tr><td>Signature scheme</td><td>SQIsign Round-3 Level 1, 83-byte public key, 176-byte compressed signature</td></tr>
</tbody>
</table>

<h2>Create a wallet</h2>

<pre><code class="language-bash">./target/release/scruple wallet new \
  --wallet ./wallet.json \
  --encrypt</code></pre>

<p>The command prints the 24-word phrase once and derives receive address index <code>0</code>. With <code>--encrypt</code>, it prompts for a passphrase without echo and stores the wallet encrypted with Argon2id (<code>m=19456 KiB, t=2, p=1</code>) and ChaCha20-Poly1305, using atomic <code>0600</code> writes.</p>

<p>If the wallet file already exists, <code>wallet new</code> derives and prints the next receive address instead of overwriting the file. <code>--encrypt</code> and BYOE entropy flags only apply when creating a new file.</p>

<h3>Passphrase handling</h3>

<table>
<thead><tr><th>Method</th><th>Behaviour</th></tr></thead>
<tbody>
<tr><td><code>--encrypt</code></td><td>Prompts for a passphrase without echo. Recommended for interactive use.</td></tr>
<tr><td><code>SCRUPLE_PASSPHRASE</code></td><td>Environment variable for non-interactive scripts and services. Recommended over <code>--passphrase</code>.</td></tr>
<tr><td><code>--passphrase &lt;STR&gt;</code></td><td>Explicit passphrase. Convenient but visible in shell history and <code>ps</code>; use with care.</td></tr>
</tbody>
</table>

<h2>Bring-your-own-entropy (BYOE)</h2>

<p>You can generate the wallet from user-supplied entropy instead of relying solely on the OS RNG. By default, 32 bytes of OS RNG are mixed with the BYOE input. Pass <code>--no-mix-os-rng</code> for pure deterministic user entropy, subject to minimum input requirements.</p>

<table>
<thead><tr><th>Flag</th><th>Input</th><th>Minimum for pure BYOE</th></tr></thead>
<tbody>
<tr><td><code>--entropy-dice &lt;ROLLS&gt;</code></td><td>6-sided dice rolls, characters <code>1</code>–<code>6</code>, whitespace ignored</td><td>At least 99 rolls</td></tr>
<tr><td><code>--entropy-coins &lt;FLIPS&gt;</code></td><td>Coin flips, characters <code>0</code>/<code>1</code>/<code>H</code>/<code>T</code>, whitespace ignored</td><td>At least 256 flips</td></tr>
<tr><td><code>--entropy-hex &lt;HEX&gt;</code></td><td>Exactly 64 hex characters (32 bytes)</td><td>Exact 32 bytes</td></tr>
<tr><td><code>--entropy-text &lt;TEXT&gt;</code></td><td>Arbitrary text hashed into 32 bytes</td><td>At least 32 bytes of text</td></tr>
</tbody>
</table>

<p>Specify at most one BYOE source. <code>--no-mix-os-rng</code> requires one of the BYOE flags.</p>

<pre><code class="language-bash"># Mix 120 dice rolls with OS RNG
./target/release/scruple wallet new \
  --wallet ./byoe.json \
  --entropy-dice "415263..." \
  --encrypt

# Pure 256-bit hex entropy (no OS RNG mixing)
./target/release/scruple wallet new \
  --wallet ./byoe-hex.json \
  --entropy-hex &lt;64-hex&gt; \
  --no-mix-os-rng \
  --encrypt</code></pre>

<h2>Recover a wallet</h2>

<pre><code class="language-bash">./target/release/scruple wallet recover \
  --wallet ./recovered.json \
  --encrypt</code></pre>

<p>If <code>--mnemonic</code> is omitted, the command prompts on stdin so the phrase does not appear in shell history. The destination wallet file must not already exist. <code>--gap-limit</code> controls how many initial receive addresses are derived; the default is 20.</p>

<p>After recovery, run a rescan against a synced node to discover every used receive and change address and the associated UTXOs:</p>

<pre><code class="language-bash">./target/release/scruple wallet rescan \
  --data-dir ./mainnet-data \
  --rpc 127.0.0.1:18332 \
  --wallet ./recovered.json</code></pre>

<div class="callout note">
  <span class="callout-title">Rescan mechanics</span>
  <p>Rescan queries the node's <code>utxos</code> and <code>seen_addresses</code> methods in chunks of up to 1,000 address hashes. It expands past the gap limit when it finds used addresses, including spent addresses that no longer have UTXOs, so recovery does not stop early across long gaps.</p>
</div>

<h2>Sub-seed wallets (SIP-0003)</h2>

<p>Never run two live wallets concurrently from the same raw 24-word BIP-39 mnemonic: walking overlapping HD index and eCash counter spaces causes index reuse, eCash nullifier collisions, and recovery-hint overwrites, while granting every runtime full spend authority over your primary wallet. <a href="https://github.com/scruple-money/sips/blob/master/sip-0003.md" target="_blank" rel="noopener noreferrer"><strong>SIP-0003</strong></a> (<code>scruple-subseed-v1</code>) solves this with deterministic, one-way child sub-seeds that isolate L1 and eCash keys per device, headless AI agent, or merchant server while keeping everything recoverable from your single master 24-word phrase.</p>

<pre><code class="language-text">sub_seed_64 = BLAKE3_XOF("scruple-subseed-v1" || master_seed_64 || u32_le(subseed_index))[0..64]
// Standard BLAKE3 hash mode (Hasher::new() + finalize_xof), NOT derive_key / new_keyed.
// subseed_index MUST be &gt;= 1 (index 0 is hard-rejected; primary wallets stay on raw master_seed_64).</code></pre>

<p>Child sub-seeds are exported in the checksummed 105-character <code>xslsubA...</code> portable envelope (<code>version = 0x01</code>, <code>subseed_index</code>, non-zero <code>sub_seed_64</code>, and a 4-byte <code>scruple-subseed-token-v1</code> BLAKE3 checksum, with zero parent-seed fingerprint so sibling hosts cannot be cryptographically correlated). Only the primary mnemonic-backed wallet allocates slots (<code>1, 2, 3, ...</code>); sub-seed wallets never store the 24-word master phrase and refuse nested sub-seed derivation.</p>

<h3>Derive and import a sub-seed wallet</h3>

<p>Pipe <code>wallet derive-subseed</code> directly into <code>wallet import-subseed</code> over stdin so the 105-character <code>xslsubA...</code> secret never appears in shell history or process listings:</p>

<pre><code class="language-bash"># 1. On the primary mnemonic-backed wallet: derive slot 1 (writes only xslsubA... to stdout)
#    and pipe over stdin into import-subseed (supply SCRUPLE_PASSPHRASE for non-interactive encryption,
#    or run `wallet import-subseed --encrypt` interactively to enter both token and passphrase without echo)
./target/release/scruple wallet derive-subseed \
  --wallet ./primary.json \
  --index 1 \
  | SCRUPLE_PASSPHRASE="agent-wallet-passphrase" \
    ./target/release/scruple wallet import-subseed \
      --wallet ./agent-slot-1.json

# 2. Verify wallet type (reports type=HD-subseed(index=1))
./target/release/scruple wallet list --network mainnet --wallet ./agent-slot-1.json

# 3. If restoring an existing sub-seed slot on a new machine, rescan against a synced node
./target/release/scruple wallet rescan \
  --data-dir ./mainnet-data \
  --rpc 127.0.0.1:18332 \
  --wallet ./agent-slot-1.json</code></pre>

<p>In Rust integrations using the <code>scruple</code> crate, call primary-only <code>Wallet::derive_sub_seed_token(&amp;self, index)</code> to provision an <code>xslsubA...</code> envelope, <code>Wallet::from_sub_seed(token, gap_limit)</code> to construct an isolated sub-wallet, and <code>Wallet::sub_seed_token()</code> / <code>is_sub_seed()</code> / <code>subseed_index()</code> to inspect wallet isolation state. Both the <code>scruple ecash</code> CLI and the desktop GUI (<code>scruple-gui</code> / <code>EcashSession</code>) natively support SIP-0003 sub-seed wallets, opening the eCash sidecar directly via <code>CashWallet::from_sub_seed</code> with <code>sub_seed_64</code> (no 24-word mnemonic required; exposing <code>EcashSession::is_sub_seed()</code> and <code>subseed_index()</code>).</p>

<div class="callout warn">
  <span class="callout-title">Restore vs. extra device (SIP-0003 &sect;3.5)</span>
  <p>A wallet app cannot reliably detect whether a 24-word mnemonic is already live on another device. Only import your raw 24-word phrase when <strong>restoring a lost, wiped, or retired primary device</strong>&mdash;and after restoring a primary wallet, explicitly confirm the starting <code>subseed_index</code> (e.g., <code>scruple-cash confirm-subseed-index --next-index &lt;N&gt;</code>) before allocating new sequential sub-seed slots so live sub-wallets on other devices never collide. To set up an <strong>extra device, companion app, or server daemon</strong> alongside your primary wallet, always provision a fresh sequential <code>xslsubA...</code> sub-seed from the primary wallet instead of reusing the 24 words or picking a slot index yourself.</p>
</div>

<h2>Wallet lock</h2>

<p>Mutating or signing commands acquire an exclusive OS-level lock on <code>&lt;wallet&gt;.lock</code> (mode <code>0600</code>). The OS releases the lock automatically on exit or crash. This prevents concurrent CLI and GUI processes from clobbering the wallet or reusing HD indices.</p>

<table>
<thead><tr><th>Command</th><th>Holds the lock?</th></tr></thead>
<tbody>
<tr><td><code>wallet new</code>, <code>wallet recover</code>, <code>wallet import-subseed</code>, <code>wallet rescan</code>, <code>wallet clear-pending</code></td><td>Yes</td></tr>
<tr><td><code>send</code>, <code>bump-fee</code>, <code>mine --wallet</code></td><td>Yes, with a brief re-acquire while mining rotates payout addresses</td></tr>
<tr><td><code>multisig sign</code></td><td>Yes</td></tr>
<tr><td><code>wallet list</code>, <code>wallet pubkey</code>, <code>wallet derive-subseed</code>, <code>balance</code></td><td>No exclusive lock for the read-only path</td></tr>
<tr><td><code>scruple-gui</code></td><td>Holds the lock for the open wallet while the GUI runs</td></tr>
</tbody>
</table>

<p>If a lock is held, the command returns a wallet-locked error instead of corrupting state. Wait for the other process to exit or close the wallet in the GUI.</p>

<h2>List addresses and export public keys</h2>

<pre><code class="language-bash"># List derived receive/change addresses; optionally show checksummed Bech32m forms
./target/release/scruple wallet list --wallet ./wallet.json
./target/release/scruple wallet list --network mainnet --wallet ./wallet.json

# Print the 83-byte SQIsign public key hex for cosigner coordination
./target/release/scruple wallet pubkey --wallet ./wallet.json --index 0</code></pre>

<p><code>wallet list</code> also shows wallet type, encryption status, key count, pending outgoing UTXOs, and recent local transactions. The <code>pubkey</code> command prints 166 hex characters (83 bytes) for the requested HD index.</p>

<h2>Check balance</h2>

<pre><code class="language-bash">./target/release/scruple balance \
  --data-dir ./mainnet-data \
  --rpc 127.0.0.1:18332 \
  --wallet ./wallet.json</code></pre>

<p>The balance command reports mature, immature, and pending outgoing amounts. Immature coinbase outputs cannot be spent until the network's coinbase maturity is reached. Pending outgoing UTXOs are locked locally to prevent accidental double-spends while a broadcast transaction is unconfirmed.</p>

<h2>Send XSL</h2>

<h3>Single recipient</h3>

<pre><code class="language-bash">./target/release/scruple send \
  --data-dir ./mainnet-data \
  --rpc 127.0.0.1:18332 \
  --wallet ./wallet.json \
  --to xsl1:&lt;64-hex&gt; \
  --amount 0.4 \
  --fee-rate 1</code></pre>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--to &lt;ADDR&gt;</code></td><td>Recipient address. Bech32m or legacy <code>xsl1:</code>/<code>xsl2:</code> forms are accepted. Required.</td></tr>
<tr><td><code>--amount &lt;XSL&gt;</code></td><td>Exact decimal XSL amount, up to 8 decimals. Must be greater than zero.</td></tr>
<tr><td><code>--send-max</code></td><td>Sweep all selected (or all economical mature spendable) UTXOs minus fee into one output with zero change.</td></tr>
<tr><td><code>--fit-max</code></td><td>With <code>--send-max</code>, sweep the maximum batch of UTXOs that fits in one transaction when the wallet holds more than the transaction size limit allows.</td></tr>
<tr><td><code>--fee-rate &lt;GR/B&gt;</code></td><td>Fee rate in grains per serialized byte. Minimum 1. Defaults to 1.</td></tr>
<tr><td><code>--fee &lt;XSL&gt;</code></td><td>Explicit fee override in XSL. The wallet floors it at exact bytes &times; fee rate.</td></tr>
<tr><td><code>--coin &lt;HEIGHT:TX:OUT&gt;</code></td><td>Repeatable explicit UTXO selection for coin control.</td></tr>
<tr><td><code>--fast-fluff</code></td><td>Bypass Dandelion++ stem delay and immediately fluff-broadcast. Useful for 0-conf point-of-sale.</td></tr>
</tbody>
</table>

<h3>Multi-recipient batch</h3>

<pre><code class="language-bash">./target/release/scruple send \
  --data-dir ./mainnet-data \
  --rpc 127.0.0.1:18332 \
  --wallet ./wallet.json \
  --to xsl1:&lt;hex-a&gt;=0.25 \
  --to xsl2:&lt;hex-b&gt;=1.5 \
  --fee-rate 1</code></pre>

<p>Batch mode uses repeatable <code>--to &lt;address&gt;=&lt;XSL&gt;</code> entries. It cannot be combined with <code>--amount</code>, <code>--send-max</code>, or <code>--fit-max</code>.</p>

<h3>Coin control</h3>

<pre><code class="language-bash">./target/release/scruple send \
  --data-dir ./mainnet-data \
  --rpc 127.0.0.1:18332 \
  --wallet ./wallet.json \
  --to xsl1:&lt;64-hex&gt; \
  --amount 0.4 \
  --coin 12345:2:0 \
  --coin 12350:1:1 \
  --fee-rate 2</code></pre>

<p>Explicit coins must exist among the wallet's UTXOs and must be mature. Frozen UTXOs are excluded from automatic selection and rejected by explicit coin control until unfrozen in the GUI.</p>

<h3>Fee behaviour</h3>

<ul>
  <li>Transactions are sized from the exact serialized bytes, including SQIsign authorization entries.</li>
  <li>Sub-dust change is absorbed into the miner fee, and the CLI prints a warning with the absorbed amount.</li>
  <li>The wallet enforces a non-consensus dust floor of <strong>5,000 grains</strong> (<code>0.00005 XSL</code>) for standard outputs. The consensus minimum is 1 grain.</li>
  <li>Change returns to a fresh internal change address (odd HD index) when a change output is needed.</li>
  <li>Before broadcast, the wallet persists the pending spend and derived change key so a crash cannot lose the double-spend lock. If the RPC call fails, the pending state is rolled back.</li>
</ul>

<h2>Bump a stuck transaction</h2>

<pre><code class="language-bash">./target/release/scruple bump-fee \
  --data-dir ./mainnet-data \
  --rpc 127.0.0.1:18332 \
  --wallet ./wallet.json \
  --txid &lt;64-hex&gt; \
  --fee-rate 3</code></pre>

<p>Fee bumps use Ownership-Proven First-Seen-Safe RBF. The new transaction must strictly raise both the fee rate (at least the old rate plus 1 grain/byte) and the total fee, while preserving every recipient output at or above its original amount. The sender can shrink their own change output by attaching a valid <code>TxAuth</code> signature over the shrink proof. Merchant outputs can never be reduced, redirected, or removed on honest nodes.</p>

<p><code>--txid</code> identifies the stuck unconfirmed transaction. <code>--fee-rate</code> is the target new rate in grains per serialized byte.</p>

<h2>Clear pending spends</h2>

<pre><code class="language-bash">./target/release/scruple wallet clear-pending --wallet ./wallet.json</code></pre>

<p>If a broadcast transaction expired, was dropped, or was replaced and the local pending state is stale, this escape hatch clears the local pending outgoing UTXO locks and pending raw transactions. Use it only when you are sure the transaction is no longer expected to confirm.</p>

<h2>Address formats</h2>

<p>Scruple supports two address encodings for two output versions:</p>

<table>
<thead><tr><th>Version</th><th>Bech32m examples</th><th>Legacy examples</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td>1</td><td><code>xsl1p...</code> (mainnet), <code>txsl1p...</code> (testnet), <code>dxsl1p...</code> (devnet)</td><td><code>xsl1:&lt;64-hex&gt;</code></td><td>Single-key SQIsign address.</td></tr>
<tr><td>2</td><td><code>xsl1z...</code> (mainnet), <code>txsl1z...</code> (testnet), <code>dxsl1z...</code> (devnet)</td><td><code>xsl2:&lt;64-hex&gt;</code></td><td>Native M-of-N SQIsign multisig vault.</td></tr>
</tbody>
</table>

<p>Bech32m addresses carry a network-scoped human-readable prefix and a 6-character BCH checksum, so typos and cross-network sends are rejected client-side. Legacy hex addresses remain accepted for backward compatibility. The <code>addr_hash</code> inside an address is a 32-byte BLAKE3 commitment, not the public key itself.</p>

<div class="callout warn">
  <span class="callout-title">Network mismatch</span>
  <p>A mainnet Bech32m address starts with <code>xsl1</code>; testnet starts with <code>txsl1</code>; devnet starts with <code>dxsl1</code>. Sending a testnet address on mainnet fails validation. Legacy <code>xsl1:</code> hex addresses do not encode a network, so double-check the destination when using them.</p>
</div>

<h2>Wallet file and encryption details</h2>

<table>
<thead><tr><th>Property</th><th>Value</th></tr></thead>
<tbody>
<tr><td>At-rest encryption</td><td>Argon2id KDF (<code>m=19456 KiB, t=2, p=1</code>) + ChaCha20-Poly1305 AEAD</td></tr>
<tr><td>File permissions</td><td><code>0600</code> on Unix, atomic writes</td></tr>
<tr><td>Secret handling</td><td>Secret material is zeroized on drop</td></tr>
<tr><td>Lock file</td><td><code>&lt;wallet&gt;.lock</code>, mode <code>0600</code>, automatically released on exit or crash</td></tr>
<tr><td>Pending state</td><td>Pending outgoing UTXOs, raw pending transactions, frozen outpoints, labels, and lifecycle statuses</td></tr>
</tbody>
</table>

<p>The wallet file contains the encrypted master seed and derived key records. Back it up, but remember that the 24-word phrase is the ultimate recovery mechanism. Test a recovery on a separate machine before relying on a backup.</p>

<h2>Safety checklist</h2>

<ul>
  <li>Write the 24-word phrase on paper or metal and store it offline.</li>
  <li>Use <code>--encrypt</code> or <code>SCRUPLE_PASSPHRASE</code>; avoid <code>--passphrase</code> in shared shells.</li>
  <li>Verify the recipient address character-by-character, especially the Bech32m checksum and network prefix.</li>
  <li>Start with a small test transaction before sending a large amount.</li>
  <li>Keep the node and wallet on machines you control; RPC is plaintext HTTP.</li>
  <li>Do not run two mutating processes against the same wallet file; the lockfile is there to stop you.</li>
  <li>After restoring from a phrase, run <code>wallet rescan</code> against a synced node before assuming a zero balance.</li>
</ul>
"""
