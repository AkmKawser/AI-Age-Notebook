"""Builds the HTML of the Case Study 4 problem note (PingChat, chat and messaging).

Output: p4_problem.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p4_problem.html'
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
parts.append('<h1>Case Study 4, Problem Note: PingChat. Chat and Messaging</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} PingChat, chat and messaging &nbsp;|&nbsp; {B("Note:")} Problem note, before Step 1 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this note uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Fundamentals or High-Level Design). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.1.3', 'Requirements engineering: what PingChat must do, and how well, before any design.'),
    ('Fundamentals', '1.0.6', 'Real-time and streaming networking: why a chat needs a line that stays open.'),
    ('Fundamentals', '1.5b.3', 'Short polling against long polling: the first, simple way to get news to a phone.'),
    ('Fundamentals', '1.5b.4', 'Push and WebSockets: the open line that the rest of the project is built on.'),
    ('High-Level Design', '2.1.4', 'Back-of-the-envelope capacity math: turning 50 million users into connections and servers.'),
    ('High-Level Design', '2.3.1', 'Choosing a database: why the first choice is two plain tables, and what would change it.'),
    ('High-Level Design', '2.8.5', 'The real-time chat case study (WhatsApp, Discord): the whole problem, and its home project is this one.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('FoodTown, Case Study 1, taught the basics of growth. TinyLink, Case Study 2, showed a read machine. ChirpLine, Case Study 3, showed a feed, where <b>one post must reach many people within seconds</b>, and where a few seconds of delay is fine. Case Study 4 is a different kind of problem again. A chat is a <b>conversation</b>: two or more people write to each other, and each message must show up on the other phone in a fraction of a second, in the right order, and never twice. A feed asks the server to prepare pages. A chat asks the server to <b>reach into a phone</b>, and a server normally cannot do that.'))
parts.append(p(f'{B("Key idea:")} the series teaches a topic in full once, in its home project, and every other project shows only the difference. So this project does not explain caches, queues or sharding again. It links to the earlier projects and writes only what is new for a chat: <b>persistent connections</b>, <b>gateways</b>, <b>per-chat order</b>, <b>delivery receipts</b>, <b>offline sync</b>, <b>presence</b> and <b>end-to-end encryption</b>. (That is, if you read the first three projects, this one adds exactly the ideas that a live conversation needs.)'))

parts.append(h2('History: why chat systems exist'))
parts.append(p('Real-time text is older than the web. In 1988 Jarkko Oikarinen, a student in Finland, wrote <b>IRC</b> (Internet Relay Chat), where many people shared rooms through relay servers. In 1992 the first <b>SMS</b> text message was sent on a phone network, with the words "Merry Christmas". In 1996 <b>ICQ</b> and in 1997 <b>AOL Instant Messenger</b> brought one-to-one chat to ordinary home users, and in 1999 the open <b>XMPP</b> protocol (first called Jabber) tried to standardize it. Smartphones changed the scale. <b>WhatsApp</b> was started in 2009 by Jan Koum and Brian Acton, and it was built on an Erlang server (ejabberd) that was famous for holding about two million connections on one machine. In 2011 the <b>WebSocket</b> standard (RFC 6455) gave browsers a proper open line, and in 2013 and 2015 Slack and Discord showed team and community chat at large scale. In 2016 WhatsApp turned on end-to-end encryption for every chat, using the Signal protocol. The dates and numbers are from memory and presented as illustrative.'))
parts.append(p(f'{B("Why is it called chat?")} The word comes from the old English <i>chatten</i>, to talk in a light, quick way. The name matches the core concept: short messages, back and forth, with no waiting. {B("Why is it called a gateway?")} A gateway is a gate where outside traffic enters a protected place. In PingChat the <i>gateway servers</i> are the gates that hold the open lines to phones, and nothing else is allowed to talk to a phone directly. {B("Software or hardware?")} PingChat is <b>software</b>: gateways, services and tables. It runs on <b>hardware</b>, ordinary servers whose memory holds the open connections. A real-life picture is a telegraph office. Each operator keeps a line to the next office open all day, takes a message in, and taps it out to the right line. The operator does not decide what to say. The operator only keeps the line and passes the message along in the order received, which is exactly a gateway.'))
parts.append(photo('sbs_p4_1_telegraph.jpg', 'Real-life photo: telegraph operators at work in the Tokyo Central Telegraph Office (NTT Public Corporation, public domain, via Wikimedia Commons). Each operator holds one open line and relays messages in order. A PingChat gateway holds 100,000 such lines.', 380))

parts.append(h2('The requirements'))
parts.append(p('A design starts with questions, and the answers are written down as <b>requirements</b> (that is, a list of what the system must do, and how well). We split them in two. <b>Functional</b> requirements are the features. <b>Non-functional</b> requirements are the qualities: speed, order, loss, size. A requirement is useful only if it can be tested, so each quality gets a number.'))
parts.append(table(['Kind', 'Requirement', 'In plain words'], [
    ['Functional', 'Send a text message to one person or to a group of up to 1,000 people.', 'The core of the product.'],
    ['Functional', 'Receive messages live when the app is open, and on return when it was closed.', 'Nothing is missed while a phone is offline.'],
    ['Functional', 'See sent, delivered and read marks on my messages.', 'The two grey ticks and the blue ticks.'],
    ['Functional', 'See who is online and who is typing.', 'Presence: a small live signal.'],
    ['Functional', 'Open the same chats and history on a second device.', 'Phone and laptop agree.'],
    ['Non-functional', 'A message reaches an online receiver in under 200 ms for 99 percent of sends.', 'Speed: a chat must feel instant.'],
    ['Non-functional', 'Messages in one chat are shown in the same order to everyone.', 'Order: an answer never appears before its question.'],
    ['Non-functional', 'Never lose a message that was accepted, and never show one twice.', 'Durability and no duplicates.'],
    ['Non-functional', 'Availability of 99.9 percent for sending and receiving.', 'About 43 minutes of downtime a month is allowed.'],
    ['Non-functional', 'Only the sender and the receivers can read a message, not the server.', 'End-to-end encryption.'],
    ['Out of scope here', 'Voice and video calls, stories, huge public channels, bots, search.', 'Calls and large channels are different problems.'],
]))
parts.append(p('Notice the two promises that fight each other. A fast chat wants the server to hand the message over the moment it arrives, so it must hold a line to every phone. A cheap system wants to hold as little as possible, because every line costs memory all day. The whole project is the search for the cheapest way to keep 20 million lines open and still deliver in under 200 ms.'))

parts.append(h2('The numbers'))
parts.append(p('Before choosing any technology we estimate the load. This is called a <b>back-of-the-envelope</b> estimate, because it is rough arithmetic that fits on the back of an envelope. The goal is not an exact number. The goal is to know the <i>size of the problem</i>: tens, thousands or millions. All figures are illustrative.'))
parts.append(img('p4_02_numbers.png', 'Diagram 1: The estimate chain, from users to open connections.', '<b>How to read Diagram 1:</b> First, the top row is traffic. Fifty million daily users send about 23,000 messages a second on average, and about 70,000 at the daily peak. About 20 million phones are connected at the same moment. Second, the bottom row is the hardware. One gateway holds 100,000 lines, so about 250 gateways are needed with room to spare. Third, the two red boxes show the traps: keeping 20 million lines alive costs about 670,000 heartbeat pings every second, and one message to a group of 1,000 people costs 1,000 deliveries.'))
parts.append(table(['Question', 'Working', 'Answer'], [
    ['Messages per second', '50 million users times 40 messages a day, divided by 86,400 seconds', 'About 23,000 a second'],
    ['Peak messages', 'Peak is about 3 times the average', 'About 70,000 a second'],
    ['Connected phones', 'About 40 percent of daily users are connected at any moment', 'About 20 million'],
    ['Gateway servers', '20 million lines divided by 100,000 lines per gateway is 200, plus about 25 percent room', 'About 250 gateways'],
    ['Memory for lines', '10 KB per connection times 20 million', 'About 200 GB, or 1 GB per gateway'],
    ['Heartbeats', 'Each line sends a small "still here" ping every 30 seconds: 20 million divided by 30', 'About 670,000 pings a second'],
    ['Deliveries per second', 'Messages are a mix of one-to-one and groups: about 2.5 receivers per message, 23,000 times 2.5', 'About 58,000 a second, 175,000 at peak'],
    ['Cost of polling instead', 'If each phone asked "anything new?" every 5 seconds: 20 million divided by 5', 'About 4 million requests a second, almost all empty'],
    ['Message storage', '2 billion messages a day times 100 bytes (text and ids): 200 GB a day', 'About 73 TB a year, 365 TB in five years, before copies'],
]))
parts.append(p('Four decisions already fall out of this table. <b>Polling</b> costs 4 million requests a second that mostly return nothing, which is far too wasteful. <b>Open lines</b> cost only about 1 GB of memory per gateway, which is cheap, but the heartbeat traffic and the loss of a whole gateway (100,000 phones reconnecting at once) are the real risks. <b>Storage</b> grows by 200 GB a day, so the message table must be sharded. <b>Groups</b> are bounded by 1,000 members, unlike the celebrity in Case Study 3, so a plain fan-out is enough, but it still needs care. The two numbers to hold on to for the soak test in Step 8 are 20 million open connections and the 100,000 phones that reconnect when one gateway dies.'))

parts.append(h2('The API'))
parts.append(p('PingChat has two kinds of interface. The first is a <b>persistent connection</b> (that is, one open line per phone, over which both sides can send events at any time) for everything live. The second is an ordinary <b>REST API</b> (a set of web addresses and verbs) for things that are not live: sign-in, creating a group, and loading history. The history call uses a <b>cursor</b> (a marker that says "continue after this message"), the same idea as ChirpLine, here counted in a per-chat sequence number.'))
parts.append(table(['Call or event', 'What it does', 'Success answer', 'Typical errors'], [
    ['connect  (WebSocket, with a token)', 'Opens the long-lived line for this phone.', 'Connected, with the last sequence number the server has for each chat.', '401 bad token, 429 too many reconnects'],
    ['send  { chatId, clientMsgId, body }', 'Sends a message over the open line.', 'ack with the server message id and its number in the chat.', 'Rejected: not a member, body too long'],
    ['deliver  (server to phone)', 'Pushes a new message to every receiver.', 'The phone replies delivered.', 'Phone offline: kept for sync and push'],
    ['read  { chatId, upToSeq }', 'Marks messages as read.', 'Receipt forwarded to the sender.', 'None normally'],
    ['POST /chats  { members: [...] }', 'Creates a group chat.', '201 Created, with the chat id.', '400 too many members, 403 blocked'],
    ['GET /chats/{id}/messages?after=...', 'Loads history, or catches up after being offline.', '200 OK with messages and a next cursor.', '403 not a member'],
]))

parts.append(h2('The first design'))
parts.append(p('The simplest working PingChat has one server, a database and a phone that asks. This is on purpose: we start simple and let the numbers force every change.'))
parts.append(img('p4_01_flow.png', 'Diagram 2: The two paths of PingChat, send and receive.', '<b>How to read Diagram 2:</b> First, the blue path is <b>send</b>: the sender gives the message to the chat server, which stores it. Second, the green path is <b>receive</b>: the other phone must learn about it and fetch it. Third, the yellow bar is the key fact: a server cannot start a conversation with a phone, so either the phone keeps a line open, or the phone keeps asking. How the news reaches the phone is the whole design.'))
parts.append(table(['Table', 'Columns', 'Meaning'], [
    ['messages', 'message_id (primary key), chat_id, sender_id, body, created_at', 'One row per message. An index on (chat_id, message_id) loads one chat in order.'],
    ['chats', 'chat_id, kind (one-to-one or group), created_at', 'One row per conversation.'],
    ['chat_members', 'chat_id, user_id (primary key on the pair), joined_at', 'Who is in which chat. An index on user_id answers "which chats am I in?".'],
]))
parts.append(p(f'{B("The first receive query.")} Every 5 seconds the phone asks: "give me all messages in my chats that are newer than the last one I have". The server runs one query over <i>chat_members</i> and <i>messages</i> and answers, usually with nothing. This works perfectly for a test with ten users. {B("Why two plain tables first?")} Messages are looked up by chat and time, memberships are looked up by user, and nothing needs more than a relational database. The point of the first design is to see <i>why</i> it must change: 20 million connected phones asking every 5 seconds is 4 million queries a second, and a message can still arrive up to 5 seconds late. Step 1 measures this, and Step 2 replaces asking with an open line.'))

parts.append(h2('What the first design does not solve'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Step'], [
    ['Messages arrive up to 5 seconds late, and the database is busy with empty questions', 'The phone has to ask, and most asks return nothing.', 'First measure polling and long polling, then see their limit.', 'Step 1'],
    ['4 million requests a second for a feeling of "instant"', 'Each question costs a request, headers and a query.', 'Keep one open line per phone (WebSocket gateways).', 'Step 2'],
    ['Two messages arrive in the wrong order, or a reply comes before the question', 'Clocks differ and two servers handle one chat at once.', 'A sequence number per chat, assigned in one place.', 'Step 3'],
    ['A message is lost, or shown twice, when a phone drops off', 'Networks fail between "sent" and "heard".', 'Acknowledgements, retries, idempotent ids, offline sync and push.', 'Step 4'],
    ['A group message of 1,000 members floods the gateways', 'One send becomes 1,000 deliveries to many gateways.', 'Group fan-out through a routing table and queues.', 'Step 5'],
    ['"Online" status costs more than the messages', '20 million phones change state all day.', 'Cheap presence: leases, heartbeats and subscriptions.', 'Step 6'],
    ['The server can read every message', 'Plain text is stored and visible to staff.', 'End-to-end encryption and key handling.', 'Step 7'],
    ['We cannot say whether 20 million lines survive a gateway dying', 'Nobody has held that many connections for hours.', 'A soak test on Kubernetes, failure drills, cost and a final review.', 'Step 8'],
]))

parts.append(h2('The roadmap of Case Study 4'))
parts.append(img('p4_03_roadmap.png', 'Diagram 3: The eight steps of Case Study 4.', '<b>How to read Diagram 3:</b> First, each box is one step and carries one new question. Second, the arrows show the order: polling comes first because it is the simplest and shows exactly why the open line exists. Third, the two bars at the bottom repeat the rule of the series: what the earlier projects taught is only linked, and what is new here is written in full.'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'This note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'Polling', 'Short polling, long polling, why asking does not scale', 'Planned'],
    ['2', 'Persistent connections', 'WebSocket gateways, connection state, routing a user to a gateway', 'Planned'],
    ['3', 'Order', 'Message ids, per-chat sequence numbers, one writer per chat, message storage', 'Planned'],
    ['4', 'Delivery', 'Acknowledgements, retries, duplicates, offline sync, push fallback', 'Planned'],
    ['5', 'Groups', 'Group membership, fan-out through queues, large groups', 'Planned'],
    ['6', 'Presence', 'Online, typing and last seen at low cost', 'Planned'],
    ['7', 'End-to-end encryption', 'Keys, key exchange, what the server can and cannot see', 'Planned'],
    ['8', 'Ship and prove', 'Kubernetes layout, connection soak test, failure drills, cost, final review and lane sheet', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. PingChat has 100 million daily users, 30 messages per user per day, and 35 percent of users connected at once. Repeat the estimate: messages a second, connected phones, and gateways at 100,000 lines each.<br>2. Why can a server not simply send a message to a phone, the way a phone calls a server?<br>3. The telegraph office is a gateway. Name one thing that the operator must never do (hint: think of order and of reading the message).<br>4. A friend says "just poll every second, it is simpler". Using only the numbers in this note, argue for and against it. What does it cost in requests a second, and how late can a message be?'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 4 Problem Note</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
