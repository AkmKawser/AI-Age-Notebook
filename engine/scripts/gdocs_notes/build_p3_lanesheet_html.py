"""Builds the HTML of the Case Study 3 (ChirpLine) lane sheet.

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
         f'Trunk-based work, a staged pipeline, canary at 1, 10, 50 and 100 percent, and on-call driven by burn-rate alerts. Same method as {tll(5)}; the new part is a rule that a rollback must never need a data change.',
         'Delta', where(8)),
        ('System Requirements and SLA Thinking',
         touched('2.1.3', '2.1.4', '2.1.5', '2.7.4'),
         f'Numbers first: feed open p99 under 300 ms, freshness p99 under 10 s, 99.9 percent availability, 58 posts and 1,200 feed opens a second. The load test in Step 8 checks each one. Same method as {tll(1)}.',
         'Delta', where(0, 8)),
        ('Software Architecture and Modeling',
         touched('1.2.1', '1.2.2', '1.2.3'),
         f'A post service, a feed service, a ranker and a push queue, split because their load and failure shapes differ (writes, reads, scoring, delivery). Compare {ftl(8)}, which split by business domain.',
         'Delta', where(1, 2, 8)),
        ('Software Principles',
         touched('1.3.1', '1.3.2'),
         f'Separation of concerns: posting never waits for fan-out, and a feed open never waits for the ranker (a 60 ms timeout with a newest-first fallback). Same principle as {tll(2)}.',
         'Delta', where(2, 5)),
    ]),
    ('Lane 2. API and communication', [
        ('API Overview and Communication Patterns',
         touched('1.5.1', '1.5.3', '1.5b.1', '1.5b.2'),
         'Cursor pagination is taught in full here: why offset paging breaks on a moving feed, how an opaque cursor works, and how ranked pages stay stable. Post, follow and open-feed calls round out the API.',
         'Home', where(0, 5)),
    ]),
    ('Lane 3. Security and identity', [
        ('Security and IAM',
         touched('1.4'),
         f'Private accounts, blocks, mutes and hard delete: a deleted post or a new block must vanish from every feed within 1 second. Lighter on payments than {ftl(3)}, heavier on who may see what.',
         'Delta', where(7)),
        ('Security entries inside other topics (TLS, API security, cloud IAM and secrets, DDoS and WAF, DevSecOps, fuzz testing)',
         touched('1.0.3', '1.5.6', '1.15.3', '2.2.8', '1.1.7', '1.14.7'),
         f'Signed upload links limit what a client may write, rate limits cap posts and follows per account, and WAF rules sit in front of the gateway. Hardening follows {tll(3)}.',
         'Delta', where(6, 8)),
    ]),
    ('Lane 4. Data and storage', [
        ('Data Flow and Storage Mental Model',
         touched('1.0a'),
         f'Posts are written once and read many times, so the store is shaped for reads: a timeline cache of 800 ids per reader, with the posts themselves stored once. Same mental model as {tll(1)}.',
         'Delta', where(2, 3)),
        ('Single-Node Database Fundamentals',
         touched('1.8.1'),
         f'Posts keyed by author and time so one author\'s recent posts are one range read. Indexes themselves follow {ftl(4)}.',
         'Delta', where(1, 4)),
        ('Data Serialization, Encoding and Compression',
         touched('1.0b'),
         f'Timeline entries are 8-byte ids, and a cursor is a small opaque token that carries a score and a post id. Same compact-record idea as {tll(4)}.',
         'Delta', where(3, 5)),
        ('2.3 Scaling Databases and Distributed Storage',
         touched('2.3.3', '2.3.5', '2.3.10', '2.3.11'),
         'Taught in full here: two sharded tables for the follow graph (who follows me, whom I follow), 256 virtual shards, hot-user handling, and sharding posts by author. Schema changes use expand then contract.',
         'Home', where(2, 4, 8)),
    ]),
    ('Lane 5. Application and machine', [
        ('Science of Backend Language Frameworks',
         touched('1.9.0'),
         'Not chosen by speed. The hot paths wait on the cache and the network, not on the language, so the team picks a mainstream framework it knows.',
         'Not needed', 'Reason in the decision column'),
        ('Frontend and Design System Fundamentals',
         touched('1.9.0'),
         'The client is a scrolling list that asks for the next page by cursor. There is no design system or rendering lesson worth adding; FoodTown already covers the frontend side.',
         'Not needed', 'Reason in the decision column'),
        ('Technology Stack Selection',
         touched('1.9.0', '2.3.1'),
         f'Each part by access pattern: a sharded store for posts and edges, an in-memory cache for timelines, a queue for fan-out, object storage and a CDN for media. Same method as {tll(1)}.',
         'Delta', where(1, 2, 6)),
        ('Operating Systems and Concurrency Basics',
         touched('1.7.5', '1.7.6'),
         f'The skewed load test found an exhausted connection pool to the post store (50 raised to 200, with a bulkhead per dependency). Pool limits follow {tll(5)}.',
         'Delta', where(7, 8)),
    ]),
    ('Lane 6. Networking and traffic', [
        ('Networking (DNS, TCP and UDP, TLS, proxies, HTTP/3, real-time)',
         touched('1.0.1', '1.0.2', '1.0.3', '1.0.4', '1.0.5'),
         f'Phones talk to a gateway over TLS, and pushes use the phone makers\' own channels. DNS and TLS work as in {tll(2)}. Real-time sockets are not used, because the feed refreshes on open or pull.',
         'Delta', where(6)),
        ('2.2 Traffic Ingress, Edge and Load Balancing',
         touched('2.2.3', '2.2.5', '2.2.7', '2.2.8'),
         'The CDN is taught in full here: immutable media files, three image sizes, cache keys and signed links. Layer 7 load balancing and rate limits follow earlier projects.',
         'Home', where(6, 8)),
    ]),
    ('Lane 7. Distributed foundations, caching and messaging', [
        ('2.1 Distributed Systems Foundations',
         touched('2.1.3', '2.1.4', '2.1.5', '2.1.6', '2.1.7'),
         f'Capacity math in the problem note and Step 8. A feed may be a few seconds stale, but a post must never be lost. Same reasoning as {tll(2)}.',
         'Delta', where(0, 2, 8)),
        ('2.4 Distributed Caching and Locking',
         touched('2.4.1', '2.4.2', '2.4.3', '2.4.4'),
         'Taught in full here: the timeline cache as the main read path, rebuild on loss with a cap per shard, hot post lists, single-flight reads and pre-warming for celebrity posts.',
         'Home', where(2, 3, 7, 8)),
        ('2.5 Messaging, Queues and Stream Processing',
         touched('2.5.1', '2.5.3', '2.5.4', '2.5.5'),
         'Taught in full here: a fan-out queue with an outbox, idempotent inserts, retries with full jitter, a retry budget, a dead-letter queue, and backpressure with two lanes (live and backfill).',
         'Home', where(2, 4, 7)),
    ]),
    ('Lane 8. Resilience, observability and operations', [
        ('2.6 Resilience and Fault Tolerance',
         touched('2.6.1', '2.6.2', '2.6.4', '2.6.5', '2.6.6'),
         f'Timeouts, bounded retries, a circuit breaker and graceful degradation (pull on open when a cache shard is gone), proved by a shard-kill phase in the load test. One region only; multi-region is left to {ftl(12)}.',
         'Delta', where(7, 8)),
        ('2.7 Observability, Deployment and Operations',
         touched('2.7.1', '2.7.4', '2.7.5', '2.7.6'),
         'Fan-out lag and freshness are the two reader-facing metrics, with burn-rate alerts on the error budget. Autoscaling uses queue lag for workers, not CPU. Canary and deep and shallow probes as in Step 8.',
         'Delta', where(7, 8)),
    ]),
    ('Lane 9. Cloud, containers and infrastructure', [
        ('Cloud: Linux, Containers and Cloud Basics',
         touched('1.12.1', '1.12.2', '1.12.3', '1.12.4'),
         f'Cloud lens: managed services on AWS, one region with three zones. App servers run as containers. Compare {tll(5)}.',
         'Delta', where(8)),
        ('Cloud: Cloud Fundamentals, IaC and FinOps',
         touched('1.15.1', '1.15.5', '1.15.8'),
         f'The layout is code. Cost is about 70,000 dollars a month, or 0.7 cent per active user, and a saving menu brings it to about 56,500. Method as in {ftl(14)}.',
         'Delta', where(8)),
        ('Cloud: Containers and Orchestration',
         touched('1.18.1', '1.18.3', '1.18.4'),
         f'Managed orchestration with autoscaling on latency and queue lag is enough. The full lesson is {ftl(8)}.',
         'Delta', where(8)),
        ('Cloud: AWS Core Services and provider map',
         touched('1.19.1', '1.19.3', '1.19.9'),
         'The design is provider neutral and the provider map from FoodTown applies unchanged, so it is not repeated.',
         'Not needed', 'Reason in the decision column'),
    ]),
    ('Lane 10. Testing and delivery', [
        ('Testing and Load Testing for Backend Systems',
         touched('1.14.4', '1.14.5', '1.14.6'),
         f'Testing lens: a skewed load test in five phases (warm up, steady, peak, celebrity burst, kill a shard), probes for freshness and deletes, and game days. The first run failed on purpose. Method as in {tll(5)}, with skew added.',
         'Delta', where(7, 8)),
        ('CI/CD, release strategies and environments (shared)',
         touched('1.1.5', '1.15.6', '1.14.8'),
         f'Pipeline gates, a canary compared against the old build, feature flags for the ranker, and two-step migrations. Follows {tll(5)}.',
         'Delta', where(5, 8)),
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


parts = ['<h1>Case Study 3 Lane Sheet: ChirpLine, a Social Feed</h1>']
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} <a href="{DOC}{P3[0]}/edit">ChirpLine</a> &nbsp;|&nbsp; '
               f'{B("Purpose:")} show, for every Master Outline topic, what ChirpLine decided and where the note teaches it'))
parts.append('<h2>Why this sheet exists</h2>')
parts.append(p('Rule A of the Project Plan says a project may be called Written only when its lane sheet is complete. '
               'A lane sheet is a table with one row per outline topic, grouped under ten lane headings. '
               '(That is, it is the proof that this project looked at every topic of the course and either taught it, adapted it, or explained why it is not needed.)'))
parts.append(p(f'{B("Home")} means the topic is taught in full in this project. {B("Delta")} means the topic is taught in the FoodTown or TinyLink note, and this project keeps the same idea with a stated difference. '
               f'{B("Not needed")} means the topic does not apply here, and the reason is written in the decision column. '
               '(By this I mean: Home is a full lesson, Delta is a short adaptation of a lesson you already read, and Not needed is a reasoned skip.)'))
parts.append('<h2>The result in numbers</h2>')
parts.append(table(['Measure', 'Count', 'What it means'], [
    ['Rows on the sheet', str(total), 'One row for each outline topic named in the lane list of the Project Plan.'],
    ['Home', str(n_home), 'Taught in full here: cursor pagination, sharded follow graph, CDN and media, timeline caching, queues and backpressure.'],
    ['Delta', str(n_delta), 'Same idea as the FoodTown or TinyLink note, with the difference written in the row.'],
    ['Not needed', str(n_not), 'Skipped on purpose, with a reason in the row.'],
], [200, 60, 388]))
parts.append(p(f'{B("Lenses of this project.")} Cloud lens: managed AWS services, one region with three zones, autoscaling on latency and queue lag. '
               'Testing lens: a skewed load test with a shard kill, plus game days. '
               f'{B("Mechanisms that only ChirpLine teaches:")} fan-out on write and read, the celebrity hybrid, the timeline cache, the follow graph, cursor pagination and the CDN.'))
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
doc = ('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Lane Sheet: ChirpLine</title><style>' + CSS +
       '</style></head><body>' + ''.join(parts) + '</body></html>')
open(OUT, 'w', encoding='utf-8').write(doc)
print('rows', total, 'home', n_home, 'delta', n_delta, 'not', n_not, 'bytes', len(doc))
