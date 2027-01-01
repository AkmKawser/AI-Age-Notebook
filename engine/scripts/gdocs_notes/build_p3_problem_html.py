"""Builds the HTML of the Case Study 2 problem note (TinyLink, a URL shortener and paste service).

Output: p3_problem.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_problem.html'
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
parts.append('<h1>Case Study 3, Problem Note: ChirpLine. A Social Feed</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Note:")} Problem note, before Step 1 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this note uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Fundamentals or High-Level Design). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.1.3', 'Requirements engineering: what ChirpLine must do, and how well, before any design.'),
    ('Fundamentals', '1.6', 'System requirements and SLA thinking: turning "a fast feed" into numbers.'),
    ('Fundamentals', '1.5.3', 'REST API: the calls of ChirpLine, and why the feed call uses a cursor and not a page number.'),
    ('High-Level Design', '2.3.1', 'Choosing a database: why the first choice is two plain tables, and what would change it.'),
    ('High-Level Design', '2.3.5', 'Partitioning and hot keys: previewed here, because a celebrity is a hot key.'),
    ('High-Level Design', '2.8.4', 'The news feed case study (Twitter, Instagram): the whole problem, and its home project is this one.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('FoodTown, Case Study 1, taught the basics of growth: caches, replicas, queues and load balancers. TinyLink, Case Study 2, showed a read machine, where one write feeds about a hundred reads of a tiny record. Case Study 3 is a different kind of problem. The data is small too (a post is a few hundred bytes), but <b>one write has to reach many people</b>. When a user publishes a post, every follower should see it in their feed within seconds. A feed with 200 followers per user is a design problem. A feed where one user has 20 million followers is a famous design problem, and it is the reason this project exists.'))
parts.append(p(f'{B("Key idea:")} the series teaches a topic in full once, in its home project, and every other project shows only the difference. So this project does not explain caches, replicas or queues again. It links to FoodTown and TinyLink and writes only what is new for a feed: <b>fan-out on read</b>, <b>fan-out on write</b>, the <b>celebrity problem</b>, the <b>timeline cache</b>, ranking, and a load test that uses skewed users. (That is, if you already read the first two projects, this one adds exactly the ideas that a social product needs.)'))

parts.append(h2('History: why feeds exist'))
parts.append(p('Before feeds, a social site was a set of pages. You visited a friend\'s profile to see what they wrote, and nothing told you that something was new. In September 2006 Facebook launched the <b>News Feed</b>, a single page that showed what your friends had just done. Many users protested loudly at first, and then used it every day. Twitter had a similar <b>home timeline</b> from its start in 2006. The idea itself is older: news wire services and the RSS format (around 1999) already pushed a stream of new items to people who subscribed. The technical story is the next chapter. A few years later the engineers of Twitter described a famous trade-off: build every follower\'s timeline when a post is written, but treat accounts with millions of followers as a special case. That idea, now called a <b>hybrid</b> feed, is the core of this project. The dates are from memory and presented as illustrative.'))
parts.append(p(f'{B("Why is it called a feed?")} The word comes from the news wire: a "feed" is a stream of items that is fed to you, so that you do not go and fetch each one. The name matches the core concept: the system works to bring new items to a reader. {B("Why is it called fan-out?")} In electronics, <i>fan-out</i> is the number of inputs that one output drives. In a feed, one post (one output) drives the timelines of all its followers (many inputs). {B("Software or hardware?")} ChirpLine is <b>software</b>: services, tables and caches. It runs on <b>hardware</b>, ordinary servers, memory and disks. A real-life picture is a newspaper route. Each morning a delivery boy takes the day\'s paper to every subscriber\'s door (that is <i>push</i>, work done at write time). A reader who has no delivery walks to the newsstand and picks it up (that is <i>pull</i>, work done at read time). A good newspaper uses both, which is exactly the hybrid design.'))
parts.append(photo('sbs_p3_1_newspaper_boys.jpg', 'Real-life photo: newspaper delivery boys with bicycles, Galveston, Texas, 1943. A delivery route is push: one paper is carried to many doors. A newsstand is pull: the reader comes to the paper. ChirpLine must choose between the two for every user (photo by John Vachon, public domain, via Wikimedia Commons).', 380))

parts.append(h2('The requirements'))
parts.append(p('A design starts with questions, and the answers are written down as <b>requirements</b> (that is, a list of what the system must do, and how well). We split them in two. <b>Functional</b> requirements are the features. <b>Non-functional</b> requirements are the qualities: speed, freshness, size. A requirement is useful only if it can be tested, so each quality gets a number.'))
parts.append(table(['Kind', 'Requirement', 'In plain words'], [
    ['Functional', 'Publish a post (text, with optional photo or video).', 'A user writes something and shares it.'],
    ['Functional', 'Follow and unfollow another user.', 'The set of people whose posts I want to see.'],
    ['Functional', 'Open the home feed: the newest posts of everyone I follow.', 'The main screen of the product.'],
    ['Functional', 'Scroll back through older posts without repeats.', 'Page after page, in a stable order.'],
    ['Functional', 'Delete a post, and see my own profile timeline.', 'A deleted post must leave all feeds.'],
    ['Non-functional', 'The feed opens in under 300 ms for 99 percent of requests.', 'Speed: the feed is the first thing a user sees.'],
    ['Non-functional', 'A new post appears in followers\' feeds within 10 seconds for 99 percent of cases.', 'Freshness: a few seconds late is fine, minutes late is not.'],
    ['Non-functional', 'Availability of 99.9 percent for reading the feed.', 'About 43 minutes of downtime a month is allowed.'],
    ['Non-functional', 'Never lose a published post.', 'Durability: a post stays until its author deletes it.'],
    ['Out of scope here', 'Comments, likes, direct messages, search, ads.', 'Chat is Case Study 4 and search is a later project.'],
]))
parts.append(p('Notice the two promises that fight each other. A fast feed wants the work done <i>before</i> the reader arrives. A fresh feed wants the work done <i>after</i> the post is written. The whole project is the search for the right place to do the work.'))

parts.append(h2('The numbers'))
parts.append(p('Before choosing any technology we estimate the load. This is called a <b>back-of-the-envelope</b> estimate, because it is rough arithmetic that fits on the back of an envelope. The goal is not an exact number. The goal is to know the <i>size of the problem</i>: tens, thousands or millions. All figures are illustrative.'))
parts.append(img('p3_02_numbers.png', 'Diagram 1: The estimate chain, from users to the celebrity case.', '<b>How to read Diagram 1:</b> First, the top row is traffic. Ten million daily users who each post half a time a day make about 58 posts a second. The same users open the feed ten times a day, which is about 1,200 opens a second, or 3,500 at the daily peak. Second, the bottom row is the fan-out. With 200 followers on average, 58 posts a second become about 11,600 feed inserts a second, which is easy. Third, the two red boxes show the trap: one celebrity with 20 million followers turns a single post into 20 million inserts.'))
parts.append(table(['Question', 'Working', 'Answer'], [
    ['Posts per second', '10 million users times 0.5 posts a day, divided by 86,400 seconds', 'About 58 a second'],
    ['Feed opens per second', '10 million users times 10 opens a day, divided by 86,400', 'About 1,200 a second'],
    ['Peak feed opens', 'Peak is about 3 times the average', 'About 3,500 a second'],
    ['Pull cost (read at open time)', 'Each open reads the latest posts of about 200 followed authors: 3,500 times 200', 'About 700,000 author lookups a second at peak'],
    ['Push cost (write at post time)', '58 posts a second times 200 followers', 'About 11,600 feed inserts a second'],
    ['Celebrity push cost', '1 post times 20 million followers', '20 million inserts for one post'],
    ['Post storage', '5 million posts a day times 1 KB (text and ids, media is separate): 5 GB a day, 1.8 TB a year', 'About 9 TB in five years'],
    ['Timeline cache', '800 post ids of 8 bytes each is 6.4 KB per user, times 10 million active users', 'About 64 GB'],
    ['Follow graph', '100 million users times 200 follows is 20 billion edges, 16 bytes each, stored in both directions', 'About 640 GB'],
]))
parts.append(p('Four decisions already fall out of this table. <b>Pull alone</b> costs 700,000 lookups a second at peak, which is too much for a database. <b>Push alone</b> costs only 11,600 inserts a second on average, but 20 million for one celebrity post. <b>Storage</b> is small enough for a few database shards. The <b>timeline cache</b> is 64 GB, which fits in memory on a small cluster. The two numbers to hold on to for the load test in Step 8 are 3,500 feed opens a second and the 20 million inserts of one big post.'))

parts.append(h2('The API'))
parts.append(p('ChirpLine is a web service with a <b>REST API</b> (that is, a set of web addresses and verbs that a program can call). The feed call is the unusual one: it uses a <b>cursor</b> (a marker that says "continue after this post") and not a page number, because new posts keep arriving and a page number would shift under the reader\'s finger. Cursors are the subject of Step 5.'))
parts.append(table(['Call', 'What it does', 'Success answer', 'Typical errors'], [
    ['POST /posts  { "text": "...", "mediaIds": [] }', 'Publishes a post.', '201 Created, with the post id.', '400 empty or too long, 401 not signed in, 429 too many requests'],
    ['GET /feed?limit=20&cursor=...', 'Returns the home feed, newest first.', '200 OK with posts and a next cursor.', '401 not signed in, 400 bad cursor'],
    ['PUT /follows/{userId}  and  DELETE /follows/{userId}', 'Follows or unfollows a user.', '204 No Content.', '404 unknown user, 409 cannot follow yourself'],
    ['GET /users/{id}/posts', 'Returns one user\'s own timeline.', '200 OK with posts.', '404 unknown user'],
    ['DELETE /posts/{id}', 'Deletes a post (author only).', '204 No Content.', '403 not the author, 404 unknown post'],
]))

parts.append(h2('The first design'))
parts.append(p('The simplest working ChirpLine has one server and two tables, exactly like FoodTown Step 1. This is on purpose: we start simple and let the numbers force every change.'))
parts.append(img('p3_01_flow.png', 'Diagram 2: The two paths of ChirpLine, publish and open the feed.', '<b>How to read Diagram 2:</b> First, the blue path is <b>publish</b>: the author sends a post, the feed service stores it in the posts table. Second, the green path is <b>open the feed</b>: the follower asks, the service gathers the newest posts of everyone that the follower follows, and returns them. Third, the yellow bar is the key fact: one post may have to reach millions of readers, so where the work happens is the whole design.'))
parts.append(table(['Table', 'Columns', 'Meaning'], [
    ['posts', 'post_id (primary key), author_id, text, media_id, created_at', 'One row per post. An index on (author_id, created_at) finds the newest posts of one author quickly.'],
    ['follows', 'follower_id, followee_id, created_at (primary key on the pair)', 'One row per follow edge. An index on followee_id answers "who follows this person?".'],
    ['users', 'user_id, name, follower_count', 'The basic profile. The follower count will matter in Step 3.'],
]))
parts.append(p(f'{B("The first feed query.")} To open the feed, the server runs one query: take all rows of <i>posts</i> whose author is in the list of people I follow, sort them by time, and return the newest 20. This is a join of two tables with a sort. It works perfectly for a test with ten users. {B("Why two plain tables first?")} Posts are looked up by author and time, follows are looked up by person, and nothing needs more than a relational database. The point of the first design is to see <i>why</i> it must change: with 200 follows per user, each feed open touches 200 authors, and the database does that work again for every one of the 3,500 opens a second. Step 1 measures this, Step 2 moves the work.'))

parts.append(h2('What the first design does not solve'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Step'], [
    ['The feed query gets slower with every follow', 'The database gathers and sorts posts of 200 authors at read time.', 'First measure it (pull model), then see what a cache can and cannot do.', 'Step 1'],
    ['Reads are too heavy for a database', '3,500 opens a second times 200 authors is 700,000 lookups.', 'Prepare each feed when the post is written (push model, timeline cache).', 'Step 2'],
    ['One celebrity post floods the system', '20 million followers means 20 million inserts for one post.', 'Hybrid: push for normal users, pull for celebrities.', 'Step 3'],
    ['The follow graph and posts outgrow one server', '640 GB of edges and 9 TB of posts, with hot users.', 'Sharding, two-way edges, hot user handling.', 'Step 4'],
    ['The feed is not in a useful order, and pages repeat', 'Newest-first is not always best, and page numbers shift.', 'Ranking, scores and cursor pagination.', 'Step 5'],
    ['Photos and video make posts huge', 'A post may carry megabytes of media.', 'Object storage, CDN, thumbnails, notifications.', 'Step 6'],
    ['A busy queue delays posts, and deleted posts linger', 'Fan-out is asynchronous, so it can lag or repeat.', 'Lag metrics, idempotent workers, delete and unfollow rules.', 'Step 7'],
    ['We cannot say whether it holds 3,500 opens a second with a celebrity', 'Nobody has measured it with realistic, skewed users.', 'A skewed load test, a pipeline and a cost check.', 'Step 8'],
]))

parts.append(h2('The roadmap of Case Study 3'))
parts.append(img('p3_03_roadmap.png', 'Diagram 3: The eight steps of Case Study 3.', '<b>How to read Diagram 3:</b> First, each box is one step and carries one new question. Second, the arrows show the order: the pull model comes first because it is the simplest and shows exactly why the next models exist. Third, the two bars at the bottom repeat the rule of the series: what FoodTown and TinyLink already taught is only linked, and what is new here is written in full.'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'This note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge of many authors, why it hits a wall', 'Planned'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Planned'],
    ['3', 'The celebrity problem', 'Hybrid feed, follower threshold, merge at read time', 'Planned'],
    ['4', 'The follow graph', 'Edge storage in both directions, sharding posts and edges, hot users', 'Planned'],
    ['5', 'Ranking and pages', 'Chronological against ranked, scores, cursor pagination', 'Planned'],
    ['6', 'Media and notifications', 'Upload path, object storage, CDN, thumbnails, push notifications', 'Planned'],
    ['7', 'When it fails', 'Fan-out lag, retries, idempotence, deletes and unfollows, backpressure', 'Planned'],
    ['8', 'Ship and prove', 'Skewed load test, deployment, cost, final review and lane sheet', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. ChirpLine has 50 million daily users, 400 followers on average, and 1 post per user per day. Repeat the estimate: posts a second, feed inserts a second under push, and the largest single fan-out if the top account has 100 million followers.<br>2. Why is a page number a bad way to continue a feed, and what does a cursor do better?<br>3. The newspaper route is push and the newsstand is pull. Name one kind of reader and author for whom each is the better choice.<br>4. A friend says "just cache the finished feed of every user". Using only the numbers in this note, argue for and against it. What does it cost to keep those feeds correct when someone deletes a post?'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Problem Note</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
