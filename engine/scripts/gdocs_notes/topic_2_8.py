import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.8"
HEADING_TITLE = "2.8 Account recovery"
SLUG = "2_8"
CAT_TABLE_IDX = 1
CAT_ROW_IDX = 8


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from NIST SP 800-63B Section 6.1.2 (Lost Authenticators & Recovery), OWASP Forgot Password Cheat Sheet, Google / Apple Passkey Recovery Playbooks, and FIDO Alliance Recovery Recommendations.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Account recovery is the backup workflow that lets a legitimate user regain access when their primary authenticator (password, phone, TOTP app, or security key) is lost, stolen, or wiped. ", False),
        ("That is, even the strongest hardware MFA breaks if dropping a laptop in an airport permanently destroys an account—OR if a sloppy helpdesk recovery process hands the account to an attacker using a forged SMS.", False),
    ])
    b.add_body([
        ("The iron law of account recovery is ", False),
        ("Assurance Symmetry", True),
        (": the recovery path MUST maintain at least the same security resistance as regular login and initial Identity Proofing (Topic 2.1). ", False),
        ("In other words, putting a hardware YubiKey on an admin account is pointless if clicking 'Forgot Phone?' sends a clickable reset link to an old personal Gmail.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" real-world breaches rarely brute-force Argon2id or break WebAuthn cryptography. Instead, attackers target the softest recovery door—social-engineering support staff, hijacking SIM cards, or reusing password-reset tokens leaked in proxy logs.", False),
    ])
    b.add_diagram(1, "Assurance Symmetry: recovery strength must equal or exceed normal primary login assurance")
    b.add_callout("Key idea:", "Your entire system is strictly as secure as its weakest recovery channel: never downgrade an MFA/IAL2 account to email-only or SMS-only resets.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" the moment remote internet logins replaced IT helpdesk walk-ups, millions of forgotten passwords demanded automated self-service resets so support teams wouldn't drown.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" 1990s apps emailed users' plaintext passwords back (`Forgot Password` -> email raw password!), 2000s apps used static KBA security questions ('first pet's name'), 2010s moved to short-lived opaque reset links + SMS, and modern systems use ", False),
        ("single-use backup codes, multi-key redundancy, and IAL2 re-proofing", True),
        (".", False),
    ])
    b.add_table(
        [
            ["Era", "Recovery Method", "Why It Failed"],
            ["1990s", "Email plaintext password back to user", "Proved DB stored plaintext secrets & leaked over clear SMTP"],
            ["2000s", "Static security questions ('Mother's maiden name')", "Easily researched on public social media & darknet dumps"],
            ["2010s", "1-factor email link / SMS OTP reset", "Bypassed enrolled TOTP/WebAuthn MFA via single-channel hijack"],
            ["Modern", "Pre-registered backup keys + Argon2 codes + delay + IAL2 re-proof", "Preserves MFA/IAL2 assurance even after complete device loss"],
        ],
        [115.0, 240.0, 343.0],
    )
    b.add_diagram(2, "Four eras of account recovery from emailed plaintext passwords to symmetric MFA recovery")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" 'Account recovery' means restoring control of an existing identity state—not creating a new account—through an alternate ", False),
        ("high-trust binding ceremony", True),
        (" followed by revocation of lost keys.", False),
    ])
    b.add_table(
        [
            ["Term", "Literal Meaning", "Engineering Rule"],
            ["Password Reset", "Rotating only the 'Know' password secret", "Must NOT remove/skip enrolled MFA factors on the account!"],
            ["MFA Recovery / Re-Binding", "Replacing a lost phone/YubiKey ('Have')", "Requires backup code, secondary registered key, or IAL2 re-proofing"],
            ["Session Revocation", "Killing ALL old cookies & refresh tokens on reset", "Assumes the old phone or attacker might hold active tokens"],
            ["Recovery Cooling Delay", "24–72h waiting period + alerts on low-trust recovery", "Lets true owner abort an unauthorized reset before takeover completes"],
        ],
        [165.0, 235.0, 298.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant is ", False),
        ("'restore without weakening'", True),
        (". Every recovery ceremony simultaneously verifies alternate proof AND revokes lost device credentials cleanly.", False),
    ])
    b.add_callout("Caution:", "NEVER allow 'Forgot Password' email links to reset MFA or bypass an enrolled 2FA factor. Clicking a password-reset link proves you control an email inbox, NOT that you lost your hardware key legitimately.")
    b.add_diagram(3, "Why Password Reset vs. MFA Recovery require separate assurance tiers and immediate session kill")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("Account recovery bridges ", False),
        ("Identity Proofing (2.1)", True),
        (" and ", False),
        ("Session Revocation (3.8)", True),
        (" inside High-Level Design, with strict Low-Level cryptographic handling (hashed reset tokens, constant-time compare, Host header injection immunity, and atomic single-use deletion).", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Role Here", "Architectural Responsibility"],
            ["1. Requirements (Focus)", "Symmetric Policy", "Define recovery hierarchy by account risk (free consumer vs. admin vs. fintech)"],
            ["2. High-Level Design (Focus)", "IdP & Notifications", "Multi-device redundancy, cooling-off timers, email/push alerts, and full token kill"],
            ["3. Application Architecture", "Token & State Gate", "Keep reset flow separate from API auth; revoke all sessions inside reset commit"],
            ["4. Low-Level Design", "Token Hygiene", "Issue 256-bit random tokens, store SHA-256 hash only (TTL 15m), ignore Host header"],
        ],
        [185.0, 145.0, 368.0],
    )
    b.add_diagram(4, "System design placement: recovery assurance tiers, cooling-off queues, and atomic token revocation")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_table(
        [
            ["Scenario", "Safe Recovery Pattern", "What to Ban Explicitly"],
            ["Consumer Account (Password Only)", "SHA-256-hashed 15-min email token + generic response + kill sessions", "Ban clickable GET auto-confirm on corporate email scanners!"],
            ["MFA-Enabled SaaS Account", "Require Secondary Key OR Single-Use Argon2 Backup Code after email link", "NEVER let email reset drop enrolled MFA automatically"],
            ["Lost All Devices (IAL2 Banking)", "Trigger full Government ID + 3D Liveness re-proofing (2.1) + 24h delay", "Ban helpdesk agent verbal 'DOB + last 4 SSN' overrides"],
            ["Enterprise Workforce Staff", "Peer/Manager attestation + IT Video Call + Corporate IdP Helpdesk ticket", "Self-service unverified reset for root/cloud admins"],
        ],
        [180.0, 265.0, 253.0],
    )
    b.add_diagram(5, "Four recovery playbooks tailored across consumer apps, MFA accounts, banks, and corporate IT")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_table(
        [
            ["Term", "Plain Definition", "Key Security Rule"],
            ["Hashed Reset Token", "256-bit random URL secret whose SHA-256 digest lives in DB", "If backup/DB read occurs, attackers still cannot forge reset links"],
            ["Assurance Symmetry", "Recovery checks must equal normal login/proofing difficulty", "AAL2 login demands AAL2 recovery (backup code, 2nd key, or IAL2)"],
            ["Email Scanner Prefetch", "Security gateways auto-HEAD/GET URLs inside emails to check spam", "Use POST confirmation button on landing page—never consume token on GET!"],
            ["Host Header Poisoning", "Building reset URLs from untrusted HTTP Host: evil.com header", "Hardcode canonical BASE_URL from trusted server config ONLY"],
        ],
        [165.0, 265.0, 268.0],
    )
    b.add_diagram(6, "Four critical recovery concepts: Hashed Tokens, Symmetry, Anti-Prefetch POST, and Static Host URL")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("A sound recovery subsystem respects a clear hierarchy from lowest-friction self-service to highest-assurance out-of-band identity re-proofing:", False),
    ])
    b.add_table(
        [
            ["Tier", "Proof Required", "Survives Total Device Loss?", "Takeover Resistance"],
            ["Tier 1: Second Registered Factor", "User still holds YubiKey #2, work laptop, or synced Passkey", "Partial (1 device lost)", "Very High (Phishing-proof)"],
            ["Tier 2: Offline Argon2 Backup Codes", "User enters stored 12-char printable sheet code", "Yes (offline paper)", "High (Single-use hashed)"],
            ["Tier 3: Email + Cooling Wait Period", "Email token + mandatory 48h notice alert to old devices/phone", "Yes", "Moderate (owner can cancel)"],
            ["Tier 4: Symmetric IAL2 Re-Proofing", "Fresh Doc + 3D Liveness vs. original HMAC blind ID hash", "Yes", "Highest (proves same human)"],
        ],
        [170.0, 225.0, 145.0, 158.0],
    )
    b.add_diagram(7, "Four-tier recovery ladder balancing broken-phone survival with takeover resistance")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("A fintech user protects their account with a strong password plus an authenticator TOTP app. An attacker phishes ONLY the user's webmail password, clicks ", False),
        ("'Forgot Password -> Can't access your TOTP app?'", True),
        (" on the fintech portal, clicks an unguarded reset link, and the poorly designed recovery flow resets the password AND clears MFA—draining $25,000 while bypassing 2FA entirely.", False),
    ])
    b.add_body([
        ("Notice the second trap too: ", False),
        ("Host Header Poisoning", True),
        ("! If ", False),
        ("POST /forgot-password", True),
        (" builds ", False),
        ("f'https://{request.headers[\"Host\"]}/reset?tok={token}'", True),
        (", an attacker fires a reset request for ", False),
        ("victim@corp.com", True),
        (" with ", False),
        ("Host: attacker.evil", True),
        (", tricking the victim's inbox into mailing the valid secret reset token straight to ", False),
        ("attacker.evil", True),
        (" on click!", False),
    ])
    b.add_diagram(8, "Before vs. After: blocking MFA bypass recovery and Host-header phishing leaks cleanly")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of ", False),
        ("losing your house keys while traveling", True),
        (". You don't leave a spare key hanging on your front doorknob (weak security question). You either use a ", False),
        ("spare key left with a trusted friend", True),
        (" (secondary hardware key / backup code sheet in your home safe) or show up at the building manager's office with your ", False),
        ("government passport in person", True),
        (" (IAL2 biometric re-proofing), after which the locksmith ", False),
        ("re-keys the deadbolt immediately", True),
        (" so whoever found your old keys cannot walk in tonight.", False),
    ])
    b.add_diagram(9, "Locked-out house analogy: spare safe key, landlord ID check, and mandatory deadbolt re-keying")
    b.add_callout("Where the analogy breaks:", "Digital password resets don't automatically lock out whoever already sits inside your living room unless your recovery commit explicitly revokes ALL existing refresh tokens and session IDs.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Part", "Core Job", "Failure-Proof Design"],
            ["1. Generic Request Endpoint", "Responds 'If email exists, reset sent' in constant time", "Zero user enumeration; per-IP + per-email throttle"],
            ["2. Canonical Hashed Token Store", "Stores SHA-256(token) + 15-min expiry + single-use flag", "Hardcoded CANONICAL_BASE_URL (ignores Host headers)"],
            ["3. POST Confirmation Gate", "Shows form on GET; verifies & burns token ONLY on POST", "Stops antivirus link scanners from consuming user tokens"],
            ["4. Recovery Factor Gate", "Preserves MFA requirement (requires 2nd key / backup code / IAL2)", "Never silently strips MFA via single email link"],
            ["5. Full Session & Token Terminator", "Revokes every active session + refresh token + emits security alert", "Sets password_changed_at & alerts user via email + push"],
        ],
        [180.0, 260.0, 258.0],
    )
    b.add_diagram(10, "Five modular server components executing non-enumerating, hashed-token, session-revoking recovery")

    b.add_h3("1. Non-Enumerating Request Gate")
    b.add_body([
        ("Always return ", False),
        ("HTTP 200 {'message': 'If that email exists, check your inbox'}", True),
        (" whether registered or not, and offload mail sending to a background worker queue so HTTP response latency doesn't reveal registered accounts.", False),
    ])
    b.add_h3("2. Hashed Single-Use Token & Static Link Builder")
    b.add_body([
        ("Generate ", False),
        ("token = secrets.token_urlsafe(32)", True),
        (", persist ONLY ", False),
        ("sha256(token)", True),
        (" with a 15-minute TTL, and assemble links strictly with your environment constant ", False),
        ("APP_BASE_URL", True),
        ("—ignoring ", False),
        ("X-Forwarded-Host", True),
        (" and ", False),
        ("Host", True),
        (" headers completely.", False),
    ])
    b.add_h3("3. Symmetric MFA Factor Preservation")
    b.add_body([
        ("If the account has MFA enabled, resetting the forgotten password ONLY satisfies the 'Know' factor: the user must STILL supply a ", False),
        ("backup code", True),
        (", a ", False),
        ("secondary registered passkey", True),
        (", or complete ", False),
        ("IAL2 re-proofing + cooling delay", True),
        (" to replace lost devices.", False),
    ])
    b.add_h3("4. Atomic Session & Refresh Kill")
    b.add_body([
        ("Inside the exact SQL transaction that updates the new Argon2id hash, revoke ALL refresh tokens and increment ", False),
        ("token_version", True),
        (" / clear Redis sessions—then send a notification alerting every enrolled email and device that credentials changed.", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. Constant-Time Request: ", True), ("User clicks Forgot Password; API returns generic 200 immediately and queues hashed token using hardcoded CANONICAL_BASE_URL.", False)],
        [("2. User Clicks Link (GET Renders Form): ", True), ("Corporate spam scanners pre-checking GET leave the token completely untouched!", False)],
        [("3. Asymmetric Verification (POST): ", True), ("User submits POST with token + backup code (or secondary passkey if MFA active) + new password.", False)],
        [("4. Atomic Burn & Commit: ", True), ("DB verifies SHA-256(token), TTL, and unused flag atomically, saves new Argon2id password, and deletes token.", False)],
        [("5. Global Revocation & Alert: ", True), ("Kill every existing active cookie/refresh token across all devices and send alert email.", False)],
    ])
    b.add_diagram(11, "Five-step safe recovery ceremony surviving corporate link scanners and killing old sessions")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Real identity suites (WorkOS, Auth0, Cognito, Clerk, Keycloak) combine ", False),
        ("hashed short-lived action tickets", True),
        (", ", False),
        ("rate-limited SendGrid/SES delivery", True),
        (", and ", False),
        ("multi-authenticator enrollment prompts", True),
        (". Apple iCloud Account Recovery and Google Workspace explicitly push recovery contacts + 28-character offline recovery keys + hardware second keys so even total phone theft never drops users onto insecure SMS resets.", False),
    ])
    b.add_diagram(12, "How Auth0, Cognito, and Apple/Google manage hashed tickets, multiple keys, and recovery keys")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_code([
        "import hashlib, hmac, secrets, time",
        "",
        "APP_BASE_URL = 'https://app.acme.com'  # trusted constant; NEVER read Host header!",
        "RESET_TOKENS: dict[str, dict] = {}     # sha256(tok) -> {'user': str, 'exp': int, 'used': False}",
        "SESSIONS: dict[str, set[str]] = {'u_1': {'sess_old_1', 'sess_old_2'}}",
        "MFA_ENABLED = {'u_1': True}",
        "BACKUP_CODES = {'u_1': {'code_hash_abc'}}",
        "",
        "def create_reset_link(user_id: str) -> str:",
        "    raw_tok = secrets.token_urlsafe(32)",
        "    tok_hash = hashlib.sha256(raw_tok.encode()).hexdigest()",
        "    RESET_TOKENS[tok_hash] = {'user': user_id, 'exp': int(time.time()) + 900, 'used': False}",
        "    return f'{APP_BASE_URL}/reset-password?t={raw_tok}'",
        "",
        "def complete_reset(raw_tok: str, backup_code: str | None = None):",
        "    tok_hash = hashlib.sha256(raw_tok.encode()).hexdigest()",
        "    rec = RESET_TOKENS.get(tok_hash)",
        "    if not rec or rec['used'] or rec['exp'] < int(time.time()):",
        "        raise PermissionError('invalid or expired reset token')",
        "    uid = rec['user']",
        "    if MFA_ENABLED.get(uid):",
        "        if not backup_code or backup_code not in BACKUP_CODES.get(uid, set()):",
        "            raise PermissionError('valid backup code or secondary factor required to complete recovery')",
        "        BACKUP_CODES[uid].remove(backup_code)",
        "    rec['used'] = True",
        "    SESSIONS[uid].clear()  # kill ALL old cookies & refresh tokens immediately!",
        "    return {'status': 'reset_complete', 'sessions_revoked': True}",
    ])
    b.add_diagram(13, "Code flow enforcing hardcoded host URL, SHA-256 hashed tokens, MFA preservation, and session clear")
    b.add_table(
        [
            ["Line(s)", "Construct", "Attack Stopped"],
            ["3, 13", "APP_BASE_URL hardcoded", "Eliminates Host Header Poisoning redirecting reset emails to attacker"],
            ["10-12", "secrets.token_urlsafe(32) -> sha256(tok)", "Prevents token theft from read-only DB leaks + ensures 15-min TTL"],
            ["18-19", "if not rec or rec['used'] or expired", "Enforces strict single-use burn and short expiry"],
            ["21-24", "if MFA_ENABLED[uid]: require backup_code", "Prevents email password resets from bypassing enrolled 2FA"],
            ["26", "SESSIONS[uid].clear()", "Evicts any active hijacker immediately upon reset completion"],
        ],
        [100.0, 260.0, 338.0],
    )
    b.add_body([
        ("Using it:", True),
        (" calling ", False),
        ("complete_reset(tok)", True),
        (" without ", False),
        ("backup_code", True),
        (" for an MFA-enrolled user fails closed immediately; providing valid ", False),
        ("'code_hash_abc'", True),
        (" consumes the backup code once, burns the reset token, and clears every old session.", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_table(
        [
            ["Attack / Failure Case", "Fail-Closed Rule", "Unit Test Assertion"],
            ["Host: evil.com header sent to /forgot", "Ignored completely; uses APP_BASE_URL only", "Check returned reset link always starts with https://app.acme.com"],
            ["MFA user submits reset WITHOUT backup/2nd factor", "Block password overwrite cleanly", "complete_reset(tok, None) -> PermissionError('backup code...')"],
            ["Reset token replayed twice", "Second submit fails cleanly via rec['used']", "2nd complete_reset() -> PermissionError"],
            ["Successful reset leaves old cookie alive", "FORBIDDEN—must wipe SESSIONS[uid]", "assert len(SESSIONS['u_1']) == 0 post-reset"],
        ],
        [185.0, 245.0, 268.0],
    )
    b.add_code([
        "def test_recovery_symmetry_and_revocation():",
        "    SESSIONS['u_1'] = {'s1', 's2'}; BACKUP_CODES['u_1'] = {'bc_1'}",
        "    link = create_reset_link('u_1')",
        "    assert link.startswith('https://app.acme.com/')",
        "    tok = link.split('t=')[1]",
        "    try:",
        "        complete_reset(tok, None)  # MFA user cannot skip backup factor!",
        "        assert False",
        "    except PermissionError:",
        "        pass",
        "    res = complete_reset(tok, 'bc_1')",
        "    assert res['sessions_revoked'] and len(SESSIONS['u_1']) == 0",
    ])
    b.add_diagram(14, "Automated negative tests verifying MFA preservation, session wipe, and static base URL")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Watch out for ", False),
        ("Corporate Email Link Prefetch Scanners (Microsoft Defender SafeLinks / Proofpoint)", True),
        (" and ", False),
        ("Silent Password Reset Token Referrer Leaks", True),
        (". Enterprise mail gateways follow every HTTPS URL inside incoming emails automatically within seconds: if ", False),
        ("GET /reset?t=..." , True),
        (" executes the reset immediately on GET, the scanner consumes the user's single-use token before the human even clicks! Always make ", False),
        ("GET", True),
        (" only render the confirmation page and require a ", False),
        ("POST", True),
        (" form submit to burn the token—plus set ", False),
        ("Referrer-Policy: no-referrer", True),
        (" so no external script/analytics image on the reset page receives the secret query token.", False),
    ])
    b.add_diagram(15, "Deep web hazards: antivirus GET-prefetch token consumption and Referrer-Policy query leaks")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Using Password Reset email links to wipe MFA automatically: ", True), ("Instant 2FA bypass if a user's email inbox is compromised.", False)],
        [("2. Storing plaintext reset tokens in the database: ", True), ("Any read-only SQL leak lets attackers reset every account with pending tokens.", False)],
        [("3. Building reset links from HTTP request.headers['Host']: ", True), ("Classic Host Header Poisoning sends valid reset links to attacker servers.", False)],
        [("4. Forgetting to kill old sessions + refresh tokens upon password reset: ", True), ("Attackers holding valid stolen session cookies stay logged in indefinitely.", False)],
    ])
    b.add_diagram(16, "Four classic account-recovery vulnerabilities and their immediate engineering fixes")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_table(
        [
            ["Related Topic", "Relationship to Account Recovery"],
            ["Identity Proofing (2.1)", "Required for high-assurance recovery when BOTH password and all MFA devices are lost"],
            ["Multi-Factor Authentication (2.6)", "Requires secondary backup codes / keys so recovery matches MFA strength"],
            ["Passkeys / WebAuthn (2.7)", "Synced cloud passkeys cut accidental lost-device recoveries drastically"],
            ["Revocation & Introspection (3.8)", "Powers instant global logout of all old cookies/refresh tokens after reset"],
        ],
        [205.0, 493.0],
    )
    b.add_diagram(17, "How Account Recovery links Day-1 Identity Proofing, Backup MFA, Synced Passkeys, and Session Kill")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Recovery Strategy", "Conversion / UX", "Security Risk", "Best Use Case"],
            ["Multiple Enrolled Passkeys + Backup Codes", "Fast instant self-recovery if 1 key kept", "Very low (symmetric MFA strength)", "All modern SaaS, developer, and personal security accounts"],
            ["Email + Cooling Period (48–72h) + Alerts", "Slow wait; prevents silent instant theft", "Medium (requires mailbox ownership)", "Consumer apps without formal government ID proofing"],
            ["IAL2 Doc + 3D Liveness Re-Proofing (2.1)", "Highest friction + ~$1–$3 vendor check", "Lowest (proves original physical human)", "Neobanks, crypto vaults, high-value payouts"],
            ["Helpdesk Manual Unverified Reset", "Human warmth; prone to pretext social scams", "CRITICAL if unverified", "Only with strict video/out-of-band corporate attestation"],
        ],
        [185.0, 170.0, 170.0, 173.0],
    )
    b.add_diagram(18, "Trade-offs comparing multi-key redundancy, cooling-off delays, IAL2 re-proofing, and helpdesks")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("Why is allowing an email password reset link to disable 2FA a critical vulnerability? ", True), ("It violates Assurance Symmetry: an attacker who only hijacks an old email account bypasses your entire TOTP/FIDO2 defense cleanly.", False)],
        [("What happens if an enterprise mail gateway prefetches your GET /reset?token=... link? ", True), ("If your server marks tokens 'used' on GET, the scanner invalidates the token before the human user can even open the page. Always verify and consume tokens only inside POST.", False)],
        [("Explain Host Header Poisoning during password recovery and how to prevent it. ", True), ("Constructing reset URLs dynamically from HTTP Host/X-Forwarded-Host lets attackers mail valid reset links pointing to evil domains. Always read the base URL from trusted server config.", False)],
        [("How do you safely recover an IAL2 neobank user who dropped their ONLY smartphone into the ocean? ", True), ("Require symmetric re-proofing (fresh Gov ID + 3D liveness matched against their original onboarding HMAC national-ID blind index), revoke all old tokens, and trigger an alert/cooling delay.", False)],
    ])
    b.add_diagram(19, "Four key interview topics covering recovery symmetry, link scanners, Host injection, and total loss")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("What is 'Assurance Symmetry' in account recovery? (Recovery strength must never fall below normal login/proofing assurance.)", False)],
        [("2. ", True), ("Why store SHA-256(reset_token) instead of the raw token, and verify ONLY on POST? (Protects DB dumps + defeats email link scanners.)", False)],
        [("3. ", True), ("What happens to active cookies and refresh tokens the instant recovery finishes? (Every existing session/token must be revoked.)", False)],
        [("4. ", True), ("Why MUST reset links never read request.headers['Host']? (Prevents Host Header Poisoning leaking tokens to imposter sites.)", False)],
    ])
    b.add_diagram(20, "Four-point mastery check before moving to 2.9 OS, SSH, Kerberos and database authentication")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Guide", "Author / Body", "Key Insight"],
            ["NIST SP 800-63B Section 6.1.2", "NIST", "Lost authenticator recovery assurance parity rules"],
            ["OWASP Forgot Password Cheat Sheet", "OWASP", "Generic responses, hashed short-lived tokens, POST verification"],
            ["Google / FIDO Passkey Recovery Whitepaper", "FIDO Alliance", "Multi-device sync, backup keys, and cross-ecosystem recovery"],
            ["PortSwigger Host Header Attacks", "PortSwigger Web Academy", "Real-world password reset Host-poisoning exploits and defenses"],
        ],
        [200.0, 175.0, 323.0],
    )
    b.add_diagram(21, "Authoritative guidelines governing resilient, non-downgrading account recovery")

    return b


def make_diagrams():
    specs = []
    d1 = (
        card(90, 145, 420, 210, "Primary Path: Passkey / MFA", "Strong AAL2 / AAL3 defense", "#ECFDF5", "#0F756E", "#0F756E")
        + card(610, 145, 420, 210, "Recovery Path (Must Match!)", "Backup keys / codes / IAL2 re-proof", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_shield(820, 190, "#1F3B8A"))
        + arrow(510, 250, 610, 250, ">= strength", "#1F3B8A", label_dy=-16)
        + card(120, 425, 880, 155, "Iron Rule: Weak Email/SMS Recovery Instantly Neutralizes Hardware Key Logins", "", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d01_concept.png", "Assurance Symmetry: Recovery Must Match or Exceed Primary Authenticator Strength", d1))

    d2 = (
        card(55, 145, 225, 165, "1990s: Plain Email", "Emailed raw password", "#FEF2F2", "#991B1B", "#991B1B")
        + card(320, 145, 225, 165, "2000s: KBA Quiz", "Public trivia broken", "#FEF2F2", "#991B1B", "#991B1B")
        + card(585, 145, 225, 165, "2010s: SMS / Link", "Bypassed enrolled 2FA", "#FFF7ED", "#B5540A", "#B5540A")
        + card(850, 145, 215, 165, "Modern: Symmetric", "Backup keys + IAL2", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(130, 405, 860, 165, "Evolution: Stopping Attackers From Abusing Self-Service Support as a Backdoor", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Four Eras of Account Recovery From Emailed Passwords to Symmetric MFA Recovery", d2))

    d3 = (
        card(75, 145, 290, 195, "Password Reset", "Rotates 'Know' ONLY", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 145, 290, 195, "MFA Recovery", "Requires code / IAL2", "#ECFDF5", "#0F756E", "#0F756E")
        + card(755, 145, 290, 195, "Global Session Kill", "Evicts stolen devices", "#FEF2F2", "#991B1B", "#991B1B")
        + card(110, 415, 900, 165, "Critical Separation: Forgot-Password Links Must Never Strip Active 2FA Protections", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d03_name.png", "Separating Password Rotation From MFA Recovery and Global Session Revocation", d3))

    d4 = (
        card(130, 110, 860, 115, "1. Requirements (Focus): Symmetric Risk Hierarchy & Cooling Delays", "Match consumer, admin, and banking recovery to blast radius", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 225, 560, 270)
        + card(130, 275, 860, 115, "2. HLD Integration: Links to Proofing (2.1) & Session Revocation (3.8)", "Sends alerts to old devices & kills all active refresh tokens atomically", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(560, 390, 560, 435)
        + card(130, 440, 860, 110, "3. LLD Security: SHA-256 Hashed Tokens + Static Base URL + POST Only", "Stops SQL-leak replay, Host poisoning, and link-scanner consumption", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "System Design Placement Across Recovery Policy, Revocation, and Token Hashing", d4))

    d5 = (
        card(85, 130, 440, 175, "1FA Consumer Web", "Hashed 15m Email POST + Wipe", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 130, 440, 175, "MFA SaaS Account", "Email + 2nd Key / Backup Code", "#ECFDF5", "#0F756E", "#0F756E")
        + card(85, 365, 440, 175, "IAL2 Fintech (All Lost)", "Fresh ID + 3D Liveness + 24h Wait", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 365, 440, 175, "Corporate Workforce", "IT Video + Manager Approval", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Never Expose Unverified Self-Service Resets on Admin or Banking Accounts", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Four Practical Account-Recovery Flows Scaled by Assurance Need", d5))

    d6 = (
        card(85, 135, 440, 185, "Hashed Reset Token", "Save SHA-256(token) in DB", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 135, 440, 185, "Assurance Symmetry", "Recovery >= normal login bar", "#ECFDF5", "#0F756E", "#0F756E")
        + card(85, 385, 440, 185, "No GET Consumption", "Burn token ONLY on HTTP POST", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 385, 440, 185, "Static APP_BASE_URL", "Ignore untrusted Host headers", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d06_basics.png", "Four Core Implementation Rules Preventing Reset Hijacks and Prefetch Failures", d6))

    d7 = (
        card(55, 155, 225, 290, "Tier 1: 2nd Key", "Hardware spare", "#ECFDF5", "#0F756E", "#0F756E")
        + card(315, 155, 225, 290, "Tier 2: Backup Code", "Offline Argon2 sheet", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(575, 155, 225, 290, "Tier 3: 48h Delay", "Notice + abort option", "#FFF7ED", "#B5540A", "#B5540A")
        + card(835, 155, 225, 290, "Tier 4: IAL2 Doc", "Fresh ID + Liveness", "#F2F5FA", "#475469", "#302E82")
        + card(140, 505, 840, 100, "Fallback Progression: Prefer Enrolled Backup Keys First; Escalate to IAL2 Re-Proof on Total Loss", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Four-Tier Recovery Assurance Hierarchy When One or All Devices Are Lost", d7))

    d8 = (
        card(70, 115, 460, 425, "BEFORE: Weak Reset + Host Trap", "Email link wipes MFA; Host leaks URL", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "Host: attacker.evil", "Mailed secret link leaks out!", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "Forgot-PW Clears TOTP", "2FA bypassed silently", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: Hardened Symmetric Flow", "Static URL, MFA intact, instant wipe", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "Hardcoded APP_BASE_URL", "Untrusted Host ignored totally", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "Requires Backup / 2nd Key", "Kills all active sessions cleanly", "#FFFFFF", "#0F756E", "#0F756E")
        + card(160, 580, 800, 90, "Outcome: Real Users Recover Smoothly While Attackers Hit Locked Gates", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Closing MFA Recovery Bypass and Host-Poisoning Exploits", d8))

    d9 = (
        card(75, 155, 290, 195, "Safe Backup Key", "Argon2 printable code", "#ECFDF5", "#0F756E", "#0F756E")
        + card(415, 155, 290, 195, "Landlord Passport", "IAL2 re-proofing", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(755, 155, 290, 195, "Re-Key Deadbolt", "Revoke old sessions!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(110, 430, 900, 155, "Where the Analogy Breaks: Digital Lockouts Require Killing Existing Session Tokens Globally", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Locked-Out House Analogy: Trusted Spare Key, Passport Check, and Deadbolt Re-Key", d9))

    d10 = (
        card(75, 135, 300, 155, "Non-Enum Request", "Always returns generic 200", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 135, 300, 155, "SHA-256 Token Vault", "Static Base URL + 15m TTL", "#ECFDF5", "#0F756E", "#0F756E")
        + card(745, 135, 300, 155, "POST Burn Gate", "Safe vs link scanners", "#FFF7ED", "#B5540A", "#B5540A")
        + card(150, 365, 390, 155, "MFA Recovery Gate", "Preserves backup / IAL2", "#F2F5FA", "#475469", "#302E82")
        + card(580, 365, 390, 155, "Session Terminator", "Revokes all cookies + alert", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d10_parts.png", "Five Core Modules Executing Safe End-to-End Account Recovery", d10))

    d11 = (
        card(70, 110, 185, 80, "User Browser", "Forgot Flow", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "Recovery API", "Static Host", "#F2F5FA", "#475469", "#302E82")
        + card(600, 110, 185, 80, "Token + MFA", "POST Verify", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "Session Store", "Global Wipe", "#FEF2F2", "#991B1B", "#991B1B")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(162, 240, 427, 240, "1. POST /forgot -> Generic 200 (Hash token)", "#1F3B8A", label_dy=-14)
        + arrow(162, 320, 427, 320, "2. GET /reset -> Form only (Prefetch-safe!)", "#0F756E", label_dy=-14)
        + arrow(162, 405, 692, 405, "3. POST /reset (Token + Backup Code + New PW)", "#B5540A", label_dy=-14)
        + arrow(692, 495, 957, 495, "4. Burn SHA-256 Token + SESSIONS.clear()", "#991B1B", label_dy=-14)
        + arrow(957, 575, 162, 575, "5. Send Security Alert + Require Fresh Login", "#302E82", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step Safe Recovery Sequence Surviving Scanners and Revoking Sessions", d11))

    d12 = (
        card(90, 145, 420, 210, "Auth0 / Cognito / WorkOS", "Hashed action tickets + MFA policy", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(610, 145, 420, 210, "Apple / Google Recovery", "Recovery contacts + 28-char key", "#ECFDF5", "#0F756E", "#0F756E")
        + card(140, 430, 840, 155, "Industry Best Practice: Issue Backup Codes on Day-1 Enrollment & Avoid Unverified Support Overrides", "", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "How Modern IdPs and Device Ecosystems Engineer Out-of-Band Recovery", d12))

    d13 = (
        card(65, 145, 225, 165, "Static Base URL", "Zero Host header", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(320, 145, 225, 165, "SHA-256(tok)", "Check TTL + unused", "#ECFDF5", "#0F756E", "#0F756E")
        + card(575, 145, 225, 165, "Backup Check", "Keep MFA intact", "#FFF7ED", "#B5540A", "#B5540A")
        + card(830, 145, 225, 165, "SESSIONS.clear", "Kick old devices", "#FEF2F2", "#991B1B", "#991B1B")
        + arrow(290, 227, 320, 227) + arrow(545, 227, 575, 227) + arrow(800, 227, 830, 227)
        + card(140, 395, 840, 170, "Invariant: complete_reset() Without Valid Backup Factor Raises PermissionError", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d13_code.png", "Code Pipeline Mapping Static Host, Hashed Token Burn, MFA Check, and Session Clear", d13))

    d14 = (
        card(90, 140, 440, 160, "Host: evil.com Ignored", "URL stays https://app.acme.com", "#ECFDF5", "#0F756E", "#0F756E")
        + card(590, 140, 440, 160, "MFA Without Backup Code", "Reset rejected cleanly!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 360, 440, 160, "Token Replayed Twice", "2nd try rejected by used=True", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 360, 440, 160, "Post-Reset Old Sessions", "Verified empty SESSIONS[uid]==0", "#EEF2FF", "#1F3B8A", "#1F3B8A")
    )
    specs.append(("d14_testing.png", "Automated Security Tests Confirming Static Base URL, MFA Lock, and Session Clear", d14))

    d15 = (
        card(90, 145, 430, 220, "Defender SafeLinks / Proofpoint", "Prefetches GET URLs -> use POST!", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 145, 430, 220, "Referrer-Policy: no-referrer", "Blocks ?t=... leaking to 3rd parties", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(120, 435, 880, 155, "Defense-in-Depth: Combine Separate Confirmation Page POST With Strict Referrer Policy", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Web Edge Cases: Email Link Scanner Prefetching and Secret Query Referrer Leaks", d15))

    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Reset Wipes MFA", "Hijacked email breaks 2FA!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: Plain DB Tokens", "Read leak resets all accounts", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: Read Host Header", "Poisons password reset emails", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: Leave Cookies Live", "Attacker keeps active session!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(180, 565, 760, 90, "Fix: Hash Tokens, Lock Base URL, Preserve MFA, and Kill All Sessions on Commit", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Critical Account-Recovery Vulnerabilities and Their Concrete Fixes", d16))

    d17 = (
        card(90, 140, 440, 195, "Identity Proofing (2.1)", "IAL2 fallback on total loss", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 195, "MFA & Backup Codes (2.6)", "Primary redundancy layer", "#ECFDF5", "#0F756E", "#0F756E")
        + card(90, 405, 440, 195, "Synced Passkeys (2.7)", "Cuts accidental loss vastly", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "Revocation (3.8)", "Clears old tokens on reset", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d17_relatives.png", "How Account Recovery Connects to Proofing, MFA Backup Codes, Passkeys, and Revocation", d17))

    d18 = (
        card(75, 145, 300, 360, "Multi-Key + Codes", "Fastest safe self-recovery", "#ECFDF5", "#0F756E", "#0F756E")
        + card(410, 145, 300, 360, "48h Cooling Delay", "Low cost; catches hijack alerts", "#FFF7ED", "#B5540A", "#B5540A")
        + card(745, 145, 300, 360, "IAL2 Re-Proofing", "Highest trust on full wipe", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(140, 560, 840, 95, "Tiered Strategy: Encourage 2 Keys/Synced Passkeys First; Escalate Total Loss Safely", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Trade-Offs Comparing Redundant Keys, Cooling-Off Timers, and IAL2 Re-Proofing", d18))

    d19 = (
        card(80, 150, 440, 180, "Q1: Why Keep MFA on Reset?", "Maintains Assurance Symmetry", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 150, 440, 180, "Q2: Stop Link Scanners?", "Consume token ONLY on POST", "#ECFDF5", "#0F756E", "#0F756E")
        + card(80, 390, 440, 180, "Q3: Host Header Attack?", "Hardcode APP_BASE_URL constant", "#FEF2F2", "#991B1B", "#991B1B")
        + card(600, 390, 440, 180, "Q4: Recover Lost Ocean Phone?", "Symmetric IAL2 + full session wipe", "#FFF7ED", "#B5540A", "#B5540A")
    )
    specs.append(("d19_interview.png", "Four Core Interview Questions on Symmetric Account Recovery Engineering", d19))

    d20 = (
        card(100, 130, 920, 110, "1. Define Assurance Symmetry for recovery flows?", "Recovery bar >= primary login/proofing", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. Why store SHA-256(token) and consume ONLY on POST?", "Stops DB read abuse + SafeLinks bugs", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 410, 920, 110, "3. Why ignore HTTP Host when building reset links?", "Prevents Host Header Poisoning", "#FEF2F2", "#991B1B", "#991B1B")
        + card(100, 550, 920, 110, "4. What happens to old sessions upon reset commit?", "Global session & refresh token wipe", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.9 OS, SSH, Kerberos & DB Auth", d20))

    d21 = (
        card(80, 160, 290, 220, "NIST SP 800-63B", "Section 6.1.2 Parity Rules", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "OWASP Reset Sheet", "Hashed POST Tokens", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 160, 290, 220, "PortSwigger / FIDO", "Host Attacks & Key Sync", "#FFF7ED", "#B5540A", "#B5540A")
        + card(160, 450, 800, 130, "Authoritative Specs Governing Secure, Non-Downgrading Account Recovery", "NIST Guidelines + OWASP Token Hygiene + FIDO Playbooks", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative References Behind Modern Account Recovery Design", d21))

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
