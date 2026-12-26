"""Builds Project 2 doc 1.5 (technology stack and plugins) and its three diagrams. Usage: python build_rwp2_stack.py <outdir>"""
import asyncio, sys
from pathlib import Path
_src = open(__file__.replace('build_rwp2_stack.py', 'build_rwp_docs.py'), encoding='utf-8').read().split('META = ')[0]
exec(_src)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from alex_xu_diagrams import render_alex_xu_specs, wrap_svg, arrow, FONT, COLORS

PNG_DIR = Path(__file__).resolve().parent.parent / 'cache' / 'alex_xu_diagrams'
TINT = {'blue': ('#EFF6FF', '#2563EB'), 'green': ('#F0FDF4', '#16A34A'), 'amber': ('#FFFBEB', '#B45309'),
        'purple': ('#FAF5FF', '#7C3AED'), 'slate': ('#F8FAFC', '#475569')}

def box(x, y, w, h, title, sub='', tint='blue'):
    fill, line = TINT[tint]
    ty = y + h / 2 + (-4 if sub else 6)
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{line}" stroke-width="2.4"/>'
           f"<text x=\"{x + w / 2}\" y=\"{ty}\" text-anchor=\"middle\" font-family='{FONT}' font-size=\"17\" font-weight=\"700\" fill=\"{COLORS['ink']}\">{title}</text>")
    if sub:
        out += f"<text x=\"{x + w / 2}\" y=\"{ty + 21}\" text-anchor=\"middle\" font-family='{FONT}' font-size=\"13.5\" fill=\"{COLORS['muted']}\">{sub}</text>"
    return out

def d_layers():
    rows = [('Visitor', [('Phone or laptop browser', 'mostly mobile data', 'slate')]),
            ('Edge', [('Cloudflare', 'CDN, firewall, HTTPS', 'amber')]),
            ('Web server', [('LiteSpeed', 'LiteSpeed Cache', 'amber'), ('PHP 8.4', 'runs WordPress', 'blue')]),
            ('Application', [('WordPress core', 'users, content', 'blue'), ('Elementor + theme', 'page design', 'purple'),
                             ('Plugins', 'shop, courses, SEO', 'green'), ('bd-core (ours)', 'rules, payments', 'green')]),
            ('Data', [('MariaDB 11.8', 'orders, users, progress', 'slate'), ('Private file storage', 'PDFs', 'slate')]),
            ('Outside services', [('Bunny Stream', 'paid video', 'purple'), ('YouTube', 'free video', 'purple'),
                                  ('SSLCommerz, bKash', 'money', 'purple'), ('Mail and SMS', 'receipts', 'purple')])]
    s = []
    for i, (label, cells) in enumerate(rows):
        y = 60 + i * 92
        s.append(f"<text x=\"24\" y=\"{y + 40}\" font-family='{FONT}' font-size=\"15\" font-weight=\"700\" fill=\"{COLORS['muted']}\">{label}</text>")
        w = (820 - 14 * (len(cells) - 1)) / len(cells)
        for j, (t, sub, tint) in enumerate(cells):
            s.append(box(180 + j * (w + 14), y, w, 66, t, sub, tint))
        if i < len(rows) - 1:
            s.append(arrow(590, y + 68, 590, y + 90))
    return wrap_svg(''.join(s), 1024, 620, title='The stack, layer by layer'), 1024, 620

def d_request():
    s = [box(30, 190, 170, 76, 'Visitor', 'opens a page', 'slate'),
         box(290, 190, 190, 76, 'Cloudflare', 'static files, firewall', 'amber'),
         box(590, 80, 230, 76, 'Cached page', 'catalogue, product, blog', 'green'),
         box(590, 310, 230, 76, 'PHP + MariaDB', 'cart, checkout, account', 'blue'),
         arrow(204, 228, 286, 228, ''),
         arrow(484, 210, 586, 132, 'public page', color=COLORS['arrow_blue'], label_dx=-30),
         arrow(484, 246, 586, 334, 'personal page', label_dx=-40, label_dy=8),
         f"<text x=\"705\" y=\"186\" text-anchor=\"middle\" font-family='{FONT}' font-size=\"14\" fill=\"{COLORS['muted']}\">Served by LiteSpeed Cache in milliseconds</text>",
         f"<text x=\"705\" y=\"416\" text-anchor=\"middle\" font-family='{FONT}' font-size=\"14\" fill=\"{COLORS['muted']}\">Never cached: built fresh for each person</text>"]
    return wrap_svg(''.join(s), 860, 450, title='Which requests are cached'), 860, 450

def d_video():
    s = [box(40, 90, 210, 80, '1. Student', 'opens a paid lesson', 'slate'),
         box(400, 90, 230, 80, '2. WordPress', 'is this student enrolled?', 'blue'),
         box(400, 290, 230, 80, '3. Signed link', 'short life, this site only', 'green'),
         box(40, 290, 210, 80, '4. Bunny Stream', 'checks link, plays video', 'purple'),
         arrow(254, 130, 396, 130, 'request'),
         arrow(515, 174, 515, 286, 'yes'),
         arrow(396, 330, 254, 330, 'player loads'),
         arrow(145, 286, 145, 174, 'video')]
    return wrap_svg(''.join(s), 680, 400, title='How a paid lesson is protected'), 680, 400

asyncio.run(render_alex_xu_specs([('rwp2_05_stack_layers_v2.png', d_layers()), ('rwp2_06_request_path.png', d_request()),
                                  ('rwp2_07_paid_video.png', d_video())], PNG_DIR))

def fig(n, cap): return f'<p class="c"><img src="{RAW}{n}" width="864"></p><p class="c">{E(cap)}</p>'

def plugin(name, job, req, cost, settings, watch, instead):
    return h3(name) + table(['Item', 'Detail'], [['What it does', job], ['Requirements it serves', req], ['Cost', cost],
                                                 ['Settings we will set', settings], ['Watch out for', watch], ['Not chosen, and why', instead]])

M = 'Series: Real-World Projects | Project 2: Publications, Videos and Courses for Bangladesh, built on WordPress | Written on 2026-12-23 | Planning only, build still on hold'
d = [h1('Project 2 on WordPress: Technology Stack and Plugins in Detail'), meta(M)]
d.append(h2('What this note is'))
d.append(p('This note is the single place for every technology and plugin in Project 2. For each one it says what it does, which requirement from doc 1.1 it serves, what it costs, how we set it up and what can go wrong. That is, if a tool is not in this note, it is not part of the project.'))
d.append(p('Where docs 1.2 and 1.4 listed several options, this note names one. By this I mean: there is one plugin per job, and the alternative is recorded only so that the reason is not lost.'))
d.append(h2('History: how this stack came to exist'))
d.append(table(['Year', 'Event', 'Why it matters here'], [
    ['2003', 'Matt Mullenweg and Mike Little released WordPress, a fork of the blogging program b2/cafelog', 'Publishing without writing HTML by hand'],
    ['2004', 'WordPress 1.2 added the plugin system', 'New abilities can be added without editing the core'],
    ['2011', 'WooThemes released WooCommerce, built from the Jigoshop plugin', 'A WordPress site can sell products and downloads'],
]))
d.append(p('Before this, a shop with courses meant writing a custom program, as Project 1 did with Flutter and Spring Boot. That is, WordPress trades some control for a large amount of ready work.'))
d.append(h2('The stack at a glance'))
d.append(fig('rwp2_05_stack_layers_v2.png', 'Diagram 1: The technology stack, layer by layer'))
d.append(p('How to read Diagram 1: First, a request starts at the top and passes down through the edge and the web server. Second, WordPress and the plugins do the work and keep data in the data layer. Third, video, money and messages are handled by outside services.'))
d.append(table(['Layer', 'Choice', 'Why this one'], [
    ['Platform', 'WordPress 7.1 (released August 2026)', 'Current release; decided by the owner'],
    ['Language', 'PHP 8.4', 'In active support. PHP 8.2 reaches end of life on 31 December 2026'],
    ['Database', 'MariaDB 11.8 LTS', 'On the WordPress supported list, long-term support'],
    ['Web server', 'LiteSpeed on a managed host with a Singapore server', 'Full speed for LiteSpeed Cache'],
    ['CDN and firewall', 'Cloudflare, free plan', 'Serves files near the visitor and filters attacks'],
    ['Theme', 'GeneratePress with a child theme (bd-learn)', 'Light and stable; our changes survive updates'],
    ['Page builder', 'Elementor', 'Required by the owner'],
    ['Our own code', 'One plugin, bd-core', 'All business rules in one tested place'],
    ['Paid video', 'Bunny Stream', 'Signed links and playback limited to our domain'],
    ['Free video', 'YouTube embed', 'No bandwidth cost'],
]))
d.append(h2('All plugins at a glance'))
d.append(table(['Plugin', 'Job', 'When', 'Price type'], [
    ['WooCommerce', 'Catalogue, cart, orders, coupons, downloads', 'Release 1', 'Free'],
    ['SSLCommerz Payment Gateway', 'Cards, internet banking, wallets', 'Release 1', 'Free plugin, fee per payment'],
    ['bd-core (ours)', 'bKash, access rules, audit log, dashboard', 'Release 1', 'Our time'],
    ['Elementor', 'Page design', 'Release 1', 'Free; Pro is paid yearly'],
    ['Polylang', 'Bangla and English', 'Release 1', 'Free; shop add-on is paid'],
    ['LiteSpeed Cache', 'Page cache and speed', 'Release 1', 'Free'],
    ['ShortPixel Image Optimizer', 'Smaller images, WebP', 'Release 1', 'Free monthly allowance, then paid'],
    ['Rank Math SEO', 'Titles, sitemap, structured data', 'Release 1', 'Free'],
    ['Wordfence', 'Firewall, malware scan, two-factor login', 'Release 1', 'Free'],
    ['UpdraftPlus', 'Backups to Google Drive', 'Release 1', 'Free'],
    ['Fluent Forms', 'Contact and enquiry forms', 'Release 1', 'Free'],
    ['FluentSMTP', 'Reliable email delivery', 'Release 1', 'Free; mail service may charge'],
    ['Tutor LMS (and Pro)', 'Courses, lessons, progress, certificates', 'Release 2', 'Free core, Pro paid'],
    ['bunny.net', 'Connects Bunny Stream', 'Release 2', 'Free plugin, usage is paid'],
]))
d.append(h2('Plugins in detail: selling'))
d.append(plugin('1. WooCommerce', 'Turns WordPress into a shop: products, cart, checkout, orders, coupons, tax and reviews', 'FR-01, FR-02, FR-05, FR-09, FR-10, FR-17', 'Free',
    'Currency BDT; virtual and downloadable products; download method "Force downloads"; download limit and expiry on every file; keep the newer order storage (High-Performance Order Storage) on; VAT rate only after the owner confirms it', 'Files in the public uploads folder can be shared by address. Keep paid PDFs in protected storage', 'Easy Digital Downloads: good for files, weaker match with Bangladeshi payment plugins'))
d.append(plugin('2. SSLCommerz Payment Gateway', 'Sends the buyer to the SSLCommerz page for cards, internet banking and wallets, then receives the result', 'FR-06, FR-07, NFR-04', 'The plugin is free; SSLCommerz charges per payment under a merchant contract',
    'Sandbox keys on staging, live keys only in production; store the keys outside Git; check amount and currency on the server', 'The directory listing was last updated on 2025-07-07 and lists WordPress 6.8.5 as tested. It is not confirmed on 7.1, so test it on staging before anything else', 'Third-party all-in-one bundles: more code from unknown authors in the money path'))
d.append(plugin('3. bd-core (our own plugin)', 'Holds the rules no plugin enforces: the bKash adapter, one purchase per student, repeated callback handling, short-lived download links, bank transfer check, audit log, dashboard, alerts, SMS', 'FR-03 (mobile sign-in), FR-07, FR-08, FR-10, FR-11, FR-15, FR-18, FR-19, FR-20', 'No licence cost; developer time',
    'One payment interface with one class per gateway; versioned migrations; unit tests run in CI', 'No official bKash WooCommerce plugin was found. A bKash merchant account needs business documents, so apply early', 'A third-party bKash plugin: possible as a stop-gap, only after reading its code'))
d.append(plugin('4. Polylang', 'Gives each page a Bangla and an English version with a language switcher', 'FR-21, NFR-09', 'Free; translating WooCommerce products needs the paid Polylang for WooCommerce add-on. Check the current price',
    'Bangla as the default language (confirm with the owner); language in the address, for example /en/; one Bangla web font', 'Decide before content is added. Adding a second language after hundreds of products is slow work', 'WPML: more features, but paid and heavier'))
d.append(h2('Plugins in detail: courses and video'))
d.append(plugin('5. Tutor LMS', 'Course builder, lessons, quizzes, student progress and, in Pro, certificates', 'FR-12, FR-14, FR-15, FR-16', 'Core free. Certificates are a Pro feature; third-party listings show Pro from about 199 US dollars a year. Check the official price page',
    'Sell through WooCommerce so there is one cart and one order list; enrolment on paid order and removal on refund', 'FR-16 (certificates) means Release 2 needs Pro or our own code. Sources disagree on what the free version connects to, so confirm WooCommerce in the one-week trial', 'LifterLMS and LearnDash stay as trial candidates if Tutor fails FR-12 to FR-16'))
d.append(plugin('6. bunny.net plugin with Bunny Stream', 'Uploads paid lessons to Bunny Stream and embeds the player; the official plugin supports token authentication', 'FR-13', 'Pay for use: storage from about 0.01 US dollars per GB per month, delivery from about 0.005 to 0.01 per GB, 1 dollar monthly minimum. Check the live price page',
    'Token authentication on; allowed domain set to our site only; direct file links off', 'No method stops screen recording. Signed links stop casual sharing only', 'Vimeo: simpler but a fixed yearly plan. Unlisted YouTube: anyone with the link can watch'))
d.append(fig('rwp2_07_paid_video.png', 'Diagram 2: How a paid lesson is protected'))
d.append(p('How to read Diagram 2: First, the student opens a lesson. Second, WordPress checks enrolment and only then creates a signed link. Third, Bunny Stream checks that link before it plays anything.'))
d.append(h2('Plugins in detail: speed and search'))
d.append(plugin('7. LiteSpeed Cache', 'Stores finished pages and serves them without running PHP again; also shrinks CSS and JavaScript', 'NFR-01, NFR-02', 'Free',
    'Cache public pages; never cache cart, checkout, account, lesson player or payment callback; test script delay settings on checkout', 'Page caching needs a LiteSpeed server. Never install a second cache plugin', 'WP Rocket: good on any server, but paid'))
d.append(fig('rwp2_06_request_path.png', 'Diagram 3: Which requests are cached'))
d.append(p('How to read Diagram 3: First, every request passes Cloudflare. Second, public pages come from the cache. Third, personal pages are built fresh, because showing one student the cart of another would be a serious fault.'))
d.append(plugin('8. ShortPixel Image Optimizer', 'Compresses images on upload and creates WebP copies', 'NFR-01', 'Free monthly allowance, then paid credits. Check the current allowance',
    'Lossy compression; WebP on; maximum width about 1600 pixels; keep originals', 'Large cover images are a common cause of slow pages', 'Imagify: similar; one is enough'))
d.append(plugin('9. Rank Math SEO', 'Page titles, descriptions, XML sitemap and structured data for products and courses', 'NFR-06', 'Free version covers the need',
    'Permalinks set to "Post name" first; product and course schema; exclude account and cart from the sitemap; turn off unused modules', 'Never run two SEO plugins', 'Yoast SEO: also good, but more schema types need paid add-ons'))
d.append(h2('Plugins in detail: safety and operations'))
d.append(plugin('10. Wordfence', 'Firewall, malware scan, login rate limit and two-factor login', 'NFR-03', 'Free version',
    'Two-factor required for admin, support and finance; login limiting on; email alerts to the owner; payment callback address allowed through', 'A strict firewall rule can block a payment callback. Test it with the firewall on', 'A separate login limiter or two-factor plugin: not needed, Wordfence has both'))
d.append(plugin('11. UpdraftPlus', 'Scheduled copies of the database and files to remote storage', 'NFR-05', 'Free version',
    'Database daily, files weekly, keep 30 days, send to Google Drive; host backups as a second copy', 'A backup that was never restored is unproven. Restore on staging every month', 'BlogVault: strong, but paid'))
d.append(plugin('12. Fluent Forms', 'Contact, enquiry and instructor application forms', 'Owner support needs', 'Free version',
    'Spam check with Cloudflare Turnstile; collect only the fields that are needed', 'Every form stores personal data, so set how long entries are kept', 'WPForms: more features sit in the paid version'))
d.append(plugin('13. FluentSMTP', 'Sends WordPress email through a real mail service and logs each message', 'FR-03 (password reset), FR-11', 'Free plugin; the mail service may charge',
    'Set SPF, DKIM and DMARC records on the domain; sender address on our domain; keys outside Git', 'Without this, receipts often land in spam or never arrive', 'WP Mail SMTP: similar; several features are paid'))
d.append(h2('Jobs no plugin covers'))
d.append(table(['Job', 'How we do it', 'Status'], [
    ['Sign-in by mobile number (FR-03)', 'bd-core sends a one-time code through an SMS provider', 'SMS provider not chosen'],
    ['SMS receipt (FR-11)', 'bd-core calls the same SMS provider', 'SMS provider not chosen'],
    ['Buyer name watermark on PDFs (FR-10)', 'bd-core stamps the file at download', 'Library to be chosen'],
    ['Uptime and error alerts (NFR-10)', 'An outside uptime check service plus the server error log', 'Service to be chosen'],
]))
d.append(h2('Developer tools'))
d.append(table(['Tool', 'Job', 'Project 1 equivalent'], [
    ['Git and GitHub', 'Code history and review', 'Same'],
    ['Composer', 'Pins WordPress and plugin versions; Pro plugins are added from their private download', 'Maven and pub'],
    ['Docker Compose', 'Same local and CI setup', 'docker-compose'],
    ['WP-CLI', 'Migrations, seed data, scripted setup', 'Flyway command'],
    ['PHPUnit', 'Tests of the rules in bd-core', 'JUnit'],
    ['Playwright', 'Browser test of the buying journey', 'Flutter widget and journey tests'],
    ['PHPCS with WordPress rules, and PHPStan', 'Style and error checks', 'Lints'],
    ['GitHub Actions', 'Test, then deploy to staging and production', 'Same'],
]))
d.append(p('One point to watch: doc 1.2 uses Nginx in Docker, while the live host runs LiteSpeed. That is, caching cannot be proven on a laptop, so every cache setting is tested on a staging site on the same host as production.'))
d.append(h2('Order of installation'))
d.append(table(['Step', 'Install', 'Check before moving on'], [
    ['1', 'Host, domain, HTTPS, Cloudflare, staging site', 'Both sites open over HTTPS'],
    ['2', 'WordPress, permalinks, child theme, Elementor', 'Version and PHP match; the Elementor editor opens'],
    ['3', 'Wordfence and UpdraftPlus', 'Two-factor works and one restore succeeds'],
    ['4', 'Polylang, then WooCommerce', 'A product exists in both languages'],
    ['5', 'FluentSMTP and Fluent Forms', 'A test email reaches the inbox'],
    ['6', 'SSLCommerz, then bd-core with bKash', 'Sandbox payment, repeated callback and refund pass'],
    ['7', 'Rank Math, ShortPixel, LiteSpeed Cache', 'Checkout still works with cache on'],
    ['8', 'Release 2: Tutor LMS and bunny.net', 'An unpaid account cannot play a paid lesson'],
]))
d.append(h2('Page builder: Elementor (required)'))
d.append(p('Elementor is a drag-and-drop page builder. It is required for Project 2 (decided by the owner on 2026-12-26). It designs the pages, while WooCommerce, Tutor LMS and bd-core still do the selling, teaching and payment rules. By this I mean: Elementor controls how a page looks, not what the shop does.'))
d.append(table(['Risk', 'How we handle it'], [
    ['Speed', 'Use few widgets and no add-on packs; keep LiteSpeed Cache on; test the product page against NFR-01 (under 3 seconds) on staging'],
    ['Cost', 'The free version designs ordinary pages. Header, product and shop templates need the paid yearly Pro version; the owner decides before design work starts. Price not checked'],
    ['Git and deployment', 'Designs are saved in the database, so export the templates to files in Git after each design change and back up the database daily'],
    ['Lock-in', 'Accepted. Business rules stay in bd-core and products in WooCommerce, so only the page designs would need rebuilding'],
    ['Conflicts', 'After every update, run the checkout test on staging with WooCommerce, Tutor LMS, Polylang and caching'],
]))
d.append(h2('Rules for adding any other plugin'))
d.append(table(['Question', 'Required answer'], [
    ['Which requirement needs it?', 'A named FR or NFR'],
    ['Updated recently and tested on our WordPress version?', 'Yes'],
    ['Can WooCommerce, WordPress or bd-core already do it?', 'No'],
    ['Tried on staging with the checkout test?', 'Yes, and it passes'],
]))
d.append(h2('Still to be confirmed'))
d.append(table(['Item', 'Who', 'How'], [
    ['SSLCommerz plugin works on WordPress 7.1', 'Developer', 'Sandbox test'],
    ['Tutor LMS against FR-12 to FR-16', 'Developer', 'One-week trial'],
    ['Current prices: Elementor Pro, Tutor LMS Pro, Polylang add-on, Bunny, ShortPixel', 'Owner and developer', 'Official price pages'],
    ['bKash merchant application and SMS provider', 'Owner', 'Apply with business documents'],
]))
d.append(h2('Sources'))
d.append(bl(['WordPress server compatibility: https://make.wordpress.org/hosting/handbook/compatibility/version/7-1/',
             'SSLCommerz plugin: https://wordpress.org/plugins/wc-sslcommerz-easycheckout/',
             'bunny.net plugin: https://wordpress.org/plugins/bunnycdn/',
             'Bunny Stream pricing: https://bunny.net/pricing/stream/',
             'Tutor LMS free and Pro: https://tutorlms.com/free-vs-pro/',
             'Requirement numbers: doc 1.1 of this project']))
save('p2_5_stack.html', 'Project 2 - Technology Stack and Plugins', d)
print('ok')
