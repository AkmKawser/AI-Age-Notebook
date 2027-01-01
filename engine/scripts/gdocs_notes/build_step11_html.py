"""Builds the HTML of Step 11 (money) for the Project series.

Output: step11.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-yzngzuumqfhe.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step11.html'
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
parts.append('<h1>Step 11: Money. Payments, Idempotency and Hardening</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 11 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Networking or Reliability). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('Fundamentals', '1.8.1', 'SQL and ACID: why a payment must happen completely or not at all.'),
    ('Fundamentals', '1.15.3', 'Cloud IAM, secrets and encryption: who may touch money data, and how keys are kept.'),
    ('Networking', '1.5b.6', 'Webhooks: how the payment provider calls us back with the final result.'),
    ('Networking', '1.5b.11', 'Messaging and resiliency: the transactional outbox, retries and circuit breakers.'),
    ('Data', '2.3.7', 'Distributed transactions: why we use a saga and an outbox instead of two-phase commit.'),
    ('Messaging', '2.5.3', 'Delivery guarantees: at-most-once, at-least-once and exactly-once.'),
    ('Reliability', '2.6.3', 'Retries with exponential backoff and full jitter: how to retry without causing a storm.'),
    ('Reliability', '2.6.4', 'Circuit breakers and bulkheads: stop a failing provider from dragging us down.'),
    ('Edge', '2.2.8', 'DDoS protection, WAF and bot mitigation: the first wall in front of the payment pages.'),
    ('Case study', '2.8.9', 'A payment system and financial ledger: a larger version of the design told here.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 10 the customer can watch the courier move on a live map, and the dispatcher finds nearby couriers in milliseconds. The app now feels alive. But a food-delivery app lives on one moment that was only touched lightly so far: <b>the customer taps Pay</b>. Until now, a payment was just one more request.'))
parts.append(p('Here is the danger. The customer taps Pay, the screen spins, and the phone goes through a tunnel. The app gets no answer, so it asks again. The server had in fact charged the card the first time. The second request charges it again. The customer sees two charges for one dinner, support gets an angry call, and a refund costs money and trust. In a food app, a slow image is a small problem. A wrong charge is a big one.'))
parts.append(p(f'{B("Key idea:")} treat money as the most careful part of the system. First, give every payment attempt a unique <b>idempotency key</b> (that is, a label that makes a repeat of the same request safe). Second, never handle card numbers: let a <b>payment provider</b> hold them, and keep only a token. Third, record every movement of money in an append-only <b>ledger</b>. Fourth, expect every call to fail sometimes, so use timeouts, retries with jitter and circuit breakers. Fifth, add several layers of <b>hardening</b> so that one weak spot is not a breach.'))

parts.append(h2('What breaks in Step 10'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['A customer is charged twice', 'The app retries after a timeout, and the server treats it as a new payment.', 'An idempotency key on every payment request.', 'Idempotency'],
    ['Card numbers sit in our database', 'We took the card form into our own servers.', 'The provider holds the card, we keep a token.', 'The payment flow'],
    ['The order says unpaid, but money was taken', 'The provider answered after our request had given up.', 'A webhook from the provider, and a state machine.', 'The payment flow'],
    ['Nobody can explain where the money went', 'Balances are single numbers that get overwritten.', 'An append-only double-entry ledger.', 'The ledger'],
    ['Order and payment disagree', 'They are two services, and no single database transaction covers both.', 'A saga with an outbox.', 'Across services'],
    ['The provider is slow, so our whole app is slow', 'Every request waits and retries on a failing call.', 'Timeouts, jittered retries and a circuit breaker.', 'When a call fails'],
    ['Attackers try thousands of stolen cards', 'The payment endpoint has no limits or filters.', 'WAF, rate limits, fraud checks and logs.', 'Hardening'],
]))

parts.append(h2('Measure first'))
parts.append(p('Money work is not about speed. It is about <b>never being wrong</b>, so we measure how often things go wrong, not only how fast they go. By this I mean that a small failure rate, multiplied by many payments, becomes a daily event.'))
parts.append(table(['Term', 'Plain meaning', 'Example in FoodTown'], [
    ['Payment rate', 'How many payments start each second at the busiest time.', '30 per second at the dinner peak.'],
    ['Timeout rate', 'How many requests get no answer in time and are retried.', '2 percent, so about 36 retried payments every minute.'],
    ['Cost of one duplicate', 'What a double charge costs us.', 'The refund, a support call and a lost customer, far more than the meal.'],
    ['Amount format', 'How money is stored.', 'Whole numbers of the smallest unit: 2,000 cents, never 20.00 as a float.'],
    ['Provider fee', 'What the provider keeps from each payment.', 'Often a percent plus a small fixed fee, so it is a main cost line.'],
    ['Reconciliation gap', 'The difference between our ledger and the provider report.', 'Must be zero at the end of every day.'],
]))
parts.append(p('These are illustrative numbers; yours come from your own payment statistics. Two readings matter. First, 36 retried payments a minute means that, without protection, about 36 customers a minute could be charged twice, so the fix is not optional. Second, money is stored as whole numbers because floating-point numbers cannot hold values like 0.10 exactly, and a tiny error repeated a million times is a real loss.'))

parts.append(h2('Why money is different'))
parts.append(p('Most data in FoodTown can be a little stale or a little late. Money cannot. When a customer pays, several changes must happen together: the charge is recorded, the order becomes paid, and the restaurant is told to cook. Either all of them happen or none of them. That rule is a <b>transaction</b>, and a database that follows it is called <b>ACID</b>: Atomic (all or nothing), Consistent (rules are kept), Isolated (two payments do not disturb each other) and Durable (once saved, it survives a crash).'))
parts.append(p('The history: the idea of a transaction was developed by Jim Gray and others in the late 1970s and early 1980s at IBM, Tandem and elsewhere, for banks and airline booking. In 1983 Theo Haerder and Andreas Reuter gave the four properties the name ACID. Every serious payment system since has leaned on it.'))
parts.append(p(f'{B("Why is it called a transaction?")} The word comes from the Latin <i>transigere</i>, to carry through or settle a matter between two parties. A database transaction is the same: a deal between two sides that is carried through to the end, or cancelled completely.'))
parts.append(p(f'{B("Software or hardware?")} A transaction is <b>software</b>: the database engine writes the change first into a <b>write-ahead log</b> and then into the tables, so that after a crash it can finish or undo the work. That log lives on <b>hardware</b>, a disk or SSD, and a good setup keeps copies on more than one machine. A real-life picture is a bank counter slip: the clerk stamps it only when both the cash and the account entry are done, and a half-finished slip is torn up.'))

parts.append(h2('Idempotency: making a retry safe'))
parts.append(p('Retries are good. They hide short network problems from the customer. But a retry of a payment is dangerous if the server cannot tell it from a new payment. The fix is an <b>idempotency key</b>. The app creates a random id, for example "K1", when the customer taps Pay, and sends it with the request. The payment service saves the key together with the result. If the same key arrives again, it does not charge again. It returns the saved result. So the customer can tap ten times, or the app can retry ten times, and the card is charged once.'))
parts.append(p('The history: the word <b>idempotent</b> was introduced by the mathematician Benjamin Peirce in 1870 for something that gives the same result when applied again, like multiplying by 1. Programmers later used it for safe operations: reading a page twice changes nothing. Payment companies, above all Stripe in the mid-2010s, made the <b>Idempotency-Key</b> header a standard habit for any request that moves money.'))
parts.append(p(f'{B("Why is it called idempotent?")} The parts of the word are Latin: <i>idem</i> (the same) and <i>potent</i> (having power). An idempotent action has the same power the second time as the first: doing it again adds nothing. That is exactly what we want from "charge this card".'))
parts.append(p(f'{B("Software or hardware?")} An idempotency key is <b>software</b>: a unique string and one row in a database table, with a rule that the key must be unique. It is kept on ordinary database <b>hardware</b>. A real-life picture is a numbered cheque or a ticket number: if a shop clerk sees the same numbered slip twice, they know it is the same sale, not a second one.'))
parts.append(img('sbs_51_idempotency.png', 'Diagram 1: A retry with and without an idempotency key.', '<b>How to read Diagram 1:</b> First, look at the left side. The phone sends "Pay 20", gets no answer, and sends it again, so the payment service writes two charges and takes 40. Second, look at the right side. Both requests carry the same key, K1. Third, the service sees that K1 was already used, skips the charge and returns the saved result. The customer is charged once, however many times the app retries.'))
parts.append(table(['Rule', 'What to do', 'Why'], [
    ['Who makes the key', 'The client creates it, once per payment intent, and keeps it for all retries.', 'The server cannot guess that two requests are the same.'],
    ['Where it is stored', 'In a table with a unique rule, in the same transaction as the charge record.', 'Two simultaneous requests cannot both succeed.'],
    ['What is saved', 'The key, a fingerprint of the request, and the final result.', 'The same key with a different amount must be rejected.'],
    ['How long', 'Keep keys for at least a day or more.', 'Retries can come late.'],
    ['What it does not do', 'It does not stop a customer who deliberately starts a second order.', 'A new order is a new intent with a new key.'],
]))
parts.append(p('This links to the delivery guarantees of messaging. <b>At-most-once</b> means a message may be lost but is never repeated. <b>At-least-once</b> means it is never lost but may be repeated. <b>Exactly-once</b> across a network is, in practice, very hard to achieve. The common answer in payments is to take at-least-once delivery, which retries until success, and to add idempotency, so that repeats do no harm. The result behaves like exactly-once for the customer.'))

parts.append(h2('The payment flow'))
parts.append(p('Now follow one payment. The customer enters the card in a form that belongs to the <b>payment provider</b>, such as a bank or a payment company. The provider returns a <b>token</b>, a random code that stands for that card. The app sends the token to our order service, which asks the payment service to charge the token with an idempotency key. The payment service calls the provider, writes the result to the ledger, and the order becomes PAID.'))
parts.append(p('Why not take the card number ourselves? Because then we would have to follow the strict <b>PCI DSS</b> rules (the Payment Card Industry Data Security Standard), which cover how card data is stored, sent and guarded. The standard was created in 2004 by the big card brands (Visa, Mastercard, American Express, Discover and JCB), and a shared council took it over in 2006. If the card number never reaches our servers, most of that burden stays with the provider, and a break-in on our side cannot leak card numbers.'))
parts.append(p(f'{B("Software or hardware?")} A payment card is a mix. The plastic carries a <b>hardware</b> chip, a tiny computer that signs each payment with a secret key that never leaves it, and an antenna for tap-to-pay. This design is called <b>EMV</b>, named after Europay, Mastercard and Visa, who set the standard in the 1990s. The tokens, the charge request and the ledger are <b>software</b> on our side. A real-life picture is a signed cheque with a stamp that cannot be copied: the chip is the stamp, and our software only checks that the stamp is good.'))
parts.append(photo('sbs_p8_emv_card.jpg', 'Real-life photo: the back of a payment card, with its chip and the copper antenna that wraps around it. The chip is hardware that signs each payment. Personal data is blacked out in the original (photo by iToms, CC BY-SA 3.0 de, via Wikimedia Commons).', 380))
parts.append(img('sbs_52_payment_flow.png', 'Diagram 2: The payment flow from tap to paid order.', '<b>How to read Diagram 2:</b> First, the app sends a token, not a card number, to the order service. Second, the order service asks the payment service to charge, with an idempotency key. Third, the payment service calls the provider. Fourth, the result is written into the ledger. Fifth, the provider also sends a <b>webhook</b>, a call back to us, that confirms the final result even if our first request timed out. Sixth, the order is marked PAID.'))
parts.append(p('The <b>webhook</b> deserves care. The word was coined by Jeff Lindsay in 2007 for a "web callback": instead of us asking the provider again and again, the provider calls a web address of ours when something happens. Three rules keep webhooks safe. <b>Check the signature</b>, because anyone can call a public address. <b>Be idempotent</b>, because providers retry the same webhook. <b>Answer quickly</b>, and do the slow work in a queue. A real-life picture is the doorbell: the courier rings when the parcel is here, and we check who is at the door before opening.'))
parts.append(table(['State', 'Meaning', 'What happens next'], [
    ['CREATED', 'The payment intent exists with its key.', 'We call the provider.'],
    ['PENDING', 'The provider has it, and the answer is not final.', 'Wait for the webhook, and poll as a backup.'],
    ['AUTHORIZED', 'The bank has reserved the money.', 'Capture it when the restaurant accepts.'],
    ['CAPTURED', 'The money is really taken.', 'Order is PAID. Ledger entries are final.'],
    ['FAILED', 'The card was refused or an error came back.', 'Show a clear message and allow another try.'],
    ['REFUNDED', 'Money was returned, fully or in part.', 'A reversing ledger entry is added.'],
]))
parts.append(p('Only forward moves are allowed in this <b>state machine</b>: a payment cannot go from FAILED to CAPTURED without a new attempt. Writing the allowed moves down in a table makes a whole class of odd bugs impossible.'))

parts.append(h2('The ledger'))
parts.append(p('An <b>order</b> row that says "paid" is not enough for a business. Somebody must be able to answer: where did each coin go? The answer is a <b>ledger</b>: a list of entries that only ever grows. Each payment is written as two or more lines, and the total of the debits must equal the total of the credits. That is <b>double-entry bookkeeping</b>.'))
parts.append(p('The history: double-entry bookkeeping was described in print by the Italian friar Luca Pacioli in 1494, in his book <i>Summa de arithmetica</i>, printed in Venice, and merchants had used the method before that. It lasted over five hundred years because it makes mistakes visible: if the two sides do not match, something is wrong.'))
parts.append(p(f'{B("Why is it called a ledger?")} The word comes from the Middle English <i>leggen</i>, to lay, and <i>liggen</i>, to lie: a big book that lies open on the desk. The name fits a record that stays in one place and is added to line after line, and never torn out.'))
parts.append(p(f'{B("Software or hardware?")} Our ledger is <b>software</b>: a database table with strict rules, where rows can be inserted but never updated or deleted. It sits on database <b>hardware</b> with replicas and backups. A real-life picture is the paper accounting book that a shopkeeper keeps: you never erase a line, you write a new line that corrects the old one.'))
parts.append(img('sbs_53_ledger.png', 'Diagram 3: A double-entry ledger for one 20 payment.', '<b>How to read Diagram 3:</b> First, each entry has two lines. For a 20 payment, the customer card is debited 20, and FoodTown holding is credited 20. Second, the money is then split: 14 to the restaurant, 3 to the courier and 3 to FoodTown as the fee. Each split is again two lines. Third, add up the Debit column and the Credit column: both give the same total. If a mistake is found, no line is edited. A new reversing entry is added.'))
parts.append(table(['Rule', 'What to do', 'Why'], [
    ['Money type', 'Whole numbers of the smallest unit, plus a currency code.', 'No rounding errors.'],
    ['Entries', 'Insert only. Never update or delete.', 'The history stays trustworthy.'],
    ['Balance', 'Computed from entries, or a cached total that can be rebuilt.', 'A single stored number can silently drift.'],
    ['Each entry', 'Has a unique id, a time, the payment id and the idempotency key.', 'Easy to trace and to deduplicate.'],
    ['Reconciliation', 'Every day, compare the ledger with the provider report and investigate every difference.', 'Finds lost webhooks and bugs early.'],
]))

parts.append(h2('Across services: saga and outbox'))
parts.append(p('Since Step 8 the order service and the payment service are separate, each with its own database. Inside one database, a transaction can cover both changes. Across two databases it cannot. The old answer was <b>two-phase commit</b>, described by Jim Gray in the late 1970s: a coordinator asks everyone "can you commit?" and then says "commit". It is correct, but slow, and if the coordinator fails at the wrong time, everyone waits. Modern systems usually pick something lighter.'))
parts.append(p('A <b>saga</b> is a chain of small local transactions. Each step has an undo step, called a <b>compensation</b>. For an order: reserve the order, charge the card, tell the restaurant. If the restaurant rejects the order, the saga runs the undo for the earlier steps: refund the card, release the order. The idea comes from a 1987 paper by Hector Garcia-Molina and Kenneth Salem, who named it after a long story told in parts.'))
parts.append(p('A second problem hides here. A service must save its own change and also publish an event, such as "payment captured". If it saves and then crashes before publishing, the event is lost. The fix is the <b>transactional outbox</b>: in the same database transaction, the service writes the change and also a row into an "outbox" table. A small relay process reads the outbox and publishes the events, and it can retry safely because consumers are idempotent.'))
parts.append(p(f'{B("Software or hardware?")} Sagas and the outbox are <b>software</b> patterns: a few tables, a relay process and some handler code. They run on the same servers and databases as before. A real-life picture is a trip booking. You book the flight, then the hotel, then the car. If the car is not available, you cancel the hotel and the flight in reverse order, and each cancellation is a step you planned from the start.'))
parts.append(table(['Approach', 'How it works', 'Good', 'Bad'], [
    ['Two-phase commit', 'One coordinator asks all databases to commit together.', 'Strong, all-or-nothing.', 'Slow, and it can block if the coordinator fails.'],
    ['Saga', 'Local steps, each with an undo step.', 'Scales, no global lock.', 'More code, and temporary in-between states.'],
    ['Outbox', 'Save the change and the event in one local transaction.', 'No lost events.', 'Needs a relay, and events can repeat.'],
]))

parts.append(h2('When a call fails'))
parts.append(p('The payment provider is a service we do not control. Sometimes it is slow, and sometimes it is down. How we react decides whether one bad hour for the provider becomes a bad hour for FoodTown. Three tools work together.'))
parts.append(p('First, a <b>timeout</b>: every call must have a time limit, for example 3 seconds, so that a hanging call does not hold a worker forever. Second, a <b>retry with exponential backoff and jitter</b>: wait 1 second, then 2, then 4, and so on, and add a random amount to each wait. The random part, called jitter, matters because without it thousands of clients retry at the same moment and make the problem worse. Marc Brooker of Amazon showed in a 2015 article that <b>full jitter</b>, a random wait between zero and the backoff limit, spreads the load best. Third, a <b>circuit breaker</b>: if many calls in a row fail, stop calling for a short time and answer at once with "try later", then test with a single call.'))
parts.append(p(f'{B("Why is it called a circuit breaker?")} In a house, the electrical circuit breaker cuts the power when too much current flows, so the wires do not burn. The software version cuts the calls when too many fail, so the failing service is left to recover. Michael Nygard described the pattern in his 2007 book <i>Release It!</i>. A related idea is the <b>bulkhead</b>, named after the watertight walls in a ship: give the payment calls their own pool of workers, so that if they jam, the menu pages still work.'))
parts.append(p(f'{B("Software or hardware?")} A circuit breaker in software is a small piece of code with a counter and three states: closed (calls pass), open (calls are refused) and half-open (one test call). It runs inside our own services on ordinary <b>hardware</b>. The electrical breaker in the fuse box is the real-life <b>hardware</b> twin, and the idea is the same.'))
parts.append(table(['Tool', 'Setting for FoodTown', 'What it prevents'], [
    ['Timeout', '3 seconds for the provider call.', 'Workers stuck on a slow call.'],
    ['Retry', 'Up to 3 times, backoff from 1 second, full jitter, always with the same idempotency key.', 'Short network problems reaching the customer.'],
    ['Circuit breaker', 'Open after 50 percent failures over 20 calls, for 30 seconds.', 'A retry storm against a sick provider.'],
    ['Bulkhead', 'A separate worker pool for payments.', 'A payment problem freezing the whole app.'],
    ['Fallback', 'A clear message and a saved cart: "Payment is busy, we kept your order."', 'Lost orders and angry customers.'],
]))

parts.append(h2('Hardening'))
parts.append(p('<b>Hardening</b> means making the system harder to break or abuse, by removing weak spots and adding layers. Think of a shop that keeps money: a street door, a counter, a locked till and a safe, plus a camera. If a thief passes one, the next one stops them. Money systems follow the same <b>defence in depth</b>.'))
parts.append(p('Payment pages attract a special attack called <b>card testing</b>: criminals try thousands of stolen card numbers with tiny payments to see which still work. Defences are rate limits per user and per address, a bot check on risky actions, fraud scores from the provider, and alarms on many failed payments in a row. The edge has a <b>WAF</b> (web application firewall, which filters bad web requests) and <b>DDoS protection</b>, which absorbs floods of traffic. DDoS attacks became widely known after the 2016 Mirai botnet attack on the DNS provider Dyn knocked many large sites offline for hours.'))
parts.append(p(f'{B("Software or hardware?")} Hardening is mostly <b>software</b> settings: firewall rules, permissions, encryption and checks. But it protects <b>hardware</b> too, and some parts are special devices. A <b>hardware security module</b> (an HSM, a tamper-proof box) can hold the most important encryption keys, and cloud key services offer the same service without owning the box. A real-life picture is the bank safe, with a time lock and a guard, around the vault key.'))
parts.append(img('sbs_54_hardening.png', 'Diagram 4: Several walls between an attacker and the money.', '<b>How to read Diagram 4:</b> First, a request goes from the client through the edge, where the WAF and DDoS protection block floods and bad requests. Second, the gateway checks login, rate limit and size. Third, the services run with least privilege, which means each one gets only the permissions it needs, and their secrets sit in a vault. Fourth, the database is encrypted and its backups are tested. Along the bottom, TLS protects every connection, timeouts and breakers protect against failure, and every action is logged.'))
parts.append(table(['Area', 'What to do', 'Why'], [
    ['Card data', 'Use provider tokens. Never log or store card numbers.', 'Cuts the PCI burden and the damage of a leak.'],
    ['Secrets', 'Keep keys and passwords in a secrets manager, rotate them, never put them in code.', 'A key in a repository is a key for everyone.'],
    ['Permissions', 'Least privilege: each service gets only the rights it needs.', 'A bug in one service cannot read everything.'],
    ['Encryption', 'TLS in transit, encryption at rest, keys in a key service.', 'Stolen disks and sniffed traffic stay useless.'],
    ['Input', 'Check all input, limit sizes, use prepared statements for the database.', 'Stops injection and abuse.'],
    ['Webhooks', 'Verify signatures, accept only known senders, ignore repeats.', 'Nobody can fake a "paid" message.'],
    ['Audit log', 'Record who did what and when, in a store that cannot be edited.', 'A problem can be traced and proven.'],
    ['Backups', 'Automatic, encrypted, and restored in a test every month.', 'A backup never restored is only a hope.'],
]))

parts.append(h2('Our choice'))
parts.append(p('For FoodTown we keep the design small and strict. The app uses the provider\'s form and sends only a <b>token</b>. Every payment request carries an <b>idempotency key</b> that is stored with the charge in one transaction. The payment service keeps a <b>state machine</b> and an <b>append-only double-entry ledger</b> in its own database. The provider\'s <b>webhooks</b> are verified, idempotent and processed through a queue. The order and payment services cooperate through a <b>saga</b> and a <b>transactional outbox</b>. Calls to the provider have a <b>timeout, jittered retries, a circuit breaker and a bulkhead</b>. The edge has a <b>WAF and DDoS protection</b>, secrets are in a vault, and every payment action is logged. We do not build our own card vault, our own fraud engine or a full two-phase commit, because the measurements and the rules do not ask for them.'))
parts.append(table(['Need', 'Choice', 'Why it is enough', 'What would change it'], [
    ['Never charge twice', 'Idempotency key, unique in the database', 'Simple and proven.', 'Many payment types: a shared idempotency service.'],
    ['Keep cards safe', 'Provider tokens', 'Smallest PCI scope.', 'Own card vault: only for a very large company.'],
    ['Know where money went', 'Double-entry ledger, insert only', 'Every cent can be explained.', 'Many currencies and partners: a dedicated ledger service.'],
    ['Keep services in step', 'Saga plus outbox', 'No global lock.', 'Very strict needs: consider two-phase commit inside one vendor.'],
    ['Survive provider trouble', 'Timeout, jitter, breaker, bulkhead', 'Contains the damage.', 'Critical revenue: add a second provider as a backup.'],
    ['Resist attackers', 'WAF, DDoS shield, rate limits, vault, audit log', 'Defence in depth.', 'Heavy fraud: add a fraud engine and manual review.'],
]))

parts.append(h2('The request flow now'))
parts.append(table(['Step', 'What happens', 'Who does it'], [
    ['1', 'The customer enters the card in the provider form and gets a token. The app creates an idempotency key.', 'Customer app, provider'],
    ['2', 'The app sends the token and key. The edge filters the request and the gateway checks login and limits.', 'WAF, gateway'],
    ['3', 'The order service asks the payment service to charge, passing the same key.', 'Order service, payment service'],
    ['4', 'The payment service saves the key and a CREATED payment in one transaction, then calls the provider with a timeout.', 'Payment service, database'],
    ['5', 'The provider answers, or the call is retried with jitter under the same key. A breaker protects us if the provider is down.', 'Payment service, provider'],
    ['6', 'The result and the ledger entries are saved in one transaction, together with an outbox row.', 'Payment service, ledger'],
    ['7', 'A relay publishes "payment captured". The order becomes PAID and the restaurant is told to cook. A webhook later confirms the final state.', 'Outbox relay, order service, webhook handler'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Which step handles it'], [
    ['A retry cannot charge a customer twice.', 'A whole data center or zone can go down, taking payments with it.', 'Step 12'],
    ['Card numbers never reach our servers.', 'Releases, tests and monitoring are still partly done by hand.', 'Step 13'],
    ['Every cent has a traceable ledger entry.', 'We have not counted the full monthly bill of all these parts.', 'Step 14'],
    ['A slow provider cannot freeze the whole app.', 'A bad deploy of the payment service could still break payments.', 'Step 13'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'What drives the cost', 'Illustrative size for FoodTown', 'How to keep it low'], [
    ['Provider fees', 'A percent of every payment plus a small fixed fee.', 'Usually the biggest money line, far above servers.', 'Negotiate at volume, and avoid failed and repeated attempts.'],
    ['Disputes and refunds', 'Chargebacks and support time.', 'A small share of orders, but each one is expensive.', 'Clear receipts, fraud checks and quick refunds.'],
    ['Ledger database', 'Rows kept forever.', 'Small: a few rows per order.', 'Archive old months to cheap storage, keep them readable.'],
    ['Security services', 'WAF, DDoS shield, key service and vault.', 'A modest monthly fee per service.', 'Use managed services, and turn on only the rules you need.'],
    ['Compliance', 'PCI questionnaire and audits.', 'Small, because the provider holds the cards.', 'Keep card data out of our systems.'],
]))
parts.append(p('These sizes are illustrative, and real prices change, so check your provider\'s price list. Step 14 turns them into a full cost review. The limits to remember are these: idempotency keys protect only the requests that carry them, a webhook can arrive late or twice, a saga leaves short in-between states that the screens must explain, and no set of walls replaces regular tests, so Step 13 adds them.'))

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
    ['12', 'When things fail', 'Multiple zones and disaster recovery', 'Planned'],
    ['13', 'Shipping safely', 'CI/CD, testing, monitoring, infrastructure as code', 'Planned'],
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. A customer taps Pay and the app retries after a timeout. Explain how an idempotency key makes the second request harmless, and what must be stored with the key.<br>2. Why do we let the provider hold card numbers, and what is a token?<br>3. Why is a ledger insert-only, and how do you fix a wrong entry?<br>4. The order service and the payment service have separate databases. Describe how a saga and an outbox keep them in step.<br>5. The provider becomes slow. Name the three tools that stop this from freezing FoodTown, and say what jitter adds to retries.'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 11</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
