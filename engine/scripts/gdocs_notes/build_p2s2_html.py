"""Builds the HTML of Case Study 2, Step 2 (The read path).

Output: p2_step2.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-bnvmsudhoevn.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p2_step2.html'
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
parts.append('<h1>Case Study 2, Step 2: The Read Path. Cache, Read Replicas, 301 and 302, Hot Keys and Stampede</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} TinyLink, a link shortener &nbsp;|&nbsp; {B("Step:")} 2 of 5 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.4.1', 'Multi-tier caching: browser, edge, in-process and Redis-style caches. TinyLink uses a shared cache plus a tiny local one for hot keys.'),
    ('High-Level Design', '2.4.2', 'Cache read and write patterns and eviction: cache-aside, TTL and LRU are used here.'),
    ('High-Level Design', '2.4.3', 'Cache failure modes: stampede, penetration (missing keys) and avalanche, all met by the redirect path.'),
    ('High-Level Design', '2.4.4', 'Cache invalidation: what happens to the cache when a link is deleted or expires.'),
    ('High-Level Design', '2.3.3', 'Single-leader replication: read replicas take the redirect reads, the primary takes the writes.'),
    ('High-Level Design', '2.3.5', 'Hot keys: one viral link can overload one cache node.'),
    ('Fundamentals', '1.0.4', 'Load balancing: many stateless app servers share the 12,000 reads a second.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('Step 1 gave every link a unique 7-character key. Look at what a visitor does with that key. Every click is a <b>GET /{key}</b>, and in the first design every GET reads the database. The problem note estimated <b>4,000 reads a second on average and 12,000 at the peak</b>, and 40 creates a second. So the service is <b>300 times more read than write</b> (12,000 divided by 40). That ratio decides the design of this whole step: when a system is read-heavy, the cheapest way to scale is to make reads cheaper, and the cheapest read is the one that never reaches the database.'))
parts.append(p(f'{B("Key idea:")} a short link maps one small key to one small answer, and that answer almost never changes. This is the ideal case for a <b>cache</b>. First, put a fast in-memory cache in front of the database and answer about 95 percent of redirects from it. Second, let <b>read replicas</b> (copies of the database) take the remaining misses. Third, choose the redirect code (301 or 302) with care, because it decides how much traffic comes back to us at all. Fourth, defend the cache against its three classic failures: <b>stampede</b>, <b>missing keys</b> and <b>avalanche</b>. (That is, a cache is not only a speed trick. It is a new part that can fail, and it must be designed.)'))

parts.append(h2('What breaks in the first design'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['The database is at 100 percent CPU at the peak', '12,000 reads a second, but one node serves about 2,000 to 5,000.', 'A cache in front, plus read replicas for misses.', 'The numbers'],
    ['Each redirect is slow', 'A disk-backed database read takes milliseconds, and it queues at the peak.', 'Answer from memory in about 1 millisecond.', 'Cache-aside'],
    ['A viral link slows everything', 'One key receives thousands of reads a second on one cache node.', 'A tiny local cache on each app server for the hottest keys.', 'Hot keys'],
    ['A popular key expires and the database spikes', 'Thousands of requests all miss at once and all read the database.', 'A lock per key, and random jitter on expiry times.', 'Stampede'],
    ['Bots request random keys and the cache cannot help', 'A missing key is never stored, so it always reaches the database.', 'Cache the answer "not found" for a short time.', 'Missing keys'],
    ['A deleted link still redirects', 'The cache still holds the old answer.', 'Delete the cache entry when the link is deleted; cap every entry with a TTL.', 'Invalidation'],
    ['A new link gives 404 for a moment', 'The read replica has not yet copied the new row.', 'Fill the cache at create time, and read the primary on a miss for new keys.', 'Replica lag'],
]))

parts.append(h2('History: how caching and redirects came to be'))
parts.append(p('The idea of a <b>cache</b> is older than the web. The first commercial computer with a hardware cache was the IBM System/360 Model 85 in 1968: a small, fast memory that held recent data so the processor did not wait for the slow main memory. For web services the next step was <b>memcached</b>, written in 2003 by Brad Fitzpatrick for the LiveJournal site, to keep database results in the memory of many servers. <b>Redis</b>, written by Salvatore Sanfilippo and released in 2009, added data types and optional saving to disk, and it became the common choice for a shared cache. The redirect codes come from the web standard itself: <b>301 Moved Permanently</b> and <b>302 Found</b> were already in HTTP/1.0 (RFC 1945, 1996). Later standards added <b>307</b> and <b>308</b> so that a redirect keeps the request method, which 301 and 302 did not promise to do. The problem called <b>cache stampede</b> (also called dog-piling) was named by engineers at big sites when popular entries expired and the database fell over, and the usual cures (locks, early refresh, random expiry) date from that time. All years here are from memory and presented as illustrative.'))
parts.append(p(f'{B("Why is it called a cache?")} The word comes from the French <i>cacher</i>, to hide, and a <i>cache</i> was a hidden store of supplies. In computing the cache is hidden from the user: the program asks for data in the usual way and the system quietly answers from the fast copy when it can. The name matches the core concept, a hidden spare copy kept near the user. {B("Why is it called a replica?")} It is a copy of the database that is kept up to date by copying every change from the main one, so it can answer reads. {B("Why is it called a stampede?")} A herd of cattle that all run at the same gate at once: every request runs to the database together. {B("Why is it called a hot key?")} A key is hot when it is read far more often than the others, like a hot spot on a map. {B("Software or hardware?")} The cache is <b>software</b> (Redis or memcached) that runs on servers with a lot of <b>RAM</b>, the fast memory chips. A replica is a second database process on a separate machine with its own disks. A real-life picture of a cache is a Rolodex on the desk of a receptionist: the few hundred numbers that are called every day are right there, and the receptionist walks to the archive room only for a name that is not in the box.'))
parts.append(photo('sbs_p22_rolodex.jpg', 'Real-life photo: a rotary card file on a desk. The cards used most often stay within reach, and the archive room is visited only for the rest. A cache gives TinyLink the same saving (photo by Poolcode, CC BY-SA 3.0, via Wikimedia Commons).', 420))

parts.append(h2('The numbers: why the cache is not optional'))
parts.append(p('Start from the estimate. A redirect is one lookup by key. If every redirect reached the database, the database would see the full 12,000 reads a second at the peak. A single database node serves about 2,000 to 5,000 simple indexed reads a second, so the design would need three to six database copies, each holding the whole 3 TB of data, just to survive a busy hour. The cache attacks the problem differently: it keeps only the <b>hot set</b>, the small part of the data that is read again and again. The problem note estimated the hot set at about 33 GB.'))
parts.append(img('p2s2_02_numbers.png', 'Diagram 2: Reads per second that reach the database for different cache hit ratios.', '<b>How to read Diagram 2:</b> First, each bar is the load on the database at the peak of 12,000 reads a second. Second, the red bar is no cache, the full 12,000 a second. Third, a hit ratio of 95 percent (the share of reads answered from the cache) cuts the load to 600 a second, and 99 percent cuts it to 120. The three bars below the picture state the capacity facts that make this affordable: the hot set is only 33 GB, so a few cache nodes hold it, and one cache node answers about 100,000 reads a second.'))
parts.append(table(['Cache hit ratio', 'Reads reaching the database (peak 12,000 a second)', 'Replicas needed (at 2,000 reads a second each)', 'Verdict'], [
    ['0 percent (no cache)', '12,000 a second', '6 replicas, plus the primary', 'Too expensive, and every replica holds 3 TB'],
    ['80 percent', '2,400 a second', '2 replicas', 'Works, but little room for a bad hour'],
    ['95 percent', '600 a second', '1 replica, 2 for safety', 'Our target'],
    ['99 percent', '120 a second', '1 replica', 'Reachable for a skewed workload; keep it as a stretch goal'],
]))
parts.append(p('Why can the hit ratio be so high? Because link traffic is very <b>skewed</b>: a small share of links gets most of the clicks (a pattern often called the 80/20 rule, or a Zipf distribution). New links are clicked a lot on the first day, and old links are clicked rarely. So a cache that holds the recent and popular links covers most reads. The exact ratio must be measured on real traffic, and Step 5 will do that during the load test. Until then, 95 percent is a planning number, not a promise.'))
parts.append(table(['Resource', 'Without the cache', 'With the cache (95 percent hit)', 'Comment'], [
    ['Database reads at the peak', '12,000 a second', '600 a second', 'Twenty times less'],
    ['Latency of a redirect', 'About 5 to 20 milliseconds (a disk-backed read, queued)', 'About 1 millisecond on a hit, 5 to 20 on a miss', 'Average is dominated by hits'],
    ['Memory needed', 'Database page cache only', '33 GB of hot data across 3 cache nodes of 16 GB each', 'About 150 million entries at 200 bytes each'],
    ['Disk copies of the data', 'Up to 6 replicas of 3 TB each', '1 or 2 replicas of 3 TB each', 'Replicas are the expensive part'],
    ['App servers', '6 or more (they wait on the database)', '4 busy, 6 with spare capacity', 'At about 3,000 redirects a second each, an illustrative figure'],
]))

parts.append(h2('The read path: cache-aside'))
parts.append(img('p2s2_01_readpath.png', 'Diagram 1: The redirect path with a cache in front of the database.', '<b>How to read Diagram 1:</b> First, the visitor reaches a load balancer, which picks one app server. Second, the app server looks the key up in the cache (step 1). On a hit, which is about 95 percent of the time, it answers at once with a 302 and the Location header. Third, on a miss (step 2, the red arrow) it reads a read replica, then stores the answer in the cache so the next visitor hits. Fourth, creates and deletes go to the primary database, which copies its changes to the replica a moment later.'))
parts.append(p('This pattern is called <b>cache-aside</b> (also called lazy loading): the application code, not the cache, is responsible for filling it. It is the simplest pattern and it fits TinyLink well, because the data is read much more than it is written. The steps of one redirect are in the table.'))
parts.append(table(['Step', 'What happens', 'Who does it', 'Typical time'], [
    ['1', 'The visitor requests GET /xK2p9Qa. The load balancer picks an app server.', 'Load balancer', 'Under 1 millisecond'],
    ['2', 'The server checks its own tiny local cache (the hottest 10,000 keys, 5 second lifetime).', 'App server', 'Microseconds'],
    ['3', 'On a local miss, it asks the shared cache: GET link:xK2p9Qa.', 'App server, cache', 'About 1 millisecond'],
    ['4', 'On a hit, it answers 302 with the Location header. The request ends here for about 95 percent of visits.', 'App server', 'Total about 2 milliseconds'],
    ['5', 'On a miss, it reads the read replica: SELECT long_url, expires_at FROM links WHERE key = ?', 'App server, replica', '5 to 20 milliseconds'],
    ['6', 'If the row exists and is not expired, it stores it in the cache with a TTL and answers 302. If not, it stores "not found" for 60 seconds and answers 404.', 'App server, cache', 'About 1 millisecond more'],
]))
parts.append(table(['Pattern', 'How it works', 'Good for', 'Weakness', 'TinyLink'], [
    ['Cache-aside', 'The app reads the cache, and on a miss reads the database and fills the cache.', 'Read-heavy data that rarely changes.', 'A miss is slow, and the app has to carry the logic.', 'Used for redirects'],
    ['Read-through', 'The cache itself loads from the database on a miss.', 'Simple clients; one place for the logic.', 'Needs a smarter cache layer.', 'Not used'],
    ['Write-through', 'Every write goes to the cache and to the database together.', 'Data that is read right after it is written.', 'Slower writes; fills the cache with never-read data.', 'Used once, at create time (see below)'],
    ['Write-behind', 'Writes go to the cache first and reach the database later.', 'Very write-heavy counters.', 'Data can be lost if the cache dies.', 'Considered for click counts in Step 4'],
]))
parts.append(p('Two choices keep the cache small and correct. First, <b>TTL</b> (time to live, that is, a countdown after which an entry is thrown away): TinyLink uses 1 hour, with a random change of plus or minus 10 percent (3,240 to 3,960 seconds). For a link with an expiry date, the TTL is the smaller of 1 hour and the time left before expiry, so the cache never serves a link after its end date. Second, <b>eviction</b> (what to throw away when memory is full): TinyLink uses <b>LRU</b>, least recently used, which removes the entry that nobody has asked for the longest time. That fits link traffic, where old links go quiet.'))

parts.append(h2('301 or 302: the redirect code is a product decision'))
parts.append(p('A redirect answer has two parts: a <b>status code</b> and a <b>Location</b> header with the target address. The status code tells the browser how long to trust the answer. A browser may remember a <b>301</b> forever and never ask us again. A <b>302</b> tells the browser the move is temporary, so it asks every time.'))
parts.append(img('p2s2_03_redirects.png', 'Diagram 3: 301 compared with 302 for a link shortener.', '<b>How to read Diagram 3:</b> First, the blue box is 301 Permanent. Its strength is that the browser remembers the answer, so repeat visits cost us nothing. Its weakness is that we never see the repeat clicks, and we can no longer change or delete the link for that browser. Second, the green box is 302 Temporary. We see every click, we can expire or delete links, and counts stay right, at the price of more traffic. Third, the two bars at the bottom state the choice: TinyLink uses 302.'))
parts.append(table(['Code', 'Meaning', 'Browser caches it?', 'Keeps the request method?', 'Use it for'], [
    ['301 Moved Permanently', 'The address has changed for good.', 'Yes, usually without a limit.', 'Not guaranteed (a POST may become a GET).', 'A site that moved and will never move back.'],
    ['302 Found', 'The address is different for now.', 'No, unless a Cache-Control header says so.', 'Not guaranteed.', 'Short links with counting, expiry and deletion. TinyLink.'],
    ['307 Temporary Redirect', 'Same as 302, but the method must be kept.', 'No, unless told.', 'Yes.', 'Redirecting a POST or other non-GET request.'],
    ['308 Permanent Redirect', 'Same as 301, but the method must be kept.', 'Yes.', 'Yes.', 'A permanent move of an API.'],
]))
parts.append(p('There is a performance cost, and we accept it knowingly: a 302 sends every click to TinyLink, so the read load of 12,000 a second is real. A 301 would cut the load a lot for repeat visitors, but it breaks three promises of the product: the click count (Step 4), the expiry (Step 3) and the delete. Some services use 301 for the first redirect and accept inexact counts. Some use 302 with a short <b>Cache-Control: max-age</b> (for example 60 seconds) so that the browser or an edge network (a CDN) absorbs bursts of repeat clicks while expiry and deletion still work within a minute. TinyLink starts with plain 302, because it is the simplest correct choice, and adds a short max-age only if the load test in Step 5 shows that it needs to.'))

parts.append(h2('Read replicas and replica lag'))
parts.append(p('A <b>read replica</b> is a copy of the primary database that receives every change from the primary and serves only reads. This is <b>single-leader replication</b>: one node accepts writes (the leader, or primary) and the others copy it. The copying is usually <b>asynchronous</b> (that is, the primary does not wait for the replica before it tells the client "done"), which keeps writes fast but means a replica can be a little behind, from a few milliseconds to a few seconds. That delay is called <b>replica lag</b>.'))
parts.append(table(['Situation', 'What the visitor sees', 'Why', 'Our handling'], [
    ['A link is created and clicked within a second', '404 Not Found, although the link exists', 'The replica has not received the new row yet. This is the read-your-writes problem: you cannot read what you just wrote.', 'The create request writes the new key into the cache (write-through, once). A replica miss for a key that is less than a minute old is retried on the primary.'],
    ['A link is deleted and clicked right away', 'The old redirect still works for a short time', 'The cache or the replica still holds the row.', 'The delete removes the cache entry at once. The remaining delay is the replica lag, seconds at most.'],
    ['The replica crashes', 'Misses fail for a moment', 'One read copy is gone.', 'Two replicas behind the load balancer; the app retries on the other one, and falls back to the primary.'],
    ['The primary crashes', 'Creates fail, redirects from cache keep working', 'The only writer is gone.', 'Promote a replica to primary (failover, covered in Step 5).'],
]))
parts.append(p('Notice the good news: because 95 percent of reads never touch a replica, a lagging replica hurts only a tiny share of visits, and the cache already covers the worst case (a brand-new link). The cache is not only fast. It also hides the rough edges of replication.'))

parts.append(h2('Failure modes of the cache'))
parts.append(p('A cache is a second place where the answer is stored, so it has its own ways to fail. Three of them are famous enough to have names. The table puts them side by side, and the next picture shows the first one.'))
parts.append(table(['Failure', 'What happens', 'Example in TinyLink', 'Defence'], [
    ['Stampede (dog-piling)', 'One hot entry expires, and many requests all miss together and all read the database.', 'A viral link at 5,000 reads a second expires. During a 20 millisecond refill about 100 requests miss together.', 'A lock per key so one request refills; random jitter on expiry; refill a little before expiry.'],
    ['Penetration (missing keys)', 'Requests for keys that do not exist always miss, so the cache never helps.', 'A bot tries random 7-character keys at 3,000 a second, and every one reaches the database.', 'Cache "not found" for 60 seconds; optionally a Bloom filter of valid keys (a small structure that can say "surely not present"); rate limits in Step 3.'],
    ['Avalanche', 'Many entries expire at the same moment, or a whole cache node dies, and the database takes the full load.', 'The cache is restarted, so the hit ratio drops from 95 percent to 0 and the database sees 12,000 a second.', 'Jitter on every TTL; several cache nodes so one loss costs a third; a warm-up before a restarted node takes traffic; load shedding at the app.'],
]))
parts.append(img('p2s2_04_stampede.png', 'Diagram 4: A hot key expires, with and without protection.', '<b>How to read Diagram 4:</b> First, in the red box a popular key has just expired, and 1,000 visitors miss the cache at the same time, so 1,000 identical reads hit the database. Second, in the green box a lock lets one request read the database and refill the cache, while the others wait a few milliseconds and then hit the fresh entry, so the database sees one read. Third, the bars below add two more defences: random jitter on every expiry time, and a tiny in-process cache on each app server for the hottest keys.'))
parts.append(p(f'{B("How the lock works.")} When a request misses, it tries to set a short-lived marker such as <b>lock:xK2p9Qa</b> with the rule "only if it does not exist" and a 5 second life. The request that succeeds reads the database and fills the cache. The others sleep a few milliseconds and look in the cache again. If the lock holder crashes, the lock disappears by itself after 5 seconds, so nothing waits for ever. This is a small case of a <b>distributed lock</b>, and its weaknesses are in the Master Outline note on distributed locks. For a cache refill it is good enough, because the worst outcome of a lock failure is one extra database read, not a wrong answer.'))
parts.append(table(['Defence', 'How it works', 'Cost', 'Use in TinyLink'], [
    ['Random jitter on TTL', 'TTL = 3,600 seconds plus or minus 10 percent.', 'None.', 'Always'],
    ['Lock per key (single flight)', 'One request refills, the others wait.', 'One extra cache call on a miss.', 'Always'],
    ['Early refresh', 'A request that finds an entry in its last 10 percent of life refills it in the background.', 'A bit more code.', 'For the top keys'],
    ['Negative caching', 'Store "not found" for 60 seconds.', 'A new link may show 404 for up to 60 seconds unless create writes the key, which it does.', 'Always'],
    ['Bloom filter', 'A compact set of every valid key; a key that is not in it is refused without touching the cache or database.', 'Memory, and rebuilding as links are added.', 'Only if bots become a problem'],
    ['Local in-process cache', 'The hottest 10,000 keys live in each app server for 5 seconds.', 'Up to 5 seconds of staleness; some memory.', 'For hot keys (next section)'],
]))

parts.append(h2('Hot keys'))
parts.append(p('The cache spreads keys over its nodes by the hash of the key, so a million keys spread evenly. But one key cannot be split: all reads of one viral link go to the same cache node. Suppose a celebrity shares one link and it receives 20,000 reads a second. A cache node handles about 100,000 reads a second in total, so this node would be one fifth busy with a single key, and everything else on the same node slows down. This is the <b>hot key</b> problem (the same idea as a hot partition when data is split by key).'))
parts.append(table(['Fix', 'How it works', 'Trade-off'], [
    ['A tiny local cache on every app server', 'Keep the hottest keys in the memory of each app server for a few seconds. 20,000 reads a second spread over 6 servers is about 3,300 each, answered with no network call.', 'Up to 5 seconds of stale answers. A deleted link may redirect for 5 more seconds.'],
    ['Copy the hot key under several names', 'Store the entry as link:xK2p9Qa#1, #2, #3 and read a random one, so the copies live on different nodes.', 'More code, and a delete must remove every copy.'],
    ['Let the edge network absorb it', 'Send a short Cache-Control max-age on the 302, so a CDN answers repeat clicks.', 'Clicks served by the edge are not counted unless the edge logs them.'],
]))
parts.append(p('TinyLink starts with the local cache, because it is the cheapest and it is only a few lines of code. The staleness is acceptable: a deleted link may redirect for at most 5 more seconds in the worst case. (That is the trade of every cache: a faster answer in exchange for an answer that may be a little old.)'))

parts.append(h2('Keeping the cache correct: invalidation'))
parts.append(p('There is a joke in computing that the two hard problems are naming things and cache invalidation. The problem is real: when the source data changes, every copy of it must change, or must be allowed to be wrong for a known, short time. TinyLink makes this easy because a link almost never changes after creation. Only three events touch an existing link.'))
parts.append(table(['Event', 'What the cache must do', 'How', 'Worst-case delay'], [
    ['Link is deleted by its owner', 'Forget the entry immediately.', 'The delete runs on the primary, then deletes link:{key} in the cache and, for safety, writes "not found" for 60 seconds.', 'Up to 5 seconds because of the local cache on app servers.'],
    ['Link reaches its expiry date', 'Stop redirecting at that moment.', 'The cache TTL is the smaller of 1 hour and the time left; the app also checks expires_at on every hit.', 'None: the check on each hit is exact.'],
    ['Link is blocked as spam (Step 3)', 'Stop redirecting at once.', 'The same path as a delete, plus a denied flag in the stored value.', 'Up to 5 seconds.'],
    ['The cache node is lost', 'Nothing is wrong, only slower.', 'The cache holds copies; the database is the truth.', 'No wrong answers, only misses.'],
]))
parts.append(p('The rule that makes this safe is simple: <b>the database is the truth, and the cache is a copy with an end date</b>. No path writes to the cache without writing to the database first, and every cache entry carries a TTL, so even a missed invalidation heals itself within an hour. If the cache delete fails after the database delete (for example the network drops), the entry survives until its TTL ends. For ordinary links this is acceptable. For a link blocked for abuse, the app also reads the denied flag, which is why the block path writes the flag and not only a delete.'))

parts.append(h2('Making the app tier ready: load balancing'))
parts.append(p('The 12,000 reads a second are shared by <b>stateless app servers</b> (that is, servers that keep nothing between requests, so any server can answer any request) behind a load balancer. Because the cache and the database hold all the state, adding a server is only a matter of starting one and adding it to the pool. With an illustrative 3,000 redirects a second on each server, 4 servers carry the peak, and TinyLink runs 6 so that one server can fail or be updated while the rest still carry the load. The load balancer sends traffic round robin (one server after another) and checks each server with a health probe, so a dead server leaves the pool within seconds.'))
parts.append(table(['Layer', 'Count', 'Why this many', 'What fails if one is lost'], [
    ['Load balancer', '2 (one active, one waiting)', 'The balancer is the entry point; it must not be a single point of failure.', 'The other takes over its address.'],
    ['App servers', '6', '4 carry the peak; 2 are spare capacity for failure and deploys.', 'The rest carry the load; the pool shrinks by one.'],
    ['Cache nodes', '3 of 16 GB', 'The hot set of 33 GB fits in 48 GB with room to spare.', 'A third of the keys miss until they refill. Avalanche defences apply.'],
    ['Read replicas', '2', 'Each takes 300 reads a second at 95 percent hit, far under its limit.', 'The other takes the load; the primary is the last resort.'],
    ['Primary', '1 (plus a standby, Step 5)', 'The only writer: 40 creates a second.', 'Creates stop until a replica is promoted.'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Where it belongs'], [
    ['A redirect answers from memory in about 1 millisecond for 95 percent of visits.', 'Links never expire on their own, and the cleanup of dead links does not exist yet.', 'Step 3'],
    ['The database sees 600 reads a second at the peak, not 12,000.', 'Bots can still create or probe links without limit.', 'Step 3'],
    ['Stampede, missing keys and a restarting cache each have a written defence.', 'Every click is not counted. A cache hit does no counting at all.', 'Step 4'],
    ['A viral link is spread over app servers by a local cache.', 'The 95 percent hit ratio is a guess, and no one has tested 12,000 reads a second.', 'Step 5'],
    ['A brand-new link works at once, in spite of replica lag.', 'One primary, one key service, one region: a data centre failure stops the service.', 'Step 5'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number', 'Meaning'], [
    ['Cache memory', '3 nodes of 16 GB (48 GB), for a 33 GB hot set', 'About 150 million entries at 200 bytes each.'],
    ['Cache load at the peak', '12,000 reads a second over 3 nodes, 4,000 each', 'About 4 percent of what one node can do. The cache nodes are for memory, not for speed.'],
    ['Database load at the peak', '600 reads a second over 2 replicas, 300 each', 'Far below the 2,000 to 5,000 limit, so a cold cache for a few minutes is survivable.'],
    ['Cold cache after a full restart', 'The database would see up to 12,000 reads a second until the cache refills', 'Needs the avalanche defence: bring nodes back one at a time and shed load if needed.'],
    ['Staleness we accept', 'Up to 5 seconds on a delete (local cache); up to 1 hour for non-critical data', 'A visible choice, not an accident.'],
]))
parts.append(p('All numbers are illustrative and follow the estimate of the problem note. The right way to prove them is a load test, which is Step 5. A cache hit ratio measured on real traffic replaces the planning number of 95 percent.'))

parts.append(h2('Check your understanding'))
parts.append(p('1. The hit ratio falls from 95 percent to 90 percent. How many reads a second reach the database at the peak, and by what factor did the database load grow? Why is a small change in the hit ratio a big change for the database?<br>2. A teammate wants to use a 301 redirect "because it is faster". Give two product features of TinyLink that this would break, and one case where 301 would be the right choice.<br>3. A new link returns 404 for the first second after creation in a test. Which two parts of the system are involved, and what exactly do you change?<br>4. Describe the stampede on one hot key in three sentences, and then say which of the six defences in the table you would add first and why.<br>5. The owner deletes a link, but a visitor is still redirected 3 seconds later. List every place that could still hold the old answer, and say which of them the design accepts.'))

parts.append(h2('Case Study 2 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The key', 'Base 62, three key methods, collisions, key service with blocks, scramble', 'Written'],
    ['2', 'The read path', 'Cache, read replicas, 301 against 302, hot keys, cache stampede', 'Written'],
    ['3', 'Time and abuse', 'Expiry, soft and hard delete, cleanup jobs, rate limiting, spam and malware checks', 'Planned'],
    ['4', 'Counting clicks', 'Write contention, asynchronous counting, analytics pipeline', 'Planned'],
    ['5', 'Ship and prove', 'Load test for 12,000 reads a second, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 2 Step 2</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
