# How this project works

This project turns your sources (courses, books, files, web pages) into study notes and slides.
You give the source and the decisions. An agent reads, writes, checks and publishes.

![Instructions, data ingestion and publishing](../architecture/architecture%20image/architecture_overview.png)

Courses and books in detail: [courses-and-books.md](courses-and-books.md).

## The parts

| Part | Where | What it holds |
|---|---|---|
| Instructions | [`AGENTS.md`](../AGENTS.md) | What every agent reads first. `CLAUDE.md` only imports it, so there is one set for Claude and the others |
| Rules | [`rules/`](../rules/) | `universal_rules.md` for every subject, `rules-system_design.md` for System Design only |
| Scripts | [`engine/scripts/`](../engine/scripts/) | The programs that build, check, copy and publish |
| Topics | [`topics/`](../topics/) | One folder per subject, with the local copy of the Master Index |
| Sources you drop in | `Ingestion/Random/` | Random files; Git ignores them |
| Text copies | `.ai-age-notebook/sources/` in your user folder | Searchable text of courses and books, outside the repository |
| Notes and slides | Google Drive, folder `The Notebook` | The finished work, one folder per note |
| Master Index | Google Docs, one per subject | Three tabs: the master outline, `Source Links`, and `Case Studies` or `Problems` ([details](master-index.md)) |

## One task from start to finish

1. The agent reads `AGENTS.md`, then the rules it names.
2. It pulls the latest changes from GitHub and reads what other agents did.
3. For a new source it asks you which subject and topic it belongs to, and waits.
4. For a note it looks up the topic's sources and reads them.
5. It writes the note, draws the diagrams, and runs the check scripts.
6. Only a note that passed is published to Google Drive.
7. It adds the link to the Master Index and logs the exchange in `chat/chatLog.md`.

## What runs by itself

Background watchers, started with Windows by `engine/scripts/start_watchers.ps1`:

| Watcher | What it does |
|---|---|
| Rules and chat sync | Commits and pushes the rules and the chat log |
| Autopush | Commits and pushes repository changes, and pulls every minute |
| Rules gate | Cancels old passes when the rules change |
| Diagram store | Stores newly drawn icons and diagrams for reuse |
| Diagram check | Looks for overlapping or cut labels |
| Agent activity | Tells each agent what the others changed |
| Architecture | Redraws the pictures and lists new scripts in the catalog |

The architecture watcher updates pictures and lists. It does not write explanations: an agent does that.

## More detail

| Topic | Document |
|---|---|
| Pictures and repository map | [`architecture/architecture.md`](../architecture/architecture.md) |
| Folder structure | [`architecture/folderstructure.md`](../architecture/folderstructure.md) |
| File and folder names | [`architecture/filenaming.md`](../architecture/filenaming.md) |
| What each script does | [scripts/SCRIPTS.md](scripts/SCRIPTS.md) |
