TITLE = "Multisig"
DESCRIPTION = "Create native xsl2 M-of-N SQIsign vaults and spend them with offline JSON cosigning, threshold finalization, and optional broadcast."
LEAD = "Create native M-of-N SQIsign vaults and spend them with offline cosigning—no Script VM."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">Native consensus feature</span>
  <p><code>xsl2:</code> is an address version, not a script. Multisig spending is enforced by the signature validator: the transaction must carry a threshold of valid SQIsign signatures from the canonical cosigner set. Up to 15 cosigners are supported.</p>
</div>

<h2>How xsl2 vaults work</h2>

<p>A v2 address commits to a threshold and a strictly ascending list of SQIsign public keys:</p>

<pre><code class="language-text">addr_hash = BLAKE3(
  "scruple-addr-v2"
  || u8(threshold)
  || u8(N)
  || pubkeys[0] || ... || pubkeys[N-1]
)</code></pre>

<p>The resulting address is encoded as legacy <code>xsl2:&lt;64-hex&gt;</code> or checksummed Bech32m (<code>xsl1z...</code> mainnet, <code>txsl1z...</code> testnet, <code>dxsl1z...</code> devnet). The wire authorization entry for a v2 spend contains the threshold, the canonical public-key list, and exactly <code>threshold</code> signatures with strictly ascending signer indices. A 2-of-3 authorization occupies about 607 bytes.</p>

<table>
<thead><tr><th>Rule</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Threshold</td><td><code>1 &lt;= threshold &lt;= N</code></td></tr>
<tr><td>Cosigners</td><td><code>1 &lt;= N &lt;= 15</code></td></tr>
<tr><td>Public key order</td><td>Strictly ascending lexicographic byte order</td></tr>
<tr><td>Signature count</td><td>Exactly <code>threshold</code>, with strictly ascending signer indices</td></tr>
<tr><td>Auth size</td><td><code>4 + 83*N + 177*M</code> bytes, where <code>M = threshold</code></td></tr>
<tr><td>Script VM</td><td>None</td></tr>
</tbody>
</table>

<h2>Create a vault address</h2>

<p>Each cosigner creates a wallet and exports the 83-byte public key for the agreed HD index:</p>

<pre><code class="language-bash">./target/release/scruple wallet new --wallet alice.json
./target/release/scruple wallet new --wallet bob.json
./target/release/scruple wallet new --wallet carol.json

PK_A=$(./target/release/scruple wallet pubkey --wallet alice.json --index 0)
PK_B=$(./target/release/scruple wallet pubkey --wallet bob.json --index 0)
PK_C=$(./target/release/scruple wallet pubkey --wallet carol.json --index 0)

VAULT=$(./target/release/scruple multisig address \
  --threshold 2 \
  --pubkey "$PK_A" --pubkey "$PK_B" --pubkey "$PK_C")

echo "2-of-3 vault: $VAULT"</code></pre>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--threshold &lt;M&gt;</code></td><td>Required signature threshold. Must satisfy <code>1 &lt;= M &lt;= N &lt;= 15</code>.</td></tr>
<tr><td><code>--pubkey &lt;HEX&gt;</code></td><td>Repeatable 83-byte SQIsign public key (166 hex characters). The command sorts keys canonically.</td></tr>
<tr><td><code>--network &lt;NETWORK&gt;</code></td><td>Emit a checksummed Bech32m address for mainnet, testnet, or devnet instead of legacy <code>xsl2:</code> hex.</td></tr>
</tbody>
</table>

<div class="callout warn">
  <span class="callout-title">Verify the vault out-of-band</span>
  <p>Every cosigner should independently run <code>multisig address</code> with the same public keys and threshold, then compare the resulting address out-of-band. A malicious or mistaken key list produces a different vault and can lock funds away from the intended signers.</p>
</div>

<h2>Fund the vault</h2>

<p>Send to the vault from any wallet, or mine directly into it:</p>

<pre><code class="language-bash"># Send from a regular wallet
./target/release/scruple send \
  --data-dir ./data --rpc 127.0.0.1:18332 \
  --wallet alice.json \
  --to "$VAULT" --amount 1.0 --fee-rate 1

# Or mine directly to the vault
./target/release/scruple mine \
  --data-dir ./data --rpc 127.0.0.1:18332 \
  --to "$VAULT" --blocks 3</code></pre>

<p>Coinbase outputs mined to a vault are subject to the usual coinbase maturity before they can be spent.</p>

<h2>Propose an unsigned spend</h2>

<p>The proposal queries mature vault UTXOs from a node, selects coins, and writes an unsigned <code>PartialTx</code> JSON file. Change returns to the vault.</p>

<pre><code class="language-bash">./target/release/scruple multisig propose \
  --data-dir ./data --rpc 127.0.0.1:18332 \
  --threshold 2 \
  --pubkey "$PK_A" --pubkey "$PK_B" --pubkey "$PK_C" \
  --to &lt;RECIPIENT_XSL1_OR_XSL2&gt; \
  --amount 0.4 \
  --fee 0.001 \
  --out partial.json</code></pre>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--threshold &lt;M&gt;</code></td><td>Vault threshold. Must match the funded address.</td></tr>
<tr><td><code>--pubkey &lt;HEX&gt;</code></td><td>Repeatable cosigner public keys. Must match the vault.</td></tr>
<tr><td><code>--to &lt;ADDR&gt;</code></td><td>Recipient address (Bech32m or legacy).</td></tr>
<tr><td><code>--amount &lt;XSL&gt;</code></td><td>Amount in XSL, up to 8 decimals. Omit with <code>--send-max</code>.</td></tr>
<tr><td><code>--send-max</code></td><td>Sweep all selected or mature vault UTXOs minus fee into one output.</td></tr>
<tr><td><code>--fee-rate &lt;GR/B&gt;</code></td><td>Fee rate in grains per serialized byte. Defaults to 1.</td></tr>
<tr><td><code>--fee &lt;XSL&gt;</code></td><td>Explicit fee override, floored at exact bytes &times; fee rate.</td></tr>
<tr><td><code>--out &lt;PATH&gt;</code></td><td>Output path for the unsigned <code>PartialTx</code> JSON.</td></tr>
<tr><td><code>--coin &lt;HEIGHT:TX:OUT&gt;</code></td><td>Repeatable explicit vault UTXO selection.</td></tr>
<tr><td><code>--exclude &lt;HEIGHT:TX:OUT&gt;</code></td><td>Repeatable outpoint exclusion.</td></tr>
<tr><td><code>--ignore-pending</code></td><td>Ignore tracked pending multisig outpoints in <code>&lt;data-dir&gt;/pending-multisig.json</code>.</td></tr>
</tbody>
</table>

<p>Proposals track pending vault outpoints in <code>&lt;data-dir&gt;/pending-multisig.json</code> so a second proposal does not accidentally spend the same UTXO. Pending entries are cleared automatically once the spend confirms. Use <code>--exclude</code> to skip a specific UTXO, or <code>--ignore-pending</code> when an older draft was abandoned.</p>

<h2>Cosign offline</h2>

<p>Any threshold of matching cosigners can sign the JSON file without a node connection:</p>

<pre><code class="language-bash">./target/release/scruple multisig sign \
  --in partial.json \
  --wallet alice.json \
  --out partial.json

./target/release/scruple multisig sign \
  --in partial.json \
  --wallet carol.json \
  --out partial.json</code></pre>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--in &lt;PATH&gt;</code></td><td>Input <code>PartialTx</code> JSON path.</td></tr>
<tr><td><code>--wallet &lt;PATH&gt;</code></td><td>Cosigner wallet file. The signer must control at least one key in the vault.</td></tr>
<tr><td><code>--out &lt;PATH&gt;</code></td><td>Output path for the updated JSON. Defaults to updating the input in place.</td></tr>
</tbody>
</table>

<p>The signer adds its signature to the partial transaction. Duplicate signatures for the same key are avoided, and the finalize step verifies the threshold and canonical ordering.</p>

<div class="callout tip">
  <span class="callout-title">Air-gapped signing</span>
  <p>Move <code>partial.json</code> to an offline machine, sign with the cosigner wallet there, and move it back. The signature covers a reorg-safe sighash that commits to every spent UTXO and output amount, protecting offline signers from fee-drain attacks.</p>
</div>

<h2>Finalize and broadcast</h2>

<p>After collecting the threshold signatures, verify the partial transaction, assemble the canonical <code>Transaction</code>, and optionally broadcast it:</p>

<pre><code class="language-bash">./target/release/scruple multisig finalize \
  --in partial.json \
  --broadcast \
  --data-dir ./data \
  --rpc 127.0.0.1:18332</code></pre>

<table>
<thead><tr><th>Flag</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>--in &lt;PATH&gt;</code></td><td>Input <code>PartialTx</code> JSON with collected signatures.</td></tr>
<tr><td><code>--broadcast</code></td><td>Submit the finalized transaction to a running node via <code>submit_tx</code>.</td></tr>
<tr><td><code>--fast-fluff</code></td><td>Bypass Dandelion++ stem delay when broadcasting.</td></tr>
<tr><td><code>--data-dir &lt;PATH&gt;</code></td><td>Reads <code>&lt;data-dir&gt;/.cookie</code> when broadcasting.</td></tr>
<tr><td><code>--rpc &lt;ADDR&gt;</code></td><td>Node RPC address.</td></tr>
</tbody>
</table>

<p>Finalization fails if the collected signatures do not meet the threshold, if any signature is invalid, or if the canonical auth ordering does not match the spent address set. On success, the command prints the final transaction and, when broadcasting, the node's <code>submit_tx</code> response.</p>

<h2>Spending rules and edge cases</h2>

<ul>
  <li>A transaction may mix <code>xsl1:</code> and <code>xsl2:</code> inputs. Each unique spent address requires exactly one matching <code>TxAuth</code> entry.</li>
  <li>Spending multiple UTXOs from the same vault requires only one multisig authorization entry.</li>
  <li>The canonical public-key list is sorted lexicographically; cosigners must use the same set and threshold or the address will not match.</li>
  <li>The threshold signatures must come from distinct signer indices in strictly ascending order.</li>
  <li>Change from a vault spend returns to the same vault by default, preserving the M-of-N policy.</li>
  <li>Pending vault outpoints are tracked per vault address hash in <code>pending-multisig.json</code>.</li>
  <li>Coinbase maturity applies to vault outputs mined directly to <code>xsl2:</code>.</li>
</ul>

<h2>GUI multisig</h2>

<p>The desktop GUI's <strong>Multisig / Cosign</strong> tab supports vault derivation, <code>PartialTx</code> sign/merge/finalize/broadcast, and pending outpoint tracking. It is convenient for cosigners who prefer not to use the CLI. See <a href="gui.html">Desktop GUI</a>.</p>

<h2>Security checklist</h2>

<ul>
  <li>Verify the vault address independently on every cosigner machine.</li>
  <li>Back up each cosigner's 24-word phrase separately; losing more than <code>N - M</code> keys can make the vault unspendable.</li>
  <li>Keep cosigner wallets encrypted and offline when not signing.</li>
  <li>Review the recipient address and amount in the <code>PartialTx</code> before signing; the sighash commits to the full spend, but a human should still verify intent.</li>
  <li>Do not reuse a stale proposal after a conflicting spend confirms; check pending outpoints and the node's UTXO set.</li>
  <li>Broadcast through a synced node and confirm the transaction appears in the mempool before considering the spend complete.</li>
</ul>
"""
