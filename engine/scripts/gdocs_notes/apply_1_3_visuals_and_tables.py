import json
import os
import re
import shutil
import subprocess
import sys

GDOCS = shutil.which("gdocs") or "gdocs"

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
PASS1_JSON = os.path.join(SCRATCH, "live_1_3_pass1.json")
IMG_DIR = os.path.join(SCRATCH, "sec_1_3_imgs")

IMG_FILES = {
    "[[IMG_01]]": "d01_concept.png",
    "[[IMG_02]]": "d02_history.png",
    "[[IMG_03]]": "d03_name.png",
    "[[IMG_04]]": "d04_fit.png",
    "[[IMG_05]]": "d05_where_used.png",
    "[[IMG_06]]": "d06_basics.png",
    "[[IMG_07]]": "d07_meaning.png",
    "[[IMG_08]]": "d08_problem.png",
    "[[IMG_09]]": "d09_analogy.png",
    "[[IMG_10]]": "d10_parts.png",
    "[[IMG_11]]": "d11_cooperate.png",
    "[[IMG_12]]": "d12_tools.png",
    "[[IMG_13]]": "d13_code.png",
    "[[IMG_14]]": "d14_testing.png",
    "[[IMG_15]]": "d15_deeper.png",
    "[[IMG_16]]": "d16_mistakes.png",
    "[[IMG_17]]": "d17_relatives.png",
    "[[IMG_18]]": "d18_tradeoffs.png",
    "[[IMG_19]]": "d19_interview.png",
    "[[IMG_20]]": "d20_check.png",
    "[[IMG_21]]": "d21_sources.png",
}

TABLES = {
    "[[TBL_02]]": {
        "widths": "120,240,338",
        "data": [
            ["Era", "Identity Model", "Limitation Solved by Three-Plane IAM"],
            ["1990s", "Single corporate AD / LDAP directory", "Only covered employees on office LAN; no external signups or microservice identities"],
            ["2000s", "Ad-hoc app user tables + shared DB passwords", "Duplicated auth bugs across apps; static service secrets leaked across repos"],
            ["2010s", "OIDC/SAML SSO + early CIAM SaaS + IAM Roles", "Separated human login from app code, but workloads still relied on long-lived API keys"],
            ["Modern", "Three-plane IAM (Workforce + Customer + Workload)", "Dedicated IdP, MFA, lifecycle, and short-lived cryptographic tokens per caller plane"],
        ],
    },
    "[[TBL_03]]": {
        "widths": "150,240,308",
        "data": [
            ["Plane Name", "Literal Meaning of the Actor", "Why It Cannot Share Another Plane's Store"],
            ["Workforce IAM", "Employees, contractors, internal operators", "Lifecycle tied to HRIS (hire/terminate), hardware MFA, and internal RBAC/ABAC"],
            ["Customer IAM (CIAM)", "External B2C/B2B end-users of the product", "Self-service signup, millions of accounts, social login, consent, and tenant isolation"],
            ["Workload IAM", "Services, pods, jobs, CI runners, AI agents", "No human browser or password; uses mTLS SPIFFE IDs, cloud OIDC, and short TTLs"],
        ],
    },
    "[[TBL_10]]": {
        "widths": "140,240,318",
        "data": [
            ["Part", "Primary Responsibility", "Concrete Example"],
            ["Workforce IdP", "Authenticates staff and syncs HR lifecycle", "Okta / Microsoft Entra ID synced with Workday via SCIM"],
            ["Customer IdP (CIAM)", "Handles public signup, social login, and B2B SSO", "Auth0 / AWS Cognito / Clerk issuing customer JWTs"],
            ["Workload Attestor", "Verifies node/pod identity and mints SVIDs/tokens", "SPIRE Server + Agent or AWS EKS IRSA / GCP WIF"],
            ["Plane-Aware PEP", "Checks token issuer matches the route's plane", "API Gateway rejecting a CIAM issuer on /admin/* routes"],
            ["Scoped PDP / Policy", "Evaluates plane-specific claims and context", "OPA verifying workforce MFA=true or workload SPIFFE ID"],
            ["Short-Lived Secret Broker", "Exchanges identity tokens for temporary DB/API creds", "HashiCorp Vault / AWS STS issuing 15-minute leases"],
        ],
    },
    "[[TBL_13]]": {
        "widths": "110,270,318",
        "data": [
            ["Line(s)", "Code Snippet", "What It Enforces"],
            ["1-2", "from dataclasses import dataclass; import time", "Imports lightweight data model and epoch clock"],
            ["4-8", "TRUSTED_ISSUERS = {'workforce': ..., 'customer': ..., 'workload': ...}", "Maps each identity plane to its single authoritative issuer URL"],
            ["10-12", "@dataclass class Token: plane; iss; sub; exp; mfa=False", "Represents normalized verified claims passed into the PEP"],
            ["14", "def authorize_plane(tok: Token, required_plane: str)", "Entry point for route-level plane isolation"],
            ["15-16", "if tok.exp < int(time.time()): raise PermissionError(...)", "Rejects expired tokens immediately (fail closed)"],
            ["17-18", "if tok.iss != TRUSTED_ISSUERS.get(required_plane): ...", "Blocks cross-plane token confusion even if signature is valid"],
            ["19-20", "if required_plane == 'workforce' and not tok.mfa: ...", "Enforces stricter hardware/MFA assurance on Workforce routes"],
            ["21", "return True", "Permits request only after all plane invariants hold"],
            ["Usage", "authorize_plane(cust_tok, 'workforce')", "Raises PermissionError('cross-plane issuer mismatch') at once"],
        ],
    },
    "[[TBL_14]]": {
        "widths": "170,230,298",
        "data": [
            ["Failure Mode", "Required Fail-Closed Behavior", "Verification Test"],
            ["Unknown or mismatched iss", "Return 401/403 immediately; never guess plane", "Pass valid customer JWT to workforce admin endpoint -> PermissionError"],
            ["Missing MFA on Workforce", "Deny privileged action even with valid password", "Pass workforce token with mfa=False -> PermissionError"],
            ["Expired workload SVID/JWT", "Block RPC and force local agent re-attestation", "Pass tok.exp < now -> PermissionError('token expired')"],
            ["SCIM deprovision lag", "Revoke refresh tokens + push webhook on HR exit", "Disable user in HRIS mock -> verify session rejected within SLA"],
        ],
    },
    "[[TBL_18]]": {
        "widths": "150,180,180,188",
        "data": [
            ["Approach", "Best For", "Strength", "Trade-Off"],
            ["Single shared IdP for all", "Tiny early-stage internal prototype", "Fastest initial setup", "Blast radius, schema clash, and noisy-neighbor rate limits"],
            ["Two planes (Human + Workload)", "Small B2B SaaS with few staff", "Separates machine certs from human logins", "Staff and customer policies still collide if tenants grow"],
            ["Three planes (Workforce / CIAM / Workload)", "Production SaaS & multi-service orgs", "Clean lifecycle, MFA, scale, and blast-radius isolation", "Three IdP/attestation configs and cross-plane PEP rules"],
            ["Zero-static-secret Workload IAM", "Kubernetes, multi-cloud, microservices", "No leaked API keys; auto-rotated short TTLs", "Requires SPIRE/cloud OIDC plumbing and clock sync"],
            ["B2B Federated CIAM", "Enterprise SaaS customers", "Customers use their own Okta/Entra to log into your app", "Must map external SAML/OIDC groups safely to tenant roles"],
        ],
    },
    "[[TBL_21]]": {
        "widths": "190,210,298",
        "data": [
            ["Source", "Focus Area", "Key Takeaway"],
            ["NIST SP 800-63B / 800-207", "Assurance levels & Zero Trust", "Separate identity assurance and verify every caller per request"],
            ["Okta / Auth0 CIAM vs Workforce", "Human identity plane separation", "Never mix employee HR directories with external consumer signups"],
            ["SPIFFE / SPIRE Specification", "Workload identity & SVIDs", "Cryptographic short-lived workload IDs replace static API secrets"],
            ["OWASP API Security Top 10", "Broken Auth & Function-Level AuthZ", "Enforce issuer, audience, and plane checks on every endpoint"],
        ],
    },
}


def run(cmd):
    if cmd[0] == "gdocs":
        cmd = [GDOCS] + cmd[1:]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", shell=False)
    if res.returncode != 0:
        print("FAILED CMD:", " ".join(cmd), file=sys.stderr)
        print("STDOUT:", res.stdout, file=sys.stderr)
        print("STDERR:", res.stderr, file=sys.stderr)
        sys.exit(1)
    return res.stdout


def main():
    with open(PASS1_JSON, "r", encoding="utf-8") as f:
        d = json.load(f)
    body = d.get("body", d).get("content", [])

    placeholders = []
    existing_tables = sum(1 for el in body if "table" in el)
    for el in body:
        if "paragraph" in el:
            txt = "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", [])).rstrip("\n")
            if re.fullmatch(r"\[\[(IMG|TBL)_\d+\]\]", txt):
                placeholders.append((el["startIndex"], el["endIndex"], txt))

    print(f"Found {len(placeholders)} placeholders (existing tables: {existing_tables}). Processing highest index -> lowest...")
    placeholders.sort(key=lambda x: x[0], reverse=True)

    for idx, (start, end, tag) in enumerate(placeholders, 1):
        # Delete our own temporary placeholder characters (leaving the paragraph newline at start)
        run(["gdocs", "mutate", "delete", DOC_ID, str(start), str(end - 1), "--confirm", "--tab", TAB_ID])
        if tag.startswith("[[IMG_"):
            img_path = os.path.join(IMG_DIR, IMG_FILES[tag])
            run(["gdocs", "mutate", "insert-image-from-file", DOC_ID, img_path, "--index", str(start), "--tab", TAB_ID])
            print(f"[{idx}/{len(placeholders)}] Inserted image {tag} at {start}")
        else:
            tbl = TABLES[tag]
            ops_file = os.path.join(SCRATCH, f"_tmp_{tag.strip('[]')}.json")
            with open(ops_file, "w", encoding="utf-8") as f:
                json.dump([{"op": "insert-table", "table_data": tbl["data"], "table_header_bold": True}], f)
            run(["gdocs", "mutate", "batch", DOC_ID, "-f", ops_file, "--index", str(start), "--tab", TAB_ID])
            print(f"[{idx}/{len(placeholders)}] Inserted table {tag} ({len(tbl['data'])}x{len(tbl['data'][0])}) at {start}")

    # Set column widths on the 7 newly inserted tables (now tables 50..56 in document order)
    tbl_tags_in_doc_order = ["[[TBL_02]]", "[[TBL_03]]", "[[TBL_10]]", "[[TBL_13]]", "[[TBL_14]]", "[[TBL_18]]", "[[TBL_21]]"]
    for offset, tag in enumerate(tbl_tags_in_doc_order, 1):
        t_num = existing_tables + offset
        run(["gdocs", "mutate", "style-table-columns", DOC_ID, "--table", str(t_num), "--col-widths", TABLES[tag]["widths"], "--tab", TAB_ID])
        print(f"Set column widths for Table {t_num} ({tag}): {TABLES[tag]['widths']}")

    pass2_json = os.path.join(SCRATCH, "live_1_3_pass2.json")
    out = run(["gdocs", "readonly", "dump-body", DOC_ID, "--tab", TAB_ID])
    with open(pass2_json, "w", encoding="utf-8") as f:
        f.write(out)
    print("PASS 2 COMPLETE! Dumped live_1_3_pass2.json.")


if __name__ == "__main__":
    main()
