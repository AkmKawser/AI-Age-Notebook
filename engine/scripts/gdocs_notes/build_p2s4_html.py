"""Builds the HTML of Case Study 2, Step 4 (Counting clicks).

Output: p2_step4.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p2_step4.html'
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
parts.append('<h1>Case Study 2, Step 4: Counting Clicks. Write Contention, Queues, Stream Windows, Duplicates, Unique Visitors and an Analytics Store</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} TinyLink, a link shortener &nbsp;|&nbsp; {B("Step:")} 4 of 5 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note. Two topics in this list, 2.3.10 and 2.3.11, were missing from the outline, so they were added to it as Planned while this step was written.'))
use = [
    ('High-Level Design', '2.5.1', 'Task queues against commit logs: the click event goes into a commit log (Kafka style), which keeps the events in order and lets several readers replay them.'),
    ('High-Level Design', '2.5.2', 'Kafka internals: partitions, a key per link, offsets and consumer groups carry the click stream.'),
    ('High-Level Design', '2.5.3', 'Delivery guarantees: at most once, at least once and exactly once, and why at least once plus a repeatable write is the practical answer.'),
    ('High-Level Design', '2.5.4', 'Backpressure and queue-based load leveling: the queue turns a spike of 5,000 clicks a second into a line that is worked off.'),
    ('High-Level Design', '2.5.5', 'Real-time stream processing: one-minute windows, a watermark for late clicks, and a correction path.'),
    ('High-Level Design', '2.3.5', 'Partitioning and hot keys: one viral link makes one hot row and one hot partition, and the fix is to spread it.'),
    ('High-Level Design', '2.3.2', 'Storage engines: the click log is written all the time, which suits an LSM tree better than a B+ tree.'),
    ('High-Level Design', '2.3.10', 'Probabilistic data structures: HyperLogLog counts unique visitors in 12 KB, and the Bloom filter and Count-Min sketch are its relatives.'),
    ('High-Level Design', '2.3.11', 'OLAP and columnar analytics stores: the dashboard asks questions over millions of rows, and a column store answers them quickly.'),
    ('High-Level Design', '2.8.16', 'Ad click aggregator and real-time metrics pipeline: the same pattern as a click counter, at a larger scale.'),
    ('Fundamentals', '1.5b.7', 'Pub/sub and competing consumers: several workers share the partitions of one topic.'),
    ('Fundamentals', '1.7.4', 'Concurrency, locks and mutexes: why 6 servers updating one counter row must wait for each other.'),
    ('High-Level Design', '2.7.1', 'Metrics: the pipeline watches its own lag, drop rate and duplicate rate.'),
    ('High-Level Design', '2.1.7', 'Consistency models: the count on the dashboard is eventually consistent, and this is a deliberate choice.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('Step 3 gave every link a life and every client a limit. One thing is still missing, and it is the thing owners care about most: <b>how many people clicked my link?</b> The problem note listed click counts as a requirement, and Step 3 only prepared the ground: it ranked click counting as the lowest priority under load (priority 4), and it said that old click logs would be removed by dropping a partition. Now we build the counter.'))
parts.append(p(f'{B("Key idea:")} a redirect must never wait for a counter. First, <b>answer the visitor first</b> and count afterwards. Second, put the click event on a <b>queue</b> (a commit log), so that a spike becomes a line instead of a pile-up on one database row. Third, let a <b>stream aggregator</b> add the clicks up in small time windows and write one number per link per window. Fourth, accept that events can arrive twice or late, and make the write <b>repeatable</b> so that the answer is right anyway. Fifth, count <b>unique visitors</b> with a small approximate structure, because an exact answer costs gigabytes. Sixth, keep the raw events in an <b>analytics store</b> built for questions over many rows. (That is, a count is not a number that we increase. It is the result of a small pipeline that we can run again.)'))

parts.append(h2('What breaks in the design after Step 3'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['A viral link slows down every redirect', 'Each click does UPDATE clicks = clicks + 1 on one row; row locks make the updates wait in line.', 'Take the count off the hot path: a queue and an aggregator.', 'The naive counter'],
    ['The counter loses clicks after a crash', 'A count that lives only in memory or in a half finished batch is gone.', 'Write the event to a durable log first, count from the log.', 'The counting pipeline'],
    ['The counter shows more clicks than happened', 'A retry or a replay delivers the same click twice.', 'An event id, and a write that sets a number instead of adding to it.', 'Windows, late clicks and duplicates'],
    ['One partition is busy and the others are idle', 'All clicks of a viral link share one key.', 'Spread the hot key over a few sub keys and merge later.', 'Hot keys'],
    ['The owner asks for unique visitors and the memory runs out', 'An exact set of visitor ids is 160 MB for one big link.', 'HyperLogLog: 12 KB for any link.', 'Unique visitors'],
    ['The dashboard is slow for a link with 100 million clicks', 'A row store has to read every row and every column.', 'A column store with pre-aggregated rollups.', 'The analytics store'],
    ['Nobody notices that the counts stopped growing', 'The pipeline fails quietly behind the redirect.', 'Metrics for lag, drops and duplicates, with alerts.', 'Watching the pipeline'],
]))

parts.append(h2('History: where these ideas came from'))
parts.append(p('The first counting machine is much older than software: the <b>tally stick</b> (a notched bone or stick) is tens of thousands of years old, and the hand <b>tally counter</b> with a thumb button and a rolling number wheel was patented in the 1900s for counting passengers, crowds and stock. In computing, the problem of many writers updating one number is as old as the database lock. Row locks and the <b>mutex</b> (the word comes from "mutual exclusion", introduced by Edsger Dijkstra in 1965) were the first answer: one writer at a time. The next idea, the <b>sharded counter</b> (keep many small counters and add them up when someone asks), became well known from the large web companies of the 2000s. The <b>commit log</b> as a core part of a system was made popular by <b>Apache Kafka</b>, written at LinkedIn around 2010 by Jay Kreps, Neha Narkhede and Jun Rao, and open sourced in 2011, mainly to collect page views and clicks. The thinking behind <b>windows and watermarks</b> in stream processing came from the Google Dataflow paper of 2015 and from the open source engines (Apache Flink, Apache Beam) that followed it. The <b>HyperLogLog</b> sketch was published by Philippe Flajolet and his colleagues in 2007, as an improvement of the 1983 counting method of Flajolet and Martin. The <b>Bloom filter</b> is older still: Burton Bloom published it in 1970. The <b>Count-Min sketch</b> came in 2003 from Graham Cormode and S. Muthukrishnan. Column stores such as C-Store (2005, later Vertica) and the engines that grew out of the same idea (ClickHouse, Apache Druid, Parquet files) made fast analytics over huge tables ordinary. All years and names in this paragraph are from memory and are presented as illustrative.'))
parts.append(p(f'{B("Why is it called a sketch?")} A sketch is a rough drawing that keeps the shape and drops the detail, and a counting sketch does the same with numbers: you get the shape (about 10 million visitors) without the detail (which ones). {B("Why a commit log?")} It is a log in the sense of a ship\'s log or a diary, where lines are only added at the end and never changed, and <i>commit</i> says that an entry is final once written. {B("Why a watermark?")} The name comes from the line on a paper or on a harbour wall that shows how high the water has reached; the stream watermark shows how far in time the events have reached, and it says that nothing older is expected. {B("Why a window?")} It is a small frame of time through which we look at the stream. {B("Software or hardware?")} The counter on the redirect server is a <b>buffer in memory</b> (software on the app server). Kafka is a set of <b>broker processes</b> that write to the <b>disks</b> of 3 or more machines (hardware that keeps the events safe). The aggregator is a <b>worker process</b>, and the analytics store is a set of <b>database servers</b> with fast disks. A real-life picture is the hand tally counter that a doorman holds at a hall: each person is one press of the thumb, the person does not wait, and at the end of the evening the doorman reads one number.'))
parts.append(photo('sbs_p24_tallycounter.jpg', 'Real-life photo: a hand tally counter. One press of the thumb per person, and nobody waits for the doorman. A click counter should work the same way (photo by Storye book, CC BY 3.0, via Wikimedia Commons).', 380))

parts.append(h2('The naive counter and why it fails'))
parts.append(p('The first idea of every new engineer is the same: add a column <b>clicks</b> to the links table, and on every redirect run <b>UPDATE links SET clicks = clicks + 1 WHERE id = ?</b>. For a link with a few clicks an hour this is fine. For a viral link it is a disaster, and the reason is a <b>lock</b>. To keep the number correct, the database lets only one writer change a row at a time (a row lock). The others must stand in line (this is the topic of concurrency, locks and mutexes).'))
parts.append(img('p2s4_01_hotrow.png', 'Diagram 1: Six app servers update the same row, and one lock lets only one through.', '<b>How to read Diagram 1:</b> First, the four boxes on the left are app servers (there are six in all), and each sends the same update to the same row. Second, the red box is that row, with the lock: while one server holds it, the others wait. Third, the two bars under the picture put numbers on the problem: one hot row can take about 1,000 updates a second, and a viral link sends 5,000 clicks a second. So the line for the lock grows by 4,000 clicks every second, and the redirect, which was waiting for the update, becomes slow or times out.'))
parts.append(p('Notice what else goes wrong. The update lives on the <b>same primary database</b> that serves cache misses (Step 2) and new links (Step 3), so a hot counter hurts everything. The update is also on the <b>hot path</b>, so a slow database makes every redirect slow. And a failed update must not fail the redirect, so the code needs a special case. There are four known ways to count, and the table compares them.'))
parts.append(table(['Way to count', 'How it works', 'Strength', 'Weakness', 'TinyLink'], [
    ['Row counter in the database', 'UPDATE clicks = clicks + 1 on every hit.', 'Simple, exact, one place.', 'A hot row limits the whole system to about 1,000 updates a second; adds database load to the hot path.', 'Only for a tiny scale'],
    ['Sharded counter', 'Keep, for example, 20 rows per link; each click updates a random one; the total is the sum.', 'Spreads the lock 20 ways, still exact.', 'Reads must add 20 rows; still one database write per click.', 'Not enough alone'],
    ['In-memory counter (Redis INCR)', 'Each click adds 1 to a key in the shared cache; a job copies the totals to the database.', 'Very fast, about 100,000 increments a second per node.', 'If the node dies, recent clicks are lost; no raw events, so no unique count and no breakdown by country.', 'A good cache for live totals'],
    ['Event log, then aggregate', 'Each click becomes an event on a durable log; a worker adds them up in windows and writes the result.', 'The redirect never waits; nothing is lost; can be replayed; supports every kind of report.', 'More parts to run; the count is a little late (seconds to a minute).', 'Chosen'],
]))
parts.append(table(['Concurrency tool', 'What it does', 'Where it helps here', 'Where it does not'], [
    ['Mutex or row lock', 'One writer at a time.', 'Correct but serial; the cause of the line in Diagram 1.', 'It cannot make one row faster than one writer at a time.'],
    ['Compare and swap (optimistic update)', 'Read the number, write only if it has not changed, otherwise try again.', 'Fine at low contention.', 'At 5,000 writers on one row almost every try fails and retries; the work explodes.'],
    ['Single writer per key', 'Only one worker ever updates a given link\'s count.', 'The aggregator: all events of a link come to one partition and one worker, so no lock is needed.', 'The partition must be chosen by link (see hot keys).'],
    ['Commutative merge', 'Updates that can be added in any order (counts, sets, maxima) can be merged later.', 'Per-window sums and HyperLogLog registers merge safely.', 'Not for operations where order matters.'],
]))

parts.append(h2('The counting pipeline: answer first, count after'))
parts.append(p('The design idea is a very old one from the post office and the restaurant kitchen: take the order, then cook. The redirect server answers the visitor at once. As a side step it writes a small <b>click event</b> into a memory buffer, and a background thread sends the buffer to Kafka in batches (for example every 200 milliseconds or every 500 events). The visitor never waits for Kafka, and a Kafka outage cannot stop a redirect.'))
parts.append(img('p2s4_02_pipeline.png', 'Diagram 2: The click pipeline, from the visitor to the dashboard.', '<b>How to read Diagram 2:</b> First, the visitor (top left) clicks and the app server redirects with 302 and, as a side step, puts the event into a local buffer. The green arrow upward is the answer going back first. Second, the buffer is sent in batches to Kafka, which keeps the events in 12 partitions, keyed by the link. Third, the stream aggregator adds the events in one-minute windows and writes the totals to the analytics store and to the live totals in the cache, from which the dashboard API reads. The dashed line shows that every raw event is also copied to cheap archive storage. The bars below the picture give the numbers.'))
parts.append(table(['Field of a click event', 'Example', 'Why it is there'], [
    ['event_id', 'A random 128-bit id made on the app server', 'The key to remove duplicates (see the windows section).'],
    ['link_id', '8812345', 'The partition key and the thing we count.'],
    ['time', '2026-12-20T12:01:07.431Z (the time of the click, not of arrival)', 'The window of the click and the order of events.'],
    ['visitor_hash', 'A hash of the visitor id with a salt that changes every day', 'Unique visitor counting without storing the address (privacy).'],
    ['country, device, referrer domain', 'BD, mobile, example.org', 'Breakdowns on the dashboard; found from the request, not stored as personal data.'],
    ['Size', 'About 100 bytes', 'Small enough that 12,000 a second is only about 1.2 MB a second.'],
]))
parts.append(table(['Part', 'Job', 'Software or hardware', 'What if it fails'], [
    ['Event buffer on the app server', 'Hold events for up to 200 ms and send them in a batch.', 'A queue in the RAM of the app server, with a sender thread', 'If Kafka is slow, the buffer is bounded (say 50,000 events) and the oldest are dropped, with a drop counter. Counting is priority 4, so redirects win.'],
    ['Kafka (commit log)', 'Store events durably, in order per partition, for 7 days.', 'Broker processes on 3 or more machines; each partition is copied to 3 disks', 'A broker can die and another copy takes over; events are not lost.'],
    ['Stream aggregator', 'Read events, remove duplicates, add them up in windows, write totals.', 'A group of worker processes; one worker per partition', 'On a crash another worker takes the partition and restarts from the last saved offset.'],
    ['Live totals', 'Show a total that is a few seconds old.', 'The shared cache (RAM)', 'Rebuilt from the analytics store.'],
    ['Analytics store', 'Hold per-minute totals and raw events for questions and reports.', 'A column store on database servers', 'A replica serves reads; the log can refill it.'],
    ['Raw archive', 'Keep raw events cheaply for recounts and audits.', 'Object storage (disks in a data centre)', 'Very durable; a nightly job can recount from it.'],
]))
parts.append(p('Why is this good? The queue is a <b>shock absorber</b>. The traffic arrives in bursts, and the aggregator works at a steady speed, so the log in the middle simply grows for a while and then shrinks (this is called queue-based load leveling). The number to watch is the <b>consumer lag</b>: how far behind the newest event the aggregator is. If the lag grows without end, the consumers are too slow, which is the signal to add workers (up to the number of partitions) or to slow down the producers. This is <b>backpressure</b>: the system pushes the problem back instead of falling over. Here the cheapest form of backpressure is to drop events from the buffer, because a count that is slightly low is a smaller harm than a slow redirect.'))
parts.append(table(['Pattern', 'What it means', 'How it appears in TinyLink'], [
    ['Task queue', 'A message is a job; one worker takes it and it is removed.', 'The scan queue of Step 3.'],
    ['Commit log', 'A message is a fact that stays; many readers read it at their own pace and can replay it.', 'The click stream of this step: the aggregator, the archive writer and a future fraud detector can each read it.'],
    ['Competing consumers', 'Workers in one group split the partitions of a topic between them.', 'Up to 12 aggregator workers, one per partition.'],
    ['Pub/sub fan-out', 'Different groups each get all the events.', 'The archive writer is a second group on the same topic; it does not slow the first.'],
]))

parts.append(h2('Hot keys: when one link is the whole traffic'))
parts.append(p('Kafka puts all events with the same key into the same partition, so that one worker sees them in order. This is exactly what we want for correctness, and exactly what we do not want when one link gets 5,000 clicks a second. The viral link makes one partition and one worker busy while the other 11 are idle. A partition can take tens of megabytes a second, and our event is 100 bytes, so 5,000 a second is only 0.5 MB a second. The disk is not the limit. The <b>single worker</b> that has to add them up is the limit, if its work per event is heavy.'))
parts.append(table(['Hot key remedy', 'How it works', 'Cost', 'TinyLink'], [
    ['Do nothing', 'One worker adds 5,000 events a second of 100 bytes each, which is easy for a simple counter.', 'None', 'Enough for 5,000 a second'],
    ['Pre-aggregate on the app server', 'Each app server adds up its own clicks per link for 200 ms and sends one event "link 8812345, count 37".', 'Events are no longer single clicks (no per-click detail)', 'Used for the totals stream'],
    ['Salted key', 'The key is link_id plus a random number from 0 to 7; the aggregator merges the 8 partial results.', 'A merge step; the order of events within a link is lost', 'Used only for links marked hot'],
    ['Dedicated partition and worker', 'A detector finds hot links and gives them their own path.', 'More moving parts', 'A later step'],
]))
parts.append(p('The same word, <b>hot key</b>, was used in Step 2 for a link that is read very often. The remedy there was a local cache on every app server. Here the remedy is to merge early. In both cases the lesson is the same: <b>spread the load of one popular key over several machines, and put the pieces together afterwards</b>.'))

parts.append(h2('Windows, late clicks and duplicates'))
parts.append(p('The aggregator does not add one click at a time to a database. It groups events into <b>windows</b>, here fixed windows of one minute (called tumbling windows), keeps a small table in memory for each open window (link id to count), and when the window closes it writes one row per link. So 12,000 clicks a second at peak (720,000 in a minute, spread over about 180,000 different links) become about 180,000 row writes a minute, or <b>3,000 a second</b>. That is four times fewer writes, and no row is hot, because a window touches each link once.'))
parts.append(img('p2s4_03_windows.png', 'Diagram 3: Windows, a watermark, a late click and a duplicate.', '<b>How to read Diagram 3:</b> First, the three boxes along the top are one-minute windows; the first two are closed (412 and 389 clicks) and the third is still open. The dots on the line are click events placed by the time of the click. Second, the red dashed line is the watermark: it sits two minutes behind the newest event, and a window closes when the watermark passes its end. The red dot is a click that arrived four minutes late, so its window was already closed; it goes to a correction job that adds 1 to the old window. Third, at the bottom left a duplicate event (the same id sent twice) is dropped, and the green box says that every window is written with SET and not with add.'))
parts.append(table(['Problem', 'Cause', 'Defence', 'Cost'], [
    ['Late click', 'A phone was offline, or a retry was slow; the click time is older than the watermark.', 'Allowed lateness of 2 minutes keeps the window open; after that a correction job adds the click to the old window.', 'The total can change after the window was shown. A 5 minute delay of the last digits is fine for a click count.'],
    ['Duplicate click event', 'The sender retried after a timeout, although the first try had arrived; or the aggregator crashed and re-read part of the log.', 'The event id: the aggregator keeps the ids of the last 10 minutes in a small set and ignores a second sight of an id.', 'Memory for about 7 million ids (about 100 MB); this could be a Bloom filter to save space, at the price of a rare wrong skip.'],
    ['A crash between "write" and "save the offset"', 'The result was written but the aggregator had not noted how far it had read, so on restart it reads and adds the same events again.', 'Write the window as SET count = N (with a window id in the key), not as count = count + N.', 'None; the same window computed twice gives the same row.'],
    ['Clock difference between servers', 'A server clock is off by a few seconds.', 'Windows are decided by the click time but sanity checked against the arrival time; events more than a day in the future are dropped.', 'A rare event is lost.'],
]))
parts.append(table(['Delivery guarantee', 'What it means', 'How it fails', 'Use in TinyLink'], [
    ['At most once', 'Send once and never retry.', 'Events can be lost.', 'The app server buffer, when it is full (accepted loss, counted)'],
    ['At least once', 'Retry until acknowledged.', 'Events can arrive twice.', 'App server to Kafka, and Kafka to the aggregator'],
    ['Exactly once (effect)', 'Every event changes the result once.', 'Hard in general; costs more.', 'Reached by at least once delivery plus event ids plus a repeatable SET write'],
]))
parts.append(p('The last row is the idea to remember. Pure exactly once delivery across a network is very hard (and some say impossible in general), but <b>exactly once effect</b> is easy when the write is <b>idempotent</b> (that is, doing it twice gives the same result as doing it once). Kafka and Flink offer transactions that give this inside their own world, and a SET with a window key gives it at the edge to a database.'))

parts.append(h2('Storage and partitioning choices'))
parts.append(table(['Choice', 'Options', 'Decision', 'Reason'], [
    ['Storage engine for the click log', 'B+ tree (updates pages in place) or LSM tree (appends to a log, merges later)', 'LSM tree', 'The log is written all the time and rarely changed; an LSM tree turns random writes into sequential writes, which is what disks like. The cost is some extra work in the background merge.'],
    ['Storage engine for the links table', 'B+ tree or LSM tree', 'B+ tree (unchanged since Step 1)', 'Reads dominate and rows are small and updated rarely.'],
    ['Partition key of the click stream', 'link_id, visitor, time, random', 'link_id', 'All events of a link meet in one place, so one worker owns the count and no lock is needed.'],
    ['Number of partitions', '3 to 100', '12', 'About 1,000 events a second per partition at peak, which leaves room for 5 times growth; 12 also divides evenly over 2, 3, 4 and 6 workers.'],
    ['Partition of the analytics table', 'By day, by link, by hash', 'By day, then by link inside a day', 'Queries are about a link and a date range; old days can be dropped as a whole partition (Step 3, retention).'],
    ['Retention', '7 days in Kafka; 30 days of raw events in the analytics store; 1 minute rollups for 1 year; archive for 2 years', 'As listed', 'The raw detail is large and loses value quickly; the rollups are small and answer most questions.'],
]))

parts.append(h2('Unique visitors: exact is costly, approximate is cheap'))
parts.append(p('Counting clicks is easy to add up. Counting <b>unique visitors</b> is not, because adding does not work: the same person can click on Monday and on Tuesday, and the two days cannot just be added. The exact method is to keep the set of visitor ids and count its size. For a link with 10 million different visitors and 16 bytes per id that set is <b>160 MB</b>, for one link, and a set also cannot be merged cheaply between servers.'))
parts.append(img('p2s4_04_unique.png', 'Diagram 4: An exact set against a HyperLogLog sketch.', '<b>How to read Diagram 4:</b> First, the long red bar is the exact method: 160 MB for one link. The tiny green bar is HyperLogLog: 12 KB for any link, which is about 13,000 times smaller, with an error of about 0.8 percent. Second, the flow in the middle shows how it works: the visitor id (hashed with a daily salt) is hashed again, the number of leading zero bits is looked at, and that number is remembered in one of 16,384 small registers. Third, the bars at the bottom state why it is useful: two sketches merge by taking the larger value in each register, so servers and days can be combined without counting anybody twice.'))
parts.append(p('The idea behind HyperLogLog is a coin game. If you flip a coin until it shows heads and one run took 10 flips, you probably played many runs, because a run of 10 is rare (about 1 in 1,000). The sketch hashes every visitor to a random number, notes the <b>longest run of leading zero bits</b> it has ever seen, and turns that into an estimate. To make it reliable it splits the visitors into 16,384 groups and averages their estimates, so the error is about 1.04 divided by the square root of 16,384, that is 0.8 percent. Each register needs 6 bits, so the sketch is 16,384 times 6 bits, which is 12 KB.'))
parts.append(table(['Structure', 'Question it answers', 'Size', 'Error', 'Use in TinyLink'], [
    ['Exact set', 'How many different visitors? Was this one seen?', '16 bytes per visitor', 'None', 'Only for small links'],
    ['HyperLogLog', 'How many different visitors?', '12 KB', 'About 0.8 percent; no false "seen" answers needed', 'Unique visitors per link per day'],
    ['Bloom filter', 'Was this id probably seen before? (no false "no")', 'About 10 bits per item for a 1 percent false "yes"', 'False yes, never a false no', 'Duplicate event ids and the blocklist of Step 3'],
    ['Count-Min sketch', 'About how many times did each item occur?', 'A few hundred KB for the whole table', 'Overcounts a little, never undercounts', 'Top referrers and top links, without a full table'],
]))
parts.append(table(['Rule', 'Reason'], [
    ['Total clicks stay exact; only unique visitors are approximate.', 'A total is cheap to keep exactly (a sum), and owners notice a wrong total.'],
    ['Store one sketch per link per day, and merge days for a week or month view.', 'The merge by maximum is exact for the sketch, so a week is as good as a day.'],
    ['Hash the visitor id with a salt that changes every day, and never keep the raw address.', 'A person cannot be followed over many days, which respects privacy rules; the price is that the same person on two days counts twice in a monthly view, and the dashboard must say so.'],
    ['Show the number as "about 10.2 million".', 'It is honest, and it avoids false precision.'],
]))

parts.append(h2('The analytics store: questions over many rows'))
parts.append(p('The dashboard asks questions such as: <i>clicks per day for the last 90 days, by country, for link X</i>, or <i>the top 10 referrers of the last 7 days</i>. This is a different kind of work from the work of the links table. The links table answers <b>one row by key</b> (OLTP: online transaction processing). The dashboard answers <b>a summary over millions of rows</b> (OLAP: online analytical processing). The two want different storage, which is why the events do not stay in the main database.'))
parts.append(table(['Question', 'Row store (the links database)', 'Column store (the analytics store)'], [
    ['Layout on disk', 'All fields of one row together.', 'All values of one column together.'],
    ['Read "clicks per day for link X"', 'Reads every row of the link, with all of its columns (country, device, referrer, hash), then throws most away.', 'Reads only the day and link columns, and skips the rest.'],
    ['Compression', 'Modest, mixed data in every page.', 'Very good (5 to 10 times), because a column holds similar values, such as the same country many times.'],
    ['Single row update', 'Fast.', 'Slow; the store prefers batches of inserts.'],
    ['Scan 100 million rows and add them up', 'Minutes.', 'About a second, with several cores working on separate parts.'],
    ['Examples', 'PostgreSQL, MySQL', 'ClickHouse, Apache Druid, files in the Parquet format'],
]))
parts.append(table(['Table', 'Content', 'Rows', 'Kept for', 'Used for'], [
    ['clicks_raw', 'One row per click event', 'About 35 GB a day at the average rate of 4,000 a second (about 1 TB in 30 days)', '30 days, then dropped by partition', 'Drill down, investigations, fixing a bug by recount'],
    ['clicks_by_minute', 'link, minute, country, device, count, unique sketch', 'About 180,000 rows a minute at peak', '1 year', 'Most charts'],
    ['clicks_by_day', 'link, day, country, count, unique sketch', 'A few million rows a day', 'Without limit', 'Long history; cheap to read'],
    ['live_totals (cache)', 'link to total so far', 'One key per active link', 'Rebuilt on loss', 'The big number on the dashboard'],
]))
parts.append(p('Two details. First, the <b>rollup tables</b> are what make the dashboard fast: a chart of 90 days reads 90 rows from clicks_by_day, and not billions of events. Second, a <b>partition per day</b> lets the retention job (the janitor of Step 3) remove 30-day-old raw data by dropping one partition, which takes a moment and does not slow the live traffic. This is the "drop a partition" row of the Step 3 table that was marked as used for click logs.'))
parts.append(table(['Read', 'Source', 'Delay of the number', 'Consistency'], [
    ['The big total on the link page', 'live_totals in the cache', 'A few seconds', 'Eventually consistent'],
    ['A chart of the last 24 hours', 'clicks_by_minute', 'About 1 to 3 minutes (the window and the lateness)', 'Eventually consistent; the last bars can still grow'],
    ['A chart of last month', 'clicks_by_day', 'Up to a day for the final correction', 'Settled'],
    ['A billing or audit report', 'A recount from the raw archive', 'Hours (run on demand)', 'Exact, and repeatable'],
]))
parts.append(p('Choosing <b>eventual consistency</b> here is a decision, not an accident. A click count is not a bank balance. If the dashboard shows 10,204 and the truth a minute later is 10,251, nobody is harmed, and the price of making it exact (waiting for every server on every click) is the one we just removed. What must never be eventual is the <b>redirect target</b>, and that is why the links table keeps its strong, simple, separate design.'))

parts.append(h2('Watching the pipeline'))
parts.append(p('A pipeline that runs behind the redirect can fail without anyone noticing, because the visitor is still happy. So the pipeline needs its own <b>metrics</b> and alerts.'))
parts.append(table(['Metric', 'What it shows', 'Alert when', 'Likely cause'], [
    ['Consumer lag (seconds behind)', 'How far the aggregator is behind the newest event.', 'More than 2 minutes for 5 minutes', 'Slow worker, too few workers, a hot partition'],
    ['Buffer drop count on app servers', 'Events thrown away because Kafka was slow.', 'More than 0.1 percent of events', 'Kafka trouble or network trouble'],
    ['Duplicate rate', 'Share of events removed as duplicates.', 'More than 2 percent', 'Retry storms, a stuck sender'],
    ['Late event rate', 'Share of events after the watermark.', 'More than 1 percent', 'Mobile clients, clock errors'],
    ['Events in against events out', 'Raw events in the log against the sum in clicks_by_minute.', 'More than 0.5 percent difference', 'A bug in the aggregator; run the nightly recount'],
    ['Freshness of the newest row', 'Age of the latest row in the analytics store.', 'More than 5 minutes', 'The writer is stuck'],
]))
parts.append(p('The last two lines are the most useful ones. A <b>reconciliation</b> (comparing the input with the output) catches the bugs that no single part can see. And because the raw events are kept, a wrong rollup is never a lost number: the nightly job can recount from the archive and set the correct values, which works only because every write is a SET.'))

parts.append(h2('Priority under load: counting comes last'))
parts.append(p('Step 3 put click counting at priority 4, the lowest, and now we can say what that means in practice. When the system is under stress, the first thing to give is the count, in three stages: first the buffer on the app server drops events (a small, counted loss); then the aggregator falls behind and the dashboard shows older numbers; only after that would the redirect itself be touched. Nobody gets a slow redirect because a dashboard is busy.'))
parts.append(table(['Stress', 'What happens to the redirect', 'What happens to the count'], [
    ['Kafka is down for 10 minutes', 'Nothing; the redirect is unaffected.', 'Buffers fill, then drop the oldest events. The loss is counted and shown on the metrics page, and the 7 day log of Kafka means nothing is lost once it is back.'],
    ['The analytics store is down', 'Nothing.', 'Kafka keeps the events (7 days); the writer catches up when the store returns; no loss.'],
    ['A link goes viral (5,000 clicks a second)', 'Served from cache at 1 ms (Step 2).', 'One partition is busier; the pre-aggregation on app servers makes it light.'],
    ['A bug in the aggregator', 'Nothing.', 'Wrong rollups until fixed; the nightly recount repairs them from the archive.'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Where it belongs'], [
    ['A viral link no longer slows the redirect: counting is off the hot path.', 'We have only reasoned about 12,000 reads a second; nobody has measured it yet.', 'Step 5'],
    ['Clicks are kept durably and can be replayed or recounted.', 'The whole system runs in one region; a regional outage still stops it.', 'Step 5'],
    ['Duplicates and late clicks give the right answer in the end.', 'Fraud and bot clicks are counted as clicks (a click-fraud filter is a later topic).', 'A later project (ad click aggregation, 2.8.16)'],
    ['Unique visitors cost 12 KB, not gigabytes.', 'The unique count is an estimate and cannot name the visitors.', 'By design'],
    ['The dashboard reads small rollup tables.', 'Costs and capacity of the new parts are not yet put together.', 'Step 5'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number', 'Meaning'], [
    ['Click events', 'Peak 12,000 a second; average about 4,000 a second (an assumption)', 'About 345 million events a day.'],
    ['Raw size', '100 bytes an event, about 35 GB a day', 'About 1 TB for 30 days; with column compression of 5 times, about 200 GB.'],
    ['Kafka', '12 partitions, 3 copies, 7 days: about 250 GB times 3', 'Three small brokers are enough; the stream is about 1.2 MB a second at peak.'],
    ['Aggregator', 'One worker per partition; each handles 1,000 events a second at peak and has room for about 20,000', 'Twelve small workers is generous; two or three would do in normal hours.'],
    ['Row writes after windows', 'About 3,000 a second at peak instead of 12,000', 'Four times fewer, and no hot row.'],
    ['HyperLogLog', '12 KB per link per day; 200,000 active links is about 2.4 GB a day', 'Against 160 MB for one exact set of one viral link.'],
    ['Dashboard query', 'A rollup read of 90 rows', 'Milliseconds, not seconds.'],
]))
parts.append(p('All numbers are illustrative and follow the estimate of the problem note, with an assumed average of one third of the peak. Step 5 will test the whole system together at 12,000 reads a second and check that the pipeline stays under its lag limit.'))

parts.append(h2('Check your understanding'))
parts.append(p('1. A link gets 5,000 clicks a second and the table row can take 1,000 updates a second. Explain, with numbers, what happens to the waiting line, and why a sharded counter helps but does not fully fix the problem.<br>2. The aggregator crashes right after it wrote the totals for the 12:01 window, but before it saved its read position. What is counted twice if the write is "count = count + N", and why is nothing counted twice if the write is "SET count = N"?<br>3. Why must the unique visitor count be approximate while the total clicks stay exact? What is the size of each method for 10 million visitors, and how do two HyperLogLog sketches merge?<br>4. A click arrives four minutes late. What does the watermark decide, and what happens to the number that the owner saw a minute ago?<br>5. Kafka is down for ten minutes. Which parts of TinyLink keep working, what is lost, and how does the system tell the operator about the loss?'))

parts.append(h2('Case Study 2 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The key', 'Base 62, three key methods, collisions, key service with blocks, scramble', 'Written'],
    ['2', 'The read path', 'Cache, read replicas, 301 against 302, hot keys, cache stampede', 'Written'],
    ['3', 'Time and abuse', 'Expiry, soft and hard delete, cleanup jobs, rate limiting, spam and malware checks', 'Written'],
    ['4', 'Counting clicks', 'Write contention, asynchronous counting, analytics pipeline', 'Written'],
    ['5', 'Ship and prove', 'Load test for 12,000 reads a second, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 2 Step 4</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
