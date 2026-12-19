"""Builds the HTML of Step 5 (load balancer, stateless servers, scaling out) for the Step by Step Understanding series.

Output: step5.html in the scratchpad folder, ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ouhblxcziufb.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step5.html'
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
def p(t): return f'<p>{t}</p>'
def B(t): return f'<b>{E(t)}</b>'


RAW = 'https://raw.githubusercontent.com/AkmKawser/System-Design/main/engine/scripts/cache/'


def img(name, cap='', read=''):
    extra = (f'<p class="c">{E(cap)}</p><p>{read}</p>' if cap else '')
    return f'<p class="c"><img src="{RAW}alex_xu_diagrams/{name}" width="864"></p>' + extra


def photo(name, cap, width=420):
    return f'<p class="c"><img src="{RAW}photos/{name}" width="{width}"></p><p class="c">{E(cap)}</p>'


parts = []
parts.append('<h1>Step 5: Too Much Traffic, Load Balancer and Scaling Out</h1>')
parts.append(p(f'{B("Series:")} Step by Step Understanding &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 5 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Networking or Database). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Scaling', '2.1.2', 'Vertical against horizontal scaling, and why a single machine hits a ceiling.'),
    ('Networking', '1.0.4', 'Proxies and load balancers: what stands in front of the servers.'),
    ('Load balancing', '2.2.3', 'Layer 4 against layer 7: how much of the request the balancer reads before choosing.'),
    ('Load balancing', '2.2.4', 'Round robin, least connections, weighted and hashing rules.'),
    ('Load balancing', '2.2.5', 'Health checks and failover: removing a dead server automatically.'),
    ('Caching', '2.4.1', 'Why the in-process cache moves to a shared store such as Redis.'),
    ('Performance', '2.1.3', 'Latency and throughput, the numbers used to size the fleet.'),
    ('Operations', '2.7.6', 'Autoscaling: adding and removing servers as the load changes.'),
    ('Cloud', '1.19.2', 'Rented virtual machines and managed load balancers on a cloud provider.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 4 FoodTown became fast. Indexes make the database find rows quickly, and a cache answers the most repeated questions from memory. A single request now takes a few milliseconds. But on Friday at 7 pm, when half the town orders dinner at the same time, the one backend machine still has to run every request by itself. Its processor (CPU) climbs to 100 percent, requests wait in a line, and customers see spinning wheels. That is, each request is cheap, but there are too many of them for one machine.'))
parts.append(p(f'{B("Key idea:")} when one machine is not enough, you can either buy a bigger machine (scale up) or run several ordinary machines side by side (scale out). Scaling out needs a new part in front, the <b>load balancer</b>, and it needs the backend servers to be <b>stateless</b> (they keep nothing important in their own memory), so that any server can answer any request.'))

parts.append(h2('What breaks in Step 4'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['The app crawls at the Friday dinner rush', 'One backend machine runs every request, so its CPU hits 100 percent.', 'Run several backend machines and share the requests.', 'Scaling up vs scaling out'],
    ['If the backend machine dies, FoodTown is down', 'There is only one, so it is a single point of failure.', 'Keep more than one, and stop sending requests to a dead one.', 'How it picks a server'],
    ['Every release makes the site go offline for a minute', 'The only machine must restart to take the new version.', 'Update the servers one at a time while the others keep working.', 'The load balancer'],
    ['A customer logs in, then is asked to log in again', 'The login memory lives inside one server, and the next request lands on another.', 'Keep login state outside the server, in a shared store.', 'Stateless backends'],
    ['The cache from Step 4 is different on every server', 'Each backend kept its own copy in its own memory.', 'Move the cache to one shared store such as Redis.', 'Stateless backends'],
]))

parts.append(h2('Measure first'))
parts.append(p('Before adding machines, prove that the machine is the limit. Adding servers costs money, so we want evidence. Look at four numbers during the rush. By this I mean we watch the machine itself, not only the app.'))
parts.append(table(['Term', 'Plain meaning', 'Example in FoodTown'], [
    ['Requests per second (RPS)', 'How many requests arrive each second. It measures load.', 'Normal evening: 40. Friday rush: 600.'],
    ['CPU utilisation', 'The share of the processor that is busy.', '35 percent on a quiet day, 100 percent at the rush.'],
    ['Saturation', 'The point where work waits in a line because the machine is full.', 'Requests queue for seconds, and some time out.'],
    ['Single point of failure', 'A part that, if it breaks, stops the whole system.', 'The one backend machine.'],
]))
parts.append(p('In our example one backend machine can serve about 200 requests per second before its CPU is full (an illustrative number; yours comes from a load test). The Friday rush brings 600. That is, we need about three machines of this size, plus a little spare room.'))

parts.append(h2('Scaling up vs scaling out'))
parts.append(p('There are two ways to get more capacity. <b>Scaling up</b> (also called vertical scaling) means replacing the machine with a bigger one: more CPU cores, more memory. <b>Scaling out</b> (also called horizontal scaling) means adding more machines of the same kind and sharing the work. Scaling up is simple, because nothing in the design changes. But a machine can only grow so far, the biggest machines cost much more per unit of power, and the machine is still a single point of failure.'))
parts.append(img('sbs_27_scale_up_out.png', 'Diagram 1: One bigger machine against many ordinary machines.', '<b>How to read Diagram 1:</b> First, look at the left side: one large machine. Its pill says it has a ceiling and that one failure stops everything. Then look at the right side: four ordinary machines that can grow by one at a time. That is, scaling up makes one thing stronger, while scaling out makes the group bigger and removes the single point of failure.'))
parts.append(table(['Question', 'Scale up (bigger machine)', 'Scale out (more machines)'], [
    ['What changes in the design?', 'Nothing. Same program, bigger box.', 'We need a load balancer, and the servers must be stateless.'],
    ['How far can it go?', 'Up to the biggest machine the provider sells.', 'Almost without limit, one machine at a time.'],
    ['What if one machine fails?', 'Everything fails.', 'The others keep serving.'],
    ['How do we upgrade without downtime?', 'We cannot easily; the one machine must restart.', 'Update one server at a time.'],
    ['When is it the right choice?', 'A quick fix, or a database that is hard to split (Step 6).', 'Stateless backends such as ours.'],
]))
parts.append(p(f'{B("Software or hardware?")} A backend <i>server</i> is both. The machine is <b>hardware</b>: a real computer in a data centre, with a processor, memory and a disk, usually a flat metal box about the height of a pizza box, slid into a tall rack with many others. The backend <b>program</b> that runs on it is software. When we scale out, we add more machines, so the real-life picture below is what "many ordinary machines" looks like in practice. By this I mean cloud providers run thousands of such boxes, and our virtual machine is a slice of one of them.'))
parts.append(photo('sbs_p4_farm.jpg', 'Real-life photo: four racks of ordinary rack-mounted servers in a data room (Midom, Wikimedia servers, CC BY 2.0, via Wikimedia Commons).'))
parts.append(p(f'{B("Our choice:")} scale out. FoodTown runs three identical backend machines. We keep the database on one machine for now, because splitting a database is harder and has its own step.'))

parts.append(h2('The load balancer'))
parts.append(p('With three backends, customers still need one address to type. A <b>load balancer</b> is the single front door. Customers connect to it, and it hands each request to one of the backends. Customers never learn that there are three servers, and we can add, remove or restart servers behind the door without anyone noticing. That is, the load balancer is what turns many machines into one product.'))
parts.append(p('The name is plain: it balances the <b>load</b> (the work) across the servers so that none is overloaded while another sits idle. The idea is old. Telephone companies shared incoming calls across operators long before computers, and web companies in the late 1990s began putting dedicated devices in front of their first server farms to do the same for web traffic. Today the same job is done by software such as <b>nginx</b> or <b>HAProxy</b>, or by a managed cloud service.'))
parts.append(p(f'{B("Software or hardware?")} The load balancer is <b>software</b>: a program, not a box. Like every program, it runs on a real machine. We can run it on a small machine of our own, or we can rent it as a service from the cloud provider, who runs it on machines we never see. Some large companies still buy dedicated hardware appliances, but they run the same kind of program inside. The diagram below draws it that way, as a program inside its own machine.'))
parts.append(img('sbs_28_load_balancer.png', 'Diagram 2: One address for customers, several backends behind the load balancer.', '<b>How to read Diagram 2:</b> First, follow arrow 1: customers send every request to one address, the load balancer program. Second, follow arrow 2 and its two siblings: the balancer hands each request to one of the three backends. Third, follow the purple arrows: all backends read and write the same shared database. That is, the work is spread, but the data stays in one place.'))
parts.append(p('Where does the balancer live in the network? It sits behind the firewall from Step 2 and in front of the backends. HTTPS (the encrypted connection from Step 2) usually ends at the balancer, which then talks to the backends over our private network. That is, the certificate lives in one place instead of on three machines.'))

parts.append(h2('How it picks a server'))
parts.append(p('The balancer needs a rule for choosing. The simplest rules work well for a stateless backend, because every server can do any job.'))
parts.append(table(['Rule', 'How it works', 'Good for', 'Weak spot'], [
    ['Round robin', 'Take turns: server 1, server 2, server 3, then 1 again.', 'Servers of equal size and requests of similar cost.', 'Ignores how busy each server is right now.'],
    ['Least connections', 'Send the next request to the server with the fewest requests in progress.', 'Requests with very different durations.', 'Needs the balancer to keep a count.'],
    ['Weighted', 'Give a bigger server a larger share, for example 2 for big and 1 for small.', 'Mixed machine sizes.', 'The weights must be updated by hand.'],
    ['Hash on a key', 'The same key (such as a user id) always goes to the same server.', 'Caches kept on each server.', 'Uneven load, and a server change moves many keys.'],
]))
parts.append(p('A rule is not enough on its own. Servers fail. So the balancer runs a <b>health check</b>: every few seconds it sends a tiny request, for example to a "/health" address on each backend, and expects a quick "OK". A server that does not answer a few times in a row is marked down, and the balancer stops sending it customers until it answers again. That is, a crashed server costs us a little capacity, but customers never reach it.'))
parts.append(img('sbs_29_health_check.png', 'Diagram 3: Taking turns, and skipping a server that fails its health check.', '<b>How to read Diagram 3:</b> First, follow arrows 1 and 2: the balancer sends requests to backends 1 and 3 in turn. Then look at the dashed red arrow to backend 2: the health check gets no answer, so the balancer marks it down and sends it nothing. Last, notice the yellow pill: the server is skipped only until it answers again. That is, failures are handled automatically, with no one awake at night.'))
parts.append(p('The load balancer also makes safe releases possible. To ship a new version, we take server 1 out of the pool, update it, wait for it to pass its health check, put it back, and then do server 2 and server 3. At no point is the site down. The names for this are rolling update and, more broadly, zero-downtime deployment, which Step 13 covers in full.'))

parts.append(h2('Stateless backends'))
parts.append(p('Scaling out has one trap. Suppose the backend remembers that Sam is logged in by keeping a note in its own memory. Sam\'s first request lands on server A, which knows Sam. His next request lands on server B, which has never heard of Sam, so it says "please log in". The same thing happens to the menu cache from Step 4, because each server holds its own copy, and the copies disagree after a change. By this I mean the servers have <b>state</b> (memory about earlier requests) that other servers cannot see.'))
parts.append(p('The fix is to make the backend <b>stateless</b>: a server may keep nothing between requests that another server would need. Anything that must be remembered goes somewhere every server can reach. There are two good places. In Step 3 we already used a signed token, which carries the login proof inside the request itself, so any server can check it without a lookup. For everything else, such as the cache and any server-side session, we use one shared store.'))
parts.append(img('sbs_30_stateless.png', 'Diagram 4: Memory inside each server fails, one shared store works.', '<b>How to read Diagram 4:</b> First, look at the left side: Sam logs in through server A, and A remembers him. Then his next request reaches server B (arrow 2), which does not know him, so it fails. Last, look at the right side: both servers read the same shared store, so either one recognises Sam. That is, when servers keep nothing private, the balancer can send any request anywhere.'))
parts.append(table(['What the backend needs to remember', 'Where it lives now', 'Why'], [
    ['Who is logged in', 'In the signed token the app sends with each request (Step 3).', 'Any server can verify the signature, so no lookup is needed.'],
    ['Cached menus and the open-restaurant list', 'A shared in-memory store such as Redis.', 'All servers see the same copies, and one delete clears them for everyone.'],
    ['Orders, users, restaurants', 'The database.', 'It is the permanent record, and all servers share it.'],
    ['Uploaded files such as photos', 'Not on the server disk. A shared file store (Step 9).', 'A file saved on server A would be missing on server B.'],
]))
parts.append(p(f'{B("Software or hardware?")} Redis is <b>software</b>: a program that keeps data in the memory (RAM) of a machine and answers very quickly over the network. The memory itself is hardware, the same kind of chips as in a laptop. It is drawn in Diagram 4 as a cylinder labelled "Shared store". We run it on its own machine, or rent it as a managed service from the cloud provider. Because it is one more machine we depend on, a real design keeps a spare copy of it, a topic for Step 12.'))

parts.append(h2('What the load balancer fixes, and what it does not'))
parts.append(table(['Problem', 'Fixed?', 'Why'], [
    ['Friday rush overloads the backend', 'Yes', 'Three servers share the 600 requests per second.'],
    ['One backend dies', 'Yes', 'The health check removes it, and the other two continue.'],
    ['Releases cause downtime', 'Yes', 'Update one server at a time.'],
    ['The load balancer itself dies', 'No', 'It is now the single point of failure. Real systems run two of them, or use a managed service that already does.'],
    ['The one database is overloaded', 'No', 'All three backends now hit the same database, and it can become the new limit. This is Step 6.'],
    ['Slow work such as sending receipts delays a request', 'No', 'The request still waits for it. This is Step 7.'],
]))

parts.append(h2('Cost and limits'))
parts.append(p('Scaling out costs more machines: three backends instead of one, plus the load balancer and the shared store. In money that is roughly three to five small cloud machines instead of one (check current prices with your provider). In return we get capacity for the rush, no single backend failure that stops FoodTown, and releases without downtime. The costs we cannot see on the bill are complexity and testing: we now have to think about two requests running at the same moment on different machines. That is, the system is stronger, but a little harder to reason about.'))
parts.append(table(['Cost or limit', 'What it means', 'How we keep it small'], [
    ['More machines to pay for', 'Three backends instead of one.', 'Start with the number the load test needs, plus a spare, and add more only when the numbers say so.'],
    ['Idle capacity outside the rush', 'At 3 pm the servers are mostly empty.', 'Autoscaling adds and removes servers with the load (pillar note 2.7.6, Step 13).'],
    ['Harder debugging', 'A request may touch any of three servers, so the logs are spread out.', 'Central logs and a request id, Step 13.'],
    ['The balancer and the shared store', 'Two new parts that can fail.', 'Run a spare of each, Step 12.'],
]))

parts.append(h2('Series roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['1', 'The problem and the simplest system', 'Requirements, one server, one database', 'Written'],
    ['2', 'Put it on the internet', 'Cloud VM, DNS, firewall, HTTPS, service manager', 'Written'],
    ['3', 'Users and security', 'Login, permissions, a clean API', 'Written'],
    ['4', 'Slow reads', 'Indexes and caching', 'Written'],
    ['5', 'Too much traffic', 'Load balancer, stateless servers, scaling out', 'Written'],
    ['6', 'The database becomes the limit', 'Replication and sharding', 'Planned'],
    ['7', 'Slow jobs and sudden bursts', 'Queues, background workers, rate limiting', 'Planned'],
    ['8', 'Too big for one codebase', 'Containers, Kubernetes, services', 'Planned'],
    ['9', 'Heavy content', 'Object storage, CDN, search', 'Planned'],
    ['10', 'Where is my food?', 'Real-time tracking', 'Planned'],
    ['11', 'Money', 'Payments, idempotency, security hardening', 'Planned'],
    ['12', 'When things fail', 'Multiple zones and disaster recovery', 'Planned'],
    ['13', 'Shipping safely', 'CI/CD, testing, monitoring, infrastructure as code', 'Planned'],
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. What is the difference between scaling up and scaling out, and why does FoodTown choose scaling out?<br>2. What does a load balancer do, and what does a health check add to it?<br>3. Why must the backend be stateless, and where do the login proof and the cache live now?<br>4. Which two problems does the load balancer not fix, and in which steps do we meet them?'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 5</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
