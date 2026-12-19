"""Builds the HTML of Step 9 (object storage, CDN, search) for the Project series.

Output: step9.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ouhblxcziufb.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step9.html'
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


RAW = 'https://raw.githubusercontent.com/AkmKawser/System-Design/main/engine/scripts/cache/'


def img(name, cap='', read=''):
    extra = (f'<p class="c">{E(cap)}</p><p>{read}</p>' if cap else '')
    return f'<p class="c"><img src="{RAW}alex_xu_diagrams/{name}" width="864"></p>' + extra


def photo(name, cap, width=420):
    return f'<p class="c"><img src="{RAW}photos/{name}" width="{width}"></p><p class="c">{E(cap)}</p>'




parts = []
parts.append('<h1>Step 9: Heavy Content, Object Storage, CDN and Search</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 9 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Cloud or Edge). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Data', '1.0a', 'The data flow and storage mental model: which kind of data belongs in which kind of store.'),
    ('Fundamentals', '1.13', 'Serialization and compression: why a photo is resized and compressed before it is stored and sent.'),
    ('Cloud', '1.15.2', 'Cloud storage and managed data services: block, file and object storage compared.'),
    ('Cloud', '1.19.4', 'AWS storage and databases, with S3 as the example of object storage.'),
    ('Edge', '2.2.2', 'CDNs and edge caching: points of presence, the origin shield and cache rules.'),
    ('Database', '2.3.8', 'Object storage (S3) and search engines (Elasticsearch): the two stores that FoodTown adds in this step.'),
    ('Caching', '2.4.1', 'Multi-tier caching: browser, CDN, local memory and Redis, and how the layers work together.'),
    ('Caching', '2.4.4', 'Cache invalidation: how a changed photo or menu reaches customers quickly.'),
    ('Case study', '2.8.10', 'Cloud file storage and sync: a larger version of the upload story told here.'),
    ('Case study', '2.8.11', 'Web crawler and search engine: a larger version of the search story, named here for later.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 8 the backend became four services in containers, run by Kubernetes. Teams ship alone, a crash stays inside one box, and the order service scales by itself. Now FoodTown is ready to grow past one city, and a new kind of pain appears. It is not about code or traffic. It is about <b>weight</b>: big files, faraway customers and hard questions about the menu.'))
parts.append(p('Three small stories show it. A restaurant owner uploads 12 photos of new dishes, and the upload is slow because every photo travels through our menu service, which has other work to do. A customer in a village far from our data center waits six seconds for the menu images to appear. And a hungry customer types "spicy chicken biryani" into the search box, and the page spins, because the database is scanning a million dish names one by one.'))
parts.append(p(f'{B("Key idea:")} give each heavy job a tool that was built for it. First, keep <b>files</b> in <b>object storage</b>, a store made for big blobs of data, and keep only a small key in the database. Second, let a <b>CDN</b> hold copies of those files in many cities, close to the customer. Third, let a <b>search engine</b> answer text questions with an index made for words. Fourth, add the caches in layers, so that each request stops at the nearest layer that can answer.'))

parts.append(h2('What breaks in Step 8'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['Photo upload is slow and ties up the menu service', 'The file passes through our own server, which must read and forward every byte.', 'Upload straight to object storage with a pre-signed link.', 'Object storage'],
    ['A new server has no photos', 'Photos were saved on the local disk of one server, and disks do not travel (see Step 5, stateless servers).', 'Keep files in shared object storage, not on any server.', 'Object storage'],
    ['Faraway customers wait seconds for images', 'Every image crosses an ocean from our one region.', 'A CDN serves copies from a city near the customer.', 'CDN'],
    ['Search is slow and hurts orders too', 'A LIKE query scans every row, and it shares the database with order writes.', 'A search engine with an inverted index.', 'Search'],
    ['Search misses spelling mistakes', 'A database matches exact text, not near text.', 'A search engine matches near words and ranks them.', 'Search'],
    ['Changed photos show the old version', 'Copies live in many caches, and nobody tells them about the change.', 'Version the file name, and set a time to live.', 'Caching in layers'],
]))

parts.append(h2('Measure first'))
parts.append(p('Heavy content is expensive, so again we measure before we build. By this I mean we count bytes, requests and distance, because those three numbers decide which tool fits.'))
parts.append(table(['Term', 'Plain meaning', 'Example in FoodTown'], [
    ['Object size', 'How big one file is.', 'A dish photo is about 3 MB from a phone. After resizing, the menu page needs only about 80 KB.'],
    ['Total volume', 'How much storage all files need, and how fast it grows.', '50,000 dishes with 4 sizes each is about 16 GB. With 200,000 order receipts and reviews, still under 100 GB in year one.'],
    ['Read to write ratio', 'How many times a file is read for each time it is written.', 'A photo is written once and read about 5,000 times.'],
    ['Distance', 'How far the customer is from our data center.', 'Round trip is 5 ms in the same city and 250 ms across an ocean. A page needs many round trips.'],
    ['Search latency', 'How long a text question takes.', 'LIKE over 1,000,000 dish names takes about 800 ms and loads the database. A search engine answers in about 20 ms.'],
]))
parts.append(p('These are illustrative numbers; yours come from your own storage reports and monitoring. Two readings matter. First, the read to write ratio of 5,000 is the signal that caching pays off: the same bytes are sent again and again. Second, the volume is small, so this step is not about size at all. It is about the <b>shape</b> of the data: big, read-mostly and far away, or text that must be searched.'))

parts.append(h2('Which store for which data'))
parts.append(p('Until now FoodTown had one data store, the relational database. It is excellent for orders, users and prices, where rows are small, related and must be exact. It is poor at two other jobs. Because of this, we add stores one by one and give each one the data that fits it. This idea is called <b>polyglot persistence</b> (that is, using several kinds of storage, each for the job it does best).'))
parts.append(table(['Data', 'Shape', 'Best store', 'Why'], [
    ['Orders, users, payments', 'Small rows, related, must be exact.', 'Relational database', 'Transactions and joins.'],
    ['Dish photos, receipts, invoices', 'Big blobs, written once, read often.', 'Object storage', 'Cheap, huge, durable, served over HTTP.'],
    ['Menu text for search', 'Words that must be found quickly and ranked.', 'Search engine', 'Inverted index and ranking.'],
    ['Hot menu pages, sessions', 'Small, read very often, can be rebuilt.', 'Redis cache', 'Memory speed.'],
]))
parts.append(p('The rule that holds this together: the <b>database stays the source of truth</b>. The search index and the caches are copies that we can rebuild at any time. If they are lost, nothing is lost for good.'))

parts.append(h2('Object storage'))
parts.append(p('<b>Object storage</b> keeps data as <b>objects</b>: a file (the bytes), a unique <b>key</b> (its name, such as menu/42/dish-7.jpg) and some <b>metadata</b> (a few labels, such as type and size). It has no folders in the real sense and no way to change part of a file. You write a whole object, read a whole object, or delete it. This narrow design is the reason that it can grow to trillions of objects, cost very little per gigabyte and survive disk failures.'))
parts.append(p('The history is short. In March 2006, Amazon launched <b>S3</b> (Simple Storage Service), the first large public object store, as a way to rent storage over a plain web request. It was one of the first services of Amazon Web Services. It showed that a developer could store a file with one HTTP call and never think about disks. Google Cloud Storage, Azure Blob Storage and many open-source stores followed with the same model.'))
parts.append(p(f'{B("Why is it called object storage?")} Older storage cuts data into fixed <b>blocks</b> (like a raw disk) or arranges it as <b>files in folders</b> (like a laptop). Here every item is treated as one whole <b>object</b>, with its own name and labels, and it lives in a flat space of <b>buckets</b>. The name fits the idea: you do not manage disk blocks, you handle self-contained things.'))
parts.append(p(f'{B("Software or hardware?")} Object storage is <b>software</b>: a service that splits each object into pieces, copies the pieces to several disks in several buildings, and answers requests. It runs on <b>hardware</b>, thousands of ordinary disks in racks. The warehouse in the photo below is a good picture: every box has a label, a shelf place that the system looks up for you, and the building holds far more than one shop could.'))
parts.append(photo('sbs_p6_warehouse.jpg', 'Real-life photo: a warehouse with labelled shelves, where each box is found by its label. Object storage works the same way, by key (U.S. Air Force photo, public domain, via Wikimedia Commons).', 440))
parts.append(table(['Question', 'Block storage', 'File storage', 'Object storage'], [
    ['Unit', 'A fixed block on a disk.', 'A file in a folder.', 'An object with a key and labels.'],
    ['Change part of it', 'Yes.', 'Yes.', 'No, write the whole object again.'],
    ['Typical use', 'A database disk.', 'Shared documents.', 'Photos, videos, backups, exports.'],
    ['Cost per GB', 'Highest.', 'Middle.', 'Lowest.'],
    ['Size limit', 'Size of the disk.', 'Size of the file system.', 'Practically none.'],
]))
parts.append(p('Two numbers explain why we trust it. <b>Durability</b> is the chance that an object is not lost, and big providers promise 99.999999999 percent a year (eleven nines): with 10 million objects you would expect to lose one about every 10,000 years. <b>Availability</b> is the share of time that the service answers, and it is lower, around 99.99 percent. So a file is almost never lost, but a read can fail now and then, and the client must retry.'))
parts.append(h3('How an upload works: the pre-signed link'))
parts.append(p('The naive way is to send the photo to our menu service, and let it forward the photo to storage. That wastes our server: it holds the connection open and copies bytes that it does not need to look at. The better way is a <b>pre-signed URL</b> (that is, a web address that has a short-lived permission written into it by our server). Our server hands out the link, and the owner\'s phone sends the file straight to storage.'))
parts.append(img('sbs_43_presigned_upload.png', 'Diagram 1: Photo upload with a pre-signed link.', '<b>How to read Diagram 1:</b> First, the owner\'s app asks our API for permission to upload one photo. Second, the API checks who the owner is and returns a signed link that works for 5 minutes and for one key only. Third, the app sends the file straight to object storage with that link, while the storage checks the signature. Fourth, the API saves only the key in the menu database. The bytes never pass through our service, and an expired or stolen link is useless.'))
parts.append(p('Four habits keep this safe. Keep every bucket <b>private</b> and open files only through signed links or the CDN. Check the file <b>type and size</b> when the link is issued, so nobody uploads a 2 GB file as a photo. Make a <b>resized copy</b> in several sizes after the upload, with a worker from Step 7 that listens for the "upload finished" event. And use <b>lifecycle rules</b>, which move old receipts to cheaper storage after 90 days and delete temporary files after a week.'))

parts.append(h2('CDN'))
parts.append(p('Even if the photo sits safely in object storage, it still lives in one region. A <b>CDN</b>, a Content Delivery Network, is a group of servers in many cities that keep copies of files and answer for us. Each such city is called a <b>point of presence</b>, or <b>PoP</b>, and the server there is the <b>edge</b>. The customer asks the nearest edge. If the edge has the file, that is a <b>hit</b>, and the answer comes in about 20 milliseconds. If not, that is a <b>miss</b>, and the edge fetches the file from the <b>origin</b> (our object storage), keeps a copy, and answers.'))
parts.append(p('The history: in the late 1990s the web grew faster than the cables behind it, and popular sites broke on big news days. In 1998 a group at MIT, led by Tom Leighton and Daniel Lewin, worked on the problem, and in 1998 they founded <b>Akamai</b>, the first big CDN, which began service in 1999. Today Cloudflare, Fastly, Amazon CloudFront and others do the same job, and the big video sites run their own.'))
parts.append(p(f'{B("Why is it called a CDN?")} Because it <b>delivers content</b> (images, scripts, video) over a <b>network</b> of servers that are spread out, not from one place. The name says exactly what it does: the content is delivered by a network, near the customer.'))
parts.append(p(f'{B("Software or hardware?")} A CDN is <b>software</b> (caching web servers and routing rules) running on <b>hardware</b>, ordinary servers placed inside internet exchanges and provider networks in hundreds of cities. A real-life picture is a chain of small local warehouses: instead of every parcel travelling from the one central depot, popular goods are already on a shelf in your town.'))
parts.append(img('sbs_44_cdn_hit_miss.png', 'Diagram 2: A CDN with edge, origin shield and origin.', '<b>How to read Diagram 2:</b> First, each customer asks the edge in their own city. Second, if the edge has no copy, it asks the <b>origin shield</b>, a middle layer that merges many misses from many edges into one request. Third, the shield asks the origin only if it, too, has no copy. After that, the copy is stored for the next customer. The notes on the sides say what to remember: a hit is fast, and a <b>TTL</b> (time to live, how long a copy may be used) decides when a copy becomes old.'))
parts.append(table(['Setting', 'What it controls', 'Example for FoodTown'], [
    ['Cache-Control max-age', 'How long an edge or browser may reuse a file without asking.', 'Dish photos: 1 year. Menu JSON: 60 seconds.'],
    ['Cache key', 'What makes two requests count as the same file.', 'Path and size, but ignore tracking parameters.'],
    ['Origin shield', 'One extra cache layer in front of the origin.', 'Turn on, so 200 edges cause one origin request, not 200.'],
    ['Signed URLs or cookies', 'Who may fetch a private file through the CDN.', 'Receipts are private and signed. Dish photos are public.'],
    ['Compression and formats', 'Smaller files for the same picture.', 'Serve WebP or AVIF to phones that support them, and gzip or Brotli for text.'],
]))
parts.append(p('A CDN does not replace the origin. It only protects it. Dynamic answers, such as "my order status", cannot be cached for long, so they still go to our services. A CDN also gives a free extra: it absorbs floods of requests and many attacks at the edge, before they reach us.'))

parts.append(h2('Search'))
parts.append(p('A database finds a dish by its id in a blink, because of an index (Step 4). But a customer does not know an id. They type words. The query <b>WHERE name LIKE \'%biryani%\'</b> cannot use an ordinary index when the pattern starts with a wildcard, so the database reads every row. That is slow, it gives no ranking, it does not forgive "biriyani", and it steals time from order writes.'))
parts.append(p('A <b>search engine</b> solves this with an <b>inverted index</b>. A book has the same thing at the back: an alphabetical list of words, and next to each word the pages where it occurs. The engine does that for every word in every dish name and description. It first breaks the text into words (<b>tokenizing</b>), makes them lower case and cuts them to a stem (so "biryanis" and "biryani" match), and then stores, for each word, the list of dish ids that contain it. To answer "chicken biryani" it takes the two lists and combines them, and then <b>ranks</b> the results, so the best match comes first. A popular formula for ranking is <b>BM25</b>, which counts how often the word occurs in the dish and how rare it is overall.'))
parts.append(p('The history: in the late 1990s Doug Cutting wrote <b>Lucene</b>, a Java library that does exactly this, and it became part of the Apache projects in 2001. In 2010 Shay Banon built <b>Elasticsearch</b> on top of Lucene, to spread an index over many servers with a simple web interface. In 2021 a copy called <b>OpenSearch</b> was started by Amazon after a licence change. All of them still work the same way inside.'))
parts.append(p(f'{B("Why is it called an inverted index?")} A normal document lists the words that it contains: document to words. The index turns that around: <b>word to documents</b>. It is "inverted" because the direction of the lookup is reversed, and that reversal is what makes finding the word instant.'))
parts.append(p(f'{B("Software or hardware?")} A search engine is <b>software</b>: a program that builds and serves the index, and it keeps its hot parts in memory. It runs on <b>hardware</b>, a cluster of servers with fast disks and plenty of memory. A real-life picture is the card catalogue of a big library: you do not walk along every shelf, you look up the word on a card and it names the shelf.'))
parts.append(img('sbs_45_search_index.png', 'Diagram 3: Database LIKE scan against a search engine with an inverted index.', '<b>How to read Diagram 3:</b> First, look at the left side. A LIKE query touches every row, so the cost grows with the size of the table. Second, look at the right side. The customer\'s word goes to the inverted index, which already lists the dishes for that word. Third, look at the lower part. The menu database sends every change to the search engine, so the index follows the data. The database stays the source of truth, and the engine is a fast copy for questions.'))
parts.append(table(['Question', 'Database LIKE', 'Search engine'], [
    ['How it finds', 'Scans every row.', 'Looks up the word in the index.'],
    ['Spelling mistakes', 'No.', 'Yes, with fuzzy matching.'],
    ['Ranking by match', 'No.', 'Yes.'],
    ['Filters and counts', 'Possible, but slow.', 'Built in (for example by cuisine or price).'],
    ['Writes', 'Instant and exact.', 'Visible after a short delay, about 1 second.'],
    ['Role', 'Source of truth.', 'Copy built for questions.'],
]))
parts.append(p('The hardest part is <b>keeping the two in step</b>. When a restaurant changes a price, the database changes first. Then the change must reach the search engine. The simple, safe way is to use the outbox idea from Step 7: the service writes the change and an "item changed" event in one transaction, and a worker reads the event and updates the index. If the index is ever wrong, we can rebuild it from the database, which is why it is only a copy.'))

parts.append(h2('Caching in layers'))
parts.append(p('Step 4 added one cache, Redis. Now there are more places where a copy can live, and each one is closer to the customer than the last. A request walks down the list and stops at the first layer that has the answer. By this I mean that most requests never reach the database at all.'))
parts.append(img('sbs_46_cache_layers.png', 'Diagram 4: Four cache layers, from the browser to the database.', '<b>How to read Diagram 4:</b> First, a request starts at the browser cache on the customer\'s phone, which costs no network at all. Second, a miss goes to the CDN edge in the customer\'s city. Third, the next miss goes to Redis, shared by all our servers. Fourth, only a few requests reach the database. The percentages are an illustration of one possible day; the real ones come from your own hit-rate graphs.'))
parts.append(table(['Layer', 'What it holds', 'How to refresh it', 'Risk'], [
    ['Browser', 'Images, scripts, small API answers.', 'Change the file name when the file changes.', 'We cannot reach into a customer\'s phone.'],
    ['CDN edge', 'Public images and menu pages.', 'Short TTL, or send a purge request.', 'Purges take seconds to spread.'],
    ['Local memory in a service', 'Tiny, very hot values such as settings.', 'Short TTL.', 'Each server may hold a different version.'],
    ['Redis', 'Menu pages, session data, counters.', 'Delete the key when data changes, or use a TTL.', 'A cold Redis sends a flood to the database.'],
]))
parts.append(p(f'{B("The hardest problem is invalidation.")} The old joke says there are only two hard things in computing: cache invalidation and naming things. A cache must be told when the original changes, or it keeps serving the old copy. The cleanest trick for files is <b>versioned names</b>: when a photo changes, save it as dish-7.v2.jpg. The old name is simply never asked for again, and no cache has to be purged. For data, use a short TTL for things that may be a little old (a menu) and delete the key at once for things that must be right (a price at checkout).'))

parts.append(h2('Security and operations basics'))
parts.append(table(['Area', 'What to do', 'Why'], [
    ['Buckets', 'Private by default, with one narrow role for the upload service.', 'A public bucket is a common cause of leaks.'],
    ['Uploads', 'Check type and size, and scan files if users can share them.', 'Users upload what they like.'],
    ['Pre-signed links', 'Short life, one key, one action.', 'A leaked link then does little harm.'],
    ['CDN', 'Use HTTPS only, and sign private files.', 'Receipts have personal data.'],
    ['Search', 'Do not put secrets in the index, and filter results by the user\'s rights.', 'Everything in the index can be found.'],
    ['Backups', 'Turn on object versioning, and rebuild the search index from the database.', 'Protects against deletes and mistakes.'],
    ['Monitoring', 'Watch CDN hit rate, search latency and index lag.', 'These tell us if the layers are working.'],
]))

parts.append(h2('Our choice'))
parts.append(p('For FoodTown we keep the choice small. Photos and receipts go to <b>object storage</b>, uploaded by pre-signed links, and resized by a worker. A <b>CDN</b> sits in front of the public images and the menu pages, with a long TTL and versioned names. Menu search moves to a <b>search engine</b>, fed from the database through an outbox. Redis stays for hot menu data, and the browser and CDN complete the layers. We do not add a second search technology, a video pipeline or edge code, because the measurements do not ask for them.'))
parts.append(table(['Need', 'Choice', 'Why it is enough', 'What would change it'], [
    ['Store photos', 'Managed object storage', 'Cheap, durable, no disks to run.', 'Strict rules about where data may be stored.'],
    ['Serve images', 'Managed CDN with origin shield', 'Fast worldwide, and shields our origin.', 'Heavy video streaming.'],
    ['Search menus', 'Managed search engine', 'Fast text search with ranking.', 'Millions of queries a second, or complex ranking by machine learning.'],
    ['Layered caches', 'Browser, CDN, Redis', 'Each layer cuts the load on the next.', 'Hit rates that stay low.'],
]))

parts.append(h2('The request flow now'))
parts.append(table(['Step', 'What happens', 'Who does it'], [
    ['1', 'The customer opens the menu. The app asks for the menu page and the images.', 'Customer app'],
    ['2', 'The browser cache answers for files it already has.', 'Browser'],
    ['3', 'The CDN edge answers for public images and cached menu pages.', 'CDN'],
    ['4', 'A miss reaches the menu service, which asks Redis first.', 'Menu service, Redis'],
    ['5', 'A search question goes to the search engine, not to the database.', 'Search engine'],
    ['6', 'Only the remaining misses and all orders reach the database.', 'Relational database'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Which step handles it'], [
    ['Uploads no longer block the menu service.', 'Customers cannot see where their food is.', 'Step 10'],
    ['Images load fast worldwide.', 'Payments can be charged twice if a request is repeated.', 'Step 11'],
    ['Search answers in about 20 ms.', 'A whole data center can fail.', 'Step 12'],
    ['The database sees only a few percent of reads.', 'Releases are still hand-run in places.', 'Step 13'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'What drives the cost', 'Illustrative size for FoodTown', 'How to keep it low'], [
    ['Object storage', 'Gigabytes stored, requests and data going out.', 'A few dollars a month for 100 GB.', 'Lifecycle rules, and resized copies only.'],
    ['CDN', 'Gigabytes delivered and requests.', 'Often cheaper than sending the same bytes from our region.', 'High hit rate and compressed images.'],
    ['Search engine', 'Memory and disk of the cluster.', 'The largest item here, since it keeps the index in memory.', 'Index only the fields that are searched.'],
    ['Extra moving parts', 'People time to run and watch three new systems.', 'Real, and often bigger than the bill.', 'Use managed services.'],
]))
parts.append(p('These sizes are illustrative, and real prices change, so check your provider\'s price list. Step 14 turns them into a full cost review. The limits to remember are these: object storage is not a database (no joins, no partial updates), a CDN cannot help with answers that are different for every user, and a search index is a copy, so it can lag behind the database by a second or two.'))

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
    ['10', 'Where is my food?', 'Real-time tracking', 'Planned'],
    ['11', 'Money', 'Payments, idempotency, security hardening', 'Planned'],
    ['12', 'When things fail', 'Multiple zones and disaster recovery', 'Planned'],
    ['13', 'Shipping safely', 'CI/CD, testing, monitoring, infrastructure as code', 'Planned'],
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. Why is a pre-signed link better than sending a photo through our own server, and why does it expire?<br>2. What is the difference between a CDN hit and a miss, and what does an origin shield add?<br>3. Why does a LIKE query with a leading wildcard scan every row, and how does an inverted index avoid that?<br>4. Why must the database stay the source of truth, and how do we keep the search index in step with it?<br>5. A restaurant changes a dish photo, but customers still see the old one. Name two ways to fix it, and say which one avoids purging every cache.'))
body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 9</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
