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
