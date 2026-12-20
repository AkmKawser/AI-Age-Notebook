"""Builds the HTML of the Project 3 (ChirpLine) lane sheet.

Rule A of the Project Plan: a project is Written only when its lane sheet is complete. The sheet has one row per
outline topic (28 rows) under ten lane headings. Columns: Outline topic | Topics touched | This project's decision |
Type (Home, Delta, Not needed) | Where (step).
Output: html path in argv[1]. Outline read file is used only to turn topic codes into links.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_lanesheet.html'
E = html.escape
d = json.load(open(OUTLINE, encoding='utf-8'))
trs = [e for e in d['content']['tabs'][0]['documentTab']['body']['content'] if 'table' in e][0]['table']['tableRows']


def cell(c):
    return [(pe['textRun']['content'].strip(), pe['textRun']['textStyle'].get('link', {}).get('url', ''))
            for p in c['content'] for pe in p['paragraph']['elements'] if pe['textRun']['content'].strip()]


L = {}
for r in trs[1:]:
    c = r['tableCells']
    code = ' '.join(t for t, _ in cell(c[0]))
    c2, c3 = cell(c[2]), cell(c[3])
    nm = ' '.join(t for t, _ in c3) if c3 and c3[0][0] != '\u2014' else ' '.join(t for t, _ in c2)
    url = next((u for _, u in c3 if u), '') or next((u for _, u in c2 if u), '')
    L[code] = (re.sub(r'^\d+(\.\d+)*\s+', '', nm), url)

DOC = 'https://docs.google.com/document/d/'
FT = {1: '15ykdxGtk_cNNP-eWxDTrH1gm_qKZ21tG7AvkpafLWEQ', 2: '1bJPlvnkiXg94bt6Jk2rQvkYvb817p0eOqGqw51qwFAw',
      3: '1IPpbAse3_073_3y7gz9X9PjP_z8S3QUR31IPD1HEmh0', 4: '15qpYkpNRtaWCn9FhSUFnSfWGvNCT-6RL0gSxNlgLGBM',
      5: '1eQKDGWxju8ZLjRkRpD_k5ny1bzr5ni2Mo1i-TSFb2pQ', 6: '17HmOtC2r5l2Gu_vYMfEuk9DZJfY0zU1hbKXo6d3HwKo',
      7: '1jy4wOzJhmAXX_0fn4D-f-72AticGYPk3UUTz4Tk_yng', 8: '18fV-qK1CZU2xOlBEG5mTgmNNKvk0XbEqvYGt9J0Eqgg',
      11: '1WTgt5L52xijJm2DruhgMq-sIMRqvRT_RFOYk5IrJ5s0', 12: '1CQQ0Eq6L9XxXiuGfbf9VHnRAU56zPY4UgtoYFgKF6uE',
      13: '1_N4pJbujHkD-m5aqmcDWRVO_Jnml84AMWIi76hLObQQ', 14: '1ZWokeZKEMAptXO54T6-MB2poiv-BvoQvleDEruasQAo'}
P2 = {0: '1NJyVWGiQGpi7Es98Eq4vG343pG6iACQgwyHnetM-g_4', 1: '1o3A-Rq497E3wv-j7tnqa-_o8jABtr_gY1RXvt5YzAFA',
      2: '1uWa4kQgFvhSokxMuHhCepig-_PJD8HGP5Ib5JooBA-g', 3: '19jZsEKlAQfeh-TJSUE_4mmAkYmzyb2v_4eBNbMvYeco',
      4: '1RcH6H6K2FfV2Gnf8Pegsjls6uc_d-rDqddPY4DPI8jw', 5: '1J2TV5gTnlRJTF_MhYW8Ja2qEVR1fgcIKQnv-WM2IDWk'}
P3 = {0: '1NbS3DchTcSMGEtEhWvym05QIvYPMSRU02aPK3HnMniw', 1: '1i8GNyFWQ86P-KMboUWS6VQvEga-yTmOzgHhJZf7LTcY',
      2: '1qjMdix5bBwxLN99reTKnHuLYsX7HcSycMNsMTKjOurA', 3: '1NSNF0Jmvfgm8Yoc4bGUP8tQVcCcg2IvcORsTHcq78Gc',
      4: '1GKmE-nSOEm-DI7LZST6woVA2-GD8gHGxm-Vy263Z778', 5: '1y8dw9zYrqGrxbRAECFF1eZKDjkvYu94GC3vW5lANlLU',
      6: '1K84yUYZFu4UkURWKdYDqiJVuZcByLLdk3o-0GTOiFNQ', 7: '1n7aRvhNakiMNZHHIOgSllmINgxiYI5XMdwfvJruyt2U',
      8: '1pbBSGNGJ9KopRxPzrRVdVOf8M6W3uR03AN_DmSqgnUE'}
ftl = lambda n: f'<a href="{DOC}{FT[n]}/edit">FoodTown Step {n}</a>'
tll = lambda n: f'<a href="{DOC}{P2[n]}/edit">TinyLink Step {n}</a>'


def where(*steps):
    out = []
    for s in steps:
        out.append(f'<a href="{DOC}{P3[s]}/edit">{"Problem note" if s == 0 else "Step " + str(s)}</a>')
    return ', '.join(out)


def touched(*codes):
    out = []
    for c in codes:
        n, u = L.get(c, (c, ''))
        n = re.sub(r'\s*\(.*$', '', n)[:42]
        out.append(f'<a href="{u}">{E(n)}</a>' if u else E(n))
    return '; '.join(out)

LANES = [
    ('Lane 1. Requirements, SDLC and architecture', [
        ('SDLC (overview, models, requirements and RFCs, version control, build and CI/CD, environments and on-call, DevSecOps)',
         touched('1.1.1', '1.1.3', '1.1.5', '1.1.6', '1.1.7'),
         f'One small team, trunk-based work, a staged pipeline with a canary release, and on-call driven by burn-rate alerts. The method is the same as {ftl(13)}; the team is smaller, so there is no release train.',
         'Delta', where(5)),
        ('System Requirements and SLA Thinking',
         touched('2.1.3', '2.1.4', '2.1.5', '2.7.4'),
         f'Numbers come first: p99 redirect under 100 ms, 99.9 percent availability, 12,000 reads a second at peak, 100 million new links a month. Step 5 checks each number against a load test. Same method as {ftl(1)}.',
         'Delta', where(0, 5)),
        ('Software Architecture and Modeling',
         touched('1.2.1', '1.2.2', '1.2.3'),
         f'One stateless redirect service in front of a cache and a database, plus one separate counting pipeline. No microservice split on the redirect path, because one team owns one small data shape. Compare {ftl(8)}, which had to split.',
         'Delta', where(1, 4)),
        ('Software Principles',
         touched('1.3.1', '1.3.2'),
         f'Separation of concerns: the read path (redirect), the write path (create) and the counting path never wait on each other, so each can fail or scale alone. Same principle as {ftl(7)}.',
         'Delta', where(2, 4)),
    ]),
    ('Lane 2. API and communication', [
        ('API Overview and Communication Patterns',
         touched('1.5.1', '1.5.3', '1.5b.1', '1.5b.2'),
         f'Two calls: create a link (POST) and follow a link (GET, answered with a 301 or 302). Click counting is asynchronous, so a redirect never waits for it. The 301 versus 302 choice is new here; the rest follows {ftl(2)}.',
         'Delta', where(1, 2, 4)),
    ]),
    ('Lane 3. Security and identity', [
        ('Security and IAM',
         touched('1.4'),
         f'Redirects are public. Creating links is rate limited per client, every target URL is checked for spam and malware, and keys are not guessable. This is lighter than {ftl(3)} because there are no payments or private user data.',
         'Delta', where(3)),
        ('Security entries inside other topics (TLS, API security, cloud IAM and secrets, DDoS and WAF, DevSecOps, fuzz testing)',
         touched('1.0.3', '1.5.6', '1.15.3', '2.2.8', '1.1.7', '1.14.7'),
         f'TLS ends at the load balancer, WAF and bot rules sit in front of the create call, and secrets live in a managed store. Fuzz testing is not run as its own step, because the only input is one validated URL field. Hardening follows {ftl(11)}.',
         'Delta', where(3, 5)),
    ]),
    ('Lane 4. Data and storage', [
        ('Data Flow and Storage Mental Model',
         touched('1.0a'),
         'A link is written once and read thousands of times, and it can expire. The storage is shaped for reads, and a janitor job removes expired links (soft delete first, hard delete later). The expiry life cycle is taught in full here.',
         'Home', where(1, 3)),
        ('Single-Node Database Fundamentals',
         touched('1.8.1'),
         f'A links table with the key as the primary key. The unique index is also the collision check: a duplicate-key error means "pick a new key", at most five times. Indexes themselves follow {ftl(4)}; the collision rule is new.',
         'Home', where(1)),
        ('Data Serialization, Encoding and Compression',
         touched('1.0b'),
         'Base 62 turns a counter into a seven-character key (62 to the power of 7 is about 3.5 trillion keys). Click events are sent as small compact records. Base 62 is taught in full here.',
         'Home', where(1, 4)),
        ('2.3 Scaling Databases and Distributed Storage',
         touched('2.3.3', '2.3.5', '2.3.10', '2.3.11'),
         f'One primary, a standby and a read replica. Sharding is not needed at this size, and Step 2 shows the math. Unique visitors use HyperLogLog, and click history goes to a columnar store; both are taught in full here. Replication follows {ftl(6)}.',
         'Home', where(2, 4)),
    ]),
    ('Lane 5. Application and machine', [
        ('Science of Backend Language Frameworks',
         touched('1.9.0'),
         'Not chosen by speed. The hot path waits on the cache and the network, not on the language, so any mainstream backend framework works and the team picks the one it knows.',
         'Not needed', 'Reason in the decision column'),
        ('Frontend and Design System Fundamentals',
         touched('1.9.0'),
         'The visible product is one form and a redirect. There is no design system, no client state and no rendering path worth a lesson. FoodTown already teaches the frontend side.',
         'Not needed', 'Reason in the decision column'),
        ('Technology Stack Selection',
         touched('1.9.0', '2.3.1'),
         f'Each part is chosen by its access pattern: a relational primary for unique keys, an in-memory cache for hot reads, a commit log for click events, a columnar store for analytics. Same method as {ftl(1)}.',
         'Delta', where(1, 2, 4)),
        ('Operating Systems and Concurrency Basics',
         touched('1.7.5', '1.7.6'),
         f'The first load test failed at 12,000 reads a second because the cache connection pool held only 2 connections; raising it to 32 fixed it. Pool and thread limits follow {ftl(5)}.',
         'Delta', where(5)),
    ]),
    ('Lane 6. Networking and traffic', [
        ('Networking (DNS, TCP and UDP, TLS, proxies, HTTP/3, real-time)',
         touched('1.0.1', '1.0.2', '1.0.3', '1.0.4', '1.0.5'),
         f'A short domain name is the product, so DNS and TLS are on the critical path and are shared with {ftl(2)}. Real-time networking is not needed, because nothing is pushed to the browser after the redirect.',
         'Delta', where(2, 5)),
        ('2.2 Traffic Ingress, Edge and Load Balancing',
         touched('2.2.3', '2.2.5', '2.2.7', '2.2.8'),
         f'A managed layer 7 load balancer spreads traffic over three zones, with shallow health checks. A token bucket limits creates. Browser caching of a 301 is traded against exact click counts. Layout follows {ftl(5)}; the token bucket is new.',
         'Delta', where(2, 3, 5)),
    ]),
    ('Lane 7. Distributed foundations, caching and messaging', [
        ('2.1 Distributed Systems Foundations',
         touched('2.1.3', '2.1.4', '2.1.5', '2.1.6', '2.1.7'),
         f'Capacity and availability math is done in Step 5. Counts and replica reads accept eventual consistency; key creation does not, because two links must never share a key. Same reasoning as {ftl(6)}.',
         'Delta', where(2, 5)),
        ('2.4 Distributed Caching and Locking',
         touched('2.4.1', '2.4.2', '2.4.3', '2.4.4'),
         f'Cache in front of a read replica, with defences against stampede, penetration and avalanche for hot keys. A distributed lock is not needed, because the unique index decides the winner. Builds on {ftl(4)}.',
         'Delta', where(2, 3)),
        ('2.5 Messaging, Queues and Stream Processing',
         touched('2.5.1', '2.5.3', '2.5.4', '2.5.5'),
         f'A commit log carries click events. Delivery is at least once, and counts are deduplicated. Window counts handle late events. The same ideas as {ftl(7)}, applied to counting instead of orders.',
         'Delta', where(4)),
    ]),
    ('Lane 8. Resilience, observability and operations', [
        ('2.6 Resilience and Fault Tolerance',
         touched('2.6.1', '2.6.2', '2.6.4', '2.6.5', '2.6.6'),
         f'Timeouts, bounded retries and a circuit breaker around the cache, proved by five failure drills. One region only, so multi-region active-active is not needed (the lens for this project). Compare {ftl(12)}.',
         'Delta', where(5)),
        ('2.7 Observability, Deployment and Operations',
         touched('2.7.1', '2.7.4', '2.7.5', '2.7.6'),
         f'RED and USE metrics, an SLO of 99.95 percent against a promise of 99.9 percent, burn-rate alerts, deep and shallow health probes, and a canary release. Follows {ftl(13)}.',
         'Delta', where(5)),
    ]),
    ('Lane 9. Cloud, containers and infrastructure', [
        ('Cloud: Linux, Containers and Cloud Basics',
         touched('1.12.1', '1.12.2', '1.12.3', '1.12.4'),
         f'Cloud lens: a single region with three zones and a managed load balancer. App servers run as containers on plain managed compute. Compare {ftl(8)}.',
         'Delta', where(5)),
        ('Cloud: Cloud Fundamentals, IaC and FinOps',
         touched('1.15.1', '1.15.5', '1.15.8'),
         f'The layout is described as code. Cost is about 5,030 dollars a month, or 0.48 dollars per million redirects, and the levers bring it to about 3,965. Method as in {ftl(14)}.',
         'Delta', where(5)),
        ('Cloud: Containers and Orchestration',
         touched('1.18.1', '1.18.3', '1.18.4'),
         f'Containers and managed orchestration with autoscaling are enough. No service mesh and no custom operators, because there is one service. The full orchestration lesson is {ftl(8)}.',
         'Delta', where(5)),
        ('Cloud: AWS Core Services and provider map',
         touched('1.19.1', '1.19.3', '1.19.9'),
         'The design is provider neutral, and every part has a close equivalent on each large cloud. The provider map from FoodTown applies unchanged, so it is not repeated.',
         'Not needed', 'Reason in the decision column'),
    ]),
    ('Lane 10. Testing and delivery', [
        ('Testing and Load Testing for Backend Systems',
         touched('1.14.4', '1.14.5', '1.14.6'),
         f'Testing lens: a simple load test with a soak run, plus five failure drills and a canary in production. The load test found two real faults. Method as in {ftl(13)}.',
         'Delta', where(5)),
        ('CI/CD, release strategies and environments (shared)',
         touched('1.1.5', '1.15.6', '1.14.8'),
         f'Pipeline stages with quality gates, a canary release, and expand-then-contract schema changes so the database never breaks the running code. Follows {ftl(13)}.',
         'Delta', where(5)),
    ]),
]

n_home = sum(1 for _, rs in LANES for r in rs if r[3] == 'Home')
n_delta = sum(1 for _, rs in LANES for r in rs if r[3] == 'Delta')
n_not = sum(1 for _, rs in LANES for r in rs if r[3] == 'Not needed')
total = n_home + n_delta + n_not
assert total == 28, total

W = [110, 120, 258, 60, 100]


def table(head, rows_, widths):
    h = ''.join(f'<th style="width:{w}pt">{E(x)}</th>' for x, w in zip(head, widths))
    out = [f'<table><tr>{h}</tr>']
    for i, r in enumerate(rows_):
        c = 'a' if i % 2 == 0 else 'b'
        tds = ''.join(f'<td class="{c}" style="width:{w}pt">{x if x.startswith("<") or "<a " in x else E(x)}</td>' for x, w in zip(r, widths))
        out.append(f'<tr>{tds}</tr>')
    out.append('</table><p>&nbsp;</p>')
    return ''.join(out)


def p(t): return f'<p>{t}</p>'
def B(t): return f'<b>{E(t)}</b>'


parts = ['<h1>Project 2 Lane Sheet: TinyLink, a URL Shortener and Paste Service</h1>']
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} <a href="{DOC}{P2[0]}/edit">TinyLink</a> &nbsp;|&nbsp; '
               f'{B("Purpose:")} show, for every Master Outline topic, what TinyLink decided and where the note teaches it'))
parts.append('<h2>Why this sheet exists</h2>')
parts.append(p('Rule A of the Project Plan says a project may be called Written only when its lane sheet is complete. '
               'A lane sheet is a table with one row per outline topic, grouped under ten lane headings. '
               '(That is, it is the proof that this project looked at every topic of the course and either taught it, adapted it, or explained why it is not needed.)'))
parts.append(p(f'{B("Home")} means the topic is taught in full in this project. {B("Delta")} means the topic is taught in the FoodTown note, and this project keeps the same idea with a stated difference. '
               f'{B("Not needed")} means the topic does not apply here, and the reason is written in the decision column. '
               '(By this I mean: Home is a full lesson, Delta is a short adaptation of a lesson you already read, and Not needed is a reasoned skip.)'))
parts.append('<h2>The result in numbers</h2>')
parts.append(table(['Measure', 'Count', 'What it means'], [
    ['Rows on the sheet', str(total), 'One row for each outline topic named in the lane list of the Project Plan.'],
    ['Home', str(n_home), 'Taught in full here: base 62 keys, collision handling, link expiry, HyperLogLog and columnar counting.'],
    ['Delta', str(n_delta), 'Same idea as the FoodTown note, with the difference written in the row.'],
    ['Not needed', str(n_not), 'Skipped on purpose, with a reason in the row.'],
], [200, 60, 388]))
parts.append(p(f'{B("Lenses of this project.")} Cloud lens: a single region with three zones and a managed load balancer. '
               'Testing lens: a simple load test plus five failure drills. '
               f'{B("Mechanisms that only TinyLink teaches:")} key generation and base 62, collision handling, expiry, a token bucket on creates, and counting with HyperLogLog.'))
for title, rows_ in LANES:
    parts.append(f'<h2>{E(title)}</h2>')
    parts.append(table(['Outline topic', 'Topics touched', "This project's decision", 'Type', 'Where'],
                       [list(r) for r in rows_], W))
parts.append('<h2>Limits of this sheet</h2>')
parts.append(p('The decision column states the choice and its reason in one or two lines. The full argument, the numbers and the diagrams are in the step that the Where column names. '
               'Numbers such as costs and latencies are illustrative, as in the steps themselves.'))

CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:14pt;color:#1E293B;font-family:Arial}'
       'table{width:648pt;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}a{color:#1155CC}')
doc = ('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Project 2 Lane Sheet: TinyLink</title><style>' + CSS +
       '</style></head><body>' + ''.join(parts) + '</body></html>')
open(OUT, 'w', encoding='utf-8').write(doc)
print('rows', total, 'home', n_home, 'delta', n_delta, 'not', n_not, 'bytes', len(doc))
