import json, html
d=json.load(open('C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ouhblxcziufb.txt',encoding='utf-8'))
rows=[e for e in d['content']['tabs'][0]['documentTab']['body']['content'] if 'table' in e][0]['table']['tableRows']
def cell(c):
    runs=[(pe['textRun']['content'].strip(),pe['textRun']['textStyle'].get('link',{}).get('url','')) for p in c['content'] for pe in p['paragraph']['elements'] if pe['textRun']['content'].strip()]
    return runs
L={}
for r in rows[1:]:
    code=' '.join(t for t,_ in cell(r['tableCells'][0]))
    c2,c3,c4=cell(r['tableCells'][2]),cell(r['tableCells'][3]),cell(r['tableCells'][4])
    name=' '.join(t for t,_ in c3) if c3 and c3[0][0]!='\u2014' else ' '.join(t for t,_ in c2)
    url=next((u for _,u in c3 if u),'') or next((u for _,u in c2 if u),'')
    L[code]=(name,url,' '.join(t for t,_ in c4))
def link(code,label=None):
    n,u,s=L[code]; n=label or n
    return f'<a href="{u}">{html.escape(n)}</a>' if u else html.escape(n)
E=html.escape
NAVY='#1F3A8A';SL='#47546B'
def table(head,rows,widths=None):
    h=''.join(f'<th>{E(x)}</th>' for x in head)
    out=[f'<table><tr>{h}</tr>']
    for i,r in enumerate(rows):
        c='a' if i%2==0 else 'b'
        tds=''.join(f'<td class="{c}">{x if x.startswith("<") else E(x)}</td>' for x in r)
        out.append(f'<tr>{tds}</tr>')
    out.append('</table><p>&nbsp;</p>')
    return ''.join(out)
def h2(t): return f'<h2>{E(t)}</h2>'
def h3(t): return f'<h3>{E(t)}</h3>'
def p(t): return f'<p>{t}</p>'
def img(name, cap='', read=''):
    extra=(f'<p class="c">{E(cap)}</p><p>{read}</p>' if cap else '')
    return img0(name)+extra
def img0(name): return f'<p class="c"><img src="https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams/{name}" width="864"></p>'
B=lambda t:f'<b>{E(t)}</b>'

parts=[]
parts.append('<h1>Step 2: Put FoodTown on the Internet</h1>')
parts.append(p(f'{B("Series:")} Step by Step Understanding &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 2 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))
parts.append(h2('Where we left off'))
parts.append(p('In Step 1 we built the smallest design that works: one machine that holds the backend program and the database. It works, but only for us. Nobody outside our own network can open it, the traffic would travel unprotected, and the program stops the moment the machine restarts. That is, the product exists, but it is not yet a service that customers can use.'))
parts.append(p(f'{B("Key idea:")} going live is not one action. It is four small problems solved in order: a place to run, a name to find it, a lock on the doors, and a promise that it keeps running.'))
parts.append(h2('What breaks in Step 1'))
parts.append(table(['Problem','Why it happens','What fixes it','Section below'],[
 ['Customers cannot reach it','The machine has no public address, so the internet cannot find it.','Rent a machine in the cloud and give it a public IP address and a name.','Rent a machine, Give it a name'],
 ['Anyone could read the traffic','Plain HTTP sends text that any machine on the path can read.','HTTPS with a TLS certificate encrypts the traffic.','Encrypt the traffic'],
 ['Anyone could try to break in','Every network door is open, including the database door.','A firewall that opens only the doors we need.','Lock the doors'],
 ['It dies with the machine','The program was started by hand and nothing restarts it.','Run the backend as a managed service that restarts after a crash or reboot.','Keep it running'],
]))
parts.append(h2('Rent a machine in the cloud'))
parts.append(p('Buying a server and keeping it in a room is slow and costly. Instead we rent a <b>virtual machine</b> (VM): a slice of a big server in a provider\'s data centre that behaves like a whole computer of our own. We choose its size, pay by the hour, and delete it when we no longer need it. That is, we trade owning hardware for renting it on demand.'))
parts.append(table(['Term','Plain meaning','Example in FoodTown'],[
 ['Cloud provider','A company that rents computing resources over the internet.','Any major provider. The design does not depend on which one.'],
 ['Virtual machine (VM)','A software-made computer that shares one physical server with other customers.','A small VM with 2 CPU cores and 4 GB of memory.'],
 ['Public IP address','The number that identifies our machine on the internet.','For example 203.0.113.10 (a documentation address).'],
 ['Region','The geographic area where the provider keeps the data centre.','The region nearest to our town, so requests travel a short distance.'],
 ['Operating system image','The starting software installed on the VM.','A Linux image, because most backend software is built for Linux.'],
]))
parts.append(p('Before we rent anything we ask how big the machine must be. Step 1 gave us the answer: under 1 request per second and about 110 MB of data a year. That is tiny, so the smallest paid size is enough, and we can resize it later with a restart. By this I mean we do not buy capacity for a future we cannot see yet.'))
parts.append(h2('The big picture: before and after'))
parts.append(img('sbs_03_before_after.png','Diagram 3: Step 1 and Step 2 side by side, the same machine moved from our desk to the cloud.','<b>How to read Diagram 3:</b> First, look at the red box on the left, the machine from Step 1 that only we can reach. Then follow arrow 1 to the green box on the right, a cloud virtual machine with a public address, HTTPS, a firewall and automatic restart. That is, the program stays the same, and everything around it changes.'))
parts.append(h2('Give it a name'))
parts.append(p('People cannot remember 203.0.113.10, and the number can change if we ever move the machine. So we register a <b>domain name</b>, foodtown.app, and tell <b>DNS</b> (the Domain Name System) which IP address it points to. The record that does this is called an <b>A record</b>: it maps a name to an IPv4 address. That is, DNS is the phone book of the internet, and the A record is our phone book entry.'))
parts.append(table(['Record','What it holds','Example'],[
 ['A record','Name to IPv4 address','foodtown.app points to 203.0.113.10'],
 ['CNAME record','One name as an alias for another name','www.foodtown.app points to foodtown.app'],
 ['TTL (time to live)','How long other computers may remember the answer before asking again.','300 seconds, so a change spreads within minutes'],
]))
parts.append(h2('Lock the doors'))
parts.append(p('A machine on the public internet is probed within minutes by automated scanners. Every network service listens on a numbered door called a <b>port</b>. A <b>firewall</b> is a rule list that decides which ports accept connections from which places. The safest rule is the simplest: close every door, then open only the ones we need.'))
parts.append(table(['Port','Used for','Rule','Why'],[
 ['443','HTTPS: the real customer traffic','Open to everyone','This is the front door of FoodTown.'],
 ['80','HTTP: only to redirect visitors to HTTPS','Open to everyone','People often type the name without https.'],
 ['22','SSH: administrators log in to manage the machine','Open only to our own address','If every address could reach it, scanners would try passwords all day.'],
 ['5432 (database)','The database listens here','Closed to the internet','Only the backend on the same machine may talk to the database.'],
]))
parts.append(p('This habit is called <b>least privilege</b>: give each person and program only the access it needs and nothing more. That is, if one door is broken into, the damage stays small.'))
parts.append(h2('Encrypt the traffic'))
parts.append(p('Plain HTTP sends every request as readable text across many machines that we do not control. HTTPS is HTTP carried inside <b>TLS</b> (Transport Layer Security), which adds two guarantees. <b>Privacy</b>: nobody on the path can read the data. <b>Identity</b>: the customer\'s app can check that it is really talking to foodtown.app and not an impostor. Both matter even for cash on delivery, because the order contains a name, a phone number and an address.'))
parts.append(img('sbs_05_tls_handshake.png','Diagram 5: The four messages that turn a plain connection into an encrypted one.','<b>How to read Diagram 5:</b> First, read the arrows from top to bottom, because time moves downward. Arrow 1 is the app saying hello, arrow 2 is the server answering with its certificate, arrow 3 is the app sending a secret key that only the server can open, and arrow 4 is all later traffic, now encrypted. That is, the identity check happens before any order is sent.'))
parts.append(p('The identity guarantee comes from a <b>certificate</b>: a signed document that says "this public key belongs to foodtown.app". A trusted organisation called a certificate authority signs it after checking that we control the name. Free automated authorities exist, and certificates last for a short time, so renewal must be automatic. That is, we set it up once and a small program renews it before it expires.'))
parts.append(table(['Term','Plain meaning','Example in FoodTown'],[
 ['TLS','The protocol that encrypts the connection and proves who is on the other end.','Used by every HTTPS request.'],
 ['Certificate','A signed document that ties a name to a key.','One certificate for foodtown.app.'],
 ['Certificate authority','A trusted organisation that signs certificates.','Browsers already trust a list of them.'],
 ['Handshake','The short opening conversation where both sides agree on a secret key.','Happens once per connection, in a fraction of a second.'],
 ['Web entry point (reverse proxy)','A small program in front of the backend that handles TLS and passes plain requests inside.','The backend never has to deal with certificates itself.'],
]))
parts.append(h2('Keep it running'))
parts.append(p('If we start the backend by typing a command, it stops when we log out, when it crashes, and when the machine reboots. On Linux, a <b>service manager</b> (systemd on most servers) starts programs at boot, restarts them after a crash, and keeps their logs. We write a short service file once and the operating system does the watching. That is, "keep it running" becomes the operating system\'s job, not ours.'))
parts.append(table(['Situation','Without a service manager','With a service manager'],[
 ['The backend crashes','It stays down until someone notices.','It restarts within seconds.'],
 ['The VM reboots after an update','FoodTown stays down.','FoodTown starts on its own at boot.'],
 ['We need to see what happened','Output vanished with the terminal.','Logs are saved and can be searched.'],
]))
parts.append(h2('One request, end to end'))
parts.append(p('Now follow one customer tap through the finished design. Compare it with the journey in Step 1: the same order, but with new stages in front of it.'))
parts.append(img('sbs_04_request_path.png','Diagram 4: The path of one request through the cloud design, with the firewall as the only open door.','<b>How to read Diagram 4:</b> First, follow steps 1 and 2 at the top, where the customer finds the address through DNS. Then follow steps 3 and 4 along the bottom, where the request passes the firewall, is decrypted by the web entry point, and reaches the backend and the database. That is, the database sits behind two layers and is never exposed to the internet.'))
parts.append(table(['Step','What happens','Who does it','Pillar topic'],[
 ['1','The app asks DNS for the address of foodtown.app.','DNS servers',link('1.0.1')],
 ['2','DNS answers with the VM\'s public IP address.','DNS servers',link('1.0.1')],
 ['3','The app opens a connection to port 443 and finishes the TLS handshake. The firewall lets it in.','Firewall, web entry point',link('1.0.3')],
 ['4','The web entry point decrypts the request and hands it to the backend on the same machine.','Reverse proxy and backend',link('1.7.1')],
 ['5','The backend saves the order in the database, which accepts connections only from this machine.','Backend and database',link('1.8')],
]))
parts.append(h2('Cost and limits'))
parts.append(p('Cloud prices change, so the figures below are rough orders of magnitude, not a quote. They show that the whole of Step 2 costs about the price of one takeaway meal per month.'))
parts.append(table(['Item','Rough cost','Note'],[
 ['Small virtual machine','About 10 to 20 dollars per month','Billed by the hour, so deleting it stops the bill.'],
 ['Domain name','About 10 to 15 dollars per year','Renewed yearly.'],
 ['TLS certificate','Free','Issued and renewed automatically.'],
 ['Total','About 15 dollars per month','Compare with buying and hosting a server.'],
]))
parts.append(table(['What still breaks','Why','Fixed in'],[
 ['Anyone can still place an order as anyone','There is no login or permission check yet.','Step 3'],
 ['Data is lost if the disk fails','One machine holds the only copy.','Steps 6 and 12'],
 ['A lunch rush can overload the machine','There is only one machine.','Step 5'],
 ['A restart means a short outage','Only one copy of the program runs.','Steps 5 and 13'],
]))
parts.append(h2('Series roadmap'))
parts.append(table(['Step','Title','New idea that enters','Status'],[
 ['1','The problem and the simplest system','Requirements, one server, one database','Written'],
 ['2','Put it on the internet','Cloud VM, DNS, firewall, HTTPS, service manager','Written'],
 ['3','Users and security','Login, permissions, a clean API','Planned'],
 ['4','Slow reads','Indexes and caching','Planned'],
 ['5','Too much traffic','Load balancer, stateless servers, scaling out','Planned'],
 ['6','The database becomes the limit','Replication and sharding','Planned'],
 ['7','Slow jobs and sudden bursts','Queues, background workers, rate limiting','Planned'],
 ['8','Too big for one codebase','Containers, Kubernetes, services','Planned'],
 ['9','Heavy content','Object storage, CDN, search','Planned'],
 ['10','Where is my food?','Real-time tracking','Planned'],
 ['11','Money','Payments, idempotency, security hardening','Planned'],
 ['12','When things fail','Multiple zones and disaster recovery','Planned'],
 ['13','Shipping safely','CI/CD, testing, monitoring, infrastructure as code','Planned'],
 ['14','Cost and final review','Cloud cost control and the full coverage matrix','Planned'],
]))
parts.append(h2('Pillar topics used in this step'))
parts.append(p('This table links the story to the reference notes. Click a topic to read the full note.'))
use=[
 ('Networking','1.0.1','DNS maps foodtown.app to the VM\'s public IP through an A record.'),
 ('Networking','1.0.2','TCP connections arrive on numbered ports, which is what the firewall rules control.'),
 ('Networking','1.0.3','TLS and certificates turn HTTP into HTTPS: privacy and identity.'),
 ('Operating Systems','1.7.1','The server is a long-running process on an operating system, listening on ports.'),
 ('Operating Systems','1.12.1','Linux is the operating system on the VM, and its service manager keeps the backend running.'),
 ('Cloud','1.12.3','We rent compute from a provider and share the responsibility for security with it.'),
 ('Cloud','1.12.4','A virtual machine is the first and simplest cloud compute choice.'),
 ('Cloud','1.15.1','The VM sits in a cloud network where public addresses and firewall rules are defined.'),
 ('Cloud','1.15.8','Cloud pricing is hourly, so we estimate the monthly bill before renting.'),
 ('Security','1.15.9','Closing every unneeded port is the first and cheapest layer of network defence.'),
 ('Database','1.8','The database now accepts connections only from the backend on the same machine.'),
 ('SDLC','1.1','Deploying to a real environment is a phase of the life cycle, not an afterthought.'),
]
parts.append(table(['Pillar','Topic','Status','How it is used here'],[[a,link(c),L[c][2],h] for a,c,h in use]))
parts.append(h2('Check your understanding'))
parts.append(p('1. Why do we open port 80 at all if all real traffic uses HTTPS on port 443?<br>2. What two things does a TLS certificate let the customer\'s app check, and which of them does a firewall not provide?<br>3. After this step, who can still place a fake order, and which step removes that risk?'))
body=''.join(parts)
CSS='body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}'
doc='<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 2</title><style>'+CSS+'</style></head><body>'+body+'</body></html>'
open('step2.html','w',encoding='utf-8').write(doc)
print(len(doc))
