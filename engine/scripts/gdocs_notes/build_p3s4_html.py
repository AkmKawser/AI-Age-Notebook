"""Builds the HTML of Case Study 3, Step 4 (the follow graph).

Output: p3_step4.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_step4.html'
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
parts.append('<h1>Case Study 3, Step 4: The Follow Graph. Edges in Both Directions, Sharding by User and Hot Users</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Step:")} 4 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.3.5', 'Partitioning and hot keys: the follow edges are split over many nodes, and a viral account is a hot key.'),
    ('High-Level Design', '2.2.4', 'Consistent hashing and its cousin, virtual shards: how a key finds its node and how a node is added.'),
    ('High-Level Design', '2.3.3', 'Replication: each shard has one leader and two replicas, so a lost node loses nothing.'),
    ('High-Level Design', '2.3.6', 'Scatter-gather and distributed pagination: why the layout is chosen so that no question needs to ask every shard.'),
    ('High-Level Design', '2.3.7', 'Distributed transactions: the two copies of an edge are written with an outbox event, not with a two-phase commit.'),
    ('High-Level Design', '2.1.7', 'Consistency models: the follower list may be a few seconds behind, and we say so openly.'),
    ('High-Level Design', '2.3.1', 'Choosing a database: why the edge store is a plain sharded table and not a graph database.'),
    ('High-Level Design', '2.1.4', 'Capacity math: 20 billion edges, two copies, 16 nodes.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('Steps 2 and 3 both said the same sentence in different places: "read the followers of the author" and "read the celebrities that a reader follows". We used the follow graph in both steps and never designed it. That was on purpose, because the hybrid feed needed to come first. But the sentence hides the biggest table of the whole system. <b>ChirpLine has 100 million registered users who follow 200 accounts each on average, which is 20 billion follow edges</b>. This step designs that table so that the two questions above are each answered from one place, and so that no single node is ever the bottleneck.'))
parts.append(p(f'{B("Key idea:")} a follow is one fact, but it is asked in two directions. Fan-out asks "who follows Dee?" and the feed asks "whom does Cai follow?". A table can be sorted for one of these questions, not for both. So we <b>store every edge twice</b>, once under each key, and we <b>split each copy over many nodes by that key</b>, so each question lands on exactly one node.'))

parts.append(h2('What the graph is asked'))
parts.append(table(['No.', 'Question', 'Who asks', 'Rate (illustrative)', 'Key of the lookup'], [
    ['Q1', 'Whom does Cai follow? (the celebrity set)', 'Feed service on every open', '3,500 a second at peak, about 175 reach the store after the cache', 'follower id'],
    ['Q2', 'Who follows Dee? (a page of 1,000)', 'Fan-out workers, one page per job', 'About 16 pages a second at peak', 'followee id'],
    ['Q3', 'Does Cai follow Dee? (the follow button)', 'Profile page', 'A few hundred a second', 'follower id and followee id'],
    ['Q4', 'How many followers does Dee have?', 'Profile page and the celebrity flag', 'Thousands a second, mostly cached', 'followee id'],
    ['Q5', 'Cai follows Dee, or stops', 'Follow service', 'About 77 a second on average, 230 at peak', 'both keys'],
    ['Q6', 'Who follows both Cai and Dee? (mutual follows)', 'Suggestions, much later', 'Offline', 'Not served online'],
]))
parts.append(p('Look at the rates. The writes are tiny: a few hundred a second. The reads are small as well once the cache is counted. <b>The problem is not speed, it is size</b>: 20 billion edges do not fit on one machine in a comfortable way, and the shape of the data is skewed. That is why this step is about layout, not about tuning.'))

parts.append(h2('History: from bridges to the social graph'))
parts.append(p('A <b>graph</b> in mathematics is a set of points joined by lines. The subject is usually dated to <b>Leonhard Euler</b> in 1736, who asked whether a walker could cross each of the seven bridges of Konigsberg exactly once. The points were the land masses and the lines were the bridges. For two centuries the idea lived in mathematics. In the 2000s the phrase <b>social graph</b> came into wide use for the web of who is connected to whom on a social site, and it is often linked to the way Facebook described its platform around 2007. As the graphs grew to billions of edges, the large companies are widely described as building their own stores for it: Twitter\'s <b>FlockDB</b> (open-sourced around 2010) held follower edges on sharded MySQL, and Facebook\'s <b>TAO</b> (described in a paper in 2013) stores objects and the links between them, with links kept in both directions. The years and names here are from memory and are given as illustration, so check them before quoting.'))
parts.append(p(f'{B("Why is it called the follow graph?")} In graph words, each user is a <b>node</b> and each follow is an <b>edge</b>, an arrow from the follower to the account that is followed. The name matches the core concept exactly: it is a graph, and the only edges we keep are follows. {B("Why is it called sharding?")} A <b>shard</b> is a piece of a broken whole, like a shard of pottery. We break one huge table into pieces and put each piece on its own machine. {B("Software or hardware?")} The graph is <b>software</b>: two tables, a key rule and a small map from shard to node. It lives on <b>hardware</b>: 16 database servers with fast disks, plus their replicas. A real-life picture is the library card catalogue. The same books are filed twice, once in the drawers sorted by author and once in the drawers sorted by title, so that either question is answered by opening one drawer.'))
parts.append(photo('sbs_p3_5_card_catalog.jpg', 'Real-life photo: a card catalogue cabinet. Each drawer is a shard, and the same books are filed again under another heading, so each question opens one drawer (photo by TBurmeister (WMF), CC BY-SA 4.0, via Wikimedia Commons).', 260))

parts.append(h2('How big is it?'))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Edges', '100 million users times 200 follows', '20 billion'],
    ['One edge', 'Two ids of 8 bytes', '16 bytes (plus a time, kept small)'],
    ['One copy', '20 billion times 16 bytes', '320 GB'],
    ['Two copies (both directions)', '2 times 320 GB', '640 GB raw, about 960 GB with indexes'],
    ['Spread over 16 nodes', '640 GB divided by 16', 'About 40 GB raw (60 GB with indexes) per node'],
    ['With 2 replicas each', '16 nodes times 3 copies', '48 database instances, about 2.9 TB of disk in all'],
    ['New follows', '100 million users times 2 a month, divided by 2.6 million seconds', 'About 77 a second, 230 at peak'],
    ['Writes per follow', '2 edge rows plus 1 counter update', 'About 700 writes a second at peak, or 44 per node'],
]))
parts.append(p('Two lessons come out of this table. First, 640 GB is large but not huge: the disks are cheap, so the cost of storing the edges twice is a few thousand dollars a month and it buys simple reads. Second, the write load per node is so small (44 a second) that sharding is done for <b>size, for safe growth and for hot keys</b>, not for write speed. We say this now so that nobody adds shards just because it feels advanced.'))

parts.append(h2('What store holds the edges?'))
parts.append(table(['Option', 'What it gives', 'Where it fails for ChirpLine', 'Verdict'], [
    ['One big relational database', 'Simple, joins, transactions', '960 GB on one primary is slow to back up and to fail over; no room for growth.', 'No'],
    ['Graph database', 'Fast walks of many hops (friends of friends)', 'We never walk more than one hop online; the engine is heavy for a table of pairs.', 'No'],
    ['Sharded relational tables (same engine as posts)', 'Familiar tools, ordered keys, easy paging', 'We must build the shard map ourselves.', 'Yes. Our pick.'],
    ['Wide-column store (Dynamo style)', 'Built-in partitioning and replication', 'Fine as well: the same key design works there. Less familiar to the team.', 'A good alternative'],
]))
parts.append(p('The choice follows the question list above. Every online question is a <b>single-hop lookup by a key</b>, which any ordered key-value layout answers well. A graph database earns its price when you walk many hops, and the only multi-hop question (Q6) is offline. This is a good example of choosing the database from the access pattern and not from fashion.'))

parts.append(h2('Two tables, one fact'))
parts.append(img('p3s4_01_edges.png', 'Diagram 1: One follow writes two rows, under two keys.', '<b>How to read Diagram 1:</b> First, Cai taps follow on Dee and the follow service writes the row in Table 1, Following, keyed by Cai (green arrow). Second, in the same save it records an event in an outbox (blue dashed arrow). Third, a worker reads the event and writes the row in Table 2, Followers, keyed by Dee (purple dashed arrow). Fourth, the two boxes at the bottom show who reads which table: the feed service reads Table 1 and the fan-out workers read Table 2.'))
parts.append(table(['Table', 'Primary key', 'Columns', 'Answers', 'Order'], [
    ['Following', '(follower id, followee id)', 'created at, state', 'Q1 and Q3', 'By followee id inside one follower'],
    ['Followers', '(followee id, bucket, follower id)', 'created at, state', 'Q2', 'By follower id inside one bucket'],
]))
parts.append(p('The <b>bucket</b> in the second key is explained in the section on hot users. For an ordinary account it is always 0, so for 99.9 percent of rows it costs nothing. The <b>state</b> column holds "active" or "removed", so that an unfollow can be recorded as a change and replayed safely (see the edge cases).'))
parts.append(table(['Step', 'What happens', 'If it fails here'], [
    ['1', 'In one local transaction: insert the row in Table 1 and an outbox row (event: follow, Cai, Dee, time).', 'Both are saved or neither is. The user sees an error and can retry.'],
    ['2', 'Return success to Cai. The button turns to "Following" at once.', 'Cai always sees their own follow (read your own write).'],
    ['3', 'A relay reads the outbox and publishes the event to the queue.', 'If the relay stops, the outbox keeps the rows; nothing is lost.'],
    ['4', 'A worker inserts the row in Table 2 (insert or ignore, by primary key).', 'If it crashes after the insert, the retry does nothing the second time. This is <b>idempotence</b> (that is, doing it twice has the same effect as once).'],
    ['5', 'The same worker adds 1 to one of the 16 counter slots of Dee.', 'The counter is repaired by a nightly count if an event is ever lost.'],
]))
parts.append(p(f'{B("Why not a two-phase commit?")} A two-phase commit would make both rows appear together, but it needs both shards to be up and it holds locks while it waits. A follow is not a bank transfer. If Dee\'s shard is down for a minute, nothing is wrong with letting the second row arrive late. The price is that for a short time (usually under a second, at worst a few minutes in a failure) the two tables disagree. In consistency words, the follower list is <b>eventually consistent</b>. The practical effect: for that short gap, Cai\'s new post of the next second is not pushed to Dee, or a new follower of Dee misses one post. We accept this and we say it in the product rules.'))

parts.append(h2('Sharding by user id'))
parts.append(p('How do we split each table over nodes? There are three layouts. The first two look natural and both are wrong for one of the two questions, which is why they are worth looking at.'))
parts.append(table(['Layout', 'Q1: whom does Cai follow?', 'Q2: who follows Dee?', 'Result'], [
    ['One table, sharded by follower id', 'One shard (good)', 'Every shard must be asked, then the answers merged (scatter-gather)', 'Fan-out becomes 16 calls per page. Bad.'],
    ['One table, sharded by followee id', 'Every shard must be asked', 'One shard (good)', 'Every feed open becomes 16 calls. Worse.'],
    ['Two tables, each sharded by its own first key', 'One shard (good)', 'One shard (good)', 'Both questions touch one shard. Our pick.'],
]))
parts.append(img('p3s4_02_shards.png', 'Diagram 2: A key is hashed to one of 256 virtual shards, and a small map says which node holds it.', '<b>How to read Diagram 2:</b> First, the key (a user id) goes into a hash and the result modulo 256 gives a virtual shard number (yellow box). Second, a small map table says which node holds that virtual shard (green box). Third, the row of small squares shows the virtual shards, coloured by the node that holds them, and the four big boxes show the nodes. Fourth, the pills at the bottom explain why a node can be added without re-hashing every key.'))
parts.append(table(['Design choice', 'What we do', 'Why'], [
    ['Number of virtual shards', '256, fixed forever', 'The hash of a key never changes, so a key always has the same virtual shard number.'],
    ['Map from virtual shard to node', 'A small table, kept in a config store and cached in every service', 'Changing where a shard lives means changing one row of the map.'],
    ['Nodes', '16 at launch, each with 16 virtual shards', 'Room to grow to 256 nodes with no change in the hash rule.'],
    ['Replication', 'Each node has 1 leader and 2 replicas in other zones', 'A lost machine or a lost zone loses no edge; reads can use replicas.'],
    ['Adding a node', 'Copy some whole virtual shards to the new node, switch the map row, delete the old copy', 'One whole virtual shard (a few GB) is moved, not a share of all keys.'],
]))
parts.append(p('This is a close cousin of consistent hashing. The classic form places nodes and keys on a ring so that adding a node moves only a small share of the keys. Virtual shards give the same benefit with a table in place of a ring, and the table is easier to read and to change by hand. A plain "hash mod number of nodes" would be the wrong choice here, because changing the number of nodes would move almost every key at once.'))

parts.append(h2('Reading a follower list in pages'))
parts.append(p('The fan-out worker of Step 2 takes one author and walks their followers. At 200 followers on average this is one page, but for an author with 9,000 followers it is nine pages of 1,000. The walk uses <b>keyset paging</b> (that is, "give me the next 1,000 after the last id I saw") and never an offset. An offset such as "skip 8,000 rows" makes the database count 8,000 rows first, and it gets slower with each page.'))
parts.append(table(['Query', 'Cost', 'Why'], [
    ['SELECT follower FROM followers WHERE followee = Dee AND bucket = 0 AND follower > :last ORDER BY follower LIMIT 1000', 'One index range scan on one shard, about 15 ms for 1,000 rows', 'The rows of one followee sit together on disk in follower order.'],
    ['The same with OFFSET 8000', 'Reads and drops 8,000 rows first', 'Slower with every page. Not used.'],
    ['Ask all 16 shards for the followers of Dee', 'The slowest of 16 calls sets the time', 'Not needed with this layout.'],
]))
parts.append(p('Each fan-out job from Step 2 is one such page. The last id of the page is stored in the next job, so a crashed worker can start again from the last finished page, and the idempotent insert into the timeline (Step 2) makes the repeat harmless.'))

parts.append(h2('Hot users'))
parts.append(img('p3s4_03_hot.png', 'Diagram 3: A viral account is split over many counters and many list buckets.', '<b>How to read Diagram 3:</b> First, on the left (red), all the follows of a viral account hit one counter row, and the whole list of followers sits in one place. Second, on the right (green), the counter is spread over 16 slots, each taking about a sixteenth of the writes. Third, the follower list is split into 64 buckets by a hash of the follower id, each about 5 MB and each on its own shard. Fourth, the pills at the bottom say how the count is read and why a rough count is enough.'))
parts.append(table(['Problem', 'Fix', 'Why it works', 'Side effect'], [
    ['A viral account gains 1,000 followers a second, all updating one counter row', 'Sharded counter: 16 slots, each follow adds 1 to a random slot', 'Each slot takes about 62 writes a second, and slots live on different nodes.', 'Reading the count needs a sum of 16 values.'],
    ['Every profile view reads the count', 'Cache the sum for 10 seconds', 'One sum per 10 seconds per account, however many views.', 'The shown number is up to 10 seconds old.'],
    ['A follower list of 20 million rows is 320 MB on one shard', 'Bucket the list: bucket = hash(follower id) mod 64, so a celebrity has 64 ranges on up to 64 shards', 'Each bucket is about 5 MB, and the 64 buckets are spread out.', 'Reading the whole list means 64 range scans (rare: only for deletes and mass notices).'],
    ['The accounts that need buckets are few', 'Only accounts above 10,000 followers use buckets; for the rest the bucket is always 0', 'No cost for the 99.9 percent of ordinary rows.', 'Changing an account to bucketed form is done by a background copy.'],
    ['The celebrity flag needs the count', 'Read the cached sum; promote at 10,000 and demote below 8,000', 'The gap of Step 3 absorbs the 10-second delay in the number.', 'None worth noting.'],
]))
parts.append(p('Look at the way these fixes echo Step 3. There, a hot author was kept out of the push path and fetched at read time. Here, a hot key is <b>spread over many keys</b>. Both are answers to the same shape of data: a very small number of keys carries a very large share of the traffic, and a design that treats all keys alike will be hurt by that few.'))

parts.append(h2('The numbers'))
parts.append(table(['Quantity', 'Before this step', 'After this step'], [
    ['Where "who follows Dee" is answered', 'Named, not designed', 'One shard (one bucket), a page of 1,000 in about 15 ms'],
    ['Where "whom does Cai follow" is answered', 'Named, not designed', 'One shard; mostly the cache; the store sees about 175 a second at peak'],
    ['Biggest single partition', 'Would be 320 MB (one celebrity)', 'About 5 MB (one bucket)'],
    ['Writes on the hottest counter', '1,000 a second on one row', 'About 62 a second per slot'],
    ['Storage', 'Not counted', '640 GB raw, 960 GB with indexes, 2.9 TB with replicas'],
    ['Adding capacity', 'Not possible', 'Move whole virtual shards of a few GB'],
    ['Cost of the edge store', 'Not counted', 'About 5,000 dollars a month (illustrative: 48 small managed instances)'],
]))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Fan-out page reads at peak', '15,600 timeline inserts a second divided by 1,000 per page', 'About 16 page reads a second, across 16 shards: about 1 per shard'],
    ['Celebrity-set reads reaching the store', '3,500 opens a second times 5 percent cache misses', 'About 175 a second, about 11 per shard'],
    ['Follow writes per node', '700 writes a second divided by 16 nodes', 'About 44 a second'],
    ['Disk per node with indexes', '960 GB divided by 16', 'About 60 GB, far below a 1 TB disk'],
    ['A virtual shard', '960 GB divided by 256', 'About 3.75 GB with indexes (about 2.5 GB raw), so a move is short'],
]))
parts.append(p('The reads are so small that the layout, not the speed, is what the design buys. At this size the cheap risk is not "too slow", it is "one node holds a celebrity and a viral hour hurts everything next to it". That is the risk the buckets and the counter slots remove.'))

parts.append(h2('Edge cases the graph must handle'))
parts.append(table(['Case', 'What happens', 'Answer'], [
    ['Cai unfollows Dee', 'The same two-table write, in reverse.', 'Set the row to "removed" in Table 1 at once; the event removes the row in Table 2 and subtracts 1 from a counter slot. The event carries the time, and a worker ignores an older event than the row.'],
    ['Follow and unfollow arrive out of order', 'The "follow" event is processed after the "unfollow".', 'Each row stores the time of its last change, and a change is applied only if it is newer. The last word wins.'],
    ['A user deletes their account', 'Up to thousands of edges in both directions.', 'A background job removes the edges in pages; the counters are repaired by the nightly count.'],
    ['A user blocks another', 'The blocked user must not see posts.', 'Handled at read time by a filter; the edge is also removed. The full policy is in Step 7.'],
    ['A private account', 'A follow needs approval.', 'The row is created with state "pending", and fan-out ignores pending rows.'],
    ['A bot follows 100,000 accounts', 'A burst of writes and a skewed graph.', 'Rate limits on follows per user per hour (the rate limiting topic of the Outline), and a cap on the number of accounts one user can follow.'],
    ['A shard loses its leader', 'Writes to that shard pause.', 'A replica is promoted; the outbox keeps events; follow writes on that shard fail for a short time and are retried by the client.'],
    ['The two tables drift apart', 'A lost event leaves a one-sided edge.', 'A nightly job compares counts per account and repairs the rows that differ.'],
]))

parts.append(h2('What the follow graph does not fix'))
parts.append(table(['Problem', 'Why it remains', 'Where it is handled'], [
    ['Order is only by time', 'Both lists are sorted by arrival time.', 'Step 5: ranking and pages'],
    ['Pictures and notices', 'Posts still have no media; followers get no push notice.', 'Step 6'],
    ['Delay in the second table', 'Named, measured by one number: the age of the oldest event in the outbox.', 'Step 7'],
    ['Deleted, blocked and unfollowed accounts in cached lists', 'Caches can show a removed edge for a short time.', 'Step 7'],
    ['Proof under a skewed load', 'The numbers are estimates.', 'Step 8: the load test'],
]))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Item', 'State after Step 4', 'Where it is handled'], [
    ['Where follow edges live', 'Fixed: two sharded tables, one per question.', 'Step 4'],
    ['Growth of the graph', 'Fixed: virtual shards, whole-shard moves.', 'Step 4'],
    ['Viral account (hot counter, hot list)', 'Fixed: counter slots and list buckets.', 'Step 4'],
    ['Consistency between the two tables', 'Named and bounded: eventual, repaired nightly.', 'Steps 4 and 7'],
    ['Ranking, pages', 'Not touched.', 'Step 5'],
    ['Media, notifications', 'Not touched.', 'Step 6'],
    ['Lag, deletes, retries', 'Named, not solved.', 'Step 7'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Edge store', '16 nodes, each 1 leader and 2 replicas: 48 small managed instances', 'About 5,000 dollars a month.'],
    ['Shard map', 'A tiny config store with a cache in each service', 'Negligible; it changes only when a shard moves.'],
    ['Outbox relay and edge workers', '2 small workers', 'The follow rate is tiny.'],
    ['Monthly cost at 10 million active users', 'Roughly 34,000 dollars', 'Step 3 (29,000) plus an honest bill for the edge store, which earlier steps used but did not count.'],
    ['Limit that no tuning removes', 'Two copies can disagree for a short time', 'It is the price of avoiding a two-phase commit; Step 7 watches the gap.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. Why are the edges stored twice, and what would the fan-out worker have to do if they were stored once, sharded by follower id?<br>2. Explain the difference between "hash mod 16 nodes" and "hash mod 256 virtual shards plus a map". What happens to the keys when the 17th node is added in each design?<br>3. A viral account gains 1,000 followers a second. Name two things that go wrong with one counter row and the fix for each.<br>4. A follow is saved in Table 1 but the worker for Table 2 crashes. What does Cai see, what does Dee see, and what repairs it?'))

parts.append(h2('Case Study 3 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge, tail latency, the wall', 'Written'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Written'],
    ['3', 'The celebrity problem', 'Hybrid feed, follower threshold, merge at read time', 'Written'],
    ['4', 'The follow graph', 'Edge storage in both directions, sharding posts and edges, hot users', 'Written'],
    ['5', 'Ranking and pages', 'Chronological against ranked, scores, cursor pagination', 'Planned'],
    ['6', 'Media and notifications', 'Upload path, object storage, CDN, thumbnails, push notifications', 'Planned'],
    ['7', 'When it fails', 'Fan-out lag, retries, idempotence, deletes and unfollows, backpressure', 'Planned'],
    ['8', 'Ship and prove', 'Skewed load test, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Step 4</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
