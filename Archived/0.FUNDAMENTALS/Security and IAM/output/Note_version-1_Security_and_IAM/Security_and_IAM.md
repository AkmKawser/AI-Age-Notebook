# Security, Identity & Access Management (IAM): The Definitive System Design Guide

> **Domain**: System Security, Authentication (AuthN), Authorization (AuthZ), Federated Identity, Applied Cryptography & Zero-Trust Infrastructure  
> **Status**: Comprehensive Master Guide (`Note_version-1_Security_and_IAM`)  
> **Target Path**: `topics/0.FUNDAMENTALS/Security and IAM/output/Note_version-1_Security_and_IAM/Security_and_IAM.md`  
> **Source Attribution**: Grounded in IETF RFCs (RFC 6749 OAuth 2.0, RFC 7519 JWT, RFC 7636 PKCE, RFC 7662 Introspection, RFC 8705 mTLS), NIST SP 800-63B Digital Identity Guidelines, OWASP ASVS, W3C WebAuthn / FIDO2, Google Zanzibar (USENIX ATC '19), and CNCF SPIFFE/SPIRE Specifications.

## Table of Contents

0. [Foundations: What Is Identity and Access Management (IAM)?](#0-foundations-what-is-identity-and-access-management-iam)
   - [0.1. Core Definition & Mental Model](#01-core-definition--mental-model)
   - [0.2. Core Building Blocks of IAM](#02-core-building-blocks-of-iam)
   - [0.3. The 4 Pillars of IAM & Runtime Control Plane](#03-the-4-pillars-of-iam--runtime-control-plane)
   - [0.4. Workforce IAM vs. Customer IAM (CIAM) vs. Workload IAM](#04-workforce-iam-vs-customer-iam-ciam-vs-workload-iam)
1. [Part 1: Core Security Principles, Zero-Trust & STRIDE Threat Modeling](#1-part-1-core-security-principles-zero-trust--stride-threat-modeling)
   - [1.1. First Principles: Security Beyond Web APIs](#11-first-principles-security-beyond-web-apis)
   - [1.2. The CIA Triad & Non-Repudiation](#12-the-cia-triad--non-repudiation)
   - [1.3. Foundational Engineering Invariants](#13-foundational-engineering-invariants)
   - [1.4. Perimeter Security vs. Zero-Trust Architecture](#14-perimeter-security-vs-zero-trust-architecture)
   - [1.5. STRIDE Threat Modeling Framework](#15-stride-threat-modeling-framework)
2. [Part 2: Authentication (AuthN — Proving Identity Across All Systems)](#2-part-2-authentication-authn--proving-identity-across-all-systems)
   - [2.1. Identification vs. Authentication vs. Authorization](#21-identification-vs-authentication-vs-authorization)
   - [2.2. The Three Authentication Factors](#22-the-three-authentication-factors)
   - [2.3. Password Storage Invariants: Hashing, Salting & KMS Peppering](#23-password-storage-invariants-hashing-salting--kms-peppering)
   - [2.4. Multi-Factor Authentication (MFA): TOTP vs. Passkeys (WebAuthn / FIDO2)](#24-multi-factor-authentication-mfa-totp-vs-passkeys-webauthn--fido2)
   - [2.5. Non-Web & Infrastructure Authentication (OS, SSH, Kerberos, DB, mTLS)](#25-non-web--infrastructure-authentication-os-ssh-kerberos-db-mtls)
3. [Part 3: Session & Token Mechanics (Stateful vs. Stateless Identity)](#3-part-3-session--token-mechanics-stateful-vs-stateless-identity)
   - [3.1. Stateful Sessions (Opaque Cookie + Redis)](#31-stateful-sessions-opaque-cookie--redis)
   - [3.2. Stateless Bearer Tokens: JSON Web Tokens (JWT, RFC 7519) Deep Dive](#32-stateless-bearer-tokens-json-web-tokens-jwt-rfc-7519-deep-dive)
   - [3.3. Modern Alternatives to JWT (PASETO, Phantom Tokens, API Keys, HMAC, Biscuits)](#33-modern-alternatives-to-jwt-paseto-phantom-tokens-api-keys-hmac-biscuits)
4. [Part 4: Federated Identity, Delegation & Single Sign-On (SSO)](#4-part-4-federated-identity-delegation--single-sign-on-sso)
   - [4.1. Why Password Sharing Failed: Delegation vs. Authentication](#41-why-password-sharing-failed-delegation-vs-authentication)
   - [4.2. OAuth 2.0 / OAuth 2.1 Grant Flows & PKCE](#42-oauth-20--oauth-21-grant-flows--pkce)
   - [4.3. OpenID Connect (OIDC): The Identity Layer Atop OAuth 2.0](#43-openid-connect-oidc-the-identity-layer-atop-oauth-20)
   - [4.4. Enterprise B2B SSO & Lifecycle: SAML 2.0 & SCIM 2.0](#44-enterprise-b2b-sso--lifecycle-saml-20--scim-20)
5. [Part 5: Authorization Models (AuthZ — Enforcing Permissions)](#5-part-5-authorization-models-authz--enforcing-permissions)
   - [5.1. Coarse-Grained vs. Fine-Grained AuthZ & Preventing BOLA / IDOR](#51-coarse-grained-vs-fine-grained-authz--preventing-bola--idor)
   - [5.2. Access Control Lists (ACLs)](#52-access-control-lists-acls)
   - [5.3. Role-Based Access Control (RBAC)](#53-role-based-access-control-rbac)
   - [5.4. Attribute-Based Access Control (ABAC)](#54-attribute-based-access-control-abac)
   - [5.5. Relationship-Based Access Control (ReBAC & Google Zanzibar)](#55-relationship-based-access-control-rebac--google-zanzibar)
   - [5.6. Master Authorization Paradigm Comparison Matrix](#56-master-authorization-paradigm-comparison-matrix)
   - [5.7. Externalized Policy Engines (Open Policy Agent / Rego & Cedar)](#57-externalized-policy-engines-open-policy-agent--rego--cedar)
   - [5.8. Data-Layer Enforcement: PostgreSQL Row-Level Security (RLS)](#58-data-layer-enforcement-postgresql-row-level-security-rls)
6. [Part 6: Applied Cryptography, Secrets Management & Workload Identity](#6-part-6-applied-cryptography-secrets-management--workload-identity)
   - [6.1. Cryptographic Primitives Decision Matrix](#61-cryptographic-primitives-decision-matrix)
   - [6.2. Envelope Encryption with KMS / HSM](#62-envelope-encryption-with-kms--hsm)
   - [6.3. Centralized Secrets Management & Dynamic Leases (HashiCorp Vault)](#63-centralized-secrets-management--dynamic-leases-hashicorp-vault)
   - [6.4. Zero-Trust Workload Identity (SPIFFE / SPIRE)](#64-zero-trust-workload-identity-spiffe--spire)

## 0. Foundations: What Is Identity and Access Management (IAM)?

### 0.1. Core Definition & Mental Model

#### Why Does IAM Exist? (What Breaks Without It)
Imagine building a small online banking or SaaS application on Day 1. With one server and three developers, security looks simple: you create a `users` table with an email and password, add an `is_admin` boolean column, and sprinkle `if (user.isAdmin)` checks inside your controller code.

Now fast-forward two years. Your company has **40 microservices**, **600 employees** (engineers, support agents, finance auditors, contractors), **5 million customers** across enterprise tenants, and **hundreds of automated background workers** moving money and syncing files. Without a dedicated **Identity and Access Management (IAM)** architecture, four catastrophic failures inevitably occur:
1. **Scattered, Contradictory Permission Bugs**: Every microservice author writes custom `if/else` permission logic in Java, Go, or Python. One developer forgets to check `tenant_id` on a single endpoint, and Customer A can suddenly download Customer B's private invoices.
2. **Orphaned "Ghost" Accounts**: When an employee or contractor leaves the company, HR disables their email—but nobody remembers they still had an active account in the internal admin dashboard, an SSH key on a staging server, and a 30-day session token on their laptop.
3. **Privilege Creep**: When an engineer transfers from the *Payments Team* to the *Marketing Team*, someone grants them Marketing access, but nobody revokes their old Payments production database access. After three team changes, employees accumulate superuser access across the entire company.
4. **Hardcoded Static Secrets**: Microservices talk to databases and third-party APIs using permanent passwords and API keys pasted into `.env` files or CI/CD variables—meaning a single leaked repository compromises production indefinitely.

#### The Core Definition of IAM
**Identity and Access Management (IAM)** is the architectural discipline, security control plane, and automated lifecycle system designed to prevent all four failures. Its purpose is simple to state and rigorous to engineer: **guarantee that the right principals (humans, services, and devices) gain the right level of access to the right resources, for the right duration, under verified conditions—and that every access decision is provable and revocable**.

Under the hood, no matter how complex a cloud platform or enterprise system becomes, **every runtime IAM check reduces to answering one four-part question**:

```text
Can [Principal / WHO] perform [Action / WHAT] on [Resource / WHICH OBJECT] under [Context / CONDITIONS]? -> ALLOW or DENY
```

- **WHO (`Principal`)**: *Who is knocking on the door?* (e.g., Customer `usr_42`, Support Agent `sara@acme.com`, or background container `ledger-worker`).
- **WHAT (`Action`)**: *What exact operation are they trying to run?* Viewing a balance (`read`) is vastly less dangerous than wiring funds (`transfer`) or deleting an account (`delete`).
- **WHICH OBJECT (`Resource`)**: *Which specific piece of data are they touching?* Having permission to "read bank statements" in general does **not** mean `usr_42` can read `statement:9981` belonging to `usr_99`.
- **UNDER WHAT CONDITIONS (`Context`)**: *Does the surrounding environment look safe right now?* Did the caller verify Multi-Factor Authentication (`MFA`) in the last 5 minutes? Are they connecting from a managed corporate laptop or an anonymous proxy at 3:00 AM?

If **any** part of that chain fails—or if no explicit policy grants permission—a properly engineered IAM system **fails closed** and returns **`DENY`**.

#### Intuitive Real-World Analogy: A Modern Hospital Smart-Badge System
Think of IAM like the electronic security system of a major hospital:
1. **Identity Lifecycle (Provisioning & Offboarding)**: On Dr. Sara's first day in Cardiology, HR verifies her medical license, creates one master digital profile, and prints a cryptographic smart badge. Two years later, the exact second her contract ends, HR clicks *"Offboard"*—and every door, elevator, and medical terminal across all 12 hospital buildings rejects her badge instantaneously.
2. **Authentication (`AuthN` — Proving Who You Are)**: Carrying a plastic badge with "Dr. Sara" printed on it is not enough—someone could have stolen it in the parking lot. At the ward turnstile, Dr. Sara taps the cryptographic chip **and** scans her fingerprint, proving she is genuinely Dr. Sara.
3. **Authorization (`AuthZ` — Enforcing What You May Touch)**: Being a real doctor at the hospital still does not let Dr. Sara open *every* room. The central access controller checks her department and shift schedule: it unlocks the **Cardiology Ward** (`ALLOW`), lets her view **only her assigned patients' charts** (`ALLOW`), and keeps the **Pharmacy Narcotics Vault** locked (`DENY`).
4. **Audit & Governance**: Every badge tap—whether a door opened or buzzed red—is recorded in an append-only security ledger so auditors can trace every access and spot unusual behavior (such as someone tapping 20 locked doors at 2:00 AM).

### 0.2. Core Building Blocks of IAM

Before diving into protocols like OAuth 2.0, JWT, or Passkeys, you need clear intuition for the **five fundamental nouns** used in every IAM system:

- **1. Principal (Subject / Actor) — Not Just Humans!**: Beginners often equate "Identity" with a human typing a username. In modern cloud systems, **non-human principals** (microservices, Kubernetes pods, GitHub Actions runners, cron jobs, IoT sensors, and AI agents) outnumber human users by `20:1` or more. IAM treats every caller—human or machine—as a **Principal** that must hold its own distinct, auditable identity.
- **2. Identifier vs. Credential — Claiming vs. Proving**: This is one of the most important distinctions in security engineering:
  - An **Identifier** (`sara@acme.com`, username `usr_42`, or workload URI `spiffe://prod/payments`) is **publicly shareable**. Typing `ceo@company.com` into a login box merely *claims* an identity—anyone on the internet can type it.
  - A **Credential** (a password verified against an `Argon2id` hash, a hardware `Ed25519` Passkey signature, a signed `JWT`, or a client `X.509` private key) is **secret or mathematically unforgeable proof** that the caller truly owns that identifier.
- **3. Resource (Object)**: The specific target being protected—whether coarse (an entire `S3` bucket or microservice) or fine-grained (a single `PostgreSQL` row `order:991` or a single Google Doc).
- **4. Action (Operation)**: The specific verb requested against that resource (`SELECT`, `s3:PutObject`, `invoices:refund`). Separating granular actions allows **Least Privilege**—for example, letting a billing webhook *create* invoices without ever allowing it to *delete* or *refund* them.
- **5. Policy & Context**: Instead of hardcoding permissions inside application `if` statements, IAM expresses rules declaratively as **Policies** (*"Support Agents may refund invoices under 500 USD if MFA is verified"*). Evaluating those rules alongside live **Context** (IP reputation, device posture, time window) turns static permissions into adaptive defense.

| IAM Primitive | Precise Engineering Meaning | Concrete System Examples |
| :--- | :--- | :--- |
| **Principal (Subject / Actor)** | Any human user, automated workload, or external client requesting an operation | Customer `usr_42`, Admin `sara@acme.com`, Kubernetes pod `ledger-worker`, GitHub Actions runner |
| **Identifier vs. Credential** | An **Identifier** *claims* identity; a **Credential** *cryptographically proves* it | Identifier: `usr_42` or `spiffe://...` vs. Credential: `Argon2id` password, `Ed25519` Passkey, `X.509` cert, `JWT` |
| **Resource (Object)** | Any protected digital asset, endpoint, or state container in the system | `PostgreSQL` row `order:991`, `S3` bucket `prod-backups`, Linux file `/etc/shadow`, Kafka topic |
| **Action (Operation)** | The specific read, write, administrative, or domain verb requested | `SELECT`, `s3:GetObject`, `invoices:refund`, `DELETE /v1/orders/42` |
| **Policy & Context** | Declarative rules evaluating Subject, Action, Resource, and Context (IP, MFA, time, device posture) | AWS IAM JSON policy, Open Policy Agent (`Rego`), Google Zanzibar relation tuple |

### 0.3. The 4 Pillars of IAM & Runtime Control Plane

A production-grade IAM system rests on **four pillars** that work together continuously:

1. **Pillar 1 — Identity Governance & Administration (`IGA` / Lifecycle)**:
   Manages the **Joiner → Mover → Leaver** journey *before* a user ever logs in and *after* they leave:
   - **Joiner**: When a new hire joins Engineering, automated directory provisioning (`SCIM 2.0` / `LDAP`) creates their accounts across GitHub, AWS, and Slack with baseline developer roles—no manual IT tickets required.
   - **Mover**: When that engineer moves into Management, `IGA` revokes low-level production SSH keys and swaps in manager permissions so old privileges never pile up (**preventing Privilege Creep**).
   - **Leaver**: When an employee resigns or a microservice is decommissioned, `IGA` triggers **instantaneous global deprovisioning**—revoking directory status, active refresh tokens, and group memberships within seconds.
2. **Pillar 2 — Authentication (`AuthN`)**:
   Answers *"Are you truly the Principal you claim to be?"* Once verified via strong factors (`Argon2id` passwords + `MFA`, phishing-resistant `WebAuthn` Passkeys, or machine `mTLS`), the authentication layer issues a **short-lived cryptographic token or session** so the caller does not have to re-send raw credentials on every click.
3. **Pillar 3 — Authorization (`AuthZ`)**:
   Answers *"Now that we know who you are, are you permitted to perform this exact action on this exact object right now?"* Even a 100% legitimately logged-in customer must be blocked (`403 Forbidden`) the moment they change `?order_id=101` to `?order_id=102` in the URL.
4. **Pillar 4 — Auditing, Accountability & Access Reviews**:
   Answers *"Can we prove who accessed what, when, and why—and are current permissions still justified?"* Every sensitive authentication and authorization event writes an immutable, tamper-evident log entry (`actor`, `token_jti`, `action`, `resource`, `decision`, `timestamp`), feeding SIEM anomaly alerts and quarterly access recertification reviews.

#### Why Runtime Architecture Separates `IdP`, `PEP`, and `PDP`
In clean system design, you **never** cram authentication, permission rules, and business SQL queries into one giant monolithic controller. Instead, the runtime data plane separates responsibilities across three distinct roles (shown on the right side of the diagram below):
- **Identity Provider (`IdP` — The Passport Office)**: Dedicated service (e.g., Auth0, Okta, Keycloak, or your dedicated Auth Service) that handles login, MFA, and Passkeys, then signs short-lived tokens (`JWT` / `SVID`). Your downstream Order or Inventory services never touch user passwords!
- **Policy Enforcement Point (`PEP` — The Gatekeeper)**: Sits directly in the path of incoming requests (an API Gateway, Envoy service-mesh proxy, backend middleware, or PostgreSQL Row-Level Security). The `PEP` **does not invent rules**—its job is to pause the request, ask the decision engine *"Allow or Deny?"*, and strictly enforce the verdict.
- **Policy Decision Point (`PDP` — The Rule Brain)**: Dedicated policy engine (e.g., Open Policy Agent `OPA`, AWS `Cedar`, or a Google `Zanzibar` graph service) that evaluates centralized policies and returns a deterministic `ALLOW` or `DENY` decision to the `PEP`.

#### Step-by-Step Walkthrough of Diagram `0.3` (Follow Arrows `1` → `6b`)
1. **Step 1 & 2 (Authenticate Once)**: Sara logs into the **Identity Provider (`IdP`)** using her Passkey (`1`). The `IdP` verifies her cryptographic signature and hands back a short-lived, digitally signed `10-minute` token (`2`).
2. **Step 3 (Call the Protected API)**: Sara clicks *"Refund Invoice #991"*. Her browser sends `POST /v1/invoices/991/refund` with that bearer token to the API Gateway / Service (**`PEP`**) (`3`).
3. **Step 4 & 5 (Verify & Decide)**: The **`PEP`** verifies the token's cryptographic signature locally, extracts `sub = user:sara`, and asks the **`PDP`** (`4`): *"Can `user:sara` run `invoices:refund` on `invoice:991`?"* The `PDP` checks tenant ownership and role limits, returning **`ALLOW`** (`5`).
4. **Step 6a & 6b (Execute & Audit)**: Only after receiving `ALLOW` does the `PEP` forward the request to the **Protected Resource** (`6a`) while asynchronously writing a tamper-evident record to the **Immutable Audit Sink** (`6b`), which feeds back into **Pillar 4** governance reviews.

![0.3. The 4 Pillars of IAM & Runtime Control Plane Architecture Diagram](images/00-iam-four-pillars-and-control-plane.svg)

---

### 0.4. Workforce IAM vs. Customer IAM (CIAM) vs. Workload IAM

A classic architectural mistake in system design interviews—and in real startups—is assuming "IAM is just one box" and trying to use the same tool for internal employees, public mobile-app users, and internal microservices. In reality, modern IAM splits into **three specialized domains** because their scale, latency budgets, and threat models are fundamentally different:

1. **Workforce / Enterprise IAM (Protecting Your Employees)**:
   - **The Problem**: Your company has `500` to `100,000` employees using 80 internal tools (AWS Console, GitHub, Jira, Grafana, Payroll). You care deeply about **central IT control**: when HR hires or fires someone in Workday, access across all 80 tools must update automatically (`SCIM 2.0`), and every employee must log in through one corporate Single Sign-On portal (`SAML 2.0` / `OIDC` via Okta or Microsoft Entra ID) with mandatory hardware MFA.
   - **Why It Differs**: Login volume is modest (a few logins per employee per morning), so heavy enterprise governance and strict device-posture checks matter far more than microsecond signup friction.
2. **Customer IAM (`CIAM` — Protecting Your External Users & Tenants)**:
   - **The Problem**: Your consumer app or B2B SaaS serves `100,000` to `1,000,000,000+` external users. Unlike employees, customers **sign themselves up**, use social logins (*Sign in with Google/Apple*) or Passkeys, and generate **hundreds of thousands of API requests per second** during traffic spikes.
   - **Why It Differs**: Even 100ms of login friction drops conversion rates, and AuthZ checks must run in **`< 10ms` at `p99`** while strictly isolating Tenant A's data from Tenant B's data (`ReBAC` + Row-Level Security) so one customer can never peek at another customer's records.
3. **Workload / Machine IAM (Protecting Microservices, Containers & Jobs)**:
   - **The Problem**: Inside your cloud cluster, `payments-service` needs to call `ledger-service` and read from `PostgreSQL`. A Kubernetes container **has no fingers to scan TouchID and cannot solve an SMS OTP**! Historically, developers gave services long-lived static API keys—which attackers loved stealing.
   - **Why It Differs**: Modern Workload IAM achieves **Zero Static Secrets**: the infrastructure runtime (`SPIFFE / SPIRE`, AWS IAM Roles for Service Accounts, HashiCorp Vault) inspects the running container kernel/attestation and automatically injects **short-lived `1-hour` X.509 certificates (`mTLS`)** directly into memory, rotating them continuously with zero human involvement.

| Dimension | Workforce / Enterprise IAM | Customer IAM (CIAM) | Workload / Machine IAM |
| :--- | :--- | :--- | :--- |
| **Who Are the Principals?** | Internal employees, contractors, admins (`100` to `500,000` users) | External consumers & B2B SaaS tenants (`10,000` to `1,000,000,000+` users) | Microservices, containers, CI/CD jobs, daemons, AI agents |
| **Primary Goal** | Zero-trust corporate access, instant HR offboarding, compliance | Frictionless signup/login, extreme read QPS (`p99 < 10ms`), tenant isolation | **Zero static secrets**, automated short-lived cert/token rotation |
| **Core Protocols & Tools** | `SAML 2.0`, `OIDC`, `SCIM 2.0`, `Kerberos` (Okta, Microsoft Entra ID) | `OAuth 2.1 + PKCE`, `Passkeys`, `JWT` / Session Redis (Auth0, Cognito, Custom) | `mTLS`, `SPIFFE / SPIRE` X.509 SVIDs, Cloud Workload Identity, HashiCorp Vault |
| **Authorization Focus** | Job-function `RBAC` + contextual `ABAC` + Privileged Access (`PAM`) | Fine-grained `ReBAC` (Zanzibar) + Multi-Tenant `RLS` (preventing BOLA/IDOR) | Service-to-service mesh allowlists (Envoy / Istio / OPA) & least-privilege IAM roles |

## 1. Part 1: Core Security Principles, Zero-Trust & STRIDE Threat Modeling

### 1.1. First Principles: Security Beyond Web APIs

**Identity and Access Management (IAM)** is a universal foundational pillar of computer science—not merely a feature of HTTP APIs. Every computing boundary that manages state or executes privileged instructions enforces **Authentication (AuthN)** and **Authorization (AuthZ)**:

| System Boundary | Authentication (Proving Identity) | Authorization (Enforcing Permissions) |
| :--- | :--- | :--- |
| **Operating System Kernel** | Linux `PAM` login, Windows Hello biometrics | UID/GID checks, POSIX `rwx` bits, Linux Capabilities (`CAP_NET_BIND_SERVICE`) |
| **Database Engine** | TCP/Unix socket login via `SCRAM-SHA-256` or client cert | SQL `GRANT SELECT`, table ownership, Row-Level Security (`RLS`) policies |
| **Network & Infrastructure** | SSH `Ed25519` keypair, WPA3 `802.1X`, WireGuard keys | Stateful firewall rules, VPC Security Groups, VLAN segmentation |
| **Web / Mobile APIs** | Session Cookie, JWT (`RS256`), PASETO, WebAuthn Passkey | OAuth Scopes, RBAC/ABAC/ReBAC policy checks on target resource IDs |
| **Internal Microservices** | SPIFFE X.509 SVID over Mutual TLS (`mTLS`) | Envoy / OPA service-to-service method & path allowlists |

### 1.2. The CIA Triad & Non-Repudiation

Every security control in system design protects one or more of four core properties:

1. **Confidentiality**: Preventing unauthorized parties from reading sensitive data in transit (`TLS 1.3`) or at rest (`AES-256-GCM` envelope encryption).
2. **Integrity**: Guaranteeing that data or tokens cannot be silently modified in transit or storage (`HMAC-SHA256`, digital signatures `Ed25519`/`RS256`, AEAD authentication tags).
3. **Availability**: Ensuring legitimate users can reliably access the system even under malicious load (rate limiting, DDoS scrubbing, stateless edge token verification).
4. **Non-Repudiation**: Cryptographic proof that a specific actor performed an action and cannot later deny it (asymmetric digital signatures + immutable append-only audit logs).

### 1.3. Foundational Engineering Invariants

- **Principle of Least Privilege (PoLP)**: Every user, process, container, and database connection must hold only the minimum permissions required for the minimum duration necessary.
- **Defense in Depth (Layered Security)**: Never rely on a single perimeter check. If an API Gateway is misconfigured, the downstream microservice must still verify the caller's identity, and the database must still enforce tenant isolation via Row-Level Security.
- **Fail-Closed (Fail-Secure) Defaults**: If a policy engine times out, a signature header is malformed, or a permission rule is missing, the system **must default to `DENY`**, never `ALLOW`.
- **Separation of Duties & Blast Radius Containment**: Compromising one service or one signing key must never grant lateral control over unrelated tenants or subsystems.

### 1.4. Perimeter Security vs. Zero-Trust Architecture

Legacy enterprise networks relied on the **"Castle-and-Moat"** model: any traffic outside the corporate VPN/firewall was untrusted, while any traffic *inside* the private VPC was implicitly trusted. Once an attacker breached a single container (e.g., via SSRF or a supply-chain dependency), they could move laterally across internal databases and microservices unchallenged.

**Zero-Trust Architecture (NIST SP 800-207)** eliminates implicit network trust: **location on a private subnet grants zero privilege**. Every single request—external or internal—must be mutually authenticated, encrypted in transit, and explicitly authorized.

![1.4. Perimeter Security vs. Zero-Trust Architecture Diagram](images/01-14-perimeter-security-vs-zero-trust-arch.svg)

---

### 1.5. STRIDE Threat Modeling Framework

Before designing any system component, engineers apply Microsoft's **STRIDE** taxonomy to systematically enumerate threats and map deterministic architectural mitigations:

| Threat Category | Security Property Violated | Concrete System Attack Example | Architectural Mitigation |
| :--- | :--- | :--- | :--- |
| **S — Spoofing** | Authentication | Attacker forges a user header (`X-User-Id: 1`) directly to an internal service | Enforce cryptographic tokens (`JWT RS256`) and mutual TLS (`mTLS`) on every hop |
| **T — Tampering** | Integrity | Attacker modifies `"role": "user"` to `"admin"` in a cookie or request payload | Sign payloads/tokens (`HMAC` / `Ed25519`); use `TLS 1.3` AEAD ciphers in transit |
| **R — Repudiation** | Non-Repudiation | Malicious insider deletes a production ledger entry and denies doing it | Immutable WORM audit logs recording verified `sub`, `jti`, IP, timestamp, and signed diff |
| **I — Information Disclosure** | Confidentiality | Leaking PII inside a Base64 JWT payload or returning stack traces in `500` errors | Keep tokens minimal/opaque; encrypt sensitive data with KMS envelope keys; RFC 7807 errors |
| **D — Denial of Service** | Availability | Credential-stuffing bot sends 50,000 `/login` calls/sec, exhausting CPU via `Argon2id` | Edge Token-Bucket rate limiting, IP reputation blocks, CAPTCHA/WebAuthn pre-checks |
| **E — Elevation of Privilege** | Authorization | User `104` calls `GET /v1/invoices/105` and reads another customer's invoice (**BOLA/IDOR**) | Mandatory object-level ownership checks (ReBAC / ABAC / PostgreSQL RLS) on every query |

## 2. Part 2: Authentication (AuthN — Proving Identity Across All Systems)

### 2.1. Identification vs. Authentication vs. Authorization

New engineers frequently conflate these three terms—especially because HTTP mistakenly named status code `401 Unauthorized` when it actually means **Unauthenticated**! In reality, every secure system executes **three strictly ordered steps**:

1. **Step 1 — Identification (*"Claiming Who You Are"*)**:
   The caller presents a public label—such as typing `sara@acme.com`, passing `X-Api-Key-Id: key_88`, or presenting a certificate Subject URI. **Identification proves nothing on its own**; anyone can type your email address into a login screen.
2. **Step 2 — Authentication (`AuthN` — *"Cryptographically Proving That Claim"*)**:
   The system verifies that the caller actually possesses the secret or private key tied to that identifier (e.g., matching an `Argon2id` password hash, verifying a `WebAuthn` hardware signature, or validating an `mTLS` client handshake).
   - **If Step 2 fails**: Return **`401 Unauthorized` (Unauthenticated)**—meaning *"I do not know who you are yet; please present valid credentials."*
3. **Step 3 — Authorization (`AuthZ` — *"Checking What That Verified Identity May Do"*)**:
   Only *after* Authentication succeeds does the system check whether **verified `user:sara`** has permission to perform the requested action on the requested object (e.g., `DELETE /v1/payroll/2026`).
   - **If Step 3 fails**: Return **`403 Forbidden` (Unauthorized)**—meaning *"I know 100% that you are Sara, and Sara is forbidden from deleting Payroll. Logging in again will not change this."*

![2.1. Identification vs. Authentication vs. Authorization Architecture Diagram](images/02-21-identification-vs-authentication-vs-a.svg)

---

### 2.2. The Three Authentication Factors

Strong authentication combines independent factor classes so compromising one factor does not compromise the account:
1. **Something You Know (Knowledge)**: Password, passphrase, PIN.
2. **Something You Have (Possession)**: Hardware YubiKey, phone Secure Enclave holding a Passkey private key, Authenticator TOTP app, smart card.
3. **Something You Are (Inherence / Biometrics)**: Fingerprint (TouchID), 3D facial geometry (FaceID), iris scan. *(Note: Modern biometrics unlock a local hardware cryptographic key rather than sending raw biometric templates over the network.)*

### 2.3. Password Storage Invariants: Hashing, Salting & KMS Peppering

If your system accepts passwords, storing them safely is a non-negotiable engineering invariant:

1. **Why Fast Hashes (`MD5`, `SHA-1`, `SHA-256`) Are Catastrophic for Passwords**:
   General-purpose hashes are engineered for speed. A single modern GPU cluster can compute **tens of billions of `SHA-256` hashes per second**, cracking 8-character passwords in minutes after a database leak.
2. **Unique Per-User Cryptographic Salt**:
   A random `16-byte` (`128-bit`) salt generated per password prevents attackers from using precomputed **Rainbow Tables** and ensures two users with the same password produce completely different hashes.
3. **Memory-Hard Adaptive Key Derivation Functions (KDFs)**:
   - **`Argon2id` (Gold Standard — OWASP #1 Recommendation)**: Winner of the Password Hashing Competition. Deliberately consumes tunable **RAM** (e.g., `19 MiB`–`64 MiB` per hash) and CPU iterations, neutralizing GPU/ASIC parallel cracking hardware.
   - **`BCrypt`**: Time-tested CPU-hard KDF (`cost >= 12`), though it truncates inputs at `72 bytes` and lacks `Argon2id`'s memory-hardness.
   - **`scrypt`**: Memory-hard precursor to `Argon2id`.
4. **Secret Peppering (Defense Against SQL Injection Leaks)**:
   Before (or after) hashing, combine the password with a high-entropy **Pepper** (`HMAC-SHA256(pepper, password)`) where the `pepper` is stored in a **Hardware Security Module (HSM) / KMS** or environment secret—**never inside the database**. Even if an attacker dumps the entire `users` SQL table via SQL injection, they cannot run offline brute-force attacks without the KMS pepper.

Canonical encoded `Argon2id` hash string stored in a single `VARCHAR` column:
```text
$argon2id$v=19$m=65536,t=3,p=4$c29tZXJhbmRvbXNhbHQ$RdescudvJCsgt3ub+b+dWRWJTmaaJObG
```

### 2.4. Multi-Factor Authentication (MFA): TOTP vs. Passkeys (WebAuthn / FIDO2)

#### Why Traditional 6-Digit MFA Codes Still Get Phished
Most people assume adding a 6-digit Google Authenticator (`TOTP`) or SMS code makes an account unhackable. Unfortunately, modern attackers use **Real-Time Adversary-in-the-Middle (`AitM`) Reverse Proxies** (e.g., Evilginx):
1. You click a convincing link to `paypa1-security.com` (an attacker-controlled proxy mirroring the real `paypal.com` page).
2. You type your password **and** your live 6-digit `TOTP` code into the fake page.
3. Within `50 milliseconds`, the attacker's server forwards both your password and that still-valid 6-digit code to the real `paypal.com`, steals the resulting session cookie, and owns your account! Because a human typed the code, **nothing checked whether the domain in the address bar was genuine**.

#### How Passkeys (`WebAuthn` / `FIDO2`) Make Phishing Mathematically Impossible
**Passkeys** replace shared passwords and 6-digit codes with **origin-bound public-key cryptography** stored inside your phone or laptop's hardware **Secure Enclave / TPM**:
- When you register on `paypal.com`, your device generates a unique `Ed25519`/`ES256` keypair tied strictly to the exact string `rpId = "paypal.com"` and sends **only the Public Key** to PayPal's server.
- Later, if you accidentally visit `paypa1-security.com`, your browser inspects the real TLS domain (`paypa1-security.com`), sees that no Passkey exists for `paypa1-security.com`, and **refuses to sign anything**. Even if tricked into signing, the cryptographic signature embeds `origin = "https://paypa1-security.com"`, which the real `paypal.com` server immediately rejects!

| MFA Mechanism | How It Works | Phishing Resistant? | Operational Trade-Off |
| :--- | :--- | :--- | :--- |
| **SMS / Email OTP** | Sends a 6-digit code over cellular SS7 or SMTP | **No** (Vulnerable to SIM-swapping & real-time phishing proxies) | Lowest friction fallback, weakest security |
| **TOTP (RFC 6238)** | Authenticator app computes `HMAC-SHA1(shared_secret, floor(unix_time / 30))` | **No** (Attacker on fake domain `paypa1.com` can relay the 6-digit code in real time) | Offline-capable, standard baseline MFA |
| **Passkeys / WebAuthn (FIDO2)** | Device Secure Enclave generates an `Ed25519`/`ES256` keypair bound strictly to the exact browser origin (`rpId: paypal.com`) | **Yes (100% Immune)** — Browser refuses to sign challenges for lookalike domains | Gold standard passwordless + MFA in one tap |

![2.4. Multi-Factor Authentication (MFA): TOTP vs. Passkeys (WebAuthn / FIDO2) Architecture Diagram](images/03-24-multi-factor-authentication-mfa-totp-.svg)

---

### 2.5. Non-Web & Infrastructure Authentication (OS, SSH, Kerberos, DB, mTLS)

Authentication extends far beyond HTTP cookies and web logins—every operating system, shell, network directory, database, and internal service mesh relies on specialized cryptographic protocols:

1. **Operating Systems (`PAM` — Pluggable Authentication Modules)**:
   Linux decouples login applications (`login`, `sshd`, `sudo`) from authentication mechanisms via `/etc/pam.d/` stacks (`pam_unix.so` checking `/etc/shadow`, `pam_u2f.so` checking YubiKeys, `pam_sss.so` checking enterprise directories).
2. **SSH Public-Key Authentication**:
   The server stores only `~/.ssh/authorized_keys` (public keys). During connection, the server sends a session-bound challenge; the client proves possession of `~/.ssh/id_ed25519` by signing the challenge locally.
3. **Kerberos (Enterprise LAN / Active Directory)**:
   Designed at MIT for mutual authentication across untrusted networks using symmetric-key cryptography and short-lived encrypted **Tickets**:

![2.5. Non-Web & Infrastructure Authentication (OS, SSH, Kerberos, DB, mTLS) Architecture Diagram](images/04-25-non-web-infrastructure-authentication.svg)

---

4. **Database Authentication (`SCRAM-SHA-256`)**:
   Modern PostgreSQL and MongoDB use **Salted Challenge Response Authentication Mechanism (SCRAM)** so neither the plaintext password nor an unsalted hash ever crosses the TCP connection, while also proving the server knows the expected verifier.
5. **Mutual TLS (`mTLS` / X.509 Client Certificates)**:
   In standard TLS, only the server presents a certificate. In **mTLS**, the server sends a `CertificateRequest` frame during the TLS 1.3 handshake, and the client must present a valid X.509 certificate signed by a trusted internal Certificate Authority (CA) and prove possession of its private key via `CertificateVerify`.

## 3. Part 3: Session & Token Mechanics (Stateful vs. Stateless Identity)

Once an actor completes Authentication, the system must remember that verified identity across subsequent operations without re-prompting credentials on every request.

### 3.1. Stateful Sessions (Opaque Cookie + Redis)

The server generates a cryptographically random `256-bit` opaque identifier (e.g., `sid_9f8a7b...` via CSPRNG), stores the session record in an in-memory cluster (**Redis**) with a sliding/absolute TTL, and sets an HTTP response cookie:

```http
Set-Cookie: __Host-sid=9f8a7b6c5d4e3f2a1b0c9d8e7f6a5b4c; Secure; HttpOnly; SameSite=Lax; Path=/; Max-Age=86400
```

- **`__Host-` Cookie Prefix**: Forces the browser to guarantee `Secure` (HTTPS only), `Path=/`, and **no `Domain` attribute** (preventing compromised sibling subdomains like `blog.example.com` from overwriting session cookies on `app.example.com`).
- **`HttpOnly`**: Blocks `document.cookie` access in JavaScript, neutralizing XSS session-theft scripts.
- **`SameSite=Lax` / `Strict`**: Mitigates Cross-Site Request Forgery (CSRF) on cross-origin state-mutating requests.
- **Architectural Superpower**: **Instantaneous O(1) Revocation**. If a user clicks *"Log out all devices"* or an admin bans an account, `DEL session:9f8a7b...` in Redis terminates access across the entire fleet within 1 millisecond.

### 3.2. Stateless Bearer Tokens: JSON Web Tokens (JWT, RFC 7519) Deep Dive

Instead of storing session state on the server, a **JSON Web Token (JWT)** serializes identity claims into a JSON object, cryptographically signs it (`JWS`), and hands it to the client (`Authorization: Bearer <token>`). Downstream services verify the signature mathematically in CPU without querying a central session database.

![3.2. Stateless Bearer Tokens: JSON Web Tokens (JWT, RFC 7519) Deep Dive Architecture Diagram](images/05-32-stateless-bearer-tokens-json-web-toke.svg)

---

#### A. Registered Claims Every Production JWT Must Validate
- `iss` (**Issuer**): Exact URI of the trusted Identity Provider.
- `sub` (**Subject**): Immutable user/workload identifier (never use mutable emails as `sub`).
- `aud` (**Audience**): Explicit recipient identifier (e.g., `payments-service`). **Critical**: Without `aud` validation, an attacker who obtains a valid JWT meant for a low-security `comments-service` can replay that exact JWT against `payments-service` (**Cross-Service Token Confusion**).
- `exp` (**Expiration Time**) & `nbf` (**Not Before**): Enforces short token lifetimes (with a small 30-second clock-skew leeway).
- `jti` (**JWT ID**): Unique UUID enabling replay protection and targeted denylist revocation.

#### B. Symmetric (`HS256`) vs. Asymmetric (`RS256` / `ES256` / `EdDSA`)
- **`HS256` (Symmetric HMAC)**: Uses **one shared secret** to both sign and verify. Dangerous in microservices: if 25 services verify tokens, all 25 hold the master signing secret—compromising any low-tier service allows an attacker to mint arbitrary admin JWTs.
- **`RS256` / `ES256` / `EdDSA` (Asymmetric)**: **Only the Auth Server holds the Private Key**. Every verifier fetches read-only Public Keys from `/.well-known/jwks.json` using the header's `kid` (Key ID). Compromising a downstream microservice yields zero ability to forge tokens.

#### C. Access Token + Refresh Token Rotation Architecture
Because stateless JWTs remain valid until `exp`, production systems split lifetime into two tiers:
1. **Access Token (JWT, TTL `5–15 min`)**: Stateless, short-lived, attached to API calls.
2. **Refresh Token (Opaque CSPRNG token, TTL `7–30 days`)**: Stored statefully in the Auth DB with a `token_family_id` and `generation_counter`.
   - **Refresh Token Rotation**: Calling `POST /auth/refresh` consumes the current refresh token, marks it `USED`, and issues a new pair.
   - **Automatic Theft Detection**: If an attacker steals a refresh token and either the attacker or the legitimate user replays an already-`USED` token from that family, the Auth Server detects the duplicate redemption and **immediately revokes the entire `token_family_id`**, forcing re-authentication.

#### D. Critical JWT Footguns & Mandatory Defenses
- **Payload Visibility**: Base64URL is **encoding, not encryption**. Never place secrets, PII, or internal database IDs in a `JWS` payload.
- **Algorithm Confusion (`alg: none` & `RS256 -> HS256`)**: Always hardcode an explicit server-side `algorithms = ["RS256"]` allowlist in your verification library—never trust the unverified header's `alg` field to dictate verification mode.
- **Browser Storage**: Avoid `localStorage` (accessible to any XSS payload). Prefer `HttpOnly` cookies (with `SameSite` + CSRF protection) or a **Backend-for-Frontend (BFF)** that keeps tokens entirely server-side.

### 3.3. Modern Alternatives to JWT (PASETO, Phantom Tokens, API Keys, HMAC, Biscuits)

While JWTs are ubiquitous, they carry painful trade-offs: their Base64 payloads are readable by anyone, they cannot be revoked instantly without re-introducing server state, and historical JWT libraries suffered catastrophic `alg` header bugs. Modern architectures solve these limits with five specialized patterns:

1. **The Phantom Token Pattern (Best of Both Worlds for API Gateways)**:
   - **How it works**: Outside your network, mobile and browser clients receive only a **random, meaningless opaque token** (`tok_8f92a...`). When a request hits your **API Gateway**, the Gateway looks up that opaque token in Redis / the `IdP` (`O(1)` instant revocation check!), swaps it for a rich internal signed `JWT`, and forwards the `JWT` to internal microservices.
   - **Why engineers love it**: External attackers see zero internal claims (`user_id`, `roles`, `tenant_id` never leak to browsers), revoking an opaque token at the Gateway takes `1ms`, and internal microservices still enjoy fast stateless `JWT` verification!
2. **PASETO (*Platform-Agnostic Security Tokens*)**:
   - **How it works**: Replaces JWT's dangerous "choose-your-own-algorithm" JSON header with rigid versioned suites: `v4.public` always uses `Ed25519` asymmetric signatures, and `v4.local` always uses `XChaCha20-Poly1305` authenticated **encryption** (hiding payload contents completely).
3. **Prefixed API Keys (`sk_live_...`) + Hashed Storage**:
   - **How it works**: Used by developer platforms (Stripe, GitHub, OpenAI) for server-to-server scripts. Adding a human-readable prefix like `sk_live_` lets GitHub Secret Scanning automatically detect and revoke accidentally committed keys within seconds, while the provider stores only `SHA-256(api_key)` in its database (just like a password!).
4. **HMAC Request Signing (`AWS SigV4` / Webhook Verification)**:
   - **How it works**: Instead of sending a bearer secret over the wire, the caller computes `HMAC-SHA256(secret_key, HTTP_Method + URI + Timestamp + SHA256(Body))` and sends only that signature. Even if an attacker intercepts the request, they neither learn the `secret_key` nor can they tamper with a single byte of the JSON body or replay it 10 minutes later!
5. **Macaroons & Biscuits (Offline Token Attenuation)**:
   - **How it works**: Imagine Microservice A holds a token allowing `read` and `write` on `folder:42`, and wants to ask untrusted Worker B to *only read* `file:99` for the next 60 seconds. With **Biscuits** (public-key Datalog caveats), Microservice A can append a restriction (*caveat*) directly onto the token **offline in 0.1ms without calling the Auth Server**—and Worker B mathematically cannot strip that restriction off!

| Token Architecture | Cryptographic Model | Payload Confidential? | Instant Revocation? | Primary System Design Fit |
| :--- | :--- | :--- | :--- | :--- |
| **Stateful Session Cookie** | 256-bit CSPRNG ID + Redis | **Yes** (100% server-side) | **Yes** (`O(1)` Redis `DEL`) | Web apps, SaaS dashboards, BFF architectures |
| **JWT (`JWS`)** | Signed JSON (`RS256` / `ES256`) | **No** (Base64 readable) | Hard (Requires `jti` denylist) | OIDC ecosystems, multi-service stateless auth |
| **PASETO (`v4.local` / `v4.public`)** | Versioned fixed crypto (`XChaCha20-Poly1305` / `Ed25519`) | **`v4.local`: Yes** / `v4.public`: No | Same as JWT | Drop-in safer replacement eliminating JWT `alg` bugs |
| **Phantom Token Pattern** | Opaque token outside -> Gateway Introspection -> Internal JWT | **Yes** (External callers see random string) | **Yes** (Revoke at Gateway/IdP) | Public Enterprise APIs & Banking microservices |
| **API Keys (`sk_live_...`)** | Prefixed random secret; server stores `SHA-256(key)` | **Yes** | **Yes** (Delete DB row) | Developer programmatic APIs (Stripe, OpenAI) |
| **HMAC Signing (AWS SigV4)** | `HMAC-SHA256(secret, method + URI + timestamp + bodyHash)` | N/A (Signs request itself) | **Yes** (Deactivate Access Key) | Cloud infrastructure APIs & Webhook verification |
| **Macaroons / Biscuits** | Chained HMACs (Macaroons) or Public-Key Datalog (**Biscuits**) | No | Short TTL + Caveats | **Offline Attenuation**: Delegating narrower sub-tokens without calling IdP |

![3.3. Modern Alternatives to JWT (PASETO, Phantom Tokens, API Keys, HMAC, Biscuits) Architecture Diagram](images/06-33-modern-alternatives-to-jwt-paseto-pha.svg)

---

## 4. Part 4: Federated Identity, Delegation & Single Sign-On (SSO)

### 4.1. Why Password Sharing Failed: Delegation vs. Authentication

In the early web, if a calendar app wanted to import your Gmail contacts, it asked for your **raw Google email and password**—granting the third-party app permanent, unrestricted access to read your emails, delete your files, and impersonate you, with no way to revoke just that app without changing your Google password.

- **OAuth 2.0 is a Delegation / Authorization Framework**: It lets a **Resource Owner** (User) grant a **Client** (Third-Party App) a **scoped, time-bound Access Token** to access a **Resource Server** (API) via an **Authorization Server**—without the Client ever seeing the user's password.
- **OpenID Connect (OIDC) is an Authentication Protocol**: Built directly on top of OAuth 2.0, OIDC adds a standardized **`id_token` (JWT)** and `/userinfo` endpoint so the Client also learns *who the user is* (Single Sign-On).

### 4.2. OAuth 2.0 / OAuth 2.1 Grant Flows & PKCE

Modern **OAuth 2.1** consolidates best practices and **deprecates** the legacy *Implicit Flow* (which leaked tokens in browser URL fragments) and *Resource Owner Password Credentials Flow*. Three canonical flows govern modern systems:

1. **Authorization Code Flow with PKCE (RFC 7636) — For All User-Facing Apps (Web, SPA, Mobile, Desktop)**:
   Protects against **Authorization Code Interception** (e.g., a malicious mobile app registering the same custom URI scheme `myapp://callback`):
   - Client generates a random secret `code_verifier` and computes `code_challenge = Base64Url(SHA256(code_verifier))`.
   - Client redirects the browser to `/authorize?response_type=code&code_challenge=...&code_challenge_method=S256&state=...`.
   - User authenticates on the IdP domain; IdP redirects back with a one-time `code`.
   - Client exchanges `code` + raw `code_verifier` at `POST /oauth/token`. Even if an attacker intercepted `code`, they cannot redeem it without `code_verifier`.

![4.2. OAuth 2.0 / OAuth 2.1 Grant Flows & PKCE Architecture Diagram](images/07-42-oauth-20-oauth-21-grant-flows-pkce.svg)

---

2. **Client Credentials Flow — For Machine-to-Machine (M2M) Daemons & Cron Jobs**:
   No human user is involved. A backend service authenticates directly to `POST /oauth/token` (`grant_type=client_credentials`) using mTLS or asymmetric `private_key_jwt` (preferred over static `client_secret` strings) to obtain a short-lived M2M access token.
3. **Device Authorization Flow (RFC 8628) — For Input-Constrained Devices (Smart TVs, CLI Tools)**:
   The CLI/TV displays a short code (`WDJB-MJHT`) and QR link (`https://auth.example.com/device`); the user approves login on their phone while the CLI polls `/oauth/token` until approved.

### 4.3. OpenID Connect (OIDC): The Identity Layer Atop OAuth 2.0

When a client includes the `openid` scope (`scope=openid profile email`), the IdP returns an **`id_token` (signed JWT)** alongside the `access_token`:
- **`id_token` vs. `access_token` Rule**:
  - The **`id_token`** is strictly for the **Client App** to read who logged in (`sub`, `name`, `email`, `nonce` replay check). **Never send an `id_token` to an API to authorize requests.**
  - The **`access_token`** is strictly for the **Resource API** (`aud: api.example.com`). Clients should treat `access_token` as opaque and never parse it for UI login state.

### 4.4. Enterprise B2B SSO & Lifecycle: SAML 2.0 & SCIM 2.0

When selling B2B SaaS to large enterprises (banks, hospitals, Fortune 500s), engineering teams must integrate with corporate Workforce Identity Providers (Okta, Microsoft Entra ID, Ping Identity):

| Dimension | OpenID Connect (OIDC) | SAML 2.0 (Security Assertion Markup Language) |
| :--- | :--- | :--- |
| **Wire Format** | Lightweight JSON + Compact JWTs | Verbose Digitally Signed XML (`<saml:Assertion>`) |
| **Transport Binding** | RESTful HTTPS (`GET` Redirects + `POST /token`) | Browser HTML Form Auto-POST (`HTTP-POST` Binding to ACS URL) |
| **Mobile & SPA Support** | Native first-class design | Poor (Designed for server-rendered browser redirects) |
| **Primary Ecosystem** | Modern consumer apps, APIs, cloud-native SaaS | Enterprise B2B Workforce SSO, Government, Legacy ERPs |
| **Critical Security Pitfall** | Algorithm confusion / missing `nonce` or `state` check | **XML Signature Wrapping (XSW)** — parser reads unsigned XML node while verifying signed node |

**SCIM 2.0 (System for Cross-domain Identity Management, RFC 7644)**:
SSO alone only handles *login*—if an employee is fired in Okta, their active session or resource ownership inside 50 SaaS tools might linger unless deprovisioned. **SCIM 2.0** is a standardized REST webhook/API contract (`/scim/v2/Users`, `/scim/v2/Groups`) through which corporate IdPs automatically **create, update roles, and instantly deactivate user accounts** across all connected SaaS applications the moment HR updates employment status.

## 5. Part 5: Authorization Models (AuthZ — Enforcing Permissions)

### 5.1. Coarse-Grained vs. Fine-Grained AuthZ & Preventing BOLA / IDOR

**Broken Object-Level Authorization (BOLA / IDOR)** is ranked **#1 on the OWASP API Security Top 10**:
- **Coarse-Grained Check (Necessary, Not Sufficient)**: *"Does this caller hold the scope `invoices:read`?"* -> `YES`.
- **Fine-Grained Object Check (Mandatory)**: *"Is `user:sara` authorized to read **specifically `invoice:99812`**?"*
  If the SQL query runs `SELECT * FROM invoices WHERE id = 99812` without scoping `AND tenant_id = :callerTenantId` (or checking a ReBAC graph), any logged-in user can enumerate every invoice in the company.

### 5.2. Access Control Lists (ACLs)

Permissions are attached directly to each resource as a list of `(Principal, AllowedActions)` entries:
- **Examples**: Unix/POSIX permissions (`chmod 0640`, extended `setfacl`), Windows NTFS ACLs, AWS S3 Bucket ACLs.
- **Strength**: Simple to answer *"Who has access to File X?"*
- **Weakness**: Painful at enterprise scale to audit *"Every single resource across the company that Alice can access"* (requires scanning millions of ACLs).

### 5.3. Role-Based Access Control (RBAC)

Introduces an indirection layer of business **Roles** between Users and Permissions:
`User -> assigned Role(s) -> grants Permission(s)` (e.g., `sara -> BillingAdmin -> [invoices:read, invoices:refund]`).
- **Strength**: Clean alignment with organizational job titles; trivial onboarding and auditing.
- **The "Role Explosion" Anti-Pattern**: Pure RBAC cannot express resource-specific ownership or context without creating thousands of roles (`BillingAdmin_RegionEU_Tenant42`, `Editor_Doc881`, `Editor_Doc882`). When roles encode data IDs, you need **ABAC** or **ReBAC**.

### 5.4. Attribute-Based Access Control (ABAC)

Evaluates boolean policy rules dynamically over four bags of attributes at request time:
1. **Subject Attributes**: `user.department == "Finance"`, `user.clearance_level >= 3`
2. **Resource Attributes**: `invoice.amount <= 10000`, `invoice.tenant_id == user.tenant_id`, `document.classification != "TOP_SECRET"`
3. **Action Attributes**: `action == "approve"`
4. **Environment / Context Attributes**: `request.device_managed == true`, `request.hour BETWEEN 9 AND 18`, `request.risk_score < 20`

- **Examples**: AWS IAM Condition keys, XACML, Open Policy Agent (OPA).
- **Trade-Off**: Extremely expressive without role explosion, but reverse-lookup queries (*"List all documents Sara can view"*) are expensive unless attributes map cleanly to indexed SQL `WHERE` clauses.

### 5.5. Relationship-Based Access Control (ReBAC & Google Zanzibar)

Introduced at planetary scale by **Google Zanzibar** (the global authorization system behind Google Docs, Drive, YouTube, and Cloud IAM, serving `>10 million` permission checks/sec at `<10ms p95` latency) and implemented in open source by **SpiceDB**, **OpenFGA**, and **Ory Keto**.

In ReBAC, permissions are derived from **directed graph relationships (Relation Tuples)** of the form:
```text
<object_type>:<object_id>#<relation>@<subject_type>:<subject_id>[#<optional_subject_relation>]
```

Concrete Google Docs / Collaborative Folder Sharing Example:
1. `org:acme#member@user:sara` *(Sara is a member of Organization Acme)*
2. `folder:eng_specs#viewer@org:acme#member` *(Every member of Acme is a viewer of the `eng_specs` folder)*
3. `doc:api_roadmap#parent@folder:eng_specs` *(Document `api_roadmap` lives inside `eng_specs`)*

When Sara opens `doc:api_roadmap`, the ReBAC engine traverses the graph (`doc:api_roadmap -> parent folder:eng_specs -> viewer org:acme#member -> user:sara`) and proves authorization in milliseconds!

![5.5. Relationship-Based Access Control (ReBAC & Google Zanzibar) Architecture Diagram](images/08-55-relationship-based-access-control-reb.svg)

---

> **The NewEnemy Problem & `Zookies`**: In distributed ReBAC (Google Zanzibar), if Alice removes Bob from an ACL *and immediately* posts secret content to the document, stale replica caches must never let Bob read the new content using the old cached ACL. Zanzibar solves this using **Zookies** (consistency tokens backed by Spanner TrueTime timestamps stored alongside content revisions) enforcing `at_least_as_fresh` causal read consistency.

### 5.6. Master Authorization Paradigm Comparison Matrix

Choosing the right authorization model depends on whether your permissions attach to static job roles, dynamic contextual attributes, or recursive resource-sharing graphs. Compare the four core paradigms side by side below:

| Dimension | ACL | RBAC | ABAC | ReBAC (Zanzibar) |
| :--- | :--- | :--- | :--- | :--- |
| **Core Primitive** | Per-object `(User, Perm)` list | `User -> Role -> Permission` | Dynamic attribute boolean rules | Graph relation tuples |
| **Setup Complexity** | Low | Low | Medium–High | Medium–High |
| **Handles Hierarchies / Sharing?** | Poor (Manual copy) | Poor (**Role Explosion**) | Moderate | **Native & Recursive** (Folders -> Docs -> Orgs) |
| **Context-Aware (Time/IP/Amount)?** | No | No | **Yes (Native)** | Via Caveats / Conditional Tuples |
| **"List All Accessible Items" Speed** | Slow | Fast (Role filter) | Medium (Needs SQL pushdown) | Fast (`LookupResources` graph index) |
| **Best Use Case** | OS files, simple buckets | Internal SaaS & Admin portals | Cloud IAM, Financial rules, Zero-Trust context | Collaborative SaaS (Docs, Notion, GitHub, Drive) |

> **Production Hybrid Pattern**: Most world-class systems combine **RBAC + ReBAC + ABAC**—using **RBAC** for coarse org roles, **ReBAC** for nested workspace/folder/resource hierarchies, and **ABAC caveats** for contextual constraints (e.g., spending limits or IP allowlists).

### 5.7. Externalized Policy Engines (Open Policy Agent / Rego & Cedar)

Hardcoding `if (user.isAdmin() || doc.getOwnerId().equals(user.getId()))` across 40 microservices in Java, Go, Python, and Node.js causes policy drift and security bugs. **Externalized Policy-as-Code** decouples **Policy Decision Points (PDP)** (e.g., **OPA** sidecar or **AWS Cedar** library) from **Policy Enforcement Points (PEP)** (your service/gateway):

Example **Open Policy Agent (Rego)** policy enforcing tenant isolation, RBAC, and ABAC spending limits:
```rego
package payments.authz

import rego.v1

default allow := false

# Allow admins in the same tenant to refund any invoice
allow if {
    input.subject.tenant_id == input.resource.tenant_id
    "billing_admin" in input.subject.roles
    input.action == "invoices:refund"
}

# Allow support agents in the same tenant to refund invoices up to 500 USD during business hours
allow if {
    input.subject.tenant_id == input.resource.tenant_id
    "support_agent" in input.subject.roles
    input.action == "invoices:refund"
    input.resource.amount_usd <= 500
    input.context.mfa_verified == true
}
```

### 5.8. Data-Layer Enforcement: PostgreSQL Row-Level Security (RLS)

In multi-tenant SaaS architectures, even a single missing `WHERE tenant_id = ?` in an ORM query causes catastrophic cross-tenant data leakage. **PostgreSQL Row-Level Security (RLS)** enforces tenant authorization **inside the database kernel itself**:

```sql
-- 1. Enable and force RLS even for table owners
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders FORCE ROW LEVEL SECURITY;

-- 2. Enforce strict tenant isolation automatically on every SELECT, UPDATE, DELETE, and INSERT
CREATE POLICY tenant_isolation_policy ON orders
    USING (tenant_id = current_setting('app.current_tenant_id')::uuid)
    WITH CHECK (tenant_id = current_setting('app.current_tenant_id')::uuid);

-- 3. Inside each backend database transaction, bind the verified JWT tenant claim locally:
BEGIN;
SET LOCAL app.current_tenant_id = '7c9e6679-7425-40de-944b-e07fc1f90ae7';
SELECT * FROM orders; -- Automatically returns ONLY rows belonging to tenant 7c9e6679...!
COMMIT;
```

## 6. Part 6: Applied Cryptography, Secrets Management & Workload Identity

### 6.1. Cryptographic Primitives Decision Matrix

Choosing the wrong cryptographic primitive (e.g., using raw `AES-ECB`, using `SHA-256` for passwords, or confusing encoding with encryption) breaks system security immediately:

| Security Goal | Recommended Primitive (2026 Standard) | Avoid / Deprecated | Key Property |
| :--- | :--- | :--- | :--- |
| **Data Integrity / Checksums** | `SHA-256`, `SHA-512`, `BLAKE3` | `MD5`, `SHA-1` (Collision broken) | Fast one-way digest; **no secret key** |
| **Password Hashing** | **`Argon2id`** (`m=64MiB, t=3, p=4`), `BCrypt` | `SHA-256`, `MD5`, `PBKDF2` (low iter) | Slow, memory-hard + unique salt |
| **Message Authentication (Webhooks / Cookies)** | **`HMAC-SHA256`** (verified via constant-time compare!) | Naive `secret + msg` hash (`SHA1` length-extension bug) | Symmetric integrity + authenticity |
| **Symmetric Encryption (Data at Rest / Tokens)** | **`AES-256-GCM`**, **`XChaCha20-Poly1305`** (AEAD) | `AES-ECB`, unauthenticated `AES-CBC` (Padding Oracle) | Confidentiality + built-in tamper tag |
| **Asymmetric Signatures (JWT / Passkeys / SSH)** | **`Ed25519`**, `ECDSA P-256 (ES256)`, `RSA-PSS 2048+` | `RSA-1024`, `PKCS#1 v1.5` encryption | Private key signs, Public key verifies |
| **Key Exchange (TLS 1.3 / E2EE)** | **`X25519`** + Post-Quantum Hybrid **`ML-KEM-768`** | Static RSA key transport (No Forward Secrecy) | Ephemeral Forward Secrecy |

> **Timing Side-Channel Invariant**: When verifying an `HMAC` signature or API key hash in application code, **never use standard string equality (`==` or `.equals()`)**, which short-circuits on the first mismatched byte and leaks signature bytes via nanosecond timing differences. Always use `MessageDigest.isEqual(a, b)` (Java), `hmac.compare_digest(a, b)` (Python), or `crypto.timingSafeEqual(a, b)` (Node.js).

### 6.2. Envelope Encryption with KMS / HSM

Cloud Key Management Services (AWS KMS, GCP Cloud KMS, HashiCorp Vault Transit) enforce payload limits (typically `4 KB`–`64 KB`) because the **Root Key / Key Encryption Key (KEK)** never leaves the tamper-resistant **Hardware Security Module (HSM)**.

To encrypt gigabytes of database records, S3 files, or PII columns—and to enable instantaneous cryptographic key rotation—systems use **Envelope Encryption** (two-tier key hierarchy):

1. **Write (Encryption) Path — Step by Step**:
   - **Step 1**: Your application asks KMS (`GenerateDataKey`) for a brand-new `256-bit` **Data Encryption Key (`DEK`)**. KMS returns **two copies**: the `Plaintext DEK` (for immediate use in RAM) and the `Encrypted DEK` (wrapped under the HSM's unexportable root **Key Encryption Key, `KEK`**).
   - **Step 2**: Locally in application RAM, your service encrypts the large file or PII row at gigabytes-per-second using `AES-256-GCM` with the `Plaintext DEK`, then **immediately zeroes the `Plaintext DEK` from memory**.
   - **Step 3**: Your service stores the `Ciphertext` **right alongside** the tiny `Encrypted DEK` inside PostgreSQL or S3.
2. **Read (Decryption) Path — Step by Step**:
   - Your service reads the row from PostgreSQL, sends *only* the tiny `Encrypted DEK` (`~64 bytes`) over the network to KMS (`Decrypt`), receives the `Plaintext DEK` in RAM, decrypts the row locally, and discards the `Plaintext DEK`.
3. **Why This Architecture Is Magical for Key Rotation & Access Revocation**:
   - If you ever need to rotate your master key across `500 TB` of S3 backups, you **do not re-encrypt 500 TB of files**—you simply re-wrap the tiny `Encrypted DEKs` under `KEK_v2`! And in an emergency breach, disabling the single `KEK` policy in KMS instantly renders all `500 TB` of stolen database dumps mathematically unreadable.

![6.2. Envelope Encryption with KMS / HSM Architecture Diagram](images/11-62-envelope-encryption-with-kms-hsm.svg)

---

### 6.3. Centralized Secrets Management & Dynamic Leases (HashiCorp Vault)

Hardcoding `.env` credentials in Git repositories, Docker images, or CI/CD variables creates permanent, unrotated static secrets. Enterprise platforms centralize secrets in **HashiCorp Vault** (or Cloud Secret Managers) using **Dynamic Secrets**:
1. An application pod authenticates to Vault using its platform identity (Kubernetes ServiceAccount JWT or SPIFFE SVID).
2. Instead of returning a static shared PostgreSQL password, Vault **dynamically executes `CREATE ROLE "v-app-99a" WITH LOGIN PASSWORD '...' VALID UNTIL '+1h'`** on PostgreSQL and returns unique, 1-hour credentials with a `lease_id`.
3. Every instance gets its own audit-traceable DB user, credentials auto-expire after 1 hour, and if a pod is compromised, Vault executes `DROP ROLE` immediately to revoke the lease.

### 6.4. Zero-Trust Workload Identity (SPIFFE / SPIRE)

The **"Secret Zero" Problem**: *To fetch secrets from Vault or talk to another microservice, a container needs an initial credential—where does that very first credential come from without hardcoding it?*

**SPIFFE** (*Secure Production Identity Framework for Everyone*) and **SPIRE** (its runtime implementation) solve Secret Zero across Kubernetes, VMs, and bare-metal clouds:
1. **SPIFFE ID**: Every workload receives a cryptographic URI identity: `spiffe://prod.acme.com/ns/payments/sa/ledger-worker`.
2. **Workload Attestation**: A local **SPIRE Agent** running on each host inspects the OS kernel/cgroup/container hash of the calling process over a local Unix Domain Socket—verifying *what binary/pod is actually running* without any pre-shared secret.
3. **Short-Lived X.509 SVID**: SPIRE issues an automatically rotated (e.g., every 1 hour) X.509 certificate (**SVID**) directly into process memory. Sidecars (Envoy / Istio) or application libraries use these SVIDs for **zero-config, secretless Mutual TLS (`mTLS`)** across the entire fleet.

![6.4. Zero-Trust Workload Identity (SPIFFE / SPIRE) Architecture Diagram](images/12-64-zero-trust-workload-identity-spiffe-s.svg)

---

## 🔗 Related Master Curricula

- [`topics/outline/outline.md`](../../../../outline/outline.md): Master System Design Curriculum (Module 0.9).
- [`API_Architecture_and_Design.md`](../../../API%20Architecture%20and%20Design/output/Note_version-1_API_Architecture_and_Design/API_Architecture_and_Design.md): API Gateways, Rate Limiting, CORS, CSRF, and Edge Transport Protocols.
- [`Networking.md`](../../../Networking/output/Note_version-1_Networking/Networking.md): TLS 1.3 Cryptographic Handshake, Firewalls, VPCs, and Layer 4/7 Networking.
