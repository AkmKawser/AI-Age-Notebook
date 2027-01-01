"""Builds the HTML of Step 14 (cost and final review) for the Project series.

Output: step14.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ichchowscotu.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step14.html'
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
parts.append('<h1>Step 14: Cost and Final Review. Cloud Cost Control and the Full Picture</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 14 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Fundamentals or Operations). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.15.1', 'Cloud networking: VPCs, subnets and gateways, and why data that leaves the cloud costs money.'),
    ('Fundamentals', '1.15.2', 'Cloud storage and managed data services: storage classes, and what "managed" saves and costs.'),
    ('Fundamentals', '1.15.3', 'Cloud IAM, secrets and encryption: who may create resources, and so who can create a bill.'),
    ('Fundamentals', '1.15.4', 'Serverless and event-driven on the cloud: pay only when code runs.'),
    ('Fundamentals', '1.15.7', 'Reliability and disaster recovery on the cloud: what each extra "nine" costs.'),
    ('Fundamentals', '1.15.8', 'FinOps: cloud pricing, cost control and capacity planning.'),
    ('Fundamentals', '1.15.9', 'Cloud security posture, network defense and compliance: the cost of being safe.'),
    ('Fundamentals', '1.15.10', 'Cloud migration, multi-cloud and vendor lock-in: how to keep the freedom to move.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 13 FoodTown ships safely and can see inside itself. Over thirteen steps it has grown from one server into a system with load balancers, replicas, queues, containers, a content network, live tracking, payments, two regions, a pipeline and a monitoring stack. Every one of those parts was a good answer to a real problem. Every one of them also appears on a bill. This last step asks the question that a founder or a finance lead asks first and engineers ask last: <b>what does all this cost, and is each part worth its price?</b>'))
parts.append(p('Here is the danger. At the end of the month the cloud invoice is three times larger than the plan. Nobody can say why, because the resources were created by many people and none of them has an owner label. A test cluster from a load test is still running. A storage bucket of old logs grows every day and is never read. Data leaves the cloud to reach customers in another country and is charged by the gigabyte. The team reacts by cutting servers at random, and the next lunch rush is slow. Cost control that is done in panic breaks the product. Cost control that is done as a habit does not.'))
parts.append(p(f'{B("Key idea:")} treat money as a <b>fifth quality of the system</b>, next to speed, safety, scale and reliability. First, make cost <b>visible</b>: tag every resource with an owner and a purpose and report the cost of each service. Second, measure a <b>unit cost</b>, such as the cost of one delivered order, because the total bill is meaningless if the number of orders doubled. Third, <b>right-size</b> what you run, and only then <b>commit</b> to a steady base with a discount. Fourth, move data and jobs to the cheapest place that is still good enough. Fifth, keep the freedom to <b>change your mind</b>, so that no single provider or contract can trap the product. The second half of the step then walks back through all fourteen steps as a final review.'))

parts.append(h2('What breaks in Step 13'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['The bill is much higher than planned', 'Nobody sees the cost of each service.', 'Tags, cost reports and budgets with alerts.', 'Making cost visible'],
    ['Servers sit nearly idle all night', 'Capacity was set for the peak and never changed.', 'Right-sizing and autoscaling.', 'Pay for what you use'],
    ['A steady workload pays the full price', 'Everything runs on the most expensive pricing model.', 'Commitments for the base, spot for the workers.', 'Pricing models'],
    ['A surprise charge for data leaving the cloud', 'Egress is charged and nobody counted it.', 'A CDN, caching, and keeping chatty services together.', 'Where the money hides'],
    ['Logs and traces cost as much as the servers', 'Everything is kept at full detail for a long time.', 'Sampling and shorter retention (Step 13).', 'Where the money hides'],
    ['Moving to another provider looks impossible', 'The design uses many provider-only services.', 'A deliberate lock-in decision, open standards, and exit notes.', 'Keeping the freedom to move'],
    ['We do not know whether the design is complete', 'There is no final check against the whole topic list.', 'A coverage review of all fourteen steps.', 'The final review'],
]))

parts.append(h2('How cloud pricing grew up'))
parts.append(p('Until the 2000s a company that needed a server bought one. It paid a large amount at the start, waited weeks for delivery and then used the machine for years, whether it was busy or not. In 2006 Amazon launched <b>Simple Storage Service</b> and <b>Elastic Compute Cloud</b>, and the idea of paying by the hour for a server, and by the gigabyte for storage, became real. Microsoft Azure followed in 2010 and Google Cloud grew from App Engine in 2008 and Compute Engine in 2012. The big change was in <i>who carries the risk</i>: before, the buyer guessed the future load and paid for the guess. After, the provider carries the idle machines and the buyer pays for use.'))
parts.append(p('Soon a new problem appeared. Because anyone could start a server with one command, the bill became a result of thousands of small decisions. Providers answered with new ways to pay: <b>reserved instances</b> in 2009 for a discount in return for a promise, and <b>spot instances</b> in the same year for spare machines at low prices. Later came <b>savings plans</b> and per-second billing. In 2019 a group of practitioners formed the <b>FinOps Foundation</b> under the Linux Foundation, to give the new discipline a name and a shared set of practices. As in the earlier steps, these dates come from memory and are given as history, so check the original sources before quoting them.'))

parts.append(h2('Making cost visible'))
parts.append(p(f'{B("Why is it called FinOps?")} The word joins <i>finance</i> and <i>operations</i>, in the same way that DevOps joined development and operations. The name matches the core concept: the people who spend the money (the engineers who start servers) and the people who answer for the money (finance and product) must work from the same numbers, in the same loop, and not argue once a month over an invoice. {B("What does it do?")} It makes every cost belong to somebody.'))
parts.append(p(f'{B("Software or hardware?")} FinOps itself is a <b>practice</b>, supported by <b>software</b>: the provider\'s billing reports, a cost dashboard and tags attached to each resource. What it measures is the use of <b>hardware</b> in the provider\'s data centers: every virtual server, disk and network link is a real machine or a share of one, and the bill is the price of its time. A real-life picture is the electricity meter on the wall of a building (see the photo below): the power company does not charge for the sockets you own, it charges for the kilowatt hours you actually draw, and one meter per flat tells each tenant what they use.'))
parts.append(photo('sbs_p11_utility_meters.jpg', 'Real-life photo: three electricity meters on the wall of a building, one for each flat, with wiring and cables beside them. Cloud billing works in the same way: use is metered, and one meter per team or service shows who is drawing the power (photo from Wikimedia Commons, released into the public domain under CC0).', 420))
parts.append(img('sbs_67_finops.png', 'Diagram 1: The FinOps loop of inform, optimize and operate.', '<b>How to read Diagram 1:</b> First, <b>inform</b>: tag every resource and show each team its own cost. Second, <b>optimize</b>: right-size servers, buy commitments for the steady base, delete idle resources and move cold data to cheaper storage. Third, <b>operate</b>: set budgets and alerts and look at the unit cost in every review. Fourth, the culture in the left box keeps the loop turning: engineering, finance and product decide together. In the middle sits the number to watch, the cost of one order.'))
parts.append(table(['Practice', 'What it means', 'FoodTown example'], [
    ['Tagging', 'Every resource carries labels: owner, service, environment, cost center.', 'Each resource has owner=orders, env=prod, team=checkout.'],
    ['Showback and chargeback', 'Show each team its cost (showback), or charge it to the team budget (chargeback).', 'The tracking team sees its own monthly cost.'],
    ['Budgets and alerts', 'A limit per team and an alarm before it is crossed.', 'Alert at 80 percent of the monthly budget, and at a sudden daily jump.'],
    ['Unit cost', 'Cost divided by something the business counts.', 'Cloud cost per delivered order.'],
    ['Anomaly detection', 'A tool that flags an unusual jump in a cost line.', 'A forgotten load test cluster is found in a day.'],
    ['Regular review', 'A short monthly meeting with the same dashboard.', 'Top five cost lines, top five savings, one owner each.'],
]))
parts.append(p('The most useful single number is the <b>unit cost</b>. Suppose the bill rises from 20,000 to 30,000 dollars a month. If orders rose from 400,000 to 750,000 a month, the cost per order fell from 5.0 to 4.0 cents, and the system became cheaper to run even though the bill grew. If orders stayed flat, the same rise is a warning. All figures here are illustrative. A rising total is not a problem by itself: a rising <i>unit</i> cost is.'))

parts.append(h2('Where the money hides'))
parts.append(p('Teams usually look first at servers, because servers are easy to see. A review of a typical bill shows that the money hides in other places too. For FoodTown, the main items are the following.'))
parts.append(img('sbs_64_bill.png', 'Diagram 2: Where the FoodTown cloud bill goes (illustrative).', '<b>How to read Diagram 2:</b> First, compute (servers and containers) is the biggest bar. Second, the database and storage come next, because replicas, backups and two regions multiply them. Third, the red bar is <b>data transfer out</b>, often called <b>egress</b>, the charge for data that leaves the provider\'s network. Fourth, logs, metrics and traces are a surprise for many teams. Fifth, the first four bars together are about three quarters of the bill, so the first review should start there.'))
parts.append(table(['Cost line', 'What drives it', 'Typical surprise', 'How to lower it'], [
    ['Compute', 'Number and size of servers, container nodes and hours they run.', 'Servers that are far too large or never switched off.', 'Right-size, autoscale, switch off test environments at night.'],
    ['Database', 'Instance size, replicas, provisioned input and output, backups.', 'A large replica nobody reads from.', 'Smaller instances, cache reads (Step 4), archive old data.'],
    ['Object storage', 'Gigabytes stored, number of requests, storage class.', 'Old images and logs kept forever in the hot class.', 'Lifecycle rules: move cold data to cheap classes, delete the expired.'],
    ['Data transfer (egress)', 'Gigabytes leaving the cloud, and crossing zones or regions.', 'Chatty services in different zones, and images served directly from storage.', 'Serve through a CDN (Step 9), keep chatty services together, compress.'],
    ['Observability', 'Volume of logs, number of metric labels, trace sampling.', 'Debug logs left on in production.', 'Sample traces, drop noisy logs, shorter retention (Step 13).'],
    ['Managed services', 'A higher hourly price in return for less work.', 'Paying for a feature you do not use.', 'Compare with the cost of running it yourself, including people.'],
    ['Idle and forgotten', 'Resources that nobody uses and nobody owns.', 'Unattached disks, old snapshots, unused addresses.', 'A weekly clean-up report based on tags.'],
]))
parts.append(p('Two lines deserve a longer look. The first is <b>egress</b>. Data that comes <i>into</i> a cloud is usually free, and data that goes <i>out</i> to the internet is charged. Data that moves between zones or between regions is charged at a smaller rate, which is why the second region of Step 12 adds a steady cost for copying data. The cheapest design keeps services that talk a lot in the same zone, serves static files from a CDN, and sends compact answers. The second line is <b>managed services</b>. A managed database costs more per hour than a server you run yourself, but it includes backups, patches and failover, which would otherwise take an engineer\'s time. The right comparison always includes the salary of the person who would have to run the service.'))

parts.append(h2('Pay for what you use'))
parts.append(p(f'{B("Why is it called right-sizing?")} Because it is the same idea as buying clothes: you fit the size to the person and do not buy the largest size and hope. The name matches the core concept, because most servers are bought for the worst day and then run at a small part of their power on all the other days. In practice many fleets run at 10 to 30 percent of their capacity. {B("What is autoscaling, in the same picture?")} It is a tailor who adjusts the size every hour.'))
parts.append(img('sbs_66_rightsize.png', 'Diagram 3: Fixed capacity for the peak wastes money, autoscaled capacity follows the load.', '<b>How to read Diagram 3:</b> First, the blue line is the real load during a day, low at night and high at lunch and dinner. Second, the red dashed line is fixed capacity bought for the highest peak, and the gap under it is money paid for nothing. Third, the green steps are autoscaled capacity, which grows before the rush and shrinks after it. Fourth, the rule at the bottom is to measure first and commit later.'))
parts.append(p('A short method works for almost every team. <b>Measure</b> real use for two weeks: the average and the peak of CPU, memory, disk and network for each service. <b>Remove</b> what is idle. <b>Shrink</b> what is oversized, one step at a time, and watch the latency. <b>Scale automatically</b> what changes during the day (this is the autoscaling from Steps 5 and 8). <b>Schedule</b> what is not needed at night, such as staging and test clusters. Only <b>after</b> that, <b>commit</b> to the steady base that remains. A common mistake is to buy a three-year commitment on a size that was later found to be too big, and so lock in the waste.'))

parts.append(h2('Pricing models'))
parts.append(p('The same virtual server can be bought in three main ways, and the price per hour differs a lot. The percentages below are only a rough guide, because every provider and every region has its own price list.'))
parts.append(img('sbs_65_pricing.png', 'Diagram 4: On-demand, commitment and spot pricing for the same server (illustrative).', '<b>How to read Diagram 4:</b> First, <b>on-demand</b> is the full price with no promise, so it fits spikes and new workloads. Second, a <b>commitment</b> (a reserved instance or savings plan) is a promise to use a steady amount for one or three years, in return for a lower price, so it fits the base load. Third, <b>spot</b> capacity is spare machines at a deep discount that the provider can take back with a short warning, so it fits workers that can be restarted. Fourth, the best bill mixes all three.'))
parts.append(table(['Model', 'How you pay', 'Rough price compared with on-demand', 'Risk', 'FoodTown use'], [
    ['On-demand', 'By the second or hour, no promise.', '100 percent', 'None, but the highest price.', 'Peaks, new services, anything unsure.'],
    ['Commitment', 'A fixed hourly amount for 1 or 3 years.', 'About 60 to 70 percent', 'You pay even if you use less.', 'The always-on base: databases and a core set of app servers.'],
    ['Spot', 'Spare capacity, a low price.', 'About 20 to 40 percent', 'Can be taken back at short notice.', 'Queue workers (Step 7), image processing, test runners.'],
    ['Serverless', 'Per request and per millisecond of code.', 'Cheap when idle, costly when constant', 'Cost grows with traffic, and long jobs do not fit.', 'Rare, spiky jobs such as a nightly report or a webhook.'],
    ['Free tier and credits', 'A free amount each month, for learning.', 'Free until the limit', 'Ends suddenly, and a bill appears.', 'Experiments only, never production.'],
]))
parts.append(p(f'{B("Software or hardware?")} A commitment is a <b>contract</b> (paper), a spot instance is a piece of spare <b>hardware</b> that the provider has not sold, and serverless is <b>software</b> that the provider starts on its own hardware only when a request arrives. {B("Why is it called spot?")} Because the price is set by a market for spare capacity, like the "spot market" for goods that are sold for immediate delivery at today\'s price, and not by a contract for the future. The name matches the core concept: you buy the machine <i>on the spot</i>, and you can lose it just as fast.'))

parts.append(h2('The cost of each extra nine'))
parts.append(p('Reliability, security and speed all cost money, and the cost is not linear. Step 12 chose two zones and a second region. This is the place to put a price on that choice. Each extra "nine" of availability roughly means doubling something: another copy of the servers, another copy of the data, another team on call. A design that promises 99.9 percent can live in one region. A design that promises 99.99 percent needs a second region, a tested failover and a larger team. FoodTown must decide how much each hour of downtime really costs the business, and buy only that much protection.'))
parts.append(table(['Availability goal', 'Downtime allowed per month (about)', 'What it usually needs', 'Cost level (relative)'], [
    ['99 percent', '7 hours', 'One server and backups.', '1x'],
    ['99.9 percent', '43 minutes', 'Several servers across zones, automatic recovery.', '2x to 3x'],
    ['99.99 percent', '4 minutes', 'Two regions, tested failover, 24 hour on-call.', '5x to 10x'],
    ['99.999 percent', '26 seconds', 'Several regions, active in all, special design.', '20x and more'],
]))
parts.append(p('The right choice for a food-delivery app is usually 99.9 percent for ordering and a lower goal for less important parts, such as order history or photos. This is called <b>tiering</b>: not every part deserves the same price. The payment and order service get the strongest protection, the menu images can recover in an hour, and the analytics job can wait until the morning. Security follows the same logic. The controls of Steps 3 and 11 (encryption, secrets, a web firewall, audits) are not optional, but their depth should match the value of what they protect, and compliance duties such as card-data rules set a minimum that must be paid in any case.'))

parts.append(h2('Keeping the freedom to move'))
parts.append(p('One more cost is hidden: the cost of <b>leaving</b>. Each provider offers special services, such as its own queue, its own database and its own function runner. They save work now. They also make the system depend on one provider, so that a move later means rewriting parts of the code. This is called <b>vendor lock-in</b>.'))
parts.append(p(f'{B("Why is it called lock-in?")} Because it works like a lock on a door: it is easy to walk in and hard to walk out. The name matches the core concept, since the effort to leave grows with every provider-only service you adopt. Lock-in is not always bad. A small team that moves fast on one provider often wins. The mistake is to become locked in by accident, without ever deciding. {B("What is multi-cloud?")} It means using more than one provider. It gives a negotiating position and some safety, but it adds a lot of work and cost, because every skill, tool and rule must be learned twice.'))
parts.append(table(['Choice', 'What you gain', 'What you pay', 'When it makes sense'], [
    ['One provider, provider-only services', 'Speed, less to run, deep integration.', 'Hard to leave, less negotiating power.', 'Small and medium teams, early products.'],
    ['One provider, open standards', 'Easier move later (containers, Kubernetes, PostgreSQL, Terraform).', 'Slightly more work now.', 'FoodTown: our default.'],
    ['Multi-cloud', 'Negotiating power, protection against one provider\'s outage.', 'Double the skills, tools, testing and cost.', 'Very large firms, strict rules, or special needs.'],
    ['Hybrid (cloud and own data center)', 'Control, steady cost for large steady loads, data placement rules.', 'Own hardware and people.', 'Large steady workloads, legal limits on where data lives.'],
]))
parts.append(p('FoodTown\'s rule is simple: use <b>open standards where they cost little</b> (containers, PostgreSQL, OpenTelemetry, Terraform) and accept a <b>provider-only service where it saves a lot</b> (for example a managed queue), but write the choice down. Keep a short <b>exit note</b> for each provider-only service: what it does, what the replacement would be, and roughly how long a move would take. A migration, if it ever comes, then follows the usual path: first inventory what runs, then move the least risky parts, run old and new side by side, and switch the traffic gradually, as in a canary release.'))

parts.append(h2('Our choice'))
parts.append(p('FoodTown adopts a small cost routine. Every resource is <b>tagged</b> by owner, service and environment, and untagged resources are reported every week. A <b>monthly review</b> looks at the top cost lines and the <b>cost per delivered order</b>. Budgets send an alert at 80 percent, and an anomaly alert catches a sudden daily jump. Compute is <b>right-sized</b> after two weeks of measurement and <b>autoscaled</b>. The steady base (the databases and a core set of app servers) is covered by a <b>commitment</b>, queue workers run on <b>spot</b> capacity, and the rest is on-demand. Staging is switched off at night. Static files go through the <b>CDN</b>, cold data moves to cheaper storage by <b>lifecycle rules</b>, and traces are sampled. Reliability is <b>tiered</b>: checkout and payment aim for 99.9 percent with two regions, and less critical parts accept a lower goal. The design uses <b>open standards</b>, with a written exit note for each provider-only service.'))
parts.append(table(['Need', 'Choice', 'Why it is enough', 'What would change it'], [
    ['See who spends what', 'Mandatory tags and a cost dashboard', 'Every line has an owner.', 'Many teams: formal chargeback.'],
    ['Know if cost is healthy', 'Unit cost per delivered order', 'Separates growth from waste.', 'New business lines: a unit cost for each.'],
    ['Stop paying for idle capacity', 'Right-size, autoscale, schedule', 'Matches capacity to real load.', 'Very steady load: more commitments.'],
    ['Lower the price per hour', 'Commitment for the base, spot for workers', 'Large saving with small risk.', 'Uncertain growth: shorter commitments.'],
    ['Control data and logs', 'CDN, lifecycle rules, sampling', 'Targets the hidden lines.', 'New regions: review egress again.'],
    ['Avoid a trap', 'Open standards and exit notes', 'Keeps a move possible.', 'A strict rule on data placement: hybrid.'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Where it belongs'], [
    ['Every cost line has an owner and is reviewed each month.', 'Real prices change, so the numbers here must be checked against the provider\'s price list.', 'Your own price check, every quarter'],
    ['Idle capacity is removed and the base is bought at a discount.', 'People cost (on-call, reviews, maintenance) is not in the cloud bill.', 'Team planning, outside this series'],
    ['Reliability is bought in tiers, not everywhere.', 'Business questions such as pricing of delivery fees and restaurant commissions.', 'Product and finance, outside this series'],
    ['The design can still move to another provider.', 'Rare topics such as machine learning recommendations, a full data warehouse and mobile client design are not part of this problem.', 'Their own Projects (see the final review)'],
]))

parts.append(h2('The final review: what the fourteen steps built'))
parts.append(p('This is the last note of the problem, so it ends with a look back. The question for a design review is always the same: for every requirement, is there a part of the system that meets it, and for every part, is there a requirement that needs it? Here is the whole FoodTown system in one picture, with the step that added each layer.'))
parts.append(img('sbs_68_final.png', 'Diagram 5: FoodTown at the end of Step 14.', '<b>How to read Diagram 5:</b> First, customers reach the system through DNS and a CDN, then a load balancer with a web firewall. Second, requests go to services that run in a Kubernetes cluster spread over three zones. Third, the services use a cache and search, a primary database with replicas, and object storage. Fourth, a queue and workers take the slow jobs. Fifth, the bands below show what protects all of it: a second region, the pipeline and monitoring, the security and payment controls, and the cost routine of this step.'))
parts.append(table(['Step', 'Problem it met', 'Main answer', 'Where we paid for it'], [
    ['1', 'We need a first working system.', 'One server, one database, a clear list of requirements.', 'Almost nothing, but no safety.'],
    ['2', 'Customers must reach it.', 'Cloud VM, DNS, firewall, HTTPS.', 'A small monthly bill.'],
    ['3', 'Not everyone may do everything.', 'Login, permissions, a clean API.', 'Engineering time.'],
    ['4', 'Reads are slow.', 'Indexes and caching.', 'Memory for the cache.'],
    ['5', 'One server cannot take the traffic.', 'Load balancer, stateless servers, scale out.', 'More servers.'],
    ['6', 'The database is the limit.', 'Replication and sharding.', 'Replicas and a harder design.'],
    ['7', 'Slow jobs and bursts.', 'Queues, workers, rate limits.', 'Workers (good for spot).'],
    ['8', 'One codebase is too big.', 'Containers, Kubernetes, services.', 'Cluster and platform work.'],
    ['9', 'Heavy content.', 'Object storage, CDN, search.', 'Storage and egress.'],
    ['10', 'Where is my food?', 'Real-time tracking.', 'Long-lived connections.'],
    ['11', 'Money must be safe.', 'Payments, idempotency, hardening.', 'Compliance and audits.'],
    ['12', 'Things fail.', 'Zones, a second region, disaster recovery.', 'A second copy of nearly everything.'],
    ['13', 'Changes cause outages.', 'Pipeline, tests, canary, observability, code for servers.', 'Tools and data volume.'],
    ['14', 'What does it all cost?', 'Cost visibility, right-sizing, pricing models, tiers.', 'A small routine that saves a lot.'],
]))
parts.append(p('A coverage review of this kind is also useful in an interview. The Master Outline lists every topic of the series with a status, and each Step note opens with a table of the topics it uses, so the coverage can be checked step by step: a topic that appears in no Step table is not yet used in this problem. Many topics (for example machine learning, a data warehouse or a mobile client) do not belong to a food-delivery backend, and they are meant to be used in other problems of the series, which give every topic a place to be applied. A reader who can explain why each of the fourteen answers exists, and what it costs, has understood the main skill of system design: <b>every part is a trade-off, and the trade-off must be chosen on purpose.</b>'))

parts.append(h2('The request flow now'))
parts.append(table(['Step', 'What happens', 'Who does it'], [
    ['1', 'A customer opens the app. DNS finds the nearest entry point, and the CDN serves images and menus from a nearby cache.', 'DNS, CDN'],
    ['2', 'The request reaches the load balancer and the web firewall, which block bad traffic and pick a healthy server.', 'Load balancer, WAF'],
    ['3', 'The order service checks the login, saves the order and asks the payment service to charge the card once, using an idempotency key.', 'Order and payment services'],
    ['4', 'The order is put on a queue. Workers on cheap spot capacity assign a courier and send notifications.', 'Queue, workers'],
    ['5', 'The tracking service streams the courier position to the customer.', 'Tracking service'],
    ['6', 'Data is written to the primary database and copied to replicas and to the second region.', 'Database, replication'],
    ['7', 'Metrics, logs and traces flow to monitoring, and a cost tag on each resource sends its spend to the cost dashboard.', 'Observability, cost tools'],
]))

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
    ['10', 'Where is my food?', 'Real-time tracking', 'Written'],
    ['11', 'Money', 'Payments, idempotency, security hardening', 'Written'],
    ['12', 'When things fail', 'Multiple zones and disaster recovery', 'Written'],
    ['13', 'Shipping safely', 'CI/CD, testing, monitoring, infrastructure as code', 'Written'],
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Written'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. The bill doubled this month, but orders tripled. Is that good or bad? Which number do you compute to answer, and why is the total alone not enough?<br>2. Explain egress. Give two design choices from earlier steps that lower it and one that raises it.<br>3. FoodTown runs databases all year, queue workers only when orders arrive and a test cluster during a load test. Match each to on-demand, commitment or spot, and explain the risk of each choice.<br>4. A manager asks for 99.999 percent availability for the whole app. What do you answer? Use tiering and the cost of each extra nine.<br>5. Choose any one provider-only service in FoodTown and write its exit note: what it does, what could replace it and how a move would be done safely.'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 14</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
