"""Builds the HTML of Step 7 (queues, workers, retries, rate limiting) for the Project series.

Output: step7.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-ouhblxcziufb.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'step7.html'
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
parts.append('<h1>Step 7: Slow Jobs and Sudden Bursts, Queues, Workers and Rate Limiting</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; {B("Step:")} 7 of 14 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Before the story starts, here is what this step uses. Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group, such as Networking or Database). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
BK = next(c for c, v in L.items() if v[0].startswith('Science of Backend'))
use = [
    ('Backend', BK, 'The backend code that decides what must finish now and what can be handed to a queue.'),
    ('Operating Systems', '1.7.6', 'Thread pools and async workers: how one worker handles several jobs at once.'),
    ('Messaging', '2.5.1', 'Task queues against commit logs: why FoodTown uses a task queue here.'),
    ('Messaging', '2.5.3', 'Delivery guarantees: at most once, at least once, and why duplicates must be harmless.'),
    ('Messaging', '2.5.4', 'Backpressure and queue-based load leveling: the queue absorbs the burst.'),
    ('Resilience', '2.6.1', 'Failure modes: partial failures and the retry storm that makes an outage worse.'),
    ('Resilience', '2.6.3', 'Retries with exponential backoff and full jitter.'),
    ('Edge', '2.2.7', 'Rate limiting and load shedding: saying no early, and dropping low-priority work first.'),
    ('Operations', '2.7.6', 'Autoscaling by queue depth: adding workers when the backlog grows.'),
    ('Cloud', '1.19.5', 'Managed queues and topics on a cloud provider (SQS and SNS).'),
    ('Scheduling', '2.8.14', 'Scheduled jobs and cron: work that starts by the clock, not by a customer.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('In Step 6 the database stopped being the limit. One leader takes the writes, two followers answer the reads, and orders are split by city across shards. A customer who taps Place order now reaches a healthy backend, and the database answers quickly. But a new kind of trouble has appeared, and it comes from inside the request itself. Placing an order takes about three seconds, and on some evenings it hangs or fails. That is, the database is fast, but the request still does too much before it answers.'))
parts.append(p('There is a second trouble, which comes from outside. On Friday FoodTown sends a push message, "50 percent off pizza tonight", to every customer. Two minutes later the traffic is four times the normal peak. A few evenings after that, a broken partner app began calling the menu endpoint a thousand times a second. The system has no way to say "slow down" or "wait your turn".'))
parts.append(p(f'{B("Key idea:")} not every piece of work has to finish before the customer gets an answer, and not every request has to be served at once. Split the work into <b>what must be done now</b> and <b>what can be done soon</b>, and put the second kind into a <b>queue</b> for background <b>workers</b>. Then protect the front door with a <b>rate limiter</b> that turns away or slows down callers who ask for too much.'))

parts.append(h2('What breaks in Step 6'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['Placing an order takes about 3 seconds', 'The request sends the email, the SMS and the PDF itself, one after another, before it replies.', 'Do only the essential part now. Hand the rest to workers.', 'What can wait, Queues'],
    ['Orders fail when the email provider is slow', 'The request waits for the provider, so a slow provider makes every order slow, and a down provider makes it fail.', 'The worker talks to the provider, not the customer request, and retries later.', 'Workers, Retries'],
    ['Some customers get two receipts, or none', 'A crashed or repeated job is run again with no check, or is lost with no record.', 'Make every job safe to repeat, and keep failed jobs in a dead-letter queue.', 'Delivery guarantees, Retries'],
    ['A promotion floods the system for two minutes', 'Work arrives much faster than it can be done, and nothing holds the extra work.', 'A queue holds the burst. Workers drain it at their own speed.', 'Backpressure and load leveling'],
    ['One broken app uses all the capacity', 'The API accepts any number of requests from anyone.', 'A rate limit per caller, with a clear "too many requests" answer.', 'Rate limiting'],
    ['The nightly sales report is started by hand', 'Nothing starts work by the clock.', 'A scheduler that puts the job into the queue at the right time.', 'Scheduled jobs'],
]))

parts.append(h2('Measure first'))
parts.append(p('Before adding parts, find where the time goes and what the bursts look like. A queue added in the wrong place only moves the delay somewhere else. We look at four things. By this I mean we measure the request from the inside, not only from the customer\'s side.'))
parts.append(table(['Term', 'Plain meaning', 'Example in FoodTown'], [
    ['Time inside the request', 'How long each step of one request takes, added up.', 'Save order 50 ms, email 1.5 s, SMS 1 s, PDF 0.5 s: about 3 seconds in all.'],
    ['Peak against average rate', 'How much busier the busiest minutes are than a normal minute. A short, sharp peak is called a burst.', 'Normal Friday peak: 600 requests per second. After the promotion: 2,400 for two minutes.'],
    ['Service rate', 'How much work the system can finish each second.', 'The three backends and the shared stores handle about 1,000 requests per second.'],
    ['Backlog', 'Work that has arrived but is not finished yet.', 'During the burst, 1,400 extra requests arrive every second, so the backlog grows by about 168,000 over two minutes.'],
]))
parts.append(p('These are illustrative numbers; yours come from the monitoring tools. Two readings matter. First, 2 of the 3 seconds of an order are work the customer does not need to wait for. Second, the burst is short. A system that has to handle 2,400 requests per second only for two minutes does not need to be built for it all day. That is, we need a place to hold the extra work for a little while, and a way to turn away what is never going to be served.'))

parts.append(h2('What can wait?'))
parts.append(p('The first design question is simple: for each task in the request, can the customer\'s answer be correct without it? A good rule is that the reply is allowed the moment we can keep the promise. The promise is "your order is safely saved". Everything after that is follow-up work.'))
parts.append(table(['Task', 'Must finish before the reply?', 'Why', 'Where it runs'], [
    ['Check the dishes and prices, then save the order', 'Yes', 'The customer needs an order number, and a lost order is the one thing we must never allow (N4 in Step 1).', 'In the request'],
    ['Send the receipt email', 'No', 'The customer reads it later. A delay of seconds, or even a minute, hurts nobody.', 'Queue, worker'],
    ['Send the SMS to the restaurant', 'No, but soon', 'It should arrive within seconds, but the order is already safe without it.', 'Queue, worker (fast queue)'],
    ['Make the PDF invoice', 'No', 'Heavy work, and no one needs it this second.', 'Queue, worker'],
    ['Update loyalty points and statistics', 'No', 'Nobody looks at this during the order.', 'Queue, worker (slow queue)'],
    ['Tell the rider app a new order exists', 'No, but soon', 'Needed in seconds, and safe to retry.', 'Queue, worker (fast queue)'],
]))
parts.append(p('This changes the shape of the request. The backend saves the order, writes one small message into a queue for each follow-up task, and replies. The reply now takes about 100 milliseconds instead of three seconds. And if the email provider is down for an hour, the customer still gets an order number, because the email is no longer part of the request.'))

parts.append(h2('Queues'))
parts.append(p('A <b>queue</b> is a line of messages. A <b>message</b> is a small piece of data that describes a job, for example "send the receipt for order 4812 to this address". The backend that adds messages is the <b>producer</b>. The program that takes them out and does the work is the <b>consumer</b>, which in this step we call a <b>worker</b>. The queue sits between them, so the producer does not need to wait for the consumer. By this I mean the two sides become independent: they can run at different speeds, on different machines, and one can be down for a while without stopping the other.'))
parts.append(p('The name is plain. A queue is a line of people waiting their turn, and the usual rule is first in, first out. The idea is older than the web. Banks and airlines had message queuing on mainframes in the 1980s, IBM sold MQSeries from the 1990s, and open standards for message brokers followed in the 2000s. Amazon\'s Simple Queue Service (SQS), launched in beta in 2004, was the first service that Amazon Web Services offered to the public, and RabbitMQ, released in 2007, made the same pattern easy to run on your own machines. A good book on the patterns is Enterprise Integration Patterns by Gregor Hohpe and Bobby Woolf (2003).'))
parts.append(p(f'{B("Software or hardware?")} The queue is <b>software</b>, a program called a <b>broker</b> (examples: RabbitMQ, or a managed service such as SQS). It runs on real machines, which are <b>hardware</b>: servers with memory and disks, like the racks in the photo below. The broker keeps the messages in memory and also writes them to disk, so that a restart does not lose them. In a managed service the provider runs the machines, and keeps several copies of every message. That is, a message in the queue is protected in the same way as a row in the replicated database from Step 6.'))
parts.append(photo('sbs_p2_rack.jpg', 'Real-life photo: a rack of servers in a data room. The queue broker and the workers each run on machines like these (Wikimedia Commons).'))
parts.append(img('sbs_35_sync_vs_async.png', 'Diagram 1: All work inside the request, against slow work handed to a queue.', '<b>How to read Diagram 1:</b> First, look at the left side: the backend does everything in line, so the customer waits for the sum of all four steps. Second, look at the right side and follow arrow 1: the backend saves the order and replies. Third, follow arrows 2 and 3: a message goes into the queue, and workers do the slow tasks later. That is, the customer waits only for the part that must be finished.'))
parts.append(table(['Choice', 'How it works', 'Good for', 'Not good for'], [
    ['Task queue (RabbitMQ, SQS)', 'Each message is a job. One worker takes it, does it, and the message is then deleted.', 'Background jobs: emails, PDFs, image resizing, anything where each job is done once by one worker.', 'Replaying history, or many separate readers who each need every message.'],
    ['Commit log (Kafka, Pulsar)', 'Messages are kept in order for a long time. Readers remember their own position and can read again.', 'Event streams, many readers, replay. FoodTown uses this idea for live tracking in Step 10.', 'Simple job processing, where a plain queue is easier to run.'],
    ['Publish and subscribe (SNS, topics)', 'One message goes to many subscribers, each with its own queue.', 'One event with several effects, for example "order placed".', 'Work that must be done by exactly one program.'],
]))
parts.append(p(f'{B("Our choice:")} a managed task queue, for example SQS, in the same cloud as the rest of the system. One queue for urgent tasks (restaurant SMS, rider notice) and one for slow tasks (receipt, PDF, statistics), so that a pile of slow work can never delay an urgent one. Running our own RabbitMQ would also work, but then we would have to keep it alive ourselves.'))

parts.append(h2('Workers'))
parts.append(p('A <b>worker</b> is a program that repeats a small loop: ask the queue for a message, do the job, tell the queue "done", then ask again. It is the same backend code base, started in a different mode, and it runs on its own machines, not on the web backends. That separation matters. Web requests are short and need quick answers, while jobs can be long and heavy, and the two should never fight over the same CPU.'))
parts.append(p('Two details make the loop safe. First, when a worker takes a message, the queue does not delete it. It only hides it for a while, the <b>visibility timeout</b> (say 60 seconds). If the worker finishes, it sends an <b>acknowledgement</b> (an ack, a small "done" note) and the queue deletes the message. If the worker crashes, no ack arrives, the timeout passes, and the message becomes visible again for another worker. That is, a crash does not lose the job. Second, one worker can run several jobs at once with a <b>thread pool</b> (a fixed set of threads that each take one job), which is a topic of the operating system pillar. The pool size decides how many jobs a single worker handles together, and it should be set from tests, not guessed.'))
parts.append(img('sbs_36_queue_workers.png', 'Diagram 2: Backends put messages in the queue, workers take them, failed messages end in the dead-letter queue.', '<b>How to read Diagram 2:</b> First, follow arrow 1: the backends put messages into the order queue. Second, follow the green arrows marked 2: each worker takes one message at a time, so the work spreads without a rule from us. Third, look at the bottom: a message that fails five times is moved to the dead-letter queue instead of being tried forever. That is, the queue holds the work, the workers share it, and the dead-letter queue keeps what cannot be done.'))
parts.append(table(['Setting', 'What it controls', 'Example in FoodTown'], [
    ['Visibility timeout', 'How long a taken message stays hidden before another worker may take it.', '60 seconds for a receipt, 5 minutes for a PDF.'],
    ['Concurrency per worker', 'How many jobs one worker runs at once.', '10 threads, because jobs mostly wait for the network.'],
    ['Number of workers', 'How much total work is done each second.', '2 at night, up to 30 when the backlog is large.'],
    ['Maximum receive count', 'How many times a message may fail before it goes to the dead-letter queue.', '5 tries.'],
]))

parts.append(h2('Delivery guarantees, and why every job must be safe to repeat'))
parts.append(p('Because a worker can crash after doing the job but before sending the ack, the queue cannot know whether the job was done. It has to choose between two bad outcomes, and these choices are called <b>delivery guarantees</b>.'))
parts.append(table(['Guarantee', 'What it means', 'What can go wrong', 'Used for'], [
    ['At most once', 'A message is handed out one time, and never again, even if the worker crashes.', 'A job can be lost.', 'Data that may be dropped, such as a rough view counter.'],
    ['At least once', 'A message is handed out again until someone acknowledges it.', 'A job can run twice.', 'The common default, and our choice.'],
    ['Exactly once', 'The job takes effect one time only.', 'It is very hard to promise end to end. In practice it means at least once, plus a job that is safe to repeat.', 'Money, in Step 11.'],
]))
parts.append(p('FoodTown chooses <b>at least once</b>, because losing a receipt or a restaurant SMS is worse than sending one twice. That puts a duty on every job: it must be <b>idempotent</b>, a word that means repeating it gives the same result as doing it once. For a receipt, the worker first checks a small table of finished jobs, using the key "receipt, order 4812". If the key is there, the job was already done, and the worker only acknowledges the message. If it is not there, the worker sends the email and then writes the key. By this I mean the guard against doubles lives in our job, not in the queue.'))

parts.append(h2('Retries and the dead-letter queue'))
parts.append(p('Jobs fail for different reasons, and the right reaction differs. A <b>temporary</b> failure, such as a network timeout or a provider that is briefly overloaded, will probably work later, so we try again. A <b>permanent</b> failure, such as an email address that does not exist, will never work, so retrying only wastes effort.'))
parts.append(table(['Failure', 'Example', 'What the worker does'], [
    ['Temporary', 'The email provider answers "try again later" or times out.', 'Do not acknowledge. Retry after a wait.'],
    ['Permanent', 'The address is invalid, or the order was deleted.', 'Record the reason, acknowledge, and stop.'],
    ['Poison message', 'A message that crashes the worker every time, for example one with broken data.', 'After the allowed number of tries, move it to the dead-letter queue and raise an alert.'],
]))
parts.append(p('How long to wait matters a great deal. If a provider is struggling and every worker retries once a second, our own retries add to its trouble. This is a <b>retry storm</b>, a common way for a small failure to become a large one. Two habits prevent it. <b>Exponential backoff</b> doubles the wait after each failure (1 second, 2, 4, 8 and so on), so a problem gets room to recover. <b>Jitter</b> adds a random amount to each wait, so that thousands of workers do not all retry at the same instant. The combination, with the random part covering the whole wait, is called full jitter. The idea comes from the way Ethernet networks backed off after collisions in the 1970s, and it is now standard advice for cloud services.'))
parts.append(img('sbs_37_retries.png', 'Diagram 3: Retry with growing waits, then park the message in the dead-letter queue.', '<b>How to read Diagram 3:</b> First, follow arrows 1 and 2 at the top: the worker takes a message and tries to send it, and the provider answers with an error. Second, read the row of boxes from left to right: each failure is followed by a longer wait of 1, 2, 4 and then 8 seconds. Third, look at the end of the row: after the fifth failure the message moves to the dead-letter queue, where a person can look at it and replay it. That is, we retry politely and then stop.'))
parts.append(p('The <b>dead-letter queue</b> is an ordinary queue that holds the messages we gave up on. It is not a place to forget them. An alert tells the team when it is not empty, and after the cause is fixed the messages can be moved back to the main queue. Retries and their limits are covered in more depth in the resilience pillar, which also adds timeouts and circuit breakers; here we use only the part a queue needs.'))

parts.append(h2('Backpressure and load leveling'))
parts.append(p('Now back to the promotion burst. A queue is also a <b>shock absorber</b>. When 60,000 promotion messages arrive in two minutes, the queue accepts them at once, and the workers drain them at their own pace. The load on the system is spread over a longer time instead of landing in one spike. The technical name is <b>queue-based load leveling</b>. The tool that tells us how the system is coping is <b>backpressure</b>: a signal that the receiver is full and the sender must slow down.'))
parts.append(table(['Situation', 'Without a queue', 'With a queue'], [
    ['60,000 promotion messages in 2 minutes', 'The backends try to send all at once, the provider rejects many, and normal orders slow down too.', 'The queue holds them. 20 workers at 25 messages per second each finish in about 2 minutes, or in 4 minutes with 10 workers.'],
    ['The email provider is down for an hour', 'Every order that sends an email fails or hangs.', 'Messages wait. Retries start when the provider returns.'],
    ['A bug makes workers slow', 'Customers feel it at once.', 'Customers feel nothing. The backlog grows, and an alert fires.'],
]))
parts.append(p('A queue does not make work disappear. It only delays it. If messages arrive faster than the workers finish for a long time, the backlog grows without end, and the delay grows with it. So we watch two numbers: the <b>queue length</b> and the <b>age of the oldest message</b>. If the age passes a limit (for example, five minutes for a receipt), we act. We have three tools. We can <b>add workers</b>. We can <b>apply backpressure</b>, which means the producer slows down or refuses new work when the queue is too long. Or we can <b>drop the least important messages</b> first, such as statistics, because a late receipt matters more than a late counter.'))
parts.append(table(['Rule for autoscaling workers', 'Example'], [
    ['Measure', 'Backlog per worker: messages waiting divided by workers running.'],
    ['Scale out when', 'Backlog per worker is above 100 for two minutes: add workers, up to 30.'],
    ['Scale in when', 'Backlog per worker is below 10 for ten minutes: remove workers, down to 2.'],
    ['Why a delay', 'A short pause in each direction stops the count from jumping up and down.'],
]))
parts.append(p('Autoscaling by queue depth is a cloud feature that watches the queue and starts or stops worker machines for us. It saves money outside the rush, which Step 13 and Step 14 return to.'))

parts.append(h2('Rate limiting'))
parts.append(p('A queue fits work that can wait. A customer who taps Place order cannot wait in a hidden line, because the app needs an answer now. For this kind of traffic we use a <b>rate limiter</b>: a gate that counts requests per caller and refuses the ones above a limit. The name is plain: a rate is how many events happen in a period of time, and the limiter keeps it below a set number. The idea comes from telephone and data networks of the 1980s, which smoothed traffic with a "leaky bucket" and a "token bucket". The web standard for the refusal, the status code <b>429 Too Many Requests</b>, was written down in 2012.'))
parts.append(p(f'{B("Software or hardware?")} The rate limiter is <b>software</b>: a module in the load balancer or API gateway from Step 5, or a small library in the backend. It needs a counter for every caller, and the counters must be shared by all servers, so FoodTown keeps them in Redis, the shared in-memory store that already holds the cache. The counters live in memory, which is <b>hardware</b>. If each backend counted alone, a caller could send a third of the limit to each of three backends and slip through.'))
parts.append(img('sbs_38_rate_limit.png', 'Diagram 4: A token bucket in front of the backends lets normal traffic through and blocks the flood.', '<b>How to read Diagram 4:</b> First, follow arrow 1: ordinary customers send requests, and each takes one token from their bucket. Second, follow arrow 2: allowed requests continue to the backends. Third, look at the red arrow at the bottom: the bot has used all its tokens, so the limiter answers 429 and the backends never see the request. That is, the limiter says no at the door, which is cheaper than saying no deep inside the system.'))
parts.append(table(['Method', 'How it works', 'Good for', 'Weak spot'], [
    ['Fixed window', 'Count requests in each clock minute. Reset the count at the start of the next minute.', 'The simplest to build and cheap.', 'A caller can send a full limit at the end of one minute and another full limit at the start of the next.'],
    ['Sliding window', 'Count requests over the last 60 seconds, measured from now.', 'Smooth and fair.', 'Needs more memory per caller.'],
    ['Token bucket', 'A bucket of tokens refills at a steady rate. Each request takes one. A full bucket allows a short burst.', 'Most APIs, because real users are bursty. Our choice.', 'Two settings to tune: bucket size and refill rate.'],
    ['Leaky bucket', 'Requests enter a bucket and leave at a fixed rate, like a drip.', 'Keeping the flow to a service perfectly steady.', 'Bursts wait or are dropped, even when the system is idle.'],
]))
parts.append(table(['Limit in FoodTown', 'Key', 'Value', 'Why'], [
    ['Login attempts', 'Account and IP address', '5 per minute', 'Stops password guessing (the brute-force risk from Step 3).'],
    ['Place order', 'Customer', '10 per minute', 'A person cannot order 10 times in a minute. A script can.'],
    ['Browse menus', 'Customer or API key', '100 per minute, bucket of 100', 'Allows normal scrolling and blocks scrapers.'],
    ['Public endpoints without login', 'IP address', '300 per minute', 'A shared limit for anonymous callers.'],
]))
parts.append(p('A good refusal tells the caller what to do. The response carries the status 429 and a <b>Retry-After</b> header (a number of seconds), and our own mobile app obeys it with the same backoff and jitter as the workers. Limits are a product decision as well as a technical one: a limit that is too low annoys real customers, and one that is too high protects nothing. So they start generous and are tightened using real numbers.'))
parts.append(h3('Load shedding: when everything is too busy'))
parts.append(p('Rate limits protect against one caller. <b>Load shedding</b> protects against everyone at once. When the system is overloaded despite the limits, for example during a real rush, it is better to refuse some requests quickly than to slow down all of them until all fail. The refusal follows a priority list, from the work we drop first to the work we protect most.'))
parts.append(table(['Priority', 'Kind of request', 'Under overload'], [
    ['Last to drop', 'Place order, accept order, payment', 'Always served.'],
    ['Middle', 'Order status, restaurant dashboard', 'Served, perhaps slower.'],
    ['First to drop', 'Recommendations, photos, statistics, bulk exports', 'Refused with 503 and a short Retry-After until the rush passes.'],
]))

parts.append(h2('Scheduled jobs'))
parts.append(p('Some work starts by the clock, not by a customer: the nightly sales report, the weekly restaurant payout summary, or the cleanup of old sessions. The old tool is <b>cron</b>, a scheduler that has been part of Unix since the 1970s, and it gives the same idea its name: "run this at 02:00 every night". The easy mistake is to put the schedule on each backend, which makes three servers run the same report at once. FoodTown uses one scheduler (a managed one on the cloud, or a single small program) whose only job is to write one message into the queue at the right time. A worker then does the work like any other job. Making sure that only one scheduler is active at a time is a topic of Step 12.'))

parts.append(h2('The order flow now'))
parts.append(table(['Step', 'What happens', 'Who does it', 'Time'], [
    ['1', 'The rate limiter checks the customer\'s bucket and lets the request through.', 'Gateway, shared counters', 'About 2 ms'],
    ['2', 'The backend checks prices and saves the order on the leader database.', 'Backend, database', 'About 50 ms'],
    ['3', 'The backend writes three small messages (receipt, restaurant SMS, invoice) and replies "saved, order 4812".', 'Backend, queues', 'About 20 ms'],
    ['4', 'The customer sees the confirmation.', 'App', 'About 100 ms after the tap'],
    ['5', 'Workers send the email, the SMS and the PDF, with retries if a tool is slow.', 'Workers, outside tools', 'Seconds later'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Problem', 'Fixed?', 'Why'], [
    ['Orders take 3 seconds', 'Yes', 'Only the essential part runs in the request. The reply takes about 100 milliseconds.'],
    ['A slow email provider breaks orders', 'Yes', 'The provider is called by workers, with retries and a dead-letter queue.'],
    ['A promotion floods the system', 'Mostly', 'Messages queue up and workers scale. The live order requests are still limited by capacity, so the limiter and shedding protect them.'],
    ['A bot uses the whole API', 'Yes', 'A rate limit per key, and a clear 429 answer.'],
    ['The queue itself dies', 'Partly', 'A managed queue keeps copies of every message in several places, but it is one more part to depend on. Step 12 covers failure of a whole zone.'],
    ['One codebase and one deployment for everything', 'No', 'Workers are the same code as the backend, so a bug in one still ships with the other. This is Step 8.'],
    ['Customers cannot see where the rider is', 'No', 'That needs live updates, which is Step 10.'],
    ['Charging money twice by mistake', 'No', 'At least once delivery needs very careful jobs for payments. This is Step 11.'],
]))

parts.append(h2('Cost and limits'))
parts.append(p('The queue and the limiter add parts, a bill, and a new way of thinking. The biggest change is that results arrive later. An email can come ten seconds after the order, and a loyalty point appears a minute after it. That is, the system is now <b>eventually consistent</b> in its side effects, and the product must be written so that this is acceptable.'))
parts.append(table(['Cost or limit', 'What it means', 'How we keep it small'], [
    ['A new part to run and pay for', 'A queue service, worker machines and a limiter store.', 'A managed queue is billed by use, workers scale to the backlog, and the counters live in the Redis we already have.'],
    ['Results arrive later', 'The customer may see the order before the receipt.', 'Tell the user in the app ("receipt on its way"), and keep the urgent queue fast.'],
    ['Duplicates and ordering', 'At least once delivery means doubles, and a queue does not promise a strict order.', 'Idempotent jobs, and a key in each message when order matters.'],
    ['Harder debugging', 'A request now continues in a different process, minutes later.', 'Put the same request id in every message and every log line (Step 13).'],
    ['A growing backlog hides a problem', 'The system looks healthy while the delay grows.', 'Alert on the age of the oldest message, not only on errors.'],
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
    ['8', 'Too big for one codebase', 'Containers, Kubernetes, services', 'Planned'],
    ['9', 'Heavy content', 'Object storage, CDN, search', 'Planned'],
    ['10', 'Where is my food?', 'Real-time tracking', 'Planned'],
    ['11', 'Money', 'Payments, idempotency, security hardening', 'Planned'],
    ['12', 'When things fail', 'Multiple zones and disaster recovery', 'Planned'],
    ['13', 'Shipping safely', 'CI/CD, testing, monitoring, infrastructure as code', 'Planned'],
    ['14', 'Cost and final review', 'Cloud cost control and the full coverage matrix', 'Planned'],
]))

parts.append(h2('Check your understanding'))
parts.append(p('1. Which tasks of "place an order" must finish before the reply, and which can go into a queue? What is the rule for deciding?<br>2. What happens to a message when a worker crashes halfway, and why does that make idempotent jobs necessary?<br>3. Why do retries use exponential backoff and jitter, and what is the dead-letter queue for?<br>4. How does a queue absorb a burst, and which two numbers tell you the queue is losing the race?<br>5. When do you use a rate limiter instead of a queue, and why is the token bucket a good default?'))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Step 7</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
