TITLE = "Protocol"
DESCRIPTION = "Scruple consensus rules, cryptographic domains, canonical wire format, transaction and block validation, RandomX proof-of-work, LWMA difficulty, genesis derivation, and P2P transport."
LEAD = "The frozen consensus rules, canonical byte format, proof-of-work, difficulty, and peer-to-peer transport behind XSL."

CONTENT = r"""
<div class="callout note">
  <span class="callout-title">Frozen consensus</span>
  <p>This page summarises <code>SPEC.md</code> version 1.0 (mainnet candidate). Consensus constants and validation rules are frozen; changing them requires a coordinated network upgrade. Node policy such as mempool limits, dust, and relay behaviour can change without a fork.</p>
</div>

<h2>Design goals</h2>

<p>Scruple is a minimalist UTXO chain built for long-term ossification and bounded hardware requirements:</p>

<ul>
  <li><strong>Post-quantum signatures.</strong> SQIsign Round-3 Level 1 for every spend; no ECDSA or Schnorr fallback.</li>
  <li><strong>CPU-first proof-of-work.</strong> RandomX with automatic epoch rotation and no ASIC-friendly hash.</li>
  <li><strong>No scripting VM.</strong> No <code>OP_RETURN</code>, no general smart contracts, no witness discount. Native M-of-N multisig is a first-class address version.</li>
  <li><strong>Fixed tail emission.</strong> Exactly 1 XSL per block forever, with no halvings and no premine.</li>
  <li><strong>Compact chain references.</strong> UTXOs are referenced by <code>(height, tx_index, out_index)</code> rather than 36-byte txid pointers, while a reorg-safe sighash binds the exact prevout.</li>
  <li><strong>Deterministic everything.</strong> Genesis blocks, RandomX epoch-zero seeds, address encodings, wire formats, and difficulty are derived with integer math and fixed domain tags.</li>
</ul>

<h2>Units and frozen constants</h2>

<table>
<thead><tr><th>Parameter</th><th>Value</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>Name / ticker / symbol</td><td>Scruple / <code>XSL</code> / <code>℈</code> (U+2108)</td><td>Base unit: <code>grains</code></td></tr>
<tr><td>Subdivision</td><td><code>100,000,000</code> grains per XSL</td><td>All amounts are <code>u64</code> grains</td></tr>
<tr><td>Block subsidy</td><td><code>100,000,000</code> grains (1 XSL)</td><td>Fixed forever; ~105,120 XSL/year at 5-minute blocks</td></tr>
<tr><td>Target block time</td><td><code>300</code> seconds</td><td>Mainnet, testnet, and devnet</td></tr>
<tr><td>Maximum block size</td><td><code>1,000,000</code> bytes</td><td>Full serialized block; 1:1 weight</td></tr>
<tr><td>Maximum transaction size</td><td><code>100,000</code> bytes</td><td>Full serialized transaction</td></tr>
<tr><td>Maximum inputs / outputs / auth entries</td><td><code>1,024</code> each</td><td>Per transaction</td></tr>
<tr><td>Maximum transactions per block</td><td><code>10,000</code></td><td>Wire decode upper bound</td></tr>
<tr><td>Consensus minimum output</td><td><code>1</code> grain</td><td>Strict consensus floor</td></tr>
<tr><td>Policy dust floor</td><td><code>5,000</code> grains</td><td>Non-consensus mempool and wallet policy</td></tr>
<tr><td>Block version</td><td><code>1</code></td><td>Strict equality</td></tr>
<tr><td>Maximum multisig keys</td><td><code>15</code></td><td>Upper bound for <code>N</code></td></tr>
<tr><td>Coinbase maturity</td><td>Mainnet <code>24</code> · Testnet <code>6</code> · Devnet <code>2</code></td><td>Spendable when <code>spend_height >= outpoint.height + maturity</code></td></tr>
<tr><td>LWMA window</td><td><code>60</code> intervals</td><td>Per-block difficulty adjustment</td></tr>
<tr><td>RandomX epoch length</td><td><code>2,048</code> blocks</td><td>~7.1 days</td></tr>
<tr><td>RandomX epoch lag</td><td><code>64</code> blocks</td><td>Pre-initialisation window</td></tr>
<tr><td>Maximum future block time</td><td><code>1,200</code> seconds</td><td>Relative to local wall clock</td></tr>
<tr><td>Mainnet target bits</td><td>Initial <code>0x1e0fffff</code> · max <code>0x1f7fffff</code></td><td>Compact Bitcoin-style <code>nBits</code></td></tr>
<tr><td>Testnet target bits</td><td>Initial <code>0x1f0fffff</code> · max <code>0x207fffff</code></td><td>Fast start, then LWMA adapts</td></tr>
<tr><td>Devnet target bits</td><td>Initial <code>0x200fffff</code> · max <code>0x207fffff</code></td><td>Fast local testing</td></tr>
</tbody>
</table>

<h2>Networks</h2>

<table>
<thead><tr><th>Network</th><th>P2P magic</th><th>P2P / RPC port</th><th>Address HRP</th><th>Genesis seed</th></tr></thead>
<tbody>
<tr><td>Mainnet</td><td><code>XSL1</code> (<code>58534C31</code>)</td><td><code>18333</code> / <code>18332</code></td><td><code>xsl</code></td><td><code>scruple-mainnet-genesis-v1</code></td></tr>
<tr><td>Testnet</td><td><code>XSLT</code> (<code>58534C54</code>)</td><td><code>28333</code> / <code>28332</code></td><td><code>txsl</code></td><td><code>scruple-testnet-genesis-v1</code></td></tr>
<tr><td>Devnet</td><td><code>XSLD</code> (<code>58534C44</code>)</td><td><code>18333</code> / <code>18332</code></td><td><code>dxsl</code></td><td><code>scruple-devnet-genesis-v1</code></td></tr>
</tbody>
</table>

<p>P2P peers from different networks reject each other immediately at the 4-byte framing magic, before any payload is decoded. Addresses use a network-specific human-readable prefix, so a testnet address sent to a mainnet wallet or node is rejected client-side.</p>

<h2>Addresses</h2>

<p>An address commits to either one SQIsign public key (<code>v1</code>) or a canonical M-of-N multisig key set (<code>v2</code>). The 32-byte commitment is rendered as checksummed Bech32m with a witness version and network HRP, or as a legacy hex string.</p>

<h3>v1 single-key</h3>

<pre><code class="language-text">addr_hash = BLAKE3("scruple-addr-v1" || pubkey_83)
bech32m   = bech32m_encode(hrp, witness_ver=1, addr_hash)   // xsl1p... / txsl1p... / dxsl1p...
legacy    = "xsl1:" || lowercase_hex(addr_hash)</code></pre>

<h3>v2 native M-of-N multisig</h3>

<pre><code class="language-text">addr_hash = BLAKE3(
    "scruple-addr-v2"
    || u8(threshold)
    || u8(n)
    || pubkeys[0] || pubkeys[1] || ... || pubkeys[n-1]
)

bech32m = bech32m_encode(hrp, witness_ver=2, addr_hash)     // xsl1z... / txsl1z... / dxsl1z...
legacy  = "xsl2:" || lowercase_hex(addr_hash)</code></pre>

<p>Multisig rules: <code>1 &lt;= threshold &lt;= n &lt;= 15</code>, and public keys must be in strictly ascending lexicographical byte order. The canonical ordering makes the address independent of the order in which cosigners supply their keys, and forbids duplicate or permuted key sets.</p>

<table>
<thead><tr><th>Form</th><th>Example prefix</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>Bech32m v1</td><td><code>xsl1p...</code></td><td>Single-key; 6-character BCH checksum</td></tr>
<tr><td>Bech32m v2</td><td><code>xsl1z...</code></td><td>Multisig; checksummed and network-scoped</td></tr>
<tr><td>Legacy v1</td><td><code>xsl1:&lt;64-hex&gt;</code></td><td>Still accepted; no checksum</td></tr>
<tr><td>Legacy v2</td><td><code>xsl2:&lt;64-hex&gt;</code></td><td>Still accepted; no checksum</td></tr>
</tbody>
</table>

<div class="callout warn">
  <span class="callout-title">Use Bech32m for new addresses</span>
  <p>Legacy <code>xsl1:</code> and <code>xsl2:</code> strings have no checksum. A single mistyped hex character produces a valid-looking but wrong address. Bech32m catches typos and wrong-network addresses before a transaction is built.</p>
</div>

<h2>Cryptographic primitives</h2>

<h3>Domain-separated BLAKE3</h3>

<p>Every consensus hash is <code>BLAKE3(domain || data)</code> with an explicit ASCII domain tag. The tags prevent cross-protocol collisions and make the purpose of each digest unambiguous.</p>

<table>
<thead><tr><th>Domain tag</th><th>Input</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>scruple-addr-v1</code></td><td><code>pubkey</code> (83 B)</td><td>v1 address hash</td></tr>
<tr><td><code>scruple-addr-v2</code></td><td><code>threshold || n || pubkeys...</code></td><td>v2 multisig address hash</td></tr>
<tr><td><code>scruple-txid-v1</code></td><td><code>encode_body(tx)</code></td><td>Non-malleable transaction id</td></tr>
<tr><td><code>scruple-wtxid-v1</code></td><td><code>encode(tx)</code></td><td>Witness transaction id (includes auth)</td></tr>
<tr><td><code>scruple-sighash-v1</code></td><td><code>txid || Σ(utxo.txid || encode(utxo.output))</code></td><td>Reorg-safe signature digest</td></tr>
<tr><td><code>scruple-merkle-leaf</code></td><td><code>leaf_hash</code> (32 B)</td><td>Merkle leaf</td></tr>
<tr><td><code>scruple-merkle-node</code></td><td><code>left || right</code> (64 B)</td><td>Merkle internal node</td></tr>
<tr><td><code>scruple-block-root-v1</code></td><td><code>tx_root || wt_root</code></td><td>Dual root in the header</td></tr>
<tr><td><code>scruple-header-v1</code></td><td><code>header_bytes</code> (85 B)</td><td>Block hash</td></tr>
<tr><td><code>scruple-genesis-v1</code></td><td><code>genesis_seed || timestamp_le</code></td><td>Genesis commitment</td></tr>
<tr><td><code>scruple-rx-genesis</code></td><td><code>genesis_seed || timestamp_le</code></td><td>RandomX epoch-zero seed</td></tr>
<tr><td><code>scruple-hd-v1</code></td><td><code>master_seed || index_le</code></td><td>HD child key derivation</td></tr>
<tr><td><code>scruple-subseed-v1</code></td><td><code>master_seed_64 || subseed_index_le</code> (64 B XOF)</td><td>SIP-0003 one-way sub-seed derivation (<code>subseed_index &gt;= 1</code>, wallet standard)</td></tr>
<tr><td><code>scruple-subseed-token-v1</code></td><td><code>version || subseed_index_le || sub_seed_64</code> (4 B)</td><td>SIP-0003 <code>xslsubA...</code> envelope checksum (wallet standard)</td></tr>
<tr><td><code>scruple-rbf-shrink-v1</code></td><td><code>old_txid || new_txid</code></td><td>Ownership proof for FSS-RBF shrink</td></tr>
</tbody>
</table>

<h3>SQIsign Round-3 Level 1</h3>

<table>
<thead><tr><th>Item</th><th>Size</th><th>Notes</th></tr></thead>
<tbody>
<tr><td>Public key</td><td>83 bytes</td><td><code>PublicKey::&lt;Level1&gt;::to_bytes()</code></td></tr>
<tr><td>Compressed signature</td><td>176 bytes</td><td><code>Signature::compress().to_bytes()</code></td></tr>
<tr><td>Single-sig auth entry</td><td>260 bytes</td><td><code>1 B tag + 83 B pk + 176 B sig</code></td></tr>
<tr><td>Multisig auth entry</td><td><code>4 + 83n + 177m</code> bytes</td><td><code>tag + threshold + n + m + pubkeys + (signer_idx, sig)*</code></td></tr>
<tr><td>2-of-3 multisig auth</td><td>607 bytes</td><td>One auth entry for all inputs sharing the vault</td></tr>
</tbody>
</table>

<p>SQIsign is not strongly unforgeable under chosen-message attacks: an observer might transform a valid signature into a different valid signature for the same message. Scruple therefore excludes the <code>auth</code> section from <code>txid</code>, while <code>wtxid</code> commits to the full transaction including signatures. The block header commits to both trees, so signatures remain immutable once mined without letting signature malleability change transaction identity.</p>

<h2>Canonical wire format</h2>

<p>Every consensus object has exactly one valid byte representation. Decoders reject non-canonical encodings and trailing bytes.</p>

<h3>Primitive types</h3>

<ul>
  <li><code>u8</code>: one byte.</li>
  <li><code>u32_le</code>: 4-byte little-endian.</li>
  <li><code>u64_le</code>: 8-byte little-endian.</li>
  <li><code>varint</code>: canonical unsigned LEB128, 7 payload bits per byte, little-endian groups. Multi-byte encodings must not end in <code>0x00</code>; at most 10 bytes; the 10th byte may only carry one payload bit.</li>
  <li><strong>EOF rule:</strong> decoding a standalone transaction or block must consume every byte. Trailing bytes are rejected.</li>
</ul>

<h3>Block header (85 bytes)</h3>

<table>
<thead><tr><th>Offset</th><th>Length</th><th>Field</th><th>Description</th></tr></thead>
<tbody>
<tr><td>0</td><td>1</td><td><code>version</code></td><td>Must be <code>1</code></td></tr>
<tr><td>1</td><td>32</td><td><code>prev_hash</code></td><td>Parent block hash; genesis commitment for height 0</td></tr>
<tr><td>33</td><td>32</td><td><code>merkle_root</code></td><td>Dual <code>txid</code>/<code>wtxid</code> root</td></tr>
<tr><td>65</td><td>8</td><td><code>timestamp</code></td><td>Unix seconds, little-endian</td></tr>
<tr><td>73</td><td>4</td><td><code>target_bits</code></td><td>Compact target, little-endian</td></tr>
<tr><td>77</td><td>8</td><td><code>nonce</code></td><td>PoW nonce, little-endian</td></tr>
</tbody>
</table>

<p><code>block_hash = BLAKE3("scruple-header-v1" || header[0..85])</code>. RandomX hashes the exact same 85-byte header for proof-of-work.</p>

<h3>Compact OutPoint</h3>

<pre><code class="language-text">OutPoint :=
    height    : varint(u64)   // block height that created the UTXO
    tx_index  : varint(u32)   // transaction index within that block (0 = coinbase)
    out_index : varint(u32)   // output index within that transaction</code></pre>

<p>OutPoints are ordered lexicographically by <code>(height, tx_index, out_index)</code>. This keeps references compact while remaining deterministic.</p>

<h3>Output</h3>

<pre><code class="language-text">Output :=
    addr_version : u8          // 1 = single-key, 2 = M-of-N multisig
    addr_hash    : [u8; 32]
    amount       : varint(u64) // grains; consensus >= 1</code></pre>

<p>Outputs are ordered lexicographically by <code>(addr_version, addr_hash, amount)</code>.</p>

<h3>TxAuth</h3>

<pre><code class="language-text">TxAuth :=
    tag : u8
    if tag == 1:                                  // 260 bytes fixed
        pubkey : [u8; 83]
        sig    : [u8; 176]
    else if tag == 2:                             // 4 + 83n + 177m bytes
        threshold : u8                            // 1 <= threshold <= n
        n         : u8                            // 1 <= n <= 15
        pubkeys   : [u8; 83][n]                   // strictly ascending
        m         : u8                            // must equal threshold
        sigs      : (signer_idx: u8, sig: [u8; 176])[m] // ascending indices</code></pre>

<p>Strict decode and consensus rules:</p>

<ul>
  <li>Unknown tags are rejected.</li>
  <li><code>threshold == 0</code>, <code>n == 0</code>, <code>n &gt; 15</code>, <code>threshold &gt; n</code>, and <code>m != threshold</code> are rejected.</li>
  <li>Public keys must be strictly ascending, forbidding duplicates and permutations.</li>
  <li>Signer indices must satisfy <code>signer_idx &lt; n</code> and be strictly ascending, forbidding duplicate signer reuse and permutation malleability.</li>
  <li>The decoder checks remaining bytes cover <code>n * 83 + 1 + threshold * 177</code> before allocating vectors.</li>
</ul>

<h3>Transaction</h3>

<pre><code class="language-text">TransactionBody :=
    flag : u8                                   // 1 = coinbase, 0 = normal spend
    if flag == 1:
        coinbase_height : varint(u64)
    else if flag == 0:
        input_count     : varint(usize <= 1024)
        inputs          : OutPoint[input_count]
    else:
        INVALID

    output_count        : varint(usize <= 1024)
    outputs             : Output[output_count]

Transaction :=
    body : TransactionBody
    if flag == 0:
        auth_count      : varint(usize <= 1024)
        auth            : TxAuth[auth_count]</code></pre>

<p>Coinbase transactions serialize no inputs and no auth trailer.</p>

<h3>Block</h3>

<pre><code class="language-text">Block :=
    header       : BlockHeader (85 bytes)
    tx_count     : varint(usize <= 10000)
    transactions : Transaction[tx_count]</code></pre>

<p>The full serialized block must be at most 1,000,000 bytes.</p>

<h2>Identifiers, sighash, and Merkle commitment</h2>

<h3>txid and wtxid</h3>

<pre><code class="language-text">txid(tx)  = BLAKE3("scruple-txid-v1"  || encode_body(tx))
wtxid(tx) = BLAKE3("scruple-wtxid-v1" || encode(tx))</code></pre>

<h3>Reorg-safe sighash</h3>

<pre><code class="language-text">sighash(tx, spent_utxos) = BLAKE3(
    "scruple-sighash-v1"
    || txid(tx)
    || spent_utxos[0].txid || encode(spent_utxos[0].output)
    || spent_utxos[1].txid || encode(spent_utxos[1].output)
    || ...
)</code></pre>

<p>Because outpoints are positional, a deep reorg could otherwise remap the same <code>(height, tx_index, out_index)</code> to a different UTXO. Binding every spent UTXO's creating txid and full output into the digest makes signatures reorg-safe with zero extra on-chain bytes. It also commits to every input amount and, through <code>txid</code>, every output amount, protecting offline and hardware signers against fee-drain attacks.</p>

<h3>Dual Merkle root</h3>

<ol>
  <li>For each 32-byte leaf <code>L[i]</code>, compute <code>N[i] = BLAKE3("scruple-merkle-leaf" || L[i])</code>.</li>
  <li>While more than one node remains, pair adjacent nodes and replace each pair with <code>BLAKE3("scruple-merkle-node" || left || right)</code>. Duplicate the last node when the count is odd.</li>
  <li>An empty list hashes to 32 zero bytes.</li>
  <li><code>tx_root = merkle_root(txids)</code>, <code>wt_root = merkle_root(wtxids)</code>, and <code>merkle_root = BLAKE3("scruple-block-root-v1" || tx_root || wt_root)</code>.</li>
</ol>

<h2>Transaction validation</h2>

<p>Every non-coinbase transaction must satisfy all of the following consensus rules:</p>

<ol>
  <li><strong>Size and bounds:</strong> encoded size at most 100,000 bytes; 1–1,024 inputs; 1–1,024 outputs; 1–1,024 auth entries, and at most one auth entry per input.</li>
  <li><strong>Strictly ascending inputs:</strong> <code>inputs[i] &lt; inputs[i+1]</code>. Duplicate inputs are impossible.</li>
  <li><strong>Non-decreasing outputs:</strong> <code>outputs[i] &lt;= outputs[i+1]</code>. This removes change-position fingerprinting.</li>
  <li><strong>Output validity:</strong> version is 1 or 2, amount is at least 1 grain, and the sum does not overflow <code>u64</code>. Mempool and wallet policy additionally enforce the 5,000-grain dust floor.</li>
  <li><strong>UTXO resolution and maturity:</strong> every outpoint exists in the active UTXO set; coinbase outputs obey maturity; input sum does not overflow and is at least the output sum.</li>
  <li><strong>Deduplicated, sorted auth:</strong> compute the sorted unique set of <code>(addr_version, addr_hash)</code> across all spent UTXOs. The auth list must be strictly ascending and match that set one-to-one. Spending several UTXOs from one address needs only one auth entry, and a transaction may mix <code>v1</code> and <code>v2</code> inputs.</li>
  <li><strong>SQIsign verification:</strong> single-sig verifies one compressed signature; multisig verifies exactly <code>threshold</code> signatures from distinct ascending signer indices.</li>
  <li><strong>Fee:</strong> <code>fee = sum(inputs) - sum(outputs)</code>.</li>
</ol>

<h2>Block validation and fork choice</h2>

<p>For a candidate block at <code>height = parent.height + 1</code>:</p>

<ol>
  <li>Serialized size at most 1,000,000 bytes.</li>
  <li><code>header.version == 1</code>.</li>
  <li><code>header.prev_hash</code> refers to a known valid parent.</li>
  <li><strong>Timestamp:</strong> greater than the median time past of up to 11 ancestors (<code>MTP_11</code>) and at most local time plus 1,200 seconds.</li>
  <li><strong>Difficulty:</strong> <code>target_bits</code> equals the LWMA result for the recent 61 headers.</li>
  <li><strong>Proof-of-work:</strong> <code>RandomX(seed, header) &lt;= bits_to_target(target_bits)</code>.</li>
  <li><strong>Merkle root:</strong> transactions are non-empty and the header root matches the dual Merkle computation.</li>
  <li><strong>Coinbase:</strong> height matches, inputs and auth are empty, 1–1,024 outputs, versions 1 or 2, amounts at least 1 grain, and the output sum is at most subsidy plus total fees. Mining directly to an <code>xsl2:</code> vault is allowed.</li>
  <li><strong>Non-coinbase transactions:</strong> validated sequentially against the pre-block UTXO set. Spent inputs are removed immediately to prevent intra-block double spends; new outputs are inserted only after every transaction succeeds, so intra-block chaining is forbidden.</li>
  <li><strong>Fork choice:</strong> cumulative work is <code>cum_work(parent) + work(target_bits)</code> using saturating <code>U256</code>. The active chain is the valid chain with strictly greatest cumulative work.</li>
</ol>

<h2>Proof-of-work</h2>

<h3>RandomX</h3>

<p>RandomX hashes the 85-byte header. Validating nodes run Light Mode (~256 MB RAM). Solo miners may enable Full-Memory Mode (~2 GB shared dataset) for roughly an order of magnitude more CPU hashrate under identical consensus rules.</p>

<h3>Compact target and work</h3>

<ul>
  <li><code>exp = bits &gt;&gt; 24</code> must satisfy <code>1 &lt;= exp &lt;= 32</code>.</li>
  <li><code>mant = bits &amp; 0x00ffffff</code> must be non-zero with the sign bit clear.</li>
  <li>The three mantissa bytes are placed big-endian starting at byte <code>32 - exp</code> of a 32-byte zero buffer, producing a 256-bit target.</li>
  <li>A 32-byte RandomX hash interpreted as a big-endian integer satisfies PoW when it is less than or equal to the target.</li>
  <li><code>work = floor(2^256 / (target + 1))</code>, with <code>work(2^256 - 1) = 1</code>.</li>
</ul>

<h3>Epoch rotation</h3>

<pre><code class="language-text">if height &lt; 2048 + 64:                    // heights 1 ..= 2111
    seed = genesis_randomx_seed(network)
else:                                      // height >= 2112
    seed_height = floor((height - 64) / 2048) * 2048
    seed        = ancestor_block_hash(parent, seed_height)</code></pre>

<p>The seed is looked up along the candidate header's own ancestor chain, so competing forks compute the same key deterministically without consensus ambiguity. The 64-block lag lets nodes pre-initialise the next epoch's cache or dataset without stalling at the boundary.</p>

<h2>LWMA difficulty</h2>

<p>Difficulty is recalculated for every block using integer Linearly Weighted Moving Average over up to 60 preceding intervals. Headers are ordered oldest to newest, with the parent as the final element.</p>

<ol>
  <li>With fewer than two headers (mining block 1 on genesis), return the network's initial target.</li>
  <li>Let <code>N = min(headers.len() - 1, 60)</code> and <code>T = 300</code>.</li>
  <li>For each interval, clamp the timestamp delta to <code>[1, 1800]</code> seconds with a monotonically non-decreasing previous timestamp, then accumulate <code>k * dt</code> and the work of each header.</li>
  <li>Compute <code>expected_weighted = T * N * (N + 1) / 2</code>, <code>avg_work = sum_work / N</code>, and <code>next_work = avg_work * expected_weighted / max(weighted_solvetimes, 1)</code>.</li>
  <li>Convert back to a target: <code>max_target</code> if <code>next_work == 0</code>, otherwise <code>max((2^256 - 1) / next_work, 1)</code>.</li>
  <li>Clamp the result to between half and twice the tip target (and to the network maximum).</li>
  <li>Encode as compact <code>target_bits</code>.</li>
</ol>

<p>All arithmetic is exact <code>u64</code>/<code>U256</code> integer math with no floating point. The 2&times; per-block clamp limits difficulty shocks while the weighted average resists timestamp manipulation.</p>

<h2>Deterministic genesis</h2>

<p>Each network derives its genesis block and RandomX epoch-zero seed from a fixed ASCII seed and timestamp (<code>1796256000</code>):</p>

<pre><code class="language-text">genesis_preimage     = genesis_seed || genesis_timestamp (u64_le)
genesis_commitment   = BLAKE3("scruple-genesis-v1" || genesis_preimage)
genesis_randomx_seed = BLAKE3("scruple-rx-genesis" || genesis_preimage)</code></pre>

<p>The genesis block contains one coinbase paying 1 XSL to <code>genesis_commitment</code>. That output is an unspendable burn and is never inserted into the active UTXO set. The header uses the commitment as <code>prev_hash</code>, the genesis timestamp, the network's initial target, and nonce zero. <code>scruple genesis --network &lt;network&gt;</code> prints the block, hash, and epoch-zero seed for verification against a running node.</p>

<h2>Peer-to-peer transport</h2>

<h3>Framing</h3>

<pre><code class="language-text">[4 B p2p_magic][1 B kind][4 B payload_len_le][payload]</code></pre>

<p>The 9-byte header is followed by at most <code>MAX_FRAME_LEN = 1,000,128</code> bytes. The magic is network-specific, so cross-network connections fail at the first frame. Unknown kinds and oversized frames are rejected.</p>

<h3>Message kinds</h3>

<table>
<thead><tr><th>ID</th><th>Name</th><th>Payload</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td>1</td><td><code>HELLO</code></td><td><code>height u64_le || tip[32] || addr_len u16_le || addr</code></td><td>Handshake, best height, advertised address</td></tr>
<tr><td>2</td><td><code>GET_HEADERS</code></td><td><code>count u16_le || locator hashes</code></td><td>Request headers after a locator (max 64 hashes)</td></tr>
<tr><td>3</td><td><code>HEADERS</code></td><td><code>count u16_le || 85-byte headers</code></td><td>Header batch (max 512)</td></tr>
<tr><td>4</td><td><code>GET_BLOCK</code></td><td>32-byte block hash</td><td>Request a full block</td></tr>
<tr><td>5</td><td><code>BLOCK</code></td><td>Serialized block</td><td>Full block response</td></tr>
<tr><td>6</td><td><code>TX_STEM</code></td><td>Serialized transaction</td><td>Dandelion++ stem hop</td></tr>
<tr><td>7</td><td><code>TX_FLUFF</code></td><td>Serialized transaction</td><td>Dandelion++ fluff broadcast</td></tr>
<tr><td>8</td><td><code>PING</code></td><td>8-byte nonce</td><td>Keepalive and RTT probe</td></tr>
<tr><td>9</td><td><code>PONG</code></td><td>8-byte nonce</td><td>Ping reply</td></tr>
<tr><td>10</td><td><code>GET_PEERS</code></td><td>empty</td><td>Request peer gossip</td></tr>
<tr><td>11</td><td><code>PEERS</code></td><td><code>count u16_le || (len u16_le || addr)*</code></td><td>Peer gossip (max 64)</td></tr>
<tr><td>12</td><td><code>TX_BUMP</code></td><td>Serialized <code>TxBump</code></td><td>Ownership-Proven FSS-RBF fee bump</td></tr>
<tr><td>13</td><td><code>DSPROOF</code></td><td>Serialized <code>DoubleSpendProof</code></td><td>0-conf double-spend fraud proof</td></tr>
</tbody>
</table>

<h3>Handshake and sync</h3>

<ol>
  <li>Both sides send <code>HELLO</code> immediately with their height, tip hash, and advertised address.</li>
  <li>Only <code>HELLO</code>, <code>PING</code>, and <code>PONG</code> are accepted before the handshake. Any other pre-HELLO frame adds misbehavior score.</li>
  <li>If the peer is ahead, the node requests headers using a locator of known block hashes.</li>
  <li>Headers are validated (PoW, LWMA, MTP, version) before full blocks are requested.</li>
  <li>Missing blocks are fetched by hash with bounded in-flight requests and global cross-peer deduplication.</li>
  <li>Pings run every 30 seconds; a missing pong for 30 seconds closes the session.</li>
</ol>

<h3>Peer management</h3>

<table>
<thead><tr><th>Limit</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Outbound slots</td><td>8</td></tr>
<tr><td>Inbound slots</td><td>32</td></tr>
<tr><td>Inbound slots per IP</td><td>4</td></tr>
<tr><td>Headers per message</td><td>512</td></tr>
<tr><td>Locator hashes</td><td>64</td></tr>
<tr><td>Peers per gossip message</td><td>64</td></tr>
<tr><td>Known addresses</td><td>1,024</td></tr>
<tr><td>Persisted peers</td><td>256</td></tr>
<tr><td>Ban threshold / duration</td><td>100 points / 1 hour</td></tr>
</tbody>
</table>

<p>Outbound dials enforce <code>/16</code> IPv4 and <code>/32</code> IPv6 subnet diversity for DNS, gossip, and persisted peers. Explicit <code>--peer</code> and RPC <code>add_peer</code> targets bypass diversity so home-LAN clusters can full-mesh. Healthy peers are persisted atomically to <code>&lt;data-dir&gt;/peers.json</code> (mode <code>0600</code>) every 60 seconds and on clean shutdown.</p>

<p>Misbehavior is scored per IP. Malformed frames, invalid PoW, invalid blocks, invalid headers, and bad signatures carry the heaviest scores; malformed payloads and pre-HELLO messages carry smaller scores. Reaching 100 points bans the IP for one hour.</p>

<h2>Relay policy and mempool</h2>

<p>These rules are local policy, not consensus:</p>

<ul>
  <li><strong>Minimum relay fee:</strong> 1 grain per serialized byte.</li>
  <li><strong>Dust floor:</strong> 5,000 grains for mempool acceptance and wallet coin selection, while consensus still permits outputs down to 1 grain.</li>
  <li><strong>Mempool bounds:</strong> 50,000,000 bytes, evicting the lowest fee-rate transactions first, with a 72-hour expiry and periodic rebroadcast of aged transactions.</li>
  <li><strong>Dandelion++:</strong> originated transactions enter a stem phase routed to a per-epoch relay peer with a 20-second embargo. If the transaction is not observed fluffed, it falls back to full broadcast. <code>fast_fluff: true</code> or <code>--fast-fluff</code> bypasses the stem phase for point-of-sale use.</li>
</ul>

<h3>Ownership-Proven FSS-RBF</h3>

<p>A <code>TxBump { tx, shrink_proofs }</code> can replace conflicting mempool transactions only if it strictly raises both the fee rate (at least the old rate plus 1 grain/byte) and the total fee, and preserves every output of every conflicted transaction at or above its original amount. Any output that is reduced or removed must carry a valid signature over <code>BLAKE3("scruple-rbf-shrink-v1" || old_txid || new_txid)</code> from the output recipient, proving the sender authorised shrinking their own change. At most four shrink proofs are allowed. A merchant's 0-conf output can never be reduced, redirected, or removed on an honest node.</p>

<h3>0-conf double-spend proofs</h3>

<p>When a node receives a valid conflicting spend that is not an authorised FSS-RBF replacement, it rejects the conflict, records a compact <code>DoubleSpendProof { outpoint, original_txid, conflicting_tx }</code>, broadcasts it to peers, and exposes it through the <code>dsproofs</code> RPC and the <code>double_spend_detected</code> flag on <code>get_tx</code>.</p>

<h2>Consensus versus policy</h2>

<table>
<thead><tr><th>Consensus (requires a fork to change)</th><th>Policy (node-local)</th></tr></thead>
<tbody>
<tr><td>Block and transaction size caps</td><td>Mempool memory cap and eviction</td></tr>
<tr><td>1 XSL subsidy, 300-second target</td><td>Dust floor of 5,000 grains</td></tr>
<tr><td>RandomX PoW and epoch schedule</td><td>Minimum relay fee of 1 grain/byte</td></tr>
<tr><td>LWMA difficulty and 2&times; clamp</td><td>Dandelion++ stem probability and embargo</td></tr>
<tr><td>Canonical wire format and sorting</td><td>Peer slot counts and rate limits</td></tr>
<tr><td>Coinbase maturity and UTXO rules</td><td>Ban scoring thresholds and durations</td></tr>
<tr><td>Address versions and signature verification</td><td>FSS-RBF and double-spend proof relay</td></tr>
</tbody>
</table>

<h2>Implementation notes and review findings</h2>

<ul>
  <li><strong>One canonical encoding.</strong> Decoders reject non-minimal varints, trailing bytes, unknown auth tags, unsorted keys, and unsorted signer indices. A transaction that is valid on one implementation must be valid on all.</li>
  <li><strong>Genesis coinbase is unspendable.</strong> The height-zero output is a burn commitment and is never added to the UTXO set. Do not expect to spend it.</li>
  <li><strong>Positional outpoints are safe only with the sighash binding.</strong> The signature commits to each spent UTXO's creating txid and full output, so a reorg cannot replay a signature against a different coin at the same coordinates.</li>
  <li><strong>txid excludes signatures.</strong> This is deliberate SQIsign malleability mitigation. Use <code>wtxid</code> when you need to commit to the exact signature bytes.</li>
  <li><strong>Auth is per address, not per input.</strong> Multiple UTXOs from the same address share one auth entry; the auth list must exactly match the sorted unique spent address set.</li>
  <li><strong>Difficulty is integer-only.</strong> The LWMA uses exact <code>U256</code> arithmetic and clamps each step to half or double the tip target. There is no floating-point drift across platforms.</li>
  <li><strong>Epoch seeds follow the candidate's ancestors.</strong> Competing forks compute their own RandomX seed from their own chain, so there is no ambiguity about which seed applies at a given height.</li>
  <li><strong>P2P magic is the first line of network isolation.</strong> A mainnet node and a testnet node cannot accidentally exchange frames, even if pointed at each other explicitly.</li>
  <li><strong>Pre-HELLO data frames are penalised.</strong> A peer must complete the handshake before sending headers, blocks, transactions, or peer gossip.</li>
  <li><strong>Pruning and txindex are storage policy.</strong> Pruning discards old block bodies and undo logs while retaining headers, the UTXO set, and the ever-seen address index. The txindex is mutually exclusive with pruning.</li>
  <li><strong>FSS-RBF protects recipients.</strong> Fee bumps cannot reduce merchant outputs without a recipient signature, which is what makes 0-conf acceptance viable.</li>
</ul>
"""
