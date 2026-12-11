import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.10"
HEADING_TITLE = "2.10 Mutual TLS (mTLS)"
SLUG = "2_10"
CAT_TABLE_IDX = 1
CAT_ROW_IDX = 10


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from IETF RFC 8446 (TLS 1.3 Mutual Authentication), IETF RFC 8705 (OAuth 2.0 Mutual-TLS Client Authentication & Certificate-Bound Access Tokens), RFC 5280 (X.509 PKI Profiles), and CNCF SPIFFE / Istio Zero-Trust Mesh Documentation.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Standard one-way TLS (regular HTTPS) only authenticates the server to the browser: your browser verifies Amazon's X.509 certificate, while Amazon has no cryptographic proof who you are at the transport layer. ", False),
        ("Mutual TLS (mTLS)", True),
        (" makes certificate authentication bidirectional inside the TLS 1.3 handshake: ", False),
        ("the client verifies the server's X.509 certificate AND the server verifies the client's X.509 certificate", True),
        (" before a single HTTP byte or gRPC frame ever flows.", False),
    ])
    b.add_body([
        ("Each party signs the TLS handshake transcript using its own private key and transmits its certificate chain (often carrying a ", False),
        ("SAN DNS name", True),
        (" or a ", False),
        ("SAN URI like spiffe://prod.cluster.local/ns/payments/sa/checkout", True),
        (") signed by a mutually trusted Certificate Authority (CA). ", False),
        ("That is, mTLS simultaneously establishes encrypted privacy, tamper-proof transport integrity, and strong asymmetric peer identity.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" inside modern Kubernetes microservice meshes, Open Banking APIs (FAPI 2.0), and Zero-Trust networks, attackers who breach one minor blog pod can spoof internal HTTP requests unless every service-to-service socket requires cryptographic client mTLS certificates.", False),
    ])
    b.add_diagram(1, "One-way TLS (server verified only) vs. Mutual TLS (both client and server verify X.509 certs)")
    b.add_callout("Key idea:", "mTLS proves transport identity in both directions via X.509 certificates before application bytes travel—defeating network spoofing and turning stolen bearer tokens useless without the matching private key.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" client certificate authentication was actually built into SSL 3.0 (1996) and TLS 1.0 (RFC 2246, 1999) from day one, yet early enterprise PKI tooling made issuing and rotating millions of certificates painfully manual.", False),
    ])
    b.add_body([
        ("What revived it:", True),
        (" automated PKI engines (Netflix Metatron, HashiCorp Vault PKI, SPIFFE/SPIRE, and Envoy/Istio/Linkerd service meshes) shrunk certificate lifetimes from ", False),
        ("2 years down to 1–24 hours with zero human effort", True),
        (", making mTLS standard across Cloud-Native Zero-Trust and Open Banking (RFC 8705, 2020).", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Operational Impact"],
            ["1996–1999", "SSL 3.0 / TLS 1.0 Client Cert Spec", "Defined CertificateRequest + CertificateVerify in TLS handshake"],
            ["2008", "IETF RFC 5280 (X.509 PKI Profile)", "Standardized SAN extensions, KeyUsage (`clientAuth`), and CRL/OCSP"],
            ["2017–2020", "SPIFFE / Envoy / Istio Service Mesh", "Automated 24-hour pod mTLS rotation—zero manual OpenSSL scripts!"],
            ["2018–2020", "TLS 1.3 (RFC 8446) & RFC 8705", "Encrypted client certs inside TLS 1.3 + bound OAuth tokens to mTLS certs"],
        ],
        [115.0, 225.0, 358.0],
    )
    b.add_diagram(2, "Evolution of mTLS from painful manual SSL 3.0 certs to auto-rotated 24h SPIFFE & TLS 1.3 meshes")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" 'Mutual' literally means ", False),
        ("two-way / reciprocal", True),
        (": instead of only the server holding a TLS certificate, BOTH endpoints prove cryptographic identity during the exact same TLS handshake.", False),
    ])
    b.add_table(
        [
            ["Term", "Why This Word", "Technical Meaning"],
            ["Mutual", "Symmetric two-way verification", "Server sends Certificate; Client ALSO sends Certificate + CertificateVerify"],
            ["TLS (1.3)", "Transport Layer Security (below HTTP/gRPC)", "Encrypts channel & authenticates peers cleanly before Layer 7 runs"],
            ["Client Cert & SAN", "Subject Alternative Name identity payload", "Carries DNS (`api.partner.com`) or SPIFFE URI (`spiffe://...`)—not CN!"],
            ["EKU (`clientAuth`)", "Extended Key Usage OID `1.3.6.1.5.5.7.3.2`", "Prevents someone misusing a web server leaf cert as a client identity cert"],
        ],
        [155.0, 235.0, 308.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant is ", False),
        ("'mutual possession proof at the transport layer'", True),
        (". Never confuse ", False),
        ("TLS termination trusting an unsigned proxy header", True),
        (" with true end-to-end mTLS.", False),
    ])
    b.add_callout("Caution:", "Checking ONLY whether the client certificate was signed by your CA ('any valid cert under our Root CA') fails horizontal isolation! You MUST also inspect the leaf certificate's SAN identity (e.g., matching 'payments-api' vs. 'metrics-scraper')!")
    b.add_diagram(3, "Anatomy of mutual verification: CA chain check PLUS exact SAN peer identity verification")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("mTLS lives primarily at ", False),
        ("High-Level Network & Workload Security Architecture", True),
        (" (service meshes, API Gateway ingress for B2B partners, and Zero-Trust internal RPCs), paired with ", False),
        ("Infrastructure PKI Automation", True),
        (" (SPIRE / cert-manager / Vault PKI) issuing short-lived keys cleanly.", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Relevance Here", "Engineering Responsibility"],
            ["1. Requirements", "Compliance & Zero Trust", "Meet FAPI Open Banking, PCI-DSS encryption-in-transit, and Zero-Trust pod identity"],
            ["2. High-Level Design (Focus)", "Primary Level", "Place Private CA / SPIRE + Envoy sidecars or mTLS API Gateways + TLS termination boundary"],
            ["3. Application Architecture", "Identity Extraction", "Extract verified SAN URI + cert SHA-256 thumbprint (`cnf.x5t#S256`) cleanly for PDP"],
            ["4. Low-Level Design", "TLS Config & Pinning", "Enforce TLS 1.3, EKU `clientAuth`, SAN whitelist, CRL/short-TTL rotation, zero `CN` fallback"],
        ],
        [185.0, 145.0, 368.0],
    )
    b.add_diagram(4, "System design placement bridging Private CA PKI, Envoy sidecars, and L7 PEP SAN extraction")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_table(
        [
            ["Scenario", "mTLS Pattern", "Why mTLS Excels (or Fails)"],
            ["Kubernetes Service Mesh", "Envoy / Istio / Linkerd automatic 24h SPIFFE mTLS", "Zero app code changes; rotates keys continuously cleanly"],
            ["B2B Open Banking / Webhooks", "RFC 8705 mTLS Gateway + x5t#S256-bound OAuth Tokens", "Stolen partner bearer JWT fails completely without partner private key!"],
            ["Zero-Trust Device -> VPN/Proxy", "MDM hardware-TPM client cert (`BeyondCorp`)", "Allows access only from IT-enrolled company laptops"],
            ["Public Consumer Browsers (NOT Here)", "Use Passkeys (2.7) & Cookies (3.1) instead!", "Consumer OS browser client-cert pickers are notoriously terrible UX"],
        ],
        [180.0, 265.0, 253.0],
    )
    b.add_diagram(5, "Four environments where mTLS shines (K8s Mesh, Open Banking, Corporate MDM) vs. public consumers")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_table(
        [
            ["Term", "Plain Definition", "Mandatory Standard Rule"],
            ["Root CA vs. Intermediate CA", "Offline trust anchor vs. online leaf-cert issuer", "Keep Root CA air-gapped; Intermediate signs 24h leaf certs cleanly"],
            ["SAN (Subject Alternative Name)", "Typed extension holding DNS names or SPIFFE URIs", "Always check SAN (`RFC 5280`)—deprecated `CN` must NEVER be trusted alone!"],
            ["CertificateVerify Message", "Signature over full TLS handshake using client's private key", "Proves the caller physically holds the private key right now"],
            ["x5t#S256 Binding (RFC 8705)", "Base64url SHA-256 thumbprint of client cert inside OAuth JWT", "Ensures stolen access tokens are useless outside that exact mTLS socket"],
            ["Strict vs. Permissive Mode", "Reject non-mTLS immediately vs. allow plaintext during rollout", "Only use Permissive briefly during mesh migration; lock STRICT afterward!"],
        ],
        [170.0, 265.0, 263.0],
    )
    b.add_diagram(6, "Five essential mTLS concepts: Offline Root, SAN URIs, CertificateVerify, x5t#S256, and STRICT mode")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("Wait—what does mTLS give you BEYOND ordinary HTTPS, and what does it ", False),
        ("still NOT solve alone", True),
        ("?", False),
    ])
    b.add_table(
        [
            ["Security Question", "Plain HTTPS (1-Way TLS)", "Mutual TLS (mTLS)", "Still Needed Above TLS (Layer 7)?"],
            ["Is traffic encrypted?", "Yes", "Yes (TLS 1.3 AES-GCM / ChaCha20)", "No (handled in TLS)"],
            ["Who is the server?", "Yes (Server Cert + DNS SAN)", "Yes", "No (handled in TLS)"],
            ["Who is the client?", "Anonymous / Untrusted!", "YES (Client Cert + SAN + CertificateVerify)", "Authorization: MAY client X call /delete?"],
            ["Can a stolen JWT replay?", "YES (Bearer token works anywhere)", "NO if bound via RFC 8705 x5t#S256!", "Short TTL + PDP policy eval"],
        ],
        [155.0, 145.0, 210.0, 188.0],
    )
    b.add_diagram(7, "Comparison: One-Way HTTPS vs. mTLS Peer Identity vs. Layer-7 Authorization Policies")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("Inside a typical corporate VPC network, ", False),
        ("'perimeter-only TLS'", True),
        (" leaves internal HTTP microservices naked to lateral movement: once an attacker exploits a minor SSRF bug on a marketing blog pod, they scan internal Kubernetes ClusterIPs and fire raw HTTP requests to ", False),
        ("http://ledger-svc/transfer", True),
        ("—or replay a scraped static OAuth bearer token from another node.", False),
    ])
    b.add_body([
        ("Enabling ", False),
        ("Strict mTLS (with SPIFFE SAN verification + RFC 8705 JWT Proof-of-Possession)", True),
        (" closes both holes completely: the ledger service rejects any TCP socket lacking a valid private-key handshake signed by the cluster CA, AND confirms the leaf certificate SAN equals ", False),
        ("spiffe://prod/ns/pay/sa/checkout", True),
        (" (never ", False),
        ("marketing-blog", True),
        (") before parsing a single HTTP JSON field.", False),
    ])
    b.add_diagram(8, "Before vs. After: how strict mTLS stops SSRF lateral movement and stolen-JWT replay inside VPCs")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of ", False),
        ("diplomatic couriers meeting in an encrypted armored room", True),
        (". Standard one-way HTTPS is walking up to a bank teller window: you check the bank sign on the building, then hand cash through the slot while anyone wearing a ski mask could stand on the sidewalk side. ", False),
        ("mTLS", True),
        (" locks BOTH the bank's diplomatic seal AND requires the courier to present their own embassy-signed passport (", False),
        ("Client Certificate", True),
        (") and sign a challenge phrase in ink (", False),
        ("CertificateVerify", True),
        (") before the vault slot even opens—and checks their exact name tag (", False),
        ("SAN allowlist", True),
        (") rather than trusting anyone holding any passport from that country.", False),
    ])
    b.add_diagram(9, "Diplomatic courier analogy explaining bidirectional certificate trust and exact SAN identity checks")
    b.add_callout("Where the analogy breaks:", "Physical CDN / Load Balancers (like AWS ALB or Cloudflare) often terminate mTLS at the edge and talk plain HTTP or re-sign headers downstream—so NEVER blindly trust client headers downstream unless an authenticated edge-to-app TLS link or signed header guarantees provenance.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Component", "Role in mTLS Architecture", "Critical Configuration Rule"],
            ["1. Private CA / SPIRE Authority", "Issues short-lived leaf certificates (1h–24h TTL)", "Keep Root CA offline; Intermediate signs short-lived SVIDs"],
            ["2. TLS 1.3 Handshake Engine", "Requests client Certificate (`CertificateRequest`) + checks `CertificateVerify`", "TLS 1.3 encrypts client certs cleanly over wire (unlike TLS 1.2!)"],
            ["3. Trust Store (`ClientCAs`)", "Holds ONLY the exact CA certs authorized to issue client identities", "NEVER load public browser root CAs (~150 public CAs) into ClientCAs!"],
            ["4. SAN & EKU Verifier", "Asserts EKU == `clientAuth` AND SAN matches authorized caller list", "Reject leaf certs signed by your CA if SAN belongs to wrong service"],
            ["5. x5t#S256 Token Binder", "Binds HTTP `Authorization: Bearer` JWT to active TLS client cert hash", "RFC 8705 stops stolen bearer token replay outside bound socket"],
        ],
        [180.0, 265.0, 253.0],
    )
    b.add_diagram(10, "Five architecture parts from Offline Root CA through TLS 1.3 Handshake to SAN & x5t#S256 Checks")

    b.add_h3("1. Private Trust Anchor (`ClientCAs`) Isolation")
    b.add_body([
        ("A classic disaster is configuring ", False),
        ("VerifyClientCertIfGiven", True),
        (" with the OS default trust store! If you accidentally trust DigiCert/Let's Encrypt inside ", False),
        ("ClientCAs", True),
        (", ", False),
        ("anyone in the world who owns a $0 domain certificate can authenticate as a valid client", True),
        (" unless strict SAN filtering catches it. Always scope ", False),
        ("ClientCAs", True),
        (" strictly to your private internal/partner CA!", False),
    ])
    b.add_h3("2. TLS 1.3 Client Privacy (`CertificateVerify`)")
    b.add_body([
        ("Unlike TLS 1.2 (which sent client certificates in cleartext during the handshake, leaking pod/org names to passive observers), ", False),
        ("TLS 1.3 encrypts BOTH the client certificate and `CertificateVerify` signature", True),
        (".", False),
    ])
    b.add_h3("3. SAN Identity Authorization (PEP)")
    b.add_body([
        ("Once TLS validates the cryptographic chain, your Policy Enforcement Point checks the extracted SAN URI/DNS (for example ", False),
        ("spiffe://prod/ns/pay/sa/checkout", True),
        (") against allowed callers before forwarding the call.", False),
    ])
    b.add_h3("4. Short-Lived Certificates vs. CRL/OCSP")
    b.add_body([
        ("Revoking certificates reliably across 10,000 pods via CRLs/OCSP is notoriously fragile under partitions. Minting ", False),
        ("1–24 hour short-lived mTLS certs", True),
        (" via SPIRE/Envoy sidesteps revocation lag cleanly because compromised pods simply lose rotation rights automatically.", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. Workload / Partner Enrollment: ", True), ("SPIRE Agent / Vault PKI attests caller identity and rotates a 4-hour X.509 leaf keypair locally in memory.", False)],
        [("2. TLS 1.3 ClientHello + Server Certificate: ", True), ("Client verifies server cert against Server CA; server replies with EncryptedExtensions + CertificateRequest.", False)],
        [("3. Reciprocal Client Proof: ", True), ("Client transmits its encrypted Leaf Cert + CertificateVerify signature over full handshake transcript hash.", False)],
        [("4. Server Chain + SAN + EKU Verify: ", True), ("Server validates chain strictly against Private ClientCA, confirms clientAuth EKU, expiry, and extracts SAN URI.", False)],
        [("5. Layer-7 Policy & x5t#S256 Check: ", True), ("PEP verifies caller SAN is on endpoint ACL (and matches JWT cnf.x5t#S256 thumbprint if OAuth-bound) -> executes RPC.", False)],
    ])
    b.add_diagram(11, "Five-step TLS 1.3 mutual authentication ceremony and Layer-7 SAN + x5t#S256 verification")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("In production, teams rarely configure raw OpenSSL calls per app handler: ", False),
        ("Envoy / Istio / Linkerd", True),
        (" sidecars terminate mTLS transparently on localhost loopback and inject a sanitized header (such as Envoy's ", False),
        ("x-forwarded-client-cert", True),
        (" stripped strictly from untrusted external ingress!), while API Gateways (Kong, AWS API Gateway, Nginx Plus) terminate B2B RFC 8705 mTLS at the perimeter.", False),
    ])
    b.add_diagram(12, "How Istio/Envoy sidecars and Nginx/AWS mTLS Gateways strip external headers cleanly")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_code([
        "import hashlib, hmac, time",
        "",
        "TRUSTED_CLIENT_CA = 'ca_prod_internal_v1'",
        "ALLOWED_CALLERS = {'/ledger/transfer': {'spiffe://prod/ns/pay/sa/checkout'}}",
        "",
        "def verify_mtls_peer(peer_cert: dict, route: str, jwt_x5t_s256: str | None = None,",
        "                     now: int | None = None) -> str:",
        "    ts = int(now or time.time())",
        "    if peer_cert.get('issuer_ca') != TRUSTED_CLIENT_CA:",
        "        raise PermissionError('untrusted client CA (public/unknown CA rejected)')",
        "    if 'clientAuth' not in peer_cert.get('eku', []):",
        "        raise PermissionError('missing clientAuth EKU')",
        "    if not (peer_cert['not_before'] <= ts <= peer_cert['not_after']):",
        "        raise PermissionError('client certificate expired or not yet valid')",
        "    if not peer_cert.get('handshake_sig_valid'):",
        "        raise PermissionError('CertificateVerify proof failed')",
        "    san = peer_cert.get('san_uri', '')",
        "    if san not in ALLOWED_CALLERS.get(route, set()):",
        "        raise PermissionError(f'valid cert SAN {san!r} not authorized for {route}')",
        "    if jwt_x5t_s256 is not None:",
        "        actual = hashlib.sha256(peer_cert['der_bytes']).hexdigest()",
        "        if not hmac.compare_digest(actual, jwt_x5t_s256):",
        "            raise PermissionError('RFC 8705 x5t#S256 token-certificate mismatch')",
        "    return san",
    ])
    b.add_diagram(13, "Code pipeline enforcing Private CA isolation, clientAuth EKU, SAN whitelist, and x5t#S256 match")
    b.add_table(
        [
            ["Line(s)", "Construct", "mTLS Invariant Enforced"],
            ["9-10", "issuer_ca != TRUSTED_CLIENT_CA", "Blocks certificates signed by unrelated/public CAs"],
            ["11-12", "'clientAuth' not in eku", "Stops rogue certs without explicit client-auth Extended Key Usage"],
            ["13-16", "expiry + handshake_sig_valid", "Confirms fresh validity and private key CertificateVerify signature"],
            ["17-19", "if san not in ALLOWED_CALLERS[route]", "Prevents any unrelated internal pod from calling sensitive endpoints"],
            ["20-23", "hmac.compare_digest(actual, jwt_x5t_s256)", "Enforces RFC 8705 mTLS-bound OAuth proof-of-possession"],
        ],
        [100.0, 260.0, 338.0],
    )
    b.add_body([
        ("Using it:", True),
        (" an internal pod presenting a valid cert for ", False),
        ("spiffe://prod/ns/web/sa/blog", True),
        (" passes TLS CA validation yet fails line 18 immediately when trying to call ", False),
        ("/ledger/transfer", True),
        ("!", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_table(
        [
            ["Failure / Misconfiguration", "Fail-Closed Rule", "Unit Test Assertion"],
            ["Valid cert from unrelated pod (`blog`)", "Deny HTTP 403 / PermissionError cleanly", "san='spiffe://.../blog' -> PermissionError('not authorized')"],
            ["Leaf cert missing `clientAuth` EKU", "Reject TLS handshake / verifier check", "eku=['serverAuth'] -> PermissionError('missing clientAuth')"],
            ["Stolen JWT replayed on DIFFERENT mTLS cert", "Block via RFC 8705 thumbprint mismatch", "jwt_x5t_s256 != sha256(der) -> PermissionError('mismatch')"],
            ["External client sends fake XFCC header", "Edge MUST strip x-forwarded-client-cert on untrusted ingress!", "Ingress middleware overwrites/strips client-supplied XFCC"],
        ],
        [185.0, 250.0, 263.0],
    )
    b.add_code([
        "def test_mtls_san_and_rfc8705_binding():",
        "    now = 1_700_000_000",
        "    cert = {'issuer_ca': 'ca_prod_internal_v1', 'eku': ['clientAuth'], 'not_before': now - 60,",
        "            'not_after': now + 3600, 'handshake_sig_valid': True,",
        "            'san_uri': 'spiffe://prod/ns/pay/sa/checkout', 'der_bytes': b'certA'}",
        "    good_x5t = hashlib.sha256(b'certA').hexdigest()",
        "    assert verify_mtls_peer(cert, '/ledger/transfer', good_x5t, now) == cert['san_uri']",
        "    for bad_route, bad_x5t in [('/ledger/transfer', 'wrong_hash'), ('/admin/nuke', good_x5t)]:",
        "        try:",
        "            verify_mtls_peer(cert, bad_route, bad_x5t, now); assert False",
        "        except PermissionError:",
        "            pass",
    ])
    b.add_diagram(14, "Automated tests confirming SAN route ACLs, clientAuth EKU, and RFC 8705 thumbprint binding")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Watch two subtle production traps when rolling out mTLS at scale: ", False),
        ("Header Spoofing Across Proxies (`X-Forwarded-Client-Cert` / XFCC)", True),
        (" and ", False),
        ("TLS 1.3 Post-Handshake Auth / Connection Pooling", True),
        (". If your load balancer or Envoy ingress forgets to strip/sanitize incoming ", False),
        ("XFCC", True),
        (" headers from untrusted internet callers, any external attacker can forge ", False),
        ("X-Forwarded-Client-Cert: URI=spiffe://.../admin", True),
        (" directly over HTTP!", False),
    ])
    b.add_body([
        ("Second, remember connection pooling: HTTP/2 & gRPC keep one persistent mTLS TCP socket open for hours—if an OAuth mTLS partner rotates certificates mid-flight or revokes a client, ensure pool idle timeouts or ", False),
        ("Cert Expiry Triggers Connection Draining", True),
        (" so expired credentials don't ride stale keep-alive sockets forever.", False),
    ])
    b.add_diagram(15, "Deep traps: untrusted XFCC ingress stripping and HTTP/2 keep-alive socket draining on cert rotation")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Using the OS default public Root CA bundle for client cert checks: ", True), ("Lets any third-party domain owner pass your CA check if SAN authorization is forgotten!", False)],
        [("2. Trusting `RequireAnyClientCert` without inspecting SAN URI/DNS: ", True), ("Means ANY minor internal cron pod can call core billing/payout APIs.", False)],
        [("3. Reading `X-Forwarded-Client-Cert` downstream without edge sanitization: ", True), ("External spoofing trivially impersonates arbitrary internal SPIFFE identities.", False)],
        [("4. Issuing 5-year static client certs manually with bash OpenSSL scripts: ", True), ("Causes sudden weekend outages when forgotten certs expire simultaneously.", False)],
    ])
    b.add_diagram(16, "Four widespread mTLS rollout mistakes spanning trust stores, SAN omission, and XFCC spoofing")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_table(
        [
            ["Related Concept", "How It Connects to Mutual TLS"],
            ["Workload IAM & SPIFFE/SPIRE (1.3 / 6.6)", "Issues short-lived X.509 SVIDs that mTLS verifies cleanly per pod"],
            ["Passkeys / WebAuthn (2.7)", "Asymmetric key login for humans; mTLS solves asymmetric peer auth for M2M & VPNs"],
            ["DPoP & mTLS-Bound Tokens (3.9)", "Binds OAuth Access Tokens cryptographically to mTLS client certificates (RFC 8705)"],
            ["Service Mesh Authorization (8.4)", "Layer-7 Istio AuthorizationPolicies reading verified mTLS SAN principals"],
        ],
        [210.0, 488.0],
    )
    b.add_diagram(17, "How mTLS connects to SPIFFE SVIDs, Passkeys, RFC 8705 Bound Tokens, and Service Mesh Policies")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Approach", "Best For", "Strength", "Trade-Off"],
            ["Service Mesh Automated mTLS (Istio/Linkerd)", "Kubernetes & microservices", "24h zero-touch cert rotation + encrypted pod network", "Adds ~1–2ms sidecar proxy hop + mesh ops RAM"],
            ["mTLS Gateway + RFC 8705 Bound Tokens", "Open Banking, fintech B2B APIs, partners", "Stolen partner JWTs fail without partner private key", "Partner key rotation coordination & CRL/OCSP handling"],
            ["1-Way TLS + HMAC / Signed JWT Only", "Public browsers & simple low-cost APIs", "Zero client PKI lifecycle required", "Bearer tokens work from anywhere if leaked (no transport PoP)"],
            ["Manual Static Self-Signed Certs", "Small quick prototypes only", "Zero extra infra software", "Brittle manual expiry outages & difficult emergency revocation"],
        ],
        [185.0, 165.0, 175.0, 173.0],
    )
    b.add_diagram(18, "Trade-offs comparing automated Service Mesh mTLS, B2B RFC 8705, and 1-Way Bearer Tokens")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("What is the difference between standard HTTPS and mTLS during the handshake? ", True), ("In standard TLS only the server sends its certificate and proves private-key possession; in mTLS the server sends CertificateRequest and the client also sends its Certificate + CertificateVerify signature.", False)],
        [("Why is checking only 'valid signature from my Root CA' dangerous in microservice mTLS? ", True), ("If your Root CA signs certs for 100 services, passing CA verification alone means a blog pod can call your payment ledger unless you ALSO verify the leaf certificate's SAN URI/DNS.", False)],
        [("How does RFC 8705 (`x5t#S256`) stop stolen OAuth Access Token replays? ", True), ("The Authorization Server embeds the SHA-256 thumbprint of the client's certificate inside the JWT `cnf` claim; the API checks that active TLS client cert matches `cnf` on every call.", False)],
        [("Why do modern Kubernetes meshes use 24-hour mTLS certificates instead of year-long certs + CRLs? ", True), ("Short-lived automated certs minted by SPIRE/Istio expire rapidly on compromise without brittle global CRL/OCSP network lookups.", False)],
    ])
    b.add_diagram(19, "Four high-signal system design interview questions on mTLS handshakes, SANs, and PoP binding")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Which TLS message proves the client holds the private key matching its X.509 certificate? (CertificateVerify.)", False)],
        [("2. ", True), ("Why must a server NEVER populate ClientCAs with default OS public root CAs without SAN locks? (Anyone holding a domain cert would pass CA verify.)", False)],
        [("3. ", True), ("What extension holds verified service identity (`spiffe://...`) inside modern X.509 certs? (SAN — Subject Alternative Name.)", False)],
        [("4. ", True), ("How must edge proxies treat incoming `X-Forwarded-Client-Cert` headers from the internet? (Strip completely before mTLS handoff.)", False)],
    ])
    b.add_diagram(20, "Four-point mastery checklist completing Category 2: Authentication!")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Resource", "Author / Body", "Core Focus"],
            ["IETF RFC 8446 (TLS 1.3)", "IETF TLS WG", "Encrypted client certificates and CertificateVerify handshake proof"],
            ["IETF RFC 8705 (OAuth mTLS)", "Campbell, Bradley et al.", "mTLS client authentication and `x5t#S256` certificate-bound tokens"],
            ["IETF RFC 5280", "IETF PKIX", "X.509 certificate SAN profiles, EKU extensions, and chain validation"],
            ["CNCF SPIFFE / Istio Security", "CNCF", "Automated short-lived X.509 SVID workloads and STRICT mesh mTLS"],
        ],
        [195.0, 175.0, 328.0],
    )
    b.add_diagram(21, "Authoritative standards behind TLS 1.3 Mutual Authentication and Zero-Trust Meshes")

    return b


def make_diagrams():
    specs = []
    d1 = (
        card(90, 145, 420, 210, "1-Way HTTPS (Browser)", "Client checks Server Cert ONLY", "#F2F5FA", "#475469", "#1F3B8A")
        + card(610, 145, 420, 210, "Mutual TLS (mTLS)", "Server AND Client prove X.509 certs!", "#ECFDF5", "#0F756E", "#0F756E", icon_shield(820, 190, "#0F756E"))
        + arrow(510, 250, 610, 250, "adds client proof", "#0F756E", label_dy=-16)
        + card(130, 425, 860, 155, "Guarantee: Transport Encryption + Reciprocal Peer Identity Before Any HTTP Byte Flows", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "One-Way HTTPS vs. Bidirectional Mutual TLS (mTLS) Peer Verification", d1))

    d2 = (
        card(55, 145, 225, 165, "1996: SSL 3.0", "Early manual client certs", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 145, 225, 165, "2008: RFC 5280", "SAN & EKU PKI profiles", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(585, 145, 225, 165, "2018: Mesh / SPIFFE", "Auto 24h pod certs", "#ECFDF5", "#0F756E", "#0F756E")
        + card(850, 145, 215, 165, "2020+: RFC 8705", "TLS 1.3 + bound JWTs", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(130, 405, 860, 165, "Tipping Point: Sidecars & SPIRE Eliminated Manual Yearly Cert Outages", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Evolution From Painful Static SSL 3.0 Certs to Automated 24h Mesh mTLS", d2))

    d3 = (
        card(75, 150, 290, 195, "Mutual (Two-Way)", "Reciprocal TLS handshake", "#ECFDF5", "#0F756E", "#0F756E")
        + card(415, 150, 290, 195, "SAN URI / DNS", "Exact caller identity check", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(755, 150, 290, 195, "EKU clientAuth", "Blocks server-cert misuse", "#FFF7ED", "#B5540A", "#B5540A")
        + card(110, 420, 900, 160, "Rule: Valid CA Chain Is NEVER Enough—Always Enforce Strict SAN Caller Identity!", "", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d03_name.png", "Why Bidirectional Chain Trust Still Demands Exact SAN & EKU Inspection", d3))

    d4 = (
        card(130, 110, 860, 115, "HLD Network Architecture (Focus): Private CA / SPIRE + Envoy / B2B Gateways", "Auto-rotates 1–24h SVIDs and handles STRICT TLS termination cleanly", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 225, 560, 270)
        + card(130, 275, 860, 115, "App AuthZ Architecture: Extract SAN Principal & cnf.x5t#S256 Thumbprint", "Evaluates ACLs and verifies RFC 8705 JWT binding cleanly", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(560, 390, 560, 435)
        + card(130, 440, 860, 110, "LLD Hardening: Enforce TLS 1.3, Private ClientCAs, EKU & Strip Untrusted XFCC", "Neutralizes public CA misuse and external header injection", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "System Design Placement Across SPIRE PKI, Envoy Sidecars, and SAN Enforcement", d4))

    d5 = (
        card(85, 130, 440, 175, "Kubernetes Meshes", "Istio/Linkerd 24h SPIFFE mTLS", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 130, 440, 175, "Open Banking / Partners", "RFC 8705 mTLS + Bound JWT", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(85, 365, 440, 175, "Enterprise MDM Proxies", "Hardware TPM device cert", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 365, 440, 175, "Consumer Browsers (Skip!)", "Use Passkeys (2.7) instead", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Use mTLS for Workloads, B2B APIs & Managed Laptops—Passkeys for Consumer Humans", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Four Deployment Profiles Separating Automated Workload mTLS From Human Logins", d5))

    d6 = (
        card(85, 135, 440, 185, "Offline Root -> Inter CA", "Air-gap root; rotate short leafs", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 135, 440, 185, "SAN URI (`spiffe://...`)", "Replaces deprecated legacy CN", "#ECFDF5", "#0F756E", "#0F756E")
        + card(85, 385, 440, 185, "CertificateVerify Msg", "Handshake sig proves privkey", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 385, 440, 185, "RFC 8705 x5t#S256", "Pins bearer JWT to cert socket", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d06_basics.png", "Four Core X.509 & TLS 1.3 Primitives Behind Production mTLS", d6))

    d7 = (
        card(90, 145, 430, 315, "Plain HTTPS (1-Way)", "Encrypts channel & checks server ONLY; client anonymous or replayable bearer token", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 145, 430, 315, "Mutual TLS + x5t#S256", "Verifies BOTH peers + locks OAuth JWT strictly to active TLS client socket!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(150, 520, 820, 100, "Note: Layer-7 AuthZ Still Checks MAY caller SAN invoke /ledger/transfer!", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Security Boundary Comparison: Standard 1-Way HTTPS vs. mTLS + RFC 8705 Binding", d7))

    d8 = (
        card(70, 115, 460, 425, "BEFORE: Perimeter-Only TLS", "Internal SSRF / pod breach hits everything", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "SSRF From Blog Pod", "Calls http://ledger-svc/pay", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "Replayed Bearer JWT", "Runs anywhere on internet", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: Strict mTLS + SAN ACL", "Zero trust on every pod-to-pod socket", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "Blog SAN Denied by Ledger", "Only checkout SAN permitted!", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "RFC 8705 PoP Thumbprint", "Stolen JWT fails without privkey", "#FFFFFF", "#0F756E", "#0F756E")
        + card(160, 580, 800, 90, "Outcome: Lateral VPC Spoofing and Bearer Replay Collapse Together", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Defeating VPC SSRF Lateral Movement and Token Replay", d8))

    d9 = (
        card(75, 155, 290, 195, "Embassy Passport", "Client X.509 Cert", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 155, 290, 195, "Signed Challenge", "CertificateVerify", "#ECFDF5", "#0F756E", "#0F756E")
        + card(755, 155, 290, 195, "Name Tag Check", "SAN Allowlist Check", "#FFF7ED", "#B5540A", "#B5540A")
        + card(110, 430, 900, 155, "Where the Analogy Breaks: Edge Ingress Must Strip External XFCC Headers Before Downstream Routing", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Diplomatic Courier Analogy: Embassy Cert + Signed Challenge + Name-Tag ACL", d9))

    d10 = (
        card(75, 135, 300, 155, "SPIRE / Vault PKI", "Auto 24h leaf SVIDs", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 135, 300, 155, "TLS 1.3 Handshake", "Encrypted CertificateVerify", "#ECFDF5", "#0F756E", "#0F756E")
        + card(745, 135, 300, 155, "Private ClientCAs", "Zero OS browser root CAs!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(150, 365, 390, 155, "SAN + EKU Verifier", "Match URI & clientAuth", "#FFF7ED", "#B5540A", "#B5540A")
        + card(580, 365, 390, 155, "x5t#S256 Binder", "Pins JWT to TLS cert hash", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d10_parts.png", "Five Core Components Implementing Production Zero-Trust mTLS", d10))

    d11 = (
        card(70, 110, 185, 80, "Client Pod", "24h Leaf Key", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "SPIRE / CA", "Sign Short Cert", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 110, 185, 80, "TLS 1.3 Edge", "Chain + Verify", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "L7 PEP Guard", "SAN + x5t#S256", "#F2F5FA", "#475469", "#302E82")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(162, 240, 427, 240, "1. Fetch 24h SVID / Cert via Node Attest", "#B5540A", label_dy=-14)
        + arrow(692, 320, 162, 320, "2. TLS 1.3 Server Cert + CertificateRequest", "#0F756E", label_dy=-14)
        + arrow(162, 405, 692, 405, "3. Encrypted Client Cert + CertificateVerify", "#1F3B8A", label_dy=-14)
        + arrow(692, 495, 957, 495, "4. Check Private ClientCA + EKU -> Extract SAN", "#0F756E", label_dy=-14)
        + arrow(957, 575, 162, 575, "5. Allowlist SAN + JWT x5t#S256 Match -> 200", "#302E82", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step Sequence From Automated SVID Issuance to SAN + RFC 8705 Verification", d11))

    d12 = (
        card(90, 145, 420, 210, "Istio / Linkerd Sidecars", "Transparent 24h pod-to-pod mTLS", "#ECFDF5", "#0F756E", "#0F756E")
        + card(610, 145, 420, 210, "Kong / Nginx / AWS APIGW", "Terminates B2B mTLS + validates SANs", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(140, 430, 840, 155, "Ingress Hygiene Rule: Strip Untrusted X-Forwarded-Client-Cert Headers at Edge Boundary", "", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d12_tools.png", "Production Tooling: Kubernetes Service Meshes vs. Perimeter B2B mTLS Gateways", d12))

    d13 = (
        card(65, 145, 225, 165, "Private CA", "Reject public CAs", "#FEF2F2", "#991B1B", "#991B1B")
        + card(320, 145, 225, 165, "EKU + Window", "clientAuth + TTL", "#FFF7ED", "#B5540A", "#B5540A")
        + card(575, 145, 225, 165, "SAN ACL", "spiffe:// URI match", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(830, 145, 225, 165, "JWT x5t#S256", "RFC 8705 PoP check", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(290, 227, 320, 227) + arrow(545, 227, 575, 227) + arrow(800, 227, 830, 227)
        + card(140, 395, 840, 170, "Invariant: Unlisted Service Pod Fails Line 18 Even With Valid Cluster CA Signature!", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d13_code.png", "Code Pipeline Enforcing CA Isolation, EKU, SAN Whitelist, and RFC 8705", d13))

    d14 = (
        card(90, 140, 440, 160, "Wrong Pod SAN ('blog')", "Rejected cleanly despite valid CA", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 140, 440, 160, "Missing clientAuth EKU", "Rejected cleanly at verifier", "#FFF7ED", "#B5540A", "#B5540A")
        + card(90, 360, 440, 160, "JWT x5t#S256 Mismatch", "Blocks replayed token cleanly", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 360, 440, 160, "Trusted SAN + Matching x5t", "Transfer call authorized -> PASS", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d14_testing.png", "Automated Security Tests Validating SAN ACLs, EKU Rules, and RFC 8705 Binding", d14))

    d15 = (
        card(90, 145, 430, 220, "Edge XFCC Header Injection", "Strip untrusted client headers first!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(600, 145, 430, 220, "HTTP/2 Keep-Alive Draining", "Drain long pools on cert revoke/exp", "#FFF7ED", "#B5540A", "#B5540A")
        + card(120, 435, 880, 155, "Operational Excellence: Automated Short TTLs Beat Fragile Global CRL/OCSP Checks", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d15_deeper.png", "Deep Operations: XFCC Header Sanitization and Keep-Alive Pool Draining", d15))

    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Public Root CAs", "External domains pass ClientCA check", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: Skip SAN ACLs", "Any internal pod hits admin APIs", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: Untrusted XFCC", "Attackers spoof SPIFFE header", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: 5-Year Static Cert", "Surprise global cert expiry outage", "#FEF2F2", "#991B1B", "#991B1B")
        + card(180, 565, 760, 90, "Fix: Isolate ClientCAs, Filter SANs Strictly, Sanitize XFCC, Auto-Rotate via SPIRE", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Fatal mTLS Misconfigurations and Their Production Safeguards", d16))

    d17 = (
        card(90, 140, 440, 195, "Workload IAM / SPIFFE (1.3)", "Generates 24h X.509 SVIDs", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 195, "Passkeys / WebAuthn (2.7)", "Asymmetric auth for human users", "#ECFDF5", "#0F756E", "#0F756E")
        + card(90, 405, 440, 195, "Bound Tokens (3.9)", "RFC 8705 cert-bound OAuth", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "Service Mesh AuthZ (8.4)", "L7 Istio SAN allowlists", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d17_relatives.png", "How mTLS Bridges SPIFFE Workloads, Bound OAuth Tokens, and Service Mesh AuthZ", d17))

    d18 = (
        card(75, 145, 300, 360, "Service Mesh mTLS", "Zero app code; auto 24h rotation", "#ECFDF5", "#0F756E", "#0F756E")
        + card(410, 145, 300, 360, "B2B mTLS + RFC 8705", "Unstealable OAuth partner tokens", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(745, 145, 300, 360, "1-Way TLS + Bearer", "Zero PKI setup; token replay risk", "#FFF7ED", "#B5540A", "#B5540A")
        + card(140, 560, 840, 95, "Recommendation: Automated Mesh mTLS Internally; RFC 8705 at High-Value Partner Edges", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Architectural Trade-Offs Across Mesh mTLS, B2B RFC 8705, and Bearer Tokens", d18))

    d19 = (
        card(80, 150, 440, 180, "Q1: TLS vs. mTLS?", "Server only vs. bidirectional verify", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 150, 440, 180, "Q2: Why CA Check Isn't Enough?", "Must pin caller SAN URI/DNS too", "#FEF2F2", "#991B1B", "#991B1B")
        + card(80, 390, 440, 180, "Q3: RFC 8705 x5t#S256?", "Binds OAuth JWT to cert hash", "#ECFDF5", "#0F756E", "#0F756E")
        + card(600, 390, 440, 180, "Q4: Short Certs vs. CRL?", "24h auto-rotation beats brittle CRL", "#FFF7ED", "#B5540A", "#B5540A")
    )
    specs.append(("d19_interview.png", "Four Core Interview Angles on Mutual TLS, SAN Authorization, and PoP", d19))

    d20 = (
        card(100, 130, 920, 110, "1. Which TLS message proves client holds the private key?", "CertificateVerify signature check", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. Why isolate ClientCAs strictly from public browser root bundles?", "Prevents random domain certs passing CA", "#FEF2F2", "#991B1B", "#991B1B")
        + card(100, 410, 920, 110, "3. What field authorizes WHICH microservice invoked an endpoint?", "SAN URI/DNS (e.g., spiffe://...)", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 550, 920, 110, "4. How does RFC 8705 defeat replayed stolen OAuth Access Tokens?", "Matches JWT cnf.x5t#S256 to TLS cert", "#FFF7ED", "#B5540A", "#B5540A")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Completing Category 2: Authentication", d20))

    d21 = (
        card(80, 160, 290, 220, "RFC 8446 (TLS 1.3)", "Encrypted Client mTLS", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "RFC 8705 & 5280", "Bound OAuth & X.509 SANs", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 160, 290, 220, "CNCF SPIFFE / Istio", "Automated Mesh SVIDs", "#FFF7ED", "#B5540A", "#B5540A")
        + card(160, 450, 800, 130, "Authoritative Specifications Behind Production Mutual TLS Architectures", "TLS 1.3 + OAuth Bound Tokens + Cloud-Native SPIFFE", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative References Behind TLS 1.3 Mutual Authentication", d21))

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
