"""Builds the HTML of the Case Study 4, Step 2 (persistent connections).

Output: p4_step2.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p4_step2.html'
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
parts.append('<h1>Case Study 4, Step 2: Persistent Connections. WebSocket Gateways, Connection State and Routing a User to a Gateway</h1>')
parts.append(p(f'{B("Series:")} Case Study &nbsp;|&nbsp; {B("Problem:")} PingChat, chat and messaging &nbsp;|&nbsp; {B("Step:")} 2 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its reference note.'))
use = [
    ('Fundamentals', '1.5b.4', 'Push and WebSockets: the two-way open line that replaces the request that is held and renewed.'),
    ('Fundamentals', '1.5b.5', 'Server-sent events: the one-way cousin, and why a chat that sends as often as it receives needs the two-way line.'),
    ('Fundamentals', '1.5b.8', 'Multiplexing and connection pooling: many conversations share one line, and the chat services share pools to the database.'),
    ('Fundamentals', '1.5b.9', 'Stateful against stateless backends: the gateway is the one stateful layer, and everything behind it stays stateless.'),
    ('Fundamentals', '1.0.6', 'Real-time and streaming networking: the family of tricks and protocols that this step chooses from.'),
    ('Fundamentals', '1.0.5', 'Network performance: handshakes, TLS and why connection cost is paid once.'),
    ('Fundamentals', '1.7.7', 'Socket execution patterns: the listener, the event loop and why one machine can hold 100,000 sockets.'),
    ('Fundamentals', '1.14.4', 'Load, stress, spike and soak testing: how a gateway is proven to hold its sockets for days.'),
    ('High-Level Design', '2.1.4', 'Back-of-the-envelope capacity math: 20 million sockets, 100,000 for each gateway, 250 gateways.'),
    ('High-Level Design', '2.4.1', 'Multi-tier caching: the session store is a cache of "which gateway holds this user".'),
    ('High-Level Design', '2.6.3', 'Retries with backoff and jitter: how 100,000 phones reconnect after a gateway dies without a stampede.'),
    ('High-Level Design', '2.7.1', 'Metrics: open connections, connects a second and heartbeat misses, the three numbers that judge this step.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('Step 1 ended with long polling: a phone asks, the server holds the question for up to 30 seconds, and answers the moment a message arrives. It cut the requests from 4 million a second to about 670,000 and the delay to about 50 ms. It also left a wall in front of us. Every send was a separate request, every answer cost about 800 bytes of headers and a token check, and a burst of messages made a burst of round trips. This step removes the wall by replacing the series of questions with one line that stays open.'))
parts.append(p(f'{B("Key idea:")} <b>pay the cost of a connection once, and keep it</b>. (That is, the handshake, the encryption set-up and the login happen one time, and then both sides can send as many small frames as they like.) The price is new: the server must now <i>remember</i> every connected phone, so the system gains its first real state. Everything in this step is about holding that state safely.'))

parts.append(h2('What breaks in the design after Step 1'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['670,000 requests a second and 540 MB a second of headers', 'Every held request is renewed every 30 seconds.', 'A line that stays open, with a 2-byte heartbeat.', 'The open line'],
    ['Each send is a separate request with its own login check', 'Long polling carries news in one direction only.', 'One two-way connection, logged in once.', 'The open line'],
    ['A message for Ben lands on the wrong server', 'Ben\'s line is on one of 250 servers, and Ana\'s is on another.', 'A session store that maps each user to a gateway.', 'Routing a user to a gateway'],
    ['A dead gateway drops 100,000 phones at once', 'All their lines were on one machine.', 'Reconnect with jitter, and state that can be rebuilt.', 'When a gateway fails'],
    ['A deploy kicks every phone off', 'Restarting a server closes its sockets.', 'Drain a gateway slowly: ask phones to move, then stop.', 'Deploying without a storm'],
    ['Silent dead lines', 'A phone that lost signal leaves a socket that looks open.', 'Heartbeats with a timeout on the server.', 'Heartbeats and half-open lines'],
]))

parts.append(h2('History: from the telephone line to the open socket'))
parts.append(p('Before 2008 a web page could not hold a two-way line to a server. Developers used tricks: long polling, hidden frames and plugins such as Flash sockets. Games and chat programs outside the browser had used raw TCP sockets since the 1980s (Internet Relay Chat, from 1988, kept one TCP line open per user), but the browser sandbox did not allow them. In 2008 Ian Hickson and others working on HTML5 proposed <b>WebSocket</b>, a way to start with an ordinary web request and then <i>upgrade</i> the same connection into a two-way channel. It became an internet standard (RFC 6455) in December 2011, and today every browser and phone platform supports it. WhatsApp took a different road: it was built on a modified XMPP chat protocol over a plain TCP socket from the start, and it famously held about two million connections on one server in 2012 by tuning the operating system and using Erlang, a language made for many small processes.'))
parts.append(p(f'{B("Why is it called a socket?")} A <i>socket</i> is the plug-and-hole of the early telephone and electrical world: one end plugs into the other and a circuit is made. The network version (from the Berkeley software of 1983) keeps the picture: two programs plug into each other and a line exists until one pulls the plug. The name matches the core concept of this step. A <i>WebSocket</i> is the same plug, started from a web address. The word <i>gateway</i> is the door at the edge of a walled town: the one place that lets traffic in, checks who it is and sends it on. In PingChat the gateway does exactly that for phones. (By this I mean: it holds the plug, checks the login, and passes everything else to the services behind it.)'))
parts.append(photo('sbs_p4_3_switchboard.jpg', 'Real-life photo: soldiers working at a portable telephone switchboard (US Army Signal Corps, public domain, via Wikimedia Commons). A switchboard keeps many lines plugged in and connects the right two. A gateway and its session store do the same job, for 20 million phones.'))

parts.append(h2('The open line, step by step'))
parts.append(p('A WebSocket starts as a normal web request and becomes something else. The table follows one phone from a cold start to a working line.'))
parts.append(img('p4s2_01_handshake.png', 'Diagram 1: One handshake, then a line that stays open in both directions.', '<b>How to read Diagram 1:</b> First, the top lane is the phone and the bottom lane is the gateway. Second, the first two arrows going down are the set-up: a secure connection, then an HTTP request that asks to upgrade and carries the login token and the id of the last message the phone has. Third, the arrow going up is the answer "101 Switching Protocols", which means the plain web request is now a WebSocket. Fourth, the green and purple arrows are frames: messages and heartbeats travel in both directions, in any order, and either side may start. Fifth, the two boxes under the lanes show the point of the design: the cost is paid once per connection, and each message after that costs only a few bytes of frame header.'))
parts.append(table(['Step', 'What happens', 'Software or hardware', 'Cost'], [
    ['1. Connect and encrypt', 'The phone opens a TCP connection and a TLS session to the load balancer.', 'The phone radio and operating system (hardware and software); a load balancer', 'About 2 round trips and about 3 KB, once'],
    ['2. Upgrade request', 'The phone sends an HTTP GET with an Upgrade header, the token and the last message sequence it has.', 'The app\'s WebSocket library', 'About 800 bytes, once'],
    ['3. Login check', 'The gateway verifies the token once and finds the user.', 'A gateway process (software) on a server computer', 'One token check, about 0.1 ms'],
    ['4. Switch', 'The gateway answers 101 and both sides now speak WebSocket frames.', 'The same TCP connection, no new one', 'Nothing more'],
    ['5. Register', 'The gateway writes "user U is on gateway G, connection C" to the session store.', 'A small in-memory store (software) on its own servers', 'One write, about 0.5 ms'],
    ['6. Catch up', 'The gateway sends every message newer than the phone\'s last sequence (the cursor from Step 1 is still the safety net).', 'The chat service and the message database', 'One indexed read'],
    ['7. Live', 'Messages flow both ways; a ping goes out every 30 seconds.', 'Frames on the open socket', '2 to 14 bytes of header for each message'],
]))
parts.append(table(['Option', 'Direction', 'Fits a chat?', 'Why', 'Where it is used in PingChat'], [
    ['Short polling', 'Phone asks', 'No', 'Delay and waste (Step 1).', 'Not used'],
    ['Long polling', 'Phone asks, server answers late', 'Fallback only', 'Works through any proxy.', 'Fallback transport when WebSocket is blocked'],
    ['Server-sent events', 'Server to phone only', 'Half', 'Sends still need separate requests.', 'Not used'],
    ['WebSocket', 'Both ways, any time', 'Yes', 'One line, small frames, widely supported.', 'Main transport'],
    ['Raw TCP with a custom protocol (as WhatsApp and MQTT do)', 'Both ways', 'Yes, with more work', 'Smallest bytes, but no browser support and more code to write.', 'An option for the phone apps later'],
]))
parts.append(p('The table keeps the choice honest. A WebSocket is not magic: it is a TCP connection with a polite start. What it changes is who pays: the <b>phone and the gateway now pay with memory and attention</b> (a socket is kept open for days) instead of paying with requests. That is a good bargain only because memory is cheap and requests are not.'))

parts.append(h2('The gateway layer'))
parts.append(p('Once phones hold lines open, someone must hold the other end. The design puts that job in one thin layer called the <b>gateway</b>. Its rule is strict: a gateway holds sockets, checks logins and passes frames along. It stores no messages and runs no business rules. Everything behind it stays stateless, so chat servers can still be added, removed or restarted at will. (That is, the one layer that must remember is kept as small and as dumb as possible.)'))
parts.append(img('p4s2_02_layers.png', 'Diagram 2: The gateway layer between the phones and the chat services.', '<b>How to read Diagram 2:</b> First, the blue box on the left is the 20 million phones. Second, a load balancer spreads new connections across gateways, always giving the next phone to the gateway with the fewest open sockets. Third, the green boxes are gateways, each holding about 100,000 sockets, about 250 in all. Fourth, the purple box is the session store, which remembers which gateway holds which user, and the blue box is the chat service, which validates, stores and routes messages. Fifth, the yellow box is the message database. The three lines at the bottom say who owns what: gateways own sockets, the session store owns the map, and chat services own nothing.'))
parts.append(table(['Layer', 'Holds state?', 'What it keeps', 'If it dies', 'How it scales'], [
    ['Phone app', 'Yes', 'Its socket and the last sequence it has seen', 'The user closes the app; nothing is lost on the server', 'One for each user'],
    ['Load balancer', 'Almost none', 'Which gateway each connection goes to (for the life of the connection)', 'Connections drop; phones reconnect', 'A pair per region, with failover'],
    ['Gateway', 'Yes', 'The sockets, about 10 KB each, and a map from user to socket', 'Its 100,000 phones reconnect to other gateways', 'Add machines; limit is memory, file descriptors and CPU for TLS'],
    ['Session store', 'Yes, but rebuildable', 'user to gateway, about 100 bytes each', 'Gateways write their users back within seconds', 'Shard by user id; about 2 GB in all'],
    ['Chat service', 'No', 'Nothing between requests', 'Another instance takes the next request', 'Add machines freely'],
    ['Message database', 'Yes (the truth)', 'Every message', 'Replicas take over', 'Shard by chat (Step 3)'],
]))
parts.append(table(['Resource on a gateway', 'Limit', 'PingChat setting', 'Why it matters'], [
    ['Open file descriptors (one for each socket)', 'Default about 1,024; raised to 1 million', '200,000 per process', 'The first limit that every new gateway hits, and the usual cause of "connection refused" at 1,000 users.'],
    ['Memory for each connection', 'Buffers plus state', 'About 10 KB (small read and write buffers, released when idle)', '100,000 sockets use about 1 GB, so a 4 GB machine is enough for memory.'],
    ['CPU for TLS handshakes', 'About 1,000 handshakes a second per core', 'TLS ended on the load balancer or on dedicated cores', 'Matters most during a reconnect storm, not in steady state.'],
    ['Ports and connection tracking', 'About 65,000 ports for each pair of addresses', 'Phones come from many addresses, so no limit for phones; backend calls use pools', 'Hits the gateway when it opens a new connection for every backend call.'],
    ['Kernel network buffers', 'Per socket send and receive buffers', 'Tuned small for idle sockets', 'Default buffers would use 10 times more memory than the state itself.'],
]))
parts.append(p(f'The event loop from Step 1 returns here, now as the main character. One thread watches thousands of sockets and wakes only the ones with data. {link("1.7.7")} covers how the listener, the acceptor and the readers split this work. What matters for PingChat is a rule of thumb: <b>an idle connection should cost memory only, never a thread and never CPU</b>.'))

parts.append(h2('Routing a user to a gateway'))
parts.append(p('Long polling hid a hard question that a real open line puts in the open. When Ana sends a message to Ben, Ana\'s socket is on gateway 1 and Ben\'s socket is on gateway 7. Gateway 1 has no idea where Ben is. Somebody must know, and the answer must be quick (a lookup on every delivery, about 58,000 a second on average and 175,000 at peak) and always close to true.'))
parts.append(img('p4s2_03_route.png', 'Diagram 3: Routing one message from Ana on gateway 1 to Ben on gateway 7.', '<b>How to read Diagram 3:</b> First, follow the red numbers. Ana sends the message to her gateway (1), which forwards it to a chat service (2). Second, the chat service stores it in the database (3). That step is what makes the message safe. Third, the chat service asks the session store where Ben is (4) and learns "gateway 7". Fourth, it hands the message to gateway 7 (5), which writes it onto Ben\'s socket (6). Fifth, the grey line under the picture says what happens if Ben is offline: step 5 never happens, and the message waits in the database until Ben returns, which is the job of Step 4.'))
parts.append(table(['Way to find the right gateway', 'How it works', 'Good', 'Bad', 'Verdict'], [
    ['Ask every gateway', 'Broadcast "does anyone hold Ben?" to all 250 gateways.', 'No map to keep correct.', '250 messages for every delivery; 14 million a second at peak.', 'Rejected'],
    ['Hash the user to a gateway', 'The load balancer sends user U always to gateway number hash(U).', 'No map: the answer is a formula.', 'Adding or removing a gateway moves many users; one big user cannot be balanced; phones from a bad network cannot pick another gateway.', 'Rejected as the only method'],
    ['Session store (a map)', 'On connect, the gateway writes user to gateway. On disconnect it deletes it.', 'Any gateway can serve any user; balancing is free.', 'The map must be fast and nearly correct, and it can go stale.', 'Chosen'],
    ['Publish and subscribe by user', 'Each gateway subscribes to channels of its own users; senders publish to the channel of the receiver.', 'No map to read, only a channel.', 'Millions of channels; a broker in the middle of every message.', 'A good alternative; revisited in Step 5 for groups'],
]))
parts.append(table(['Session store record', 'Value (illustrative)', 'Note'], [
    ['Key', 'session:{userId}', 'One key per connected user (a user with two phones has two sessions, so the key also holds a device id).'],
    ['Value', 'gatewayId, connectionId, connectedAt', 'About 100 bytes.'],
    ['Expiry (TTL)', '90 seconds, renewed by each heartbeat', 'A crashed gateway cannot delete its records, so they expire by themselves. (That is, the map heals without anyone cleaning it.)'],
    ['Size', '20 million records, about 2 GB', 'Fits in the memory of a small cluster of 3 to 6 nodes.'],
    ['Writes', 'About 20,000 a second in a normal hour; 100,000 or more during a storm', 'One write on connect, one delete on close, one renewal for each heartbeat (batched).'],
    ['Reads', 'About 58,000 a second; 175,000 at peak', 'One read for each delivery to an online user.'],
]))
parts.append(p(f'The session store is the cache idea from {link("2.4.1")} used in a new way. It is not a copy of something in the database, because the truth <i>is</i> the set of open sockets. The store is a fast <b>index</b> of that truth. When the index is wrong, the system must still be right. That leads to the rule of the whole step: <b>the map may be stale, so every delivery is a hint, and the message database is the proof</b>.'))
parts.append(table(['What the map says', 'What is true', 'What happens', 'Why it is safe'], [
    ['Ben is on gateway 7', 'Ben is on gateway 7', 'The message goes straight to his socket.', 'The normal case, about 99.9 percent of deliveries.'],
    ['Ben is on gateway 7', 'Ben just disconnected', 'Gateway 7 finds no socket and answers "not here".', 'The message is already in the database; Ben fetches it on his next connect.'],
    ['Ben is on gateway 7', 'Ben moved to gateway 3 a second ago', 'Gateway 7 answers "not here"; the sender retries after the map updates.', 'The retry reads the new record; the database still holds the message.'],
    ['Ben is not in the map', 'Ben is connected but the write was lost', 'No push happens.', 'Ben\'s next heartbeat renews the record; the message is delivered by the catch-up in step 6 of the table above.'],
    ['Ben is on gateway 7', 'Gateway 7 crashed', 'The push fails; the record expires in 90 seconds.', 'Ben reconnects elsewhere and catches up from the database.'],
]))

parts.append(h2('Heartbeats and half-open lines'))
parts.append(p('A line that looks open is not always open. A phone that enters a tunnel does not send a goodbye, so the gateway sees a healthy socket for minutes, and a router in the middle may silently forget the connection after 60 seconds of silence. Both ends must therefore prove that they are alive. The proof is the <b>heartbeat</b>: a tiny frame sent on a schedule.'))
parts.append(table(['Setting', 'Value (illustrative)', 'Reason', 'If set too low', 'If set too high'], [
    ['Ping interval from the phone', '30 seconds', 'Shorter than the 60-second idle limit of mobile networks and many load balancers.', 'More battery and 2 times the pings (1.3 million a second).', 'Mobile routers drop the line while the app thinks it is open.'],
    ['Server timeout', '90 seconds (3 missed pings)', 'Tolerates two lost pings on a bad network.', 'Healthy phones on weak signal are thrown out.', 'Dead lines hold memory and mislead the session store.'],
    ['Session store expiry', '90 seconds, renewed on ping', 'Matches the server timeout.', 'Online users look offline.', 'Offline users look online.'],
    ['Reconnect delay on the phone', '1 s, 2 s, 4 s ... up to 60 s, with random jitter', 'Spreads a thousand reconnects over seconds, not one.', 'A retry stampede.', 'Users wait for minutes after a short outage.'],
]))
parts.append(p(f'The reconnect rule is the one from {link("2.6.3")}: exponential backoff with <i>full jitter</i> (the phone waits a random time between zero and the cap, not the same time as everyone else). Without jitter, 100,000 phones that lost a gateway would all retry in the same second, and the next gateway would fall over for the same reason.'))

parts.append(h2('A worked example'))
parts.append(p('Ana (gateway 1) sends "Lunch?" to Ben at 10:00:02. The table follows it in the new design, with the stale-map case after the normal case.'))
parts.append(table(['Time', 'Normal case', 'Stale map (Ben left a second ago)'], [
    ['10:00:02.000', 'Ana\'s phone writes one frame on its open socket: send(chat 17, "Lunch?").', 'The same frame.'],
    ['10:00:02.004', 'Gateway 1 passes it to a chat service. No new login check is needed.', 'The same.'],
    ['10:00:02.012', 'The chat service stores the message with sequence 4,211 in chat 17 and acknowledges to Ana.', 'The same; Ana sees one tick.'],
    ['10:00:02.014', 'The service reads session:Ben and finds gateway 7.', 'The service finds gateway 7 (the record has not expired yet).'],
    ['10:00:02.020', 'Gateway 7 writes the frame to Ben\'s socket. Ben\'s phone shows it.', 'Gateway 7 finds no socket for Ben and answers "not here".'],
    ['10:00:02.050', 'Ben\'s phone confirms; Ana later sees two ticks.', 'The message stays in the database, marked not delivered.'],
    ['Later', 'Nothing more to do.', 'Ben reconnects at 10:03 with last sequence 4,210, and the catch-up sends him sequence 4,211.'],
    ['Result', 'About 50 ms from send to screen, in one connection each, no polls.', 'Delivered when Ben returns, never lost. Delivery rules are worked out in Step 4.'],
]))

parts.append(h2('When a gateway fails'))
parts.append(p('A gateway holds 100,000 phones, so its death is a visible event. The design must make three promises: no message is lost, the phones return quickly, and the survivors are not knocked over.'))
parts.append(table(['Failure', 'What users see', 'What the system does', 'Number to watch'], [
    ['One gateway crashes', 'A few seconds of "connecting", then normal', 'Its 100,000 phones reconnect with jitter to the other 249; its map records expire in 90 seconds.', 'Reconnects spread over about 30 seconds, about 3,000 a second, easy for the others.'],
    ['One zone of 80 gateways fails', 'A longer pause for 8 million phones', 'The load balancers send them to the other zones, with jitter; autoscaling adds gateways.', '8 million over 60 seconds is 130,000 connects a second: needs headroom of about 30 percent.'],
    ['The session store fails', 'Slower first delivery, no message lost', 'Gateways rebuild the map from their own sockets; deliveries fall back to the database and catch-up.', 'Rebuild time of about 30 seconds for 20 million records.'],
    ['The network between a gateway and the services is cut', 'Phones stay connected but cannot send', 'The gateway detects failed calls and closes its sockets so phones move elsewhere.', 'Time to detect: under 10 seconds.'],
    ['A bad release crashes gateways one after another', 'Rolling pauses', 'The deploy stops itself when connects or errors rise; the last version returns.', 'Error rate per minute and connections per gateway.'],
]))

parts.append(h2('Deploying without a storm'))
parts.append(p('A deploy restarts a server, and restarting a gateway disconnects its phones. Done carelessly, a deploy at noon would disconnect all 20 million phones within an hour in pulses. The practice is <b>connection draining</b>: tell a gateway to stop taking new connections, send each phone a polite "please reconnect elsewhere" frame spread over a few minutes, and only then stop the process.'))
parts.append(table(['Step', 'Action', 'Time for one gateway', 'Effect'], [
    ['1', 'Mark the gateway "draining" in the load balancer.', 'Instant', 'No new phones arrive.'],
    ['2', 'Send a "reconnect" frame to about 1,000 phones a second.', 'About 100 seconds', 'Phones move to other gateways with jitter.'],
    ['3', 'Wait for the last sockets; close any that remain.', 'Up to 120 seconds', 'The map records are removed or expire.'],
    ['4', 'Stop, replace and start the new version; run health checks.', 'About 60 seconds', 'The new gateway joins the pool with 0 connections.'],
    ['5', 'Repeat for the next gateway, a few at a time.', '250 gateways, 5 at a time: about 3 hours', 'At most 2 percent of phones are moving at once.'],
]))
parts.append(p(f'This is also how the system is proven. {link("1.14.4")} describes a <i>soak test</i>: many simulated phones connect and stay connected for days, while the team watches memory, file descriptors and the number of connections. Step 8 turns that into a test for PingChat.'))

parts.append(h2('Measuring the designs'))
parts.append(img('p4s2_04_cost.png', 'Diagram 4: Network overhead for 20 million connected phones.', '<b>How to read Diagram 4:</b> First, each bar is the bytes a second spent only on staying in touch, not on message text, drawn on a log scale. Second, the top bar is short polling at 5 seconds, about 3.2 GB a second. Third, the middle bar is long polling, about 540 MB a second, mostly headers. Fourth, the bottom bar is a WebSocket heartbeat, about 1.3 MB a second. Fifth, the pill under the chart gives the lesson: the number of small packets is the same as long polling, but they are roughly 400 times smaller, because the headers are paid once.'))
parts.append(table(['Design', 'Open sockets', 'Staying-in-touch traffic', 'Average delay', 'Servers (illustrative)', 'State to keep', 'Verdict'], [
    ['Short poll, 5 s, with marker', '0', '3.2 GB a second', '2.5 s', '400 web servers and 40 cache nodes', 'None on web servers', 'Too slow and too costly'],
    ['Long poll, 30 s hold', '20 million (held requests)', '540 MB a second', 'About 50 ms', '250 event-loop servers', 'Held requests in memory', 'Works; the wall from Step 1'],
    ['WebSocket gateways with session store', '20 million', '1.3 MB a second', 'About 30 ms', '250 gateways, 4 session nodes, a few chat servers', 'Sockets, plus a 2 GB map', 'Best of the three; the design for PingChat'],
]))
parts.append(p('Look at what moved. The network bill fell by a factor of 400, the delay fell a little, and the servers did not change much in number. What changed is <b>what the servers are for</b>: they are not answering questions any more, they are holding doors open. That is why the numbers that matter in this design are connections and memory, not requests.'))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Problem from earlier', 'Status after Step 2', 'Where it is handled'], [
    ['670,000 requests a second and 540 MB a second of headers', 'Fixed: one line, 2-byte heartbeat.', 'This step'],
    ['Each send is a separate request', 'Fixed: sends travel on the same open socket.', 'This step'],
    ['Which server holds which user', 'Fixed: session store, treated as a hint.', 'This step'],
    ['Gateway crash or deploy kicks everyone off', 'Handled: jitter, draining and the database as the proof.', 'This step'],
    ['Order of messages in a chat', 'Not touched: two senders at once can race.', 'Step 3'],
    ['Acknowledgements, retries, duplicates and offline sync', 'Only the cursor idea and one tick in place.', 'Step 4'],
    ['Groups of up to 1,000 members', 'Not touched: one-to-one routing only.', 'Step 5'],
    ['Online, typing and last seen', 'Heartbeats exist but are not shown to others yet.', 'Step 6'],
    ['End-to-end encryption', 'Only transport encryption (TLS) exists.', 'Step 7'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Gateways', 'About 250 machines (100,000 sockets each, 4 cores, 8 GB)', 'About 30,000 dollars a month.'],
    ['Session store', '4 to 6 memory nodes, 2 GB of data', 'About 3,000 dollars a month.'],
    ['Chat services and database', 'About 30 stateless servers and 3 database nodes', 'About 25,000 dollars a month at this step.'],
    ['Load balancers and network', 'A pair per region and about 1.3 MB a second of heartbeat traffic', 'About 2,000 dollars a month; the large header bill of Step 1 disappears.'],
    ['Total for this step', 'About 60,000 dollars a month', 'Compare 150,000 for short polling and 85,000 for long polling. Step 8 compares the final design.'],
    ['Limit that no tuning removes', 'One gateway is a failure domain of 100,000 phones', 'Keep it smaller than 1 percent of all users; this is why the count is 250, not 20.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. A gateway has 64,000 sockets and refuses the 64,001st. Name three limits that could cause it and how you would tell them apart.<br>2. The session store says Ben is on gateway 7, but he is not. List the steps that keep the message from being lost.<br>3. A deploy restarts 250 gateways in 10 minutes. Estimate the connects a second and say what would happen to the TLS cores.<br>4. Why is a 30-second heartbeat a better choice than 5 seconds, and than 5 minutes? Give one cost for each.<br>5. A hash of the user id decides the gateway. Give two reasons it is not enough on its own.'))

parts.append(h2('Case Study 4 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'Polling', 'Short polling, long polling, the cost of waiting, the wall', 'Written'],
    ['2', 'Persistent connections', 'WebSocket gateways, connection state, routing a user to a gateway', 'Written'],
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
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 4 Step 2</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
