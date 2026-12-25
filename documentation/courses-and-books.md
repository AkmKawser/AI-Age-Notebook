# Courses and books: how they are read

![How a course or a PDF book becomes a note](../architecture/architecture%20image/courses_and_books.png)

## The idea

A course can be several gigabytes, mostly pictures stored inside its lesson files. Reading that
directly is slow and uses many tokens. So a program on your computer first makes a small **text copy**.
The agent then searches that copy and reads only the passages it needs.

| | Original | Text copy |
|---|---|---|
| The first Operating System course | about 3 GB | 2.6 MB |

## Where each kind of source goes

| Source | How you give it |
|---|---|
| Course | A Google Drive link |
| Book | A Google Drive link |
| Random article, image, audio or document | A link, or a file in `Ingestion/Random/` |

The agent asks which subject and topic it belongs to and waits for your answer. Then it adds a row to
the `Source Links` tab of that subject's Master Index, so you are never asked for the same link twice.

## The steps

**1. Make the text copy**, once per course (a folder) or book (a single file works too):

```powershell
python engine/scripts/extract_source_text.py "FOLDER"
```

- Reads `.md`, `.txt`, `.srt`, `.vtt`, `.pdf` and `.docx`. Files ending in `_Full` are skipped, as they repeat the others.
- Removes the pictures stored inside lesson files.
- Marks every PDF page as `## Page N`.
- Writes `outline.md`, a list of every file with its size and headings.
- Run it again any time: only changed files are read.
- The originals can stay online in Google Drive. The first run downloads them.

**2. Find the passages**:

```powershell
python engine/scripts/search_sources.py "how does virtual memory work" --course operating
```

The text is cut into passages of about 250 words. They are ranked by how well their words match
the question, and the best five are printed with the file and the slide or page.

**3. Write the note.** The agent reads the passages, writes in its own words and credits the source.
To cover a source completely it reads the whole text copy, not only the search results, and lists
every point before writing.

## A PDF book, step by step

Say you have a PDF book.

1. Upload it to Google Drive and send the link. A book you only have on this computer can go in
   `Ingestion/Random/`.
2. The agent asks: which subject, which topic?
3. It records the book in the `Source Links` table.
4. It runs `python engine/scripts/extract_source_text.py "BOOK.pdf"`. The copy is named after the file.
5. It searches the text and gets passages with page numbers.
6. For a page where a diagram matters, it opens that page of the PDF and looks at it.

A test on one PDF of 450 pages (5 MB of course slides) took under 2 seconds and gave a 0.1 MB text copy.

## What does not work well

| Case | What happens | What to do |
|---|---|---|
| Scanned book (pages are pictures) | No text comes out. There is no text recognition | Tell the agent; it can look at a few pages at a time, which is slow and uses tokens |
| Diagrams and tables in a PDF | The labels come out as a jumble of words | The agent opens the page itself |
| Pictures in a PDF | The script does not save them. `--pictures` works for `.md` lessons only | The agent takes them from the page when a note needs one |
| Audio and video | Not read. Only transcripts (`.srt`, `.vtt`, `.md`, `.txt`) are | Provide a transcript |
| A different word for the same idea | Search matches words and their forms, not meanings | Ask again in other words |
| A file removed from the source | Its old text stays in the copy | Delete that course's folder in `.ai-age-notebook/sources/` and run step 1 again |

## Where things are kept

| What | Where |
|---|---|
| Original courses and books | Your Google Drive |
| Text copies | `.ai-age-notebook/sources/<folder name>/` in your user folder, only on this computer |
| The list of sources | `Source Links` tab of the Master Index |
| Finished notes and slides | Google Drive, `The Notebook` |

The two scripts run on your computer and send nothing anywhere. What the agent then reads from
their output goes to the AI model, like any other text it reads.
