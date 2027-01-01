"""Builds the HTML of Step 12 (when things fail) for the Project series.

Output: step12.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-yzngzuumqfhe.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step12.html'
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
parts.append('<h1>Step 12: When Things Fail. Zones, Regions and Disaster Recovery</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 12 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Networking or Reliability). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.15.7', 'Reliability and disaster recovery on the cloud: the four standard recovery strategies and their cost.'),
    ('Fundamentals', '1.19.1', 'Global infrastructure: regions, availability zones and edge locations, the physical map we build on.'),
    ('Theory', '2.1.5', 'Availability math and RPO/RTO: how to turn "never down" into numbers we can plan and price.'),
    ('Theory', '2.1.9', 'Quorums, split-brain and fencing: how two copies avoid both thinking they are in charge.'),
    ('Edge', '2.2.1', 'Global traffic routing: GeoDNS, anycast and BGP send each user to a healthy region.'),
    ('Edge', '2.2.5', 'High availability, health checks and failover: how a dead server is noticed and replaced.'),
    ('Data', '2.3.3', 'Single-leader and multi-leader replication: how copies of the database are kept and promoted.'),
    ('Reliability', '2.6.5', 'Graceful degradation and multi-region active-active: keep the core working when parts fail.'),
    ('Reliability', '2.6.6', 'Chaos engineering and disaster-recovery drills: break things on purpose to prove the plan works.'),
    ('Reliability', '2.6.7', 'Cell-based architecture: keep the blast radius of one failure small.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 11 the customer can pay safely: a retry cannot charge twice, card numbers never reach us, and every cent has a ledger entry. FoodTown now takes real money, and that raises the price of every minute of downtime. Until now we asked "how do we make it faster?" and "how do we make it safer?". This step asks a harder question: <b>what happens when a whole piece of the world breaks?</b>'))
parts.append(p('Here is the danger. It is Friday at 7 pm, the busiest hour of the week. A power cut, a cooling failure or a bad network cable takes down the building that holds all our servers. Every part we built so far, the load balancer, the app servers, the cache, the database and the queue, is in that one building. The app is simply gone. Orders already paid are not cooked, couriers see nothing, and customers uninstall. In 2021 a fire destroyed a large data center of the European provider OVHcloud in Strasbourg, and some customers lost both their servers and their backups, because the backups sat in the same place.'))
parts.append(p(f'{B("Key idea:")} assume that <b>everything fails, in every size</b>: a disk, a server, a rack, a whole building (a zone) and a whole city (a region). First, write down how much downtime and how much lost data the business can accept: the <b>RTO</b> and the <b>RPO</b>. Second, spread the system over several <b>availability zones</b>, so that one building can burn without stopping us. Third, keep a copy of the data and a ready environment in a second <b>region</b>. Fourth, make <b>failover</b> automatic where it must be fast. Fifth, <b>practise</b> the failure before it is real, and keep one failure from hurting every customer by splitting the system into <b>cells</b>.'))

parts.append(h2('What breaks in Step 11'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['The whole app is down for hours', 'Every server and the database sit in one building.', 'Spread over several availability zones.', 'Zones and regions'],
    ['Nobody can say how much downtime is acceptable', 'Reliability was never turned into numbers.', 'Availability targets, RPO and RTO.', 'Measure first'],
    ['The database server dies and orders are lost', 'There is one copy, or the copy is behind.', 'A replica in another zone, with automatic promotion.', 'Replication and failover'],
    ['Two database servers both accept orders', 'A network cut makes each think the other is dead.', 'Quorum and fencing against split-brain.', 'Replication and failover'],
    ['A city-wide outage takes everything', 'All data and capacity are in one region.', 'A second region and a recovery strategy.', 'Disaster recovery'],
    ['Users in far countries wait or get errors', 'All traffic goes to one place.', 'GeoDNS and health-based routing.', 'Global traffic routing'],
    ['One bad customer or bug hurts everyone', 'All customers share every part.', 'Cells and graceful degradation.', 'Cells and graceful degradation'],
    ['The recovery plan fails on the day', 'It was written once and never tried.', 'Drills and chaos experiments.', 'Practise failure'],
]))

parts.append(h2('Measure first'))
parts.append(p('To plan for failure we first give "available" a number. <b>Availability</b> is the share of time the service works. It is written in <b>nines</b>: 99.9 percent is "three nines". By this I mean that each extra nine cuts the allowed downtime by ten times, and costs a lot more.'))
parts.append(table(['Availability', 'Name', 'Downtime per 30-day month', 'Downtime per year'], [
    ['99 percent', 'Two nines', 'About 7.2 hours', 'About 3.65 days'],
    ['99.9 percent', 'Three nines', 'About 43 minutes', 'About 8.8 hours'],
    ['99.99 percent', 'Four nines', 'About 4.3 minutes', 'About 53 minutes'],
    ['99.999 percent', 'Five nines', 'About 26 seconds', 'About 5.3 minutes'],
]))
parts.append(p('Two more numbers describe a disaster. The <b>RTO</b> (recovery time objective) is how long the service may stay down. The <b>RPO</b> (recovery point objective) is how much recent data we may lose, measured in time: an RPO of 5 minutes means that after a disaster we may lose at most the last 5 minutes of orders. Both are business decisions, so they are set from what a lost minute costs, and then the engineers pick the cheapest design that meets them.'))
parts.append(table(['Term', 'Plain meaning', 'FoodTown target (illustrative)'], [
    ['Availability goal', 'Share of time the order flow works.', '99.9 percent, about 43 minutes of downtime a month.'],
    ['RTO for one zone failing', 'How fast the app is back after one building is lost.', 'Under 2 minutes, automatic.'],
    ['RPO for one zone failing', 'How much data we may lose when one building is lost.', 'Zero: orders and payments are copied to a second zone at once.'],
    ['RTO for a region failing', 'How fast we are back after a whole city is lost.', '30 minutes, started by a person and a runbook.'],
    ['RPO for a region failing', 'How much data we may lose in that case.', '5 minutes, because the second region copies a little behind.'],
    ['Cost of one hour down at peak', 'Lost orders plus refunds plus trust.', 'Set by the business; it decides how many nines are worth buying.'],
]))
parts.append(p('These are illustrative numbers; yours come from your own business. Two simple rules of arithmetic help. First, parts in a row multiply: if the app, the database and the load balancer are 99.9, 99.9 and 99.99 percent available, the chain is only about 99.79 percent, worse than any one part. Second, parts side by side improve the result: two independent zones that are each 99.9 percent available give 1 minus 0.001 times 0.001, which is 99.9999 percent, but only if they fail independently. A shared power line or a shared bad deploy breaks that "if", and that is why we also need regions and cells.'))

parts.append(h2('Zones and regions'))
parts.append(p('A cloud provider runs its machines in a <b>region</b>, a geographic area such as a metro area or a country, and each region is divided into several <b>availability zones</b>. A zone is one or more data centers with their own power, cooling and network, kept far enough from the others that one fire or flood does not take two, and close enough that they talk fast, within a few milliseconds. Amazon introduced availability zones in 2008, and every large cloud now follows the same model.'))
parts.append(p(f'{B("Why is it called an availability zone?")} The word <i>zone</i> comes from the Greek <i>zone</i>, a belt or an area marked off from others. The name fits: it is an area marked off so that trouble inside it does not cross the line, and the word <i>availability</i> says the purpose, which is to keep the service available. A <i>region</i> comes from the Latin <i>regio</i>, a direction or a district.'))
parts.append(p(f'{B("Software or hardware?")} A zone is mostly <b>hardware</b>: buildings, racks, servers, switches, and the power and cooling plant, including batteries and diesel generators that carry the load when the street power fails. What we add on top is <b>software</b>: a load balancer that spreads traffic over servers in several zones, and health checks that remove a dead zone. A real-life picture is a chain of shops in different parts of town: a burst water pipe closes one shop, and the others keep selling.'))
parts.append(photo('sbs_p9_backup_generator.jpg', 'Real-life photo: a standby diesel generator on a concrete pad outside a building. When the grid power fails, it starts and keeps the equipment running. Data centers use much larger ones, with batteries to bridge the first seconds. This is the hardware that makes a zone independent of the street power (photo by Cantons-de-l\'Est, released under CC0, via Wikimedia Commons).', 380))
parts.append(img('sbs_55_zones.png', 'Diagram 1: One region with three zones, and one zone down.', '<b>How to read Diagram 1:</b> First, customers reach a load balancer. Second, the load balancer spreads requests over app servers in Zone A, Zone B and Zone C, and each zone has its own database copy. Third, Zone C fails, shown in red. Fourth, the health checks notice, so the load balancer stops sending traffic there (the dashed arrow). Fifth, Zones A and B take the extra load and a replica becomes the primary if the primary was in the failed zone. The customers never see an error page.'))
parts.append(table(['Failure size', 'Example', 'What survives it', 'Cost to defend'], [
    ['A process', 'An app crashes on a bad request.', 'Restart by the orchestrator (Step 8).', 'Almost nothing.'],
    ['A server', 'A machine loses its power supply.', 'Many servers behind a load balancer (Step 5).', 'One extra server.'],
    ['A rack or a zone', 'A building loses power or cooling.', 'Servers and a database copy in at least two zones.', 'About one extra zone of capacity.'],
    ['A region', 'A city-wide outage or a regional software fault.', 'A second region with data and a recovery plan.', 'A large share of a second environment.'],
    ['A provider or an account', 'A wrong setting locks the account, or the provider fails.', 'Separate accounts, off-site backups, sometimes a second provider.', 'High; only for the most critical systems.'],
]))
parts.append(p('The rule of thumb is simple: always use at least two zones, and size each so that the remaining zones can carry the full load when one is lost. With three zones, each can run at about two thirds of its limit, because the other two share the third zone\'s traffic. With two zones, each must be kept below half, which wastes more money, so three zones are the usual choice.'))

parts.append(h2('Replication and failover'))
parts.append(p('Servers without state are easy to spread, but the database is different: it holds the truth. Step 6 introduced <b>replication</b>, copying every change from a <b>primary</b> (also called the leader) to one or more <b>replicas</b>. Now the replicas have a second job: one of them must be ready to take over. The takeover is called <b>failover</b>.'))
parts.append(p(f'{B("Why is it called failover?")} The phrasal verb "to fail over" means to move to a backup when the main one fails: the work goes <i>over</i> to the spare. The idea is old in telephone exchanges and mainframes, and it fits the core concept exactly, because the name tells you the action: on failure, pass the job over.'))
parts.append(p('There are two ways to copy data, and the choice sets the RPO. With <b>synchronous</b> replication the primary waits until the replica has saved the change before it tells the customer "done". Nothing is lost if the primary dies (the RPO is zero), but every write is a little slower, and if the replica is unreachable the writes stop. With <b>asynchronous</b> replication the primary answers at once and copies in the background. It is fast and it tolerates distance, but the replica is a little behind, and a failure loses the last moments. This gap is the <b>replication lag</b>. A common design is to use synchronous copying to a second zone, which is close, and asynchronous copying to a second region, which is far.'))
parts.append(table(['Copy mode', 'How it works', 'RPO', 'Speed', 'Typical use'], [
    ['Synchronous', 'The primary waits for the replica to confirm.', 'Zero', 'Slower writes', 'Another zone in the same region.'],
    ['Asynchronous', 'The primary answers first and copies later.', 'Seconds to minutes', 'Fast writes', 'Another region.'],
    ['Semi-synchronous', 'Wait for one of several replicas, copy to the rest later.', 'Near zero', 'In between', 'A balance of both.'],
    ['Backup only', 'A snapshot or log archive copied to other storage.', 'Minutes to hours', 'No write cost', 'Last line of defence, and the cheapest.'],
]))
parts.append(p('Failover has a dangerous moment. A network cut can separate the primary from the rest, so the other nodes think it died and promote a replica, while the old primary is still alive and still accepting writes. Now two servers both believe they are the primary. This is called <b>split-brain</b>, and it is worse than being down, because two histories of orders and payments appear and cannot be merged cleanly. The name is a medical picture: a brain whose two halves no longer talk, so each acts alone.'))
parts.append(p('Two tools prevent it. A <b>quorum</b> means that a decision needs the agreement of a majority. With three nodes, any two make a majority, so the side with only one node knows it is in the minority and must stop. The word comes from Latin <i>quorum</i>, "of whom", from an old legal phrase naming the people whose presence made a meeting valid. A <b>fencing token</b> is a number that grows with every new leader. The storage layer remembers the highest number it has seen and rejects any write that carries a lower one, so a stale old primary is shut out even if it does not know it was replaced. Martin Kleppmann explained this idea clearly in his 2017 book <i>Designing Data-Intensive Applications</i>. Consensus protocols such as Raft (Diego Ongaro and John Ousterhout, 2014) and Paxos (Leslie Lamport, first written in 1989 and published in 1998) package the election and the quorum together, and managed databases use them for you.'))
parts.append(p(f'{B("Software or hardware?")} Replication, quorum and fencing are <b>software</b>: a log of changes shipped over the network, a vote, and a counter. They run on database <b>hardware</b>, disks and network links in different zones. A real-life picture is a council with a rule that a vote counts only when more than half the members are in the room: if the room is cut in two, only the larger half may decide, and it hands the chair a new badge number so the old chair\'s orders are ignored.'))
parts.append(p('Automatic failover also depends on <b>health checks</b>. A shallow check only asks "is the process alive?". A deep check asks "can you really do your job, for example read from the database?". Use both: the shallow one to restart quickly, the deep one to decide traffic. A common mistake is a deep check that depends on a shared part, so that one slow database makes every server look dead and the load balancer removes all of them at once. Choose what a check depends on with care.'))

parts.append(h2('Disaster recovery'))
parts.append(p('A <b>disaster</b> is a failure larger than the normal redundancy handles: a whole region, a corrupted database, a mistaken delete, or an attack. <b>Disaster recovery</b> (DR) is the plan and the machinery to come back from it within the RTO and RPO. The history: after the large mainframe computers of the 1970s and 1980s became vital to banks, companies began renting "hot sites" for emergencies, and in the early 1990s the user group SHARE described seven tiers of recovery, from carrying tapes by van to full mirroring. The words RPO and RTO grew out of that era of planning.'))
parts.append(p(f'{B("Why is it called disaster recovery?")} <i>Disaster</i> comes from Italian <i>disastro</i>, from <i>dis-</i> (bad) and <i>astro</i> (star): an event blamed on an unlucky star, so, a big misfortune beyond our control. <i>Recovery</i> is getting back to a normal state. The name matches the core concept: we cannot prevent every misfortune, so we prepare the way back.'))
parts.append(p('Cloud providers describe four standard strategies. They differ in how much of the second environment is already running, which sets both the cost and the recovery time.'))
parts.append(table(['Strategy', 'What waits in the second region', 'RTO', 'RPO', 'Relative cost'], [
    ['Backup and restore', 'Only backups. Everything else is built after the disaster.', 'Hours', 'Hours', 'Lowest'],
    ['Pilot light', 'The database copy runs. App servers are off and ready to be started.', 'Tens of minutes', 'Minutes', 'Low'],
    ['Warm standby', 'A small but complete copy runs all the time and is scaled up when needed.', 'Minutes', 'Seconds to minutes', 'Medium'],
    ['Active-active', 'Two or more regions all serve real users at the same time.', 'Near zero', 'Near zero', 'Highest'],
]))
parts.append(p(f'{B("Software or hardware?")} A DR plan is a mix. The <b>hardware</b> is a second set of machines and storage in another region, or the right to rent them quickly. The <b>software</b> is the replication, the infrastructure code that can rebuild an environment, the DNS change, and the runbook, the written step-by-step list. A real-life picture is a spare key and a spare flat: the key in a safe at your aunt\'s house is a backup, and a second flat with the fridge already stocked is warm standby.'))
parts.append(img('sbs_56_rpo_rto.png', 'Diagram 2: RPO and RTO on a timeline.', '<b>How to read Diagram 2:</b> First, follow the time arrow from left to right. Second, the blue dot is the last good backup or copy, the red dot is the failure, and the green dot is the moment the service is back. Third, the orange stretch between blue and red is the data written since the last copy, which is lost: its length is the RPO. Fourth, the red stretch between red and green is the time the service is down: its length is the RTO. Fifth, the examples at the bottom say what an RPO of 5 minutes and an RTO of 15 minutes would mean.'))
parts.append(p('Many disasters are not a burning building. They are a human mistake: a wrong command that deletes a table, or a bad release that writes wrong data. Replication copies the mistake to every replica within seconds, so replicas are <b>not</b> backups. This is why we keep <b>point-in-time recovery</b>, a stream of the change log plus periodic snapshots, so we can rewind the database to the minute before the mistake. The backups should be stored in a different region and, for the most critical data, in a different account with separate permissions. The OVHcloud fire of 2021 and several ransomware cases teach the same lesson: a backup next to the original, or reachable with the same password, is not a safe backup.'))

parts.append(h2('Global traffic routing'))
parts.append(p('When a second region exists, users must be sent to it, and away from a failed one. The first tool is <b>DNS</b>, the phone book of the internet. An ordinary DNS answer is the same for everyone. <b>GeoDNS</b> answers differently depending on where the asker is, or on which region is healthy and fastest, so a user in Asia gets the address of the Asia region and a user in Europe gets the European one. If a health check shows a region is down, the DNS stops returning its address. DNS was designed by Paul Mockapetris in 1983, and the idea of answering by location came later with large content networks.'))
parts.append(p('Two other tools work lower in the network. With <b>anycast</b>, the same IP address is announced from many places, and the routers of the internet deliver each packet to the nearest one. The name comes from "any" plus "cast", a delivery to any one of a group, in contrast to unicast (one) and multicast (many). The routing between big networks uses <b>BGP</b>, the Border Gateway Protocol, first described in 1989 on the back of two napkins by engineers Kirk Lougheed and Yakov Rekhter, according to the well-known story. It decides which path a packet takes between networks.'))
parts.append(p('DNS answers are <b>cached</b> for a time called the TTL (time to live). If the TTL is one hour, some users keep the old address for an hour after a failover. So for the records that matter in a disaster, we set a short TTL, such as 60 seconds, before we need it.'))
parts.append(p(f'{B("Software or hardware?")} GeoDNS is <b>software</b>: DNS servers with rules and health checks. Anycast and BGP are software too, but they run on <b>hardware</b>, the routers and cables that join the networks of the world. A real-life picture is a postal sorting office that sends a letter to the nearest working post office, and sends it to the next nearest when one is closed.'))
parts.append(img('sbs_57_regions.png', 'Diagram 3: Two regions behind GeoDNS.', '<b>How to read Diagram 3:</b> First, users in Asia and in Europe ask the GeoDNS with health checks (top centre). Second, each group is sent to its nearest region. Third, each region has its own app servers, cache and database. Fourth, the Asia database is the primary, and it copies its changes in the background (the purple arrow) to the replica in the European region. Fifth, if Region 1 fails, the DNS stops sending traffic there and the replica in Region 2 is promoted. Some of the last writes may be missing, and that gap is the RPO.'))

parts.append(h2('Cells and graceful degradation'))
parts.append(p('Zones and regions protect against failures of the <b>place</b>. A different kind of failure comes from the <b>software</b> itself: a bad release, a poisoned message, one huge customer that overloads a shared database. Those hit every zone at once, since all zones run the same code. The answer is to limit the <b>blast radius</b>, the share of customers that one failure can hurt. The term comes from explosives: the radius around a blast that is damaged.'))
parts.append(p('A <b>cell</b> is a complete, independent copy of the whole service, with its own app servers, cache and database, that serves only a slice of the customers. A small <b>cell router</b> sends each customer to their cell by customer id. If Cell 3 fails, only the customers of Cell 3 are affected, and a new release can go first to one cell and be watched before the others get it. Amazon described this design in its Builders\' Library in 2019, and it is also how Route 53 uses "shuffle sharding". The name comes from biology and from ships: a living body is made of cells, and a ship is made of watertight compartments, so that a hole floods one part and not the whole hull.'))
parts.append(p(f'{B("Software or hardware?")} A cell is a <b>software</b> design: the same code, deployed several times, with a router in front. It is built from ordinary <b>hardware</b> in one or more zones. A real-life picture is a food court with separate kitchens: a fire in one kitchen closes one stall, and the other stalls keep serving.'))
parts.append(img('sbs_58_cells.png', 'Diagram 4: Cells keep a failure small.', '<b>How to read Diagram 4:</b> First, the cell router at the top sends each customer to a cell by customer id. Second, each cell has its own app servers and its own database. Third, Cell 3 fails, shown in red. Fourth, customers in Cells 1 and 2 notice nothing. Fifth, only the customers of Cell 3, one third of them, are affected. The smaller each cell, the smaller the blast radius, at the price of more copies to run.'))
parts.append(p('The second protection is <b>graceful degradation</b>: when something fails, drop the least important features and keep the core working. The word graceful means the system gives way slowly and politely, not in a crash. For FoodTown the core is "place an order and pay", and everything else can be reduced.'))
parts.append(table(['If this fails', 'The app still does', 'What is switched off or simplified'], [
    ['Recommendations service', 'Show the plain restaurant list.', 'Personal suggestions and "you may like".'],
    ['Search service', 'Browse by category and nearby.', 'Free-text search.'],
    ['Live tracking (Step 10)', 'Show the order status text, such as "On the way".', 'The moving map.'],
    ['Promotions service', 'Charge the normal price.', 'Coupons, with a short notice.'],
    ['Payment provider (Step 11)', 'Keep the cart safe and offer to retry or pay by another way.', 'New card payments, for a while.'],
    ['Database primary during failover', 'Let customers browse menus from the cache and replicas.', 'New orders, for under 2 minutes.'],
]))

parts.append(h2('Practise failure'))
parts.append(p('A recovery plan that was never tried is only a hope. Real failures bring surprises: a password that nobody remembers, a runbook step that is out of date, a replica that was silently broken for months. The cure is to practise. A <b>DR drill</b> is a planned exercise: pretend the region is lost, then actually switch to the second one, measure the real RTO and RPO and fix what failed. Amazon used a drill of this kind called a "GameDay" in the mid-2000s, started by Jesse Robbins, who was known there as "Master of Disaster".'))
parts.append(p('<b>Chaos engineering</b> goes one step further and breaks things on purpose in a controlled way, while people watch. Netflix made it famous around 2011 with a tool called Chaos Monkey, which switched off random servers in production, and a 2015 set of principles described the method: state what "normal" looks like, make a guess that it will stay normal, inject a failure, and look for a difference. The name is a joke with a point: a monkey let loose in the data center would smash things at random, so engineers must build systems that do not care.'))
parts.append(p(f'{B("Software or hardware?")} A drill is a <b>people and software</b> activity: a schedule, a runbook and scripts that stop services or block a network path. The thing it tests is the <b>hardware</b> in the second zone or region, and whether the whole chain can really run there. A real-life picture is a fire drill in a school: everyone leaves the building by the real doors on a normal Tuesday, so that on the bad day nobody has to think.'))
parts.append(table(['Practice', 'How often', 'What it proves'], [
    ['Restore a backup into a fresh database', 'Every month', 'The backup is complete and readable, and we know the restore time.'],
    ['Zone failure test', 'Every quarter', 'Traffic and the database move to the other zones with no manual work.'],
    ['Region failover drill', 'Twice a year', 'The second region can carry the load within the RTO.'],
    ['Chaos experiment in a safe window', 'Every month', 'A single server or dependency loss does not hurt customers.'],
    ['Runbook review', 'After every incident and drill', 'The written steps match reality.'],
]))

parts.append(h2('Our choice'))
parts.append(p('For FoodTown we buy the protection that the numbers justify and no more. The app and the cache run in <b>three zones</b> of one region behind a load balancer with deep health checks. The database has a primary in one zone, a <b>synchronous replica</b> in a second zone and an automatic election with <b>quorum and fencing</b>, so losing a zone costs no data and under two minutes. For a regional disaster we use <b>warm standby</b>: a small complete copy in a second region, fed by <b>asynchronous replication</b>, plus backups with point-in-time recovery stored in a third place and in a separate account. <b>GeoDNS</b> with short TTLs moves the users. We design the app for <b>graceful degradation</b>, and we run <b>drills</b> every quarter. Cells are noted as the next step when the customer count and team size grow, and active-active across regions is kept for later.'))
parts.append(table(['Need', 'Choice', 'Why it is enough', 'What would change it'], [
    ['Survive a building loss', 'Three zones, deep health checks', 'Cheap and automatic.', 'Never skip: this is the base level.'],
    ['Lose no orders in a zone failure', 'Synchronous replica in another zone', 'RPO zero for the likely failure.', 'Write latency too high: semi-synchronous.'],
    ['Avoid split-brain', 'Quorum election and fencing tokens', 'Prevents two primaries.', 'Use the managed database that already includes it.'],
    ['Survive a regional disaster', 'Warm standby in a second region', 'RTO of 30 minutes at a moderate cost.', 'Revenue loss too high: active-active.'],
    ['Survive a mistake or attack', 'Point-in-time recovery and off-account backups', 'Replicas do not protect against mistakes.', 'Stricter rules: immutable, locked backups.'],
    ['Limit the blast radius', 'Graceful degradation now, cells later', 'Cells add cost and need a team to run.', 'Many large customers or a global launch: cells.'],
    ['Know it works', 'Quarterly drills, monthly restores', 'Finds problems before customers do.', 'A regulator may ask for more.'],
]))

parts.append(h2('The request flow now'))
parts.append(table(['Step', 'What happens', 'Who does it'], [
    ['1', 'The customer opens the app. GeoDNS returns the address of the nearest healthy region.', 'GeoDNS, health checks'],
    ['2', 'The edge filters the request. The load balancer picks an app server in one of three zones.', 'WAF, load balancer'],
    ['3', 'The app reads the menu from the cache or a replica, close to the user.', 'App server, cache, replica'],
    ['4', 'The order is written to the primary. The change is copied synchronously to the replica in another zone before the customer sees "done".', 'Primary database, zone-B replica'],
    ['5', 'The same change flows asynchronously to the second region, a few seconds behind. Backups and the change log go to separate storage.', 'Replication, backup service'],
    ['6', 'If a zone dies, health checks remove it, a replica is promoted with a higher fencing number, and traffic continues in the other zones.', 'Load balancer, quorum, orchestrator'],
    ['7', 'If the region dies, the on-call engineer follows the runbook: promote the second region, scale it up, and let DNS move the users within the 30-minute RTO.', 'On-call engineer, DNS'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Which step handles it'], [
    ['Losing one building causes no downtime and no lost data.', 'Releases and tests are still partly manual, and a bad release can still break everything.', 'Step 13'],
    ['A regional disaster has a written, tested way back.', 'We cannot yet see problems quickly: monitoring, alerts and dashboards are thin.', 'Step 13'],
    ['Split-brain is prevented by quorum and fencing.', 'The infrastructure is built by hand, so the second region could drift from the first.', 'Step 13'],
    ['Failures are practised, not only planned.', 'The monthly bill of three zones plus a second region is not yet counted or tuned.', 'Step 14'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'What drives the cost', 'Illustrative size for FoodTown', 'How to keep it low'], [
    ['Extra zones', 'Idle capacity so that two zones can carry the load of three.', 'About half again more servers than one zone needs.', 'Autoscaling, and smaller servers spread widely.'],
    ['Cross-zone traffic', 'Providers charge for data moved between zones.', 'A small but steady line on the bill.', 'Keep chatty calls inside one zone where safe.'],
    ['Second region', 'A warm standby runs all the time.', 'A fraction of the main region, often 20 to 30 percent.', 'Keep it small, and scale up only in a disaster.'],
    ['Replication and backups', 'Storage for copies, the change log and snapshots, plus transfer.', 'Several times the raw data size.', 'Expire old snapshots by a clear rule.'],
    ['Drills and people', 'Engineer time to plan, run and fix findings.', 'A few days every quarter.', 'Automate the drill scripts.'],
]))
parts.append(p('These sizes are illustrative, and real prices change, so check your provider\'s price list. Step 14 turns them into a full cost review. The limits to remember are these: asynchronous copying can lose the last seconds, a shared fault such as one bad release defeats all zones at once, automatic failover can itself cause an outage if the health check is wrong, and the cost of each extra nine rises fast, so we buy only the nines the business needs.'))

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
    ['11', 'Money', 'Payments, idempotency, security hardening', 'Written'],
    ['12', 'When things fail', 'Multiple zones and disaster recovery', 'Written'],
    ['13', 'Shipping safely', 'CI/CD, testing, monitoring, infrastructure as code', 'Planned'],
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. FoodTown targets 99.9 percent availability. How many minutes of downtime does that allow in a 30-day month, and why is a chain of three parts less available than any one of them?<br>2. Explain RPO and RTO with one example each, and say which one synchronous replication improves.<br>3. A network cut splits the database cluster in two. Explain split-brain, and how a quorum and a fencing token prevent it.<br>4. Name the four disaster-recovery strategies in order of cost, and say which one FoodTown chose and why.<br>5. Why are replicas not a replacement for backups, and what do cells add that zones do not?'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 12</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
