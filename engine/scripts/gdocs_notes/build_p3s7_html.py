"""Builds the HTML of Case Study 3, Step 7 (when it fails).

Output: p3_step7.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_step7.html'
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
parts.append('<h1>Case Study 3, Step 7: When It Fails. Lag, Retries, Lost Caches, and Deletes That Must Really Delete</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Step:")} 7 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Reliability and Operations', '2.6.1', 'Failure modes: one slow part, then a cascade, then a retry storm.'),
    ('Reliability and Operations', '2.6.2', 'Timeouts and deadlines: every call gets a budget taken from the 300 ms of the feed open.'),
    ('Reliability and Operations', '2.6.3', 'Retries with exponential backoff and full jitter, inside a retry budget.'),
    ('Reliability and Operations', '2.6.4', 'Circuit breakers and bulkheads: stop calling a sick shard, and keep each dependency in its own pool.'),
    ('Reliability and Operations', '2.6.5', 'Graceful degradation: when something is down, serve a smaller feed instead of an error page.'),
    ('High-Level Design', '2.5.3', 'Delivery guarantees: at least once, and why the timeline write is made safe to repeat.'),
    ('High-Level Design', '2.5.4', 'Backpressure and load leveling: a bounded queue, priority lanes and a clear answer when the queue is full.'),
    ('Fundamentals', '1.5b.11', 'Resilient messaging: the outbox, retries and the dead-letter queue, seen through the fan-out.'),
    ('High-Level Design', '2.4.3', 'Cache failure modes: losing a timeline shard, and the stampede of readers that follows.'),
    ('High-Level Design', '2.4.4', 'Cache invalidation: a deleted post must leave every timeline and every edge cache.'),
    ('High-Level Design', '2.2.7', 'Load shedding: what we refuse first when there is no room for everybody.'),
    ('Reliability and Operations', '2.7.1', 'Metrics: rate, errors and duration for the feed, the fan-out and the cache.'),
    ('Reliability and Operations', '2.7.4', 'SLIs, SLOs and error budgets: how much failure the 99.9 percent promise allows.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('After Step 6 ChirpLine has a fast, ranked, stable feed with photos and pushes. Every step so far was drawn for the <b>good day</b>: workers keep up, caches answer, followers stay followers and nobody deletes anything. A real service spends part of every week on the <b>bad day</b>. A cache shard restarts. A queue backs up after a viral event. A phone sends the same request twice. A user deletes a post that 200 timelines already hold. This step designs for those days.'))
parts.append(p(f'{B("Key idea:")} <b>failure is a normal input, so every part must have a planned answer to it.</b> We do not try to stop failures. We make each one small (a bulkhead), short (a timeout and a breaker), safe to repeat (idempotence), visible (lag and error metrics) and, where the user is involved, correct <b>at read time</b> first and cleaned up later. The pattern behind almost every answer in this step is the same: <b>save the truth first, then let the slow, risky work catch up.</b>'))
parts.append(p('By this I mean: the post row, the follow edge and the block list are the truth. The timelines, the caches and the push queue are copies built from the truth. When a copy is wrong or missing, the truth can rebuild it. That is why the design never loses a post, even when everything around it is on fire.'))

parts.append(h2('What the service promises, and what can break it'))
parts.append(table(['Promise (SLO)', 'Target', 'Error budget'], [
    ['Feed opens in under 300 ms', 'p99', '1 open in 100 may be slower'],
    ['New post visible to followers in under 10 s', 'p99 (the "freshness" promise)', '1 post in 100 may take longer'],
    ['The feed is available', '99.9 percent of opens succeed', '43.2 minutes a month, which is about 3.1 million failed opens out of 3.1 billion'],
    ['A post is never lost', 'Stored in 3 zones before "posted" is shown', 'Zero'],
]))
parts.append(table(['What breaks', 'Who feels it', 'What the reader would see without a plan', 'The plan'], [
    ['Fan-out workers fall behind', 'Followers of everyone who posts', 'Posts show up minutes late', 'Lag gauge, autoscale, priority lanes'],
    ['A queue delivers a job twice, or loses its reply', 'Nobody, if the write is safe', 'Duplicates in the timeline', 'Idempotent timeline write'],
    ['One timeline cache shard dies', 'About 1 reader in 16', 'An empty feed', 'Second copy, then pull-on-open with a rebuild cap'],
    ['The ranker or a feature store is slow', 'Everyone', 'Slow opens', 'Timeout and newest-first fallback (Step 5)'],
    ['A dependency answers 500 in bulk', 'Everyone who calls it', 'Retries pile up and everything slows', 'Breaker, retry budget, bulkhead'],
    ['A user deletes or blocks', 'The author, the blocked person', 'A deleted post still appears for minutes', 'Tombstone and a filter at read time'],
    ['A push provider is down', 'Users who want pushes', 'Late banners', 'Own queue, drop after 1 hour (Step 6)'],
]))

parts.append(h2('History: how the industry learned to expect failure'))
parts.append(p('In the 1970s the first shared networks, ALOHAnet and then Ethernet, met the problem that two senders talk at once. Their answer was to wait a random time and try again, with a longer wait after each collision. That idea is the ancestor of <b>exponential backoff</b>. The word <b>jitter</b> (a small random shake) came into common use for the random part; an engineering article from Amazon in 2015 compared the variants and showed that <b>full jitter</b>, a wait chosen at random from zero up to the cap, spreads retries best. The <b>circuit breaker</b> pattern for software was described by Michael Nygard in his 2007 book <i>Release It!</i>, together with <b>bulkheads</b> and <b>timeouts</b>. Netflix made the ideas famous with its Hystrix library (about 2012) and with <b>Chaos Monkey</b> (about 2010), a tool that kills random servers on purpose so teams learn to survive it. The Google book on site reliability engineering (2016) spread the vocabulary of <b>SLOs</b> and <b>error budgets</b>. The <b>dead-letter queue</b> comes from message brokers such as IBM MQ and the Java Message Service, which borrowed the name from the post office. Years and names here are from memory and are given as illustration, so check them before quoting.'))
parts.append(p(f'{B("Why is it called a circuit breaker?")} In a house, a breaker trips open when too much current flows, so the wires do not burn, and a person resets it after the fault is fixed. In software, the breaker stops calling a failing service so that we do not burn threads on it, and tries again after a pause. It matches the core concept because it protects the whole by cutting off the sick part. {B("Why is it called backpressure?")} In a pipe, a full tank downstream pushes back against the flow. A slow consumer in software does the same: it tells the producer to slow down. {B("Why is it called a tombstone?")} The record is not removed at once; a small marker is left in its place, like a gravestone that says "here was a post". {B("Why is it called a dead-letter queue?")} At the post office, a letter that cannot be delivered goes to the dead-letter office, where someone looks at it. {B("Why is it called idempotent?")} From Latin: <i>idem</i> (the same) and <i>potens</i> (having power). By this I mean: doing it twice has the same power as doing it once. {B("Why is it called a bulkhead?")} A ship has walls between its compartments, so a hole in one does not sink the ship. {B("Software or hardware?")} All of these are <b>software</b> patterns, but they protect <b>hardware</b> limits: threads, memory, network connections and disk. A real-life picture for the breaker is the <b>fuse and breaker panel</b> of a building. A real-life picture for the retry is the <b>redial button</b>: you wait a little, then try again, and you do not dial a thousand times a second. A real-life picture for the tombstone is a <b>shop that puts a "sold" sign on a shelf</b> at once, and tidies the shelf later.'))
parts.append(photo('sbs_p3_8_breaker.jpg', 'Real-life photo: a panel of circuit breakers with push buttons. Each button pops out when too much current flows and is pushed back in to reset, which is the same idea as the software circuit breaker (photo by Shawn from Airdrie, Canada, CC BY-SA 2.0, via Wikimedia Commons).', 340))

parts.append(h2('Fan-out lag: measure it, then answer it in steps'))
parts.append(img('p3s7_01_lag.png', 'Diagram 1: A gauge on the fan-out queue measures lag, and four levels of lag each get a stronger answer.', '<b>How to read Diagram 1:</b> First, the top row is the path of every post from Step 2: the post store with its outbox, the fan-out queue, the workers and the timeline cache. Second, the yellow bar defines lag: the age of the oldest job still waiting. Third, the four boxes are the ladder: under 5 seconds nothing happens, from 5 to 30 seconds we add workers and page a person, from 30 to 120 seconds we skip readers who have been away for a week and pause backfills, and above 120 seconds we move big authors to read-time merge. Fourth, the numbers at the bottom show why the first step usually works.'))
parts.append(table(['Lag level', 'What it means', 'Action', 'What it costs'], [
    ['Under 5 s', 'Healthy; well inside the 10 s promise', 'None', 'Nothing'],
    ['5 to 30 s', 'Workers are behind, usually after a burst or a slow shard', 'Autoscale from 4 up to 16 workers; page the on-call', 'About 600 dollars a month of reserved headroom'],
    ['30 to 120 s', 'The promise is already broken for some readers', 'Skip fan-out for readers away more than 7 days (they pull on open); pause backfills and rebuilds', 'A returning reader waits a little longer on first open'],
    ['Over 120 s', 'Serious; the queue is growing faster than we drain it', 'Lower the hybrid threshold from 10,000 to 2,000 followers so more authors are merged at read time; stop the low-priority lane', 'Feed opens become slower by a few milliseconds per merged author'],
]))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Normal fan-out rate', 'From Step 2', '11,600 inserts a second on average, 35,000 at peak'],
    ['One worker', 'Batched adds in pipelines of 200', 'About 4,000 inserts a second'],
    ['Workers needed at peak', '35,000 divided by 4,000', '9; we run 4 at rest and allow up to 16'],
    ['Spare power at 16 workers', '64,000 minus 35,000', '29,000 inserts a second'],
    ['A 60 s stall of one shard', '35,000 times 60', '2.1 million jobs waiting'],
    ['Time to drain', '2.1 million divided by 29,000', 'About 72 seconds, so freshness is back within 2 minutes'],
]))
parts.append(p('That is the reason to keep headroom and to alarm on <b>lag</b>, not on CPU. A worker that is idle because its shard is stuck shows a low CPU and a growing lag. The reader feels the lag, so the lag is what we page on.'))

parts.append(h2('Timeouts, retries, breakers and the dead-letter queue'))
parts.append(img('p3s7_02_retry.png', 'Diagram 2: A failed fan-out job goes to a retry lane with growing waits, and then to a dead-letter queue; a circuit breaker with three states guards each cache shard.', '<b>How to read Diagram 2:</b> First, the top row is one fan-out job: the worker takes it from the queue, calls the timeline cache through a circuit breaker and adds the post id with a 50 ms timeout. Second, if the call fails, the job goes to the retry lane and comes back after a wait of 1, 5 or 25 seconds (plus jitter). Third, after the fifth failure the job goes to the dead-letter queue, an alarm fires, a person fixes the cause and replays the jobs. Fourth, the bottom row is the circuit breaker: closed passes calls, it opens when half of the last 20 calls fail, stays open for 30 seconds, then lets 3 test calls through.'))
parts.append(table(['Tool', 'Setting', 'Why this value'], [
    ['Timeout on a cache add', '50 ms', 'A healthy shard answers in about 2 ms; 50 ms is 25 times that, long enough for a bad moment and short enough not to hold a worker.'],
    ['Deadline for a feed open', '300 ms, passed down as "time left"', 'Each hop subtracts what it used. If 40 ms is left, the ranker is skipped (Step 5) instead of started.'],
    ['Retry wait', 'Random from 0 up to 1 s, 5 s, then 25 s (growth factor 5, cap 25 s)', 'Full jitter: it spreads 1,000 failed jobs over the whole window instead of sending them back in one wave.'],
    ['Attempts', '5 in all', 'After about a minute a job is either a rare bad job or a symptom of a real outage; more tries only add load.'],
    ['Retry budget', 'Retries may be at most 10 percent of normal traffic', 'In an outage, a budget stops retries from doubling the load on a sick service.'],
    ['Circuit breaker', 'Opens at 50 percent failures in the last 20 calls; open 30 s; 3 test calls', 'Stops 16 workers from all waiting 50 ms on a dead shard 4,000 times a second.'],
    ['Bulkheads', 'Separate worker pools for timeline writes, ranking, push and media', 'A slow ranker can exhaust its own pool, but not the pool that writes timelines.'],
    ['Dead-letter queue', 'Jobs kept 14 days with the error; alarm if not empty for 10 minutes', 'Nothing disappears quietly, and a fix can be followed by a replay.'],
]))
parts.append(p(f'{B("Why is the timeline write safe to repeat?")} Because the timeline is a sorted set that holds each post id <b>once</b>, with the post time as its score. Adding the id a second time finds it already there and changes nothing. That is <b>idempotence</b>: the same job run twice has the same effect as run once. This is what lets the queue promise <b>at-least-once</b> delivery (see {link("2.5.3")}) without ever showing a duplicate. A cheaper promise, "exactly once", would need coordination between the queue and the cache that nobody can make cheap. The same trick protects the other writes of this step: a push is tagged with a dedup key (Step 6), a post is created with an idempotency key (Step 6) and a follow edge is inserted with a unique key (Step 4).'))
parts.append(table(['Retry mistake', 'What happens', 'The fix'], [
    ['Retrying at every layer', '3 layers times 3 tries turn 1 failed call into 27 calls and a retry storm', 'Retry in one layer only, normally the one closest to the user of the result'],
    ['Retrying at once, with no wait', 'All clients hit the sick service in the same moment, again and again', 'Backoff with full jitter'],
    ['Retrying something that is not safe', 'A payment-like action runs twice', 'Retry only idempotent calls, or add an idempotency key first'],
    ['Retrying for ever', 'One poison job blocks a worker for good', 'A fixed number of attempts, then the dead-letter queue'],
    ['No timeout at all', 'A stuck call holds a thread until the pool is empty', 'A timeout on every call that leaves the process'],
]))

parts.append(h2('When the queue itself is full: backpressure and load leveling'))
parts.append(p('Queues are what make the feed feel instant: the post API saves the post and returns, and the fan-out catches up later. That is called <b>load leveling</b>: the queue absorbs a spike and lets the workers drain it at their own pace. But a queue is not endless. The rule is to decide <b>before the crisis</b> what happens when it gets long.'))
parts.append(table(['Signal', 'Where it is seen', 'Response'], [
    ['Queue age above 30 s', 'The lag gauge', 'The ladder of Diagram 1'],
    ['Queue length above 5 million jobs', 'The queue itself (a hard bound)', 'Stop adding low-priority jobs; keep adding new posts, because they are the point'],
    ['Workers all busy and the queue growing', 'Worker pool metrics', 'Autoscale; if already at 16, skip readers away for 7 days'],
    ['Post API slow because the outbox is behind', 'API latency', 'The post is still saved; only the fan-out waits, so the API stays fast'],
    ['Upload traffic spikes (Step 6)', 'Upload queue depth', 'Return 429 with a "retry after" header for uploads only; reading the feed is never refused'],
]))
parts.append(table(['Lane', 'Jobs in it', 'Share of worker time', 'What happens under pressure'], [
    ['A: new posts', 'Fan-out of fresh posts to active readers', '4 jobs taken for every 1 from lane B (80 percent)', 'Always served first'],
    ['B: backfills and rebuilds', 'A new follow copying the author\'s last 20 posts; rebuilding a lost timeline', '1 job in 5 (20 percent), limited to 500 backfills a second', 'Paused first when lag passes 30 s'],
    ['C: cleanup', 'Removing deleted posts from timelines; photo purges', 'Idle time only', 'Waits; the read filter already hides the item'],
]))
parts.append(p('<b>Load shedding</b> (see ' + link("2.2.7") + ') is the last tool: refuse the least valuable work so that the most valuable work survives. In this design the order is, from the first thing to refuse: background cleanup, backfills, rebuilds, pushes for likes, fan-out to readers away for a week, and only then anything that touches a fresh post to an active reader. A <b>feed open</b> is never shed while the service has any capacity at all.'))

parts.append(h2('Losing the timeline cache'))
parts.append(table(['Case', 'What is lost', 'What the reader sees', 'Answer'], [
    ['A cache node restarts', 'Nothing: its replica is promoted in 10 to 30 s', 'A slow open or two', 'Two copies of every shard; the breaker avoids the dead node during the switch'],
    ['Both copies of one shard are lost', 'About 625,000 timelines (1 of 16)', 'An empty feed for those readers', 'Pull-on-open (Step 1) builds the first 30 posts at once; the full 800 are rebuilt in lane B'],
    ['A stampede after the loss', '75 opens a second on average per shard, 220 at peak, all rebuilding at once', 'Slow opens, a hot database', 'Single-flight: one rebuild per reader at a time; a cap of 300 rebuilds a second per shard'],
    ['The whole cache cluster is lost', 'All 10 million timelines (about 64 GB of ids)', 'Every open is a pull', 'Degraded mode: pull for everyone, 30 posts, ranker off, until the cache is warm; the load is capped by the shed rules above'],
    ['A hot key', 'One celebrity\'s post list is read by millions', 'A slow shard', 'A local copy of 1 second in each app server (Step 3) turns 3,500 reads a second into about 1 per server per second'],
]))
parts.append(p('Two things make this safe. First, the cache holds only <b>ids</b>, 800 of them for each reader, so it is a <b>copy</b> of data that lives in the post store and the follow graph. Second, the pull path of Step 1 still works, even if it is slower, so a missing timeline is a slow open and never an error. Step 1 was kept alive on purpose for this reason: <b>the old, slow way is the best fallback</b>.'))

parts.append(h2('Deletes, unfollows and blocks'))
parts.append(img('p3s7_03_delete.png', 'Diagram 3: A delete marks the post with a tombstone and readers skip it at once; cleanup of timelines, photos and pushes follows in the background. An unfollow or a block is handled by a filter at read time.', '<b>How to read Diagram 3:</b> First, the top row is a delete: step 1 marks the post row as deleted (the tombstone), and step 2 is that the very next feed open skips that id when it loads the posts. Second, step 3 is the slower work that follows and finishes in minutes: remove the id from timelines, purge the photos from the CDN and storage, and drop queued pushes at the moment they would be sent. Third, the lower row is an unfollow or a block: the edge is removed, the cached follow set and block set are updated, and the reader filter then drops that author at once.'))
parts.append(table(['Action', 'Works for readers within', 'Background cleanup', 'Notes'], [
    ['Delete a post', 'About 1 second', 'Remove the id from about 200 timelines; purge the photos; drop queued pushes; hard-delete the row after 30 days', 'Celebrity posts are never pushed (Step 3), so for them the tombstone is the whole job.'],
    ['Edit a post', 'About 1 second', 'None for the text; a new photo is a new media id (Step 6)', 'The timeline holds ids, so a new version needs no fan-out.'],
    ['Unfollow', 'About 1 second', 'A job trims that author\'s posts from the 800 ids', 'The reader\'s follow set (up to 5,000 ids) is cached and checked while posts are loaded.'],
    ['Block', 'About 1 second, both directions', 'Remove follows both ways; trim timelines; cancel pushes', 'Also hides replies and likes. Checked on read, on push and on follow.'],
    ['Mute', 'Next open', 'None', 'A private filter on the reader\'s side; the other person is not told.'],
    ['Delete the account', 'Posts hidden at once; the rest in days', 'A background job walks through the user\'s posts, photos, edges and tokens', 'Aim to finish within 30 days, which is the period many privacy laws expect; confirm the exact rule for each country with a lawyer.'],
]))
parts.append(p(f'{B("Why filter at read time and not just clean up?")} The cleanup touches many copies in many systems, and some of those writes will fail or lag, as the rest of this step shows. If the read path <b>also</b> checks the truth (the post is not deleted, the author is still followed, the author has not blocked the reader), then a slow or failed cleanup is only a tidiness problem and never a privacy problem. That is the safety net in Diagram 3. The cost of the net is small: the reader already loads the post rows to show them, so a tombstone check is free, and the follow set and block set are small lists in memory.'))
parts.append(table(['Edge case', 'What goes wrong', 'Answer'], [
    ['A push for a deleted post is already queued', 'The banner opens a missing post', 'Check the post state when the push is about to be sent; the app also shows "this post is no longer available".'],
    ['A reader has the deleted post open on the screen', 'It stays visible until the next refresh', 'Acceptable; nothing can reach into an open screen.'],
    ['A cleanup job fails half-way', 'Some timelines still hold the id', 'Harmless because of the filter; the job is safe to run again and it ends in the dead-letter queue if it never works.'],
    ['Block while the other user is online', 'They see the next page with old posts', 'The page of the next request is filtered; the page already on screen is not.'],
    ['Delete and re-post quickly', 'The same text with a new id', 'Normal: a new id, a new fan-out.'],
    ['Photos in a phone cache or a screenshot', 'Cannot be recalled', 'State this honestly in the privacy policy; the unguessable media id keeps strangers from finding the file.'],
    ['A restore after a mistake', 'The user wants the post back within 30 days', 'Clearing the tombstone restores it; after the hard delete it is gone for good.'],
]))

parts.append(h2('Seeing the failure: metrics, SLOs and alerts'))
parts.append(table(['Part', 'Rate', 'Errors', 'Duration'], [
    ['Feed open', 'Opens a second', 'Failed or empty opens', 'p50, p95, p99 against the 300 ms budget'],
    ['Fan-out', 'Jobs a second', 'Failed jobs, dead-letter depth', 'Lag: age of the oldest job'],
    ['Timeline cache', 'Reads and adds a second', 'Timeouts, breaker opens', 'Latency of an add and of a read'],
    ['Ranker', 'Calls a second', 'Timeouts and fallbacks to newest-first', 'p99 against 60 ms'],
    ['Media and push', 'Uploads and pushes a second', 'Failed uploads, provider errors', 'Time from upload to ready; from post to push'],
]))
parts.append(p('These are the <b>RED</b> numbers (rate, errors, duration) for every request-like part. For resources such as the workers and the cache, the <b>USE</b> numbers are added: utilization, saturation and errors. Every request also carries a <b>correlation id</b>, one code that travels through every service and appears in every log line, so that a slow feed open can be followed from the phone to the cache and back. A trace of 1 request in 100 is kept in full.'))
parts.append(table(['Alert', 'Rule', 'Who is paged'], [
    ['Fan-out lag', 'Over 30 s for 2 minutes', 'The on-call engineer'],
    ['Feed errors, fast burn', 'Burning the monthly error budget 14 times faster than allowed for 10 minutes (that is 2 percent of the budget in about an hour)', 'The on-call engineer, at any hour'],
    ['Feed errors, slow burn', 'Burning 3 times faster than allowed for 6 hours', 'A ticket for the next working day'],
    ['Dead-letter queue', 'Not empty for 10 minutes', 'The on-call engineer'],
    ['Cache breaker open', 'Open for more than 1 minute', 'The on-call engineer'],
    ['Push opt-out rate', 'Above 2 percent in a month', 'The product owner, not the on-call'],
]))

parts.append(h2('Game days: practising the bad day'))
parts.append(p('A plan that has never been tested is a guess. Each quarter the team picks a day, tells everyone, and breaks things in a test copy first and in production later, with a person ready to stop. This is the small, careful form of the Netflix idea above (see ' + link("2.6.6") + ').'))
parts.append(table(['Drill', 'What we do', 'What we expect to see', 'Pass mark'], [
    ['Kill a cache node', 'Stop one node of a timeline shard', 'The replica takes over in under 30 s; the breaker opens, then closes', 'Under 0.1 percent failed opens'],
    ['Stall the fan-out', 'Pause the workers for 60 s', 'Lag rises to about 60 s and drains in about 72 s; the page fires at 30 s', 'Freshness back under 10 s within 2 minutes'],
    ['Slow the ranker to 2 s', 'Add a delay to the ranker', 'Fallback to newest-first at 60 ms; the opens stay under 300 ms', 'p99 under 300 ms'],
    ['Duplicate a day of jobs', 'Replay a batch of 1 million jobs', 'No duplicate in any timeline', 'Zero duplicates'],
    ['Lose a whole shard', 'Delete both copies of a test shard', 'Pull-on-open serves; the rebuild stays under the cap of 300 a second', 'No empty feed; the database stays calm'],
    ['Delete a post with 200 followers', 'Delete it and open 10 followers\' feeds at once', 'The post is gone from every open within 1 second', 'Zero appearances after the first second'],
    ['Push provider down', 'Return 500 from the sender test double', 'Retries, then drops after 1 hour; the fan-out is unaffected', 'Fan-out lag unchanged'],
    ['Block while online', 'Block a user who is scrolling', 'Their next page has none of the blocker\'s posts', 'Zero posts on the next page'],
]))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Item', 'State after Step 7', 'Where it is handled'], [
    ['Fan-out lag', 'Fixed: a gauge, a ladder of answers, spare power and priority lanes.', 'Step 7'],
    ['Retries, duplicates, poison jobs', 'Fixed: idempotent writes, backoff with jitter, budget, dead-letter queue.', 'Step 7'],
    ['Cache loss', 'Fixed: two copies, single-flight rebuild, pull-on-open fallback.', 'Step 7'],
    ['Deletes, unfollows, blocks', 'Fixed: tombstone and read-time filters, cleanup in the background.', 'Step 7'],
    ['Whole-region outage', 'Not solved. ChirpLine still runs in one region with 3 zones. A second region (active-active, data copies, routing) is a cost and complexity jump, taught in Case Study 12.', 'Case Study 12'],
    ['Proof under a skewed load, rollout, cost review', 'Not done yet.', 'Step 8'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Second copy of each timeline shard', '16 more cache nodes', 'About 1,500 dollars a month.'],
    ['Spare fan-out workers (headroom up to 16)', 'Reserved capacity for the ladder', 'About 600 dollars a month.'],
    ['Metrics, logs and traces', 'Storage and processing for a 10 million user service', 'About 3,000 dollars a month; this line grows quickly if logs are not sampled.'],
    ['Dead-letter queue, replay tools, purge calls', 'Small', 'About 400 dollars a month.'],
    ['Game days', 'A few engineer days each quarter', 'Not a cloud cost, but a real one.'],
    ['Monthly cost at 10 million active users', 'Roughly 62,500 dollars', 'Step 6 (about 57,000) plus about 5,500 for reliability.'],
    ['Limit that no tuning removes', 'One region', 'Every promise here holds for a zone failure, not for the loss of the whole region.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. A shard stalls for 60 seconds at peak. How many jobs wait, and how long does the queue take to drain with 16 workers? Show the numbers.<br>2. Why is it a mistake to let the app, the worker and the cache client all retry 3 times? What is the total number of calls for one failure?<br>3. A user deletes a post and the cleanup job crashes. Explain why no reader sees the post anyway.<br>4. The whole timeline cache is lost at 20:00, the busiest hour. What does a reader see, and what stops the database from collapsing?'))

parts.append(h2('Case Study 3 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge, tail latency, the wall', 'Written'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Written'],
    ['3', 'The celebrity problem', 'Hybrid feed, follower threshold, merge at read time', 'Written'],
    ['4', 'The follow graph', 'Edge storage in both directions, sharding posts and edges, hot users', 'Written'],
    ['5', 'Ranking and pages', 'Chronological against ranked, scores, cursor pagination', 'Written'],
    ['6', 'Media and notifications', 'Upload path, object storage, CDN, thumbnails, push notifications', 'Written'],
    ['7', 'When it fails', 'Fan-out lag, retries, idempotence, deletes and unfollows, backpressure', 'Written'],
    ['8', 'Ship and prove', 'Skewed load test, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Step 7</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
