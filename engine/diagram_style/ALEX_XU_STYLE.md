# Alex Xu diagram style

Source: System Design Interview, Volume 1, 2nd edition (the user's own copy).
This file records the drawing patterns seen page by page. Figures are never copied, only the style.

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
