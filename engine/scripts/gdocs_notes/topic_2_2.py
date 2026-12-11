import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.2"
HEADING_TITLE = "2.2 Identification, authentication and authorization"
SLUG = "2_2"
CAT_TABLE_IDX = 1  # Table 2: Category 2 Authentication
CAT_ROW_IDX = 2    # Row 2: 2.2


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from NIST SP 800-63-4 (Digital Identity Guidelines), IETF RFC 6749 (OAuth 2.0 Authorization Framework), OpenID Connect Core 1.0 (Authentication vs. Claims), and ISO/IEC 29115.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Every access decision in a secure software system answers three separate questions in strict order: ", False),
        ("Identification", True),
        (" ('Who do you claim to be?'), ", False),
        ("Authentication", True),
        (" ('Prove you actually hold that identity's credential'), and ", False),
        ("Authorization", True),
        (" ('Given that verified identity, what actions and data are you allowed to touch?'). ", False),
        ("That is, these three steps form a strict trust pipeline where each stage consumes the output of the previous one and answers a narrower question.", False),
    ])
    b.add_body([
        ("Confusing these three concepts is the root cause of countless real-world security vulnerabilities. ", False),
        ("In other words, knowing someone's email address (identification) proves nothing; logging in successfully as Alice (authentication) only proves the caller is Alice—not that Alice may delete Bob's invoice or read an admin dashboard (authorization).", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" developers frequently write an authentication middleware (", False),
        ("if user is logged in: allow", True),
        (") and stop there, assuming login equals permission. ", False),
        ("By this I mean, without a separate authorization check tied to the target resource owner, any authenticated customer can change ", False),
        ("/orders/1001", True),
        (" to ", False),
        ("/orders/1002", True),
        (" and read another customer's private data—a flaw ranked #1 in the OWASP API Security Top 10 (BOLA).", False),
    ])
    b.add_diagram(1, "The three separate questions: Identification claims who, Authentication proves it, Authorization decides what is allowed")
    b.add_callout("Key idea:", "Identification is a lookup key, Authentication proves the caller holds the key, and Authorization enforces what that caller may do on a specific resource.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" early time-sharing mainframe computers in the 1960s and 1970s (such as MIT CTSS and Multics) introduced multi-user accounts where several researchers shared one physical machine. ", False),
        ("That is, the operating system needed to separate typing a username at a terminal from checking a secret password and checking file read/write permission bits.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" single-operator computers relied on physical room locks—whoever sat in the computer room owned the whole machine. When networked Unix, Kerberos (1988), HTTP Basic Auth (1996), and eventually OAuth 2.0 (2012) emerged, standards formally separated identity assertions (OIDC / AuthN) from delegated permission tokens (OAuth / AuthZ).", False),
    ])
    b.add_table(
        [
            ["Era", "Milestone System", "How the Three Steps Evolved"],
            ["1960s–1970s", "CTSS, Multics & early Unix", "Coined login username (ID), encrypted /etc/passwd check (AuthN), and rwx bits (AuthZ)"],
            ["1988", "MIT Kerberos", "Formalized Authentication Server (AuthN TGT) vs. Service Ticket access checks"],
            ["1996–2000s", "HTTP Auth & Web Cookies", "Web apps blurred AuthN and AuthZ inside monolithic session checks"],
            ["2012–2014", "OAuth 2.0 & OpenID Connect", "Explicitly split Authorization (RFC 6749 Access Token) from Authentication (OIDC ID Token)"],
        ],
        [110.0, 210.0, 378.0],
    )
    b.add_diagram(2, "Six-decade evolution separating username lookup, cryptographic proof, and resource policy")

    # Step 3 (Rule 30 complete structure)
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" all three words sound similar because all start with 'id/auth', yet each names a distinct verb: ", False),
        ("identifying", True),
        (" (naming an entity), ", False),
        ("authenticating", True),
        (" (proving authenticity), and ", False),
        ("authorizing", True),
        (" (granting authority).", False),
    ])
    b.add_table(
        [
            ["Word", "Why This Word", "Concrete Example"],
            ["Identification", "Means 'naming who claims an entity record'", "Typing alice@corp.com or presenting user_id='u_42'"],
            ["Authentication", "From Greek authentikos ('genuine, original')", "Verifying Alice's WebAuthn passkey signature matches her public key"],
            ["Authorization", "From 'authority'—what powers are granted", "Checking role=='billing_admin' AND org_id==request.org_id"],
        ],
        [150.0, 240.0, 308.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant is ", False),
        ("'claim -> prove -> permit'", True),
        (". You must first know which record to check (identification), prove the caller genuinely owns it (authentication), and only then evaluate authority rules on that verified principal (authorization).", False),
    ])
    b.add_callout("Caution:", "HTTP itself confused an entire generation of engineers: HTTP status code '401 Unauthorized' actually means UN-AUTHENTICATED (missing or invalid login), whereas HTTP '403 Forbidden' means UN-AUTHORIZED (logged in, but permission denied). Never mix them up in your API.")
    b.add_diagram(3, "Why 'ID -> AuthN -> AuthZ' corresponds to Name, Genuine Proof, and Permission")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("The boundary between Identification, Authentication, and Authorization cuts horizontally across High-Level Design (choosing gateways, IdPs, and PDPs) and Application Architecture (request middleware ordering). ", False),
        ("That is, your edge gateway authenticates the caller first, while downstream services enforce fine-grained authorization near the data.", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Current Relevance", "What Happens Here"],
            ["1. Requirements", "Context", "Define user roles, privacy sensitivity, and anonymous vs. logged-in endpoints"],
            ["2. High-Level Design (Focus)", "Primary Level", "Place IdP for AuthN, API Gateway PEP for token verification, and PDP for AuthZ"],
            ["3. Application Architecture (Focus)", "Primary Level", "Order middleware strictly: Parse ID -> Verify AuthN -> Check Resource AuthZ -> Execute"],
            ["4. Low-Level Design", "Implementation", "Implement constant-time comparisons, token parsers, and ABAC/RBAC evaluators"],
        ],
        [185.0, 145.0, 368.0],
    )
    b.add_diagram(4, "Where ID -> AuthN -> AuthZ sits across High-Level Design gateways and Application middleware")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_body([
        ("You encounter this three-step distinction on every web login, API request, SSH connection, and cloud IAM call. ", False),
        ("In other words, even public or semi-anonymous systems still split identification (tracking an anonymous cart ID) from permission (what that cart token can read).", False),
    ])
    b.add_table(
        [
            ["Environment / Stack", "How the Three Steps Show Up", "Where One Stage Is Optional"],
            ["REST / GraphQL APIs", "Username/sub (ID) -> JWT sig/mTLS (AuthN) -> Owner/RBAC check (AuthZ)", "Public catalog reads skip AuthN/AuthZ"],
            ["OAuth 2.0 + OIDC Web Apps", "OIDC sub claim (ID) -> ID Token (AuthN) -> OAuth scopes + PDP (AuthZ)", "Pure M2M uses client_id directly without human UI"],
            ["AWS / Cloud APIs", "ARN Principal (ID) -> SigV4 / STS check (AuthN) -> IAM Policy eval (AuthZ)", "Never skipped on private cloud APIs"],
            ["Database & SSH Connections", "Unix/DB user (ID) -> SSH pubkey/SCRAM (AuthN) -> GRANT SELECT/sudo (AuthZ)", "Anonymous read replicas may disable AuthZ per-row"],
        ],
        [170.0, 290.0, 238.0],
    )
    b.add_diagram(5, "Four environments mapping Identification, Authentication, and Authorization cleanly")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_body([
        ("Every downstream authentication and authorization topic relies on five exact vocabulary words. ", False),
        ("For example, reading OAuth RFCs becomes effortless once you separate a 'Principal' from an 'Identifier' and a 'Credential'.", False),
    ])
    b.add_table(
        [
            ["Term", "Plain Definition", "Example"],
            ["Principal / Subject", "The acting user, service, or device requesting access", "Employee alice@corp.com or payment-worker pod"],
            ["Identifier", "A public or semi-public label naming that principal (NOT secret)", "Username, email, UUID user_8492, SPIFFE URI"],
            ["Credential", "Secret or cryptographic proof binding caller to the identifier", "Passkey private key, password hash, X.509 cert"],
            ["Authentication (AuthN)", "Cryptographic proof verifying the caller controls the credential", "Checking Passkey WebAuthn assertion signature"],
            ["Authorization (AuthZ)", "Evaluating policy rules against verified identity + resource", "Confirming alice owns invoice_99 before DELETE"],
        ],
        [165.0, 295.0, 238.0],
    )
    b.add_diagram(6, "Core vocabulary: how Principal, Identifier, Credential, AuthN, and AuthZ link together")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("Keeping Identification, Authentication, and Authorization decoupled yields four clean architectural guarantees: you never grant access on an unverified identifier, you never confuse 'logged in' with 'admin', you audit who acted separately from why they were permitted, and you can upgrade AuthN (from passwords to passkeys) without rewriting AuthZ business rules.", False),
    ])
    b.add_table(
        [
            ["Property", "What It Prevents", "Failure Mode If Merged"],
            ["Untrusted ID Lookup", "Pre-auth enumeration leaks or bypassing proof", "Trusting X-User-Id header directly grants instant impersonation"],
            ["Separate AuthN Verdict", "Confusing anonymous guest with verified subject", "Unauthenticated endpoints leaking internal records"],
            ["Resource-Scoped AuthZ", "Authenticated users accessing peers' records (IDOR/BOLA)", "User 101 deletes User 202's invoice because route only checks login"],
            ["Independent Upgrades", "Rewriting RBAC logic when swapping MFA mechanisms", "Hardcoding password logic inside business controllers"],
        ],
        [165.0, 255.0, 278.0],
    )
    b.add_diagram(7, "Four security properties guaranteed when Identification, AuthN, and AuthZ stay decoupled")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("Imagine a SaaS team building an invoice endpoint ", False),
        ("GET /api/invoices/{invoice_id}", True),
        (". A junior engineer adds a gateway header check for ", False),
        ("X-User-Email", True),
        (" (identification only) or checks ", False),
        ("if request.user.is_authenticated:", True),
        (" (authentication only) and forgets the authorization ownership rule. ", False),
        ("That is, any signed-up user on the free plan logs into their own account legitimately, iterates ", False),
        ("invoice_id = 1..50000", True),
        (", and scrapes every enterprise customer's financial PDFs in five minutes.", False),
    ])
    b.add_body([
        ("Splitting the request pipeline explicitly fixes both failures: identification only picks the lookup target; authentication proves the JWT or session cookie cryptographically; and authorization checks ", False),
        ("invoice.owner_id == auth_ctx.sub", True),
        (" before a single database byte leaves the backend.", False),
    ])
    b.add_diagram(8, "Before vs. After: why authentication alone fails to stop cross-customer IDOR data leaks")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Picture boarding a ", False),
        ("secured office building with specialized labs", True),
        (". At the front desk, you state your name: 'I am Alice from Engineering' (", False),
        ("Identification", True),
        ("—only a claim, anyone can say it). The guard asks you to tap your encrypted employee badge and scan your fingerprint (", False),
        ("Authentication", True),
        ("—proving you really are Alice). Once inside, you walk to the ", False),
        ("Payroll Vault", True),
        (", tap your badge again, and the door flashes red because Engineers have no access to Finance (", False),
        ("Authorization", True),
        (").", False),
    ])
    b.add_diagram(9, "Office security analogy: stating name (ID), badge+biometric (AuthN), and vault door check (AuthZ)")
    b.add_callout("Where the analogy breaks:", "In a physical office, a guard physically retains memory of who walked past the lobby. In stateless HTTP APIs, every single request carries an explicit credential (session/JWT) and must enforce both AuthN and AuthZ cleanly on every hop.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Stage / Part", "Input", "Output / Verdict"],
            ["1. Identification Resolver", "Username, email, client_id, or cert CN", "Canonical immutable internal user_id (subject record)"],
            ["2. Authentication Verifier", "Canonical user record + secret/signature/MFA", "VerifiedAuthContext (sub, auth_time, amr, aal)"],
            ["3. Authorization Evaluator", "VerifiedAuthContext + Action + Resource owner", "ALLOW or DENY + policy reason for audit log"],
            ["4. Audit & Telemetry Emitter", "All 3 stage outcomes + correlation ID", "Immutable log recording both 401 AuthN and 403 AuthZ events"],
        ],
        [185.0, 235.0, 278.0],
    )
    b.add_diagram(10, "Four modular parts transforming a raw request header into an audited allow/deny decision")

    b.add_h3("1. Identification Resolver (Claim -> Subject Record)")
    b.add_body([
        ("Normalizes the user-supplied identifier (lowercasing emails, stripping whitespace) and fetches the immutable account UUID without revealing on error whether the account exists (anti-enumeration timing).", False),
    ])
    b.add_h3("2. Authentication Verifier (Proof -> Verified Principal)")
    b.add_body([
        ("Verifies cryptographic signatures, password hashes, or FIDO2 challenges, emitting a short-lived ", False),
        ("VerifiedPrincipal", True),
        (" containing authentication strength (", False),
        ("amr=['pwd','webauthn']", True),
        ("). Notice it grants zero permissions by itself.", False),
    ])
    b.add_h3("3. Authorization Evaluator (Principal + Resource -> Decision)")
    b.add_body([
        ("Reads the immutable ", False),
        ("VerifiedPrincipal", True),
        (", fetches target resource attributes (such as ", False),
        ("tenant_id", True),
        (" and ", False),
        ("owner_id", True),
        ("), and executes RBAC/ABAC/ReBAC policy—denying by default unless explicitly permitted.", False),
    ])
    b.add_h3("4. Telemetry & Status Separation")
    b.add_body([
        ("Emits HTTP ", False),
        ("401 Unauthorized", True),
        (" when Stage 2 fails (missing/invalid AuthN proof) and HTTP ", False),
        ("403 Forbidden", True),
        (" when Stage 3 fails (proven identity lacks permission), enabling SIEM alerting on privilege probes.", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. Untrusted Claim: ", True), ("Client sends identifier header or login username alongside cryptographic proof or token.", False)],
        [("2. Resolve Subject: ", True), ("Resolver maps identifier to an internal active record; suspended or unknown accounts fail cleanly without side-channel leaks.", False)],
        [("3. Authenticate Proof: ", True), ("AuthN module verifies signature/hash and stamps VerifiedPrincipal (401 on any failure—Stage 4 stops here).", False)],
        [("4. Evaluate Policy: ", True), ("AuthZ PDP checks VerifiedPrincipal role + target resource ownership against policy (403 on denial).", False)],
        [("5. Execute Business Handler: ", True), ("Only after all three gates return true does the controller mutate or return resource data.", False)],
    ])
    b.add_diagram(11, "Sequential 5-step execution: Stage 2 rejects with 401, Stage 3 rejects with 403, only PASS reaches handler")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("In production frameworks (FastAPI Depends, Spring Security FilterChain, Express/NestJS Guards, Envoy + OPA), this separation is wired directly into middleware ordering. ", False),
        ("That is, Spring Security's ", False),
        ("AuthenticationFilter", True),
        (" validates the JWT/session and populates ", False),
        ("SecurityContextHolder", True),
        (" (AuthN), and a separate ", False),
        ("AuthorizationFilter / @PreAuthorize", True),
        (" reads that context later against the method argument ID (AuthZ).", False),
    ])
    b.add_diagram(12, "How Spring Security, Envoy/OPA, and OIDC/OAuth map AuthN filters vs. AuthZ guards")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_body([
        ("Below is a clean Python pipeline demonstrating why trusting Identification alone crashes security, why AuthN only produces ", False),
        ("401", True),
        (", and why AuthZ enforces resource ownership (", False),
        ("403", True),
        ("):", False),
    ])
    b.add_code([
        "from dataclasses import dataclass",
        "import hmac",
        "",
        "@dataclass",
        "class UserRecord:",
        "    user_id: str; secret_token: str; role: str; active: bool = True",
        "",
        "USERS = {'alice@corp.com': UserRecord('u_1', 'tok_alice_91', 'member')}",
        "INVOICES = {'inv_100': {'owner_id': 'u_1', 'total': 250},",
        "            'inv_200': {'owner_id': 'u_2', 'total': 900}}",
        "",
        "def identify(email: str) -> UserRecord:",
        "    rec = USERS.get(email.strip().lower())",
        "    if not rec or not rec.active:",
        "        raise PermissionError('401 unknown or inactive identity')",
        "    return rec",
        "",
        "def authenticate(rec: UserRecord, presented_token: str) -> str:",
        "    if not hmac.compare_digest(rec.secret_token, presented_token):",
        "        raise PermissionError('401 authentication failed')",
        "    return rec.user_id",
        "",
        "def authorize_invoice_read(auth_user_id: str, rec: UserRecord, inv_id: str) -> dict:",
        "    inv = INVOICES.get(inv_id)",
        "    if not inv:",
        "        raise LookupError('404 invoice not found')",
        "    if rec.role != 'admin' and inv['owner_id'] != auth_user_id:",
        "        raise PermissionError('403 forbidden: not invoice owner')",
        "    return inv",
    ])
    b.add_diagram(13, "Code pipeline enforcing strict order: identify() -> authenticate() -> authorize_invoice_read()")
    b.add_table(
        [
            ["Line(s)", "Construct", "Which Question It Answers"],
            ["12-16", "identify(email)", "Identification: finds canonical UserRecord for claimed email"],
            ["18-21", "authenticate(rec, presented_token)", "Authentication: constant-time proof returning verified user_id (or 401)"],
            ["19", "hmac.compare_digest(...)", "Prevents timing side-channels guessing secret characters"],
            ["23-29", "authorize_invoice_read(...)", "Authorization: ensures verified user owns inv_id (or returns 403)"],
            ["27", "if rec.role != 'admin' and owner != auth_user_id", "Blocks horizontal privilege escalation (BOLA/IDOR)"],
        ],
        [105.0, 260.0, 333.0],
    )
    b.add_body([
        ("Using it:", True),
        (" Alice logs in validly via ", False),
        ("authenticate(rec, 'tok_alice_91')", True),
        (", passing Authentication, yet calling ", False),
        ("authorize_invoice_read('u_1', rec, 'inv_200')", True),
        (" immediately raises ", False),
        ("403 forbidden", True),
        (".", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Notice the critical contract for status codes and error opacity: ", False),
        ("never leak whether a username matched in Stage 1", True),
        (" (always return generic 'Invalid credentials / 401' during AuthN), while returning ", False),
        ("403 Forbidden", True),
        (" cleanly in Stage 3 after valid authentication—and ", False),
        ("fail closed", True),
        (" whenever the AuthN or AuthZ service is unreachable.", False),
    ])
    b.add_table(
        [
            ["Stage & Fault", "Expected HTTP Status / Action", "Verification Test"],
            ["Unknown email or wrong token", "401 Unauthorized (identical generic error)", "Test nonexistent email + wrong token -> identical 401"],
            ["Valid user requests peer's invoice", "403 Forbidden (AuthN OK, AuthZ denied)", "Alice authenticates, requests inv_200 -> raises 403"],
            ["Spoofed X-User-Id header without AuthN", "401 Unauthorized (header ignored)", "Send request with header only -> rejected before AuthZ"],
            ["Policy store (PDP) unreachable", "503 / Fail-Closed DENY", "Stub PDP exception -> zero handler execution"],
        ],
        [185.0, 235.0, 278.0],
    )
    b.add_code([
        "def test_authn_vs_authz_boundaries():",
        "    rec = identify('alice@corp.com')",
        "    uid = authenticate(rec, 'tok_alice_91')",
        "    assert authorize_invoice_read(uid, rec, 'inv_100')['total'] == 250",
        "    for bad_fn in [",
        "        lambda: authenticate(rec, 'wrong_tok'),",
        "        lambda: authorize_invoice_read(uid, rec, 'inv_200'),",
        "    ]:",
        "        try:",
        "            bad_fn()",
        "            assert False, 'expected denial'",
        "        except PermissionError:",
        "            pass",
    ])
    b.add_diagram(14, "Automated negative tests verifying separate 401 authentication vs. 403 authorization rejections")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Two nuances trip up even senior engineers: ", False),
        ("Identification vs. Authentication in Passkeys/Discoverable Credentials", True),
        (" and ", False),
        ("Identity Tokens (OIDC) vs. Access Tokens (OAuth)", True),
        (". With discoverable passkeys (resident keys), the browser sends both your user handle (identification) and your signature (authentication) in one tap—yet the server still validates them as distinct fields inside the assertion.", False),
    ])
    b.add_body([
        ("In OAuth 2.0 + OIDC, an ", False),
        ("ID Token", True),
        (" is strictly an authentication receipt ('who logged in and when') meant ONLY for the frontend/client app—never send an ID Token to authorize a backend microservice API! Send an ", False),
        ("Access Token", True),
        (" (scoped authorization grant) to backend resource servers instead.", False),
    ])
    b.add_diagram(15, "Deep distinction: OIDC ID Tokens belong to client AuthN; OAuth Access Tokens authorize backend APIs")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Treating HTTP 401 and 403 as interchangeable: ", True), ("Returning 403 when a token expired breaks automatic client token-refresh flows; returning 401 when permission is denied causes infinite login loops.", False)],
        [("2. Checking only AuthN without AuthZ ownership: ", True), ("Annotating routes with @login_required while trusting user-supplied resource IDs creates immediate BOLA/IDOR holes.", False)],
        [("3. Authorizing backend APIs using OIDC ID Tokens: ", True), ("ID Tokens carry audience=client_id, not backend resource scopes, violating OAuth token isolation.", False)],
        [("4. Trusting client-asserted identifiers header-first: ", True), ("Accepting ?user_id=5 or X-Email without validating the cryptographic bearer/session proof first.", False)],
    ])
    b.add_diagram(16, "Four costly mistakes when mixing Identification, Authentication, and Authorization")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_body([
        ("This topic sits directly adjacent to ", False),
        ("Identity Proofing (2.1)", True),
        (" (which validates the real-world human before Stage 1 ever gets a record), ", False),
        ("AAA (Authentication, Authorization, Accounting)", True),
        (" in network engineering, and ", False),
        ("Non-repudiation (1.4)", True),
        (".", False),
    ])
    b.add_table(
        [
            ["Concept", "Primary Question", "When It Executes"],
            ["Identity Proofing (2.1)", "Is there a real human behind this new account?", "Once at signup or credential recovery"],
            ["Identification (2.2)", "Which account record are you claiming?", "Start of every login or token parse"],
            ["Authentication (2.2)", "Can you cryptographically prove that claim?", "Every login / stateless request token check"],
            ["Authorization (2.2)", "May this verified actor perform action X on resource Y?", "On every API call / data access"],
            ["Accounting / Audit (9.1)", "Who did what, when, and under which policy?", "Continuously logged after every verdict"],
        ],
        [170.0, 290.0, 238.0],
    )
    b.add_diagram(17, "Complete IAM question ladder from Signup Proofing through Identification, AuthN, AuthZ, and Audit")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Design Choice", "Best For", "Strength", "Trade-Off"],
            ["Combined Session AuthN + Inline AuthZ", "Simple monolith web apps", "Single DB transaction reads user + role quickly", "Harder to extract microservices later without decoupling PDP"],
            ["OIDC ID Token + Scoped Access Token", "Modern SPA, mobile, microservices", "Clean separation between client AuthN and API AuthZ", "Slightly larger token validation & refresh plumbing"],
            ["Gateway AuthN + Service Resource AuthZ", "Distributed microservice fleets", "Edge blocks unauthenticated floods (401); services guard BOLA (403)", "Requires propagating signed sub claims safely (JWT / mTLS)"],
            ["Gateway-Only Course AuthZ (Scopes)", "Simple B2B gateways with uniform routes", "Centralized rule management without code changes", "Cannot enforce row-level 'Alice owns invoice_100' checks cleanly"],
        ],
        [165.0, 160.0, 185.0, 188.0],
    )
    b.add_diagram(18, "Trade-off spectrum: centralized Gateway AuthN vs. service-local fine-grained AuthZ")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("What is the exact difference between HTTP 401 and HTTP 403? ", True), ("401 means Authentication failed or is missing (the system doesn't reliably know who you are); 403 means Authentication succeeded, but Authorization denied the action.", False)],
        [("If an API validates a valid JWT signature cleanly, can it still be vulnerable to privilege escalation? ", True), ("Yes—signature verification only completes Authentication. Without checking object-level Authorization (e.g., order.owner_id == jwt.sub), any logged-in user can steal peers' records (BOLA/IDOR).", False)],
        [("Why shouldn't a frontend pass an OIDC ID Token as an Authorization: Bearer token to backend microservices? ", True), ("ID Tokens identify the user to the OAuth client app (aud=client_id) and lack API-specific resource scopes; Access Tokens represent explicit backend authorization.", False)],
        [("How does login mitigate user enumeration during the Identification step? ", True), ("Always hash/verify in constant time even for nonexistent emails and return an identical generic 'Invalid credentials' response.", False)],
    ])
    b.add_diagram(19, "Four classic system design interview traps around AuthN vs. AuthZ boundaries")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Can you name the three exact questions answered by Identification, Authentication, and Authorization? (Who do you claim? Prove it. What may you touch?)", False)],
        [("2. ", True), ("When should an endpoint return 401 vs. 403? (Missing/invalid proof -> 401; valid user lacking object/role permission -> 403.)", False)],
        [("3. ", True), ("Why does checking JWT expiry and signature NOT complete Authorization? (It only authenticates the subject, not resource ownership.)", False)],
        [("4. ", True), ("Which OIDC/OAuth token carries AuthN proof vs. API AuthZ permission? (ID Token = AuthN; Access Token = AuthZ.)", False)],
    ])
    b.add_diagram(20, "Four-point self-check before moving to 2.3 The authentication factors")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Resource", "Author / Body", "Core Insight Covered"],
            ["IETF RFC 6749 & RFC 9700", "IETF OAuth WG", "OAuth 2.0 Authorization Framework & Best Current Practice"],
            ["OpenID Connect Core 1.0", "OpenID Foundation", "Separating Identity/AuthN layer (ID Token) from OAuth Access Tokens"],
            ["OWASP API Security Top 10 (API1:2023)", "OWASP", "Broken Object Level Authorization (BOLA) when AuthN is mistaken for AuthZ"],
            ["RFC 9110 (HTTP Semantics)", "IETF", "Exact semantics of 401 Unauthorized (unauthenticated) vs. 403 Forbidden"],
        ],
        [190.0, 160.0, 348.0],
    )
    b.add_diagram(21, "Primary standards defining Identification, Authentication, and Authorization boundaries")

    return b


def make_diagrams():
    specs = []
    # D1
    d1 = (
        card(60, 125, 275, 185, "1. Identification", "Who do you claim?", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_person(197, 170, "#1F3B8A"))
        + card(422, 125, 275, 185, "2. Authentication", "Prove you hold key", "#ECFDF5", "#0F756E", "#0F756E", icon_key(560, 170, "#0F756E"))
        + card(785, 125, 275, 185, "3. Authorization", "What may you do?", "#FFF7ED", "#B5540A", "#B5540A", icon_shield(922, 170, "#B5540A"))
        + arrow(335, 217, 422, 217, "Claim ID", "#1F3B8A", label_dy=-16)
        + arrow(697, 217, 785, 217, "Verified", "#0F756E", label_dy=-16)
        + card(140, 415, 840, 170, "Strict Dependency Pipeline: Claim -> Prove -> Permit", "Skipping Stage 2 grants anonymous access; skipping Stage 3 leaks peers' records (BOLA)", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "Identification, Authentication, and Authorization Answer Three Separate Questions", d1))

    # D2
    d2 = (
        card(55, 145, 225, 165, "1960s: CTSS", "/etc/passwd + bits", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 145, 225, 165, "1988: Kerberos", "TGT AuthN vs Tickets", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(585, 145, 225, 165, "2000s: Cookies", "Mixed Web Sessions", "#FEF2F2", "#991B1B", "#991B1B")
        + card(850, 145, 215, 165, "2014+: OAuth/OIDC", "Split ID vs Access", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(120, 405, 880, 170, "Historical Arc: Separating Login Proof From Delegated API Authority", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Evolution From Mainframe Logins to Split OIDC/OAuth Tokens", d2))

    # D3
    d3 = (
        card(70, 145, 290, 200, "Identification", "Naming the Actor", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 145, 290, 200, "Authentication", "Authentic Proof", "#ECFDF5", "#0F756E", "#0F756E")
        + card(760, 145, 290, 200, "Authorization", "Granted Authority", "#FFF7ED", "#B5540A", "#B5540A")
        + card(120, 420, 880, 175, "HTTP Status Pitfall: 401 Unauthorized Really Means Un-AUTHENTICATED", "Use 401 for missing/bad login; use 403 Forbidden for valid user lacking permission", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d03_name.png", "Word Roots and HTTP 401 vs. 403 Status Code Trap", d3))

    # D4
    d4 = (
        card(130, 110, 860, 110, "Edge / API Gateway (HLD Focus)", "Extracts ID + Authenticates Token/mTLS -> emits Verified Principal (or 401)", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 220, 560, 265, "passes verified sub", "#1F3B8A", label_dy=0)
        + card(130, 270, 860, 110, "Application AuthZ Middleware (App Architecture Focus)", "Evaluates RBAC / ABAC / Object Ownership (or 403)", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(560, 380, 560, 425, "ALLOW only", "#0F756E", label_dy=0)
        + card(130, 430, 860, 110, "Domain Handler & Database", "Mutates or returns target record", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "System Design Placement Across Edge Gateway AuthN and Service-Level AuthZ", d4))

    # D5
    d5 = (
        card(85, 130, 440, 175, "REST & GraphQL APIs", "JWT sub + Signature + BOLA Check", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 130, 440, 175, "OAuth 2.0 + OIDC", "ID Token (AuthN) + Access (AuthZ)", "#ECFDF5", "#0F756E", "#0F756E")
        + card(85, 365, 440, 175, "AWS Cloud IAM", "ARN + SigV4 + Policy Evaluation", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 365, 440, 175, "SSH & Databases", "User + Pubkey/SCRAM + GRANT Role", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Every Private Protocol Separates Identity, Proof, and Permission", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Four Production Systems Implementing Identification, AuthN, and AuthZ", d5))

    # D6
    d6 = (
        card(75, 145, 290, 180, "Principal", "Real acting entity", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_person(220, 190, "#1F3B8A"))
        + card(415, 145, 290, 180, "Identifier", "Public label (not secret)", "#F2F5FA", "#475469", "#302E82")
        + card(755, 145, 290, 180, "Credential", "Secret or private key", "#FFF7ED", "#B5540A", "#B5540A", icon_key(900, 190, "#B5540A"))
        + card(110, 405, 420, 170, "AuthN (Proves Credential)", "Outputs verified principal", "#ECFDF5", "#0F756E", "#0F756E")
        + card(590, 405, 420, 170, "AuthZ (Evaluates Rules)", "Outputs ALLOW or DENY", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + arrow(530, 490, 590, 490)
    )
    specs.append(("d06_basics.png", "Five Core Vocabulary Words: Principal, Identifier, Credential, AuthN, AuthZ", d6))

    # D7
    d7 = (
        card(90, 130, 440, 165, "1. Untrusted ID Blocked", "Header claims never grant access", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 130, 440, 165, "2. Logged-In != Admin", "AuthN alone never passes routes", "#ECFDF5", "#0F756E", "#0F756E")
        + card(90, 355, 440, 165, "3. Clear 401 vs. 403", "Telemetry splits bad auth vs probes", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 355, 440, 165, "4. Decoupled Upgrades", "Swap passkeys without touching RBAC", "#F2F5FA", "#475469", "#302E82")
        + card(180, 570, 760, 95, "Guarantee: Stronger AuthN Automatically Protects Existing AuthZ Rules", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Four Security Properties Achieved by Decoupling Identification, AuthN, and AuthZ", d7))

    # D8
    d8 = (
        card(70, 115, 460, 425, "BEFORE: AuthN Only (No BOLA Check)", "Logged-in user steals peers' invoices", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "GET /invoices/inv_200", "Token valid -> AuthN passes!", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "Returns Bob's Invoice PDF", "Zero ownership check -> breach!", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: AuthN + Resource AuthZ", "AuthN identifies Alice; AuthZ verifies owner", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "AuthN Proves sub='u_1'", "Valid Alice JWT -> pass to AuthZ", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "inv_200.owner == u_2 != u_1", "Immediate 403 Forbidden block", "#FFFFFF", "#0F756E", "#0F756E")
        + card(150, 580, 820, 90, "Rule: Every Authenticated Endpoint Still Must Enforce Object Ownership", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Why Valid Authentication Still Requires Object-Level Authorization", d8))

    # D9
    d9 = (
        card(75, 160, 290, 195, "1. State Name", "Say 'Alice from Eng'", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_person(220, 207, "#1F3B8A"))
        + card(415, 160, 290, 195, "2. Badge + Finger", "Lobby accepts you", "#ECFDF5", "#0F756E", "#0F756E", icon_key(560, 207, "#0F756E"))
        + card(755, 160, 290, 195, "3. Vault Door Check", "Payroll rejects Eng", "#FEF2F2", "#991B1B", "#991B1B", icon_lock(900, 207, "#991B1B"))
        + arrow(365, 257, 415, 257) + arrow(705, 257, 755, 257)
        + card(100, 435, 920, 155, "Where the Analogy Breaks: Stateless APIs Re-Verify on Every Single Request", "No lobby guard remembers you walked in earlier—each call must verify proof + permission", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Secured Office Building Analogy: Name (ID), Lobby Badge (AuthN), and Vault Door (AuthZ)", d9))

    # D10
    d10 = (
        card(75, 140, 220, 185, "1. Resolver", "Normalize & lookup", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(330, 140, 220, 185, "2. AuthN Verifier", "Verify secret/key", "#ECFDF5", "#0F756E", "#0F756E")
        + card(585, 140, 220, 185, "3. AuthZ PDP", "Check owner/role", "#FFF7ED", "#B5540A", "#B5540A")
        + card(840, 140, 215, 185, "4. Audit Logger", "Emit 401/403 trace", "#F2F5FA", "#475469", "#302E82")
        + arrow(295, 232, 330, 232) + arrow(550, 232, 585, 232) + arrow(805, 232, 840, 232)
        + card(150, 415, 820, 165, "Strict Separation of Duties Across All Four Modules", "AuthN never reads invoice permissions; AuthZ never inspects raw passwords", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d10_parts.png", "Four Decoupled Software Components Inside the Access Pipeline", d10))

    # D11
    d11 = (
        card(70, 110, 185, 80, "Client", "Claim + Proof", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "Resolver + AuthN", "Stage 1 & 2", "#ECFDF5", "#0F756E", "#0F756E")
        + card(600, 110, 185, 80, "AuthZ Guard", "Stage 3", "#FFF7ED", "#B5540A", "#B5540A")
        + card(865, 110, 185, 80, "Controller / DB", "Resource Data", "#F2F5FA", "#475469", "#302E82")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(162, 240, 427, 240, "1. GET /invoices/inv_200 + Credentials", "#1F3B8A", label_dy=-14)
        + arrow(427, 320, 162, 320, "2a. Bad/Missing Proof -> 401 Unauthorized", "#991B1B", dashed=True, label_dy=-14)
        + arrow(427, 405, 692, 405, "2b. VerifiedPrincipal(sub='u_1')", "#0F756E", label_dy=-14)
        + arrow(692, 490, 162, 490, "3a. Peer Invoice -> 403 Forbidden", "#B5540A", dashed=True, label_dy=-14)
        + arrow(692, 575, 957, 575, "3b. Owner Match -> Execute Handler", "#302E82", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step Sequence Separating 401 AuthN Rejection From 403 AuthZ Denial", d11))

    # D12
    d12 = (
        card(80, 145, 290, 200, "Envoy / API Gateway", "JWT Sig + Exp Check (401)", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 145, 290, 200, "Spring / FastAPI", "SecurityContext -> Handler", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 145, 290, 200, "OPA / App Guard", "Resource Ownership (403)", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(370, 245, 415, 245) + arrow(705, 245, 750, 245)
        + card(140, 425, 840, 160, "Framework Pattern: FilterChain AuthN Runs Before Method AuthZ Guards", "", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "How Real Gateways and Web Frameworks Wire AuthN Before AuthZ", d12))

    # D13
    d13 = (
        card(75, 145, 285, 165, "identify(email)", "Lookup canonical user", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(417, 145, 285, 165, "authenticate(tok)", "hmac.compare_digest", "#ECFDF5", "#0F756E", "#0F756E")
        + card(760, 145, 285, 165, "authorize(inv_id)", "owner == auth_user_id", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(360, 227, 417, 227) + arrow(702, 227, 760, 227)
        + card(140, 395, 840, 175, "Constant-Time Check Stops Timing Attacks; Ownership Check Stops BOLA", "authenticate('u_1') passes -> authorize('inv_200') fails cleanly with 403", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d13_code.png", "Code Pipeline Mapping identify(), authenticate(), and authorize_invoice_read()", d13))

    # D14
    d14 = (
        card(90, 140, 440, 160, "Unknown Email OR Bad Token", "Always return identical 401", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 140, 440, 160, "Valid User + Peer Invoice", "Always return 403 Forbidden", "#FFF7ED", "#B5540A", "#B5540A")
        + card(90, 360, 440, 160, "X-User-Id Without Proof", "Reject 401 before AuthZ", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 360, 440, 160, "PDP Outage / Timeout", "Fail-Closed DENY (never allow)", "#F2F5FA", "#475469", "#302E82")
        + card(180, 575, 760, 90, "Verification Rule: Test Both Unauthenticated 401 and Cross-Tenant 403", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d14_testing.png", "Negative Testing Matrix Covering Enumeration, BOLA, and Fail-Closed Policy", d14))

    # D15
    d15 = (
        card(90, 145, 420, 240, "OIDC ID Token (AuthN Receipt)", "Aud=Frontend Client | 'Who logged in?'", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(610, 145, 420, 240, "OAuth Access Token (AuthZ)", "Aud=Backend API | Scopes + Constraints", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(510, 265, 610, 265, "never swap!", "#991B1B", label_dy=-16)
        + card(110, 450, 900, 150, "Rule: Never Pass OIDC ID Tokens as Backend API Bearer Authorizations", "ID Tokens authenticate the UI; Access Tokens authorize downstream resource servers", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Advanced Separation: Why OIDC ID Tokens Stay on Frontend While Access Tokens Hit APIs", d15))

    # D16
    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Swapping 401/403", "Breaks token refresh & triggers loops", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: @login_required Only", "Leaves wide-open BOLA/IDOR holes", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: ID Token on API", "Wrong audience + zero API scopes", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: Trusting Headers", "Spoofed X-Email bypasses AuthN", "#FEF2F2", "#991B1B", "#991B1B")
        + card(200, 565, 720, 90, "Golden Rule: Verify Proof First, Then Enforce Object-Level Policy", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Common Developer Mistakes When Confusing Identification, AuthN, and AuthZ", d16))

    # D17
    d17 = (
        card(85, 135, 220, 185, "Proofing (2.1)", "Real human once", "#F2F5FA", "#475469", "#302E82")
        + card(335, 135, 220, 185, "Identify (2.2)", "Claim account ID", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(585, 135, 220, 185, "AuthN (2.2)", "Prove credential", "#ECFDF5", "#0F756E", "#0F756E")
        + card(835, 135, 220, 185, "AuthZ (2.2)", "Enforce policy", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(305, 227, 335, 227) + arrow(555, 227, 585, 227) + arrow(805, 227, 835, 227)
        + card(180, 415, 760, 155, "Continuous Accounting / Audit Logging (9.1)", "Records both WHO authenticated (401/200) and WHY AuthZ allowed/denied (403/200)", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d17_relatives.png", "How Identity Proofing, Identification, AuthN, AuthZ, and Audit Chain Together", d17))

    # D18
    d18 = (
        card(75, 145, 300, 360, "Gateway AuthN", "Blocks floods early; 1-hop verify", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 145, 300, 360, "Resource AuthZ", "Stops BOLA/IDOR; checks DB owner", "#ECFDF5", "#0F756E", "#0F756E")
        + card(745, 145, 300, 360, "Centralized PDP", "Shared policy; extra hop latency", "#FFF7ED", "#B5540A", "#B5540A")
        + card(150, 560, 820, 95, "Hybrid Sweet Spot: Verify AuthN at Edge, Check Ownership Near Data", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Architectural Trade-Offs Between Edge Verification and Data-Local Authorization", d18))

    # D19
    d19 = (
        card(80, 150, 440, 180, "Q1: 401 vs. 403?", "Unauthenticated vs Forbidden", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 150, 440, 180, "Q2: Valid JWT -> Breach?", "Missing object-level AuthZ (BOLA)", "#FEF2F2", "#991B1B", "#991B1B")
        + card(80, 390, 440, 180, "Q3: ID Token on API?", "Wrong token! Use Access Token", "#ECFDF5", "#0F756E", "#0F756E")
        + card(600, 390, 440, 180, "Q4: Enumeration Guard?", "Constant-time generic 401", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d19_interview.png", "Four Core Interview Questions Testing AuthN vs. AuthZ Clarity", d19))

    # D20
    d20 = (
        card(100, 130, 920, 110, "1. Can I state the exact question for ID, AuthN, and AuthZ?", "Claim who | Prove key | Permitted?", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. Do I distinguish HTTP 401 from HTTP 403 cleanly?", "Bad/missing login vs denied permission", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 410, 920, 110, "3. Do I enforce resource ownership even on authenticated routes?", "Stop BOLA/IDOR after JWT verify", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 550, 920, 110, "4. Do I keep OIDC ID Tokens off backend API authorization headers?", "Access Token only on backend APIs", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.3 The Authentication Factors", d20))

    # D21
    d21 = (
        card(80, 160, 290, 220, "RFC 6749 & 9700", "OAuth 2.0 AuthZ Standard", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "OIDC Core 1.0", "Identity / AuthN Layer", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 160, 290, 220, "OWASP API Top 10", "BOLA & AuthN Flaws", "#FFF7ED", "#B5540A", "#B5540A")
        + card(160, 450, 800, 130, "Authoritative Specs Grounding Identification, AuthN, and AuthZ", "IETF OAuth + OpenID Connect + OWASP API Security", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative Specifications Defining Identification, Authentication, and Authorization", d21))

    return [(f, t, b) for f, t, b in specs]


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
