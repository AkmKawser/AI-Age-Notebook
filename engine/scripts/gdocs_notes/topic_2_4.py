import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.4"
HEADING_TITLE = "2.4 Password storage"
SLUG = "2_4"
CAT_TABLE_IDX = 1
CAT_ROW_IDX = 4


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from NIST SP 800-63B (Memorized Secret Verifiers), OWASP Password Storage Cheat Sheet, RFC 9106 (Argon2 Memory-Hard Key Derivation), and PHC (Password Hashing Competition) specifications.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Password storage is the set of cryptographic techniques that turns a user's plaintext password into an ", False),
        ("irreversible, salted, slow, memory-hard digest", True),
        (" so that even if an attacker steals your entire database backup, they cannot recover real passwords in useful time. ", False),
        ("That is, instead of storing 'Summer2024!' in a database column, the server stores a randomized, resource-expensive fingerprint that can verify future guesses without ever being decrypted.", False),
    ])
    b.add_body([
        ("Safe storage combines three separate defenses: ", False),
        ("Salting", True),
        (" (unique 128-bit random salt per password so identical passwords produce completely different hashes, neutralizing precomputed rainbow tables), ", False),
        ("Key Stretching / Memory Hardness", True),
        (" (algorithms like ", False),
        ("Argon2id", True),
        (" or ", False),
        ("scrypt", True),
        (" that burn megabytes of RAM plus milliseconds of CPU per guess, starving GPU/ASIC brute-force rigs), and optional ", False),
        ("Peppering", True),
        (" (keyed HMAC or envelope encryption wrapped by a Hardware Security Module or Cloud KMS so SQL-injection DB dumps alone cannot even run offline guesses).", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" fast general-purpose hashes such as SHA-256 or MD5 are built to verify gigabytes per second on graphics cards—meaning a single $2,000 GPU cluster tests ", False),
        ("hundreds of billions of SHA-256 password guesses every second", True),
        (". ", False),
        ("By this I mean, storing unsalted or fast-hashed passwords guarantees mass credential exposure the moment a single SQL injection or backup leak hits.", False),
    ])
    b.add_diagram(1, "Password storage pipeline: plaintext + per-user random salt + KMS pepper -> Argon2id memory-hard digest")
    b.add_callout("Key idea:", "Never encrypt passwords with a shared key alone and never hash them with fast SHA-256/SHA-512; always pair a per-user cryptographic salt with a memory-hard KDF (Argon2id) and constant-time comparison.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" Robert Morris and Ken Thompson built one-way salted password hashing (", False),
        ("crypt(3)", True),
        (") for Bell Labs Unix in the mid-1970s after noticing plaintext password files could be read by admins or backup operators.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" 1960s systems stored plaintext or simple ciphered passwords; 1990s web frameworks upgraded to fast MD5/SHA-1; 2000s saw GPUs crack billions of MD5 hashes per second—driving ", False),
        ("bcrypt (1999)", True),
        (", ", False),
        ("PBKDF2 (2000)", True),
        (", ", False),
        ("scrypt (2009)", True),
        (", and ", False),
        ("Argon2 (winner of the 2015 Password Hashing Competition, standardized in RFC 9106)", True),
        (".", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Attack Defeated"],
            ["1976–1978", "Unix crypt(3) + 12-bit salt", "Ended plaintext DBs & simple shared-password dictionary lookups"],
            ["1999", "bcrypt (Niels Provos & David Mazières)", "Scaled CPU cost dynamically as hardware got faster"],
            ["2009", "scrypt (Colin Percival)", "Introduced configurable RAM consumption to hurt GPU/ASIC parallelization"],
            ["2015–2021", "Argon2id & IETF RFC 9106", "Unified side-channel resistance (Argon2i) + GPU memory-hardness (Argon2d)"],
        ],
        [115.0, 240.0, 343.0],
    )
    b.add_diagram(2, "Evolution of password storage from plaintext Unix files to memory-hard Argon2id (RFC 9106)")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" the phrase 'password storage' sounds passive (like putting a string in a vault), yet secure storage actually means ", False),
        ("never storing the password itself", True),
        ("—only a deliberately slow verification puzzle.", False),
    ])
    b.add_table(
        [
            ["Term", "Why This Word", "Concrete Role"],
            ["Hash (KDF)", "One-way cryptographic derivation—irreversible", "Verifies guessed == stored without allowing decryption"],
            ["Salt", "Random 'seasoning' mixed into each password individually", "Ensures two users with 'qwerty123' get totally different DB strings"],
            ["Pepper", "Secret cryptographic key stored outside the database", "Prevents offline guessing even if the attacker steals the SQL table"],
            ["Work Factor", "Tunable CPU/RAM knobs (t, m, p in Argon2id)", "Allows hardening existing accounts automatically as servers grow faster"],
        ],
        [150.0, 240.0, 308.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant is ", False),
        ("'store cost, not data'", True),
        (". You transform an easy-to-leak human secret into a high-memory proof anchored by per-row randomness and external server secrets.", False),
    ])
    b.add_callout("Caution:", "Do NOT confuse 'hashing' with 'encryption'. Encrypted passwords have a decryption key—anyone who steals that key decrypts every user's password immediately. One-way memory-hard hashes have NO decryption function at all.")
    b.add_diagram(3, "How Hash, Salt, Pepper, and Work Factors work together without ever decrypting")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("Password storage lives squarely inside ", False),
        ("Low-Level Design (LLD) and Backend Cryptography", True),
        (", behind the ", False),
        ("High-Level Design", True),
        (" Identity Provider (IdP) login service. Notice its operational sizing constraint: because Argon2id intentionally burns 19–64 MiB of RAM per login check, sizing login-pod memory is a first-class capacity-planning concern.", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Relevance Here", "Engineering Ownership"],
            ["1. Requirements", "Compliance", "Meets NIST 800-63B / PCI-DSS / SOC2 verifier storage rules"],
            ["2. High-Level Design", "Capacity & KMS", "Size IdP worker RAM + isolate KMS/HSM for pepper & DoS throttling"],
            ["3. Application Architecture", "Middleware", "Trigger progressive re-hashing on login & enforce pre-hash throttling"],
            ["4. Low-Level Design (Focus)", "Primary Level", "Select Argon2id parameters, PHC format serialization, and constant-time compare"],
        ],
        [185.0, 145.0, 368.0],
    )
    b.add_diagram(4, "System design placement: LLD cryptography + RAM capacity sizing inside dedicated Auth workers")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_body([
        ("Anywhere a human logs in with a memorized password, PIN, or recovery phrase—including consumer apps, enterprise IdPs, Linux `/etc/shadow`, and PostgreSQL `scram-sha-256`—secure storage applies. ", False),
        ("Conversely, never use Argon2id on high-entropy 256-bit API keys or JWT bearer secrets on every HTTP request; fast SHA-256/HMAC fits high-throughput random keys.", False),
    ])
    b.add_table(
        [
            ["System / Context", "Recommended Storage Mechanism", "Where Argon2id Is NOT Appropriate"],
            ["Consumer & SaaS User Logins", "Argon2id (OWASP m=19456 KiB, t=2, p=1) + random salt", "Avoid raw SHA-256 or PBKDF2<100k"],
            ["FIPS-140 Validated Environments", "PBKDF2-HMAC-SHA256 (>= 600,000 iterations)", "When Argon2 lacks FIPS module certification"],
            ["6-Digit Mobile PINs / Backup Codes", "Argon2id + strict KMS pepper + hard lockout (5 attempts)", "Low-entropy 6 digits break offline instantly without KMS pepper"],
            ["Random 256-Bit API Keys / Session Tokens", "HMAC-SHA256 / SHA-256 lookup digest (NOT Argon2id!)", "256 random bits cannot be brute-forced; slow hashing causes API DoS"],
        ],
        [180.0, 260.0, 258.0],
    )
    b.add_diagram(5, "Where Argon2id, FIPS PBKDF2, KMS-peppered PINs, and fast API-key digests apply")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_table(
        [
            ["Term", "Plain Definition", "Key Rule"],
            ["Cryptographic Salt", "Fresh 16+ byte random string per user stored alongside hash", "Never reuse one global static salt or base salt on email"],
            ["Pepper (HSM / KMS Key)", "System-wide secret mixed via HMAC BEFORE or AFTER KDF", "Stored outside the SQL DB (KMS/env vault), never in DB rows"],
            ["Rainbow Table", "Precomputed lookup table mapping common passwords -> hashes", "Eliminated completely by unique per-user 128-bit salts"],
            ["PHC String Format", "Self-describing serialized digest storing alg + version + cost + salt + hash", "$argon2id$v=19$m=19456,t=2,p=1$<salt>$<hash>"],
            ["Timing Attack", "Measuring byte-by-byte verification speed differences", "Defeated by hmac.compare_digest / constant-time verify()"],
        ],
        [160.0, 270.0, 268.0],
    )
    b.add_diagram(6, "PHC format anatomy showing algorithm, cost knobs, random salt, and final hash digest")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("Choosing the right Password Hashing KDF comes down to resisting ", False),
        ("GPUs", True),
        (", ", False),
        ("ASICs", True),
        (", and ", False),
        ("side-channel leaks", True),
        (" simultaneously while fitting your server's latency budget (~50–250 ms per login).", False),
    ])
    b.add_table(
        [
            ["Algorithm", "Memory Hard?", "GPU / ASIC Resistance", "OWASP Status (Current)"],
            ["MD5 / SHA-1 / SHA-256", "No (tiny registers)", "Terrible (~100B+ guesses/sec/GPU)", "BANNED for passwords"],
            ["PBKDF2-HMAC-SHA256", "No (CPU only)", "Weak against GPU/ASIC arrays", "Fallback ONLY for FIPS 140-2/3"],
            ["bcrypt", "Fixed 4 KiB", "Moderate; caps passwords at 72 bytes!", "Legacy acceptable (cost >= 10)"],
            ["scrypt", "Yes (RAM-bound)", "Strong, though Argon2id is cleaner", "Acceptable (N >= 2^17, r=8)"],
            ["Argon2id (RFC 9106)", "Yes (Configurable MiB)", "Best-in-class GPU/ASIC + side-channel defense", "FIRST CHOICE (m>=19MiB, t>=2, p=1)"],
        ],
        [170.0, 145.0, 195.0, 188.0],
    )
    b.add_diagram(7, "Comparison of five password hash algorithms against GPU/ASIC parallel cracking")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("In 2012, an attacker extracted ", False),
        ("6.5 million unsalted SHA-1 password hashes", True),
        (" from a major professional social network via a breach and cracked millions within hours using consumer GPUs. Had a site stored ", False),
        ("salted SHA-256", True),
        (", rainbow tables would fail—yet a modern RTX 4090 rig still tests ", False),
        ("tens of billions of SHA-256 guesses per second", True),
        (", cracking 8-character passwords in minutes.", False),
    ])
    b.add_body([
        ("Replacing SHA-256 with ", False),
        ("Argon2id (19 MiB RAM, 2 iterations) + KMS Pepper", True),
        (" flips the attacker's economics: each GPU thread needs 19 MiB of scarce VRAM, dropping attacker throughput by ", False),
        ("six orders of magnitude", True),
        (", while the missing KMS pepper prevents any offline cracking from SQL dumps altogether.", False),
    ])
    b.add_diagram(8, "Before vs. After: how memory hardness + KMS pepper turns millisecond cracks into impossible budgets")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of locking gold inside a ", False),
        ("one-ton concrete cube that takes 20 minutes and a custom crane to weigh", True),
        (", combined with a unique serial stamp (Salt) and a sealed stamp stored in a separate vault (Pepper). Even if a burglar steals your ledger listing every cube's final weight, they cannot reverse-engineer what melted inside—and trying a million combinations one crane-lift at a time takes centuries.", False),
    ])
    b.add_diagram(9, "Concrete cube weighing analogy: cheap enough for 1 real customer check, fatal for 1M brute-force tries")
    b.add_callout("Where the analogy breaks:", "Real users login concurrently on your servers; if you set Argon2id memory to 2 GiB per request, 100 legitimate simultaneous logins could OOM-crash your authentication service (turning security into a Denial-of-Service vector!). Balance cost carefully.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Component", "Responsibility", "Concrete Spec"],
            ["Pre-Hash HMAC / Pepperer", "Binds password with KMS/HSM secret key + avoids 72-byte bcrypt truncation", "HMAC-SHA256(pepper_key, pw) -> hex/raw bytes"],
            ["CSPRNG Salt Generator", "Creates fresh 16-byte OS entropy salt per password write", "os.urandom(16) inside argon2 library"],
            ["Memory-Hard KDF Worker", "Runs Argon2id on isolated worker pool with bounded concurrency", "OWASP min: m=19456 KiB (19 MiB), t=2, p=1"],
            ["PHC Verifier & Upgrader", "Checks stored hash & transparently re-hashes outdated parameters on login", "if needs_rehash(): update_user_hash(pw)"],
            ["Rate Limiter & Cap Guard", "Rejects absurd >128-byte DoS payloads & throttles online guessing", "Max len=128 chars; per-IP/account bucket limit"],
        ],
        [170.0, 275.0, 253.0],
    )
    b.add_diagram(10, "Five modular server components executing safe salted + peppered + memory-hard verification")

    b.add_h3("1. Pre-Hash KMS Pepper Layer")
    b.add_body([
        ("Before feeding the password into Argon2id (or bcrypt, which silently truncates above 72 bytes!), computing ", False),
        ("HMAC-SHA256(pepper_v1, normalized_pw)", True),
        (" fixes any maximum-length quirks AND binds a rotatable ", False),
        ("pepper_version", True),
        (" kept outside the database.", False),
    ])
    b.add_h3("2. CSPRNG Salt & PHC Storage")
    b.add_body([
        ("Standard libraries (", False),
        ("argon2-cffi", True),
        (") automatically invoke the OS CSPRNG (", False),
        ("/dev/urandom", True),
        (") and embed algorithm, version, cost parameters, salt, and digest cleanly into one column string.", False),
    ])
    b.add_h3("3. Bounded Concurrency Worker Pool")
    b.add_body([
        ("Because each Argon2id check allocates ~19–64 MiB of contiguous RAM, limit parallel hashing jobs with an async semaphore (", False),
        ("max_concurrent_hashes = RAM / memory_per_hash", True),
        (") so login floods queue gracefully instead of triggering OOM kills.", False),
    ])
    b.add_h3("4. Transparent Progressive Re-Hashing")
    b.add_body([
        ("When OWASP raises recommended memory from 19 MiB to 64 MiB (or when migrating legacy ", False),
        ("PBKDF2/bcrypt", True),
        (" accounts), never wait for users to reset passwords: the instant they type their plaintext password on login and it passes verification, immediately call ", False),
        ("needs_rehash()", True),
        (" and write the upgraded Argon2id string!", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. Normalize & Bound Length: ", True), ("Apply Unicode NFKC normalization, reject passwords > 128 bytes, and enforce rate limits.", False)],
        [("2. Apply External Pepper: ", True), ("Compute keyed HMAC-SHA256 using pepper_id stored cleanly in KMS / Secrets Manager.", False)],
        [("3. Memory-Hard Verify / Hash: ", True), ("Acquire worker semaphore slot and execute Argon2id verification against stored PHC hash in constant time.", False)],
        [("4. Transparent Upgrade Check: ", True), ("If verification passes AND stored hash uses legacy algorithm/lower cost/old pepper, immediately re-hash and persist.", False)],
        [("5. Zeroize / Emit Result: ", True), ("Clear temporary buffers and return authentication success without logging password substrings.", False)],
    ])
    b.add_diagram(11, "Five-step login verification & automatic progressive re-hash sequence")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Modern language ecosystems provide battle-tested wrappers directly implementing RFC 9106: Python ", False),
        ("argon2-cffi", True),
        (", Node ", False),
        ("node-argon2", True),
        (", Go ", False),
        ("golang.org/x/crypto/argon2", True),
        (", and Java Spring Security's ", False),
        ("Argon2PasswordEncoder", True),
        (". ", False),
        ("That is, Spring Security's ", False),
        ("DelegatingPasswordEncoder", True),
        (" naturally prefixes every digest with ", False),
        ("{bcrypt}", True),
        (" or ", False),
        ("{argon2}", True),
        (" and triggers ", False),
        ("upgradeEncoding()", True),
        (" automatically upon login.", False),
    ])
    b.add_diagram(12, "How DelegatingPasswordEncoder & argon2-cffi manage upgrades and pepper rotation seamlessly")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_code([
        "import hashlib, hmac, unicodedata",
        "from argon2 import PasswordHasher",
        "from argon2.exceptions import VerifyMismatchError",
        "",
        "PEPPERS = {'v1': b'kms-secret-pepper-v1-rotate-safely'}",
        "ACTIVE_PEPPER = 'v1'",
        "PH = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)",
        "",
        "def _peppered_input(raw_pw: str, pepper_id: str) -> str:",
        "    if not raw_pw or len(raw_pw.encode('utf-8')) > 128:",
        "        raise ValueError('invalid password length')",
        "    norm = unicodedata.normalize('NFKC', raw_pw).encode('utf-8')",
        "    return hmac.new(PEPPERS[pepper_id], norm, hashlib.sha256).hexdigest()",
        "",
        "def hash_password(raw_pw: str) -> tuple[str, str]:",
        "    return ACTIVE_PEPPER, PH.hash(_peppered_input(raw_pw, ACTIVE_PEPPER))",
        "",
        "def verify_and_upgrade(raw_pw: str, pepper_id: str, stored_hash: str):",
        "    digest_in = _peppered_input(raw_pw, pepper_id)",
        "    try:",
        "        PH.verify(stored_hash, digest_in)",
        "    except VerifyMismatchError:",
        "        raise PermissionError('invalid credentials')",
        "    if pepper_id != ACTIVE_PEPPER or PH.check_needs_rehash(stored_hash):",
        "        return True, hash_password(raw_pw)",
        "    return True, None",
    ])
    b.add_diagram(13, "Code pipeline: Unicode NFKC + max-len DoS guard -> KMS Pepper HMAC -> Argon2id verify + auto-upgrade")
    b.add_table(
        [
            ["Line(s)", "Construct", "Security Function"],
            ["7", "PasswordHasher(t=2, m=19456, p=1)", "Implements OWASP Argon2id baseline (19 MiB RAM, 2 passes)"],
            ["10-11", "len(raw_pw.encode()) > 128", "Blocks Long-Password DoS attacks sending 1 MB login payloads"],
            ["12", "unicodedata.normalize('NFKC', raw_pw)", "Ensures identical visual characters hash uniformly across OS keyboards"],
            ["13", "hmac.new(PEPPERS[pepper_id], ...)", "Applies rotatable off-DB pepper & fixes bcrypt 72-byte limit quirks"],
            ["21-25", "check_needs_rehash(stored_hash)", "Automatically upgrades legacy work factors on next valid login"],
        ],
        [100.0, 260.0, 338.0],
    )
    b.add_body([
        ("Using it:", True),
        (" storing the tuple ", False),
        ("('v1', '$argon2id$v=19$m=19456,t=2,p=1$...')", True),
        (" verifies logins smoothly and transparently migrates old ", False),
        ("v0", True),
        (" peppers or weak parameters whenever users sign in.", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_table(
        [
            ["Failure Mode", "Required Fail-Closed Behavior", "Negative Test"],
            ["Password > 128 bytes (DoS vector)", "Reject immediately BEFORE invoking KDF", "Pass 'A'*500 -> raises ValueError without Argon2 CPU spike"],
            ["Wrong password or unknown user", "Compute dummy Argon2id check on missing user to prevent timing enumeration", "Verify timing delta & identical PermissionError"],
            ["Truncated / corrupt PHC string", "Reject cleanly without 500 stack trace", "Pass corrupt stored_hash -> raises VerifyMismatch / fails closed"],
            ["Old pepper / low Argon2 memory_cost", "Allow login + return upgraded (pepper_id, new_hash)", "Verify old cost triggers check_needs_rehash() -> returns new tuple"],
        ],
        [185.0, 250.0, 263.0],
    )
    b.add_code([
        "def test_password_storage_invariants():",
        "    pid, h1 = hash_password('correct-horse-battery-staple')",
        "    pid2, h2 = hash_password('correct-horse-battery-staple')",
        "    assert h1 != h2  # unique CSPRNG salt per hash!",
        "    ok, upgraded = verify_and_upgrade('correct-horse-battery-staple', pid, h1)",
        "    assert ok is True and upgraded is None",
        "    try:",
        "        hash_password('x' * 200)",
        "        assert False, 'oversized password should fail before hashing'",
        "    except ValueError:",
        "        pass",
    ])
    b.add_diagram(14, "Automated tests confirming unique salts, oversized-password DoS rejection, and re-hash triggers")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Even well-meaning teams fall into two advanced traps: ", False),
        ("bcrypt's Silent 72-Byte Truncation Bug", True),
        (" and ", False),
        ("Long-Password Denial of Service", True),
        (". Standard bcrypt stops reading after byte 72 (and rejects NUL bytes in older C implementations), meaning two different 90-character passphrases with identical first 72 bytes authenticate identically unless pre-hashed carefully—or better yet, avoided by choosing Argon2id!", False),
    ])
    b.add_body([
        ("Remember also to compute a ", False),
        ("dummy Argon2id verify", True),
        (" when an email does not exist in the DB: otherwise an attacker distinguishes registered vs. unregistered accounts simply by watching login return in 1 ms vs. 85 ms!", False),
    ])
    b.add_diagram(15, "Advanced hazards: bcrypt 72-byte truncation, memory-DoS semaphores, and dummy-hash timing balance")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Using unsalted SHA-256 / SHA-512 ('because SHA is cryptographic'): ", True), ("SHA-256 is built for speed, not password cracking defense—GPUs smash billions of guesses per second.", False)],
        [("2. Reversible AES encryption instead of one-way hashing: ", True), ("Stealing the app config key immediately unlocks every user's plaintext password.", False)],
        [("3. Using user email or user_id as the 'salt': ", True), ("Predictable salts let attackers precompute tables for target users.", False)],
        [("4. Forgetting worker memory semaphores & length caps: ", True), ("Lets 50 concurrent 10 KB password requests OOM-crash the login server.", False)],
    ])
    b.add_diagram(16, "Four dangerous password-storage anti-patterns and their safe fixes")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_table(
        [
            ["Related Concept", "How It Connects to Password Storage"],
            ["Password Policy & NIST 800-63B (2.5)", "Rules for what passwords are allowed IN; 2.4 secures them AT REST"],
            ["Envelope Encryption with KMS (6.2)", "Protects the external pepper or encrypts full database columns at rest"],
            ["API Key / Token Digesting (3.6)", "Uses fast SHA-256/HMAC instead of Argon2id because keys are 256-bit random"],
            ["Passkeys / WebAuthn (2.7)", "Eliminates stored shared secrets completely—server stores only a public key!"],
        ],
        [210.0, 488.0],
    )
    b.add_diagram(17, "Relationship map connecting Password Storage to Password Policy, KMS Peppers, API Keys, and Passkeys")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Approach", "Best For", "Strength", "Trade-Off"],
            ["Argon2id + Random Salt + KMS Pepper", "Production web & SaaS IdPs", "Memory-hard GPU defense + SQL-dump safety", "Uses ~19–64 MiB RAM/check; needs semaphore limits"],
            ["Argon2id (Salt Only)", "Self-contained apps without external KMS", "Zero external key rotation dependencies", "Offline cracking still possible (slowly) if DB leaks"],
            ["PBKDF2-HMAC-SHA256 (600k+)", "Strict FIPS-140 regulated workloads", "Broad FIPS crypto module compliance", "Much weaker against GPU/ASIC crackers than Argon2id"],
            ["Legacy bcrypt (cost >= 12)", "Maintaining existing Rails/Django/Spring DBs", "Zero migration needed until gradual re-hash", "4 KiB RAM ceiling & 72-byte input truncation"],
        ],
        [185.0, 165.0, 175.0, 173.0],
    )
    b.add_diagram(18, "Trade-offs comparing Argon2id, KMS Peppering, FIPS PBKDF2, and Legacy bcrypt")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("Why is SHA-256 unsafe for user passwords even with a strong random salt? ", True), ("A salt defeats rainbow tables, NOT brute force. SHA-256 uses virtually zero memory and runs billions of times per second on GPUs; Argon2id adds megabytes of RAM cost per guess.", False)],
        [("What is the difference between a salt and a pepper, and where does each live? ", True), ("Salt is random, public, and stored per row inside the DB PHC string to stop collisions; pepper is a secret cryptographic key stored outside the DB (KMS/HSM) so SQL dumps alone cannot even verify offline guesses.", False)],
        [("How do you upgrade 20 million existing bcrypt hashes to Argon2id without resetting passwords? ", True), ("Either double-wrap immediately (Argon2id(bcrypt(pw))) offline OR transparently run check_needs_rehash() when users authenticate and know their plaintext secret.", False)],
        [("How can an attacker abuse Argon2id to crash your backend? ", True), ("By flooding login with multi-megabyte password strings or high concurrency to exhaust RAM—defended via strict 128-byte length caps, IP/account throttling, and worker semaphores.", False)],
    ])
    b.add_diagram(19, "Four high-signal system design interview questions on password hashing at scale")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Why must password storage use Argon2id/scrypt instead of salted SHA-256? (Memory hardness crushes GPU/ASIC parallel cracking.)", False)],
        [("2. ", True), ("What problem does Salt solve vs. Pepper? (Salt breaks rainbow tables/identical hashes; Pepper blocks offline cracking after SQL leaks.)", False)],
        [("3. ", True), ("How do you eliminate email enumeration timing leaks during login? (Execute a dummy Argon2id check when the email does not exist.)", False)],
        [("4. ", True), ("Why NOT hash 256-bit API keys with Argon2id? (API keys have 256 bits of entropy already; slow KDF on every API call hurts throughput.)", False)],
    ])
    b.add_diagram(20, "Four-point self-check before moving to 2.5 Password policy and NIST 800-63B")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Resource", "Author / Body", "Key Guidance"],
            ["IETF RFC 9106", "Biryukov, Dinu, Khovratovich", "Official Argon2id memory-hard specification and parameter selection"],
            ["OWASP Password Storage Cheat Sheet", "OWASP", "Exact Argon2id minimums (19 MiB / t=2), length bounds, and peppering"],
            ["NIST SP 800-63B", "NIST", "Section 5.1.1.2 requirements for salted memory-hard memorized secrets"],
            ["Dropbox Password Hashing Architecture", "Dropbox Security", "Real-world scrypt/bcrypt + SHA512 + AES-KMS peppering in production"],
        ],
        [200.0, 170.0, 328.0],
    )
    b.add_diagram(21, "Authoritative specifications and production references behind safe password storage")

    return b


def make_diagrams():
    specs = []
    d1 = (
        card(60, 145, 220, 175, "Plaintext PW", "Bounded <=128B", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 145, 220, 175, "+ CSPRNG Salt", "Unique 128-bit/row", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(580, 145, 220, 175, "+ KMS Pepper", "Off-DB Secret Key", "#FFF7ED", "#B5540A", "#B5540A", icon_key(690, 190, "#B5540A"))
        + card(840, 145, 220, 175, "Argon2id KDF", "19MiB RAM Digest", "#ECFDF5", "#0F756E", "#0F756E", icon_lock(950, 190, "#0F756E"))
        + arrow(280, 232, 320, 232) + arrow(540, 232, 580, 232) + arrow(800, 232, 840, 232)
        + card(120, 405, 880, 170, "Invariant: Store Costly One-Way Proofs—Never Decryptable Plaintext", "Salt stops rainbow tables; Memory-hardness starves GPUs; Pepper defeats raw DB leaks", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "Safe Password Storage Pipeline: Salt + KMS Pepper + Memory-Hard Argon2id", d1))

    d2 = (
        card(55, 145, 225, 165, "1976: crypt(3)", "Unix 12-bit salt", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 145, 225, 165, "1999: bcrypt", "Tunable CPU cost", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(585, 145, 225, 165, "2009: scrypt", "Added RAM hardness", "#FFF7ED", "#B5540A", "#B5540A")
        + card(850, 145, 215, 165, "2015+: Argon2id", "RFC 9106 Standard", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(130, 405, 860, 165, "Hardware Pressure: GPU Clusters Forced Memory-Hard Algorithms Over CPU-Only KDFs", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Evolution From Unix crypt(3) to GPU-Resistant Memory-Hard Argon2id", d2))

    d3 = (
        card(90, 145, 420, 200, "Encryption (Two-Way)", "Key decrypts ciphertext back cleanly", "#FEF2F2", "#991B1B", "#991B1B")
        + card(610, 145, 420, 200, "KDF Hashing (One-Way)", "Irreversible digest verifies guess only", "#ECFDF5", "#0F756E", "#0F756E")
        + card(120, 415, 880, 175, "Salt vs. Pepper: Per-Row Public Randomness vs. External Secret Key", "Salt lives inside the PHC DB hash string; Pepper stays outside DB in KMS/HSM", "#EEF2FF", "#1F3B8A", "#1F3B8A")
    )
    specs.append(("d03_name.png", "Why 'Password Storage' Means One-Way Salted + Peppered KDF Verification", d3))

    d4 = (
        card(130, 110, 860, 110, "HLD / Auth Infrastructure: Memory Capacity & KMS Pepper Isolation", "Bound Argon2 worker RAM concurrency & pull pepper keys from Cloud KMS", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + arrow(560, 220, 560, 265)
        + card(130, 270, 860, 125, "LLD / Cryptography Implementation (Current Focus)", "NFKC normalize, 128B cap, Argon2id m=19456/t=2/p=1, PHC verify + upgrade", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 395, 560, 440)
        + card(130, 445, 860, 105, "SQL / Directory Store", "Stores only PHC digest + pepper_id (zero plaintext or decryptable columns)", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "System Design Placement: Worker Capacity Sizing Meets LLD Cryptography", d4))

    d5 = (
        card(85, 130, 440, 175, "Human Web / SaaS Logins", "Argon2id (19MiB+) + Salt + Pepper", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 130, 440, 175, "FIPS-140 Workloads", "PBKDF2-HMAC-SHA256 (>= 600k)", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(85, 365, 440, 175, "Short 6-Digit PINs", "Argon2id + Hard KMS Pepper + Lockout", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 365, 440, 175, "256-Bit API Keys (NOT Argon2!)", "Fast HMAC-SHA256 lookup digest", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Rule: Slow KDFs Protect Low-Entropy Human Secrets; Fast SHA Protects Random Keys", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Choosing Slow Memory-Hard Hashing vs. Fast HMAC Based on Secret Entropy", d5))

    d6 = (
        card(95, 160, 930, 180, "$argon2id$v=19$m=19456,t=2,p=1$<16B_Salt>$<32B_Digest>", "PHC Self-Describing Format Encodes Algorithm, Version, Cost Knobs, Salt, and Hash", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(95, 405, 440, 175, "Unique Salt -> Unique Digest", "Two 'qwerty' rows look unrelated", "#ECFDF5", "#0F756E", "#0F756E")
        + card(585, 405, 440, 175, "Constant-Time Verify", "Stops byte-by-byte timing guesses", "#FFF7ED", "#B5540A", "#B5540A")
    )
    specs.append(("d06_basics.png", "PHC Digest Format, Per-Row Salts, and Constant-Time Verification", d6))

    d7 = (
        card(65, 150, 295, 340, "SHA-256 (Fast)", "100B+ GPU guesses/sec — UNSAFE", "#FEF2F2", "#991B1B", "#991B1B")
        + card(412, 150, 295, 340, "PBKDF2 / bcrypt", "CPU-only / 4KiB — FIPS / Legacy", "#FFF7ED", "#B5540A", "#B5540A")
        + card(760, 150, 295, 340, "Argon2id (RFC 9106)", "19MiB+ RAM — Blocks GPU Rigs!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(150, 545, 820, 95, "Memory Hardness Forces Every Parallel GPU Core to Buy Expensive VRAM", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Why GPU Clusters Crush Fast SHA-256 and Struggle Against Memory-Hard Argon2id", d7))

    d8 = (
        card(70, 115, 460, 425, "BEFORE: Salted SHA-256 Only", "SQL leak -> billion/sec GPU brute force", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "Stolen User Table", "Complete hashes on attacker GPU", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "50B Guesses / Second", "8-char secrets fall in minutes", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: Argon2id + KMS Pepper", "SQL dump useless offline; VRAM starved", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "SQL Dump Missing KMS Key", "Attacker lacks off-DB pepper", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "19MiB RAM Cost Per Try", "1,000,000x slower cracking speed", "#FFFFFF", "#0F756E", "#0F756E")
        + card(150, 580, 820, 90, "Outcome: Database Read Leaks Zero Immediately Usable User Passwords", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Defeating Offline GPU Cracking After a SQL Leak", d8))

    d9 = (
        card(80, 155, 290, 200, "Unique Salt", "Serial Stamp per Cube", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 155, 290, 200, "Argon2id Cube", "Heavy 1-Ton Lift/Check", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 155, 290, 200, "HSM Pepper", "Master Weight in Vault", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 430, 920, 155, "Where the Analogy Breaks: Heavy Checks Can Trigger Server OOM DoS", "Cap password length <= 128B and gate Argon2id behind a RAM concurrency semaphore", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Physical Crane Analogy: Intentionally Slow Verification vs. OOM DoS Limits", d9))

    d10 = (
        card(75, 135, 300, 155, "Length + NFKC Guard", "Cap <= 128B + normalize", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 135, 300, 155, "KMS Pepper Wrapper", "HMAC(pepper_v1, pw)", "#FFF7ED", "#B5540A", "#B5540A")
        + card(745, 135, 300, 155, "Argon2id Semaphore", "Bounded worker pool", "#ECFDF5", "#0F756E", "#0F756E")
        + card(150, 365, 390, 155, "PHC Verifier", "Constant-time verify()", "#F2F5FA", "#475469", "#302E82")
        + card(580, 365, 390, 155, "Auto-Rehash Engine", "Upgrades old cost on login", "#EEF2FF", "#1F3B8A", "#1F3B8A")
    )
    specs.append(("d10_parts.png", "Five Server Components Implementing Hardened Password Storage", d10))

    d11 = (
        card(70, 110, 185, 80, "Login API", "NFKC + <=128B", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "KMS / Secrets", "Pepper HMAC", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 110, 185, 80, "Argon2 Pool", "Bounded RAM", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "User DB", "PHC Digest", "#F2F5FA", "#475469", "#302E82")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(162, 240, 957, 240, "1. Fetch stored PHC hash + pepper_id", "#475469", label_dy=-14)
        + arrow(162, 320, 427, 320, "2. HMAC-SHA256(pepper, NFKC(pw))", "#B5540A", label_dy=-14)
        + arrow(427, 405, 692, 405, "3. Acquire Semaphore -> Argon2id.verify()", "#0F756E", label_dy=-14)
        + arrow(692, 495, 957, 495, "4. If old cost/pepper -> re-hash & SAVE", "#1F3B8A", label_dy=-14)
        + arrow(692, 575, 162, 575, "5. Return Verified Auth + Clear Buffers", "#302E82", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step Password Verification and Transparent Progressive Re-Hash Flow", d11))

    d12 = (
        card(90, 145, 420, 210, "DelegatingPasswordEncoder", "{bcrypt} / {argon2} auto-upgrades", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(610, 145, 420, 210, "argon2-cffi / RFC 9106", "check_needs_rehash() + constant-time", "#ECFDF5", "#0F756E", "#0F756E")
        + card(140, 430, 840, 155, "Production Pattern: Self-Describing Prefixes Allow Zero-Downtime KDF Migration", "", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "Production Framework Wrappers Managing Prefix Parsing and Re-Hashing", d12))

    d13 = (
        card(65, 145, 225, 165, "NFKC + <=128B", "Normalize & DoS cap", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(320, 145, 225, 165, "HMAC Pepper", "Off-DB secret key", "#FFF7ED", "#B5540A", "#B5540A")
        + card(575, 145, 225, 165, "PH.verify()", "19MiB Argon2id", "#ECFDF5", "#0F756E", "#0F756E")
        + card(830, 145, 225, 165, "needs_rehash", "Silent auto-upgrade", "#F2F5FA", "#475469", "#302E82")
        + arrow(290, 227, 320, 227) + arrow(545, 227, 575, 227) + arrow(800, 227, 830, 227)
        + card(130, 395, 860, 170, "PEPPER HMAC Normalizes Any Length -> Eliminates bcrypt 72B Truncation Forever", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d13_code.png", "Code Pipeline Mapping _peppered_input(), Argon2id, and check_needs_rehash()", d13))

    d14 = (
        card(90, 140, 440, 160, "200-Byte DoS Payload", "Rejected BEFORE KDF runs", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 140, 440, 160, "Missing Account", "Dummy Argon2 run hides timing", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(90, 360, 440, 160, "Same Password x2", "Different salts -> h1 != h2", "#ECFDF5", "#0F756E", "#0F756E")
        + card(590, 360, 440, 160, "Old Pepper / Cost", "Auto-upgrades silently on login", "#FFF7ED", "#B5540A", "#B5540A")
    )
    specs.append(("d14_testing.png", "Four Critical Unit Tests Verifying Salts, DoS Caps, Dummy Timing, and Upgrades", d14))

    d15 = (
        card(90, 145, 430, 220, "bcrypt Truncation Trap", "Bytes > 72 ignored silently!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(600, 145, 430, 220, "Dummy-Hash Timing Fix", "Unknown emails still run KDF", "#ECFDF5", "#0F756E", "#0F756E")
        + card(110, 435, 900, 155, "Capacity Rule: Max Concurrent Argon2 Logins = (Pod Safe RAM) / (19 MiB)", "Throttle login endpoints and shed load rather than crashing with OOMKilled", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Advanced Operational Hazards: bcrypt 72-Byte Limit, Timing Balance, and Pod RAM", d15))

    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Raw SHA-256", "GPUs crack billions/sec", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: AES Encryption", "Key leak exposes plaintext DB", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: Email as Salt", "Predictable -> precompute target", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: No Length Cap", "Megabyte login strings OOM API", "#FEF2F2", "#991B1B", "#991B1B")
        + card(180, 565, 760, 90, "Fix: Use argon2id + 16B CSPRNG Salt + External KMS Pepper + 128B Cap", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Fatal Password-Storage Mistakes and Their Immediate Remedies", d16))

    d17 = (
        card(90, 140, 440, 195, "Password Storage (2.4)", "Protecting secret AT REST", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 195, "Password Policy (2.5)", "Rules for what goes IN", "#ECFDF5", "#0F756E", "#0F756E")
        + card(90, 405, 440, 195, "KMS Envelope (6.2)", "Holds rotatable pepper secret", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "Passkeys (2.7)", "No shared server secret at all!", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d17_relatives.png", "How Password Storage Connects to Password Policies, KMS Peppers, and Passkeys", d17))

    d18 = (
        card(70, 145, 300, 360, "Argon2id + Pepper", "Top GPU & DB-leak defense; RAM cost", "#ECFDF5", "#0F756E", "#0F756E")
        + card(410, 145, 300, 360, "PBKDF2 (FIPS)", "FIPS-140 compliance; weak vs GPU", "#FFF7ED", "#B5540A", "#B5540A")
        + card(750, 145, 300, 360, "Legacy bcrypt", "Zero-migration base; 72B limit", "#F2F5FA", "#475469", "#302E82")
        + card(150, 560, 820, 95, "Recommendation: Argon2id Unless Strict Government FIPS-140 Requires PBKDF2", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Trade-Offs Across Argon2id + Pepper, FIPS PBKDF2, and Legacy bcrypt", d18))

    d19 = (
        card(80, 150, 440, 180, "Q1: Why Not Salted SHA-256?", "No RAM cost -> billions/sec GPUs", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 150, 440, 180, "Q2: Salt vs. Pepper?", "Row CSPRNG vs. off-DB KMS key", "#ECFDF5", "#0F756E", "#0F756E")
        + card(80, 390, 440, 180, "Q3: Live bcrypt -> Argon2id?", "Silent re-hash at login time", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 390, 440, 180, "Q4: Argon2 DoS Risk?", "128B cap + RAM semaphore pool", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d19_interview.png", "Four Core System Design Interview Questions on Password Storage", d19))

    d20 = (
        card(100, 130, 920, 110, "1. Why do memory-hard KDFs stop GPUs better than SHA-256?", "GPU cores starve waiting for MiB RAM", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. Where is a Salt stored vs. a Pepper?", "In DB digest string vs. external KMS", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 410, 920, 110, "3. How do we prevent account enumeration via Argon2 latency?", "Dummy Argon2 check for unknown user", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 550, 920, 110, "4. When should a system NOT use Argon2id?", "High-entropy random 256-bit API keys", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.5 Password Policy", d20))

    d21 = (
        card(80, 160, 290, 220, "IETF RFC 9106", "Argon2id Reference Spec", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "OWASP Cheat Sheet", "m=19MiB, t=2, p=1 Guide", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 160, 290, 220, "NIST SP 800-63B", "Federal Verifier Rules", "#FFF7ED", "#B5540A", "#B5540A")
        + card(160, 450, 800, 130, "Authoritative Specs Grounding Safe Password Storage", "RFC 9106 + OWASP + NIST SP 800-63B", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative References Behind Modern Password Hashing Standards", d21))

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
