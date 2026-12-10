import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(
    0, r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
)
from doc_builder import GdocsOpBuilder

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
START_INDEX = 84112
GDOCS_BIN = (
    shutil.which("gdocs")
    or r"C:\Users\USER\.gemini\config\plugins\gdocs\skills\gdocs\scripts\gdocs.cmd"
)
SCRATCH = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
)


class NoteBuilder(GdocsOpBuilder):
    def __init__(self, start_index: int):
        super().__init__(start_index)
        self.para_styles = []   # (start_idx, level, space_above, space_below, alignment)
        self.code_ranges = []   # (start_idx, end_idx)
        self.caption_ranges = [] # (start_idx, end_idx)
        self.h1_ranges = []     # (start_idx, end_idx)

    def add_h1(self, text: str):
        s = self.cursor
        self.ops.append({"op": "heading", "text": text, "level": "1"})
        e = s + self._u16(text + "\n")
        self.h1_ranges.append((s, e - 1))
        self.para_styles.append((s, "1", 30, 14, None))
        self.cursor = e

    def add_h2(self, text: str):
        s = self.cursor
        self.ops.append({"op": "heading", "text": text, "level": "2"})
        e = s + self._u16(text + "\n")
        self.para_styles.append((s, "2", 22, 10, None))
        self.cursor = e

    def add_h3(self, text: str):
        s = self.cursor
        self.ops.append({"op": "heading", "text": text, "level": "3"})
        e = s + self._u16(text + "\n")
        self.para_styles.append((s, "3", 12, 6, None))
        self.cursor = e

    def add_body(self, segments, sb=8, sa=0):
        s = self.cursor
        self.add_para(segments)
        self.para_styles.append((s, "normal", sa, sb, None))

    def add_callout(self, label: str, body: str):
        self.add_body([(label, True), (" " + body, False)], sb=10, sa=4)

    def add_code(self, code_lines):
        # Soft line breaks (\v) inside one paragraph so zero paragraph gaps appear inside code
        joined = "\v".join(code_lines)
        s = self.cursor
        self.ops.append({"op": "append", "text": joined})
        e = s + self._u16(joined + "\n")
        self.code_ranges.append((s, e - 1))
        self.para_styles.append((s, "normal", 4, 10, None))
        self.cursor = e

    def add_diagram(self, num: int, caption: str):
        img_s = self.cursor
        tag = f"[[IMG_{num:02d}]]"
        self.ops.append({"op": "append", "text": tag})
        self.para_styles.append((img_s, "normal", 6, 2, "center"))
        self.cursor += self._u16(tag + "\n")

        cap_s = self.cursor
        cap_txt = f"Diagram {num}: {caption}"
        self.ops.append({"op": "append", "text": cap_txt})
        cap_e = cap_s + self._u16(cap_txt + "\n")
        self.caption_ranges.append((cap_s, cap_e - 1))
        self.para_styles.append((cap_s, "normal", 0, 14, "center"))
        self.cursor = cap_e

    def add_table_placeholder(self, num: int):
        s = self.cursor
        tag = f"[[TBL_{num:02d}]]"
        self.ops.append({"op": "append", "text": tag})
        self.para_styles.append((s, "normal", 0, 0, None))
        self.cursor += self._u16(tag + "\n")
        # Rule 44: always leave a blank line after every table
        sp = self.cursor
        self.ops.append({"op": "append", "text": ""})
        self.para_styles.append((sp, "normal", 0, 0, None))
        self.cursor += 1


def build_1_3_note():
    b = NoteBuilder(START_INDEX)

    b.add_h1("1.3 Workforce, Customer and Workload IAM")
    b.add_body([
        ("Source attribution:", True),
        (" Derived from NIST SP 800-63-4 (Digital Identity Guidelines), CNCF SPIFFE/SPIRE Workload Identity Specification, IETF RFC 7643 (SCIM 2.0), and IETF RFC 8693 (OAuth 2.0 Token Exchange).", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Every modern software system serves three very different kinds of actors: employees and contractors inside the company (Workforce IAM), members of the public using the product (Customer IAM, or CIAM), and non-human programs talking to other programs (Workload IAM). ", False),
        ("That is, even though every request arrives at an API with a token or certificate, the way that identity is created, verified, rotated, and revoked differs completely depending on which of the three classes the caller belongs to.", False),
    ])
    b.add_body([
        ("Treating all three actors with one shared database table or one login flow breaks both security and scale. ", False),
        ("In other words, a customer directory holds millions of self-registered users who tolerate zero friction, an employee directory holds thousands of privileged staff synced from HR, and a workload plane manages tens of thousands of containers that spin up and die every few minutes.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" mixing identity planes is one of the fastest ways to create catastrophic breaches. ", False),
        ("By this I mean, if an engineer puts a database password inside a microservice container alongside user login logic, a single leaked container secret can expose every customer's records without triggering HR or user-lockout alarms.", False),
    ])
    b.add_diagram(1, "Workforce, Customer and Workload IAM operate three distinct trust paths feeding one authorization core")
    b.add_callout("Key idea:", "Never share one identity database or credential lifetime across employees, public customers, and backend services. Isolate the issuer, credential type, and revocation path for each plane.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" early enterprise networks only needed to identify employees sitting at office desktops. ", False),
        ("That is, in the 1990s a single corporate Active Directory or LDAP server could manage every login because customers did not log in over the internet and microservices did not exist.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" when consumer web apps exploded in the 2000s, teams tried stuffing millions of public signups into employee directories—or built separate ad-hoc username/password tables while hardcoding shared API keys in config files for backend scripts.", False),
    ])
    b.add_table_placeholder(2)
    b.add_diagram(2, "How one corporate directory split into Workforce, Customer and Workload IAM planes")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Each of the three names describes ", False),
        ("who owns the identity lifecycle", True),
        (", not which programming language or server enforces the check. ", False),
        ("In other words, you name the plane after the actor holding the credential.", False),
    ])
    b.add_table_placeholder(3)
    b.add_callout("Naming caution:", "Do not confuse Customer IAM (CIAM) with B2B tenant admins: in a B2B SaaS product, your customer's employees log into your CIAM plane via their own Workforce IdP federation.")
    b.add_diagram(3, "Why the three names follow who holds the credential and controls its lifecycle")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("Identity separation is decided early at the ", False),
        ("High-Level Design (HLD)", True),
        (" layer before choosing databases or gateways. ", False),
        ("That is, architects draw three separate trust boundaries—an internal Workforce IdP, a public CIAM edge, and an internal Workload mesh—so traffic from one plane cannot accidentally impersonate another.", False),
    ])
    b.add_diagram(4, "Where the three identity planes sit in the four-layer system design stack")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_body([
        ("You use ", False),
        ("Workforce IAM", True),
        (" for internal admin dashboards, cloud consoles, CI/CD approvals, and support tools; ", False),
        ("Customer IAM", True),
        (" for consumer mobile apps, ecommerce checkouts, and SaaS portals; and ", False),
        ("Workload IAM", True),
        (" for Kubernetes pods, Lambda functions, and database connections. ", False),
        ("By this I mean, every production platform eventually runs all three planes side by side.", False),
    ])
    b.add_diagram(5, "Where each identity plane applies—and why mixing them breaks security")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_body([
        ("Five core terms appear throughout this note. ", False),
        ("That is, knowing these five words first makes every protocol (SAML, OIDC, SPIFFE) easy to follow:", False),
    ])
    b.add_bullets([
        [("Principal: ", True), ("Any human, customer, or service requesting access. In other words, the 'who' in an access decision.", False)],
        [("Source of Truth: ", True), ("The system that decides a principal exists—HRIS (Workday) for staff, self-signup for customers, or Kubernetes/AWS for workloads.", False)],
        [("Credential: ", True), ("The proof presented—passkey, password+MFA, OIDC token, or short-lived X.509 certificate.", False)],
        [("Time-to-Live (TTL): ", True), ("How long a token stays valid—hours for humans, minutes for workloads.", False)],
        [("Blast Radius: ", True), ("How much damage happens if one credential leaks. Shorter TTLs and separate planes shrink blast radius.", False)],
    ])
    b.add_diagram(6, "Five core concepts connecting principals, sources of truth, credentials and blast radius")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("In plain words, ", False),
        ("Workforce, Customer and Workload IAM", True),
        (" means matching identity proofing, login friction, and credential lifetime to the actor. ", False),
        ("That is, employees accept strict MFA and manager approvals because they hold high privileges; customers leave if login takes more than two taps; and workloads have no fingers to type passwords at all, so they prove themselves via cryptographic platform attestation.", False),
    ])
    b.add_diagram(7, "Matching source of truth, credential type, and lifetime to each identity class")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("Imagine a fast-growing SaaS startup that puts staff accounts, customer accounts, and service API keys in one ", False),
        ("users", True),
        (" SQL table. ", False),
        ("At first it feels simple—until three failures hit in the same month: an ex-employee keeps admin access for two weeks because nobody deleted their row manually; a botnet credential-stuffing attack locks out paying customers alongside internal support staff; and a leaked backend API key stored in GitHub gives attackers read/write access to all tenant data forever.", False),
    ])
    b.add_body([
        ("Splitting into three planes fixes all three at the root. ", False),
        ("In other words, HR termination revokes Workforce tokens automatically via SCIM, CIAM rate-limits public bots without touching staff portals, and Workload SVIDs expire every 15 minutes with zero static secrets in code.", False),
    ])
    b.add_diagram(8, "Before vs. After separating mixed users and API keys into three isolated planes")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of an ", False),
        ("international airport", True),
        (". ", False),
        ("Airport staff wear background-checked RFID crew badges (Workforce IAM) that open tarmac doors and revoke the instant they quit; passengers hold self-printed boarding passes (Customer IAM) verified at security gates in seconds; and automated baggage carts carry radio transponders (Workload IAM) proving they belong to Terminal 2 without ever typing a PIN.", False),
    ])
    b.add_diagram(9, "Airport security analogy: crew badges, passenger passes and baggage transponders")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table_placeholder(10)
    b.add_diagram(10, "Six core building blocks spanning Workforce, Customer and Workload IAM")
    b.add_h3("Workforce IdP and HR SCIM sync")
    b.add_body([("Syncs joiners, movers, and leavers automatically from HR systems (Workday/BambooHR) into Okta or Microsoft Entra ID. ", False), ("That is, when HR marks an employee terminated at 5:00 PM, SCIM disables their account and revokes active SSO sessions within seconds.", False)])
    b.add_h3("Customer CIAM directory")
    b.add_body([("Handles self-service registration, social login, passkeys, and progressive profiling for millions of users. ", False), ("In other words, CIAM optimizes for conversion and bot defense rather than corporate directory compliance.", False)])
    b.add_h3("Workload attestor and STS")
    b.add_body([("Verifies a running container or VM using cloud/kernel metadata (Kubernetes service account token, AWS IMDSv2, SPIRE) and issues a short-lived certificate or OIDC token. ", False), ("By this I mean, no human ever creates or copies a password for a microservice.", False)])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("At runtime, each plane issues a token signed by its own trusted issuer (", False),
        ("iss", True),
        (" claim), while the backend Policy Enforcement Point (PEP) verifies which plane the caller came from before calling the authorization engine. ", False),
        ("That is, an admin endpoint rejects even a valid CIAM customer JWT if its issuer is not the Workforce IdP.", False),
    ])
    b.add_diagram(11, "Runtime cooperation from source of truth to IdP, PEP gateway and audit log")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Behind the scenes, ", False),
        ("Okta / Microsoft Entra", True),
        (" push SAML assertions or OIDC JWTs with group claims; ", False),
        ("Auth0 / AWS Cognito", True),
        (" execute OAuth 2.1 + PKCE and WebAuthn passkey challenges; and ", False),
        ("SPIRE / AWS STS", True),
        (" mint 5-to-60-minute X.509 SVIDs or temporary STS credentials. ", False),
        ("In other words, the verification math (signature + expiry + issuer) is identical—only the trust anchor and TTL change.", False),
    ])
    b.add_diagram(12, "How Okta/Entra, Auth0/Cognito and SPIRE/AWS STS map to the three planes")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_body([
        ("Below is a compact Python PEP validator enforcing strict plane isolation across Workforce, Customer, and Workload callers. ", False),
        ("That is, even if a token signature is valid, a customer token is blocked from admin routes and an expired workload token is denied.", False),
    ])
    b.add_code([
        "from dataclasses import dataclass",
        "import time",
        "",
        "TRUSTED_ISSUERS = {",
        "    'workforce': 'https://sso.internal.corp',",
        "    'customer':  'https://auth.myapp.com',",
        "    'workload':  'spiffe://prod.cluster.local',",
        "}",
        "",
        "@dataclass",
        "class Token:",
        "    plane: str; iss: str; sub: str; exp: int; mfa: bool = False",
        "",
        "def authorize_plane(tok: Token, required_plane: str) -> bool:",
        "    if tok.exp < int(time.time()):",
        "        raise PermissionError('token expired')",
        "    if tok.iss != TRUSTED_ISSUERS.get(required_plane):",
        "        raise PermissionError('cross-plane issuer mismatch')",
        "    if required_plane == 'workforce' and not tok.mfa:",
        "        raise PermissionError('workforce requires MFA')",
        "    return True",
    ])
    b.add_diagram(13, "Code flow separating trusted issuers and MFA rules across three planes")
    b.add_table_placeholder(13)
    b.add_body([
        ("Using it:", True),
        (" passing a ", False),
        ("customer", True),
        (" token with ", False),
        ("iss='https://auth.myapp.com'", True),
        (" into ", False),
        ("authorize_plane(tok, 'workforce')", True),
        (" raises ", False),
        ("PermissionError('cross-plane issuer mismatch')", True),
        (" immediately.", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Every plane boundary must ", False),
        ("fail closed", True),
        (": if an issuer is unknown or a workload certificate cannot be refreshed, deny the call immediately. ", False),
        ("In other words, never fall back to a default guest role when cross-plane verification fails.", False),
    ])
    b.add_table_placeholder(14)
    b.add_code([
        "def test_reject_customer_on_workforce_route():",
        "    cust = Token('customer', 'https://auth.myapp.com', 'u_99', 9999999999)",
        "    try:",
        "        authorize_plane(cust, 'workforce')",
        "        assert False, 'must deny cross-plane call'",
        "    except PermissionError as err:",
        "        assert 'cross-plane' in str(err)",
    ])
    b.add_diagram(14, "Fail-closed cross-plane rejection and three mandatory test cases")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Modern platforms increasingly combine planes using ", False),
        ("On-Behalf-Of (OBO) token exchange (RFC 8693)", True),
        (" and ", False),
        ("AI agent delegation", True),
        (". ", False),
        ("That is, when a microservice or AI agent acts for a human user, the token carries both the human ", False),
        ("sub", True),
        (" and the workload ", False),
        ("act", True),
        (" claim so audit logs record exactly which person and which service performed the action.", False),
    ])
    b.add_diagram(15, "Composite On-Behalf-Of chain linking human accountability and workload identity")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("Storing customers in Active Directory: ", True), ("Causes directory sync bottlenecks and high per-seat licensing costs. Use CIAM instead.", False)],
        [("Sharing one static API key across all services: ", True), ("Makes rotation impossible and hides which microservice caused a breach.", False)],
        [("Forgetting SCIM offboarding: ", True), ("Leaving ex-employees active in SaaS tools after HR termination.", False)],
        [("Giving workloads 30-day JWTs: ", True), ("Turns a single container compromise into a month-long breach.", False)],
    ])
    b.add_diagram(16, "Four common identity-plane mistakes and their fixes")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_body([
        ("Workforce, Customer and Workload IAM connects directly to ", False),
        ("Federation (OIDC/SAML)", True),
        (", ", False),
        ("SPIFFE/SPIRE", True),
        (", ", False),
        ("RBAC/ABAC/ReBAC", True),
        (", and ", False),
        ("Privileged Access Management (PAM / JIT)", True),
        (". ", False),
        ("By this I mean, identity class tells you ", False),
        ("who", True),
        (" the actor is; authorization models tell you ", False),
        ("what", True),
        (" they may do.", False),
    ])
    b.add_diagram(17, "How the three identity classes connect to federation, AuthZ models and PAM")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table_placeholder(18)
    b.add_diagram(18, "Trade-off triangle across Workforce control, Customer UX scale and Workload TTL")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("Why not store employees and customers in the same database? ", True), ("Different scale (thousands vs. millions), different compliance/offboarding rules (HR SCIM vs. self-delete), and huge blast radius if a customer-facing SQLi exposes admin credentials.", False)],
        [("How do microservices authenticate without hardcoded passwords? ", True), ("Platform attestation via SPIFFE/SPIRE or Cloud IAM Roles (AWS IRSA / GCP Workload Identity) issuing short-lived SVIDs or OIDC tokens.", False)],
        [("How do you handle B2B SaaS customers who want corporate SSO? ", True), ("Keep them in the CIAM plane as tenant users, and federate their corporate Workforce IdP via OIDC or SAML 2.0.", False)],
    ])
    b.add_diagram(19, "Four key interview angles on Workforce, Customer and Workload IAM")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Can you name the source of truth for Workforce, Customer, and Workload identities? (HRIS, self-signup, platform orchestrator.)", False)],
        [("2. ", True), ("Can you explain why a 15-minute workload SVID is safer than a static API key? (Automatic rotation + tiny blast radius.)", False)],
        [("3. ", True), ("Can you write a PEP check that blocks a customer token from an internal admin route? (Validate distinct iss and audience.)", False)],
        [("4. ", True), ("Can you explain how B2B SaaS bridges Workforce SSO into a CIAM app? (IdP federation per tenant.)", False)],
    ])
    b.add_diagram(20, "Four-point self-check before moving to 1.4 CIA triad")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table_placeholder(21)
    b.add_diagram(21, "Primary standards and specifications behind Workforce, Customer and Workload IAM")

    return b


def run_cmd(args):
    cmd = [GDOCS_BIN] + args
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0:
        print("FAILED:", " ".join(args), flush=True)
        print("STDOUT:", res.stdout, flush=True)
        print("STDERR:", res.stderr, flush=True)
        sys.exit(res.returncode)
    return res.stdout


def main():
    b = build_1_3_note()
    ops_path = SCRATCH / "note_1_3_pass1_ops.json"
    ops_path.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"Pass 1: inserting {len(b.ops)} ops at index {START_INDEX} (end~{b.cursor})...", flush=True)
    run_cmd(["mutate", "batch", DOC_ID, "-f", str(ops_path), "--index", str(START_INDEX), "--tab", TAB_ID])

    print(f"Applying {len(b.bullet_ranges)} bullet lists...", flush=True)
    for bs, be in b.bullet_ranges:
        run_cmd(["mutate", "bullets", DOC_ID, "--start", str(bs), "--end", str(be), "--preset", "BULLET_DISC_CIRCLE_SQUARE", "--tab", TAB_ID])

    print(f"Applying {len(b.para_styles)} paragraph styles...", flush=True)
    for ps, lvl, sa, sb, align in b.para_styles:
        args = ["mutate", "format-paragraph", DOC_ID, "--index", str(ps), "--level", lvl, "--space-above", str(sa), "--space-below", str(sb), "--tab", TAB_ID]
        if align:
            args += ["--alignment", align]
        run_cmd(args)

    print(f"Applying H1 22pt, {len(b.code_ranges)} Consolas 9pt code boxes, {len(b.caption_ranges)} 10pt italic captions, {len(b.bold_ranges)} bold runs...", flush=True)
    for hs, he in b.h1_ranges:
        run_cmd(["mutate", "format-text", DOC_ID, "--start", str(hs), "--end", str(he), "--font-size", "22", "--bold", "--tab", TAB_ID])
    for cs, ce in b.code_ranges:
        run_cmd(["mutate", "format-text", DOC_ID, "--start", str(cs), "--end", str(ce), "--font-family", "Consolas", "--font-size", "9", "--tab", TAB_ID])
    for cs, ce in b.caption_ranges:
        run_cmd(["mutate", "format-text", DOC_ID, "--start", str(cs), "--end", str(ce), "--italic", "--font-size", "10", "--tab", TAB_ID])
    for bs, be in b.bold_ranges:
        run_cmd(["mutate", "format-text", DOC_ID, "--bold", "--start", str(bs), "--end", str(be), "--tab", TAB_ID])

    print("Dumping live Pass 1 body to verify placeholders (Rule 52)...", flush=True)
    res = subprocess.run([GDOCS_BIN, "readonly", "dump-body", DOC_ID, "--tab", TAB_ID], capture_output=True)
    (SCRATCH / "live_1_3_pass1.json").write_bytes(res.stdout)
    print("PASS 1 COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
