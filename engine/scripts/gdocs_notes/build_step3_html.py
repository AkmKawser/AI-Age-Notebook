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
parts.append('<h1>Step 3: Users and Security</h1>')
parts.append(p(f'{B("Series:")} Step by Step Understanding &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 3 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))
parts.append(h2('Where we left off'))
parts.append(p('In Step 2 FoodTown went live. It has a name, a firewall, HTTPS and a backend that restarts itself. But the front door is wide open: the server has no idea who is calling. That is, anyone who finds the address can place an order as anyone, read another customer\'s address, or change a restaurant\'s menu. Step 2 ended with this exact gap.'))
parts.append(p(f'{B("Key idea:")} security starts with two different questions. <b>Who are you?</b> is authentication. <b>What may you do?</b> is authorization. Most real breaches come from mixing them up.'))
parts.append(h2('What breaks in Step 2'))
parts.append(table(['Problem','Why it happens','What fixes it','Section below'],[
 ['Anyone can act as anyone','The server never checks who sends a request.','Login that proves identity.','Who are you?'],
 ['A stolen password reveals everyone\'s password','Passwords could be saved as readable text.','Store only a salted hash of each password.','Who are you?'],
 ['A customer could read another customer\'s orders','No rule says whose data is whose.','Roles and an owner check on every request.','What may you do?'],
 ['The API grows messy and unsafe','Paths and errors are invented ad hoc.','A clean, versioned API with validation.','A clean API'],
 ['Attackers send crafted input','The server trusts what it receives.','Validate input and use safe database calls.','Common attacks'],
 ['Database passwords sit inside the code','Secrets were pasted where the code lives.','Keep secrets outside the code.','Protecting secrets'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Who are you? (authentication)'))
parts.append(p('<b>Authentication</b> means proving who you are. The simplest proof is something only you know: a password. The hard part is not checking the password. The hard part is storing it safely, because databases do get stolen. That is, we must assume that one day an attacker will read the whole users table, and design so that this still does not reveal any password.'))
parts.append(p('So the backend never stores the password. It stores a <b>hash</b>: the output of a one-way function that turns the password into a fixed-length scrambled value that cannot be turned back. To stop attackers from using ready-made tables of common hashes, each user also gets a random <b>salt</b> that is mixed in before hashing. Real systems use a deliberately slow hash designed for passwords (such as bcrypt or Argon2), so guessing millions of passwords per second becomes impossible. By this I mean the slowness is a feature: one login takes a fraction of a second, but a guessing attack takes years.'))
parts.append(img('sbs_06_login_flow.png','Diagram 1: The login flow, from typed password to a signed token.','<b>How to read Diagram 1:</b> First, read the arrows from top to bottom, because time moves downward. Arrow 1 sends the email and password over HTTPS from Step 2. Arrows 2 and 3 fetch the stored salted hash from the database. Then the backend hashes the typed password the same way and compares the two, and arrow 4 returns a signed token only if they match. That is, the password itself is never stored and never travels back.'))
parts.append(table(['Term','Plain meaning','Example in FoodTown'],[
 ['Authentication','Proving who you are.','Email plus password at login.'],
 ['Hash','A one-way scramble of the password. It cannot be reversed.','Only the hash is saved in the users table.'],
 ['Salt','A random value added before hashing so identical passwords give different hashes.','Each user row has its own salt.'],
 ['Slow hash (bcrypt, Argon2)','A hash made slow on purpose to defeat mass guessing.','One login costs about 100 milliseconds of compute.'],
 ['Multi-factor authentication','A second proof, such as a code sent to a phone.','Offered to restaurant owners and admins first.'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Staying logged in'))
parts.append(p('Checking the password on every request would be slow and would force the app to keep the password. So after one successful login the backend hands out a proof of login, and the app shows that proof with each later request. There are two common designs, and the choice has a real consequence for later steps.'))
parts.append(table(['Design','How it works','Strength','Weakness'],[
 ['Server session cookie','The server keeps a session record and gives the browser a random id.','Easy to cancel: delete the record.','Every server must reach the same session store, which complicates scaling out.'],
 ['Signed token (JWT)','The server gives a signed document that holds the user id, role and an expiry time. Any server can verify the signature.','No shared session store, so servers stay interchangeable.','Hard to cancel before it expires, so lifetimes must be short.'],
]))
parts.append(p('&nbsp;'))
parts.append(p(f'{B("Our choice:")} FoodTown uses a signed token that expires after 1 hour. The reason looks ahead: Step 5 adds several backend servers behind a load balancer, and a token that any server can verify means no shared session store is needed. That is, we pick the design that will not have to be undone later. The cost is that a stolen token works until it expires, so we keep the lifetime short and send tokens only over HTTPS.'))
parts.append(h2('What may you do? (authorization)'))
parts.append(p('<b>Authorization</b> decides what a logged-in person is allowed to do. The common model is <b>role-based access control</b>: every user has a role, and every action is allowed or refused by role. But a role alone is not enough. A customer may place an order, yet must see only their own orders. So the rule has two parts: the role allows the action, and the owner check allows this particular record.'))
parts.append(img('sbs_08_roles.png','Diagram 2: The three FoodTown roles and what each may do.','<b>How to read Diagram 2:</b> First, read each column as one role. Then notice the words "my own" and "sent to me": these mark actions that need an owner check as well as a role check. That is, the same API serves everyone, and the server decides case by case what each caller may touch.'))
parts.append(p('The rule that makes all of this safe is simple: <b>check on the server, never trust the app</b>. The app can hide a button, but a determined attacker can send any request by hand. If the server does not check, the check does not exist.'))
parts.append(img('sbs_07_token_request.png','Diagram 3: What the backend checks on every request before it touches the database.','<b>How to read Diagram 3:</b> First, follow the solid arrows from left to right: the request carries a token, the backend verifies it, then checks role and owner, and only then reaches the database. Then follow the red arrows down: a missing or expired token returns 401, and a valid token that lacks permission returns 403. That is, 401 means "we do not know who you are" and 403 means "we know, and the answer is no".'))
parts.append(h2('A clean API'))
parts.append(p('Once identity exists, the API needs a clear shape. We name things as <b>resources</b> (nouns such as restaurants and orders) and let the HTTP method say the action. We put a version in the path so that a future change does not break old apps. That is, the path says what, the method says how, and the version says which contract.'))
parts.append(table(['Endpoint','Who may call it','Success','Typical errors'],[
 ['POST /v1/auth/login','Anyone','200 with a token','400 bad input, 401 wrong password'],
 ['GET /v1/restaurants','Anyone','200 with a list','None expected'],
 ['POST /v1/orders','Customer','201 order created','400 bad input, 401, 403'],
 ['GET /v1/orders/{id}','The customer who owns it, the restaurant it is for, or an admin','200 with the order','401, 403, 404 not found'],
 ['PATCH /v1/orders/{id}','The restaurant it is for','200 with the new status','401, 403, 409 invalid status change'],
]))
parts.append(p('&nbsp;'))
parts.append(p('Two habits keep the API safe. <b>Validate every input</b> at the edge: the right type, length and range, and reject everything else with a 400. <b>Return consistent errors</b>: the same shape every time, with no internal detail such as file paths or database messages. By this I mean an attacker learns nothing useful from a failed request.'))
parts.append(h2('Common attacks and defences'))
parts.append(p('Most attacks on web backends are old and well known. Each one has a cheap, standard defence, and the defences cost far less than the damage.'))
parts.append(table(['Attack','What the attacker does','Defence'],[
 ['SQL injection','Types database commands into a form field so the server runs them.','Use parameterised queries, so input is always treated as data and never as a command.'],
 ['Cross-site scripting (XSS)','Plants a script in a field, such as a restaurant description, that runs in other people\'s browsers.','Escape everything we print into a page and set a content security policy.'],
 ['Brute-force login','Tries thousands of passwords against one account.','Slow password hashing, a temporary lockout, and rate limiting (Step 7).'],
 ['Broken access control','Changes an order number in the address to read someone else\'s order.','The owner check from the authorization section, on every record.'],
 ['Stolen token','Copies a token and replays it.','HTTPS only, short expiry, and an HTTP-only cookie where a browser is used.'],
]))
parts.append(p('&nbsp;'))
parts.append(p('These are the same entries that appear at the top of public lists of web risks, and broken access control is consistently the most common. That is why the owner check is the most important rule in this step.'))
parts.append(h2('Protecting secrets'))
parts.append(p('The backend needs secrets: the database password, the key that signs tokens, and later the payment key. If they sit inside the code, they travel everywhere the code goes, including copies and screenshots. The rule is to keep secrets <b>outside the code</b>. At this size that means environment variables set on the server and readable only by the backend\'s account. Later steps move them into a managed secrets store. That is, the code can be shared without exposing the keys, and a leaked key can be replaced without a new release.'))
parts.append(table(['Do','Do not'],[
 ['Read secrets from environment variables at startup.','Write passwords or keys in source files or in the repository.'],
 ['Use a different key for each environment.','Reuse the production key on a laptop.'],
 ['Rotate a key at once if it may have leaked.','Wait to see whether anyone used it.'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Cost and limits'))
parts.append(p('Everything in this step is design and code, so it adds almost nothing to the monthly bill. It does add a little compute for password hashing at each login. Compared with Step 2 the system is now safe to expose, but it still has the weaknesses below.'))
parts.append(table(['What still breaks','Why','Fixed in'],[
 ['Pages get slow as orders grow','Every request scans the tables; nothing is indexed or cached.','Step 4'],
 ['A password guesser can still try many times','There is no rate limit on the login endpoint yet.','Step 7'],
 ['A lunch rush can overload the machine','There is only one backend server.','Step 5'],
 ['A stolen token works until it expires','Tokens cannot be cancelled early.','Steps 5 and 11'],
]))
parts.append(p('&nbsp;'))
parts.append(h2('Series roadmap'))
parts.append(table(['Step','Title','New idea that enters','Status'],[
 ['1','The problem and the simplest system','Requirements, one server, one database','Written'],
 ['2','Put it on the internet','Cloud VM, DNS, firewall, HTTPS, service manager','Written'],
 ['3','Users and security','Login, permissions, a clean API','Written'],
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
 ('Security','1.4','Authentication, sessions, tokens and access control are the core of this step.'),
 ('Security','1.15.3','Secrets and encryption keys are kept outside the code and rotated.'),
 ('Security','1.5.6','API security: authentication on every endpoint, with consistent errors.'),
 ('API','1.5.3','The API uses REST resources and HTTP methods.'),
 ('API','1.5.4','We design endpoints, versions and error codes before building them.'),
 ('Networking','1.0.3','HTTPS from Step 2 protects the password and the token in transit.'),
 ('Database','1.8','The users table stores only salted hashes, and queries are parameterised.'),
 ('Backend','1.9','The backend verifies tokens and applies role and owner checks.'),
 ('Frontend','1.10','The app stores the token and shows only what the role allows.'),
 ('Distributed Systems','2.2.7','Rate limiting is previewed here as the defence against brute force.'),
]
parts.append(table(['Pillar','Topic','Status','How it is used here'],[[a,link(c),L[c][2],h] for a,c,h in use]))
parts.append(h2('Check your understanding'))
parts.append(p('1. What is the difference between a 401 and a 403 response, and which check produces each?<br>2. Why does FoodTown store a salted slow hash instead of the password, and what does the salt stop?<br>3. Why did we choose a signed token over a server session, and what did that choice cost us?'))
body=''.join(parts)
CSS='body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}'
doc='<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 3</title><style>'+CSS+'</style></head><body>'+body+'</body></html>'
open('step3.html','w',encoding='utf-8').write(doc)
print(len(doc))
