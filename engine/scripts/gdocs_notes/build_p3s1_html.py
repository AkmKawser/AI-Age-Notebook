"""Builds the HTML of the Case Study 2 problem note (TinyLink, a URL shortener and paste service).

Output: p3_step1.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_step1.html'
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
parts.append('<h1>Case Study 3, Step 1: The Pull Model. Fan-Out on Read, the Merge, Tail Latency and the Wall</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Step:")} 1 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.8.4', 'The news feed case study: the pull model is the first of its two basic designs, and its home is this project.'),
    ('High-Level Design', '2.3.6', 'Scatter-gather queries and distributed pagination: reading from many authors and merging is a scatter-gather.'),
    ('Fundamentals', '1.8.1', 'SQL, ACID, indexing and query performance: the index on (author, time) that makes one author lookup cheap.'),
    ('High-Level Design', '2.1.3', 'Latency, throughput and tail latency: why the slowest of 200 lookups sets the speed of the feed.'),
    ('High-Level Design', '2.1.4', 'Back-of-the-envelope capacity math: 700,000 lookups a second is the number that ends the simple design.'),
    ('High-Level Design', '2.4.1', 'Multi-tier caching: caching the follow list and each author\'s recent posts, and what is still left to pay.'),
    ('Fundamentals', '1.5b.1', 'Request-response pattern: the feed is an ordinary request that does all of its work while the reader waits.'),
    ('High-Level Design', '2.7.1', 'Metrics: the p50 and p99 of the feed call, measured by number of follows.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('The problem note ended with a first design: two tables (posts and follows) and one query that gathers the newest posts of everyone you follow. It worked for ten test users. This step takes that design seriously. We give it a name, <b>fan-out on read</b> (also called the <b>pull model</b>), we build it properly, we measure it, and we find out exactly where and why it stops working. (That is, we do not skip to the clever design. We first learn what the simple one costs, so that the clever one has a reason.)'))
parts.append(p(f'{B("Key idea:")} in the pull model the <b>write is cheap and the read is expensive</b>. A post is stored once, in one row, and nothing else happens. All the work is done later, each time a follower opens the feed. This is the right choice when posts are many and reads are few. In a feed it is the opposite: reads are about 20 times more frequent than posts, and every read repeats the same gathering work for 200 authors. So the pull model pays the high cost on the frequent side.'))

parts.append(h2('What breaks in the design after the problem note'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['The feed gets slower for users who follow more people', 'Each follow adds one more author to read and merge.', 'Measure the cost by number of follows; then batch and cache.', 'Measuring the first design'],
    ['The feed is sometimes very slow even when the average is fine', 'The feed waits for the slowest of 200 lookups (tail latency).', 'Fewer lookups, a hedged request, or work done in advance.', 'Tail latency'],
    ['The database is busy with the same reads again and again', 'Two readers who follow the same author both read that author\'s posts.', 'A cache of each author\'s recent posts.', 'Cheap tricks and what they cost'],
    ['700,000 lookups a second at peak', '3,500 opens times 200 authors.', 'Not fixable by tuning. A different design: push (Step 2).', 'The wall'],
]))

parts.append(h2('History: pull against push'))
parts.append(p('The pull model is how people read things before software ever pushed them. You walked to a newsstand and picked the papers you wanted. In the early web the same idea appeared as the <b>feed reader</b>: a program that, every few minutes, fetched (pulled) the RSS files of the sites you followed and merged them into one list, newest first. That is exactly fan-out on read, done on the reader\'s own computer, for a few dozen sites. Early social sites copied the idea on the server: a feed was a database query. It was simple, correct, and always fresh, and it worked well until the number of users and follows grew. The choice between pull and push is one of the oldest in computing (a program that checks for mail every minute is pulling, and a mail server that delivers into your inbox is pushing). The dates and the description are from memory and presented as illustrative.'))
parts.append(p(f'{B("Why is it called pull?")} The reader <i>pulls</i> the items toward themselves, at the moment they want them. The name matches the core concept: the work starts at the reader. {B("Why is it called fan-out on read?")} One reader fans out to many authors, and it happens at read time. {B("Software or hardware?")} The pull feed is <b>software</b>: a service plus a query. It runs on <b>hardware</b>: the database servers whose disks and memory answer 200 lookups for every feed open. A real-life picture is the newsstand. The reader walks up, looks at the papers of the day, picks the ones they follow and reads them in order. The kiosk is simple, and each reader does their own gathering, but a crowd at the kiosk in the morning rush makes everyone wait.'))
parts.append(photo('sbs_p3_2_newspaper_kiosk.jpg', 'Real-life photo: a newspaper kiosk in Athens. Each reader walks up and gathers what they want themselves. That is the pull model, and a morning crowd shows its weakness (photo by athenswalk, CC0, via Wikimedia Commons).', 380))

parts.append(h2('The pull feed, step by step'))
parts.append(p('The feed service does four things each time a reader opens the feed. The words in brackets give the name of each part in the design.'))
parts.append(img('p3s1_01_pull.png', 'Diagram 1: Fan-out on read, from the reader to the two tables.', '<b>How to read Diagram 1:</b> First, the reader (left) asks the feed service for the feed. Second, the service reads the follows table to get the ids of the 200 people the reader follows (blue arrow). Third, it reads the posts table for the latest posts of each of those authors (purple arrow). Fourth, the bottom bar says what happens last: merge all the posts by time, keep the newest 20 and return them (green arrow back to the reader). Nothing is prepared in advance, so every open repeats all four steps.'))
parts.append(table(['Step', 'What the service does', 'Software or hardware', 'Cost for one open'], [
    ['1. Find the follows', 'Read the 200 ids of the people the reader follows.', 'A query on the follows table (an index lookup on follower_id)', '1 query, about 200 rows'],
    ['2. Read each author', 'For each id, read that author\'s newest posts (say the latest 20).', 'Index lookups on posts (author_id, created_at) on the database server disks and memory', '200 lookups, about 4,000 rows'],
    ['3. Merge', 'Combine 200 sorted lists into one list, newest first.', 'A loop in the memory of the feed service (CPU work)', '4,000 rows compared'],
    ['4. Cut and fill in', 'Keep the newest 20 and add author names and counts.', 'A second round of lookups on users and counts', '1 or 2 more queries'],
]))
parts.append(table(['Version of the query', 'How it looks', 'Good', 'Bad'], [
    ['One SQL query with a join', 'SELECT p.* FROM posts p JOIN follows f ON p.author_id = f.followee_id WHERE f.follower_id = ? ORDER BY p.created_at DESC LIMIT 20', 'Short; the database plans it; correct for small data.', 'The database may read every post of every author before sorting; with 200 authors it cannot use one index for the whole sort.'],
    ['200 small queries from the service', 'For each followee: SELECT newest 20 FROM posts WHERE author_id = ? ORDER BY created_at DESC LIMIT 20', 'Each query is one index range scan; can be done in parallel.', '200 network round trips per open, unless they are batched.'],
    ['One batched query per shard', 'Group the 200 ids by the shard that holds them and send one request per shard.', 'Far fewer round trips; the base for Step 4.', 'More code; the result still has to be merged.'],
]))
parts.append(p('The last row is the version a real system uses, and it is also a <b>scatter-gather</b> query (that is, a query that is sent to many places and whose answers are gathered and combined). Scatter-gather is useful and also dangerous, for the reason in the next section.'))

parts.append(h2('The merge'))
parts.append(p('Every author\'s list is already sorted by time, because the index returns the posts newest first. To combine many sorted lists into one, you do not need to sort everything again. You keep a pointer at the front of each list, repeatedly take the newest of all the front items, and move that list\'s pointer. The standard tool is a <b>heap</b> (a structure that always gives you the biggest or newest item quickly). With <i>k</i> lists and <i>n</i> items to produce, the cost is about n times log k steps. Since we only need the newest 20, we stop after 20 items, so the merge itself is cheap: the big cost is <i>reading</i> the 200 lists, not merging them.'))
parts.append(img('p3s1_02_merge.png', 'Diagram 2: Four sorted lists merged into one feed page.', '<b>How to read Diagram 2:</b> First, each blue box is one author, with the times of their newest posts, newest on top. Second, the arrows carry the lists into the merge step. Third, the merge takes the newest front item each time: Dee at 10:44, then Ana at 10:42, then Dee at 10:41, then Ben at 10:40, and the page on the right is the result. With 200 authors the picture is the same, only with 200 boxes.'))
parts.append(table(['Merge method', 'How it works', 'Cost for 200 lists, 20 posts each', 'Verdict'], [
    ['Gather all and sort', 'Collect 4,000 posts, sort them all by time, keep 20.', 'About 4,000 times log of 4,000, about 48,000 steps', 'Simple; wasteful'],
    ['Heap merge, stop after 20', 'Take the front of each list into a heap, pop 20 times.', '200 inserts plus 20 pops, about 1,800 steps', 'The right method'],
    ['Cut by time first', 'Only read posts from the last 48 hours, then merge.', 'Fewer rows per author (often 2 or 3)', 'A good extra trick; used in practice'],
]))

parts.append(h2('Measuring the first design'))
parts.append(p('A design should be measured before it is judged. The numbers below are from an illustrative test on one database server with warm memory and the batched query version, and they show the <i>shape</i> of the result and not a benchmark of any product. The reader follows a different number of authors in each row, and the feed is the newest 20 posts.'))
parts.append(table(['Reader follows', 'Lookups per open', 'p50 of the feed call', 'p99 of the feed call', 'Database CPU at 1,200 opens a second'], [
    ['10 authors', '10', '6 ms', '14 ms', '5 percent'],
    ['50 authors', '50', '22 ms', '60 ms', '20 percent'],
    ['200 authors', '200', '85 ms', '310 ms', '75 percent'],
    ['1,000 authors', '1,000', '420 ms', '1,900 ms', 'Overloaded'],
]))
parts.append(p('Read the table from the top. Up to about 50 follows everything is fine, and a test with a few friends would never show a problem. At 200 follows, which is the average in our estimate, the average is acceptable but the p99 of 310 ms already breaks the promise of 300 ms, and the database uses three quarters of its CPU at only the <i>average</i> load of 1,200 opens a second. At the peak of 3,500 opens a second there is no room left. At 1,000 follows (a power user) the feed is unusable. The cost grows in a straight line with the number of follows, and no one limits how many people a user may follow.'))

parts.append(h2('Tail latency: the slowest lookup decides'))
parts.append(p('The p99 is much worse than the p50, and there is a mathematical reason. The feed cannot answer until <b>all</b> 200 lookups have returned. So the feed is as slow as the slowest lookup. Suppose a single lookup is slow (above its own p99) once in 100 times. The chance that all 200 lookups are fast is 0.99 raised to the power 200, which is about 0.13. This means that about 87 of every 100 feed opens contain at least one slow lookup. That is called <b>tail latency amplification</b> (that is, the rare slow case of a part becomes the common case of the whole, as the number of parts grows).'))
parts.append(table(['Lookups per open', 'Chance that every lookup is fast (each is fast 99 times in 100)', 'Share of opens that wait for a slow one'], [
    ['1', '99 percent', '1 percent'],
    ['10', '90 percent', '10 percent'],
    ['50', '60 percent', '40 percent'],
    ['200', '13 percent', '87 percent'],
    ['1,000', 'Less than 0.1 percent', 'Almost all'],
]))
parts.append(table(['Remedy', 'How it works', 'Cost', 'Use here'], [
    ['Fewer lookups', 'Do less work per open: read from one place that already holds the feed.', 'A different design', 'Step 2 (push)'],
    ['Hedged request', 'If a lookup has not answered within the p95 time, send the same lookup to a second replica and use the first answer.', 'About 5 percent more load', 'A good patch on any scatter-gather'],
    ['Partial result', 'After 150 ms return what you have and fill in the rest later.', 'The feed may miss a few posts for a moment', 'Acceptable for a feed'],
    ['Timeouts', 'Never wait without a limit.', 'Some opens return less', 'Always'],
]))

parts.append(h2('Cheap tricks and what they cost'))
parts.append(p('Before giving up on a design it is right to try the cheap fixes. Each of them helps, and each has a limit. They come from FoodTown Step 4 and TinyLink Step 2, so only the difference for a feed is written out.'))
parts.append(table(['Trick', 'What it saves', 'What it still costs', 'Verdict for the feed'], [
    ['Index on (author_id, created_at)', 'Each author lookup reads 20 rows, not the whole table.', 'Still 200 lookups per open.', 'Required; already assumed above'],
    ['Cache the follow list', 'Step 1 of the table above becomes a memory read.', 'The cache must be changed when someone follows or unfollows.', 'Yes'],
    ['Cache each author\'s recent posts', 'Two readers who follow the same author share one read. 5 million active authors times 20 ids times 8 bytes is only about 800 MB.', 'Still 200 cache reads per open: 700,000 cache reads a second at peak, which needs about 7 to 10 cache nodes. The merge still runs on every open.', 'Yes, and it is the best of the pull designs'],
    ['Look only at the last 48 hours', 'Fewer rows read and merged.', 'Does not reduce the number of lookups.', 'Yes'],
    ['Read replicas', 'Spread reads across more database servers.', 'Cost grows in line with reads; lag between primary and replica.', 'Helps, does not change the shape'],
    ['Cache the finished feed for 30 seconds', 'A reader who opens the feed twice shares the work.', 'Readers who open once a day gain nothing; the cache can show a stale feed.', 'A useful patch, a bad foundation'],
]))
parts.append(p('Notice the pattern: every trick reduces the <i>cost of a lookup</i> or <i>shares a lookup</i> between readers, and none reduces the <i>number of lookups per open</i>, which is the follow count. This is the heart of the wall below.'))

parts.append(h2('The wall'))
parts.append(img('p3s1_03_wall.png', 'Diagram 3: Author lookups per second at peak, for four follow counts.', '<b>How to read Diagram 3:</b> First, each bar is the number of author lookups a second at the peak of 3,500 feed opens, for readers who follow 20, 100, 200 or 500 people. Second, the bars grow in a straight line: 70,000, 350,000, 700,000 and 1,750,000. Third, the bar at 200 follows is the average case of ChirpLine, and the red bars are the cases that real users with many follows produce.'))
parts.append(table(['Quantity', 'Value', 'Comment'], [
    ['Feed opens at peak', '3,500 a second', 'From the problem note.'],
    ['Authors per reader', '200 on average', 'From the estimate.'],
    ['Lookups at peak', '700,000 a second', 'Even from a cache this is 7 to 10 nodes just for reads.'],
    ['Items merged at peak', '3,500 times 4,000 is 14 million a second', 'About 4 to 8 CPU cores of pure merging.'],
    ['Growth', 'Straight line in follows, in opens and in users', 'Doubling the users doubles all of it; there is no cheap end.'],
]))
parts.append(p('So the pull model is not wrong. It is <b>correct, simple and always fresh</b>, and for a small product it is the right start. It fails by cost: the work done for each read is large, and reads are the frequent operation. The next step turns it around: do the gathering once, when the post is written, and keep a ready-made feed for every reader.'))

parts.append(h2('When pull is the right answer'))
parts.append(table(['Situation', 'Why pull works', 'Example'], [
    ['Few authors per reader, few readers', 'The lookup count stays small.', 'A first version with 1,000 users'],
    ['Authors with millions of followers', 'Writing the post to every follower is far more expensive than letting followers read it.', 'The celebrity accounts of Step 3'],
    ['Readers who open rarely', 'Preparing a feed for someone who comes once a month is wasted work.', 'Inactive users'],
    ['A feed that is a search or a filter', 'Each reader asks something different, so nothing can be prepared.', 'Topic pages, hashtag pages'],
]))
parts.append(p('The last two rows are important for the rest of the project. The final design of ChirpLine will still contain pull, for the accounts and the readers where it is cheaper. This is why the step was written in full.'))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Item', 'State after Step 1', 'Where it is handled'], [
    ['A correct feed for any user', 'Fixed. The pull model is simple and exact.', 'Step 1'],
    ['Cost per open', 'Reduced by batching, caching and a time limit, but still proportional to the follow count.', 'Step 2 removes it'],
    ['Tail latency', 'Reduced by hedging and timeouts.', 'Step 2 removes most of it'],
    ['Celebrity posts', 'Not an issue in pull (a post is one row).', 'Step 3 uses this fact'],
    ['700,000 lookups at peak', 'Not fixed.', 'Step 2'],
    ['Follow graph storage, ranking, media, failure', 'Not touched.', 'Steps 4 to 7'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Database for posts and follows', '1 primary and 2 replicas for 12 hours of peak', 'About 75 percent CPU at the average load, so it does not survive the peak.'],
    ['Author cache', '10 nodes at peak with 700,000 reads a second', 'Plus a cache for follow lists.'],
    ['Feed service', '10 to 20 servers for the merge work', 'CPU bound.'],
    ['Monthly cost of this design at 10 million users', 'Roughly 60,000 dollars', 'An illustrative figure that Step 8 compares with the final design.'],
    ['Limit that no tuning removes', 'Cost per open grows with the follow count', 'The reason for the next step.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. A reader follows 400 authors. Using the cheap tricks, how many lookups does one feed open need, and what does the p99 look like if each lookup is fast 99 times in 100?<br>2. Why is a heap merge that stops after 20 items much cheaper than sorting all gathered posts? Why is the merge not the real cost of the pull model?<br>3. Name one kind of reader and one kind of author for whom pull is the better choice, and say why.<br>4. A teammate says "we can solve the 700,000 lookups with more cache nodes". Argue for and against, using the numbers in this step.'))

parts.append(h2('Case Study 3 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge, tail latency, the wall', 'Written'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Planned'],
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
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Step 1</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
