TITLE = "eCash (Scruple Mint)"
DESCRIPTION = "Use post-quantum Scruple eCash for instant, private scashA... bearer-note payments, SIP-0003 sub-seed isolation, and SIP-0002 prepared receive secrets across the Rust, Kotlin/Android, and TypeScript/WASM SDKs or HTTP/JSON API."
LEAD = "Instant, private, post-quantum bearer-note payments (SIP-0002 v1.1 &amp; SIP-0003) backed 1:1 by Scruple L1 — how to pay with eCash and integrate it across Rust, Kotlin, TypeScript, and HTTP/JSON."

CONTENT = r"""
<div class="callout danger">
  <span class="callout-title">Highly experimental &mdash; devnet &amp; testnet only</span>
  <p><code>scruple-mint</code> and <code>scruple-cash-wallet</code> are early, unaudited reference implementations of <strong>SIP-0002 v1.1</strong>. Their STARK AIR circuit, distributed BFT state machine, <code>xsl2:</code> vaults, and wallet SDK have <strong>not</strong> undergone independent cryptographic or security audits. <strong>Do not deposit, custody, or risk real Mainnet XSL.</strong> Use strictly on Scruple <code>devnet</code> or <code>testnet</code> (<code>dxsl1...</code> / <code>txsl1...</code>).</p>
</div>

<h2>What Scruple eCash is</h2>

<p><strong>Scruple eCash</strong> (<a href="https://github.com/scruple-money/scruple-mint" target="_blank" rel="noopener noreferrer"><code>scruple-mint</code></a>, implementing <a href="https://github.com/scruple-money/sips/blob/master/sip-0002.md" target="_blank" rel="noopener noreferrer">SIP-0002 v1.1</a>) lets users send and receive <strong>instant, private off-chain payments</strong> backed 1:1 by XSL locked in unmodified Scruple L1 M-of-N <code>xsl2:</code> multisig vaults. Every cryptographic layer is 100% pure Rust and post-quantum (BLAKE3, Winterfell FRI STARKs, SQIsign Round-3 Level 1, and NIST FIPS-204 ML-DSA-65) with zero elliptic curves and zero trusted setup.</p>

<div class="grid">
  <div class="card">
    <span class="tag">Instant</span>
    <h4>Portable <code>scashA...</code> bearer notes</h4>
    <p>Send exact grain amounts as ~125-character checksummed tokens over chat, QR, NFC, or HTTP 402 without waiting 5 minutes for L1 block confirmations.</p>
  </div>
  <div class="card">
    <span class="tag">Private</span>
    <h4>Hidden amounts &amp; unlinkable spends</h4>
    <p>Every swap and melt is proven in a &le; 64 KB Winterfell FRI STARK that hides note amounts and breaks linkability between deposits and spends.</p>
  </div>
  <div class="card">
    <span class="tag">Recoverable</span>
    <h4>24-word BIP-39 seed backup &amp; Outbox</h4>
    <p>Deterministic HD derivation (<code>scruple-ecash-secret-v1</code> &amp; <code>scruple-ecash-send-secret-v1</code>) and encrypted ChaCha20-Poly1305 recovery hints restore both unspent balance and unclaimed outgoing sent tokens into an encrypted Outbox across wallets from one 24-word phrase.</p>
  </div>
  <div class="card">
    <span class="tag">Interoperable</span>
    <h4>Cross-federation atomic swaps</h4>
    <p>Pay users on a different federation atomically using post-quantum BLAKE3 + SQIsign HTLCs evaluated against BFT consensus time.</p>
  </div>
</div>

<h2>Using eCash for payments (<code>scruple-cash</code>)</h2>

<p>Most users never run a mint&mdash;they simply install a wallet (or build the <code>scruple-cash</code> CLI), join one or more trusted federations, deposit pocket-change XSL, and pay or get paid instantly.</p>

<h3>1. Build <code>scruple-cash</code> &amp; initialize a wallet</h3>

<pre><code class="language-bash">git clone https://github.com/scruple-money/scruple-mint.git
cd scruple-mint
cargo build --release --bin scruple-cash

# Create a 24-word BIP-39 multi-federation eCash wallet (write down the 24 words offline!)
./target/release/scruple-cash --network testnet --wallet-dir ./my-ecash init</code></pre>

<h3>2. Join a federation</h3>

<p>Pass one or more guardian HTTPS URLs for the federation you want to use. <code>scruple-cash</code> automatically verifies network matching, enforces the normative <code>3M &gt; 2N</code> BFT quorum invariant (rejecting unsafe quorums like 2-of-3 or 3-of-5), verifies <code>federation_id</code> and M-of-N ML-DSA-65 root attestations, and stores all guardian URLs for automatic failover.</p>

<pre><code class="language-bash"># Join a multi-guardian testnet federation (native TLS 1.3 via rustls)
./target/release/scruple-cash --network testnet --wallet-dir ./my-ecash \
  join https://g1.testnet.example.com https://g2.testnet.example.com https://g3.testnet.example.com https://g4.testnet.example.com</code></pre>

<h3>3. Deposit XSL &rarr; eCash (Mint)</h3>

<p>Request a deposit quote for the amount in grains (<code>1 XSL = 100,000,000 grains</code>, minimum <code>5,000</code> grains dust floor), pay the returned <code>txsl1z...</code> L1 vault address from any Scruple wallet, and mint your eCash notes once confirmed (no STARK proof is needed for minting):</p>

<pre><code class="language-bash"># Request an L1 deposit address (replace &lt;FED_ID&gt; with the 64-hex federation_id)
./target/release/scruple-cash --network testnet --wallet-dir ./my-ecash \
  mint-quote --fed-id &lt;FED_ID&gt; --amount 100000000

# After sending 1 XSL to the quoted txsl1z... address, wait for confirmations and mint notes
./target/release/scruple-cash --network testnet --wallet-dir ./my-ecash \
  mint --fed-id &lt;FED_ID&gt; --quote-id &lt;QUOTE_ID&gt; --wait</code></pre>

<div class="callout note">
  <span class="callout-title">Keep your quote ID until minting finishes</span>
  <p>Unclaimed L1 deposit quotes prior to calling <code>POST /v1/mint/xsl</code> are <strong>not</strong> automatically discoverable from your 24-word seed alone because <code>quote_id</code> is server-random. Keep your local wallet state (or record the <code>quote_id</code>) until the mint step completes; once minted, the resulting eCash note carries a <code>scruple-ecash-secret-v1</code> recovery hint and is 100% recoverable from your 24-word phrase.</p>
</div>

<h3>4. Send an eCash payment</h3>

<p>Generate a portable <code>scashA...</code> bearer token for any exact amount. <code>send</code> automatically selects notes, refreshes the 1,024-leaf privacy subtree, derives the outgoing note secret deterministically via <code>scruple-ecash-send-secret-v1</code> (using a separate monotonic <code>send_counter</code>), attaches encrypted recovery hints aligned 1-to-1 with <code>out_commitments</code> (for both your change note and the outgoing token), proves a STARK <code>/v1/swap</code>, and atomically records the outgoing token in your wallet's encrypted <strong>Sent Token Outbox</strong>:</p>

<pre><code class="language-bash">./target/release/scruple-cash --network testnet --wallet-dir ./my-ecash \
  send --fed-id &lt;FED_ID&gt; --amount 25000 --memo "coffee"
# Outputs a ~125-char scashA... token (also saved in your encrypted Sent Token Outbox)</code></pre>

<p>Because both the change output (index <code>0</code>, if any) and the outgoing sent note (index <code>0</code> if exact send, or index <code>1</code> after change) carry opaque 68-byte encrypted recovery hints, a 2-output payment swap looks identical on the wire to a 2-output self-split (eliminating the hint-count side channel) and requires zero federation server changes.</p>

<h3>5. Receive an eCash payment</h3>

<p>Ensure you have joined the token's federation first (wallets never silently auto-join untrusted federations), then pass the received <code>scashA...</code> token to <code>receive</code> to swap it into your own wallet:</p>

<pre><code class="language-bash">./target/release/scruple-cash --network testnet --wallet-dir ./bob-ecash \
  receive "scashA..."</code></pre>

<div class="callout warn">
  <span class="callout-title">Always swap on receipt (receiver vs. sender recovery)</span>
  <p>An incoming <code>scashA...</code> token contains a secret generated by the <strong>sender</strong>, not from the receiver's seed. Until you run <code>receive</code> (which immediately executes a STARK <code>/v1/swap</code> into a fresh <code>scruple-ecash-secret-v1</code> secret derived from your own 24-word seed), the sender could still double-spend or reclaim that token and it is <strong>not</strong> recoverable from the <strong>receiver's</strong> 24-word seed. Conversely, while it remains unclaimed, it <em>is</em> deterministically recoverable from the <strong>sender's</strong> 24-word seed into the sender's Outbox. Never treat an un-swapped token as settled payment.</p>
</div>

<h3>6. Track &amp; reclaim sent tokens (Encrypted Sent Token Outbox)</h3>

<p>Every outgoing <code>scashA...</code> payment is durably protected by a write-ahead <code>PendingSendRecord</code> before swap broadcast (resumable via <code>recover-pending</code> if your app crashes or the connection drops mid-flight) and then atomically persisted as a <code>SentTokenRecord</code> in the wallet's encrypted <strong>Sent Token Outbox</strong> in the same atomic save that marks input notes <code>Spent</code> and clears the pending WAL entry. Across Desktop (<code>scruple-gui</code>), Android (<code>scruple-android</code>), and the <code>scruple-cash-wallet</code> SDK, the Outbox lets you:</p>

<ul>
  <li><strong>View &amp; re-share:</strong> Reopen or copy any <code>Unclaimed</code> token (or QR code) if you closed the send dialog or need to resend it.</li>
  <li><strong>Check claim status:</strong> Poll quorum-verified, decoy-padded <code>/v1/checkstate</code> (<code>sync_sent_token_states</code>) across guardians so a single lying guardian cannot falsely mark a token claimed. Once confirmed spent/pruned by the recipient, the record transitions to <code>ClaimedByRecipient</code>.</li>
  <li><strong>1-tap Reclaim to Balance:</strong> If a recipient never claims a bearer token, reclaim it back into your own spendable balance with 1 tap (<code>reclaim_sent_token</code>, which executes a standard <code>/v1/swap</code> minus the swap fee and marks the record <code>ReclaimedBySelf</code>). If the recipient claimed it first, the wallet quorum-checks the nullifier, updates the status to <code>ClaimedByRecipient</code>, and reports clearly that it was already claimed.</li>
  <li><strong>Accidental-loss guards:</strong> Wallets refuse to dismiss or delete <code>Unclaimed</code> outbox records (only terminal <code>ClaimedByRecipient</code> or <code>ReclaimedBySelf</code> entries can be dismissed) and refuse bearer reclaim on lock-protected P2PK/HTLC sends (which use explicit lock refund flows such as <code>htlc-refund</code> after locktime).</li>
</ul>

<h3>7. Withdraw back to Scruple L1 (Melt)</h3>

<p>Convert eCash back to any Scruple L1 Bech32m address (<code>txsl1p...</code> single-sig or <code>txsl1z...</code> multisig vault; minimum <code>5,000</code> grains). Choose <code>--speed batched</code> for lower fees or <code>--speed immediate</code> for faster L1 broadcast:</p>

<pre><code class="language-bash"># Submit a confirmation-atomic melt back to Scruple L1
./target/release/scruple-cash --network testnet --wallet-dir ./bob-ecash \
  melt --fed-id &lt;FED_ID&gt; --address txsl1p... --amount 20000 --speed batched

# Track settlement (PENDING / AWAITING_REFILL / BROADCAST / CONFIRMED / REFUNDED)
./target/release/scruple-cash --network testnet --wallet-dir ./bob-ecash \
  melt-status --fed-id &lt;FED_ID&gt; --quote-id &lt;MELT_QUOTE_ID&gt;</code></pre>

<p>Melts are <strong>confirmation-atomic</strong>: your input nullifiers remain <code>PENDING</code> (never permanently burned on submission) until the L1 transaction reaches required confirmations. If a payout times out or fails to confirm, the federation cleanly un-spends your original notes (Path A) or mints an attested refund note (Path B) so funds are never lost.</p>

<h3>8. Recover from your 24-word phrase (Balance &amp; Unclaimed Sent Outbox)</h3>

<p>If you lose your device or switch wallets, restore both your unspent spendable balance and any unclaimed outgoing sent bearer tokens across one or more federations using your 24-word BIP-39 mnemonic. Restore executes two privacy-preserving scans per tree (padded with random decoys to multiples of <code>64</code> on <code>/v1/restore</code> and multiples of <code>32</code> on quorum <code>/v1/checkstate</code>, shuffled, and split across guardians):</p>

<ol>
  <li><strong>Owned notes (<code>scruple-ecash-secret-v1</code>):</strong> Restores all unspent minted, received, and change notes into your spendable balance and advances your persisted monotonic <code>counter</code> to <code>max_discovered_counter + 1 + 16</code>.</li>
  <li><strong>Outgoing sent tokens (<code>scruple-ecash-send-secret-v1</code>):</strong> Discovers any unspent outgoing bearer tokens (<code>lock_hash == BEARER_LOCK_HASH</code>) you created and restores them into your <strong>Unclaimed Sent Token Outbox</strong> (reporting <code>unclaimed_sent_tokens_restored</code> and <code>unclaimed_sent_grains</code>), while advancing your independent persisted monotonic <code>send_counter</code> to <code>max_discovered_send_counter + 1 + 16</code>.</li>
</ol>

<pre><code class="language-bash">./target/release/scruple-cash --network testnet --wallet-dir ./bob-restored \
  restore --mnemonic "word1 word2 ... word24" \
  --federations https://g1.testnet.example.com</code></pre>

<div class="callout note">
  <span class="callout-title">Why restored unclaimed sends appear in the Outbox (never auto-spendable)</span>
  <p>By SIP-0002 normative rule, restored unclaimed outgoing tokens are placed strictly in the <strong>Unclaimed Sent Token Outbox</strong> and are <strong>never</strong> automatically added to your spendable balance. If you already handed a token to a recipient who simply hasn't claimed it yet, auto-spending it would silently double-spend them. From the Outbox, you can check claim status, view/re-share the token, or explicitly tap <strong>Reclaim to Balance</strong> when you know the payment should be canceled.</p>
</div>

<p><strong>Cross-wallet interoperability:</strong> Because <code>scruple-ecash-send-secret-v1</code>, independent monotonic <code>send_counter</code> tracking, and 1-to-1 swap hint alignment are standardized in <a href="https://github.com/scruple-money/sips/blob/master/sip-0002.md" target="_blank" rel="noopener noreferrer">SIP-0002</a>, any compliant Scruple wallet (Desktop, Android, CLI, or third-party) restoring the same 24-word phrase recovers the exact same spendable balance and Unclaimed Sent Token Outbox.</p>

<div class="callout warn">
  <span class="callout-title">Honest seed-recovery boundaries</span>
  <ul>
    <li><strong>Unclaimed L1 deposit quotes:</strong> Paid or pending L1 deposit quotes that have not yet been claimed via <code>POST /v1/mint/xsl</code> cannot be discovered automatically from the 24-word seed alone because <code>quote_id</code> is server-random. Retain the <code>quote_id</code> (or local wallet state) until minting finishes; once minted, the note is fully seed-recoverable.</li>
    <li><strong>Un-swapped incoming tokens:</strong> A third-party <code>scashA...</code> bearer token is not recoverable from the <em>receiver's</em> 24-word seed until swapped via <code>receive</code>.</li>
    <li><strong>Locked sends (P2PK/HTLC) &amp; context-bound secrets:</strong> Locked outgoing notes (<code>lock_hash != [0; 32]</code>) advance <code>send_counter</code> during restore so future sends never collide, but skip bearer outbox reconstruction (refund via <code>htlc-refund</code> after locktime). Optional SIP-0002 &sect;3.7 context-bound secrets (<code>scruple-ecash-context-v1</code>) use a CSPRNG salt and are not scanned under <code>scruple-ecash-send-secret-v1</code>.</li>
  </ul>
</div>

<h3>9. Cross-federation payments (Atomic HTLC swaps)</h3>

<p>Users on different federations can pay each other atomically via post-quantum BLAKE3 + SQIsign HTLCs (locktimes are evaluated strictly against BFT <code>epoch_timestamp</code>, never local clocks):</p>

<pre><code class="language-bash"># 1. Receiver generates a BLAKE3 HTLC invoice (saves 32-byte preimage locally)
./target/release/scruple-cash --network testnet --wallet-dir ./bob-ecash \
  htlc-create --invoice --amount 10000

# 2. Sender locks an HTLC scashA... note payable to receiver's 83-byte SQIsign pubkey
./target/release/scruple-cash --network testnet --wallet-dir ./alice-ecash \
  htlc-create --fed-id &lt;FED_ID&gt; --amount 10000 \
  --htlc-digest &lt;HTLC_DIGEST_HEX&gt; --receiver-pk &lt;BOB_SQISIGN_PK_166_HEX&gt; --locktime-secs 600

# 3. Receiver claims with preimage + SQIsign signature (or sender runs htlc-refund after locktime)
./target/release/scruple-cash --network testnet --wallet-dir ./bob-ecash \
  htlc-claim "scashA..." --preimage &lt;PREIMAGE_HEX&gt;</code></pre>

<h3>10. Isolated sub-wallets &amp; agents (SIP-0003)</h3>

<p>Never run two live eCash wallets concurrently from the same raw 24-word BIP-39 phrase: overlapping <code>counter</code> and <code>send_counter</code> spaces cause equal-amount nullifier collisions (bricking the second note) and <code>RECOVERY_HINTS_TABLE</code> overwrites. <a href="https://github.com/scruple-money/sips/blob/master/sip-0003.md" target="_blank" rel="noopener noreferrer"><strong>SIP-0003</strong></a> (<code>scruple-subseed-v1</code>) lets your primary wallet derive one-way, checksummed 105-character <code>xslsubA...</code> sub-seed envelopes (<code>subseed_index &gt;= 1</code>; <code>0</code> is hard-rejected) for secondary devices, companion apps, merchant daemons, or AI agents:</p>

<pre><code class="language-bash"># 1. Primary wallet allocates the next sequential slot (1, 2, ...) and pipes xslsubA... over stdin
./target/release/scruple-cash --network testnet --wallet-dir ./primary \
  derive-subseed --label "agent-1" --raw \
  | ./target/release/scruple-cash --network testnet --wallet-dir ./agent-1 \
      init-subseed --subseed-stdin --soft-cap 1000000000

# 1b. After restoring/importing a primary wallet from existing 24 words, confirm the starting
#     slot index before sequential `derive-subseed` so live sub-wallets never collide:
./target/release/scruple-cash --network testnet --wallet-dir ./restored-primary \
  confirm-subseed-index --next-index 3

# 2. List slots or transition status monotonically (ACTIVE -&gt; RETIRED -&gt; COMPROMISED;
#    explicit `derive-subseed --index N` also records ACTIVE metadata &amp; advances next_subseed_index)
./target/release/scruple-cash --network testnet --wallet-dir ./primary subseeds
./target/release/scruple-cash --network testnet --wallet-dir ./primary \
  subseeds --mark-compromised 1 --label "rotated"

# 3. Restore an isolated sub-wallet from its xslsubA... envelope (via stdin)
./target/release/scruple-cash --network testnet --wallet-dir ./agent-1-restored \
  restore-subseed --subseed-stdin --federations https://g1.testnet.example.com

# 4. Or sweep any slot &gt;= 1 (even RETIRED/COMPROMISED) from the master 24 words (never persisted)
./target/release/scruple-cash --network testnet --wallet-dir ./agent-1-recovered \
  restore --mnemonic "word1 word2 ... word24" --subseed-index 1 \
  --federations https://g1.testnet.example.com</code></pre>

<div class="callout warn">
  <span class="callout-title">Primary-only allocation, restore guard &amp; slot monotonicity (SIP-0003 &sect;3.5)</span>
  <p>Only the primary wallet holding the master 24-word mnemonic allocates <code>subseed_index</code> slots sequentially from <code>1</code>; sub-seed wallets never persist the master phrase and refuse nested sub-seed derivation. Because <code>next_subseed_index</code> and slot metadata live only in local state, primary wallets imported or restored from existing 24 words (<code>from_mnemonic</code> / <code>restore</code>) refuse sequential provisioning until you explicitly confirm the starting slot index via <code>confirm-subseed-index --next-index &lt;N&gt;</code>. Explicit-index derivation (<code>derive-subseed --index &lt;N&gt;</code>) records <code>ACTIVE</code> metadata and advances <code>next_subseed_index</code> monotonically; once a slot is marked <code>RETIRED</code> or <code>COMPROMISED</code>, it can never be reactivated (<code>COMPROMISED</code> is permanent, though targeted sweep via <code>restore --subseed-index &lt;N&gt;</code> still works). When importing a 24-word mnemonic into any wallet app, treat it strictly as a <strong>restore of a replaced primary device</strong>&mdash;for an <strong>extra device or companion app</strong>, always provision and import a fresh <code>xslsubA...</code> envelope from the primary wallet.</p>
</div>

<h3>11. Seedless bearer receive while locked (Prepared Receive Secrets)</h3>

<p>Wallets that keep their BIP-39 mnemonic or SIP-0003 sub-seed behind biometrics or an explicit passphrase can use optional <strong>SIP-0002 &sect;3.6 Prepared Receive Secrets</strong> (zero federation or wire changes) to swap incoming <strong>plain bearer</strong> <code>scashA...</code> tokens on receipt without unlocking the wallet seed:</p>

<pre><code class="language-bash"># 1. While the main wallet is unlocked: prepare/refill a bounded pool (1..=32, default 8; 0600 file)
./target/release/scruple-cash --network testnet --wallet-dir ./my-ecash \
  prepare-receive --fed-id &lt;FED_ID&gt; --count 8 --out ./prepared-bundle.json

# 2. While the main wallet stays locked: ingest the bundle into a SEPARATE directory and claim
./target/release/scruple-cash --network testnet \
  receive-prepared --prepared-dir ./prepared-store \
  --bundle-file ./prepared-bundle.json "scashA..."
# Resume any interrupted pre-swap WAL entry without consuming another secret:
./target/release/scruple-cash --network testnet \
  receive-prepared --prepared-dir ./prepared-store --recover-pending

# 3. On next full-wallet unlock: verify secret derivation, ML-DSA-65 sigs &amp; Merkle path, and import
./target/release/scruple-cash --network testnet --wallet-dir ./my-ecash \
  import-prepared --prepared-dir ./prepared-store</code></pre>

<p>Prepared receive enforces six normative SIP-0002 &sect;3.6 / &sect;8.6 invariants: (1) <strong>plain bearer <code>scashA...</code> only</strong> (P2PK/HTLC locks require SQIsign signing keys; mint quotes require HD claim keys), (2) <strong>explicit <code>(federation_id, tree_id, counter, secret_i)</code> binding</strong> that prompts unlock cleanly if <code>active_tree_id</code> rotated or the pool is empty, (3) a <strong>bounded refillable reservation pool</strong> (<code>&lt;= 32</code>, strictly below <code>DEFAULT_RESTORE_GAP_LIMIT = 200</code>) so unused slots never create restore gaps, (4) a <strong>pinned verified <code>FederationInfo</code> snapshot</strong> (never auto-joining untrusted <code>token.gateway_url</code>), (5) <strong>single-use consumption, spent-token pre-check &amp; self-recoverable pre-swap WAL</strong>&mdash;<code>PreparedReceiveStore::receive</code> pre-checks padded quorum <code>/v1/checkstate</code> before burning a pool slot (so already-spent/pending/pruned tokens fail immediately without consuming a secret), and persists the incoming token in the pre-swap WAL keyed on <code>(fed_id, in_tree_id, nf0)</code> before proving/<code>POST /v1/swap</code> so interrupted receives self-recover idempotently across restarts without resurrecting spent counters, and (6) <strong>cryptographically verified unlock import</strong>&mdash;re-deriving both <code>secret_i</code> and <code>expected_request_id</code>, verifying ML-DSA-65 attestations + Merkle inclusion, advancing counters monotonically, and <strong>never</strong> mutating existing local notes or Sent Token Outbox entries from unauthenticated <code>receipt.input_nullifiers</code> without quorum-agreed padded <code>/v1/checkstate</code> confirmation (transitioning matching <code>Unclaimed</code> outbox entries to <code>ReclaimedBySelf</code> only when quorum confirms <code>Spent</code>/<code>Pruned</code>).</p>

<div class="callout danger">
  <span class="callout-title">Post-import bearer secret exposure (SIP-0002 &sect;3.6 / &sect;8.6)</span>
  <p>Compromising a prepared-receive store never exposes your 24-word mnemonic, <code>master_seed_64</code>, other HD counters, P2PK/HTLC SQIsign keys, or L1 mint-claim keys&mdash;<strong>but a prepared <code>secret_i</code> remains the full bearer spend secret of the note received into it even after verified import into the main wallet</strong>, until that note is later spent or rotated to a fresh unlocked counter. Keep the prepared-receive store in a separate encrypted/access-controlled directory, and self-swap imported notes on unlock if your threat model requires strict post-import separation.</p>
</div>

<div class="callout tip">
  <span class="callout-title">Pocket-change custody model</span>
  <p>A federated mint resists up to <code>f</code> Byzantine guardians under <code>3M &gt; 2N</code>, but if <code>&ge; M</code> guardians collude they control the L1 vaults (public vault addresses and signed epoch roots make misbehaviour detectable, not preventable). Treat eCash like cash in your pocket: configure per-federation soft balance caps, spread balances across federations, and melt long-term savings back to your own L1 wallet or <a href="multisig.html"><code>xsl2:</code> multisig vault</a>.</p>
</div>

<h2>Wallet &amp; app integration guide</h2>

<p>Applications (<code>scruple-gui</code>, mobile wallets, <code>scruple-pay</code> HTTP 402 gateways, browser extensions, and third-party services) can integrate Scruple eCash via four paths:</p>

<div class="grid">
  <div class="card">
    <span class="tag">Recommended &middot; Rust</span>
    <h4>Path A: Rust SDK (<code>scruple-cash-wallet</code>)</h4>
    <p>Embed directly in Rust apps (CLI, desktop, servers) or expose via FFI/JNI. Handles SIP-0002 HD derivation, SIP-0003 sub-seeds, prepared receive secrets, encrypted persistence, failover, ML-DSA-65, 1,024-leaf subtrees, STARK proving, melts, and HTLC swaps.</p>
  </div>
  <div class="card">
    <span class="tag">Android &amp; JVM</span>
    <h4>Path B: Kotlin SDK (<code>money.scruple</code>)</h4>
    <p>Idiomatic Kotlin coroutines + <code>StateFlow</code> UniFFI bindings (<code>scruple-cash-core</code> &amp; <code>scruple-cash-android</code> AAR) with Android Keystore AES-256-GCM encryption, SIP-0003 sub-seeds, and isolated <code>ScruplePreparedReceiver</code>.</p>
  </div>
  <div class="card">
    <span class="tag">Web &amp; Node.js</span>
    <h4>Path C: TypeScript SDK (<code>@scruple/sdk</code>)</h4>
    <p>Universal TypeScript + Rust&rarr;WASM SDK (<a href="https://github.com/scruple-money/scruple-ts-sdk" target="_blank" rel="noopener noreferrer"><code>scruple-ts-sdk</code></a>) unifying L1 + SIP-0002 eCash, SIP-0003 sub-seeds, and <code>PreparedReceiveVault</code> across Node.js, browsers, and extensions.</p>
  </div>
  <div class="card">
    <span class="tag">Custom / Services</span>
    <h4>Path D: Direct HTTP/JSON API (<code>scruple-mint-api</code>)</h4>
    <p>Call guardian <code>/v1/*</code> HTTPS endpoints directly from any language while pairing with <code>scruple-cash-core</code> + <code>scruple-cash-zk</code> (native or WASM) for commitments, nullifiers, <code>scashA...</code> encoding, ML-DSA-65 checks, and STARK proofs.</p>
  </div>
</div>

<h3>Path A: Embedding the Rust SDK</h3>

<p>Add the workspace crates to your <code>Cargo.toml</code>:</p>

<pre><code class="language-bash">[dependencies]
scruple-cash-core = { git = "https://github.com/scruple-money/scruple-mint" }
scruple-cash-zk = { git = "https://github.com/scruple-money/scruple-mint" }
scruple-cash-wallet = { git = "https://github.com/scruple-money/scruple-mint" }
tokio = { version = "1", features = ["rt-multi-thread", "macros"] }</code></pre>

<h4>Initialize, join, deposit, send, receive, and melt</h4>

<pre><code class="language-rust">use std::time::Duration;
use scruple_cash_core::{MeltSpeed, MeltState, Network};
use scruple_cash_wallet::Wallet;

// 1. Initialize an encrypted 24-word BIP-39 wallet with a 100 XSL per-federation soft cap
let (mut wallet, mnemonic_24) = Wallet::init(
    "./testnet-wallet",
    Network::Testnet,
    Some("wallet-passphrase".into()),
    Some(10_000_000_000),
)?;

// Or reopen an existing wallet later (enforces active Network match)
// let mut wallet = Wallet::open("./testnet-wallet", Network::Testnet, Some("wallet-passphrase".into()))?;

// 2. Join a federation (verifies 3M &gt; 2N, federation_id, ML-DSA-65 root sigs; merges all N guardian URLs)
let info = wallet.join_federation(
    &["https://g1.testnet.example.com".to_string()],
    Some(5_000_000_000), // 50 XSL soft cap for this federation
).await?;
let fed_id = info.federation_id;

// 3. Deposit L1 XSL -&gt; eCash (zero STARK required)
let quote = wallet.mint_quote(&amp;fed_id, 200_000).await?;
println!("Pay {} grains on L1 to {}", quote.amount_grains, quote.address);
let (minted_note, _resp) = wallet.mint_wait(
    &amp;fed_id, &amp;quote.quote_id, Duration::from_secs(5), Duration::from_secs(1800),
).await?;

// 4. Send a portable scashA... bearer note (derives outgoing secret via scruple-ecash-send-secret-v1,
//    attaches encrypted hints for change + outgoing note, proves STARK /v1/swap, and saves to Outbox)
let send_res = wallet.send(&amp;fed_id, 50_000, "order-1042").await?;
let token_for_recipient = send_res.token;

// 4b. Inspect the encrypted Sent Token Outbox, quorum-check claim status, reclaim, or dismiss terminal entries
let outbox = wallet.sent_tokens(Some(&amp;fed_id));
let _changed = wallet.sync_sent_token_states(&amp;fed_id).await?;
// If still Unclaimed and you want to cancel/reclaim to spendable balance:
// let (reclaimed_note, _swap) = wallet.reclaim_sent_token(&amp;send_res.sent_id).await?;
// Terminal records (ClaimedByRecipient / ReclaimedBySelf) can be dismissed; Unclaimed records are protected:
// wallet.dismiss_sent_token(&amp;send_res.sent_id)?;

// 5. Receive &amp; immediately swap-on-receipt into a fresh receiver-HD note
let (received_note, _swap) = wallet.receive(&amp;token_for_recipient).await?;

// 6. Melt eCash back to a Bech32m L1 address (Path A clean un-spend on timeout: use_refund_note = false)
let sub = wallet.melt(&amp;fed_id, "txsl1p...", 50_000, MeltSpeed::Batched, false).await?;
let status = wallet.poll_melt(&amp;fed_id, &amp;sub.quote.quote_id).await?;
match status.state {
    MeltState::Confirmed =&gt; println!("Settled on L1: {:?}", status.l1_txid.map(hex::encode)),
    MeltState::Refunded  =&gt; println!("Safely refunded with zero lost funds"),
    _ =&gt; { /* keep polling */ }
}

// 7. Migrate notes automatically whenever info.trees.retired_trees is non-empty
let migrated = wallet.migrate_retired_notes(&amp;fed_id).await?;

// 8. Deterministic 24-word seed restore across federations (padded, shuffled, split across guardians)
//    Restores unspent balance AND places unclaimed outgoing bearer sends into the Sent Token Outbox!
let (restored, summaries) = Wallet::restore_from_mnemonic(
    "./restored-wallet", Network::Testnet, &amp;mnemonic_24,
    Some("wallet-passphrase".into()),
    &amp;["https://g1.testnet.example.com".to_string()],
    Some(200), // gap limit
).await?;
println!(
    "Restored {} grains spendable + {} unclaimed sent token(s) ({} grains in Outbox)",
    summaries[0].restored_balance_grains,
    summaries[0].unclaimed_sent_tokens_restored,
    summaries[0].unclaimed_sent_grains,
);</code></pre>

<h4>Programmatic cross-federation HTLC swap</h4>

<pre><code class="language-rust">use scruple_cash_wallet::cross_fed_htlc_swap;

// Turnkey orchestrator across Alice (Fed A), Router (Fed A &amp; B), and Bob (Fed B):
let swap_result = cross_fed_htlc_swap(
    &amp;mut alice, &amp;mut router, &amp;mut bob,
    &amp;fed_a_id, &amp;fed_b_id,
    20_000, // Bob invoice amount on Fed B
    500,    // Routing fee on Fed A
    600,    // Fed A locktime offset (MUST exceed Fed B locktime)
    180,    // Fed B locktime offset
).await?;</code></pre>

<h3>Rust SDK: SIP-0003 sub-seeds &amp; prepared receive</h3>

<pre><code class="language-rust">use scruple_cash_core::Network;
use scruple_cash_wallet::{PreparedReceiveStore, SubSeedSlotStatus, Wallet};

// --- SIP-0003: restored/imported primary wallets gate provisioning until confirmed ---
if !primary.is_subseed_allocation_confirmed() {
    primary.confirm_next_subseed_index(1)?; // or max_known_slot + 1
}
let (slot_idx, xslsub_token) = primary.provision_next_sub_seed(Some("agent-1".into()))?;
// Explicit `derive_sub_seed_token(&amp;mut self, 1)` records Active metadata, advances
// next_subseed_index monotonically, and refuses Retired/Compromised slots.
let mut sub_wallet = Wallet::from_sub_seed(
    "./agent-1-wallet", Network::Testnet, xslsub_token.as_str(),
    Some("agent-passphrase".into()), Some(1_000_000_000),
)?;
// Monotonic status (Active -&gt; Retired -&gt; Compromised; Compromised is permanent;
// Wallet::restore_sub_seed_from_mnemonic still sweeps any slot &gt;= 1):
primary.set_sub_seed_status(slot_idx, SubSeedSlotStatus::Compromised, Some("rotated".into()))?;

// --- SIP-0002 &sect;3.6: prepare while unlocked, receive while locked, import on unlock ---
let bundle = primary.prepare_receive_secrets(&amp;fed_id, 8)?; // 1..=32 refillable pool
let mut receiver = PreparedReceiveStore::open_or_create(
    "./prepared-store", Network::Testnet, Some("non-biometric-passphrase".into()),
)?;
receiver.store_bundle(bundle)?;

// While locked: pre-checks padded quorum /v1/checkstate (spent tokens don't burn a slot)
// and persists the incoming token in the pre-swap WAL. recover_pending() replays across restarts,
// reconciles 409/410 via padded /v1/restore (recovering committed outputs), and clears dead WALs
// spent by others while keeping consumed_counters; abandon_pending(key, force) drops verified-dead entries:
let receipt = receiver.receive(&amp;incoming_scasha_token).await?;
let summary = receiver.recover_pending().await?; // summary.abandoned_keys lists cleared dead WALs
// Or inspect / abandon: for key in receiver.pending_receive_keys() { receiver.abandon_pending(&amp;key, false).await?; }

// On unlock (async): re-derives secret_i &amp; expected_request_id, verifies ML-DSA-65 + Merkle,
// and requires quorum padded /v1/checkstate before mutating matching Unclaimed outbox entries:
let pending = receiver.pending_receipts();
let _imported = primary.import_prepared_receives(&amp;pending).await?; // or import_prepared_receive(&amp;receipt).await
let ack_ids: Vec&lt;String&gt; = pending.iter().map(|r| r.id.clone()).collect();
receiver.acknowledge_imported(&amp;ack_ids)?;
receiver.store_bundle(primary.prepare_receive_secrets(&amp;fed_id, 8)?)?;</code></pre>

<h3>Path B: Kotlin &amp; Android SDK (<code>scruple-cash-core</code> / <code>scruple-cash-android</code>)</h3>

<p>The Kotlin SDK in <code>sdk/kotlin/</code> of <a href="https://github.com/scruple-money/scruple-mint" target="_blank" rel="noopener noreferrer"><code>scruple-money/scruple-mint</code></a> wraps the pure-Rust engine via UniFFI with coroutines, live <code>StateFlow&lt;WalletSnapshot&gt;</code>, exact <code>Grains</code> units, sealed <code>ScrupleError</code> types, and Android Keystore AES-256-GCM encryption (<code>ScrupleAndroidWallet</code>):</p>

<pre><code class="language-kotlin">import money.scruple.ecash.*
import money.scruple.ecash.android.ScrupleAndroidWallet

// 1. SIP-0003: confirm starting slot index on restored/imported primary wallets first:
if (!primaryWallet.isSubSeedAllocationConfirmed()) {
    primaryWallet.confirmNextSubSeedIndex(1L) // or maxKnownSlot + 1
}
// deriveSubSeedToken(1L) also records ACTIVE metadata, advances next_subseed_index, and refuses
// RETIRED/COMPROMISED slots (setSubSeedStatus is strictly monotonic; COMPROMISED is permanent):
val slot = primaryWallet.provisionNextSubSeed(label = "tablet")
val info = ScrupleSubSeed.inspect(slot.token) // validates checksum/version without exposing raw seed
val subWallet = ScrupleAndroidWallet.fromSubSeed(context, ScrupleNetwork.TESTNET, slot.token, "tablet")
// Recovery: ScrupleWallet.restoreFromSubSeed(...) / ScrupleAndroidWallet.restoreSubSeedFromMnemonic(...)

// 2. SIP-0002 &sect;3.6 Prepared Receive Secrets (isolated directory + non-biometric Keystore key):
val receiver: ScruplePreparedReceiver = ScrupleAndroidWallet.openPreparedReceiver(
    context, ScrupleNetwork.TESTNET,
)
receiver.storeBundle(primaryWallet.prepareReceiveSecrets(targetCount = 8))

// While locked: pre-checks quorum /v1/checkstate (spent tokens don't burn a slot), persists token
// in pre-swap WAL (restart recovery &amp; dead-WAL cleanup: receiver.recoverPending() -&gt; abandonedKeys;
// manual cleanup: receiver.pendingReceiveKeys() / receiver.abandonPending(pendingKey, force = false)),
// and swaps plain bearer scashA.... Throws ScrupleError.UnlockRequired (LOCKED_TOKEN, TREE_ROTATED,
// POOL_EXHAUSTED) when unlock is required.
val receipt = receiver.receive(incomingToken)

// On unlock: verifies secret, expected_request_id, ML-DSA-65 + Merkle &amp; quorum /v1/checkstate outbox:
primaryWallet.importFromPreparedReceiver(receiver)
receiver.storeBundle(primaryWallet.prepareReceiveSecrets(targetCount = 8))</code></pre>

<h3>Path C: TypeScript &amp; WASM SDK (<code>@scruple/sdk</code>)</h3>

<p>For web apps, browser extensions, and Node.js services, <a href="https://github.com/scruple-money/scruple-ts-sdk" target="_blank" rel="noopener noreferrer"><code>scruple-money/scruple-ts-sdk</code></a> (<code>@scruple/sdk</code>) compiles Scruple's Rust cryptography (SQIsign, BLAKE3, Winterfell FRI STARKs, ML-DSA-65) to WebAssembly and exposes unified L1 + SIP-0002 wallets, SIP-0003 sub-seeds, and prepared receive secrets:</p>

<pre><code class="language-ts">import {
  EcashWallet,
  OnChainWallet,
  PreparedReceiveVault,
  ScrupleWallet,
  decodeSubSeedToken,
  deriveSubSeed,
  encodeSubSeedToken,
  preparedWalKey,
  receiveWithPrepared,
  validateSubSeedToken,
} from '@scruple/sdk';

// 1. SIP-0003: derive, validate, and open isolated L1 / eCash / unified sub-seed wallets
const subSeedHex = await deriveSubSeed(masterSeedHex, 1); // rejects index 0
const token = await encodeSubSeedToken(1, subSeedHex);    // 105-char xslsubA...
const ok = await validateSubSeedToken(token);
const decoded = await decodeSubSeedToken(token);
const subWallet = await ScrupleWallet.fromSubSeed(token, { network: 'testnet', provider, storage });
// Also: OnChainWallet.fromSubSeed(...), EcashWallet.fromSubSeed(...), primary.deriveSubSeedToken(1)

// 2. SIP-0002 &sect;3.6 Prepared Receive Secrets (MAX_PREPARED_RECEIVE_SECRETS = 32; in-process mutex per
//    StorageAdapter+key; pre-swap WAL stores full tokenStr for restart self-recovery and redacts
//    tokenStr in toString()/logs/summaries):
const bundle = await primary.prepareReceiveSecrets(federationId, 8);
const vault = new PreparedReceiveVault(bundle, { storage: lockedStorage });
const receipt = await vault.receive(incomingToken); // or receiveWithPrepared(incomingToken, bundle)
const recovered = await vault.recoverPending();     // self-recovers pending WAL entries across restarts
// Or abandon a verified-dead WAL entry (checks quorum /v1/checkstate + /v1/restore unless { force: true }):
// await vault.abandonPending(preparedWalKey(federationId, inTreeId, nf0Hex));

// On unlock: re-derives expectedRequestId and never marks existing local notes SPENT from
// unauthenticated inputNullifiers without quorum padded /v1/checkstate; if offline/unreachable
// (or { verifyOnline: false }), still credits the verified note and leaves matching local notes
// UNSPENT for later EcashWallet.recoverPending(federationId) / ScrupleWallet.syncAll() reconciliation:
await primary.importPreparedReceive(receipt);
await vault.updateBundle(await primary.prepareReceiveSecrets(federationId, 8));</code></pre>

<h3>Path D: Direct HTTP/JSON API (<code>scruple-mint-api</code>)</h3>

<p>All endpoints accept and return JSON with a default body cap of <code>256 KiB</code> (<code>262,144</code> bytes). Per-IP rate-limit classes default to <code>Quote</code> (burst 20, 5/s), <code>SwapOrMelt</code> (burst 15, 5/s), and <code>RestoreOrCheck</code> (burst 30, 10/s).</p>

<table>
<thead><tr><th>Method &amp; path</th><th>Rate class</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>GET /health</code></td><td>None</td><td>Liveness probe (<code>{"status":"ok"}</code>).</td></tr>
<tr><td><code>GET /v1/info</code></td><td>None</td><td>Network, <code>federation_id</code>, <code>3M &gt; 2N</code> custody &amp; guardian keys, active/retired trees, fees, limits, L1 policy.</td></tr>
<tr><td><code>GET /v1/merkle/root/{tree_id}</code></td><td>None</td><td>M-of-N ML-DSA-65 attested root and BFT <code>epoch_timestamp</code> (<code>410 Gone</code> if pruned).</td></tr>
<tr><td><code>GET /v1/merkle/subtree/{tree_id}/{bucket}</code></td><td>None</td><td><strong>Normative privacy sync:</strong> 1,024-leaf bucket (<code>bucket = leaf_index / 1024</code>) + 18 upper siblings + guardian sigs.</td></tr>
<tr><td><code>POST /v1/mint/quote/xsl</code></td><td><code>Quote</code></td><td>Create L1 <code>xsl2:</code> deposit quote (<code>{"amount_grains": ...}</code>). Returns <code>503</code> if migrating.</td></tr>
<tr><td><code>GET /v1/mint/quote/xsl/{quote_id}</code></td><td>None</td><td>Poll deposit state (<code>UNPAID</code>, <code>SEEN_MEMPOOL</code>, <code>PAID</code>, <code>ISSUED</code>, <code>EXPIRED</code>, <code>DOUBLE_SPEND_DETECTED</code>).</td></tr>
<tr><td><code>POST /v1/mint/xsl</code></td><td><code>Quote</code></td><td>Issue notes for a <code>PAID</code> quote (zero STARK; idempotent on identical retry; <code>402</code> if not yet <code>PAID</code>).</td></tr>
<tr><td><code>POST /v1/swap</code></td><td><code>SwapOrMelt</code></td><td>Off-lock STARK pre-verify (&le; 64 KB proof cap), spend nullifiers, issue new commitments (idempotent on <code>request_id</code> / <code>nullifiers[0]</code>).</td></tr>
<tr><td><code>POST /v1/melt/quote/xsl</code></td><td><code>Quote</code></td><td>Validate Bech32m address &amp; <code>amount_grains &ge; 5000</code>, quote L1 fee reserve (<code>speed: "batched" | "immediate"</code>).</td></tr>
<tr><td><code>POST /v1/melt/xsl</code></td><td><code>SwapOrMelt</code></td><td>Submit STARK melt proof; locks nullifiers as <code>PENDING</code> (never immediately <code>SPENT</code>).</td></tr>
<tr><td><code>GET /v1/melt/quote/xsl/{quote_id}</code></td><td>None</td><td>Poll melt settlement (<code>PENDING</code>, <code>AWAITING_REFILL</code>, <code>BROADCAST</code>, <code>CONFIRMED</code>, <code>REFUNDED</code>) + <code>l1_txid</code> and leaf indices.</td></tr>
<tr><td><code>POST /v1/checkstate</code></td><td><code>RestoreOrCheck</code></td><td>Check up to <code>1,024</code> nullifiers (returns <code>UNSPENT</code> / <code>SPENT</code> / <code>PENDING</code> / <code>PRUNED</code>).</td></tr>
<tr><td><code>POST /v1/restore</code></td><td><code>RestoreOrCheck</code></td><td>Fetch encrypted 68-byte v2 (or legacy 56-byte) recovery hints for up to <code>256</code> 16-byte <code>hint_tags</code>.</td></tr>
<tr><td><code>GET /v1/reserves</code></td><td>None</td><td>Public vault reserve accounting view.</td></tr>
</tbody>
</table>

<h4>Key wire payloads (<code>POST /v1/swap</code> &amp; <code>POST /v1/melt/xsl</code>)</h4>

<pre><code class="language-json">// POST /v1/swap (also supports cross-tree migration via in_tree_id -&gt; out_tree_id)
{
  "request_id": "swap_send_0123456789abcdef01234567",
  "in_tree_id": 0,
  "out_tree_id": 0,
  "anchor_root": "&lt;64-hex attested root&gt;",
  "nullifiers": ["&lt;64-hex cm-bound nullifier&gt;"],
  "out_commitments": ["&lt;64-hex change cm&gt;", "&lt;64-hex recipient cm&gt;"],
  "in_lock_hashes": ["0000000000000000000000000000000000000000000000000000000000000000"],
  "fee": 1,
  "bind_digest": "&lt;64-hex&gt;",
  "stark_proof_b64": "&lt;base64 Winterfell FRI STARK &lt;= 65,536 raw bytes&gt;",
  "lock_witnesses": [],
  "recovery_hints": [
    { "tag": "&lt;32-hex change hint tag&gt;", "ciphertext": "&lt;136-hex v2 ChaCha20-Poly1305&gt;" },
    { "tag": "&lt;32-hex send hint tag&gt;",   "ciphertext": "&lt;136-hex v2 ChaCha20-Poly1305&gt;" }
  ]
}</code></pre>

<p><code>recovery_hints</code> aligns 1-to-1 with <code>out_commitments</code> (index <code>0</code> if an exact send has no change; index <code>0</code> change + index <code>1</code> outgoing send if <code>change &gt; 0</code>) with zero federation server changes, making 2-output payment swaps carry 2 opaque hints just like self-splits. Seed-derived secrets and payload-bound encrypted recovery hints follow a deterministic BLAKE3 schedule per <code>(federation_id, tree_id)</code> with independent monotonic <code>counter</code> (owned notes) and <code>send_counter</code> (outgoing sends):</p>

<pre><code class="language-text">secret_i      = BLAKE3("scruple-ecash-secret-v1"      || master_seed_64 || fed_id_32 || u32_le(tree_id) || u32_le(counter))
send_secret_i = BLAKE3("scruple-ecash-send-secret-v1" || master_seed_64 || fed_id_32 || u32_le(tree_id) || u32_le(send_counter))
hint_key_i    = BLAKE3("scruple-ecash-hint-v1"        || 0x01 || secret)
hint_tag_i    = BLAKE3("scruple-ecash-hint-v1"        || 0x02 || secret)[0..16]
hint_nonce_i  = BLAKE3("scruple-ecash-hint-v1"        || 0x03 || secret || u64_le(amount) || lock_hash_32)[0..12]
// Plaintext: u64_le(amount) || lock_hash_32 (40 B)
// Ciphertext (v2): hint_nonce_i (12 B) || ChaCha20Poly1305(hint_key_i, hint_nonce_i, plaintext) -&gt; 68 B (136 hex; legacy 56 B fallback)</code></pre>

<h4>Structured error codes &amp; idempotency</h4>

<p>Every gateway error returns <code>{"code": 1001, "detail": "..."}</code>:</p>

<table>
<thead><tr><th>HTTP</th><th>Code</th><th>Constant</th><th>Wallet action</th></tr></thead>
<tbody>
<tr><td><code>400</code></td><td><code>1000</code>&ndash;<code>1006</code></td><td><code>INVALID_REQUEST</code>, <code>STARK_VERIFICATION_FAILED</code>, <code>PROOF_TOO_LARGE</code>, <code>LOCK_VERIFICATION_FAILED</code>, <code>QUOTE_EXPIRED</code>, <code>INVALID_ANCHOR_ROOT</code></td><td>Fix payload/lock, request fresh quote (<code>1005</code>), or refresh subtree &amp; re-prove if anchor rolled past the 4,096-root window (<code>1006</code>).</td></tr>
<tr><td><code>402</code></td><td><code>2001</code></td><td><code>PAYMENT_REQUIRED</code></td><td>L1 deposit quote is not yet <code>PAID</code>; wait for confirmations and retry <code>/v1/mint/xsl</code>.</td></tr>
<tr><td><code>404</code></td><td><code>3001</code></td><td><code>NOT_FOUND</code></td><td>Unknown <code>quote_id</code>, <code>tree_id</code>, or <code>leaf_index</code>.</td></tr>
<tr><td><code>409</code></td><td><code>4001</code>&ndash;<code>4003</code></td><td><code>CONFLICT</code>, <code>NULLIFIER_ALREADY_SPENT</code>, <code>NULLIFIER_PENDING</code></td><td>Idempotency parameter mismatch (<code>4001</code>), double-spend (<code>4002</code>), or note locked in an in-flight melt (<code>4003</code>).</td></tr>
<tr><td><code>410</code></td><td><code>4010</code></td><td><code>TREE_PRUNED</code></td><td>Referenced retired tree passed <code>sunset_unix</code>.</td></tr>
<tr><td><code>429</code></td><td><code>4290</code></td><td><code>RATE_LIMITED</code></td><td>Back off or fail over to another guardian gateway.</td></tr>
<tr><td><code>500</code> / <code>503</code></td><td><code>5000</code>&ndash;<code>5004</code></td><td><code>INTERNAL_ERROR</code>, <code>FEDERATION_MIGRATING</code>, <code>INSUFFICIENT_HOT_LIQUIDITY</code>, <code>CIRCUIT_BREAKER_TRIPPED</code></td><td>Retry idempotently against another guardian, wait for Cold&rarr;Hot refill, or migrate notes off a migrating federation.</td></tr>
</tbody>
</table>

<p>All mutating routes (<code>/v1/mint/xsl</code>, <code>/v1/swap</code>, <code>/v1/melt/xsl</code>) are <strong>idempotent</strong> on identical retry (returning the cached <code>200 OK</code> response if an HTTP connection drops mid-flight), while altered parameters for the same <code>request_id</code> or <code>quote_id</code> return <code>409 Conflict</code>.</p>

<h3>Wallet security &amp; privacy checklist</h3>

<p>Before shipping any eCash wallet or payment integration, verify every invariant below:</p>

<ul>
  <li><strong>Mandatory swap-on-receipt:</strong> Immediately swap every incoming <code>scashA...</code> bearer token into a receiver-HD-derived note with an encrypted recovery hint; clearly warn users if an offline token is un-swapped.</li>
  <li><strong>Persist before broadcast, atomic Outbox &amp; separate monotonic HD counters:</strong> Durably persist both owned <code>counter</code> and independent outgoing <code>send_counter</code> allocations alongside write-ahead records (<code>PendingSendRecord</code>, <code>PendingReceiveRecord</code>, etc.) <em>before</em> calling <code>/v1/mint/xsl</code>, <code>/v1/swap</code>, or <code>/v1/melt/xsl</code>. On send completion, encode the token and atomically persist <code>SentTokenRecord</code> in the same atomic save that marks inputs <code>Spent</code> and clears <code>PendingSendRecord</code>. After seed restore, <strong>never reset either counter to <code>0</code></strong>&mdash;advance each independently to <code>max(existing_next, max_discovered + 1 + 16)</code>.</li>
  <li><strong>Outgoing sent-token recovery &amp; Outbox isolation:</strong> Derive outgoing secrets via <code>scruple-ecash-send-secret-v1</code> (unless using an explicit &sect;3.7 context-bound secret) and attach 1-to-1 aligned encrypted <code>recovery_hints</code>. On BIP-39 restore, place recovered unspent bearer sends (<code>lock_hash == [0; 32]</code>) strictly into an <strong>Unclaimed Sent Token Outbox</strong> (<strong>never</strong> auto-crediting them to spendable balance), still advance <code>send_counter</code> on locked outgoing notes without bearer reconstruction, and refuse accidental dismissal of <code>Unclaimed</code> records.</li>
  <li><strong>Strict BFT quorum &amp; ML-DSA-65 verification:</strong> Reject any federated mint violating <code>3M &gt; 2N</code>, verify <code>compute_federation_id</code> and <code>info.network == active_network</code>, and verify <code>&ge; M</code> distinct ML-DSA-65 guardian signatures on every root, mint, and swap response.</li>
  <li><strong>1,024-leaf privacy subtree sync:</strong> Refresh Merkle paths via <code>GET /v1/merkle/subtree/{tree_id}/{leaf_index / 1024}</code> (checking <code>anchor_root</code> against an attested root). Avoid querying single-leaf <code>/v1/merkle/path/{tree_id}/{leaf_index}</code> right before spending from the same IP.</li>
  <li><strong>Padded, shuffled, split queries:</strong> Pad <code>/v1/checkstate</code> batches with random 32-byte decoys to min <code>32</code> and multiples of <code>32</code>; pad <code>/v1/restore</code> batches with random 16-byte decoys to multiples of <code>64</code>; shuffle and distribute batches across all <code>N</code> guardians.</li>
  <li><strong>Per-federation caps, failover &amp; migration:</strong> Enforce configurable soft balance caps, store all <code>N</code> guardian URLs for failover, and monitor <code>status == "MIGRATING"</code> and <code>retired_trees[].sunset_unix</code> to migrate notes automatically.</li>
  <li><strong>Client-side L1 validation:</strong> Verify Bech32m checksums, network HRPs (<code>dxsl</code>/<code>txsl</code>/<code>xsl</code>), and <code>amount_grains &ge; 5,000</code> before requesting melt quotes or generating STARK proofs.</li>
  <li><strong>Multi-device &amp; agent isolation (SIP-0003):</strong> Never run two live eCash wallets concurrently from one raw 24-word mnemonic. Provision a one-way <code>xslsubA...</code> sub-seed (<code>subseed_index &gt;= 1</code>) exclusively from the primary wallet, gate sequential allocation on restored/imported primary wallets until confirming the starting slot index (<code>confirm_next_subseed_index</code> / <code>confirmNextSubSeedIndex</code> / <code>confirm-subseed-index</code>), record explicit-index exports while advancing <code>next_subseed_index</code> monotonically, enforce non-reactivable <code>RETIRED</code>/permanent <code>COMPROMISED</code> statuses, refuse nested sub-seed derivation on sub-wallets, never persist master mnemonics on secondary/agent runtimes, and ask restore-vs-extra-device on 24-word mnemonic import.</li>
  <li><strong>Prepared receive secrets boundary (SIP-0002 &sect;3.6 / &sect;8.6):</strong> When supporting seedless bearer receive while locked, keep <code>PreparedReceiveStore</code> / <code>ScruplePreparedReceiver</code> / <code>PreparedReceiveVault</code> in a separate directory or storage namespace, cap unused reservations at <code>&lt;= 32</code> (<code>MAX_PREPARED_RECEIVE_SECRETS</code>), enforce plain-bearer-only, pinned-federation (no untrusted auto-join), spent-token quorum <code>/v1/checkstate</code> pre-checks before burning a slot, single-use pre-swap WAL storing the full incoming token for restart self-recovery (redacted in <code>toString()</code>/logs/summaries) with <code>/v1/restore</code>-checked dead-WAL cleanup and safe abandonment retaining consumed counters (<code>recover_pending</code> / <code>abandon_pending</code> / <code>pending_receive_keys</code> in Rust; <code>recoverPending</code> / <code>abandonPending</code> / <code>pendingReceiveKeys</code> in Kotlin; <code>PreparedReceiveVault.recoverPending</code> / <code>abandonPending</code> in TypeScript), and verified import (re-deriving <code>secret_i</code> and <code>expected_request_id</code>, never mutating existing local notes or Sent Token Outbox entries from unauthenticated <code>receipt.input_nullifiers</code> without quorum padded <code>/v1/checkstate</code> confirmation, and still crediting the verified note offline while leaving matching local notes/outbox entries untouched for later reconciliation via <code>EcashWallet.recoverPending</code> / <code>ScrupleWallet.syncAll</code> in TS), and clearly disclose that a prepared <code>secret_i</code> remains the received note's bearer spend secret even after verified import until spent or rotated.</li>
</ul>

<p>For full Rust, Kotlin, and TypeScript SDK details, see <code>docs/WALLET_INTEGRATION.md</code> and <code>sdk/kotlin/README.md</code> in <a href="https://github.com/scruple-money/scruple-mint" target="_blank" rel="noopener noreferrer"><code>scruple-money/scruple-mint</code></a> and <a href="https://github.com/scruple-money/scruple-ts-sdk" target="_blank" rel="noopener noreferrer"><code>scruple-money/scruple-ts-sdk</code></a>.</p>

<h2>Under the hood (cryptographic summary)</h2>

<table>
<thead><tr><th>Component</th><th>Mechanism</th><th>Key properties</th></tr></thead>
<tbody>
<tr><td>L1 custody</td><td>SQIsign Round-3 Level 1 <code>xsl2:</code> M-of-N vaults (<code>N &le; 15</code>)</td><td>Tiered Cold Reserve (~90&ndash;95%, air-gapped <code>xslms1:p:</code> QR refills) + capped, rate-limited Hot Payout Pool (~5&ndash;10%) with <code>IsolatedHotSigner</code> circuit breaker.</td></tr>
<tr><td>BFT quorum</td><td>NIST FIPS-204 ML-DSA-65 + <code>3M &gt; 2N</code></td><td>Sub-millisecond M-of-N epoch root attestations, monotonic BFT <code>epoch_timestamp</code>, and quorum-intersection safety against up to <code>f</code> Byzantine guardians.</td></tr>
<tr><td>Privacy proofs</td><td>Winterfell FRI STARK (<code>suite_id = 0x01</code>)</td><td>Full in-circuit BLAKE3 AIR over depth-28 trees (<code>2<sup>28</sup></code> notes/tree, 75% auto-rotation): ~1.3&ndash;4.7 s prove, ~1.5&ndash;2.6 ms verify, &le; 64 KB proofs, &ge; 100-bit security.</td></tr>
<tr><td>Bearer format</td><td><code>scashA...</code> + 4-byte BLAKE3 checksum</td><td>Canonical LEB128 varints, unpadded base64url, ~115&ndash;135 chars per single-note payment token.</td></tr>
</tbody>
</table>

<h2>Running a mint (operators)</h2>

<p>Most users and wallet developers interact with existing federations rather than operating their own. If you are testing locally on <code>devnet</code> or helping run a multi-guardian <code>testnet</code> federation, <code>scruple-mint</code> ships both a single-node dev mode and a <code>v0.2</code> multi-server distributed BFT mode:</p>

<h3>Local single-node devnet mint (for wallet development)</h3>

<pre><code class="language-bash">cargo build --release --bin scruple-mint

# 1. Initialize a 1-of-1 devnet mint
./target/release/scruple-mint \
  --network devnet --mode single \
  --data-dir ./devnet-mint --bind 127.0.0.1:3338 \
  init-federation

# 2. Serve HTTP gateway against a local devnet node
./target/release/scruple-mint \
  --network devnet --data-dir ./devnet-mint \
  --rpc-url http://127.0.0.1:18332 \
  --rpc-cookie ~/.scruple/devnet/.cookie \
  --bind 127.0.0.1:3338 \
  serve</code></pre>

<h3>Multi-server distributed BFT federations (<code>v0.2</code>)</h3>

<p>For 4&ndash;13 independent testnet guardian operators (<code>3-of-4</code>, <code>5-of-7</code>, <code>7-of-10</code>, or <code>9-of-13</code> enforcing <code>3M &gt; 2N</code>), each server connects to its own local Scruple node, holds only its own Hot SQIsign + ML-DSA-65 key (zero Cold seeds online), runs 2-phase ML-DSA-65 BFT consensus over a private WireGuard/Tailscale <code>--peer-bind</code> mesh, and serves clients over HTTPS behind Cloudflare Tunnel, Caddy, Nginx (TLS 1.3 / <code>X25519MLKEM768</code>), or Tor (with <code>--trust-forwarded-for</code> behind a trusted reverse proxy). Follow <code>docs/MULTI_SERVER_FEDERATION.md</code> in <a href="https://github.com/scruple-money/scruple-mint" target="_blank" rel="noopener noreferrer"><code>scruple-money/scruple-mint</code></a> for the full <code>init-guardian</code> &rarr; <code>assemble-federation</code> &rarr; <code>serve</code> ceremony.</p>
"""
