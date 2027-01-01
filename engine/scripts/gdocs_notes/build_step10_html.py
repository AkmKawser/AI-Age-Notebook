"""Builds the HTML of Step 10 (real-time tracking) for the Project series.

Output: step10.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ebmannudwdml.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step10.html'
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
parts.append('<h1>Step 10: Where Is My Food? Real-Time Tracking</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 10 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Networking or Messaging). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.0.6', 'Real-time and streaming networking: why a live map needs a different kind of connection.'),
    ('Fundamentals', '1.7.5', 'Blocking and non-blocking I/O: how one server can hold tens of thousands of open connections.'),
    ('Networking', '1.5b.3', 'Short and long polling: the simple way to ask for news, and why it gets expensive.'),
    ('Networking', '1.5b.4', 'Push and WebSockets: one open, two-way connection for live updates.'),
    ('Networking', '1.5b.5', 'Server-Sent Events: a simpler one-way push over plain HTTP.'),
    ('Networking', '1.5b.7', 'Publish and subscribe: how a message from one courier reaches the right customers.'),
    ('Messaging', '2.5.1', 'Task queues and commit logs: where the flood of location points waits before it is processed.'),
    ('Messaging', '2.5.5', 'Real-time stream processing: turning raw points into a smooth position and an ETA.'),
    ('Case study', '2.8.7', 'Ride-hailing and geo-matching: a larger version of the nearby-courier story told here.'),
    ('Case study', '2.8.13', 'A scalable notification system: push, SMS and email for the order updates.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 9 the heavy content found its right home: photos in object storage, images near the customer through a CDN, text questions answered by a search engine, and caches in layers. FoodTown is now fast and ready to grow. But every customer still asks the same worried question after paying: <b>where is my food?</b>'))
parts.append(p('Today the app shows only a status word: "Preparing", "On the way", "Delivered". The customer refreshes the screen again and again, and the support team gets thousands of calls saying "my courier has not moved for ten minutes". Meanwhile, the dispatcher has the opposite problem: a new order arrives, and the system must find a free courier near the restaurant, quickly, among thousands of couriers who are all moving.'))
parts.append(p(f'{B("Key idea:")} stop asking and start listening. First, let the courier\'s phone send its position every few seconds. Second, put those points in a <b>queue</b> and keep only the newest one in a fast store. Third, let the server <b>push</b> each new position to the customer over one open connection. Fourth, find nearby couriers by <b>map cell</b>, not by checking every courier.'))

parts.append(h2('What breaks in Step 9'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['Customers refresh the screen all the time', 'The app can only ask. The server cannot speak first.', 'A push connection such as a WebSocket.', 'Poll or push'],
    ['The servers are busy with "any news?" requests', 'Polling every 2 seconds makes a huge number of requests, and most answers are "no".', 'Push only when something changes.', 'Poll or push'],
    ['The database slows down when couriers move', 'Every location point is written as a row, and there are many points a second.', 'Queue the points, and keep only the newest in Redis.', 'The location pipeline'],
    ['One server cannot hold all the open connections', 'Each live phone keeps one connection open.', 'Many gateway servers and a Pub/Sub bus.', 'Scaling live connections'],
    ['Finding a nearby courier is slow', 'The system compares the restaurant with every courier.', 'A map grid with cell ids.', 'Nearby couriers'],
    ['The ETA jumps around or is wrong', 'GPS points are noisy and traffic changes.', 'Smooth the points and recompute the ETA from fresh data.', 'ETA and notifications'],
]))

parts.append(h2('Measure first'))
parts.append(p('Real-time work is about <b>rates</b>: how many messages arrive each second, and how many connections stay open at once. By this I mean that we count first, because the numbers decide which tool fits.'))
parts.append(table(['Term', 'Plain meaning', 'Example in FoodTown'], [
    ['Active couriers', 'How many couriers are online at the same moment.', '20,000 in the evening peak.'],
    ['Location rate', 'How many points arrive each second.', 'One point every 5 seconds from each courier: 20,000 / 5 = 4,000 points per second.'],
    ['Open connections', 'How many phones are connected for live updates.', '200,000 customers waiting for food at peak, one connection each.'],
    ['Fan-out', 'How many receivers get one message.', 'One courier point goes to 1 customer (or 2, if a family shares the order).'],
    ['Freshness', 'How old a position may be and still look live.', 'Under 5 seconds feels live. Over 30 seconds feels broken.'],
    ['Data size', 'How big one point is.', 'About 100 bytes, so 4,000 per second is only 400 KB per second.'],
]))
parts.append(p('These are illustrative numbers; yours come from your own order and courier statistics. Two readings matter. First, 4,000 writes a second is too much for a plain row-by-row insert into the main database, but easy for a queue and Redis. Second, the number of open connections (200,000) is much larger than the number of couriers, so the hard part is the <b>listening side</b>, not the sending side.'))

parts.append(h2('Poll or push'))
parts.append(p('The simplest way to follow a courier is <b>short polling</b>: the phone asks the server every few seconds, "any news?" It is easy to build, and it works through every firewall. It also wastes work. With 200,000 waiting customers and a request every 2 seconds, the servers face 100,000 requests a second, and most replies say "no change". <b>Long polling</b> is a small improvement: the server holds the question open until it has news, and then answers. The phone then asks again at once. It saves empty answers, but each reply still needs a new request.'))
parts.append(p('The better idea is <b>push</b>: the phone opens one connection, and the server writes into it whenever there is news. Two tools do this. <b>WebSocket</b> is a connection that stays open and lets both sides talk at any time. <b>Server-Sent Events</b>, or <b>SSE</b>, is simpler: it stays on plain HTTP, and only the server talks. For a map where the customer only watches, SSE is often enough. For chat or for a courier app that also sends data back, WebSocket fits better.'))
parts.append(p('The history: the early web was built for pages, so a server could never speak first. In the 2000s, developers used tricks like long polling (later called <b>Comet</b>, a name coined by Alex Russell in 2006) to fake live updates. In 2011 the IETF standardized <b>WebSocket</b> as RFC 6455, a real two-way channel that begins as an HTTP request and then upgrades. SSE came from the HTML5 work at the same time, and it is the simpler sibling for one-way news.'))
parts.append(p(f'{B("Why is it called a WebSocket?")} A <b>socket</b> is the programmer\'s name for the end point of a network connection (that is, a plug that two programs talk through). A <b>WebSocket</b> is that plug brought to the web: a socket that lives inside a normal web connection, so a browser or an app can use it. The name says it: a socket for the web.'))
parts.append(p(f'{B("Software or hardware?")} A WebSocket is <b>software</b>: a protocol, a set of rules that both sides follow, and a library on each side. It runs over <b>hardware</b>, the phone\'s radio, cell towers and cables. A real-life picture is a phone call. Polling is like hanging up and dialling again every two seconds to ask "any news?". A WebSocket is like keeping the line open, so the other side can speak the moment they have something to say.'))
parts.append(img('sbs_47_poll_vs_push.png', 'Diagram 1: Polling against push.', '<b>How to read Diagram 1:</b> First, look at the left side. The phone asks "any news?" again and again, and the server mostly says no, so a million phones mean 500,000 requests every second. Second, look at the right side. The phone opens one connection, and the server sends a new position only when it changes. Third, look at the yellow bar. WebSocket is the usual choice, and SSE is simpler when only the server needs to talk.'))
parts.append(table(['Method', 'Who starts each message', 'Direction', 'Cost for FoodTown', 'Use it when'], [
    ['Short polling', 'The phone, every time.', 'Server to phone, by asking.', 'High: many empty requests.', 'Rare, slow changes, such as a settings screen.'],
    ['Long polling', 'The phone, after each reply.', 'Server to phone.', 'Medium.', 'You cannot use anything newer.'],
    ['SSE', 'The server, once connected.', 'Server to phone only.', 'Low.', 'A live map or status that the customer only watches.'],
    ['WebSocket', 'Either side.', 'Both ways.', 'Low, but each connection is held open.', 'Chat, or a courier app that sends and receives.'],
]))
parts.append(p('Open connections break often: a phone goes into a tunnel, or the network changes from Wi-Fi to mobile data. So the app must <b>reconnect</b> by itself, with a small random delay, and ask for "everything since the last position I saw". A <b>heartbeat</b> (a tiny message every 20 to 30 seconds) lets each side notice a dead connection. And the app must have a <b>fallback</b>: if push fails, it drops back to polling every 10 seconds, so the screen still moves.'))

parts.append(h2('The location pipeline'))
parts.append(p('Now follow one point from the courier to the customer. The courier\'s phone reads its GPS position and sends it every 5 seconds to a <b>location API</b>. The API does very little: it checks who sent it, rejects nonsense, and puts the point into a <b>queue</b>. Because of this, a sudden burst of points waits in line instead of crushing the database (this is the same idea as in Step 7). A <b>tracker</b> service reads the queue and does the real work.'))
parts.append(p(f'{B("Software or hardware?")} <b>GPS</b> is the hardware side of the story. About 30 satellites, each one carrying an atomic clock, circle the Earth and send out the time. The phone listens to several of them, compares the tiny differences in arrival time, and works out where it is, usually within a few metres. The satellite in the photo below is one of them. Everything after that moment, the API, the queue, Redis and the push gateway, is software that runs on our servers.'))
parts.append(photo('sbs_p7_gps_satellite.jpg', 'Real-life photo: a GPS satellite, the hardware that tells a phone where it is. The courier app only reads the answer (NASA artwork of a GPS IIF satellite, public domain, via Wikimedia Commons).', 380))
parts.append(img('sbs_48_location_pipeline.png', 'Diagram 2: From the courier phone to the customer screen.', '<b>How to read Diagram 2:</b> First, the courier phone sends a point every 5 seconds to the location API. Second, the API puts the point in a queue. Third, the tracker reads the queue. Fourth, the tracker saves only the <b>newest</b> point of that courier in Redis, replacing the old one. Fifth, it publishes the new position to the push gateway. Sixth, the gateway sends the position and the ETA down the open connection to the customer. History is saved later in cheap storage, not in the main database.'))
parts.append(p('Three details make this pipeline calm. <b>Keep only the latest</b>: the live map needs one point per courier, so Redis holds one small record for each, with a <b>TTL</b> (time to live) of a few minutes, and an offline courier disappears by itself. <b>Save history separately</b>: if we want a route replay or a dispute check, a worker writes batches of points to a time-series store or to object storage from Step 9, never into the order tables. <b>Spend the battery wisely</b>: the app sends more often when the courier moves fast and less often when standing still, and it batches several points into one request when the signal is weak.'))
parts.append(p('The tracker is a small case of <b>stream processing</b> (that is, handling a never-ending flow of events as they arrive). GPS points are noisy: the dot may jump 30 metres sideways for one reading. A simple filter averages the last few points, drops impossible jumps (a bicycle cannot move 2 km in 5 seconds) and snaps the dot to the road. The same stream then feeds the ETA, the "arriving soon" message and, later, analytics. Big systems use engines such as Kafka Streams or Flink for this; for FoodTown, one ordinary service reading the queue is enough.'))

parts.append(h2('Scaling live connections'))
parts.append(p('Open connections are a different kind of load. A normal request is over in milliseconds, but a live connection stays for the whole delivery, maybe 40 minutes. At 200,000 waiting customers, we hold 200,000 connections at once. Modern servers handle this because of <b>non-blocking I/O</b> (that is, one thread watches thousands of connections and works only on the ones that have news, using system features such as epoll). With this method, one gateway can hold about 50,000 connections, so four to five gateways serve the peak, with room to spare.'))
parts.append(p('Now a new problem appears. The courier\'s point arrives at the tracker, but the customer is connected to some <b>other</b> server. How does the tracker know which gateway to use? The answer is <b>publish and subscribe</b>, or <b>Pub/Sub</b>. The tracker publishes the position to a named channel, for example "order-9917". The gateway that holds the customer\'s connection has subscribed to that channel, so it receives the message and forwards it. No server needs to know where the others are. Redis has a Pub/Sub feature, and Kafka or a managed service can do the same at a larger size.'))
parts.append(p(f'{B("Why is it called publish and subscribe?")} It copies how a magazine works. The sender <b>publishes</b> an issue without knowing who reads it. Readers <b>subscribe</b> to the titles they care about, and each issue reaches exactly those readers. The sender and the receivers never meet. That is the same relation between the tracker and the gateways.'))
parts.append(p(f'{B("Software or hardware?")} Pub/Sub is <b>software</b>: a broker program that keeps a list of subscribers for each channel and copies each message to them. It runs on ordinary <b>hardware</b>, a few servers with plenty of memory and fast networking. A real-life picture is a radio station: one tower sends one signal, and every radio tuned to that frequency hears it, with no list of listeners at the tower.'))
parts.append(img('sbs_49_ws_scaling.png', 'Diagram 3: Many gateways, one Pub/Sub bus.', '<b>How to read Diagram 3:</b> First, each customer phone connects through the load balancer from Step 5. Second, the balancer spreads the phones over several gateways, and each phone then stays on its own gateway for the whole delivery. Third, every gateway is also connected to the Pub/Sub bus. When a position for "order 9917" is published, only the gateway that holds that customer\'s connection forwards it. To hold more phones, add another gateway.'))
parts.append(table(['Problem', 'Cause', 'Fix'], [
    ['A gateway restarts and thousands reconnect at once', 'Every phone retries at the same moment.', 'Random delay before each reconnect, and a drain period before shutting down.'],
    ['A customer connects to the wrong place after a reconnect', 'The new connection lands on a different gateway.', 'No problem: the gateway subscribes to the order channel again, and the app asks for the latest position.'],
    ['Messages are lost during a short break', 'Pub/Sub does not store messages for absent readers.', 'Read the newest position from Redis on every reconnect.'],
    ['A slow phone cannot keep up', 'The gateway buffer fills up.', 'Drop old positions, because only the newest one matters.'],
]))

parts.append(h2('Nearby couriers'))
parts.append(p('The second half of the story is for the dispatcher. When an order is ready, the system must find the best free courier near the restaurant. Comparing the restaurant with 20,000 couriers on every order is wasteful. The standard trick is a <b>geospatial index</b>: cut the map into square cells, give each cell a short id, and file each courier under the id of the cell that holds them. To find couriers near the restaurant, we read the restaurant\'s cell and its eight neighbours, and that is about five couriers to check, not twenty thousand.'))
parts.append(p('Real systems use a few cell schemes. <b>Geohash</b> (made by Gustavo Niemeyer in 2008) turns a latitude and longitude into a short string, where a longer string means a smaller cell. <b>Redis GEO</b> stores points with this idea and answers "who is within 2 km" in one command. <b>H3</b> is a grid of hexagons that Uber open-sourced in 2018, because every hexagon has the same distance to all its neighbours. <b>Quadtrees</b> keep splitting a busy square into four smaller ones. The right pick depends on the size of the system, and Redis GEO is enough for FoodTown.'))
parts.append(p(f'{B("Why is it called a geospatial index?")} <b>Geo</b> means earth and <b>spatial</b> means about space and position. An <b>index</b>, as in Step 4, is a lookup structure that avoids scanning everything. Together the name says: a lookup structure that finds things by their place on the earth, without checking them all.'))
parts.append(p(f'{B("Software or hardware?")} A geospatial index is <b>software</b>: a data structure kept in memory (in Redis, for example), plus the code that turns a position into a cell id. The map data under it comes from <b>hardware</b>, the satellites and the phone\'s GPS chip. A real-life picture is a city mailbox system. Letters are sorted by area code first, so a postman never reads every address in the country, only the ones in his own area and the next ones.'))
parts.append(img('sbs_50_geo_cells.png', 'Diagram 4: Map cells for finding nearby couriers.', '<b>How to read Diagram 4:</b> First, the map is cut into a grid, and every cell has an id. Second, each courier (a blue dot) is filed under the cell where they are, and the record is updated when they cross into a new cell. Third, the restaurant (the red dot) searches its own cell and the eight cells around it, shown in green. Only the couriers inside those cells are checked, and the rest of the city is never touched. A smaller cell is more exact, but more cells must be read.'))
parts.append(table(['Choice', 'Smaller cells', 'Bigger cells'], [
    ['Exactness', 'Closer to the real distance.', 'Rough, so check the real distance after.'],
    ['Cells to read', 'More cells for the same radius.', 'Fewer cells.'],
    ['Couriers per cell', 'Very few, maybe none.', 'Many, so more to filter.'],
    ['Good for', 'Dense city centres.', 'Quiet outer areas.'],
]))
parts.append(p('Once we have a short list, the system scores each courier: how far they are, how long since their last delivery, how many orders they carry now, and how well they know the area. The best one gets the offer, and the offer expires after 20 seconds, so the next courier is tried if the first one ignores it. This last part is a small version of the ride-hailing story in the Master Outline, named here for later.'))

parts.append(h2('ETA and notifications'))
parts.append(p('The customer wants a time, not a dot. The <b>ETA</b> (estimated time of arrival) has three parts: the time left to cook, the time for the courier to reach the restaurant, and the time to ride to the customer. A simple version uses distance divided by an average speed, plus a safety margin. A better one uses road maps and live traffic from a maps service, and learns from past trips. We recompute it when a new point arrives, but show a changed time only when the change is large enough, so the number does not flicker.'))
parts.append(p('Not every update needs an open screen. When the app is closed, the customer still wants "your courier is two minutes away". This is a <b>notification</b>: a short message sent through the phone maker\'s push service (Apple or Google) or by SMS or email. We send the important events only: order accepted, picked up, arriving soon, delivered. Each notification goes through a queue with retries, and it carries an id so that a retry never sends the same message twice, which is the idempotency idea that Step 11 uses for payments.'))
parts.append(table(['Event', 'Live screen', 'Push notification', 'SMS or email'], [
    ['Order accepted', 'Yes', 'Yes', 'Email receipt'],
    ['Courier assigned', 'Yes', 'Yes', 'No'],
    ['Courier moves', 'Yes, every few seconds', 'No', 'No'],
    ['Arriving soon', 'Yes', 'Yes', 'SMS if the app is not installed'],
    ['Delivered', 'Yes', 'Yes', 'Email with the receipt'],
]))

parts.append(h2('Security and operations basics'))
parts.append(table(['Area', 'What to do', 'Why'], [
    ['Who may watch', 'Check on connect that this customer owns this order, and use short-lived tokens.', 'Otherwise anyone could follow any courier.'],
    ['Privacy', 'Show the courier only during the delivery, round the position, and stop sharing at "delivered".', 'A courier\'s location is personal data.'],
    ['Courier app', 'Sign every point, and reject impossible jumps.', 'Stops fake positions and cheating.'],
    ['Connections', 'Limit connections per user and use TLS (wss://) only.', 'Stops abuse and eavesdropping.'],
    ['Retention', 'Delete detailed route history after a set time.', 'Less data kept means less risk.'],
    ['Monitoring', 'Watch open connections, point lag, reconnect rate and notification failures.', 'These show the live system is healthy.'],
]))

parts.append(h2('Our choice'))
parts.append(p('For FoodTown we keep the choice small. The courier app sends a point every 5 seconds to a <b>location API</b>, which puts it in a queue. A <b>tracker</b> keeps the newest point of each courier in <b>Redis</b>, with a short TTL, and publishes it on a <b>Pub/Sub</b> channel named after the order. A small group of <b>WebSocket gateways</b> (SSE would also work) holds the customer connections, and the app falls back to polling if push fails. Nearby couriers are found with <b>Redis GEO</b>. Notifications go through a queue to the phone push services. We do not add a stream engine, a custom map system or a separate time-series database yet, because the measurements do not ask for them.'))
parts.append(table(['Need', 'Choice', 'Why it is enough', 'What would change it'], [
    ['Live position to the customer', 'WebSocket gateways with Pub/Sub', 'Low delay, and gateways can be added.', 'Customers only watch: SSE is simpler.'],
    ['Handle the point flood', 'Queue, then Redis for the newest point', 'Absorbs bursts, and the database stays calm.', 'Very high rates: a log such as Kafka.'],
    ['Find nearby couriers', 'Redis GEO', 'One command, and fast.', 'Huge cities: H3 and a dedicated service.'],
    ['Route history', 'Batches to cheap storage', 'Cheap and rarely read.', 'Heavy analytics: a time-series database.'],
    ['Messages when the app is closed', 'Push services, SMS, email', 'Reaches the customer anywhere.', 'Strict delivery proof: add a provider with reports.'],
]))

parts.append(h2('The request flow now'))
parts.append(table(['Step', 'What happens', 'Who does it'], [
    ['1', 'The customer pays and the order is accepted. The app opens a live connection for this order.', 'Customer app, WebSocket gateway'],
    ['2', 'A courier is chosen from the nearby cells and accepts the offer.', 'Dispatch service, Redis GEO'],
    ['3', 'The courier app sends a point every 5 seconds.', 'Courier app, location API'],
    ['4', 'The queue passes the point to the tracker, which smooths it and saves the newest one in Redis.', 'Queue, tracker, Redis'],
    ['5', 'The tracker publishes the position and the new ETA on the order channel.', 'Pub/Sub'],
    ['6', 'The gateway that holds the customer\'s connection pushes it to the screen.', 'WebSocket gateway'],
    ['7', 'Key events also go out as push notifications, and history is saved in batches.', 'Notification service, worker'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Which step handles it'], [
    ['Customers see the courier move, without refreshing.', 'A payment request that is repeated can charge the customer twice.', 'Step 11'],
    ['Nearby couriers are found in milliseconds.', 'A whole data center can fail, and live connections with it.', 'Step 12'],
    ['The database is not hit by every location point.', 'Releases and monitoring are still partly by hand.', 'Step 13'],
    ['Notifications reach customers when the app is closed.', 'We have not yet counted the full cost of all these parts.', 'Step 14'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'What drives the cost', 'Illustrative size for FoodTown', 'How to keep it low'], [
    ['Gateways', 'Number of open connections and memory per connection.', 'Four to five small servers at the evening peak.', 'Scale in and out with the number of live orders.'],
    ['Redis and Pub/Sub', 'Memory for the newest points and message traffic.', 'Small: 20,000 records of about 100 bytes.', 'Short TTL, and publish only changes.'],
    ['Maps and ETA service', 'Number of route calls.', 'Can be the biggest line, since many maps services charge per request.', 'Recompute only when the change is large, and cache common routes.'],
    ['Notifications', 'Messages sent, especially SMS.', 'Push is almost free, SMS costs per message.', 'Use push first and SMS only as a fallback.'],
    ['History storage', 'Points kept and for how long.', 'Small, if stored in compressed batches.', 'Delete detail after the retention period.'],
]))
parts.append(p('These sizes are illustrative, and real prices change, so check your provider\'s price list. Step 14 turns them into a full cost review. The limits to remember are these: Pub/Sub does not keep messages for readers who are away, a GPS point can be wrong by tens of metres in a tall-building area, and each open connection uses memory, so the gateway count must follow the number of live orders.'))

parts.append(h2('Series roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['1', 'The problem and the simplest system', 'Requirements, one server, one database', 'Written'],
    ['2', 'Put it on the internet', 'Cloud VM, DNS, firewall, HTTPS, service manager', 'Written'],
    ['3', 'Users and security', 'Login, permissions, a clean API', 'Written'],
    ['4', 'Slow reads', 'Indexes and caching', 'Written'],
    ['5', 'Too much traffic', 'Load balancer, stateless servers, scaling out', 'Written'],
    ['6', 'The database becomes the limit', 'Replication and sharding', 'Written'],
    ['7', 'Slow jobs and sudden bursts', 'Queues, background workers, rate limiting', 'Written'],
    ['8', 'Too big for one codebase', 'Containers, Kubernetes, services', 'Written'],
    ['9', 'Heavy content', 'Object storage, CDN, search', 'Written'],
    ['10', 'Where is my food?', 'Real-time tracking', 'Written'],
    ['11', 'Money', 'Payments, idempotency, security hardening', 'Planned'],
    ['12', 'When things fail', 'Multiple zones and disaster recovery', 'Planned'],
    ['13', 'Shipping safely', 'CI/CD, testing, monitoring, infrastructure as code', 'Planned'],
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. Why does polling cost so much more than push when a million phones are waiting, and when is SSE enough instead of WebSocket?<br>2. Why do we keep only the newest courier point in Redis, and where does the history go?<br>3. The courier\'s point reaches the tracker, but the customer is connected to a different gateway. How does Pub/Sub solve this?<br>4. How does a map cell index find nearby couriers without checking all of them, and what is the trade-off of smaller cells?<br>5. A customer\'s phone goes into a tunnel and comes back 30 seconds later. List the three things the app should do to catch up.'))
body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 10</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
