"""Builds the HTML of the Case Study 2 problem note (TinyLink, a URL shortener and paste service).

Output: p3_step2.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_step2.html'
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
parts.append('<h1>Case Study 3, Step 2: The Push Model. Fan-Out on Write, the Timeline Cache, Workers and Queues</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Step:")} 2 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.8.4', 'The news feed case study: the push model is the second of its two basic designs, and its home is this project.'),
    ('High-Level Design', '2.4.1', 'Multi-tier caching: the timeline cache is a cache that is written to by workers and read by the feed service.'),
    ('High-Level Design', '2.4.4', 'Cache invalidation and keeping data fresh: the timeline is kept fresh by pushing into it, not by expiring it.'),
    ('High-Level Design', '2.5.1', 'Task queues against commit logs: the fan-out queue that carries one job per post.'),
    ('High-Level Design', '2.5.3', 'Delivery guarantees: why a fan-out job may run twice and why that must be safe.'),
    ('High-Level Design', '2.5.4', 'Backpressure and queue-based load leveling: how a queue absorbs the burst of a busy hour.'),
    ('High-Level Design', '2.3.5', 'Partitioning and sharding: the timeline cache is split across nodes by reader id.'),
    ('High-Level Design', '2.1.4', 'Back-of-the-envelope capacity math: 11,600 inserts a second and 64 GB of cache.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('Step 1 built the pull feed and found its wall: every feed open gathers the posts of about 200 authors, so 3,500 opens a second at peak need 700,000 author lookups a second, and tail latency spoils the p99. Every cheap trick (indexes, caches, a 48-hour window, hedged requests) reduced the cost of one lookup, and none reduced the <i>number</i> of lookups. This step removes the number itself. The idea is to <b>turn the design around</b>: do the gathering one time, when the post is written, and keep a ready-made feed for every reader. (That is, we move work from the frequent operation, the read, to the rare operation, the write.)'))
parts.append(p(f'{B("Key idea:")} in the push model the <b>write is expensive and the read is cheap</b>. When Ana posts, the system adds the post id to the feed list of each of her followers. When a follower opens the feed, the system reads one short list. The write does about 200 small inserts, but there are only 58 posts a second, while the read happens 3,500 times a second at peak and now costs one lookup instead of 200.'))

parts.append(h2('What breaks in the design after Step 1'))
parts.append(table(['Symptom in Step 1', 'Why it happened', 'What this step does', 'Section below'], [
    ['700,000 lookups a second at peak', 'Each open gathers 200 authors.', 'Each open reads one ready list: 3,500 reads a second.', 'The push model'],
    ['p99 of 310 ms at 200 follows', 'The feed waits for the slowest of 200 lookups.', 'One lookup has no amplification of the tail.', 'The read path'],
    ['The same merge repeated by every reader of a post', 'Two readers who follow Ana both merge Ana\'s posts.', 'The post is placed into each list once.', 'Fan-out workers'],
    ['A busy hour could overload the database', 'Work arrived at the pace of readers.', 'A queue spreads the write work over time.', 'Queues and backpressure'],
]))

parts.append(h2('History: from the mailbox to the inbox'))
parts.append(p('Push is the oldest way to deliver information: the letter is carried to your door. Electronic mail copied it: a mail server <i>delivers</i> each message into your inbox at the moment it is sent, so that reading is only a matter of opening the box. Mailing lists and Usenet did the same for groups. When social sites outgrew the pull query, engineers looked at how mail worked and gave every user an <b>inbox of their own</b> for the feed. Large social products around 2010 to 2013 are widely described as having moved their home timelines to this fan-out on write design, with the timelines held in memory in a cache. The dates and the product details are from memory and are presented as illustrative, so check them before quoting.'))
parts.append(p(f'{B("Why is it called push?")} The author\'s side pushes the item toward each reader before they ask, as a courier pushes a letter through a door. The name matches the core concept: the work starts at the writer. {B("Why is it called fan-out on write?")} One write fans out into many writes (one per follower), and it happens at write time. {B("Software or hardware?")} The push feed is <b>software</b>: a post service, a queue and workers. It runs on <b>hardware</b>: the memory of the cache nodes that hold the timelines, and the CPUs of the worker servers that do the inserting. A real-life picture is the mail carrier. The letters are sorted and delivered to each door in advance, so when you come home you only open your box.'))
parts.append(photo('sbs_p3_3_mail_carrier.jpg', 'Real-life photo: a mail carrier delivering letters to each door. That is the push model: the work is done in advance, so the reader only opens the box (photo by Michael Coghlan, CC BY-SA 2.0, via Wikimedia Commons).', 230))

parts.append(h2('The push feed, step by step'))
parts.append(img('p3s2_01_push.png', 'Diagram 1: Fan-out on write, from the author to the timelines.', '<b>How to read Diagram 1:</b> First, the author posts and the post service saves the post once in the posts table (blue arrows). Second, it also puts one job on the fan-out queue (purple arrow down). Third, the fan-out workers take the job, read the author\'s followers and add the post id to the timeline of each of them (purple arrows). Fourth, when Cai opens the feed, the feed service reads only Cai\'s own timeline (green arrow), so there is no gathering and no merge at read time.'))
parts.append(table(['Step', 'What happens', 'Software or hardware', 'Cost'], [
    ['1. Save', 'The post service stores the post and returns "posted" to the author.', 'One insert on the posts table (database server disk)', '1 insert, a few milliseconds'],
    ['2. Enqueue', 'It puts one small job (post id, author id) on the queue.', 'A queue service (memory plus disk log)', '1 message'],
    ['3. Look up followers', 'A worker reads the author\'s follower ids, a chunk of 1,000 at a time.', 'The follows table, read by author (the reverse index of Step 4)', '1 query per 1,000 followers'],
    ['4. Insert into timelines', 'For each follower the worker adds the post id to the front of that follower\'s list and trims the list to 800 ids.', 'Cache nodes in memory, written in batches', '200 inserts for an average author'],
    ['5. Read', 'The reader opens the feed: the feed service reads the first 20 ids and fetches those 20 posts.', 'One cache read plus one batched read of 20 posts', '2 reads, not 200'],
]))
parts.append(p('Two points need care. First, the author gets the answer "posted" after step 1 and does not wait for steps 2 to 4. The fan-out is <b>asynchronous</b> (that is, it happens a moment later, in the background). The price is a short delay before followers see the post, and the freshness promise in the problem note (under 10 seconds at p99) is the budget for that delay. Second, only the <i>ids</i> go into the timelines. The post itself is stored once, so that an edit or a delete touches one row.'))

parts.append(h2('The timeline cache'))
parts.append(img('p3s2_02_cache.png', 'Diagram 2: One timeline per reader, holding ids only.', '<b>How to read Diagram 2:</b> First, the green box on the left is the timeline of one reader: a list of post ids, newest first, at most 800 of them. Second, the feed service reads the first ids from it (left arrow) and fetches the full posts by id from the posts table or its cache (right arrow). Third, the blue box shows the result: 20 full posts for the reader. The yellow bar gives the size: 800 ids of 8 bytes each is 6.4 KB per reader.'))
parts.append(table(['Choice', 'Option', 'Good', 'Bad', 'Pick for ChirpLine'], [
    ['Data structure', 'A list (add at front, trim the end)', 'Simplest; newest first for free; one command to add and trim.', 'Cannot re-order by score.', 'Yes for the chronological feed (ranking comes in Step 5)'],
    ['Data structure', 'A sorted set keyed by time or score', 'Can re-rank; can cut by score range.', 'About two to three times the memory of a list.', 'Consider in Step 5'],
    ['Where it lives', 'In memory on cache nodes (Redis-like)', 'Microsecond reads and writes.', 'Cost per GB is high; data can be lost if a node dies.', 'Yes, because it can be rebuilt from the posts table'],
    ['Where it lives', 'In the database as a table (reader, post)', 'Durable; simple to explain.', '11,600 extra writes a second on the main database.', 'No at this scale'],
    ['How long a list is', '800 ids', 'Pages deep enough for normal readers; small.', 'A reader who scrolls past 800 falls back to the pull query.', 'Yes'],
    ['Who gets a list', 'Only active readers (opened the app in the last 14 days)', 'Skips writes for about two thirds of the follow edges in many products (illustrative).', 'A returning user needs a rebuild on first open.', 'Yes'],
]))
parts.append(p('Notice the last two rows. The timeline is a <b>cache</b>, not the source of truth: the posts table and the follow graph hold the truth, and a timeline can always be rebuilt by running the Step 1 pull query once. This is why a lost cache node is an annoyance and not a disaster, and why it is safe to keep lists only for active readers. The rebuild is also the way a long-away user gets a list again.'))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Size of one timeline', '800 ids times 8 bytes', '6.4 KB'],
    ['All active timelines', '10 million readers times 6.4 KB', 'About 64 GB'],
    ['With list overhead and 2 copies', '64 GB times 2 times about 1.5', 'About 200 GB, so about 8 nodes of 32 GB'],
    ['Timeline inserts at average load', '58 posts a second times 200 followers', '11,600 a second'],
    ['Timeline inserts at peak (3 times)', '11,600 times 3', 'About 35,000 a second'],
    ['Feed reads at peak', '3,500 opens a second', '3,500 list reads and 70,000 post reads (batched, mostly cached)'],
]))

parts.append(h2('Fan-out workers and the queue'))
parts.append(p('The workers are ordinary servers that take jobs from the queue. Their design decides whether the system stays healthy in a busy hour, so each choice is shown below with its reason.'))
parts.append(table(['Design choice', 'What we do', 'Why'], [
    ['One job per post', 'The queue message holds only the post id and the author id.', 'Small messages; the worker reads the follower list itself.'],
    ['Chunking', 'A worker takes the follower list 1,000 at a time and makes one batched write per chunk.', 'One write of 1,000 ids is far cheaper than 1,000 writes; also, a failure repeats one chunk only.'],
    ['Splitting big jobs', 'An author with more than 10,000 followers is split into one job per chunk.', 'No single worker is stuck for minutes on one author.'],
    ['Idempotent inserts', 'Adding the same post id twice to a timeline leaves one copy.', 'Delivery is "at least once" (a job can run twice after a crash), so the insert must be safe to repeat.'],
    ['Partition by reader', 'The timeline cache is sharded by reader id; a batch is grouped by shard.', 'Each worker sends one request per shard, not one per reader.'],
    ['Scale by queue depth', 'Add workers when the queue grows older than a few seconds.', 'Keeps the freshness promise under load.'],
]))
parts.append(table(['Load', 'Queue behaviour', 'Freshness for followers', 'What we do'], [
    ['Average (58 posts a second)', 'Queue is nearly empty.', 'Under 1 second', 'Nothing.'],
    ['Peak (170 posts a second)', 'Short queue for a few seconds.', 'Under 3 seconds', 'Autoscale workers on queue age.'],
    ['A sudden event (everyone posts at once)', 'Queue grows for minutes.', 'Delay grows; stays correct', 'Let the queue absorb it; alarm on age above 10 seconds.'],
    ['A celebrity post (20 million followers)', 'One author becomes 20,000 chunk jobs.', 'Minutes for the last followers', 'This is the celebrity problem of Step 3.'],
]))
parts.append(p('The queue is what turns a <b>burst</b> into a smooth line. Without it, the post service would have to do 200 inserts while the author waits, and a spike of posts would be a spike of load on the cache. With it, the spike waits in line and the workers keep a steady speed. This is called <b>queue-based load leveling</b> (that is, a buffer that evens out the arrival of work).'))

parts.append(h2('The read path'))
parts.append(table(['Step', 'Pull model (Step 1)', 'Push model (this step)'], [
    ['Find who to read', '1 query for 200 follow ids', 'Not needed'],
    ['Read the posts', '200 lookups, then merge', '1 read of the reader\'s own list (20 ids)'],
    ['Fetch the post bodies', 'Part of the 200 lookups', '1 batched read of 20 posts (by id, mostly cached)'],
    ['Tail latency', 'Slowest of 200 decides', 'Slowest of 2 decides'],
    ['p99 in an illustrative test', '310 ms at 200 follows', 'About 25 ms for any number of follows'],
    ['Work per open', 'Grows with follows', 'Constant'],
]))
parts.append(p('The last row is the real gain. A reader who follows 1,000 people now costs the same to serve as one who follows 10, because the work of gathering moved to the writers. The numbers in the p99 row are from an illustrative test on a warm cache and show the shape of the result and not a benchmark of any product.'))

parts.append(h2('The trade'))
parts.append(img('p3s2_03_trade.png', 'Diagram 3: What push removes and what it adds.', '<b>How to read Diagram 3:</b> First, the two left bars compare lookups per feed open: pull needs 200 (red) and push needs 1 (green). Second, the two right bars compare inserts per post: pull needs 1 (green) and push needs 200 (red). Third, since there are about 20 feed opens for each post, moving the 200 from the read side to the write side is a large net win: 700,000 lookups a second become 3,500 list reads, and 11,600 inserts a second appear.'))
parts.append(table(['Quantity', 'Pull (Step 1)', 'Push (Step 2)', 'Winner'], [
    ['Work per feed open', '200 lookups and a merge', '1 list read', 'Push'],
    ['Work per post', '1 insert', '1 insert plus 200 timeline inserts', 'Pull'],
    ['System work per second at peak', '700,000 lookups', '3,500 reads plus 35,000 inserts', 'Push, by about 18 times'],
    ['Freshness', 'Exact, immediate', 'Seconds late (queue delay)', 'Pull'],
    ['Memory needed', 'About 800 MB of author cache', 'About 200 GB of timeline cache', 'Pull'],
    ['Idle readers', 'Cost nothing', 'Cost writes unless skipped (active-only lists)', 'Pull'],
    ['A celebrity with 20 million followers', 'One row, read on demand', '20 million inserts for one post', 'Pull'],
    ['Edits and deletes', 'One row', 'One row, plus lists that hold the id', 'Pull'],
]))

parts.append(h2('What push breaks'))
parts.append(p('Push solves the read wall by creating five new problems. Each is a real topic, and each gets its own step later. They are listed now so that the next steps do not look like a surprise.'))
parts.append(table(['New problem', 'Example', 'Step that handles it'], [
    ['A very popular author makes a huge write', 'A post by an account with 20 million followers means 20 million inserts.', 'Step 3: hybrid feed'],
    ['New follows and unfollows leave the list wrong', 'You follow Dee today, but Dee\'s old posts are not in your list.', 'Step 4 (graph) and Step 7 (repair)'],
    ['Deleted posts remain in the lists', 'Ana deletes a post, but 200 timelines still hold its id.', 'Step 7: skip missing ids on read, then clean up'],
    ['The fan-out falls behind', 'A worker outage makes followers see posts minutes late.', 'Step 7: lag alarms, retries, backpressure'],
    ['The feed order is only by time', 'No ranking, because a list holds only ids in arrival order.', 'Step 5'],
]))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Item', 'State after Step 2', 'Where it is handled'], [
    ['Read cost and tail latency', 'Fixed: constant, about 25 ms p99.', 'Step 2'],
    ['700,000 lookups a second', 'Fixed: 3,500 list reads.', 'Step 2'],
    ['Celebrity posts', 'Not fixed: 20 million inserts for one post.', 'Step 3'],
    ['Follow graph at scale', 'Used (the follower list), not designed.', 'Step 4'],
    ['Ranking, pages', 'Not touched.', 'Step 5'],
    ['Media, notifications', 'Not touched.', 'Step 6'],
    ['Lag, deletes, retries', 'Named, not solved.', 'Step 7'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Timeline cache', 'About 8 nodes of 32 GB', 'Replicated; rebuildable from the posts table.'],
    ['Fan-out workers', '10 at average, 30 at peak', 'Autoscaled on queue age.'],
    ['Queue', '1 small cluster', 'About 35,000 small writes a second at peak.'],
    ['Feed service', '5 to 8 servers', 'No merge work any more, so far fewer than the 10 to 20 of Step 1.'],
    ['Monthly cost at 10 million users', 'Roughly 35,000 dollars', 'An illustrative figure, compared with Step 1 (60,000 dollars) in Step 8.'],
    ['Limit that no tuning removes', 'Cost per post grows with the follower count', 'The reason for the next step.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. An author has 300 followers and posts 12 times a day. How many timeline inserts does the author cause in a day? How many feed opens, at 10 opens per reader per day, read those timelines?<br>2. The post service returns "posted" before the fan-out has finished. Name one benefit and one cost of that choice.<br>3. A worker crashes after inserting into 600 of 1,000 timelines of a chunk, and the job runs again. What must be true so that nothing is shown twice?<br>4. Why is it safe to lose a timeline cache node, and what does the system do the next time one of its readers opens the feed?'))

parts.append(h2('Case Study 3 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge, tail latency, the wall', 'Written'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Written'],
    ['3', 'The celebrity problem', 'Hybrid feed, follower threshold, merge at read time', 'Planned'],
    ['4', 'The follow graph', 'Edge storage in both directions, sharding posts and edges, hot users', 'Planned'],
    ['5', 'Ranking and pages', 'Chronological against ranked, scores, cursor pagination', 'Planned'],
    ['6', 'Media and notifications', 'Upload path, object storage, CDN, thumbnails, push notifications', 'Planned'],
    ['7', 'When it fails', 'Fan-out lag, retries, idempotence, deletes and unfollows, backpressure', 'Planned'],
    ['8', 'Ship and prove', 'Skewed load test, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Step 2</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
