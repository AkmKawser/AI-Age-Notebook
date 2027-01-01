"""Builds the HTML of Case Study 3, Step 3 (the celebrity problem).

Output: p3_step3.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_step3.html'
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
parts.append('<h1>Case Study 3, Step 3: The Celebrity Problem. The Hybrid Feed, the Follower Threshold and Merge at Read Time</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Step:")} 3 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.8.4', 'The news feed case study: the hybrid design is the answer that real feeds are widely described as using.'),
    ('High-Level Design', '2.3.5', 'Partitioning and hot keys: a celebrity is a hot key, one name that draws far more traffic than any other.'),
    ('High-Level Design', '2.4.1', 'Multi-tier caching: the celebrity posts are served from a local cache in front of a shared cache.'),
    ('High-Level Design', '2.4.2', 'Cache read and write patterns: a small, short-lived copy of each celebrity\'s latest posts.'),
    ('High-Level Design', '2.4.3', 'Cache failure modes: what happens when a hot celebrity entry expires and thousands of readers ask at once.'),
    ('High-Level Design', '2.5.4', 'Backpressure and load leveling: why a 20-million-follower post must never enter the fan-out queue.'),
    ('High-Level Design', '2.1.4', 'Back-of-the-envelope capacity math: the share of follow edges that belongs to celebrities.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('Step 2 made reading cheap: one ready list per reader, filled by workers when an author posts. It left one hole that it named at the end: <b>cost per post grows with the follower count</b>. An ordinary author with 200 followers causes 200 inserts, which is nothing. An account with 20 million followers causes 20 million inserts for a single post. This step closes that hole without losing the gains of Step 2. The idea is to <b>stop pushing the few accounts that are too big to push</b>, and to fetch their posts at read time instead.'))
parts.append(p(f'{B("Key idea:")} the two models of Steps 1 and 2 are not rivals, they are tools for two different kinds of author. Push is right for the many authors with few followers, because the fan-out is small. Pull is right for the few authors with very many followers, because one stored copy of the post is read by everyone who wants it. The <b>hybrid feed</b> uses both: ordinary authors are pushed into timelines, celebrities are pulled and merged into the feed when it is opened.'))

parts.append(h2('Why 20 million inserts breaks the system'))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Inserts for one celebrity post', '1 post times 20 million followers', '20,000,000 timeline inserts'],
    ['Time on a healthy worker fleet', '20,000,000 divided by about 100,000 inserts a second of spare capacity', 'About 200 seconds, over 3 minutes'],
    ['Freshness promise', 'Posts visible in under 10 seconds at p99', 'Broken for most followers of that account'],
    ['What else waits in the queue', 'Jobs of ordinary authors behind the 20,000 chunk jobs', 'Their posts are late too'],
    ['Wasted work', 'Followers who are inactive or never open the feed within the next hour', 'A large part of the 20 million inserts is never read'],
    ['Two celebrities post together', '40,000,000 inserts', 'The queue is minutes behind for everyone'],
]))
parts.append(p('The first row shows the size of the problem, but the last two rows show why it is worse than it looks. The cost is not only the celebrity\'s own followers waiting. It is the <b>head-of-line blocking</b> (that is, one big job standing in front of a line of small jobs and delaying all of them). A single celebrity post can delay the post of a neighbour with 50 followers by minutes. This is a defect of the whole system, not of one account.'))

parts.append(h2('What breaks in the design after Step 2'))
parts.append(table(['Symptom after Step 2', 'Why it happened', 'What this step does', 'Section below'], [
    ['20 million inserts for one post', 'Cost per post is proportional to followers.', 'Celebrity posts are stored once and not pushed.', 'The hybrid write'],
    ['Late posts for ordinary authors', 'Big jobs block small jobs in the queue.', 'Big jobs never enter the queue.', 'The hybrid write'],
    ['Peak of 35,000 inserts a second', 'Celebrities produce most of the inserts.', 'Peak falls to about 15,600 inserts a second.', 'The numbers'],
    ['Wasted writes for followers who never read', 'Push writes to every follower, active or not.', 'Celebrity posts cost nothing until someone reads.', 'The hybrid read'],
]))

parts.append(h2('History: the town crier and the letter'))
parts.append(p('Humans have used both ways of spreading news for a very long time. A <b>letter</b> is pushed to one person at their door. A <b>town crier</b> stands in the square and rings a bell, and everyone who cares comes and listens. The letter is perfect when there are few people to tell. It is a poor method when the whole town must hear, because a clerk would have to write thousands of letters for one message. When large social products grew accounts with millions of followers, their engineers are widely described as having reached the same conclusion: they kept the push design for ordinary users and treated the very large accounts differently, fetching their posts when a reader asks. The idea is usually called a <b>hybrid</b> or <b>fan-out on read for celebrities</b>. The dates and the exact products are from memory and are given only as illustration, so check them before quoting.'))
parts.append(p(f'{B("Why is it called hybrid?")} A hybrid is a mix of two kinds. The name matches the core concept: this design mixes fan-out on write (Step 2) and fan-out on read (Step 1) in one system. {B("Why is it called the celebrity problem?")} The trouble comes from the accounts with the most followers, and a famous person is the easiest picture of such an account. In engineering words it is a <b>hot key</b> problem: one key (one author) draws far more load than the average. {B("Software or hardware?")} The hybrid is <b>software</b>: a rule in the post service, a flag on the author, a second small store and a merge step in the feed service. It runs on <b>hardware</b> that is mostly the same as before, plus a few cache nodes that serve the celebrity posts. A real-life picture is the town crier: one voice and one bell reach a whole crowd, while a letter would have to be carried to each house.'))
parts.append(photo('sbs_p3_4_town_crier.jpg', 'Real-life photo: a town crier ringing a bell before a crowd. That is the pull side of the hybrid: say it once, and everyone who wants it comes to listen (photo by au Bidgee, CC BY-SA 3.0, via Wikimedia Commons).', 380))

parts.append(h2('The hybrid write'))
parts.append(img('p3s3_01_split.png', 'Diagram 1: One rule at write time sends an author down one of two paths.', '<b>How to read Diagram 1:</b> First, the author posts and the post service saves the post (blue arrows). Second, it checks one number, the follower count of the author (yellow diamond). Third, if the count is 10,000 or less, the post goes down the purple path into the fan-out queue and the followers\' timelines, exactly as in Step 2. Fourth, if the count is higher, the post goes down the red path and is only written once to the celebrity posts store. Nothing else happens.'))
parts.append(table(['Step', 'Ordinary author (10,000 followers or fewer)', 'Celebrity (more than 10,000 followers)'], [
    ['1. Save the post', 'One insert in the posts table', 'One insert in the posts table'],
    ['2. Check the flag', 'The author row says "ordinary" (read from a cache)', 'The author row says "celebrity"'],
    ['3. Fan-out', 'One job on the queue, then up to 10,000 timeline inserts', 'None'],
    ['4. Celebrity store', 'None', 'One insert into the celebrity posts store (and its cache entry is refreshed)'],
    ['5. Cost', 'About 200 inserts on average', '1 insert'],
]))
parts.append(p('The flag is a field on the author, not a decision made again for every post. It is stored with the author profile and is read from a cache, so the check costs a few microseconds. The <b>celebrity posts store</b> is a small table (author, post id, time) or simply an index on the posts table by author and time. It needs only the latest posts of each celebrity, for example the last 20, because that is all a feed page can show.'))

parts.append(h2('Choosing the follower threshold'))
parts.append(p('The number 10,000 is a choice, and it is a trade-off between the two sides. A low threshold makes the push side cheap and the pull side expensive, because every reader follows more celebrities. A high threshold does the reverse. The table below shows how the choice moves the work for ChirpLine. The shares of accounts and follow edges are illustrative and follow the skew that real social graphs are described as having: a tiny share of accounts holds a very large share of the follow edges.'))
parts.append(table(['Threshold', 'Accounts above it (illustrative)', 'Share of follow edges they hold', 'Inserts a second at peak', 'Celebrity reads per feed open', 'Verdict'], [
    ['1,000', 'About 60,000', 'About 75%', 'About 8,700', 'About 9', 'Too many reads per open; the merge grows.'],
    ['10,000', 'About 8,000', 'About 55%', 'About 15,600', 'About 3', 'Balanced. Our pick.'],
    ['100,000', 'About 700', 'About 35%', 'About 22,800', 'About 1', 'Insert load stays high; big jobs still block the queue.'],
    ['No threshold (Step 2)', '0', '0%', 'About 35,000', '0', 'Celebrity posts take minutes to fan out.'],
]))
parts.append(table(['Rule', 'What it says', 'Why'], [
    ['Promote at 10,000', 'When an author passes 10,000 followers the flag turns to "celebrity".', 'From then on, new posts are not pushed.'],
    ['Demote below 8,000', 'The flag turns back only when the count falls below 8,000.', 'This gap is a <b>hysteresis</b> (that is, a dead zone) so that an account near the line does not flip every day.'],
    ['Old posts stay as they are', 'Posts that were already pushed stay in the timelines.', 'The merge removes duplicates by post id, so no rewrite is needed.'],
    ['Review the number', 'Re-check the threshold when the read cost or the insert load drifts.', 'The best value moves as the graph and the traffic change.'],
]))

parts.append(h2('The hybrid read'))
parts.append(img('p3s3_02_merge.png', 'Diagram 2: The feed service reads the ready list and the celebrity posts, then merges.', '<b>How to read Diagram 2:</b> First, Cai opens the feed and the feed service starts two reads at the same time. Second, the green arrow reads Cai\'s ready timeline, which holds the ids pushed from ordinary authors. Third, the red arrow reads the latest posts of the celebrities that Cai follows, from a cache. Fourth, the blue arrow merges the lists by time and keeps the first 20.'))
parts.append(table(['Step', 'What the feed service does', 'Software or hardware', 'Cost'], [
    ['1. Find the celebrities Cai follows', 'Read the short list of celebrity ids from Cai\'s follow record (kept as a set, about 3 ids on average).', 'A small set per reader in the cache', '1 cache read'],
    ['2. Read the ready list', 'Read the first ids of Cai\'s timeline.', 'Timeline cache node (memory)', '1 cache read'],
    ['3. Read the celebrity posts', 'For each celebrity, read its last 20 posts from the celebrity cache.', 'Local cache, then shared cache, then the posts table', 'About 3 cache reads'],
    ['4. Merge', 'Merge the sorted lists by time, remove duplicates by post id, keep 20.', 'CPU of the feed server', 'A few microseconds'],
    ['5. Fetch the bodies', 'Fetch the 20 posts by id (one batched read).', 'Posts cache', '1 batched read'],
]))
parts.append(p('This is the same merge as in Step 1, but with a very different input. In Step 1 the merge took about 200 sorted lists. Here it takes about 4: one ready list and about 3 celebrity lists. A merge of 4 short lists is so cheap that its time is lost in the noise, and the tail does not grow because the 3 celebrity reads are served from memory.'))
parts.append(table(['Reader type', 'Celebrities followed', 'Reads per open', 'What we do'], [
    ['Typical reader', '3', '1 list + 3 celebrity reads', 'Nothing special.'],
    ['Heavy follower of famous accounts', '40', '1 list + 40 celebrity reads', 'Read them in one batched call; merge 41 lists.'],
    ['Extreme case', '500', 'Would be 501 reads', 'Cap the merge at the 50 celebrities with the newest posts; the rest are pulled lazily when the reader scrolls (the cap is a product rule, and Step 5 returns to it).'],
    ['Reader who follows no celebrity', '0', '1 list', 'Exactly the Step 2 cost.'],
]))

parts.append(h2('The celebrity is a hot key'))
parts.append(p('The hybrid moves the celebrity load from the fan-out workers to the read path, and a new problem appears there. At 3,500 feed opens a second at peak and 3 celebrity reads per open, the celebrity cache sees about 10,500 reads a second on a very small set of keys. A handful of accounts draw most of them. In the language of sharding, this is a <b>hot key</b>: one shard of the cache holds the entry for the most famous account and it is hit far more than its neighbours. The fixes are cheap, and they stack.'))
parts.append(table(['Problem', 'Fix', 'Why it works', 'Side effect'], [
    ['One cache node gets all the traffic for one celebrity', 'Keep a tiny copy of the hottest celebrity entries inside every feed server (a local cache with a short life, for example 2 seconds).', 'The read never leaves the process; the shared cache sees one refresh per server every 2 seconds.', 'A celebrity post can show up 2 seconds late for some readers.'],
    ['The entry expires and thousands of requests ask at once', 'Request coalescing: the first request refreshes, the others wait for its answer.', 'Prevents a stampede on the posts table (a cache failure mode).', 'The waiting readers share one slow answer.'],
    ['Refresh storms on a deleted or empty entry', 'Cache the "nothing new" answer for a short time too.', 'A missing entry is also a key that can be hammered.', 'None worth noting.'],
    ['One cache node is still too small for the load', 'Store the entry of the top celebrities under several keys (for example 8 copies) and pick one at random per read.', 'Spreads one hot key over several nodes.', 'On a new post, all copies must be refreshed.'],
    ['A new celebrity post must reach readers quickly', 'On write, refresh the celebrity cache entry at once (write-through), not only on expiry.', 'The first readers see it without waiting for the local cache to expire.', 'A little extra work on a rare write.'],
]))
parts.append(p('Look at the last row. It shows a nice property of the hybrid: the celebrity post is <b>fresher</b> than a pushed post, not staler. A pushed post waits in the queue behind other jobs. A celebrity post is visible as soon as its cache entry is refreshed, which is a few milliseconds after the write, plus the short local cache delay.'))

parts.append(h2('The numbers'))
parts.append(img('p3s3_03_trade.png', 'Diagram 3: What the hybrid changes.', '<b>How to read Diagram 3:</b> First, the two left bars compare inserts per second at peak: push to everyone needs 35,000 (red) and the hybrid needs 15,600 (green). Second, the two right bars compare lookups per feed open: push to everyone needs 1 (green) and the hybrid needs about 4 (red). Third, the yellow bar gives the case that started this step: a 20-million-follower post falls from 20,000,000 inserts to 1.'))
parts.append(table(['Quantity', 'Pull (Step 1)', 'Push to all (Step 2)', 'Hybrid (this step)', 'Winner'], [
    ['Lookups per feed open', '200', '1', 'About 4', 'Push to all, hybrid close'],
    ['Inserts per second at peak', 'About 58 (posts only)', 'About 35,000', 'About 15,600', 'Pull, hybrid next'],
    ['Cost of one celebrity post', '1 insert', '20,000,000 inserts', '1 insert', 'Pull and hybrid'],
    ['Freshness of an ordinary post', 'Immediate', 'Seconds', 'Seconds', 'Pull'],
    ['Freshness of a celebrity post', 'Immediate', 'Minutes', 'Milliseconds plus 2 s local cache', 'Pull and hybrid'],
    ['Head-of-line blocking in the queue', 'No queue', 'Yes', 'No', 'Pull and hybrid'],
    ['p99 for an open', '310 ms', 'About 25 ms', 'About 30 ms (illustrative)', 'Push to all, hybrid close'],
    ['Cache memory', 'About 800 MB', 'About 200 GB', 'About 200 GB plus a few GB for celebrities', 'Pull'],
]))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Celebrity cache reads', '3,500 opens a second times 3 celebrities', 'About 10,500 reads a second'],
    ['Distinct keys read', 'About 8,000 celebrity accounts', 'At most 8,000 keys; the top 100 draw most reads'],
    ['Reads reaching the shared cache with a 2 s local cache', '100 feed servers times 8,000 keys, each refreshed every 2 seconds', 'At most 400,000 a second in the worst case, but in practice a few thousand, since only keys that are read are refreshed'],
    ['Size of the celebrity store', '8,000 accounts times 20 posts times 8 bytes of id', 'About 1.3 MB of ids; the bodies are in the posts cache'],
    ['Inserts at average load', '11,600 times (1 minus 0.55 share of edges)', 'About 5,200 a second'],
]))
parts.append(p('The 400,000 figure in row three looks frightening, and it is a good example of why a calculation needs a second look. It assumes that every feed server reads every celebrity key every two seconds, which would only happen if every server had a reader of every celebrity at all times. The real number is limited by the keys that are actually requested, so it is closer to the number of hot keys times the number of servers divided by the cache life. The estimate is shown to teach the habit of writing the worst case down first and then asking how likely it is.'))

parts.append(h2('Edge cases the hybrid must handle'))
parts.append(table(['Case', 'What happens', 'Answer'], [
    ['An account crosses 10,000 followers', 'Its next posts are not pushed.', 'Flip the flag (with hysteresis); old posts stay in timelines; the merge removes duplicates.'],
    ['A celebrity falls back below 8,000', 'Its next posts are pushed again.', 'Flip the flag back; posts made in the meantime are in the celebrity store and are still merged for a while (for 14 days, the life of an active timeline).'],
    ['A reader follows a celebrity today', 'Old posts of the celebrity are not in the reader\'s list.', 'None needed: the celebrity is read at read time, so the history is there at once. This is a gain of the hybrid, and Step 2 had the opposite problem.'],
    ['A reader unfollows a celebrity', 'The celebrity set changes.', 'Remove the id from the reader\'s celebrity set; the next open no longer merges that account.'],
    ['A celebrity deletes a post', 'One stored copy.', 'Delete the row and refresh the cache entry; no timelines need cleaning. Deletes are easier for celebrities.'],
    ['Pagination across both sources', 'The reader scrolls to page 2.', 'Use a cursor made of (time, post id) that both sources understand; the full design is in Step 5.'],
]))

parts.append(h2('What the hybrid does not fix'))
parts.append(p('A design is only honest if it lists what it left open. The hybrid solves the cost of a very popular author. It does not solve the problems below, and each has a later step.'))
parts.append(table(['Problem', 'Why it remains', 'Where it is handled'], [
    ['Where the follower lists live', 'Both models read "who follows whom", and 20 billion edges do not fit on one machine.', 'Step 4: the follow graph'],
    ['Order is only by time', 'Both lists are sorted by arrival time.', 'Step 5: ranking and pages'],
    ['Reads of the celebrity cache are still a hot spot', 'Mitigated, not removed.', 'Step 7 (watch it) and Step 8 (load test with skewed users)'],
    ['Fan-out lag for ordinary authors', 'The queue can still fall behind in a busy hour.', 'Step 7'],
    ['Media in posts', 'Posts still have no pictures.', 'Step 6'],
]))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Item', 'State after Step 3', 'Where it is handled'], [
    ['Cost of a celebrity post', 'Fixed: 1 insert.', 'Step 3'],
    ['Head-of-line blocking in the fan-out queue', 'Fixed: big jobs do not enter it.', 'Step 3'],
    ['Peak write load', 'Reduced from 35,000 to about 15,600 inserts a second.', 'Step 3'],
    ['Read cost and tail latency', 'Kept: about 4 lookups, about 30 ms p99.', 'Steps 2 and 3'],
    ['Follow graph at scale', 'Used, not designed.', 'Step 4'],
    ['Ranking, pages', 'Not touched.', 'Step 5'],
    ['Media, notifications', 'Not touched.', 'Step 6'],
    ['Lag, deletes, retries', 'Named, not solved.', 'Step 7'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Timeline cache', 'About 8 nodes of 32 GB', 'Unchanged from Step 2.'],
    ['Celebrity cache', '2 nodes of 8 GB, plus a small local cache in every feed server', 'Tiny in bytes; sized for read rate, not for memory.'],
    ['Fan-out workers', '4 at average, 12 at peak', 'Down from 10 and 30, because 55% of the inserts are gone.'],
    ['Feed service', '5 to 8 servers', 'A merge of 4 lists is cheap.'],
    ['Monthly cost at 10 million users', 'Roughly 29,000 dollars', 'An illustrative figure; compare Step 1 (60,000) and Step 2 (35,000) in Step 8.'],
    ['Limit that no tuning removes', 'The threshold is a guess that must be re-tuned', 'A skewed load test in Step 8 will check it.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. An author has 9,500 followers and gains 700 followers in a day. What changes for the next post of that author, and why is a gap between 10,000 and 8,000 used?<br>2. A reader follows 60 celebrities. What does the feed service do, and what product rule keeps the cost bounded?<br>3. The local cache on each feed server holds celebrity posts for 2 seconds. Name one benefit and one cost.<br>4. A celebrity post is deleted at 12:00:00. When does the last reader stop seeing it, and what decides that time?'))

parts.append(h2('Case Study 3 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge, tail latency, the wall', 'Written'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Written'],
    ['3', 'The celebrity problem', 'Hybrid feed, follower threshold, merge at read time', 'Written'],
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
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Step 3</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
