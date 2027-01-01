"""Builds the HTML of the Case Study 4, Step 1 (polling).

Output: p4_step1.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p4_step1.html'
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
parts.append('<h1>Case Study 4, Step 1: Polling. Asking Again and Again, Long Polling and the Cost of Waiting</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} PingChat, chat and messaging &nbsp;|&nbsp; {B("Step:")} 1 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.5b.1', 'Request-response pattern: a phone asks, the server answers, and the server can never speak first.'),
    ('Fundamentals', '1.5b.3', 'Short polling against long polling: the two ways to get news without an open line, and the home of both in this series.'),
    ('Fundamentals', '1.5b.9', 'Stateful against stateless backends: a held request is the first piece of state that a chat server must keep.'),
    ('Fundamentals', '1.0.6', 'Real-time and streaming networking: why polling is only a trick, and what a real open line changes.'),
    ('Fundamentals', '1.8.1', 'SQL, ACID, indexing and query performance: the index on (chat, message id) that makes one poll cheap.'),
    ('High-Level Design', '2.1.3', 'Latency, throughput and tail latency: the delay of a message is a design choice, not an accident.'),
    ('High-Level Design', '2.1.4', 'Back-of-the-envelope capacity math: 4 million requests a second is the number that ends short polling.'),
    ('High-Level Design', '2.4.1', 'Multi-tier caching: a per-user marker in memory that answers "anything new?" without touching the database.'),
    ('High-Level Design', '2.7.1', 'Metrics: the share of empty polls and the delay of delivery, the two numbers that judge this step.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('The problem note ended with a first design: three tables (messages, chats, chat members) and a phone that asks every 5 seconds, "give me everything newer than the last message I have". It worked for ten test users. This step takes that design seriously. We give it its proper name, <b>short polling</b>, we make it as cheap as it can be, we measure it, and then we try the cleverer version, <b>long polling</b>. At the end we find the exact point where both stop working. That point is the reason Step 2 exists.'))
parts.append(p(f'{B("Key idea:")} with polling, <b>the phone does all the work of staying in touch</b>. The server never starts anything. It only answers. So the cost of a chat is not the messages (which are few) but the <i>questions</i> (which are endless): every connected phone asks again and again, whether or not anything happened. A shorter wait between questions means a faster chat and a bigger bill. Long polling cuts the empty questions by letting the server hold each question until there is news. (That is, polling does not remove the need for an open line. Long polling only hides it inside a request.)'))

parts.append(h2('What breaks in the design after the problem note'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['A message arrives up to 5 seconds late', 'The phone only looks every 5 seconds.', 'Ask more often (costly) or let the server hold the question.', 'The interval trade-off'],
    ['The database is busy answering "nothing new"', '98 percent of polls return an empty list.', 'A cheap check in memory before any database read.', 'Making each poll cheaper'],
    ['4 million requests a second for 20 million phones', 'Each phone asks every 5 seconds, all day.', 'Long polling cuts the requests to about 670,000 a second.', 'Long polling'],
    ['Waiting requests eat memory and threads', 'Each held request keeps a connection and its state.', 'An event-driven server, not a thread for each request.', 'What a held request costs'],
    ['After an outage all phones return at once', '20 million phones retry in the same few seconds.', 'Retry with random delay (jitter); a real open line in Step 2.', 'The wall'],
]))

parts.append(h2('History: asking again and again'))
parts.append(p('The web was built on one rule: the browser asks and the server answers. The first version of HTTP (around 1991) had no way for a server to speak first, and for fifteen years nobody minded, because pages did not change after they loaded. In 2005 the word <b>Ajax</b> named a new habit: a page could ask the server for small pieces of data in the background, without a reload. At once people used it for news: "has anything changed?", every few seconds. This is <b>short polling</b>. In 2006 Alex Russell gave the cleverer trick a name, <b>Comet</b>: the server keeps the request open and answers only when it has something. Many call this <b>long polling</b>, or a <i>hanging GET</i>. Early web chat in Gmail (2006) and Facebook (2008) used this idea, and the open XMPP chat protocol had a standard way to carry itself over HTTP in the same style (called BOSH). The browsers then got a proper open line, WebSocket, in 2011, and long polling became a fallback. The dates are from memory and presented as illustrative.'))
parts.append(p(f'{B("Why is it called polling?")} The word comes from an old word for a head. A <i>poll</i> counted heads: in an election, an officer asked each voter in turn what they chose. The name matches the core concept: the system asks each phone, one by one and again and again, "do you have an answer for me?" {B("Why is the other kind called long?")} Only because the request lasts long. The server holds it for tens of seconds instead of answering in a few milliseconds. {B("Software or hardware?")} Polling is <b>software</b>: a timer on the phone and a query on the server. It runs on <b>hardware</b>: phone radios, network links and servers, and the radio is the costly part, because every poll wakes the phone\'s radio and drains its battery. A real-life picture is checking the mailbox. Short polling is walking to the mailbox every 5 minutes, even though the post comes once a day. Long polling is standing at the post office counter and not leaving until your letter arrives.'))
parts.append(photo('sbs_p4_2_waiting_mail.jpg', 'Real-life photo: people waiting outside the post office in Hinesville, Georgia (Jack Delano, Farm Security Administration / Office of War Information, public domain, via Wikimedia Commons). Standing at the door until the mail arrives is long polling. Walking back every few minutes to check is short polling.', 380))

parts.append(h2('Short polling, step by step'))
parts.append(p('Short polling has one loop on the phone and one query on the server. The words in brackets name each part of the design.'))
parts.append(img('p4s1_01_short.png', 'Diagram 1: Short polling, a phone that asks every 5 seconds.', '<b>How to read Diagram 1:</b> First, the top lane is the phone. Every 5 seconds it asks "any news?" (the five boxes). Second, the arrows go down to the server lane and carry the answer back: grey ones are empty, the green one carries a message. Third, the red dot shows when the message really arrived, at 11 seconds. It had to wait 4 seconds for the next question. That wait is the delay of short polling.'))
parts.append(table(['Step', 'What happens', 'Software or hardware', 'Cost for one poll'], [
    ['1. Timer fires', 'The phone wakes its radio and builds a request with its token and the id of the last message it has.', 'A timer in the app; the phone radio (hardware) powers up', 'About 500 bytes out, plus a battery cost'],
    ['2. Server checks the user', 'The server verifies the token and finds the user.', 'A web server (software) on a server computer', 'One token check, about 0.1 ms of CPU'],
    ['3. Server looks for news', 'The server asks: any message in this user\'s chats with an id above the last one?', 'A query on messages and chat_members (the database, on disk and memory)', 'One indexed query, about 1 ms'],
    ['4. Server answers', 'It sends back an empty list, or the new messages.', 'A web response over the network', 'About 300 bytes when empty'],
    ['5. Phone waits', 'The phone sleeps until the timer fires again.', 'A timer; the radio can sleep', 'Zero while waiting'],
]))
parts.append(table(['Version of the question', 'How it looks', 'Good', 'Bad'], [
    ['Ask for everything new', 'SELECT m.* FROM messages m JOIN chat_members c ON c.chat_id = m.chat_id WHERE c.user_id = ? AND m.message_id > ? ORDER BY m.message_id', 'Short and correct; the cursor (last id) prevents repeats.', 'A user in 300 chats makes the database check 300 chats on every poll, even when nothing is new.'],
    ['Ask a per-user marker first', 'GET last_message_id for this user from a cache; if it equals the phone\'s id, answer "nothing" and stop.', 'An in-memory lookup of a few microseconds; 98 percent of polls end here.', 'A cache to keep correct: every new message must bump the marker of every receiver.'],
    ['Ask only when the marker moved', 'Read the database only when the marker is higher than the phone\'s id.', 'The database sees only the 1 to 2 percent of polls that carry news.', 'The marker and the data can disagree for a moment; the phone just asks again.'],
]))
parts.append(p('The third row is what a real short-polling system does, and it is also the first appearance of an idea that returns in every step: <b>do a cheap check before the expensive work</b>. (By this I mean: a cache key that says "nothing changed" costs a few microseconds, while the query that finds the news costs a thousand times more, so ask the key first.)'))

parts.append(h2('The interval trade-off'))
parts.append(p('How often should a phone ask? There is no right answer, only a trade between three costs: the <b>delay</b> of a message, the number of <b>requests</b> the servers must answer, and the <b>battery</b> of the phone. The table uses 20 million connected phones and an average request plus answer of 800 bytes. All numbers are illustrative.'))
parts.append(table(['Interval', 'Requests a second (20 million phones)', 'Average delay', 'Worst delay', 'Share of empty polls', 'Network traffic'], [
    ['1 second', '20 million', '0.5 s', '1 s', '99.7 percent', 'About 16 GB a second'],
    ['5 seconds', '4 million', '2.5 s', '5 s', '98.5 percent', 'About 3.2 GB a second'],
    ['15 seconds', '1.3 million', '7.5 s', '15 s', '95.6 percent', 'About 1.1 GB a second'],
    ['60 seconds', '333,000', '30 s', '60 s', '82.6 percent', 'About 270 MB a second'],
]))
parts.append(p('Read the table from the bottom. At 60 seconds the servers are comfortable, but a message waits 30 seconds on average, which is not a chat any more, it is email. At 1 second the delay is acceptable, but the system must answer 20 million requests a second, and 99.7 percent of them say nothing. The 5 second row (the first design) answers 4 million requests a second to deliver about 58,000 real messages a second. So <b>no interval gives both a fast and a cheap chat</b>. Short polling makes the delay and the cost move in opposite directions, and that is its basic flaw. The share of empty polls is the number to watch, because every empty poll is a request that carried no value but still cost a connection, a token check, a cache lookup and a radio wake-up.'))

parts.append(h2('Making each poll cheaper'))
parts.append(p('Before giving up on short polling, a good engineer tries to shrink each poll. The table lists the usual tricks, in the order they are worth doing.'))
parts.append(table(['Trick', 'What it does', 'What it saves', 'What it costs'], [
    ['Cursor with an index', 'The phone sends the last message id; the server reads only newer rows through the index on (chat, message id).', 'Each query reads a few rows, not the whole chat.', 'The client must store the cursor and survive reinstalls.'],
    ['Per-user marker in memory', 'A cache key holds the newest message id for each user; the poll compares two numbers.', '98 percent of polls never touch the database.', 'Every send must update the marker of every receiver.'],
    ['HTTP 304 Not Modified', 'The server answers with no body when the marker has not moved.', 'About 300 bytes become about 100 bytes.', 'Headers still dominate the size.'],
    ['Backoff when idle', 'If nothing came for a while, the phone slows its polling (5 s, then 15 s, then 60 s).', 'Idle phones in pockets cost little.', 'The first message after a quiet hour is late.'],
    ['Jitter on the timer', 'Each phone adds a random few hundred milliseconds to its interval.', 'Spreads the load so 20 million phones do not ask in the same second.', 'None worth mentioning.'],
    ['Push to wake the app', 'The phone maker\'s push service tells a sleeping app to poll now.', 'No polling at all while the app is closed.', 'Needs a push provider; the message text must not travel in it (privacy).'],
]))
parts.append(p('With the marker, 4 million polls a second become 4 million fast memory lookups on a small cache cluster (about 40 nodes at 100,000 lookups a second each) and only about 58,000 database queries a second. That is workable, and it shows why short polling survives in many small products. It does not remove the 4 million requests, the headers, the token checks, the load balancer work or the radio wake-ups. Those are the costs of <i>asking</i>.'))

parts.append(h2('Long polling'))
parts.append(p('Long polling changes one thing: <b>the server does not answer an empty question</b>. It holds the request open. When a message arrives for that user, the server answers at once with the message. If nothing arrives within a limit, say 30 seconds, the server answers with an empty list so that the connection does not die silently. In both cases the phone sends the next request <i>immediately</i>, so a question is almost always waiting at the server.'))
parts.append(img('p4s1_02_long.png', 'Diagram 2: Long polling, a request held until news arrives.', '<b>How to read Diagram 2:</b> First, the top lane is the phone. Request 1 is a long blue box: the phone has asked and is waiting, and nothing is sent in the meantime. Second, the red dot is the arrival of a message at the server, at 11 seconds. Third, the green arrow shows the answer going back at once, and request 2 starts in the same instant. The delay is a few milliseconds, and the 4 empty polls of Diagram 1 are gone.'))
parts.append(table(['Step', 'What the server does', 'Software or hardware', 'Detail that matters'], [
    ['1. Receive', 'Accept the request with the last message id.', 'A web server (software)', 'If newer messages already exist, answer at once and skip the wait.'],
    ['2. Register', 'Remember "this user is waiting, on this connection".', 'A table of waiting requests in server memory', 'This is the first state the server must keep (a held request).'],
    ['3. Wait', 'Do nothing until a message arrives or the timer ends.', 'An event loop; the connection and about 10 KB of memory stay open', 'The wait is idle, so it costs no CPU.'],
    ['4. Wake up', 'A new message for this user triggers the answer.', 'A signal from the send path to the right server', 'The sender may be handled by another server, so a message must be routed to the one that holds the waiting request.'],
    ['5. Answer', 'Send the messages and close the request.', 'The network', 'The phone must reconnect at once.'],
    ['6. Time out', 'After 30 seconds, answer with an empty list.', 'A timer on the server', 'Must be shorter than the idle limit of any load balancer or proxy in the path (often 60 seconds).'],
]))
parts.append(p(f'{B("The gap problem.")} Between the answer and the next request there is a small gap (a few tens of milliseconds, or seconds on a bad mobile network). A message that arrives in the gap finds no waiting request. It is not lost, because the phone sends its last message id with the next request and the server returns everything newer, but only if the system stores messages first and delivers afterwards. This rule, <b>store, then notify</b>, is the foundation of reliable delivery, and Step 4 builds on it.'))

parts.append(h2('What a held request costs'))
parts.append(p('The empty questions are gone, but something else has appeared: 20 million requests are now <i>waiting</i> on the servers at the same moment. The server has to keep each of them. How the server keeps a waiting request decides whether this design is possible at all.'))
parts.append(table(['Server style', 'How it holds a waiting request', 'Memory for one', 'For 20 million', 'Verdict'], [
    ['One thread per request', 'A whole operating system thread sleeps while it waits.', 'About 1 MB of stack', 'About 20 TB', 'Impossible at this scale'],
    ['Thread pool with blocking calls', 'Threads are shared, but each waiting request still needs one.', 'The pool runs out within seconds', 'Not applicable', 'Fails first under load'],
    ['Event loop (non-blocking)', 'One thread watches thousands of connections and wakes the right one.', 'About 10 KB of state', 'About 200 GB across 250 servers', 'The only workable style'],
]))
parts.append(p('The event loop is the same idea that lets one cashier serve many customers who each go away to think: the cashier does not stand next to a thinking customer, but is called back when the customer is ready. It makes 100,000 waiting requests on one server possible. It also means the server is now <b>stateful</b> (that is, it remembers who is waiting on it between requests). This is a real change from the stateless servers of FoodTown, where any server could answer any request. Here, the server that holds a user\'s waiting request is the one that must be told when a message arrives, and finding it is the subject of Step 2.'))

parts.append(h2('A worked example'))
parts.append(p('Ana sends "Lunch?" to Ben at 10:00:02. Ben\'s phone is connected. The table follows that one message through three designs. Ben\'s last poll under short polling happened at 10:00:00 and the interval is 5 seconds.'))
parts.append(table(['Time', 'Short polling (5 s)', 'Long polling (30 s hold)'], [
    ['10:00:00', 'Ben\'s phone asks, gets an empty list.', 'Ben\'s phone has a request waiting at the server since 09:59:50.'],
    ['10:00:02', 'Ana sends. The server stores the message and moves Ben\'s marker.', 'Ana sends. The server stores the message and finds Ben\'s waiting request.'],
    ['10:00:02.05', 'Nothing happens for Ben yet.', 'The server answers Ben\'s waiting request with "Lunch?". Ben sees it.'],
    ['10:00:02.06', 'Nothing.', 'Ben\'s phone sends the next waiting request.'],
    ['10:00:05', 'Ben\'s phone asks, sees the changed marker, reads the message. Delay: 3 seconds.', 'Nothing (the request is waiting).'],
    ['Result', 'Delivered after 3 seconds, with 1 wasted poll before.', 'Delivered after about 50 ms, with no wasted poll.'],
]))
parts.append(p('The example hides one more difference. Under short polling the server does no work for Ben between polls, so a crash of one server costs nothing. Under long polling, the server holds Ben\'s waiting request. If that server crashes, Ben\'s request is gone, and Ben\'s phone only finds out when the connection breaks and it reconnects (at once, to another server). A message that arrived in between is safe in the database, and the cursor fetches it. So the crash costs a delay, not a lost message, but only because the rule "store, then notify" was followed.'))

parts.append(h2('Measuring the designs'))
parts.append(img('p4s1_03_cost.png', 'Diagram 3: Requests per second for 20 million connected phones.', '<b>How to read Diagram 3:</b> First, each bar is one design, on a log scale, so each step down is about five times fewer requests. Second, the top bar is short polling every second at 20 million requests a second, and the second bar is the 5 second design of the first note at 4 million. Third, the last two bars show long polling and an open-line heartbeat at the same 670,000 a second. Their counts are equal, but a long poll is a full request of about 800 bytes, while a heartbeat on an open line is a tiny frame of a few bytes.'))
parts.append(table(['Design', 'Requests a second', 'Average delay', 'Servers needed (illustrative)', 'Database reads a second', 'Verdict'], [
    ['Short poll, 5 s, no cache', '4 million', '2.5 s', 'About 400 web servers and 200 database nodes', '4 million', 'Fails: the database cannot answer'],
    ['Short poll, 5 s, with marker', '4 million', '2.5 s', 'About 400 web servers and 40 cache nodes', '58,000', 'Works, at high cost and with late messages'],
    ['Short poll, 1 s, with marker', '20 million', '0.5 s', 'About 2,000 web servers', '58,000', 'Fast but far too costly'],
    ['Long poll, 30 s hold', 'About 670,000', 'About 50 ms', 'About 250 event-loop servers', '58,000', 'Works; the best of this step'],
]))
parts.append(p('The long polling design is the winner of this step: delay of milliseconds, a sixth of the requests, and servers that can be sized by memory. But look at what it has not removed: 670,000 full requests a second, each carrying about 800 bytes of headers and a token to check (about 540 MB a second of headers alone), and one connection per phone that the server must hold in memory. Long polling is already an <b>open line</b>, disguised as a request. The next step removes the disguise.'))

parts.append(h2('The wall'))
parts.append(p('Long polling is good, and some of the biggest chat systems of the 2000s ran on it. It still has limits that no tuning removes. Each limit has a number, so we can see which one ends the design first.'))
parts.append(table(['Limit', 'Why it happens', 'Number (illustrative)', 'What fixes it'], [
    ['One direction only', 'The held request carries news down. Sending a message is a separate request.', '2 connections in use for a busy chat, and every send pays a full request', 'A two-way open line (Step 2)'],
    ['Header and token cost', 'Each reconnect repeats about 800 bytes of headers and a token check.', '670,000 token checks and 540 MB a second of headers', 'Authenticate once for a whole connection'],
    ['The gap after every answer', 'The phone must reconnect after each message, and a burst of 10 messages makes 10 round trips.', 'Up to 10 extra requests for a busy group chat', 'A line that stays open'],
    ['The reconnect storm', 'After an outage or deploy, 20 million phones retry together.', '20 million requests in a few seconds', 'Jitter now; connection draining in Step 8'],
    ['Proxies and idle limits', 'Load balancers, mobile networks and corporate proxies drop idle connections or buffer responses.', 'Hold times of 25 to 55 seconds, with surprises', 'Heartbeats on a real open line'],
    ['Battery', 'Each reconnect wakes the phone radio.', 'A radio wake-up every 30 seconds, all day', 'One long-lived connection with cheap heartbeats'],
]))
parts.append(p('None of these limits is fatal for a small product. Together they say that if the system needs <b>two-way, instant, cheap and always on</b> for 20 million phones, the request-response shape is wrong. A chat needs a line, not a series of questions. Step 2 builds it.'))

parts.append(h2('When polling is the right answer'))
parts.append(table(['Situation', 'Why polling works', 'Which kind'], [
    ['A small internal tool with a few hundred users', 'No scale problem, and the simplest code wins.', 'Short polling'],
    ['A status that changes rarely (a build, an order, a job)', 'A slow poll costs almost nothing.', 'Short polling, with backoff'],
    ['A corporate network that blocks WebSocket', 'Plain HTTP always gets through.', 'Long polling as a fallback'],
    ['An old browser or a restrictive proxy', 'Long polling is the oldest and most compatible trick.', 'Long polling as a fallback'],
    ['A server behind a simple load balancer with no sticky routing', 'Each request is independent.', 'Short polling'],
]))
parts.append(p('Most chat libraries still include long polling as a <b>fallback transport</b> (that is, a second way that is used when the first one is blocked). PingChat will do the same, so what is written in this step stays in the final design, as the second choice and not as the first.'))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Problem from the problem note', 'Status after Step 1', 'Where it is handled'], [
    ['Messages arrive up to 5 seconds late', 'Fixed by long polling, with a delay of milliseconds.', 'This step'],
    ['The database is busy with empty questions', 'Fixed by the marker in memory.', 'This step'],
    ['4 million requests a second', 'Cut to about 670,000 a second, but not gone.', 'Step 2'],
    ['Two-way instant, cheap lines', 'Not fixed: each send is a separate request.', 'Step 2'],
    ['Which server holds which user', 'New problem: a waiting request lives on one server.', 'Step 2'],
    ['Order of messages in a chat', 'Not touched: a global counter gives order only by accident.', 'Step 3'],
    ['Retries, duplicates and offline phones', 'Only the cursor idea is in place.', 'Step 4'],
    ['Groups, presence, encryption', 'Not touched.', 'Steps 5 to 7'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Short polling, 5 s, with marker', 'About 400 web servers and 40 cache nodes, and 3 database nodes', 'About 150,000 dollars a month at 20 million connected phones.'],
    ['Long polling, 30 s hold', 'About 250 event-loop servers, 20 cache nodes and 3 database nodes', 'About 85,000 dollars a month.'],
    ['Network traffic of long polling', 'About 540 MB a second of headers', 'A large part of the bill, and it disappears with a real open line.'],
    ['Delay of a message', 'About 50 ms', 'Meets the 200 ms goal.'],
    ['Limit that no tuning removes', 'One connection and about 800 bytes of overhead per request', 'The reason for the next step. Step 8 compares the cost of the final design.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. A product has 5 million connected phones that poll every 10 seconds. How many requests a second do the servers answer, and what is the average delay of a message? If 1 percent of polls carry a message, how many polls are empty?<br>2. Explain in two sentences why a shorter polling interval makes both the delay and the cost move in opposite directions.<br>3. Why must a long-polling server follow the rule "store the message first, then notify the waiting request"? What goes wrong if it notifies first?<br>4. A teammate says "long polling is just like WebSocket, so we are done". Using the numbers in this step, name two things that are still wrong.'))

parts.append(h2('Case Study 4 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'Polling', 'Short polling, long polling, the cost of waiting, the wall', 'Written'],
    ['2', 'Persistent connections', 'WebSocket gateways, connection state, routing a user to a gateway', 'Planned'],
    ['3', 'Order', 'Message ids, per-chat sequence numbers, one writer per chat, message storage', 'Planned'],
    ['4', 'Delivery', 'Acknowledgements, retries, duplicates, offline sync, push fallback', 'Planned'],
    ['5', 'Groups', 'Group membership, fan-out through queues, large groups', 'Planned'],
    ['6', 'Presence', 'Online, typing and last seen at low cost', 'Planned'],
    ['7', 'End-to-end encryption', 'Keys, key exchange, what the server can and cannot see', 'Planned'],
    ['8', 'Ship and prove', 'Kubernetes layout, connection soak test, failure drills, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 4 Step 1</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
