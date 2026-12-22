# Instructions for every AI agent in this repository

See [CLAUDE.md](CLAUDE.md).

## No note without the rules gate (Rule 110)

Before publishing or adding any note: read the whole of `chat/universal_rules.md`, then run
`python engine/scripts/watch_rules_gate.py check NOTE.docx --type concept|catalog|case-study|project|overview|step`
and publish only the file that passed. If the check fails or cannot run, do not add the note.
