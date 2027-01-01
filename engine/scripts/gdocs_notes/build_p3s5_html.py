"""Builds the HTML of Case Study 3, Step 5 (ranking and pages).

Output: p3_step5.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_step5.html'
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
parts.append('<h1>Case Study 3, Step 5: Ranking and Pages. Best First, and a Cursor That Never Loses Its Place</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Step:")} 5 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.3.6', 'Distributed pagination: why a page number breaks on a moving list, and how a snapshot plus a cursor walks it safely.'),
    ('High-Level Design', '2.4.2', 'Cache patterns: the snapshot, the affinity table and the post statistics are all cached, each with its own rule.'),
    ('High-Level Design', '2.4.4', 'Cache invalidation: we choose a short expiry for statistics and no invalidation at all for a snapshot, on purpose.'),
    ('High-Level Design', '2.1.3', 'Latency and tail latency: the ranker gets a budget of 10 ms and a hard timeout of 60 ms.'),
    ('High-Level Design', '2.1.4', 'Capacity math: 1.2 million scores a second at peak, 12 GB of affinity, 7 GB of snapshots.'),
    ('High-Level Design', '2.1.7', 'Consistency models: a snapshot is a deliberately old view, but a reader always sees their own new post.'),
    ('High-Level Design', '2.3.10', 'Probabilistic structures: a Bloom filter remembers which posts a reader has already seen, in about 1 KB.'),
    ('Reliability and Operations', '1.14.6', 'Feature flags and experiments: the ranker is turned on for a share of users and measured before everyone gets it.'),
    ('Reliability and Operations', '2.7.1', 'Metrics: what we watch to know that ranked is better, and what guards the latency.'),
    ('Reliability and Operations', '2.6.2', 'Timeouts: if the ranker is slow, the feed falls back to newest first for that open.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('After Step 4 the feed is fast, it survives celebrities, and the follow graph can grow. But two plain facts are still true. First, <b>the feed is ordered only by time</b>. A reader who follows 400 accounts sees the post of a distant account five minutes ago above the post of a close friend three hours ago. Second, we only ever described <b>the first page</b>. Nobody has said what happens when the reader scrolls and asks for the second page while new posts keep arriving. This step answers both: how to order the feed by interest, and how to hand it out page by page without repeats or gaps.'))
parts.append(p(f'{B("Key idea:")} ranking is a <b>funnel</b>. A cheap stage picks a few hundred candidates, a costlier stage scores only those, and the best 200 are frozen into a <b>snapshot</b>. The reader then walks the snapshot with a <b>cursor</b> (that is, a small token that says "you were here"). Freezing the list is what makes the pages stable, and keeping the scoring formula simple is what keeps it fast.'))

parts.append(h2('What the feed must do now'))
parts.append(table(['No.', 'Requirement', 'Why it matters', 'Target (illustrative)'], [
    ['R1', 'Show 20 posts on open, best first', 'The first screen decides if the reader stays.', 'Open under 300 ms at p99, as before'],
    ['R2', 'Give the next page without repeats or gaps', 'A repeated post looks like a bug; a missing post breaks trust.', 'Zero repeats inside one scroll session'],
    ['R3', 'Order by interest, not only by time', 'Close friends should come before distant accounts.', 'Measured by a test, see below'],
    ['R4', 'Never lose the reader\'s place when new posts arrive', 'New posts must not shuffle the list under the reader.', 'The list is stable for 10 minutes'],
    ['R5', 'Let the reader choose newest first', 'Some people want the plain timeline, and it is the safe fallback.', 'A switch in the app'],
    ['R6', 'Turn ranking off in seconds if it misbehaves', 'A bad formula must never take the feed down.', 'A flag, plus an automatic fallback'],
]))
parts.append(p('Notice that R3 is a taste question and R2 and R4 are engineering questions. They are connected: the moment the order depends on a score that changes, the old trick of "skip 20 rows" stops being safe. That connection is the heart of this step.'))

parts.append(h2('History: from a plain list to a ranked feed'))
parts.append(p('The word <b>feed</b> comes from the idea of feeding a stream of items to a reader. Early social sites showed a plain reverse-chronological list, newest first. As the number of friends and posts grew, the plain list buried the interesting items. In 2006 Facebook launched its News Feed, and around 2010 its engineers publicly described a simple scoring idea widely known as <b>EdgeRank</b>: each item is scored by the closeness of the reader to the author (<b>affinity</b>), the kind of item (<b>weight</b>) and its age (<b>time decay</b>). In 2016 Twitter and Instagram are both widely reported to have moved their main timelines from newest-first to ranked, and both kept a way to see the plain list. The same period saw the rise of <b>cursor-based paging</b> in public web interfaces, replacing page numbers, because feeds change while people read them. The database <b>cursor</b> itself is much older: it came with SQL in the 1970s and 1980s and is part of the SQL standard from 1986. All years and names here are from memory and are given as illustration, so check them before quoting.'))
parts.append(p(f'{B("Why is it called ranking?")} The word <b>rank</b> comes from an old French word for a row or a line of people. To rank is to put things in a line, best first. The name matches the core concept exactly: we take a pile of candidate posts and put them in a line. {B("Why is it called a cursor?")} <b>Cursor</b> is a Latin word for a runner. It was used for the small sliding part of a slide rule that marks a place, and later for the blinking mark on a screen and the position marker in a database result. It matches here because our token is a marker that runs along the list and remembers where the reader stopped. {B("Software or hardware?")} Ranking is <b>software</b>: a service, a formula and two lookup tables. It runs on <b>hardware</b>: a small group of ordinary CPU servers and some cache memory (no special chips are needed for a formula this simple). A real-life picture for ranking is the editor of a newspaper who has 300 stories and chooses what goes on the front page. A real-life picture for the cursor is the bookmark in a book: the book does not change while you read, and the bookmark tells you where to continue.'))
parts.append(photo('sbs_p3_6_bookmark.jpg', 'Real-life photo: a ribbon bookmark and a paper bookmark in two books. The book stays the same and the bookmark remembers the place, which is exactly the job of the cursor (photo by PJeganathan, CC BY-SA 3.0, via Wikimedia Commons).', 260))

parts.append(h2('Chronological or ranked?'))
parts.append(table(['Property', 'Newest first', 'Ranked', 'Our choice'], [
    ['Simple to explain', 'Yes: "newest at the top"', 'Harder: "what we think you want"', 'Offer both'],
    ['Cost per open', 'One read of the timeline', 'Candidate read plus scoring', 'Ranked costs about 10 ms more'],
    ['Stable between page loads', 'Yes, by nature', 'Only if the list is frozen', 'Freeze it in a snapshot'],
    ['Buries close friends', 'Yes, when you follow many accounts', 'No', 'Ranked default'],
    ['Good when the reader checks often', 'Yes', 'Less clear', 'Latest switch is kept'],
    ['Risk if it goes wrong', 'Low', 'A bad formula hides good posts', 'Flag, experiment and fallback'],
]))
parts.append(p('The answer is not to pick a winner. <b>Ranked is the default, newest first is always one tap away, and newest first is also the fallback when anything about ranking fails</b>. This costs almost nothing extra, because the newest-first path is the one we already built in Steps 2 to 4.'))

parts.append(h2('The funnel'))
parts.append(img('p3s5_01_funnel.png', 'Diagram 1: Candidates are gathered cheaply, scored by the ranker, and the best 200 are frozen in a snapshot.', '<b>How to read Diagram 1:</b> First, on the left, the timeline cache from Step 2 gives the newest 300 post ids and the celebrity store from Step 3 gives the newest 3 posts of each celebrity the reader follows. Second, the yellow box merges them into about 350 candidates with no repeats. Third, the ranker (blue) scores each candidate, using two orange lookups: the affinity of this reader to each author, and the statistics of each post. Fourth, the best 200 ids are kept in a snapshot (green), and the first 20 of them are the page the reader sees.'))
parts.append(table(['Stage', 'What it does', 'Size in, size out', 'Cost per open'], [
    ['1. Candidate read', 'Newest 300 ids of the timeline plus 3 posts per followed celebrity', '800 cached ids and the celebrity store in, about 350 out', 'About 3 ms (cache) plus the celebrity merge of Step 3'],
    ['2. Feature lookup', 'Affinity of this reader to each author; statistics of each post', '350 posts in, 350 rows of numbers out', 'About 5 ms, batched; most hits are served from memory in the ranker'],
    ['3. Scoring', 'Multiply three numbers per post', '350 in, 350 scored', 'About 2 ms of CPU'],
    ['4. Selection and spacing', 'Keep the top 200, then break up runs by the same author', '350 in, 200 out', 'Under 1 ms'],
    ['5. Snapshot and page', 'Store the 200 ids, return positions 0 to 19', '200 in, 20 out', 'About 2 ms'],
]))
parts.append(p('Why a funnel and not "score everything"? Because the reader has 800 ids in the cache and every one of them costs a lookup. Scoring all 800 would cost more than twice as much and would almost never change the first page, since a post that is two days old rarely wins against fresh posts of close friends. <b>The cheap stage cuts the work to what can matter, and the costly stage runs only on that.</b> This is the same idea as the hybrid feed of Step 3: do not treat all items alike.'))

parts.append(h2('A score you can read'))
parts.append(img('p3s5_02_score.png', 'Diagram 2: One simple formula puts the closest friends first, where newest-first would put a distant account first.', '<b>How to read Diagram 2:</b> First, the yellow bar at the top is the formula: affinity times weight times freshness. Second, each coloured row is one post with its three numbers and its score (for example, post C from Fay: 0.50 times 1.0 times 0.60 gives 0.30). Third, the two boxes below compare the orders: newest first puts the 5-minute-old post of Dee on top even though Cai almost never reads Dee, while the ranked order puts Fay and Eli first. Fourth, the pills say why we start with a formula and why a Latest switch stays.'))
parts.append(table(['Factor', 'Meaning', 'Where the number comes from', 'Range'], [
    ['Affinity', 'How close is this reader to this author?', 'A daily batch counts the reader\'s likes, replies, profile visits and long looks at this author over the last 30 days, and scales the result to 0 to 1.', '0 to 1; an author not in the reader\'s top 100 gets a small default of 0.05'],
    ['Weight', 'How much do we like this kind of post?', 'A table by type: text 1.0, photo 1.3, plus a small bump for likes: 1 + 0.1 times log10(1 + likes). The worked example ignores the like bump.', 'About 1.0 to 1.6'],
    ['Freshness', 'How new is it?', '1 divided by (1 + age in hours). A post 1 hour old scores 0.5; 9 hours old scores 0.1.', '0 to 1'],
]))
parts.append(p('Three design choices are worth saying aloud. <b>First, the formula is a product, not a sum</b>: if any factor is near zero the post sinks, so a very fresh post from an author the reader never reads does not win on freshness alone. <b>Second, the default affinity is small but not zero</b>, so a new follow can still appear and nothing is hidden forever. <b>Third, the formula is a plug</b>: the pipeline of the diagram does not care how the number is made, so a learned model can replace the multiply later without changing the candidate stage, the snapshot or the cursor. Version 1 is a formula because a formula can be read, explained to a user, and fixed in an hour.'))
parts.append(table(['Choice', 'What we do', 'Why', 'What it costs'], [
    ['Affinity table', 'Batch job once a day, top 100 authors per active reader, stored in a key-value store and cached', 'The batch is cheap and the table is small: 10 million active readers times 100 authors times 12 bytes is 12 GB.', 'A new close friend can take up to a day to count fully; the small default covers the gap.'],
    ['Post statistics', 'Likes, replies and age in a cache, expiry 30 seconds, plus a small copy in each ranker', 'A like count that is 30 seconds old changes no ranking in a way a reader can see.', 'A post that goes viral is noticed after up to 30 seconds.'],
    ['Counters under the statistics', 'The sharded counter slots from Step 4, summed and cached', 'A viral post has the same hot-key shape as a viral account.', 'Counts are approximate for a moment.'],
    ['Learned model', 'Not in this version', 'It needs training data, a serving path and an experiment process first.', 'Left for the future; the plug is ready.'],
]))

parts.append(h2('Pages that do not move'))
parts.append(img('p3s5_03_cursor.png', 'Diagram 3: A page number breaks when a new post arrives; a snapshot with a cursor does not.', '<b>How to read Diagram 3:</b> First, on the left (red), Cai reads page 1 and then a new post arrives at the top. Second, when Cai asks for "page 2, skip 20", everything has slid down by one, so the last post of page 1 is shown again. Third, on the right (green), the ranker builds a snapshot S77 once at open, with 200 ids in a fixed order. Fourth, the cursor "S77, position 20" asks for positions 20 to 39, and a new post waits outside the snapshot and appears only as a pill that says "3 new posts".'))
parts.append(table(['Mode', 'What the cursor holds', 'How page 2 is read', 'Why it is safe'], [
    ['Ranked (default)', 'Snapshot id and the next position, signed so the client cannot change it', 'Read positions 20 to 39 of the snapshot from the cache', 'The snapshot never changes, so there are no repeats and no gaps.'],
    ['Newest first', 'The id of the last post seen (post ids are sorted by time, with the id as tie-break)', 'Read 20 ids older than that id from the timeline sorted set', 'A new post has a larger id and is never "inside" the walk.'],
    ['Deeper than the cache', 'Same as newest first', 'After 800 ids, fall back to the pull query of Step 1, limited to the last 7 days', 'Rare; the app stops at 1,000 posts with an end-of-feed message.'],
]))
parts.append(p(f'{B("Why not just skip rows?")} The offset way, "skip 20 rows and give me 20", has two faults on a moving list. It repeats or loses items when the list changes, as the left of Diagram 3 shows. And on a big table it is slow, because the database must count past all the skipped rows (we saw this with the follower list in Step 4). A <b>keyset</b> cursor, "give me the 20 items after this id", fixes both. For a ranked list there is no id order to use, so we freeze the order itself in a snapshot, and the cursor points into the frozen list.'))
parts.append(table(['Snapshot rule', 'Value', 'Reason'], [
    ['What it stores', '200 post ids in score order (1.6 KB)', 'Ids only; the post bodies are fetched per page.'],
    ['How long it lives', '10 minutes after the last read', 'Long enough for a scroll session, short enough to stay small.'],
    ['Where it lives', 'A small cache with a leader and a replica', 'Losing it only means the reader gets a new one.'],
    ['When it is replaced', 'On open, on pull to refresh, or after it expires', 'The reader chooses when the list changes.'],
    ['New posts meanwhile', 'Counted by a cheap query ("posts newer than my newest"), shown as a pill', 'The list does not shift under the thumb.'],
    ['The reader\'s own new post', 'Added at position 0 of the snapshot at once', 'Read your own write: a reader always sees what they just posted.'],
    ['Expired cursor', 'The server answers "refresh"; the app opens a new snapshot', 'The seen filter (below) keeps already-read posts out of the new list.'],
]))
parts.append(p('The snapshot is, in consistency words, a <b>deliberately stale view</b>. For up to ten minutes the reader sees a list that does not include the newest posts. That sounds like a flaw, but it is a choice: stale and stable is better than fresh and shuffling, and the pill gives the reader the newest posts the moment they want them.'))

parts.append(h2('Not showing the same post twice'))
parts.append(p('Between two opens, the reader may be shown the same post again, because it is still one of the best. To avoid this we remember what was shown. Storing every seen id for every reader as a plain set would cost too much memory, so we use a <b>Bloom filter</b> (that is, a small bit array that answers "have I seen this id?" with either "definitely not" or "probably yes"). It never says "no" for something that was added, and it sometimes says "yes" wrongly, about 1 time in 100 with the sizes below. A wrong "yes" means one fresh post is shown a little lower, which is harmless.'))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Ids remembered per reader', 'The last 1,000 posts shown', '1,000'],
    ['Bits per id', 'About 10 bits gives about 1 percent false yes', '10,000 bits, about 1.25 KB per reader'],
    ['Memory for active readers', '10 million readers times 1.25 KB', 'About 12.5 GB'],
    ['How it is used', 'A seen post keeps its place in the candidates but its score is multiplied by 0.3', 'Seen posts sink, and nothing is hidden for good'],
]))

parts.append(h2('The numbers'))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Feed opens', 'From Step 1', '1,200 a second on average, 3,500 at peak'],
    ['Candidates scored', '3,500 opens times 350 candidates', 'About 1.2 million scores a second at peak'],
    ['CPU for scoring', '1.2 million times about 3 microseconds (includes the lookups in memory)', 'About 3.6 CPU-seconds a second; 8 servers of 2 vCPU give 16 vCPU, which is a safe 4 times margin'],
    ['Reads of post statistics', '1.2 million per second, 90 percent served from the ranker\'s own memory', 'About 120,000 a second to the shared cache, 15,000 per node on 8 nodes'],
    ['Affinity table', '10 million active readers times 100 authors times 12 bytes', '12 GB, in two cache nodes'],
    ['Snapshots', '3,500 opens a second times 600 seconds times 1.6 KB, about doubled for overhead', 'About 7 GB at peak'],
    ['Seen filters', '10 million readers times 1.25 KB', 'About 12.5 GB'],
    ['Page reads', '3,500 opens times about 1.5 pages', 'About 5,250 page reads a second at peak, all from the snapshot cache'],
]))
parts.append(table(['Latency budget of one open', 'Time (illustrative, p99 target)', 'Note'], [
    ['Timeline cache read', '3 ms', 'Step 2'],
    ['Celebrity merge', '15 ms', 'Step 3, runs in parallel with the line above'],
    ['Feature lookups', '5 ms', 'Batched; one call per cache node'],
    ['Scoring and spacing', '3 ms', 'CPU only'],
    ['Snapshot write', '2 ms', 'One small cache write'],
    ['Hydrate 20 posts (bodies, authors)', '25 ms', 'Batched read; media comes in Step 6'],
    ['Network and rendering allowance', '90 ms', 'Mobile network dominates'],
    ['Total', 'About 143 ms of the 300 ms budget', 'Room for a slow neighbour or a retry'],
]))
parts.append(p('Two lessons come out of these tables. First, ranking is <b>cheap in CPU and expensive in lookups</b>: the multiplication is the small part, and the batched reads of features are the big part. That is why the ranker keeps its own small memory of post statistics. Second, the snapshot turns each later page into one cache read, so the cost of a long scroll is far below the cost of the first open.'))

parts.append(h2('How do we know ranked is better?'))
parts.append(p('A new ordering feels better to its author and is not proof. We test it. Users are split by a stable hash of their id into buckets from 0 to 99. A <b>feature flag</b> turns ranking on for buckets 0 to 4 first (5 percent), and the rest keep newest first. We compare the two groups for two weeks.'))
parts.append(table(['Kind', 'Measure', 'We want', 'Why'], [
    ['Success', 'Posts viewed per open', 'Not lower', 'Shows the feed is still worth reading.'],
    ['Success', 'Likes and replies per open', 'Higher', 'Shows that the top of the feed is more interesting.'],
    ['Success', 'Sessions per user per day', 'Not lower', 'The best check of long-term value.'],
    ['Harm', 'Hides, mutes and unfollows per open', 'Not higher', 'A bad ranking makes people remove accounts.'],
    ['Guard', 'Open latency at p95 and p99', 'Under 300 ms at p99', 'A better order is not worth a slower feed.'],
    ['Guard', 'Ranker error and timeout rate', 'Under 0.1 percent', 'Each timeout is a silent fallback to newest first.'],
]))
parts.append(p('The guard measures matter as much as the success measures. If the ranked group is happier but the p99 climbs past 300 ms, we fix the speed before we widen the flag. If a measure moves the wrong way, the flag goes back to 0 percent in seconds, with no deploy.'))

parts.append(h2('Edge cases the feed must handle'))
parts.append(table(['Case', 'What goes wrong', 'Answer'], [
    ['A new user with no history', 'No affinity row, so the score has no signal', 'Use a default affinity of 0.3 for everyone followed; the freshness factor then makes the order almost newest first.'],
    ['A reader who follows nobody', 'The candidate list is empty', 'Show suggested accounts and popular posts instead, outside the funnel.'],
    ['One author posts 30 times in an hour', 'The first screen is all one author', 'Spacing rule: no more than 2 posts in a row from one author; the extras move down.'],
    ['A post in the snapshot is deleted', 'The page shows a hole', 'The page read skips ids whose post is gone, and fetches the next id of the snapshot to fill the page.'],
    ['The ranker is slow or down', 'The feed would wait', 'A 60 ms timeout. On a timeout the open returns the newest 20 of the candidates in time order, with no snapshot, and counts the fallback.'],
    ['The affinity batch fails one night', 'Yesterday\'s table is used', 'Fine for a day; an alarm fires if the table is older than 36 hours.'],
    ['The reader opens the app on two phones', 'Two snapshots for one reader', 'Each has its own id; the cursor names its own snapshot.'],
    ['A cursor is edited by the client', 'The reader asks for position 5,000 or someone else\'s snapshot', 'The cursor is signed and holds the reader id; a bad signature is rejected.'],
    ['A reader scrolls past the 200 ids', 'The snapshot ends', 'Continue with the newest-first walk below the oldest id shown, using the seen filter to skip repeats.'],
    ['A post is edited after the snapshot', 'The snapshot holds the id, not the text', 'The page read fetches the current text, so the edit shows. Only the order is frozen.'],
]))

parts.append(h2('What ranking does not fix'))
parts.append(table(['Problem', 'Why it remains', 'Where it is handled'], [
    ['Posts have no pictures or video', 'The post is still text only, so "photo weight" has nothing to weigh yet.', 'Step 6'],
    ['No notice when a close friend posts', 'The reader must open the app to see it.', 'Step 6'],
    ['Fan-out lag, retries, deletes, blocks', 'Named in earlier steps and not solved.', 'Step 7'],
    ['A learned model, personalisation depth', 'Version 1 is a formula by design.', 'Future work, outside this project'],
    ['Proof under a skewed load', 'Numbers are estimates.', 'Step 8: the load test'],
]))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Item', 'State after Step 5', 'Where it is handled'], [
    ['Order of the feed', 'Fixed: ranked by affinity, weight and freshness, with a newest-first switch.', 'Step 5'],
    ['Pages', 'Fixed: snapshot and signed cursor; keyset cursor for newest first.', 'Step 5'],
    ['Repeats of seen posts', 'Fixed: a Bloom filter per reader lowers their score.', 'Step 5'],
    ['Safe rollout of ranking', 'Fixed: flag, experiment, guard measures, fallback.', 'Step 5'],
    ['Media and notifications', 'Not touched.', 'Step 6'],
    ['Lag, deletes, retries, blocks', 'Named, not solved.', 'Step 7'],
    ['Load proof, final review', 'Not done.', 'Step 8'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number (illustrative)', 'Note'], [
    ['Ranker servers', '8 servers of 2 vCPU', 'About 1,200 dollars a month.'],
    ['Affinity batch job', 'About 1 hour a day on a small cluster', 'About 1,000 dollars a month.'],
    ['Affinity cache', '2 nodes of 16 GB, leader and replica', 'About 400 dollars a month.'],
    ['Snapshot cache', '2 nodes of 16 GB', 'About 300 dollars a month.'],
    ['Seen-filter cache', '2 nodes of 16 GB', 'About 400 dollars a month.'],
    ['Experiment and metric tools', 'Flag service and a metrics store', 'About 500 dollars a month.'],
    ['Monthly cost at 10 million active users', 'Roughly 38,000 dollars', 'Step 4 (34,000) plus about 3,800 for ranking and paging.'],
    ['Limit that no tuning removes', 'A formula cannot know taste', 'It is a rough guide; the experiment tells us if it helps.'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. Why is "skip 20 rows" safe on a list sorted by id and unsafe on a ranked list? What do we freeze, and where?<br>2. Post A is 2 hours old with affinity 0.4 and weight 1.0. Post B is 30 minutes old with affinity 0.2 and weight 1.3. Which ranks higher, and by how much?<br>3. The ranker call takes 90 ms during an incident. What does the reader see, and what do we measure afterwards?<br>4. Why is the affinity default 0.05 and not 0? Name one thing that would go wrong with 0.'))

parts.append(h2('Case Study 3 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge, tail latency, the wall', 'Written'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Written'],
    ['3', 'The celebrity problem', 'Hybrid feed, follower threshold, merge at read time', 'Written'],
    ['4', 'The follow graph', 'Edge storage in both directions, sharding posts and edges, hot users', 'Written'],
    ['5', 'Ranking and pages', 'Chronological against ranked, scores, cursor pagination', 'Written'],
    ['6', 'Media and notifications', 'Upload path, object storage, CDN, thumbnails, push notifications', 'Planned'],
    ['7', 'When it fails', 'Fan-out lag, retries, idempotence, deletes and unfollows, backpressure', 'Planned'],
    ['8', 'Ship and prove', 'Skewed load test, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Step 5</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
