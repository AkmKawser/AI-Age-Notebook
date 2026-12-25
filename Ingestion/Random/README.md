# Ingestion/Random: drop-off folder for random sources

Drop a random file here (a PDF, note, article, image or audio file) when you have no link for it.

| Source | How you share it | Uses this folder |
|---|---|---|
| Book | a Google Drive link in chat | no |
| Course | a Google Drive link in chat | no |
| Random | a file dropped here, or a link in chat | only for files |

## What happens next (Rule 128)

1. The agent notices the file: `python engine/scripts/watch_books_inbox.py --check`
2. It suggests a subject and topic, then **asks you and waits**.
3. It reads the whole file, lists every point, and writes the note and slides.
4. The file stays where you put it. It is never moved, changed or deleted by the agent.

## Links

Links are saved in `Ingestion/source_index.csv`, with a second copy in Google Drive under `Source Links`.

## Sync

Files dropped here stay **on this computer only** for now: `.gitignore` excludes them, because the GitHub
repository is public. Copying them to Google Drive is not set up yet.
