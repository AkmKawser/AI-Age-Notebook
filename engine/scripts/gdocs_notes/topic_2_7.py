import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.7"
HEADING_TITLE = "2.7 Passkeys (WebAuthn and FIDO2)"
SLUG = "2_7"
CAT_TABLE_IDX = 1
CAT_ROW_IDX = 7


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from W3C Web Authentication (WebAuthn Level 2/3), FIDO Alliance CTAP2 & Passkey Specifications, NIST SP 800-63-4 Phishing-Resistant AAL2/AAL3 Guidelines, and IETF COSE / CBOR RFC 8152.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Passkeys are cryptographic login credentials built on ", False),
        ("FIDO2 (WebAuthn + CTAP2)", True),
        (" that replace shared passwords with a unique asymmetric keypair per website or app. ", False),
        ("That is, during registration, your phone or security key generates a fresh private/public keypair locally, locks the private key safely inside your device or OS keychain (unlocked via Face ID, Touch ID, or device PIN), and sends ONLY the harmless public key to the server.", False),
    ])
    b.add_body([
        ("When logging in, the website sends a random one-time challenge plus its exact Relying Party domain (", False),
        ("rp.id = 'app.bank.com'", True),
        ("). Your browser OS refuses to look up keys belonging to any lookalike phishing domain such as ", False),
        ("'app-b4nk.com'", True),
        (", verifies your biometric locally, and signs ", False),
        ("challenge + TLS origin", True),
        (" with your private key.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" even if a company's entire SQL database is leaked publicly on the internet, attackers get zero passwords and zero reusable secrets (only public keys!); and even if a user clicks a convincing phishing link, the browser refuses to present or sign the real site's passkey for an imposter domain.", False),
    ])
    b.add_diagram(1, "Passkey WebAuthn flow: device private key signs challenge + exact TLS origin; server verifies via public key")
    b.add_callout("Key idea:", "Passkeys eliminate shared secrets completely: nothing the database stores can be used to impersonate a user, and nothing signed by the browser works on a lookalike phishing domain.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" security researchers proved passwords and phishable 6-digit OTPs failed consistently under data breaches and real-time reverse-proxy phishing.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" hardware smartcards required clunky drivers; Google/Yubico launched ", False),
        ("FIDO U2F (2014)", True),
        (" for second-factor USB keys; W3C and FIDO standardized ", False),
        ("FIDO2 / WebAuthn + CTAP2 (2019)", True),
        (" across browsers; and ", False),
        ("Apple, Google, and Microsoft introduced Synced Multi-Device Passkeys (2022–2024)", True),
        (" so everyday consumers would not lose accounts when replacing a phone.", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Breakthrough"],
            ["2014", "FIDO U2F 1.0 (Google + Yubico)", "Zero-driver browser USB security key eliminating 2FA phishing"],
            ["2019", "W3C WebAuthn L1 + FIDO CTAP2", "Added passwordless discoverable credentials + cross-OS standard"],
            ["2022–2023", "Apple, Google & Microsoft Synced Passkeys", "Encrypted end-to-end iCloud/Google/1Password sync across consumer devices"],
            ["2024+", "WebAuthn Level 3 & Conditional UI", "Autofill passkey suggestions inside login forms + device-bound attestation"],
        ],
        [115.0, 235.0, 348.0],
    )
    b.add_diagram(2, "Ten-year evolution from U2F hardware keys to browser-native synced consumer Passkeys")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" 'Passkey' blends ", False),
        ("'password'", True),
        (" and ", False),
        ("'cryptographic key'", True),
        (" into a user-friendly name, while ", False),
        ("FIDO2", True),
        (" (Fast Identity Online v2) pairs ", False),
        ("WebAuthn", True),
        (" (browser-to-server JavaScript API) with ", False),
        ("CTAP2", True),
        (" (Client-to-Authenticator USB/NFC/BLE wire protocol).", False),
    ])
    b.add_table(
        [
            ["Term", "Why This Word / Acronym", "Concrete Component"],
            ["Passkey", "Human-friendly label for a FIDO2 discoverable credential", "Saved in iCloud Keychain / Google Password Manager / 1Password"],
            ["WebAuthn", "W3C Web Authentication API inside browsers/OS", "navigator.credentials.create() & navigator.credentials.get()"],
            ["CTAP2", "Client-to-Authenticator Protocol v2", "USB-C, NFC, Bluetooth QR link between laptop and phone / YubiKey"],
            ["Relying Party (RP)", "The website/app relying on authenticator proof", "rp.id = 'example.com' enforced strictly by browser/OS"],
        ],
        [150.0, 240.0, 308.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant is ", False),
        ("'phishing-resistant asymmetric proof anchored to rp.id'", True),
        (". WebAuthn speaks to your web app; CTAP2 talks to external keys or phones via QR hybrid transport.", False),
    ])
    b.add_callout("Caution:", "Passkeys split into TWO critical modes: 'Synced (Multi-Device) Passkeys' (great for consumers: backed up in iCloud/Google E2EE) vs. 'Device-Bound Hardware Keys' (non-exportable YubiKey/TPM keys mandated by strict AAL3 corporate policies via Attestation/BE+BS flags).")
    b.add_diagram(3, "Naming map connecting Passkeys, W3C WebAuthn browser API, FIDO CTAP2 hardware, and Relying Party")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("WebAuthn touches ", False),
        ("Frontend Browser Ceremonies", True),
        (" (", False),
        ("navigator.credentials", True),
        (" + Conditional UI autofill), ", False),
        ("High-Level IdP Authentication", True),
        (" (storing public keys + challenge TTLs in Redis), and ", False),
        ("Low-Level COSE/CBOR Signature Verification", True),
        (".", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Role Here", "Architectural Responsibility"],
            ["1. Requirements", "UX & Compliance", "Replace SMS/passwords cleanly; differentiate consumer synced vs. AAL3 device-bound"],
            ["2. High-Level Design (Focus)", "Primary Level", "Challenge cache (Redis), public-key directory, multiple keys/user, cross-device QR"],
            ["3. Application Architecture (Focus)", "Frontend + Backend", "Serialize ArrayBuffers cleanly (base64url) & handle Conditional Mediation autofill"],
            ["4. Low-Level Design", "CBOR / COSE Crypto", "Verify clientDataJSON origin, rpIdHash, UP/UV flags, signature & monotonic signCount"],
        ],
        [185.0, 145.0, 368.0],
    )
    b.add_diagram(4, "System design placement: Frontend navigator.credentials + Redis challenge + CBOR/COSE verifier")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_table(
        [
            ["Environment", "Passkey Pattern", "Key Policy Rule"],
            ["Consumer B2C Web / Mobile", "Synced Passkey + Passwordless Autofill", "Require UV=true; encourage registering 2+ devices or recovery fallback"],
            ["Fintech / Banking Apps", "Passkey Primary + App-Bound Device Key", "Enforce AAL2/AAL3 on wire transfers and new payee confirmations"],
            ["Enterprise Workforce SSO", "Device-Bound Hardware Key (BE=0, Attestation checked)", "Verify AAGUID whitelist so non-approved virtual keys cannot enroll admin roles"],
            ["CI/CD / Backend RPCs (NOT Here)", "Use Workload OIDC / mTLS (Topic 2.10)", "WebAuthn requires interactive human browser/OS presence (UP flag)"],
        ],
        [180.0, 255.0, 263.0],
    )
    b.add_diagram(5, "Four deployment models from consumer synced passkeys to AAGUID-checked enterprise keys")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_table(
        [
            ["Term", "Plain Definition", "Why It Matters"],
            ["Discoverable Credential", "Private key + userHandle metadata saved ON authenticator ('Resident Key')", "Allows login WITHOUT typing username first (username-less tap)"],
            ["rpIdHash & origin", "SHA-256 of Relying Party domain + full HTTPS scheme/port", "Cryptographically defeats lookalike phishing sites (mybank-login.com)"],
            ["UP vs. UV Flags", "User Present (button tap) vs. User Verified (Face ID/PIN inside chip)", "UV=true guarantees possession + inherence/PIN in a single ceremony"],
            ["BE & BS Flags", "Backup Eligible (syncable) & Backup State (currently synced in cloud)", "Lets enterprise PDPs reject cloud-synced keys where hardware-only AAL3 required"],
            ["signCount", "Monotonic counter incremented by hardware authenticator per login", "Detects cloned hardware keys (though synced passkeys keep signCount=0)"],
        ],
        [170.0, 270.0, 258.0],
    )
    b.add_diagram(6, "Five WebAuthn cryptographic primitives: Discoverable Keys, rpIdHash, UP/UV, BE/BS flags, signCount")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("Understanding the explicit security contract between WebAuthn's two operations—", False),
        ("Registration (`create`)", True),
        (" and ", False),
        ("Authentication (`get`)", True),
        ("—prevents every classic server bug.", False),
    ])
    b.add_table(
        [
            ["WebAuthn Property", "Verified During Registration (create)", "Verified During Login (get)"],
            ["Fresh Challenge", "Random 32B single-use nonce matched in clientDataJSON", "Random 32B single-use nonce matched & immediately deleted from Redis"],
            ["Origin & rpId", "SHA-256(rpId) == authData.rpIdHash; origin == exact HTTPS URL", "Identical strict origin + rpIdHash match (zero wildcard subdomains!)"],
            ["User Verification (UV)", "Check flags & 0x04 if biometric/PIN required", "Enforce flags & 0x04 for passwordless single-tap 2FA"],
            ["Credential Storage", "Save (credential_id, public_key_cose, user_handle, BE/BS, sign_count)", "Lookup pubkey by credential_id; verify ECDSA/Ed25519 signature over authData+hash"],
        ],
        [160.0, 265.0, 273.0],
    )
    b.add_diagram(7, "Symmetric server verification rules across WebAuthn Registration vs. Authentication assertions")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("Imagine a SaaS platform protecting users with passwords + 6-digit TOTP apps. An attacker buys a typo domain ", False),
        ("login-yourcloud.co", True),
        (", configures an automated Nginx/Evilginx reverse proxy relaying requests in real time to ", False),
        ("yourcloud.com", True),
        (", and emails 1,000 employees an urgent payroll notice. When Alice enters her username, password, AND 6-digit TOTP code into the spoofed page, the proxy replays all three live in 200 milliseconds and captures Alice's session cookie.", False),
    ])
    b.add_body([
        ("Enabling ", False),
        ("Passkeys / FIDO2", True),
        (" neutralizes that entire class of phishing instantly: when the browser executes ", False),
        ("navigator.credentials.get()", True),
        (" on ", False),
        ("login-yourcloud.co", True),
        (", the OS sees zero passkeys matching ", False),
        ("rp.id = 'login-yourcloud.co'", True),
        (". And even if an attacker tricks the browser into copying bytes across sites, the signed ", False),
        ("clientDataJSON.origin", True),
        (" says ", False),
        ("https://login-yourcloud.co", True),
        (", failing the real server's strict check cleanly.", False),
    ])
    b.add_diagram(8, "Before vs. After: how WebAuthn rpId & origin binding stops live Evilginx reverse-proxy phishing")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of a ", False),
        ("magic wax seal signet ring inside your phone", True),
        (" that produces a ", False),
        ("brand-new ring exclusively engraved for each specific storefront door you visit", True),
        (". Even if a con artist builds an exact cardboard replica of your favorite bank down the street, the signet ring looks at the street address sign above the door: seeing 'Fake Bank Ave', it stays shut inside your pocket—and every seal stamped includes the exact door address.", False),
    ])
    b.add_diagram(9, "Per-domain signet ring analogy: unique private key per website + strict storefront origin verification")
    b.add_callout("Where the analogy breaks:", "Physical hardware rings vanish forever if dropped into a river. Synced passkeys copy the private key cleanly through end-to-end encrypted device cloud vaults (iCloud/Google/1Password) so replacing a broken phone does not lock users out forever.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Part", "Role in Passkey Architecture", "Security Note"],
            ["1. Browser WebAuthn API", "Calls navigator.credentials.create/get; attaches real TLS origin", "Browser/OS guarantees origin inside clientDataJSON cannot be forged by JS"],
            ["2. Authenticator / Passkey Vault", "Generates keypair inside Secure Enclave / TPM / YubiKey / synced manager", "Private key never transmitted; signs authData + hash(clientDataJSON)"],
            ["3. Challenge State Store (Redis)", "Mints random 32B single-use challenges with 2-minute TTL", "Atomic GETDEL on login prevents replay of signed assertions"],
            ["4. Public Key Directory", "Maps user_id <-> N credential_ids, COSE pubkeys, BE/BS, signCount", "Read-only DB leak gives attackers ZERO authentication power"],
            ["5. Assertion Verifier", "Parses CBOR authData, verifies origin, rpIdHash, UV, signature", "Always use audited WebAuthn library (py_webauthn / SimpleWebAuthn)"],
        ],
        [175.0, 270.0, 253.0],
    )
    b.add_diagram(10, "Five architecture components implementing W3C WebAuthn from client browser to Redis challenge store")

    b.add_h3("1. Relying Party (`rpId`) & Browser Origin Boundary")
    b.add_body([
        ("Browsers verify that ", False),
        ("rpId", True),
        (" equals the current host or a registrable suffix domain (never a public suffix like ", False),
        ("com", True),
        (" or unrelated domain) before handing the request to your authenticator.", False),
    ])
    b.add_h3("2. CBOR `authenticatorData` + `clientDataJSON`")
    b.add_body([
        ("Every assertion cryptographically signs ", False),
        ("authData || SHA256(clientDataJSON)", True),
        (". ", False),
        ("clientDataJSON", True),
        (" locks the exact ", False),
        ("challenge", True),
        (" and ", False),
        ("origin", True),
        (", while ", False),
        ("authData", True),
        (" locks ", False),
        ("rpIdHash", True),
        (", ", False),
        ("UP/UV/BE/BS", True),
        (" flags, and ", False),
        ("signCount", True),
        (".", False),
    ])
    b.add_h3("3. Single-Use Challenge Cache (`GETDEL`)")
    b.add_body([
        ("Challenges MUST be stored server-side cleanly (never trusted inside client hidden fields) and burned atomically upon first verification so replaying the exact assertion bytes fails instantly.", False),
    ])
    b.add_h3("4. Hybrid Transport (`caBLE` / Cross-Device QR)")
    b.add_body([
        ("Logging into an unfamiliar desktop Chrome using a passkey on your iPhone works over Bluetooth Low Energy proximity + E2EE encrypted WebSocket tunnel—never storing the passkey onto the guest desktop.", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. Challenge Request: ", True), ("User visits login page; server stores random 32B challenge + rpId='app.acme.com' in Redis (TTL 120s).", False)],
        [("2. OS Authenticator Prompt: ", True), ("Browser invokes navigator.credentials.get(); OS shows matching passkey(s) for app.acme.com ONLY.", False)],
        [("3. Local Biometric / PIN Unlock: ", True), ("User scans Face ID / Touch ID (UV=true); private key signs authData || SHA256(clientDataJSON).", False)],
        [("4. Atomic Server Verify: ", True), ("Server fetches & deletes challenge (GETDEL), verifies origin=='https://app.acme.com', rpIdHash, UV flag, and ECDSA public key sig.", False)],
        [("5. Session Mint & Audit: ", True), ("Backend updates last_used_at + signCount (if > 0), stamps amr=['hwk','user'], and issues full authenticated session.", False)],
    ])
    b.add_diagram(11, "Five-step WebAuthn login ceremony from atomic Redis challenge to signature verification")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Never write raw ASN.1/COSE CBOR parsing by hand in production! Use audited FIDO-conformant libraries: Python ", False),
        ("webauthn (py_webauthn)", True),
        (", Node/TypeScript ", False),
        ("@simplewebauthn/server", True),
        (", Go ", False),
        ("go-webauthn/webauthn", True),
        (", or WebAuthn embedded cleanly inside Okta, Auth0, Keycloak, and AWS Cognito. ", False),
        ("In other words, these libraries convert browser Binary ", False),
        ("ArrayBuffer", True),
        (" -> ", False),
        ("base64url", True),
        (" JSON seamlessly and catch subtle CBOR/COSE edge cases.", False),
    ])
    b.add_diagram(12, "Standard libraries handling CBOR/COSE parsing, origin assertions, and Conditional UI")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_code([
        "import hashlib, hmac, json, os",
        "",
        "CHALLENGES: dict[str, dict] = {}  # challenge_hex -> {'rp_id': str, 'used': False}",
        "PUBKEYS: dict[str, dict] = {}     # cred_id -> {'user_id': str, 'sign_count': int, 'secret_pub': bytes}",
        "",
        "def start_webauthn_login(rp_id: str) -> str:",
        "    chal = os.urandom(16).hex()",
        "    CHALLENGES[chal] = {'rp_id': rp_id, 'used': False}",
        "    return chal",
        "",
        "def verify_webauthn_assertion(cred_id: str, client_json_bytes: bytes, auth_flags: int,",
        "                              rp_id_hash: bytes, sign_count: int, sig: bytes) -> str:",
        "    cd = json.loads(client_json_bytes)",
        "    state = CHALLENGES.get(cd.get('challenge', ''))",
        "    if not state or state['used']:",
        "        raise PermissionError('missing or replayed challenge')",
        "    state['used'] = True  # atomic GETDEL in Redis!",
        "    if cd.get('origin') != f\"https://{state['rp_id']}\" or not hmac.compare_digest(rp_id_hash, hashlib.sha256(state['rp_id'].encode()).digest()):",
        "        raise PermissionError('phishing origin or rpId mismatch')",
        "    if not (auth_flags & 0x05 == 0x05):  # UP (0x01) + UV (0x04) both mandatory!",
        "        raise PermissionError('user verification (UV) required')",
        "    rec = PUBKEYS.get(cred_id)",
        "    if not rec:",
        "        raise PermissionError('unknown credential_id')",
        "    if rec['sign_count'] > 0 and sign_count <= rec['sign_count']:",
        "        raise PermissionError('possible cloned authenticator detected')",
        "    expected = hmac.new(rec['secret_pub'], rp_id_hash + hashlib.sha256(client_json_bytes).digest(), hashlib.sha256).digest()",
        "    if not hmac.compare_digest(expected, sig):",
        "        raise PermissionError('invalid cryptographic assertion signature')",
        "    rec['sign_count'] = sign_count",
        "    return rec['user_id']",
    ])
    b.add_diagram(13, "Code pipeline enforcing atomic challenge burn, strict origin/rpIdHash, UV flags, and signCount")
    b.add_table(
        [
            ["Line(s)", "Construct", "WebAuthn Invariant Verified"],
            ["14-17", "if not state or state['used']: state['used']=True", "Burns random challenge atomically to block replay attacks"],
            ["18-19", "cd['origin'] == https://{rp_id} & rp_id_hash check", "Kills reverse-proxy AiTM phishing on lookalike domains cleanly"],
            ["20-21", "auth_flags & 0x05 == 0x05", "Requires BOTH User Present (0x01) AND User Verified Face/PIN (0x04)"],
            ["25-26", "if rec['sign_count'] > 0 and sign_count <= rec['sign_count']", "Catches hardware clones while tolerating synced passkeys (count=0)"],
            ["27-29", "cryptographic signature verification (ECDSA P-256 in prod)", "Verifies assertion was truly signed by the enrolled keypair"],
        ],
        [105.0, 265.0, 328.0],
    )
    b.add_body([
        ("Using it:", True),
        (" passing a valid signature minted for ", False),
        ("https://fake-acme.com", True),
        (" immediately triggers ", False),
        ("phishing origin or rpId mismatch", True),
        (" even if the attacker captured every byte of the challenge.", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_table(
        [
            ["Fault / Attack Scenario", "Required Behavior", "Negative Test"],
            ["Wrong origin / phishing proxy URL", "Reject BEFORE checking user account cleanly", "origin='https://evil.com' -> PermissionError('phishing origin...')"],
            ["Replay exact signed WebAuthn JSON twice", "Reject 2nd request via atomic GETDEL challenge burn", "Submit same assertion twice -> 2nd raises 'missing or replayed'"],
            ["Hardware signCount goes backward (cloned YubiKey)", "Block login & alert SOC team immediately", "Enrolled count=50, incoming=12 -> PermissionError('cloned...')"],
            ["User cancels Face ID / UV=false", "Reject passwordless login when UV required", "auth_flags=0x01 (UP only, no UV) -> PermissionError('UV required')"],
        ],
        [185.0, 250.0, 263.0],
    )
    b.add_code([
        "def test_webauthn_invariants():",
        "    CHALLENGES.clear(); PUBKEYS.clear()",
        "    rp_h = hashlib.sha256(b'app.acme.com').digest()",
        "    PUBKEYS['cred_1'] = {'user_id': 'u_1', 'sign_count': 5, 'secret_pub': b'key_pub_sim'}",
        "    chal = start_webauthn_login('app.acme.com')",
        "    bad_cd = json.dumps({'challenge': chal, 'origin': 'https://acme-login.evil'}).encode()",
        "    sig = hmac.new(b'key_pub_sim', rp_h + hashlib.sha256(bad_cd).digest(), hashlib.sha256).digest()",
        "    try:",
        "        verify_webauthn_assertion('cred_1', bad_cd, 0x05, rp_h, 6, sig)",
        "        assert False",
        "    except PermissionError as exc:",
        "        assert 'origin' in str(exc)",
    ])
    b.add_diagram(14, "Negative unit tests catching phishing origins, replay attempts, missing UV flags, and cloned counters")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Watch two real-world WebAuthn subtleties closely: first, ", False),
        ("Synced Passkeys emit `signCount = 0` consistently", True),
        (" because iCloud/Google Keychains replicate private keys safely across multiple phones and laptops without synchronizing a global hardware counter! If your backend blindly rejects ", False),
        ("signCount <= 0", True),
        (" instead of checking ", False),
        ("if sign_count > 0 or rec.sign_count > 0", True),
        (", every iPhone/Android passkey user fails login.", False),
    ])
    b.add_body([
        ("Second, distinguish ", False),
        ("User Verification (`UV`)", True),
        (" from ", False),
        ("Enterprise Attestation / AAGUID Enforcement", True),
        (": consumer apps generally skip vendor attestation (protecting user device privacy), whereas regulated corporate SSO inspects ", False),
        ("BE=0", True),
        (" (not backup-eligible) and ", False),
        ("AAGUID", True),
        (" certificates so staff cannot enroll personal synced browsers as hardware admin keys.", False),
    ])
    b.add_diagram(15, "Advanced nuances: why Synced Passkeys keep signCount=0 vs. Enterprise AAGUID hardware gating")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Skipping server-side origin / rpIdHash checks in custom verifiers: ", True), ("Completely destroys WebAuthn's entire anti-phishing guarantee.", False)],
        [("2. Checking signature BEFORE deleting the challenge non-atomically: ", True), ("Creates race-condition replay windows.", False)],
        [("3. Hard-rejecting signCount == 0 for consumer synced passkeys: ", True), ("Breaks logins from Apple iCloud Passkeys & Google Password Manager.", False)],
        [("4. Letting users register only ONE unbacked device key with no backup / recovery: ", True), ("Dropping that single laptop locks them out permanently or forces weak helpdesk SMS resets.", False)],
    ])
    b.add_diagram(16, "Four subtle WebAuthn/Passkey implementation bugs and their fixes")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_table(
        [
            ["Related Concept", "How It Relates to Passkeys"],
            ["The Authentication Factors (2.3)", "Passkeys unite Device Key ('Have') + Biometric/PIN ('Are'/'Know') in 1 tap"],
            ["Multi-Factor Authentication (2.6)", "Passkeys represent gold-standard phishing-resistant MFA"],
            ["Account Recovery (2.8)", "Handles device loss if a user loses ALL passkey-synced devices"],
            ["Mutual TLS (2.10)", "Similar asymmetric pubkey auth, designed for servers/workloads vs. human browsers"],
        ],
        [210.0, 488.0],
    )
    b.add_diagram(17, "Relationship map connecting Passkeys to Factors, Phishing-Proof MFA, Recovery, and mTLS")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Passkey Mode", "Best For", "Strength", "Trade-Off"],
            ["Synced Multi-Device Passkeys", "Consumer web, mobile SaaS, e-commerce", "Effortless 1-tap login; survives phone loss via E2EE cloud sync", "Relies on user's Apple/Google/1Password cloud security"],
            ["Conditional UI (Autofill) + PW Fallback", "Gradual migration of legacy password apps", "Zero UX shock; guides users naturally to passkeys", "Account remains phishable until weak password factor is retired"],
            ["Device-Bound Hardware Keys (YubiKey)", "Cloud prod admins, banking treasury, AAL3", "Non-exportable silicon key + AAGUID enforcement", "$30–$60/key + requires spare backup key per employee"],
            ["Passkey-Only (Passwordless Day-1)", "New high-security fintech/greenfield apps", "Zero credential stuffing or forgotten-password tickets", "Must engineer rock-solid account recovery (Topic 2.8) from Day 1"],
        ],
        [185.0, 165.0, 175.0, 173.0],
    )
    b.add_diagram(18, "Trade-offs comparing Synced Passkeys, Hybrid Migration, Hardware Keys, and Pure Passwordless")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("How do Passkeys prevent Evilginx / reverse-proxy phishing attacks where traditional 6-digit TOTP fails? ", True), ("WebAuthn cryptographically binds clientDataJSON.origin and authData.rpIdHash via OS/browser enforcement—the OS refuses to unlock keys for fake domains and signatures carry the true domain.", False)],
        [("If a company's PostgreSQL user/passkey table leaks completely, can attackers use those credentials to log in? ", True), ("No—the server stores only asymmetric public keys and credential IDs, containing zero private keys or password digests.", False)],
        [("Why shouldn't a WebAuthn verifier throw 'cloned device' on every signCount == 0 login? ", True), ("Multi-device Synced Passkeys keep signCount=0 intentionally because iCloud/Google sync keys across user phones without a shared atomic hardware counter.", False)],
        [("How can an enterprise stop staff from using consumer cloud-synced passkeys on admin SSO? ", True), ("Check the WebAuthn Backup Eligible (BE=0) flag and verify manufacturer Attestation (AAGUID) during registration.", False)],
    ])
    b.add_diagram(19, "Four classic system design interview questions on Passkeys, WebAuthn, and sync security")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Can you explain WebAuthn vs. CTAP2 in one sentence each? (Browser JS API vs. USB/NFC/BLE transport to authenticator.)", False)],
        [("2. ", True), ("What two fields cryptographically pin an assertion to the true site? (clientDataJSON.origin and authData.rpIdHash.)", False)],
        [("3. ", True), ("What is the difference between UP (0x01) and UV (0x04) flags? (Button tap vs. local biometric/PIN verification.)", False)],
        [("4. ", True), ("Why do synced passkeys return signCount == 0? (Cloud-replicated keys across devices do not maintain a single monotonic hardware counter.)", False)],
    ])
    b.add_diagram(20, "Four-point mastery check before moving to 2.8 Account recovery")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Resource", "Body / Author", "Key Focus"],
            ["W3C WebAuthn Level 2 & Level 3", "W3C & FIDO Alliance", "Registration/Assertion verification, Conditional UI, and BE/BS flags"],
            ["FIDO2 CTAP 2.1 Specification", "FIDO Alliance", "Authenticator transport, hybrid QR caBLE, and PIN/bio UV"],
            ["Passkeys.dev (W3C WebAuthn CG)", "Apple, Google & Microsoft", "Cross-platform UX patterns and synced passkey migration guidance"],
            ["SimpleWebAuthn / py_webauthn Docs", "Matthew Miller / Duo Labs", "Production backend verification and CBOR/COSE testing patterns"],
        ],
        [195.0, 175.0, 328.0],
    )
    b.add_diagram(21, "Authoritative WebAuthn, FIDO2 CTAP2, and Passkeys standards behind this note")

    return b


def make_diagrams():
    specs = []
    d1 = (
        card(65, 145, 290, 195, "Device Secure Key", "Private key stays in silicon/cloud", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_key(210, 190, "#1F3B8A"))
        + card(415, 145, 290, 195, "Browser Origin Bind", "Enforces exact rpId + HTTPS origin", "#ECFDF5", "#0F756E", "#0F756E", icon_shield(560, 190, "#0F756E"))
        + card(765, 145, 290, 195, "Server Public Key", "Zero shared secret in DB!", "#FFF7ED", "#B5540A", "#B5540A", icon_lock(910, 190, "#B5540A"))
        + arrow(355, 242, 415, 242) + arrow(705, 242, 765, 242)
        + card(130, 415, 860, 165, "Two Guarantees: SQL Dumps Yield Zero Secrets & Phishing Sites Cannot Trigger Signatures", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "Passkey Core Model: Device Private Key + TLS Origin Binding + Public-Key Verifier", d1))

    d2 = (
        card(55, 145, 225, 165, "2014: FIDO U2F", "First 2FA USB key", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 145, 225, 165, "2019: WebAuthn", "Passwordless + CTAP2", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(585, 145, 225, 165, "2022: Synced Keys", "iCloud / Google E2EE", "#ECFDF5", "#0F756E", "#0F756E")
        + card(850, 145, 215, 165, "2024+: Level 3", "Conditional UI + BE/BS", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(130, 405, 860, 165, "Adoption Unlock: Encrypted Multi-Device Passkey Sync Eliminated 'Lost Phone = Locked Out'", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Ten-Year Evolution From USB U2F Keys to Cross-Platform Synced Passkeys", d2))

    d3 = (
        card(75, 145, 290, 195, "Passkey", "Discoverable FIDO2 key", "#ECFDF5", "#0F756E", "#0F756E")
        + card(415, 145, 290, 195, "WebAuthn", "Browser/OS JS API", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(755, 145, 290, 195, "CTAP2", "USB/NFC/BLE transport", "#FFF7ED", "#B5540A", "#B5540A")
        + card(110, 415, 900, 165, "Key Distinction: Consumer Synced Passkeys (BE=1) vs. Non-Exportable Enterprise Hardware Keys (BE=0)", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d03_name.png", "Naming Map: Passkey UX vs. WebAuthn Browser API vs. CTAP2 Hardware Wire", d3))

    d4 = (
        card(130, 110, 860, 115, "Frontend Browser / OS (App Arch): navigator.credentials + Conditional UI", "Serializes base64url ArrayBuffers cleanly & prompts biometric OS modal", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + arrow(560, 225, 560, 270)
        + card(130, 275, 860, 120, "HLD IdP Auth Service (Primary Focus): Redis Challenge Store + Public Key Registry", "Enforces multi-key enrollment and cross-device QR login gracefully", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 395, 560, 440)
        + card(130, 445, 860, 105, "LLD COSE/CBOR Verifier: Strict rpIdHash, Origin, UV Flags, and Signature Math", "Delegates crypto parsing strictly to py_webauthn / SimpleWebAuthn", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d04_fit.png", "System Design Placement Across Browser WebAuthn API, IdP Challenge State, and COSE Verifier", d4))

    d5 = (
        card(85, 130, 440, 175, "Consumer SaaS & Commerce", "Synced Passkey + Autofill", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 130, 440, 175, "Banking & High Risk", "Passkey + UV=true on payout", "#FFF7ED", "#B5540A", "#B5540A")
        + card(85, 365, 440, 175, "Enterprise Admin SSO", "Device-Bound Hardware (BE=0)", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 365, 440, 175, "M2M Workloads (Use mTLS)", "Interactive UP excludes pods", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Select Synced Keys for Broad Conversion; Require Hardware Attestation for Admin Keys", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Four Deployment Profiles for Passkeys Across Consumer, Fintech, and Enterprise SSO", d5))

    d6 = (
        card(85, 135, 440, 185, "Discoverable Credential", "Username-less tap via userHandle", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 135, 440, 185, "rpIdHash & origin", "Cryptographic anti-phishing anchor", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(85, 385, 440, 185, "UP vs. UV Flags", "Presence tap vs. Bio/PIN unlock", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 385, 440, 185, "BE/BS & signCount", "Backup flags + hardware counter", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d06_basics.png", "Four Essential WebAuthn Protocol Primitives Before Implementing Passkeys", d6))

    d7 = (
        card(90, 145, 430, 290, "Registration (create)", "Mints keypair inside device; stores (cred_id, COSE pubkey, flags)", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 145, 430, 290, "Authentication (get)", "Signs challenge + HTTPS origin; server verifies sig via stored pubkey", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(520, 290, 600, 290, "reused daily", "#0F756E", label_dy=-14)
        + card(140, 495, 840, 110, "Invariant: Both Ceremonies Verify Fresh Nonce + Exact rpIdHash + Origin", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Symmetric Verification Checks Across WebAuthn Registration vs. Assertion", d7))

    d8 = (
        card(70, 115, 460, 425, "BEFORE: Phishable Password + OTP", "Evilginx reverse proxy grabs creds live", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "User Visits fake-cloud.co", "Human eyeballs fooled by typo", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "Proxy Forwards PW + 6-Digit", "Instant session takeover!", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: WebAuthn Origin Pinning", "Browser enforces rp.id strictly", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "OS Finds 0 Keys for Fake Host", "Prompt never appears on evil site!", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "Signed clientDataJSON Origin", "Real backend rejects mismatched origin", "#FFFFFF", "#0F756E", "#0F756E")
        + card(160, 580, 800, 90, "Outcome: Real-Time Phishing Proxies Fail Without Relying on User Vigilance", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Why Lookalike Phishing Proxies Fail Against Passkeys", d8))

    d9 = (
        card(80, 155, 290, 195, "Real Bank Door", "Ring auto-creates unique key", "#ECFDF5", "#0F756E", "#0F756E")
        + card(415, 155, 290, 195, "Fake Cardboard Shop", "Wrong address -> stays locked!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(750, 155, 290, 195, "Door Address Stamp", "Embedded in wax seal proof", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(110, 430, 900, 155, "Where the Analogy Breaks: E2EE Cloud Keychain Sync Prevents Lost-Device Lockout", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Per-Website Signet Ring Analogy: Storefront Origin Check vs. Synced Cloud Backups", d9))

    d10 = (
        card(75, 135, 300, 155, "Browser WebAuthn API", "Origin-locked JSON payload", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 135, 300, 155, "Authenticator Chip", "Secure Enclave / YubiKey", "#ECFDF5", "#0F756E", "#0F756E")
        + card(745, 135, 300, 155, "Redis Nonce Store", "Atomic GETDEL challenges", "#FFF7ED", "#B5540A", "#B5540A")
        + card(150, 365, 390, 155, "Public Key DB", "Non-secret COSE pubkeys", "#F2F5FA", "#475469", "#302E82")
        + card(580, 365, 390, 155, "CBOR / COSE Verifier", "Audited WebAuthn server lib", "#EEF2FF", "#1F3B8A", "#1F3B8A")
    )
    specs.append(("d10_parts.png", "Five Core Components Spanning Browser, Device Silicon, Redis, and Server", d10))

    d11 = (
        card(70, 110, 185, 80, "User + OS", "Face ID + Key", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "Browser API", "WebAuthn JSON", "#F2F5FA", "#475469", "#302E82")
        + card(600, 110, 185, 80, "Auth Server", "COSE Verifier", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "Redis + DB", "Nonce & Pubkey", "#FFF7ED", "#B5540A", "#B5540A")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(692, 240, 957, 240, "1. Store 32B Challenge (TTL 120s)", "#B5540A", label_dy=-14)
        + arrow(692, 315, 427, 315, "2. PublicKeyCredentialRequestOptions", "#0F756E", label_dy=-14)
        + arrow(427, 395, 162, 395, "3. Face ID (UV) -> Sign authData + hash", "#1F3B8A", label_dy=-14)
        + arrow(162, 480, 692, 480, "4. Submit Assertion -> GETDEL Challenge", "#0F756E", label_dy=-14)
        + arrow(692, 565, 162, 565, "5. Verify Origin/rpIdHash/Sig -> Login!", "#302E82", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step End-to-End WebAuthn Passkey Authentication Ceremony", d11))

    d12 = (
        card(90, 145, 420, 210, "py_webauthn / SimpleWebAuthn", "Safe CBOR/COSE & origin checks", "#ECFDF5", "#0F756E", "#0F756E")
        + card(610, 145, 420, 210, "Hybrid QR Transport (caBLE)", "Sign desktop login from phone securely", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(140, 430, 840, 155, "Golden Rule: Use Audited FIDO2 Server Libraries—Never Parse ASN.1 / CBOR Manually", "", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "Production WebAuthn Server Tooling and Cross-Device Hybrid QR Transport", d12))

    d13 = (
        card(65, 145, 225, 165, "Burn Challenge", "Atomic GETDEL", "#FEF2F2", "#991B1B", "#991B1B")
        + card(320, 145, 225, 165, "Origin + rpId", "Pin exact HTTPS", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(575, 145, 225, 165, "Flags 0x05", "Verify UP + UV", "#FFF7ED", "#B5540A", "#B5540A")
        + card(830, 145, 225, 165, "Verify Sig", "P-256 / Ed25519", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(290, 227, 320, 227) + arrow(545, 227, 575, 227) + arrow(800, 227, 830, 227)
        + card(140, 395, 840, 170, "All 4 Gates Pass Before Session Issue -> Replays & Phishing Proxies Fail Closed", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d13_code.png", "Code Pipeline Executing Challenge Burn, Origin Pinning, UV Flag, and Sig Verify", d13))

    d14 = (
        card(90, 140, 440, 160, "Origin != https://rp_id", "Blocks phishing proxies cleanly", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 140, 440, 160, "Replayed Assertion JSON", "Rejected by burned challenge", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 360, 440, 160, "signCount < Stored (>0)", "Flags hardware key cloning!", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 360, 440, 160, "Flags Lack UV (0x04)", "Enforces biometric/PIN tap", "#EEF2FF", "#1F3B8A", "#1F3B8A")
    )
    specs.append(("d14_testing.png", "Four Negative WebAuthn Security Tests Covering Phishing, Replay, and Cloning", d14))

    d15 = (
        card(90, 145, 430, 220, "Synced Passkey signCount=0", "MUST allow when both stored & new=0!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(600, 145, 430, 220, "Enterprise BE=0 + AAGUID", "Rejects syncable consumer keys on SSO", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(120, 435, 880, 155, "Distinction: Consumer Apps Maximize Sync Convenience; Corp Admins Require Hardware BE=0", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Deep Subtlety: Consumer Synced Passkeys vs. Enterprise Device-Bound Keys", d15))

    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Skip origin Check", "Breaks WebAuthn anti-phishing!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: Reuse Nonce", "Allows replay attacks cleanly", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: Reject count==0", "Breaks iCloud/Google Passkeys!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: Single Unsynced Key", "Lost phone locks user out forever", "#FEF2F2", "#991B1B", "#991B1B")
        + card(180, 565, 760, 90, "Fix: Use Audited WebAuthn Libs, Burn Nonces Atomically, Allow signCount=0 Sync", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Subtle Passkey Implementation Bugs and How to Prevent Them", d16))

    d17 = (
        card(90, 140, 440, 195, "Passkeys / FIDO2 (2.7)", "Asymmetric human browser login", "#ECFDF5", "#0F756E", "#0F756E")
        + card(590, 140, 440, 195, "Auth Factors (2.3) & MFA (2.6)", "Have + Are in a single tap", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(90, 405, 440, 195, "Account Recovery (2.8)", "Safety net when all devices lost", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "Mutual TLS (2.10)", "Asymmetric keys for M2M pods", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d17_relatives.png", "How Passkeys Connect to MFA Factors, Recovery, and Server-to-Server mTLS", d17))

    d18 = (
        card(75, 145, 300, 360, "Synced Passkeys", "Zero password UX; cloud backup", "#ECFDF5", "#0F756E", "#0F756E")
        + card(410, 145, 300, 360, "Hybrid Passkey + PW", "Smooth transition; legacy risk", "#FFF7ED", "#B5540A", "#B5540A")
        + card(745, 145, 300, 360, "Hardware YubiKey", "Max AAL3 control; $30+/staff", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(150, 560, 820, 95, "Practical Rule: Conditional UI Synced Passkeys for Users + Hardware Keys for Admins", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Trade-Offs Across Synced Passkeys, Hybrid Migration, and Hardware Keys", d18))

    d19 = (
        card(80, 150, 440, 180, "Q1: Beats Evilginx How?", "Origin + rpIdHash signed strictly", "#ECFDF5", "#0F756E", "#0F756E")
        + card(600, 150, 440, 180, "Q2: DB Pubkey Leak Impact?", "Zero secrets leaked to attackers", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(80, 390, 440, 180, "Q3: Why signCount == 0?", "Multi-device cloud sync keys", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 390, 440, 180, "Q4: Block Synced on Admin?", "Check BE=0 + AAGUID attest", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d19_interview.png", "Four Core System Design Interview Angles on Passkeys and WebAuthn", d19))

    d20 = (
        card(100, 130, 920, 110, "1. Differentiate WebAuthn API vs. CTAP2 protocol?", "Browser JS API vs. USB/NFC/BLE wire", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. Which fields defeat live reverse-proxy phishing?", "clientDataJSON.origin + rpIdHash", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 410, 920, 110, "3. What do UP and UV flags mean?", "Presence tap vs. Face ID/PIN check", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 550, 920, 110, "4. Why keep signCount=0 allowed on consumer logins?", "iCloud/Google synced keys use count=0", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.8 Account Recovery", d20))

    d21 = (
        card(80, 160, 290, 220, "W3C WebAuthn L2/3", "Core Browser/Server Spec", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "FIDO CTAP 2.1", "Hardware & Hybrid QR Spec", "#FFF7ED", "#B5540A", "#B5540A")
        + card(750, 160, 290, 220, "Passkeys.dev", "Synced UX Best Practices", "#ECFDF5", "#0F756E", "#0F756E")
        + card(160, 450, 800, 130, "Authoritative Specifications Behind Passkeys, WebAuthn, and FIDO2", "W3C + FIDO Alliance + Platform Passkey Working Groups", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative References Behind Passkeys, WebAuthn, and FIDO2", d21))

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
