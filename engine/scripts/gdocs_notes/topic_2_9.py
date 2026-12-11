import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_engine import BatchNoteBuilder, run_topic_pipeline
from svg_helpers import svg_wrap, card, arrow, icon_person, icon_shield, icon_key, icon_lock, icon_server

TOPIC_CODE = "2.9"
HEADING_TITLE = "2.9 OS, SSH, Kerberos and database authentication"
SLUG = "2_9"
CAT_TABLE_IDX = 1
CAT_ROW_IDX = 9


def build_note():
    b = BatchNoteBuilder()

    b.add_h1(HEADING_TITLE)
    b.add_body([
        ("Source attribution:", True),
        (" Derived from IETF RFC 4120 (Kerberos v5), RFC 4252 (SSH Authentication Protocol), RFC 5802 / RFC 7677 (SCRAM-SHA-256 Database Authentication), and Linux-PAM / AWS RDS IAM Authentication Specifications.", False),
    ])

    # Step 1
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Infrastructure authentication governs how humans and services log into ", False),
        ("operating systems (Linux PAM / Windows LSA), remote shells (SSH), enterprise directory networks (Kerberos / Active Directory), and databases (PostgreSQL SCRAM-SHA-256 or short-lived cloud IAM tokens)", True),
        (". ", False),
        ("That is, security does not stop at your HTTP API gateway: every engineer who SSHs to a production box, joins a Windows domain, or opens a PostgreSQL TCP socket relies on non-HTTP authentication protocols.", False),
    ])
    b.add_body([
        ("Each layer solves its own trust constraint: Linux ", False),
        ("PAM", True),
        (" separates login verification from ", False),
        ("sudo", True),
        (" privilege elevation; ", False),
        ("SSH", True),
        (" uses asymmetric Ed25519 keypairs or short-lived ", False),
        ("SSH Certificates", True),
        (" so private secrets never leave your laptop; ", False),
        ("Kerberos", True),
        (" uses symmetric-key ", False),
        ("tickets", True),
        (" via a Key Distribution Center (KDC) without sending passwords across the LAN; and modern ", False),
        ("databases", True),
        (" replace legacy clear-password/MD5 auth with ", False),
        ("SCRAM-SHA-256", True),
        (" challenge-response or ephemeral TLS/IAM auth.", False),
    ])
    b.add_body([
        ("Why this matters so much:", True),
        (" attackers pivot immediately after breaching a web app toward databases, jump hosts, and domain controllers. ", False),
        ("By this I mean, static root SSH keys copied into 200 servers or shared PostgreSQL superuser passwords turn one compromised server into total cluster takeover.", False),
    ])
    b.add_diagram(1, "Four infrastructure auth layers: Linux PAM, SSH Certificates, Kerberos KDC tickets, and DB SCRAM/IAM")
    b.add_callout("Key idea:", "Never ship long-lived shared SSH keys or plaintext DB passwords onto fleets; prefer ephemeral SSH certificates, Kerberos short tickets (or Passkeys), and SCRAM-SHA-256 / cloud IAM auth over TLS.")

    # Step 2
    b.add_h2("2. History and origin")
    b.add_body([
        ("Why it was created:", True),
        (" early 1980s Unix networks relied on ", False),
        ("rlogin / telnet / FTP", True),
        (", broadcasting plaintext passwords in clear TCP packets over campus Ethernet where any student running a packet sniffer stole root access.", False),
    ])
    b.add_body([
        ("What came before:", True),
        (" MIT built ", False),
        ("Kerberos (1988)", True),
        (" inside Project Athena so workstations authenticated over untrusted LANs using encrypted tickets; Tatu Ylönen built ", False),
        ("SSH (1995)", True),
        (" after a university password-sniffer incident; ", False),
        ("Linux PAM (1995)", True),
        (" decoupled auth modules from every OS utility; and ", False),
        ("PostgreSQL 10–14 migrated default auth from weak MD5 to SCRAM-SHA-256 (RFC 7677)", True),
        (".", False),
    ])
    b.add_table(
        [
            ["Year", "Protocol / System", "Insecurity Retired"],
            ["1988", "MIT Kerberos v4 -> v5 (RFC 4120)", "Stopped sending plaintext passwords across campus LANs (`rlogin`)"],
            ["1995", "SSH-1 / SSH-2 (Tatu Ylönen)", "Replaced cleartext telnet/rsh with encrypted channels + pubkeys"],
            ["1995–1997", "Pluggable Authentication Modules (PAM)", "Ended recompiling `login`, `su`, `sshd` per auth backend"],
            ["2010–2021", "SCRAM-SHA-256 + SSH CAs + Cloud DB IAM", "Replaced MD5 DB challenges & static `authorized_keys` files"],
        ],
        [115.0, 235.0, 348.0],
    )
    b.add_diagram(2, "Four decades retiring cleartext telnet, static authorized_keys, and MD5 database logins")

    # Step 3
    b.add_h2("3. Why it has this name")
    b.add_body([
        ("Short version:", True),
        (" these four names describe the ", False),
        ("system boundaries", True),
        (" outside HTTP browsers: the OS kernel (`PAM`), remote shell (`SSH`), enterprise ticket broker (`Kerberos`), and TCP database socket (`SCRAM` / IAM).", False),
    ])
    b.add_table(
        [
            ["Name", "Origin & Meaning", "Primary Mechanism"],
            ["OS Auth (PAM / LSA)", "Pluggable Authentication Modules (Unix) / Local Security Authority (Win)", "Swappable auth stacks (`/etc/pam.d/sshd`, shadow hash, FIDO)"],
            ["SSH", "Secure Shell (encrypted terminal & port-forward tunnel)", "Ed25519 asymmetric keypair + signed short-lived SSH CA Certificates"],
            ["Kerberos", "Greek 3-headed dog guarding Hades (Client, Server, KDC!)", "Symmetric Key Distribution Center minting time-limited TGT & Service Tickets"],
            ["DB Auth (SCRAM / IAM)", "Salted Challenge Response Authentication Mechanism", "Server proves it holds hash + Client proves secret WITHOUT sending password!"],
        ],
        [155.0, 245.0, 298.0],
    )
    b.add_body([
        ("How the names connect to the idea:", True),
        (" the core invariant across all four is ", False),
        ("'zero raw reusable passwords over the wire'", True),
        (". Whether using Kerberos tickets, SSH signatures, or SCRAM proofs, eavesdropping the network wire reveals zero plaintext secrets.", False),
    ])
    b.add_callout("Caution:", "Kerberos is NOT 'dead legacy tech'—it powers almost every on-prem & hybrid Active Directory network globally, and critical flaws like 'Kerberoasting' exploit weak Service Account passwords inside TGS tickets encrypted with weak RC4.")
    b.add_diagram(3, "Three heads of Kerberos alongside OS PAM stacks, SSH Certificates, and Database SCRAM proofs")

    # Step 4
    b.add_h2("4. Where it fits in system design")
    b.add_body([
        ("Infrastructure auth underpins ", False),
        ("High-Level Network & Platform Architecture", True),
        (" (SSH Bastions / Certificate Authorities, Active Directory KDCs, RDS IAM proxies) and ", False),
        ("Low-Level Wire Protocols", True),
        (" (host-key TOFU pinning, Kerberos clock skew <= 5 min, SCRAM nonces).", False),
    ])
    b.add_table(
        [
            ["System Design Tier", "Relevance Here", "Platform Choices"],
            ["1. Requirements", "Compliance & Access", "Mandate short-lived access, zero shared root logins, and immutable audit trails"],
            ["2. High-Level Design (Focus)", "Platform Core", "Deploy ephemeral SSH CA (Teleport/Vault), AD Kerberos, and RDS IAM tokens"],
            ["3. Application Architecture", "Service-to-DB Link", "Configure Postgres connection pools for IAM/SCRAM token refresh before TTL expiry"],
            ["4. Low-Level Design", "Protocol & Host Setup", "Enforce TLS `verify-full`, disable SSH PasswordAuthentication, enable AES256 Kerberos"],
        ],
        [185.0, 145.0, 368.0],
    )
    b.add_diagram(4, "Platform design placement connecting developer bastions, AD domains, and DB auth proxies")

    # Step 5
    b.add_h2("5. Where you will use it")
    b.add_table(
        [
            ["Environment", "Recommended Protocol", "What to Replace / Retire"],
            ["Developer Production Shell", "Short-Lived SSH Certificates (Vault / Teleport / SSM) + YubiKey", "Ban `PasswordAuthentication yes` and static `authorized_keys`"],
            ["Linux Server Auth (`sudo`/login)", "PAM + SSSD/OIDC/SSH Agent + local Argon2 `/etc/shadow` break-glass", "Ban shared `root` passwords across VMs"],
            ["Enterprise Windows / AD LAN", "Kerberos v5 with AES-256 + Windows Hello / PKINIT smartcards", "Disable NTLM & weak RC4_HMAC ticket encryption (`Kerberoasting`)"],
            ["PostgreSQL / MySQL in Cloud", "Cloud IAM Auth (RDS/Cloud SQL token) or TLS + `scram-sha-256`", "Ban PostgreSQL `trust` mode and legacy `md5` pg_hba entries"],
        ],
        [175.0, 270.0, 253.0],
    )
    b.add_diagram(5, "Four infrastructure settings deploying SSH CAs, PAM, Kerberos AES, and Postgres SCRAM/IAM")

    # Step 6
    b.add_h2("6. Before you start: the basics")
    b.add_table(
        [
            ["Term", "Plain Definition", "Key Operational Detail"],
            ["PAM Stack", "Linux modular pipeline (`auth`, `account`, `password`, `session`)", "Lets `sshd`/`sudo` swap local files for LDAP, Kerberos, or FIDO2"],
            ["SSH CA Certificate", "Short-lived signed cert linking user key + principals + TTL (e.g., 4h)", "Ends distributing static `authorized_keys` across 1,000 servers!"],
            ["Kerberos TGT & TGS", "Ticket-Granting Ticket (`krbtgt`) exchanges for Service Tickets (TGS)", "Enables single sign-on inside LANs; clocks MUST sync within 5 minutes!"],
            ["SCRAM-SHA-256", "Mutual salted PBKDF2-HMAC-SHA256 zero-password wire handshake", "Even server proves it knows the verifier (blocks rogue DB MITM!)"],
        ],
        [165.0, 265.0, 268.0],
    )
    b.add_diagram(6, "Four core infrastructure mechanisms: PAM stacks, SSH CAs, Kerberos TGT/TGS, and SCRAM-SHA-256")

    # Step 7
    b.add_h2("7. What it means")
    b.add_body([
        ("Infrastructure protocols move cleanly across two axes: ", False),
        ("does a reusable secret cross the wire?", True),
        (" and ", False),
        ("does access auto-expire when an engineer leaves the company?", True),
    ])
    b.add_table(
        [
            ["Mechanism", "Password Sent Over Wire?", "Auto-Expires on Offboarding?", "Typical TTL"],
            ["Legacy `ssh` Password / DB `trust`", "YES / NONE (Insecure)", "No (until manually edited per host)", "Forever"],
            ["Static SSH Keys (`authorized_keys`)", "No (Ed25519 challenge sig)", "NO—key sits on 500 VM disks until purged!", "Months–Years"],
            ["Ephemeral SSH CA Cert (Vault/Teleport)", "No (Signed CA Cert)", "YES—4–8h cert dies cleanly via OIDC/SCIM!", "4–8 Hours"],
            ["Kerberos v5 TGT -> TGS Ticket", "No (Encrypted symmetric key)", "Yes (AD account disable stops next TGT/renewal)", "8–10 Hours"],
            ["Cloud DB IAM Token / SCRAM+TLS", "No (IAM SigV4 / SCRAM proof)", "Yes (IAM Role revocation blocks next 15m token)", "15 Minutes"],
        ],
        [185.0, 175.0, 210.0, 128.0],
    )
    b.add_diagram(7, "Comparison of static VM secrets vs. self-expiring SSH CAs, Kerberos TGTs, and IAM DB tokens")

    # Step 8
    b.add_h2("8. The problem it solves")
    b.add_body([
        ("An engineer leaves the company cleanly—or gets hacked on a coffee-shop laptop. Back in 2015, their personal ", False),
        ("~/.ssh/id_rsa.pub", True),
        (" key was copied manually into ", False),
        ("authorized_keys", True),
        (" across 400 EC2 VMs, and the shared PostgreSQL production password lived in a `.env` file. Removing their Okta account leaves BOTH the 400 SSH doors AND the database password wide open for months!", False),
    ])
    b.add_body([
        ("Replacing static SSH keys with a ", False),
        ("4-hour SSH Certificate Authority (CA)", True),
        (" tied to OIDC/FIDO2—and migrating PostgreSQL from static passwords to ", False),
        ("SCRAM-SHA-256 + 15-minute IAM DB Tokens", True),
        ("—closes both backdoors automatically when the engineer's HR/IdP record is disabled.", False),
    ])
    b.add_diagram(8, "Before vs. After: why static SSH keys & .env DB strings linger after offboarding vs. 4h Certs & IAM")

    # Step 9
    b.add_h2("9. Real-life analogy")
    b.add_body([
        ("Think of ", False),
        ("Kerberos", True),
        (" like visiting a huge ", False),
        ("theme park with one central Ticket Booth (`KDC`)", True),
        (". Instead of showing your passport at every single roller coaster, you verify your ID once at the main gate to get a stamped ", False),
        ("Day Wristband (`TGT`)", True),
        (", then trade that wristband at sub-booths for specific ride passes (", False),
        ("`Service Tickets`", True),
        (") valid only until park closing at 6 PM.", False),
    ])
    b.add_diagram(9, "Theme park ticket-booth analogy explaining Kerberos TGT wristbands and per-ride Service Tickets")
    b.add_callout("Where the analogy breaks:", "Physical park rides don't care if everyone's watch is 10 minutes fast; Kerberos fails cleanly (`KRB_AP_ERR_SKEW`) if a client clock drifts > 5 minutes from the KDC to prevent captured-ticket replay attacks.")

    # Step 10
    b.add_h2("10. The parts")
    b.add_table(
        [
            ["Part", "Core Role", "Key Risk If Misconfigured"],
            ["1. OS PAM / SSSD Stack", "Verifies host OS logins & sudo rules", "Broken PAM ordering (`sufficient` vs `required`) unlocks root cleanly!"],
            ["2. SSH Daemon + CA Public Key", "Hosts keep 1 `TrustedUserCAKeys` file—zero per-user lists!", "Forgotten `PasswordAuthentication yes` bypasses CA keys"],
            ["3. Kerberos KDC (`AS` + `TGS`)", "Mints encrypted TGTs and Service Tickets via shared `krbtgt` key", "Weak SPN service passwords + RC4 allow offline Kerberoasting!"],
            ["4. DB Verifier (`pg_hba` + SCRAM)", "Stores iterated PBKDF2 `StoredKey` + `ServerKey` in `pg_authid`", "Legacy `md5` or `trust` lets local subnets log in unauthenticated"],
            ["5. NTP / Chrony Clock Sync", "Synchronizes host UTC clocks within +/- 5 minutes", "Clock drift breaks Kerberos, short SSH cert `valid_after`, & IAM SigV4"],
        ],
        [180.0, 260.0, 258.0],
    )
    b.add_diagram(10, "Five modular infrastructure components spanning PAM, SSH CA, Kerberos KDC, SCRAM DB, and NTP")

    b.add_h3("1. SSH Certificate Authority (`TrustedUserCAKeys`)")
    b.add_body([
        ("Every Linux VM trusts ONE single CA public key (", False),
        ("/etc/ssh/ca_user.pub", True),
        ("). When Alice logs in via Okta + YubiKey, Vault/Teleport signs her temporary SSH key for 4 hours with ", False),
        ("principals=['ubuntu', 'alice']", True),
        (", and SSH verifies the CA signature without calling any central server!", False),
    ])
    b.add_h3("2. Kerberos KDC: Authentication Server (`AS`) + Ticket-Granting Server (`TGS`)")
    b.add_body([
        ("AS authenticates Alice initially (via password hash or smartcard `PKINIT`) and hands back a TGT sealed with the KDC's secret ", False),
        ("krbtgt", True),
        (" key; Alice's OS automatically exchanges that TGT for specific Service Tickets (e.g., ", False),
        ("HTTP/intranet.corp", True),
        (", ", False),
        ("postgres/db01.corp", True),
        (").", False),
    ])
    b.add_h3("3. PostgreSQL `SCRAM-SHA-256` Mutual Proof")
    b.add_body([
        ("Instead of transmitting the password, client and Postgres swap random nonces and compute ", False),
        ("ClientProof = ClientKey XOR HMAC(StoredKey, AuthMessage)", True),
        (" AND ", False),
        ("ServerSignature", True),
        ("—proving BOTH sides know the PBKDF2 verifier while hiding the password permanently.", False),
    ])
    b.add_h3("4. Cloud IAM Database Authentication")
    b.add_body([
        ("Services connect via TLS (`sslmode=verify-full`) presenting a signed AWS/GCP short-lived IAM token (`15 min`) as the Postgres password, completely eliminating long-lived `.env` database credentials.", False),
    ])

    # Step 11
    b.add_h2("11. How the parts cooperate")
    b.add_bullets([
        [("1. Engineer Auth at SSO + FIDO2: ", True), ("Developer logs into corporate SSH CA (Vault/Teleport) via OIDC + YubiKey.", False)],
        [("2. Ephemeral SSH Cert Issued (4h): ", True), ("CA signs developer's ephemeral public key with valid_before = now + 4h and principle='deploy'.", False)],
        [("3. Offline VM Verify (Zero CA Call!): ", True), ("Target EC2 `sshd` verifies CA signature + principal + timestamp using local `/etc/ssh/ca_user.pub` and PAM account check.", False)],
        [("4. Kerberos Service Hop / DB Auth: ", True), ("App backend fetches 15-min Cloud IAM token (or SCRAM proof over TLS verify-full) to open Postgres pool cleanly.", False)],
        [("5. Expiry & Offboarding: ", True), ("At hour 4 or HR exit, SSH cert stops validating and IAM Role rejects the next 15-min DB token request.", False)],
    ])
    b.add_diagram(11, "Cooperation across SSO -> Short-Lived SSH CA Cert -> Offline VM Verify -> TLS DB IAM Auth")

    # Step 12
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("OpenSSH ", False),
        ("sshd_config", True),
        (" ships native CA support via ", False),
        ("TrustedUserCAKeys /etc/ssh/ca.pub", True),
        (" and ", False),
        ("PasswordAuthentication no", True),
        ("; HashiCorp Vault, Teleport, and Smallstep issue 4h SSH certs cleanly; MIT Kerberos / Microsoft AD handle ", False),
        ("kinit", True),
        (" / SPNEGO ticket caches; and PostgreSQL enforces ", False),
        ("password_encryption = scram-sha-256", True),
        (" + ", False),
        ("pg_hba.conf", True),
        (" TLS requirements.", False),
    ])
    b.add_diagram(12, "Real tools: OpenSSH TrustedUserCAKeys, HashiCorp Vault / Teleport, AD Kerberos, and pg_hba SCRAM")

    # Step 13
    b.add_h2("13. See it in code")
    b.add_code([
        "import hashlib, hmac, time",
        "",
        "CA_SECRET = b'org-ssh-ca-signing-key'  # asymmetric Ed25519 in OpenSSH prod",
        "",
        "def sign_ssh_cert(user: str, principal: str, ttl_sec: int = 14400) -> dict:",
        "    now = int(time.time())",
        "    cert = {'user': user, 'principal': principal, 'valid_after': now - 30, 'valid_before': now + ttl_sec}",
        "    payload = f\"{cert['user']}:{cert['principal']}:{cert['valid_after']}:{cert['valid_before']}\".encode()",
        "    cert['sig'] = hmac.new(CA_SECRET, payload, hashlib.sha256).hexdigest()",
        "    return cert",
        "",
        "def verify_ssh_cert_offline(cert: dict, requested_linux_user: str, now: int | None = None) -> bool:",
        "    ts = int(now or time.time())",
        "    if cert.get('principal') != requested_linux_user:",
        "        raise PermissionError('principal mismatch (cannot escalate to root!)')",
        "    if not (cert['valid_after'] <= ts <= cert['valid_before']):",
        "        raise PermissionError('ssh certificate expired or clock skew invalid')",
        "    payload = f\"{cert['user']}:{cert['principal']}:{cert['valid_after']}:{cert['valid_before']}\".encode()",
        "    expected = hmac.new(CA_SECRET, payload, hashlib.sha256).hexdigest()",
        "    if not hmac.compare_digest(expected, cert.get('sig', '')):",
        "        raise PermissionError('invalid SSH CA signature')",
        "    return True",
    ])
    b.add_diagram(13, "Offline SSH CA certificate verification enforcing principals, clock window, and CA signature")
    b.add_table(
        [
            ["Line(s)", "Construct", "Infrastructure Guarantee"],
            ["5-10", "sign_ssh_cert(user, principal, 14400)", "Binds identity + allowed Linux user + 4-hour max expiry cleanly"],
            ["14-15", "if cert['principal'] != requested_linux_user", "Prevents 'alice' cert from logging in as 'root' (horizontal/vertical block)"],
            ["16-17", "valid_after <= ts <= valid_before", "Auto-expires access without ever modifying VM `/etc/ssh` files!"],
            ["18-21", "hmac.compare_digest(expected, sig)", "Verifies CA trust offline (SSH works even if central CA is offline!)"],
        ],
        [100.0, 260.0, 338.0],
    )
    b.add_body([
        ("Using it:", True),
        (" Minting a cert with ", False),
        ("principal='alice'", True),
        (" lets Alice SSH into ", False),
        ("alice@vm", True),
        (" immediately with zero per-host provisioning, yet fails cleanly on ", False),
        ("root@vm", True),
        (" or after 4 hours.", False),
    ])

    # Step 14
    b.add_h2("14. Error handling and testing")
    b.add_table(
        [
            ["Fault / Attack Scenario", "Required Behavior", "Verification Test"],
            ["Developer asks `ssh root@vm` with `alice` cert", "Deny (`principal mismatch`) cleanly", "verify_ssh_cert_offline(cert_alice, 'root') -> PermissionError"],
            ["Expired SSH cert (+5 hours later)", "Deny cleanly even if host key intact", "Pass now + 18000 -> PermissionError('expired')"],
            ["Forged cert principal modified by attacker", "Deny immediately via constant-time CA check", "Mutate cert['principal']='root' -> PermissionError('CA signature')"],
            ["Kerberos clock skew > 5 min or DB TLS disabled", "Fail closed; enforce `sslmode=verify-full` + NTP", "Misconfigured pg_hba TLS off -> reject plaintext connection"],
        ],
        [185.0, 245.0, 268.0],
    )
    b.add_code([
        "def test_ssh_ca_cert_invariants():",
        "    t0 = 1_700_000_000",
        "    c = sign_ssh_cert('alice@acme.com', 'deploy', ttl_sec=14400)",
        "    assert verify_ssh_cert_offline(c, 'deploy')",
        "    for fn in [",
        "        lambda: verify_ssh_cert_offline(c, 'root'),",
        "        lambda: verify_ssh_cert_offline(c, 'deploy', now=int(time.time()) + 20000),",
        "    ]:",
        "        try:",
        "            fn(); assert False",
        "        except PermissionError:",
        "            pass",
    ])
    b.add_diagram(14, "Negative test suite ensuring principal pinning, strict TTL expiry, and CA signature integrity")

    # Step 15
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Watch two notorious production infrastructure attacks carefully: ", False),
        ("Kerberoasting", True),
        (" and ", False),
        ("Postgres `sslmode=require` vs. `verify-full`", True),
        ("! In Active Directory, ANY normal domain user can ask the KDC for a Service Ticket encrypted with a Service Principal's password hash and crack weak service passwords offline unless you enforce ", False),
        ("gMSA (Group Managed Service Accounts)", True),
        (" + ", False),
        ("AES-256 encryption", True),
        (" (never RC4).", False),
    ])
    b.add_body([
        ("And in database clients, setting ", False),
        ("sslmode=require", True),
        (" encrypts the connection WITHOUT verifying the database server's hostname certificate—still vulnerable to active MITM unless you configure ", False),
        ("sslmode=verify-full", True),
        (" + ", False),
        ("SCRAM-SHA-256", True),
        ("!", False),
    ])
    b.add_diagram(15, "Advanced defense: gMSA AES-256 vs. Kerberoasting + Postgres verify-full CA pinning")

    # Step 16
    b.add_h2("16. Common beginner mistakes")
    b.add_bullets([
        [("1. Leaving static SSH authorized_keys across VMs forever: ", True), ("Ex-employees keep access to production hosts long after their SSO account shuts down.", False)],
        [("2. Setting Postgres pg_hba.conf to `trust` or `md5`: ", True), ("Allows unauthenticated local connections or legacy MD5 dictionary cracks; enforce `scram-sha-256`.", False)],
        [("3. Using `sslmode=require` assuming it validates server certificates: ", True), ("Only `verify-ca` / `verify-full` blocks fake rogue database MITM endpoints.", False)],
        [("4. Forgetting NTP clock sync on Kerberos & SSH CA servers: ", True), ("5+ minutes of clock drift locks operators out of their own clusters during outages!", False)],
    ])
    b.add_diagram(16, "Four widespread OS, SSH, Kerberos, and Database auth mistakes")

    # Step 17
    b.add_h2("17. Close relatives")
    b.add_table(
        [
            ["Related Concept", "Connection to Infrastructure Auth"],
            ["Workforce & Workload IAM (1.3)", "Corporate SSO feeds SSH CAs while Workload IAM powers AWS RDS IAM DB tokens"],
            ["Mutual TLS (2.10)", "TLS certificate sibling protecting microservice TCP and Postgres client certs cleanly"],
            ["PAM & Just-in-Time Access (5.9)", "Grants 4-hour emergency SSH CA certs ONLY after ticket approval!"],
            ["Postgres RLS (5.8)", "Uses authenticated DB role + session variable for row-level authorization"],
        ],
        [210.0, 488.0],
    )
    b.add_diagram(17, "How Infrastructure Auth connects to Workforce/Workload IAM, mTLS, JIT PAM, and Postgres RLS")

    # Step 18
    b.add_h2("18. When to use it and trade-offs")
    b.add_table(
        [
            ["Mechanism", "Operations Burden", "Offboarding Speed", "Recommended Use"],
            ["Static SSH Keys / DB Passwords", "Low Day-1 setup; high cleanup debt", "Terrible (hours of VM scans)", "Avoid on multi-person teams cleanly"],
            ["Short-Lived SSH CA Certs + OIDC", "Needs Vault/Teleport/SSM CA once", "Instant (4–8h TTL auto-dies)", "Gold standard for Linux & VM fleet access"],
            ["Kerberos v5 (AD + gMSA AES)", "Needs KDC + strict NTP clock sync", "Fast LAN SSO + instant disable", "Windows domains & internal enterprise intranets"],
            ["Cloud DB IAM Auth / SCRAM+TLS", "Needs 15-min connection token refresh", "Instant via cloud IAM policy", "Production Postgres/MySQL on AWS RDS / GCP Cloud SQL"],
        ],
        [185.0, 170.0, 170.0, 173.0],
    )
    b.add_diagram(18, "Trade-offs comparing static secrets vs. ephemeral SSH CAs, Kerberos domains, and IAM DB tokens")

    # Step 19
    b.add_h2("19. Questions an interviewer may ask")
    b.add_bullets([
        [("How do SSH Certificates eliminate managing authorized_keys files across 5,000 servers? ", True), ("Servers trust ONE static CA public key (`/etc/ssh/ca.pub`); users fetch 4-hour signed certs via SSO/Vault so hosts verify identity + principals + TTL completely offline.", False)],
        [("What is Kerberoasting and how do you defend an AD domain against it? ", True), ("Any user can request a TGS service ticket and crack its encrypted key offline. Defend with strong random gMSA managed passwords and disable legacy RC4 encryption in favor of AES-256.", False)],
        [("Why does PostgreSQL SCRAM-SHA-256 beat legacy `md5` authentication? ", True), ("SCRAM performs mutual HMAC challenge-response using salted PBKDF2-HMAC-SHA256—neither the client's password nor a replayable MD5 digest crosses the wire.", False)],
        [("Why isn't `sslmode=require` enough for production database TLS connections? ", True), ("`require` skips CA/hostname verification; only `sslmode=verify-full` confirms the server certificate matches the real DB hostname.", False)],
    ])
    b.add_diagram(19, "Four infrastructure-security interview questions covering SSH CAs, Kerberoasting, SCRAM, and TLS modes")

    # Step 20
    b.add_h2("20. Check yourself")
    b.add_bullets([
        [("1. ", True), ("Why do ephemeral SSH CA certificates scale cleanly compared to static keys? (1 static CA public key on VMs; 4h user certs auto-expire.)", False)],
        [("2. ", True), ("Why must every Kerberos server maintain tight NTP sync (< 5 min)? (Ticket timestamps fail closed with KRB_AP_ERR_SKEW to block replays.)", False)],
        [("3. ", True), ("What does PostgreSQL SCRAM-SHA-256 prove mutually? (Both client password knowledge AND server verifier authenticity without transmitting secrets.)", False)],
        [("4. ", True), ("Which PostgreSQL SSL mode validates hostname identity against MITM? (sslmode=verify-full.)", False)],
    ])
    b.add_diagram(20, "Four-point mastery check before moving to 2.10 Mutual TLS (mTLS)")

    # Step 21
    b.add_h2("21. Sources and further reading")
    b.add_table(
        [
            ["Standard / Doc", "Body / Author", "Core Insight"],
            ["IETF RFC 4120", "MIT / IETF", "Kerberos v5 Ticket-Granting Service and clock skew security"],
            ["OpenSSH PROTOCOL.certkeys", "OpenBSD / OpenSSH", "Exact SSH CA certificate structure, principals, and critical options"],
            ["IETF RFC 7677 & PostgreSQL Auth", "IETF & PostgreSQL Docs", "SCRAM-SHA-256 mutual challenge-response over pg_hba"],
            ["Linux-PAM System Admin Guide", "Linux PAM Project", "Ordering `auth`, `account`, `password`, and `session` modules safely"],
        ],
        [195.0, 170.0, 333.0],
    )
    b.add_diagram(21, "Primary specifications defining OS PAM, SSH CAs, Kerberos, and PostgreSQL SCRAM")

    return b


def make_diagrams():
    specs = []
    d1 = (
        card(70, 140, 220, 185, "OS PAM Stack", "Host login & sudo", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(325, 140, 220, 185, "SSH CA Certs", "4h ephemeral shell", "#ECFDF5", "#0F756E", "#0F756E", icon_key(435, 185, "#0F756E"))
        + card(580, 140, 220, 185, "Kerberos KDC", "Encrypted TGT/TGS", "#FFF7ED", "#B5540A", "#B5540A")
        + card(835, 140, 220, 185, "DB SCRAM / IAM", "Zero wire password", "#F2F5FA", "#475469", "#302E82", icon_lock(945, 185, "#475469"))
        + card(130, 405, 860, 170, "Shared Principle: Replace Static Forever-Keys With Ephemeral Wire-Safe Proofs", "SSH CAs + SCRAM-SHA-256 + Cloud IAM stop lateral movement after web compromise", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d01_concept.png", "Four Infrastructure Authentication Planes Protecting Shells, Domains, and Databases", d1))

    d2 = (
        card(55, 145, 225, 165, "1980s: Telnet", "Cleartext wire sniff", "#FEF2F2", "#991B1B", "#991B1B")
        + card(320, 145, 225, 165, "1988: Kerberos", "LAN ticket broker", "#FFF7ED", "#B5540A", "#B5540A")
        + card(585, 145, 225, 165, "1995: SSH + PAM", "Encrypted keys + modular", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(850, 145, 215, 165, "Modern: CA+SCRAM", "Ephemeral certs & IAM", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(280, 227, 320, 227) + arrow(545, 227, 585, 227) + arrow(810, 227, 850, 227)
        + card(130, 405, 860, 165, "Historical Goal: Keep Passwords Off Untrusted LANs & Eliminate Static Fleet Secrets", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d02_history.png", "Historical Shift From Cleartext Telnet and MD5 to SSH CAs and SCRAM-SHA-256", d2))

    d3 = (
        card(65, 150, 220, 185, "PAM", "Pluggable OS rules", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(320, 150, 220, 185, "SSH CA", "Short-lived shell cert", "#ECFDF5", "#0F756E", "#0F756E")
        + card(575, 150, 220, 185, "Kerberos", "3-part KDC tickets", "#FFF7ED", "#B5540A", "#B5540A")
        + card(830, 150, 225, 185, "SCRAM / IAM", "Mutual DB challenge", "#F2F5FA", "#475469", "#302E82")
        + card(120, 415, 880, 165, "Alert: Weak RC4 Kerberos Service Accounts Still Enable Offline 'Kerberoasting'", "", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d03_name.png", "Protocol Boundary Names: OS PAM, Shell CA, Domain KDC, and DB Handshakes", d3))

    d4 = (
        card(130, 110, 860, 115, "Platform HLD (Focus): Bastion SSH CAs, KDC Domains & Cloud DB IAM Proxies", "Centralizes short-lived identity issuance; VMs verify CA certs offline cleanly", "#1F3B8A", "#1F3B8A", "#FFFFFF")
        + arrow(560, 225, 560, 270)
        + card(130, 275, 860, 115, "Backend App Architecture: Ephemeral Connection-Pool IAM Token Refresh", "Re-mints 15m DB auth tokens safely before expiry under connection churn", "#ECFDF5", "#0F756E", "#0F756E")
        + arrow(560, 390, 560, 435)
        + card(130, 440, 860, 110, "LLD & Host Hardening: Disable PasswordAuth, Enable verify-full + NTP Sync", "Blocks MITM DB spoofs and tightens Kerberos clock skew (< 5 min)", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d04_fit.png", "Platform Architecture Integrating SSH CAs, KDC Domains, and DB IAM Pools", d4))

    d5 = (
        card(85, 130, 440, 175, "Prod Linux Fleet", "4h SSH CA Certs + YubiKey", "#ECFDF5", "#0F756E", "#0F756E")
        + card(595, 130, 440, 175, "VM Local PAM / sudo", "SSSD / FIDO + break-glass shadow", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(85, 365, 440, 175, "Windows / AD Corp", "Kerberos AES-256 + gMSA", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 365, 440, 175, "Cloud Postgres / MySQL", "RDS/Cloud SQL IAM or SCRAM+TLS", "#F2F5FA", "#475469", "#302E82")
        + card(170, 585, 780, 90, "Ban Forever Secrets Everywhere Below the Load Balancer Too!", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d05_where_used.png", "Four Infrastructure Deployments Replacing Static Passwords & Keys", d5))

    d6 = (
        card(85, 135, 440, 185, "Linux PAM Chain", "auth -> account -> password -> session", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(595, 135, 440, 185, "SSH CA Certs", "1 VM CA key trusts 4h user certs", "#ECFDF5", "#0F756E", "#0F756E")
        + card(85, 385, 440, 185, "Kerberos TGT + TGS", "Central KDC mints timed passes", "#FFF7ED", "#B5540A", "#B5540A")
        + card(595, 385, 440, 185, "DB SCRAM-SHA-256", "Mutual PBKDF2 challenge proof", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d06_basics.png", "Four Foundational Protocols Governing Hosts, Shells, AD Domains, and DBs", d6))

    d7 = (
        card(70, 150, 295, 335, "Static Keys / .env", "Months-to-years blast radius", "#FEF2F2", "#991B1B", "#991B1B")
        + card(412, 150, 295, 335, "Kerberos TGT (8h)", "AD offboard stops renewal", "#FFF7ED", "#B5540A", "#B5540A")
        + card(755, 150, 295, 335, "SSH CA (4h) & DB IAM (15m)", "Offline VM verify; instant expiry!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(150, 540, 820, 100, "Key Takeaway: Ephemeral Signed Credentials Shrink Lateral-Movement Windows From Years to Hours", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d07_meaning.png", "Credential Lifetime Ladder: Forever Keys vs. Kerberos TGTs vs. 4h SSH & 15m DB IAM", d7))

    d8 = (
        card(70, 115, 460, 425, "BEFORE: Static SSH Keys + .env PW", "Offboarded keys linger on 400 VMs", "#FEF2F2", "#991B1B", "#991B1B", top_title=True)
        + card(125, 210, 350, 115, "id_rsa.pub on 400 Hosts", "Manual Ansible sweep misses nodes", "#FFFFFF", "#DC2626", "#991B1B")
        + card(125, 355, 350, 115, "Static Postgres Password", "Shared secret sits in Git/CI", "#FFFFFF", "#DC2626", "#991B1B")
        + card(590, 115, 460, 425, "AFTER: 4h SSH CA + 15m DB IAM", "All access auto-dies after SSO exit", "#ECFDF5", "#0F756E", "#0F756E", top_title=True)
        + card(645, 210, 350, 115, "1 CA Pubkey on All VMs", "4h user certs auto-expire offline!", "#FFFFFF", "#0F756E", "#0F756E")
        + card(645, 355, 350, 115, "IAM Token + SCRAM + verify-full", "15m TTL + full MITM protection", "#FFFFFF", "#0F756E", "#0F756E")
        + card(160, 580, 800, 90, "Outcome: Zero Orphaned SSH Doors or Shared Production DB Credentials", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d08_problem.png", "Before vs. After: Fixing Lingering Offboarded SSH Keys and Static DB Strings", d8))

    d9 = (
        card(80, 155, 290, 195, "1. Main Ticket Booth", "KDC verifies user once", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 155, 290, 195, "2. Day Wristband", "TGT ticket in cache", "#FFF7ED", "#B5540A", "#B5540A")
        + card(750, 155, 290, 195, "3. Per-Ride Pass", "Service Ticket (SMB/HTTP)", "#ECFDF5", "#0F756E", "#0F756E")
        + card(110, 430, 900, 155, "Where the Analogy Breaks: Hosts Must Keep Clocks Within 5 Minutes via NTP or Fail Closed", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d09_analogy.png", "Theme Park Analogy: Central Ticket Booth (KDC), Day Wristband (TGT), and Ride Passes", d9))

    d10 = (
        card(75, 135, 300, 155, "OS PAM Stack", "Enforces sudo & login order", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(410, 135, 300, 155, "SSH CA Key", "One pubkey validates all", "#ECFDF5", "#0F756E", "#0F756E")
        + card(745, 135, 300, 155, "Kerberos AS + TGS", "Mints TGT & service passes", "#FFF7ED", "#B5540A", "#B5540A")
        + card(150, 365, 390, 155, "DB SCRAM / IAM", "Mutual challenge + TLS pinning", "#F2F5FA", "#475469", "#302E82")
        + card(580, 365, 390, 155, "NTP / Chrony Sync", "Prevents >5m skew lockouts", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d10_parts.png", "Five Core Infrastructure Auth Components Keeping Shells, Domains, and DBs Safe", d10))

    d11 = (
        card(70, 110, 185, 80, "Operator", "SSO + YubiKey", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(335, 110, 185, 80, "Vault / CA", "Sign 4h Cert", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 110, 185, 80, "Prod VM sshd", "Offline Verify", "#ECFDF5", "#0F756E", "#0F756E")
        + card(865, 110, 185, 80, "Cloud DB", "IAM / SCRAM", "#F2F5FA", "#475469", "#302E82")
        + '<line x1="162" y1="190" x2="162" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="427" y1="190" x2="427" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="692" y1="190" x2="692" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + '<line x1="957" y1="190" x2="957" y2="615" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 4"/>'
        + arrow(162, 240, 427, 240, "1. OIDC + FIDO2 Auth -> Request 4h Cert", "#1F3B8A", label_dy=-14)
        + arrow(427, 320, 162, 320, "2. Signed SSH Cert (principal='deploy', +4h)", "#B5540A", label_dy=-14)
        + arrow(162, 405, 692, 405, "3. ssh deploy@vm (Host verifies local ca.pub!)", "#0F756E", label_dy=-14)
        + arrow(692, 495, 957, 495, "4. Pool fetches 15m IAM Token / SCRAM + TLS", "#302E82", label_dy=-14)
        + arrow(957, 575, 162, 575, "5. Both Cert & DB Token Auto-Expire Cleanly", "#0F756E", label_dy=-14)
    )
    specs.append(("d11_cooperate.png", "Five-Step Infrastructure Sequence From SSO SSH CA Signing to DB IAM Pool", d11))

    d12 = (
        card(90, 145, 420, 210, "OpenSSH TrustedUserCAKeys", "Vault / Teleport / Smallstep 4h CAs", "#ECFDF5", "#0F756E", "#0F756E")
        + card(610, 145, 420, 210, "AD KDC + Postgres pg_hba", "AES-256 gMSA + SCRAM-SHA-256", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(140, 430, 840, 155, "Production Setup: Disable PasswordAuthentication Everywhere & Require TLS verify-full", "", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d12_tools.png", "Real Infrastructure Tooling: OpenSSH CAs, Vault/Teleport, AD KDC, and pg_hba", d12))

    d13 = (
        card(65, 145, 225, 165, "Principal Check", "Block 'root' escalation", "#FEF2F2", "#991B1B", "#991B1B")
        + card(320, 145, 225, 165, "Clock Window", "valid_after <= now", "#FFF7ED", "#B5540A", "#B5540A")
        + card(575, 145, 225, 165, "Offline CA Sig", "Constant-time compare", "#ECFDF5", "#0F756E", "#0F756E")
        + card(830, 145, 225, 165, "Zero CA Call", "Works during CA outage", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + arrow(290, 227, 320, 227) + arrow(545, 227, 575, 227) + arrow(800, 227, 830, 227)
        + card(140, 395, 840, 170, "Availability + Security: Targets Authenticate Users Cleanly Offline Within Signed TTL", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d13_code.png", "Offline SSH Certificate Verification Path Checking Principals, Window, and CA Sig", d13))

    d14 = (
        card(90, 140, 440, 160, "Alice Cert -> ssh root@vm", "Rejected cleanly (principal check)", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 140, 440, 160, "Expired Cert (+5 Hours)", "Rejected cleanly without VM edits", "#FFF7ED", "#B5540A", "#B5540A")
        + card(90, 360, 440, 160, "Tampered Cert Principal", "Rejected by CA signature verify", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 360, 440, 160, "Valid Principal Within 4h", "Offline login PASSES cleanly!", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d14_testing.png", "Negative & Positive Tests Confirming Principal Isolation and Strict Expiry", d14))

    d15 = (
        card(90, 145, 430, 220, "Kerberoasting Defense", "Enforce gMSA + AES-256 (Ban RC4!)", "#FFF7ED", "#B5540A", "#B5540A")
        + card(600, 145, 430, 220, "Postgres verify-full", "require skips hostname check!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(120, 435, 880, 155, "Operational Trap: Never Trust 'sslmode=require' Against Active DB MITM Attacks", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d15_deeper.png", "Deep Infrastructure Hardening: gMSA AES-256 vs. Kerberoasting and DB Host Pinning", d15))

    d16 = (
        card(90, 130, 440, 160, "Mistake 1: Static VM Keys", "Ex-staff keep fleet shell forever", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 130, 440, 160, "Mistake 2: pg_hba `trust/md5`", "Weak or unauthenticated DB hops", "#FEF2F2", "#991B1B", "#991B1B")
        + card(90, 350, 440, 160, "Mistake 3: sslmode=require", "Skips CA + hostname cert verify!", "#FEF2F2", "#991B1B", "#991B1B")
        + card(590, 350, 440, 160, "Mistake 4: No NTP Sync", "5m drift breaks Kerberos & certs", "#FEF2F2", "#991B1B", "#991B1B")
        + card(180, 565, 760, 90, "Fix: Use Ephemeral SSH CAs, SCRAM/IAM, sslmode=verify-full, and Chrony NTP", "", "#ECFDF5", "#0F756E", "#0F756E")
    )
    specs.append(("d16_mistakes.png", "Four Costly Infrastructure Auth Mistakes Across Shells, Kerberos, and Databases", d16))

    d17 = (
        card(90, 140, 440, 195, "Workforce / Workload (1.3)", "Feeds SSH SSO & DB IAM Roles", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(590, 140, 440, 195, "Mutual TLS (2.10)", "Similar PKI certs for APIs/DBs", "#ECFDF5", "#0F756E", "#0F756E")
        + card(90, 405, 440, 195, "PAM & JIT Access (5.9)", "Approves 4h emergency SSH certs", "#FFF7ED", "#B5540A", "#B5540A")
        + card(590, 405, 440, 195, "Postgres RLS (5.8)", "Uses auth DB role for row rules", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d17_relatives.png", "How Infrastructure Auth Connects to Workload IAM, mTLS, JIT PAM, and Postgres RLS", d17))

    d18 = (
        card(75, 145, 300, 360, "Static Keys", "Simple Day-1; toxic cleanup debt", "#FEF2F2", "#991B1B", "#991B1B")
        + card(410, 145, 300, 360, "SSH CA + DB IAM", "Short TTLs; instant offboarding!", "#ECFDF5", "#0F756E", "#0F756E")
        + card(745, 145, 300, 360, "Kerberos AD Domain", "Mature enterprise SSO; needs NTP", "#FFF7ED", "#B5540A", "#B5540A")
        + card(140, 560, 840, 95, "Recommendation: Ephemeral SSH CA Certs + Cloud IAM / SCRAM DB Auth + gMSA Kerberos", "", "#FFF7D9", "#B5540A", "#B5540A")
    )
    specs.append(("d18_tradeoffs.png", "Trade-Offs Comparing Static Secrets vs. Ephemeral SSH CAs, IAM DB Auth, and Kerberos", d18))

    d19 = (
        card(80, 150, 440, 180, "Q1: Scale SSH Offboarding?", "1 CA pubkey + 4h auto-expiring certs", "#ECFDF5", "#0F756E", "#0F756E")
        + card(600, 150, 440, 180, "Q2: Stop Kerberoasting?", "gMSA random keys + ban RC4", "#FFF7ED", "#B5540A", "#B5540A")
        + card(80, 390, 440, 180, "Q3: Why SCRAM > MD5?", "Mutual Salted PBKDF2 HMAC proof", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(600, 390, 440, 180, "Q4: sslmode=require Flaw?", "Must use verify-full to pin host!", "#FEF2F2", "#991B1B", "#991B1B")
    )
    specs.append(("d19_interview.png", "Four Core Infrastructure Interview Questions on SSH, Kerberos, and Databases", d19))

    d20 = (
        card(100, 130, 920, 110, "1. How do SSH CA certs work even if Vault goes temporarily offline?", "Targets verify local /etc/ssh/ca.pub", "#ECFDF5", "#0F756E", "#0F756E")
        + card(100, 270, 920, 110, "2. Why must Kerberos enforce < 5 minute clock synchronization?", "Defeats captured ticket replay attacks", "#FFF7ED", "#B5540A", "#B5540A")
        + card(100, 410, 920, 110, "3. Why does SCRAM-SHA-256 prove identity mutually?", "Both client & server validate secrets", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(100, 550, 920, 110, "4. Which Postgres TLS setting enforces full hostname verification?", "sslmode=verify-full cleanly", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d20_check.png", "Four-Point Mastery Checklist Before Moving to 2.10 Mutual TLS (mTLS)", d20))

    d21 = (
        card(80, 160, 290, 220, "RFC 4120 & 7677", "Kerberos v5 & SCRAM-SHA256", "#EEF2FF", "#1F3B8A", "#1F3B8A")
        + card(415, 160, 290, 220, "OpenSSH Certs Spec", "PROTOCOL.certkeys & CA", "#ECFDF5", "#0F756E", "#0F756E")
        + card(750, 160, 290, 220, "PAM & RDS Auth", "Modular Host & Cloud IAM", "#FFF7ED", "#B5540A", "#B5540A")
        + card(160, 450, 800, 130, "Authoritative Specs Governing OS, SSH, Kerberos, and Database Authentication", "IETF RFCs + OpenSSH CA Spec + Cloud IAM DB Standards", "#F2F5FA", "#475469", "#302E82")
    )
    specs.append(("d21_sources.png", "Authoritative Specifications Behind Infrastructure Authentication", d21))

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
