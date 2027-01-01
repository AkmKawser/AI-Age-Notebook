"""Builds the HTML of Case Study 3, Step 6 (media and notifications).

Output: p3_step6.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_step6.html'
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
parts.append('<h1>Case Study 3, Step 6: Media and Notifications. Photos That Skip the Servers, and Pushes That Know When to Stay Quiet</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Step:")} 6 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.3.8', 'Object storage: photos are stored as whole files in buckets, not as rows in a database.'),
    ('High-Level Design', '2.2.2', 'CDNs and edge caching: photos are served from a point of presence near the reader, with an origin shield behind it.'),
    ('High-Level Design', '2.4.1', 'Multi-tier caching: phone, edge, shield and storage form four layers, and each one removes most of the load of the next.'),
    ('Fundamentals', '1.5b.2', 'Synchronous against asynchronous work: the upload returns at once and the resizing happens later, in the background.'),
    ('High-Level Design', '2.5.1', 'Task queues: one job per photo, and a separate queue for pushes so the two never block each other.'),
    ('High-Level Design', '2.5.3', 'Delivery guarantees: at least once, with a dedup key, so a retry never shows the same banner twice.'),
    ('High-Level Design', '2.5.4', 'Backpressure and load leveling: a 600,000-push burst is sent in waves instead of all at once.'),
    ('High-Level Design', '2.2.7', 'Rate limiting: upload limits per user, a daily push budget per user, and a send rate towards the push providers.'),
    ('Fundamentals', '1.5b.4', 'Push and WebSockets: a mobile push is the server talking first; we compare it with an open socket and choose the push.'),
    ('Cloud', '1.19.4', 'AWS storage: managed object storage with signed URLs and lifecycle rules, instead of running our own disks.'),
    ('High-Level Design', '2.1.4', 'Capacity math: 26 photos a second, 2.4 TB a day, 4 gigabits at peak from the edge.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('After Step 5 the feed is fast, ranked and stable, but a ChirpLine post is still <b>only text</b>. Real users post pictures, and a feed of text alone is not a product people stay in. Also, the reader still has to open the app to find out that a close friend posted. This step adds the two features that turn the text feed into the product people expect: <b>photos</b> and <b>push notifications</b>.'))
parts.append(p(f'{B("Key idea:")} both features are about <b>keeping heavy or noisy work away from the path that already works</b>. A photo is thousands of times bigger than a post, so its bytes must never travel through the servers that run the feed: the phone sends it straight to storage with a signed pass, and the edge serves it back. A push is cheap to send but easy to overdo, so it passes a decision step first and a daily budget, and it travels on its own queue, so a burst of pushes can never slow down fan-out.'))
parts.append(p('One limit on scope, stated early. <b>Video is not in this step.</b> A video needs transcoding into many bitrates and adaptive streaming, which is the home topic of Project 5. Here a post carries up to four photos. Likewise the full notification platform (templates, email, preferences, many channels) belongs to Case Study 14. This step uses only the small part of it that ChirpLine needs: two kinds of push.'))

parts.append(h2('What the feed must do now'))
parts.append(table(['No.', 'Requirement', 'Why it matters', 'Target (illustrative)'], [
    ['R1', 'Attach up to 4 photos of up to 10 MB each to a post', 'Photos are what most people post.', 'Upload of one photo ends in under 5 s on a good connection'],
    ['R2', 'A flood of uploads must not slow the feed or the API', 'Photo bytes are huge; the feed is the product.', 'API servers carry no photo bytes at all'],
    ['R3', 'Photos appear fast and never as broken images', 'A grey box or a broken icon looks like a bug.', 'A photo on screen within 500 ms at p95 once the post is visible'],
    ['R4', 'A post becomes visible only when its photos are ready', 'A follower must never see half a post.', 'Zero posts with missing photos'],
    ['R5', 'Tell a user when a close friend posts, or when their post gets likes and replies', 'It brings people back, and people ask for it.', 'Push arrives within 30 s at p99 for normal accounts'],
    ['R6', 'Never annoy: opt in, a daily cap, quiet hours, no celebrity storms', 'Too many pushes make people turn all of them off.', 'At most 5 pushes per user per day'],
    ['R7', 'Never lose a photo after the user has seen "posted"', 'Photos are memories.', 'Stored in 3 zones; about eleven nines of yearly durability'],
]))

parts.append(h2('History: from the photo album to the object store and the push'))
parts.append(p('Sharing photos online began with galleries and then with photo sites such as Flickr (2004), where small <b>thumbnails</b> led to larger views. Instagram (2010) put the camera, a square crop and a feed in one phone app, and photos became the main thing people posted. Storing so many files was a problem for ordinary databases, which are built for small rows. In 2006 Amazon launched <b>S3</b>, a service that stores a file as an <b>object</b> with a key, and the idea of <b>object storage</b> became standard. It also introduced <b>signed URLs</b>, a way to give someone temporary permission to read or write one object. Serving those files fast to the world is the job of the <b>content delivery network</b>, an idea that Akamai commercialised from 1998. On the notification side, Apple launched its push service with iPhone software 3.0 in 2009, and Google followed with its own push service for Android in 2010, later renamed and merged into Firebase Cloud Messaging (2016). All years and names here are from memory and are given as illustration, so check them before quoting.'))
parts.append(p(f'{B("Why is it called object storage?")} Older systems store <b>blocks</b> (raw pieces of a disk) or <b>files in folders</b>. Here each stored thing is a whole <b>object</b>: the bytes, a key to find them and a small label of facts about them. It matches the core concept because we never edit part of a photo: we store the whole thing once and read the whole thing back. {B("Why is it called a thumbnail?")} It is usually explained as a small picture about the size of a thumbnail, borrowed from designers who called their tiny rough sketches thumbnail sketches. It matches because the small version is a miniature that is easy to scan in a list. {B("Why is it called a push?")} In Step 1 the reader <b>pulled</b> the feed by asking for it. A push is the opposite: the server speaks first and the phone does not ask. {B("Software or hardware?")} Object storage is <b>software</b> (a service with an API) running on <b>hardware</b>: thousands of disks in racks, spread over several buildings, with each object kept in three places. A CDN is software on servers placed in many cities. The push providers are software at Apple and Google that keep one connection open to each phone. A real-life picture for the upload is the <b>loading dock</b> of a warehouse: the delivery truck does not drive through the shop, it is given a gate pass and goes straight to the dock. A real-life picture for the three photo sizes is a <b>photo lab</b> that prints each film frame as a wallet print, a normal print and a poster. A real-life picture for the push is a <b>doorbell</b>: you ring when someone is home and it matters, and you do not ring at three in the morning.'))
parts.append(photo('sbs_p3_7_dock.jpg', 'Real-life photo: the loading docks of a warehouse, with a long row of trucks backed up to the docks. Deliveries go straight to the dock and never through the shop, which is how photos go straight to storage and never through the API servers (photo by Robert Yarnall Richie, no known restrictions, via Wikimedia Commons).', 380))

parts.append(h2('The upload path'))
parts.append(img('p3s6_01_upload.png', 'Diagram 1: The phone gets a signed URL from the API, sends the photo straight to a private bucket, and workers prepare three sizes before the post goes out.', '<b>How to read Diagram 1:</b> First, step 1 is the only call that touches the API: the phone asks for an upload slot, the API writes a row in the media table with the status "uploading" and returns a signed URL. Second, steps 2 and 3: the phone sends the bytes straight to the private raw bucket, and the bucket announces "object created" on a queue. Third, steps 4 and 5: a worker takes the job, checks and cleans the file and writes three sizes into the public media bucket. Fourth, steps 6 and 7: the worker marks the row "ready", and only when every photo of the post is ready does the post go to the post store and the fan-out of Steps 1 to 3.'))
parts.append(table(['Option', 'How it works', 'Verdict'], [
    ['Through the API', 'The phone posts the file to the app server, which writes it to storage', 'Rejected. 63 MB a second at peak would tie up connections and memory on servers that should answer feed requests.'],
    ['Direct with a signed URL', 'The API hands out a short pass; the phone sends the file to storage itself', 'Chosen. The API stays small and the storage service takes the load.'],
    ['A separate upload service', 'A dedicated fleet of servers takes uploads and forwards them', 'Possible later; it only moves the same problem to new servers.'],
]))
parts.append(table(['Rule of the signed URL', 'Value', 'Why'], [
    ['Allowed action', 'Write one object, at one key (media id), once', 'The pass cannot be used to overwrite or list anything else.'],
    ['Lifetime', '10 minutes', 'Long enough to upload, too short to share around.'],
    ['Size limit', '1 byte to 10 MB, checked by the storage service', 'A big file is rejected at the dock, not after it arrived.'],
    ['Allowed types', 'JPEG, PNG, HEIC and WebP', 'Anything else is refused by the pass itself.'],
    ['Large files', 'Above 5 MB the phone uses a multipart upload, in 1 MB parts that can be retried one by one', 'A dropped connection costs one part, not the whole photo.'],
    ['Who may ask', 'A signed-in user, up to 20 slots per hour (rate limit)', 'A stolen account cannot fill our storage.'],
]))
parts.append(p(f'{B("Why does the phone resize first?")} A modern phone camera makes 4 to 12 MB photos. The app shrinks each one to at most 2048 pixels on the long side before it uploads, which gives about 0.8 MB. That is plenty for any screen and cuts the upload time and the storage by a factor of five. The raw bucket still keeps this version as the <b>original</b>, because every future size can be made from it.'))

parts.append(h2('What the workers do'))
parts.append(table(['Stage', 'What happens', 'Why'], [
    ['1. Check the file', 'The first bytes must match the declared type; the image must decode; the width and height must be under 12,000 pixels', 'A fake file or a "decompression bomb" (a tiny file that unpacks to billions of pixels) is rejected before it uses memory.'],
    ['2. Clean the file', 'Remove the metadata, including the GPS location, and fix the rotation', 'A photo taken at home must not tell strangers where the user lives. This is a privacy rule.'],
    ['3. Safety scan', 'Compare a hash of the picture to a list of known banned images', 'Catches the worst abuse cheaply, before anyone else can see it.'],
    ['4. Make three sizes', 'Thumbnail 150 px, feed 640 px (WebP), full 1080 px', 'Each place in the app asks for the smallest size that looks good.'],
    ['5. Make a placeholder', 'A tiny blur code of about 30 bytes, stored in the media row', 'The feed shows a soft blur of the right colours at once, so the layout does not jump when the photo arrives.'],
    ['6. Write and mark', 'Write the three files to the media bucket, then set the row to "ready"', 'The row changes last: "ready" always means "the files exist".'],
]))
parts.append(p('A <b>post is a small state machine</b>. It starts as a <b>draft</b> while photos upload. When the user taps Post, the request carries the media ids and an idempotency key (that is, a code chosen by the app so a repeated tap cannot create two posts). If every photo is "ready", the post is published at once and fan-out starts. If not, the post is saved as <b>pending media</b>, and the "ready" event of the last photo publishes it. If a photo is not ready after 15 minutes, the post is marked failed and the app offers a retry. In every case the fan-out of Steps 2 and 3 starts <b>only after the photos exist</b>, so no follower ever sees a post without its pictures.'))
parts.append(table(['Media row status', 'Meaning', 'What moves it on'], [
    ['uploading', 'A slot was given; the bytes have not arrived', 'The "object created" event; or after 1 hour it becomes expired and the raw object is removed by a lifecycle rule'],
    ['processing', 'A worker has the job', 'Success sets ready; a bad file sets failed with a reason; a crash returns the job to the queue'],
    ['ready', 'Three sizes exist and are public', 'Deletion of the post (Step 7)'],
    ['failed', 'The file was rejected', 'The app shows the reason and lets the user pick another photo'],
]))

parts.append(h2('Serving photos: sizes, layers and the edge'))
parts.append(img('p3s6_02_cdn.png', 'Diagram 2: Each photo has three sizes, and four layers of cache stand between the reader and the storage service.', '<b>How to read Diagram 2:</b> First, on the right, the three sizes of every photo and the place each one is used. Second, on the left, the path of one request: the phone cache first, then the CDN edge near the reader, then the origin shield, and only then object storage. Third, each red "miss" arrow means that layer did not have the file; the numbers say the edge answers 95 percent and the shield catches 80 percent of the rest, so storage sees about 1 request in 100. Fourth, the orange box is the reason this works: the files never change.'))
parts.append(table(['Layer', 'Where it is', 'Share of requests it answers', 'Note'], [
    ['Phone cache', 'On the phone, in memory and on disk', 'Not counted in the 10,500 a second', 'The same photo is never fetched twice by the same phone.'],
    ['CDN edge', 'A point of presence in the reader\'s city', '95 percent', 'Round trip about 30 ms; a 50 KB photo arrives in about 60 ms in total.'],
    ['Origin shield', 'One large cache in front of storage, shared by all edges', '80 percent of what the edges miss, which is 4 percent of all', 'Without it, each of hundreds of edges would ask storage for the same new photo once.'],
    ['Object storage', 'The media bucket in 3 zones', 'About 1 percent', '10,500 a second at peak becomes about 105 a second here.'],
]))
parts.append(p(f'{B("Why can the cache live for a year?")} Because a stored photo <b>never changes</b>. The file name holds the media id and the size, for example the id of the photo and "640". If a user edits a photo, the edit is a <b>new media id</b>, and the old file is left alone until the post is deleted. That is the simplest answer to cache invalidation (Step 5 showed a harder one): <b>never overwrite, only add</b>. The response header says "public, one year, immutable", and neither the browser nor the CDN ever has to ask again.'))
parts.append(table(['Choice', 'What we do', 'Why', 'What it costs'], [
    ['Format', 'WebP for the feed size; JPEG for the full size', 'WebP is about 30 percent smaller at the same look; JPEG is understood everywhere.', 'Workers make two codecs; older phones get JPEG.'],
    ['Lazy loading', 'Load a photo only when it is about to scroll into view', 'Of the 6 photos in a page of 20 posts, the average reader sees about 3.', 'A short blur before the photo; the placeholder hides it.'],
    ['Private accounts', 'Signed URLs valid for 1 hour instead of public ones', 'A private photo must not be reachable by guessing a URL.', 'These photos cache less well at the edge.'],
    ['Animated pictures', 'Only the first frame is kept in this version', 'Moving pictures are video, which is Project 5.', 'A GIF shows as still.'],
    ['Edge request count', 'Keep the 3 sizes; do not make a size for every screen', 'More sizes lower the hit rate and raise storage.', 'Some phones download a little more than they need.'],
]))

parts.append(h2('Push notifications'))
parts.append(img('p3s6_03_push.png', 'Diagram 3: An event passes a decision step and a daily budget, travels on its own queue, and is delivered by the push provider.', '<b>How to read Diagram 3:</b> First, on the left, two kinds of events: a new post by a close friend, and likes or replies on my own post. Second, the yellow box is the decision: the reader must have opted in, the author must not be a celebrity (unless the reader switched the bell on), the reader must be under the daily cap of 5 pushes, and it must not be quiet hours. Third, likes and replies first go through the orange batcher, which waits 5 minutes and sends one push such as "Dee and 11 others liked your post". Fourth, accepted pushes enter their own queue, senders look up the phones of the user in the device token table and hand the message to Apple or Google, which deliver it to the phone.'))
parts.append(table(['Rule', 'What it says', 'Why'], [
    ['Opt in', 'A reader gets "close friend posts" pushes only for accounts they marked, or the top 5 by affinity from Step 5 if they chose "suggested"', 'People forgive a push they asked for and uninstall because of one they did not.'],
    ['No celebrity storms', 'An author with over 10,000 followers is never pushed to all followers; only readers who switched the bell on get it', 'Without this, one post of a 20 million follower account is 20 million pushes.'],
    ['Daily cap', 'At most 5 pushes per user per day, counted in a small cache with a 24 hour expiry', 'Turns an unbounded flow into a bounded one: at most 50 million a day.'],
    ['Quiet hours', 'No push between 22:00 and 07:00 local time; the push is dropped, not delayed', 'A morning banner about last night is not worth the noise.'],
    ['Batching', 'Likes and replies on one post are folded into one push per 5 minutes', 'A popular post would otherwise buzz the phone every few seconds.'],
    ['Own queue', 'Pushes never share a queue with fan-out', 'A burst of pushes can not slow timelines, and a slow provider can not block posts.'],
]))
parts.append(table(['Piece', 'Design', 'Number (illustrative)'], [
    ['Device token table', 'One row per phone: user id, token, platform, last seen. Looked up by user id and cached.', '10 million users times 1.5 phones times 200 bytes, about 3 GB'],
    ['Dedup key', 'A code made from the user id and the event id, kept for 24 hours', 'A retry that already succeeded is dropped silently'],
    ['Retry', 'Three tries with growing waits (1 s, 5 s, 25 s) and random jitter, then drop', 'Within 1 hour in all'],
    ['Bad tokens', 'If the provider says "this token is gone", the row is deleted at once', 'Keeps the table clean and saves send attempts'],
    ['Senders', 'Servers that keep long-lived HTTP/2 connections open to the providers', 'About 0.3 ms of CPU per push'],
    ['Metrics', 'Sent, delivered, opened and turned off, per kind of push', 'The measure that matters is how many users switch pushes off'],
]))
parts.append(p(f'{B("Why at least once and not exactly once?")} We cannot know whether a push whose reply was lost reached the phone. Sending again risks a duplicate; not sending risks a lost banner. For a banner, a rare duplicate is harmless, and the dedup key makes it rarer still. This is <b>at-least-once delivery with a dedup key</b>, which is what Step 2 chose for fan-out. A lost push is also acceptable, because the post is in the feed anyway: the push is only a nudge, never the only copy of the news.'))
parts.append(p(f'{B("Why not keep a socket open to every phone?")} Ten million open connections cost server memory all day for a nudge that is needed a few times a day, and a phone that is asleep or in a pocket cannot keep a socket open. The push provider already keeps one connection per phone for every app on it, so we borrow it. <b>Live sockets are the right tool for chat (Case Study 4) and the wrong tool here.</b>'))

parts.append(h2('The numbers'))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Photos per second', '58 posts a second times 30 percent with photos times 1.5 photos each', 'About 26 a second on average; 78 at peak (3 times)'],
    ['Upload traffic', '26 photos times 0.8 MB; 78 times 0.8 MB', '21 MB a second on average, 63 MB at peak (about 0.5 gigabit); all of it goes to storage, none through the API'],
    ['Stored per photo', 'Original 0.8 MB plus 3 sizes (8 + 50 + 200 KB)', 'About 1.06 MB'],
    ['Stored per day', '26 times 86,400 is 2.25 million photos times 1.06 MB', 'About 2.4 TB a day, about 870 TB in a year'],
    ['Worker CPU', '78 photos a second times about 150 ms each', 'About 12 CPU-seconds a second at peak; 6 servers of 4 vCPU (24 vCPU) give 2 times margin, and the fleet grows with queue depth up to 16'],
    ['Image requests', '3,500 opens a second times about 3 photos', '10,500 a second at peak; 3,600 on average'],
    ['Edge traffic', '1,200 opens times 150 KB; 3,500 opens times 150 KB', '180 MB a second on average (1.4 gigabit); 525 MB a second at peak (4.2 gigabit)'],
    ['Edge traffic per month', '104 million opens a day times 150 KB times 30', 'About 470 TB a month'],
    ['Requests reaching storage', '1 percent of 10,500', 'About 105 a second at peak'],
    ['Pushes', '10 million users times at most 5 a day', 'At most 50 million a day, about 580 a second; about 3,000 a second at peak'],
    ['Celebrity burst', '20 million followers times 3 percent with the bell on, sent at 20,000 a second', '600,000 pushes in about 30 seconds'],
    ['Sender CPU', '20,000 pushes a second times about 0.3 ms', 'About 6 CPU-seconds a second; 4 servers of 4 vCPU are enough'],
]))
parts.append(table(['Service level (illustrative)', 'Target', 'How we measure'], [
    ['Upload ends to photo "ready"', 'Under 5 s at p99', 'Time between "object created" and the row turning ready'],
    ['Photo visible on screen', 'Under 500 ms at p95 from the moment the post is on screen', 'Reported by the app for a sample of loads'],
    ['Edge hit rate', 'Above 95 percent', 'CDN logs'],
    ['Push delivered', 'Under 30 s at p99 for normal accounts', 'From the post to the sender hand-off'],
    ['Push opt-out rate', 'Below 2 percent a month', 'Settings changes, the guard on the whole feature'],
    ['Open latency of the feed', 'Unchanged: 143 ms of the 300 ms budget of Step 5', 'Photos load after the open, so they do not add to it'],
]))
parts.append(p('Two lessons come out of these tables. First, the bytes are huge and the requests are many, and <b>the layers of cache decide the bill</b>: with a 95 percent edge hit rate and a shield, storage sees 105 requests a second, and without them it would see 10,500. Second, push volume is <b>bounded by design</b>, not by hope: the daily cap turns "how many pushes will our events cause?" (a number nobody can predict) into "at most 5 per user" (a number we choose).'))

parts.append(h2('Edge cases the media and push paths must handle'))
parts.append(table(['Case', 'What goes wrong', 'Answer'], [
    ['The phone loses the connection mid-upload', 'Half a photo is in the bucket', 'Multipart upload: only the missing parts are sent again; an unfinished upload is removed after 24 hours by a lifecycle rule.'],
    ['The user taps Post twice', 'Two posts', 'The idempotency key makes the second request return the first post.'],
    ['The same photo is uploaded twice', 'Two copies in storage', 'Acceptable. De-duplication by content hash saves space but complicates deletion, so it is left out.'],
    ['A worker crashes in the middle of a job', 'The photo is stuck in processing', 'The queue hands the job to another worker after a timeout; the job is safe to repeat because it writes the same keys.'],
    ['The queue backs up during a viral event', 'Photos are ready late', 'Autoscale workers by queue depth; the post waits as "pending media" and the app shows a spinner.'],
    ['A user uploads a huge or broken image', 'A worker runs out of memory', 'Size and pixel limits before decoding; the worker runs with a memory cap.'],
    ['An edge location has an outage', 'Photos fail to load in one region', 'The CDN reroutes to another edge; the phone retries once and then shows the blur placeholder.'],
    ['A push provider is slow or down', 'Senders pile up', 'Timeouts and a circuit breaker; pushes wait in their own queue and are dropped after 1 hour.'],
    ['A user has two phones', 'Two banners for one event', 'Both phones get the push on purpose, and each has its own token row; the cap counts events, not phones.'],
    ['An author deletes a post after the push', 'The banner points to nothing', 'The app opens the post, finds it gone and shows "this post is no longer available".'],
]))

parts.append(h2('What media and notifications do not fix'))
parts.append(table(['Problem', 'Why it remains', 'Where it is handled'], [
    ['Deleting a post must remove its photos and purge the edge', 'Only the add path was built here.', 'Step 7'],
    ['Fan-out lag, retries and idempotence across the whole system', 'Named earlier, only a few retries are solved so far.', 'Step 7'],
    ['Blocks and mutes must also silence pushes and hide photos', 'The rules exist for posts, not yet for pushes.', 'Step 7'],
    ['Video and live streaming', 'A different pipeline (transcoding, adaptive bitrate).', 'Project 5'],
    ['Email, templates, user preferences and many channels', 'A full notification platform is its own project.', 'Case Study 14'],
    ['Proof under a skewed load', 'The numbers are estimates.', 'Step 8: the load test'],
]))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Item', 'State after Step 6', 'Where it is handled'], [
    ['Photos in posts', 'Fixed: direct upload, workers, three sizes, state machine for a post.', 'Step 6'],
    ['Fast photos worldwide', 'Fixed: immutable files, CDN edge, origin shield, placeholders.', 'Step 6'],
    ['Push for close friends and likes', 'Fixed: decision, daily cap, batching, own queue, retries.', 'Step 6'],
    ['Deletes, blocks, lag, retries', 'Named, not solved.', 'Step 7'],
    ['Load proof, deployment, final review', 'Not done.', 'Step 8'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Image workers', '6 servers of 4 vCPU, growing with the queue', 'About 850 dollars a month.'],
    ['Object storage (year 1 average)', 'Rises from 0 to 870 TB; originals move to a cheaper tier after 30 days', 'About 7,000 dollars a month on average, about 13,600 at the end of year 1.'],
    ['CDN delivery', 'About 470 TB a month at about 2 cents a gigabyte', 'About 9,400 dollars a month.'],
    ['Safety scan and tools', 'Hash matching, malware scan, dashboards', 'About 600 dollars a month.'],
    ['Push senders, queue and token cache', '4 senders, 1 queue, 2 cache nodes', 'About 850 dollars a month; the push providers do not charge.'],
    ['Monthly cost at 10 million active users', 'Roughly 57,000 dollars', 'Step 5 (38,000) plus about 18,700 for photos and pushes.'],
    ['Limit that no tuning removes', 'Photos grow without end', 'Storage is the line that always rises; lifecycle rules and cheaper tiers slow it, only deletion stops it.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. Why does the phone send the photo to storage and not to the API? Give two reasons that use numbers from this step.<br>2. A user edits a photo caption. Why is it a problem if we also let them swap the photo under the same media id? Say what the CDN would do.<br>3. A celebrity with 20 million followers posts. How many pushes go out, how fast, and what stops the other 19.4 million from getting one?<br>4. The push provider is down for 3 hours. What happens to the pushes in the queue, and why is that the right choice?'))

parts.append(h2('Case Study 3 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge, tail latency, the wall', 'Written'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Written'],
    ['3', 'The celebrity problem', 'Hybrid feed, follower threshold, merge at read time', 'Written'],
    ['4', 'The follow graph', 'Edge storage in both directions, sharding posts and edges, hot users', 'Written'],
    ['5', 'Ranking and pages', 'Chronological against ranked, scores, cursor pagination', 'Written'],
    ['6', 'Media and notifications', 'Upload path, object storage, CDN, thumbnails, push notifications', 'Written'],
    ['7', 'When it fails', 'Fan-out lag, retries, idempotence, deletes and unfollows, backpressure', 'Planned'],
    ['8', 'Ship and prove', 'Skewed load test, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Step 6</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
