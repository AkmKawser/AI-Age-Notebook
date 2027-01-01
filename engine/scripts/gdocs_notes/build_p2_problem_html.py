"""Builds the HTML of the Case Study 2 problem note (TinyLink, a URL shortener and paste service).

Output: p2_problem.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-bnvmsudhoevn.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p2_problem.html'
d = json.load(open(OUTLINE, encoding='utf-8'))
rows = [e for e in d['content']['tabs'][0]['documentTab']['body']['content'] if 'table' in e][0]['table']['tableRows']


def cell(c):
    return [(pe['textRun']['content'].strip(), pe['textRun']['textStyle'].get('link', {}).get('url', ''))
            for p in c['content'] for pe in p['paragraph']['elements'] if pe['textRun']['content'].strip()]


L = {}
for r in rows[1:]:
    code = ' '.join(t for t, _ in cell(r['tableCells'][0]))
    c2, c3, c4 = cell(r['tableCells'][2]), cell(r['tableCells'][3]), cell(r['tableCells'][4])
    name = ' '.join(t for t, _ in c3) if c3 and c3[0][0] != '\u2014' else ' '.join(t for t, _ in c2)
    url = next((u for _, u in c3 if u), '') or next((u for _, u in c2 if u), '')
    name = re.sub(r'^\d+(\.\d+)*\s+', '', name)
    L[code] = (name, url, ' '.join(t for t, _ in c4))


def link(code, label=None):
    n, u, s = L[code]
    n = label or n
    return f'<a href="{u}">{html.escape(n)}</a>' if u else html.escape(n)


E = html.escape


def table(head, rows_, widths=None):
    h = ''.join(f'<th>{E(x)}</th>' for x in head)
    out = [f'<table><tr>{h}</tr>']
    for i, r in enumerate(rows_):
        c = 'a' if i % 2 == 0 else 'b'
        tds = ''.join(f'<td class="{c}">{x if x.startswith("<") else E(x)}</td>' for x in r)
        out.append(f'<tr>{tds}</tr>')
    out.append('</table><p>&nbsp;</p>')
    return ''.join(out)


def h2(t): return f'<h2>{E(t)}</h2>'
def h3(t): return f'<h3>{E(t)}</h3>'
def p(t): return f'<p>{t}</p>'
def B(t): return f'<b>{E(t)}</b>'


RAW = 'https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/'


def img(name, cap='', read=''):
    extra = (f'<p class="c">{E(cap)}</p><p>{read}</p>' if cap else '')
    return f'<p class="c"><img src="{RAW}alex_xu_diagrams/{name}" width="864"></p>' + extra


def photo(name, cap, width=420):
    return f'<p class="c"><img src="{RAW}photos/{name}" width="{width}"></p><p class="c">{E(cap)}</p>'






parts = []
parts.append('<h1>Case Study 2, Problem Note: TinyLink. A URL Shortener and Paste Service</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} TinyLink, a link shortener &nbsp;|&nbsp; {B("Note:")} Problem note, before Step 1 of 5 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this note uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Fundamentals or High-Level Design). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.1.3', 'Requirements engineering: what TinyLink must do, and how well, before any design.'),
    ('Fundamentals', '1.6', 'System requirements and SLA thinking: turning "fast and reliable" into numbers.'),
    ('Fundamentals', '1.5.3', 'REST API: the three calls of TinyLink and the meaning of their status codes.'),
    ('High-Level Design', '2.3.1', 'Choosing a database: why the first choice is a plain table, and what would change it.'),
    ('High-Level Design', '2.8.1', 'The URL shortener case study (TinyURL, Bitly): the whole problem, and its home project is this one.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('FoodTown, Case Study 1, ended at Step 14 with a complete system: load balancers, replicas, queues, containers, payments, two regions, a pipeline and a cost routine. That story was about a <b>normal product that grows</b>: many different features, many kinds of data, many teams. Case Study 2 is a different kind of problem. TinyLink does almost nothing. It stores a long web address and gives back a short one. Yet the same tiny service, when it is popular, is one of the hardest designs to do well, because of one imbalance: almost every request is a <i>read</i>.'))
parts.append(p(f'{B("Key idea:")} the plan of this series says that a topic is taught <b>in full once</b>, in its home project, and every other project shows only the <b>difference</b>. So this project does not explain load balancers, caches or replicas again. It links to FoodTown and writes only what is new for a link shortener: how to make a short key, how to serve a redirect very fast, how to forget links on time, how to count clicks without slowing the redirect, and how to prove it all with a load test. (That is, if you already read FoodTown, this project is short on purpose.)'))

parts.append(h2('History: why short links exist'))
parts.append(p('Long web addresses are older than the web pages that made them popular. In the early 2000s, addresses created by forums and map services could be hundreds of characters long, and an email program would break them across two lines so that the link stopped working. In 2002 a service called <b>TinyURL</b> offered a simple fix: paste the long address, receive a short one. In 2006 Twitter limited a message to 140 characters, and a long address would eat the whole message, so short links became part of daily life. <b>Bitly</b>, started in 2008, added statistics so that a company could see how many people clicked. A <b>paste service</b> is a close cousin: the same idea, but the stored item is a piece of text (code, a log, a note), and the short key opens it. The first well-known one, Pastebin, appeared in 2002 as well. These dates are from memory and presented as illustrative.'))
parts.append(p(f'{B("Why is it called a URL shortener?")} URL means <i>Uniform Resource Locator</i>, the web address. The service makes that address <i>shorter</i>. The name matches the core concept: it keeps one fact, the mapping from a short key to a long address, and does nothing else. {B("Software or hardware?")} TinyLink is <b>software</b>: a web server and a table in a database. It runs on <b>hardware</b>, ordinary servers and disks. A real-life picture is a wall of numbered mailboxes in an apartment hall: the number on the box is the short key, and what is inside is the real thing. The postman does not need to know who lives where. He only matches a number to a box, quickly, thousands of times a day.'))
parts.append(photo('sbs_p12_mailboxes.jpg', 'Real-life photo: numbered mailboxes in a building hall. The number is the short key, the box holds the real item, and finding a box by its number must be fast. TinyLink does the same with web addresses (photo by Shixart1985, CC BY 2.0, via Wikimedia Commons).', 420))

parts.append(h2('The requirements'))
parts.append(p('A design starts with questions, and the answers are written down as <b>requirements</b> (that is, a list of what the system must do, and how well). We split them in two. <b>Functional</b> requirements are the features. <b>Non-functional</b> requirements are the qualities: speed, safety, size. A requirement is useful only if it can be tested, so each quality gets a number.'))
parts.append(table(['Kind', 'Requirement', 'In plain words'], [
    ['Functional', 'Create a short link for a long URL.', 'The user pastes an address and receives a short one.'],
    ['Functional', 'Follow a short link and be redirected.', 'The visitor opens the short one and lands on the long one.'],
    ['Functional', 'Optional custom alias and optional expiry date.', 'The user may choose the key, and say when the link dies.'],
    ['Functional', 'Delete a link, and count its clicks.', 'The owner can remove it and see how often it was used.'],
    ['Functional', 'Paste service: store text and share it by a short key.', 'Same idea, with a text body instead of a URL.'],
    ['Non-functional', 'A redirect answers in under 100 ms for 99 percent of requests.', 'Speed: nobody waits for a short link.'],
    ['Non-functional', 'Availability of 99.9 percent for redirects.', 'About 43 minutes of downtime a month is allowed.'],
    ['Non-functional', 'Keys are unique, short and hard to guess.', 'No two links share a key, and nobody can walk through all links.'],
    ['Non-functional', 'A created link must not disappear before it expires.', 'Durability: the link works next year.'],
    ['Out of scope here', 'Login and billing, a web dashboard, link preview images.', 'FoodTown Step 3 covers login, and these are not the hard part.'],
]))
parts.append(p('Notice that the redirect has a stronger promise than the create call. If creating a link is slow for a second, a user waits once. If a redirect is slow, <i>every visitor of every link</i> waits. This is the first sign of the imbalance that shapes the whole project.'))

parts.append(h2('The numbers'))
parts.append(p('Before choosing any technology we estimate the load. This is called a <b>back-of-the-envelope</b> estimate, because it is rough arithmetic that fits on the back of an envelope. The goal is not an exact number. The goal is to know the <i>size of the problem</i>: tens, thousands or millions. All figures are illustrative.'))
parts.append(img('p2_02_numbers.png', 'Diagram 1: The estimate chain, from links per month to hardware size.', '<b>How to read Diagram 1:</b> First, the top row is traffic. A hundred million new links a month is about 40 writes a second, and with 100 reads for every write it is about 4,000 reads a second, or 12,000 at the daily peak. Second, the bottom row is storage. Six billion links in five years, at 500 bytes each, is about 3 terabytes, and the hot part that a cache must hold is about 33 gigabytes. Third, the two bars at the bottom say what the numbers mean: reads are the challenge, storage is not.'))
parts.append(table(['Question', 'Working', 'Answer'], [
    ['Writes per second', '100 million per month divided by about 2.6 million seconds in a month', 'About 40 a second'],
    ['Reads per second', '100 reads for each write, so 40 times 100', 'About 4,000 a second (3,800 exactly)'],
    ['Peak reads', 'Peak is about 3 times the average', 'About 12,000 a second'],
    ['Links in five years', '100 million times 12 months times 5 years', '6 billion links'],
    ['Storage', '6 billion times 500 bytes (key, long URL, dates, owner)', 'About 3 terabytes'],
    ['Key length', 'Base 62 (letters and digits): 62 to the power 6 is about 57 billion, to the power 7 is about 3.5 trillion', '7 characters is enough, with room to spare'],
    ['Hot set for a cache', '3,800 reads a second times 86,400 seconds is 328 million reads a day. If 20 percent of the records give most of the reads: 66 million times 500 bytes', 'About 33 gigabytes'],
    ['Outgoing bandwidth', '4,000 redirects a second times about 500 bytes', 'About 2 megabytes a second, tiny'],
]))
parts.append(p('Three decisions already fall out of this table. <b>Keys</b> need seven characters. <b>Storage</b> is small enough for one database with a replica, so sharding can wait. <b>Reads</b> are 100 times more frequent than writes, so a cache in front of the database is not an extra but the main part of the design. The 12,000 reads a second is also a good number to hold on to for the load test in Step 5.'))

parts.append(h2('The API'))
parts.append(p('TinyLink is a small web service, and a <b>REST API</b> (that is, a set of web addresses and verbs that a program can call) is enough. Three calls cover the functional requirements. The status codes carry meaning, and they matter more here than in most services, so they are listed below.'))
parts.append(table(['Call', 'What it does', 'Success answer', 'Typical errors'], [
    ['POST /links  { "url": "...", "alias": "optional", "expiresAt": "optional" }', 'Creates a link.', '201 Created, with the short URL.', '400 invalid URL, 409 alias already taken, 429 too many requests'],
    ['GET /{key}', 'Redirects to the long URL.', '302 Found, with the Location header set to the long URL (301 is discussed in Step 2).', '404 unknown key, 410 Gone for an expired or deleted link'],
    ['DELETE /links/{key}', 'Deletes a link (owner only).', '204 No Content.', '403 not the owner, 404 unknown key'],
    ['GET /links/{key}/stats', 'Returns the click count.', '200 OK with numbers.', '403 not the owner, 404 unknown key'],
]))

parts.append(h2('The first design'))
parts.append(p('The simplest working TinyLink has one server and one table, exactly like FoodTown Step 1. This is on purpose: we start simple and let the numbers force every change.'))
parts.append(img('p2_01_flow.png', 'Diagram 2: The two paths of TinyLink, create and follow.', '<b>How to read Diagram 2:</b> First, the blue path is <b>create</b>: the visitor sends a long URL, the server stores it with a new key, and the key comes back. Second, the green path is <b>follow</b>: the visitor opens the short key, the server looks up the long URL, and answers with a redirect. Third, the yellow bar is the key fact: the green path is used about a hundred times more than the blue one.'))
parts.append(table(['Column', 'Type', 'Meaning'], [
    ['key', 'text, 7 characters, primary key', 'The short key such as aZ3k9Q1. The lookup is always by this column, so it needs an index (that is the primary key).'],
    ['long_url', 'text, up to 2,048 characters', 'The target address.'],
    ['owner_id', 'number, optional', 'Who created the link, for deletion and statistics.'],
    ['created_at, expires_at', 'timestamps', 'When it was made and when it dies (empty means never).'],
    ['click_count', 'number', 'How often it was used (this column becomes a problem in Step 4).'],
]))
parts.append(p(f'{B("Why a plain table first?")} The data is one record per link, always looked up by one key, never joined to anything. This is the simplest case of the <b>key-value</b> access pattern, and any database can serve it. A relational database such as PostgreSQL is a safe start, with a primary key index, backups and a replica. A key-value store such as DynamoDB would also work and is a good answer when the interviewer asks about scale. The point of the first design is not the product name. It is to see <i>why</i> the product may need to change: at 12,000 reads a second the table is read very often and rarely written, which is the perfect case for a cache and for read replicas, both explained in FoodTown Steps 4 and 6.'))

parts.append(h2('What the first design does not solve'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Step'], [
    ['Two links get the same key', 'Keys are made without a plan, so they can collide.', 'A key generator with a clear rule (counter, hash or random with check).', 'Step 1'],
    ['A popular link slows the database', 'Every redirect is a database read.', 'A cache in front, read replicas, and a choice of redirect code.', 'Step 2'],
    ['Old links pile up, and spam links appear', 'Nothing removes expired or abusive links.', 'Expiry, a cleanup job, rate limits and abuse checks.', 'Step 3'],
    ['The click counter slows everything down', 'Each redirect writes to the same row.', 'Count in a queue or a stream, add up later.', 'Step 4'],
    ['We cannot say whether it holds 12,000 a second', 'Nobody has measured it.', 'A load test, a pipeline and a cost check.', 'Step 5'],
]))

parts.append(h2('The roadmap of Case Study 2'))
parts.append(img('p2_03_roadmap.png', 'Diagram 3: The five steps of Case Study 2.', '<b>How to read Diagram 3:</b> First, each box is one step and carries one new question. Second, the arrows show the order: the key comes first because every other part depends on it. Third, the two bars at the bottom repeat the rule of the series: what FoodTown already taught is only linked, and what is new here is written in full.'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'This note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The key', 'Key generation, base 62, collisions, unique ID generators (home of 8.2 in its simple form)', 'Planned'],
    ['2', 'The read path', 'Cache, read replicas, 301 against 302, hot keys, cache stampede', 'Planned'],
    ['3', 'Time and abuse', 'Expiry, soft and hard delete, cleanup jobs, rate limiting, spam and malware checks', 'Planned'],
    ['4', 'Counting clicks', 'Write contention, asynchronous counting, analytics pipeline', 'Planned'],
    ['5', 'Ship and prove', 'Load test for the 12,000 reads a second, deployment, cost, final review and lane sheet', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. TinyLink gets 50 million new links a month and a read-to-write ratio of 200 to 1. Repeat the estimate: writes a second, reads a second, five-year storage. Which number changes the design most?<br>2. Why does the redirect need a stronger speed promise than the create call, even though both are single requests?<br>3. Seven base 62 characters give about 3.5 trillion keys, but we need only 6 billion. Is a shorter key such as six characters enough? What is the cost of choosing the shorter one?<br>4. A friend says "use NoSQL, it scales". Using only the numbers in this note, argue for and against a plain relational table as the first design.'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 2 Problem Note</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
