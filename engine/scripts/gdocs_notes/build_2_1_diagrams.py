import asyncio
import sys
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

sys.stdout.reconfigure(encoding="utf-8")

OUT_DIR = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\sec_2_1_imgs"
)
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT = '-apple-system, "Segoe UI", Helvetica, Arial, sans-serif'


def icon_person(x, y, color="#1F3B8A"):
    return f'''<g transform="translate({x},{y})">
      <circle cx="0" cy="-12" r="9" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <path d="M-15,14 C-15,2 15,2 15,14 Z" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
    </g>'''


def icon_idcard(x, y, color="#0F756E"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-18" y="-12" width="36" height="24" rx="4" fill="{color}" opacity="0.15" stroke="{color}" stroke-width="2"/>
      <circle cx="-7" cy="-1" r="4.5" fill="{color}"/>
      <line x1="2" y1="-4" x2="12" y2="-4" stroke="{color}" stroke-width="2.2"/>
      <line x1="2" y1="3" x2="12" y2="3" stroke="{color}" stroke-width="2.2"/>
    </g>'''


def icon_shield(x, y, color="#1F3B8A"):
    return f'''<g transform="translate({x},{y})">
      <path d="M0,-16 L14,-10 V2 C14,11 0,17 0,17 C0,17 -14,11 -14,2 V-10 Z" fill="{color}" opacity="0.16" stroke="{color}" stroke-width="2"/>
      <path d="M-5,1 L-1,5 L7,-4" fill="none" stroke="{color}" stroke-width="2.3" stroke-linecap="round"/>
    </g>'''


def icon_camera(x, y, color="#B5540A"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-15" y="-10" width="30" height="20" rx="4" fill="{color}" opacity="0.16" stroke="{color}" stroke-width="2"/>
      <circle cx="0" cy="0" r="6" fill="{color}" opacity="0.3" stroke="{color}" stroke-width="2"/>
    </g>'''


def icon_lock(x, y, color="#475469"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-11" y="-4" width="22" height="16" rx="3" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <path d="M-6,-4 V-10 A6,6 0 0,1 6,-10 V-4" fill="none" stroke="{color}" stroke-width="2"/>
    </g>'''


def svg_wrap(title, body_svg, w=1120, h=740):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" fill="#FFFFFF"/>
  <text x="{w//2}" y="46" text-anchor="middle" font-family='{FONT}' font-size="25" font-weight="700" fill="#1F3B8A">{title}</text>
  {body_svg}
</svg>'''


def card(x, y, w, h, title, subtitle="", fill="#F2F5FA", stroke="#475469", title_color="#1F3B8A", icon_svg="", title_size=19, sub_size=14, top_title=False):
    if top_title:
        ty = y + 38
    elif icon_svg:
        ty = y + h // 2 + 12
    else:
        ty = y + h // 2 - (10 if subtitle else 0) + 5
    sub = f'<text x="{x + w//2}" y="{ty + 26}" text-anchor="middle" font-family=\'{FONT}\' font-size="{sub_size}" fill="#475469">{subtitle}</text>' if subtitle else ""
    return f'''<g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>
      {icon_svg}
      <text x="{x + w//2}" y="{ty}" text-anchor="middle" font-family='{FONT}' font-size="{title_size}" font-weight="700" fill="{title_color}">{title}</text>
      {sub}
    </g>'''


def arrow(x1, y1, x2, y2, label="", color="#475469", dashed=False, label_dy=-8):
    da = 'stroke-dasharray="7 5"' if dashed else ""
    mx, my = (x1 + x2) // 2, (y1 + y2) // 2 + label_dy
    mid = f"ah_{color[1:]}"
    lbl = ""
    if label:
        bw = max(len(label) * 9 + 18, 56)
        lbl = f'<rect x="{mx - bw//2}" y="{my - 14}" width="{bw}" height="24" rx="4" fill="#FFFFFF" opacity="0.95"/><text x="{mx}" y="{my + 3}" text-anchor="middle" font-family=\'{FONT}\' font-size="14" font-weight="600" fill="{color}">{label}</text>'
    return f'''<g>
      <defs><marker id="{mid}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,1 L9,5 L0,9 Z" fill="{color}"/></marker></defs>
      <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.5" {da} marker-end="url(#{mid})"/>
      {lbl}
    </g>'''


def make_diagrams():
    specs = []

    # D1: Three Proofing Pillars (Resolution -> Validation -> Verification)
    d1 = (
        card(60, 120, 275, 180, "1. Resolution", "Who claims to join?", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_person(197, 165, "#1F3B8A"))
        + card(422, 120, 275, 180, "2. Validation", "Is evidence genuine?", "#ECFDF5", "#0F756E", "#0F756E", icon_idcard(560, 165, "#0F756E"))
        + card(785, 120, 275, 180, "3. Verification", "Does caller match owner?", "#FFF7ED", "#B5540A", "#B5540A", icon_camera(922, 165, "#B5540A"))
        + arrow(335, 210, 422, 210, "Claim", "#1F3B8A", label_dy=-16)
        + arrow(697, 210, 785, 210, "Valid ID", "#0F756E", label_dy=-16)
        + arrow(560, 300, 560, 385, "All 3 Pass", "#302E82", label_dy=0)
        + card(210, 390, 700, 120, "Verified Identity Bound to Account (IAL1 / IAL2 / IAL3)", "Proofing happens at onboarding & recovery—BEFORE daily login starts", "#F2F5FA", "#475469", "#302E82", icon_shield(560, 428, "#302E82"))
        + card(140, 555, 840, 95, "Fail-Closed Rule: Missing or Spoofed Evidence Stops Enrollment", "Valid selfie on an expired or forged document -> REJECT", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "Identity Proofing: Resolution, Validation, and Verification", d1))

    # D2: History Timeline
    d2 = (
        card(55, 145, 225, 165, "Paper Era", "In-Person & Notary", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 145, 225, 165, "2000s: KBA", "Credit Bureau Quizzes", "#FEF2F2", "#991B1B", "#991B1B")
        + card(585, 145, 225, 165, "2010s: OCR + Selfie", "Remote Doc & Liveness", "#ECFDF5", "#0F756E", "#0F756E")
        + card(850, 145, 215, 165, "2020s+: mDL / VC", "Signed Gov Wallets", "#EEF2FF", "#302E82", "#302E82")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(100, 395, 920, 185, "Why Identity Proofing Evolved", "Breaches broke KBA -> phones enabled Doc+Liveness -> deepfakes push Gov Wallets", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Evolution of Remote Identity Proofing Over Four Eras", d2))

    # D3: Why It Has This Name
    d3 = (
        card(90, 145, 410, 210, "Identity", "Real-World Attributes", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_person(295, 195, "#1F3B8A"))
        + card(620, 145, 410, 210, "Proofing", "Testing Evidence Before Trust", "#ECFDF5", "#0F756E", "#0F756E", icon_shield(825, 195, "#0F756E"))
        + arrow(500, 250, 620, 250, "proved by", "#475469", label_dy=-16)
        + card(100, 425, 920, 185, "Critical Distinction: Proofing != Authentication", "Proofing binds Real Person X once | Authentication checks returning user daily", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d03_name.png", "Why 'Identity Proofing' Means Establishing Evidence Before Binding", d3))

    # D4: Where It Fits in System Design
    d4 = (
        card(130, 105, 860, 115, "1. Identity Proofing (Current Topic — Onboarding & Recovery)", "Runs once per identity creation or full credential reset -> outputs IAL claim", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 220, 560, 265, "issues initial credential", "#1F3B8A", label_dy=0)
        + card(130, 270, 860, 115, "2. Daily Authentication (Passkeys, Passwords, MFA)", "Runs on every login to verify returning user holds that bound credential", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(560, 385, 560, 430, "mints session / JWT", "#0F756E", label_dy=0)
        + card(130, 435, 860, 115, "3. Authorization (RBAC / ABAC Policies)", "Uses verified 'ial' & 'legal_country' attributes inside policy rules", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "Where Identity Proofing Sits in the Overall Security Lifecycle", d4))

    # D5: Where You Will Use It
    d5 = (
        card(85, 130, 440, 175, "Fintech & Banking KYC", "Block synthetic fraud & AML risk", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_idcard(305, 172, "#1F3B8A"))
        + card(595, 130, 440, 175, "Remote Workforce", "Verify new hire before admin ship", "#ECFDF5", "#0F756E", "#0F756E", icon_shield(815, 172, "#0F756E"))
        + card(85, 365, 440, 175, "Account Recovery (2.8)", "Safe reset when MFA is lost", "#FFF7ED", "#B5540A", "#B5540A", icon_camera(305, 407, "#B5540A"))
        + card(595, 365, 440, 175, "Trust Marketplaces", "Hosts, drivers & age checks", "#F2F5FA", "#475469", "#302E82", icon_person(815, 407, "#475469"))
        + card(170, 590, 780, 90, "Common Thread: High-Stakes Real-World Trust Decisions", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Four Primary Scenarios Requiring Strong Identity Proofing", d5))

    # D6: Before You Start — The Basics
    d6 = (
        card(85, 135, 440, 190, "Claimed Identity", "Unverified name, DOB, ID number", "#F2F5FA", "#475469", "#1F3B8A")
        + card(595, 135, 440, 190, "Authoritative Source", "Gov registry / issuer PKI / credit", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(85, 385, 440, 190, "Presentation vs Injection", "Fake printed mask vs hooked cam", "#FEF2F2", "#991B1B", "#991B1B")
        + card(595, 385, 440, 190, "Assurance Level (IAL)", "Confidence tier bound to account", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(525, 230, 595, 230, "checked vs", "#1F3B8A", label_dy=-14)
        + arrow(525, 480, 595, 480, "sets", "#0F756E", label_dy=-14)
    )
    specs.append(("d06_basics.png", "Four Essential Terms Before Designing an Identity Proofing Flow", d6))

    # D7: Three Assurance Tiers (IAL1 vs IAL2 vs IAL3)
    d7 = (
        card(65, 150, 300, 340, "IAL1 (Low)", "Self-Asserted Email / SMS", "#F2F5FA", "#475469", "#475469")
        + card(410, 150, 300, 340, "IAL2 (Substantial)", "Gov ID + Selfie Liveness", "#ECFDF5", "#0F756E", "#0F756E", icon_idcard(560, 215, "#0F756E"))
        + card(755, 150, 300, 340, "IAL3 (High)", "Supervised / Hardware eID", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_shield(905, 215, "#1F3B8A"))
        + arrow(365, 320, 410, 320) + arrow(710, 320, 755, 320)
        + card(140, 540, 840, 100, "Risk-Matched Selection: Do Not Use IAL3 for Newsletter Signup", "Match assurance cost and user friction strictly to the blast radius of a fake account", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "NIST SP 800-63 Identity Assurance Levels (IAL1, IAL2, IAL3)", d7))

    # D8: Problem It Solves (Before vs After Synthetic Identity Attack)
    d8 = (
        card(70, 115, 460, 425, "BEFORE: Stolen PII + Naive Signup", "Leaked SSN/DOB + AI selfie drains bonuses", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "Leaked PII / Fake PDF", "No cryptographic document check", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "Printed Face / Deepfake", "No 3D liveness or injection guard", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: 3-Stage Proofing Gate", "Genuine doc + live face + duplicate ID block", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "Doc Tamper & Issuer Check", "Rejects fake PDFs & screen replays", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "3D Liveness + HMAC Index", "1 real person -> max 1 account", "#FFFFFF", "#0F756E", "#0F756E")
        + card(150, 580, 820, 90, "Outcome: Synthetic Account Farms Collapse at Onboarding", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "How Identity Proofing Stops Stolen-PII & Deepfake Account Farms", d8))

    # D9: Real-Life Analogy (Airport Passport Gate)
    d9 = (
        card(60, 160, 220, 195, "Show Passport", "Matches ticket name", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_idcard(170, 207, "#1F3B8A"))
        + card(320, 160, 220, 195, "UV + NFC Chip", "Proves issuer signed", "#ECFDF5", "#0F756E", "#0F756E", icon_shield(430, 207, "#0F756E"))
        + card(580, 160, 220, 195, "Live Face Scan", "Person == Passport", "#FFF7ED", "#B5540A", "#B5540A", icon_camera(690, 207, "#B5540A"))
        + card(840, 160, 220, 195, "Boarding Pass", "Bind digital access", "#F2F5FA", "#475469", "#302E82", icon_lock(950, 207, "#475469"))
        + arrow(280, 257, 320, 257) + arrow(540, 257, 580, 257) + arrow(800, 257, 840, 257)
        + card(100, 435, 920, 155, "Where the Analogy Breaks: Machine-Speed Camera Injection", "Remote attackers hook mobile cameras instead of standing in front of an officer", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Airport Immigration Analogy: Physical Checks vs. Remote Spoofing", d9))

    # D10: The 6 Parts Architecture
    d10 = (
        card(70, 120, 300, 145, "1. Capture SDK", "App Attest + Frame Lock", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 120, 300, 145, "2. Resolution", "Normalize + Authoritative", "#F2F5FA", "#475469", "#302E82")
        + card(750, 120, 300, 145, "3. Doc Validation", "MRZ / Security / ePassport", "#ECFDF5", "#0F756E", "#0F756E")
        + card(70, 330, 300, 145, "4. Liveness + Face", "3D PAD + Template Match", "#FFF7ED", "#B5540A", "#B5540A")
        + card(410, 330, 300, 145, "5. Risk & HIL Queue", "Blind ID Index + Review", "#FEF2F2", "#991B1B", "#991B1B")
        + card(750, 330, 300, 145, "6. Binder & Vault", "Mint IAL + Purge Raw PII", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + arrow(370, 192, 410, 192) + arrow(710, 192, 750, 192)
        + arrow(220, 265, 220, 330) + arrow(370, 402, 410, 402) + arrow(710, 402, 750, 402)
        + card(180, 540, 760, 100, "Separation of Duties: Verification Evaluates Evidence; IdP Only Stores IAL Verdict", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d10_parts.png", "Six Core Components of a Production Identity Proofing Pipeline", d10))

    # D11: How the Parts Cooperate (Sequence Flow)
    d11 = (
        card(70, 110, 185, 80, "User App", "SDK + Selfie", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "Proofing API", "Orchestrator", "#F2F5FA", "#475469", "#302E82")
        + card(600, 110, 185, 80, "Doc + Liveness", "Vendor Engine", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "IdP + Vault", "Bind & Audit", "#FFF7ED", "#B5540A", "#B5540A")
        + '<line x1="162" y1="190" x2="162" y2="620" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="620" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="620" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="620" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(162, 240, 427, 240, "1. Start Session + Attest", "#1F3B8A", label_dy=-14)
        + arrow(162, 310, 692, 310, "2. Direct Upload ID + Selfie (Presigned)", "#0F756E", label_dy=-14)
        + arrow(692, 385, 427, 385, "3. Webhook: Doc Valid + Liveness 0.97 + Face Match", "#0F756E", label_dy=-14)
        + arrow(427, 455, 957, 455, "4. Check HMAC Blind ID Hash (Dedup) + Write Audit", "#B5540A", label_dy=-14)
        + arrow(957, 525, 427, 525, "5. Bind IAL2 Claim + Trigger Raw Photo Purge", "#302E82", label_dy=-14)
        + arrow(427, 595, 162, 595, "6. Account Approved -> Register Passkey / MFA", "#1F3B8A", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "End-to-End 6-Step Cooperation Across Capture, Verification, and Binding", d11))

    # D12: What Happens Inside the Tools
    d12 = (
        card(80, 140, 290, 210, "Client Attestation", "Apple App Attest / Play", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 140, 290, 210, "Proofing Vendors", "Persona / Stripe / iProov", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 140, 290, 210, "Bureau / eID PKI", "Alloy / ICAO CSCA / mDL", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(370, 245, 415, 245) + arrow(705, 245, 750, 245)
        + card(140, 425, 840, 160, "Rule: Treat Client SDK Output as Untrusted Telemetry Until Signed Webhook", "Never build custom passport OCR or liveness CV models in-house; isolate vendor webhooks in backend", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "Real-World Tool Stack From Device Attestation to Government PKI", d12))

    # D13: Code Flow
    d13 = (
        card(80, 145, 215, 150, "Check 1: Resolve", "Unique Blind ID Hash", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 145, 215, 150, "Check 2: Doc", "Valid Signature + TTL", "#ECFDF5", "#0F756E", "#0F756E")
        + card(590, 145, 215, 150, "Check 3: Bio", "Liveness >= 0.90", "#FFF7ED", "#B5540A", "#B5540A")
        + card(845, 145, 215, 150, "Bind: IAL2", "Save Audit Receipt", "#F2F5FA", "#475469", "#302E82")
        + arrow(295, 220, 335, 220) + arrow(550, 220, 590, 220) + arrow(805, 220, 845, 220)
        + card(150, 385, 820, 175, "Fail-Closed Invariant Inside evaluate_proofing()", "Any single failure raises ProofingRejectedError immediately—zero fallback to partial approval", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d13_code.png", "Code Execution Path Through Deterministic Fail-Closed Checks", d13))

    # D14: Testing & Error Handling
    d14 = (
        card(90, 140, 440, 160, "Expired / Tampered Doc", "Assert ProofingRejectedError", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 140, 440, 160, "Low Liveness (< 0.90)", "Block Deepfake / Photo Spoof", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 360, 440, 160, "Duplicate National ID Hash", "Block Sybil Multi-Account", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 360, 440, 160, "Vendor API 503 Timeout", "Queue PENDING / Manual Review", "#F2F5FA", "#475469", "#302E82")
        + card(190, 575, 740, 90, "Rule: Never Degrade IAL2 Checks to 'Auto-Pass' During Vendor Outages", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d14_testing.png", "Fail-Closed Negative Test Matrix for Identity Proofing", d14))

    # D15: Going Deeper (Raw Selfie vs Cryptographic Selective Disclosure)
    d15 = (
        card(90, 145, 420, 240, "Legacy: Raw JPEG Uploads", "High PII risk + webcam injection", "#FEF2F2", "#991B1B", "#991B1B")
        + card(610, 145, 420, 240, "Future: mDL + OpenID4VP", "Gov-signed claim, zero passport saved", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(510, 265, 610, 265, "shifts to", "#0F756E", label_dy=-16)
        + card(100, 450, 920, 150, "Deep Defense: App Attest + Presentation-Attack Detection", "Stops both physical masks at lens and virtual-camera injection on phones", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Evolution From Raw Document Scans to Cryptographic Wallets & Anti-Injection", d15))

    # D16: Common Beginner Mistakes
    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Store Raw ID Forever", "Turns breach into identity theft", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: Trust Client Booleans", "Attacker flips verified=true", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: Proof Only at Signup", "Weak SMS recovery bypasses all", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: Rely on KBA Quizzes", "Leaked on darknet years ago", "#FEF2F2", "#991B1B", "#991B1B")
        + card(200, 565, 720, 90, "Golden Rule: Verify Server-Side, Bind Proofing to Recovery, Purge Raw PII", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Classic Identity-Proofing Mistakes and How to Avoid Them", d16))

    # D17: Close Relatives
    d17 = (
        card(90, 140, 440, 195, "Identity Proofing (2.1)", "Is a real human behind account?", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 195, "KYC / AML Compliance", "Legal & sanctions screening", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(530, 237, 590, 237, "required by", "#0F756E", label_dy=-14)
        + card(90, 405, 440, 195, "Account Recovery (2.8)", "Re-proofing lost credentials", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "ABAC / Risk AuthZ (5.5)", "Gate features by 'ial' claim", "#F2F5FA", "#475469", "#302E82")
        + arrow(310, 335, 310, 405, "re-runs during", "#B5540A", label_dy=0)
        + arrow(810, 335, 810, 405, "feeds claim to", "#475469", label_dy=0)
    )
    specs.append(("d17_relatives.png", "How Identity Proofing Connects to KYC, Account Recovery, and ABAC", d17))

    # D18: Trade-offs Triangle
    d18 = (
        card(70, 140, 300, 370, "Assurance Strength", "Zero bots & synthetic fraud", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 140, 300, 370, "Signup Conversion", "Low drop-off & fast finish", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 140, 300, 370, "Privacy & Cost", "Minimal PII & dollar fee", "#FFF7ED", "#B5540A", "#B5540A")
        + card(140, 560, 840, 95, "Trade-Off Rule: Progressive Proofing Keeps Browse Free and Gates High-Risk Actions", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Trade-Off Triangle: Assurance Strength vs. Signup Drop-Off vs. PII Cost", d18))

    # D19: Interview Angles
    d19 = (
        card(80, 150, 440, 180, "Q1: Prevent Duplicate Signups?", "Salted HMAC blind-index of ID", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 150, 440, 180, "Q2: Scale 50K Signups/Hr?", "Presigned upload + async queue", "#FFF7ED", "#B5540A", "#B5540A")
        + card(80, 390, 440, 180, "Q3: Stop Deepfake Injection?", "App Attest + challenge-response", "#ECFDF5", "#0F756E", "#0F756E")
        + card(600, 390, 440, 180, "Q4: Recovery Without Weak Link?", "Match signup IAL on device loss", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d19_interview.png", "Four Core System Design Interview Questions on Identity Proofing", d19))

    # D20: Check Yourself
    d20 = (
        card(100, 130, 920, 110, "1. Can I explain Resolution, Validation, and Verification without mixing them up?", "Claim -> Genuine Evidence -> Caller Match", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. Can I distinguish Presentation Attack vs Camera Injection Attack?", "Physical mask vs hooked software feed", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 410, 920, 110, "3. Can I deduplicate users per government ID without storing raw SSNs?", "HMAC-SHA256(pepper, country + id_num)", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 550, 920, 110, "4. Can I justify progressive proofing before moving to 2.2 AuthN vs AuthZ?", "IAL1 browse -> IAL2 payout", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.2", d20))

    # D21: Sources
    d21 = (
        card(80, 160, 290, 220, "NIST SP 800-63A", "IAL1 / IAL2 / IAL3 Standard", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "ISO 30107-3 & 18013-5", "PAD Liveness & Mobile DL", "#FFF7ED", "#B5540A", "#B5540A")
        + card(750, 160, 290, 220, "FIDO IDV & OpenID4VP", "Binding & Selective Wallets", "#ECFDF5", "#0F756E", "#0F756E")
        + card(160, 450, 800, 130, "Authoritative Specifications Grounding Identity Proofing", "US Federal IAL Standards + Biometric ISO Standards + Verifiable Wallet Protocols", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Three Authoritative Standard Families Behind Identity Proofing", d21))

    return specs


async def render_all():
    specs = make_diagrams()
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1120, "height": 740}, device_scale_factor=1)
        for fname, title, body in specs:
            svg = svg_wrap(title, body)
            html = f"<!DOCTYPE html><html><body style='margin:0;padding:0;background:#fff;'>{svg}</body></html>"
            await page.set_content(html)
            raw_png = OUT_DIR / f"_raw_{fname}"
            final_png = OUT_DIR / fname
            await page.screenshot(path=str(raw_png), full_page=False)
            trim(raw_png)
            # Save at 200 DPI so 1120x740 embeds at ~403pt x 266pt (<= 411x288pt per Rule 49)
            with Image.open(raw_png) as im:
                im.convert("RGB").save(final_png, format="PNG", dpi=(200, 200), optimize=True)
            raw_png.unlink(missing_ok=True)
        await browser.close()
    print(f"Rendered {len(specs)} conceptual PNGs at 1120x740 (200 DPI -> 403x266pt) in {OUT_DIR}")


if __name__ == "__main__":
    asyncio.run(render_all())
