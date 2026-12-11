import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.6"
HEADING_TITLE = "2.6 Multi-factor authentication (MFA)"
SLUG = "2_6"
CAT_TABLE_IDX = 1
CAT_ROW_IDX = 6


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from NIST SP 800-63B (AAL2/AAL3 Multi-Factor Authenticators), IETF RFC 6238 (TOTP) & RFC 4226 (HOTP), FIDO Alliance MFA Best Practices, and CISA Phishing-Resistant MFA Guidance.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Multi-Factor Authentication (MFA) requires a caller to present ", False),
        ("at least two independent proofs drawn from different authentication factor categories", True),
        (" (Knowledge, Possession, or Inherence) before granting access to an account or sensitive workflow. ", False),
        ("That is, because leaked password dumps and automated phishing routinely break single-password logins, MFA adds a second lock that an attacker sitting across the world with only your password cannot open.", False),
    ])
    b.add_body([
        ("However, not all MFA is created equal. Weak MFA methods such as ", False),
        ("SMS one-time codes", True),
        (" and ", False),
        ("unbounded Push Notifications", True),
        (" stop automated password-stuffing bots, yet fail against SIM-swapping, prompt-bombing fatigue, and real-time Adversary-in-the-Middle (AiTM) phishing proxies. Phishing-resistant MFA—such as ", False),
        ("WebAuthn / FIDO2 security keys and hardware-bound Passkeys", True),
        ("—binds the challenge response cryptographically to the true TLS origin URL.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" Microsoft and Google enterprise telemetry consistently show MFA blocks ", False),
        ("over 99% of automated credential-stuffing attacks", True),
        (", while upgrading from SMS/push to FIDO2 phishing-resistant MFA closes the remaining gap against targeted human phishing.", False),
    ])
    b.add_diagram(1, "MFA defense spectrum: stopping automated credential stuffing with OTP vs. blocking live phishing with FIDO2")
    b.add_callout("Key idea:", "Treat MFA as two distinct tiers: TOTP stops bulk leaked-password reuse cleanly, while high-risk admin/fintech flows demand phishing-resistant FIDO2 or number-matched push.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" telecom engineers and banks realized static shared passwords broke under wiretaps, shoulder surfing, and dictionary guessing as soon as modems and internet logins scaled globally.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" RSA Security launched the SecurID hardware token in ", False),
        ("1986", True),
        ("; IETF standardized open counter/time codes (", False),
        ("HOTP in RFC 4226 / 2005", True),
        (" and ", False),
        ("TOTP in RFC 6238 / 2011", True),
        ("); smartphone push approvals exploded in the 2010s; and ", False),
        ("FIDO U2F / WebAuthn (2014–2024)", True),
        (" eliminated reverse-proxy phishing altogether.", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Security Advance"],
            ["1986", "RSA SecurID Hardware Fob", "Synchronized 60s PRNG codes proved physical possession"],
            ["2005 / 2011", "IETF RFC 4226 (HOTP) & RFC 6238 (TOTP)", "Open HMAC-SHA1 6-digit authenticator app standard (no vendor lock-in)"],
            ["2011–2016", "SMS & Mobile Push MFA", "Rapid consumer onboarding—later targeted by SIM swap & fatigue spam"],
            ["2014–2024", "FIDO2 / WebAuthn / Passkeys", "Asymmetric public-key signatures pinned cryptographically to HTTPS origin"],
        ],
        [120.0, 225.0, 353.0],
    )
    b.add_diagram(2, "Four eras of MFA from proprietary hardware fobs to open TOTP and origin-bound FIDO2")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" 'Multi-Factor' literally requires ", False),
        ("multiple distinct factor families", True),
        (", whereas '2SV' (Two-Step Verification) or '2FA' sometimes carelessly labels two steps from the same family or an unverified email recovery step.", False),
    ])
    b.add_table(
        [
            ["Term", "Why This Word", "Concrete Example"],
            ["Multi (2+)", "More than one independent barrier must fall", "Attacker holding stolen password still hits sealed TOTP/FIDO wall"],
            ["Factor", "Orthogonal evidence class (Know / Have / Are)", "Password ('Know') + YubiKey ('Have') = 2 factors"],
            ["2FA vs. MFA", "2FA enforces exactly 2; MFA generalizes 2 or 3 factors", "Password + Smartcard + Local PIN/Biometric"],
            ["Step-Up MFA", "Deferred challenge triggered mid-session on risky actions", "Logged-in user clicks 'Delete Org' -> re-prompts MFA cleanly"],
        ],
        [150.0, 240.0, 308.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant is ", False),
        ("'defense in depth across orthogonal barriers'", True),
        (". Guessing memory does not breach hardware possession; stealing a phone offline does not guess a PIN.", False),
    ])
    b.add_callout("Caution:", "Do NOT let users 'disable MFA silently' via a single email link, and avoid calling SMS + Email OTP strong enterprise MFA. Every step-up and recovery path inherits the strength of its weakest factor.")
    b.add_diagram(3, "Naming breakdown: Multi-Factor vs. 2SV vs. Step-Up Challenges")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("MFA touches Requirements (AAL2/AAL3 policy), High-Level Design (IdP login ceremony + step-up endpoints + Push/SMS gateway resilience), and Application Architecture (enforcing ", False),
        ("amr", True),
        (" / ", False),
        ("auth_time", True),
        (" claims inside protected controllers).", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Role Here", "Architectural Responsibility"],
            ["1. Requirements (Focus)", "Primary Policy", "Decide which user cohorts require AAL2 vs. mandatory FIDO2 AAL3"],
            ["2. High-Level Design (Focus)", "IdP & Risk", "Wire IdP enrollment, backup recovery codes, and step-up trigger flows"],
            ["3. Application Architecture", "Step-Up Guards", "Enforce fresh auth_time (< 5 min) + ['hwk'] claim before payout/admin calls"],
            ["4. Low-Level Design", "Crypto & Replay", "Store encrypted TOTP seeds in KMS, prevent TOTP time-step replay in Redis"],
        ],
        [185.0, 145.0, 368.0],
    )
    b.add_diagram(4, "System design placement: IdP enrollment, Redis replay caches, and fresh step-up API guards")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_table(
        [
            ["Use Case", "Ideal MFA Mechanism", "Why That Choice Wins"],
            ["General Consumer Accounts", "Passkey OR TOTP App + Printable Backup Codes", "No telecom SMS cost; stops bulk credential stuffing cleanly"],
            ["High-Value Payments / Step-Up", "FIDO2 Re-auth OR Number-Matched Mobile Push", "Defeats blind Push Fatigue attacks on banking approvals"],
            ["Workforce / Cloud Prod Admin", "Mandatory Hardware Security Key (YubiKey / FIDO2)", "Blocks nation-state Evilginx real-time phishing proxies"],
            ["M2M Microservices (NOT Here)", "mTLS / SPIFFE Short-Lived SVID (Topic 2.10)", "Automated pods cannot tap push alerts or read 6-digit phone screens!"],
        ],
        [185.0, 255.0, 258.0],
    )
    b.add_diagram(5, "Matching MFA mechanics to consumer scale, mobile banking, workforce admins, and M2M exceptions")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_table(
        [
            ["Term", "Plain Definition", "Key Security Detail"],
            ["TOTP (RFC 6238)", "HMAC-SHA1/256 hashed over floor(unix_time / 30s) + shared seed", "Accept +/- 1 step skew; MUST block code reuse inside same 30s window!"],
            ["AiTM Phishing Proxy", "Adversary-in-the-Middle reverse proxy relaying real login site live", "Captures BOTH password AND 6-digit OTP unless FIDO2 origin binding stops it"],
            ["Push Fatigue (MFA Bombing)", "Spamming dozens of Push prompts at 3 AM until user clicks Approve", "Mitigated via Number Matching (typing 2 digits) + rate caps"],
            ["Backup Codes", "Set of 8–10 single-use random offline secrets hashed with Argon2id", "Lets users recover safely when phone breaks without weak SMS fallback"],
        ],
        [165.0, 265.0, 268.0],
    )
    b.add_diagram(6, "Four key MFA concepts: TOTP time windows, AiTM proxy traps, Push Number Matching, and Backup Codes")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("Evaluating any MFA method requires testing three properties: ", False),
        ("carrier hijack immunity", True),
        (" (beats SIM swap), ", False),
        ("phishing/relay immunity", True),
        (" (beats AiTM proxies & fatigue), and ", False),
        ("replay resistance", True),
        (" (never accept the same TOTP 6-digit token twice).", False),
    ])
    b.add_table(
        [
            ["MFA Method", "SIM Swap Immune?", "Push Fatigue Proof?", "AiTM Proxy Phishing Proof?"],
            ["SMS / Voice OTP", "NO (telecom carrier risk)", "N/A", "NO (typed into phishing site)"],
            ["Email Magic Code", "Yes (depends on email sec)", "N/A", "NO (user copies code to attacker)"],
            ["Naive Mobile Push ('Yes/No')", "Yes", "NO (bombing fatigue)", "Partly (blind click happens)"],
            ["Number-Matched Push", "Yes", "Yes (shows 2-digit challenge + IP)", "Strong (shows remote geo/city)"],
            ["TOTP Authenticator App", "Yes", "Yes (user-initiated)", "NO (phishable 6-digit code)"],
            ["FIDO2 Security Key / Passkey", "Yes", "Yes", "YES (Origin bound in crypto sig)"],
        ],
        [175.0, 145.0, 170.0, 208.0],
    )
    b.add_diagram(7, "Capability matrix ranking SMS, Email, Blind Push, TOTP, Number-Matched Push, and FIDO2")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("In 2022, attackers hijacked high-profile enterprise networks using ", False),
        ("MFA Push Bombing", True),
        (" and ", False),
        ("AiTM phishing kits", True),
        (": first buying an employee's breached password, then triggering 50 'Approve Login?' popups on the employee's phone at 2 AM while pretending to be corporate IT on chat until the exhausted employee tapped ", False),
        ("Approve", True),
        (".", False),
    ])
    b.add_body([
        ("Switching corporate admins to ", False),
        ("FIDO2 Hardware Security Keys", True),
        (" (or Number-Matched Push + impossible-travel blocks for non-key apps) makes both attacks mathematically fail: nobody can remotely replay a signature locked strictly to ", False),
        ("https://sso.corp.com", True),
        (" onto an attacker's domain ", False),
        ("https://sso-c0rp.com", True),
        (".", False),
    ])
    b.add_diagram(8, "Before vs. After: how number matching and FIDO2 origin binding defeat Push Fatigue and AiTM proxies")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of ordering an ", False),
        ("armored cash pickup", True),
        (". Naive Push MFA is like an assistant shouting through a closed door: 'Hey boss, deliver the safe?' and handing it over whenever someone says 'Yes'. Number-Matched / FIDO2 MFA makes the requester hold up an exact encrypted badge tied ONLY to the physical headquarters door and read back a random confirmation code written on the vault screen right in front of them.", False),
    ])
    b.add_diagram(9, "Armored pickup analogy: requiring location-verified challenge matching instead of blind 'Yes' nods")
    b.add_callout("Where the analogy breaks:", "Humans in physical hallways can visually spot a stranger wearing a forged badge; web browsers depend strictly on the TLS domain name inside WebAuthn rather than human eyeballs.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Part", "Core Responsibility", "Storage & Lifetime"],
            ["1. Enrollment Ceremony", "Provisions TOTP QR seed (KMS encrypted) or registers FIDO2 pubkey", "Requires active authenticated session + step-up"],
            ["2. Challenge & Nonce Service", "Issues cryptographically random 32B nonces / TOTP time window check", "Short-lived 2–5 min state stored in Redis"],
            ["3. Replay-Prevention Cache", "Records last accepted TOTP time_step per user (blocks same-code reuse)", "Redis TTL 90s / monotonic counter column"],
            ["4. Encrypted Seed Vault", "KMS-encrypts TOTP shared secrets at rest (unlike public WebAuthn keys)", "AES-GCM envelope encryption per tenant/user"],
            ["5. Single-Use Backup Codes", "Issues 8–10 recovery secrets hashed with Argon2id on day 1", "Delete code hash immediately upon single use"],
        ],
        [170.0, 275.0, 253.0],
    )
    b.add_diagram(10, "Five modular MFA components spanning KMS-sealed TOTP seeds, Redis replay guards, and backup hashes")

    b.add_h3("1. Envelope-Encrypted TOTP Seed Store")
    b.add_body([
        ("Unlike FIDO2 public keys (which are safe if read!), a ", False),
        ("TOTP secret key IS a shared secret", True),
        (": anyone who steals the TOTP seed column can generate valid 6-digit codes forever! Always encrypt TOTP seeds using Cloud KMS envelope encryption—NEVER store raw Base32 seeds in plaintext SQL.", False),
    ])
    b.add_h3("2. Anti-Replay Time-Step Cache")
    b.add_body([
        ("Because TOTP accepts a 30-second window (plus/minus 1 step for clock skew), an eavesdropper within that window could replay code ", False),
        ("482910", True),
        (". Recording ", False),
        ("last_used_timestep", True),
        (" atomically ensures every TOTP 6-digit code works strictly ", False),
        ("once", True),
        (".", False),
    ])
    b.add_h3("3. Step-Up Policy Guard (`auth_time` + `amr`)")
    b.add_body([
        ("Sensitive operations (adding a payout bank account, exporting API keys, changing MFA factors) validate BOTH ", False),
        ("'hwk' or 'otp' in session.amr", True),
        (" AND ", False),
        ("now - mfa_verified_at <= 300s", True),
        (".", False),
    ])
    b.add_h3("4. Backup Recovery Code Verifier")
    b.add_body([
        ("Generates 8–10 high-entropy single-use codes (", False),
        ("XXXX-XXXX", True),
        ("), stores ONLY their salted Argon2id hashes, and revokes each code atomically upon consumption.", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. Password Pass: ", True), ("User passes primary password check; backend returns short-lived 'mfa_pending' token (zero access to APIs yet!).", False)],
        [("2. Challenge / Prompt Dispatch: ", True), ("User chooses TOTP or Security Key or Number-Matched Push matching session policies.", False)],
        [("3. Atomic Verification + Replay Guard: ", True), ("Server validates TOTP step against last_used_timestep (atomic Redis CAS/SQL check) or verifies WebAuthn signature.", False)],
        [("4. Full Session Mint: ", True), ("Backend upgrades session with amr=['pwd','otp'] (or ['hwk']), current auth_time, and invalidates the pending token.", False)],
        [("5. Sensitive Action Step-Up: ", True), ("Five hours later, user initiates wire transfer -> guard requires fresh MFA prompt within last 5 minutes.", False)],
    ])
    b.add_diagram(11, "Five-step MFA login + atomic anti-replay TOTP check + step-up flow")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Real libraries such as Python ", False),
        ("pyotp", True),
        (", Go ", False),
        ("pquerna/otp", True),
        (", and enterprise IdPs (Okta Verify, Duo Universal Prompt, Microsoft Authenticator) implement RFC 6238 (", False),
        ("HOTP(key, floor(T / 30))", True),
        (") plus number-matching push payloads tying browser TLS session geo-city to the mobile confirmation screen.", False),
    ])
    b.add_diagram(12, "Inside RFC 6238 TOTP calculation and Number-Matched Push prompts in Okta/Duo/Entra")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_code([
        "import hashlib, hmac, struct, time",
        "",
        "def totp_code(secret: bytes, step: int) -> str:",
        "    digest = hmac.new(secret, struct.pack('>Q', step), hashlib.sha1).digest()",
        "    offset = digest[-1] & 0x0F",
        "    binary = struct.unpack('>I', digest[offset:offset + 4])[0] & 0x7FFFFFFF",
        "    return f'{binary % 1_000_000:06d}'",
        "",
        "LAST_USED_STEP: dict[str, int] = {}",
        "MFA_FAILS: dict[str, int] = {}",
        "",
        "def verify_totp(user_id: str, secret: bytes, code: str, now: int | None = None) -> int:",
        "    if MFA_FAILS.get(user_id, 0) >= 5:",
        "        raise PermissionError('mfa rate limited')",
        "    cur_step = int((now or time.time()) // 30)",
        "    prev_used = LAST_USED_STEP.get(user_id, -1)",
        "    for delta in (-1, 0, 1):",
        "        step = cur_step + delta",
        "        if step <= prev_used:",
        "            continue  # reject replay of already-used or older time steps!",
        "        if hmac.compare_digest(totp_code(secret, step), code.strip()):",
        "            LAST_USED_STEP[user_id] = step",
        "            MFA_FAILS[user_id] = 0",
        "            return step",
        "    MFA_FAILS[user_id] = MFA_FAILS.get(user_id, 0) + 1",
        "    raise PermissionError('invalid totp code')",
    ])
    b.add_diagram(13, "Code pipeline computing RFC 6238 HMAC dynamic truncation while blocking TOTP code replay")
    b.add_table(
        [
            ["Line(s)", "Construct", "Security Function"],
            ["3-7", "totp_code(secret, step)", "Implements exact RFC 4226/6238 dynamic truncation to 6 digits"],
            ["13-14", "if MFA_FAILS >= 5", "Blocks rapid 1-in-1,000,000 online guessing of 6-digit codes"],
            ["17-20", "if step <= prev_used: continue", "Guarantees single-use atomic replay defense across +/- 30s clock skew"],
            ["21", "hmac.compare_digest(...)", "Constant-time string comparison preventing timing leaks"],
            ["22", "LAST_USED_STEP[user_id] = step", "Advances monotonic watermark so captured codes fail immediately on reuse"],
        ],
        [100.0, 260.0, 338.0],
    )
    b.add_body([
        ("Using it:", True),
        (" calling ", False),
        ("verify_totp('u_1', secret, valid_code)", True),
        (" succeeds once; calling it a second time 5 seconds later with the SAME valid code skips ", False),
        ("step <= prev_used", True),
        (" and raises ", False),
        ("PermissionError", True),
        (".", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_table(
        [
            ["Failure / Attack Scenario", "Required Behavior", "Verification Test"],
            ["Replay same 6-digit code in < 30s", "Reject cleanly via step <= LAST_USED_STEP", "Call verify_totp twice with same code -> 2nd raises PermissionError"],
            ["5 rapid bad TOTP guesses", "Rate limit MFA endpoint (never downgrade to 1FA!)", "5 wrong guesses -> 6th raises 'mfa rate limited' even with valid code"],
            ["Pending MFA token sent to /api/orders", "Reject HTTP 401 ('mfa_required' scope isolated)", "Test token issued before Stage 2 -> blocked on business API"],
            ["Backup code reused twice", "Single-use deletion fails second request cleanly", "Consume backup code -> 2nd use raises PermissionError"],
        ],
        [185.0, 250.0, 263.0],
    )
    b.add_code([
        "def test_totp_anti_replay_and_rate_limit():",
        "    LAST_USED_STEP.clear(); MFA_FAILS.clear()",
        "    secret = b'0123456789abcdef0123'",
        "    now = 1_700_000_010",
        "    code = totp_code(secret, now // 30)",
        "    assert verify_totp('u_1', secret, code, now) == now // 30",
        "    for bad_try in (code, '000000'):  # replay OR invalid code fails!",
        "        try:",
        "            verify_totp('u_1', secret, bad_try, now + 5)",
        "            assert False",
        "        except PermissionError:",
        "            pass",
    ])
    b.add_diagram(14, "Automated unit tests proving TOTP code single-use anti-replay and brute-force rate limits")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Watch out for two subtle MFA weaknesses in real systems: ", False),
        ("'MFA Pending Session Confusion'", True),
        (" and ", False),
        ("'TOTP Plaintext Seed Leaks'", True),
        (". If your login Step 1 emits the ", False),
        ("real session cookie", True),
        (" while setting ", False),
        ("mfa_pending=True", True),
        (" inside the DB without checking that flag on EVERY microservice route, an attacker who steals a password can simply call API routes directly and skip ", False),
        ("/mfa-verify", True),
        ("! Always keep Step-1 cookies in a physically isolated pre-auth token that only ", False),
        ("/mfa-verify", True),
        (" accepts.", False),
    ])
    b.add_body([
        ("Also note: plaintext Base32 TOTP seeds leaked from a database breach let attackers clone everyone's 6-digit authenticator app forever—so always wrap TOTP seeds with ", False),
        ("KMS envelope encryption", True),
        (" and migrate privileged accounts cleanly to ", False),
        ("FIDO2 (Topic 2.7)", True),
        (".", False),
    ])
    b.add_diagram(15, "Advanced MFA hardening: strict pre-auth token isolation and KMS-encrypted TOTP vaults")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Storing TOTP Base32 secrets in plaintext SQL: ", True), ("A single DB backup leak permanently clones all users' MFA apps.", False)],
        [("2. Accepting the same TOTP 6-digit code multiple times in 30s: ", True), ("Lets a network eavesdropper or shoulder-surfer replay the fresh code.", False)],
        [("3. Issuing full API session tokens after Step 1 before MFA finishes: ", True), ("A single missed middleware check bypasses MFA completely.", False)],
        [("4. Allowing unprotected SMS fallback on admin hardware-key accounts: ", True), ("Downgrades an AAL3 system down to AAL1 telecom SIM-swap exposure.", False)],
    ])
    b.add_diagram(16, "Four widespread MFA implementation bugs and their fixes")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_table(
        [
            ["Related Concept", "How It Connects to MFA"],
            ["Authentication Factors (2.3)", "Provides Know / Have / Are classification that MFA combines"],
            ["Passkeys / WebAuthn (2.7)", "Phishing-resistant modern successor replacing passwords + SMS/TOTP codes"],
            ["Account Recovery (2.8)", "Must enforce equal assurance when user loses their MFA device"],
            ["Rate Limiting & Stuffing (7.4)", "Protects 6-digit OTP verification endpoints from automated brute force"],
        ],
        [205.0, 493.0],
    )
    b.add_diagram(17, "Relationship map linking Authentication Factors, MFA, Passkeys, Recovery, and Rate Limiting")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["MFA Option", "Cost & UX Friction", "Security Level", "Recommended Deployment"],
            ["SMS / Voice OTP", "Telco $/msg cost; easiest consumer onboarding", "Low (SIM swap + AiTM vulnerable)", "Phase out for sensitive/financial/admin roles"],
            ["TOTP Authenticator App", "$0 ongoing fee; manual 6 digits; offline works", "Good (stops bulk stuffing; phishable)", "Baseline user MFA + offline fallback"],
            ["Number-Matched Mobile Push", "Requires mobile app; fast 1-tap + 2 digits", "Strong (defeats push bombing & shows geo)", "Workforce corporate SSO when FIDO unavailable"],
            ["FIDO2 Security Key / Passkey", "$0 passkey or $30 key; fastest tap UX", "Highest (phishing-resistant AAL3)", "Mandatory for admins & preferred default for all users"],
        ],
        [175.0, 175.0, 175.0, 173.0],
    )
    b.add_diagram(18, "Trade-offs comparing SMS, TOTP, Number-Matched Push, and Phishing-Resistant FIDO2")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("Why is SMS MFA no longer recommended for high-security accounts? ", True), ("Attack vectors like carrier SIM swapping, SS7 routing interception, and real-time AiTM phishing proxies defeat SMS without breaking any cryptography.", False)],
        [("How does a backend stop TOTP replay attacks without locking out legitimate users with slightly drifted phone clocks? ", True), ("Accept +/- 1 30-second window around current UTC time AND persist last_used_timestep per user atomically so every step <= prev_used is rejected.", False)],
        [("How do you protect against 'MFA Fatigue / Push Bombing'? ", True), ("Replace bare 'Yes/No' prompts with Number Matching (user types the 2-digit challenge from their login screen), display city/app context, and cap push frequency.", False)],
        [("What happens if a user upgrades their phone or loses their hardware token? ", True), ("Provide Argon2id-hashed single-use backup codes on enrollment, encourage 2 registered keys/synced passkeys, and follow strong re-proofing on total loss (Topic 2.8).", False)],
    ])
    b.add_diagram(19, "Four high-signal system design interview questions covering MFA attacks and mitigations")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Why MUST TOTP seeds be encrypted via KMS at rest, unlike WebAuthn public keys? (TOTP seeds are symmetric secrets—a leak clones all codes.)", False)],
        [("2. ", True), ("Why must pre-MFA tokens NEVER access regular application routes? (Prevents Step-1 session confusion bypasses.)", False)],
        [("3. ", True), ("How does Number Matching defeat Push Fatigue? (User cannot blindly tap Approve without reading the active login challenge.)", False)],
        [("4. ", True), ("Which MFA factor completely stops real-time reverse-proxy phishing (Evilginx)? (FIDO2 / WebAuthn origin-bound public keys.)", False)],
    ])
    b.add_diagram(20, "Four-point mastery check before moving to 2.7 Passkeys (WebAuthn and FIDO2)")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Resource", "Author / Body", "Key Coverage"],
            ["NIST SP 800-63B", "NIST", "AAL2 & AAL3 authenticator rules and restricted SMS warnings"],
            ["IETF RFC 6238 & 4226", "M'Raihi et al.", "Exact TOTP & HOTP HMAC dynamic truncation algorithm"],
            ["CISA Phishing-Resistant MFA", "CISA (US)", "Mandating FIDO2/WebAuthn and PKI over SMS/Push for high-value systems"],
            ["W3C WebAuthn Level 2/3", "W3C & FIDO Alliance", "Origin-bound asymmetric cryptographic authentication standard"],
        ],
        [190.0, 165.0, 343.0],
    )
    b.add_diagram(21, "Authoritative standards behind modern multi-factor authentication architectures")

    return b


def make_diagrams():
    specs = []
    d1 = (
        card(75, 145, 430, 210, "Bulk Stuffing Defense (TOTP / Push)", "Stops 99% of leaked-password bots cleanly", "#FFF7ED", "#B5540A", "#B5540A")
        + card(615, 145, 430, 210, "Phishing-Resistant MFA (FIDO2)", "Blocks SIM swap, Push fatigue & live AiTM proxies!", "#ECFDF5", "#0F756E", "#0F756E", icon_shield(830, 190, "#0F756E"))
        + arrow(505, 250, 615, 250, "upgrades to", "#0F756E", label_dy=-16)
        + card(130, 420, 860, 160, "Key Principle: Independent Factors + Origin Binding Defeat Both Automated Bots & Targeted Phishing", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "MFA Spectrum: OTP Bots Defense vs. Phishing-Resistant Origin Binding", d1))

    d2 = (
        card(55, 145, 225, 165, "1986: SecurID", "Hardware PRNG fob", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 145, 225, 165, "2011: RFC 6238", "Open TOTP 6-digits", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(585, 145, 225, 165, "2015: SMS / Push", "High UX; fatigue risk", "#FEF2F2", "#991B1B", "#991B1B")
        + card(850, 145, 215, 165, "2018+: FIDO2", "Origin-bound crypto", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(130, 405, 860, 165, "Driver: Reverse-Proxy Phishing (AiTM) & SIM Swaps Made Shared Codes Obsolete", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Evolution of MFA From Hardware Fobs to TOTP Apps and WebAuthn Keys", d2))

    d3 = (
        card(75, 145, 290, 195, "Multi (2+)", "Two locks required", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 145, 290, 195, "Factor Classes", "Know / Have / Are", "#ECFDF5", "#0F756E", "#0F756E")
        + card(755, 145, 290, 195, "Step-Up MFA", "Fresh auth on wire", "#FFF7ED", "#B5540A", "#B5540A")
        + card(120, 415, 880, 165, "Rule: Never Let Weak Recovery (SMS / Email Link) Bypass Enrolled Strong MFA", "", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d03_name.png", "Why True MFA Requires Independent Classes Across Both Login and Step-Up", d3))

    d4 = (
        card(130, 110, 860, 115, "1. Requirements & HLD (Focus): Assign AAL2/AAL3 & Design IdP MFA Step", "Mandate FIDO2 for admins; wire KMS seed vault + Redis replay cache", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 225, 560, 270)
        + card(130, 275, 860, 115, "2. App Architecture: Step-Up Endpoints Check amr + Fresh auth_time", "Require re-auth within 5 minutes for payouts or security changes", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(560, 390, 560, 435)
        + card(130, 440, 860, 110, "3. LLD Crypto: Constant-Time TOTP / WebAuthn Assertion Verification", "Track monotonic last_used_timestep + Argon2 backup hashes", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "System Design Placement Spanning IdP Flow, Redis Replay Cache, and API Step-Up", d4))

    d5 = (
        card(85, 130, 440, 175, "Consumer Apps", "Passkey / TOTP + Backup Codes", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 130, 440, 175, "Banking Step-Up", "Number-Matched Push / FIDO2", "#FFF7ED", "#B5540A", "#B5540A")
        + card(85, 365, 440, 175, "Enterprise Admins", "Hardware FIDO2 YubiKey (AAL3)", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 365, 440, 175, "Microservices (No Human MFA)", "mTLS / SPIFFE SVID Certs", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Rule: Match Phishing Resistance Directly to Account Blast Radius", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Four Real-World Deployments Choosing Between TOTP, Push, and FIDO2", d5))

    d6 = (
        card(85, 135, 440, 185, "TOTP Time Windows", "HMAC + +/- 30s + replay guard", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 135, 440, 185, "AiTM Reverse Proxy", "Relays password + 6-digit OTP!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(85, 385, 440, 185, "Push Fatigue Defense", "2-digit Number Matching + geo", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 385, 440, 185, "Backup Codes (Argon2)", "8-10 single-use recovery keys", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d06_basics.png", "Four Essential MFA Concepts: TOTP Skew, AiTM Proxies, Number Matching, Backups", d6))

    d7 = (
        card(65, 150, 295, 340, "SMS / Naive Push", "Weak vs SIM swap & Push spam", "#FEF2F2", "#991B1B", "#991B1B")
        + card(412, 150, 295, 340, "TOTP / Number Push", "Beats bots & spam; phishable", "#FFF7ED", "#B5540A", "#B5540A")
        + card(760, 150, 295, 340, "FIDO2 / WebAuthn", "Origin-bound -> beats AiTM too!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(150, 545, 820, 95, "Key Reality: Only Origin-Bound Asymmetric Keys Resist Live Reverse-Proxy Phishing", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "MFA Assurance Hierarchy: Telecom Codes vs. Apps vs. Cryptographic Origin Keys", d7))

    d8 = (
        card(70, 115, 460, 425, "BEFORE: Naive Push + AiTM Proxy", "Push bombing & proxy capture break MFA", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "3 AM Push Spam x50", "Exhausted admin hits Approve", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "Fake corp-sso.net Proxy", "Steals live 6-digit OTP + cookie", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: FIDO2 + Anti-Replay", "Domain mismatch aborts proxy instantly", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "Browser Origin != Real Corp", "Hardware key refuses to sign!", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "Number Match + Geo Alert", "Zero blind Approve taps possible", "#FFFFFF", "#0F756E", "#0F756E")
        + card(160, 580, 800, 90, "Result: Both Automated Fatigue Spam and Reverse-Proxy Phishing Fail Cleanly", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Defeating Push Fatigue Spam and Live Phishing Proxies", d8))

    d9 = (
        card(80, 155, 290, 195, "Blind Assistant", "Shouts 'Yes?' blindly", "#FEF2F2", "#991B1B", "#991B1B")
        + card(415, 155, 290, 195, "Number Match", "Read 2-digit screen code", "#FFF7ED", "#B5540A", "#B5540A")
        + card(750, 155, 290, 195, "HQ Door Key (FIDO)", "Only opens real HQ lock", "#ECFDF5", "#0F756E", "#0F756E")
        + card(110, 430, 900, 155, "Where the Analogy Breaks: Web Browsers Enforce TLS Origin Binding Instead of Human Eyes", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Armored Cash Pickup Analogy: Replacing Blind Confirmation With Origin-Bound Proof", d9))

    d10 = (
        card(75, 135, 300, 155, "Enrollment Guard", "Step-up before key add", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 135, 300, 155, "KMS Seed Vault", "AES-GCM wraps TOTP seed", "#FFF7ED", "#B5540A", "#B5540A")
        + card(745, 135, 300, 155, "Replay Watermark", "step <= prev_used block", "#ECFDF5", "#0F756E", "#0F756E")
        + card(150, 365, 390, 155, "Pre-Auth Token Gate", "Isolated from main API", "#FEF2F2", "#991B1B", "#991B1B")
        + card(580, 365, 390, 155, "Backup Code Hash", "Single-use Argon2 codes", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d10_parts.png", "Five Server Modules Protecting MFA Enrollment, Storage, Replay, and Fallback", d10))

    d11 = (
        card(70, 110, 185, 80, "User App", "PW + TOTP/Key", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "Auth Gate", "Pre-Auth Cookie", "#F2F5FA", "#475469", "#302E82")
        + card(600, 110, 185, 80, "MFA + Replay", "Redis CAS Check", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "Session API", "Mint Full Token", "#FFF7ED", "#B5540A", "#B5540A")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(162, 240, 427, 240, "1. Password Valid -> Issue mfa_pending token", "#1F3B8A", label_dy=-14)
        + arrow(162, 320, 427, 320, "2. Submit 6-digit TOTP / WebAuthn Assertion", "#0F756E", label_dy=-14)
        + arrow(427, 405, 692, 405, "3. KMS Decrypt Seed + Check step > prev_used", "#B5540A", label_dy=-14)
        + arrow(692, 495, 957, 495, "4. Upgrade Session (amr=['pwd','otp'], auth_time)", "#0F756E", label_dy=-14)
        + arrow(957, 575, 162, 575, "5. Burn Pending Token -> Access Granted", "#302E82", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step MFA Sequence With Isolated Pre-Auth State and Anti-Replay", d11))

    d12 = (
        card(90, 145, 420, 210, "RFC 6238 Dynamic Truncation", "HMAC-SHA1(seed, T//30) mod 10^6", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(610, 145, 420, 210, "Number-Matched Push", "Ties screen 2-digit nonce + IP city", "#ECFDF5", "#0F756E", "#0F756E")
        + card(140, 430, 840, 155, "Tools: pyotp / Duo / Okta Verify Separate Enrollment Secrets From Step-Up Telemetry", "", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "Inside RFC 6238 Code Generation and Number-Matched Push Prompts", d12))

    d13 = (
        card(65, 145, 225, 165, "Rate Limit (<5)", "Block online brute", "#FEF2F2", "#991B1B", "#991B1B")
        + card(320, 145, 225, 165, "+/- 1 Window", "Handle phone skew", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(575, 145, 225, 165, "step > prev_used", "Zero replay tolerance", "#ECFDF5", "#0F756E", "#0F756E")
        + card(830, 145, 225, 165, "Save Watermark", "Advance LAST_USED", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(290, 227, 320, 227) + arrow(545, 227, 575, 227) + arrow(800, 227, 830, 227)
        + card(150, 395, 820, 170, "Invariant: Valid 6-Digit Code Works Strictly Once Per User Clock Window", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d13_code.png", "Code Execution Path in verify_totp() Enforcing Anti-Replay and Rate Limits", d13))

    d14 = (
        card(90, 140, 440, 160, "Same Code Replayed at +5s", "Rejected via step <= prev_used", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 140, 440, 160, "5 Rapid Bad OTP Tries", "Locked out cleanly (rate limit)", "#FFF7ED", "#B5540A", "#B5540A")
        + card(90, 360, 440, 160, "Pre-Auth Token on API", "Rejected 401 cleanly", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 360, 440, 160, "Valid Step Once", "Watermark advances -> PASS", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d14_testing.png", "Negative Testing Matrix Covering Replay, Brute Force, and Session Isolation", d14))

    d15 = (
        card(90, 145, 430, 220, "Pre-Auth Session Confusion", "NEVER issue main cookie before MFA!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(600, 145, 430, 220, "KMS-Wrapped TOTP Seeds", "Plaintext seed leaks clone OTP forever", "#ECFDF5", "#0F756E", "#0F756E")
        + card(120, 435, 880, 155, "Architecture Rule: Keep Stage-1 Pending Tokens Cryptographically Distinct From Stage-2 Sessions", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Deep Security Boundaries: Pending-Token Isolation and Encrypted TOTP Vaults", d15))

    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Plaintext Seed", "DB read clones every user's OTP", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: Allow Code Replay", "30s eavesdropper logs right in", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: Skip MFA Flag Check", "Main cookie issued prematurely", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: Admin SMS Fallback", "SIM swap breaks hardware policy", "#FEF2F2", "#991B1B", "#991B1B")
        + card(180, 565, 760, 90, "Fix: Encrypt Seeds, Track Last Timestep, Isolate Pending State, Retire SMS", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Widespread MFA Bugs and Their Architectural Remedies", d16))

    d17 = (
        card(90, 140, 440, 195, "Auth Factors (2.3)", "Know / Have / Are classes", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 195, "Passkeys / FIDO2 (2.7)", "Phishing-proof MFA evolution", "#ECFDF5", "#0F756E", "#0F756E")
        + card(90, 405, 440, 195, "Account Recovery (2.8)", "Safe fallback if key lost", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "Rate Limiting (7.4)", "Caps 6-digit brute force", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d17_relatives.png", "How MFA Connects to Factor Taxonomy, Passkeys, Recovery, and Rate Limiting", d17))

    d18 = (
        card(75, 145, 300, 360, "TOTP App", "$0 cost; offline; stops bots", "#FFF7ED", "#B5540A", "#B5540A")
        + card(410, 145, 300, 360, "Number Push", "Fast mobile tap; stops bombing", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(745, 145, 300, 360, "FIDO2 Key / Passkey", "Stops live AiTM phishing too", "#ECFDF5", "#0F756E", "#0F756E")
        + card(140, 560, 840, 95, "Strategy: Mandate FIDO2 for Admins & Privileged Actions; Offer Passkey/TOTP Broadly", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Trade-Offs Across TOTP Apps, Number-Matched Push, and FIDO2 Keys", d18))

    d19 = (
        card(80, 150, 440, 180, "Q1: Why Avoid SMS MFA?", "SIM swap, SS7 & AiTM proxy", "#FEF2F2", "#991B1B", "#991B1B")
        + card(600, 150, 440, 180, "Q2: Stop TOTP Replay?", "Atomic last_used_timestep check", "#ECFDF5", "#0F756E", "#0F756E")
        + card(80, 390, 440, 180, "Q3: Stop Push Bombing?", "2-digit Number Matching + geo", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 390, 440, 180, "Q4: Encrypt TOTP Seeds?", "Yes—symmetric secret like PW", "#EEF2FF", "#1F3B8A", "#1F3B8A")
    )
    specs.append(("d19_interview.png", "Four Core System Design Interview Questions on Production MFA", d19))

    d20 = (
        card(100, 130, 920, 110, "1. Why must TOTP seeds be encrypted via KMS at rest?", "Symmetric secret lets attacker clone OTP", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. How do you block same-window TOTP replay?", "Track atomic last_used_timestep", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 410, 920, 110, "3. Why isolate mfa_pending cookies from main APIs?", "Stops Step-1 auth bypass bugs", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 550, 920, 110, "4. Which factor blocks real-time Evilginx phishing proxies?", "Origin-bound WebAuthn / FIDO2 keys", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.7 Passkeys (WebAuthn and FIDO2)", d20))

    d21 = (
        card(80, 160, 290, 220, "NIST SP 800-63B", "AAL2 / AAL3 Controls", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "RFC 6238 & 4226", "TOTP & HOTP Algorithm", "#FFF7ED", "#B5540A", "#B5540A")
        + card(750, 160, 290, 220, "CISA / WebAuthn", "Phishing-Resistant Keys", "#ECFDF5", "#0F756E", "#0F756E")
        + card(160, 450, 800, 130, "Three Standard Families Defining Multi-Factor Authentication", "NIST Assurance + IETF OTP Specs + FIDO2 Origin Binding", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative References Behind Modern MFA Architectures", d21))

    return specs


def main():
    specs = make_diagrams()
    assert len(specs) == 21
    run_topic_pipeline(
        slug=SLUG,
        heading_title=HEADING_TITLE,
        topic_code=TOPIC_CODE,
        catalog_table_idx=CAT_TABLE_IDX,
        catalog_row_idx=CAT_ROW_IDX,
        build_note_fn=build_note,
        diagram_specs=specs,
        svg_wrap_fn=svg_wrap,
        expected_tables=12,
    )


if __name__ == "__main__":
    main()
