"""Builds the HTML of Case Study 2, Step 3 (Time and abuse).

Output: p2_step3.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-bnvmsudhoevn.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p2_step3.html'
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
parts.append('<h1>Case Study 2, Step 3: Time and Abuse. Expiry, Soft and Hard Delete, Cleanup Jobs, Rate Limiting and Spam Checks</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} TinyLink, a link shortener &nbsp;|&nbsp; {B("Step:")} 3 of 5 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.2.7', 'Rate limiting: a token bucket per client protects link creation, and a miss limit protects against key guessing. Load shedding keeps redirects alive in a flood.'),
    ('High-Level Design', '2.2.8', 'Edge protection: volume floods and obvious bots are stopped at the edge, before they reach the app servers.'),
    ('High-Level Design', '2.8.14', 'Job scheduler and cron: the janitor jobs that expire, soft-delete and purge links on a clock, and run on only one machine at a time.'),
    ('High-Level Design', '2.5.1', 'Task queues: every new link goes on a queue, and a background worker scans its target for spam and malware.'),
    ('High-Level Design', '2.6.3', 'Retries with exponential backoff and full jitter: used by the janitor and by the scan worker when a step fails.'),
    ('High-Level Design', '2.4.4', 'Cache invalidation: expiry, delete and block must remove the cached answer from Step 2.'),
    ('Fundamentals', '1.4', 'Security: URL validation, who may delete a link, and why a short key can never be a secret.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('Step 2 made redirects cheap: 95 percent of clicks are answered from memory in about 1 millisecond, and the database sees 600 reads a second instead of 12,000. But the service is still naive about two things, <b>time</b> and <b>people</b>. About time: every link lives for ever, so the database only grows (it was already estimated at 3 TB), and nothing removes a link that its owner wants gone. About people: anyone can create links as fast as they like, and some of those links will point to phishing pages or malware, because a short link hides the real address. A link shortener is one of the favourite tools of abusers for exactly this reason.'))
parts.append(p(f'{B("Key idea:")} treat a link as something with a <b>life</b> and treat a client as something that may be <b>hostile</b>. First, give every link a clear life cycle: active, expired, soft-deleted, hard-deleted, with one more state for blocked. Second, let a <b>janitor job</b> (a small program that runs on a clock) move links along that life cycle in small batches. Third, put a <b>rate limiter</b> in front of every endpoint so that no one client can use more than its share. Fourth, check every new link in two passes: cheap checks inside the request, and a slow deep scan in the background. Fifth, be honest about <b>secrecy</b>: a 7-character key is easy to guess in bulk, so a private link needs a much longer random key. (That is, this step adds no new speed. It adds control: over how long things live, and over who may do what.)'))

parts.append(h2('What breaks in the design after Step 2'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['Expired links keep working', 'The row has an expires_at, but nothing reads it on the hot path or removes the row.', 'A lazy check on every hit, and a janitor job that removes the row later.', 'Expiry'],
    ['The owner deletes a link by mistake and cannot undo it', 'A delete removes the row at once.', 'Soft delete: mark the row and keep it for 30 days.', 'Soft and hard delete'],
    ['The database grows without end', 'Dead links are never removed.', 'Hard delete after the grace period, in small batches.', 'The janitor job'],
    ['One script creates a million links in an hour', 'Nothing limits creation per client.', 'A token bucket per client address and per account.', 'Rate limiting'],
    ['A phishing link goes live and is clicked 50,000 times', 'The target address is never checked.', 'A blocklist lookup at create time, a background scan, and a report button.', 'Spam and malware'],
    ['A bot walks through random keys and downloads other people\'s links', 'The key space is small enough to guess in bulk.', 'A miss limit per address, and long random keys for private links.', 'Guessing keys'],
    ['A flood of traffic takes the site down', 'Everything is accepted until the servers are full.', 'Edge filtering and load shedding, with redirects as the top priority.', 'Floods and load shedding'],
]))

parts.append(h2('History: where these ideas came from'))
parts.append(p('The idea of running a job on a clock is old. The Unix program <b>cron</b> appeared in the 1970s (the early versions were written by Ken Thompson), and the form used on most servers today, often called Vixie cron, was written by Paul Vixie in 1987. Rate limiting grew out of network engineering. The <b>leaky bucket</b> idea for smoothing traffic was described by Jonathan Turner in 1986, and the <b>token bucket</b> became the standard way to allow short bursts while holding a long-term rate, with the router standards of the 1990s describing it as a traffic meter. The web status codes that this step uses are older than most people think: <b>410 Gone</b> was already in HTTP/1.1 (1997), and <b>429 Too Many Requests</b> was added later, in 2012 (RFC 6585). Abuse of short links is as old as the shorteners themselves. TinyURL started in 2002 and bit.ly in 2008. Soon after, phishers found that a short address hides the real destination, and the answer of the industry was <b>blocklists</b> (Google Safe Browsing, from the mid-2000s), preview pages, and report buttons. The <b>CAPTCHA</b> test, named in 2000 by researchers at Carnegie Mellon, belongs to the same family of defences. All years in this paragraph are from memory and are presented as illustrative.'))
parts.append(p(f'{B("Why is it called cron?")} The name comes from the Greek <i>chronos</i>, time, and it matches the core concept: a program that does things when the clock says so. {B("Why a janitor job?")} A janitor is the person who tidies the building after hours, and the job does the same for the database: it removes what nobody needs, in the background. {B("Why a token bucket?")} Picture a bucket that slowly fills with tokens; each request must take one token, and when the bucket is empty the request has to wait. {B("Why soft delete?")} The word <i>soft</i> means reversible (the row is only marked), and <i>hard</i> means the row is physically gone. {B("Software or hardware?")} The janitor is a <b>process</b> (software) started by a scheduler on a small server. The rate limiter counters live in the <b>RAM</b> of the shared cache nodes from Step 2, and the scanner is a worker process that makes network calls from an isolated machine. A real-life picture of expiry is a parking meter: you pay for a block of time, the time runs down whether you are watching or not, and when it reaches zero the space is no longer yours.'))
parts.append(photo('sbs_p23_parkingmeter.jpg', 'Real-life photo: a pair of parking meters. The time you pay for runs down on its own, and at zero the space is no longer yours. A link expiry works the same way (photo by Kurt Kaiser, CC0, via Wikimedia Commons).', 420))

parts.append(h2('Expiry: two clocks working together'))
parts.append(p('A link can have an <b>expires_at</b> time (a date and time after which it must stop working). The hard question is not what to store but <b>who enforces it</b> and when. TinyLink uses two layers, the same idea that many caches use (Redis, for example, removes expired keys both when they are read and in a background sweep).'))
parts.append(table(['Layer', 'How it works', 'What it guarantees', 'What it does not do'], [
    ['Lazy check (on every hit)', 'The redirect code compares expires_at with the current time. If the time has passed, it answers 410 Gone and does not redirect.', 'Expiry is exact to the second, even if the janitor is late or has crashed.', 'It does not free any storage; the row is still there.'],
    ['Janitor sweep (every 5 minutes)', 'A job finds rows with expires_at in the past and marks them deleted, 1,000 at a time. It also deletes their cache entries.', 'Dead rows leave the working set within minutes, and the cache is tidy.', 'It is not exact; a row can be a few minutes late. That is fine, because the lazy check covers the gap.'],
    ['Cache TTL (from Step 2)', 'The cache TTL is the smaller of 1 hour and the time left before expires_at.', 'The cache never holds a link beyond its end date.', 'A short-lived link gives a short cache life, so it is read from the database more often.'],
]))
parts.append(img('p2s3_01_lifecycle.png', 'Diagram 1: The states of a link and what each one answers.', '<b>How to read Diagram 1:</b> First, the top row is the normal life: active (redirects with 302), expired (answers 410 Gone), soft-deleted (the row is kept but still answers 410), and hard-deleted (the row is gone, so the answer is 404). Second, the arrows are labelled with what moves a link on: the clock for expiry, the janitor job every 5 minutes, and 30 days of waiting. Third, the red box at the left is a link that was blocked for abuse: it shows a warning page and never redirects. The bars below the picture state the three rules that keep the system honest.'))
parts.append(table(['Who creates the link', 'Default expiry', 'Can the owner change it?', 'Why this choice'], [
    ['Anyone without an account', '2 years from creation', 'No; they can only delete it, using the secret token shown at create time', 'Bounds the growth of anonymous data, which has no owner to ask'],
    ['A user with an account', 'None', 'Yes: from 1 hour to 10 years, or none', 'The owner is known and decides'],
    ['A temporary link', 'The owner picks 1 hour to 30 days', 'Can be extended while active', 'Event links, one-time promotions'],
]))
parts.append(p('These numbers are policy, not physics: a product team can change them without changing the design. What the design must guarantee is only that <b>whatever the policy says, the system enforces it exactly</b> (the lazy check) and <b>cheaply</b> (the janitor).'))

parts.append(h2('Soft delete and hard delete'))
parts.append(p('When an owner presses Delete, the system has two ways to answer. A <b>hard delete</b> removes the row at once. A <b>soft delete</b> sets a deleted_at time and keeps the row, and the redirect code treats a row with deleted_at as gone. TinyLink uses a soft delete first and a hard delete 30 days later. The table shows why.'))
parts.append(table(['Question', 'Soft delete (keep the row for 30 days)', 'Hard delete at once', 'TinyLink choice'], [
    ['The owner deleted the wrong link', 'Can be undone within 30 days.', 'Lost for ever, except in backups.', 'Soft'],
    ['An attacker with a stolen login deletes many links', 'The owner can restore all of them.', 'Everything is lost.', 'Soft'],
    ['Abuse investigation needs the old target', 'The row is still there as evidence.', 'The evidence is gone.', 'Soft'],
    ['Storage cost', 'The row stays 30 more days.', 'The row frees space at once.', 'Soft, because 30 days of dead rows is small'],
    ['Privacy law (erasure on request)', 'Needs a hard purge on a deadline.', 'Meets it directly.', 'Soft, with a purge job inside the legal limit'],
    ['Query cost', 'Every query must remember to filter deleted rows.', 'No filter needed.', 'A partial index that holds only live rows'],
]))
parts.append(p('Two details matter. First, <b>the key is never reused</b>. Step 1 hands out ever-increasing numbers, so a deleted key is never issued again. This is important for safety: if a key could be reissued, an old printed link or an old email would suddenly open someone else\'s page. Second, <b>backups still hold the deleted row</b> until the backup ages out (35 days is a common period). So a purge removes the row from the live database, and the backup copy disappears later. A privacy policy has to say both facts.'))
parts.append(table(['Situation', 'Status code', 'Why this code'], [
    ['The key never existed, or the row was hard-deleted', '404 Not Found', 'We have no record, so we cannot say more. A bot learns nothing from this.'],
    ['The link expired or was deleted by its owner', '410 Gone', 'It existed once and is gone on purpose. A browser or a search engine can forget it.'],
    ['The link was blocked for abuse', 'A warning page (200) or 451/403', 'The visitor deserves an explanation, and a clear message is safer than a silent failure.'],
    ['Too many requests from one client', '429 Too Many Requests, with Retry-After', 'It tells a polite client exactly when to try again.'],
    ['The service is overloaded and sheds load', '503 Service Unavailable, with Retry-After', 'The server says it is the one at fault, not the client.'],
]))

parts.append(h2('The janitor job: tidying in small steps'))
parts.append(p('A scheduler starts the janitor on a timetable. There are three small jobs, not one big one. The table lists them, and the key rule is the same for all: <b>work in small batches, and make every run safe to repeat</b>.'))
parts.append(table(['Job', 'Schedule', 'What it does', 'Batch and pacing', 'Why it is built this way'], [
    ['Expire sweep', 'Every 5 minutes', 'Soft-deletes rows whose expires_at has passed, then deletes their cache entries.', '1,000 rows per batch, pause 50 ms', 'A partial index on expires_at finds them without scanning the table.'],
    ['Purge', 'Once a day, at a quiet hour', 'Hard-deletes rows whose deleted_at is older than 30 days.', '1,000 rows per batch, pause 100 ms', 'A huge delete would fill the replication log and make the replicas lag (Step 2).'],
    ['Reconcile', 'Once a day', 'Samples cache entries and checks them against the database; fixes any that disagree.', 'A random 0.1 percent sample', 'Catches a missed cache delete before its TTL does.'],
]))
parts.append(p('How much work is this? In the worst case every new link expires within a day, so the janitor must remove as many rows as are created: 40 a second on average, or about 3.5 million a day. At 1,000 rows per batch with a pause of 50 milliseconds, one janitor can remove roughly 10,000 to 20,000 rows a second, which is more than 250 times what is needed. The job is not a performance problem. It is a <b>correctness</b> problem: it must run, it must run once, and it must not hurt the live traffic.'))
parts.append(table(['Failure', 'What would go wrong', 'The protection'], [
    ['Two janitors run at the same time', 'They fight over the same rows and double the load.', 'A lease (a lock with an end time) held in the shared cache or the database: only the holder runs, and the lease expires by itself in 10 minutes if the holder dies. Every job is also idempotent (running it twice gives the same result), so a rare double run is harmless.'],
    ['The janitor crashes in the middle', 'Some rows are done, others are not.', 'Each batch is its own transaction, and the next run continues where the data says it should. Nothing depends on remembering progress in memory.'],
    ['A batch fails (the database is busy)', 'The job stops, or hammers the database with retries.', 'Retry with exponential backoff and full jitter: wait a random time between 0 and min(5 minutes, 1 second times 2 to the power of the attempt). After 5 failures stop and alert.'],
    ['The janitor silently stops running', 'Nobody notices for weeks.', 'A dead-man\'s switch: each success writes a timestamp, and an alert fires if there is none for three times the period.'],
    ['The janitor slows the live service', 'Redirect latency rises during the purge.', 'Small batches, pauses, a quiet hour, and a rule that the job stops if the replica lag is more than 2 seconds.'],
]))
parts.append(table(['Way to remove old data', 'How it works', 'Good for', 'Weakness', 'TinyLink'], [
    ['Row-by-row delete in batches', 'A janitor deletes rows found by an index.', 'Expiry dates that are unrelated to creation time.', 'More work for the database; needs pacing.', 'Used'],
    ['Drop a partition', 'The table is split by month, and a whole old month is dropped in one step.', 'Data that expires at a fixed age, such as logs.', 'Our expiry dates are mixed, so a month is rarely all dead.', 'Used for click logs (Step 4)'],
    ['Built-in TTL in the data store', 'The store itself removes rows after a time (some NoSQL stores do this).', 'Simple key-value data.', 'Less control over soft delete, evidence and the cache.', 'Not used for links'],
]))

parts.append(h2('Rate limiting: a fair share for every client'))
parts.append(p('A <b>rate limiter</b> counts the requests of each client and refuses the ones above a limit. The client is identified by something stable: an API key, an account, or, for anonymous users, the network address. The refusal is the HTTP status <b>429 Too Many Requests</b> with a <b>Retry-After</b> header that tells the client how many seconds to wait. The first design question is which counting method to use.'))
parts.append(table(['Method', 'How it works', 'Memory per client', 'Burst behaviour', 'Verdict'], [
    ['Fixed window', 'Count requests in each clock minute; reset at the start of the next.', 'One counter', 'Bad: 20 requests at 12:00:59 and 20 at 12:01:00 give 40 in two seconds.', 'Simple but leaky'],
    ['Sliding window log', 'Keep the time of every request and count those in the last minute.', 'One entry per request', 'Exact.', 'Too much memory for busy clients'],
    ['Sliding window counter', 'Blend the counts of the current and the previous window by how far we are into the window.', 'Two counters', 'Close to exact (an estimate).', 'Good general choice'],
    ['Token bucket', 'A bucket refills at a steady rate; each request takes a token; an empty bucket means refuse.', 'Two numbers: tokens and last refill time', 'Allows a controlled burst, then a steady rate.', 'TinyLink choice'],
    ['Leaky bucket', 'Requests enter a queue that drains at a fixed rate; a full queue overflows.', 'A queue', 'Smooths bursts completely, but adds delay.', 'For outgoing traffic that must be smooth'],
]))
parts.append(img('p2s3_02_tokenbucket.png', 'Diagram 2: A token bucket for one client address.', '<b>How to read Diagram 2:</b> First, the blue box is the bucket of one address. It holds at most 20 tokens, and 8 are left. Second, the refill box on the left adds 10 tokens every minute, so an idle client always gets back to a full bucket. Third, each request on the right takes one token and is allowed (201 Created). When no token is left the answer is 429 with Retry-After, shown in red. The three bars below the picture state what this gives: a burst of 20, a steady 10 a minute, and a state of only two numbers that all six app servers share.'))
parts.append(p('The bucket does not need a timer that adds tokens every second. It stores only the <b>number of tokens</b> and the <b>time of the last refill</b>. When a request arrives, the code computes how many tokens should have been added since the last refill, adds them (up to the capacity), takes one, and saves both numbers. This is one read and one write on the shared cache. Because six servers do this at the same time, the read and the write must be one <b>atomic</b> step (that is, it cannot be interrupted halfway), which in Redis is done with a small server-side script. Without that, two servers could both see 1 token left and both allow a request.'))
parts.append(table(['Endpoint', 'Client key', 'Limit', 'Why this number'], [
    ['Create a link (no account)', 'Network address', 'Refill 10 a minute, burst 20', 'A person makes a few links; a script makes thousands.'],
    ['Create a link (API key)', 'API key', 'Refill 100 a minute, burst 200', 'Paying or known clients get more, and can be asked to slow down by name.'],
    ['Redirect (a normal hit)', 'Network address', 'Soft limit of 100 a second', 'Only to catch scrapers; normal users are far below it. Counted in local memory to avoid a network call on the hot path.'],
    ['Redirect that gives 404', 'Network address', 'Refill 20 a minute, burst 40', 'Stops key guessing (see the section on guessing keys).'],
    ['Delete a link', 'Account', 'Refill 30 a minute', 'Stops a stolen login from wiping everything quickly, and gives time to notice.'],
    ['Report abuse', 'Network address', 'Refill 5 a minute', 'Stops the report button from being used as a weapon.'],
]))
parts.append(table(['Decision', 'Choice', 'Reason'], [
    ['Where the counters live', 'The shared cache from Step 2', 'It is already there and takes about 1 millisecond. Counting in a database would put new load on the slowest part.'],
    ['What if the limiter store is down?', 'Fail open for redirects; for creates, fall back to a stricter limit kept in each server\'s own memory', 'A broken counter must not stop the whole product. But creates are where abuse happens, so they stay limited even when the shared counters are lost.'],
    ['Clients behind one shared address (a school, an office)', 'A cookie or device identifier is added to the key, and signed-in users get a higher limit', 'A limit per address alone punishes innocent people on the same network.'],
    ['Telling the client', '429, Retry-After, and a remaining-requests header on every answer', 'Good clients adapt by themselves; this is cheaper than blocking them.'],
]))

parts.append(h2('Spam and malware: checks in two passes'))
parts.append(p('A short link is a disguise: the visitor sees tinylink.example/xK2p9Qa and has no idea where it goes. So the owner of the service carries a duty, and also a business risk, because a shortener full of phishing gets blocked by browsers and email providers. The design principle is to <b>check cheaply and early, and deeply and later</b>. The cheap checks run inside the create request and the deep scan runs in the background, so no honest user waits for it.'))
parts.append(img('p2s3_03_createpipeline.png', 'Diagram 3: The five gates of the create path and the background scan.', '<b>How to read Diagram 3:</b> First, the top row is the create request passing five gates from left to right. Under each gate is the answer it gives when it refuses (429, 400, 403) or when it lets the link through (201 with the key). Second, gate 5 puts a message on a queue, and a scan worker (bottom right) picks it up after the visitor already has the answer. Third, a link that the scanner finds bad, or that a visitor reports with the report button, goes to the same block step: set the flag, and delete the cache entry. The bars below the picture explain why the cheap gates come first.'))
parts.append(table(['Gate', 'What it checks', 'Cost', 'What it cannot catch'], [
    ['1. Rate limit', 'The client is under its token bucket limit.', 'One cache call, about 1 ms', 'A slow, patient abuser'],
    ['2. Check the URL', 'The scheme is http or https only; length is at most 2,048 characters; no user name or password in the address; the host is not a private or internal address (10.x, 172.16 to 172.31, 192.168.x, 127.x, 169.254.x); it is not a TinyLink address (which would make a loop); the address is cleaned into one standard form.', 'Microseconds', 'A normal-looking address that is harmful'],
    ['3. Blocklist', 'The host or full address is looked up in a local copy of a reputation list, in the style of Google Safe Browsing: the list holds short hash prefixes, and a match is confirmed against the full hash. The list is refreshed every 30 minutes.', 'Microseconds (in memory)', 'A brand-new bad site that is not on any list yet'],
    ['4. Save the row', 'Take a key from Step 1, insert the row with state active, write the cache entry.', 'A few milliseconds', 'Nothing; this is the normal path'],
    ['5. Queue a scan', 'Put the message "scan link 8812345" on a task queue.', 'About 1 ms', 'Nothing yet; the worker does the deep check'],
]))
parts.append(p('The <b>scan worker</b> does the work that is too slow for a request. It fetches the target address, follows at most 5 redirects, reads at most 1 MB with a 5 second timeout, and looks at what it finds: the final address against the blocklist again, a few signatures of phishing pages (a login form on a page that imitates a known brand), and a file type check for downloads. If the result is bad, it blocks the link. Because the worker fetches addresses that a stranger chose, <b>it must be locked down</b>. An attacker could otherwise create a link that points to http://169.254.169.254/ (the address where cloud servers keep their secret credentials) and make our own scanner fetch it. This weakness is called <b>server-side request forgery</b> (SSRF). The defence has four parts: the worker runs on an isolated network with no route to internal systems; it resolves the host name itself and refuses private addresses <i>after</i> resolution (an attacker can make a name resolve to a private address later, which is called DNS rebinding); it limits redirects, size and time; and it has no credentials to steal.'))
parts.append(table(['Property of the queue and worker', 'Choice', 'Reason'], [
    ['Delivery', 'At least once: a message may arrive twice', 'It is the simplest safe choice, and the scan is idempotent (scanning twice is harmless).'],
    ['Retries', 'Exponential backoff with full jitter: wait a random time from 0 to min(5 minutes, 1 second times 2 to the power of the attempt), at most 5 attempts', 'A target site that is slow or down gets time to recover, and the retries of many workers do not arrive at the same moment (a retry storm).'],
    ['A message that always fails', 'After 5 attempts it moves to a dead-letter queue for a human', 'One bad message must never block the queue behind it.'],
    ['A flood of new links', 'The queue grows and the scan is late, but creates are not slowed', 'This is backpressure working as designed: the queue absorbs the burst. An alarm fires if the oldest message is more than 10 minutes old.'],
    ['Time of check and time of use', 'Rescan links when they get many clicks, and every day for the top links', 'A page can be harmless at create time and turned bad later. A viral link deserves a second look.'],
]))
parts.append(table(['Source of the bad news', 'Action', 'Target time'], [
    ['Blocklist hit at create', 'Refuse the create (403).', 'Immediate'],
    ['Scan worker verdict: bad', 'Set state blocked, store the reason, delete the cache entry, write the denied flag from Step 2.', 'Minutes after create'],
    ['A visitor presses Report', 'Count the reports; at 3 different reporters a link is hidden behind a warning page and queued for review.', 'Hidden in minutes, reviewed within a day'],
    ['A legal or partner takedown request', 'A human reviews it, then blocks the link and records the case.', 'Within hours'],
]))
parts.append(p('Notice how little new machinery the block needs. Step 2 already made every redirect check a <b>denied flag</b> after the cache read, and Step 2 already defined how a delete reaches the cache. A block is just a delete with a reason and a warning page. That is why the cache design of Step 2 was worth the care.'))

parts.append(h2('Guessing keys: short keys are public, not secret'))
parts.append(p('Here is a question that many designs miss: can an outsider find other people\'s links by trying keys? With a 7-character base 62 key the space is 62 to the power 7, about 3.5 trillion keys. That sounds enormous, but the number that matters is the <b>share that is in use</b>. If a billion links exist, one random guess is live with a chance of about 0.03 percent. A bot that makes 3,000 guesses a second therefore finds roughly one live link every second, about 70,000 a day. Each find may be somebody\'s private document, a shared photo album, or an unlisted page.'))
parts.append(img('p2s3_04_guessing.png', 'Diagram 4: Guessing a 7-character key compared with a 22-character key.', '<b>How to read Diagram 4:</b> First, the red box on the left is the public key: 3.5 trillion possible keys, a billion in use, so about one guess in 3,000 succeeds, and a fast bot finds a live link every second. Second, the green box on the right is the private key: 22 random characters give about 130 bits of randomness, so the chance of a guess being live is about 1 in 10 to the 30, and the search would take longer than the age of the universe. Third, the bars below the picture add the honest point about rate limiting: it slows one bot but 1,000 addresses still find about 8,000 links a day.'))
parts.append(table(['Property', 'Public link (the default)', 'Private link (an option)'], [
    ['Key', '7 characters, from the key service of Step 1', '22 random characters from a secure random generator, with no counter'],
    ['Uniqueness', 'Guaranteed by the counter and the scramble', 'Almost certain by chance: a clash would take about 2 to the power 65 links'],
    ['Can be enumerated?', 'Yes, with effort and luck; limited by the miss limit', 'No'],
    ['Cost', '7 bytes of key, short to share', '22 bytes of key, long to share (about 40 more bytes in the full address)'],
    ['What we promise the owner', 'Anyone who has or finds the address can open it', 'Anyone who has the address can open it, and finding it is not feasible'],
    ['Where the secret can still leak', 'Everywhere', 'Browser history, server logs, the Referer header, and a forwarded message'],
]))
parts.append(p('The honest statement for the product is: <b>a short link is public, and a private link is only as private as the people who hold it</b>. It is like an unlisted video: anyone with the address can watch. For a document that really is secret, TinyLink should not be the protection at all; the target needs a login. Rate limiting the 404 answers (20 a minute per address) makes bulk guessing slow and noisy, and that is worth having, but it is a speed bump and not a lock.'))

parts.append(h2('Floods and load shedding'))
parts.append(p('Some abuse is not clever, only large. A flood of requests can come from a botnet (thousands of infected machines), and it can aim at the redirect path or at link creation. The defence is in layers, and the cheapest layer is the one furthest from our servers.'))
parts.append(table(['Layer', 'What it stops', 'How', 'TinyLink'], [
    ['Network edge (a CDN or a DDoS provider)', 'Volume floods at the network and transport level', 'The provider has far more capacity than we do and absorbs the traffic, and drops packets that match known attack patterns.', 'In front of the load balancer'],
    ['Web application firewall (WAF)', 'Known bad request patterns and obvious bots', 'Rules on headers, paths, address reputation and request rate, with a challenge (a CAPTCHA or a small proof of work) for suspicious creators.', 'On the create path first'],
    ['Rate limiter (this step)', 'One client using more than its share', 'Token buckets in the shared cache.', 'App tier'],
    ['Load shedding', 'Total demand above total capacity', 'When server CPU or queue depth passes a threshold, refuse the least valuable work first.', 'App tier'],
]))
parts.append(table(['Priority', 'Kind of request', 'What load shedding does at high load'], [
    ['1 (highest)', 'Redirect that hits the cache', 'Always served. This is the product.'],
    ['2', 'Redirect that misses the cache', 'Served while the database has room; then answered from a stale entry if one exists.'],
    ['3', 'Link creation', 'Refused first, with 503 and Retry-After. A user can try again; a visitor who clicked a link will leave.'],
    ['4 (lowest)', 'Click counting and statistics (Step 4)', 'Dropped or delayed. A click count that is a little late is better than a redirect that is late.'],
]))
parts.append(p('The rule behind the table is that <b>a system under stress should choose what to lose</b>, and should not leave the choice to chance. A redirect is the reason the product exists, so it is protected at the cost of everything else.'))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Where it belongs'], [
    ['Every link has a clear life, and expiry is exact to the second.', 'The click count is not recorded at all; a cache hit does no counting.', 'Step 4'],
    ['The database stops growing without bound: dead links are purged.', 'Click logs will be a new, much faster growing table.', 'Step 4'],
    ['One client cannot take more than its fair share of creates.', 'Limits are chosen from reasoning, not from measured traffic.', 'Step 5'],
    ['Bad links are refused at create, scanned later, and blocked within minutes.', 'No scanner is perfect; a new bad site passes until a list or a report catches it.', 'Operations, continuous'],
    ['Short links are honestly public, and private links are unguessable.', 'A single region and a single primary database remain.', 'Step 5'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number', 'Meaning'], [
    ['Rate limiter state', 'About 100 bytes per active client; 1 million active clients is about 100 MB', 'Tiny next to the 48 GB of cache. Idle buckets expire by TTL after an hour.'],
    ['Rate limiter latency', 'One cache call, about 1 millisecond, on creates and on 404 misses only', 'The normal redirect hit is not touched.'],
    ['Janitor work (worst case)', 'About 40 rows a second, 3.5 million rows a day', 'A job that can do 10,000 rows a second; no extra servers needed.'],
    ['Soft-deleted rows kept', '30 days of deletes and expiries; at most about 100 million rows', 'A small share of the 3 TB; the cost of the safety net.'],
    ['Scan queue', '40 messages a second at the peak, one fetch each, about 5 seconds worst case', 'About 200 fetches in flight at most; a pool of 20 to 50 workers.'],
    ['Blocklist in memory', 'A few million hash prefixes, tens of MB per app server', 'A lookup is a hash and a set test, in microseconds.'],
]))
parts.append(p('All numbers are illustrative and follow the estimate of the problem note. The limits in the tables are starting values to be tuned on real traffic; Step 5 will check that they do not hurt honest users during the load test.'))

parts.append(h2('Check your understanding'))
parts.append(p('1. The janitor job crashes and does not run for six hours. Which of the two expiry layers still protects the visitor, and what is the only cost?<br>2. A user presses Delete and, ten seconds later, asks to restore the link. Walk through what the system does for a soft delete, and what it could not do with a hard delete.<br>3. Explain why a fixed window limit of 20 requests a minute can still let 40 requests through in two seconds, and how a token bucket changes that.<br>4. Your scan worker fetches addresses from strangers. Name the attack that this opens, give one example target, and list two defences.<br>5. A customer wants a "secret" short link for a contract. Why is a 7-character key the wrong tool, what do you offer instead, and what do you tell the customer it still does not protect against?'))

parts.append(h2('Case Study 2 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The key', 'Base 62, three key methods, collisions, key service with blocks, scramble', 'Written'],
    ['2', 'The read path', 'Cache, read replicas, 301 against 302, hot keys, cache stampede', 'Written'],
    ['3', 'Time and abuse', 'Expiry, soft and hard delete, cleanup jobs, rate limiting, spam and malware checks', 'Written'],
    ['4', 'Counting clicks', 'Write contention, asynchronous counting, analytics pipeline', 'Planned'],
    ['5', 'Ship and prove', 'Load test for 12,000 reads a second, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 2 Step 3</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
