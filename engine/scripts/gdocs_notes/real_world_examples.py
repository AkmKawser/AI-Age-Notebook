import asyncio
import math
import sys
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from claude_icon_tiles import arch_l_turn as LTURN, arch_linear as LIN
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

OUT_ROOT = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\icon_tile_231")

# Each topic gets a full Rule 59 Real-world example:
# - app_intro: 2-sentence familiar app intro
# - words_box: plain-English Words you need box
# - walkthrough: 4-5 numbered steps (user sees, system does, concept acts)
# - without_with: concrete failure without vs with
# - real_products: honest real products & typical simplified design note
# - notice: 3 "What to notice" points each with a "That is," follow-up (Rule 37)
# - diagram_caption: Diagram 2 caption
# - diagram_spec: Claude Icon-Tile SVG spec (connected arrows!)

REAL_WORLD_EXAMPLES = {
    "1.3": {
        "app_intro": (
            "Consider a modern online ride-hailing and delivery app such as Uber or DoorDash. "
            "Every minute, three completely different actors touch the same cloud backend: millions of everyday riders ordering food, thousands of support employees issuing refunds, and hundreds of automated pricing microservices calling the billing database. "
            "Workforce, Customer, and Workload IAM is the exact reason those three groups never share a login database or a secret key."
        ),
        "words_box": (
            "Words you need: "
            "Identity plane — a separate login system built for one kind of caller (staff, customer, or software). "
            "Microservice — a small backend program that does one job, such as calculating delivery fees. "
            "HR directory — the company's official staff list that tracks who is hired or fired. "
            "Token — a short-lived digital pass proving who is making a request."
        ),
        "walkthrough": (
            "Walk through one everyday action — a customer opens the app to request a refund for a missing meal, and a support agent approves it:\n"
            "1. The rider taps 'Report missing item' on their phone. The app sends their Customer IAM session token (issued by the consumer login system) to the order API, proving which shopper owns that order.\n"
            "2. The ticket lands on a support employee's internal dashboard. The agent signs in through Workforce IAM (linked to HR and protected by a hardware security key) — a completely different login gate from the customer app.\n"
            "3. When the agent clicks 'Approve refund', the internal support service calls the payments microservice. Instead of using a human password, the support service proves itself with a 1-hour Workload IAM certificate minted automatically by the cluster.\n"
            "4. The payments API checks all three trust boundaries separately, logs both the employee ID and the calling service ID, and sends the refund back to the rider's card."
        ),
        "without_with": (
            "Without separate IAM planes, companies put employees and customers into one shared `users` table and hand backend services static API keys pasted into config files. "
            "When a support agent quits or a customer account is phished, stale accounts or leaked config keys give attackers direct access to the internal refund API. "
            "With Workforce, Customer, and Workload IAM separated, firing an employee disables their HR-synced Workforce login in seconds, customer phishing can never reach internal admin routes, and leaked microservice credentials expire automatically within the hour."
        ),
        "real_products": (
            "In production, companies commonly pair Okta or Microsoft Entra ID for Workforce IAM, Auth0 or Amazon Cognito for Customer IAM, and SPIFFE/SPIRE or AWS IAM Roles for Workload IAM. "
            "Because exact internal architectures of specific delivery apps are not public, this walk-through reflects a typical, simplified industry design."
        ),
        "notice": (
            "What to notice:\n"
            "• Different callers have different lifecycles. That is, an employee's access must disappear the minute HR marks them terminated, whereas a customer can delete their own account at midnight without calling IT.\n"
            "• Software should never log in like a human. That is, a backend pricing service has no fingers to tap a phone prompt, so it proves itself with short-lived cryptographic certificates instead of passwords.\n"
            "• Isolation shrinks every breach. That is, even if one identity plane is attacked, the API gateway refuses to accept tokens from the wrong plane on sensitive endpoints."
        ),
        "diagram_caption": "Diagram 2: Real-world refund flow in a delivery app separating Customer, Workforce, and Workload IAM planes",
        "diagram_spec": LTURN(
            [("person", "amber", "Rider App", "Customer IAM"),
             ("idcard", "blue", "Support Agent", "Workforce SSO"),
             ("bot", "purple", "Refund Svc", "Workload SVID"),
             ("shield", "teal", "Payments API", "checks 3 planes")],
            [("database", "green", "Refund Paid", "card credited"),
             ("book", "slate", "Audit Log", "human + pod ID")],
            ["reports", "approves", "mTLS call", "commits", "records"],
        ),
    },
    "2.1": {
        "app_intro": (
            "Consider opening a new digital bank account in an app like Wise, Revolut, or Monzo. "
            "Before the bank can legally give you a debit card or let you send money internationally, it must be sure the real human holding the phone matches a genuine government passport or driver's license. "
            "Identity proofing is that exact onboarding gate — it runs once at signup before everyday logins ever begin."
        ),
        "words_box": (
            "Words you need: "
            "Onboarding — the one-time signup flow where a brand-new user creates an account. "
            "Liveness check — a quick camera check proving a real, moving human face is present rather than a photo or deepfake video. "
            "Authoritative source — an official issuer (such as a passport chip or government DMV) that can confirm an ID is genuine. "
            "IAL2 — a NIST trust label meaning the user's real-world identity was verified remotely with strong evidence."
        ),
        "walkthrough": (
            "Walk through one everyday action — a new customer taps 'Open Account' on their phone:\n"
            "1. You type your legal name and date of birth, then point your phone camera at your passport. The banking app's attested camera SDK captures the document and reads its embedded NFC security chip.\n"
            "2. The app asks you to turn your head slightly for a 3-second video selfie. The liveness service checks that the face is a live person and matches the high-resolution photo stored inside the passport chip.\n"
            "3. The backend computes a keyed one-way hash (blind index) of your passport number to make sure the same document has not already been used to open ten fake accounts.\n"
            "4. Once every check passes, the bank's Identity Provider stamps your new account with `IAL2` verified status, unlocks your debit card, and purges the raw passport photos so they cannot be stolen later."
        ),
        "without_with": (
            "Without real identity proofing, a bank only asks for typed details like your name, address, and Social Security number — all of which are widely sold in data breaches. "
            "Fraud rings spin up thousands of synthetic mule accounts in minutes to launder stolen money. "
            "With cryptographic document validation and live selfie verification, stolen text data alone is useless, blocking automated fraud farms at the front door."
        ),
        "real_products": (
            "Fintech apps typically combine Apple App Attest / Google Play Integrity for camera trust, specialized verification vendors such as Persona, Onfido, or Stripe Identity for document and liveness checks, and their own backend policy engine to issue the final IAL stamp. "
            "This walk-through is a typical, simplified fintech design rather than any single bank's private internal code."
        ),
        "notice": (
            "What to notice:\n"
            "• Proofing happens before authentication. That is, you only prove who you are in the real world once at signup (or during high-risk recovery), whereas login happens every single day.\n"
            "• Evidence must be verified, not just typed. That is, typing a real name proves nothing because anyone can read a leaked spreadsheet, whereas a signed passport chip plus a live face match is hard to fake.\n"
            "• Keep the verdict, purge the raw scans. That is, storing only the `IAL2` stamp and a blind hash lets the bank trust you forever without turning its database into a honeypot of passport photos."
        ),
        "diagram_caption": "Diagram 2: Real-world digital bank signup walking from passport NFC capture and live selfie to IAL2 account activation",
        "diagram_spec": LTURN(
            [("phone", "amber", "Bank App", "scans passport"),
             ("face", "blue", "Liveness AI", "live selfie check"),
             ("cert", "teal", "Chip Verify", "validates NFC"),
             ("database", "purple", "Blind Index", "blocks dupes")],
            [("shield", "green", "Account IAL2", "card unlocked"),
             ("lock", "slate", "Purge Scans", "deletes raw JPG")],
            ["capture", "compare", "dedup", "stamp IAL2", "purge"],
        ),
    },
    "2.2": {
        "app_intro": (
            "Consider checking your past orders in an online shopping app like Amazon or Shopify. "
            "Every time you tap an invoice PDF, the backend has to answer three separate questions in strict order: who you claim to be, whether your proof is genuine, and whether you actually own that specific invoice. "
            "Separating identification, authentication, and authorization is what stops one logged-in shopper from downloading another shopper's receipts."
        ),
        "words_box": (
            "Words you need: "
            "Session cookie — a small signed token your browser sends automatically on every request after login. "
            "HTTP 401 — the server's way of saying 'I do not know who you are — please log in'. "
            "HTTP 403 — the server's way of saying 'I know who you are, and you are not allowed to see this item'. "
            "IDOR — a bug where changing an ID number in a URL (like `/orders/101` to `/orders/102`) exposes someone else's data."
        ),
        "walkthrough": (
            "Walk through one everyday action — you tap 'Download Invoice #4821' inside your order history:\n"
            "1. Your browser sends `GET /api/invoices/4821` along with your login token. First, the API gateway reads the claimed user ID (`user_42`) from the token — that is Identification.\n"
            "2. Next, the gateway verifies the cryptographic signature and expiry of that token. If the token is missing, forged, or expired, it stops immediately with `401 Unauthorized` — that is Authentication.\n"
            "3. Only after Authentication succeeds does the billing service load invoice `#4821` from the database and check `invoice.owner_id == user_42`. If you edited the URL to `#4822` (belonging to someone else), it stops with `403 Forbidden` — that is Authorization.\n"
            "4. Because all three checks passed in order, the service streams your PDF invoice and logs the access."
        ),
        "without_with": (
            "Without keeping Authorization separate from Authentication, developers often write 'if user is logged in, return the invoice by ID'. "
            "Any legitimate shopper can then change `/invoices/4821` to `/invoices/4822` and scrape every customer's private billing history despite having a completely valid login. "
            "With all three stages decoupled, a valid login proves identity (`401` boundary) while an explicit ownership check protects every individual record (`403` boundary)."
        ),
        "real_products": (
            "Real e-commerce backends commonly run API gateways such as Envoy, Kong, or AWS API Gateway for Authentication, paired with framework guards such as Spring Security `@PreAuthorize`, Express middleware, or Open Policy Agent (OPA) for Authorization. "
            "This walk-through represents a typical, simplified storefront architecture."
        ),
        "notice": (
            "What to notice:\n"
            "• Identification is never proof. That is, sending a username or `X-User-Id` header only makes a claim — the server must never trust it until Authentication verifies a real credential.\n"
            "• Being logged in does not mean being allowed. That is, Authentication only proves you are `user_42`, whereas Authorization checks whether `user_42` owns invoice `#4821`.\n"
            "• Status codes tell you which wall blocked the call. That is, `401` means Authentication failed (bad or missing login), while `403` means Authentication succeeded but Authorization said no."
        ),
        "diagram_caption": "Diagram 2: Real-world e-commerce invoice download enforcing Identification, Authentication (401), and Authorization (403) in order",
        "diagram_spec": LTURN(
            [("browser", "amber", "Shopper App", "GET /inv/4821"),
             ("idcard", "blue", "Identify", "reads user_42"),
             ("key", "teal", "AuthN Gate", "verifies sig"),
             ("lock", "purple", "AuthZ Check", "owner == 42?")],
            [("server", "green", "Return PDF", "200 OK"),
             ("book", "slate", "Audit Log", "records read")],
            ["request", "verify", "authorize", "serve", "audit"],
        ),
    },
    "2.3": {
        "app_intro": (
            "Consider transferring $2,000 to a new payee inside a mobile banking app like Chase, Monzo, or Nubank. "
            "A simple password is not enough to move real money, so the bank combines independent proofs — your registered phone hardware plus your live Face ID or fingerprint — before releasing the wire. "
            "Understanding authentication factors explains why combining two *different* factor families stops attackers while stacking two passwords does not."
        ),
        "words_box": (
            "Words you need: "
            "Knowledge factor — something you remember, like a password or PIN. "
            "Possession factor — a physical device or key you hold, like your phone's secure chip or a USB security key. "
            "Inherence factor — a biological trait unique to you, like your fingerprint or face scan. "
            "Secure Enclave — a tamper-resistant chip inside your phone that holds private keys so even the app cannot copy them."
        ),
        "walkthrough": (
            "Walk through one everyday action — you tap 'Send $2,000' to a new recipient in your banking app:\n"
            "1. You first enter your banking PIN or password (`Something You Know`) to unlock the transfer screen.\n"
            "2. Because the transfer is high-value, the bank's server sends a random one-time challenge to your phone and asks for a second, independent proof.\n"
            "3. You look at your phone for Face ID (`Something You Are`). Your face scan never leaves the phone; it simply unlocks the private cryptographic key sealed inside your phone's Secure Enclave (`Something You Have`).\n"
            "4. The phone signs the transfer challenge and returns the signature to the bank. The bank verifies the signature, records that multiple independent factor families were satisfied (`amr` claims), and releases the wire."
        ),
        "without_with": (
            "Without independent factor families, older banks asked for a password plus 'your mother's maiden name' — two Knowledge checks (`Know + Know`). "
            "A single phishing website or leaked database captures both answers in seconds and drains the account. "
            "With independent factors (`Have + Are` or `Know + Have`), an attacker who steals your password from a breach still cannot sign the challenge without physically holding your unlocked phone."
        ),
        "real_products": (
            "Modern banking apps combine iOS Secure Enclave / Android StrongBox hardware keys, Face ID / BiometricPrompt, and OIDC Identity Providers (such as Ping Identity, Okta, or ForgeRock) that emit RFC 8176 `amr` claims. "
            "This walk-through is a typical, simplified mobile banking design."
        ),
        "notice": (
            "What to notice:\n"
            "• Two questions from the same family are still one factor. That is, a password plus a security question are both 'something you know', so stealing them takes the same single phishing page.\n"
            "• Biometrics unlock hardware locally. That is, your banking app never uploads your raw fingerprint to a server database; Face ID stays on your phone and only releases a cryptographic signature.\n"
            "• Risk scales the required factors. That is, checking your balance may only need one factor, while wiring $2,000 demands a fresh multi-family proof."
        ),
        "diagram_caption": "Diagram 2: Real-world mobile bank wire combining Knowledge (PIN), Inherence (local Face ID), and Possession (Secure Enclave key)",
        "diagram_spec": LTURN(
            [("person", "amber", "Bank User", "taps Send $2k"),
             ("lock", "blue", "PIN Check", "Know factor"),
             ("fingerprint", "teal", "Local FaceID", "Are unlocks chip"),
             ("key", "purple", "Enclave Key", "Have signs tx")],
            [("shield", "green", "Bank Verifier", "checks amr"),
             ("database", "blue", "Wire Sent", "transfer OK")],
            ["PIN", "challenge", "sign", "verify", "release"],
        ),
    },
    "2.4": {
        "app_intro": (
            "Consider signing in to a developer platform like GitHub, GitLab, or Dropbox with your email and password. "
            "Even if an attacker someday steals a full backup of the company's user database, they must still be unable to read your password or crack it on a cluster of GPUs. "
            "Memory-hard password storage (salted, peppered Argon2id) is the exact defense working silently behind every safe login form."
        ),
        "words_box": (
            "Words you need: "
            "One-way hash — a mathematical blender that turns a password into a fixed gibberish string that cannot be reversed back into the original password. "
            "Salt — a random unique string generated for every user so two people with the same password get completely different hashes. "
            "Pepper — a secret key stored outside the database (in a Hardware Security Module / KMS) and mixed in before hashing. "
            "Memory-hard — an algorithm that deliberately requires megabytes of RAM per guess so attackers cannot run billions of guesses per second on GPUs."
        ),
        "walkthrough": (
            "Walk through one everyday action — you type your password and click 'Sign in' on GitHub:\n"
            "1. The login API receives your password over HTTPS, normalizes Unicode characters, and rejects abnormally huge strings (over 128 bytes) so attackers cannot freeze the server.\n"
            "2. The auth worker fetches your stored PHC hash record from the database — which contains the algorithm name (`argon2id`), memory/time cost settings, your unique random salt, and the stored digest.\n"
            "3. Before hashing, the worker mixes your password with the off-database KMS pepper, then runs Argon2id using your salt and ~19 MiB of RAM for ~150 milliseconds — invisible to you, but brutally expensive for a brute-force rig.\n"
            "4. Using a constant-time comparison, the worker confirms the newly computed digest matches the stored digest and opens your session — never once storing or decrypting your real password."
        ),
        "without_with": (
            "Without salted, memory-hard hashing (for instance, using fast unsalted SHA-256 or reversible encryption), a single SQL injection dump exposes every user's password within hours on rented cloud GPUs, letting attackers hijack reused passwords across other sites. "
            "With per-user salts, off-database KMS peppers, and Argon2id, even a complete database leak leaves attackers with an impossible multi-million-dollar cracking bill."
        ),
        "real_products": (
            "Production backends rely on vetted libraries such as `argon2-cffi` (Python), Spring Security's `Argon2PasswordEncoder` (Java), or Go's `golang.org/x/crypto/argon2`, paired with AWS KMS or GCP Cloud KMS for pepper storage (a pattern popularized publicly by Dropbox's security engineering team). "
            "This walk-through reflects a typical, simplified SaaS login backend."
        ),
        "notice": (
            "What to notice:\n"
            "• Good servers never know your password. That is, they only compare two scrambled outputs, which is why legitimate sites ask you to reset your password instead of emailing your old one.\n"
            "• Slowness is a deliberate shield. That is, spending 150 milliseconds and 19 MiB of RAM feels instant to one real human logging in, but multiplies into decades for an attacker trying a billion guesses.\n"
            "• Salt and pepper solve different threats. That is, the per-user salt stops pre-computed rainbow tables, while the off-database KMS pepper means a stolen SQL dump alone is not even enough to start guessing."
        ),
        "diagram_caption": "Diagram 2: Real-world SaaS login pipeline combining Unicode cap, KMS pepper, unique salt, and Argon2id verification",
        "diagram_spec": LTURN(
            [("browser", "amber", "Sign-In UI", "sends pw"),
             ("database", "blue", "User Table", "loads PHC salt"),
             ("key", "purple", "KMS Pepper", "HMAC pre-hash"),
             ("server", "teal", "Argon2id", "19 MiB RAM")],
            [("shield", "green", "Const-Time Eq", "digest match"),
             ("ticket", "blue", "Session", "login granted")],
            ["submit", "fetch", "pre-hash", "compare", "grant"],
        ),
    },
    "2.5": {
        "app_intro": (
            "Consider creating a new account on a modern privacy-focused app like Proton, 1Password, or Linear. "
            "Instead of nagging you with 'must include 1 uppercase, 1 symbol, and expire every 90 days', the signup box gladly accepts a pasted 24-character passphrase from your password manager while silently blocking passwords known from past data breaches. "
            "That shift is modern NIST SP 800-63B password policy in action."
        ),
        "words_box": (
            "Words you need: "
            "Passphrase — a long sequence of ordinary words (like `correct horse battery staple`) that is easy for humans to remember and huge for computers to guess. "
            "Breach blocklist — a database of billions of passwords already leaked in previous hacks. "
            "k-Anonymity — a privacy trick where your server only sends the first 5 characters of a password's hash to check a breach list, so the real password never leaves your server. "
            "Credential stuffing — an automated attack that tries leaked email/password pairs from one site on thousands of other sites."
        ),
        "walkthrough": (
            "Walk through one everyday action — you sign up for a new cloud app and choose a password:\n"
            "1. You open your password manager and paste a random 20-character password into the signup field. Because the app follows NIST 800-63B, it explicitly allows pasting and spaces instead of blocking them.\n"
            "2. The backend checks that the password meets the minimum length (12–15+ characters) and does not contain your email address or the app's own brand name.\n"
            "3. Next, the backend hashes the candidate password with SHA-1 locally and sends only the first 5 hex characters to the Have I Been Pwned (HIBP) edge cache. The API returns matching hash suffixes, and your backend checks locally whether the password appeared in any past breach.\n"
            "4. Because the password is long and unbreached, the signup succeeds — and the app never forces you to change it every 90 days unless a real breach is detected."
        ),
        "without_with": (
            "Without evidence-based NIST rules, forcing 8-character symbol complexity and 60-day rotation pushes real humans into predictable habits like `Summer2024!`, `Autumn2024!`, `Winter2024!` — and blocking paste disables password managers entirely. "
            "With length-first rules, paste support, and k-Anonymity breach blocking, users pick genuinely strong passphrases or manager-generated secrets while leaked passwords are rejected at signup."
        ),
        "real_products": (
            "Production signup flows commonly combine Troy Hunt's Have I Been Pwned (HIBP) Pwned Passwords v2 API (backed by Cloudflare edge caching) with Dropbox's `zxcvbn` strength estimator and Redis-based login rate limiting. "
            "This walk-through represents a typical, simplified modern SaaS signup flow."
        ),
        "notice": (
            "What to notice:\n"
            "• Length beats awkward symbols. That is, a 16-character passphrase with spaces has vastly more possible combinations than an 8-character word with an exclamation mark at the end.\n"
            "• Breach checks protect privacy too. That is, k-Anonymity sends only a 5-character hash prefix, so neither the network nor the breach API ever learns what password you typed.\n"
            "• Forced rotation backfires. That is, making users change passwords every 90 days causes them to increment a number at the end, making accounts easier — not harder — to guess."
        ),
        "diagram_caption": "Diagram 2: Real-world SaaS signup validating length, allowing paste, and running a privacy-preserving k-Anonymity HIBP breach check",
        "diagram_spec": LTURN(
            [("browser", "amber", "Signup Form", "paste allowed"),
             ("lock", "blue", "Length Check", ">= 15 chars"),
             ("key", "purple", "SHA-1 Prefix", "first 5 hex"),
             ("cloud", "teal", "HIBP Cache", "returns suffixes")],
            [("shield", "green", "0 Matches", "unbreached OK"),
             ("database", "blue", "Save Hash", "Argon2id store")],
            ["paste", "validate", "query 5ch", "check local", "store"],
        ),
    },
    "2.6": {
        "app_intro": (
            "Consider signing in to a corporate cloud dashboard such as AWS Console, Okta, or Microsoft 365 as a company engineer. "
            "Even if an attacker steals your password from a leaked list, a second authentication check — such as a 6-digit authenticator code, a number-matched phone approval, or a hardware security key — blocks them from entering. "
            "Multi-factor authentication (MFA) is the exact barrier that turns a stolen password from a full breach into a harmless dead end."
        ),
        "words_box": (
            "Words you need: "
            "TOTP — a 6-digit code generated every 30 seconds by an authenticator app on your phone using a shared secret key. "
            "Number Matching — a push prompt that shows a 2-digit number on your laptop and makes you type that exact number on your phone so you cannot approve a hacker's prompt by mistake. "
            "Push Fatigue — an attack where a hacker spams your phone with dozens of 'Approve login?' alerts at 3 AM hoping you tap 'Yes' to make it stop. "
            "Pre-auth token — a tiny temporary pass proving you passed Step 1 (password) that cannot call any real API until Step 2 (MFA) also succeeds."
        ),
        "walkthrough": (
            "Walk through one everyday action — an engineer logs into their company's cloud portal on a Monday morning:\n"
            "1. The engineer enters their email and password. The Identity Provider verifies the password and issues only a restricted `pre-auth` token (no dashboard access yet).\n"
            "2. The portal displays a 2-digit challenge number (`47`) on the laptop screen and sends a push alert to the engineer's registered phone showing the city and app name.\n"
            "3. The engineer types `47` into their phone and confirms with Face ID (or taps a FIDO2 hardware key for admin access). If using TOTP instead, the backend checks the 6-digit code and immediately marks that 30-second slot as 'used' in Redis so it cannot be replayed.\n"
            "4. Only after the second factor passes does the Identity Provider upgrade the token to a full session with `amr: [pwd, mfa]` and open the cloud console."
        ),
        "without_with": (
            "Without strong MFA (or using blind 'Tap Yes' pushes and SMS), attackers either SIM-swap a phone number or bombard a sleepy employee with push notifications until they tap 'Yes', handing over full production cloud access. "
            "With Number-Matched Push, anti-replay TOTP, or phishing-resistant FIDO2 keys, stolen passwords and spam pushes both fail closed."
        ),
        "real_products": (
            "Enterprise teams commonly deploy Okta Verify, Microsoft Entra Authenticator (with mandatory Number Matching), Duo Security, or YubiKey FIDO2 hardware tokens, backed by KMS-encrypted TOTP seeds and Redis replay caches. "
            "This walk-through is a typical, simplified enterprise SSO architecture."
        ),
        "notice": (
            "What to notice:\n"
            "• Never grant a real session after Step 1. That is, if the server sets a normal login cookie before MFA completes, an attacker can simply skip the `/mfa` screen and call backend APIs directly.\n"
            "• Every OTP must be single-use. That is, burning each 6-digit TOTP code in Redis prevents an attacker from reusing an intercepted code during the remaining seconds of its 30-second window.\n"
            "• Not all MFA stops live phishing. That is, SMS and TOTP stop automated credential stuffing, whereas only origin-bound FIDO2 hardware keys stop real-time phishing proxies."
        ),
        "diagram_caption": "Diagram 2: Real-world enterprise cloud login progressing from password pre-auth to Number-Matched Push and full session grant",
        "diagram_spec": LTURN(
            [("person", "amber", "Engineer", "enters pw"),
             ("ticket", "blue", "Pre-Auth", "mfa_pending"),
             ("phone", "teal", "Number Match", "types #47 + bio"),
             ("database", "purple", "Replay Guard", "burns challenge")],
            [("shield", "green", "Full Session", "amr: pwd+mfa"),
             ("cloud", "blue", "Cloud Console", "access granted")],
            ["1FA pass", "push #47", "confirm", "upgrade", "open"],
        ),
    },
    "2.7": {
        "app_intro": (
            "Consider signing in to Google, Amazon, or GitHub using a Passkey with a single touch of your laptop fingerprint sensor or phone Face ID — with zero password typed at all. "
            "Even if someone tricks you into clicking a pixel-perfect fake link like `g00gle-login.com`, your browser automatically refuses to sign in because the domain does not match. "
            "Passkeys (built on W3C WebAuthn and FIDO2) make phishing mathematically impossible."
        ),
        "words_box": (
            "Words you need: "
            "Public / Private Key Pair — two linked math keys: the private key stays hidden on your device to sign challenges, while the public key sits on the website to verify signatures. "
            "Origin (rpId) — the exact website domain (like `github.com`) verified by your browser's HTTPS address bar. "
            "Challenge (nonce) — a fresh random number generated by the server for one login so old signatures cannot be replayed. "
            "Synced Passkey — a passkey encrypted end-to-end inside iCloud Keychain, Google Password Manager, or 1Password so it works across your phone and laptop."
        ),
        "walkthrough": (
            "Walk through one everyday action — you click 'Sign in with a Passkey' on GitHub:\n"
            "1. GitHub's backend generates a random one-time challenge, saves it in Redis with a 60-second timer, and sends it to your browser.\n"
            "2. Your browser reads the real domain in the address bar (`github.com`) and asks your OS authenticator for a passkey belonging *only* to `github.com`.\n"
            "3. You touch Touch ID or look at Face ID (`User Verification`). Your device signs the challenge plus the exact domain hash (`rpIdHash`) using the private key — which never leaves your device.\n"
            "4. GitHub atomically burns the challenge in Redis (`GETDEL`), checks that the signed origin is exactly `https://github.com`, verifies the signature with your stored public key, and logs you in."
        ),
        "without_with": (
            "Without Passkeys, even a careful engineer using a password plus a 6-digit TOTP code can be fooled by a real-time reverse-proxy phishing site (such as Evilginx) that sits in the middle and steals both the password and the live code. "
            "With Passkeys, the browser binds every cryptographic signature to the real TLS domain — so on `github-verify.evil.com`, the browser refuses to present your `github.com` key at all."
        ),
        "real_products": (
            "Consumer sites like Google, Amazon, PayPal, and GitHub use the browser's native `navigator.credentials` WebAuthn API paired with Apple iCloud Keychain, Google Password Manager, or YubiKey hardware authenticators, verified server-side by libraries like `SimpleWebAuthn`, `py_webauthn`, or `WebAuthn4J`. "
            "This walk-through represents a typical, simplified production WebAuthn login."
        ),
        "notice": (
            "What to notice:\n"
            "• The browser is your anti-phishing bodyguard. That is, you do not have to spot a tiny typo in a URL because the browser checks the exact domain cryptographically before signing.\n"
            "• Server leaks no longer expose secrets. That is, the website only stores your *public* key, which is useless to an attacker even if the entire database is stolen.\n"
            "• Every challenge must be burned once. That is, deleting the challenge atomically with Redis `GETDEL` ensures nobody can replay a captured signature a second time."
        ),
        "diagram_caption": "Diagram 2: Real-world GitHub Passkey login binding TLS origin, local biometric UV, and single-use Redis challenge verification",
        "diagram_spec": LTURN(
            [("person", "amber", "User", "touches TouchID"),
             ("browser", "blue", "Browser", "binds github.com"),
             ("fingerprint", "teal", "Passkey", "signs rpIdHash"),
             ("database", "purple", "Redis GETDEL", "burns challenge")],
            [("shield", "green", "Verify PubKey", "ECDSA sig OK"),
             ("monitor", "blue", "GitHub UI", "logged in")],
            ["tap", "origin bind", "sign", "verify", "open"],
        ),
    },
    "2.8": {
        "app_intro": (
            "Consider losing your phone on vacation and needing to get back into your primary email or banking account (such as Gmail, Apple ID, or Stripe). "
            "Your account has a strong password and 2FA, so recovery must help the real owner regain access without opening an easy side door for an attacker. "
            "Safe account recovery enforces Assurance Symmetry — recovery is never weaker than normal login."
        ),
        "words_box": (
            "Words you need: "
            "Assurance Symmetry — the rule that recovering an account must require at least as much proof as logging in normally. "
            "Non-enumerating response — always replying 'If an account exists, we sent a link' so attackers cannot probe which emails are registered. "
            "Link scanner (AV prefetch) — corporate email security bots that automatically click links in incoming emails to scan for malware. "
            "Session revocation — immediately logging out every existing phone and browser session the instant a password is changed."
        ),
        "walkthrough": (
            "Walk through one everyday action — you forget your password and click 'Forgot password?' on a SaaS app:\n"
            "1. You type your email address. The backend immediately displays a generic message ('If that email exists, a link is on its way') and generates a high-entropy random token, storing only its SHA-256 hash with a 15-minute expiry.\n"
            "2. The backend builds the reset link using a hardcoded server `APP_URL` (never the HTTP `Host` header) and emails it to you.\n"
            "3. When your company's antivirus bot silently visits the link with an HTTP `GET`, the token is NOT burned — it only renders a confirmation page. Only when *you* submit the new password via an explicit HTTP `POST` does the server consume the token.\n"
            "4. The server saves your new Argon2id password, keeps your existing MFA enabled (never stripping 2FA during a password reset), atomically revokes every old session and refresh token, and sends a security alert email."
        ),
        "without_with": (
            "Without symmetric recovery, resetting a password via email also wipes MFA, leaves the attacker's existing stolen session logged in, or trusts the `Host` header so an attacker can redirect your reset link to their own domain. "
            "With hashed 15-minute tokens, hardcoded URLs, `POST` confirmation, preserved MFA, and instant session wipe, recovery helps locked-out humans while blocking takeover tricks."
        ),
        "real_products": (
            "Major platforms such as Auth0, Amazon Cognito, Apple ID (28-character Recovery Key), and Google Accounts implement hashed one-time reset tickets, multi-device backup passkeys, and cooling-off delays for high-risk recovery. "
            "This walk-through reflects a typical, simplified production recovery pipeline."
        ),
        "notice": (
            "What to notice:\n"
            "• Never strip MFA during a password reset. That is, resetting a forgotten password only proves email control, so deleting 2FA would let anyone who compromised your inbox bypass MFA completely.\n"
            "• Always evict old sessions on reset. That is, if you reset your password because someone broke in, leaving their old refresh token alive lets them stay inside your account forever.\n"
            "• `GET` links get clicked by bots. That is, requiring an explicit `POST` form submission prevents corporate antivirus scanners from accidentally consuming your reset link before you click it."
        ),
        "diagram_caption": "Diagram 2: Real-world SaaS password recovery surviving email scanners via POST, preserving MFA, and wiping all old sessions",
        "diagram_spec": LTURN(
            [("person", "amber", "Locked User", "requests reset"),
             ("mail", "blue", "Static Link", "15m hashed tok"),
             ("browser", "teal", "POST Form", "beats AV bot"),
             ("lock", "green", "New Password", "MFA kept intact")],
            [("shield_x", "crimson", "Kill Sessions", "wipes refresh"),
             ("book", "purple", "Alert Email", "notifies owner")],
            ["request", "send link", "POST reset", "evict old", "alert"],
        ),
    },
    "2.9": {
        "app_intro": (
            "Consider an on-call site reliability engineer (SRE) troubleshooting a slow checkout database on a Linux production server at 2 AM. "
            "Below the world of web browsers and HTTP cookies, the engineer still has to authenticate to the Linux host over SSH and to the PostgreSQL database — without keeping permanent SSH private keys or `.env` database passwords on their laptop. "
            "Short-lived SSH CA certificates, Kerberos tickets, and IAM database authentication solve infrastructure login cleanly."
        ),
        "words_box": (
            "Words you need: "
            "SSH Certificate Authority (CA) — a central signing service that mints short-lived (for example 4-hour) SSH certificates after you pass company SSO + MFA. "
            "Offline verification — a Linux server verifying an SSH certificate using only one saved CA public key, with zero network call needed during an outage. "
            "SCRAM-SHA-256 — PostgreSQL's modern login handshake where both client and server prove knowledge of a salted hash without ever sending the plaintext password. "
            "`sslmode=verify-full` — a PostgreSQL TLS setting that verifies both the server's CA signature and exact hostname to block man-in-the-middle attacks."
        ),
        "walkthrough": (
            "Walk through one everyday action — an on-call engineer runs `tsh ssh prod-db-01` to inspect a slow query:\n"
            "1. The engineer authenticates once to their company SSO with a hardware security key. The SSH Certificate Authority signs a 4-hour SSH certificate listing their exact Linux username (`principal`) and expiry time.\n"
            "2. The engineer connects to `prod-db-01`. OpenSSH verifies the certificate offline against `TrustedUserCAKeys`, checks that the clock is within the 4-hour window, and grants a shell — no `authorized_keys` file required.\n"
            "3. To query PostgreSQL, the engineer (or app workload) requests a 15-minute IAM database auth token (or uses `SCRAM-SHA-256`) over a TLS connection pinned with `sslmode=verify-full`.\n"
            "4. Four hours later, the SSH certificate and 15-minute DB token expire automatically — leaving zero permanent credentials behind on the laptop or server."
        ),
        "without_with": (
            "Without ephemeral infrastructure auth, teams copy static SSH public keys onto 500 Linux VMs and store permanent PostgreSQL passwords in `.env` files. "
            "When an engineer leaves the company or a laptop is stolen, forgotten keys and passwords grant silent root and database access months later. "
            "With 4-hour SSH CA certificates and short-lived IAM/SCRAM DB tokens, offboarding revokes SSO once and every host and database credential dies automatically."
        ),
        "real_products": (
            "Platform teams commonly deploy OpenSSH `TrustedUserCAKeys` with HashiCorp Vault, Gravitational Teleport, or Smallstep for SSH CAs, Active Directory / FreeIPA for Kerberos v5, and PostgreSQL `pg_hba.conf` (`scram-sha-256`) with AWS RDS IAM Auth or Cloud SQL IAM Auth. "
            "This walk-through represents a typical, simplified cloud operations workflow."
        ),
        "notice": (
            "What to notice:\n"
            "• Offline verification survives outages. That is, even if the central CA goes down at 2 AM, your Linux servers can still verify valid 4-hour SSH certificates locally using the saved CA public key.\n"
            "• Short lifetimes beat manual cleanup. That is, instead of hunting through 500 `authorized_keys` files when someone leaves, a 4-hour certificate simply expires on its own.\n"
            "• Always pin database TLS properly. That is, `sslmode=require` encrypts traffic without checking who you are talking to, whereas `sslmode=verify-full` proves you are connected to the real database server."
        ),
        "diagram_caption": "Diagram 2: Real-world on-call SRE login via SSO, 4-hour SSH CA certificate, offline Linux verification, and TLS verify-full Postgres auth",
        "diagram_spec": LTURN(
            [("person", "amber", "On-Call SRE", "SSO + FIDO2"),
             ("cert", "teal", "SSH CA", "signs 4h cert"),
             ("server", "blue", "Prod Linux", "offline verify"),
             ("cloud", "purple", "IAM STS", "15m DB token")],
            [("database", "green", "PostgreSQL", "verify-full TLS"),
             ("book", "slate", "Audit Log", "principal + SQL")],
            ["SSO login", "mint 4h", "SSH shell", "DB token", "audit"],
        ),
    },
    "2.10": {
        "app_intro": (
            "Consider tapping 'Pay Now' in an e-commerce checkout where the storefront's Orders service calls the internal Payments service inside a Kubernetes cluster (or connects to a partner bank's Open Banking API). "
            "Regular HTTPS only proves who the *server* is; Mutual TLS (mTLS) makes **both** sides present cryptographic X.509 certificates during the TLS 1.3 handshake before a single byte of HTTP data flows. "
            "That stops any compromised pod or stolen bearer token inside the network from impersonating the Orders service."
        ),
        "words_box": (
            "Words you need: "
            "X.509 Certificate — a signed digital passport proving a server or microservice's identity, issued by a trusted Certificate Authority (CA). "
            "Sidecar Proxy — a tiny network helper (like Envoy) that runs right beside each microservice to handle encryption and certificates automatically. "
            "SAN URI — the exact machine identity string inside a certificate (such as `spiffe://prod/ns/shop/sa/orders`) used to decide what the caller is allowed to do. "
            "Certificate-Bound Token (`x5t#S256`) — an OAuth token stamped with the hash of the caller's certificate so a stolen token cannot be replayed from another machine."
        ),
        "walkthrough": (
            "Walk through one everyday action — you tap 'Pay Now' and the Orders microservice calls `POST /charge` on the Payments microservice:\n"
            "1. The Orders pod's Envoy sidecar starts a TLS 1.3 connection to the Payments pod's Envoy sidecar. Both sides hold short-lived 24-hour certificates auto-rotated by the cluster's Private CA.\n"
            "2. During the handshake, Payments proves its identity to Orders AND demands a client certificate back. Orders presents its encrypted client certificate and signs the handshake (`CertificateVerify`) to prove it holds the matching private key.\n"
            "3. Payments verifies that Orders' certificate was signed by the internal Private CA (never public internet CAs) and has `clientAuth` EKU.\n"
            "4. Finally, Payments extracts the exact SAN URI (`spiffe://prod/ns/shop/sa/orders`), checks its Layer-7 allowlist (`orders` is allowed to call `POST /charge`, while `analytics` is not), and processes your payment."
        ),
        "without_with": (
            "Without strict mTLS, services inside a VPC trust each other based on private IP addresses or plain bearer JWTs — so a single SSRF bug in a low-privilege reporting pod lets an attacker reach the Payments API or replay a stolen token from another host. "
            "With strict mTLS + SAN authorization, an attacker without the Orders pod's private key cannot even complete the TLS handshake."
        ),
        "real_products": (
            "Cloud-native teams commonly automate mTLS using Istio / Linkerd with Envoy sidecars and SPIFFE/SPIRE for 24-hour X.509 SVID rotation, while Open Banking / FAPI partners enforce RFC 8705 mTLS certificate-bound tokens at Nginx or AWS API Gateway. "
            "This walk-through represents a typical, simplified service-mesh checkout flow."
        ),
        "notice": (
            "What to notice:\n"
            "• A valid CA signature is Authentication, not Authorization. That is, proving a pod belongs to your company's CA still does not mean every pod may charge credit cards — you must also check the exact SAN URI.\n"
            "• Never trust public CAs for client auth. That is, if you load the OS public root store into `ClientCAs`, anyone on the internet with a $10 certificate can pass your mTLS gate.\n"
            "• Automation makes mTLS painless. That is, rotating 24-hour certificates automatically via sidecars eliminates both manual PEM outages and slow CRL/OCSP revocation checks."
        ),
        "diagram_caption": "Diagram 2: Real-world Kubernetes checkout call enforcing TLS 1.3 Mutual TLS, Private CA chain check, and exact SAN URI allowlist",
        "diagram_spec": LTURN(
            [("server", "amber", "Orders Pod", "24h SVID cert"),
             ("door", "blue", "Envoy Mesh", "TLS 1.3 mTLS"),
             ("key", "purple", "CertVerify", "proves privkey"),
             ("idcard", "teal", "Check SAN", "orders == OK")],
            [("shield", "green", "Payments API", "charges card"),
             ("book", "slate", "Audit Log", "SAN + tx ID")],
            ["POST /charge", "mutual cert", "sign proof", "allowlist", "log"],
        ),
    },
}


async def render_realworld_diagrams():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1024, "height": 568}, device_scale_factor=2)
        for topic_id, info in REAL_WORLD_EXAMPLES.items():
            slug = topic_id.replace(".", "_")
            tdir = OUT_ROOT / slug
            tdir.mkdir(parents=True, exist_ok=True)
            svg_str, vw, vh = info["diagram_spec"]
            raw_png = tdir / "_raw_d02_realworld.png"
            final_png = tdir / "d02_realworld.png"
            await page.set_viewport_size({"width": vw, "height": vh})
            html = f"<!DOCTYPE html><html><body style='margin:0;padding:0;background:#fff;'>{svg_str}</body></html>"
            await page.set_content(html)
            await page.screenshot(path=str(raw_png), full_page=False)
            trim(raw_png)
            px_w, px_h = vw * 2, vh * 2
            dpi = max(360, math.ceil(px_h * 72 / 285.0))
            assert px_w * 72 / dpi <= 411.0 and px_h * 72 / dpi <= 288.0
            with Image.open(raw_png) as im:
                im.convert("RGB").save(final_png, format="PNG", dpi=(dpi, dpi), optimize=True)
            raw_png.unlink(missing_ok=True)
            print(f"  Rendered {topic_id} -> {final_png}", flush=True)
        await browser.close()
    print("Rendered all 11 Rule 59 Real-world example Icon-Tile PNGs!", flush=True)


if __name__ == "__main__":
    asyncio.run(render_realworld_diagrams())
