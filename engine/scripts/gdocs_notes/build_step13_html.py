"""Builds the HTML of Step 13 (shipping safely) for the Project series.

Output: step13.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-yzngzuumqfhe.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step13.html'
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
parts.append('<h1>Step 13: Shipping Safely. CI/CD, Testing, Monitoring and Infrastructure as Code</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 13 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Fundamentals or Operations). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.1.5', 'Build, CI/CD and release management: the automatic path from a code change to production.'),
    ('Fundamentals', '1.14.1', 'The testing pyramid and unit tests: many fast, cheap checks at the base.'),
    ('Fundamentals', '1.14.2', 'Integration and contract tests: prove that the parts really work together.'),
    ('Fundamentals', '1.14.4', 'Load, stress, spike and soak tests: find the breaking point before the customers do.'),
    ('Fundamentals', '1.14.6', 'Canary releases, shadow traffic and feature flags: test safely in production.'),
    ('Fundamentals', '1.14.8', 'CI/CD test automation, flaky tests and quality gates: stop a bad change early.'),
    ('Fundamentals', '1.15.5', 'Infrastructure as code and GitOps: servers built from reviewed files, not clicks.'),
    ('Fundamentals', '1.15.6', 'CI/CD and deployment strategies on the cloud: blue-green, rolling and canary.'),
    ('Operations', '2.7.1', 'Metrics: numbers over time, and the RED and USE methods.'),
    ('Operations', '2.7.2', 'Structured logging and correlation IDs: follow one request through many services.'),
    ('Operations', '2.7.3', 'Distributed tracing: see the path and the slow step of one request.'),
    ('Operations', '2.7.4', 'SLIs, SLOs and error budgets: turn "good enough" into a number that drives decisions.'),
    ('Operations', '2.7.5', 'Safe deployments and deep versus shallow health probes: release without downtime.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 12 FoodTown can lose a whole building and keep serving orders, and it has a tested way back from the loss of a region. The hardware side is now strong. This step looks at the weakest part that is left, and it is not a machine: it is <b>us</b>. Most big outages are not caused by a fire or a cut cable. They are caused by a change that somebody made.'))
parts.append(p('Here is the danger. It is Friday at 6 pm, an hour before the dinner rush. A developer copies a new version of the order service to the servers by hand, one server after the other, and changes a setting in the console on the way. One server gets the new file, one is forgotten, and a database password has a typo. For forty minutes some customers see "payment failed". Nobody notices until a customer posts a complaint online, because no dashboard shows the failure and no alert wakes anyone. The fix is another hand copy, done in a hurry. In 2012 the trading firm Knight Capital lost about 440 million dollars in less than an hour after a manual release left old code on one of its eight servers. The lesson is the same at every size: a manual release plus a blind system is an accident waiting for a busy evening.'))
parts.append(p(f'{B("Key idea:")} make every change travel the <b>same automatic path</b>, and make the system <b>able to tell us how it feels</b>. First, put the code in one place and build and test it on every change: this is <b>continuous integration</b>. Second, release through a <b>pipeline</b> with gates, so that a failed check stops the change and a bad release can be rolled back in minutes. Third, release to a few users first, with a <b>canary</b> or a <b>feature flag</b>. Fourth, build the servers from <b>code</b>, not from clicks, so that every region is the same. Fifth, add <b>metrics, logs and traces</b> and a few clear <b>SLOs</b>, so that the system calls for help before the customer does.'))

parts.append(h2('What breaks in Step 12'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['A release breaks checkout for part of the customers', 'Files are copied by hand and one server is missed.', 'An automatic pipeline that deploys all servers the same way.', 'The delivery pipeline'],
    ['A bug that a test would catch reaches customers', 'There are few automatic tests, and they run only sometimes.', 'Tests on every change, with a gate.', 'Tests that earn trust'],
    ['The first sign of trouble is a customer complaint', 'There are no dashboards and no alerts.', 'Metrics, logs, traces and alerts on an SLO.', 'Seeing inside the system'],
    ['A bad release hurts every customer at once', 'The new version goes to everyone together.', 'Canary release, feature flags, quick rollback.', 'Releasing without fear'],
    ['The second region is slightly different from the first', 'Servers were set up by hand, at different times.', 'Infrastructure as code with a plan and an apply step.', 'Infrastructure as code'],
    ['Nobody knows how many errors are acceptable', 'There is no target, so every error feels equal.', 'SLIs, SLOs and an error budget.', 'Seeing inside the system'],
    ['The same outage happens twice', 'Lessons are not written down or turned into checks.', 'Blameless review and a new automatic test or alert.', 'Seeing inside the system'],
]))

parts.append(h2('How shipping software grew up'))
parts.append(p('A short history shows why these tools look the way they do. In the 1990s most teams shipped software in big releases, a few times a year, after a long "integration phase" in which everyone merged months of work and found that the parts did not fit. The term <b>continuous integration</b> was used by Grady Booch in 1991 and made popular by Kent Beck\'s Extreme Programming in the late 1990s: merge small changes many times a day, and build and test each one. The first widely used server for this was CruiseControl, made at ThoughtWorks in 2001. Hudson, created by Kohsuke Kawaguchi around 2004, grew into <b>Jenkins</b> after a fork in 2011 and became the default for a decade.'))
parts.append(p('The next step was to automate the release itself. In 2010 Jez Humble and David Farley published the book <i>Continuous Delivery</i>, which gave the pipeline its modern shape. In 2009 two engineers at Flickr, John Allspaw and Paul Hammond, gave a famous talk titled "10+ Deploys per Day", and in the same year Patrick Debois organised the first DevOps days in Belgium. The word <b>DevOps</b> joined <i>development</i> and <i>operations</i>, two teams that had been kept apart, with one idea: the people who write the code also share the duty of running it. Then came tools that describe servers as files: Puppet in 2005, Chef in 2009, AWS CloudFormation in 2011 and Terraform in 2014. Google published its <i>Site Reliability Engineering</i> book in 2016, which spread the words SLO and error budget. These dates come from memory and are given as history, so check the original sources before quoting them.'))

parts.append(h2('The delivery pipeline'))
parts.append(p('The tool that carries a change from a developer\'s laptop to production is a <b>pipeline</b>. It is a list of stages, and a change moves forward only if it passes every stage. <b>Continuous integration</b> (CI) covers the first half: every change is merged into the main branch often, and a server builds it and runs the tests at once. <b>Continuous delivery</b> (CD) means that every change that passes is always ready to release, and a person presses the button. <b>Continuous deployment</b> goes one step further: a change that passes every gate is released to production with no button at all. By this I mean that the same letters, CD, can describe both, so a team should say which one it has.'))
parts.append(p(f'{B("Why is it called a pipeline?")} The word comes from the oil and gas pipes that move a product from one place to another in one direction, with valves along the way. The name fits the core concept: work flows one way, from commit to production, and each gate is a valve that can close. {B("Why is it called continuous integration?")} Because the old way was to integrate once, at the end, and the new way is to integrate all the time, in small pieces.'))
parts.append(p(f'{B("Software or hardware?")} The pipeline is <b>software</b>: a file in the repository that lists the stages, and a tool such as GitHub Actions, GitLab CI or Jenkins that reads it. The work is done on <b>hardware</b>, machines called <b>runners</b> or build agents, that start clean for every job. A real-life picture is a car assembly line with checkpoints: a car that fails the brake test is pulled off the line, and no worker has to remember to check.'))
parts.append(img('sbs_59_pipeline.png', 'Diagram 1: The delivery pipeline with three gates and a rollback.', '<b>How to read Diagram 1:</b> First, a developer pushes a commit. Second, the pipeline builds the code and runs the fast tests. Third, it packages the result as a container image and scans it. Fourth, it deploys to a staging copy and runs the integration and smoke tests. Fifth, it releases to production, first as a canary. At each gate a failure stops the release and tells the author, and if production still goes wrong, a rollback redeploys the last good version.'))
parts.append(table(['Stage', 'What it does', 'How long it should take', 'It fails when'], [
    ['Commit and review', 'Code is pushed to a branch and a teammate reads it.', 'Minutes to hours', 'The reviewer finds a mistake or the change is too big.'],
    ['Build and unit test', 'Compile the code and run the fast tests.', 'Under 5 minutes', 'A test fails or the code does not compile.'],
    ['Package and scan', 'Make a container image, scan it for known weaknesses, sign it.', 'A few minutes', 'A serious weakness is found in a library.'],
    ['Deploy to staging', 'Run the new version in a copy of production.', 'A few minutes', 'The service does not start or the health check fails.'],
    ['Integration and smoke tests', 'Test the real database, queue and a few key paths.', '5 to 15 minutes', 'A key flow such as checkout fails.'],
    ['Canary in production', 'Send a small share of traffic to the new version and watch.', '10 to 30 minutes', 'Errors or latency are worse than the old version.'],
    ['Full rollout', 'Move all traffic and keep the old version ready.', 'Minutes', 'An alert fires, and the pipeline rolls back.'],
]))
parts.append(p('Two habits make the pipeline work. First, <b>build once and promote the same artifact</b>: the container image that passed the tests is the same image that goes to production, with only the settings changed, so nothing new appears at the last moment. Second, <b>keep it fast</b>. A pipeline that takes an hour is skipped or worked around, so the first stages must finish in minutes and the slow ones run in parallel.'))

parts.append(h2('Tests that earn trust'))
parts.append(p('A pipeline is only as good as its tests. Tests are small programs that check that the code still does what we expect. If the team does not trust the tests, it stops looking at them, and the pipeline becomes decoration. The usual guide is the <b>testing pyramid</b>, a picture made popular by Mike Cohn in his 2009 book <i>Succeeding with Agile</i>.'))
parts.append(p(f'{B("Why is it called a pyramid?")} Because of the shape of the right mix. A pyramid is wide at the bottom and narrow at the top, and so is a healthy set of tests: <b>many</b> small, fast tests at the bottom, <b>some</b> in the middle and <b>few</b> big, slow ones at the top. If you turn the shape upside down you get the "ice-cream cone", a team that tests mostly by hand or with slow browser scripts, and gets slow, flaky and costly results.'))
parts.append(img('sbs_60_pyramid.png', 'Diagram 2: The testing pyramid.', '<b>How to read Diagram 2:</b> First, look at the wide green base: unit tests check one function or class in milliseconds, with fake neighbours called <b>test doubles</b> (that is, stand-ins such as a fake payment gateway). Second, look at the yellow middle: integration tests use a real database or a real queue. Third, look at the red top: end-to-end tests drive the whole app like a customer. The higher the layer, the fewer tests it should have, because each one is slower and breaks more easily.'))
parts.append(table(['Kind of test', 'What it checks', 'FoodTown example', 'Speed', 'Run when'], [
    ['Unit', 'One piece of logic, with fakes for the neighbours.', 'The delivery fee is calculated correctly for a 6 km order.', 'Milliseconds', 'Every commit'],
    ['Integration', 'Our code with a real database, cache or queue.', 'An order is saved in a real database started for the test and then read back.', 'Seconds', 'Every commit or merge'],
    ['Contract', 'The promise between two services stays true.', 'The order service and the payment service agree on the fields of a payment request.', 'Seconds', 'Every commit'],
    ['End-to-end and smoke', 'A whole journey through the real system.', 'Open the app, add a dish, pay with a test card, see the order.', 'Minutes', 'Before release and after release'],
    ['Load and stress', 'How the system behaves under heavy traffic.', 'Ten times the normal lunch rush for 30 minutes.', 'Minutes to hours', 'Before big events and every month'],
    ['Soak', 'Whether it leaks memory or slows down over a long time.', 'Normal traffic for 24 hours.', 'Hours', 'Every few weeks'],
]))
parts.append(p('Three ideas deserve a closer look. A <b>contract test</b> solves a problem of Step 8: when the system is split into services, a change in one can silently break another. With a tool such as Pact, which began around 2013 at an Australian property website, the consumer writes down what it expects, the provider checks it on every build, and a breaking change is caught before release. <b>Testcontainers</b>, a library from around 2015, starts a real database in a container for the length of a test, so integration tests use the real thing and not a fake that behaves differently. And a <b>load test</b> uses a tool such as k6 or JMeter to send fake customers at the system and watch where it bends: a <b>stress</b> test pushes beyond the limit to see how it fails, a <b>spike</b> test sends a sudden burst, like the lunch rush of Step 7, and a <b>soak</b> test runs for hours to expose slow leaks.'))
parts.append(p('The enemy of a good suite is the <b>flaky test</b>: a test that sometimes fails for no reason, for example because it depends on the clock or on the order of other tests. A flaky test teaches people to press "retry" and ignore red, which is exactly how a real failure slips through. The rule is simple: when a test is flaky, fix it or delete it within days, and never leave it to cry wolf. The pipeline also enforces <b>quality gates</b>, rules such as "all tests pass", "the new code is covered by tests" and "no serious weakness in a library". A gate that nobody may skip is worth more than a rule that everybody remembers.'))

parts.append(h2('Releasing without fear'))
parts.append(p('Even with good tests, some bugs show up only with real customers and real data. So the last line of defence is to release in a way that limits the damage and is easy to undo. There are four common ways.'))
parts.append(p(f'{B("Why is it called a canary release?")} For many years coal miners took a canary down the mine, because the small bird showed the effects of poisonous gas before the men did. When the canary fell ill, the miners left. A <b>canary release</b> uses the same idea: send the new version to a small share of users first, let them be the early warning, and watch the numbers. The name fits the core concept, because the first few users take a little risk so that the rest take none. {B("Why is it called blue-green?")} Because the two identical environments are given two colours, so that people can say "blue is live, green is the new one". The names are only labels, chosen because colours are neutral and do not say which one is "old" or "new".'))
parts.append(img('sbs_61_canary.png', 'Diagram 3: A canary release sends 5 percent of traffic to the new version.', '<b>How to read Diagram 3:</b> First, customers reach the load balancer. Second, the load balancer sends 95 percent of requests to the stable version and 5 percent to the canary. Third, a monitor compares error rate and latency of the two versions for a few minutes. Fourth, if the canary is healthy, the share grows to 25, 50 and then 100 percent. Fifth, if it is worse, the load balancer sends all traffic back to the stable version, and only 5 percent of customers saw the problem.'))
parts.append(table(['Strategy', 'How it works', 'Good for', 'Watch out for'], [
    ['Rolling update', 'Replace servers a few at a time (the Kubernetes default, Step 8).', 'Simple, no extra capacity', 'Two versions run together for a while, so they must be compatible.'],
    ['Blue-green', 'Build a full second environment, test it, then switch all traffic at once.', 'Instant switch and instant rollback', 'Double the servers during the switch, and the database must work with both versions.'],
    ['Canary', 'Send a small share to the new version and grow it if the metrics stay healthy.', 'Catching problems that tests miss', 'Needs good metrics, otherwise you are blind.'],
    ['Feature flag', 'Ship the code turned off and enable it for chosen users with a switch.', 'Separating "deployed" from "released"', 'Old flags pile up, so remove them after the launch.'],
    ['Shadow traffic', 'Copy real requests to the new version and ignore its answers.', 'Testing a big change with no risk to users', 'Do not repeat side effects such as charging a card.'],
]))
parts.append(p('Two details save many teams. The first is the <b>database</b>. A rollback of code is easy, but a rollback of data is not, so every database change is done in small steps that work with both the old and the new code: first <i>add</i> the new column, then change the code to use it, and only later <i>remove</i> the old column. This is called the "expand and contract" pattern. The second is the <b>health probe</b>. A <b>shallow</b> probe answers "is the process alive?" and a <b>deep</b> probe answers "can it really serve an order?", for example by checking the database connection. During a release the load balancer should send traffic only to servers that pass the deep probe, and a server that is slow to start must not be killed by an impatient shallow probe.'))

parts.append(h2('Infrastructure as code'))
parts.append(p('So far we have shipped the application. The servers, networks and databases under it also change, and if people change them with clicks in a web console, nobody can say who changed what or why. This is sometimes called "ClickOps". It causes the problem we saw in Step 12: the second region was built months after the first, by different hands, so it is slightly different. When the disaster comes, the difference is the thing that bites.'))
parts.append(p(f'{B("Why is it called infrastructure as code?")} Because we describe the infrastructure (that is, the servers, networks, databases and load balancers) in <b>text files</b> that are treated like program code: stored in Git, reviewed by a teammate, tested and applied by a tool. The word <i>infrastructure</i> comes from the Latin <i>infra</i>, "below", and <i>structura</i>, "a building": the structure underneath. The name matches the core concept, because the files, not a person\'s memory, are the source of truth. The related idea <b>GitOps</b>, named by Alexis Richardson of Weaveworks in 2017, goes one step further: Git is the only way to change production, and a tool inside the cluster keeps the real state equal to what Git says.'))
parts.append(p(f'{B("Software or hardware?")} The files and the tool are <b>software</b>. What they create is both: virtual machines, networks and load balancers that the cloud provider builds on its <b>hardware</b>, or, in a private data center, real racks that the same description can order and configure. A real-life picture is the blueprint and the building permit of a house: nobody builds from memory, and a change to the building starts as a change to the drawing.'))
parts.append(img('sbs_63_iac.png', 'Diagram 4: Infrastructure as code builds both regions from the same reviewed files.', '<b>How to read Diagram 4:</b> First, an engineer changes the files and opens a pull request. Second, the tool shows a <b>plan</b>: a list of what it would create, change or delete. A teammate reads the plan and approves it. Third, the <b>apply</b> step builds the real resources in the cloud account. Fourth, Region 2 is built from the very same files as Region 1, so the two stay the same. Fifth, if someone changes something by hand, the next plan shows the difference, called <b>drift</b>, and it is corrected.'))
parts.append(table(['Idea', 'Plain meaning', 'Example'], [
    ['Declarative', 'You describe the end state, and the tool works out the steps.', '"There must be 3 app servers and 1 database in each zone."'],
    ['Plan before apply', 'See the exact changes before anything is touched.', 'The plan says "1 to add, 1 to change, 0 to destroy".'],
    ['State', 'The tool remembers what it built, in a file stored safely and locked during use.', 'A remote state file in a locked storage bucket.'],
    ['Modules', 'Reusable building blocks so that every environment is built the same way.', 'One "service" module used for the order, menu and payment services.'],
    ['Environments', 'Development, staging and production built from the same code with different settings.', 'Staging uses small servers, production uses large ones.'],
    ['Drift detection', 'Find and fix changes that bypassed the code.', 'A nightly plan that must show "no changes".'],
]))
parts.append(table(['Tool', 'Type', 'Year it appeared', 'Notes'], [
    ['Puppet and Chef', 'Configure what runs inside a server', '2005 and 2009', 'Older tools, still found in many companies.'],
    ['AWS CloudFormation', 'Build resources on one cloud', '2011', 'Made by the provider, so new features arrive first.'],
    ['Terraform', 'Build resources on many clouds', '2014', 'The most widely used; the files use a simple language called HCL.'],
    ['Pulumi', 'Same job, but written in a normal language such as Python', 'Around 2018', 'Good for teams who want loops and tests in code.'],
    ['Kubernetes manifests and Helm', 'Describe what runs inside a cluster', '2014 and 2015', 'Step 8 already used them; GitOps tools apply them from Git.'],
]))
parts.append(p('Two safety rules go with infrastructure as code. First, secrets such as passwords never live in the files: they are kept in a secrets manager and only a reference is written (Step 11). Second, the pipeline applies changes, not a person\'s laptop, and the account that applies them has only the rights it needs. With these rules a whole new region, such as the second region of Step 12, can be built in hours by running the same code with a different region name.'))

parts.append(h2('Seeing inside the system'))
parts.append(p('Now the system ships safely, but we still need to know when it hurts. A system that is working inside is not enough, we need to be able to <b>ask it questions</b>. This ability is called <b>observability</b>. The word comes from control theory, where the engineer Rudolf Kalman defined it around 1960 as how well you can tell the inside state of a machine from its outputs. For software the outputs are three kinds of signal, often called the three pillars.'))
parts.append(p(f'{B("Why is it called observability, and why monitoring is not the same?")} <b>Monitoring</b> watches for the failures we predicted, such as "the CPU is above 90 percent". <b>Observability</b> lets us investigate failures we did not predict, by asking new questions of the data, such as "why are only orders from one district slow?". The name matches the core concept because it is about how well we can <i>observe</i> the inside from the outside.'))
parts.append(photo('sbs_p10_monitoring_console.jpg', 'Real-life photo: an engineer at a monitoring console in the Deep Space Network operations area of NASA\'s Jet Propulsion Laboratory. Several screens show live status, so the team sees a problem while it is small. A production operations room for a food app looks much the same, with graphs and alerts on the screens (photo NASA/JPL-Caltech, public domain, via Wikimedia Commons).', 420))
parts.append(p(f'{B("Software or hardware?")} Observability is mostly <b>software</b>: small libraries inside the app that emit signals, an agent that collects them and a database and dashboard tool that store and show them. It runs on <b>hardware</b> of its own, which must be kept apart from the system it watches, so that a failure of one does not blind the other. A real-life picture is the dashboard of a car: the speed, the fuel gauge and the warning lights are not the engine, but without them you would learn about trouble only when you stop.'))
parts.append(img('sbs_62_observability.png', 'Diagram 5: Metrics, logs and traces, and what each is used for.', '<b>How to read Diagram 5:</b> First, the FoodTown services emit three signals. Second, <b>metrics</b> are numbers over time, cheap to keep and good for alerts. Third, <b>logs</b> are single events with details, used to find the error. Fourth, <b>traces</b> follow one request across all services and show where the time went. Fifth, alerts use the metrics, and when an alert fires the engineer opens the logs and traces to find the cause.'))
parts.append(table(['Signal', 'What it is', 'Good question to ask', 'Typical tool', 'Cost to keep'], [
    ['Metrics', 'Numbers sampled over time: counts, rates, delays.', 'Is the error rate rising right now?', 'Prometheus (started 2012) and Grafana (2014)', 'Low, because they are small.'],
    ['Logs', 'Time-stamped records of single events.', 'What exactly happened to order 9183?', 'Loki, Elasticsearch, a cloud log service', 'High, because they are large.'],
    ['Traces', 'The path and timing of one request through many services.', 'Which step made this checkout take 4 seconds?', 'OpenTelemetry, with Jaeger or Tempo to store', 'Medium; keep only a sample.'],
]))
parts.append(p('Each signal needs a small habit to be useful. For <b>metrics</b>, two checklists help. The <b>RED</b> method, from Tom Wilkie around 2015, is for services that answer requests: watch the <b>R</b>ate of requests, the <b>E</b>rrors and the <b>D</b>uration. The <b>USE</b> method, from Brendan Gregg around 2012, is for machines and resources: watch <b>U</b>tilisation, <b>S</b>aturation and <b>E</b>rrors. Google\'s book also names four "golden signals": latency, traffic, errors and saturation. For <b>logs</b>, write <b>structured</b> logs, that is, one line of JSON with named fields instead of free text, and put a <b>correlation ID</b> in every line. A correlation ID is a unique number given to a request at the edge and passed on to every service, so that one search shows the whole story of one order. For <b>traces</b>, the idea comes from Google\'s Dapper paper of 2010. The trace is a tree of <b>spans</b>, and each span is one step with a start and an end. Twitter\'s Zipkin (2012) and later Jaeger made it open source, and <b>OpenTelemetry</b>, formed in 2019 by merging two older projects, is now the common standard for emitting all three signals.'))
parts.append(p('Raw signals are not enough, because a graph does not say how good is good. This is the job of three linked ideas from Google\'s reliability practice. An <b>SLI</b> (service level indicator) is a measurement of what customers feel, such as "the share of checkout requests that succeed in under 800 milliseconds". An <b>SLO</b> (service level objective) is the target for it, such as "99.9 percent over 30 days". The <b>error budget</b> is the room that is left: with a target of 99.9 percent, 0.1 percent of requests, or about 43 minutes of full outage a month, may fail. While the budget is healthy the team ships new features fast. When the budget is almost spent, the team slows down and works on reliability. This turns an old argument between "ship faster" and "be safer" into a number that both sides accept.'))
parts.append(table(['Term', 'Plain meaning', 'FoodTown value (illustrative)'], [
    ['SLI', 'A measurement of what the customer feels.', 'Share of order submissions that succeed in under 800 ms.'],
    ['SLO', 'The target for the SLI over a period.', '99.9 percent in every 30 days.'],
    ['Error budget', 'The failures the SLO still allows.', 'About 0.1 percent of orders, roughly 43 minutes of full outage a month.'],
    ['Burn-rate alert', 'An alert when the budget is used up too fast.', 'Page the on-call person if a month of budget would be gone in 2 days.'],
    ['MTTD', 'Mean time to detect a problem.', 'Under 5 minutes, because an alert fires before customers write.'],
    ['MTTR', 'Mean time to recover from a problem.', 'Under 30 minutes, helped by canary rollback and runbooks.'],
]))
parts.append(p('Two last habits turn the signals into learning. An <b>alert</b> should wake a person only for something that needs action now and that customers feel, so we alert on the SLO and not on every high CPU number; too many false alarms make people ignore the real one, which is called <b>alert fatigue</b>. And after every serious incident the team writes a <b>blameless post-incident review</b>, a practice John Allspaw promoted at Etsy around 2012: ask "how did the system let this happen?" and not "who did it?", and turn each finding into a new test, alert or runbook step. A team that punishes the person hides the next problem.'))

parts.append(h2('Our choice'))
parts.append(p('For FoodTown we choose the smallest set that closes the gaps. All code lives in Git and every change goes through a <b>pull request</b> with a review. A <b>CI/CD pipeline</b> builds, tests, scans and packages one container image and promotes that same image through staging to production. The tests follow the <b>pyramid</b>: many unit tests, contract tests between the order, payment and courier services, integration tests with Testcontainers, and a few end-to-end smoke tests of the checkout. A monthly <b>load test</b> at ten times the lunch rush guards the Step 7 limits. Production releases use a <b>canary</b> at 5, 25 and then 100 percent, with <b>feature flags</b> for risky features and an automatic <b>rollback</b> when the error rate or latency is worse than the stable version. All servers, networks and databases in both regions come from <b>Terraform</b> files applied by the pipeline, with a nightly drift check. For observability we use <b>OpenTelemetry</b> in every service, <b>Prometheus and Grafana</b> for metrics, structured logs with a <b>correlation ID</b> and sampled traces, and <b>SLOs</b> for checkout and tracking with burn-rate alerts to the on-call engineer.'))
parts.append(table(['Need', 'Choice', 'Why it is enough', 'What would change it'], [
    ['Release the same way every time', 'One pipeline, one image promoted through stages', 'Removes hand copying and forgotten servers.', 'Many teams: a shared platform team and templates.'],
    ['Catch bugs before customers', 'Test pyramid with quality gates', 'Fast feedback and few flaky tests.', 'Strict regulation: add more security and data tests.'],
    ['Limit the damage of a bad release', 'Canary, feature flags, rollback', 'At most 5 percent of users see a bad version.', 'Very high traffic: shadow traffic and finer steps.'],
    ['Make regions identical', 'Terraform with plan, apply and drift checks', 'Region 2 is a copy of Region 1.', 'Many clusters: GitOps controllers.'],
    ['Know about problems first', 'Metrics, logs, traces and SLO alerts', 'MTTD under 5 minutes.', 'Large cost of logs: sample and shorten retention.'],
    ['Learn from incidents', 'Blameless reviews with follow-up tasks', 'The same outage does not return.', 'Never skip this step.'],
]))

parts.append(h2('The request flow now'))
parts.append(table(['Step', 'What happens', 'Who does it'], [
    ['1', 'A developer opens a pull request with a code change. A teammate reviews it.', 'Developer, reviewer'],
    ['2', 'The pipeline builds the code and runs the unit and contract tests. A failure stops the change here.', 'CI runner'],
    ['3', 'It builds one container image, scans it for weaknesses and signs it.', 'CI runner, image scanner'],
    ['4', 'It deploys the image to staging and runs the integration and smoke tests against real parts.', 'Pipeline, staging environment'],
    ['5', 'In production it releases a canary to 5 percent of traffic and compares errors and latency with the stable version.', 'Pipeline, load balancer, metrics'],
    ['6', 'If the numbers are healthy the share grows to 100 percent. If not, traffic goes back to the old version automatically.', 'Pipeline, load balancer'],
    ['7', 'All the while, metrics, logs and traces flow to the monitoring system. If the SLO burns too fast, the on-call engineer is paged with a link to the right dashboard and runbook.', 'OpenTelemetry, Prometheus, on-call engineer'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Which step handles it'], [
    ['Every release follows one automatic, tested path.', 'The monthly cloud bill is large and nobody has looked at it closely.', 'Step 14'],
    ['A bad release is caught by the canary or rolled back in minutes.', 'Some servers are bigger than they need to be, and logs and traces cost a lot to keep.', 'Step 14'],
    ['Both regions are built from the same code.', 'We have not checked the whole design against the full list of topics in the Master Outline.', 'Step 14'],
    ['Problems are seen by alerts before customers complain.', 'People still need to be on call, and that has a human cost.', 'Team practice, outside this series'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'What drives the cost', 'Illustrative size for FoodTown', 'How to keep it low'], [
    ['CI runners', 'Minutes of build and test time, and machines that wait.', 'A small share of the monthly bill.', 'Cache dependencies, run tests in parallel, stop old runs.'],
    ['Staging environment', 'A second, smaller copy of production that runs all the time.', 'A fraction of production, often 10 to 20 percent.', 'Switch it off at night, or build it on demand with the same code.'],
    ['Load testing', 'Temporary servers that create fake traffic.', 'A few hours each month.', 'Start the test servers only for the test.'],
    ['Metrics, logs and traces', 'Volume of data stored, and number of unique metric labels.', 'Can rival the cost of the servers if left unchecked.', 'Sample traces, drop noisy logs, keep detail for days and summaries for months.'],
    ['Canary capacity', 'A few extra servers during a release.', 'Very small.', 'Release in quiet hours when possible.'],
    ['People', 'On-call duty, reviews, writing tests and runbooks.', 'The largest cost in practice.', 'Automate the boring work, and share the duty fairly.'],
]))
parts.append(p('The sizes are illustrative, and real prices change, so check your provider\'s price list. Step 14 turns them into a full cost review. The limits to remember are these: tests show the presence of bugs, never their absence, so a green pipeline is a good sign and not a proof. A canary protects only if the metrics are good, so poor observability makes a canary useless. Infrastructure as code can destroy production as quickly as it builds it, so a human must read every plan, and critical resources should have deletion protection. And too many alerts are as dangerous as none, so each alert needs an owner and a runbook.'))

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
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. Explain the difference between continuous integration, continuous delivery and continuous deployment, and say which one FoodTown uses and why.<br>2. Draw the testing pyramid from memory and give one FoodTown example for each layer. Why is an upside-down pyramid a warning sign?<br>3. A new version of the order service is ready. Describe a canary release step by step, and say what metrics decide between "grow" and "roll back".<br>4. What is drift in infrastructure as code, how do you find it, and why does it matter for the second region of Step 12?<br>5. FoodTown promises 99.9 percent for checkout. Define the SLI, the SLO and the error budget, and explain why you alert on the budget burn and not on high CPU.'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 13</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
