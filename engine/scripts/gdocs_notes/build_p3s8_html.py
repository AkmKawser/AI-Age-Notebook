"""Builds the HTML of Case Study 3, Step 8 (ship and prove).

Output: p3_step8.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p3_step8.html'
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
parts.append('<h1>Case Study 3, Step 8: Ship and Prove. The Skewed Load Test, Safe Rollout, Cost, and the Final Review</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} ChirpLine, a social feed &nbsp;|&nbsp; {B("Step:")} 8 of 8 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.1.4', 'Back-of-the-envelope capacity math: sizing the test, the fleets and the bill from the Step 2 numbers.'),
    ('Reliability and Operations', '1.14.4', 'Load, stress, spike and soak testing: a plan with five phases and pass marks, drawn from a skewed traffic shape.'),
    ('Reliability and Operations', '1.14.5', 'Chaos and fault injection: killing a cache shard in the middle of the worst minute.'),
    ('Reliability and Operations', '1.14.6', 'Production testing: canary releases, shadow traffic and feature flags.'),
    ('Reliability and Operations', '1.14.8', 'Quality gates in the pipeline: what must pass before a build may move on.'),
    ('Fundamentals', '1.1.5', 'Build, CI/CD and release management: blue-green, canary and rollback, applied to ChirpLine.'),
    ('Fundamentals', '1.1.6', 'Environments, on-call and blameless postmortems: who is woken up, and what is written after.'),
    ('Reliability and Operations', '2.7.5', 'Safe deployments and deep against shallow health probes.'),
    ('Reliability and Operations', '2.7.6', 'Autoscaling: scale on the number that the reader feels (lag and latency), not on CPU alone.'),
    ('High-Level Design', '2.3.9', 'Zero-downtime schema migrations: add, move, then remove, so that a rollback never needs a data change.'),
    ('Fundamentals', '1.15.8', 'FinOps: what the service costs, per user and per feed open, and where the savings are.'),
    ('High-Level Design', '2.8.4', 'The social media news feed as a case study: the whole design told as one interview answer.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('After Step 7 ChirpLine has a fast, ranked feed with photos and pushes, and a plan for the bad day. But so far every number in the project is a <b>calculation</b> or a <b>design promise</b>. Nobody has yet pushed 7,000 feed opens a second through it, or killed a cache shard while a celebrity posts. This step turns promises into <b>evidence</b>, then ships the system in small, reversible steps, then adds up the bill, and ends with a review of the whole project.'))
parts.append(p(f'{B("Key idea:")} <b>a design is finished when it has been shown to work under the shape of load that will actually hurt it, and when it can be released and reversed without a night shift.</b> The words to remember are <b>skew</b> (the real traffic is lopsided, with a few huge accounts), <b>evidence</b> (a test with pass marks, written down) and <b>reversible</b> (every change has a way back).'))
parts.append(p('By this I mean: an average load test is a comfortable lie. ChirpLine does not fail at 1,200 opens a second; it fails when 20 million people open the app in the same five minutes because one account posted. So the test must contain that five minutes, and the release process must be able to take back a bad build in a minute, not in an hour.'))

parts.append(h2('What does done mean? The launch checklist'))
parts.append(p('Before the first number, we write down the exam. Every row below comes from the problem note or from an earlier step, and each has a proof that anybody can check.'))
parts.append(table(['Promise', 'Limit', 'Where it was designed', 'Proof we collect in this step'], [
    ['Feed opens fast', 'p99 under 300 ms', 'Steps 1, 3, 5', 'Load test phases 2, 3 and 4'],
    ['New posts appear quickly', 'Freshness p99 under 10 s', 'Steps 2, 3, 7', 'Load test: lag gauge and a probe account that posts every 10 s'],
    ['The feed stays up', '99.9 percent of opens succeed', 'Steps 3, 7', 'Error rate in all phases, and the shard kill'],
    ['No post is lost', 'Zero', 'Steps 2, 7', 'Count posts sent against posts stored after the test: they must match'],
    ['A celebrity can post', '20 million followers, no stall', 'Step 3', 'Phase 4 of the test'],
    ['Deletes and blocks work', 'Within 1 second', 'Step 7', 'A probe that deletes a post during the test and checks 100 feeds'],
    ['A bad release can be undone', 'Back in under 5 minutes', 'This step', 'A rollback drill in staging and in the canary'],
    ['The bill is known', 'A number per month, per user and per open', 'This step', 'The cost table below'],
]))

parts.append(h2('History: how engineers learned to prove a system before trusting it'))
parts.append(p('Builders have load-tested for as long as there have been bridges. When the Sydney Harbour Bridge was nearly ready in 1932, the city did not trust the drawings alone: long lines of steam locomotives were driven onto its four tracks so that engineers could measure how far the steel bent, and only then was it opened. In software the idea arrived with web servers in the 1990s. The tool <b>ApacheBench</b> (ab) shipped with the Apache web server in the mid-1990s; <b>Apache JMeter</b> began in the late 1990s; <b>Gatling</b> (2012) and <b>k6</b> (2017) are newer tools that describe a user journey in code. The <b>canary release</b> borrows its name from the coal mines, where miners carried a canary in a cage, because the small bird fell ill before the gas could harm the men. John Scott Haldane suggested the practice in Britain around 1911, and it lasted for decades. <b>Blue-green deployment</b> was written up around 2010 by Dan North and Jez Humble, and the book <i>Continuous Delivery</i> by Humble and David Farley (2010) made small, frequent, automated releases a mainstream goal. <b>Feature flags</b> (also called toggles) were used by Flickr and Facebook in the late 2000s to ship code in the dark and switch it on for a few users. <b>Chaos Monkey</b> at Netflix (about 2010) made failure drills normal, and the Google book on site reliability engineering (2016) tied releases to the <b>error budget</b>. Years and names are from memory and are given as illustration, so check them before quoting.'))
parts.append(p(f'{B("Why is it called a load test?")} Because engineers loaded the structure with weight to see if it holds; the word was borrowed from civil engineering. {B("Why a stress test?")} It loads the system <b>past</b> its limit on purpose, to see how it breaks and whether it breaks gently. {B("Why a spike test?")} The load jumps suddenly, like a spike on a graph. {B("Why a soak test?")} The load stays for hours, as if the system were left to soak, to find leaks that appear slowly, such as memory that is never freed. {B("Why a smoke test?")} In electronics, the first test of a new circuit was to switch on the power and watch for smoke. {B("Why a canary?")} The small group of users is the early warning for everybody else. {B("Why blue-green?")} Two identical environments get two colours so that people can say which is live. {B("Software or hardware?")} All of these are <b>software</b> practices, but they exist to protect <b>hardware</b> limits: CPU, memory, disks and network. A real-life picture for the load test is the <b>locomotives on a new bridge</b>. A real-life picture for the canary is the <b>bird in the mine</b>. A real-life picture for the rollback is a <b>theatre that keeps the old set standing</b> until the new scene has been shown to the first row.'))
parts.append(photo('sbs_p3_9_loadtest.jpg', 'Real-life photo: a bridge load test in 1932. Steam locomotives stand in a line on the approach to the Sydney Harbour Bridge so that the engineers can measure how the steel carries the weight, before the public may use it. The software load test does the same with traffic instead of locomotives (photo from the Powerhouse Museum, Sydney, public domain, via Wikimedia Commons).', 340))

parts.append(h2('The skewed load test'))
parts.append(img('p3s8_01_loadtest.png', 'Diagram 1: A load test in five phases (warm up, steady, peak, celebrity burst, kill a shard) with four pass marks, driven by a skewed traffic shape.', '<b>How to read Diagram 1:</b> First, the five boxes on top are the phases of one test run, in order, from a calm start to the worst minute. Second, the yellow bar says that the traffic is deliberately lopsided: a small share of authors draws half of the reads, and celebrity accounts post. Third, the four green boxes are the pass marks, and the test passes only if all four hold in every phase. Fourth, the bars at the bottom are the rules of a safe test: a separate load fleet, replayed real traffic, an automatic stop, and a written result.'))
parts.append(table(['Test type', 'Question it answers', 'Shape of the load', 'Used for ChirpLine'], [
    ['Load', 'Does it meet the promises at the expected load?', 'Steady, near the real peak', 'Phases 2 and 3 (1,200 and 3,500 opens a second)'],
    ['Stress', 'Where does it break, and how?', 'Rising until something fails', 'After phase 4, raise until the first limit shows'],
    ['Spike', 'Does it survive a sudden jump?', 'A near-vertical rise, then a drop', 'Phase 4, the celebrity burst'],
    ['Soak (endurance)', 'Does it leak or slow down over hours?', 'Normal load for 6 to 12 hours', 'Once a month, overnight, in staging'],
    ['Chaos (fault injection)', 'Do the Step 7 safety nets really work?', 'Normal load plus a deliberate failure', 'Phase 5, and the game days of Step 7'],
]))
parts.append(p('<b>Why a flat test is not enough.</b> A flat test sends every reader to a random author. Real traffic is not like that. A small share of authors draw half of all reads, a few thousand accounts have more than a million followers, and one post can bring a crowd in minutes. A flat test would show ChirpLine passing with a large safety margin and would miss the exact failure that the hybrid design of Step 3 was built for. The test therefore uses a <b>skewed model</b>: authors are drawn from a power-law curve (a long tail with a few huge heads), readers open their feeds with the time-of-day curve of a real day, and in phase 4 a scripted burst makes 100 celebrity accounts post inside one minute.'))
parts.append(table(['Item', 'Calculation', 'Result'], [
    ['Average load', 'From Step 1', '1,200 feed opens a second'],
    ['Real peak', 'About 3 times the average', '3,500 opens a second'],
    ['Celebrity burst: extra readers', '20 million followers, 5 percent of them open the app in 5 minutes: 1 million opens in 300 s', 'About 3,300 extra opens a second'],
    ['Phase 4 target', '3,500 plus 3,300', 'About 6,800, which the test rounds up to 7,000 a second'],
    ['Feed servers for 7,000 a second', 'One server serves about 400 opens a second with the ranker on: 7,000 divided by 400 is 17.5', '18 servers, so autoscaling must allow at least 24'],
    ['Load machines', 'One load machine drives about 1,000 requests a second of mixed traffic', '10 machines in a separate fleet'],
    ['Cost of one full-size run', 'Full-size environment, 62,500 dollars a month divided by 730 hours is about 86 an hour; 2 hours of run, plus the load fleet and data copy', 'About 200 dollars a run; 4 runs a month is about 800 dollars'],
]))
parts.append(table(['Phase', 'Length', 'Load', 'What we watch'], [
    ['1  Warm up', '10 min', 'Rising from 100 to 1,200 opens a second', 'Caches fill; nothing is judged yet'],
    ['2  Steady', '30 min', '1,200 opens a second, 58 posts a second', 'All four pass marks; memory and connection counts stay flat'],
    ['3  Peak', '20 min', '3,500 opens a second, 175 posts a second', 'p99 under 300 ms; lag under 5 s; autoscaling adds servers'],
    ['4  Celebrity', '5 min', '7,000 opens a second; 100 celebrity posts in 1 minute', 'The hybrid merge, the hot post lists, freshness, fan-out lag'],
    ['5  Kill a shard', '10 min', '3,500 opens a second, then both copies of one cache shard stopped', 'Breaker opens, pull-on-open serves, rebuild cap holds, no empty feeds'],
]))
parts.append(p(f'{B("Three probes run inside the test.")} The first is a <b>freshness probe</b>: a test account that posts every 10 seconds and a follower that measures the time until the post appears. The second is a <b>delete probe</b>: it deletes a post and opens 100 feeds a second later (the rule of Step 7). The third is a <b>count check</b>: after the run, the number of posts the load fleet sent must equal the number stored, and every post must have reached the timelines of its test followers or be in the dead-letter queue. This is how we <b>prove</b> the promise that a post is never lost, rather than hope for it.'))
parts.append(p('<b>Where the numbers come from.</b> The traffic is a replay of a recorded real day with user names replaced by scrambled ids (a privacy rule: test data must not contain real people). For a new product with no real day yet, the model is built from the estimates of the problem note, and it is replaced by a replay as soon as real traffic exists.'))

parts.append(h2('A worked example: the first run fails, and that is the point'))
parts.append(p('The first run of a skewed test almost always fails somewhere. The numbers below are an <b>illustrative</b> example, not a measurement, to show how to read a result and what to do about it.'))
parts.append(table(['Phase', 'Feed open p99', 'Freshness p99', 'Errors', 'Fan-out lag', 'Verdict'], [
    ['2  Steady', '170 ms', '4 s', '0.01 percent', '1 s', 'Pass'],
    ['3  Peak', '240 ms', '6 s', '0.03 percent', '3 s', 'Pass'],
    ['4  Celebrity', '520 ms', '14 s', '0.6 percent', '40 s', 'Fail on all four'],
    ['5  Kill a shard', '310 ms', '7 s', '0.4 percent', '7 s', 'Fail on p99 and errors'],
]))
parts.append(table(['Finding', 'Cause', 'Fix', 'Topic'], [
    ['p99 and errors explode in phase 4', 'Every new celebrity post made all feed servers read the same hot post list from the post store at once, because the 1-second local copy of Step 3 missed on every new post', 'Single-flight (one reader fetches, the rest wait for it) and a pre-warm when a celebrity posts', link("2.4.3")],
    ['Errors at 0.6 percent while servers were healthy', 'The connection pool from feed servers to the post store was 50, and it ran out', 'Pool raised to 200, with its own bulkhead per dependency', link("2.6.4")],
    ['Lag reached 40 s and recovered slowly', 'Workers scaled on CPU, and they waited 90 s before adding nodes', 'Scale on lag (add workers at 5 s of lag), with a 60 s step', link("2.7.6")],
    ['Shard kill: errors 0.4 percent', 'The breaker needed 20 calls to judge a shard, which took 10 s at the low rate of one shard', 'Judge after 10 calls, still at 50 percent failures', link("2.6.4")],
]))
parts.append(table(['Phase', 'Feed open p99', 'Freshness p99', 'Errors', 'Fan-out lag', 'Verdict'], [
    ['4  Celebrity (run 2)', '280 ms', '8 s', '0.05 percent', '4 s', 'Pass'],
    ['5  Kill a shard (run 2)', '290 ms', '6 s', '0.07 percent', '5 s', 'Pass'],
]))
parts.append(p('Run 2 passes with a small margin. The rule is to <b>keep the failing run in the document</b> next to the passing one. A reviewer who sees only green does not know what the test can catch.'))

parts.append(h2('Autoscaling: scale on what the reader feels'))
parts.append(table(['Fleet', 'Signal', 'Rule', 'Limits', 'Why this signal'], [
    ['Feed servers', 'p99 latency and CPU', 'Add when CPU passes 60 percent or p99 passes 200 ms; remove slowly after 15 minutes of calm', 'Min 6 at night, max 24', 'CPU is a fair measure here because each open costs about the same'],
    ['Fan-out workers', 'Queue lag (age of the oldest job)', 'Add 4 workers when lag passes 5 s; remove when lag is under 1 s for 10 minutes', 'Min 4, max 16', 'Idle workers on a stuck shard show low CPU, but the reader feels the lag'],
    ['Push senders', 'Push queue depth', 'Add when the oldest push waits more than 30 s', 'Min 2, max 8', 'The provider limit, not CPU, is the true ceiling'],
    ['Cache and databases', 'None (planned)', 'Resized by a person, with a runbook, in a quiet hour', 'Fixed', 'Moving data is slow and risky; automatic resizing could cause the failure it should avoid'],
]))
parts.append(p('Two more rules keep autoscaling honest. <b>Scale out fast, scale in slowly</b>, because a server that is removed too early is needed again in a minute. And <b>pre-scale for the known peak</b>: the evening peak comes every day at the same hour, so a scheduled rule adds 4 feed servers 15 minutes before it, rather than waiting for the signal to rise.'))

parts.append(h2('Shipping safely: pipeline, canary, flags and migrations'))
parts.append(img('p3s8_02_deploy.png', 'Diagram 2: A release moves from build to staging and then to 1 percent, 10 percent, 50 percent and 100 percent of traffic, with an automatic rollback when the numbers turn bad.', '<b>How to read Diagram 2:</b> First, the top row is the path of one release: build and tests, a staging copy, then three canary steps (1, 10 and 50 percent of traffic) and the full rollout, with the old build kept. Second, the red arrow shows that bad numbers at any canary step bring an automatic rollback. Third, the three purple boxes are the habits that make a rollback safe: feature flags, migrations in two steps, and old and new builds that can read the same data. Fourth, the bars at the bottom are the human rules.'))
parts.append(table(['Gate', 'What must pass', 'Who or what decides', 'If it fails'], [
    ['Commit', 'Unit tests, lint, a security scan of the libraries', 'The pipeline, in about 5 minutes', 'The merge is refused'],
    ['Build', 'A signed, versioned build is made once; the same build goes everywhere', 'The pipeline', 'No build, no release'],
    ['Integration', 'API contract tests against the real cache and database', 'The pipeline, about 15 minutes', 'The release is stopped'],
    ['Staging', 'Smoke test (a handful of real journeys: post, follow, open feed, delete); a one-tenth load test', 'The pipeline', 'Stopped; the team is told'],
    ['Canary', 'Error rate and p99 of the canary compared with the old build, side by side', 'Automatic, no human in the loop', 'Automatic rollback in under 2 minutes'],
    ['Full rollout', 'The same numbers at 50 percent, and no open alerts', 'Automatic; a person may pause it', 'Rollback to the build that is still running'],
]))
parts.append(table(['Canary step', 'Traffic', 'How long', 'What it can see'], [
    ['1 percent', 'About 12 opens a second on an average day', '10 min', '7,200 opens, so a failure rate of 1 percent shows as about 72 errors: a bad bug is visible, a small one is noise'],
    ['10 percent', 'About 120 opens a second', '30 min', '216,000 opens, so a failure rate of 0.1 percent shows as about 216 errors: a small bug becomes visible'],
    ['50 percent', 'About 600 opens a second', '30 min', 'A capacity problem that only shows at half the load, such as a connection pool filling up'],
    ['100 percent', 'All traffic', 'Old build kept for 24 h', 'Slow leaks and rare paths; the old build is still ready'],
]))
parts.append(p(f'{B("Compare against the old build, not against a fixed number.")} A canary judged by an absolute limit is unfair at the evening peak and too easy at night. So the rule is relative: the canary servers and the old servers receive the same kind of traffic at the same time, and the canary fails if its error rate is more than 2 times the baseline or its p99 is more than 20 percent slower, over 5 minutes. This is the same <b>error budget</b> thinking as in Step 7: a release is allowed to spend a little budget, and the pipeline stops it when it spends too fast.'))
parts.append(table(['Tool', 'How ChirpLine uses it', 'The rule that keeps it safe'], [
    ['Feature flag', 'The new ranker of Step 5 is shipped switched off, then turned on for 5 percent of readers, then 25, then 100', 'A flag can be switched off in 1 second without a release; every flag has an owner and an end date, and is deleted after the rollout (old flags are a hidden risk)'],
    ['Shadow traffic', 'A copy of real feed opens is sent to the new ranker, and its answers are compared but never shown', 'Used before a flag goes to 5 percent, when a wrong answer would be costly'],
    ['Blue-green', 'Used for the stateless feed servers when a canary is too slow (for example, a runtime upgrade)', 'Needs double capacity for a short time and a data layer that both colours can read'],
    ['Rollback', 'Redeploy the previous build, which is still running at 0 percent', 'The aim is under 5 minutes; it is rehearsed once a quarter'],
]))
parts.append(table(['Step of the migration', 'Example: add an edited_at time to every post', 'Why the order matters'], [
    ['1  Expand', 'Add the new column, empty and optional. Old code ignores it.', 'Nothing can break: the old build still works'],
    ['2  Write both', 'Deploy code that writes the new column as well as the old fields', 'A rollback only returns to the old code, which still works'],
    ['3  Backfill', 'A background job fills the column for old posts, in lane B, slowly', 'It must never compete with new posts for worker time'],
    ['4  Switch the reads', 'Behind a flag, the code starts reading the new column', 'If the numbers turn bad, the flag goes off in 1 second'],
    ['5  Contract', 'Weeks later, stop writing the old field and drop it', 'Only now is the change one-way, after it has been proven in use'],
]))
parts.append(p('This pattern is the full subject of ' + link("2.3.9") + '. The rule to remember is that <b>a rollback must never need a data change</b>. A release that changes the data in a way the old code cannot read has no real rollback, whatever the dashboard says.'))
parts.append(table(['Probe', 'What it checks', 'Used for', 'Danger if misused'], [
    ['Shallow (liveness)', 'The process is running and can answer a ping', 'Restart a stuck process', 'None; it is cheap'],
    ['Deep (readiness)', 'The server can reach the cache and the post store within 100 ms', 'Decide whether the load balancer sends traffic to this server', 'If the cache is down, every server would fail the deep probe at once and the load balancer would send nothing anywhere: so a deep probe fails only on this server\'s own fault, and a down shared dependency causes degraded mode instead'],
    ['Startup', 'Caches are warmed and the build is loaded', 'Keep a new server out of rotation until it is ready', 'A slow start can hold up a rollout: set a time limit'],
]))
parts.append(table(['Release rule', 'Value', 'Reason'], [
    ['Release size', 'Small and often: about 10 releases a week', 'A small change is easy to find when it fails'],
    ['Quiet hours', 'No release in the last hour of the evening peak, none on Friday evening or before a holiday', 'A bad release needs people awake and near their screens'],
    ['Error budget policy', 'If more than half of the monthly budget (21.6 of 43.2 minutes) is spent before day 20, only fixes and safety work are released', 'The budget turns the argument between speed and safety into a number'],
    ['Change record', 'Every release has a name, a time, a diff and a way back', 'In an incident the first question is: what changed?'],
    ['On-call', 'One primary and one backup, a week at a time, with a runbook for each alert of Step 7', 'See ' + link("1.1.6") + '; the person on call can roll back without asking anybody'],
    ['Postmortem', 'A written review within 5 working days of any incident that spent more than 10 percent of the monthly budget; no names, only causes and fixes', 'The aim is a system that fails less, not a person to blame'],
]))

parts.append(h2('Cost: what the whole thing costs, and what it buys'))
parts.append(table(['Step', 'What it added', 'Monthly cost at 10 million active users (illustrative)'], [
    ['1', 'The pull model: simple, and slow at scale', 'About 60,000 dollars (many large database reads)'],
    ['2', 'Push model with timeline cache', 'About 35,000 dollars (reads become cheap cache hits)'],
    ['3', 'Hybrid for celebrities', 'About 29,000 dollars (fan-out for celebrities is no longer paid for)'],
    ['4', 'Sharded follow graph', 'About 34,000 dollars'],
    ['5', 'Ranking and cursors', 'About 38,000 dollars'],
    ['6', 'Media, CDN and pushes', 'About 57,000 dollars in total'],
    ['7', 'Reliability and observability', 'About 62,500 dollars in total'],
    ['8', 'Staging (one tenth of the size) 6,250; four full-size test runs a month 800; canary, flag and pipeline tools 350', 'About 69,900 dollars, so roughly 70,000'],
]))
parts.append(table(['Unit cost', 'Calculation', 'Result'], [
    ['Per active user a month', '70,000 divided by 10 million', 'About 0.7 cent'],
    ['Feed opens a month', '1,200 a second times 2.6 million seconds in 30 days', 'About 3.1 billion'],
    ['Per 1,000 feed opens', '70,000 divided by 3.1 million (thousands of opens)', 'About 2.3 cents'],
    ['Share of the bill that is reliability and delivery', '(5,500 plus 7,400) divided by 70,000', 'About 18 percent'],
]))
parts.append(p('Look at the shape of the cost, not only at the total. Step 1 was the most expensive step in dollars and the weakest in performance, because it paid for the same reads again and again. Step 2 cut the bill by turning reads into cache hits. Steps 6 to 8 then <b>added</b> cost on purpose, and what they bought was a promise (media, safety, proof) that the early steps could not give. This is normal: the cheapest design is the one that does not yet need the promise.'))
parts.append(table(['Saving (illustrative)', 'What changes', 'Saving a month', 'Trade-off'], [
    ['Committed use for the steady base', 'Promise 1 year of the always-on servers and cache nodes in return for a lower price', 'About 9,000 dollars', 'Less flexibility if the service shrinks'],
    ['Cheap interruptible machines for lane B and the load fleet', 'Backfills and test machines may be stopped at any time', 'About 500 dollars', 'Jobs must be safe to restart (they are: Step 7)'],
    ['Media to cold storage after 90 days', 'Old photos move to a cheaper class', 'About 2,500 dollars', 'First view of an old photo is slower'],
    ['Sample logs and traces', 'Keep all errors, 10 percent of the rest', 'About 1,500 dollars', 'Rare problems have fewer traces'],
    ['Total', '', 'About 13,500 dollars', 'The bill falls from about 70,000 to about 56,500'],
]))
parts.append(p('See ' + link("1.15.8") + ' for the full method. A last honest note: these are illustrative prices from the author\'s memory of public price lists, so use your own provider\'s calculator before quoting any figure.'))

parts.append(h2('The final review of Case Study 3'))
parts.append(img('p3s8_03_final.png', 'Diagram 3: The finished ChirpLine at the end of Case Study 3, with each box labelled by the step that added it.', '<b>How to read Diagram 3:</b> First, the top row is the request path: phones and web, the CDN and gateway, the post service and the feed service. Second, the green row is the data: the post store, the follow graph, the timeline cache and the media store. Third, the yellow and orange row is the asynchronous work: the fan-out queue, the workers, the ranker and the push queue. Fourth, the red and blue row is what makes it safe to run: the safety nets, the watching, and the shipping process of this step. Fifth, every box says which step added it.'))
parts.append(table(['Requirement', 'Target', 'Result at the end', 'Where proved'], [
    ['Feed open speed', 'p99 under 300 ms', '280 ms at 7,000 opens a second (illustrative run 2)', 'Load test, phase 4'],
    ['Freshness', 'p99 under 10 s', '8 s in the celebrity burst, 4 to 6 s otherwise', 'Freshness probe'],
    ['Availability', '99.9 percent', 'Errors 0.05 percent in the worst phase', 'Load test and error budget'],
    ['No lost posts', 'Zero', 'Count check passes; dead-letter queue empty', 'Count check, Step 7 drills'],
    ['Celebrity with 20 million followers', 'No stall', 'Handled by merge at read time and pre-warm', 'Phase 4'],
    ['Deletes and blocks', 'Within 1 second', 'Zero appearances after the first second', 'Delete probe'],
    ['Safe change', 'Rollback under 5 minutes', 'Under 2 minutes for a canary, under 5 for a full rollout', 'Rollback drill'],
    ['Cost', 'Known', 'About 70,000 dollars a month, 0.7 cent per user', 'Cost table'],
]))
parts.append(table(['Decision', 'The alternative we rejected', 'Why we chose it', 'When to look again'], [
    ['Hybrid fan-out with a threshold of 10,000 followers (Step 3)', 'Pure push; pure pull', 'Push is wasteful for celebrities and pull is slow for everybody else', 'If the share of celebrity readers rises, or the threshold test in a load run shows 2,000 would be cheaper'],
    ['Timeline cache of 800 ids per reader (Step 3)', 'Full posts in the cache; no cache', 'Ids are small (64 GB for everybody) and the posts are shared', 'If most readers scroll past 800 posts'],
    ['Follow graph in two tables, 256 virtual shards (Step 4)', 'One table; a graph database', 'Both directions are needed at read and write time, and the shape is simple', 'At about 10 times the size, or with graph questions such as friends of friends'],
    ['Ranker with a 60 ms timeout and a newest-first fallback (Step 5)', 'Always rank; never rank', 'Ranking brings engagement, and the fallback makes it optional', 'When the ranker becomes a model that needs a GPU'],
    ['Direct upload with signed links, 3 sizes, a CDN (Step 6)', 'Upload through the app servers', 'Large files do not pass through the app, and the CDN carries the reads', 'When video is added'],
    ['At-least-once queue with idempotent writes (Step 7)', 'Exactly-once delivery', 'Exactly-once is expensive; repeating a safe write costs nothing', 'If a write that is not safe to repeat is added'],
    ['One region with 3 zones (Step 7)', 'Two regions active-active', 'The cost and complexity are large', 'When the business needs to survive a region outage (Case Study 12)'],
]))
parts.append(table(['If the user count grows 10 times (100 million)', 'What changes', 'Rough effect'], [
    ['Feed opens', '12,000 a second on average, 35,000 at peak', 'About 90 feed servers at peak'],
    ['Fan-out', '116,000 inserts a second on average, 350,000 at peak', 'About 90 workers, so the queue itself must be sharded'],
    ['Timeline cache', '640 GB of ids instead of 64 GB', '160 shards instead of 16, each with two copies'],
    ['Follow graph', '2.5 billion edges', 'More physical hosts, still 256 or more virtual shards'],
    ['Cost', 'Not 10 times, because tooling and staging do not scale with users', 'Roughly 550,000 dollars a month (about 8 times)'],
    ['Biggest risk', 'A single region and a single queue', 'Time for Case Study 12: more regions, partitioned queues'],
]))
parts.append(p(f'{B("What we did on purpose not to build.")} Search over posts (a different data shape, in a later project), recommendations of accounts to follow, direct messages (Case Study 4), live video (Project 5), ads, and a second region. A design note that lists what it left out, and why, is more useful to a reader than one that pretends to cover everything.'))

parts.append(h2('Telling it as an interview answer'))
parts.append(p('The social feed is one of the most asked system design questions (see ' + link("2.8.4") + '). The table shows how the whole project fits into 45 minutes. Notice that the first 10 minutes are <b>questions and numbers</b>, not boxes.'))
parts.append(table(['Minutes', 'What you say', 'Project step it comes from'], [
    ['0 to 5', 'Ask: how many users, how many posts, how many followers at most, how fresh must the feed be? Write down the SLOs.', 'Problem note'],
    ['5 to 10', 'Estimate: 10 million daily users, 58 posts a second, 1,200 opens a second, 200 followers on average, 20 million at most', 'Problem note, Step 1'],
    ['10 to 15', 'Start with the simple pull design and show where it breaks, with the numbers', 'Step 1'],
    ['15 to 25', 'Push on write, the timeline cache, the queue; then the celebrity problem and the hybrid threshold', 'Steps 2 and 3'],
    ['25 to 32', 'The follow graph and sharding, ranking and cursors', 'Steps 4 and 5'],
    ['32 to 38', 'Media upload and the CDN; push notifications', 'Step 6'],
    ['38 to 43', 'Failure: lag, retries, idempotence, deletes, cache loss', 'Step 7'],
    ['43 to 45', 'How you would prove and ship it: a skewed load test, a canary, the cost, and what you left out', 'Step 8'],
]))

parts.append(h2('What this step fixed, and what it did not'))
parts.append(table(['Item', 'State after Step 8', 'Where it is handled'], [
    ['Proof under a skewed load', 'Done: a five-phase test with pass marks, probes and a worked failing run.', 'Step 8'],
    ['Safe release and rollback', 'Done: pipeline gates, canary against the old build, flags, two-step migrations.', 'Step 8'],
    ['Cost and unit cost', 'Done: about 70,000 dollars a month, with a menu that saves about 13,500.', 'Step 8'],
    ['A second region', 'Not solved on purpose. One region with 3 zones.', 'Case Study 12'],
    ['Search over posts', 'Not part of this project.', 'Case Study 10'],
    ['Private messages between users', 'Not part of this project; the next project builds it.', 'Case Study 4'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. Why does a flat load test miss the failure that the skewed test found in phase 4? Name the part of the design that failed.<br>2. A canary at 1 percent sees 7,200 opens in 10 minutes. How many errors would a bug of 0.1 percent produce, and why is that a reason for the 10 percent step?<br>3. A release adds a new column and the new code reads it at once. Explain why the rollback is unsafe, and write the five migration steps that make it safe.<br>4. The bill is about 70,000 dollars for 3.1 billion feed opens. Compute the cost per 1,000 opens, and name two ways to cut 10 percent.<br>5. Tell the whole of Case Study 3 in one minute, starting from the number that forces the design to change.'))

parts.append(h2('Case Study 3 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The pull model', 'Fan-out on read, merge, tail latency, the wall', 'Written'],
    ['2', 'The push model', 'Fan-out on write, timeline cache, workers and queues for fan-out', 'Written'],
    ['3', 'The celebrity problem', 'Hybrid feed, follower threshold, merge at read time', 'Written'],
    ['4', 'The follow graph', 'Edge storage in both directions, sharding posts and edges, hot users', 'Written'],
    ['5', 'Ranking and pages', 'Chronological against ranked, scores, cursor pagination', 'Written'],
    ['6', 'Media and notifications', 'Upload path, object storage, CDN, thumbnails, push notifications', 'Written'],
    ['7', 'When it fails', 'Fan-out lag, retries, idempotence, deletes and unfollows, backpressure', 'Written'],
    ['8', 'Ship and prove', 'Skewed load test, deployment, cost, final review and lane sheet', 'Written'],
]))
parts.append(p('Case Study 3 is complete. The lane sheet for this project, which shows where each of the ten lanes was taught in full and where it was only touched, is a separate document. The next project is Case Study 4, chat and messaging.'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 3 Step 8</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
