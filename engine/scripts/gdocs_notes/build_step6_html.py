"""Builds the HTML of Step 6 (replication and sharding) for the Step by Step Understanding series.

Output: step6.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ouhblxcziufb.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step6.html'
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
def h3(t): return f'<h3>{E(t)}</h3>'
def p(t): return f'<p>{t}</p>'
def B(t): return f'<b>{E(t)}</b>'


RAW = 'https://raw.githubusercontent.com/AkmKawser/System-Design/main/engine/scripts/cache/'


def img(name, cap='', read=''):
    extra = (f'<p class="c">{E(cap)}</p><p>{read}</p>' if cap else '')
    return f'<p class="c"><img src="{RAW}alex_xu_diagrams/{name}" width="864"></p>' + extra


def photo(name, cap, width=420):
    return f'<p class="c"><img src="{RAW}photos/{name}" width="{width}"></p><p class="c">{E(cap)}</p>'


parts = []
parts.append('<h1>Step 6: The Database Becomes the Limit, Replication and Sharding</h1>')
parts.append(p(f'{B("Series:")} Step by Step Understanding &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 6 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Networking or Database). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
SN = next(c for c, v in L.items() if v[0].startswith('Single-Node Database'))
use = [
    ('Database', SN, 'The single database that every backend shares, and its limits.'),
    ('Database', '2.3.1', 'Choosing a database type: why FoodTown stays relational for orders.'),
    ('Database', '2.3.3', 'Leader and follower replication: copies of the data on other machines.'),
    ('Database', '2.3.5', 'Sharding: splitting the data across machines, and hot keys.'),
    ('Database', '2.3.6', 'Queries that must ask every shard, and paging through shard results.'),
    ('Distributed Systems', '2.1.6', 'CAP and its extension: what a database must give up when the network splits.'),
    ('Distributed Systems', '2.1.7', 'Consistency models: why a read from a copy can be stale.'),
    ('Distributed Systems', '2.1.9', 'Quorums and split brain: two leaders at once, and how to avoid it.'),
    ('Distributed Systems', '2.1.10', 'Consensus: how machines agree on who the new leader is.'),
    ('Performance', '2.1.4', 'Back-of-the-envelope math to decide when one database is no longer enough.'),
    ('Cloud', '1.19.4', 'Managed databases with built-in replicas and failover on a cloud provider.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 5 FoodTown learned to scale out. A load balancer shares the requests among three identical, stateless backend servers, so the Friday rush no longer crushes the application. But the three backends all talk to the same database. On a Friday evening the backends are relaxed, at about 40 percent CPU, while the one database machine is at 100 percent. Customers still see spinning wheels, and now we know why. That is, we multiplied the workers, but they all queue at one counter.'))
parts.append(p('FoodTown is also growing. After the first town, two more cities have asked for it, and the data grows every day. Orders, menus and customers now take more disk than one machine is comfortable with, and the database is a single point of failure that holds the only copy of every order.'))
parts.append(p(f'{B("Key idea:")} a database has two separate problems: reading too much, and writing and storing too much. <b>Replication</b> (keeping copies on more machines) solves the first and also protects against loss. <b>Sharding</b> (splitting the data so each machine holds a slice) solves the second. They answer different questions, and most systems need replication long before they need sharding.'))

parts.append(h2('What breaks in Step 5'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['The app is slow even with three backends', 'All three backends send their queries to one database machine, and its CPU is full.', 'Measure whether reads or writes cause the load, then spread the right one.', 'Measure first'],
    ['If the database machine dies, we lose orders', 'There is one copy of the data on one machine.', 'Keep copies on other machines and be ready to switch.', 'Replication, Failover'],
    ['Most of the load is people browsing', 'Reads and writes both go to the same machine, but reads are far more frequent.', 'Send reads to copies, writes to one leader.', 'Read replicas'],
    ['A customer places an order and does not see it', 'The read went to a copy that had not received the change yet.', 'Read your own writes from the leader for a short time.', 'Replication lag'],
    ['One machine cannot hold or write all the data', 'Every order is stored and written on one disk and one CPU.', 'Split the data across several machines.', 'Sharding'],
    ['One city is much busier than the others', 'The split puts a lot of traffic on one slice.', 'Choose the split rule carefully and watch for hot shards.', 'Choosing the shard key'],
]))

parts.append(h2('Measure first'))
parts.append(p('Before touching the database, find out what the load is made of. A change that fixes the wrong problem costs money and adds complexity. Three numbers are enough. By this I mean we look at what the database is doing, not only that it is busy.'))
parts.append(table(['Term', 'Plain meaning', 'Example in FoodTown'], [
    ['Read/write ratio', 'How many reads happen for each write.', 'About 20 reads for each order placed, so 95 percent reads.'],
    ['Queries per second (QPS)', 'How many database requests arrive each second.', 'The 600 requests per second from Step 5 turn into about 1,800 queries, because one request makes about three.'],
    ['Database CPU and connections', 'How busy the machine is and how many backends hold a connection.', '100 percent CPU, with all 150 connection slots in use.'],
    ['Disk used and growth rate', 'How much storage is taken and how fast it grows.', '400 GB today, growing about 20 GB a month.'],
]))
parts.append(p('These are illustrative numbers; yours come from the database monitor. The reading is clear: 95 percent of the load is reads. That is, a copy of the data that only answers reads would remove most of the pressure without any change to how we write.'))

parts.append(h2('Cheap wins before splitting'))
parts.append(p('Splitting a database is the most expensive change in this series, so we try the cheap ones first. Each of the four below is small, and each one buys time.'))
parts.append(table(['Cheap win', 'What it does', 'What it does not fix'], [
    ['Connection pooling', 'The backends share a small set of open connections instead of opening one for every request, which saves memory and CPU on the database.', 'The queries themselves are still heavy.'],
    ['Fix the worst queries', 'Use the slow query log from Step 4 and add the missing indexes.', 'Even fast queries add up at 1,800 per second.'],
    ['A bigger machine (scale up)', 'More CPU, memory and faster disks. No change to the design.', 'There is a ceiling, the price climbs steeply, and it is still one copy.'],
    ['More caching', 'Cache more of the repeated reads (Step 4).', 'Writes and cache misses still hit the database.'],
]))
parts.append(p('FoodTown does all four. The load drops by a third, and then the Friday peak fills the database again. We need a real change in shape. That is, the design must stop relying on one database machine.'))

parts.append(h2('Replication: copies of the data'))
parts.append(p('<b>Replication</b> means keeping the same data on more than one machine, and sending every change to all of them. In the usual design one machine is the <b>leader</b> (also called the primary). It is the only machine that accepts writes. The others are <b>followers</b> (also called replicas). Each follower receives a stream of every change the leader makes and applies it to its own copy, so it ends up with the same data.'))
parts.append(p('The name is plain. A replica is a copy, and replication is the act of copying. The idea is old. Commercial databases offered replication in the 1980s and 1990s, and the open-source MySQL added built-in replication in 2000, which spread the pattern to most web companies. The words used to be master and slave. The industry moved to leader and follower, or primary and replica, because those words describe the job without the baggage. A good book on this is Designing Data-Intensive Applications by Martin Kleppmann (2017), whose chapter on replication this step follows.'))
parts.append(p(f'{B("Software or hardware?")} A leader and a follower are both <b>software</b>: the same database program running on different machines. Each machine is <b>hardware</b>, a server with its own CPU, memory and disks, usually in a rack like the one in the photo below. The copying is done by the database program itself, which reads the leader\'s log of changes (a write-ahead log, the same notebook the database uses to survive a crash) and sends it to each follower over the network. By this I mean no separate copying tool is needed; replication is a feature of the database.'))
parts.append(photo('sbs_p4_farm.jpg', 'Real-life photo: racks of ordinary servers in a data room. Each database copy runs on one such machine (Midom, Wikimedia servers, CC BY 2.0, via Wikimedia Commons).'))
parts.append(img('sbs_31_leader_followers.png', 'Diagram 1: One leader takes writes, two followers keep copies and answer reads.', '<b>How to read Diagram 1:</b> First, follow arrow 1: the backends send every write to the leader only. Second, follow the two arrows marked 2: reads are shared among the followers. Third, look at the purple dashed arrows: the leader sends every change to each follower. That is, the writes stay in one place, while the reads spread over copies.'))
parts.append(table(['Choice', 'How it works', 'Good for', 'Cost'], [
    ['Asynchronous replication', 'The leader confirms the write at once and sends it to followers afterwards.', 'Speed. This is the common default.', 'A follower can be a little behind, and a leader that dies suddenly can lose the last few changes.'],
    ['Synchronous replication', 'The leader waits until at least one follower has the change, then confirms.', 'No loss when the leader dies.', 'Every write is slower, and if that follower stops, writes can stall.'],
    ['Semi-synchronous', 'Wait for one follower and let the rest follow asynchronously.', 'A balance: one safe copy, fast writes.', 'More settings to understand.'],
]))
parts.append(p(f'{B("Our choice:")} one leader and two followers, with one follower synchronous (a safe copy for every order) and the other asynchronous. Orders must not vanish, so the extra delay is acceptable.'))

parts.append(h2('Read replicas'))
parts.append(p('Now the backends can use the copies. The rule is simple: <b>writes go to the leader, reads go to the followers</b>. The backend code needs two connection settings instead of one, a write address and a read address. Because FoodTown is 95 percent reads, two followers can take most of the traffic away from the leader, and a third follower can be added later in the same way. That is, the leader becomes a quiet machine that only handles orders being placed.'))
parts.append(table(['Request', 'Goes to', 'Why'], [
    ['Place an order, update an address, accept an order', 'Leader', 'These change data, and only the leader may change it.'],
    ['Browse restaurants and menus', 'Any follower', 'The data changes rarely, so a slightly old copy is fine.'],
    ['Show My orders', 'Follower, with an exception (see below)', 'Most of the time a copy is fine, but not right after a new order.'],
    ['Check that this username is free during sign-up', 'Leader', 'A stale answer could allow two customers to take the same name.'],
]))
parts.append(h3('Replication lag'))
parts.append(p('The price of asynchronous copies is <b>replication lag</b>: the short gap between a change reaching the leader and reaching a follower. Usually it is milliseconds, but under heavy load it can grow to seconds. In that gap a follower gives an old answer. Sam places an order, the app immediately asks for "My orders", the question lands on a follower that has not yet received the order, and Sam sees an empty list and orders again.'))
parts.append(img('sbs_32_replication_lag.png', 'Diagram 2: The follower is a moment behind, so Sam sees an empty list.', '<b>How to read Diagram 2:</b> First, follow arrow 1: Sam places an order and the leader saves it. Second, look at arrow 2: the copy is on its way, and the time it takes is the replication lag. Third, follow arrows 3 and 4: Sam asks for the order list a second later, hits the follower, and gets an empty answer. That is, nothing is broken, but the answer is old.'))
parts.append(p('This follows from a principle that every distributed system has to live with: when data exists in several places, the copies are not all identical at every moment. Two names are useful. <b>Strong consistency</b> means every read sees the latest write. <b>Eventual consistency</b> means copies agree after a short while, but not at the instant of a read. Asynchronous followers give eventual consistency. The extra rule that protects the user is called <b>read your own writes</b>: right after Sam changes something, Sam reads from the leader, so Sam never sees an older picture than the one Sam just created.'))
parts.append(table(['Technique', 'How it works', 'Used in FoodTown for'], [
    ['Read your own writes', 'For a few seconds after a user writes, send that user\'s reads to the leader.', 'My orders, right after placing an order.'],
    ['Read from the leader for critical checks', 'Where a stale answer causes harm, skip the followers.', 'Sign-up username check, payment status (Step 11).'],
    ['Monitor lag and remove slow followers', 'If a follower falls behind by more than a limit, stop sending it reads.', 'Keeping the browse pages honest.'],
]))

parts.append(h2('Failover: when the leader dies'))
parts.append(p('Copies also fix the single point of failure. If the leader machine dies, one of the followers can be <b>promoted</b>, meaning it is told to start accepting writes, and the backends are pointed at it. The whole process is called <b>failover</b>. It has four jobs: notice that the leader is dead, choose the follower that is most up to date, promote it, and make every backend and the other followers use the new leader.'))
parts.append(img('sbs_33_failover.png', 'Diagram 3: The leader stops, a follower is promoted, everyone follows the new leader.', '<b>How to read Diagram 3:</b> First, look at the left side: the health check fails and writes are stuck until something acts. Second, follow arrow 1 on the right side: the chosen follower is promoted and the other follower is re-pointed at it. Third, follow arrow 2: when the old leader returns, it rejoins as an ordinary follower. That is, the group repairs itself instead of waiting for a person at night.'))
parts.append(p('Failover is simple to say and tricky to get right. The worst failure is <b>split brain</b>: the old leader is only cut off from the network, not dead, and it still believes it is the leader. Now two machines accept writes, and the data diverges. To avoid this, systems use a vote among several machines (a quorum) and rules such as "the old leader must be fenced off before the new one starts". The vote itself is a consensus algorithm, such as Raft or Paxos, which has its own reference note. Most teams do not write this logic. They rely on a managed service or a proven tool for it.'))
parts.append(table(['Failover question', 'Why it matters', 'Typical answer'], [
    ['How do we know the leader is dead and not just slow?', 'A wrong guess promotes a follower while the leader is alive.', 'Several health checks over several seconds, from more than one machine.'],
    ['Which follower is promoted?', 'A follower that is behind loses the changes it never received.', 'The follower with the most recent data (the synchronous one).'],
    ['How do we stop two leaders?', 'Split brain corrupts data.', 'A quorum vote, plus fencing off the old leader.'],
    ['How do backends find the new leader?', 'They must stop writing to the dead one.', 'A stable name (DNS or a proxy) that moves to the new leader.'],
]))
parts.append(p(f'{B("Software or hardware?")} The failover manager is <b>software</b>: a small program (or a cloud service) that watches the machines and gives the orders. It runs on its own machines, usually three of them so that it can vote. Without it, a human must do the four jobs, and that takes minutes or hours. With it, the switch takes seconds to a minute, and FoodTown loses a few seconds of orders instead of a night.'))

parts.append(h2('When copies are not enough'))
parts.append(p('Replication has two limits. First, every write still goes to the one leader, so write capacity does not grow when we add followers. Second, every follower holds a full copy of all the data, so when the data outgrows one disk, it outgrows every machine in the group. FoodTown is now close to both limits, because three cities mean many more orders and a database that is growing fast. We need to split the data itself.'))
parts.append(table(['Need', 'Replication helps?', 'Sharding helps?'], [
    ['More read capacity', 'Yes, add followers.', 'Yes, but it is a bigger change than needed.'],
    ['Safety if a machine dies', 'Yes, that is its job.', 'Not by itself. Each shard still needs its own copies.'],
    ['More write capacity', 'No, one leader writes.', 'Yes, each shard has its own leader.'],
    ['More total storage', 'No, every copy holds everything.', 'Yes, each shard holds a slice.'],
]))

parts.append(h2('Sharding: splitting the data'))
parts.append(p('<b>Sharding</b> (also called horizontal partitioning) means splitting one big table into pieces and storing each piece on a different machine. A <b>shard</b> is one piece. Together the shards hold all the data, and each shard has its own leader and followers. A rule decides which shard owns which row, and the backends follow that rule on every request.'))
parts.append(p('The word shard means a small broken piece, like a piece of glass. The idea is older than the word. Parallel database systems in the 1980s already spread rows across machines, and the word became common in the 2000s when fast-growing websites split their MySQL databases by hand. Today many databases do the splitting for you, but the choices described below remain yours.'))
parts.append(p(f'{B("Software or hardware?")} A shard is <b>software</b> (a database program holding a slice of the data) running on its own <b>hardware</b> (a server with disks). The routing rule is also software: a small piece of code in the backend, or a separate router program, that reads the key of the request and picks the shard. The diagram draws the rule as a box in front of the shards.'))
parts.append(img('sbs_34_sharding.png', 'Diagram 4: A rule by city sends each order to its own shard, and one shard is hot.', '<b>How to read Diagram 4:</b> First, follow arrow 1: the backends ask the shard rule where an order belongs. Second, follow the green arrows marked 2: the rule sends Dhaka orders to Shard A, Chattogram orders to Shard B and Sylhet orders to Shard C. Third, look at the pills: Shard A is hot because most orders come from the biggest city. That is, splitting by city works, but it does not give an even split.'))
parts.append(table(['Method', 'How it splits', 'Good for', 'Weak spot'], [
    ['By range', 'Ranges of the key: A to H, I to P, Q to Z, or dates.', 'Range queries such as "orders this month".', 'The newest range gets all the writes, a hot spot.'],
    ['By hash', 'A hash of the key decides the shard, so rows spread evenly.', 'Even load, and quick lookups by key.', 'Range queries must ask every shard.'],
    ['By directory', 'A lookup table says which shard owns each key.', 'Flexible: move one customer without moving others.', 'The lookup table is one more thing to keep fast and safe.'],
]))

parts.append(h2('Choosing the shard key'))
parts.append(p('The <b>shard key</b> is the field whose value decides the shard. Choosing it is the most important decision in sharding, because it is very hard to change later. A good key has three properties. It spreads the load evenly, so no shard is much busier than the others. It is present in the queries we run most, so one request usually touches one shard. And it rarely changes. By this I mean a key that looks natural may still be a poor key.'))
parts.append(table(['Possible key', 'What happens', 'Verdict'], [
    ['City', 'Easy to explain, and matches how FoodTown grows. But Dhaka has far more orders than Sylhet, so one shard is much hotter.', 'Poor on its own: uneven.'],
    ['Restaurant id', 'One big chain with hundreds of orders per minute makes one hot shard, and customer queries touch many restaurants.', 'Poor: hot keys and scattered customer queries.'],
    ['Order id (hashed)', 'Perfectly even. But "show all orders of this customer" must ask every shard.', 'Even, but slow for the most common page.'],
    ['Customer id (hashed)', 'Even, because there are many customers. "My orders" lives on one shard. Restaurants see their orders through a separate view.', 'Chosen for the orders table.'],
]))
parts.append(p(f'{B("Our choice:")} shard the orders by a hash of the customer id, into four shards, each with a leader and two followers. The small tables that every query needs, such as the restaurant list and menus, stay in one unsharded database and are copied by replication, because they are small and read-heavy. That is, we split only the table that is too big, not everything.'))
parts.append(h3('The costs of sharding'))
parts.append(table(['Cost', 'What it means', 'How we keep it small'], [
    ['Hot shards', 'One key (a very popular restaurant or a viral promotion) overloads one shard.', 'Pick keys with many values, watch per-shard load, split a hot shard.'],
    ['Queries across shards (scatter-gather)', 'A report such as "all orders today" must ask every shard and combine the answers.', 'Keep such reports on a separate copy for analytics. Avoid them on the main path.'],
    ['Joins across shards', 'A join between data on different shards is slow or impossible.', 'Keep related rows together under the same key, and copy small tables to every shard.'],
    ['Transactions across shards', 'An order that touches two shards cannot rely on one simple transaction.', 'Design so that one order lives on one shard. Other cases use patterns in later projects.'],
    ['Resharding', 'Adding a fifth shard means moving data between machines while the site stays up.', 'Use consistent hashing so that few keys move. The full treatment is in a later project.'],
    ['More machines to run', 'Four leaders, eight followers and a router are many parts.', 'Use a managed database or a proven tool for the routing.'],
]))
parts.append(p('Resharding is worth a closer look, because it is the hidden cost. With a simple rule such as "hash modulo number of shards", adding a fifth shard changes the shard of almost every row, which means moving most of the data. <b>Consistent hashing</b> (a method that places both shards and keys on a ring, so that adding a shard moves only a small share of the keys) avoids this. We only preview it here, and the full explanation is in the reference note and in the key-value store project.'))

parts.append(h2('The trade-offs together'))
parts.append(table(['Approach', 'Solves', 'Cost and risk', 'When to choose it'], [
    ['Cheap wins and a bigger machine', 'Moderate read and write growth.', 'A ceiling, and still one copy.', 'First, always.'],
    ['Replication with read replicas', 'Read load, and loss when a machine dies.', 'Replication lag, and failover logic.', 'When most load is reads. FoodTown, now.'],
    ['Sharding', 'Write load and data size.', 'Hot shards, cross-shard queries, resharding.', 'When one leader cannot take the writes or hold the data.'],
    ['Change the database type', 'A workload that does not fit tables.', 'A big rewrite, and new failure modes.', 'Only when the data model truly differs (Step 9 for search).'],
]))
parts.append(p('Two facts about trade-offs are worth remembering. First, when the network between copies breaks, a database must choose between answering with possibly old data (staying available) and refusing to answer until the copies agree (staying consistent). That choice is the CAP trade-off. Second, the more copies and shards we have, the more of such choices we must make on purpose. There is no setting that gives everything.'))

parts.append(h2('Managed databases on the cloud'))
parts.append(p('Everything in this step can be built by hand, and large companies did it. A small team usually should not. A cloud provider sells a <b>managed database</b>: a database program that the provider runs and maintains. With one setting we get read replicas, automatic backups and automatic failover to a standby in another zone. Some products (such as Aurora on AWS) share storage between the leader and the followers, so that new replicas appear in minutes and lag is small. Some (such as DynamoDB) split the data across machines for us and hide the shard key logic.'))
parts.append(table(['Question', 'Run it yourself', 'Managed database'], [
    ['Who handles failover and backups?', 'Our team, with scripts and tests.', 'The provider, on a schedule we choose.'],
    ['Who patches the software?', 'Our team.', 'The provider.'],
    ['Cost', 'Machines only, but engineer time is high.', 'A higher bill for the same machines, but little operations work.'],
    ['Control', 'Full: any version, extension or setting.', 'Limited to what the provider allows.'],
    ['Right for FoodTown?', 'Not at this team size.', 'Yes: a managed relational database with two replicas, and sharding added only for the orders table when the numbers say so.'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Problem', 'Fixed?', 'Why'], [
    ['The database CPU is at 100 percent from reads', 'Yes', 'Followers take the reads.'],
    ['One machine dies and orders are lost', 'Yes', 'A synchronous follower has every order, and failover promotes it.'],
    ['One machine cannot hold or write the data', 'Yes', 'Orders are split across four shards.'],
    ['A customer sees an old answer after ordering', 'Mostly', 'Read your own writes fixes the common case. Other pages accept a short delay.'],
    ['A slow task such as sending a receipt delays an order', 'No', 'The request still waits for it. This is Step 7.'],
    ['An entire data centre goes offline', 'No', 'All copies sit in one place. This is Step 12.'],
]))

parts.append(h2('Cost and limits'))
parts.append(p('The bill grows in steps. We went from one database machine to a leader plus two followers, then four such groups for the orders, plus a small group for everything else. In money, that is roughly 15 database machines instead of one, or a managed service at several times the price of a single instance (check current prices with your provider). The harder cost is in the code and the habits of the team: reads and writes go to different places, some pages may be a moment old, and a report that was one query is now a plan. That is, the system holds far more, but needs more care.'))
parts.append(table(['Cost or limit', 'What it means', 'How we keep it small'], [
    ['More machines to pay for', 'Followers and shards each need a machine.', 'Start with two followers and four shards, and add only when the numbers say so.'],
    ['Idle capacity outside the rush', 'At 3 pm the followers are mostly empty.', 'Managed services can add and remove replicas, and a cache (Step 4) reduces the reads further.'],
    ['Harder debugging', 'A wrong answer may come from a stale follower.', 'Log which node answered, and watch replication lag.'],
    ['Complex changes to the data model', 'A new column must be added on every shard.', 'Careful, step by step changes that keep the old and new versions working together.'],
]))

parts.append(h2('Series roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['1', 'The problem and the simplest system', 'Requirements, one server, one database', 'Written'],
    ['2', 'Put it on the internet', 'Cloud VM, DNS, firewall, HTTPS, service manager', 'Written'],
    ['3', 'Users and security', 'Login, permissions, a clean API', 'Written'],
    ['4', 'Slow reads', 'Indexes and caching', 'Written'],
    ['5', 'Too much traffic', 'Load balancer, stateless servers, scaling out', 'Written'],
    ['6', 'The database becomes the limit', 'Replication and sharding', 'Written'],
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
parts.append(p('1. What is the difference between replication and sharding, and which problem does each solve?<br>2. Why can a read from a follower show an old answer, and what does read your own writes do about it?<br>3. What is split brain, and why does failover need a vote?<br>4. Why is city a poor shard key for orders, and why is a hash of the customer id a better one?<br>5. Which two problems does this step not fix, and in which steps do we meet them?'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 6</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
