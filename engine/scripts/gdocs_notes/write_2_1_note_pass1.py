import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
START_INDEX = 102376
SCRATCH = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
)


class BatchNoteBuilder:
    """Builds a single gdocs mutate batch array using Claude's exact Section 3 visual tokens."""

    def __init__(self):
        self.ops = []

    def add_h1(self, text: str):
        self.ops.append({
            "op": "heading",
            "text": text,
            "level": "1",
            "font_size": 22,
            "bold": True,
            "text_color": "#FFFFFF",
            "space_above": 30,
            "space_below": 14,
        })

    def add_h2(self, text: str):
        self.ops.append({
            "op": "heading",
            "text": text,
            "level": "2",
            "text_color": "#475469",
            "space_above": 22,
            "space_below": 10,
        })

    def add_h3(self, text: str):
        self.ops.append({
            "op": "heading",
            "text": text,
            "level": "3",
            "space_above": 12,
            "space_below": 6,
        })

    def add_body(self, segments, sb=8, sa=0, bg=None, bullet=False):
        runs = []
        for text, is_bold in segments:
            runs.append({
                "text": text,
                "bold": bool(is_bold),
                "italic": False,
                "text_color": "#302E82" if is_bold else "#202124",
            })
        op = {
            "op": "rich-text",
            "runs": runs,
            "space_above": sa,
            "space_below": sb,
        }
        if bg:
            op["paragraph_bg_color"] = bg
        if bullet:
            op["bullet_preset"] = "BULLET_DISC_CIRCLE_SQUARE"
        self.ops.append(op)

    def add_bullets(self, items):
        for i, segs in enumerate(items):
            sb = 8 if i == len(items) - 1 else 3
            self.add_body(segs, sb=sb, sa=0, bullet=True)

    def add_callout(self, label: str, body: str):
        # Amber callout box (#FFF7D9 bg; left border 4pt #B5540A applied in Batch 2 raw)
        self.add_body([(label, True), (" " + body, False)], sb=10, sa=4, bg="#FFF7D9")

    def add_code(self, code_lines):
        # Soft line breaks (\v) inside one paragraph with Consolas 9pt and #F2F5F7 shading
        self.ops.append({
            "op": "append",
            "text": "\v".join(code_lines),
            "font_family": "Consolas",
            "font_size": 9,
            "text_color": "#1F2937",
            "paragraph_bg_color": "#F2F5F7",
            "space_above": 4,
            "space_below": 10,
        })

    def add_diagram(self, num: int, caption: str):
        self.ops.append({
            "op": "append",
            "text": f"[[IMG_{num:02d}]]",
            "alignment": "CENTER",
            "space_above": 6,
            "space_below": 2,
        })
        self.ops.append({
            "op": "append",
            "text": f"Diagram {num}: {caption}",
            "italic": True,
            "font_size": 10,
            "text_color": "#596678",
            "alignment": "CENTER",
            "space_above": 0,
            "space_below": 14,
        })

    def add_table(self, data, col_widths):
        # Rule 56: col_widths must sum to 698.0pt for full-page middle alignment
        assert abs(sum(col_widths) - 698.0) < 1.0, f"Widths must sum to 698pt, got {sum(col_widths)}"
        nrows = len(data)
        ncols = len(data[0])
        cell_colors = []
        cell_text_colors = []
        cell_bold = []
        for r in range(nrows):
            if r == 0:
                cell_colors.append([""] * ncols)
                cell_text_colors.append([""] * ncols)
                cell_bold.append([True] * ncols)
            else:
                bg = "#FFFFFF" if r % 2 == 1 else "#F2F5FA"
                cell_colors.append([bg] * ncols)
                cell_text_colors.append(["#302E82"] + ["#202124"] * (ncols - 1))
                cell_bold.append([True] + [False] * (ncols - 1))

        self.ops.append({
            "op": "insert-table",
            "table_data": data,
            "table_header_bold": True,
            "table_header_bg_color": "#475469",
            "table_header_text_color": "#FFFFFF",
            "table_font_size": 10,
            "table_cell_colors": cell_colors,
            "table_cell_text_colors": cell_text_colors,
            "table_cell_bold": cell_bold,
            "table_col_widths": col_widths,
            "table_border_color": "#D0D7DE",
            "table_border_width": 0.5,
        })
        # Rule 44: always leave a blank line after every table
        self.ops.append({"op": "append", "text": "", "space_above": 0, "space_below": 0})


def build_2_1_note():
    b = BatchNoteBuilder()

    b.add_h1("2.1 Identity proofing")
    b.add_body([
        ("Source attribution:", True),
        (" Derived from NIST SP 800-63A & SP 800-63-4 (Enrollment and Identity Proofing), ISO/IEC 30107-3 (Biometric Presentation Attack Detection), ISO/IEC 18013-5 (Mobile Driver's License), and the FIDO Alliance Identity Verification & Binding guidelines.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Identity proofing is the onboarding process that verifies a real-world person stands behind a newly created digital account before the system binds a login credential to them. ", False),
        ("That is, before an application trusts your passkey or password every day, identity proofing answers the harder founding question: ", False),
        ("'Does real human Alice actually exist, and is Alice the person requesting this account today?'", True),
    ])
    b.add_body([
        ("Under NIST SP 800-63A, this proof breaks into three strict stages: ", False),
        ("Resolution", True),
        (" (collecting enough attributes to distinguish one person from everyone else), ", False),
        ("Validation", True),
        (" (checking that the submitted documents or records are genuine and unrevoked), and ", False),
        ("Verification", True),
        (" (proving the person present on camera actually owns that genuine evidence). ", False),
        ("In other words, holding a real passport is useless if it belongs to someone else's face.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" strong daily MFA (like hardware passkeys or FIDO2 security keys) only proves that the returning caller holds the key registered on Day 1. ", False),
        ("By this I mean, if an attacker tricked your signup flow on Day 1 using stolen personal data or a deepfake selfie, all future logins with their newly bound passkey look 100% legitimate to your authentication server.", False),
    ])
    b.add_diagram(1, "The three pillars of identity proofing: Resolution, Validation, and Verification feed an assurance level before login begins")
    b.add_callout("Key idea:", "Authentication proves you are the same user who came back today; identity proofing proves who you are in the physical world before your first credential is ever bound.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" banks and government agencies originally verified customers by asking them to walk up to a branch counter and hand over a paper birth certificate or passport. ", False),
        ("That is, moving banking, healthcare, and cloud employment onto the internet removed the physical counter while keeping the legal requirement to stop fraud and money laundering.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" in the 2000s, online services turned to ", False),
        ("Knowledge-Based Verification (KBA)", True),
        ("—multiple-choice quizzes pulled from credit bureaus such as ", False),
        ("'Which street did you live on in 2012?'", False),
        (" After massive credit-bureau and social-media breaches exposed those facts for hundreds of millions of people, automated scripts passed KBA quizzes faster than real humans.", False),
    ])
    b.add_table(
        [
            ["Era", "Proofing Mechanism", "Weakness That Forced the Next Step"],
            ["Pre-2000s", "In-person branch counter & notarized photocopies", "Zero remote onboarding scale; weeks of manual mail latency"],
            ["2000s", "Dynamic KBA quizzes via credit bureau records", "Data breaches leaked past addresses and loan history publicly"],
            ["2010s", "Remote ID card photo + smartphone selfie match", "Printed photos, screen replays, and cheap camera spoofs"],
            ["2020s+", "3D biometric liveness, app attestation & mDL wallets", "AI webcam injection requires cryptographic wallets and signed SDKs"],
        ],
        [110.0, 250.0, 338.0],
    )
    b.add_diagram(2, "Four eras of identity proofing from physical counters to cryptographic government wallets")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Engineers often confuse ", False),
        ("'identity proofing'", True),
        (", ", False),
        ("'KYC'", True),
        (", and ", False),
        ("'authentication'", True),
        (". ", False),
        ("In other words, each word in 'identity proofing' signals a distinct engineering step rather than general login.", False),
    ])
    b.add_table(
        [
            ["Term", "Literal Meaning", "What the System Guarantees"],
            ["Identity", "Real-world attributes (name, DOB, government ID, address)", "Distinguishes Alice Jones (born 1994) from every other person"],
            ["Proofing", "Testing evidence against trusted authorities", "Evidence is real, unrevoked, and physically held by the applicant"],
            ["Proofing vs. KYC", "KYC adds regulatory sanctions/PEP screening on top", "Proofing confirms WHO you are; KYC checks if law permits serving you"],
        ],
        [150.0, 240.0, 308.0],
    )
    b.add_diagram(3, "Why 'identity' identifies real-world attributes while 'proofing' tests evidence before binding")
    b.add_callout("Caution:", "Never call a login check 'identity proofing' and never call SMS OTP 'proofing'. Sending a code to a disposable phone proves possession of a SIM today, not who the real person is.")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("Identity proofing sits at the very front edge of the user lifecycle—exclusively during ", False),
        ("account enrollment", True),
        (", ", False),
        ("high-risk step-up onboarding", True),
        (" (such as enabling payouts), and ", False),
        ("full credential recovery", True),
        (". ", False),
        ("That is, it runs once (or rarely) to stamp a verified ", False),
        ("Identity Assurance Level (ial)", True),
        (" onto the user record inside your Identity Provider (IdP) before normal authentication and authorization even start.", False),
    ])
    b.add_diagram(4, "Identity proofing runs at enrollment and recovery, stamping IAL claims used downstream by AuthN and AuthZ")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_body([
        ("Whenever creating a fake or duplicate identity causes financial loss, regulatory fines, or privilege abuse, you need proofing at the gate. ", False),
        ("By this I mean, social newsletters only need an email address (IAL1), whereas neobanks, remote corporate IT helpdesks, and marketplace platforms require real-world binding (IAL2 or IAL3).", False),
    ])
    b.add_diagram(5, "Four production environments requiring strong identity proofing at signup or recovery")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_body([
        ("Claimed Identity vs. Verified Identity:", True),
        (" a claimed identity is untrusted text typed into a form (such as 'Alice Smith, SSN ...'). It only becomes verified after independent evidence corroborates those claims.", False),
    ])
    b.add_body([
        ("Authoritative Source vs. Issuing Source:", True),
        (" an ", False),
        ("issuing source", True),
        (" (like a passport agency or state DMV) created the physical/digital ID; an ", False),
        ("authoritative source", True),
        (" (such as a government registry or vetted bank/credit bureau) maintains official records confirming those attributes belong to a living person.", False),
    ])
    b.add_body([
        ("Presentation Attack vs. Injection Attack:", True),
        (" a presentation attack holds a printed photo, silicone mask, or tablet screen up to a real camera. An injection attack bypasses the camera sensor entirely by feeding deepfake video straight into hooked browser/OS APIs.", False),
    ])
    b.add_diagram(6, "Four foundational terms: Claimed Identity, Authoritative Source, Attack Modes, and IAL Tier")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("NIST SP 800-63A organizes proofing confidence into three concrete levels: ", False),
        ("IAL1", True),
        (" (self-asserted—any email works, zero real-world proof), ", False),
        ("IAL2", True),
        (" (remote or in-person verification of superior government/authoritative evidence plus liveness biometric match), and ", False),
        ("IAL3", True),
        (" (strictly supervised physical/live-proctored verification or physical presence with cryptographic eID—used for banking infrastructure, defense, and corporate root admins). ", False),
        ("In other words, choosing IAL means explicitly deciding how expensive it must be for an attacker to invent a fake human.", False),
    ])
    b.add_diagram(7, "NIST SP 800-63 Identity Assurance Levels (IAL1, IAL2, IAL3) matched to risk")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("Consider a neobank launching a ", False),
        ("$50 signup bonus", True),
        (" using only email OTP and basic KBA questions. Within 48 hours, an attacker buys a darknet breach dump containing ", False),
        ("10,000 real names, birth dates, and Social Security Numbers", True),
        (", writes a script to pass the credit quiz, and uses an AI selfie generator to pass naive face comparison—draining ", False),
        ("$200,000", True),
        (" before fraud ops wakes up.", False),
    ])
    b.add_body([
        ("Without three-stage proofing and duplicate detection, every leaked SSN can mint an account. ", False),
        ("That is, adding cryptographic document/tamper validation, 3D active/passive liveness with app attestation, and a salted HMAC blind index of ", False),
        ("country + document_number", True),
        (" collapses synthetic account farms immediately at onboarding.", False),
    ])
    b.add_diagram(8, "Before vs. After: blocking stolen-PII and deepfake signup farms at the onboarding gate")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of an ", False),
        ("international airport immigration counter", True),
        (". First, you hand the officer your boarding pass and passport (", False),
        ("Resolution", True),
        ("—who is traveling). Next, the officer puts the passport under UV light and scans its biometric NFC chip against government PKI keys (", False),
        ("Validation", True),
        ("—the document is genuine). Third, an e-gate camera photographs your face and checks depth/blink against the portrait locked inside the passport chip (", False),
        ("Verification", True),
        ("). Only then do you walk past the turnstile onto the concourse.", False),
    ])
    b.add_diagram(9, "Airport immigration gate analogy mapping physical passport inspection to digital proofing")
    b.add_callout("Where the analogy breaks:", "At an airport, an officer physically watches whether you glued a fake camera lens onto the wall. Online, attackers control their own phone OS and can inject synthetic deepfake frames directly into software memory unless your capture SDK is cryptographically attested.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Component", "Core Responsibility", "Example Implementation"],
            ["Capture SDK + Attestation", "Securely captures ID/selfie and blocks virtual cameras", "Mobile/Web SDK + Apple App Attest / Play Integrity"],
            ["Resolution Service", "Normalizes name, DOB, address and finds unique subject", "Address normalization + phone/email/bureau lookup"],
            ["Evidence Validator", "Checks templates, MRZ checksums, barcodes, NFC PKI", "Persona / Stripe Identity / ICAO 9303 Passive Auth"],
            ["Biometric + PAD Engine", "3D depth/texture liveness + face embedding similarity", "iProov / AWS Rekognition Face Liveness (ISO 30107-3)"],
            ["Risk & HIL Queue", "Blind-index duplicate detection + escalated manual review", "HMAC-SHA256 doc hash + analyst console"],
            ["Binder & Audit Vault", "Writes IAL claim to IdP; purges raw ID JPEGs quickly", "OIDC ial claim + encrypted 30-day KMS log"],
        ],
        [160.0, 270.0, 268.0],
    )
    b.add_diagram(10, "Six cooperating components inside a production identity proofing architecture")

    b.add_h3("Capture SDK & Anti-Injection Layer")
    b.add_body([
        ("Collects front/back ID frames and live video straight from hardware camera APIs while checking device integrity signals. ", False),
        ("That is, it blocks gallery file uploads and detects virtual webcam drivers before frames ever leave the device.", False),
    ])
    b.add_h3("Resolution & Normalization")
    b.add_body([
        ("Parses unstructured names (diacritics, middle names, apartment numbers) and checks whether the claimed record resolves unambiguously to one individual at an authoritative data source.", False),
    ])
    b.add_h3("Document Validation (Visual + Cryptographic)")
    b.add_body([
        ("Verifies holograms, microprint, PDF417 barcodes, MRZ check digits, and—when reading ePassports or mDLs—verifies the issuer's digital signature against Country Signing Certificate Authorities (CSCA).", False),
    ])
    b.add_h3("Liveness & Biometric Verification (PAD)")
    b.add_body([
        ("Runs Presentation Attack Detection (challenge-response lighting or depth analysis) to prove a living human is present, then computes cosine distance between the live selfie and the document portrait.", False),
    ])
    b.add_h3("Duplicate Blind Index & Human-in-the-Loop (HIL)")
    b.add_body([
        ("Hashes ", False),
        ("country + normalized_id_number", True),
        (" with a server pepper (KMS HMAC) to spot one person opening ten bonus accounts, and routes borderline cases (glare, legal name change) to trained human analysts.", False),
    ])
    b.add_h3("Credential Binder & Ephemeral PII Purge")
    b.add_body([
        ("Records the audit receipt (vendor reference ID, timestamp, ", False),
        ("ial='IAL2'", True),
        ("), binds the user's passkey/MFA credential, and deletes raw face videos and ID images after the retention window (often 24 hours to 30 days) so a future DB breach leaks zero passport scans.", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("To keep heavy video payloads off your primary application servers and maintain strict separation of duties, upload frames directly to the proofing vault via short-lived sessions while keeping final pass/fail policy inside your own backend:", False),
    ])
    b.add_bullets([
        [("1. Attested Session Start: ", True), ("User app requests a proofing session; backend verifies App Attest/Play Integrity and returns a single-use short-lived upload token.", False)],
        [("2. Direct Encrypted Upload: ", True), ("Capture SDK photographs front/back ID and captures a 3-second liveness challenge, uploading directly to the isolated verification vendor.", False)],
        [("3. Asymmetric Verification: ", True), ("Vendor validates security features, expiry, liveness score (>= 0.90), and face similarity (>= 0.85), sending a signed webhook to your backend.", False)],
        [("4. Server Policy & Deduplication: ", True), ("Your backend computes an HMAC blind index on normalized national ID + country to ensure no other active account already holds that identity.", False)],
        [("5. Audit Receipt & Purge: ", True), ("Backend writes a minimal redacted audit receipt, schedules raw image deletion, and notifies the IdP.", False)],
        [("6. Credential Binding: ", True), ("IdP upgrades the user profile to ", False), ("ial=IAL2", True), (" and prompts immediate passkey or MFA enrollment.", False)],
    ])
    b.add_diagram(11, "End-to-end 6-step sequence from attested camera capture to IdP binding and PII purge")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("In real backend architectures, teams ", False),
        ("never train their own passport forgery or 3D liveness models", True),
        (". Instead, they combine an orchestration layer (like Alloy, Sardine, or a small custom webhook handler) with specialized verification vendors (Persona, Stripe Identity, Onfido, iProov) and authoritative eID/bureau feeds. ", False),
        ("In other words, the vendor returns raw verification signals and confidence scores; your backend owns the final allow/review/reject decision and HMAC deduplication.", False),
    ])
    b.add_diagram(12, "How real-world stacks connect attested mobile SDKs, verification vendors, and backend policy")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_body([
        ("Below is a compact Python ", False),
        ("ProofingPolicyEngine", True),
        (" showing how a backend enforces fail-closed Validation, Liveness/Biometric thresholds, and HMAC-based duplicate-identity blocking before stamping ", False),
        ("IAL2", True),
        (":", False),
    ])
    b.add_code([
        "from dataclasses import dataclass",
        "import hashlib, hmac, time",
        "",
        "@dataclass",
        "class ProofingSignal:",
        "    country: str; doc_number: str; doc_expired: bool",
        "    tamper_ok: bool; liveness: float; face_match: float; sdk_attested: bool",
        "",
        "SEEN_ID_HASHES: set[str] = set()",
        "PEPPER = b'kms-derived-dedup-pepper-v1'",
        "",
        "def blind_id_hash(country: str, doc_number: str) -> str:",
        "    msg = f'{country.upper()}:{doc_number.strip().upper()}'.encode()",
        "    return hmac.new(PEPPER, msg, hashlib.sha256).hexdigest()",
        "",
        "def evaluate_ial2(sig: ProofingSignal) -> dict:",
        "    if not sig.sdk_attested:",
        "        raise PermissionError('unattested capture client')",
        "    if sig.doc_expired or not sig.tamper_ok:",
        "        raise PermissionError('invalid or expired evidence')",
        "    if sig.liveness < 0.90 or sig.face_match < 0.85:",
        "        raise PermissionError('biometric verification failed')",
        "    idx = blind_id_hash(sig.country, sig.doc_number)",
        "    if idx in SEEN_ID_HASHES:",
        "        raise PermissionError('duplicate government identity')",
        "    SEEN_ID_HASHES.add(idx)",
        "    return {'ial': 'IAL2', 'verified_at': int(time.time()), 'id_hash': idx}",
    ])
    b.add_diagram(13, "Deterministic fail-closed evaluation flow from attestation to HMAC blind index")
    b.add_table(
        [
            ["Line(s)", "Code Construct", "Security Guarantee Enforced"],
            ["4-7", "ProofingSignal dataclass", "Separates raw biometric/doc signals from final approval logic"],
            ["12-14", "blind_id_hash (HMAC-SHA256)", "Detects duplicate national IDs without storing plaintext SSN/passport numbers"],
            ["17-18", "if not sig.sdk_attested", "Blocks unverified browsers/scripts injecting fake webcam frames"],
            ["19-20", "if sig.doc_expired or not sig.tamper_ok", "Rejects expired or forged evidence even if selfie looks real"],
            ["21-22", "if sig.liveness < 0.90 or sig.face_match < 0.85", "Enforces strict PAD and face similarity thresholds"],
            ["23-25", "if idx in SEEN_ID_HASHES", "Prevents one real person from opening unlimited bonus accounts"],
            ["27", "return {'ial': 'IAL2', ...}", "Binds IAL2 claim and redacted hash only after all invariants hold"],
        ],
        [100.0, 250.0, 348.0],
    )
    b.add_body([
        ("Using it:", True),
        (" passing a signal with ", False),
        ("doc_expired=True", True),
        (" or ", False),
        ("liveness=0.62", True),
        (" raises ", False),
        ("PermissionError", True),
        (" immediately and leaves ", False),
        ("SEEN_ID_HASHES", True),
        (" untouched.", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Identity proofing must always ", False),
        ("fail closed", True),
        (": if a biometric vendor returns a 503 timeout or an unreadable glare photo, the session moves to ", False),
        ("RETRY", True),
        (" or ", False),
        ("MANUAL_REVIEW", True),
        ("—never auto-approved. ", False),
        ("That is, attackers deliberately trigger upload timeouts or blurred edges hoping a buggy fallback will let them skip KYC.", False),
    ])
    b.add_table(
        [
            ["Failure Mode", "Fail-Closed Backend Action", "Negative Test Assertion"],
            ["Unattested client / virtual cam", "Abort session immediately (403); audit event", "Pass sdk_attested=False -> PermissionError"],
            ["Expired or edited document", "Reject & allow fresh capture retry", "Pass doc_expired=True -> PermissionError"],
            ["Deepfake / screen replay (low PAD)", "Reject + increment device risk counter", "Pass liveness=0.55 -> PermissionError"],
            ["Vendor 503 or blurry MRZ timeout", "Mark PENDING_RETRY / HIL queue; zero account access", "Mock timeout -> ial remains IAL1; zero IAL2 stamp"],
            ["Duplicate HMAC national ID hash", "Block new signup & alert fraud team", "Re-submit same country + doc_number -> PermissionError"],
        ],
        [170.0, 230.0, 298.0],
    )
    b.add_code([
        "def test_proofing_fail_closed_invariants():",
        "    SEEN_ID_HASHES.clear()",
        "    bad_doc = ProofingSignal('US', 'P123', True, True, 0.98, 0.95, True)",
        "    try:",
        "        evaluate_ial2(bad_doc)",
        "        assert False, 'expired document must fail'",
        "    except PermissionError as exc:",
        "        assert 'expired' in str(exc)",
        "    good = ProofingSignal('US', 'P999', False, True, 0.97, 0.94, True)",
        "    assert evaluate_ial2(good)['ial'] == 'IAL2'",
        "    try:",
        "        evaluate_ial2(good)",
        "        assert False, 'duplicate identity must fail'",
        "    except PermissionError as exc:",
        "        assert 'duplicate' in str(exc)",
    ])
    b.add_diagram(14, "Negative test matrix ensuring expired docs, spoofs, and duplicate IDs fail closed")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Two modern shifts are reshaping identity proofing: ", False),
        ("Mobile Driver's Licenses (ISO/IEC 18013-5) with OpenID4VP", True),
        (" and ", False),
        ("Client Injection Defense", True),
        (". With mDL/OpenID4VP, a government-issued phone wallet signs only the exact claim needed (for example, ", False),
        ("age_over_21 = true", True),
        ("), completely eliminating blurred JPEG passport scans and giant breach-prone PII buckets on company servers.", False),
    ])
    b.add_body([
        ("Meanwhile, deepfake attackers rarely hold a printed photo in front of a camera anymore—they use OBS virtual webcams or rooted Android hooks. ", False),
        ("In other words, high-assurance proofing now couples active lighting/texture PAD (ISO 30107-3) with hardware-backed App Attest / Play Integrity.", False),
    ])
    b.add_diagram(15, "Transition from raw document JPEG uploads to cryptographic selective-disclosure wallets")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Storing raw passport JPEGs permanently: ", True), ("Turning an onboarding KYC vendor call into a toxic breach honeypot. Store signed verification receipts and blind hashes, then purge raw scans quickly.", False)],
        [("2. Trusting a frontend 'verified: true' flag: ", True), ("Attackers intercept client-to-API JSON in 10 seconds. Always require a server-verified signed webhook from the proofing provider.", False)],
        [("3. Strong signup proofing + weak SMS recovery: ", True), ("Proofing Alice at IAL2 on signup means nothing if a helpdesk agent or SMS reset lets an attacker take over the account without re-proofing (Topic 2.8).", False)],
        [("4. Calling KBA security questions 'identity proofing': ", True), ("Mother's maiden name and past street addresses are public commodities on breach forums.", False)],
    ])
    b.add_diagram(16, "Four classic identity-proofing design flaws and their server-side fixes")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_body([
        ("Identity proofing feeds directly into ", False),
        ("KYC/AML compliance", True),
        (" (which adds sanctions and watchlist checks on top of verified attributes), ", False),
        ("Account Recovery (2.8)", True),
        (" (which must enforce matching assurance when restoring lost hardware keys), and ", False),
        ("Attribute-Based Access Control (5.5)", True),
        (" (where APIs inspect ", False),
        ("ial == 'IAL2'", True),
        (" before allowing high-value wire transfers). ", False),
        ("By this I mean, proofing sets the trust floor that every downstream IAM layer relies on.", False),
    ])
    b.add_diagram(17, "How Identity Proofing feeds KYC compliance, Account Recovery, and ABAC authorization")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Proofing Tier", "Best Fit", "Key Strength", "Main Trade-Off"],
            ["Self-Asserted (IAL1)", "Forums, free SaaS trials, newsletters", "Fastest signup, $0/user, near-zero drop-off", "Zero protection against bot farms or duplicate users"],
            ["Authoritative Bureau Check", "Low-value retail, US credit soft-check", "No camera friction; < 1s API latency", "Stolen PII passes easily unless paired with device/biometric check"],
            ["Remote Doc + 3D Liveness (IAL2)", "Neobanks, fintech, crypto, gig drivers", "Stops synthetic bots and scales globally 24/7", "10–30% signup drop-off + $1–$3/check + PII compliance scope"],
            ["mDL / OpenID4VP Wallet", "Governments, EU eIDAS 2.0, age gates", "Cryptographic issuer trust; zero raw passport upload", "Depends on regional citizen wallet adoption"],
            ["Supervised / In-Person (IAL3)", "Root cloud admins, defense, banking vaults", "Resists sophisticated deepfake injection completely", "Highest cost and scheduling latency; impractical for mass consumers"],
        ],
        [150.0, 175.0, 185.0, 188.0],
    )
    b.add_diagram(18, "Trade-off triangle balancing fraud prevention, conversion friction, and privacy cost")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("How do you block a user from creating 5 accounts with the same passport without storing their plaintext passport number? ", True), ("Normalize country + document number, compute a keyed HMAC-SHA256 using a KMS pepper (blind index), and enforce a database UNIQUE constraint on that digest.", False)],
        [("How do you scale identity proofing to 50,000 signups/hour during a launch spike? ", True), ("Offload video/image uploads directly to vendor storage via presigned URLs, decouple webhook ingestion via an asynchronous message queue, and cache progressive signup state in IAL1 until IAL2 finishes.", False)],
        [("Why is deepfake liveness insufficient without client SDK attestation? ", True), ("An attacker can hook a virtual webcam driver on a compromised OS to stream pre-rendered 3D video; App Attest / Play Integrity checks verify the authentic binary and camera pipeline.", False)],
        [("How do you prevent account recovery from bypassing IAL2 onboarding? ", True), ("Enforce a symmetric recovery rule: losing all authenticators on an IAL2 account requires fresh IAL2 re-proofing (never SMS or KBA fallback).", False)],
    ])
    b.add_diagram(19, "Four high-signal system design interview questions on scalable identity proofing")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Can you state what Resolution, Validation, and Verification each prove? (Uniqueness, genuine evidence, real person matches evidence.)", False)],
        [("2. ", True), ("Why must a Presentation Attack vs. Injection Attack defense include both liveness AND app attestation? (Physical masks vs. hooked software video streams.)", False)],
        [("3. ", True), ("How can a backend prevent duplicate national ID signups while deleting raw passport JPEGs? (Store a server-peppered HMAC blind index.)", False)],
        [("4. ", True), ("Where should progressive proofing pause conversion vs. unlock browsing? (Allow low-risk browse at IAL1; gate payouts or high privilege behind IAL2.)", False)],
    ])
    b.add_diagram(20, "Four-point mastery checklist before moving to 2.2 Identification, authentication and authorization")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Specification / Standard", "Issuing Body", "What to Read First"],
            ["NIST SP 800-63A / 800-63-4", "NIST (US)", "Formal IAL1/IAL2/IAL3 controls and Resolution/Validation/Verification model"],
            ["ISO/IEC 30107-3", "ISO / IEC", "Biometric Presentation Attack Detection (PAD) evaluation levels and spoof rates"],
            ["ISO/IEC 18013-5 & OpenID4VP", "ISO & OpenID Found.", "Cryptographic Mobile Driver's License selective-disclosure verification"],
            ["FIDO Identity Verification & Binding", "FIDO Alliance", "Connecting Day-1 identity proofing tightly to Passkey / FIDO2 registration"],
        ],
        [190.0, 160.0, 348.0],
    )
    b.add_diagram(21, "Four authoritative standards behind modern identity proofing")

    return b


def main():
    b = build_2_1_note()
    ops_path = SCRATCH / "note_2_1_pass1_ops.json"
    ops_path.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"Batch 1: executing {len(b.ops)} styled ops + 7 full-width tables at index {START_INDEX}...", flush=True)

    res = subprocess.run(
        f'gdocs mutate batch {DOC_ID} -f "{ops_path}" --index {START_INDEX} --tab {TAB_ID}',
        shell=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        print("FAILED BATCH 1!", file=sys.stderr)
        print("STDOUT:", res.stdout, file=sys.stderr)
        print("STDERR:", res.stderr, file=sys.stderr)
        sys.exit(res.returncode)
    print(res.stdout, flush=True)

    print("Dumping live Pass 1 body to inspect placeholders and H1/H2/callout/code ranges (Rule 52)...", flush=True)
    dump = subprocess.run(
        f'gdocs readonly dump-body {DOC_ID} --tab {TAB_ID}',
        shell=True,
        capture_output=True,
    )
    if dump.returncode != 0:
        print("FAILED DUMP!", dump.stderr, file=sys.stderr)
        sys.exit(dump.returncode)
    (SCRATCH / "live_2_1_pass1.json").write_bytes(dump.stdout)
    print("PASS 1 COMPLETE! Saved live_2_1_pass1.json.", flush=True)


if __name__ == "__main__":
    main()
