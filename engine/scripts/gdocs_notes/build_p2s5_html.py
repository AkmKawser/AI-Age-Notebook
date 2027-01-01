"""Builds the HTML of Case Study 2, Step 5 (Ship and prove).

Output: p2_step5.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-vtogtfthxual.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p2_step5.html'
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
parts.append('<h1>Case Study 2, Step 5: Ship and Prove. Load Testing, Capacity and Availability Math, Production Layout, Safe Releases, Failure Drills, Cost and Final Review</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} TinyLink, a link shortener &nbsp;|&nbsp; {B("Step:")} 5 of 5 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note. No topic of this step was missing from the outline, so nothing was added to it.'))
use = [
    ('Fundamentals', '1.14.4', 'Load, stress, spike and soak testing: four test shapes, and what each one finds.'),
    ('Fundamentals', '1.14.5', 'Chaos engineering and fault injection: breaking one part on purpose to see what the visitor feels.'),
    ('Fundamentals', '1.14.6', 'Production testing: canary releases, shadow traffic and feature flags.'),
    ('Fundamentals', '1.1.5', 'Build, CI/CD and release management: the pipeline, blue and green versions, and the rollback.'),
    ('Fundamentals', '1.1.6', 'Environments, on-call and blameless postmortems: who is called, and what is written afterwards.'),
    ('Fundamentals', '1.6', 'System requirements and SLA thinking: the final check of every requirement of the problem note against a number.'),
    ('Fundamentals', '1.15.8', 'FinOps, cloud pricing and cost control: what TinyLink costs a month, and the levers that lower it.'),
    ('High-Level Design', '2.1.3', 'Latency, throughput and tail latency: p50, p95 and p99 as the language of the test.'),
    ('High-Level Design', '2.1.4', 'Back-of-the-envelope capacity math: from the estimate of the problem note to the size of every tier.'),
    ('High-Level Design', '2.1.5', 'Availability math, RPO and RTO: nines, parts in series, and what each failure costs in minutes.'),
    ('High-Level Design', '2.2.3', 'Layer 4 against layer 7 load balancing: the managed layer 7 balancer in front of 6 app servers.'),
    ('High-Level Design', '2.2.5', 'High availability, health checks and failover: how a dead server or a dead zone is taken out.'),
    ('High-Level Design', '2.3.3', 'Single-leader replication: the primary, the standby and the promotion drill.'),
    ('High-Level Design', '2.6.1', 'Failure modes: partial failure, cascading failure and retry storms.'),
    ('High-Level Design', '2.6.2', 'Timeouts and deadline propagation: a budget of 300 ms that every call shares.'),
    ('High-Level Design', '2.6.4', 'Circuit breakers and bulkheads: a slow helper must not drag the redirect down.'),
    ('High-Level Design', '2.6.5', 'Graceful degradation and multi-region: what gives first, and why one region is a stated limit.'),
    ('High-Level Design', '2.6.6', 'Chaos engineering and disaster recovery drills: the five drills of this step.'),
    ('High-Level Design', '2.7.1', 'Metrics: the RED and USE views of the redirect service.'),
    ('High-Level Design', '2.7.4', 'SLIs, SLOs and error budgets: the number that decides whether we may release today.'),
    ('High-Level Design', '2.7.5', 'Safe deployments and deep against shallow health probes.'),
    ('High-Level Design', '2.7.6', 'Autoscaling: scale on load per server, and keep headroom for a lost zone.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('Steps 1 to 4 gave TinyLink a key service (Step 1), a fast read path with a cache, 302 redirects and read replicas (Step 2), a life cycle and defences against abuse (Step 3), and a click counting pipeline (Step 4). On paper the design now meets every line of the problem note. But a design on paper is a <b>claim</b>, and Step 4 ended with three claims that nobody has measured: that the system really takes 12,000 redirects a second, that it survives the loss of a machine or a whole zone, and that all the parts together cost a sensible amount.'))
parts.append(p(f'{B("Key idea:")} <b>a number that was never measured is a guess</b>. First, run a <b>load test</b> that goes past the target and find where the system bends. Second, turn the result into <b>capacity and availability math</b>, so the sizes of the tiers are reasoned and not hoped for. Third, write down the <b>production layout</b> that has no single point of failure. Fourth, ship every change in <b>small steps with a gate</b> and a quick way back. Fifth, <b>break parts on purpose</b> and measure what the visitor feels. Sixth, add up the <b>cost</b>. Seventh, <b>review</b> the whole project against the requirements and write down the known limits. (That is, to ship is to put the system in front of real visitors, and to prove is to bring numbers that show it holds.)'))

parts.append(h2('What is still unproven after Step 4'))
parts.append(table(['Claim made so far', 'Why it is only a claim', 'What proves it', 'Section below'], [
    ['The system takes 12,000 redirects a second.', 'The number came from an estimate, not from a run.', 'A load test with a ramp, a peak, a spike and a soak.', 'Proving the number'],
    ['The tiers are the right size.', 'Sizes were chosen by feel in earlier steps.', 'Capacity math per tier, checked by the test.', 'Capacity and availability math'],
    ['A lost machine or zone does not stop redirects.', 'Nothing has been switched off yet.', 'Layout with 3 zones, and five failure drills.', 'The production layout, Failure drills'],
    ['A new version can be released safely.', 'There is no pipeline yet, only code.', 'Canary steps, gates and an automatic rollback.', 'Shipping safely'],
    ['The 99.9 percent promise is kept.', 'No one measures it or watches the budget.', 'An SLO, an error budget and burn alerts.', 'Watching the promise'],
    ['The cost is reasonable.', 'Step 4 said the costs were not put together.', 'A monthly bill by part, and the cost of a million redirects.', 'Cost'],
]))

parts.append(h2('History: where these ideas came from'))
parts.append(p('Testing a thing by loading it until it bends is as old as bridges. Engineers drove heavy carts over a new bridge long before computers, and the crash test of a car is the same idea with a wall. In software, the early tools were small: <b>ApacheBench</b> (the ab program of the Apache web server, from the 1990s) fired many requests at one address, and <b>Apache JMeter</b> (1998) added scripted user journeys. Newer tools such as <b>Locust</b> (2011, tests written in Python), <b>Gatling</b> (2012) and <b>k6</b> (about 2017, tests written in JavaScript) made tests code that lives in the repository. The queue maths behind the curve is older still: <b>Little\'s law</b> (John Little, 1961) says that the number of requests in the system equals the arrival rate times the time each one stays, and <b>Amdahl\'s law</b> (Gene Amdahl, 1967) and the <b>Universal Scalability Law</b> (Neil Gunther, 1993) explain why adding machines gives less and less. The word <b>nines</b> for availability comes from the telephone companies, where "five nines" (99.999 percent) was the goal for a phone line. The ideas of <b>SLI, SLO and error budget</b> were written down for everybody in the book on site reliability engineering that Google published in 2016. <b>Blue and green</b> releases and the whole pipeline thinking were made popular by the book <i>Continuous Delivery</i> (Jez Humble and David Farley, 2010). <b>Chaos engineering</b> began at Netflix around 2010 and 2011 with the tool <b>Chaos Monkey</b>, which switched off random servers in production, after the company moved to the cloud and learned that servers do die. The practice of a <b>game day</b> (a planned drill in which the team breaks things on purpose) was shaped at Amazon in the 2000s. All names and years in this paragraph are from memory and are presented as illustrative.'))
parts.append(p(f'{B("Why is it called a load test?")} Because we put a <i>load</i> on the system, as a weight is put on a bridge, and watch it. {B("Why spike and soak?")} A <i>spike</i> is a sudden sharp rise, like a spike on a graph. A <i>soak</i> is a long, slow test, like leaving a sponge in water for a day to see how much it takes up; it finds the slow leaks. {B("Why the knee?")} On the latency curve the line is flat, then bends upward like a knee, and the bend is where waiting lines begin. {B("Why a canary?")} Coal miners carried a canary into the mine, because the small bird fell ill from bad air before a man did. A canary release sends the new version to a few visitors first, and they warn us before everybody is hurt. {B("Why blue and green?")} They are only two colour names for two copies of the system, the old one and the new one, so that traffic can be switched from one to the other and back. {B("Why chaos?")} The tests break things at random on purpose, to find the weak parts before chance does. {B("Why an error budget?")} A promise of 99.95 percent also means that 0.05 percent of the time may fail, and that small amount is a budget that can be spent on releases and experiments. {B("Why a lane sheet?")} It has one row for each topic of the Master Outline, grouped in lanes, and it shows at a glance which lanes the project has covered.'))
parts.append(photo('sbs_p25_crashtest.jpg', 'Real-life photo: a crash test. The car is driven into a wall on purpose, in a laboratory, so that the weak points are found before a family finds them on a road. A load test and a failure drill do the same for TinyLink (photo by Transport for NSW, CC BY-SA 4.0, via Wikimedia Commons).', 420))
parts.append(p(f'{B("Software or hardware?")} The load generator is a set of <b>test processes (k6) on 4 separate machines</b>, so that the test machines do not become the bottleneck. The load balancer is a <b>managed service</b> (software that runs on the cloud provider\'s own machines). The app servers are <b>processes on virtual machines</b>, and the cache, Kafka and database are processes on machines with memory, network cards and disks. A zone is a <b>separate building (hardware) with its own power and network</b> in the same city. The pipeline is <b>software on a build server</b>. A real-life picture for all of it is an airport: many runways and gates, a control tower that closes a failed runway without stopping flights, and a rehearsed fire drill.'))

parts.append(h2('Proving the number: the load test'))
parts.append(p('A <b>load test</b> (that is, a test that sends many requests, as real visitors would) is not one test but four, and each finds a different kind of fault. A <b>ramp</b> raises the load slowly and shows how the latency changes. A <b>peak hold</b> keeps the expected maximum for half an hour. A <b>spike</b> jumps to 1.5 times the peak for a few minutes and shows how the system takes a shock. A <b>soak</b> runs an ordinary load for a day and finds the slow leaks. A fifth run, the <b>break test</b>, raises the load until the system fails, so that we learn the real ceiling.'))
parts.append(img('p2s5_01_loadtest.png', 'Diagram 1: The latency curve, the marks of the test and the four stages.', '<b>How to read Diagram 1:</b> First, the blue line is the p99 latency (the time that 99 of 100 requests beat) as the load grows to the right. It is almost flat up to 18,000 requests a second. Second, the dashed red line is our own limit of 50 ms (the requirement of the problem note is 100 ms, and we keep a margin on purpose). Third, the green marks are the average load of 4,000 and the peak of 12,000, the yellow mark is the test load of 18,000 (1.5 times the peak), and the red mark at 26,000 is where the system breaks. Fourth, the knee is near 20,000, where waiting lines begin. Fifth, the four boxes below are the stages of the test, in order.'))
parts.append(p(f'{B("The test rules.")} A test that is not realistic proves nothing, so we fix the rules first.'))
parts.append(table(['Rule', 'What it means', 'What happens if it is ignored'], [
    ['Use a realistic mix', 'About 98 percent redirects, 1.5 percent creates, 0.5 percent deletes and reads of stats; 5 percent of the creates are pastes.', 'A test of redirects only hides the create path, which uses the database primary.'],
    ['Use realistic keys', 'Link popularity is very uneven: a few links take most of the traffic (a Zipf curve), and 20 links get 30 percent.', 'Equal random keys give a perfect cache and a false pass; a hot key is exactly what hurts.'],
    ['Start with a warm and with a cold cache', 'Run once after the cache is filled, and once right after a restart.', 'Only the warm run is nice; the cold run shows the real worst minute after a deploy.'],
    ['Generate load from separate machines', '4 test machines, none of them one of the app servers.', 'The test machines become the limit, and we measure the wrong thing.'],
    ['Count the time a request waited too', 'Use a tool that sends at a fixed rate (an open model) and not one that waits for each answer.', 'A slow server makes a closed-loop tool send less, and the problem hides (this is called coordinated omission).'],
    ['Test a copy that is the same shape as production', 'Same 3 zones, same instance sizes, smaller only in data size, with 200 million links loaded.', 'An empty database is always fast.'],
    ['Pass or fail is written before the run', 'p99 under 50 ms, errors under 0.1 percent, counting lag under 2 minutes.', 'After the run, every result looks acceptable.'],
]))
parts.append(p(f'{B("Result of the first run, and what it taught.")} The first run failed at the target. At 12,000 requests a second the p99 was 140 ms and 1.8 percent of the requests failed. The CPU of the app servers was only 38 percent, and the cache nodes were bored. The traces showed that requests waited <i>for a connection to the cache</i>: a library default allowed only 2 open connections per app server, and each cache call holds a connection for about 1 ms, so one server could do at most 2 divided by 0.001, that is 2,000 calls a second, and 6 servers could do 12,000 at the very best. (This is Little\'s law in use: connections in use equal the rate times the time of each call.) We raised the pool to 32 connections and ran again. The soak found a second fault: memory of the app servers grew by 2 percent an hour, because the metrics library made a new time series for every link id. We removed the link id from the metric labels and the memory stayed flat.'))
parts.append(table(['Run', 'Load', 'p50 / p99', 'Errors', 'Finding', 'Action'], [
    ['1. Ramp and hold', '12,000 a second', '9 ms / 140 ms', '1.8 percent', 'Waits for a cache connection; CPU only 38 percent.', 'Pool 2 to 32 connections per server.'],
    ['2. Ramp and hold', '12,000 a second', '3 ms / 21 ms', '0.00 percent', 'Passes. CPU 38 percent, cache hit ratio 96 percent.', 'None.'],
    ['2. Spike', '18,000 for 5 minutes', '4 ms / 34 ms', '0.01 percent', 'Passes. CPU 57 percent; the knee is near 20,000.', 'None; this is the headroom.'],
    ['2. Soak', '4,000 for 24 hours', '2 ms / 14 ms', '0.00 percent', 'App memory grows 2 percent an hour.', 'Remove the link id from metric labels.'],
    ['3. Soak again', '4,000 for 24 hours', '2 ms / 14 ms', '0.00 percent', 'Memory flat at 61 percent.', 'None.'],
    ['3. Break test', 'Up to 30,000', 'p99 above 400 ms at 26,000', 'Above 5 percent', 'App CPU at 92 percent: the real ceiling is the app tier.', 'Autoscaler adds servers before this.'],
    ['4. Cold cache', '12,000 right after cache restart', '12 ms / 71 ms for 4 minutes', '0.02 percent', 'Replicas take the misses; stampede lock holds.', 'Keep: warm the cache after a deploy.'],
]))
parts.append(p('All numbers are illustrative. The lesson is the order: the tier that saturates first is not always the one that is expected, and without a test nobody would have looked at a pool size of 2.'))

parts.append(h2('Capacity and availability math'))
parts.append(p('<b>Capacity math</b> turns the result of the test into sizes, so that each tier has a reason. The load is 12,000 redirects a second at peak, spread over 6 app servers, 3 cache nodes and 2 replicas.'))
parts.append(table(['Tier', 'Load at the peak', 'Measured limit', 'Use at the peak', 'Size chosen and why'], [
    ['Managed load balancer', '12,000 requests, about 40,000 new connections a minute', 'Scales itself; limit is a published quota', 'Below 10 percent of the quota', 'Managed, spans 3 zones; ask for a quota increase before launch.'],
    ['App servers (4 vCPU)', '2,000 a second each', 'About 4,300 a second each (92 percent CPU at 26,000)', '38 percent CPU', '6 in 3 zones. If one zone is lost, 4 servers carry 3,000 each (70 percent). Autoscaler: minimum 6, maximum 18.'],
    ['Cache nodes', '4,000 reads a second each', 'More than 50,000 a second each', 'Under 10 percent', '3 nodes, one per zone, mainly for memory and for survival. Memory: 40 GB of hot links per node.'],
    ['Read replicas', 'Misses (4 to 5 percent): about 600 reads a second over 2', 'About 5,000 a second each', 'About 6 percent', '2 replicas in 2 zones. Enough for a cold cache too (4 minutes at 8,000 misses a second absorbed).'],
    ['Database primary', 'About 120 creates and deletes a second at the peak', 'About 3,000 writes a second', 'About 4 percent', '1 primary and 1 standby. The write load is tiny; the primary exists for safety, not speed.'],
    ['Kafka', '12,000 events a second, about 1.2 MB a second', 'More than 50 MB a second for 3 small brokers', 'About 2 percent', '3 brokers in 3 zones, 12 partitions, 3 copies, 7 days.'],
]))
parts.append(p('Three habits come out of the table. First, <b>size for the failure, not for the peak</b>: the app tier is sized so that it still works with a zone missing. Second, <b>keep the headroom visible</b>: at the peak every tier is under 40 percent, and the spike of 1.5 times still passes. Third, <b>autoscaling is a second line, not the first</b>: a new app server needs about 2 minutes to start and warm up, so the autoscaler scales on the load per server (above 55 percent CPU or 2,800 requests a second), and the fixed headroom covers the first 2 minutes.'))
parts.append(p(f'{B("Availability math.")} Availability is the share of time the service works. The word <b>nines</b> counts the 9s in the number, and every extra nine is ten times less downtime. The problem note asks for 99.9 percent. We set our own <b>target (the SLO) at 99.95 percent</b>, so that a bad month still stays above the promise.'))
parts.append(table(['Availability', 'Downtime in a 30 day month', 'Downtime in a year', 'Meaning for TinyLink'], [
    ['99 percent', 'About 7 hours 12 minutes', 'About 3 days 15 hours', 'Not acceptable for redirects.'],
    ['99.9 percent', 'About 43 minutes', 'About 8 hours 46 minutes', 'The promise to users (problem note).'],
    ['99.95 percent', 'About 21.6 minutes', 'About 4 hours 23 minutes', 'Our internal target (SLO).'],
    ['99.99 percent', 'About 4.3 minutes', 'About 52 minutes', 'Needs several regions; not our goal.'],
]))
parts.append(p('Parts that must all work are in <b>series</b>, and their availabilities multiply. Parts that can replace each other are in <b>parallel</b>, and they fail only when all fail, so their <i>unavailabilities</i> multiply. This is why every tier has at least two copies in two zones.'))
parts.append(table(['Part on the redirect path', 'Alone', 'With copies in the layout', 'Why'], [
    ['DNS (several records, provider with many servers)', '99.99 percent', '99.99 percent', 'Managed, redundant by design.'],
    ['Load balancer (3 zones)', '99.99 percent', '99.99 percent', 'Managed, spans zones.'],
    ['App tier (6 servers, 4 needed)', '99.9 percent each', 'About 99.999 percent', 'Any 2 of 6 may be down at the same time.'],
    ['Cache tier', '99.9 percent each', '99.99 percent for the path', 'A cache miss only costs speed, because replicas answer.'],
    ['Database read path (primary and 2 replicas)', '99.95 percent each', '99.99 percent', 'Reads work on any of 3 machines.'],
    ['Product of the series', '', 'About 99.96 percent', '0.9999 x 0.9999 x 0.99999 x 0.9999 x 0.9999 is about 0.9996, before releases and human mistakes.'],
]))
parts.append(p('So the design can reach about 99.96 percent, which is above our target of 99.95 percent, with only a small margin. The margin is thin on purpose to see: <b>releases and human mistakes</b> cause more downtime than hardware, and the next sections are about them. Availability alone does not say how much data we lose or how long we are down, so we also write the two other numbers: the <b>RPO</b> (recovery point objective, the most data we may lose) and the <b>RTO</b> (recovery time objective, the longest time to be back).'))
parts.append(table(['Failure', 'RPO (data lost)', 'RTO (time to recover)', 'How'], [
    ['One app server', 'None', 'About 10 seconds', 'The balancer drops it after 3 failed checks.'],
    ['One cache node', 'None (it is a copy)', 'About 4 minutes to be warm', 'Replicas answer; the lock stops a stampede.'],
    ['Database primary', 'None for committed links (the standby copies synchronously)', 'About 30 seconds for creates; none for redirects', 'Automatic promotion of the standby in Zone B.'],
    ['One zone', 'None', 'About 3 minutes to full speed', 'Two zones carry the load; the autoscaler adds servers.'],
    ['Click counting parts', 'None for 7 days (the Kafka log); small counted loss in the buffer', 'The count catches up in minutes', 'Replay from Kafka or from the raw archive.'],
    ['Whole region', 'Up to 5 minutes (backup copies in another region)', 'About 4 hours', 'Restore into another region by hand. A known limit, see the final review.'],
]))

parts.append(h2('The production layout'))
parts.append(p('The layout follows from the math: every tier has copies in at least two zones, and nothing is shared that could take all copies down at once. A <b>zone</b> (also called an availability zone) is a separate building, or a group of buildings, with its own power, cooling and network, in the same region. Zones are close enough for fast copying (a few milliseconds apart) and far enough that a fire or a power cut in one does not reach the others.'))
parts.append(img('p2s5_02_topology.png', 'Diagram 2: TinyLink in three zones.', '<b>How to read Diagram 2:</b> First, the visitor finds the service through DNS and reaches the managed load balancer, which spans all three zones. Second, the balancer sends traffic to the app servers of each zone (2 in each). Third, every zone also holds one cache node and one Kafka broker. Fourth, the database primary is in Zone A, the standby replica in Zone B and a second replica in Zone C. Fifth, if any one zone disappears, two of each part remain.'))
parts.append(table(['Part', 'Count and zones', 'Software or hardware', 'Real-life picture', 'What happens if it fails'], [
    ['DNS', 'Several records at a provider with many servers', 'Software on the provider machines', 'The phone book', 'Resolvers try the next record; cached answers keep working for the TTL.'],
    ['Load balancer', '1 managed service across 3 zones', 'Managed software on provider hardware', 'The traffic officer at a junction', 'The provider replaces the failed node; a health check removes a dead app server in about 10 seconds.'],
    ['App servers', '6 (2 per zone), autoscaled 6 to 18', 'A process on a virtual machine', 'Counter staff at a post office', 'The others take the load; one zone lost still leaves 4.'],
    ['Cache', '3 nodes (1 per zone)', 'A process holding memory on a machine', 'The notebook on the counter', 'Keys of the lost node go cold; replicas answer.'],
    ['Database', '1 primary, 1 standby, 1 replica', 'A database server with fast disks', 'The archive room', 'Promotion of the standby in about 30 seconds.'],
    ['Kafka', '3 brokers (1 per zone), 12 partitions, 3 copies', 'Broker processes writing to disks', 'The mail room with a log book', 'Two of 3 brokers keep working; events are kept 7 days.'],
    ['Analytics store and aggregator', '2 store nodes, 3 small workers', 'Processes on machines with fast disks', 'The accounts office', 'Counting lags; redirects are unaffected (Step 4).'],
]))
parts.append(p(f'{B("Health probes.")} The load balancer must know which server is well. A <b>shallow probe</b> only asks "is the process alive?" (a call to a path that answers 200 at once). A <b>deep probe</b> also asks "can you reach your cache and the database?". We use both, with different jobs. The balancer uses the <b>shallow</b> probe to remove a server (a deep probe would remove all servers at the same time when the database is slow, and turn a small problem into a full outage). The <b>deep</b> probe feeds an alert, so that the team learns about a broken connection while redirects still work from the cache.'))
parts.append(p(f'{B("Timeouts, retries and breakers.")} A slow part is more dangerous than a dead part, because requests pile up behind it. So every call has a limit, and all limits fit inside one budget.'))
parts.append(table(['Call', 'Timeout', 'Retry', 'Circuit breaker and bulkhead', 'On failure'], [
    ['Redirect, whole request', '300 ms budget', 'None by the server (the client may retry)', 'Own thread pool for redirects, separate from creates', 'Return 503 with a short Retry-After.'],
    ['App to cache', '20 ms', 'None (go to the replica)', 'Opens after 50 percent errors in 10 s', 'Read from a replica, with the stampede lock.'],
    ['App to replica', '100 ms', 'One retry on the other replica, with jitter', 'Opens after 50 percent errors in 10 s', 'Return 503.'],
    ['Create to primary', '300 ms', 'None (an idempotency key makes a client retry safe)', 'Separate pool of 20 connections', 'Return 503; redirects are not affected.'],
    ['Event buffer to Kafka', '200 ms', 'Batch retry, then drop the oldest', 'Never blocks the redirect', 'Count the drop in a metric.'],
    ['Key service to its block store', '500 ms', 'Two retries', 'Opens after 5 errors; the server uses its local block of keys', 'Creates keep working until the block is used up.'],
]))
parts.append(p('Two rules keep retries safe. First, <b>retry only once, and with jitter</b> (a small random delay), because three retries on every layer multiply the load by 27 exactly when a part is weak, which is a <b>retry storm</b>. Second, <b>never retry what cannot be repeated safely</b> without an idempotency key (a unique label of the request that lets the server see a repeat).'))

parts.append(h2('Shipping safely'))
parts.append(p('Most outages are caused by a change, not by broken hardware. So the second half of "ship" is a pipeline in which every change passes the same checks, reaches visitors in small steps, and can be taken back in a minute. A <b>CI/CD pipeline</b> (continuous integration and continuous delivery, that is, an automatic path from a change in the code to the running system) has these stages.'))
parts.append(table(['Stage', 'What runs', 'Time', 'Gate (what must be true to continue)'], [
    ['1. Commit', 'Format check, static analysis, secret scan, dependency scan', '2 minutes', 'No findings of high severity.'],
    ['2. Build and unit tests', 'Compile, unit tests, build one container image with a version label', '4 minutes', 'All tests pass; the image is signed.'],
    ['3. Integration tests', 'Real database and cache in containers; contract tests of the 3 API calls', '8 minutes', 'All pass; the API contract is not broken.'],
    ['4. Load smoke test', 'A 5 minute run at 6,000 a second against a test copy', '7 minutes', 'p99 within 20 percent of the last release.'],
    ['5. Canary', '1 percent, then 10, 50 and 100 percent of traffic', 'About 1 hour', 'The gate of Diagram 3 at every step.'],
    ['6. After release', 'Smoke checks from outside, a note on the release board, the error budget updated', '5 minutes', 'Outside redirect check passes.'],
]))
parts.append(img('p2s5_03_release.png', 'Diagram 3: A canary release with a gate and an automatic rollback.', '<b>How to read Diagram 3:</b> First, the new version is built and tested, then sent to 1 percent of the traffic for 10 minutes. Second, it grows to 10 percent and then 50 percent, 20 minutes each, and the green bars below show the share of traffic. Third, after every step the blue gate compares the new version with the old one on errors, latency, cache hit ratio, an outside check and counting lag. Fourth, if the gate fails, the red box shows the automatic rollback: the traffic goes back to the old version, which was never stopped, in about 60 seconds. Fifth, the three lines at the bottom are the rules about databases, mixed versions and rollbacks.'))
parts.append(table(['Technique', 'How it works', 'Use for', 'Cost'], [
    ['Canary release', 'A small share of traffic goes to the new version first; the share grows if the gate passes.', 'Every change to the app servers.', 'A second version runs for an hour; gates need good metrics.'],
    ['Blue and green', 'Two full copies; traffic is switched from the old (blue) to the new (green) all at once, and can be switched back.', 'Big changes such as a new runtime, or the stateless parts of the pipeline.', 'Double the machines during the switch.'],
    ['Rolling update', 'Servers are replaced a few at a time.', 'Small patches of low risk.', 'Slower to roll back.'],
    ['Feature flag', 'A switch in the configuration turns a new behaviour on for a share of users.', 'A new expiry rule, a new abuse check.', 'Old code paths stay in the code until the flag is removed.'],
    ['Shadow traffic', 'A copy of real requests is sent to the new version, and the answers are thrown away.', 'A new redirect engine or a new cache layout.', 'Needs extra capacity; must never write.'],
    ['Expand, then contract (database)', 'First add the new column and write both; deploy the code; much later remove the old column.', 'Every schema change.', 'Two releases instead of one, but any version can roll back.'],
]))
parts.append(p('The rule that makes the whole pipeline safe is the last one. During a canary, old and new code run <b>at the same time</b> against <b>the same database</b>. So a change that the old code cannot read would break the rollback. Expand then contract keeps both versions working at all times. Alongside the pipeline there is one more habit: after every real incident, a <b>blameless postmortem</b> (a written story of what happened, what we learned and what we change, without looking for a person to blame) is kept in the same repository as the code.'))

parts.append(h2('Failure drills'))
parts.append(p('A layout that has never been tested is a theory. A <b>failure drill</b> (also called a game day) switches off one part on purpose, while the team watches the metrics, and compares the result with a written expectation. The five drills below cover the five kinds of failure of the table of RPO and RTO.'))
parts.append(img('p2s5_04_drills.png', 'Diagram 4: Five drills, with what we expect and what we measured.', '<b>How to read Diagram 4:</b> First, each row is one drill. The red box on the left is what we break. Second, the blue box in the middle is what we wrote down as the expected result before the drill. Third, the green box on the right is what the metrics showed. Fourth, a drill passes when the measured result is as good as the expected one, and a surprise is written up and fixed. Fifth, in this run the database drill showed that creates failed for 31 seconds, which is the known cost of the promotion and the reason why a client retry with an idempotency key matters.'))
parts.append(table(['Drill', 'Steps', 'Stop condition', 'What it proved or found'], [
    ['Stop one app server', 'Stop the process on one machine during a 6,000 a second run', 'Errors above 0.5 percent for 1 minute', 'Health checks took 10 seconds to remove the server; clients that kept old connections open saw a few errors, so the balancer now closes them at once.'],
    ['Stop one cache node', 'Stop the node; watch the hit ratio and replica load', 'Replica CPU above 70 percent', 'The stampede lock held; the first drill without a lock had made replica latency 8 times worse.'],
    ['Stop the database primary', 'Kill the primary at 3,000 a second of redirects and 40 creates a second', 'Creates failing for more than 90 seconds', 'Promotion took 31 seconds; found that the app kept a dead connection for 20 seconds, so the pool check was shortened.'],
    ['Lose a whole zone', 'Cut the network of Zone C from the others', 'p99 above 150 ms for 5 minutes', 'The remaining 4 servers held; the autoscaler added 2 in 3 minutes.'],
    ['Stop Kafka for 10 minutes', 'Stop all 3 brokers', 'Any failed redirect', 'No failed redirect; the count lagged 11 minutes and caught up in 6 minutes; drops were counted in the metric.'],
]))
parts.append(table(['Failure mode', 'How it starts', 'What stops it spreading'], [
    ['Cascading failure', 'A slow replica makes app servers wait; their threads run out; the balancer removes servers; the rest get worse.', 'Timeouts of 100 ms, a separate pool for each call, load shedding by priority (Step 3), shallow probes.'],
    ['Retry storm', 'A short outage makes every client retry at once, and the load doubles.', 'One retry with jitter, a retry budget of 10 percent, Retry-After on 503 answers.'],
    ['Thundering herd after restart', 'All cache keys are cold after a deploy or a crash.', 'Stampede lock and warm-up (Step 2), canary steps that never restart all cache nodes together.'],
    ['Bad deploy', 'A code change breaks one path.', 'Canary and gate, automatic rollback, feature flags.'],
    ['Silent data fault', 'A rollup bug counts wrongly with no error.', 'Reconciliation of Step 4, nightly recount from the archive.'],
]))

parts.append(h2('Watching the promise'))
parts.append(p('An <b>SLI</b> (service level indicator) is a number that measures what a visitor feels. An <b>SLO</b> (service level objective) is the target for that number. An <b>error budget</b> is the amount of failure that the target still allows. The three are one idea: the budget says how much we may spend on risk, such as releases, and what we must do when it runs out.'))
parts.append(table(['SLI', 'How it is measured', 'SLO', 'Budget in a 30 day month'], [
    ['Redirect availability', 'Share of redirect requests that are not 5xx, seen at the balancer, plus an outside probe every 30 seconds from 3 places', '99.95 percent', 'About 21.6 minutes, or about 5.2 million failed redirects of 10.4 billion.'],
    ['Redirect latency', 'Share of redirects faster than 50 ms', '99 percent under 50 ms', '1 percent may be slower.'],
    ['Create success', 'Share of create calls that are not 5xx', '99.9 percent', 'About 43 minutes of failing creates.'],
    ['Counting freshness', 'Age of the newest row in the analytics store', 'Under 2 minutes for 99 percent of the time', 'About 7 hours of lag.'],
]))
parts.append(table(['Alert', 'Rule', 'Action'], [
    ['Fast burn (page someone)', 'The budget burns 14 times faster than allowed for 1 hour (2 percent of the month is gone)', 'Page the on-call engineer; stop all releases; follow the runbook.'],
    ['Slow burn (ticket)', 'The budget burns 6 times faster than allowed for 6 hours', 'Open a ticket; look in working hours.'],
    ['Budget below 25 percent', 'Less than a quarter of the month budget is left', 'Releases need a second approval; risky changes wait for next month.'],
    ['Saturation', 'Any tier above 60 percent for 15 minutes', 'Add capacity before the next peak.'],
    ['Deep probe failing', 'The deep health probe fails for 2 minutes', 'Ticket; redirects still work from the cache.'],
]))
parts.append(p('Two views keep the dashboards short. The <b>RED</b> view (rate, errors, duration) describes each service from the visitor side. The <b>USE</b> view (utilization, saturation, errors) describes each resource, such as a CPU, a pool or a disk. The pool of 2 connections of the first load test would have shown on the USE view as saturation of a pool. An on-call engineer needs a one page <b>runbook</b> for each alert (that is, a written list of what to check and what to press), and the runbook is tested in the drills.'))

parts.append(h2('Cost'))
parts.append(p('The monthly bill of the whole system, for a steady 4,000 redirects a second on average (10.4 billion redirects a month) and the peak of 12,000. All prices are illustrative and rounded.'))
parts.append(table(['Item', 'Size', 'Monthly cost (US dollars)', 'Notes'], [
    ['App servers', '6 machines with 4 vCPU (more when autoscaled)', '660', 'On demand price; see the levers below.'],
    ['Cache', '3 nodes with 48 GB memory', '450', ''],
    ['Database', '3 machines (primary, standby, replica) with fast disks', '1,140', 'The biggest single line.'],
    ['Kafka', '3 brokers with 1 TB disks', '600', ''],
    ['Analytics store and workers', '2 nodes and 3 small workers', '700', ''],
    ['Load balancer', 'Managed, with the traffic charge', '60', ''],
    ['Object storage and backups', 'About 200 GB of raw archive, 1 TB of backups', '150', 'Raw data older than 30 days is deleted.'],
    ['Network out', 'About 5 TB a month of small responses', '470', 'A 302 is only about 500 bytes.'],
    ['Monitoring and logs', 'Metrics, logs with 7 day search, traces sampled 1 percent', '300', 'Sampling keeps it low.'],
    ['Test copy (staging and load test machines)', 'A smaller copy, switched off at night', '500', 'Load test machines run only during tests.'],
    ['Total', '', 'About 5,030', 'About 0.48 dollars for each million redirects.'],
]))
parts.append(table(['Lever', 'Saving', 'Trade-off'], [
    ['One year commitment on the steady machines (app servers, database, cache, Kafka, store)', 'About 30 percent of 3,550 dollars, so about 1,065 dollars', 'Less freedom to change sizes in the first year.'],
    ['Switch the test copy off at night and at weekends', 'About 250 dollars', 'A slower start for the first morning test.'],
    ['Keep raw click data 14 days instead of 30', 'About 40 dollars, and smaller disks', 'Less time to repair a counting bug from the archive.'],
    ['Raise the cache hit ratio from 96 to 98 percent', 'Fewer replica reads; could remove a replica later', 'More cache memory for the long tail.'],
    ['Run the aggregator workers on interruptible (spot) machines', 'About 40 percent of a small line', 'A worker can be taken away; the log replay already handles it.'],
]))
parts.append(p('With the first lever alone the bill falls to about 3,965 dollars and the price of a million redirects to about 0.38 dollars. The important point for an interview is the shape: the cost is <b>dominated by the stateful parts</b> (the database, Kafka and the store), not by the stateless app servers that carry the traffic, and the cost grows slowly with traffic because each redirect is small and cached.'))

parts.append(h2('Final review: requirements against evidence'))
parts.append(p('The review goes back to the problem note and checks every line of its requirement table against something that was measured or designed. A requirement without evidence is not done.'))
parts.append(table(['Requirement of the problem note', 'Where it was solved', 'Evidence'], [
    ['Create a short link for a long URL', 'Step 1 (key service, base 62, blocks)', 'Create p99 80 ms at 120 a second in the load test; no key clash in 100 million creates.'],
    ['Follow a short link and be redirected', 'Step 2 (cache, 302, replicas)', 'Redirect p99 21 ms at 12,000 a second.'],
    ['Optional custom alias and optional expiry date', 'Step 1 (alias rule), Step 3 (expiry)', 'Expiry cleanup job tested on 1 million links in the test copy.'],
    ['Delete a link, and count its clicks', 'Step 3 (soft and hard delete), Step 4 (pipeline)', 'Count equals raw events in the nightly reconciliation within 0.5 percent.'],
    ['Paste service', 'Same key service and read path; body in object storage', 'A 5 percent paste mix was part of the load test.'],
    ['Redirect p99 under 100 ms', 'Steps 2 and 5', 'p99 of 21 ms at the peak and 34 ms at 18,000 a second.'],
    ['Availability of 99.9 percent for redirects', 'Step 5 (layout, math, drills)', 'Design value about 99.96 percent; all five drills passed; SLO of 99.95 percent with burn alerts.'],
    ['Keys unique, short, hard to guess', 'Steps 1 and 3 (scramble, rate limit)', 'Key space of 3.5 trillion; guessing test of 1 million probes found no link before the limiter blocked it.'],
    ['A link must not disappear before it expires', 'Steps 1 and 5 (replicas, backups)', 'Synchronous standby, daily backup, a restore drill of 38 minutes.'],
]))
parts.append(table(['Known limit', 'Why we accept it now', 'What would change it', 'Next move'], [
    ['One region', 'A regional outage is rare, and the promise is 99.9 percent.', 'A promise above 99.95 percent, or a customer who needs it.', 'A second region with the database replicated asynchronously (see the multi-region topic 2.6.5).'],
    ['One database primary', 'Writes are only about 120 a second at the peak.', 'About 25 times more links, or a new feature with many writes.', 'Shard the link table by key (the key is already random).'],
    ['Unique visitors are estimates', 'A 1 percent error is fine for a dashboard.', 'A customer who needs exact numbers.', 'Exact counts for a paid plan, from the raw archive.'],
    ['No bot and click fraud filter', 'Counts are for owners, not for billing.', 'A paid plan that bills per click.', 'A fraud filter, as taught in the ad click project (2.8.16).'],
    ['302 redirects only', 'We want to count every click.', 'A customer who wants the link to be cached by browsers for speed.', 'An option for 301 on selected links, with no click count.'],
]))
parts.append(p('If the system grows <b>ten times</b> (120,000 redirects a second at the peak), the order of change is: first more app servers and cache nodes (they scale in a line); second a larger CDN or edge cache in front for the hottest 1,000 links; third a second region; and only last a sharded database. The reason is the same as everywhere in this project: <b>reads are cheap to copy, writes are not</b>.'))

parts.append(h2('The 45 minute interview answer'))
parts.append(p('The goal of every project is to be able to tell the design in a short, ordered way. Here is the order for TinyLink, with the numbers to say.'))
parts.append(table(['Minutes', 'Say this', 'Numbers and words to use'], [
    ['0 to 5', 'Clarify and set requirements.', 'Create, redirect, expiry, delete, counts, paste. 99.9 percent, p99 under 100 ms.'],
    ['5 to 10', 'Estimate.', '100 million links a month, about 40 creates a second, 100 reads for each, 4,000 a second, 12,000 at the peak. 6 billion links in 5 years.'],
    ['10 to 15', 'API and data.', 'POST create, GET redirect (302), DELETE; a links table with key, URL, owner, expiry.'],
    ['15 to 25', 'Core design: key and read path.', 'Base 62, 7 characters, key service with blocks, scramble; cache first, replicas, 302.'],
    ['25 to 35', 'Deep dives.', 'Expiry and abuse (token bucket); counting with a queue, windows, HyperLogLog.'],
    ['35 to 42', 'Prove and ship.', 'Load test to 1.5 times the peak, 3 zones, canary with gate, drills, SLO and error budget.'],
    ['42 to 45', 'Trade-offs and limits.', 'One region, one primary, 302 against 301, estimates against exact counts.'],
]))

parts.append(h2('The lane sheet of this project'))
parts.append(p('The plan of the whole Project series has a rule (Rule A): a project may be called Written only when its <b>lane sheet</b> has an answer for every topic of the Master Outline, grouped in ten lanes. The lane sheet is a separate note of this project, next to the problem note and the five steps. It lists each outline topic, whether TinyLink teaches it in full (Home), only shows what is different from the FoodTown note (Delta), or does not need it (Not needed, with a reason), and which step shows it. The two <b>lenses</b> of this project are:'))
parts.append(table(['Lens', 'Setting for TinyLink', 'Where it is explained'], [
    ['Cloud lens', 'One region, three zones, managed load balancer, managed services where possible', 'The production layout and Cost, in this step'],
    ['Testing lens', 'A simple load test (ramp, hold, spike, soak, break) plus five failure drills', 'Proving the number and Failure drills, in this step'],
    ['Unique mechanisms of this project', 'Key generation and base 62, collision handling, expiry, token bucket on creates, counting with HyperLogLog', 'Steps 1 to 4'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Where it belongs'], [
    ['The target of 12,000 redirects a second is measured, with a margin up to 18,000.', 'The test copy is smaller than production in data size.', 'A yearly test at full size'],
    ['Every tier has two or more copies in two zones, and five drills passed.', 'A region outage still stops the service for about 4 hours.', 'A later multi-region step (2.6.5)'],
    ['Changes reach visitors in small steps with a gate and an automatic rollback.', 'The pipeline is described, not shown in a real tool.', 'FoodTown Step 13 shows a real pipeline'],
    ['An SLO and an error budget decide when to release and when to wait.', 'The 99.9 percent promise is not yet a contract with penalties.', 'A product decision'],
    ['The monthly cost is known by part, with five levers.', 'Prices change and differ by cloud provider.', 'The FinOps topic (1.15.8) and the cloud projects'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. The first load test failed at 12,000 requests a second while the CPU was at 38 percent. Using Little\'s law, explain why a pool of 2 connections and a cache call of 1 ms set a ceiling of 2,000 calls a second for each server.<br>2. Why do we set our own SLO at 99.95 percent when the promise is 99.9 percent? Compute the error budget of each in minutes for a 30 day month.<br>3. Why does the load balancer use a shallow probe to remove a server, and a deep probe only for an alert? What could go wrong if it used a deep probe for both?<br>4. A canary at 10 percent shows 5xx errors of 0.4 percent against 0.02 percent for the old version. List, in order, what the system does and what the engineer does. Why must the old version still be running?<br>5. The database primary is stopped, and creates fail for 31 seconds while redirects do not fail at all. Explain both facts, and say what a client must do to retry a create without making two links.'))

parts.append(h2('Case Study 2 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The key', 'Base 62, three key methods, collisions, key service with blocks, scramble', 'Written'],
    ['2', 'The read path', 'Cache, read replicas, 301 against 302, hot keys, cache stampede', 'Written'],
    ['3', 'Time and abuse', 'Expiry, soft and hard delete, cleanup jobs, rate limiting, spam and malware checks', 'Written'],
    ['4', 'Counting clicks', 'Write contention, asynchronous counting, analytics pipeline', 'Written'],
    ['5', 'Ship and prove', 'Load test for 12,000 reads a second, deployment, cost, final review and lane sheet', 'Written'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 2 Step 5</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
