import asyncio
import sys
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

sys.stdout.reconfigure(encoding="utf-8")

OUT_DIR = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\sec_1_3_imgs"
)
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT = '-apple-system, "Segoe UI", Helvetica, Arial, sans-serif'

# Reusable minimalist SVG icon helpers (Rule 47: icons + 1-2 word labels, never sentence boxes)
def icon_person(x, y, color="#1F3B8A"):
    return f'''<g transform="translate({x},{y})">
      <circle cx="0" cy="-12" r="9" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <path d="M-15,14 C-15,2 15,2 15,14 Z" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
    </g>'''

def icon_badge(x, y, color="#1F3B8A"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-14" y="-12" width="28" height="24" rx="4" fill="{color}" opacity="0.15" stroke="{color}" stroke-width="2"/>
      <circle cx="-4" cy="-2" r="4" fill="{color}"/>
      <line x1="4" y1="-4" x2="10" y2="-4" stroke="{color}" stroke-width="2"/>
      <line x1="4" y1="3" x2="10" y2="3" stroke="{color}" stroke-width="2"/>
    </g>'''

def icon_phone(x, y, color="#0F756E"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-10" y="-16" width="20" height="32" rx="4" fill="{color}" opacity="0.15" stroke="{color}" stroke-width="2"/>
      <line x1="-4" y1="11" x2="4" y2="11" stroke="{color}" stroke-width="2"/>
    </g>'''

def icon_server(x, y, color="#B5540A"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-15" y="-14" width="30" height="11" rx="3" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <rect x="-15" y="2" width="30" height="11" rx="3" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <circle cx="-8" cy="-8.5" r="2" fill="{color}"/>
      <circle cx="-8" cy="7.5" r="2" fill="{color}"/>
    </g>'''

def icon_lock(x, y, color="#475469"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-11" y="-4" width="22" height="16" rx="3" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <path d="M-6,-4 V-10 A6,6 0 0,1 6,-10 V-4" fill="none" stroke="{color}" stroke-width="2"/>
    </g>'''

def svg_wrap(title, body_svg, w=1120, h=740):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" fill="#FFFFFF"/>
  <text x="{w//2}" y="46" text-anchor="middle" font-family='{FONT}' font-size="26" font-weight="700" fill="#1F3B8A">{title}</text>
  {body_svg}
</svg>'''

def card(x, y, w, h, title, subtitle="", fill="#F2F5FA", stroke="#475469", title_color="#1F3B8A", icon_svg="", top_title=False):
    ty = y + (44 if top_title else (82 if icon_svg else h // 2 - (10 if subtitle else 0)))
    sub = f'<text x="{x + w//2}" y="{ty + 28}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475469">{subtitle}</text>' if subtitle else ""
    return f'''<g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>
      {icon_svg}
      <text x="{x + w//2}" y="{ty}" text-anchor="middle" font-family='{FONT}' font-size="20" font-weight="700" fill="{title_color}">{title}</text>
      {sub}
    </g>'''

def arrow(x1, y1, x2, y2, label="", color="#475469", dashed=False):
    da = 'stroke-dasharray="7 5"' if dashed else ""
    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
    lbl = ""
    if label:
        lbl = f'<rect x="{mx - len(label)*4.5 - 8}" y="{my - 14}" width="{len(label)*9 + 16}" height="24" rx="4" fill="#FFFFFF"/><text x="{mx}" y="{my + 4}" text-anchor="middle" font-family=\'{FONT}\' font-size="15" font-weight="600" fill="{color}">{label}</text>'
    return f'''<g>
      <defs><marker id="ah_{color[1:]}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,1 L9,5 L0,9 Z" fill="{color}"/></marker></defs>
      <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.5" {da} marker-end="url(#ah_{color[1:]})"/>
      {lbl}
    </g>'''

def make_diagrams():
    specs = []

    # D1: Three Identity Worlds (Concept)
    d1 = (
        card(70, 110, 300, 190, "Workforce IAM", "Employees & Admins", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_badge(220, 155, "#1F3B8A"))
        + card(410, 110, 300, 190, "Customer IAM (CIAM)", "Public Users & Signups", "#ECFDF5", "#0F756E", "#0F756E", icon_phone(560, 155, "#0F756E"))
        + card(750, 110, 300, 190, "Workload IAM", "Services, Pods & Jobs", "#FFF7ED", "#B5540A", "#B5540A", icon_server(900, 155, "#B5540A"))
        + arrow(220, 300, 480, 410, "HR / IdP", "#1F3B8A")
        + arrow(560, 300, 560, 410, "Passkey / Social", "#0F756E")
        + arrow(900, 300, 640, 410, "mTLS / OIDC", "#B5540A")
        + card(310, 415, 500, 120, "Shared Policy & Audit Core", "Different Trust Paths, Same Authorization Rules", "#F2F5FA", "#475469", "#302E82", icon_lock(560, 455))
        + card(140, 585, 840, 95, "Key Contrast: Scale vs. Blast Radius", "Workforce = High Privilege | Customer = Millions of Users | Workload = High Frequency", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "Three Distinct Identity Worlds in One System", d1))

    # D2: History Timeline
    d2 = (
        card(60, 140, 220, 160, "1990s: Directory", "AD & LDAP (Office)", "#F2F5FA", "#475469", "#1F3B8A")
        + card(320, 140, 220, 160, "2000s: Web CIAM", "Forms & Cookies", "#ECFDF5", "#0F756E", "#0F756E")
        + card(580, 140, 220, 160, "2010s: Cloud Keys", "Static API Secrets", "#FFF7ED", "#B5540A", "#B5540A")
        + card(840, 140, 220, 160, "2020s: Zero-Trust", "OIDC + SPIFFE", "#EEF2FF", "#302E82", "#302E82")
        + arrow(280, 220, 320, 220) + arrow(540, 220, 580, 220) + arrow(800, 220, 840, 220)
        + card(120, 390, 880, 190, "Why One Model Split Into Three", "Employees needed SSO + offboarding; Customers needed self-signup + scale; Workloads needed short-lived keys", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Evolution From One Directory to Three IAM Models", d2))

    # D3: Name Breakdown
    d3 = (
        card(70, 150, 300, 220, "Workforce", "Inside the Org", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_badge(220, 200, "#1F3B8A"))
        + card(410, 150, 300, 220, "Customer", "Outside Users", "#ECFDF5", "#0F756E", "#0F756E", icon_phone(560, 200, "#0F756E"))
        + card(750, 150, 300, 220, "Workload", "Non-Human Code", "#FFF7ED", "#B5540A", "#B5540A", icon_server(900, 200, "#B5540A"))
        + card(140, 440, 840, 170, "Naming Rule of Thumb", "Name comes from WHO holds the credential—not which server runs the check", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d03_name.png", "Why the Three Names Follow Who Acts", d3))

    # D4: Where It Fits (System Design Layers)
    d4 = (
        card(160, 100, 800, 110, "1. Requirements", "Who are the actors? (Staff, Shoppers, Services)", "#F2F5FA", "#475469", "#475469")
        + card(160, 240, 800, 130, "2. High-Level Design (Current Level)", "Separate IdPs, Edge Gateways, Workload Mesh", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + card(160, 400, 800, 110, "3. Application Architecture", "Token validation, tenant isolation, RBAC/ABAC", "#F2F5FA", "#475469", "#475469")
        + card(160, 540, 800, 110, "4. Low-Level Design", "Middleware filters, JWT claims, key rotation", "#F2F5FA", "#475469", "#475469")
        + arrow(560, 210, 560, 240) + arrow(560, 370, 560, 400) + arrow(560, 510, 560, 540)
    )
    specs.append(("d04_fit.png", "Where Identity Separation Sits in System Design", d4))

    # D5: Where You Will Use It
    d5 = (
        card(80, 130, 300, 180, "Admin Portal", "Workforce SSO", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 130, 300, 180, "Mobile / Web App", "Customer CIAM", "#ECFDF5", "#0F756E", "#0F756E")
        + card(740, 130, 300, 180, "Microservice Mesh", "Workload SPIFFE", "#FFF7ED", "#B5540A", "#B5540A")
        + card(80, 410, 960, 180, "Anti-Pattern: Mixing All Three", "Putting customers in Employee AD or giving pods human passwords breaks scale & security", "#FEE2E2", "#991B1B", "#991B1B")
        + arrow(230, 310, 230, 410, "Never mix", "#991B1B", True)
        + arrow(560, 310, 560, 410, "Never mix", "#991B1B", True)
        + arrow(890, 310, 890, 410, "Never mix", "#991B1B", True)
    )
    specs.append(("d05_where_used.png", "Three Separate Planes vs. Dangerous Mixing", d5))

    # D6: Basics Concept Map
    d6 = (
        card(90, 120, 280, 140, "Principal", "Actor requesting access", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(420, 120, 280, 140, "Credential", "Password / Passkey / Cert", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 120, 280, 140, "Lifecycle", "Join -> Move -> Leave", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(370, 190, 420, 190, "presents") + arrow(700, 190, 750, 190, "governed by")
        + card(180, 370, 340, 160, "Blast Radius", "Damage if leaked", "#FEE2E2", "#991B1B", "#991B1B")
        + card(600, 370, 340, 160, "TTL (Lifetime)", "Hours vs. Minutes", "#F2F5FA", "#475469", "#302E82")
        + arrow(560, 260, 350, 370, "limits") + arrow(560, 260, 770, 370, "shortens")
    )
    specs.append(("d06_basics.png", "Core Vocabulary Linking Principals, Credentials and TTL", d6))

    # D7: What It Means (3 Pillars)
    d7 = (
        card(80, 150, 300, 360, "Workforce", "HR-Driven + MFA + SAML", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_badge(230, 210))
        + card(410, 150, 300, 360, "Customer", "Self-Service + Passkeys", "#ECFDF5", "#0F756E", "#0F756E", icon_phone(560, 210))
        + card(740, 150, 300, 360, "Workload", "Zero-Secret Attestation", "#FFF7ED", "#B5540A", "#B5540A", icon_server(890, 210))
        + card(140, 550, 840, 100, "Core Meaning", "Match identity lifecycle, credential strength, and scale to the actor type", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Different Source of Truth for Each Identity Class", d7))

    # D8: Problem It Solves (Before vs After)
    d8 = (
        card(60, 120, 460, 480, "Before: One Shared Login Pool", "Staff + Users + API Keys in 1 DB", "#FEE2E2", "#991B1B", "#991B1B", top_title=True)
        + card(100, 260, 380, 90, "Ex-Employee Still Active", "No HR SCIM kill-switch", "#FFFFFF", "#991B1B", "#991B1B")
        + card(100, 380, 380, 90, "Leaked Pod API Key", "Never expires; full DB access", "#FFFFFF", "#991B1B", "#991B1B")
        + arrow(520, 360, 600, 360, "Split", "#1F3B8A")
        + card(600, 120, 460, 480, "After: Three Isolated Planes", "Tailored Lifecycle & Blast Radius", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(640, 260, 380, 90, "HR Terminates -> Instant Revoke", "SCIM kills Workforce session", "#FFFFFF", "#0F756E", "#0F756E")
        + card(640, 380, 380, 90, "Pod SVID Expires in 15m", "Zero static secret to steal", "#FFFFFF", "#0F756E", "#0F756E")
    )
    specs.append(("d08_problem.png", "Before vs. After: Separating Mixed Identity Pools", d8))

    # D9: Real-Life Analogy (Airport)
    d9 = (
        card(70, 150, 300, 320, "Airport Crew", "Workforce Badge", "#EEF2FF", "#1F3B8A", "#1F3B8A", icon_badge(220, 210))
        + card(410, 150, 300, 320, "Passengers", "Customer Boarding Pass", "#ECFDF5", "#0F756E", "#0F756E", icon_phone(560, 210))
        + card(750, 150, 300, 320, "Baggage Carts", "Workload Transponder", "#FFF7ED", "#B5540A", "#B5540A", icon_server(900, 210))
        + card(120, 520, 880, 120, "Airport Analogy", "You never give a passenger a crew cockpit key, and baggage carts don't type passwords", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Airport Security Analogy for the Three Identity Types", d9))

    # D10: The Parts
    d10 = (
        card(60, 120, 310, 150, "Workforce IdP + SCIM", "Okta / Entra + HR Sync", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(405, 120, 310, 150, "CIAM Directory", "Auth0 / Cognito + Passkeys", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 120, 310, 150, "Workload Attestor", "SPIRE / Cloud STS", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(215, 270, 450, 380) + arrow(560, 270, 560, 380) + arrow(905, 270, 670, 380)
        + card(220, 380, 680, 140, "Policy & Audit Layer", "RBAC/ABAC Engine + Unified Audit Log", "#F2F5FA", "#475469", "#302E82")
        + card(220, 560, 680, 100, "Protected Resources", "Admin APIs | Customer APIs | Internal DBs", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 520, 560, 560)
    )
    specs.append(("d10_parts.png", "Six Core Building Blocks Across All Three IAM Planes", d10))

    # D11: How Parts Cooperate (Sequence)
    d11 = (
        card(70, 110, 210, 80, "1. HR / User / K8s", "Trigger", "#F2F5FA", "#475469", "#1F3B8A")
        + card(330, 110, 210, 80, "2. Plane IdP", "Issue Cred", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 110, 210, 80, "3. PEP Gateway", "Verify Token", "#ECFDF5", "#0F756E", "#0F756E")
        + card(850, 110, 210, 80, "4. PDP & Audit", "Allow + Log", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(280, 150, 330, 150) + arrow(540, 150, 590, 150) + arrow(800, 150, 850, 150)
        + card(90, 270, 940, 110, "Workforce Flow", "HR creates employee -> SCIM provisions Okta -> OIDC JWT -> Admin PEP", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(90, 410, 940, 110, "Customer Flow", "User signs up -> WebAuthn Passkey -> CIAM JWT -> Public API Gateway", "#ECFDF5", "#0F756E", "#0F756E")
        + card(90, 550, 940, 110, "Workload Flow", "K8s starts pod -> SPIRE verifies node -> 15m SVID cert -> mTLS Peer", "#FFF7ED", "#B5540A", "#B5540A")
    )
    specs.append(("d11_cooperate.png", "End-to-End Runtime Flow for Workforce, Customer and Workload", d11))

    # D12: Inside the Tools
    d12 = (
        card(80, 140, 290, 200, "Entra / Okta", "SAML + SCIM 2.0", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 140, 290, 200, "Cognito / Auth0", "PKCE + WebAuthn", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 140, 290, 200, "SPIRE / AWS STS", "X.509 SVID / OIDC", "#FFF7ED", "#B5540A", "#B5540A")
        + card(120, 430, 880, 180, "Under the Hood", "Same JWT/X.509 verification math at the PEP—different issuer (iss) & claim rules", "#F2F5FA", "#475469", "#302E82")
        + arrow(225, 340, 350, 430) + arrow(560, 340, 560, 430) + arrow(895, 340, 770, 430)
    )
    specs.append(("d12_tools.png", "How Real Tools Map to the Three Identity Planes", d12))

    # D13: Code Map
    d13 = (
        card(90, 140, 280, 150, "Actor Class", "Workforce / Customer / Workload", "#F2F5FA", "#475469", "#1F3B8A")
        + card(420, 140, 280, 150, "verify_issuer()", "Checks trusted plane", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(750, 140, 280, 150, "authorize_plane()", "Enforces scope & TTL", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(370, 215, 420, 215) + arrow(700, 215, 750, 215)
        + card(180, 380, 760, 170, "Code Guardrail", "Customer token hitting Admin route -> Rejected immediately even if signature is valid", "#FEE2E2", "#991B1B", "#991B1B")
    )
    specs.append(("d13_code.png", "How the Python Validator Separates Three Token Issuers", d13))

    # D14: Error Handling & Testing
    d14 = (
        card(120, 120, 880, 110, "Rule: Fail Closed on Cross-Plane Confusion", "Unknown issuer or expired workload token -> Deny immediately", "#FEE2E2", "#991B1B", "#991B1B")
        + card(80, 310, 300, 220, "Test 1: Workforce", "Reject missing MFA", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 310, 300, 220, "Test 2: Customer", "Reject admin scope", "#ECFDF5", "#0F756E", "#0F756E")
        + card(740, 310, 300, 220, "Test 3: Workload", "Reject expired SVID", "#FFF7ED", "#B5540A", "#B5540A")
        + arrow(230, 230, 230, 310) + arrow(560, 230, 560, 310) + arrow(890, 230, 890, 310)
    )
    specs.append(("d14_testing.png", "Three Mandatory Cross-Plane Rejection Tests", d14))

    # D15: Going Deeper (AI Agents & JIT)
    d15 = (
        card(80, 150, 280, 190, "Human Principal", "Delegating user", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(420, 150, 280, 190, "Workload / Agent", "Acting service", "#FFF7ED", "#B5540A", "#B5540A")
        + card(760, 150, 280, 190, "Downstream API", "Narrowed scope", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(360, 245, 420, 245, "OBO Token") + arrow(700, 245, 760, 245, "act claim")
        + card(140, 420, 840, 150, "Advanced Pattern: On-Behalf-Of (RFC 8693)", "Combines human accountability + workload identity + 5-minute JIT privileges", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Composite Identity: Human + Workload On-Behalf-Of Chain", d15))

    # D16: Common Mistakes
    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Customer in AD", "Slow sync + licensing explosion", "#FEE2E2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: Shared API Key", "No attribution + huge blast radius", "#FEE2E2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: No SCIM Offboard", "Ghost accounts stay active", "#FEE2E2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: 30-Day Pod JWT", "Stolen token lives for weeks", "#FEE2E2", "#991B1B", "#991B1B")
        + card(200, 560, 720, 90, "Golden Rule: Isolate Issuers, Shorten Machine TTLs", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Classic Identity-Plane Mistakes", d16))

    # D17: Close Relatives
    d17 = (
        card(90, 140, 440, 200, "Identity Type", "Workforce / Customer / Workload", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 200, "Federation & Zero-Trust", "OIDC / SAML / SPIFFE", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(530, 240, 590, 240, "chooses")
        + card(90, 410, 440, 200, "AuthZ Model", "RBAC / ABAC / ReBAC", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 410, 440, 200, "PAM / JIT", "Time-boxed admin access", "#F2F5FA", "#475469", "#302E82")
        + arrow(310, 340, 310, 410, "feeds") + arrow(810, 340, 810, 410, "enforces")
    )
    specs.append(("d17_relatives.png", "How Identity Classes Connect to Neighboring Security Concepts", d17))

    # D18: Trade-offs (3-Plane Spectrum)
    d18 = (
        card(70, 140, 300, 380, "Workforce IAM", "High Control | Low Scale", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 140, 300, 380, "Customer IAM", "High Scale | Low Friction", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 140, 300, 380, "Workload IAM", "Short TTL | High Churn", "#FFF7ED", "#B5540A", "#B5540A")
        + card(140, 560, 840, 95, "Trade-Off Rule: Optimizing for one plane hurts the other two", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Compromise Triangle: Control vs. UX Scale vs. Rotation Speed", d18))

    # D19: Interview Focus Map
    d19 = (
        card(80, 150, 440, 180, "Q1: Why not 1 DB for all?", "Scale, HR sync & blast radius", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 150, 440, 180, "Q2: How do pods auth?", "SPIFFE / Cloud STS (no secrets)", "#FFF7ED", "#B5540A", "#B5540A")
        + card(80, 390, 440, 180, "Q3: Employee leaves?", "HR -> SCIM -> token kill", "#ECFDF5", "#0F756E", "#0F756E")
        + card(600, 390, 440, 180, "Q4: B2B SaaS multi-tenant?", "Workforce SSO + CIAM hybrid", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d19_interview.png", "Four Core Design Interview Angles for Identity Planes", d19))

    # D20: Check Yourself
    d20 = (
        card(100, 130, 920, 110, "1. Can I name the source of truth for each of the 3 planes?", "HRIS | Self-Signup | Orchestrator", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 270, 920, 110, "2. Can I explain why workloads should never hold static API keys?", "Leak blast radius + zero rotation", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 410, 920, 110, "3. Can I design a cross-plane PEP rejection check?", "Separate iss + audience + TTL", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 550, 920, 110, "4. Can I spot B2B SaaS Workforce-vs-Customer overlap?", "Enterprise IdP federation into CIAM", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 1.4", d20))

    # D21: Sources
    d21 = (
        card(80, 160, 290, 220, "NIST SP 800-63", "Digital Identity & Proofing", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "SPIFFE / CNCF", "Workload Identity Spec", "#FFF7ED", "#B5540A", "#B5540A")
        + card(750, 160, 290, 220, "RFC 7643 / 8693", "SCIM & Token Exchange", "#ECFDF5", "#0F756E", "#0F756E")
        + card(160, 450, 800, 130, "Primary Standards Behind This Note", "Government guidelines + Cloud-native specs + IETF RFCs", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Three Authoritative Standard Families Behind This Note", d21))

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
            # Save with 200 DPI so 1120x740 embeds at ~403pt x 266pt (<= 411x288pt per Rule 49!)
            with Image.open(raw_png) as im:
                im.convert("RGB").save(final_png, format="PNG", dpi=(200, 200), optimize=True)
            raw_png.unlink(missing_ok=True)
        await browser.close()
    print(f"Rendered {len(specs)} conceptual PNGs at 1120x740 (200 DPI -> 403x266pt) in {OUT_DIR}")


if __name__ == "__main__":
    asyncio.run(render_all())
