TITLE = "Security"
DESCRIPTION = "Scruple threat model and operational hardening: RPC exposure, cookie handling, wallet encryption and backups, lockfiles, pruning, peer privacy, multisig signing, and alpha-risk guidance."
LEAD = "A practical threat model and hardening checklist for nodes, wallets, miners, and multisig cosigners."

CONTENT = r"""
<div class="callout danger">
  <span class="callout-title">Alpha software</span>
  <p>Scruple is mainnet-candidate software. Treat it as alpha: review the code, run the test suite, start with small amounts, and never commit funds you cannot afford to lose. This page describes the current implementation, not a guarantee of safety.</p>
</div>

<h2>Threat model at a glance</h2>

<table>
<thead><tr><th>Asset</th><th>Primary threats</th><th>Main controls</th></tr></thead>
<tbody>
<tr><td>24-word recovery phrase</td><td>Theft, loss, accidental disclosure, cloud or screenshot copies, concurrent multi-device reuse</td><td>Offline paper or metal backup, split from passphrase, regular restore tests, SIP-0003 <code>xslsubA...</code> sub-seeds for extra devices/agents</td></tr>
<tr><td>SIP-0003 sub-seed (<code>xslsubA...</code>)</td><td>Hot server, agent, or secondary-device compromise</td><td>One-way BLAKE3 isolation (never exposes master seed or siblings), tight soft caps, sweep-and-retire (<code>COMPROMISED</code>) playbook</td></tr>
<tr><td>Prepared receive secrets (SIP-0002)</td><td>Compromise of unlocked/non-biometric receive store</td><td>Separate directory/Keystore key, <code>&lt;= 32</code> bounded pool, plain-bearer only; note that a prepared secret remains the received note's bearer spend secret until spent or rotated</td></tr>
<tr><td>Wallet file</td><td>Disk theft, malware, concurrent writers, corruption</td><td>Encryption at rest, <code>0600</code> permissions, OS lockfile, atomic writes</td></tr>
<tr><td>Node RPC</td><td>Remote command execution, cookie theft, denial of service</td><td>Localhost bind, firewall, cookie secrecy, TLS reverse proxy if remote</td></tr>
<tr><td>Peer connections</td><td>Eclipse, spoofed heights, malformed frames, traffic analysis</td><td>Subnet diversity, PoW validation, ban scoring, Dandelion++</td></tr>
<tr><td>Mining payouts</td><td>Wrong address, lost keys, pool or node compromise</td><td>Per-block address rotation, wallet-backed payout, encrypted wallet</td></tr>
<tr><td>Multisig vault</td><td>Cosigner compromise, blind signing, key loss</td><td>Threshold design, offline signing, independent transaction verification</td></tr>
<tr><td>Chain data</td><td>Corruption, deep reorg, insufficient prune depth</td><td>Backups where needed, conservative prune depth, multiple nodes</td></tr>
</tbody>
</table>

<h2>RPC hardening</h2>

<p>The JSON-RPC listener is plaintext HTTP with a bearer-style cookie. Anyone who can reach the port and read the cookie can query the node, submit transactions, add peers, and start mining. Treat it as an administrative interface.</p>

<h3>Bind and firewall</h3>

<ul>
  <li>Keep <code>--rpc 127.0.0.1:18332</code> (or the testnet equivalent) on servers and desktops. Do not bind <code>0.0.0.0</code> on an untrusted network.</li>
  <li>If a remote client needs access, terminate TLS in a reverse proxy on the same host and expose only the proxy. Add authentication at the proxy as well; the cookie is not a substitute for network access control.</li>
  <li>Firewall the RPC port even on a LAN. A compromised laptop on the same network should not reach a node's RPC.</li>
  <li>The node warns when RPC is bound to a non-loopback address. Do not ignore that warning.</li>
</ul>

<h3>Protect the cookie</h3>

<ul>
  <li><code>&lt;data-dir&gt;/.cookie</code> is created with mode <code>0600</code> and contains a fresh 32-byte random token on every node start.</li>
  <li>Never commit the cookie, paste it into chat, or include it in screenshots. It rotates on restart, but a leaked live token is valid until then.</li>
  <li>Prefer letting clients read <code>&lt;data-dir&gt;/.cookie</code> over passing a token with <code>--cookie</code>; command-line arguments can appear in shell history and process listings.</li>
  <li>Do not cache the token across restarts. Re-read the file when a request returns <code>401</code>.</li>
  <li>Backups of the data directory should not include the cookie. It is ephemeral and grants live administrative access.</li>
</ul>

<h3>Limit exposure</h3>

<ul>
  <li>Use a dedicated OS user for the node. Do not run it as root.</li>
  <li>Keep the host patched and use full-disk encryption where practical.</li>
  <li>Do not expose the P2P port and the RPC port on the same interface without a firewall rule; P2P is public by design, RPC is not.</li>
  <li>Monitor <code>info</code> for unexpected peers, bans, or mempool growth. A sudden flood of connections can be a denial-of-service attempt.</li>
</ul>

<h2>Wallet secrecy and backups</h2>

<h3>The recovery phrase is the wallet</h3>

<p>A 24-word BIP-39 phrase deterministically regenerates every receive and change key. Anyone with the phrase can spend every coin at every derived index. The wallet file is a convenience, not the ultimate backup.</p>

<ul>
  <li>Write the phrase on paper or metal before receiving or mining coins.</li>
  <li>Store it offline, in a location you control. Do not use cloud notes, email drafts, password managers synced to the cloud, clipboard history, or screenshots.</li>
  <li>Do not store the phrase and the wallet passphrase in the same place. Two factors in one location are one factor.</li>
  <li>Test recovery on a separate machine before you rely on the backup. A backup you have never restored is a hope, not a backup.</li>
  <li>If you suspect disclosure, create a new wallet and sweep the funds. Changing the passphrase does not change the derived keys.</li>
</ul>

<h3>Encryption at rest</h3>

<p>Use <code>--encrypt</code> when creating a wallet, or set <code>SCRUPLE_PASSPHRASE</code> for non-interactive runs. The encrypted envelope uses Argon2id with <code>m=19,456 KiB</code>, <code>t=2</code>, <code>p=1</code>, a 16-byte salt, and ChaCha20-Poly1305 with a 12-byte nonce. Secret material is zeroized on drop.</p>

<ul>
  <li>Argon2id slows guessing, but it cannot rescue a weak passphrase. Use a long, unique passphrase or a diceware-style phrase.</li>
  <li>Avoid <code>--passphrase</code> on the command line: shell history, process listings, and terminal scrollback can capture it. Prefer the interactive prompt or <code>SCRUPLE_PASSPHRASE</code>.</li>
  <li>Encryption protects a stolen disk or backup file. It does not protect against malware running as your user while the wallet is unlocked.</li>
  <li>The wallet file is written atomically with mode <code>0600</code>. Keep it on a filesystem with sensible permissions and backups.</li>
</ul>

<h3>Bring-your-own entropy</h3>

<p>BYOE modes let you mix dice rolls, coin flips, hex, or text into seed generation. By default, 32 bytes of OS randomness are mixed in as well. <code>--no-mix-os-rng</code> requires a strong input: at least 99 dice rolls or 256 coin flips. Weak or biased entropy can silently reduce the search space.</p>

<h3>HD gap limit and rescans</h3>

<p>Receive addresses use even indices and change addresses use odd indices. The default gap limit is 20. A rescan checks both the UTXO set and the ever-seen address index, so spent addresses are still discovered. On a pruned node, the ever-seen index survives pruning, but confirmed history for old blocks may not be reconstructible.</p>

<h2>Lockfiles and concurrent access</h2>

<p>Mutating or signing commands and the GUI take an exclusive OS advisory lock on <code>&lt;wallet&gt;.lock</code> (mode <code>0600</code>). The lock is released automatically on normal exit or crash, so a leftover lock file does not mean the wallet is still open.</p>

<ul>
  <li>If you see <code>wallet file ... is already open in another process</code>, close the GUI or the other CLI process. Do not delete the lock file while a process is running.</li>
  <li>The lock prevents two processes from reusing the same HD index or overwriting each other's changes. It is not a consensus lock and does not protect against copying the wallet file to another machine and using both copies.</li>
  <li>Do not run the same wallet from two machines at once. Index reuse, eCash nullifier/hint collisions, and conflicting spends are still possible across copies. For an extra device, companion app, or headless agent/server daemon, provision a dedicated <a href="wallet.html#sub-seed-wallets-sip-0003">SIP-0003 <code>xslsubA...</code> sub-seed</a> from your primary wallet instead of copying the 24-word mnemonic.</li>
</ul>

<h3>Sub-seed isolation &amp; compromise recovery (SIP-0003)</h3>

<p>Always-online agents, paywall servers, and secondary devices face greater compromise and timing-oracle exposure than an interactive primary wallet. Provision each isolated runtime with its own sequential <code>xslsubA...</code> sub-seed (<code>subseed_index &gt;= 1</code>) from your primary wallet:</p>

<ul>
  <li><strong>Blast-radius containment:</strong> Compromising slot <code>k</code> reveals zero information about <code>master_seed_64</code> or sibling slots <code>j != k</code>. To sweep profits <em>out</em> of an agent's blast radius, melt or send back to an address/wallet owned by your primary seed.</li>
  <li><strong>Allocation guards &amp; monotonic statuses:</strong> Primary wallets restored or imported from an existing 24-word phrase gate sequential provisioning until you explicitly confirm the starting slot index (<code>confirm_next_subseed_index</code> / <code>confirm-subseed-index</code>) so live sub-wallets on other devices never collide. Explicit-index exports record <code>ACTIVE</code> metadata and advance <code>next_subseed_index</code> monotonically; <code>RETIRED</code> and <code>COMPROMISED</code> slots can never be reactivated (<code>COMPROMISED</code> is permanent).</li>
  <li><strong>Compromise playbook:</strong> Stop funding slot <code>k</code> immediately, derive or sweep slot <code>k</code> from your trusted primary wallet (targeted mnemonic sweep works for any slot <code>&gt;= 1</code>, including retired/compromised slots) to move remaining L1 UTXOs and eCash notes back to the primary wallet, permanently mark slot <code>k</code> as <code>COMPROMISED</code>, and provision slot <code>k + 1</code>.</li>
</ul>

<h3>Prepared receive secrets boundary (SIP-0002 &sect;3.6 / &sect;8.6)</h3>

<p>Wallets that gate their 24-word mnemonic or sub-seed behind biometrics can pre-derive a bounded refillable pool (<code>&lt;= 32</code> per <code>(federation_id, tree_id)</code>) of one-way receive secrets in a separate non-biometric store so incoming plain bearer <code>scashA...</code> tokens swap on receipt while locked. Before consuming a slot, <code>PreparedReceiveStore::receive</code> pre-checks padded quorum <code>/v1/checkstate</code> so spent tokens do not burn slots, and the pre-swap WAL stores the full incoming token (redacted in <code>toString()</code>/logs/summaries) so interrupted receives self-recover across restarts and clean up verified-dead entries via <code>/v1/restore</code> + quorum <code>/v1/checkstate</code> while keeping consumed counters retired (<code>recover_pending</code> / <code>abandon_pending</code> / <code>recoverPending</code> / <code>abandonPending</code>). On unlock, verified import re-derives <code>secret_i</code> and <code>expected_request_id</code> and never mutates existing local notes or Sent Token Outbox entries from unauthenticated <code>receipt.input_nullifiers</code> without quorum padded <code>/v1/checkstate</code> confirmation (if offline/unreachable, verified notes still import while local notes/outbox entries remain untouched for later reconciliation). A leak of that store never exposes the master seed, other HD counters, P2PK/HTLC SQIsign keys, or L1 mint-claim keys&mdash;<strong>however, each prepared <code>secret_i</code> remains the full bearer spend secret of the note received into it even after verified import into the main wallet</strong> until that note is later spent or rotated to a fresh unlocked counter. Keep the prepared-receive store in a separate, access-controlled directory, and self-swap imported notes on unlock if your threat model requires strict post-import separation.</p>

<h3>Pending outgoing locks</h3>

<p>When the wallet broadcasts a transaction, it records the spent outpoints as pending and excludes them from future coin selection until confirmation. <code>wallet clear-pending</code> removes those locks and pending raw transactions. Only use it when you are certain the original transaction is dead; clearing a live transaction can lead to a double-spend attempt and confusing wallet state.</p>

<h2>Pruning, reorgs, and storage</h2>

<ul>
  <li><code>--prune &lt;N&gt;</code> keeps the most recent <code>N</code> full blocks (minimum 288) plus all headers, the active UTXO set, and the ever-seen address index. It discards older block bodies and undo logs.</li>
  <li>A pruned node cannot reorg deeper than its prune window. For production mining or wallet nodes, use <code>N &gt;= 1000</code> or archive mode.</li>
  <li><code>--txindex</code> maintains a persistent txid index for confirmed lookups. It is mutually exclusive with pruning because pruned nodes discard the historical block bodies needed to build the index.</li>
  <li>Chain data is reproducible from the network. Wallet files, recovery phrases, and multisig key shares are not. Back up the wallet, not the chain.</li>
  <li>If the database is corrupted, stop the node before deleting anything. Rebuilding from peers is possible but may take time; a wallet rescan is separate from chain sync.</li>
</ul>

<h2>Peer privacy and network attacks</h2>

<h3>P2P is unauthenticated and unencrypted</h3>

<p>Peer frames are plaintext TCP. A network observer can see peer IPs, block and transaction propagation, and traffic volume. Dandelion++ reduces the link between the originating IP and a transaction, but it is not anonymity software.</p>

<ul>
  <li>Use a VPN or Tor at the network layer if peer-IP privacy matters. Scruple does not include a built-in anonymity network.</li>
  <li><code>fast_fluff</code> bypasses the stem phase and makes the origin easier to correlate. Use it only when 0-conf latency matters more than privacy.</li>
  <li>Transaction contents are public once broadcast. Addresses and amounts are visible on-chain; there are no confidential amounts.</li>
</ul>

<h3>Eclipse and spoofing</h3>

<ul>
  <li>Outbound subnet diversity limits how many peers an attacker can occupy from one <code>/16</code> or <code>/32</code>. Explicit peers bypass diversity, so only add peers you trust.</li>
  <li>Headers are validated for PoW, difficulty, timestamps, and version before blocks are fetched. A peer cannot make an invalid chain valid by claiming a higher height.</li>
  <li>Compare tips across independent nodes or the <a href="https://explorer.scruple.money" target="_blank" rel="noreferrer">block explorer</a> if you suspect an eclipse. A node with zero peers cannot learn the network tip.</li>
  <li>Bans are local and expire after one hour. They are a DoS mitigation, not a global reputation system.</li>
</ul>

<h3>External address advertisement</h3>

<p><code>--external-addr</code> must be a numeric <code>IP:port</code>. Peer gossip rejects non-numeric hostnames to prevent SSRF and DNS amplification. Advertising a DNS name is not supported. The advertised address is also treated as self during dial checks, which prevents a VPS from connecting to itself.</p>

<h3>DNS seeds</h3>

<p>Built-in DNS seeds are convenient bootstrap points, not trust anchors. If DNS is poisoned or the seeds are unavailable, the node may start isolated. Use explicit <code>--seed</code> or <code>--peer</code> entries you trust, and verify the chain tip independently. <code>--no-dns-seeds</code> is appropriate for private LANs and air-gapped test setups.</p>

<h2>Mining security</h2>

<ul>
  <li>Mine to a wallet you control, not a raw address you cannot spend from. <code>scruple mine --wallet</code> rotates to the next unused receive address per block and labels the coin.</li>
  <li>An encrypted wallet still needs the passphrase available to the miner. Run the miner on a dedicated, hardened host and limit who can read its environment and process memory.</li>
  <li>Verify the payout address before starting a long mining session. A typo in a legacy hex address is unrecoverable; use Bech32m.</li>
  <li>Mining to an <code>xsl2:</code> vault is supported, but spending the reward requires the multisig ceremony. Coinbase maturity still applies.</li>
  <li>A stale template wastes hashpower. The continuous miner watches the tip every two seconds and cancels stale work; long synchronous RPC <code>mine</code> calls do not have the same responsiveness.</li>
</ul>

<h2>Multisig security</h2>

<p>Native <code>xsl2:</code> vaults remove the script VM from the trust path, but the human process is still the weak point.</p>

<ul>
  <li>Choose a threshold that matches your failure model. 2-of-3 protects against one lost or compromised key; 3-of-5 may suit an organisation.</li>
  <li>Generate cosigner keys on separate machines. Do not derive all cosigner keys from one seed or store all shares on one disk.</li>
  <li>Back up each cosigner's recovery phrase independently. Losing more than <code>N - M</code> keys makes the vault unspendable.</li>
  <li>Sign only after independently verifying the transaction: recipient, amount, fee, change address, and the exact <code>PartialTx</code> digest. A malicious coordinator can otherwise present a different spend.</li>
  <li>Verify the vault address out-of-band. A swapped public key or address changes the vault and can redirect funds.</li>
  <li>Finalisation verifies threshold signatures before assembling the transaction. Still inspect the final raw transaction or txid before broadcasting.</li>
  <li>Offline signing is only as safe as the machine that builds the unsigned transaction and the machine that broadcasts it. Keep the signing host minimal and disconnected when not in use.</li>
</ul>

<h2>0-conf acceptance</h2>

<p>Ownership-Proven FSS-RBF protects recipient outputs: a fee bump cannot reduce, redirect, or remove a merchant's output without a signature from that recipient. Double-spend proofs expose unauthorised conflicts to the network. These are strong mitigations, but 0-conf is still not finality.</p>

<ul>
  <li>For low-value retail, accept 0-conf with a double-spend proof check and a sensible fee policy.</li>
  <li>For high-value payments, wait for confirmations. A miner can include a conflicting transaction, and a network partition can hide a proof.</li>
  <li>Do not treat the absence of a proof as proof of honesty. It only means no conflicting spend has been observed by your node.</li>
  <li>Use <code>fast_fluff</code> for point-of-sale so the transaction reaches the network immediately.</li>
</ul>

<h2>Supply chain and build integrity</h2>

<ul>
  <li>Build from a reviewed commit and keep the toolchain and dependencies up to date.</li>
  <li>Run <code>cargo test --release --workspace</code> before deploying a new binary.</li>
  <li>Pin or audit dependencies where possible. A compromised crate can steal keys or alter transaction construction.</li>
  <li>Verify release binaries against a known hash or build reproducibly where practical.</li>
  <li>Do not run a GUI or CLI downloaded from an unofficial source with a funded wallet.</li>
</ul>

<h2>Operational checklist</h2>

<table>
<thead><tr><th>Area</th><th>Check</th></tr></thead>
<tbody>
<tr><td>Wallet</td><td>Recovery phrase written offline; passphrase stored separately; restore tested; wallet file encrypted and <code>0600</code>.</td></tr>
<tr><td>RPC</td><td>Bound to localhost; firewall closed; cookie not in shell history or screenshots; TLS proxy if remote.</td></tr>
<tr><td>Node</td><td>Dedicated user; disk encryption; patched OS; data directory permissions reviewed; logs protected.</td></tr>
<tr><td>Network</td><td>Numeric <code>--external-addr</code>; trusted explicit peers only; DNS seeds understood; tip verified independently.</td></tr>
<tr><td>Storage</td><td>Prune depth at least 1,000 for production; no prune with <code>--txindex</code>; free space monitored.</td></tr>
<tr><td>Mining</td><td>Payout wallet verified; encrypted wallet; dedicated host; stale-tip watcher enabled.</td></tr>
<tr><td>Multisig</td><td>Keys on separate machines; independent transaction verification; threshold and backups documented.</td></tr>
<tr><td>Payments</td><td>0-conf limits defined; confirmations required for high value; dsproof monitoring enabled.</td></tr>
</tbody>
</table>

<h2>What is not protected</h2>

<ul>
  <li><strong>Compromised endpoints.</strong> Malware with access to your user session can read an unlocked wallet, log keystrokes, or replace addresses in the clipboard.</li>
  <li><strong>Social engineering.</strong> No cryptographic control prevents you from sending coins to an attacker's address.</li>
  <li><strong>Chain-level privacy.</strong> Amounts and addresses are public. Dandelion++ is not a mixer.</li>
  <li><strong>Lost keys.</strong> There is no custodian, recovery service, or admin key. Lost recovery phrases mean lost funds.</li>
  <li><strong>Deep reorgs beyond the prune window.</strong> A pruned node may not be able to follow a very deep reorg; archive nodes are safer for high-value services.</li>
  <li><strong>Quantum attacks on the whole stack.</strong> SQIsign addresses the signature layer, but wallet software, operating systems, and RandomX implementations still need their own review.</li>
</ul>
"""
