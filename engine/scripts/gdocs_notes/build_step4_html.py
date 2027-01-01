import json, html
d=json.load(open('C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ouhblxcziufb.txt',encoding='utf-8'))
rows=[e for e in d['content']['tabs'][0]['documentTab']['body']['content'] if 'table' in e][0]['table']['tableRows']
def cell(c):
    runs=[(pe['textRun']['content'].strip(),pe['textRun']['textStyle'].get('link',{}).get('url','')) for p in c['content'] for pe in p['paragraph']['elements'] if pe['textRun']['content'].strip()]
    return runs
L={}
for r in rows[1:]:
    code=' '.join(t for t,_ in cell(r['tableCells'][0]))
    c2,c3,c4=cell(r['tableCells'][2]),cell(r['tableCells'][3]),cell(r['tableCells'][4])
    name=' '.join(t for t,_ in c3) if c3 and c3[0][0]!='\u2014' else ' '.join(t for t,_ in c2)
    url=next((u for _,u in c3 if u),'') or next((u for _,u in c2 if u),'')
    L[code]=(name,url,' '.join(t for t,_ in c4))
def link(code,label=None):
    n,u,s=L[code]; n=label or n
    return f'<a href="{u}">{html.escape(n)}</a>' if u else html.escape(n)
E=html.escape
NAVY='#1F3A8A';SL='#47546B'
def table(head,rows,widths=None):
    h=''.join(f'<th>{E(x)}</th>' for x in head)
    out=[f'<table><tr>{h}</tr>']
    for i,r in enumerate(rows):
        c='a' if i%2==0 else 'b'
        tds=''.join(f'<td class="{c}">{x if x.startswith("<") else E(x)}</td>' for x in r)
        out.append(f'<tr>{tds}</tr>')
    out.append('</table><p>&nbsp;</p>')
    return ''.join(out)
def h2(t): return f'<h2>{E(t)}</h2>'
def h3(t): return f'<h3>{E(t)}</h3>'
def p(t): return f'<p>{t}</p>'
def img(name, cap='', read=''):
    extra=(f'<p class="c">{E(cap)}</p><p>{read}</p>' if cap else '')
    return img0(name)+extra
def img0(name): return f'<p class="c"><img src="https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams/{name}" width="864"></p>'
B=lambda t:f'<b>{E(t)}</b>'



parts=[]
parts.append('<h1>Step 4: Slow Reads, Indexes and Caching</h1>')
parts.append(p(f'{B("Series:")} Step by Step Understanding &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 4 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))
parts.append(h2('Where we left off'))
parts.append(p('In Step 3 FoodTown learned who is calling and what each caller may do. It is safe to expose. But it is also getting popular. After a few months the town has 5,000 customers and about 400,000 orders in the database, and the "My orders" page that took 20 milliseconds on day one now takes almost a second. That is, nothing is broken, but everything is slowing down as the data grows.'))
parts.append(p(f'{B("Key idea:")} you can make a read fast in two ways. Make the database <b>find</b> the data without reading everything (an index), or <b>avoid asking</b> the database at all when the answer has not changed (a cache). Both turn expensive work into cheap work.'))
parts.append(h2('What breaks in Step 3'))
parts.append(table(['Symptom','Why it happens','What fixes it','Section below'],[
 ['"My orders" takes almost a second','The database reads all 400,000 orders to find one customer\'s.','An index on the column we search by.','Indexes'],
 ['The menu page is slow at lunchtime','Every visitor asks the database for the same menu.','Keep a copy of the menu in fast memory.','Caching'],
 ['A list page returns thousands of rows','The query has no limit, so it sends everything.','Pagination: send one page at a time.','Other cheap wins'],
 ['One page runs 50 small queries','The code asks for each item in a loop.','Fetch the related rows in one query.','Other cheap wins'],
 ['We do not know which queries are slow','Nobody measures them.','Measure first, then fix the worst.','Measure first'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Measure first'))
parts.append(p('Before changing anything, find out where the time goes. Guessing wastes effort, because the slow part is rarely the part people suspect. Two tools are enough at this size: a <b>slow query log</b>, which records every query that took longer than a set time, and a <b>query plan</b>, which asks the database to explain how it would run one query. That is, the plan tells us whether the database will use a shortcut or read the whole table.'))
parts.append(table(['Term','Plain meaning','Example in FoodTown'],[
 ['Latency','How long one request takes from start to finish.','"My orders" takes 900 ms.'],
 ['p95','The time that 95 out of 100 requests beat. It shows how bad the slow ones are, which the average hides.','Average 120 ms, but p95 is 1.4 s.'],
 ['Query plan','The database\'s own description of how it will run a query.','Plan says "scan all rows of orders".'],
 ['Full table scan','Reading every row to find the few you want.','Checks 400,000 orders for one customer.'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Indexes'))
parts.append(p('An <b>index</b> is a separate, sorted list that points to the rows. It works like the index at the back of a book: instead of reading every page to find one word, you look the word up in the sorted list and jump to the page. Without an index the database must read every row. With one, it follows a short chain of sorted steps and lands on the row. By this I mean one lookup in 400,000 rows takes about four small steps instead of 400,000 reads.'))
parts.append(p('Most databases build the index as a <b>B-tree</b>: a shallow tree where each level narrows the search a lot. A tree with a few levels can cover millions of rows, which is why the number of steps stays small even as the table grows.'))
parts.append(img('sbs_12_scan_vs_index.png','Diagram 1: The same lookup with and without an index.','<b>How to read Diagram 1:</b> First, look at the left box: every small square is a row, and without an index the database checks all of them to find the one green row. Then look at the right box: the sorted index narrows the search level by level and jumps straight to the green row. That is, the answer is identical, but one path does a million reads and the other does about four.'))
parts.append(p('Indexes are not free. Every index takes disk space, and every insert or update must also update the index, so writes get a little slower. The rule is simple: <b>index the columns you search, filter or sort by often, and nothing else</b>.'))
parts.append(table(['FoodTown query','Index we add','Why'],[
 ['Find a user by email at login','Unique index on users(email)','Login runs on every sign-in, and email must be unique anyway.'],
 ['Show one customer\'s orders, newest first','Index on orders(customer_id, created_at)','The first column filters, the second keeps them sorted, so no extra sorting is needed.'],
 ['Show orders sent to one restaurant','Index on orders(restaurant_id, status)','The restaurant screen filters by both.'],
 ['List open restaurants','Index on restaurants(is_open)','A short, hot list that is read on every home page.'],
]))
parts.append(p('&nbsp;'))
parts.append(p('Notice the order in the second row. In a <b>composite index</b> (an index on two columns) the order matters: it helps queries that start with the first column. That is, an index on (customer_id, created_at) helps "orders for this customer", but it does not help "orders from yesterday" on its own.'))
parts.append(h2('Other cheap wins'))
parts.append(p('Before adding any machinery, fix the habits that make queries heavier than they need to be. They cost nothing and often remove the problem.'))
parts.append(table(['Habit','Problem','Fix'],[
 ['Return everything','A list endpoint sends 40,000 rows and the app shows 20.','Paginate: return 20 rows and a pointer to the next page.'],
 ['Select every column','The query pulls large text columns the page never shows.','Ask only for the columns the page needs.'],
 ['The N+1 loop','One query for the list, then one more query per item.','Fetch the related rows in one query with a join or a batch.'],
 ['Search with a leading wildcard','A search like "contains pizza" cannot use a normal index.','Accept the limit for now; real search arrives in Step 9.'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Caching'))
parts.append(p('Even a fast query is slower than not asking. A <b>cache</b> is a small, very fast store, usually in memory, that holds copies of answers you recently needed. Memory is the key: reading from memory takes about a millisecond, while a database read goes through disk and takes much longer. Most of FoodTown reads are repeated. Thousands of people look at the same menu, and the menu changes a few times a day. That is, asking the database for it again and again is pure waste.'))
parts.append(img('sbs_14_speed_ladder.png','Diagram 2: How long one lookup takes at each level.','<b>How to read Diagram 2:</b> First, read each row as one way of answering the same question. Then compare the bar lengths: they are drawn on a log scale, so a little more length means many times slower. That is, the cache is fastest, an indexed query is fine, and a query with no index is the one that hurts users.'))
parts.append(p('The most common pattern is called <b>cache-aside</b>. The backend looks in the cache first. If the answer is there (a <b>hit</b>), it returns it at once. If not (a <b>miss</b>), it asks the database, returns the answer, and saves a copy in the cache for next time. That is, the cache fills itself with exactly the things people actually ask for.'))
parts.append(img('sbs_13_cache_aside.png','Diagram 3: Cache-aside, look in fast memory first and fall back to the database.','<b>How to read Diagram 3:</b> First, follow arrow 1: the backend asks the cache, and on a hit the answer comes straight back in about a millisecond. Then follow arrow 2: on a miss the backend asks the database, which takes longer. Last, arrow 3 shows the backend saving a copy in the cache for 60 seconds so the next visitor gets a hit. That is, only the first visitor after a change pays the full price.'))
parts.append(p('A cache brings one new problem: the copy can go out of date. We control this with a <b>time to live</b> (TTL), a timer after which the copy is thrown away, and by deleting the copy at once when the data changes. This is the famous hard part of caching, so we choose carefully what to cache.'))
parts.append(table(['Cache it','Do not cache it','Reason'],[
 ['Restaurant menus and photos','An order that is being paid for','Menus are read often and change rarely. Money and live state must always be exact.'],
 ['The list of open restaurants (30 s)','The delivery status of an order','A 30 second delay on the home page is harmless. A wrong delivery status is not.'],
 ['Public restaurant details','Anything specific to one logged-in user, such as an address','Shared data helps everyone. Personal data risks showing one person another person\'s details.'],
]))
parts.append(p('&nbsp;'))
parts.append(p(f'{B("Our choice:")} FoodTown adds the four indexes above, then caches menus and the open-restaurant list with cache-aside and a 60 second TTL, keeping the cache in the backend\'s own memory. The reason looks ahead: one server needs no extra machine. In Step 5 we add more backend servers, and then the cache must move to a shared store such as Redis so that all servers see the same copies. That is, we start with the simplest cache that works and name the cost of moving later.'))
parts.append(table(['Cache failure','What happens','Where we meet it'],[
 ['Stampede','A popular entry expires and thousands of requests hit the database at once.','Pillar note 2.4.3, and Step 7 for queues'],
 ['Stale data','The copy is older than the real data.','TTL and invalidation, pillar note 2.4.4'],
 ['Cold start','After a restart the cache is empty, so the first requests are slow.','Warm the cache before sending traffic, Step 8'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Cost and limits'))
parts.append(p('Indexes cost a little disk and a little write time. An in-memory cache costs a little RAM on the server we already pay for. So this step is nearly free in money and large in effect: the "My orders" page drops from about 900 ms to about 5 ms, and menus come back in about 1 ms. But the system still has limits, and the next steps fix them one by one.'))
parts.append(table(['What still breaks','Why','Fixed in'],[
 ['A lunch rush can overload the single backend','All the work still runs on one machine.','Step 5'],
 ['The cache disappears when the backend restarts','It lives in the process memory.','Step 5 (shared cache)'],
 ['One database is the single point of load and failure','Every write still goes to one machine.','Step 6'],
 ['Slow work such as sending receipts blocks the request','The request waits for it.','Step 7'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Series roadmap'))
parts.append(table(['Step','Title','New idea that enters','Status'],[
 ['1','The problem and the simplest system','Requirements, one server, one database','Written'],
 ['2','Put it on the internet','Cloud VM, DNS, firewall, HTTPS, service manager','Written'],
 ['3','Users and security','Login, permissions, a clean API','Written'],
 ['4','Slow reads','Indexes and caching','Written'],
 ['5','Too much traffic','Load balancer, stateless servers, scaling out','Planned'],
 ['6','The database becomes the limit','Replication and sharding','Planned'],
 ['7','Slow jobs and sudden bursts','Queues, background workers, rate limiting','Planned'],
 ['8','Too big for one codebase','Containers, Kubernetes, services','Planned'],
 ['9','Heavy content','Object storage, CDN, search','Planned'],
 ['10','Where is my food?','Real-time tracking','Planned'],
 ['11','Money','Payments, idempotency, security hardening','Planned'],
 ['12','When things fail','Multiple zones and disaster recovery','Planned'],
 ['13','Shipping safely','CI/CD, testing, monitoring, infrastructure as code','Planned'],
 ['14','Cost and final review','Cloud cost control and the full coverage matrix','Planned'],
]))


parts.append(h2('Pillar topics used in this step'))
parts.append(p('This table links the story to the reference notes. Click a topic to read the full note.'))
use=[
 ('Database','1.8','Indexes, query plans and the cost of extra indexes on writes.'),
 ('Caching','2.4.1','The tiers of caching: browser, content network, local memory, shared store.'),
 ('Caching','2.4.2','Cache-aside, the read pattern used here, and eviction when memory is full.'),
 ('Caching','2.4.3','Stampede, penetration and avalanche: how caches fail.'),
 ('Caching','2.4.4','TTL and invalidation: keeping copies fresh.'),
 ('Performance','2.1.3','Latency and p95, the numbers used to measure this step.'),
 ('Backend','1.9','The backend runs the cache-aside logic and the query habits.'),
 ('Cloud','1.19.4','Managed caches and databases on a cloud provider, used when we outgrow one machine.'),
 ('Networking','2.2.2','CDNs cache content at the edge, previewed here and used in Step 9.'),
]
parts.append(table(['Pillar','Topic','Status','How it is used here'],[[a,link(c),L[c][2],h] for a,c,h in use]))
parts.append(h2('Check your understanding'))
parts.append(p('1. Why does an index make a lookup fast, and what does it cost?<br>2. In cache-aside, what happens on a hit and on a miss, and why do we set a time to live?<br>3. Why do we keep the cache in the backend\'s memory now, and what changes in Step 5?'))
body=''.join(parts)
CSS='body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}'
doc='<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 4</title><style>'+CSS+'</style></head><body>'+body+'</body></html>'
open('step4.html','w',encoding='utf-8').write(doc)
print(len(doc))
