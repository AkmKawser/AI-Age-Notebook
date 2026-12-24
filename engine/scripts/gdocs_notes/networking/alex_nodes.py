"""Networking diagram nodes drawn with the Alex Xu library only (Rule 113, section 3.4).

node() picks the icon that matches the label and puts the name under it (or beside it when the
space is low). A label with no matching icon becomes the book's plain cyan box.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import alex_xu_diagrams as ax  # noqa: E402
import alex_xu_patterns as pat  # noqa: E402

S = 1.4  # the library is drawn for a smaller canvas than these 1000 px diagrams
# the book's own icons, shifted so their artwork is centred on (0, 0)
BOOK = {"dns": lambda: ax.dns_icon(0, 0, "DNS"), "lb": lambda: ax.load_balancer_icon(0, 0, ""),
        "db": lambda: ax.db_icon(0, 0, ""), "server": lambda: ax.server_icon(0, 0, ""),
        "servers": lambda: ax.server_cluster_icon(0, 0, ""), "cdn": lambda: ax.cdn_icon(0, 0, ""),
        "cache": lambda: ax.cache_icon(0, 0, ""), "mq": lambda: ax.mq_icon(0, 0, "")}

# first match wins, so the specific patterns come before the general ones
ICON_RULES = tuple((re.compile(p, re.I), k) for p, k in (
    (r"\b(fails?|failure|error|lost|loss|cut|broken?|down|drop(ped|s)?|wrong|stall|overflow|timeout|no answer|"
     r"run short|blocked|hang|reset|damage|alarm|alert)\b|^(deny|without)\b", "warning"),
    (r"\b(healthy|recovery|recovers?|confirm(ed)?|passes|verif(y|ied)|established|connected|accept(ed)?|allowed?|"
     r"restored|fixed)\b|^(ok|done|delivered|with)\b", "ok"),
    (r"\b(retry|resends?|repeat|again|renew|rebind|loop|rotate|backoff|recalculate)\b", "retry"),
    (r"\b(load balancer|spreads requests)\b|^balancer$", "lb"),
    (r"\b(dns|name ?server|resolver|name lookup|authoritative)\b|^(mx|cname|ns|txt|a and aaaa)$", "dns"),
    (r"\b(database|replica|db|records door)\b", "db"),
    (r"\bcdn\b|^(edge|edge response|origin)$", "cdn"),
    (r"\bcache\b|warm cache", "cache"),
    (r"\b(queue|queues|broker|publish|subscribe|consumers|batch(ing)?|ring)\b", "mq"),
    (r"\b(servers|backups|apps?lication servers|server network)\b", "servers"),
    (r"\b(server|warehouse|shop|data centre|printing house|depot|backend|service)\b", "server"),
    (r"\b(firewall|filter(ing|s)?|guard|security group|acl|netfilter|block inbound|inspector|rate limit)", "firewall"),
    (r"\b(wi-?fi|access point|radio antenna|base station|wireless|radio)\b", "wifi"),
    (r"\b(switch|switches|bridge|leaf|leaves|spines?|porter|trunk|veth|vlans?)\b", "switch"),
    (r"\b(hub|central box)\b", "hub"),
    (r"\b(nat|gateway|front door|lobby|ingress|modem|terminal|endpoint|junction)\b", "gateway"),
    (r"\b(routers?|routing|route[sd]?|bgp|ospf|next hop|post office|anycast|peering|transit|mpls|sd-wan|"
     r"prefix(es)?)\b", "router"),
    (r"\b(internet|cloud|vpc|network[s]?(?! card)|exchange point|fabric|mesh|organisation)\b", "cloud"),
    (r"\b(tls|mtls|https|encrypt\w*|decrypt|vpn|wireguard|ipsec|private|secure)\b", "lock"),
    (r"\b(key|keys|secret|passwords?|derive|shared value)\b", "key"),
    (r"\b(certificate\w*|signed|signature|issuer|authority|government|validity)\b", "certificate"),
    (r"\b(cable|wire|fibre|copper|link|pipe|lines?|road|tunnel\w*|path|trench)\b", "cable"),
    (r"\b(card|nic|interface|eth0|preamble)\b", "card"),
    (r"\b(kernel|chip|dma|interrupt|napi|poll|epoll|io_uring|ebpf|xdp|core|cpu|compute|hardware|offloads?|"
     r"register memory|rdma)\b", "chip"),
    (r"\b(socket|port|ports|listen(er|ing)?|connect\w*|extension|plug|syn|handshake|bind)\b", "port"),
    (r"\b(clock|time|timer|ttl|latency|delay|wait\w*|expiry|expired|later|long quiet|lifetime|lease|deadline|"
     r"first byte|keepalive)\b", "clock"),
    (r"\b(table|matrix|records?|routes table|address plan|list|neighbour table|history|store[sd]?)\b", "table"),
    (r"\b(bits?|bytes?|mask|binary|/2\d|encoder|decoder|signals?|01001101|11000000)\b|/2\d", "bits"),
    (r"\b(layers?|osi|stack|transport|physical|layer \d)\b", "layers"),
    (r"\b(packet|message|frame[sd]?|segment|datagram|envelope|letter|request|reply|response|announcement|"
     r"advertisement|send|sends|sent|receive[sr]?|data|payload|header|mail|post)\b", "packet"),
    (r"\b(udp|tcp|quic|ip|http|protocol|smtp|imap|icmp|arp|dhcp|slaac)\b", "packet"),
    (r"\b(laptops?|your device|pc|computer|machine|host|hosts|node|private server)\b", "laptop"),
    (r"\b(phones?|mobile|tablet|move between cells)\b", "phone"),
    (r"\b(browser|web|website|app|apps|application|program|container|pod|reader|restaurant)\b", "app"),
    (r"\b(printer|camera|recorder|visitor|sensors|desktop|screen)\b", "desktop"),
    (r"\b(users?|you|client|person|guest|engineer|developer|colleague|friend|patient|nurse|specialist|staff|"
     r"caller|worker|speaker|anyone|visitors|clerk|reception|operations)\b", "person"),
    (r"\b(office|home|building|floor|room|district|city|supplier|company|w3c|ietf|ieee|iso)\b", "building"),
    (r"\b(rules?|file|report|note|document|header|length|name|fields?|type|flags|version|checksum|number|"
     r"address|url|content|headers|body|path)\b|\.com|\.org", "document"),
    (r"\b(run|script|code|html|css|api|read|write|parse|unpack|decode)\b|\.py", "code"),
    (r"\b(check|test|find|look|measure|compare|search|see|watch|monitor\w*|capture|inspect|trace\w*|ping|"
     r"symptom|hypothesis)\b", "search"),
    (r"\b(throughput|metrics?|percentiles?|average|bandwidth|load|meters|window|growth|forecast|speed|rate|"
     r"counters|signals)\b", "chart"),
    (r"\?|^(question|unknown|guessing|pick one|choose\w*)$", "question"),
    (r"\b(configure|settings?|process|control(ler)?|automat\w*|pipeline|renderer|planner|apply|adjust|add|"
     r"remove|change|update|start|stop|create|close|open)\b", "gear"),
    (r"\b(disk|save|saved|memory|buffer)\b", "disk"),
))


ICON_RULES += tuple((re.compile(p, re.I), k) for p, k in (
    (r"^(before|after|first ask)$", "clock"),
    (r"\b(sender|source|destination|recipient|addresses|neighbour|switchboard)\b|^(mtu|fragmentation)$", "laptop"),
    (r"\b(s?nat|dnat|forward(ed|ing)?|vxlan|evpn|mailbox)\b", "gateway"),
    (r"\b(ipv[46]|dhcpv6|mtu|fragment\w*|segment\w*|offset|identification|transmission|polling|streaming)\b", "packet"),
    (r"(\d+\.\d+\.\d+|::|\b(loopback|unicast|class|names|com|org|bd|www)\b)", "document"),
    (r"\b(public|region [ab]|one region only)\b", "cloud"),
    (r"\b(distance|round trips|queueing|sync clocks|second hits)\b", "clock"),
    (r"\b(thread\w*|processing|sendfile|hash|split\w*)\b", "chip"),
    (r"\b(review|approval|probe|measuring|health checks|retest|classify)\b", "search"),
    (r"\b(collector|source of truth|actions taken|recent changes)\b", "table"),
))

# lowest priority: plain words that name an action, a state or a thing, so that no box is left as words only
ICON_RULES += tuple((re.compile(p, re.I), k) for p, k in (
    (r"\b(outage|unreachable|exposure|exposed|leak\w*|risk|attack\w*|abused|impersonat\w*|incident|complaint|fault|"
     r"confus\w*|duplicate\w*|unexpected|unknown cause|errors?|failures|breaks?|inbound never|nobody knows|"
     r"cannot|silent|no alerts|no changes|no gain|no entry|no evidence|no account\w*|no beat|clash\w*|stuck|"
     r"high bill|spike|hidden slow|softens|ignored|refuse\w*|reject\w*|deny|storm|restart loses)\b|^(rst|tank)$", "warning"),
    (r"\b(checks? succeed|trusted|valid|stays fresh|works|faster|returns|resumes?|resumed|spare takes over|"
     r"reuse fixes|stays|others stay|results?|ready)\b|^(exactly once|preferred|master|active|installed|logged)$", "ok"),
    (r"\b(retries|reconnect\w*|re-resolve|redo|recalculat\w*|roll back|undo|flush|purge|return|frequent|repeated|"
     r"keepalives|countdown|rehash\w*|release\w*|retire|again|at least once)\b", "retry"),
    (r"\b(vault|seal|lock the|permission|least privilege|identity|identit\w*|log ?in|hotel portal|prove|claims|"
     r"restrict|trust\w*|enforce\w*|allow only|no account|login|short-lived|access|rpki|sftp)\b", "lock"),
    (r"\b(sign|dates|chain|show the chain|pigeonhole)\b", "certificate"),
    (r"\b(clamp|limits?|cap|limits rates|set limits|threshold|water|watermark|mark\b|low mark|high mark|"
     r"marking|marks|preference|priority|target|double|below|capacity|total|more left|few marks|all marked|no marks|"
     r"count\w*|how much|status codes|status|drain)\b", "chart"),
    (r"\b(timeouts?|shorter timers|pause|passive|closing|expires?|notice gap|short form|first visit|return visit|"
     r"early|later|idle|preconnect|always|at once|buffering|slow\w*|lag)\b", "clock"),
    (r"\b(copy|copies|multicast|broadcast\w*|publish\w*|emit|events?|event|stream\w*|deliver\w*|relay\w*|"
     r"flows?|traffic|replies|requests|sends?|arrives?|chunk\w*|transfer\w*|media|voice|video|fill gaps|order|"
     r"one direction|one-way|direct|at most once|sequence|acknowledg\w*|ack|echo|offer\w*|greet|answer\w*|"
     r"ask|asking|question\w*|query\w*|call\w*|complaint|announc\w*|communities|meeting|join group|group|"
     r"mixing|compress|writes?|fetch\w*|get|invalidat\w*|urgent pointer|channel|signal\w*)\b", "packet"),
    (r"\b(sites?|america|europe|asia|zone|region|cell|location|map|local desk|desk|van|truck|hallway|lamp|fuse|"
     r"lift signs|own\w*|accounts?|provider|company|telephone|local)\b", "building"),
    (r"\b(pool\w*|borrow|shared|sharded|keep ready|connection)\b", "port"),
    (r"\b(proxy|proxying|pass-through|translat\w*|handshakes?|keep a websocket|websocket|bridges)\b", "gateway"),
    (r"\b(spanning tree|cheaper paths|tie breaks|pick|longest|highest|fall back|fallback|move|redirect|neighbou?rs?|"
     r"two bonded|flat|tree|direction|topolog\w*|flows|walk)\b", "router"),
    (r"\b(subnets?|block\b|blocks|range|/48|/64|octets?|pack four|sized|and gives|group\b|static|dynamic|"
     r"deprecated|tentative|mapped|mapping|entry|variable|value|matches|half|leftover|threshold)\b", "bits"),
    (r"\b(people|one lead|team\w*|owner\w*|alice|bob|callee|attackers|agent|helper|speaker|speaks|share with|"
     r"by hand|learn|practice|meet\w*)\b", "person"),
    (r"\b(page\w*|demo|draw|paint|styles|layout|structure|marked up|blank|decoded|play\w*|tap|picture|"
     r"pages)\b", "app"),
    (r"\b(logs?|evidence|written|plan|scope|runbook|comment|notes|state|files?|wrote|inventory|reason|keeps)\b", "document"),
    (r"\b(sockets?|driver|device\w*|new software|software|install\w*|reload)\b", "chip"),
    (r"\b(explain|prove the cause|wireshark|learn support|choose|chooses|decide|behaviour|checks?|discover|"
     r"difference|truth|method|model|candidate\w*)\b", "search"),
    (r"\b(set|fix|keep|scale|finish|try|use|take|continue|handle|reuse|delete|clean|refresh|prepare|widen|exit|"
     r"end|flush|register|turn\w*|tell|group and|spread|stagger|pack|heavy work|workers|combine|parallel|"
     r"active|standby|backup|balancer|cluster|one per|one copy|single|pair|redundan\w*|removed|restore)\b", "gear"),
))
ICON_RULES += tuple((re.compile(p, re.I), k) for p, k in (
    (r"\b(warning|does not work|closed|missing|random|quiet peer|times differ)\b", "warning"),
    (r"\b(200 ms|setup cost|session|shorter trips|smooth)\b", "clock"),
    (r"\b(paths|cables|air|medium)\b", "cable"),
    (r"\b(append|cname|octets|eight groups|full size|messages|mac|alias)\b", "document"),
    (r"\b(caches)\b", "cache"),
    (r"\b(edge|cameras)\b", "cloud"),
    (r"\b(peak|fan out|batches|alerting|current)\b", "chart"),
    (r"\b(what happened|who talks|starting point|dependencies|cursor)\b", "search"),
    (r".", "gear"),  # an action or a state with no closer picture
))

# named devices are looked up before the general words above
ICON_RULES = tuple((re.compile(p, re.I), k) for p, k in (
    (r"network interface card", "card"),
    (r"^(never use)$", "warning"),
    (r"^(use)$", "ok"),
    (r"\b(omnidirectional|unidirectional|su-mimo|mu-mimo|mimo|ibss|bss|ess|service set)\b", "wifi"),
    (r"^(speaker|headset)$|^(bluetooth|z-wave|ant\+|nfc|infrared|rfid)$|\bwireless channel\b|frequency band", "wave"),
    (r"^(walls|trees and buildings|training room|conference and waiting rooms|between buildings|bank|enterprise|car)$", "building"),
    (r"^(personal)$|^heart beats$|^press a button$", "person"),
    (r"^(door lock|lock at the far door)$|wi-fi security", "lock"),
    (r"\bgbps\b|\bmbps\b|^power meter$|^thermostat$", "chart"),
    (r"^(light bulb|doorbell|garage opener|motion sensor|chest strap senses|heart rate strap|tyre pressure sensor|cadence sensor)$|maker tags|carrier tracks", "chip"),
    (r"^(csma/ca|distance)$", "clock"),
    (r"^handover$", "retry"),
    (r"^neighbour channels$", "wave"),
    (r"^(ssid)$", "document"),
    (r"^(phone|tablet)\b", "phone"),
    (r"^laptop\b", "laptop"),
    (r"^(smart )?tv\b", "desktop"),
    (r"\b(watch|bike computer)\b", "clock"),
    (r"\b(headset|speaker \(sound\)|microwaves?|2\.4 ghz|5 ghz|6 ghz|\d+ mhz|channels? \d|shares the air|signal)\b", "wave"),
    (r"\b(antennas?|bridges? radio and cable)\b", "wifi"),
    (r"\b(wpa\d?|wep|checks security)\b", "lock"),
    (r"\bmodem\b", "router"),
    (r"\b(payment terminal|terminal reader)\b", "card"),
    (r"\b(sim|esim)\b", "chip"),
    (r"\bstandards?\b|\b802\.11\w*", "document"),
    (r"^(desktop|desktop pcs?|two desktop pcs|desktop pc\d.*|desktop d\d)$", "desktop"),
    (r"\b(smartphone|tablet)\b", "phone"),
    (r"\bpc\s?\d+\b", "desktop"),
    (r"\bcomputers\b", "desktop"),
    (r"\btrunk (link|cable)\b", "cable"),
    (r"\bpcs?\b|: computer\b|\bcameras?\b", "desktop"),
    (r"\bsmartwatch\b", "clock"),
    (r"\bmedia converter\b", "cable"),
    (r"\brange extender\b|^extender\b", "wifi"),
)) + ICON_RULES


def wrap(text, chars):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + len(word) + 1 > chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


def icon_kind(text):
    return next((kind for pattern, kind in ICON_RULES if pattern.search(text)), None)


def draw(kind, cx, cy, scale):
    if kind in BOOK:  # the book's towers and cylinders are taller than the flat icons
        return f'<g transform="translate({cx},{cy}) scale({scale * (0.55 if kind in ("mq", "servers") else 0.8 if kind in ("server", "db", "lb") else 1)})">{BOOK[kind]()}</g>'
    return pat.icon(kind, cx, cy, scale * (0.82 if kind == "cloud" else 1))  # the cloud art is wider than the rest


def label(x, y, lines, size=19, anchor="middle", weight=400):
    return "".join(f'<text x="{x}" y="{y + i * (size + 3)}" text-anchor="{anchor}" font-family=\'{ax.FONT}\' '
                   f'font-size="{size}" font-weight="{weight}" fill="#111111">{s}</text>' for i, s in enumerate(lines))


def node(cx, cy, text, w=190, h=62, color="#3FB0CE", fill="#FFFFFF"):
    """A component of the figure inside a w by h cell centred on (cx, cy)."""
    kind = icon_kind(text)
    if kind and h >= 88:  # icon above, name below
        lines = wrap(text, max(9, int(w / 9.4)))[:3]
        scale = min(1.25, max(0.8, (h - 22 * len(lines) - 6) / 56))
        top = cy - (56 * scale + 22 * len(lines)) / 2
        return draw(kind, cx, top + 28 * scale, scale) + label(cx, top + 56 * scale + 18, lines)
    if kind:  # low cell: icon on the left, name beside it
        scale = min(1.0, max(0.7, h / 66))
        lines = wrap(text, max(9, int((w - 72 * scale - 8) / 9.4)))[:3]
        width = 72 * scale + max(len(s) for s in lines) * 9.4
        x = cx - width / 2
        return (draw(kind, x + 34 * scale, cy, scale)
                + label(x + 72 * scale, cy + 7 - (len(lines) - 1) * 11, lines, anchor="start"))
    lines = wrap(text, max(8, int((w / S - 12) / 7.6)))
    body = ax.service_box(0, 0, "\n".join(lines), w / S, max(min(h, 84) / S, 17 * len(lines) + 18), fill, color)
    return f'<g transform="translate({cx},{cy}) scale({S})">{body}</g>'


def badge(x, y, number, color):
    return f'<g transform="translate({x},{y}) scale(1.15)">{ax.step_badge(0, 0, number, color)}</g>'


def column(cx, top, title, points, width, height):
    """One side of a comparison, with the icon that matches its title."""
    return pat.comparison_column(cx, top, width, height, draw(icon_kind(title) or "document", cx, top + 44, 1.05),
                                 wrap(title, max(9, int(width / 10.5))),
                                 [wrap(p, max(10, int((width - 20) / 8.6))) for p in points])


def spokes(centre, spots):
    return pat.spokes(centre, spots)


def tier(x, y, w, h):
    return ax.tier_box(x, y, w, h)
