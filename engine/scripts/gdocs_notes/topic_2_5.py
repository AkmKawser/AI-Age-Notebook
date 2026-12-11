import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.5"
HEADING_TITLE = "2.5 Password policy and NIST 800-63B"
SLUG = "2_5"
CAT_TABLE_IDX = 1
CAT_ROW_IDX = 5


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from NIST SP 800-63B & SP 800-63-4 Section 5.1.1 (Memorized Secret Authenticators), Troy Hunt / Have I Been Pwned Pwned Passwords (k-Anonymity Range API), and OWASP Authentication Cheat Sheet.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("A modern password policy defines the rules controlling how memorized user secrets are chosen, checked against known breaches, throttled during online attacks, and retired. ", False),
        ("That is, instead of harassing users with absurd rules like 'must include 1 uppercase, 1 digit, 1 symbol, change every 90 days, and cannot copy-paste', modern NIST SP 800-63B prioritizes ", False),
        ("length (passphrases), breach blocklists, password-manager paste support, and rate limiting", True),
        (".", False),
    ])
    b.add_body([
        ("Decades of empirical breach analysis proved that forcing complex character-class rules and periodic 90-day rotation actually ", False),
        ("lowered", True),
        (" real entropy: humans reacted by picking predictable patterns such as ", False),
        ("Spring2024!", True),
        (", incrementing the digit to ", False),
        ("Summer2024!", True),
        (", or writing passwords on sticky notes.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" attackers crack via credential-stuffing breach dumps and GPU rule-based mutations (which always capitalize letter 1 and append ", False),
        ("1!", True),
        ("). ", False),
        ("By this I mean, ", False),
        ("'correct-horse-battery-staple'", True),
        (" (4 random lowercase words, zero symbols) resists cracking vastly better than ", False),
        ("'P@ssw0rd!'", True),
        ("—provided your validator rejects any password found in real breach corpora.", False),
    ])
    b.add_diagram(1, "Modern NIST 800-63B paradigm: length + breach blocklists + manager support beat rotation & composition")
    b.add_callout("Key idea:", "Stop enforcing arbitrary symbol rules and arbitrary 90-day expiry; enforce length (8–15+ min, >=64 max), block leaked breach passwords, allow pasting, and rotate ONLY upon evidence of compromise.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why old rules existed:", True),
        (" in 2003, Bill Burr authored NIST SP 800-63 Appendix A under good intentions before modern large-scale breach data existed, recommending mixed-case+symbol rules and 90-day resets.", False),
    ])
    b.add_body([
        ("What changed:", True),
        (" Carnegie Mellon, Microsoft Research, and billion-row breach leaks showed attackers guessed ", False),
        ("Pa$$w0rd1!", True),
        (" almost instantly. In ", False),
        ("2017", True),
        (", Bill Burr publicly apologized, and NIST SP 800-63B (plus SP 800-63-4 in 2024) overturned the old rules: banning forced rotation, banning composition rules, banning hint/KBA questions, and requiring breached-password blocklists.", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Policy Shift"],
            ["2003", "NIST SP 800-63 (Original)", "Recommended character-class complexity + periodic rotation (later regretted)"],
            ["2016–2017", "NIST SP 800-63B Final", "Banned arbitrary expiry, composition rules & hints; mandated breached-password checks"],
            ["2018", "HIBP k-Anonymity Range API", "Enabled safe 5-char SHA-1 prefix breach checks without leaking plaintext passwords"],
            ["2024", "NIST SP 800-63-4 Draft/Rev", "Elevated min 15 chars for password-only (1FA) accounts; strengthened rate limiting"],
        ],
        [115.0, 230.0, 353.0],
    )
    b.add_diagram(2, "20-year reversal from 2003 complexity/rotation myths to 2017–2024 NIST 800-63B evidence-based policy")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" NIST calls passwords ", False),
        ("'memorized secrets'", True),
        (" inside SP 800-63B ('Digital Identity Guidelines — Authentication and Lifecycle Management') to highlight that policy must match real human memory and attacker math.", False),
    ])
    b.add_table(
        [
            ["Term", "Why This Name", "Policy Implication"],
            ["Password Policy", "Governance contract between UX and Security", "Dictates signup validation, login throttling, and reset triggers"],
            ["NIST SP 800-63B", "Federal Special Publication Volume B (Authentication)", "De-facto global baseline cited by SOC2, PCI-DSS, and enterprise auditors"],
            ["Memorized Secret", "Any secret humans memorize (password OR long passphrase)", "Encourages multi-word passphrases up to 64–128 chars instead of 8-char puzzles"],
            ["Breach Corpus Check", "Checking password against previously leaked dumps", "Immediately kills credential stuffing of '123456' or 'Summer2024!'"],
        ],
        [160.0, 240.0, 298.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant is ", False),
        ("'align rules with actual attacker math, not superstition'", True),
        (". Length and uniqueness defeat guessing far better than punctuation checkboxes.", False),
    ])
    b.add_callout("Caution:", "Passing SOC2 or PCI-DSS auditors sometimes triggers legacy checklists asking for '90-day expiration'. Cite NIST SP 800-63B Section 5.1.1.2 & PCI-DSS 4.0 Section 8.3.6 explicitly to justify MFA + breach monitoring instead of forced calendar expiry.")
    b.add_diagram(3, "Why 'Memorized Secret Policy' centers on length, breach checks, and human UX compatibility")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("Password policy spans Requirements (compliance standards and MFA pairing), Application Architecture (signup validation + k-Anonymity HIBP calls + login rate-limit middleware), and Low-Level Design (Unicode normalization and constant-time checks).", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Role Here", "Concrete Mechanisms"],
            ["1. Requirements (Focus)", "Primary Level", "Choose NIST 800-63B min lengths (8+ with MFA, 15+ without) and lock-out rules"],
            ["2. High-Level Design", "External Integration", "Mirror/sync HIBP breach dataset locally or call k-Anonymity edge cache"],
            ["3. Application Architecture (Focus)", "Primary Level", "Enforce signup blocklist, allow paste/Unicode, and rate-limit per account/IP"],
            ["4. Low-Level Design", "Implementation", "Pre-check SHA-1 5-char prefix range before Argon2id hashing during registration"],
        ],
        [190.0, 145.0, 363.0],
    )
    b.add_diagram(4, "System design placement bridging compliance policy, cached breach lookups, and signup validation")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_table(
        [
            ["Environment", "Policy Configuration", "Critical Nuance"],
            ["Consumer SaaS (With MFA)", "Min 8 chars (12 recommended), allow >=64 chars, HIBP check", "Keep signup smooth; encourage passkeys and password managers"],
            ["Password-Only / Single-Factor", "NIST 800-63-4 recommends min 15 chars + HIBP + strict rate limit", "Longer minimum mitigates lack of a second factor"],
            ["Admin / Internal Tools", "Pair strong passphrases with mandatory hardware FIDO2 / SSO", "Password policy protects fallback/break-glass logins cleanly"],
            ["API Keys / Service Secrets (NOT Here)", "Use 256-bit CSPRNG machine tokens—not human password policy", "Never force humans to rotate non-human passwords manually"],
        ],
        [180.0, 260.0, 258.0],
    )
    b.add_diagram(5, "Four environments tailoring length minimums, breach checks, and MFA pairing")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_table(
        [
            ["Concept", "Plain Meaning", "NIST 800-63B Rule"],
            ["Composition Rule", "Forcing '1 upper + 1 lower + 1 digit + 1 symbol'", "FORBIDDEN by NIST 800-63B (reduces true randomness)"],
            ["Arbitrary Expiry", "Forcing password changes every 30/60/90 days", "FORBIDDEN unless actual breach/compromise occurred"],
            ["k-Anonymity Breach API", "Sending ONLY first 5 hex chars of SHA-1(pw) to check breaches", "Preserves user plaintext password privacy completely"],
            ["Password Manager Paste", "Enabling clipboard paste in password inputs", "MUST allow pasting; disables onpaste='return false'"],
            ["Rate Limiting vs. Lockout", "Slowing online guesses (e.g., max 100/account) vs. full lock", "Throttle smoothly instead of permanent DoS account lockouts"],
        ],
        [170.0, 265.0, 263.0],
    )
    b.add_diagram(6, "Five NIST SP 800-63B primitives: banned rules, k-Anonymity check, paste support, and safe throttling")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("Good password policy maximizes ", False),
        ("real guessing entropy per human", True),
        (" while driving ", False),
        ("account takeover and helpdesk reset costs down", True),
        (". Compare outdated vs. NIST 800-63B policies cleanly:", False),
    ])
    b.add_table(
        [
            ["Policy Dimension", "Legacy 2003 Rules (Broken)", "Modern NIST SP 800-63B (Correct)"],
            ["Minimum & Maximum Length", "Min 8, silent truncation at 16 or 72 bytes", "Min 8 (15 for 1FA), MUST allow >= 64 characters (e.g., 128)"],
            ["Character Requirements", "Require upper, lower, digit, special (!@#)", "Zero composition rules; allow all printable ASCII + spaces + Unicode"],
            ["Password Rotation", "Mandatory change every 90 days", "Expire ONLY on proven compromise or user breach detection"],
            ["Known Breach Filtering", "Ignored or weak local word blacklist ('password')", "Check HIBP / compromised corpora, dictionary words, & user context"],
            ["Online Brute Force", "Lock account permanently after 3 bad guesses", "Rate limit >= 100 bad attempts across sliding window + risk step-up"],
        ],
        [165.0, 250.0, 283.0],
    )
    b.add_diagram(7, "Side-by-side comparison: outdated 2003 rules vs. evidence-backed NIST SP 800-63B")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("An enterprise IT team mandates ", False),
        ("8+ chars, 1 uppercase, 1 digit, 1 symbol, change every 60 days, and disable clipboard paste", True),
        (". Employees immediately ditch their 24-character random password manager entries (because pasting is blocked!) and start picking ", False),
        ("CompanyJan24!", True),
        (", ", False),
        ("CompanyMar24!", True),
        (", ", False),
        ("CompanyMay24!", True),
        (". Credential-stuffing bots guess the next month's variant in two tries.", False),
    ])
    b.add_body([
        ("Adopting NIST SP 800-63B—removing forced expiry, enabling paste for password managers, accepting spaces up to 128 characters, and rejecting ", False),
        ("HIBP", True),
        ("/contextual strings like ", False),
        ("company+email", True),
        ("—eliminates predictable rotation patterns AND triples random password-manager adoption.", False),
    ])
    b.add_diagram(8, "Before vs. After: why blocking paste and forcing 60-day rotation produces weaker 'Season2024!' choices")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of ordering a ", False),
        ("high-security luggage combination lock", True),
        (". Outdated policy tells travelers: 'Pick a tiny 4-dial lock, paint dial #1 red, never use a pocket key organizer, and spin the dial combo to a brand-new code every Tuesday.' Travelers forget or pick ", False),
        ("1-2-3-4", True),
        (". NIST 800-63B says: 'Give them a 10-dial lock, let them carry a trusted vault key organizer (password manager), check that their combo isn't printed in public police mugbooks (HIBP), and change it only if stolen.'", False),
    ])
    b.add_diagram(9, "Combination lock analogy: longer keyspace + breach book checks beat tiny forced weekly resets")
    b.add_callout("Where the analogy breaks:", "Physical locks fail in private one dial at a time; online credential stuffing fires millions of previously breached passwords from unrelated sites simultaneously—making HIBP breach-list checking essential.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Component", "Role in Policy Enforcement", "Technical Detail"],
            ["1. Length & Charset Validator", "Checks min (8/15) & high max (128); normalizes spaces/Unicode NFKC", "Collapses multiple consecutive spaces per NIST, accepts full UTF-8"],
            ["2. Context & Dictionary Filter", "Rejects user's email, name, app name, and sequential keys", "Blocks alice, acmecorp, 12345678, qwertyui"],
            ["3. Breach Blocklist (k-Anonymity)", "Queries SHA-1 5-char hex prefix locally or against HIBP API", "Never transmits raw password or full SHA-1 digest over wire"],
            ["4. Sliding-Window Throttler", "Rate limits bad guesses per account and IP without easy DoS lockout", "Token bucket / CAPTCHA step-up instead of permanent lock"],
            ["5. Breach-Triggered Reset Hook", "Marks compromised credentials 'must reset' after intel alerts", "Watches darknet dumps / impossible logins; zero arbitrary 90-day timer"],
        ],
        [185.0, 255.0, 258.0],
    )
    b.add_diagram(10, "Five modular policy components validating signups cleanly and defending active accounts")

    b.add_h3("1. Length, Paste, and Unicode NFKC Guard")
    b.add_body([
        ("Replaces naive regex complexity with generous ceiling support (64–128 bytes), zero ", False),
        ("onpaste", True),
        (" interference, and Unicode ", False),
        ("NFKC/NFC", True),
        (" normalization so emojis or accented characters work reliably across mobile keyboards.", False),
    ])
    b.add_h3("2. Contextual Similarity Filter")
    b.add_body([
        ("Blocks passwords equal to or containing the account's own email local-part, domain/brand name, or repeated substrings (", False),
        ("aaaaaaaaaa", True),
        (") before invoking expensive hashing.", False),
    ])
    b.add_h3("3. Privacy-Preserving k-Anonymity Breach Check")
    b.add_body([
        ("Hashes the candidate password with SHA-1 ", False),
        ("ONLY for the HIBP lookup", True),
        (", sends ONLY the 5-character prefix (", False),
        ("GET /range/5BAA6", True),
        (") over TLS, receives ~500 matching suffixes locally, and checks if the remaining 35 hex chars appear in the returned list.", False),
    ])
    b.add_h3("4. Safe Online Rate Limiter")
    b.add_body([
        ("Enforces NIST SP 800-63B's max ", False),
        ("<= 100 failed attempts", True),
        (" bound over a rolling window using progressive delays/CAPTCHAs rather than permanent lockouts that let trolls lock out the CEO's email remotely.", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. UX Capture: ", True), ("User pastes 24-char generated passphrase from 1Password / Bitwarden into signup form (paste allowed cleanly).", False)],
        [("2. Fast Syntactic & Context Checks: ", True), ("Backend normalizes NFKC, verifies min length (>= 12/15) & max length (<= 128), and checks email/brand overlap.", False)],
        [("3. k-Anonymity Breach Lookup: ", True), ("Compute SHA-1 prefix (first 5 hex chars), query HIBP cache/API, reject if full suffix match >= 1 breach hit.", False)],
        [("4. Argon2id Commit: ", True), ("Hash via Argon2id + KMS Pepper (Topic 2.4) and save—storing zero expiration timestamp!", False)],
        [("5. Runtime Throttling: ", True), ("On future logins, sliding-window rate limiter caps bad guesses while breach monitors trigger targeted reset only if compromised.", False)],
    ])
    b.add_diagram(11, "Five-step cooperation from paste-friendly form through k-Anonymity HIBP check to Argon2id storage")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Enterprise CIAMs (Auth0, Cognito, Clerk, Keycloak) build breached-password detection and passwordless nudges straight into login pipelines. Under the hood, Cloudflare + Have I Been Pwned distribute a ", False),
        ("prefix-bucketed edge cache", True),
        (" responding in ", False),
        ("< 15 ms", True),
        (" cleanly, or enterprise teams mirror the HIBP SHA-1 binary dump directly inside a private Redis / Bloom Filter for sub-millisecond air-gapped lookups.", False),
    ])
    b.add_diagram(12, "How k-Anonymity HIBP edge caches and private Bloom Filters validate billions of leaks in <15ms")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_code([
        "import hashlib, unicodedata",
        "",
        "# Simulated k-Anonymity suffix table returned for prefix '5BAA6' (SHA-1 of 'password')",
        "MOCK_HIBP_RANGE = {'5BAA6': {'1E4C9B93F3F0682250B6CF8331B7EE68FD8': 9545824}}",
        "",
        "def validate_nist_800_63b(raw_pw: str, user_email: str, brand: str = 'acme') -> str:",
        "    pw = unicodedata.normalize('NFKC', raw_pw)",
        "    if len(pw) < 12 or len(pw.encode('utf-8')) > 128:",
        "        raise ValueError('password must be 12..128 bytes')",
        "    low = pw.lower()",
        "    local_part = user_email.split('@')[0].lower()",
        "    if brand.lower() in low or (len(local_part) >= 4 and local_part in low):",
        "        raise ValueError('password cannot contain username or site name')",
        "    sha1_hex = hashlib.sha1(pw.encode('utf-8')).hexdigest().upper()",
        "    prefix, suffix = sha1_hex[:5], sha1_hex[5:]",
        "    if suffix in MOCK_HIBP_RANGE.get(prefix, {}):",
        "        raise ValueError('password appeared in known data breach')",
        "    return pw",
    ])
    b.add_diagram(13, "Code pipeline enforcing length, brand/user blocklist, and k-Anonymity SHA-1 prefix breach lookup")
    b.add_table(
        [
            ["Line(s)", "Construct", "NIST SP 800-63B Clause"],
            ["7", "unicodedata.normalize('NFKC', raw_pw)", "Standardizes whitespace/Unicode characters before measuring"],
            ["8-9", "len(pw) < 12 or > 128 bytes", "Enforces strong length while permitting long passphrases"],
            ["10-13", "brand in low or local_part in low", "Blocks obvious context/service words that attackers try first"],
            ["14-17", "prefix, suffix = sha1_hex[:5], sha1_hex[5:]", "Implements k-Anonymity privacy-safe breached-password check"],
            ["No symbols/upper!", "Zero regex character-class rules", "Obeys NIST ban on complexity composition requirements"],
        ],
        [105.0, 260.0, 333.0],
    )
    b.add_body([
        ("Using it:", True),
        (" passing ", False),
        ("'correct-horse-battery-staple'", True),
        (" succeeds cleanly, while ", False),
        ("'AcmeAlice2024!'", True),
        (" or ", False),
        ("'passwordpassword'", True),
        (" is blocked deterministically with helpful UX feedback.", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_table(
        [
            ["Failure / Fault Case", "Safe Behavior", "Test Assertion"],
            ["HIBP external HTTP call times out", "Signups use local mini-blocklist fallback; never block all signups or crash", "Mock timeout -> local top-10k fallback runs cleanly"],
            ["Password contains user's email/brand", "Reject with clear UX message (never echo password back)", "'alice_acme_2025' -> ValueError"],
            ["Short 8-char breach password", "Reject on HIBP prefix+suffix match cleanly", "Known SHA-1 prefix hit -> ValueError"],
            ["Long 64-char spaces-only passphrase", "MUST pass cleanly without trimming internal spaces!", "'correct horse battery staple' -> PASS"],
        ],
        [185.0, 250.0, 263.0],
    )
    b.add_code([
        "def test_nist_policy_invariants():",
        "    assert validate_nist_800_63b('correct horse battery staple', 'alice@corp.com')",
        "    for bad in ['short', 'alice@12345678', 'my_acme_pass_2025']:",
        "        try:",
        "            validate_nist_800_63b(bad, 'alice@corp.com')",
        "            assert False, f'should reject {bad}'",
        "        except ValueError:",
        "            pass",
    ])
    b.add_diagram(14, "Automated policy tests confirming spaces-in-passphrases pass while breached & context strings fail")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Notice two advanced pitfalls when building policy validators: first, ", False),
        ("NEVER strip leading/trailing spaces inside password comparison!", True),
        (" NIST SP 800-63B allows spaces as valid passphrase characters; silently ", False),
        (".strip()", True),
        ("-ing whitespace weakens user secrets or breaks legitimate password manager strings. Second, ", False),
        ("never force password resets purely because a password is 90 days old", True),
        ("—instead subscribe to compromised-credential feeds and run async HIBP checks whenever breach corpuses update.", False),
    ])
    b.add_body([
        ("Also note ", False),
        ("zxcvbn", True),
        (" (by Dropbox) vs. pure HIBP lookups: lightweight estimators give helpful real-time strength bars while ", False),
        ("k-Anonymity HIBP", True),
        (" catches real-world leaked strings that estimators score as 'strong' (e.g., lyric quotes!).", False),
    ])
    b.add_diagram(15, "Combining zxcvbn UX strength feedback with k-Anonymity HIBP breach blocking")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Blocking clipboard paste (`onpaste='return false'`): ", True), ("Forces users to stop using 1Password/Bitwarden and pick weak typed passwords instead.", False)],
        [("2. Forcing 90-day password expiration: ", True), ("Produces 'Winter2024!' -> 'Spring2024!' increments and drives support reset tickets.", False)],
        [("3. Truncating or banning spaces/special chars silently: ", True), ("Breaks valid passphrases and causes mysterious failed logins.", False)],
        [("4. Sending plaintext passwords to external breach APIs: ", True), ("Always use k-Anonymity (5-char SHA-1 prefix) or an internal local Bloom Filter.", False)],
    ])
    b.add_diagram(16, "Four outdated password-policy habits banned by NIST SP 800-63B")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_table(
        [
            ["Related Topic", "Relationship to Password Policy"],
            ["Password Storage (2.4)", "2.5 governs accepted inputs & throttling; 2.4 secures hashes at rest via Argon2id"],
            ["Rate Limiting & Stuffing (7.4)", "Works alongside 2.5 to defeat automated distributed credential stuffing"],
            ["Passkeys / WebAuthn (2.7)", "Long-term elimination of memorized secrets altogether"],
            ["Multi-Factor Authentication (2.6)", "Compensates whenever users still pick moderately guessable memorized secrets"],
        ],
        [210.0, 488.0],
    )
    b.add_diagram(17, "How NIST 800-63B Password Policy connects to Storage, Stuffing Defense, MFA, and Passkeys")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Policy Strategy", "UX Friction", "Security Effect", "Recommended Scope"],
            ["NIST 800-63B (Length + HIBP + Paste)", "Very low (supports managers & words)", "Blocks leaked & predictable secrets cleanly", "Every password-based system"],
            ["Strict 15-Char Min (1FA Only)", "Moderate without password manager", "Needed when no 2FA exists", "Single-factor legacy endpoints"],
            ["zxcvbn Meter + HIBP", "Guides users toward strong passphrases", "Reduces helpdesk guessing tickets", "Consumer signups with UX polish"],
            ["Passwordless Passkeys Primary (2.7)", "Minimal (1-tap Face ID)", "Eliminates password policy trade-offs!", "Greenfield & modern auth flows"],
        ],
        [185.0, 165.0, 175.0, 173.0],
    )
    b.add_diagram(18, "Trade-offs balancing UX conversion vs. protection across 1FA, 2FA, and Passkeys")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("Why did NIST SP 800-63B abolish 90-day rotation and symbol composition rules? ", True), ("Breach studies proved users respond with predictable substitutions ('P@ssw0rd1!') and incremental date resets that attackers crack easily while degrading UX.", False)],
        [("How does Have I Been Pwned check if a user's password was breached without learning their password? ", True), ("Using k-Anonymity: the client/backend computes SHA-1(pw), sends only the first 5 hex characters, and searches ~500 returned suffixes locally.", False)],
        [("Why shouldn't an auth service permanently lock an account after 5 failed passwords? ", True), ("An attacker can trivially DoS every user's account just by trying 5 bad guesses per email; use sliding-window rate limiting + CAPTCHA/step-up throttling instead.", False)],
        [("What maximum password length should your signup form permit? ", True), ("NIST requires allowing at least 64 characters (commonly 128 bytes capped cleanly before Argon2id to prevent memory-DoS).", False)],
    ])
    b.add_diagram(19, "Four key interview topics covering NIST reversals, k-Anonymity privacy, and anti-DoS throttling")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Why must you never block clipboard pasting in password fields? (Blocking paste breaks password managers and pushes weak human secrets.)", False)],
        [("2. ", True), ("How many bytes of SHA-1 leave your server during a k-Anonymity HIBP check? (Only 5 hex chars = 20 bits, protecting the full secret.)", False)],
        [("3. ", True), ("When SHOULD you force a user to reset their password? (Only upon breach detection or suspected compromise—not a 90-day calendar.)", False)],
        [("4. ", True), ("Which is stronger: 'P@ss1!' or 'blue-ocean-coffee-lamp'? ('blue-ocean-coffee-lamp': vastly larger search space.)", False)],
    ])
    b.add_diagram(20, "Four-point mastery check before moving to 2.6 Multi-factor authentication (MFA)")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Resource", "Author / Body", "Core Insight"],
            ["NIST SP 800-63B & 800-63-4", "NIST", "Section 5.1.1 memorized secret rules banning composition/expiry"],
            ["Pwned Passwords v2 API", "Troy Hunt / Cloudflare", "k-Anonymity 5-char SHA-1 range breach-check protocol"],
            ["OWASP Authentication Cheat Sheet", "OWASP", "Rate limiting, enumeration defense, and length bounds"],
            ["Dropbox zxcvbn Paper (USENIX)", "Dan Wheeler", "Realistic entropy estimation beats naive character-class rules"],
        ],
        [195.0, 175.0, 328.0],
    )
    b.add_diagram(21, "Primary standards defining modern evidence-based password policy")

    return b


def make_diagrams():
    specs = []
    d1 = (
        card(60, 145, 295, 185, "Length First", "12–15+ min, >=64 max", "#ECFDF5", "#0F756E", "#0F756E")
        + card(412, 145, 295, 185, "Breach Blocklist", "HIBP k-Anonymity check", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_shield(560, 190, "#1F3B8A"))
        + card(765, 145, 295, 185, "Manager Friendly", "Paste + Spaces + UTF-8", "#FFF7ED", "#B5540A", "#B5540A")
        + card(140, 410, 840, 165, "Retired Myths: Zero Forced 90-Day Expiry & Zero Mandatory '@#$!' Checkboxes", "Rotate ONLY when breach telemetry detects actual exposure", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d01_concept.png", "NIST SP 800-63B Pillars: Length, Breach Blocklist, and Manager Support", d1))

    d2 = (
        card(55, 145, 225, 165, "2003: SP 800-63", "Symbols + 90-day reset", "#FEF2F2", "#991B1B", "#991B1B")
        + card(320, 145, 225, 165, "2010s: Breaches", "Season2024! pattern fail", "#FFF7ED", "#B5540A", "#B5540A")
        + card(585, 145, 225, 165, "2017: SP 800-63B", "Banned complexity/expiry", "#ECFDF5", "#0F756E", "#0F756E")
        + card(850, 145, 215, 165, "2024: 800-63-4", "15-char 1FA + throttle", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(130, 405, 860, 165, "Bill Burr Apology (2017): Empirical Breach Data Overturned Theoretical Math", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "History of Modern Password Policy From 2003 Rules to 2024 NIST SP 800-63-4", d2))

    d3 = (
        card(85, 150, 430, 195, "Memorized Secret", "Passphrase humans remember", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(605, 150, 430, 195, "Breach Corpus", "Public dumps attackers already test", "#FEF2F2", "#991B1B", "#991B1B")
        + card(120, 420, 880, 165, "Compliance Tip: Cite NIST SP 800-63B 5.1.1.2 & PCI-DSS 4.0 to Retire 90-Day Rotations", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d03_name.png", "Why NIST Uses 'Memorized Secret' Policy and Aligns Rules With Breach Math", d3))

    d4 = (
        card(130, 110, 860, 115, "1. Requirements (Focus): Set Min Lengths, Breach Rules & Throttles", "Comply with NIST 800-63B, SOC2, and PCI-DSS 4.0 cleanly", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 225, 560, 270)
        + card(130, 275, 860, 115, "2. Signup & Reset Pipeline (App Architecture)", "Validate NFKC, context checks, and HIBP k-Anonymity BEFORE hashing", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(560, 390, 560, 435)
        + card(130, 440, 860, 110, "3. Login Rate-Limiting & Breach Alerts (Runtime)", "Sliding-window lockouts + targeted reset on exposed credentials", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "Where Password Policy Fits Across Requirements, Signup Pipeline, and Throttling", d4))

    d5 = (
        card(85, 130, 440, 175, "Consumer SaaS + MFA", "Min 8-12 chars + HIBP", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 130, 440, 175, "Single-Factor (No MFA)", "Min 15 chars + strict throttle", "#FFF7ED", "#B5540A", "#B5540A")
        + card(85, 365, 440, 175, "Admin Break-Glass", "Long passphrase + hardware key", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 365, 440, 175, "API / Service Keys", "NOT human policy (256-bit rand)", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Adapt Minimum Length to Whether MFA Protects the Login Flow", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Practical Policy Profiles Across Consumer, 1FA, Admin, and M2M Keys", d5))

    d6 = (
        card(85, 135, 440, 185, "No Composition Rules", "Do NOT force '!@#$'", "#FEF2F2", "#991B1B", "#991B1B")
        + card(595, 135, 440, 185, "No Arbitrary Expiry", "Do NOT force 90-day swaps", "#FEF2F2", "#991B1B", "#991B1B")
        + card(85, 385, 440, 185, "k-Anonymity Check", "Send 5 SHA-1 hex chars only", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 385, 440, 185, "Allow Manager Paste", "Never block Ctrl+V / autofill", "#EEF2FF", "#1F3B8A", "#1F3B8A")
    )
    specs.append(("d06_basics.png", "Four Fundamental Rules Every Engineer Must Know Before Implementing Password Rules", d6))

    d7 = (
        card(90, 135, 430, 355, "2003 Legacy Policy (Broken)", "Min 8 + upper/sym + 90d expiry -> predictable 'Winter24!' guesses", "#FEF2F2", "#991B1B", "#991B1B")
        + card(600, 135, 430, 355, "NIST SP 800-63B (Strong)", "Min 12-15 + 128B cap + HIBP blocklist + allow paste -> true high entropy", "#ECFDF5", "#0F756E", "#0F756E")
        + card(160, 540, 800, 100, "Net Effect: Modern NIST Policy Simultaneously Improves Security AND Cuts Reset Costs", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Legacy Complexity Rules vs. Evidence-Based NIST SP 800-63B Standards", d7))

    d8 = (
        card(70, 115, 460, 425, "BEFORE: Paste Blocked + 60d Expiry", "Users abandon managers for calendar hacks", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "onpaste='return false'", "Disables 1Password / Bitwarden", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "CompanyMar24! -> May24!", "Guessed in 2 bot tries!", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: NIST 800-63B + HIBP", "Long manager passphrases + breach filter", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "Autofill + 128B Spaces", "3x unique manager adoption", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "HIBP + Brand Word Check", "Zero predictable leaks stored", "#FFFFFF", "#0F756E", "#0F756E")
        + card(150, 580, 820, 90, "Outcome: Real User Entropy Doubles While Helpdesk Lockouts Plunge", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Eliminating Predictable 'Season2024!' Credential-Stuffing Hacks", d8))

    d9 = (
        card(85, 155, 290, 195, "10-Dial Lock", "Supports long passphrases", "#ECFDF5", "#0F756E", "#0F756E")
        + card(415, 155, 290, 195, "Vault Keyring", "Allow password managers", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(745, 155, 290, 195, "Public Mugbook", "Block breached strings", "#FFF7ED", "#B5540A", "#B5540A")
        + card(110, 430, 900, 155, "Where the Analogy Breaks: Stuffing Bots Fire Millions of Breached Combos Instantly", "Real security pairs breach blocklists with online rate limiting & MFA", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Luggage Lock Analogy: Large Search Space + Key Organizer + Breach Screening", d9))

    d10 = (
        card(75, 135, 300, 155, "NFKC + Length Check", "12..128 bytes + spaces", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 135, 300, 155, "Context Blocklist", "Reject email / brand", "#FFF7ED", "#B5540A", "#B5540A")
        + card(745, 135, 300, 155, "HIBP Range Check", "5-char SHA-1 k-Anon", "#ECFDF5", "#0F756E", "#0F756E")
        + card(150, 365, 390, 155, "Sliding Throttler", "Max <=100 bad tries", "#F2F5FA", "#475469", "#302E82")
        + card(580, 365, 390, 155, "Breach Reset Hook", "Reset ONLY if compromised", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d10_parts.png", "Five Server Components Enforcing NIST SP 800-63B Lifecycle Rules", d10))

    d11 = (
        card(70, 110, 185, 80, "User Browser", "Pastes 24B PW", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "Signup Validator", "Length + Context", "#F2F5FA", "#475469", "#302E82")
        + card(600, 110, 185, 80, "HIBP Cache", "k-Anonymity", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "Argon2id Store", "Commit Digest", "#FFF7ED", "#B5540A", "#B5540A")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(162, 240, 427, 240, "1. Submit NFKC(pw) + Paste Allowed", "#1F3B8A", label_dy=-14)
        + arrow(427, 320, 692, 320, "2. GET /range/{sha1[:5]} (Never raw pw!)", "#0F756E", label_dy=-14)
        + arrow(692, 405, 427, 405, "3. ~500 suffixes -> 0 match found locally", "#0F756E", label_dy=-14)
        + arrow(427, 495, 957, 495, "4. Argon2id Hash + KMS Pepper -> Store", "#B5540A", label_dy=-14)
        + arrow(427, 575, 162, 575, "5. Account Created (No arbitrary 90d expiry)", "#302E82", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step k-Anonymity Breach-Checked Registration Sequence", d11))

    d12 = (
        card(90, 145, 420, 210, "Cloudflare + HIBP Edge", "5-char prefix range in <15ms", "#ECFDF5", "#0F756E", "#0F756E")
        + card(610, 145, 420, 210, "Private Redis / Bloom Filter", "Air-gapped <1ms internal corpus lookup", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(140, 430, 840, 155, "Production Setup: Local Fallback Blocklist Keeps Signup Resilient During HIBP Outages", "", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "How Edge Caches and Private Bloom Filters Serve Breach Checks Safely", d12))

    d13 = (
        card(65, 145, 225, 165, "NFKC Normalize", "Spaces preserved", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(320, 145, 225, 165, "12..128 Bytes", "Reject too short/huge", "#F2F5FA", "#475469", "#302E82")
        + card(575, 145, 225, 165, "Brand & User", "Block email overlap", "#FFF7ED", "#B5540A", "#B5540A")
        + card(830, 145, 225, 165, "SHA1[:5] Range", "k-Anon breach check", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(290, 227, 320, 227) + arrow(545, 227, 575, 227) + arrow(800, 227, 830, 227)
        + card(140, 395, 840, 170, "Zero Composition Regexes: Spaces + Length Pass Cleanly!", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d13_code.png", "Code Pipeline Enforcing Length, Context Filtering, and k-Anonymity Breach Lookup", d13))

    d14 = (
        card(90, 140, 440, 160, "Passphrase With Spaces", "'correct horse...' -> PASS!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(590, 140, 440, 160, "Contains Username/Brand", "'my_acme_2025' -> Reject", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 360, 440, 160, "HIBP Breach Match", "5-char suffix hit -> Reject", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 360, 440, 160, "HIBP Network Timeout", "Fallback top-10k cache runs", "#FFF7ED", "#B5540A", "#B5540A")
    )
    specs.append(("d14_testing.png", "Automated Unit Tests Confirming NIST Rules, Spaces, and Resilient Fallbacks", d14))

    d15 = (
        card(90, 145, 430, 220, "Preserve All Whitespace!", "Never call .strip() on passwords!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(600, 145, 430, 220, "zxcvbn + HIBP Pair", "Estimator + leaked-dump check", "#ECFDF5", "#0F756E", "#0F756E")
        + card(110, 435, 900, 155, "Compromise-Driven Reset: Trigger Resets From Breach Telemetry—Never Calendars", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Advanced Edge Cases: Preserving Whitespace and Compromise-Triggered Resets", d15))

    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Block Paste", "Kills password managers cleanly", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: 90-Day Expiry", "Produces Season2024! increments", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: Cap at 16 Chars", "Rejects long passphrases", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: Raw Breach API", "Sends plaintext over wire!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(180, 565, 760, 90, "Fix: Allow 64–128 Chars, Enable Paste, Check k-Anon HIBP, Keep Throttles Fair", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Anti-Patterns That Ruin Real-World Password Policies", d16))

    d17 = (
        card(90, 140, 440, 195, "Password Policy (2.5)", "Rules for choosing IN", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 195, "Password Storage (2.4)", "Argon2id + Pepper AT REST", "#ECFDF5", "#0F756E", "#0F756E")
        + card(90, 405, 440, 195, "Stuffing Defense (7.4)", "Distributed brute throttling", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "Passkeys (2.7)", "Retires passwords over time", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d17_relatives.png", "How Password Policy Connects to Storage, Rate Limiting, MFA, and Passkeys", d17))

    d18 = (
        card(75, 145, 300, 360, "NIST + HIBP (MFA)", "8–12 min, low UX friction, solid", "#ECFDF5", "#0F756E", "#0F756E")
        + card(410, 145, 300, 360, "15-Char Min (1FA)", "Stronger standalone; higher friction", "#FFF7ED", "#B5540A", "#B5540A")
        + card(745, 145, 300, 360, "Passkey First", "Minimal friction, removes resets", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(150, 560, 820, 95, "Best Strategy: Enforce NIST 800-63B Baseline + Nudge Users to Passkeys & MFA", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Trade-Offs Across NIST + MFA, Long 1FA Passwords, and Passkey Migration", d18))

    d19 = (
        card(80, 150, 440, 180, "Q1: Why Kill 90d Expiry?", "Predictable edits beat rotation", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 150, 440, 180, "Q2: HIBP k-Anonymity?", "Send 5 SHA-1 chars; match local", "#ECFDF5", "#0F756E", "#0F756E")
        + card(80, 390, 440, 180, "Q3: Avoid Hard Lockout?", "Stops DoS trolling via throttle", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 390, 440, 180, "Q4: Max Length Target?", ">= 64 chars (128B Argon2 cap)", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d19_interview.png", "Four High-Yield Interview Questions on NIST SP 800-63B", d19))

    d20 = (
        card(100, 130, 920, 110, "1. Why allow paste and spaces in passwords?", "Enables 64B passphrases + password managers", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. How does k-Anonymity check breaches privately?", "5-char SHA-1 prefix -> local match", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 410, 920, 110, "3. Why replace permanent lockout with rate throttling?", "Blocks brute force without DoS trolling", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 550, 920, 110, "4. When should a memorized password expire?", "Only upon verified breach compromise", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.6 Multi-Factor Authentication", d20))

    d21 = (
        card(80, 160, 290, 220, "NIST SP 800-63B", "Section 5.1.1 Standard", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "HIBP Range API", "k-Anonymity Specification", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 160, 290, 220, "OWASP Auth Sheet", "Throttling & Validation", "#FFF7ED", "#B5540A", "#B5540A")
        + card(160, 450, 800, 130, "Three Foundational Authorities Behind Modern Password Policy", "NIST Guidelines + Privacy Breach APIs + OWASP Patterns", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative References Behind Modern Password Policy", d21))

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
