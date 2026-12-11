import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.3"
HEADING_TITLE = "2.3 The authentication factors"
SLUG = "2_3"
CAT_TABLE_IDX = 1
CAT_ROW_IDX = 3


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from NIST SP 800-63B (Authentication and Lifecycle Management), FIDO2 / WebAuthn Level 2, IETF RFC 4226 / RFC 6238 (HOTP & TOTP), and ISO/IEC 29115 Authentication Factors taxonomy.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Authentication factors are independent categories of evidence that prove a returning caller controls an enrolled identity. ", False),
        ("Classic security groups them into three primary families: ", False),
        ("Something you know", True),
        (" (secrets stored in memory, like passwords or PINs), ", False),
        ("Something you have", True),
        (" (physical or cryptographic objects in your possession, like hardware security keys, phone TOTP seeds, or smartcards), and ", False),
        ("Something you are", True),
        (" (inherence/biometrics derived from biological traits, like Face ID, Touch ID, or iris scans). ", False),
        ("That is, two secrets from the SAME category—such as a password plus your mother's maiden name—are still single-factor authentication, NOT multi-factor.", False),
    ])
    b.add_body([
        ("Crucially, modern cloud IAM also tracks two contextual supporting signals—", False),
        ("Somewhere you are", True),
        (" (network/GPS location) and ", False),
        ("Something you do", True),
        (" (keystroke cadence or behavioral telemetry)—to adjust risk scores rather than stand alone as primary authenticators. ", False),
        ("In other words, primary factors establish cryptographic proof of possession or knowledge, while contextual factors spot impossible travel or bot behavior silently.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" attacks fail differently across categories. ", False),
        ("By this I mean, a database leak or phishing form steals 'something you know' remotely at zero hardware cost, whereas stealing 'something you have' requires physically capturing a non-exportable hardware key—so combining independent factor families forces an attacker to break two completely different barriers at once.", False),
    ])
    b.add_diagram(1, "The three primary authentication factor families (Know, Have, Are) and supporting risk signals")
    b.add_callout("Key idea:", "True factor independence requires crossing factor families: password + security question is still 1FA ('know + know'), whereas Passkey biometric + hardware private key combines inherence and possession.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" password files on 1970s Unix systems proved weak against dictionary guessing and shoulder surfing, while banking ATMs in the late 1960s proved physical cards + 4-digit PINs dramatically cut fraud.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" static shared secrets ruled mainframe and early dial-up logins until military and financial systems (such as US DoD 'Black Book' guidelines in the 1980s and RSA SecurID hardware tokens in 1986) codified the classic three-part taxonomy of knowledge, possession, and inherence.", False),
    ])
    b.add_table(
        [
            ["Year / Era", "Landmark Technology", "Factor Innovation"],
            ["1967–1974", "Bank ATMs (Card + PIN)", "First consumer combination of Possession (magnetic card) + Knowledge (4-digit PIN)"],
            ["1986", "RSA SecurID Hardware Fob", "Introduced synchronized 60-second One-Time Passcodes as 'Something you have'"],
            ["1996", "NIST / DoD 3-Factor Taxonomy", "Formalized Know / Have / Are classification across federal and financial guidance"],
            ["2013–2024", "FIDO U2F / WebAuthn Passkeys", "Replaced exportable TOTP seeds and weak biometrics with device-bound public-key crypto"],
        ],
        [120.0, 220.0, 358.0],
    )
    b.add_diagram(2, "Historical milestones separating Know, Have, and Are from ATMs to FIDO2 hardware keys")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" each 'factor' is an independent dimension (like factors in an equation) that must multiply together to unlock an account. ", False),
        ("In other words, if one factor equals zero because a password leaked, an independent second factor keeps the lock closed.", False),
    ])
    b.add_table(
        [
            ["Factor Name", "Why This Word", "Concrete Example"],
            ["Knowledge ('Know')", "Exists purely inside human memory—copyable without physical contact", "Passphrase, 6-digit PIN, wallet recovery seed"],
            ["Possession ('Have')", "Relies on controlling a unique physical device or non-exportable key", "YubiKey, smartphone Secure Enclave, smartcard, X.509 cert"],
            ["Inherence ('Are')", "Inherent biological or physical property bound to one living person", "Touch ID capacitive print, Face ID IR depth mesh"],
            ["Location / Behavior", "Contextual signals indicating WHERE or HOW a caller connects", "Corp VPN IP range, typing rhythm, impossibly fast travel"],
        ],
        [160.0, 270.0, 268.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant is ", False),
        ("'independent attack vectors'", True),
        (". You name factors by how an attacker would have to steal them—guessing memory, stealing hardware, or cloning biology.", False),
    ])
    b.add_callout("Caution:", "Biometrics inside modern WebAuthn / Apple Face ID are NOT transmitted across the internet as raw facial templates. Instead, your fingerprint unlocks a hardware key locally ('Are' unlocking 'Have'), and only a public-key signature travels to the server.")
    b.add_diagram(3, "Why factor names track independent attacker requirements: memory, physical hardware, or biology")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("Factor classification sits directly inside Requirements (choosing acceptable risk/AAL tiers per app sensitivity) and High-Level Design (choosing which authenticators your IdP registers, stores, and verifies).", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Role Here", "Concrete Decisions Made"],
            ["1. Requirements (Focus)", "Primary Level", "Select NIST AAL1/AAL2/AAL3 based on data sensitivity (consumer blog vs. wire transfer)"],
            ["2. High-Level Design (Focus)", "Primary Level", "Choose supported factors in IdP (Passkeys, TOTP, mTLS) + block weak SMS for admins"],
            ["3. Application Architecture", "Support", "Track amr=['pwd','hwk'] claims in tokens and step-up checks on sensitive endpoints"],
            ["4. Low-Level Design", "Implementation", "Argon2id verification, WebAuthn challenge storage, and constant-time OTP checking"],
        ],
        [185.0, 145.0, 368.0],
    )
    b.add_diagram(4, "Where factor policy fits: requirements risk tier -> IdP factor architecture -> runtime amr checks")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_body([
        ("Every login screen, VPN dial-in, cloud CLI session, and bank confirmation flow decides which factor categories count as valid proof. ", False),
        ("That is, high-security architectures map stronger combinations to privileged actions.", False),
    ])
    b.add_table(
        [
            ["Domain", "Typical Factor Combination", "Why That Factor Wins"],
            ["Consumer SaaS", "Password ('Know') + TOTP/Passkey ('Have' + 'Are')", "Balances broad smartphone reach with phishing-resistant passkeys"],
            ["Engineering / Cloud Admin", "Hardware FIDO2 Security Key + PIN ('Have' + 'Know')", "AAL3 phishing-proof hardware binds origin DNS strictly"],
            ["Mobile Banking", "Bound Device Key ('Have') + Face ID/Touch ID ('Are')", "Zero shared secrets; biometric unlocks Secure Enclave locally"],
            ["Microservices (M2M)", "mTLS X.509 Client Cert / SPIFFE SVID ('Have')", "Machines have no memory or biology—cryptographic key possession rules"],
        ],
        [165.0, 265.0, 268.0],
    )
    b.add_diagram(5, "Four practical factor pairings spanning consumer SaaS, admin keys, mobile banking, and M2M")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_table(
        [
            ["Term", "Plain Definition", "Key Security Detail"],
            ["Phishing Resistance", "Authenticator binds signatures cryptographically to exact domain origin", "Passwords & 6-digit TOTP codes are NOT phishing-resistant; WebAuthn & mTLS are"],
            ["Replay Protection", "Verifier checks a fresh random nonce or single-use time window", "Prevents an eavesdropper from re-submitting captured auth bytes later"],
            ["AAL (1 / 2 / 3)", "NIST Authenticator Assurance Level measuring factor strength", "AAL1 = single factor; AAL2 = 2 factors; AAL3 = hardware crypto verifier-impersonation proof"],
            ["amr Claim (RFC 8176)", "JSON array inside OIDC token listing which factor types verified the session", "Examples: ['pwd', 'otp'] vs. ['hwk', 'user'] (hardware key + presence/bio)"],
        ],
        [155.0, 265.0, 278.0],
    )
    b.add_diagram(6, "Four key concepts: Phishing Resistance, Replay Protection, NIST AAL, and OIDC amr Claims")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("Different factors behave radically differently under real-world attack models. ", False),
        ("For example, a password fails against both phishing and credential stuffing, TOTP survives credential stuffing yet still falls to real-time proxy phishing (Evilginx), whereas FIDO2 / mTLS cryptographically defeats both.", False),
    ])
    b.add_table(
        [
            ["Authenticator Type", "Factor Category", "Stops Credential Stuffing?", "Stops Proxy Phishing (AiTM)?"],
            ["Static Password", "Know", "No (reused leaks fail)", "No (typed straight into spoofed site)"],
            ["SMS / Voice OTP", "Weak Have (carrier-routed)", "Mostly (blocked by SIM swap)", "No (attacker forwards 6-digit code live)"],
            ["Authenticator App (TOTP)", "Have (syncable seed)", "Yes (30-second rotating code)", "No (attacker forwards 6-digit code live)"],
            ["FIDO2 / WebAuthn / mTLS", "Have (+ Are/Know local)", "Yes (unique keypair per site)", "Yes (TLS origin bound in signature)"],
        ],
        [165.0, 155.0, 175.0, 203.0],
    )
    b.add_diagram(7, "How authentication factors stand up against credential stuffing vs. real-time phishing proxies")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("Suppose a company configures 'MFA' for support agents using a ", False),
        ("password + three secret recovery questions", True),
        (" ('first pet name', 'birth city'). A breach hits an unrelated gaming forum where the agent reused the same password, and social-media scraping reveals all three recovery answers—giving attackers full admin takeover despite 'two checks'.", False),
    ])
    b.add_body([
        ("Switching to genuinely independent categories—for example, a passphrase ('Know') + hardware FIDO2 key ('Have') or biometric-unlocked device passkey ('Are + Have')—breaks single-vector compromise completely. ", False),
        ("That is, knowing the password gives an attacker zero hardware possession, and stealing a phone without its biometric/PIN still leaves the hardware key sealed.", False),
    ])
    b.add_diagram(8, "Before vs. After: why two checks from the SAME factor ('Know + Know') collapse while true MFA holds")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of entering a ", False),
        ("bank safe-deposit vault", True),
        (". You must know the secret locker PIN (", False),
        ("Knowledge", True),
        ("), insert your physical brass key (", False),
        ("Possession", True),
        ("), and look into the guard's iris scanner (", False),
        ("Inherence", True),
        ("). A thief who overhears your PIN cannot forge the brass key, and someone finding a lost brass key on the sidewalk lacks your PIN and iris.", False),
    ])
    b.add_diagram(9, "Bank safe-deposit vault analogy: requiring physical key + memorized PIN + biometric eye scan")
    b.add_callout("Where the analogy breaks:", "Physical keys wear out or get duplicated at hardware stores; cryptographic possession factors hold private keys inside silicon chips (TPM/Secure Enclave) that refuse ever to export the raw key bytes.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Component", "Role in Factor Verification", "Storage Requirement"],
            ["Password Verifier", "Checks slow salted memory-hard hash (Argon2id)", "Stores salt + hash only (never plaintext)"],
            ["Possession Verifier", "Validates asymmetric WebAuthn sig or encrypted TOTP secret", "Stores public key (FIDO) or KMS-sealed seed (TOTP)"],
            ["Local Inherence Bridge", "Verifies biometric locally on user's OS (WebAuthn UV=true)", "Server NEVER stores raw fingerprints or face templates!"],
            ["Context Risk Engine", "Scores IP ASN, impossible travel, device posture", "Telemetry only; triggers step-up when anomalous"],
            ["AMR & AAL Evaluator", "Asserts >= 2 distinct factor classes passed before admin access", "Token claim amr + aal written after challenge check"],
        ],
        [165.0, 275.0, 258.0],
    )
    b.add_diagram(10, "Five architectural components storing hashes, public keys, local bio flags, and risk signals")

    b.add_h3("Knowledge Factor Engine (Memory-Hard Secrets)")
    b.add_body([
        ("Validates passwords, PINs, or recovery codes via constant-time verification after Argon2id hashing with throttling against online brute-force attempts.", False),
    ])
    b.add_h3("Possession Factor Engine (Keys & Dynamic Tokens)")
    b.add_body([
        ("Verifies digital signatures over server-generated random nonces using the enrolled public key (FIDO2/mTLS) or validates HMAC-derived OTP windows while blocking replay within the 30-second bucket.", False),
    ])
    b.add_h3("Inherence Privacy Boundary (Device-Local Matching)")
    b.add_body([
        ("Centralized biometric databases are toxic security targets because you cannot rotate a leaked fingerprint! Modern systems verify biometrics purely inside the user's TPM/Secure Enclave and transmit only a signed ", False),
        ("user_verified (UV=true)", True),
        (" flag.", False),
    ])
    b.add_h3("Factor Independence Policy Enforcer")
    b.add_body([
        ("Counts distinct verified factor families—ensuring ", False),
        ("len({'know', 'have', 'are'} & verified_classes) >= 2", True),
        (" before upgrading a session to ", False),
        ("AAL2", True),
        (" or ", False),
        ("AAL3", True),
        (".", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. Challenge Generation: ", True), ("Server creates a fresh random challenge nonce tied to the session and exact relying-party domain.", False)],
        [("2. Knowledge Check: ", True), ("Caller provides passphrase/PIN -> server computes Argon2id match and tags factor category 'know'.", False)],
        [("3. Hardware / Biometric Unlock: ", True), ("User touches Face ID ('are') on their phone ('have'), unlocking the Secure Enclave private key to sign the challenge.", False)],
        [("4. Asymmetric Verification: ", True), ("Server validates signature against stored public key, checks UV=true + hardware flag, and tags 'have' + 'are'.", False)],
        [("5. Distinct Factor Count & Session Issue: ", True), ("Policy confirms >= 2 independent classes, mints token with amr=['pwd','hwk','user'], aal='AAL2'.", False)],
    ])
    b.add_diagram(11, "Cooperation flow: Challenge -> Knowledge Check -> Biometric-Unlocked Key Sign -> AMR/AAL Upgrade")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Real IdPs (Okta, Entra ID, Keycloak, Auth0) track authentication methods via RFC 8176 ", False),
        ("amr", True),
        (" (Authentication Methods References) and ", False),
        ("acr", True),
        (" claims inside OIDC ID Tokens. ", False),
        ("That is, instead of writing ad-hoc boolean flags (", False),
        ("did_mfa=true", True),
        ("), standards inspect ", False),
        ("amr", True),
        (" arrays so downstream resource servers can tell whether MFA used weak SMS or hardware FIDO2.", False),
    ])
    b.add_diagram(12, "How OIDC IdPs emit standard RFC 8176 amr arrays distinguishing SMS vs. Hardware Key factors")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_code([
        "FACTOR_CLASS = {",
        "    'pwd': 'know', 'pin': 'know', 'kba': 'know',",
        "    'sms_otp': 'have', 'totp': 'have', 'hwk': 'have', 'mtls': 'have',",
        "    'fpt': 'are', 'face': 'are',",
        "}",
        "PHISHING_RESISTANT = {'hwk', 'mtls'}",
        "",
        "def evaluate_factor_strength(amr_methods: list[str], require_aal: int) -> dict:",
        "    classes = {FACTOR_CLASS[m] for m in amr_methods if m in FACTOR_CLASS}",
        "    if require_aal >= 2 and len(classes) < 2:",
        "        raise PermissionError(f'AAL{require_aal} requires >=2 distinct classes; got {classes}')",
        "    if require_aal == 3 and not (set(amr_methods) & PHISHING_RESISTANT):",
        "        raise PermissionError('AAL3 requires hardware phishing-resistant factor')",
        "    return {'verified_classes': sorted(classes), 'aal': require_aal, 'amr': amr_methods}",
    ])
    b.add_diagram(13, "Factor policy evaluator blocking same-category 'know + know' combos while enforcing AAL2/AAL3")
    b.add_table(
        [
            ["Line(s)", "Code Logic", "Why It Matters"],
            ["1-5", "FACTOR_CLASS dictionary", "Maps specific authenticators (pwd, totp, hwk, face) to Know / Have / Are"],
            ["6", "PHISHING_RESISTANT = {'hwk', 'mtls'}", "Explicitly flags cryptographic domain-bound factors required for AAL3"],
            ["9", "classes = {FACTOR_CLASS[m] ...}", "Deduplicates checks from the SAME family using a Python set"],
            ["10-11", "if require_aal >= 2 and len(classes) < 2", "Blocks 'pwd + kba' (both 'know') from falsely passing AAL2"],
            ["12-13", "if require_aal == 3 and not ... PHISHING_RESISTANT", "Ensures high-privilege AAL3 cannot pass with SMS or TOTP alone"],
        ],
        [100.0, 260.0, 338.0],
    )
    b.add_body([
        ("Using it:", True),
        (" calling ", False),
        ("evaluate_factor_strength(['pwd', 'kba'], 2)", True),
        (" collapses ", False),
        ("classes", True),
        (" to ", False),
        ("{'know'}", True),
        (" (length 1) and raises ", False),
        ("PermissionError", True),
        (", whereas ", False),
        ("['hwk', 'face']", True),
        (" satisfies both AAL2 and AAL3.", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_table(
        [
            ["Test Case / Edge Failure", "Required System Behavior", "Assertion"],
            ["Password + Secret Question for MFA", "Reject AAL2 upgrade (only 1 distinct class)", "['pwd', 'kba'] -> PermissionError"],
            ["Unknown / legacy 'amr' tag", "Ignore safely -> fail closed if count drops < 2", "['pwd', 'custom_foo'] -> PermissionError"],
            ["SMS + Password on Admin AAL3 route", "Reject because SMS is not phishing-resistant", "['pwd', 'sms_otp'] at AAL3 -> PermissionError"],
            ["Hardware key unlocked via biometric", "Passes both 'have' and 'are' + phishing-proof", "['hwk', 'face'] at AAL3 -> PASS"],
        ],
        [185.0, 245.0, 268.0],
    )
    b.add_code([
        "def test_factor_independence_rules():",
        "    assert evaluate_factor_strength(['hwk', 'face'], 3)['aal'] == 3",
        "    for bad_methods, lvl in [(['pwd', 'kba'], 2), (['pwd', 'totp'], 3), (['pwd', 'bogus'], 2)]:",
        "        try:",
        "            evaluate_factor_strength(bad_methods, lvl)",
        "            assert False, f'should have rejected {bad_methods} at AAL{lvl}'",
        "        except PermissionError:",
        "            pass",
    ])
    b.add_diagram(14, "Negative test suite verifying AAL2/AAL3 fail closed on same-family or phishable factors")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Wait—can ONE single action satisfy ", False),
        ("Multi-Factor Authentication", True),
        ("? YES, when using a ", False),
        ("Single-Ceremony Multi-Factor Authenticator", True),
        (" like a Passkey with User Verification (`UV=true`)! Unlocking your smartphone with Face ID ('Are') releases a hardware-sealed private key ('Have') in one tap—proving two genuinely independent classes without typing an annoying 6-digit SMS code.", False),
    ])
    b.add_body([
        ("Conversely, server-side biometric storage (sending raw voiceprints or facial vectors directly over HTTP to compare against a central DB) violates privacy regulations and breaks permanently if leaked—because you can reset a password, never your genome or retina.", False),
    ])
    b.add_diagram(15, "Single-tap WebAuthn combines Device Key ('Have') + Local Biometric ('Are') safely")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Calling 'Password + Security Questions' MFA: ", True), ("Both stay inside 'Something you know', leaving zero factor diversity.", False)],
        [("2. Storing raw biometrics on backend servers: ", True), ("Creates catastrophic un-rotatable identity breaches; verify biometrics locally in TPM/Secure Enclave instead.", False)],
        [("3. Treating SMS/Voice OTP as AAL3 admin protection: ", True), ("Vulnerable to SIM swapping, SS7 interception, and real-time adversary-in-the-middle phishing.", False)],
        [("4. Relying on 'Somewhere you are' (IP allowlist) alone: ", True), ("Shared NATs, VPNs, and stolen laptop proxies make location only a contextual risk input—never a cryptographic factor.", False)],
    ])
    b.add_diagram(16, "Four factor selection mistakes undermining multi-factor authentication strength")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_table(
        [
            ["Related Concept", "How It Compares to Factor Taxonomy"],
            ["Single-Factor Auth (1FA)", "Uses only one category (typically 'Know': password or API key alone)"],
            ["Multi-Factor Auth (MFA / 2.6)", "Requires >= 2 independent factor categories (e.g., Know + Have or Have + Are)"],
            ["Passkeys / WebAuthn (2.7)", "Cryptographic Possession factor unlocked locally by Inherence or PIN"],
            ["Risk-Based / Adaptive Auth", "Combines contextual signals (IP/geo/device) with primary factors dynamically"],
        ],
        [205.0, 493.0],
    )
    b.add_diagram(17, "Relationship map connecting 1FA, Factor Categories, Adaptive Signals, MFA, and Passkeys")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Factor Choice", "Friction & Cost", "Security Strength", "Best Use Case"],
            ["Know (Password / PIN)", "Zero hardware cost; medium forget friction", "Weak alone (phishable, reusable)", "Low-risk consumer baseline or local key PIN"],
            ["Have (TOTP App)", "Free app; manual 6-digit typing", "Blocks remote credential stuffing; still phishable", "Broad consumer 2FA step-up"],
            ["Have + Are (Synced Passkey)", "1-tap UX; zero typing", "Phishing-resistant (WebAuthn origin bound)", "Default modern login for consumers & SaaS"],
            ["Have + Know (Bound Hardware Key)", "Requires physical USB/NFC token ($25–$60)", "Highest AAL3 phishing & export resistance", "Cloud root admins, fintech treasury, production SSH"],
        ],
        [170.0, 175.0, 180.0, 173.0],
    )
    b.add_diagram(18, "Trade-offs comparing user friction, hardware cost, and phishing resilience across factors")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("Why aren't 'password + secret security question' considered 2FA? ", True), ("Both belong to 'Something you know'; true MFA requires at least two independent categories (Knowledge, Possession, Inherence) so breaching one vector leaves the second intact.", False)],
        [("Is Face ID over WebAuthn sending your face scan to the backend server? ", True), ("No—biometric matching stays 100% inside the device's Secure Enclave/TPM ('Are'), which unlocks a private key ('Have') to sign a domain-bound challenge.", False)],
        [("Why is TOTP better than SMS OTP, yet still fails against modern phishing proxies (like Evilginx)? ", True), ("TOTP eliminates telecom SIM-swapping, but a user tricked onto a fake reverse-proxy page still types their 6-digit code cleanly into the attacker's proxy. Only origin-bound WebAuthn/mTLS prevents proxy replay.", False)],
        [("Why isn't GPS/IP location treated as a standalone authentication factor? ", True), ("Location is easily spoofed via VPNs/compromised home proxies and shared via carrier NAT; treat it purely as an adaptive risk signal triggering step-up MFA.", False)],
    ])
    b.add_diagram(19, "Four key interview angles on factor independence, biometric privacy, and proxy phishing")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Name the three primary factor families and two contextual risk signals. (Know, Have, Are; Location, Behavior.)", False)],
        [("2. ", True), ("Explain why Password + Security Question is 1FA, whereas Passkey + Face ID is 2FA. (Same class vs. Possession + Inherence.)", False)],
        [("3. ", True), ("Which factor property prevents reverse-proxy phishing attacks? (Cryptographic origin/DNS binding in WebAuthn or mTLS.)", False)],
        [("4. ", True), ("Why should backend databases never store raw face or fingerprint templates? (Biometrics cannot be rotated if leaked; keep matching device-local.)", False)],
    ])
    b.add_diagram(20, "Four-point self-check before moving to 2.4 Password storage")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Spec", "Body", "Key Focus"],
            ["NIST SP 800-63B", "NIST", "Authenticator Assurance Levels (AAL1/AAL2/AAL3) and allowed factor rules"],
            ["IETF RFC 8176", "IETF", "Standard amr claim values (pwd, otp, hwk, fpt, face, mca)"],
            ["W3C WebAuthn Level 2", "W3C & FIDO Alliance", "Device-local biometric UV unlocking asymmetric hardware possession keys"],
            ["RFC 6238 (TOTP)", "IETF", "Time-Based One-Time Password symmetric possession factor mechanics"],
        ],
        [185.0, 165.0, 348.0],
    )
    b.add_diagram(21, "Authoritative standards defining authentication factors and AAL levels")

    return b


def make_diagrams():
    specs = []
    # D1
    d1 = (
        card(60, 120, 275, 185, "Know (Knowledge)", "Passwords, PINs", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_lock(197, 165, "#1F3B8A"))
        + card(422, 120, 275, 185, "Have (Possession)", "YubiKey, Phone Key, TOTP", "#ECFDF5", "#0F756E", "#0F756E", icon_key(560, 165, "#0F756E"))
        + card(785, 120, 275, 185, "Are (Inherence)", "Face ID, Fingerprint", "#FFF7ED", "#B5540A", "#B5540A", icon_person(922, 165, "#B5540A"))
        + card(140, 365, 840, 115, "Supporting Contextual Signals (Risk Telemetry Only)", "Somewhere you are (IP / Geo) + Something you do (Behavioral typing/mouse)", "#F2F5FA", "#475469", "#302E82")
        + card(140, 525, 840, 110, "True MFA Invariant: Combine >= 2 DIFFERENT Primary Factor Families", "Password + Security Question = still 1FA ('Know + Know')", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "Three Primary Factor Families vs. Contextual Risk Signals", d1))

    d2 = (
        card(55, 145, 225, 165, "1967: ATMs", "Card + 4-digit PIN", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 145, 225, 165, "1986: SecurID", "60-sec Hardware OTP", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(585, 145, 225, 165, "1996: Taxonomy", "Know / Have / Are", "#FFF7ED", "#B5540A", "#B5540A")
        + card(850, 145, 215, 165, "2018+: FIDO2", "Origin-Bound Keys", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(120, 405, 880, 165, "Drivers of Evolution: Phishing Defeated Static Secrets & Shared OTP Seeds", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Evolution From ATM PIN Cards to Phishing-Resistant FIDO2 Keys", d2))

    d3 = (
        card(75, 140, 290, 200, "Know", "In your mind (Copyable)", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 140, 290, 200, "Have", "In your pocket (Non-export)", "#ECFDF5", "#0F756E", "#0F756E")
        + card(755, 140, 290, 200, "Are", "Local biometric unlock", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 415, 920, 175, "Local Inherence Rule: Face/Fingerprint Never Leaves Device Silicon", "Biometric ('Are') unlocks Hardware Key ('Have') -> sends signed WebAuthn proof", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d03_name.png", "Factor Naming Reflects What an Attacker Must Compromise", d3))

    d4 = (
        card(130, 110, 860, 115, "1. Requirements (Focus): Pick Target NIST AAL Tier (AAL1 / AAL2 / AAL3)", "Risk impact decides whether passwords, TOTP, or hardware keys are mandatory", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 225, 560, 270)
        + card(130, 275, 860, 115, "2. HLD / IdP Architecture: Enroll & Verify Supported Factors", "Emits standard RFC 8176 amr + aal claims after challenge checks", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(560, 390, 560, 435)
        + card(130, 440, 860, 110, "3. Application & LLD: Enforce Step-Up Policy & Constant-Time Checks", "Blocks sensitive transfers if session lacks phishing-proof amr", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "System Design Placement Across Requirements Risk Tier and IdP Enrollment", d4))

    d5 = (
        card(85, 130, 440, 175, "Consumer SaaS", "Password / Synced Passkey", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 130, 440, 175, "Cloud & Root Admins", "YubiKey + PIN (AAL3)", "#ECFDF5", "#0F756E", "#0F756E")
        + card(85, 365, 440, 175, "Mobile Banking", "Secure Enclave Key + Face ID", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 365, 440, 175, "Microservices (M2M)", "mTLS X.509 Cert ('Have')", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Select Factor Pairings Based on User Reach vs. Blast Radius", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Four Real-World Factor Pairings Across Consumers, Admins, Banks, and Services", d5))

    d6 = (
        card(85, 135, 440, 185, "Phishing Resistance", "Origin DNS bound cryptographically", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 135, 440, 185, "Replay Protection", "Fresh server nonce / 30s window", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(85, 385, 440, 185, "NIST AAL1 / AAL2 / AAL3", "Assurance strength tier (1->3)", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 385, 440, 185, "RFC 8176 amr Claims", "['pwd','hwk','user'] telemetry", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d06_basics.png", "Four Fundamental Properties Before Designing Factor Policies", d6))

    d7 = (
        card(70, 145, 295, 340, "Static Password", "Fails Stuffing + Fails Proxy Phishing", "#FEF2F2", "#991B1B", "#991B1B")
        + card(412, 145, 295, 340, "SMS / TOTP 6-Digit", "Survives Stuffing; Fails Live Proxy", "#FFF7ED", "#B5540A", "#B5540A")
        + card(755, 145, 295, 340, "FIDO2 / mTLS", "Defeats Stuffing AND Reverse Proxy!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(150, 540, 820, 100, "Key Distinction: Shared OTP Codes Can Be Typed Into Phishing Sites; TLS-Bound Signatures Cannot", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Attack Resilience Ladder: Passwords vs. OTP Codes vs. Cryptographic Origin Keys", d7))

    d8 = (
        card(70, 115, 460, 425, "BEFORE: Password + Recovery Quiz", "Both stay in 'Know' -> single-vector breach", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "Reused Password Leaked", "Recovered from unrelated gaming DB", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "Public Mother/Pet Answers", "Found via social media -> 100% ATO!", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: Distinct Factor Categories", "Know + Have/Are creates two separate walls", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "Leaked Password Rejected", "Hardware FIDO2 key signature required", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "Origin-Bound Nonce", "Phishing & replay attempts fail cold", "#FFFFFF", "#0F756E", "#0F756E")
        + card(160, 580, 800, 90, "Result: True Factor Independence Eliminates Knowledge-Only Takeovers", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Why Knowledge-Only Checks Collapse Under Breaches", d8))

    d9 = (
        card(75, 160, 290, 195, "1. Secret PIN", "In your mind ('Know')", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_lock(220, 207, "#1F3B8A"))
        + card(415, 160, 290, 195, "2. Brass Key", "In your hand ('Have')", "#ECFDF5", "#0F756E", "#0F756E", icon_key(560, 207, "#0F756E"))
        + card(755, 160, 290, 195, "3. Iris Scanner", "Body trait ('Are')", "#FFF7ED", "#B5540A", "#B5540A", icon_person(900, 207, "#B5540A"))
        + arrow(365, 257, 415, 257) + arrow(705, 257, 755, 257)
        + card(100, 435, 920, 155, "Where the Analogy Breaks: Silicon Keys Cannot Be Copied Like Brass Keys", "Secure Enclave & YubiKey hardware private keys stay non-exportable inside the chip", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Bank Vault Analogy: Memorized PIN + Physical Key + Biometric Trait", d9))

    d10 = (
        card(70, 130, 300, 160, "Knowledge Engine", "Argon2id + throttle", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 130, 300, 160, "Possession Engine", "WebAuthn PK / TOTP", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 130, 300, 160, "Local Inherence Flag", "Device-local UV=true", "#FFF7ED", "#B5540A", "#B5540A")
        + card(140, 360, 390, 160, "Context Risk Scorer", "ASN, Velocity, Posture", "#F2F5FA", "#475469", "#302E82")
        + card(590, 360, 390, 160, "AMR / AAL Enforcer", ">= 2 Distinct Classes -> Mint", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + arrow(530, 440, 590, 440)
    )
    specs.append(("d10_parts.png", "Five Server & Local Components Evaluating Multi-Factor Strength", d10))

    d11 = (
        card(70, 110, 185, 80, "User Device", "Face ID + Key", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "Auth Server", "Challenge API", "#F2F5FA", "#475469", "#302E82")
        + card(600, 110, 185, 80, "Factor Engine", "Verify Nonce", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "Policy Core", "Count Classes", "#FFF7ED", "#B5540A", "#B5540A")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(427, 240, 162, 240, "1. Issue Random Nonce + Origin RP ID", "#1F3B8A", label_dy=-14)
        + arrow(162, 320, 427, 320, "2. Password + FaceID-Unlocked Signature", "#0F756E", label_dy=-14)
        + arrow(427, 405, 692, 405, "3. Verify Argon2 + PublicKey Sig + UV", "#0F756E", label_dy=-14)
        + arrow(692, 490, 957, 490, "4. amr=['pwd','hwk','face'] -> Check AAL", "#B5540A", label_dy=-14)
        + arrow(957, 575, 162, 575, "5. Distinct Classes >= 2 -> Issue Session", "#302E82", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step Sequence From Nonce Challenge to Multi-Class AMR Verification", d11))

    d12 = (
        card(90, 145, 420, 210, "OIDC Token Payload", "amr: ['pwd', 'hwk'] | acr: 'aal3'", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(610, 145, 420, 210, "Downstream API Policy", "Blocks action unless 'hwk' in token.amr", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(510, 250, 610, 250, "carries proof", "#0F756E", label_dy=-16)
        + card(120, 430, 880, 155, "Standard Telemetry: Never Flatten Factors Into One Opaque 'mfa=true' Flag", "", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "How OIDC amr Claims Communicate Exact Factor Strength Across Services", d12))

    d13 = (
        card(75, 145, 290, 165, "Map to Class", "pwd->know, hwk->have", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 145, 290, 165, "Deduplicate Set", "len(classes) >= 2?", "#ECFDF5", "#0F756E", "#0F756E")
        + card(755, 145, 290, 165, "Check Hardware", "hwk/mtls for AAL3", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(365, 227, 415, 227) + arrow(705, 227, 755, 227)
        + card(150, 395, 820, 175, "Invariant: ['pwd', 'kba'] Deduplicates to 1 Class -> Rejected at AAL2!", "", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d13_code.png", "Code Pipeline Mapping Authenticators to Distinct Classes and AAL Tiers", d13))

    d14 = (
        card(90, 140, 440, 160, "pwd + kba (Both Know)", "Blocked cleanly at AAL2", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 140, 440, 160, "pwd + totp at AAL3", "Blocked (lacks hwk/mtls)", "#FFF7ED", "#B5540A", "#B5540A")
        + card(90, 360, 440, 160, "Unknown amr Tag", "Ignored -> fail closed", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 360, 440, 160, "hwk + face at AAL3", "Have + Are + Phishing-Proof -> PASS", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d14_testing.png", "Four Negative and Positive Cases Verified by evaluate_factor_strength()", d14))

    d15 = (
        card(110, 130, 900, 170, "Single-Ceremony 2FA: Passkey with Biometric Unlock", "One human tap unlocks Secure Enclave key ('Have') via Face ID ('Are')", "#ECFDF5", "#0F756E", "#0F756E")
        + card(110, 345, 900, 170, "Why Biometrics Stay Device-Local (Never Central Template DBs)", "Server stores only your public key; rotating compromised device keys takes seconds", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(160, 555, 800, 90, "Rule: Higher Security AND Better UX Arrive Together With Hardware Passkeys", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "How Single-Tap WebAuthn Satisfies True Two-Factor Without Raw Bio Storage", d15))

    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Password + KBA", "Still 1FA ('Know + Know')", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: Central Bio DB", "Un-rotatable biological leak", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: SMS for Admins", "SIM swap + AiTM phishing", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: IP Allowlist Alone", "NAT & VPN break identity proof", "#FEF2F2", "#991B1B", "#991B1B")
        + card(180, 565, 760, 90, "Fix: Combine Distinct Primary Families With Origin-Bound Crypto Keys", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Classic Authentication-Factor Mistakes and Their Remedies", d16))

    d17 = (
        card(90, 140, 440, 195, "Factor Categories (2.3)", "Know / Have / Are building blocks", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 195, "Multi-Factor Auth (2.6)", "Combining >= 2 distinct classes", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(530, 237, 590, 237, "combines", "#0F756E", label_dy=-14)
        + card(90, 405, 440, 195, "Passkeys / WebAuthn (2.7)", "Have + Are/PIN in one tap", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "Password Storage (2.4)", "Protecting 'Know' secrets safely", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d17_relatives.png", "How Authentication Factors Connect to Password Storage, MFA, and Passkeys", d17))

    d18 = (
        card(75, 145, 300, 360, "Passwords + TOTP", "No extra hardware; easy; phishable", "#FFF7ED", "#B5540A", "#B5540A")
        + card(410, 145, 300, 360, "Synced Passkeys", "Zero typing; phishing-proof; OS tied", "#ECFDF5", "#0F756E", "#0F756E")
        + card(745, 145, 300, 360, "Hardware Security Key", "Max AAL3 resilience; $30+ hardware", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(140, 560, 840, 95, "Practical Rule: Use Synced Passkeys for Users, Non-Exportable Hardware Keys for Admins", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Trade-Offs Across OTP Codes, Synced Passkeys, and Dedicated Hardware Keys", d18))

    d19 = (
        card(80, 150, 440, 180, "Q1: Password + KBA != 2FA?", "Same 'Know' family; zero diversity", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 150, 440, 180, "Q2: Where Do Bio Scans Live?", "Device hardware only (UV flag)", "#ECFDF5", "#0F756E", "#0F756E")
        + card(80, 390, 440, 180, "Q3: Why TOTP Fails AiTM?", "6 digits still replay across proxies", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 390, 440, 180, "Q4: Role of IP / Velocity?", "Adaptive risk context, not factor", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d19_interview.png", "Four Core Interview Questions on Authentication Factor Guarantees", d19))

    d20 = (
        card(100, 130, 920, 110, "1. Name the 3 factor families + 2 context signals?", "Know / Have / Are + Location / Behavior", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. Explain why Face ID + Secure Enclave qualifies as 2FA?", "Inherence ('Are') unlocks Possession ('Have')", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 410, 920, 110, "3. Why do phishing proxies defeat TOTP but not WebAuthn?", "Domain origin binding in WebAuthn sigs", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 550, 920, 110, "4. Why inspect amr claims instead of just mfa=true?", "Separates weak SMS from hardware AAL3", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.4 Password Storage", d20))

    d21 = (
        card(80, 160, 290, 220, "NIST SP 800-63B", "AAL Tiers & Factor Rules", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "RFC 8176 & 6238", "amr Claims & TOTP Spec", "#FFF7ED", "#B5540A", "#B5540A")
        + card(750, 160, 290, 220, "W3C WebAuthn L2", "Device Bio + Hardware Keys", "#ECFDF5", "#0F756E", "#0F756E")
        + card(160, 450, 800, 130, "Three Standard Pillars Defining Modern Authentication Factors", "NIST AAL Framework + IETF Claims + FIDO2 Origin Binding", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative Specifications Behind Authentication Factor Taxonomy", d21))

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
