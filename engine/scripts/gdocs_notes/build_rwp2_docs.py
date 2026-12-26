"""Builds the HTML of the Project 2 (WordPress) planning docs. Usage: python build_rwp2_docs.py <outdir>"""
import sys
_src = open(__file__.replace('build_rwp2_docs.py', 'build_rwp_docs.py'), encoding='utf-8').read().split('META = ')[0]
exec(_src)

M2 = 'Series: Real-World Projects | Project 2: Publications, Videos and Courses for Bangladesh, built on WordPress | Planned on 2026-12-22 | Mapped onto Project 1 (SquareHealth-VMS)'

# ================= DOC A: requirements and planning =================
d = [h1('Project 2 on WordPress: Requirements and Planning (Step 1)'), meta(M2)]
d.append(h2('History: why WordPress, and what existed before'))
d.append(p('Before 2003, anyone who wanted a website with changing content had to write HTML by hand or build a custom program. In 2003 Matt Mullenweg and Mike Little forked an abandoned blogging program called b2/cafelog and released WordPress, a free system that stores pages in a database and shows them through themes. Over the next twenty years plugins turned it into a shop (WooCommerce, 2011) and a course platform (LMS plugins such as LearnDash, Tutor LMS and LifterLMS). That is, the problem "sell digital products and courses without building everything from zero" already has a mature, open, widely known answer.'))
d.append(p('The owner chose WordPress for Project 2 on 2026-12-22. Project 1 (SquareHealth-VMS) was built from scratch with Flutter, Spring Boot and PostgreSQL. Project 2 is a different kind of product, a public store with search traffic, so it uses a different foundation, but it keeps every engineering practice of Project 1. By this I mean: requirements with sources, folders, contracts, database discipline, tests, CI/CD and deployment are all still there, only the tools change.'))
d.append(h2('Why the project has this name in the series'))
d.append(p('The series calls it "Real-World Project 2" because it is built for a real owner and a real market (Bangladesh), not for a course exercise. WordPress is named after its first job, writing for the web ("word" plus "press", as in a printing press). That is, the platform name tells you its core idea: publish content, and the plugins add commerce and teaching on top.'))
d.append(h2('Decisions made, and my calls'))
d.append(table(['Decision', 'Status', 'Choice and reason'], [
    ['Technology', 'Decided by the owner', 'WordPress, with Elementor as the page builder. Search engines read it well, thousands of Bangladeshi developers know it, and shop and course plugins already exist'],
    ['Practices copied from Project 1', 'Decided by the owner', 'CI/CD, tests, environments, security checks, the 8-step lifecycle. CI/CD is explicitly required'],
    ['Shop engine', 'My call, owner may change', 'WooCommerce. It sells downloadable files and connects to most Bangladeshi payment plugins'],
    ['Course engine', 'My call, owner may change', 'Tutor LMS or LifterLMS, chosen by a one-week trial against requirement FR-12 to FR-16. LearnDash is the third candidate [Barn2 comparison of WooCommerce LMS plugins, https://barn2.com/blog/best-lms-for-woocommerce/]'],
    ['Payments', 'My call, owner may change', 'One aggregator for cards, internet banking and wallets (SSLCommerz is the first candidate), bKash tokenized checkout as a direct second path, and a manual bank transfer with human verification'],
    ['Video hosting', 'Open', 'A protected video platform with signed links. Candidates are tested for cost per hour of video and for blocking downloads. Not chosen yet'],
    ['International payment', 'Open, must be verified', 'Availability for a Bangladesh-registered seller differs by provider. Verify before promising it (see Payments section)'],
    ['Project name and launch scope', 'Open', 'Owner decides. My suggestion: launch with PDFs plus a small number of courses, add live classes later'],
]))
d.append(h2('Goals, non-goals and anti-goals'))
d.append(table(['Type', 'Statement'], [
    ['Goal', 'A Bangladeshi student can find a PDF or course, pay with a local method, and get access within a minute'],
    ['Goal', 'The owner can publish and price products without a developer'],
    ['Goal', 'Every change goes through Git, automated tests and a staging site before production, like Project 1'],
    ['Non-goal (first release)', 'Native mobile apps, live video classes, a marketplace for many outside instructors'],
    ['Anti-goal', 'A site that works only when an admin fixes payments by hand, or that loses an order when a payment callback is repeated'],
    ['Anti-goal', 'Pirated PDFs and videos. Protection is part of the product, not an extra'],
]))
d.append(h2('Actors'))
d.append(table(['Actor', 'Who they are', 'Main things they do'], [
    ['Visitor', 'Anyone not signed in', 'Browse, search, read free previews, register'],
    ['Student (customer)', 'Registered buyer', 'Buy, pay, download PDFs, watch lessons, track progress, get a receipt, review'],
    ['Instructor', 'Course or PDF author', 'Create and update their products, see their sales and students (first release: owner-created only)'],
    ['Admin (owner)', 'Runs the business', 'Prices, coupons, orders, refunds, users, reports, settings'],
    ['Support or finance', 'Staff with limited rights', 'Verify bank transfers, handle refunds, answer students'],
    ['Payment provider', 'External system', 'Sends payment results back to the site'],
]))
d.append(h2('Functional requirements'))
d.append(p('Each requirement has an ID so tests and the traceability table can point at it. The right-hand column shows which Project 1 requirement it is modelled on.'))
d.append(table(['ID', 'Requirement', 'Modelled on (VMS)'], [
    ['FR-01', 'Catalogue of PDFs, courses and video tutorials with categories, search, filters, sorting and pages', 'Vehicle list: search, filter, sort, pagination'],
    ['FR-02', 'Product page with description, price in BDT, preview, instructor and reviews', 'Vehicle detail dialog'],
    ['FR-03', 'Registration and sign-in by email or mobile number, password reset', 'Login with JWT'],
    ['FR-04', 'Roles: visitor, student, instructor, support, admin, each limited to its own actions', 'Four roles'],
    ['FR-05', 'Cart, coupon codes, and price shown in BDT with VAT where it applies', 'New'],
    ['FR-06', 'Checkout with local wallets, cards, internet banking and manual bank transfer', 'New'],
    ['FR-07', 'Payment result is confirmed by a signed callback from the provider, never by the browser alone', 'New, same idea as server-side rule checks'],
    ['FR-08', 'A student cannot buy the same product twice, and a repeated callback never creates a second order', 'Duplicate plate rule in three layers'],
    ['FR-09', 'Order lifecycle: pending, on hold, paid, completed, failed, refunded', 'Vehicle status lifecycle'],
    ['FR-10', 'Secure PDF download: signed link, expiry, download limit, optional buyer name watermark', 'Document upload and expiry'],
    ['FR-11', 'Receipt by email and SMS after payment', 'New'],
    ['FR-12', 'Course structure: sections, lessons, video, attachments, quizzes', 'New'],
    ['FR-13', 'Protected video playback: links that expire, no easy download', 'Document access control'],
    ['FR-14', 'Student progress: lessons completed, resume where stopped', 'Maintenance history per vehicle'],
    ['FR-15', 'Enrolment is created automatically when an order is paid and removed on refund', 'Driver assignment'],
    ['FR-16', 'Certificate of completion (PDF) for courses', 'New'],
    ['FR-17', 'Student library: all purchases, downloads and courses in one place', 'Vehicle history'],
    ['FR-18', 'Admin dashboard: sales, revenue in BDT, top products, refunds, pending bank transfers', 'Executive dashboard'],
    ['FR-19', 'Alerts: failed payments, bank transfers waiting too long, errors in the callback', 'Low fuel and expiry alerts'],
    ['FR-20', 'Append-only audit log of price changes, refunds, role changes and manual order edits', 'Audit log'],
    ['FR-21', 'Bangla and English interface and product text, Bangla fonts that render well on phones', 'BRTA plate format and local rules'],
    ['FR-22', 'Seed data: sample products, a test student, an admin for the staging site', 'Seed 20 vehicles'],
]))
d.append(h2('Non-functional requirements'))
d.append(table(['ID', 'Requirement', 'Target'], [
    ['NFR-01', 'Speed on mobile data in Bangladesh', 'Product page loads in under 3 seconds on a mid-range phone on a slow connection; page cache and CDN on'],
    ['NFR-02', 'Availability', '99.5 percent monthly for the shop; payment callback endpoint is the most protected route'],
    ['NFR-03', 'Security', 'HTTPS only, two-factor sign-in for admin and finance, login rate limit, no secrets in Git, updates applied within a week'],
    ['NFR-04', 'Payment safety', 'Card numbers never touch our server; callbacks verified by signature; amounts re-checked on the server'],
    ['NFR-05', 'Data protection', 'Daily backups kept 30 days, restore tested every month, personal data limited to what is needed'],
    ['NFR-06', 'Search visibility', 'Server-rendered pages, clean URLs, sitemap, structured data for products and courses'],
    ['NFR-07', 'Maintainability', 'All custom code in one plugin and one theme in Git; plugin and core versions pinned'],
    ['NFR-08', 'Testability', 'Automated tests for the key rules and the purchase journey; CI blocks merging on failure'],
    ['NFR-09', 'Accessibility and language', 'Readable text size, good contrast, correct Bangla shaping, keyboard use'],
    ['NFR-10', 'Observability', 'Error log, uptime check, alert to the owner by email or SMS when the site or payments fail'],
]))
d.append(p('The numbers above are targets I propose. The owner should confirm them, because each one has a cost in hosting or effort. That is, a higher availability target means paying for more servers.'))
d.append(h2('Capacity estimate (assumptions to confirm)'))
d.append(table(['Measure', 'Assumption', 'What it means'], [
    ['Registered students after year 1', '20,000', 'About 1.5 GB of user and order data, small for MariaDB'],
    ['Daily active users', '800', 'Normal traffic that a single good server with page cache handles'],
    ['Peak during a promotion', '50 checkouts per minute', 'Checkout pages cannot be cached, so the server and database need headroom'],
    ['Files', '300 PDFs of 10 MB, 150 hours of video', 'About 3 GB of PDFs on private storage; video belongs on the video platform, not our server'],
    ['Growth', 'Double each year', 'Plan a bigger server and a separate database after year 2'],
]))
d.append(h2('Scope: first release and later'))
d.append(table(['Release', 'Includes', 'Does not include'], [
    ['Release 1', 'Catalogue, accounts, PDF sales, local payments, protected downloads, receipts, admin dashboard, audit log, CI/CD, backups', 'Courses, certificates'],
    ['Release 2', 'Courses with video, progress, certificates, coupons, reviews', 'Live classes, instructor marketplace'],
    ['Release 3', 'Instructor accounts and payouts, SMS campaigns, international payment path', 'Native apps'],
]))
d.append(h2('Payments in Bangladesh: what the sources say'))
d.append(p('Local buyers often pay with mobile wallets (bKash, Nagad, Rocket), cards and internet banking, so the site must support them. Two integration routes exist. The first is an aggregator such as SSLCommerz, which gives one contract and one callback for many methods. The second is a direct wallet integration such as bKash tokenized checkout. That is, an aggregator is faster to start and a direct integration gives more control and sometimes lower fees.'))
d.append(table(['Finding', 'Source', 'What we do about it'], [
    ['WordPress plugins exist for SSLCommerz in WooCommerce, but a single plugin covering every wallet and card together was not confirmed in search', 'WordPress.org plugin directory: SSLCommerz Payment Gateway, https://wordpress.org/plugins/wc-sslcommerz-easycheckout/', 'Test the plugin in sandbox against all methods before choosing. Prefer official gateway code over a third-party bundle for money'],
    ['Several third-party plugins list bKash, Nagad, Rocket, Upay and cards together', 'WordPress.org plugin directory: PipraPay and TurboPay BD listings', 'Treat as candidates only. Read the code and the update history, and never trust a plugin that asks us to hand over wallet passwords'],
    ['Some plugins are "manual payment": the buyer sends money to a number and types a transaction ID', 'WordPress.org plugin directory: CodeCareBD listing', 'Useful as a fallback, but it needs human verification and is the main source of fraud. Keep it as the "on hold" path'],
    ['bKash tokenized checkout is a separate, newer product from the older bKash checkout; sandbox credentials are not self-serve', 'bKash developer portal https://developer.bka.sh/docs/tokenized-checkout-overview and bKash terms page https://www.bkash.com/page/tokenized_checkout, as reported by third-party libraries', 'Start the bKash merchant application early. It needs business documents and takes time'],
    ['One plugin notes refunds must be done manually in the bKash merchant panel', 'WordPress.org plugin directory: FinersPay for Tutor LMS', 'Our refund process must include a manual step and an audit entry'],
]))
d.append(p('Source quality note: the bKash details above came from the official portal addresses and from third-party code libraries, because the official pages could not be read directly in this session. Treat endpoint versions and base addresses as unverified until the merchant documentation is in hand. That is, nothing about bKash should be coded from this document alone.'))
d.append(h2('International payment: honest status'))
d.append(p('Whether a Bangladesh-registered seller can take cards through Stripe or PayPal depends on the provider, the business registration and the current rules, and this changes. I did not verify it. The options to check are: international cards through the same aggregator, a payments company that accepts Bangladeshi sellers, or a company registered outside Bangladesh. The owner should confirm with each provider before the site promises international payment.'))
d.append(h2('Use cases'))
d.append(table(['ID', 'Use case', 'Actor', 'Main outcome'], [
    ['UC-01', 'Browse and search the catalogue', 'Visitor', 'Finds a product and its price'],
    ['UC-02', 'Register and sign in', 'Visitor', 'Becomes a student'],
    ['UC-03', 'Buy a PDF with a wallet', 'Student', 'Order paid, download unlocked, receipt sent'],
    ['UC-04', 'Pay by bank transfer', 'Student, support', 'Order on hold, then paid after verification'],
    ['UC-05', 'Watch a course', 'Student', 'Lessons play, progress saved'],
    ['UC-06', 'Request a refund', 'Student, finance', 'Order refunded, access removed, audit entry'],
    ['UC-07', 'Publish a product', 'Admin', 'Product visible with correct price'],
    ['UC-08', 'Review sales', 'Admin', 'Dashboard figures in BDT'],
    ['UC-09', 'Restore from backup', 'Admin, developer', 'Site back to a known good state'],
]))
d.append(h2('Traceability: requirements to later steps'))
d.append(table(['Requirement group', 'Designed in', 'Built in', 'Tested in'], [
    ['FR-01, FR-02, FR-17, FR-21 (catalogue, library, language)', 'Step 3', 'Step 5', 'Step 7 browser tests'],
    ['FR-03, FR-04 (accounts, roles)', 'Steps 3, 4', 'Step 5', 'Step 7 role tests'],
    ['FR-05 to FR-09 (cart, payment, key rule, order states)', 'Steps 3, 4', 'Step 5', 'Step 7 duplicate and repeated callback tests'],
    ['FR-10, FR-13 (protected files and video)', 'Steps 3, 4', 'Step 5', 'Step 7 expired and shared link tests'],
    ['FR-12, FR-14 to FR-16 (courses)', 'Steps 3, 4', 'Steps 5, 6', 'Step 7 journey tests'],
    ['FR-18 to FR-20 (dashboard, alerts, audit)', 'Steps 3, 4', 'Step 5', 'Step 7 report and audit tests'],
    ['NFR-01 to NFR-10', 'Steps 2, 8', 'Steps 5, 8', 'Step 7 and monitoring after launch'],
]))
save('p2_1_requirements.html', 'Project 2 - Requirements and Planning (WordPress)', d)

# ================= DOC B: architecture, plugins, data, payments =================
d = [h1('Project 2 on WordPress: Architecture, Plugins, Data and Contracts (Steps 2 to 4)'), meta(M2)]
d.append(h2('Overview'))
d.append(p('Project 1 had three tiers that we wrote ourselves. WordPress keeps one application that already contains the web server logic, the user system and the admin screens, so our job is to configure it, extend it with one custom plugin and one child theme, with pages designed in Elementor, and keep everything in Git. That is, we build less, but we must control more, because every outside plugin is code we did not write and must trust.'))
d.append(img('rwp2_01_architecture.png', 'Figure 1. The WordPress site and the outside services around it'))
d.append(p('Read the figure from top to bottom. A student reaches a CDN with a firewall, which serves cached pages. Anything that cannot be cached (cart, checkout, account) goes to the WordPress server. The server talks to the database, private file storage, the video platform and the payment gateways. That is, the heavy things (video, card handling) stay with specialist services and only the business logic stays with us.'))
d.append(h2('Mapping: Project 1 layers to Project 2 layers'))
d.append(table(['Project 1 (VMS)', 'Project 2 (WordPress)', 'Notes'], [
    ['Flutter Web client', 'Elementor page designs on a light theme with our child theme, plus a small amount of JavaScript', 'Server-rendered pages, good for search engines'],
    ['Spring Boot REST API', 'Custom plugin with services, plus the WordPress REST API for our own endpoints', 'Business rules live in the plugin, never in the theme'],
    ['Spring Security and JWT', 'WordPress roles and capabilities, nonces, application passwords for machine access, two-factor sign-in', 'Four roles become the roles in FR-04'],
    ['PostgreSQL and Flyway', 'MariaDB, our own tables created by versioned migration files run with WP-CLI', 'Never edit the production database by hand'],
    ['Docker and docker-compose', 'Docker Compose for local and CI (Nginx, PHP-FPM, MariaDB, WP-CLI)', 'Same image on laptop, CI and staging'],
    ['Netlify, Render, managed database', 'A VPS or managed WordPress host near Bangladesh traffic (Singapore or India region), behind a CDN', 'Hosting is a cost decision, not a design one'],
    ['Environment variables', 'Secrets in server environment, a config template in Git, no passwords in the repository', 'Fixes the Project 1 finding about a password in the compose file'],
    ['GitHub Actions', 'GitHub Actions with PHP checks, tests and a deploy job', 'See Step 8'],
]))
d.append(h2('Step 2: folder structure'))
d.append(p('One Git repository holds only what we write or configure. WordPress core and third-party plugins are installed by Composer at build time and pinned to exact versions, so they do not sit in Git. That is, the repository stays small and reproducible, and a plugin update is a visible change to one lock file.'))
d.append(table(['Folder', 'Contents', 'Project 1 equivalent'], [
    ['site/themes/bd-learn', 'Our theme: templates, styles, Bangla fonts, language files', 'Flutter screens and design tokens'],
    ['site/plugins/bd-core', 'Our plugin: catalogue rules, orders, payment adapters, access control, audit log, dashboard data', 'Spring controllers, services, entities'],
    ['site/plugins/bd-core/src/Payments', 'One adapter class per gateway behind one interface', 'Layered services'],
    ['site/plugins/bd-core/migrations', 'Versioned database changes, one file per change', 'Flyway V1, V2'],
    ['tests/unit and tests/e2e', 'PHPUnit tests and Playwright browser tests', 'JUnit and flutter_test'],
    ['docker', 'Compose file, PHP and Nginx configuration', 'Dockerfiles'],
    ['.github/workflows', 'CI and deploy definitions', 'GitHub Actions'],
    ['composer.json and composer.lock', 'WordPress core, plugins and development tools with exact versions', 'pom.xml and pubspec.lock'],
    ['docs', 'Eight step specification files, status file, chat log, universal rules', 'Same eight specification files'],
]))
d.append(p('Isolation rules, copied from Project 1: the theme never contains business rules, the plugin never prints page layout, payment adapters never read the cart directly, and nothing outside the plugin writes to our own tables.'))
d.append(h2('Plugin choices and how each is vetted'))
d.append(table(['Need', 'Candidate', 'Vetting before it is allowed in'], [
    ['Shop, cart, orders', 'WooCommerce', 'Official plugin, active maintenance, supports downloadable products with limits and expiry'],
    ['Courses', 'Tutor LMS, LifterLMS or LearnDash', 'One-week trial against FR-12 to FR-16; must connect to WooCommerce orders so a paid order creates the enrolment [Barn2 comparison, https://barn2.com/blog/best-lms-for-woocommerce/]'],
    ['Payments', 'Official aggregator plugin plus our own bKash adapter', 'Read the code, check the update history, sandbox test all methods, confirm signature checking'],
    ['Security', 'Two-factor, login limiting, firewall rules', 'Well known and maintained; no plugin that stores secrets in the database in plain text'],
    ['Cache and speed', 'Page cache plugin plus the CDN', 'Must exclude cart, checkout and account pages'],
    ['Backups', 'Server-level snapshot plus a plugin that exports to remote storage', 'Restore test every month'],
    ['SEO and structured data', 'One SEO plugin', 'Product and course structured data valid in a test tool'],
]))
d.append(p('Rule for plugins: fewer is safer. Each plugin is a possible hole, so a plugin is added only when a requirement needs it, and every plugin appears in the lock file with a reason. That is, "it looked nice" is not a reason.'))
d.append(h2('Step 3: contracts, mock data and prototype'))
d.append(p('WordPress already provides many routes. We write contracts only for the endpoints we own: the payment callback, the secure download, the progress save and the dashboard data. Each contract uses one error format, the same idea as the Project 1 error envelope.'))
d.append(table(['Endpoint (our plugin)', 'Method', 'Who may call it', 'Purpose', 'Key failures'], [
    ['/wp-json/bd/v1/checkout', 'POST', 'Signed-in student', 'Create a pending order and a payment session', '409 already owned, 422 invalid coupon'],
    ['/wp-json/bd/v1/payments/{gateway}/callback', 'POST', 'Payment provider only', 'Confirm payment from a signed message', '401 bad signature, 200 safe repeat'],
    ['/wp-json/bd/v1/orders/{id}', 'GET', 'Owner of the order, support, admin', 'Order and payment status', '403, 404'],
    ['/wp-json/bd/v1/downloads/{item}', 'GET', 'Student who owns the item', 'Issue a short-lived signed download link', '403 not owned, 410 expired, 429 limit reached'],
    ['/wp-json/bd/v1/progress', 'POST', 'Enrolled student', 'Save lesson progress', '403 not enrolled'],
    ['/wp-json/bd/v1/refunds', 'POST', 'Finance, admin', 'Refund an order and revoke access', '409 already refunded'],
    ['/wp-json/bd/v1/dashboard', 'GET', 'Admin, support', 'Sales and alert figures', '403'],
]))
d.append(p('Error format for every failure: a status code, a short machine code such as ALREADY_OWNED, and a message the student can read in Bangla or English. The prototype covers five screens: home, product page, checkout, library and course player. Mock data is a small set of sample products and one test student, loaded by the seed command on staging only. That is, production never receives test data.'))
d.append(h2('The purchase journey'))
d.append(img('rwp2_02_purchase_flow.png', 'Figure 2. From browsing to access, with the key rule guarding steps 5 and 6'))
d.append(p('Steps 1 to 4 happen in the browser. Step 5 is the important one: the payment provider sends a message to our callback endpoint, and we trust it only after checking its signature and re-checking the amount against our own order. Only then is the order marked paid and access granted. That is, a student who closes the browser after paying still gets access, and a student who fakes a "success" page gets nothing.'))
d.append(h2('Step 4: database'))
d.append(p('WordPress and WooCommerce create their own tables for users, posts and orders. We add a few tables of our own for what they do not cover, through versioned migration files. We never change core tables by hand.'))
d.append(table(['Table (ours)', 'Purpose', 'Key constraints'], [
    ['bd_payments', 'One row per payment attempt: gateway, amount, currency, provider transaction ID, status, raw callback body', 'UNIQUE (gateway, provider_transaction_id); amount stored as an integer in poisha'],
    ['bd_enrolments', 'Which student has access to which course or file', 'UNIQUE (user_id, product_id); status active or revoked'],
    ['bd_download_tokens', 'Signed download links issued, with expiry and use count', 'Index on token; expires_at required'],
    ['bd_progress', 'Lesson completion per student', 'UNIQUE (user_id, lesson_id)'],
    ['bd_bank_transfers', 'Manual transfers waiting for verification', 'Status: waiting, verified, rejected; verified_by'],
    ['bd_audit_log', 'Append-only trail of sensitive changes', 'No update or delete in code; who, what, before, after, when'],
    ['bd_payouts', 'Instructor earnings and payouts (Release 3)', 'UNIQUE per instructor and period'],
]))
d.append(p('Standard WooCommerce tables still hold orders and products. The table above stays small on purpose: our tables exist for the rules WordPress does not enforce. That is, the unique keys are the third layer of the duplicate rule.'))
d.append(img('rwp2_03_order_state.png', 'Figure 3. Order states: a bank transfer waits on hold, a refund removes access'))
d.append(table(['From', 'To', 'Trigger', 'Guard'], [
    ['Pending', 'Paid', 'Signed payment callback', 'Amount equals the order total; callback not seen before'],
    ['Pending', 'Failed', 'Callback says failed, or timeout', 'None'],
    ['Pending', 'On hold', 'Student chooses bank transfer', 'Transfer record created'],
    ['On hold', 'Paid', 'Finance verifies the transfer', 'Only support or finance role; audit entry'],
    ['Paid', 'Completed', 'Access is granted', 'Enrolment or download created once'],
    ['Completed', 'Refunded', 'Finance refunds', 'Not already refunded; access revoked in the same step'],
]))
d.append(h2('The key rule, in three layers (copied from Project 1)'))
d.append(table(['Layer', 'In Project 1 (duplicate plate)', 'In Project 2 (duplicate purchase and repeated callback)'], [
    ['1. Service check', 'Service looks for an existing plate and refuses early', 'Plugin checks "already owns this product" before creating a payment session'],
    ['2. Database', 'UNIQUE constraint on vehicle_number', 'UNIQUE keys on payment transaction ID and on user plus product enrolment'],
    ['3. Handler', 'Global exception handler returns 409', 'Callback handler treats a repeated, already-processed message as success (200) without a second effect'],
]))
d.append(h2('Security design'))
d.append(table(['Risk', 'Control'], [
    ['Fake payment success', 'Callback signature check; amount and currency re-checked on the server; browser return page only shows a message'],
    ['Shared or stolen download links', 'Links expire in minutes, limited uses, optional watermark with the buyer name'],
    ['Pirated video', 'Video platform with signed, expiring links and domain restriction; no direct file URLs in the page'],
    ['Account takeover', 'Two-factor for staff, login limiting, strong password rules, session timeout for admins'],
    ['Vulnerable plugin', 'Pinned versions, weekly update check in CI, removal of unused plugins, firewall rules'],
    ['Secrets in the repository', 'Secrets scan in CI; configuration from server environment'],
    ['Staff misuse', 'Least-privilege roles; every refund, price change and manual edit in the audit log'],
]))
save('p2_2_architecture.html', 'Project 2 - Architecture, Plugins, Data and Contracts', d)

# ================= DOC C: build, test, deploy, roadmap =================
d = [h1('Project 2 on WordPress: Build, Testing, CI/CD, Deployment and Roadmap (Steps 5 to 8)'), meta(M2)]
d.append(h2('Step 5: building the backend (our plugin)'))
d.append(p('All custom logic is written as small PHP classes inside the plugin, in layers, the same as the Spring Boot layers of Project 1. That is, a request enters through a thin handler, a service applies the rules, and a repository talks to the database.'))
d.append(table(['Layer', 'Examples', 'Project 1 equivalent'], [
    ['Handlers (REST routes, hooks)', 'Checkout route, callback route, download route', 'Controllers'],
    ['Services', 'OrderService, PaymentService, EnrolmentService, DownloadService, RefundService, AuditService', 'Services'],
    ['Payment adapters', 'AggregatorAdapter, BkashAdapter, BankTransferAdapter, all behind one PaymentGateway interface', 'Strategy-style integration'],
    ['Repositories', 'PaymentRepository, EnrolmentRepository', 'Spring Data repositories'],
    ['Domain objects', 'Money (integer poisha), OrderStatus, Role', 'Entities and enumerations'],
    ['Error handling', 'One exception type mapped to the common error format', 'Global exception handler'],
]))
d.append(p('Money rule: amounts are stored as whole numbers of poisha so there is never a rounding error. Time rule: all times are stored in UTC and shown in Bangladesh time. Adding a new payment method means writing one adapter and registering it. That is, the checkout code does not change.'))
d.append(h2('Step 6: integration'))
d.append(table(['Integration', 'How it is wired', 'How it is checked'], [
    ['Theme to plugin', 'Theme calls plugin functions only through a small public interface', 'Browser test of each page'],
    ['Shop to course plugin', 'A paid WooCommerce order triggers our EnrolmentService', 'Test: pay, then open the course'],
    ['Payment gateway', 'Sandbox credentials first; return URL for the browser, callback URL for the server', 'Sandbox run for every method, including a failed and a repeated callback'],
    ['Video platform', 'Signed playback links created by our plugin for enrolled students only', 'Test: link works for owner, fails for others and after expiry'],
    ['Email and SMS', 'Transactional email service and an SMS gateway with a Bangladesh sender ID', 'Receipt received in a test inbox and on a test phone'],
    ['Backups', 'Nightly snapshot and remote export', 'Monthly restore to a scratch server'],
]))
d.append(h2('Step 7: testing'))
d.append(p('Project 1 had too few tests for its size and its status file claimed more tests than existed. Project 2 fixes that: the number of tests in the status file is produced by the pipeline, not typed by hand. That is, the claim and the code cannot drift apart.'))
d.append(table(['Level', 'Tool', 'What it covers', 'Gate'], [
    ['Static checks', 'PHP_CodeSniffer, PHPStan, secrets scan', 'Style, type mistakes, committed secrets', 'Must pass to merge'],
    ['Unit tests', 'PHPUnit', 'Money, order states, access rules, signature check', 'Must pass to merge'],
    ['Integration tests', 'PHPUnit with a test database', 'Services with real tables, migrations, unique keys', 'Must pass to merge'],
    ['Key rule tests', 'PHPUnit', 'Duplicate purchase refused; repeated callback has one effect; refund removes access', 'Must pass to merge'],
    ['Browser tests', 'Playwright', 'Purchase journey in sandbox, library, course player, role access', 'Must pass before staging release'],
    ['Security checks', 'Dependency vulnerability scan', 'Known problems in plugins and libraries', 'Warn, block on critical'],
    ['Performance check', 'Lighthouse in CI on a throttled phone profile', 'Page speed target NFR-01', 'Warn below target'],
    ['Restore test', 'Scripted', 'Backup can rebuild the site', 'Monthly, owner informed'],
]))
d.append(h2('Step 8: deployment, CI/CD and operations'))
d.append(img('rwp2_04_cicd.png', 'Figure 4. The pipeline from pull request to production, with an owner approval before release'))
d.append(p('Every change starts as a pull request. The pipeline runs the checks and tests, builds a package of our theme and plugin, deploys it to a staging site that is a copy of production, runs a smoke test, waits for the owner to approve, then deploys to production and checks that the site responds. That is, nobody uploads files by hand to the live server.'))
d.append(table(['Environment', 'Purpose', 'Data', 'Who can deploy'], [
    ['Local (Docker)', 'Development and tests', 'Seed data', 'Developer'],
    ['CI', 'Automated tests', 'Throwaway database per run', 'Pipeline'],
    ['Staging', 'Final check, payment sandbox, owner review', 'Seed data and a copy of the catalogue, never real student data', 'Pipeline on merge to main'],
    ['Production', 'Real students and real money', 'Live data', 'Pipeline after owner approval'],
]))
d.append(table(['Area', 'Plan'], [
    ['Hosting', 'A VPS or managed WordPress host in a region close to Bangladesh traffic, behind a CDN with a firewall. Start with one server; the design allows a separate database later'],
    ['Domain and TLS', 'Domain with automatic certificates; HTTPS only; HSTS'],
    ['Backups', 'Nightly full snapshot kept 30 days, database copy every 6 hours, remote copy in another provider, monthly restore test'],
    ['Rollback', 'Keep the last 5 release packages; rollback is one pipeline run; database migrations are written to be reversible or backward compatible'],
    ['Monitoring', 'Uptime check on home page and callback endpoint, error log alerts, payment failure alert, disk and memory alerts'],
    ['Updates', 'Weekly dependency check opens a pull request; security updates tested on staging first'],
    ['Secrets', 'Stored in the host environment, rotated on staff change; never in Git'],
    ['Cost control', 'Budget alert; video platform cost reviewed monthly'],
]))
d.append(h2('Roadmap and effort'))
d.append(p('Effort figures are my estimates for one experienced developer working with an AI pair-programming method, as in Project 1. They are planning numbers, not promises, and the payment merchant approval time is outside our control.'))
d.append(table(['Phase', 'Steps', 'Work', 'Estimate'], [
    ['0. Decisions', '1', 'Owner confirms open decisions; start bKash and aggregator merchant applications; one-week LMS trial; video platform cost test', '1 to 2 weeks (merchant approval runs in parallel)'],
    ['1. Foundation', '2, 8 (part)', 'Repository, Docker, theme and plugin skeleton, CI pipeline, staging site, backups', '1 week'],
    ['2. Release 1 core', '3, 4, 5', 'Catalogue, accounts, roles, cart, checkout, payments in sandbox, orders, protected PDFs, receipts, audit log', '3 to 4 weeks'],
    ['3. Release 1 hardening', '6, 7', 'Integration, key rule tests, browser tests, security and speed checks, Bangla review', '1 to 2 weeks'],
    ['4. Launch', '8', 'Production, live payment credentials, monitoring, restore test, owner approval', '1 week'],
    ['5. Release 2', '3 to 8 again', 'Courses, video, progress, certificates, coupons, reviews', '4 to 6 weeks'],
    ['6. Release 3', '3 to 8 again', 'Instructor accounts and payouts, international payment, SMS campaigns', '4 to 6 weeks'],
]))
d.append(h2('Risks'))
d.append(table(['Risk', 'Likelihood', 'Effect', 'Response'], [
    ['Merchant approval for wallets takes weeks', 'High', 'Cannot go live with local payments', 'Apply in phase 0; launch with aggregator and bank transfer first'],
    ['A plugin has a security hole or is abandoned', 'Medium', 'Site compromise or broken checkout', 'Pinned versions, weekly checks, fewer plugins, own code for money logic'],
    ['PDFs and videos are shared illegally', 'High', 'Lost sales', 'Signed expiring links, watermark, download limits, video platform protection'],
    ['Slow pages on mobile data', 'Medium', 'Lost visitors and search ranking', 'CDN, page cache, light theme, speed gate in CI'],
    ['Manual bank transfer fraud or delay', 'Medium', 'Wrong access or angry students', 'On-hold state, verification by finance, alert when waiting too long'],
    ['Owner cannot update the site without a developer', 'Medium', 'Slow business', 'Admin screens for products and prices; handover guide'],
    ['International payment not available to the seller', 'Unknown', 'No foreign sales', 'Verify early; plan alternatives'],
]))
d.append(h2('Checklist: everything Project 1 has, now planned for Project 2'))
d.append(table(['Item from Project 1', 'Covered by', 'Status'], [
    ['Ingestion step with cited sources', 'Requirements doc: payments section with sources and a source-quality note', 'Written'],
    ['FR and NFR with IDs and traceability', 'Requirements doc: FR-01 to FR-22, NFR-01 to NFR-10, traceability table', 'Written'],
    ['UML set', 'Use cases written; order state diagram written; sequence, class and deployment diagrams to draw in the design pass', 'Partly written'],
    ['Scope and capacity', 'Requirements doc', 'Written'],
    ['Monorepo with isolated parts', 'Architecture doc: folder structure and isolation rules', 'Written'],
    ['Contracts and one error format', 'Architecture doc: endpoint table and error format', 'Written'],
    ['Mock mode and seed data', 'Architecture doc: seed on staging only', 'Written'],
    ['Versioned migrations and constraints', 'Architecture doc: our tables and unique keys', 'Written'],
    ['Key rule in three layers', 'Architecture doc', 'Written'],
    ['Role-based access', 'Architecture doc: roles, two-factor', 'Written'],
    ['Append-only audit log', 'Architecture doc: bd_audit_log', 'Written'],
    ['Dashboard', 'Requirements FR-18; contract written', 'Written'],
    ['File upload with expiry', 'FR-10, FR-13 and signed links', 'Written'],
    ['Test pyramid with quality gate', 'This doc: Step 7', 'Written'],
    ['Docker, CI/CD, health checks', 'This doc: Step 8', 'Written'],
    ['Status file, specification catalog, chat log, rules', 'Docs folder in the repository', 'To create when the repository is made'],
    ['No secrets or tool caches committed', 'Secrets scan in CI, ignore file from the first commit', 'Written'],
    ['Real implementation', 'Phases 1 to 4', 'Not started'],
]))
d.append(h2('What the owner needs to decide next'))
d.append(table(['#', 'Decision', 'Needed by'], [
    ['1', 'Confirm the shop engine, payment route and launch scope (PDFs first, courses in Release 2)', 'Before phase 1'],
    ['2', 'Start merchant applications: aggregator and bKash', 'Immediately, because approval takes time'],
    ['3', 'Choose the video platform after the cost test', 'Before Release 2'],
    ['4', 'Confirm international payment availability with providers', 'Before Release 3'],
    ['5', 'Project name, domain name and branding', 'Before phase 1 staging site'],
]))
save('p2_3_build_deploy.html', 'Project 2 - Build, Testing, CI/CD, Deployment and Roadmap', d)
print('ok')
