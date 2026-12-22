# Real-World Project 1: SquareHealth-VMS Analysis and Mapping to the Bangladesh Learning Marketplace

Status: analysis draft for review. Nothing in this file is built yet.

Source repository analysed: AkmKawser/SquareHealth-VMS (cloned read-only, shallow, 472 tracked files). Numbers below were counted from the cloned files. Anything marked "documented, not verified" comes from the repository's own documents and was not run.

## 1. What SquareHealth-VMS is

A fleet management system for a company group. Vehicles, drivers, compliance documents and maintenance records are managed through a web app.

| Tier | Technology | Hosting |
|---|---|---|
| Client | Flutter Web (Dart), Riverpod, Dio | Netlify |
| Server | Spring Boot 3, Java 21, Spring Security with JWT, Flyway | Render container |
| Database | PostgreSQL 16 | Managed cloud PostgreSQL |
| Delivery | Docker, docker-compose, GitHub Actions | GitHub |

It is delivered as an 8-step lifecycle, each step with its own specification file. That lifecycle is the structure the new project must be mapped onto.

## 2. The 8-step lifecycle (the structure to map onto)

| Step | Phase | Specification file | What it produces |
|---|---|---|---|
| 1 | Requirement gathering and ingestion | STEP_1_REQUIREMENTS_SPECIFICATION | Multi-source ingestion (course curriculum, class recordings, requirement documents), one consolidated requirements file with bracketed source citations, FR and NFR lists, UML (use cases, sequences, state machine, class, component, deployment), traceability matrix |
| 2 | Folder structure and architecture | STEP_2_FOLDER_STRUCTURE_SPECIFICATION | Monorepo, feature-first frontend, layered backend, module isolation rules |
| 3 | Data contracts and UI prototype | STEP_3_SPECIFICATION | REST contracts, DTOs, one error envelope, design tokens, mock repository, clickable prototype |
| 4 | Database and migrations | STEP_4_DATABASE_SPECIFICATION | ER model, data dictionary, constraints, indexes, Flyway scripts |
| 5 | Backend engine | STEP_5_BACKEND_SPECIFICATION | Entities, repositories, services, business rules, controllers, global exception handler |
| 6 | Integration | STEP_6_INTEGRATION_SPECIFICATION | Turn the mock off, wire the client to the live API, token injection, error display |
| 7 | Testing | STEP_7_TESTING_SPECIFICATION | Unit tests, web-slice tests, the key-rule test, widget tests, end-to-end journey, quality gates |
| 8 | Deployment | STEP_8_DEPLOYMENT_SPECIFICATION | Docker, CI/CD, hosting, health checks, smoke verification |

Supporting method: a "Generic Project Template" (8 steps, framework neutral), a status matrix, an append-only chat log, and a Universal Rules file (install the stack first, use only the stack in the technology document, log every interaction).

## 3. Requirement analysis of VMS

Functional requirements (10):

| ID | Requirement | Key rule |
|---|---|---|
| FR-01 | Authentication, session and role-based access (4 roles) | Stateless JWT, 8-hour expiry, BCrypt |
| FR-02 | Company classification of each vehicle | Filter and group by company |
| FR-03 | Vehicle CRUD with search, filter, sort, pagination | Server-side paging, 20 seeded records on an empty database |
| FR-04 | Duplicate plate prevention | Enforced three ways: service check, database UNIQUE, exception handler returning 409 |
| FR-05 | Executive dashboard | Aggregate counters and charts |
| FR-06 | Drivers: CRUD and assignment | A driver cannot be on two active vehicles |
| FR-07 | Document upload and expiry tracking | Valid, expiring soon (30 days), expired; expired documents block dispatch |
| FR-08 | Maintenance log and per-vehicle history | Status moves to maintenance and back |
| FR-09 | Fuel monitoring | Low-fuel alert at 20 percent or less |
| FR-10 | Immutable audit log | Append-only |

Non-functional requirements (10 in the traceability matrix): latency (P95 under 200 ms), scalability (10,000 vehicles, 500 daily users), availability (99.9 percent), security (JWT, BCrypt, CORS, parameterised queries), data integrity (ACID, constraints), accessibility (WCAG 2.1 AA, design tokens), layered architecture, containerisation, RFC 7807 style error envelope, disaster recovery.

Capacity estimate: about 500 daily users, 150 read and 25 write queries a second at peak (6 to 1), under 10 GB over five years, so no sharding.

Scope boundaries stated in the document: in scope and out of scope are both listed (for example no GPS hardware, no fuel-station payments).

## 4. Statistics

| Measure | Value |
|---|---|
| Tracked files in repository | 472 |
| Backend Java, main source | 55 files, 2,360 lines |
| Backend Java, tests | 2 classes, 145 lines |
| Frontend Dart, app source | 18 files, 2,542 lines |
| Frontend tests | 1 file (widget_test.dart) |
| SQL migration | 1 script (V1), 190 lines of SQL in the repository |
| Database tables built | 6: users, drivers, vehicles, vehicle_documents, maintenance_logs, audit_logs |
| Indexes | 8 |
| REST endpoint groups | 5 (auth, vehicles, drivers, dashboard, documents and maintenance under vehicles), about 20 operations |
| Specification files | 8 step specs, 1 catalog, 1 status file, 1 folder-structure file |
| Requirements document | about 50 KB (10 FR, 10 NFR, 6 UML views) |
| Technology stack document | about 11 KB |
| Course material ingested | 7 course sections, 31 lectures, 3 recorded sessions |

## 5. Gaps between the documents and the code (found while reading)

These matter because the new project should not copy a documented claim that the code does not back.

| Finding | Evidence | Why it matters |
|---|---|---|
| The status file says all 8 steps are 100 percent done and 12 of 12 tests pass | Only 2 backend test classes (145 lines) and 1 frontend widget test exist | Test count was not run or verified here |
| Documents describe 7 tables including companies, trips, fuel logs and telemetry, and a V2 seed script | The code has 6 different tables and one migration script (V1) | Fuel logging (FR-09) has no table |
| Documents name a CorsConfig class | Only SecurityConfig exists | Minor, naming drift |
| Docker compose contains a database password in plain text | docker-compose.yml | Acceptable for local use, must not reach production |

## 6. Security and hygiene findings in the repository (please read)

1. A Chrome browser profile is committed to the repository: 171 tracked files under `vms-frontend/.dart_tool/chrome-device/`, including the files named `Login Data`, `Cookies` and `History`. They come from a Flutter debug browser session. If that browser was ever signed in to anything, the stored data is public. I did not open those files. Suggested action: remove them from the repository, add `.dart_tool/` to `.gitignore`, and consider the repository history as exposed.
2. Build output is committed: 74 tracked files under `vms-backend/target/`. This bloats the repository (the git history is about 138 MB) and should be ignored.
3. The repository's own rule (use only the technology in the stack document) and its audit script are good practice and worth keeping.

## 7. The new project, as described by the owner

A website for the Bangladesh market with three things:

1. Publications sold as PDF files, bought by individuals.
2. Video tutorials.
3. Courses, similar to Udemy.

Payments must suit Bangladesh: bank payment, bKash and the other local payment systems, and a way for international buyers to pay. No new project is proposed here. This is the project the VMS structure is mapped onto.

## 8. Mapping: VMS concept to the new project

| VMS concept | New project equivalent |
|---|---|
| Vehicle (master record, CRUD, search, filter, sort, pagination) | Product catalogue: Publication (PDF), Course, Video tutorial |
| Company / division classification | Category, subject, author or instructor |
| Duplicate plate rule (3 layers) | Duplicate enrolment and duplicate purchase rule; unique slug and SKU; payment idempotency key (same three layers: service check, database UNIQUE, 409) |
| Status lifecycle (available, in use, maintenance) | Order lifecycle (pending, paid, failed, refunded) and course lifecycle (draft, in review, published, archived) |
| Document upload and expiry (valid, expiring, expired) | PDF and video upload by instructors; time-limited signed download links; access expiry; course access that can be revoked on refund |
| Driver CRUD and assignment | Instructor profiles; enrolment (student assigned to course); payouts to instructors |
| Maintenance log and history | Order history, download history, lecture progress per student |
| Executive dashboard | Admin dashboard (sales, revenue in BDT, top products, refunds) and instructor dashboard (earnings, students) |
| Fuel alert | Payment alerts: failed payments, unverified bank transfers waiting too long |
| Audit log (append-only) | Audit log for orders, refunds, price changes, role changes |
| RBAC (4 roles) | Roles: admin, instructor, student (customer), support or finance |
| Seed 20 vehicles | Seed sample publications, courses and a test student |
| BRTA plate format rule | Bangladesh rules: BDT pricing, mobile number format, Bangla and English text, VAT on digital products |

New areas with no VMS equivalent (must be added to the requirements, not copied):

| Area | What it needs |
|---|---|
| Payments | bKash, Nagad, Rocket, bank transfer with manual verification, local cards and internet banking through an aggregator, an international card option; webhooks verified by signature; refunds; coupons |
| Video delivery | Streaming with protected links (signed URLs), resumable playback, progress tracking |
| PDF protection | Secure download, optional watermark with buyer name, download limits |
| Public site | Search-engine visibility for catalogue pages, fast loading on mobile data |
| Language | Bangla and English |
| Notifications | SMS and email for purchase confirmation and receipts |
| Marketplace money | Instructor revenue share and payout records |

## 9. Mapping onto the 8 steps

| Step | VMS deliverable | New project deliverable |
|---|---|---|
| 1 | Requirements with citations, FR/NFR, UML | Requirements from the owner's brief, a study of Udemy-style flows and Bangladesh payment systems (each cited), FR/NFR, actors (student, instructor, admin, finance), use cases, order state machine, capacity estimate |
| 2 | Monorepo, feature-first frontend, layered backend | Same shape, with feature folders: catalog, cart and checkout, payments, learning (player), library (PDF), instructor, admin |
| 3 | Contracts, mock, prototype | REST contracts for catalogue, cart, order, payment callback, enrolment, download; mock data; prototype of home, course page, player, checkout |
| 4 | Schema and migrations | Tables: users, products, courses, sections, lectures, publications, orders, order_items, payments, enrolments, coupons, reviews, payouts, audit_logs; unique constraints for the duplicate rules |
| 5 | Backend engine | Services for catalogue, checkout, payment confirmation, enrolment, secure download; global exception handler |
| 6 | Integration | Wire client to API; token handling; payment redirect and return flow |
| 7 | Testing | Unit tests, the duplicate-purchase and idempotent-webhook tests as the key-rule tests, payment sandbox tests, end-to-end purchase to access journey |
| 8 | Deployment | Docker, CI/CD, hosting suited to Bangladesh traffic, backups, health checks |

## 10. Checklist: everything the new project must contain (from VMS)

- [ ] Ingestion step with cited sources and one consolidated requirements file
- [ ] FR and NFR lists with IDs, plus traceability matrix
- [ ] UML set: use cases, sequence, state machine, class, component, deployment
- [ ] Scope and out-of-scope lists
- [ ] Capacity estimate (users, queries a second, storage over five years)
- [ ] Monorepo with isolated frontend and backend
- [ ] REST contracts, DTOs, one error envelope, design tokens
- [ ] Mock mode and seed data
- [ ] Versioned migrations, constraints, indexes
- [ ] Key-rule invariant enforced in three layers
- [ ] RBAC with signed tokens
- [ ] Audit log, append-only
- [ ] Dashboard
- [ ] File upload with expiry handling
- [ ] Test pyramid with a quality gate (and tests that actually exist, unlike the gap in section 5)
- [ ] Docker, CI, health checks
- [ ] Status file, spec catalog, chat log, universal rules
- [ ] Nothing sensitive committed (see section 6)

## 11. Open decisions for the owner

1. Technology stack. VMS uses Flutter Web, which is a good fit for a logged-in dashboard but weak for public pages that search engines and social links must read. A store and course site depends on search traffic. Options: keep the VMS stack for a clean mapping and add a server-rendered public site later, or use a web framework with server rendering for the public pages.
2. Payment aggregator. Which provider or providers will be contracted (bKash direct, or an aggregator that bundles local wallets, cards and banking)? Merchant onboarding needs business documents.
3. Video hosting. Self-hosted storage with signed links, or a video platform that provides protected streaming.
4. International payments. Which international method, and in which currency (USD)?
5. Name of the project, and the first launch scope (publications only, or publications plus courses).

## 12. Suggested next deliverables (not started)

1. Step 1 for the new project: consolidated requirements (FR and NFR, actors, scope), as a Google Doc in the Real-World Projects folder.
2. A requirements coverage matrix against this checklist.
3. Then Steps 2 to 8 in order.
