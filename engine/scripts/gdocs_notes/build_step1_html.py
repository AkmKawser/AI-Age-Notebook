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
def img(name): return f'<p class="c"><img src="https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams/{name}" width="864"></p>'
B=lambda t:f'<b>{E(t)}</b>'
parts=[]
parts.append('<h1>Step 1: The Problem and the Simplest System That Works</h1>')
parts.append(p(f'{B("Series:")} Step by Step Understanding &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 1 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))
parts.append(h2('Why this series exists'))
parts.append(p('Most system design notes teach one pattern at a time: a cache here, a queue there. That is useful, but it hides the real skill, which is knowing <i>when</i> to reach for a tool. This series does the opposite. It keeps <b>one problem</b> and lets it grow. We start with the most basic system that works, then we watch it break, and every new idea enters only because the previous design just failed. By this I mean you never learn a tool before you feel the pain it removes.'))
parts.append(p('Every step ends with a table that shows which <b>pillar topics</b> from the Master Outline were used in that step, with links. The topic notes stay the reference. This series shows them working together on one product.'))
parts.append(h2('The problem: FoodTown'))
parts.append(p('You are asked to build the first version of <b>FoodTown</b>, a food-delivery app for one small town. About 20 local restaurants want to put their menus online. Customers open the app, browse restaurants, pick dishes, and place an order. The restaurant sees the order and accepts it. In this first version the customer pays cash on delivery, so we can ignore online payments until a later step. Riders and maps are also left for later.'))
parts.append(p(f'{B("Key idea:")} the goal of Step 1 is not a clever design. It is the <i>smallest</i> design that does the job, so that every later change has a clear reason.'))
parts.append(h3('Words we will use (plain meaning)'))
parts.append(table(['Term','Plain meaning','Example in FoodTown'],[
 ['Client','The program the person uses to talk to our system.','The customer\'s phone app or web browser.'],
 ['Server','A computer that stays on and waits for requests from clients. That is, it serves them.','The one computer that runs FoodTown.'],
 ['Frontend','The part the person sees and taps.','The restaurant list and the "Place order" button.'],
 ['Backend','The code that runs on the server, checks the request and does the work. (We write "backend" as one word.)','Code that validates an order and saves it.'],
 ['Database','A program that stores data safely on disk so it is still there after a restart.','The list of restaurants, menus and orders.'],
 ['Request and response','The client asks for something (request) and the server answers (response).','Request: "place this order". Response: "order saved, number 4812".'],
]))
parts.append(h2('What the system must do (requirements)'))
parts.append(p('Before any design, we write down what the system must do and how well it must do it. By this I mean we separate <b>functional requirements</b> (what features exist) from <b>non-functional requirements</b> (how fast, how reliable, how big). This habit comes from the planning phase of the software development life cycle.'))
parts.append(table(['#','Functional requirement','Who uses it'],[
 ['F1','See the list of restaurants that are open.','Customer'],
 ['F2','Open a restaurant and see its menu with prices.','Customer'],
 ['F3','Place an order with one or more dishes and a delivery address.','Customer'],
 ['F4','See new orders, accept or reject them, and mark them ready.','Restaurant'],
 ['F5','See the status of my order (placed, accepted, ready, delivered).','Customer'],
]))
parts.append(table(['#','Non-functional requirement','Target for version 1'],[
 ['N1','Speed: a page or order request answers quickly.','Under 1 second for almost all requests'],
 ['N2','Size: how many people use it.','About 500 customers and 300 orders per day'],
 ['N3','Availability: how often it must be up.','Best effort for now. A short outage at night is acceptable.'],
 ['N4','Correctness: an accepted order must never be lost or duplicated.','Always. This one is not negotiable.'],
 ['N5','Cost: keep it cheap while the town is small.','One small machine'],
]))
parts.append(h3('Back-of-the-envelope numbers'))
parts.append(p('Engineers estimate load with simple arithmetic before designing. That is, we want to know whether this is a small, medium or huge problem. Here the numbers say it is tiny, which tells us a single machine is fine.'))
parts.append(table(['Quantity','Estimate','How we got it'],[
 ['Orders at peak','About 1 order per minute','300 orders per day, about 40 percent of them in two one-hour meal rushes: 120 orders over 2 hours = 60 per hour'],
 ['Requests at peak','About 25 per minute, under 1 per second','Each order session makes roughly 25 requests (browse, menu, cart, place, check status): 60 orders per hour x 25 = 1,500 per hour'],
 ['Growth headroom','Even 10 times more is about 4 requests per second','A single small server handles hundreds of simple requests per second'],
 ['Data created','About 300 KB per day, about 110 MB per year','300 orders x about 1 KB each = 300 KB per day. 300 KB x 365 = about 110 MB'],
]))
parts.append(h2('The simplest design that works'))
parts.append(p('Put <b>everything on one machine</b>: the backend program and the database. The customer\'s app finds the machine by its name, sends it requests, and the backend reads and writes the database.'))
parts.append(img('sbs_01_one_machine.png'))
parts.append(table(['Part','What it does','Why it is here'],[
 ['Customer (client)','Shows the app and sends requests.','Someone has to ask for food.'],
 ['DNS','Turns the name foodtown.app into the number (IP address) of our machine. That is, it is the phone book of the internet.','People remember names, computers need numbers.'],
 ['App program (backend)','Receives each request, checks it, runs the rules and talks to the database.','All business rules live in one place.'],
 ['Database','Stores restaurants, menus and orders on disk.','Orders must survive a restart (requirement N4).'],
]))
parts.append(h2('One order, followed from tap to saved'))
parts.append(p('To really understand a system, follow one action all the way through. Here is a single "Place order" tap. Notice how many different areas of knowledge are touched by one small action.'))
parts.append(img('sbs_02_order_journey.png'))
parts.append(table(['Step','What happens','Who does it','Pillar topic'],[
 ['1','The customer taps "Place order" in the app.','Frontend on the phone','Frontend'],
 ['2','The phone asks DNS for the address of foodtown.app and gets an IP address.','DNS servers',link('1.0.1')],
 ['3','The phone opens a connection (TCP) to that address. The server\'s operating system accepts it through a socket.','Phone and server operating systems',link('1.0.2')+' and '+link('1.7.1')],
 ['4','The phone sends a request: POST /orders with the dishes and address as JSON.','Client, using the API style called REST',link('1.5.3')],
 ['5','The backend program checks the data, saves the order in the database, and replies "saved, order 4812".','Backend and database',link('1.8')],
]))
parts.append(h2('Choices we made, and why'))
parts.append(table(['Decision','Choice','Why for now','Revisit in'],[
 ['Shape of the system','One program (a monolith) on one machine','Simplest to build, run and understand. Nothing to coordinate.','Step 8'],
 ['Database type','Relational (SQL) database','Orders connect customers, restaurants and dishes, and must never be half-saved. SQL transactions give us that.','Step 6'],
 ['API style','REST over HTTP with JSON','Easy to build and to read. Every client understands it.','Step 3'],
 ['Hosting','One small virtual machine','Cheap, and enough for 1 request per second.','Step 2'],
 ['Security','None yet (plain HTTP, no login)','We are only proving the idea works. This is dangerous and we say so.','Steps 2 and 3'],
 ['Language and framework','Any mainstream backend framework','The design does not depend on this choice. See the technology selection note.','Never'],
]))
parts.append(h2('Where this design will crack (a preview)'))
parts.append(p('This version works. It also has weaknesses, and finding them is the point of the next steps. Each row is a future step.'))
parts.append(table(['What breaks','Why','Fixed in'],[
 ['Anyone can read or change anything','No HTTPS, no login, no permissions','Steps 2 and 3'],
 ['Reads get slow as data grows','The database scans everything because there are no indexes or cache','Step 4'],
 ['One busy lunch hour overloads the machine','Only one server, nothing shares the work','Step 5'],
 ['If the machine or its disk dies, orders are gone','One copy of the data, one machine','Steps 6 and 12'],
 ['A slow job (like sending a receipt) blocks the customer','Everything happens inside the request','Step 7'],
 ['Every update means downtime','One copy of the program, deployed by hand','Step 13'],
]))
parts.append(h2('Series roadmap'))
parts.append(table(['Step','Title','New idea that enters','Status'],[
 ['1','The problem and the simplest system','Requirements, one server, one database','Written'],
 ['2','Put it on the internet','Domain, HTTPS, a cloud virtual machine','Planned'],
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
parts.append(p('This table is the link between the story and the reference notes. Click a topic to read the full note.'))
use=[
 ('SDLC','1.1','Requirements come first in the life cycle: we wrote functional and non-functional requirements before drawing anything.'),
 ('System Requirements','1.6','The numbers (orders per day, requests per second, availability) turn wishes into targets.'),
 ('Data','1.0a','Follows one order as data moving from the client to the server to the disk.'),
 ('Networking','1.0.1','DNS turns foodtown.app into the server\'s IP address.'),
 ('Networking','1.0.2','TCP opens a reliable connection and the server accepts it through a socket.'),
 ('Operating Systems','1.7.1','The server is a computer running our backend program as a long-lived process.'),
 ('API','1.5.3','The client sends a REST request, POST /orders, with JSON.'),
 ('API','1.5.4','We name the actions and data of the API before building them.'),
 ('Database','1.8','A single relational database on the same machine stores orders safely.'),
 ('Software Architecture','1.2.1','We chose the simplest architecture style: one program, a monolith.'),
 ('Backend','1.9','A backend framework runs the program that handles requests.'),
 ('Frontend','1.10','The app screens the customer taps on.'),
 ('Technology choice','1.11','We state that the language is a free choice for now and record why.'),
]
parts.append(table(['Pillar','Topic','Status','How it is used here'],[[a,link(c),L[c][2],h] for a,c,h in use]))
parts.append(h2('Check your understanding'))
parts.append(p('1. Why can one machine hold both the backend and the database in this step, and what number tells you so?<br>2. Which single requirement makes us choose a database instead of keeping orders in memory?<br>3. Name two things in the "Where this design will crack" table that you could already predict before reading it.'))
body=''.join(parts)
CSS='body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}'
doc='<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 1</title><style>'+CSS+'</style></head><body>'+body+'</body></html>'
open('step1.html','w',encoding='utf-8').write(doc)
print(len(doc))
