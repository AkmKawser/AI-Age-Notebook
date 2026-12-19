"""Builds the HTML of the Project Coverage Matrix (Master Outline vs the 14 FoodTown steps).

Inputs (JSON saved from read_doc results):
  argv[1]  output html path
  argv[2]  Master Outline read_doc result file
  argv[3]  JSON {"steps": {"1": [[header..],[row..]], ...}}  (first table of every Step doc)
Matching rule: a step topic counts as DIRECT coverage of an outline row when the topic text and the
outline Sub-Sub-Topic text are equal after removing numbering and punctuation. A step topic that
equals an outline Sub-Topic group name (or a row whose Sub-Sub-Topic is a dash) covers that whole
group as UMBRELLA coverage.
"""
import json, html, sys, re
from collections import OrderedDict

OUT, OUTLINE, STEPS = sys.argv[1], sys.argv[2], sys.argv[3]
E = html.escape
d = json.load(open(OUTLINE, encoding='utf-8'))
trs = [e for e in d['content']['tabs'][0]['documentTab']['body']['content'] if 'table' in e][0]['table']['tableRows']
S = json.load(open(STEPS, encoding='utf-8'))['steps']

TITLES = {
    1: 'The simplest system', 2: 'The internet', 3: 'Users and security', 4: 'Indexes and caching',
    5: 'Load balancer and scale out', 6: 'The database limit', 7: 'Slow jobs and bursts',
    8: 'Containers and services', 9: 'Heavy content', 10: 'Real-time tracking', 11: 'Money',
    12: 'When things fail', 13: 'Shipping safely', 14: 'Cost and final review'}


def cell(c):
    return [(pe['textRun']['content'].strip(), pe['textRun']['textStyle'].get('link', {}).get('url', ''))
            for p in c['content'] for pe in p['paragraph']['elements'] if pe['textRun']['content'].strip()]


def txt(c):
    return ' '.join(t for t, _ in cell(c))


def norm(s):
    s = re.sub(r'^\d+(\.\d+)*[\u2013-]?(\d+(\.\d+)*)?\s*', '', s.lower())
    return re.sub(r'[^a-z0-9 ]', '', s).strip()


def clean(s):
    return s.replace('\u2014', '-').strip()


rows = []
for r in trs[1:]:
    c = r['tableCells']
    sub3 = cell(c[3])
    sub2 = cell(c[2])
    url = next((u for _, u in sub3 if u), '') or next((u for _, u in sub2 if u), '')
    rows.append(dict(code=txt(c[0]), pillar=txt(c[1]), group=txt(c[2]), name=txt(c[3]), status=txt(c[4]), url=url))

onorm = [norm(r['name']) for r in rows]
gnorm = [norm(r['group']) for r in rows]
direct = {i: set() for i in range(len(rows))}
umb = {i: set() for i in range(len(rows))}
for n, tab in S.items():
    n = int(n)
    for r in tab[1:]:
        nt = norm(r[1])
        hit = [i for i, o in enumerate(onorm) if o and o == nt]
        if hit:
            for i in hit:
                direct[i].add(n)
            continue
        grp = [i for i, g in enumerate(gnorm) if g and g == nt]
        for i in grp:
            umb[i].add(n)


def kind(i):
    if direct[i]:
        return 'Direct'
    if umb[i]:
        return 'Umbrella'
    return 'Not yet'


def steps_of(i):
    s = sorted(direct[i] | umb[i])
    return ', '.join(str(x) for x in s) if s else '-'


def table(head, rows_, link_col=None):
    h = ''.join(f'<th>{E(x)}</th>' for x in head)
    out = [f'<table><tr>{h}</tr>']
    for k, r in enumerate(rows_):
        c = 'a' if k % 2 == 0 else 'b'
        tds = ''.join(f'<td class="{c}">{x if x.startswith("<a ") else E(x)}</td>' for x in r)
        out.append(f'<tr>{tds}</tr>')
    out.append('</table><p>&nbsp;</p>')
    return ''.join(out)


def lk(r):
    nm = clean(r['name']) if clean(r['name']) != '-' else clean(r['group'])
    nm = re.sub(r'^\d+(\.\d+)*\s+', '', nm)
    return f'<a href="{r["url"]}">{E(nm)}</a>' if r['url'] else E(nm)


def h2(t): return f'<h2>{E(t)}</h2>'
def p(t): return f'<p>{t}</p>'
def B(t): return f'<b>{E(t)}</b>'


N = len(rows)
cnt = {k: sum(1 for i in range(N) if kind(i) == k) for k in ('Direct', 'Umbrella', 'Not yet')}
planned_gap = sum(1 for i in range(N) if kind(i) == 'Not yet' and rows[i]['status'] == 'Planned')

parts = ['<h1>Project Coverage Matrix: Master Outline versus the 14 FoodTown Steps</h1>']
parts.append(p(f'{B("Series:")} Project &nbsp;|&nbsp; {B("Problem:")} FoodTown, a food-delivery app &nbsp;|&nbsp; '
               f'{B("Purpose:")} show which Master Outline topic each of the 14 steps uses, and which topics no step uses yet'))

parts.append(h2('Why this matrix exists'))
parts.append(p('The Master Outline lists every topic of the whole series. The 14 steps of FoodTown tell one story and pick the topics '
               'that the story needs. A topic that no step uses is not wrong, but it is a gap, because the next problem (Project 2 and later) '
               'must cover it. This matrix is the proof of what is covered and the to-do list of what is not. '
               '(That is, it answers one question: "Where in the 14 steps can I read about this topic?")'))
parts.append(p('How a topic is counted. '
               f'{B("Direct")} means a step lists this exact topic in its "Topics covered in this step" table. '
               f'{B("Umbrella")} means a step lists the whole group that the topic belongs to (for example the group SDLC), so the topic is '
               f'covered as part of that group but not in its own row. {B("Not yet")} means no step lists it. '
               '(By this I mean: Direct is a named match, Umbrella is a match by group, and Not yet is a gap.)'))

parts.append(h2('The result in numbers'))
parts.append(table(['Measure', 'Count', 'What it means'], [
    ['Outline rows checked', str(N), 'Every row of the Master Outline table, including group headings that have no sub-topic.'],
    ['Direct coverage', str(cnt['Direct']), 'A step lists the exact topic.'],
    ['Umbrella coverage', str(cnt['Umbrella']), 'A step lists the whole group the row belongs to.'],
    ['Not yet covered', str(cnt['Not yet']), f'No step lists it. Of these, {planned_gap} still have the status Planned in the Outline.'],
]))

parts.append(h2('The 14 steps at a glance'))
rows14 = []
for n in sorted(int(x) for x in S):
    dn = sum(1 for i in range(N) if n in direct[i])
    un = sum(1 for i in range(N) if n in umb[i])
    rows14.append([str(n), TITLES[n], str(len(S[str(n)]) - 1), str(dn), str(un)])
parts.append(table(['Step', 'Title', 'Topics listed', 'Direct rows', 'Umbrella rows'], rows14))

parts.append(h2('Coverage by group'))
groups = OrderedDict()
for i, r in enumerate(rows):
    groups.setdefault((r['pillar'], r['group']), []).append(i)
g_rows = []
for (pl, g), idx in groups.items():
    dd = sum(1 for i in idx if kind(i) == 'Direct')
    uu = sum(1 for i in idx if kind(i) == 'Umbrella')
    nn = sum(1 for i in idx if kind(i) == 'Not yet')
    g_rows.append([clean(g)[:70], str(len(idx)), str(dd), str(uu), str(nn)])
parts.append(table(['Group in the Outline', 'Rows', 'Direct', 'Umbrella', 'Not yet'], g_rows))

parts.append(h2('The full matrix'))
parts.append(p('One row per Outline row. The Step column lists the step numbers that use the topic. Click a topic name to open its note.'))
for pl in OrderedDict.fromkeys(r['pillar'] for r in rows):
    parts.append(f'<h3>{E(pl)}</h3>')
    body = []
    for i, r in enumerate(rows):
        if r['pillar'] != pl:
            continue
        body.append([r['code'], lk(r), clean(r['group'])[:45], r['status'], steps_of(i), kind(i)])
    parts.append(table(['#', 'Topic', 'Group', 'Outline status', 'Step(s)', 'Coverage'], body))

parts.append(h2('Gaps: topics no step uses yet'))
parts.append(p('These rows are the work list for Project 2 onward. Each later problem should pick from this list so that, across all projects, every topic is used at least once. '
               '(That is, Project 2 does not repeat FoodTown, it fills these gaps in a new setting.)'))
gap = [[rows[i]['code'], lk(rows[i]), clean(rows[i]['group'])[:45], rows[i]['status']] for i in range(N) if kind(i) == 'Not yet']
parts.append(table(['#', 'Topic', 'Group', 'Outline status'], gap))

parts.append(h2('Limits of this matrix'))
parts.append(p('The match is by topic name, not by reading every paragraph. A step may mention a topic in its story without listing it, and that case is counted as Not yet. '
               'An umbrella match does not prove that every sub-topic of the group was explained in depth. Treat the matrix as the minimum that is certain, not the maximum.'))

CSS = ('body,p,td,th,li{font-family:Arial;font-size:11pt}p{line-height:1.35}h1{background:#1F3A8A;color:#fff;text-align:center;font-size:20pt;padding:10pt;font-family:Arial}'
       'h2{background:#F2F5FA;border-left:4.5pt solid #47546B;padding:4pt 8pt;font-size:15pt;color:#1E293B;font-family:Arial}h3{color:#0F766E;border-bottom:1px solid #0F766E;font-size:13pt;font-family:Arial}'
       'table{width:468pt;margin-left:auto;margin-right:auto;border-collapse:collapse}th{background:#47546B;color:#fff;font-weight:bold;padding:4pt;border:1px solid #cbd5e1;font-size:10pt}'
       'td{padding:4pt;border:1px solid #cbd5e1;font-size:10pt;vertical-align:top}td.a{background:#FFFFFF}td.b{background:#F2F5FA}p.c{text-align:center}a{color:#1155CC}')
doc = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Project Coverage Matrix</title><style>' + CSS + '</style></head><body>' + ''.join(parts) + '</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
print('rows', N, cnt, 'planned gap', planned_gap, 'bytes', len(doc))
