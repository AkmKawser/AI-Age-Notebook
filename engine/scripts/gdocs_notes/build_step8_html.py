"""Builds the HTML of Step 8 (services, containers, Kubernetes) for the Project series.

Output: step8.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ouhblxcziufb.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step8.html'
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
parts.append('<h1>Step 8: Too Big for One Codebase, Containers, Kubernetes and Services</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 8 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Networking or Database). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
BK = next(c for c, v in L.items() if v[0].startswith('Science of Backend'))
use = [
    ('Backend', BK, 'How one backend is cut into services along business lines, and what each service owns.'),
    ('Cloud', '1.12.1', 'Linux basics: namespaces and cgroups, the two kernel features that containers are built on.'),
    ('Cloud', '1.12.2', 'Virtual machines against containers: what each one isolates, and what each one costs.'),
    ('Cloud', '1.12.4', 'Compute choices: virtual machines, containers and serverless, and when each one fits.'),
    ('Cloud', '1.18.1', 'Docker in practice: images, containers, the Dockerfile and a registry.'),
    ('Cloud', '1.18.2', 'Docker Compose: the whole system running on one laptop.'),
    ('Cloud', '1.18.3', 'Kubernetes core objects: Pod, Deployment, Service and Ingress.'),
    ('Cloud', '1.18.4', 'Scheduling, scaling and self-healing: who decides where a Pod runs, and what happens when it dies.'),
    ('Cloud', '1.18.5', 'Kubernetes networking and storage: how Pods find each other, and where data lives.'),
    ('Cloud', '1.18.6', 'Kubernetes security and operations: secrets, limits and access.'),
    ('Cloud', '1.18.7', 'Helm, Kustomize and GitOps: packaging the setup (named here, used in Step 13).'),
    ('Cloud', '1.18.8', 'Alternatives to Kubernetes: ECS, Fargate, Nomad and Swarm.'),
    ('Cloud', '1.18.9', 'Service mesh and sidecars: only a light mention here, for later projects.'),
    ('Edge', '2.2.5', 'High availability, health checks and failover.'),
    ('Edge', '2.2.6', 'API gateways against service mesh ingress.'),
    ('Operations', '2.7.5', 'Safe deployments, and the difference between liveness and readiness probes.'),
    ('Operations', '2.7.6', 'Autoscaling with the Horizontal Pod Autoscaler.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 7 the slow work moved into queues and workers, and a rate limiter protects the front door. Orders now reply in about 100 milliseconds, and a promotion no longer flattens the system. Yet FoodTown still has one big weakness, and it is not about traffic. It is about size. The whole backend is still one program in one code base. The web backends, the workers and the scheduled jobs are all built from it and shipped together. The company has grown to 12 engineers, and they now step on each other every day.'))
parts.append(p('Three small stories show the pain. A developer fixes a typo in the menu page, and the release has to wait because someone else\'s half-finished change to payments is in the same build. A memory leak in the search code crashes the whole backend, so people cannot place orders although the order code is fine. And a new engineer needs two days to get the program to run on a laptop, because "it works on my machine" is not true on any other machine.'))
parts.append(p(f'{B("Key idea:")} give every piece its own <b>box</b> and its own <b>owner</b>. First, pack each program together with everything it needs into a <b>container</b>, so that it runs the same way on a laptop, on a test server and in production. Second, cut the one big backend into a few <b>services</b>, each with one business job and one team. Third, let <b>Kubernetes</b> run all those containers for us: it decides where each one runs, restarts the ones that die, rolls out new versions without downtime, and adds copies when the load grows.'))

parts.append(h2('What breaks in Step 7'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['A small change waits for the whole release', 'Every feature lives in one build, so one unfinished change blocks all the others.', 'Separate services, each with its own build and release.', 'Services'],
    ['A bug in search crashes ordering', 'All features share one process and one memory space.', 'Separate containers, so a crash stays inside one box.', 'Containers, Services'],
    ['It works on my machine, not on the server', 'Each machine has a different operating system, library version and setting.', 'A container image carries the program and its libraries together.', 'Containers, Docker'],
    ['We pay to scale everything for the sake of one part', 'To add copies of the order code we must copy the menu, search and rider code too.', 'Scale each service on its own.', 'Measure first, Kubernetes'],
    ['Deploys are slow, scary and cause downtime', 'We stop the old version, start the new one by hand, and hope.', 'Rolling updates with health checks.', 'Health checks and rolling updates'],
    ['A crashed process stays dead until someone notices', 'Nothing watches the processes and restarts them.', 'Self-healing: Kubernetes replaces a failed Pod.', 'Kubernetes'],
]))

parts.append(h2('Measure first'))
parts.append(p('Splitting a system is expensive, so we start with measurements, not with fashion. We look at five things. By this I mean we ask what the pain costs in hours and in money before we decide to pay for the cure.'))
parts.append(table(['Term', 'Plain meaning', 'Example in FoodTown'], [
    ['Team size', 'How many people change the same code base.', '12 engineers in 3 teams: orders, restaurants, riders.'],
    ['Release frequency and lead time', 'How often we ship, and how long a change waits before it reaches customers.', 'One release a week. A finished change waits 3 days on average.'],
    ['Failed release rate', 'The share of releases that must be rolled back.', 'About 1 in 5 releases is rolled back, and a rollback takes 40 minutes.'],
    ['Blast radius', 'How much of the product breaks when one part fails.', 'A search bug takes down orders too: 100 percent.'],
    ['Cost of scaling', 'What we pay to add capacity where it is needed.', 'Orders need 8 copies at peak, but each copy also carries the menu, search and rider code (about 2 GB of memory each, 16 GB in all).'],
]))
parts.append(p('These are illustrative numbers; yours come from your own release history and monitoring. Two readings matter. First, the weekly release and the 1 in 5 rollback rate say that coordination, not code, is the bottleneck. Second, only the order code is under heavy load, yet we pay to copy everything. If the order part were alone, 8 copies of about 0.5 GB would need only 4 GB, and the quiet parts could run as 2 copies each.'))

parts.append(h2('Should we split at all?'))
parts.append(p('This is the question that many teams skip. A system made of many small services is not better by itself. It trades one kind of difficulty for another: code that was a simple function call becomes a network call that can be slow or fail, and data that was in one database is now in several. Because of this, the usual advice is to start with a <b>modular monolith</b> (that is, one program, but with clear internal boundaries between modules) and to split only when the pain in the table above is real.'))
parts.append(table(['Signal', 'Stay one program', 'Split into services'], [
    ['Team size', 'Up to about 8 people who know the whole code.', 'Several teams that keep blocking each other.'],
    ['Release', 'A release is quick and rarely fails.', 'Releases wait for each other, and failed releases are common.'],
    ['Scaling', 'Every part grows at about the same rate.', 'One part needs 10 times the capacity of the others.'],
    ['Failure', 'A crash in one part is rare and cheap.', 'A crash in a minor part must never stop a major part.'],
    ['Technology', 'One language and one runtime are enough.', 'One part really needs a different tool, for example a search engine.'],
]))
parts.append(p('FoodTown is at the edge: three teams, a failed release every week or two, and one part under 10 times the load. So we split, but we split only into <b>four</b> services, along business lines, and not into forty small pieces.'))

parts.append(h2('Containers'))
parts.append(p('A <b>container</b> is a program running in a sealed box. The box gives the program its own view of the machine: its own file system, its own list of processes, its own network address, and a limit on how much processor and memory it may use. The program inside believes that it is alone on the computer. In truth, many containers share the same machine and the same operating system kernel (that is, the core part of the operating system that controls the hardware).'))
parts.append(p('The idea has a long history. In 1979, Unix Version 7 added <b>chroot</b>, which let a process see a different folder as its root, the first step of isolation. FreeBSD <b>jails</b> in 2000 added isolated processes and networks. The Linux kernel added <b>namespaces</b> (separate views of the file system, the processes and the network) from 2002, and <b>cgroups</b> (limits on processor, memory and disk use) in 2008, a feature built at Google. <b>LXC</b> combined them in 2008. But these were tools for experts. In March 2013, Solomon Hykes showed <b>Docker</b>, from the company dotCloud, at the PyCon conference. Docker gave everyone a simple command to build, ship and run a container, and a standard image format, and within two years it was everywhere.'))
parts.append(p(f'{B("Why is it called a container?")} The name comes from the steel shipping container. Before 1956, goods were loaded onto ships piece by piece, which was slow and costly. Then Malcolm McLean introduced a standard steel box that any crane, truck, train and ship could carry, no matter what was inside. A software container does the same: it is a standard box around a program, and any machine that has a container engine can run it, no matter what is inside. The name Docker also fits, because a docker is a dock worker who loads these boxes.'))
parts.append(p(f'{B("Software or hardware?")} A container is <b>software</b>: it is an ordinary Linux process that the kernel has fenced in with namespaces and cgroups, plus a packaged file system called an <b>image</b>. It is not a small computer. It runs on <b>hardware</b>, a real server or a virtual machine in the cloud, and many containers share that one machine, just as many boxes stand on one ship, as in the photo below.'))
parts.append(photo('sbs_p5_containers.jpg', 'Real-life photo: standard shipping containers in a terminal, lifted by a handler. A software container is a standard box in the same way (Wikimedia Commons, CC0).'))
parts.append(img('sbs_40_vm_vs_container.png', 'Diagram 1: Virtual machines against containers.', '<b>How to read Diagram 1:</b> First, look at the left side. Each virtual machine carries its own guest operating system, so three programs need three full operating systems on top of the hypervisor (the software that shares the hardware between virtual machines). Second, look at the right side. The three containers share one host operating system and one kernel, so each carries only the program and its libraries. Third, compare the pills at the top: a container starts in seconds and weighs megabytes, while a virtual machine starts in minutes and weighs gigabytes.'))
parts.append(table(['Question', 'Virtual machine', 'Container'], [
    ['What it isolates', 'A whole computer, with its own kernel.', 'A process, with its own view of files, processes and network.'],
    ['Start time', 'Minutes.', 'Seconds, often less.'],
    ['Size', 'Gigabytes.', 'Megabytes to a few hundred megabytes.'],
    ['Strength of isolation', 'Strong: separate kernels.', 'Good, but one shared kernel, so a kernel flaw affects all.'],
    ['Good for', 'Running different operating systems, strong separation between customers.', 'Packaging and scaling one program quickly and cheaply.'],
]))
parts.append(p('Containers do not replace virtual machines, they sit on top of them. In the cloud we rent virtual machines (Step 2), and we run many containers inside them.'))

parts.append(h2('Docker in practice'))
parts.append(p('Docker has a few words that are worth learning exactly, because every later step uses them. An <b>image</b> is a frozen, read-only package: the program, its libraries and its settings. A <b>container</b> is a running copy of an image. A <b>Dockerfile</b> is a short recipe that says how to build an image. A <b>registry</b> is a shared store for images, from which servers download them. By this I mean that the image is like a recipe card with all the ingredients packed, and the container is the meal being cooked from it.'))
parts.append(table(['Word', 'Plain meaning', 'FoodTown example'], [
    ['Dockerfile', 'A text recipe: start from a base image, copy the code, install the libraries, say how to start.', 'Start from a small Linux with the Java runtime, copy orders.jar, run it.'],
    ['Image', 'The result of the recipe. It never changes after it is built, and it has a version tag.', 'foodtown/orders:2.14.0'],
    ['Container', 'A running copy of the image. Many copies can run from one image.', 'Eight copies of foodtown/orders:2.14.0 at the Friday peak.'],
    ['Registry', 'A store of images with access control.', 'A private registry in our cloud account. Servers pull images from it.'],
    ['Docker Compose', 'One file that starts several containers together on one machine.', 'A new engineer types one command and gets orders, menu, a database and a queue on a laptop in minutes.'],
]))
parts.append(p('Three habits make images good. First, keep them small: use a slim base image, because a smaller image is faster to download and has fewer parts that can be attacked. Second, never put secrets (passwords and keys) inside an image, because anyone who can pull the image can read them. Third, run the program as a normal user, not as the administrator, so that a broken program cannot damage the machine. Docker Compose started life as a tool called Fig in 2013, was bought by Docker in 2014 and renamed. For FoodTown it is a tool for developers and tests, not for production.'))

parts.append(h2('Services'))
parts.append(p('A <b>service</b> is a small program with one business job, its own code base, its own team and its own release. The word <b>microservices</b> became popular after a workshop of software architects near Venice in 2011 used it, and after James Lewis and Martin Fowler wrote a clear article about it in 2014. Earlier examples exist: Amazon is widely reported to have required, around 2002, that all teams expose their work only through service interfaces, and Netflix moved to many services after it began leaving its own data centers in 2009. The name is a little misleading. "Micro" does not mean tiny; it means small enough for one team to understand and own.'))
parts.append(p(f'{B("Software or hardware?")} A service is <b>software</b>: one or more containers that run the same image. It runs on <b>hardware</b> (the servers or virtual machines of the cluster). One service can be 8 containers on 3 machines, and one machine can hold containers of 4 different services.'))
parts.append(img('sbs_39_monolith_vs_services.png', 'Diagram 2: One codebase against small services.', '<b>How to read Diagram 2:</b> First, look at the left side: orders, menu, delivery and notifications live in one program, so one bug can stop every feature and every release is all or nothing. Second, look at the right side and follow arrow 1: the customer\'s request first meets the <b>API gateway</b> (a front door that sends each request to the right service). Third, notice that each service is its own box with its own team, its own release and its own number of copies.'))
parts.append(table(['Service', 'Its one job', 'It owns', 'Talks to'], [
    ['Orders', 'Accept an order, price it, save it, track its state.', 'The orders database (the shards from Step 6).', 'Menu (to check dishes), Delivery and Notify (through the queue).'],
    ['Menu', 'Restaurants, dishes, prices, availability.', 'The menu database and its cache.', 'Called by Orders and by the app.'],
    ['Delivery', 'Match an order with a rider, plan the route.', 'Rider and trip data.', 'Listens for "order placed" messages.'],
    ['Notify', 'Send email, SMS and push messages.', 'Message templates and send logs.', 'The workers of Step 7 now live here.'],
]))
parts.append(p('Three rules keep the split healthy. First, <b>each service owns its data</b>: no other service reads its tables directly, and others ask through its API or listen to its messages. Second, <b>calls between services are network calls</b>, so they need a timeout and a retry with backoff, the tools we met in Step 7, and a call that is not essential should go through a queue. Third, <b>cut along business lines</b>, not along technical layers. A "database service" or a "validation service" that every request must pass through just moves the coupling to the network.'))
parts.append(table(['Style', 'How it works', 'Use it when', 'Risk'], [
    ['Direct call (HTTP or gRPC)', 'The caller waits for the answer.', 'The caller needs the answer to continue, for example Orders asking Menu for a price.', 'A slow service slows the caller. Always set a timeout.'],
    ['Message through a queue', 'The caller drops a message and goes on.', 'The work can happen later, for example "order placed" for Delivery and Notify.', 'The result arrives later, so the design must allow it.'],
]))

parts.append(h2('Kubernetes'))
parts.append(p('Now we have, say, 4 services and 15 containers across 3 machines. Someone must decide which machine runs which container, check that each one is alive, replace the dead ones, send traffic only to the healthy ones, and add or remove copies as the load changes. Doing this by hand does not work, and a shell script does it badly. <b>Kubernetes</b> is the program that does it all. We tell it what we want ("run 3 copies of orders:2.14.0"), and it keeps making that true. This style is called <b>declarative</b>: we describe the goal, not the steps.'))
parts.append(p('Its history starts inside Google. From the early 2000s Google ran its own systems on an internal cluster manager called <b>Borg</b>, which started containers across thousands of machines. In 2014 three Google engineers, Joe Beda, Brendan Burns and Craig McLuckie, and their colleagues, built an open source system from those lessons and announced it as Kubernetes. Version 1.0 came out in July 2015, and Google gave it to the newly formed Cloud Native Computing Foundation. Today it is the common standard, offered as a managed service by every large cloud.'))
parts.append(p(f'{B("Why is it called Kubernetes?")} It is Greek for <b>helmsman</b>, the person who steers a ship, which fits the shipping theme: Docker makes the boxes, Kubernetes steers the fleet. People write it as <b>K8s</b> (K, then 8 letters, then s). Its early code name was "Seven of Nine", and the seven spokes in its logo remember that. The unit it runs is called a <b>Pod</b>, like a pod of whales, a joke on the Docker whale.'))
parts.append(p(f'{B("Software or hardware?")} Kubernetes is <b>software</b>, a cluster of programs. The <b>control plane</b> is the brain: an API that stores the wanted state, a scheduler that picks a machine for each Pod, and controllers that compare the wanted state with the real one. The <b>nodes</b> are the machines (hardware, or virtual machines) that actually run the Pods, each with a small agent called the kubelet. With a managed service (EKS, GKE or AKS) the cloud provider runs the control plane, and we only see the nodes.'))
parts.append(img('sbs_41_kubernetes_cluster.png', 'Diagram 3: A Kubernetes cluster with FoodTown inside.', '<b>How to read Diagram 3:</b> First, find the control plane at the top left. It does not carry traffic. It places Pods on the nodes (the dashed arrow). Second, follow the customer on the left: arrow 1 goes into the <b>Ingress</b> (the front door of the cluster), and arrow 2 goes to the <b>Service</b>, which is one stable address in front of many Pods. Third, follow arrow 3: the Service spreads the requests over the orders Pods on all three nodes, so losing one node does not stop orders.'))
parts.append(table(['Object', 'Plain meaning', 'FoodTown example'], [
    ['Pod', 'The smallest unit: one or a few containers that run together on one node, sharing a network address.', 'One orders container, plus a tiny helper for log shipping.'],
    ['Deployment', 'A rule: "keep N copies of this Pod running, and update them safely".', 'Keep 3 orders Pods, image orders:2.14.0.'],
    ['Service', 'A stable name and address in front of a changing set of Pods. Pods come and go, and the Service stays.', 'The name orders. Other services call http://orders and never learn any Pod address.'],
    ['Ingress', 'The rule that lets outside traffic into the cluster and sends each web address to the right Service.', 'api.foodtown.example/orders goes to the orders Service.'],
    ['ConfigMap and Secret', 'Settings, and sensitive settings, kept outside the image and handed to the Pod when it starts.', 'The database address in a ConfigMap, the database password in a Secret.'],
    ['Namespace', 'A named room that divides one cluster into parts.', 'One for test, one for production.'],
]))
parts.append(p('<b>How services find each other.</b> Every Service gets a name in the cluster\'s own DNS (the phone book of names, which we met in Step 2), such as orders.production. When the delivery service wants to call orders, it asks DNS for that name and gets the Service address, and the Service picks a healthy Pod. This idea is called <b>service discovery</b>. Pods can be replaced a hundred times a day, and nothing needs to be told.'))

parts.append(h2('Health checks and rolling updates'))
parts.append(p('Kubernetes can only keep things healthy if it can tell what healthy means, so every service gives it two small checks, which are called <b>probes</b>. The <b>liveness probe</b> asks "is this process stuck?". If it fails, Kubernetes restarts the container. The <b>readiness probe</b> asks "can this Pod take traffic right now?". If it fails, the Pod stays alive but gets no requests, for example while it is warming its cache. The difference matters. A slow start should never be treated as a crash, and a stuck program should never keep receiving customers.'))
parts.append(img('sbs_42_rolling_update.png', 'Diagram 4: A rolling update, with self-healing and autoscaling.', '<b>How to read Diagram 4:</b> First, look at the top row: three Pods run version 1. Second, look at the middle row: Kubernetes starts one Pod of version 2 and waits until its readiness check passes, and only then does it stop one old Pod. Third, look at the bottom row: after the steps repeat, all Pods run version 2, and at no moment did customers meet a missing or broken Pod. If the new version never passes its check, the update stops and the old Pods keep serving.'))
parts.append(table(['Feature', 'What Kubernetes does', 'Settings that matter'], [
    ['Rolling update', 'Replaces Pods a few at a time, and only after the new Pod is ready.', 'How many extra Pods may start, and how many may be missing, during the update.'],
    ['Rollback', 'Goes back to the previous version with one command, because every image is versioned.', 'Keep old images in the registry.'],
    ['Self-healing', 'Restarts a failed container, and moves Pods to another node if a node dies.', 'Keep at least 2 copies, on different nodes.'],
    ['Autoscaling (HPA)', 'The Horizontal Pod Autoscaler adds Pods when a measure such as processor use goes above a target, and removes them when it falls.', 'Minimum and maximum Pods, and the target. For queue workers, a tool such as KEDA can scale on queue depth (Step 7).'],
    ['Resource requests and limits', 'A request is what the Pod needs so that it can be placed. A limit is the most it may use.', 'Set both, or one greedy Pod will starve its neighbors.'],
]))
parts.append(p('<b>Settings and secrets.</b> The same image runs in test and in production, and only the settings differ. The settings come from a ConfigMap, and the passwords come from a Secret or, better, from a secrets manager in the cloud. By this I mean we build once and configure many times, so the thing we tested is the very thing we ship.'))

parts.append(h2('Security and operations basics'))
parts.append(table(['Area', 'Good habit', 'Why'], [
    ['Images', 'Small base image, scanned for known flaws, pulled only from our own registry.', 'Fewer parts means fewer ways in.'],
    ['Processes', 'Run as a normal user, with a read-only file system where possible.', 'A broken program cannot change much.'],
    ['Secrets', 'Never in the image or in the code. Pass them at start time.', 'Images are copied around freely.'],
    ['Network', 'Network policies: orders may call menu, but search may not call payments.', 'Limits how far an intruder can move.'],
    ['Access', 'Role-based access: people get the least rights they need.', 'The cluster API is a very powerful door.'],
    ['Updates', 'Update nodes and Kubernetes versions on a regular schedule.', 'Old versions collect known flaws.'],
]))

parts.append(h2('Our choice'))
parts.append(p('We choose a <b>managed Kubernetes</b> service from our cloud provider, with 3 nodes in two zones to begin with. Running the control plane ourselves would teach us a lot and cost us a lot of time, so we let the provider do it. The alternatives are real, and some are simpler.'))
parts.append(table(['Option', 'What it is', 'Good for', 'Not good for'], [
    ['Managed Kubernetes (EKS, GKE, AKS)', 'Kubernetes where the provider runs the control plane.', 'Many services, many teams, portability between clouds.', 'A tiny system: the learning cost is high.'],
    ['ECS or Fargate (AWS)', 'The provider\'s own container service. Fargate also hides the servers.', 'A few services, a small team on one cloud.', 'Needing the Kubernetes tool ecosystem.'],
    ['Nomad, Docker Swarm', 'Lighter schedulers.', 'Simple setups, mixed workloads.', 'Wide industry support and hiring.'],
    ['Plain virtual machines', 'No containers, one program per machine.', 'One or two programs that rarely change.', 'Fast releases and uneven scaling.'],
]))
parts.append(p('Three more tools are only named here. <b>Helm</b> and <b>Kustomize</b> package the long Kubernetes settings files, and <b>GitOps</b> tools such as Argo CD keep the cluster equal to a Git repository. Step 13 uses them for delivery. A <b>service mesh</b> (Istio, Linkerd) adds a small helper, a sidecar, next to every Pod to handle encryption, retries and metrics. It helps when there are dozens of services, and it is too much for four, so we leave it for a later project.'))

parts.append(h2('The deploy flow now'))
parts.append(table(['Step', 'What happens', 'Who does it', 'Time'], [
    ['1', 'A developer changes the orders code and pushes it to Git.', 'Developer', 'Minutes'],
    ['2', 'A build server builds the image foodtown/orders:2.14.1 and runs the tests.', 'Build server', 'About 5 minutes'],
    ['3', 'The image is pushed to the private registry.', 'Build server', 'Under 1 minute'],
    ['4', 'The Deployment is told to use 2.14.1. Kubernetes starts one new Pod and waits for its readiness check.', 'Kubernetes', 'About 30 seconds per Pod'],
    ['5', 'Old Pods are stopped one by one. No customer sees an error.', 'Kubernetes', 'A few minutes in all'],
    ['6', 'If the new Pods fail their checks, the update stops and the old Pods stay. A rollback is one command.', 'Kubernetes, developer', 'Seconds'],
]))
parts.append(p('Compare this with the weekly 40 minute release in the measurements. Only the orders team is involved, the menu and delivery services are not touched, and the same steps work for any service. Step 13 will turn steps 1 to 5 into an automatic pipeline.'))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Problem', 'Fixed?', 'Why'], [
    ['A small change waits for everything', 'Yes', 'Each service has its own build and release.'],
    ['A search bug crashes ordering', 'Mostly', 'Separate containers and Pods. A shared database or a shared slow dependency can still link them, so timeouts matter.'],
    ['It works on my machine only', 'Yes', 'The image carries the program with its libraries.'],
    ['Paying to scale everything', 'Yes', 'Each Deployment scales on its own.'],
    ['Slow and risky deploys', 'Yes', 'Rolling updates, readiness checks and one command rollback.'],
    ['Dead processes stay dead', 'Yes', 'Self-healing replaces them.'],
    ['Photos and menu images are slow to load', 'No', 'They need object storage and a CDN. This is Step 9.'],
    ['Customers cannot see the rider move', 'No', 'That needs live updates. This is Step 10.'],
    ['Money must never move twice', 'No', 'Calls between services can repeat. Payments need great care. This is Step 11.'],
    ['An entire zone fails', 'Partly', 'Nodes in two zones help, but data and traffic need a full plan. This is Step 12.'],
]))

parts.append(h2('Cost and limits'))
parts.append(p('Services and Kubernetes give us speed in change, and we pay for it in complexity. The system now has more parts that can fail, and more of the failures are about the network between parts. That is, a bug can now live in a gap between two correct programs. A short honest list follows.'))
parts.append(table(['Cost or limit', 'What it means', 'How we keep it small'], [
    ['More to learn and run', 'Images, manifests, the cluster, the registry and the pipeline.', 'Use a managed cluster, one shared template for every service, and the same few objects everywhere.'],
    ['Network calls fail', 'A function call that never failed is now a call that can time out.', 'Timeouts, retries with backoff, circuit breakers, and queues for work that can wait.'],
    ['Data is split', 'One query across services is no longer one join.', 'Each service owns its data. Combine data in the app or through messages.'],
    ['Harder debugging', 'One customer action touches four services.', 'A request id in every call and every log line. Step 13 adds tracing.'],
    ['Cluster cost', 'Nodes cost money, even when idle. A managed control plane has a small fee per hour.', 'Right-size requests, scale nodes with the load, and use cheaper spot nodes for workers.'],
    ['Too many services too early', 'Forty tiny services for 12 engineers is a burden.', 'Start with four. Split further only when a measurement says so.'],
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
    ['9', 'Heavy content', 'Object storage, CDN, search', 'Planned'],
    ['10', 'Where is my food?', 'Real-time tracking', 'Planned'],
    ['11', 'Money', 'Payments, idempotency, security hardening', 'Planned'],
    ['12', 'When things fail', 'Multiple zones and disaster recovery', 'Planned'],
    ['13', 'Shipping safely', 'CI/CD, testing, monitoring, infrastructure as code', 'Planned'],
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. What is the difference between an image and a container, and between a container and a virtual machine?<br>2. Why does a team of 12 with one failing release a week gain from services, and why might a team of 4 lose?<br>3. Why must each service own its own data, and how does one service get data that belongs to another?<br>4. What do a Deployment, a Service and an Ingress each do, and why does a Service stay stable while Pods change?<br>5. What is the difference between a liveness probe and a readiness probe, and what goes wrong if you mix them up?'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 8</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
