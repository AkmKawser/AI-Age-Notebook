"""Builds the HTML of the Real-World Projects docs (Project 1 VMS x4, Project 2 x1). Usage: python build_rwp_docs.py <outdir>"""
import html, sys, os
E = html.escape
OUTDIR = sys.argv[1]
RAW = 'https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams/'
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')

def table(head, rows):
    out = ['<table><tr>' + ''.join(f'<th>{E(x)}</th>' for x in head) + '</tr>']
    for i, r in enumerate(rows):
        c = 'a' if i % 2 == 0 else 'b'
        out.append('<tr>' + ''.join(f'<td class="{c}">{E(x)}</td>' for x in r) + '</tr>')
    out.append('</table><p>&nbsp;</p>')
    return ''.join(out)
def h1(t): return f'<h1>{E(t)}</h1>'
def h2(t): return f'<h2>{E(t)}</h2>'
def h3(t): return f'<h3>{E(t)}</h3>'
def p(t): return f'<p>{E(t)}</p>'
def meta(t): return f'<p><b>{E(t)}</b></p>'
def img(n, cap): return f'<p class="c"><img src="{RAW}{n}" width="864"></p><p class="c">{E(cap)}</p>'
def bl(items): return ''.join(f'<p>&bull; {E(x)}</p>' for x in items)
def save(name, title, parts):
    body = ''.join(parts).replace(' — ', ' - ')
    open(os.path.join(OUTDIR, name), 'w', encoding='utf-8').write(
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{E(title)}</title><style>{CSS}</style></head><body>{body}</body></html>')

META = 'Series: Real-World Projects | Project 1: SquareHealth-VMS (Stark Group Vehicle Management System) | Source: repository AkmKawser/SquareHealth-VMS | Read on 2026-12-22'

# ============ DOC 1: overview, stack, statistics ============
d = [h1('Project 1: SquareHealth-VMS. Overview, Technology Stack and Statistics'), meta(META)]
d.append(h2('What this project is'))
d.append(p('SquareHealth-VMS is a fleet management system for a company group (Stark Group). One web application keeps the single record of every vehicle, driver, legal document and maintenance job, and shows managers how ready the fleet is. That is, it replaces spreadsheets and paper files with one shared system that checks its own rules.'))
d.append(p('It was built by the project owner while following a Udemy course and two recorded support sessions, using an AI pair-programming method in eight fixed steps. This project is the reference structure for the next Real-World Projects, so everything in it is recorded here.'))
d.append(h2('How the pieces fit'))
d.append(img('rwp1_02_architecture.png', 'Figure 1. The three tiers and where each one is hosted'))
d.append(p('Read the figure from top to bottom. The top row is what the project is made of. The bottom row is the service that runs each part. That is, the browser app, the server and the database are separate programs that only talk through the network, so each can be changed or replaced alone.'))
d.append(h2('Technology stack'))
d.append(table(['Layer', 'Technology', 'Role'], [
    ['Client', 'Flutter Web (Dart 3), Riverpod, Dio, Material 3, shadcn_ui, skeletonizer', 'Single-page web app with responsive layouts and loading placeholders'],
    ['Client (reference, documented)', 'Retrofit, json_serializable, build_runner, infinite_scroll_pagination, hive_ce', 'Typed API calls, generated JSON code, paged lists, local cache. Documented in the stack file; the repository app uses Dio directly'],
    ['Server', 'Spring Boot 3.2 (Java 21), Spring Web, Spring Data JPA, Hibernate, Jakarta Validation', 'REST API, business rules, database access'],
    ['Security', 'Spring Security, JWT (HMAC-SHA256), BCrypt', 'Stateless sign-in with four roles'],
    ['Database', 'PostgreSQL 16 in production and Docker; H2 in tests; MySQL in the course samples', 'Storage, constraints, indexes'],
    ['Migrations', 'Flyway', 'Versioned schema scripts, no manual production edits'],
    ['Containers', 'Docker multi-stage images, docker-compose', 'Same build everywhere'],
    ['Hosting', 'Netlify (client), Render (server), managed cloud PostgreSQL', 'Free-tier cloud deployment'],
    ['CI/CD', 'GitHub Actions', 'Markdown audit, Maven tests, JAR packaging'],
    ['Quality tools', 'JUnit 5, Mockito, Spring MockMvc, flutter_test, flutter_lints', 'Test pyramid and static checks'],
    ['Working method', 'Google Antigravity IDE (Gemini), IntelliJ IDEA', 'AI pair programming and Java debugging'],
]))
d.append(h2('Statistics'))
d.append(p('Everything below was counted from the cloned files on 2026-12-22. Nothing was run. Where a figure comes from the repository documents and not from the code, it says so.'))
d.append(table(['Measure', 'Value', 'How obtained'], [
    ['Tracked files in the repository', '472', 'Counted'],
    ['Backend Java files, main source', '55 files, about 2,360 lines', 'Counted'],
    ['Backend Java test code', '2 classes, 145 lines, 4 test methods found', 'Counted'],
    ['Frontend Dart files, app source', '18 files, about 2,540 lines', 'Counted'],
    ['Frontend tests', '1 file (widget_test.dart)', 'Counted'],
    ['Database migration scripts', '1 (V1), 190 lines of SQL in the repository', 'Counted'],
    ['Database tables built', '6: users, drivers, vehicles, vehicle_documents, maintenance_logs, audit_logs', 'Read from V1 script'],
    ['Database indexes', '8', 'Read from V1 script'],
    ['REST operations', 'About 20 across 5 controller groups', 'Read from controller annotations'],
    ['Backend controllers', '6: Auth, Dashboard, Document, Driver, Maintenance, Vehicle', 'Listed'],
    ['Backend services', '6: Audit, Dashboard, Document, Driver, Maintenance, Vehicle', 'Listed'],
    ['Entities', '6: AuditLog, Driver, MaintenanceLog, User, Vehicle, VehicleDocument', 'Listed'],
    ['Enumerations', '6: DocumentType, ExpiryStatus, FuelType, Role, VehicleStatus, VehicleType', 'Listed'],
    ['Frontend screens', '6: login, app shell, dashboard, vehicles, drivers and a vehicle detail dialog', 'Listed'],
    ['Requirements', '10 functional, 10 non-functional (in the traceability matrix)', 'Requirements document'],
    ['Specification files', '8 step specifications, 1 catalog, 1 status file, 1 folder-structure file', 'Counted'],
    ['Course material used', '7 sections, 31 lectures, 3 recorded sessions (one 76-minute Bangla audio)', 'Ingestion document'],
    ['Repository history size', 'About 138 MB (62 MB packed)', 'Measured'],
]))
d.append(h2('The 8-step lifecycle'))
d.append(img('rwp1_01_lifecycle.png', 'Figure 2. The eight steps, each with its own specification file'))
d.append(table(['Step', 'Phase', 'Specification file', 'What it produces'], [
    ['1', 'Requirement gathering and ingestion', 'STEP_1_REQUIREMENTS_SPECIFICATION', 'Sources (course, sessions, documents) turned into one requirements file with bracketed source citations, FR and NFR lists, UML and a traceability matrix'],
    ['2', 'Folder structure and architecture', 'STEP_2_FOLDER_STRUCTURE_SPECIFICATION', 'Monorepo, feature-first client, layered server, isolation rules'],
    ['3', 'Data contracts and UI prototype', 'STEP_3_SPECIFICATION', 'REST contracts, DTOs, one error envelope, design tokens, mock repository, prototype'],
    ['4', 'Database and migrations', 'STEP_4_DATABASE_SPECIFICATION', 'ER model, data dictionary, constraints, indexes, Flyway scripts'],
    ['5', 'Backend engine', 'STEP_5_BACKEND_SPECIFICATION', 'Entities, repositories, services, business rules, controllers, exception handler'],
    ['6', 'Integration', 'STEP_6_INTEGRATION_SPECIFICATION', 'Mock mode off, client wired to the live API, token injection, error display'],
    ['7', 'Testing', 'STEP_7_TESTING_SPECIFICATION', 'Unit, web-slice, key-rule test, widget tests, end-to-end journey, quality gates'],
    ['8', 'Deployment', 'STEP_8_DEPLOYMENT_SPECIFICATION', 'Docker, CI/CD, hosting, health checks, smoke verification'],
]))
d.append(h2('Working rules of the project'))
d.append(bl(['Install the whole stack first, then check that everything is installed.',
             'Run the project only with the tools named in the technology stack document; use nothing else.',
             'Record every interaction, in full, in a chat log: a serial number, date and time, title, the user request, the agent log and the agent response.',
             'Keep a status matrix that shows, for each step, whether the specification and the code are complete.',
             'Keep a generic, framework-neutral template of the 8 steps so the method can be reused on any project.']))
d.append(h2('Documents in this folder'))
d.append(table(['Document', 'Content'], [
    ['0.0 Overview (this document)', 'What the project is, stack, statistics, lifecycle, working rules'],
    ['1.1 Requirements', 'Scope, 10 functional and 10 non-functional requirements, capacity estimate, actors, use cases, vehicle state machine, traceability'],
    ['1.2 Architecture, Contracts and Database', 'Folder structure, API contracts, error envelope, design tokens, schema, security'],
    ['1.3 Testing, Deployment and Findings', 'Test pyramid, quality gates, Docker and CI, environment, gaps between documents and code, security findings'],
]))
save('p1_overview.html', 'Project 1 - Overview', d)

# ============ DOC 2: requirements ============
d = [h1('Project 1: SquareHealth-VMS. Requirements'), meta(META)]
d.append(h2('Scope and goals'))
d.append(p('Mission: one cloud-ready source of truth for the corporate vehicles, ambulances, logistics vans, drivers, legal compliance certificates and maintenance work of the group.'))
d.append(table(['In scope', 'Out of scope'], [
    ['Vehicle ownership by operating company or division, with search and filter', 'Making or programming on-board GPS hardware'],
    ['Vehicle create, read, update, delete with server-side search, filter, sort and pagination; 9 vehicle types', 'Payment integration with fuel-station terminals'],
    ['Duplicate license plate rule enforced in three layers', 'Ride-hailing or taxi dispatch for the public'],
    ['Executive dashboard with live counts and charts', 'Synchronising with old mainframe ledgers'],
    ['Driver CRUD and assign, change, unassign', ''],
    ['Document upload with expiry tracking (valid, expiring soon, expired)', ''],
    ['Maintenance log and per-vehicle history; low-fuel alerts at 20 percent or less', ''],
    ['Dual-mode client: live API, or in-memory mock when offline', ''],
]))
d.append(h2('Functional requirements'))
d.append(table(['ID', 'Requirement', 'Key rule or behaviour'], [
    ['FR-01', 'Authentication, session and role-based access', 'Sign in at /api/v1/auth/login. JWT signed with HMAC-SHA256, claims sub, roles, companyId, iat, exp (8 hours). BCrypt passwords. 401 on bad credentials. Four roles: ADMIN (everything), FLEET_MANAGER (their company), DISPATCHER (status, fuel, routes), DRIVER (read only, own vehicle)'],
    ['FR-02', 'Operating company classification', 'company is a required text on every vehicle; filter by company; dashboard groups by company'],
    ['FR-03', 'Vehicle master data CRUD with search, filter, sort and pagination', 'Fields: id, vehicleNumber, company, vehicleType (CAR, SUV, VAN, MICROBUS, BUS, TRUCK, PICKUP, MOTORCYCLE, AMBULANCE), brand, model, manufacturingYear, color, fuelType (PETROL, DIESEL, OCTANE, CNG, LPG, HYBRID, ELECTRIC), seatingCapacity, status, fuelLevel 0 to 100, driver link, department. List returns content, hasNext, totalElements. Delete checks references and returns 204. 20 sample vehicles seeded on an empty database'],
    ['FR-04', 'Duplicate license plate prevention', 'Three layers: service check, database UNIQUE constraint, global handler returning 409 Conflict. The client shows a red banner without closing the form or clearing input'],
    ['FR-05', 'Executive dashboard', 'Counters: total, available, active, inactive, maintenance, expiring documents, expired documents, fleet efficiency (12.4 km/L), fuel alerts. Charts: status distribution, company breakdown, monthly maintenance cost. Refreshes after any change'],
    ['FR-06', 'Driver management and assignment', 'Driver fields: full name, national ID, license number, license expiry, phone, emergency contact, medical clearance, active. A driver cannot be on two active vehicles. An expired license or dispatched driver returns 400'],
    ['FR-07', 'Document upload and compliance expiry tracking', 'Multipart upload. Types: REGISTRATION, TAX_TOKEN, INSURANCE, FITNESS, ROUTE_PERMIT, VEHICLE_PHOTO. VALID if more than 30 days left (green), EXPIRING_SOON within 1 to 30 days (amber), EXPIRED (red). Expired fitness, insurance or tax blocks dispatch; filter with ?expiryStatus=EXPIRED. A daily batch job also checks'],
    ['FR-08', 'Maintenance workflow and service history', 'Record serviceDate, type, cost, vendor, notes, odometer, invoice number. Per-vehicle timeline with total cost. Status MAINTENANCE locks the vehicle from dispatch until cleared'],
    ['FR-09', 'Fuel monitoring', 'Tank capacity and fuel percent; at or below 20 percent shows an alert; fuel logs with date, liters, price per liter, station, odometer'],
    ['FR-10', 'Immutable audit log', 'Records entity type, entity id, action (CREATE, UPDATE, DELETE, STATUS_CHANGE), user, UTC time, old value, new value, client IP. Append-only: update and delete are blocked by database permission'],
]))
d.append(h2('Non-functional requirements'))
d.append(table(['Quality', 'Target', 'How it is met'], [
    ['Latency', 'P95 under 200 ms at 250 requests a second; one-row query under 30 ms; first paint under 1.5 s', 'B-tree indexes on number, status and company; light server JAR; optimised web build'],
    ['Scalability', '10,000+ vehicles, 50,000+ log records, 500+ daily users', 'Stateless server, copies can be added; connection pool of at most 30'],
    ['Availability', '99.9 percent (under 8.76 hours down a year)', 'Automatic container restart under 15 seconds; liveness and readiness health endpoints'],
    ['Reliability', 'No loss of committed writes; graceful behaviour when the network fails', 'Write-ahead logging; client mock fallback'],
    ['Consistency', 'Strong for plate uniqueness and lifecycle; eventual for dashboard numbers', 'ACID transactions; UNIQUE, CHECK, NOT NULL constraints'],
    ['Security', 'OWASP Top 10; no plain-text credentials; restricted origins', 'Signed tokens; BCrypt cost 10 or more; parameterised queries'],
    ['Observability', 'Structured logs and one error format', 'SLF4J and Logback; one error envelope for every failure'],
    ['Usability', 'WCAG 2.1 AA contrast; 60 frames a second', 'Material 3 design tokens; 8-pixel spacing grid'],
    ['Maintainability', 'All core business-rule tests pass; no lint warnings', 'Layered architecture; unit and contract tests'],
    ['Disaster recovery', 'Backups of the managed database', 'Managed cloud PostgreSQL'],
]))
d.append(h2('Capacity estimate'))
d.append(table(['Item', 'Figure'], [
    ['Daily active users', 'About 500: 50 dispatchers, 400 drivers, 50 administrators'],
    ['Peak reads', '150 requests a second'],
    ['Peak writes', '25 requests a second'],
    ['Read to write ratio', '6 to 1 (read-heavy)'],
    ['Vehicle record', 'About 1.2 KB; 10,000 vehicles about 12 MB'],
    ['Log events', '2,000 a day at 500 bytes, about 1 MB a day, 365 MB a year, 1.83 GB in five years'],
    ['Document records', '50,000 records at 2 KB, about 100 MB (files stored outside the database)'],
    ['Indexes and write-ahead log', 'About 100 percent of data size'],
    ['Five-year database size', 'Under 10 GB, so no sharding'],
    ['Inbound traffic at peak', '25 requests at 2 KB, 50 KB a second'],
    ['Outbound traffic at peak', '150 requests at 10 KB, 1.5 MB a second (12 Mbps)'],
]))
d.append(p('That is, the whole system fits on one small database and a few server copies. Nothing in this project needs caching layers, queues or sharding.'))
d.append(h2('Constraints'))
d.append(bl(['The client and the server are separate programs. They talk only over HTTP and JSON.',
             'Database entity classes are never sent over the network. Only immutable DTOs are sent.',
             'Every schema change is a versioned Flyway script. Manual production edits are forbidden.',
             'Vehicle numbers follow the Bangladesh Road Transport Authority pattern, for example DHAKA-METRO-GA-11-2233.',
             'Layouts must work on desktop, tablet and mobile widths (360 px to 1920 px and above).',
             'Delivery in two phases. Phase 1: paged list, details, create, update, delete, seed data, basic search. Phase 2: documents and photos, expiry tracking, maintenance, statuses, server-side search and sort, driver management, dashboard, role-based sign-in.']))
d.append(h2('Actors and use cases'))
d.append(table(['Actor', 'Does'], [
    ['Fleet Manager', 'Registers vehicles, dispatches, retires, exports audit reports, uploads documents, manages drivers'],
    ['Fleet Operator or staff', 'Searches, dispatches, checks vehicles back in, uploads documents, manages drivers'],
    ['Maintenance Technician', 'Logs maintenance and service history, searches vehicles'],
    ['System Administrator', 'Manages access and roles, reads audit logs, views the dashboard'],
]))
d.append(table(['Use case', 'Name', 'Requirement'], [
    ['UC-01', 'Register vehicle (includes UC-02)', 'FR-03'], ['UC-02', 'Check duplicate license', 'FR-04'],
    ['UC-03', 'Search, filter, sort and paginate', 'FR-02, FR-03'], ['UC-04', 'View KPI dashboard', 'FR-05'],
    ['UC-05', 'Rent or dispatch vehicle', 'FR-03, FR-06'], ['UC-06', 'Return and inspect vehicle', 'FR-03'],
    ['UC-07', 'Log maintenance and history', 'FR-08'], ['UC-08', 'Deactivate or retire vehicle', 'FR-03'],
    ['UC-09', 'Export audit reports', 'FR-10'], ['UC-10', 'Upload documents and track expiry', 'FR-07'],
    ['UC-11', 'Driver CRUD and assignment', 'FR-06'],
]))
d.append(h2('Vehicle state machine'))
d.append(img('rwp1_04_state.png', 'Figure 1. Vehicle states and allowed moves'))
d.append(table(['From', 'To', 'Event', 'Guard'], [
    ['AVAILABLE', 'IN_USE', 'allocate or dispatch', 'Driver license valid, no expired compliance document'],
    ['IN_USE', 'AVAILABLE', 'return vehicle', 'Inspection passed, no mechanical fault'],
    ['IN_USE', 'MAINTENANCE', 'report damage on return', 'Fault logged, work order created'],
    ['AVAILABLE', 'MAINTENANCE', 'schedule service', 'Odometer threshold passed or periodic inspection due'],
    ['MAINTENANCE', 'AVAILABLE', 'complete work order', 'Technician sign-off, road test cleared'],
    ['AVAILABLE', 'INACTIVE', 'deactivate', 'No active trip, manager authorisation'],
    ['INACTIVE', 'AVAILABLE', 'reactivate', 'Registration, tax token and insurance valid'],
    ['AVAILABLE or INACTIVE', 'RETIRED', 'decommission', 'Vehicle older than 10 years or salvage decision'],
]))
d.append(p('That is, every status change is a named event with a rule that must be true first. A vehicle in the workshop can never be dispatched by mistake.'))
d.append(h2('Traceability matrix (requirement to design to code)'))
d.append(table(['Requirement', 'Design element', 'Code evidence named in the document'], [
    ['FR-01', 'Use case UC-01, component tier 2', 'AuthController, login screen'],
    ['FR-03', 'Sequence 1, class Vehicle and PagedResponse', 'VehicleController, PagedResponse, DataSeeder'],
    ['FR-04', 'Sequence 1, activity diagram', 'VehicleServiceImpl, VehicleControllerTest'],
    ['FR-05', 'UC-04', 'DashboardController, dashboard screen'],
    ['FR-06', 'UC-11, class Driver', 'DriverController, V1 schema'],
    ['FR-07', 'UC-10, class VehicleDocument, ExpiryStatus', 'DocumentController, validators'],
    ['FR-08', 'UC-07, class MaintenanceLog', 'MaintenanceController, V1 schema'],
    ['FR-10', 'Activity diagram audit step', 'V1 schema (audit_logs)'],
    ['NFR-01 to NFR-10', 'Class diagram, indexes, component and deployment diagrams', 'V1 indexes, application properties, security config, Dockerfiles, error handler'],
]))
d.append(h2('How requirements were gathered (Step 1 method)'))
d.append(bl(['Sources: the Udemy course (7 sections), a kickoff class, a 76-minute Bangla weekly support session (audio), and the Stark Group requirements document.',
             'Audio was transcribed with a speech-to-text pipeline and cleaned with a Bangla and technical word list, because speakers mix Bangla with English terms such as primary key and license plate.',
             'Every requirement carries a bracketed citation, for example [Source: 002 - Session Weekly Support 01.md]. That is, any rule can be traced back to who said it.',
             'Large audio files were stored with Git LFS to keep the repository small.',
             'Output: one consolidated ingestion file, one requirements document and a picture of the ingestion flow.']))
save('p1_requirements.html', 'Project 1 - Requirements', d)

# ============ DOC 3: architecture ============
d = [h1('Project 1: SquareHealth-VMS. Architecture, Contracts and Database'), meta(META)]
d.append(h2('Folder structure (monorepo)'))
d.append(table(['Folder', 'Holds'], [
    ['vms-frontend/', 'Flutter Web client. lib/core (theme, api config, Dio client), lib/models (auth, dashboard, document, driver, maintenance, vehicle), lib/providers (auth, fleet), lib/screens (login, app shell, dashboard, vehicles, drivers, vehicle detail). Also web/, test/, Dockerfile, nginx.conf'],
    ['vms-backend/', 'Spring Boot server under com.starkgroup.vms: config, controller, dto, entity, exception, repository, security, service; resources with application properties and db/migration; test; Dockerfile; Maven wrapper'],
    ['System_Requirements/', 'Requirements and UML document, technology stack, Data_Ingestion (course scrape, transcripts, requirements docx, sample projects)'],
    ['AI_Pair_Programming/', 'Specifications 1 to 8, catalog, folder structure, project status, generic template, chat log, universal rules'],
    ['.github/workflows/', 'ci.yml'],
    ['docker-compose.yml, README.md', 'Local three-container run; project readme'],
]))
d.append(table(['Boundary rule', 'Meaning'], [
    ['Client and server isolation', 'The client never refers to Java code. All contact is HTTP and JSON through the contracts'],
    ['DTO isolation', 'Database entities are never returned from endpoints. Everything is mapped to DTOs'],
    ['Asset decoupling', 'Images, mock data and media live in assets folders declared in pubspec'],
    ['Tooling in one place', 'Audit and CI scripts live in scripts/'],
]))
d.append(h2('Backend layers'))
d.append(table(['Layer', 'Classes in the repository'], [
    ['Controllers (6)', 'AuthController, DashboardController, DocumentController, DriverController, MaintenanceController, VehicleController'],
    ['Services (6)', 'AuditService, DashboardService, DocumentService, DriverService, MaintenanceService, VehicleService'],
    ['Entities (6)', 'AuditLog, Driver, MaintenanceLog, User, Vehicle, VehicleDocument'],
    ['Security', 'JwtService, JwtAuthenticationFilter, CustomUserDetailsService, SecurityConfig'],
    ['Cross-cutting', 'GlobalExceptionHandler and custom exceptions; DataSeeder (CommandLineRunner)'],
]))
d.append(h2('REST API'))
d.append(table(['Group', 'Method and path', 'Purpose'], [
    ['Auth', 'POST /api/v1/auth/login', 'Sign in, returns token, username, role, name'],
    ['Vehicles', 'GET /api/v1/vehicles', 'Paged list with search, status, vehicleType, company, expiryStatus, sort'],
    ['Vehicles', 'GET /api/v1/vehicles/{id}', 'One vehicle, 404 if missing'],
    ['Vehicles', 'POST /api/v1/vehicles', 'Create, 201, 409 on duplicate plate'],
    ['Vehicles', 'PUT /api/v1/vehicles/{id}', 'Update, plate checked again if changed'],
    ['Vehicles', 'DELETE /api/v1/vehicles/{id}', 'Delete, 204'],
    ['Vehicles', 'PUT /api/v1/vehicles/{id}/driver', 'Assign, change or remove the driver of a vehicle'],
    ['Drivers', '/api/v1/drivers (list, get, create, update, delete)', 'Driver CRUD'],
    ['Dashboard', 'GET /api/v1/dashboard/stats', 'Counters and chart data'],
    ['Documents', 'GET /api/v1/vehicles/{id}/documents', 'List documents'],
    ['Documents', 'POST /api/v1/vehicles/{id}/documents (multipart)', 'Upload'],
    ['Documents', 'GET /api/v1/documents/{id}/download', 'Download'],
    ['Documents', 'DELETE /api/v1/documents/{id}', 'Delete'],
    ['Maintenance', 'GET and POST /api/v1/vehicles/{id}/maintenance', 'History and new entry'],
    ['Maintenance', 'DELETE /api/v1/maintenance/{id}', 'Delete an entry'],
]))
d.append(p('Examples (from the Step 3 contract). Login request: username and password. Login response: token, username, role such as ROLE_ADMIN, and name. Vehicle create request: vehicleNumber (required, pattern letters, digits and hyphen), company, type, brand, model, status (AVAILABLE, IN_TRIP or MAINTENANCE in the first contract; later versions add IN_USE, INACTIVE and RETIRED).'))
d.append(h3('One error format'))
d.append(table(['Field', 'Example'], [
    ['timestamp', '2026-11-12T03:00:00Z'], ['status', '409'], ['error', 'Conflict'],
    ['message', "Vehicle with number 'DHAKA-METRO-GA-11-2233' already exists in the fleet."], ['path', '/api/v1/vehicles'],
]))
d.append(table(['Code', 'Meaning'], [
    ['200 OK', 'Success with body'], ['201 Created', 'Resource created, returns it with its id'], ['204 No Content', 'Deleted'],
    ['400 Bad Request', 'Missing field, bad format, rule violation'], ['401 Unauthorized', 'Missing, expired or invalid token'],
    ['404 Not Found', 'Id does not exist'], ['409 Conflict', 'Unique value already used'],
]))
d.append(p('That is, every failure from the server has the same five fields, so the client needs only one piece of code to show errors.'))
d.append(h2('Design tokens (Stark Group Material 3 system)'))
d.append(table(['Token', 'Colour', 'Use'], [
    ['primaryNavy', '#0A192F', 'Navigation rail, brand, headings'], ['corporateBlue', '#1E40AF', 'Buttons, active items, links'],
    ['successGreen', '#10B981', 'Available badge'], ['inTripBlue', '#3B82F6', 'In transit badge'],
    ['warningAmber', '#F59E0B', 'Maintenance, warnings'], ['dangerRed', '#EF4444', 'Errors, duplicate banner, delete'],
    ['backgroundLight', '#F8FAFC', 'Page background'], ['borderSubtle', '#E2E8F0', 'Card borders, table lines'],
]))
d.append(h2('Screens'))
d.append(table(['Screen', 'Purpose'], [
    ['Login', 'Corporate sign-in card; stores the token'], ['App shell', 'Responsive navigation: rail on desktop, drawer on mobile'],
    ['Dashboard', 'Counters, readiness bar, charts'], ['Vehicles', 'Search, status tabs, filters, paged table, add and edit dialog with duplicate banner'],
    ['Vehicle detail dialog', 'Details, documents with expiry badges, maintenance history'], ['Drivers', 'Driver list, add, edit, assign'],
]))
d.append(h2('Database'))
d.append(img('rwp1_03_er.png', 'Figure 1. The six tables and how they connect'))
d.append(table(['Table', 'Main columns', 'Constraints'], [
    ['users', 'id, username, password_hash, full_name, company, role, active, created_at', 'username UNIQUE'],
    ['drivers', 'id, national_id, full_name, license_number, license_expiry_date, phone, emergency_contact, medical_cleared, active, created_at, updated_at', 'national_id UNIQUE, license_number UNIQUE'],
    ['vehicles', 'id, vehicle_number, company, vehicle_type, brand, model, manufacturing_year, color, seating_capacity, fuel_type, status, daily_rate, fuel_level, odometer_km, department, driver_id, driver_name, driver_phone, created_at, updated_at', 'vehicle_number UNIQUE; driver_id references drivers, set null on delete'],
    ['vehicle_documents', 'id, vehicle_id, document_type, file_name, content_type, file_size, file_path, expiry_date, uploaded_at', 'vehicle_id references vehicles, cascade delete'],
    ['maintenance_logs', 'id, vehicle_id, service_date, maintenance_type, service_cost, workshop_vendor, notes, service_odometer, invoice_number, created_at', 'vehicle_id references vehicles, cascade delete'],
    ['audit_logs', 'id, entity_type, entity_id, action, performed_by, old_value, new_value, created_at', 'Append-only by policy'],
]))
d.append(table(['Index', 'On'], [
    ['idx_vehicles_status', 'vehicles(status)'], ['idx_vehicles_company', 'vehicles(company)'], ['idx_vehicles_type', 'vehicles(vehicle_type)'],
    ['idx_vehicles_driver_id', 'vehicles(driver_id)'], ['idx_docs_vehicle_id', 'vehicle_documents(vehicle_id)'],
    ['idx_docs_expiry_date', 'vehicle_documents(expiry_date)'], ['idx_maint_vehicle_id', 'maintenance_logs(vehicle_id)'],
    ['idx_maint_service_date', 'maintenance_logs(service_date)'],
]))
d.append(h2('Security design'))
d.append(bl(['JWT with HMAC-SHA256, 8-hour expiry, sent as an Authorization Bearer header on every call.',
             'BCrypt hashes; plain passwords are never stored or logged.',
             'Roles checked on the server (ADMIN, FLEET_MANAGER, DISPATCHER, DRIVER).',
             'Three-layer duplicate guard: existsByVehicleNumber check, database UNIQUE constraint, global handler returning 409.',
             'Origins allowed only from the listed client address; queries are parameterised, so SQL injection is blocked.',
             'Entities are never exposed; only DTOs cross the network.']))
save('p1_architecture.html', 'Project 1 - Architecture', d)

# ============ DOC 4: testing, deployment, findings ============
d = [h1('Project 1: SquareHealth-VMS. Testing, Deployment and Findings'), meta(META)]
d.append(h2('Test pyramid (as specified)'))
d.append(table(['Tier', 'Share', 'Tools', 'Covers'], [
    ['Unit', '70 percent', 'JUnit 5, Mockito, Flutter unit and widget tests', 'Service rules, duplicate plate exception, model parsing'],
    ['Integration slice', '20 percent', 'Spring MockMvc, DataJpaTest', 'Controller contracts and status codes 200, 201, 204, 400, 404, 409'],
    ['End-to-end', '10 percent', 'Browser or Flutter driver', 'Full journey: sign in, paged list, search, filter, create, edit, delete, error banners'],
]))
d.append(table(['Quality gate', 'Target', 'Tool'], [
    ['Line coverage', '80 percent or more', 'JaCoCo'], ['Branch coverage', '75 percent or more', 'JaCoCo'],
    ['Static analysis', 'No critical bugs', 'SonarQube or SpotBugs'], ['Client lint', 'No warnings', 'flutter analyze'],
    ['Rendering audit', 'All documents pass', 'scripts/audit_rendering.py'],
]))
d.append(h2('Deployment'))
d.append(table(['Item', 'Detail'], [
    ['Backend image', 'Multi-stage build on Eclipse Temurin 21 JRE Alpine, runs as a non-root user'],
    ['Client image', 'Multi-stage Flutter web build served by Nginx Alpine'],
    ['docker-compose', 'postgres:16-alpine on 5432 with health check, backend on 8080, client on 3000'],
    ['CI (ci.yml)', 'Checkout, Python markdown and rendering audit, Java 21 setup, Maven tests, JAR package'],
    ['CD (specified)', 'deploy workflow to Netlify (client) and Render (server)'],
    ['Health', '/actuator/health, with liveness and readiness probes'],
    ['Smoke test', 'Client address returns 200; API health returns UP; Flyway shows no pending scripts'],
]))
d.append(table(['Environment variable', 'Service', 'Purpose'], [
    ['SPRING_PROFILES_ACTIVE', 'Backend', 'Switch to the prod profile'],
    ['SPRING_DATASOURCE_URL', 'Backend', 'Cloud PostgreSQL address with SSL'],
    ['SPRING_DATASOURCE_USERNAME', 'Backend', 'Database user'],
    ['SPRING_DATASOURCE_PASSWORD', 'Backend', 'Database password, kept in a secret store'],
    ['JWT_SECRET_KEY', 'Backend', 'Signing key, 512 bits, secret store'],
    ['CORS_ALLOWED_ORIGINS', 'Backend', 'The client address that may call the API'],
]))
d.append(h2('Status claimed by the project'))
d.append(p('The project status file says all 8 specifications and all 8 implementation steps are 100 percent complete and that 12 of 12 automated tests pass. The next section compares that claim with what the code contains.'))
d.append(h2('Gaps found between the documents and the code'))
d.append(table(['Finding', 'Evidence', 'Why it matters'], [
    ['Test count does not match the claim', 'The repository has 2 backend test classes (145 lines, 4 test methods found) and 1 frontend widget test. The status file claims 7 + 4 + 1 backend tests and two frontend test files', 'The 12 of 12 result was not verified here. A new project should count its tests by running them'],
    ['Schema differs from the documents', 'Documents describe 7 tables (companies, trips, fuel_logs, telemetry_events) and a V2 seed script. The code has 6 different tables and only V1', 'Fuel logging (FR-09) has no table; keep documents and code in step'],
    ['Class name drift', 'Documents name a CorsConfig class; only SecurityConfig exists', 'Minor'],
    ['Client packages differ', 'Documents describe a features folder; the app uses core, models, providers and screens', 'Minor'],
    ['Password in compose file', 'docker-compose.yml has a database password in plain text', 'Acceptable for local use only; never for production'],
    ['Packages documented but unused in app', 'Retrofit, json_serializable, hive_ce and infinite_scroll_pagination are in the stack document', 'Verify before copying the stack'],
]))
d.append(h2('Security and hygiene findings (to act on)'))
d.append(table(['Finding', 'Detail', 'Suggested action'], [
    ['Browser profile committed', '171 tracked files under vms-frontend/.dart_tool/chrome-device/, including files named Login Data, Cookies and History. The contents were not opened', 'Remove from the repository, add .dart_tool/ to .gitignore, treat the history as exposed, sign out of anything used in that browser profile'],
    ['Build output committed', '74 tracked files under vms-backend/target/', 'Remove and ignore target/'],
    ['Large repository', 'About 138 MB of history from the two items above and large course files', 'Clean after removal'],
]))
d.append(h2('What the next projects should copy, and what to fix'))
d.append(table(['Copy', 'Fix'], [
    ['Eight fixed steps with a specification file each', 'Count tests by running them, and put the real number in the status file'],
    ['Source-cited requirements with IDs and a traceability matrix', 'Generate the schema document from the migration scripts so they cannot drift'],
    ['Key rule enforced in three layers', 'Ignore build output and tool caches from the first commit'],
    ['One error envelope for all failures', 'Keep secrets out of compose files; use an env file that is not committed'],
    ['Chat log and universal rules file', 'Add a test for each key rule before calling a step complete'],
]))
save('p1_testing_deploy.html', 'Project 1 - Testing, Deployment and Findings', d)

# ============ DOC 5: project 2 ============
d = [h1('Project 2: Publications, Video Tutorials and Courses for Bangladesh. Brief and Mapping to the VMS Structure'), meta('Series: Real-World Projects | Project 2 | Status: brief recorded and mapped on 2026-12-22. Requirements not started.')]
d.append(h2('The brief (from the owner)'))
d.append(p('A website for the Bangladesh market where people can buy publications as PDF files, watch video tutorials and take courses, much like Udemy. It is made with people in Bangladesh in mind, so payments must suit them: bank payment, bKash and the other local payment systems, and a way for international buyers to pay. No new project is proposed. The work is to map this project onto the whole structure of Project 1 and make sure everything Project 1 has is covered.'))
d.append(h2('Mapping: VMS concept to this project'))
d.append(table(['VMS (Project 1)', 'This project'], [
    ['Vehicle (master record, CRUD, search, filter, sort, pagination)', 'Product catalogue: publication (PDF), course, video tutorial'],
    ['Company or division', 'Category, subject, author or instructor'],
    ['Duplicate plate rule in 3 layers', 'Duplicate purchase and duplicate enrolment rule; unique slug; payment idempotency key. Same three layers: service check, database UNIQUE, 409'],
    ['Vehicle status lifecycle', 'Order lifecycle (pending, paid, failed, refunded); course lifecycle (draft, in review, published, archived)'],
    ['Document upload and expiry', 'PDF and video upload by instructors; time-limited signed download links; access expiry; access revoked on refund'],
    ['Driver CRUD and assignment', 'Instructor profiles; student enrolment; instructor payouts'],
    ['Maintenance log and history', 'Order history, download history, lecture progress per student'],
    ['Executive dashboard', 'Admin dashboard (sales, revenue in BDT, top products, refunds); instructor dashboard (earnings, students)'],
    ['Low fuel alert', 'Payment alerts: failed payments, bank transfers waiting too long for verification'],
    ['Audit log (append-only)', 'Audit log for orders, refunds, price changes, role changes'],
    ['Four roles', 'Admin, instructor, student (customer), support or finance'],
    ['Seed 20 vehicles', 'Seed sample publications, courses and a test student'],
    ['BRTA plate format rule', 'Bangladesh rules: BDT prices, mobile number format, Bangla and English text, VAT on digital goods'],
]))
d.append(h2('New areas with no VMS equivalent'))
d.append(table(['Area', 'What is needed'], [
    ['Payments', 'bKash, Nagad, Rocket, bank transfer with manual check, local cards and internet banking through an aggregator, an international card option; signed webhooks; refunds; coupons'],
    ['Video delivery', 'Streaming with protected links, resumable playback, progress tracking'],
    ['PDF protection', 'Secure download, optional watermark with the buyer name, download limits'],
    ['Public site', 'Pages that search engines can read; fast on mobile data'],
    ['Language', 'Bangla and English'],
    ['Notifications', 'SMS and email for confirmations and receipts'],
    ['Marketplace money', 'Instructor revenue share and payout records'],
]))
d.append(h2('Mapping onto the 8 steps'))
d.append(table(['Step', 'Project 1 deliverable', 'Project 2 deliverable'], [
    ['1', 'Requirements with citations, FR and NFR, UML', 'Requirements from the brief, a study of Udemy-style flows and Bangladesh payment systems (each cited), FR and NFR, actors, use cases, order state machine, capacity estimate'],
    ['2', 'Monorepo, feature-first client, layered server', 'Same shape with feature folders: catalog, cart and checkout, payments, learning player, library, instructor, admin'],
    ['3', 'Contracts, mock, prototype', 'Contracts for catalogue, cart, order, payment callback, enrolment, download; mock data; prototype of home, course page, player, checkout'],
    ['4', 'Schema and migrations', 'users, products, courses, sections, lectures, publications, orders, order_items, payments, enrolments, coupons, reviews, payouts, audit_logs; unique constraints for the duplicate rules'],
    ['5', 'Backend engine', 'Catalogue, checkout, payment confirmation, enrolment, secure download services; global exception handler'],
    ['6', 'Integration', 'Wire client to API, token handling, payment redirect and return flow'],
    ['7', 'Testing', 'Unit tests; duplicate purchase and repeated webhook tests as the key-rule tests; payment sandbox tests; purchase to access journey'],
    ['8', 'Deployment', 'Docker, CI/CD, hosting suited to Bangladesh traffic, backups, health checks'],
]))
d.append(h2('Checklist: everything Project 1 has that this project must also have'))
d.append(table(['Item from Project 1', 'Covered in Project 2 by', 'Status'], [
    ['Ingestion step with cited sources', 'Step 1 requirements with cited sources', 'Planned'],
    ['FR and NFR with IDs and traceability matrix', 'Step 1', 'Planned'],
    ['UML set: use cases, sequence, state, class, component, deployment', 'Step 1', 'Planned'],
    ['Scope and out of scope', 'Step 1', 'Planned'],
    ['Capacity estimate', 'Step 1', 'Planned'],
    ['Monorepo with isolated client and server', 'Step 2', 'Planned'],
    ['Contracts, DTOs, one error envelope, design tokens', 'Step 3', 'Planned'],
    ['Mock mode and seed data', 'Step 3', 'Planned'],
    ['Versioned migrations, constraints, indexes', 'Step 4', 'Planned'],
    ['Key rule in three layers', 'Steps 4, 5', 'Planned'],
    ['Role-based access with signed tokens', 'Step 5', 'Planned'],
    ['Append-only audit log', 'Steps 4, 5', 'Planned'],
    ['Dashboard', 'Steps 3, 5', 'Planned'],
    ['File upload with expiry', 'Steps 3, 5 (PDF and video, signed links)', 'Planned'],
    ['Test pyramid with quality gate', 'Step 7', 'Planned'],
    ['Docker, CI, health checks', 'Step 8', 'Planned'],
    ['Status file, specification catalog, chat log, universal rules', 'All steps', 'Planned'],
    ['No secrets or tool caches committed', 'All steps', 'Planned'],
]))
d.append(h2('Open decisions for the owner'))
d.append(table(['#', 'Decision', 'Why it matters'], [
    ['1', 'Technology. Keep the Project 1 stack for a clean mapping, or use server-side rendering for the public pages', 'A store and course site depends on search traffic, and Flutter Web is weak for pages that search engines must read'],
    ['2', 'Payment provider: bKash direct, or one aggregator for wallets, cards and banks', 'Merchant onboarding needs business documents and takes time'],
    ['3', 'Video hosting: own storage with signed links, or a protected video platform', 'Cost, speed and protection against copying'],
    ['4', 'International payment method and currency', 'Decides the second payment path'],
    ['5', 'Project name, and first launch scope: PDFs only, or PDFs plus courses', 'Sets the size of the first release'],
]))
save('p2_overview.html', 'Project 2 - Brief and Mapping', d)
print('ok')
