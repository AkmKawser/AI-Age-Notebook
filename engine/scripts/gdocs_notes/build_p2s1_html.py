"""Builds the HTML of Case Study 2, Step 1 (The key).

Output: p2_step1.html (path in argv[1]), ready to upload as a Google Doc and format with format_step_doc.py.
"""
import json, html, sys, re

OUTLINE = 'C:/Users/USER/.claude/projects/C--Users-USER-Documents-Claude-Code-Projects/201e36ac-eab4-479b-8ada-fae2a9b2f877/tool-results/mcp-8908445a-b04b-4393-9cdd-c8f6de44f5a5-read_doc-bnvmsudhoevn.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'p2_step1.html'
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
parts.append('<h1>Case Study 2, Step 1: The Key. Base 62, Collisions and Unique ID Generation</h1>')
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} TinyLink, a link shortener &nbsp;|&nbsp; {B("Step:")} 1 of 5 &nbsp;|&nbsp; {B("Status:")} Written'))

parts.append(h2('Topics covered in this step'))
parts.append(p('Each row is one topic from the Master Outline. The Pillar column is the section of the outline that the topic belongs to (that is, its group). The Status column says whether the full reference note is written yet. Click a topic name to open its note.'))
use = [
    ('High-Level Design', '2.8.2', 'Unique ID generation: counter, hash, random, UUID and Snowflake compared. TinyLink is the home of the simple form.'),
    ('High-Level Design', '2.8.1', 'The URL shortener case study: this step is the "make the key" part of it.'),
    ('Fundamentals', '1.8.1', 'Indexing and the UNIQUE constraint: the database is the final judge of uniqueness.'),
    ('High-Level Design', '2.3.1', 'Choosing a database: a single indexed key-value table is enough for now.'),
    ('High-Level Design', '2.3.5', 'Partitioning: the key ranges used here are the first step toward splitting data by key.'),
]
parts.append(table(['Pillar', 'Topic', 'Status', 'How it is used here'], [[a, link(c), L[c][2], h] for a, c, h in use]))

parts.append(h2('Where we left off'))
parts.append(p('The problem note ended with a one-server design and a table of what it does not solve. The first row of that table was the most basic one: <b>two links can get the same key</b>. In the first design we wrote "key, 7 characters, primary key" and never said where the key comes from. This step answers that question. It looks small. It is the heart of a URL shortener, because every other part (the cache, the redirect, the expiry job) only works if a key points to exactly one link, now and forever.'))
parts.append(p(f'{B("Key idea:")} a key must be <b>unique</b>, <b>short</b> and <b>cheap to make</b>, and it should not be easy to <b>guess</b>. No method gives all four for free. First, write the key as a number in <b>base 62</b>, so that 7 characters hold 3.5 trillion values. Second, choose how the number is made: a counter, a hash or a random draw. Third, let the database <b>enforce uniqueness</b> with a UNIQUE index, so that a collision becomes a harmless retry and never a wrong redirect. (That is, we do not try to be clever enough to never collide. We make a collision safe.)'))

parts.append(h2('What breaks in the first design'))
parts.append(table(['Symptom', 'Why it happens', 'What fixes it', 'Section below'], [
    ['Two links share one key', 'Keys are chosen without a rule, or checked before inserting.', 'A UNIQUE index and an insert-then-retry loop.', 'Collisions'],
    ['The key is too long or has odd characters', 'A raw number or a hash in hexadecimal is long and unfriendly.', 'Base 62 with 7 characters.', 'Base 62'],
    ['Anyone can walk through all links', 'Keys 1, 2, 3, 4 are in order.', 'Scramble the number, or draw it at random.', 'Our choice'],
    ['One counter is a traffic jam', 'Every create waits for the same row.', 'Hand out blocks of 1,000 numbers to each server.', 'Our choice'],
    ['The same long URL gets many keys', 'No rule says whether to reuse a key.', 'A written policy for repeated URLs.', 'Same URL twice'],
    ['A user wants the key "sale" and it is taken, or reserved', 'Custom aliases share one key space with generated keys.', 'Uniqueness check, reserved words, a separate length.', 'Custom aliases'],
]))

parts.append(h2('History: how the world made unique IDs'))
parts.append(p('Giving every item a unique name is one of the oldest problems in computing. In a single database the answer was the <b>auto-increment</b> column (a number that goes up by one for each new row), common in SQL databases since the 1980s. The trouble came with many servers. In 2005 the standard for <b>UUID</b> (RFC 4122) gave every machine a way to make a 128-bit identifier alone, with almost no chance of a repeat. In 2010 Twitter published <b>Snowflake</b>, a 64-bit identifier made of a timestamp, a machine number and a sequence number, so that IDs from many machines stay roughly in time order. In 2024 the revised UUID standard (RFC 9562) added <b>UUID version 7</b>, a time-ordered UUID, because random UUIDs were found to be slow as database keys. Short-link services such as TinyURL and Bitly then did something different: they wrote a plain number in <b>base 62</b> to make it short. All years here are from memory and presented as illustrative.'))
parts.append(p(f'{B("Why is it called base 62?")} A <i>base</i> is the number of different symbols used to write a number. Our everyday numbers are base 10 (ten symbols, 0 to 9). Computers like base 2 and base 16. Base 62 uses 26 lowercase letters, 26 capital letters and 10 digits, which are exactly the characters that are safe inside a web address without any special encoding. The name matches the core concept: the same number is written with a bigger alphabet, so it needs fewer characters. {B("Why is it called a collision?")} Because two different links "run into" the same key, like two cars that want the same parking space. {B("Software or hardware?")} The key generator is <b>software</b>: a few lines of code and one counter row in a database. It runs on ordinary servers and disks, so the hardware is the same as in FoodTown. A real-life picture of the counter idea is the take-a-number machine at a delicatessen counter: each customer pulls one ticket, and the numbers can never repeat because there is only one roll.'))
parts.append(photo('sbs_p12_take_a_number.jpg', 'Real-life photo: a take-a-number ticket dispenser. One roll gives out numbers in order, and no two customers can get the same one. A counter in a database does the same job for TinyLink (photo by Mike Mozart, CC BY 2.0, via Wikimedia Commons).', 420))

parts.append(h2('Base 62: writing a number with fewer characters'))
parts.append(p('To write a number in base 62, divide it by 62 again and again and keep the remainders, exactly as you would to change a number into binary. Each remainder is a number from 0 to 61, and the alphabet <b>0-9, a-z, A-Z</b> turns it into a character (0 to 9 are the digits, 10 to 35 are a to z, 36 to 61 are A to Z). Here is a worked example for the number 1,000,000.'))
parts.append(table(['Step', 'Calculation', 'Remainder', 'Character'], [
    ['1', '1,000,000 divided by 62 is 16,129, remainder 2', '2', '2'],
    ['2', '16,129 divided by 62 is 260, remainder 9', '9', '9'],
    ['3', '260 divided by 62 is 4, remainder 12', '12', 'c'],
    ['4', '4 divided by 62 is 0, remainder 4', '4', '4'],
    ['Result', 'Read the characters from the last step to the first', '', '4c92'],
]))
parts.append(p('Check the answer by going back: 4 x 62^3 + 12 x 62^2 + 9 x 62 + 2 = 953,312 + 46,128 + 558 + 2 = 1,000,000. The number with seven digits is written with only four characters. The next picture shows how many keys each length can hold, and why we need 7.'))
parts.append(img('p2s1_01_base62.png', 'Diagram 1: How many keys fit in 5, 6, 7 and 8 characters.', '<b>How to read Diagram 1:</b> First, each bar is one key length, and a longer bar means more possible keys. Second, the estimate of Case Study 2 needs 6 billion links in five years, and 6 characters (57 billion) would be only about ten times larger, which is too tight once keys are lost to gaps and reserved words. Third, 7 characters give 3.5 trillion keys, about 580 times the need, so the table stays nearly empty and collisions stay rare.'))
parts.append(table(['Length', 'Number of keys', 'Compared with 6 billion links', 'Verdict'], [
    ['5', '916 million', 'Smaller than the need', 'Too small'],
    ['6', '57 billion', 'About 10 times the need', 'Possible, but tight and collision-prone late in life'],
    ['7', '3.5 trillion', 'About 580 times the need', 'Our choice'],
    ['8', '218 trillion', 'About 36,000 times the need', 'Safe, but a longer link for no real gain'],
]))
parts.append(p('One more detail: some people drop look-alike characters such as 0 and O, or 1 and l, so that a key can be read aloud. That is the <b>base 58</b> idea. It shortens the alphabet, so the key must be a little longer. TinyLink keeps base 62 because most links are copied and pasted, not read aloud.'))

parts.append(h2('Three ways to make the number'))
parts.append(img('p2s1_02_strategies.png', 'Diagram 2: Counter, hash and random keys compared.', '<b>How to read Diagram 2:</b> First, the blue column is a <b>counter</b>: take the next number and write it in base 62, which never collides but is guessable and needs one shared counter. Second, the yellow column is a <b>hash</b>: run the long URL through a hash function and keep the first 7 characters, which needs no counter but can collide. Third, the purple column is a <b>random draw</b>: pick 7 characters at random, which is not guessable but collides more often as the table fills. The green bar at the bottom is the safety net for all three: the key column is UNIQUE.'))
parts.append(table(['Method', 'How the key is made', 'Collisions', 'Guessable?', 'Shared state', 'Same URL twice'], [
    ['Counter + base 62', 'Next number from a counter, written in base 62.', 'Never, by design.', 'Yes, keys come in order.', 'One counter for all servers.', 'A new key each time.'],
    ['Hash and cut', 'Hash of the long URL (for example SHA-256), first 7 base 62 characters.', 'Yes: cutting a hash throws information away.', 'No, if the hash is good.', 'None.', 'The same key (a free de-duplication).'],
    ['Random + check', '7 random base 62 characters, retry on conflict.', 'Yes, about stored links divided by 3.5 trillion.', 'No.', 'None.', 'A new key each time.'],
    ['UUID (128 bits)', 'A random or time-ordered 128-bit value.', 'Almost never.', 'No (version 4) or partly (version 7).', 'None.', 'A new key each time.'],
    ['Snowflake (64 bits)', '41 bits of time, 10 bits of machine, 12 bits of sequence.', 'Never, by design.', 'Partly, it is in time order.', 'A machine number per server.', 'A new key each time.'],
]))
parts.append(p('UUID and Snowflake are excellent for ordinary row IDs, but they are the wrong tool for a <i>short</i> link. A 64-bit Snowflake number needs 11 base 62 characters, and a 128-bit UUID needs 22. TinyLink wants 7. This is a good example of a design rule: <b>a good general tool can still be a bad fit for a special need</b>. (That is, the winning method is the one that matches the constraint that matters most, and here the constraint is length.)'))

parts.append(h2('Collisions'))
parts.append(p('A collision happens when a new key is already used by another link. For the random and hash methods, the chance can be calculated. When the table holds <b>n</b> links and there are <b>N</b> possible keys, a new random key hits a used one with probability about n divided by N. With N equal to 3.5 trillion, the chance grows slowly as the table fills.'))
parts.append(table(['Links stored (n)', 'Chance that a new 7-character random key is taken (n / 3.5 trillion)', 'Expected retries per create', 'At 40 creates a second'], [
    ['100 million (month 1)', '0.003 percent', 'Almost none', 'One collision every 14 minutes'],
    ['1 billion', '0.03 percent', 'About 1 in 3,500 creates', 'One collision every 90 seconds'],
    ['6 billion (year 5)', '0.17 percent', 'About 1 in 590 creates', 'One collision every 15 seconds'],
    ['100 billion (a very big service)', '2.8 percent', 'About 1 in 35 creates', 'More than one collision a second'],
]))
parts.append(p('The table shows two things. First, at our size a collision is rare enough that one extra try handles it, so a retry loop is the right tool. Second, a collision is <b>never zero</b>, so we cannot rely on luck. The code must be correct even on the day when two servers draw the same key in the same millisecond.'))
parts.append(img('p2s1_03_collision.png', 'Diagram 3: Insert first, let the UNIQUE index decide, retry on a duplicate.', '<b>How to read Diagram 3:</b> First, the server makes a candidate key and sends an INSERT to the links table. Second, if the key is free the insert succeeds and the short URL is returned (the green path). Third, if another link already owns the key, the UNIQUE index rejects the insert with a duplicate-key error (the red path), and the code retries with a new key, at most five times. The red bar at the bottom warns against the tempting shortcut of checking first and inserting later.'))
parts.append(p(f'{B("Why not check first?")} Because two servers can both ask "is the key free?", both hear "yes", and both insert, and then one link silently overwrites the other or the database fails late. This is a <b>race condition</b> (that is, a bug that depends on the timing of two actions). The database can make the check and the write one <b>atomic</b> step (that is, a step that cannot be split or interleaved), which is what a UNIQUE index does. The code only has to understand the answer "duplicate". In SQL it looks like this: INSERT INTO links (key, long_url, created_at) VALUES (...). If the error code says a unique value was violated, draw another key.'))

parts.append(h2('Our choice: blocks of numbers, then a scramble'))
parts.append(p('TinyLink wants no collisions in normal life, no single traffic jam, and keys that do not run in order. A counter gives the first. The problems of a counter are that every create would wait for one row, and that the keys are guessable. Both have simple fixes.'))
parts.append(p(f'{B("Fix 1: blocks.")} A small <b>key service</b> owns one counter row, next_block. An app server asks for a block of 1,000 numbers (for example 5,001 to 6,000), the counter jumps by 1,000, and the server then uses its numbers from memory with no more database calls. This is the same idea as a take-a-number machine for each counter at the delicatessen, where each clerk takes a small roll and works through it alone. With 40 creates a second, one database call is needed every 25 seconds in total, a load that is not a problem at all. If a server crashes, the rest of its block is lost. That makes <b>gaps</b>, and gaps are harmless because there are 3.5 trillion keys. {B("Fix 2: scramble.")} Before writing the number in base 62, multiply it by a fixed large number M and keep the remainder after dividing by 62^7: m = (n x M) mod 62^7. Because M has no common factor with 62^7 (it is odd and not a multiple of 31), the result is a <b>one-to-one</b> mapping (that is, every n gives a different m, so uniqueness is kept) and the keys no longer run in order.'))
parts.append(img('p2s1_04_ranges.png', 'Diagram 4: The key service hands out blocks, and each app server scrambles its numbers.', '<b>How to read Diagram 4:</b> First, the counter row lives in the database and is touched only by the key service. Second, each app server receives its own block, such as 1 to 1,000 or 1,001 to 2,000, so two servers can never use the same number. Third, inside one app server the four steps on the right turn the next number into a 7-character key and insert it. The yellow bar says why the scramble is safe: it is a one-to-one mapping.'))
parts.append(table(['n (counter)', 'n x M mod 62^7 (with M = 2,654,435,769)', 'Key in base 62 (7 characters)'], [
    ['1', '2,654,435,769', '02TDK09'],
    ['2', '5,308,871,538', '05Nhu0i'],
    ['3', '7,963,307,307', '08GVe0r'],
    ['1,000,000', '2,659,970,525,376', 'KPtzfji'],
    ['6,000,000,000', '3,387,371,527,552', 'XDsZINW'],
]))
parts.append(p('Be honest about what the scramble gives. It makes casual walking through links harder, but it is <b>obfuscation</b>, not security (that is, it hides the pattern from a casual person, but a determined person with a few samples can work out M). If links must be truly private, use a long random key (for example 22 characters) and treat the link as a secret. TinyLink links are public by design, so a scramble is a fair price for its short, even keys.'))

parts.append(h2('Same URL twice'))
parts.append(p('What should happen when the same long URL is submitted twice? The answer is a product decision, and the design must support it. The table lists the options.'))
parts.append(table(['Policy', 'How it works', 'Good for', 'Cost'], [
    ['A new key every time', 'Ignore repeats. Each create makes a new row.', 'Per-user statistics and expiry (each owner has an own link).', 'More rows. Simple code.'],
    ['One key per URL, for everyone', 'Look up the URL (needs an index on the long URL, or its hash) and return the old key.', 'Saving space, and a free hash method.', 'One more index. A shared link cannot have its own expiry or statistics.'],
    ['One key per owner and URL', 'Look up by (owner, URL hash).', 'A middle way: no duplicates inside one account.', 'A composite index.'],
]))
parts.append(p('TinyLink chooses <b>a new key every time</b>, because Step 3 (expiry) and Step 4 (click counts) work per link, and sharing a key between owners would mix their numbers.'))

parts.append(h2('Custom aliases'))
parts.append(p('A user may ask for a custom alias such as <b>spring-sale</b>. This lives in the same key space as generated keys, so it has to follow the same rule: <b>the UNIQUE index decides</b>. A custom alias adds three small problems.'))
parts.append(table(['Problem', 'Example', 'Handling'], [
    ['The alias is taken', 'spring-sale already exists.', 'Return 409 Conflict. The user chooses another.'],
    ['The alias looks like a generated key', 'A user picks "4c92" and later the generator makes it.', 'Generated keys are always exactly 7 characters; custom aliases must be 4 to 30 characters and are checked against the same table. A custom alias of exactly 7 base 62 characters is refused.'],
    ['Reserved words', 'api, admin, login, static, health', 'A fixed deny list is checked first, because these paths belong to the service itself.'],
    ['Offensive or look-alike words', 'A word that imitates a bank name.', 'A small block list now; a fuller abuse check in Step 3.'],
]))

parts.append(h2('The create request, step by step'))
parts.append(table(['Step', 'What happens', 'Who does it'], [
    ['1', 'The client sends POST /links with the long URL, and optionally an alias.', 'Client'],
    ['2', 'The server checks the URL: scheme is http or https, length is at most 2,048 characters, and the host is not the service itself (to stop loops).', 'App server'],
    ['3', 'If an alias is given, it is checked against the reserved list. Otherwise the server takes the next number from its block.', 'App server'],
    ['4', 'The number is scrambled and written in base 62 to make a 7-character key.', 'App server'],
    ['5', 'INSERT into the links table. A duplicate-key error leads to a new key (at most five times).', 'App server, database'],
    ['6', 'The server answers 201 Created with the short URL.', 'App server'],
    ['7', 'When the block is nearly used up, the server fetches the next block in the background.', 'App server, key service'],
]))

parts.append(h2('What this step fixes, and what it does not'))
parts.append(table(['Fixed now', 'Still not fixed', 'Where it belongs'], [
    ['Every key is unique, 7 characters, and safe in a web address.', 'Every redirect still reads the database, which will not hold 12,000 reads a second.', 'Step 2'],
    ['A collision is a harmless retry, not a wrong redirect.', 'Links never expire, and spam links can be created without limit.', 'Step 3'],
    ['Many app servers create links without waiting for one counter.', 'There is only one key service and one database: a failure of either stops creates.', 'Step 5 and FoodTown Step 12'],
    ['Keys no longer run in order.', 'The scramble is not secret. Private links need long random keys.', 'A note in Step 3'],
    ['A written policy for repeated URLs and custom aliases.', 'Click counts, which will fight for one row.', 'Step 4'],
]))

parts.append(h2('Cost and limits'))
parts.append(table(['Item', 'Number', 'Meaning'], [
    ['Key service load', 'One database call per 1,000 creates, about one every 25 seconds', 'Negligible. A single small database row is enough.'],
    ['Key space used after 5 years', '6 billion of 3.5 trillion, about 0.17 percent', 'Plenty of room. At 40 creates a second the space lasts thousands of years.'],
    ['Lost keys after a crash', 'At most one block (1,000) per crashed server', 'Harmless gaps.'],
    ['Extra work per create', 'One multiplication, one base conversion, one insert', 'Microseconds of computing. The insert dominates.'],
    ['Retry cost', 'About 1 extra insert per 590 creates at year 5', 'Almost nothing.'],
]))
parts.append(p('All numbers are illustrative and use the estimate of the problem note. If the service grew to a hundred times more links, the same design would still work with an 8-character key.'))

parts.append(h2('Check your understanding'))
parts.append(p('1. Write the number 3,844 in base 62 (hint: 3,844 is exactly 62 times 62). Write 125 in base 62 and check it by converting back.<br>2. A teammate proposes: "Generate a random key, look it up, and insert it if the lookup finds nothing." Describe in two sentences the exact sequence of events in which this creates a bug, and what you would change.<br>3. Why does a SHA-256 hash cut to 7 characters collide, even though SHA-256 itself almost never does? Estimate the collision chance for the 6 billionth link.<br>4. The multiplier M must have no common factor with 62^7. Explain, with the factors of 62, why an even M or a multiple of 31 would break uniqueness.<br>5. Which key method would you choose for a private document-sharing link, and why would length matter less there?'))

parts.append(h2('Case Study 2 roadmap'))
parts.append(table(['Step', 'Title', 'New idea that enters', 'Status'], [
    ['Problem', 'The problem note', 'Requirements, estimate, API, first design', 'Written'],
    ['1', 'The key', 'Base 62, three key methods, collisions, key service with blocks, scramble', 'Written'],
    ['2', 'The read path', 'Cache, read replicas, 301 against 302, hot keys, cache stampede', 'Planned'],
    ['3', 'Time and abuse', 'Expiry, soft and hard delete, cleanup jobs, rate limiting, spam and malware checks', 'Planned'],
    ['4', 'Counting clicks', 'Write contention, asynchronous counting, analytics pipeline', 'Planned'],
    ['5', 'Ship and prove', 'Load test for 12,000 reads a second, deployment, cost, final review and lane sheet', 'Planned'],
]))

body = ''.join(parts)
CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Case Study 2 Step 1</title><style>' + CSS + '</style></head><body>' + body + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc))
