# Alex Xu diagram style

Source: System Design Interview, Volume 1, 2nd edition (the user's own copy).
This file records the drawing patterns seen page by page. Figures are never copied, only the style.

## How to draw in this style (read this first)

1. Draw with `engine/scripts/alex_xu_diagrams.py` (single shapes) and `engine/scripts/alex_xu_patterns.py` (composite patterns). Never hand-draw a different look.
2. `gallery.png` beside this file shows every shape. Redraw it with `python alex_xu_patterns.py`.
3. White canvas, no title inside the picture; the caption goes under it.
4. Components are icons. A plain thin cyan box is used only for a named service or step that has no icon.
5. Arrows are thin with small solid heads. Labels are plain black. Order is shown with circled numbers.
6. Dashed cyan outlines group things (tier, region, group of servers). The group name sits outside or in the top corner.
7. Colour carries meaning: blue for data stores, green for servers, another server colour only for a different server role, red for failure or rejection, green for success, solid blue box for the stage being explained.
8. A system grows figure by figure: repeat the previous picture and add one new part.
9. A comparison is two panels side by side. An algorithm is a small grid of states, one per step.

## Making a shape that is not here

Check the book first. If it has no such shape, design a new one that looks like it belongs to the same set.

| Property | Value |
|---|---|
| Icon look | flat, one solid colour with white details, about 50 to 80 units tall, name below |
| Colours | blue `#2E6DA4` for data, green `#7BB33A` for servers, cyan `#3FB0CE` for box and group outlines, red `#C62828` for failure, green `#1E7B1E` for success |
| Lines | boxes 1.6 wide, arrows 1.7 wide, groups dashed and thin |
| Corners | rounded, radius 8 for small boxes and about 14 for larger ones |
| Text | normal weight, near black `#111111`, 12 to 15 units, same font as the library |
| Never | shadows, gradients, 3D effects, emoji, clip art, a new colour meaning |

Then:

1. Add the function to `alex_xu_patterns.py` (or `alex_xu_diagrams.py` for a single icon).
2. Add a cell for it in `gallery()`, redraw the gallery and look at it beside the other shapes.
3. Record it here with one line saying what it stands for.

## Flat icons added for networking

`alex_xu_patterns.icon(kind, cx, cy, scale)` draws them. They follow the values above and are not book figures.

| Kind | Stands for |
|---|---|
| router, switch, hub, firewall, gateway, cloud | network equipment, a filter, a way in or out, the Internet or a network |
| laptop, phone, desktop, person, building | the people, their devices and places |
| wifi, wave, cable, card, chip, disk | radio, signals, wires, the network card, processor or kernel, storage |
| lock, key, certificate | encryption, secrets and proof of identity |
| document, table, packet, bits, layers | records and rules, lookup tables, messages, binary data, a protocol stack |
| clock, port, app, code, gear, search | waiting, a port or socket, a program, code, processing, checking |
| warning, ok, question, retry, chart | failure, success, a decision or doubt, repeating, measurements |

`arrow_head` is a solid head for a thick arrow, `step_circle` is a numbered step, and `small_rack` is a server for a picture with little room.

<!-- icon-store:start -->
Stored icons (38), each also a file in `engine/diagram_style/icons/`: app, bits, building, cable, card, certificate, chart, chip, clock, cloud, code, desktop, disk, document, firewall, gateway, gear, globe, hub, key, laptop, layers, lock, ok, packet, person, phone, port, question, retry, router, search, shield, switch, table, warning, wave, wifi.
<!-- icon-store:end -->

## Catalogue by chapter

### Chapter 1: Scale from zero to millions (pages 13 to 29)
- User box: thin cyan rounded box, "User" top left, laptop and phone line icons with labels below.
- DNS: line globe with "DNS" across it, outside the flow, at the side of the user box.
- Tier box: dashed thin cyan, rounded, tier name outside on the right ("Web tier", "Data tier").
- Growth story: each figure repeats the previous one and adds one new part, marked with a circled number beside it.
- Data centre: large pale grey rounded area with dashed edge; a dead one is faded out, with a red round cross on the link.
- Replication: one master DB, several slaves; write arrows one colour, read arrows green; "Replicate" on a double-headed arrow.
- Comparison: two panels in one dashed box with "vs" between, blue heading on each, a growth arrow along the axis.
- Sharding: white diamond with the hash formula, arrows fanning to numbered cylinders.
- Table inside a shard: outline cylinder holding a small grey-header table.
- Tool group: thin purple rounded box holding four small labelled boxes (Logging, Metrics, Monitoring, Automation).
- Message queue: outlined blue box holding three envelopes; producer and consumer as solid blue rounded boxes; dashed arrow for "subscribe".
- Arrows: thin, small solid head, plain black text beside the line, rotated along slanted lines.

### Chapter 2: Estimation (pages 42 to 48)
- No diagrams. Numbers go in plain full-grid tables with a "Table x-y" caption below.

### Chapter 3: Interview framework (pages 49 to 57)
- High-level design is one vertical column: user box, load balancer, server rack, plain white service boxes (serif names), cache tiles, DB cylinders.
- The request (path and parameters) is written beside the first arrow.
- A fan-out is one server rack splitting into services side by side.

### Chapter 4: Rate limiter (pages 60 to 82)
- A gatekeeper is a tall narrow white bar across the arrows, name below it.
- Rejected request: red cross on the arrow, dashed red return arrow, red status text ("429: Too many requests").
- Bucket: green outline pail, coin tokens, thick hollow "refiller" arrow, "overflow" elbow arrow.
- Decision flow: request squares in a dashed holder, white diamond with the question, "yes" and "no" labels, dropped requests as grey squares.
- Queue: joined upright slots, filled slots pale blue.
- Step-by-step algorithm: a 2 by 2 grid of small states, circled number under each, green tick or red cross, outdated entries struck through in red, rule written as the title.
- Middleware: white hexagon. Redis: red stacked logo. Dropped: outline water drop. Choices: two dashed red arrows labelled "option 1" and "option 2".
- Geography: pale blue map with purple ringed dots and one arrow to the nearest.

### Chapter 5: Consistent hashing (from page 83)
- Modulo table drawn under a formula line (serif): server boxes in different outline colours, a removed server filled grey, moved keys in bold red.

### Chapter 6: Key-value store (pages 96 to 118)
- Ring of nodes: large grey circle, nodes as circles on it (filled cyan for replicas), coordinator as a plain rectangle; solid arrow with the call, dashed arrow back with "ACK", text rotated along the line.
- Failed node: red cross on the node or on the arrow. Gossip: every node joined to every other, plus a small membership table with the stale row in red.
- Version history: vertical tree of states joined by arrows with circled steps.
- Server internals: one large box split into a grey "memory" half and a pale yellow "disk" half, flow numbered in circles.
- Buckets for comparison: two identical grids side by side with the differing cell filled red.

### Chapter 7: Unique ID generator (pages 119 to 126)
- Identical server boxes split into two halves inside one dashed holder; a central server with lines to each.
- Bit layout: digits coloured by field with brackets; conversion shown as a vertical chain of values with the operation beside each arrow.

### Chapter 8: URL shortener (pages 127 to 139)
- Flow of numbered rectangles with a diamond decision; table card with a grey header and a PK column; real browser header screenshots with red outlines.

### Chapter 9: Web crawler (pages 140 to 157)
- Large flow of small plain boxes and outline cylinders, every hop numbered in circles.
- Tree of pages: rectangles fanning left to right with dots for "and so on".
- Queues: tall stacks of empty slots labelled f1, f2 ... fn, fed by a router box and drained by a selector box, then worker servers.

### Chapter 10: Notification system (pages 158 to 171)
- Left to right columns: services, notification servers, one queue per channel, workers, third-party services in a dashed column, devices.

### Chapters 11 and 12: News feed and chat (pages 173 to 207)
- Fan-out: service box, circled steps, graph DB, cache group, message queue, worker group.
- Sequence with two actors: boxed names, blue lifelines, slanted arrows, green for the acknowledgement, dashed double arrow for two-way traffic.
- Chat uses purple servers for chat and presence, green for ordinary services; dashed rounded boxes hold each group.

### Chapter 13: Search autocomplete (pages 208 to 227)
- Trie: small rounded rectangles; the searched path in thick blue with circled steps; candidate nodes outlined green inside a dashed holder; cached top results as text in dashed boxes beside each node.
- Data pipeline: log file icon, worker groups and DB groups in one horizontal row.

### Chapter 14: YouTube (pages 228 to 255)
- One pipeline figure repeated, with the stage being explained filled solid blue.
- Object storage is a green bucket; CDN is the cloud; video pieces are small boxes labelled GOP1, GOP2.
- World map with coloured countries and labelled pins for upload centres.

### Chapter 15: Google Drive (pages 256 to 275)
- Same-region and cross-region replication: two dashed region boxes with bucket icons and "replication" arrows.
- Sync conflict: stick figures with file icons in three small states, green "synced" and red "conflict" arrows.
- Upload and download: sequence diagram with boxed actors, dashed lifelines, thin activation bars, numbered messages, dashed replies.

## Coverage
Figures were read in the Drive viewer across all fifteen design chapters. Not every page was opened one by one; open the book again if a figure you need is not described here.

## Picture size (Rule 116)

A picture is exactly as big as its content. Crop it to what is drawn, with a very small margin. No empty
band is allowed above, below or beside the figure, and a picture is never padded to reach a width.

