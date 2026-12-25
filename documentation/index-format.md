# Master Index format

The house style for every tab of a Master Index. Read this before adding or changing anything in one, and apply all of it. What each tab is for is in [master-index.md](master-index.md). To change the style, show the change first and wait for approval.

Set on 2026-12-25, taken from the outline and `Source Links` tabs.

## Page

- `Pages` layout, landscape, 72 pt margins: 648 pt of usable width.
- Every table uses the full 648 pt.

## Colours

| Name | Hex | Used for |
|---|---|---|
| Navy | `#1F3B8A` | title banner, headings, group row text |
| Slate | `#475469` | table header row, heading accent bar |
| Line | `#CBD5E1` | cell borders, group row background |
| Tint | `#F2F5FA` | heading background, every second row |
| Indigo | `#302E82` | first column |
| Text | `#1E293B` | body text |
| Link | `#1155CC` | links, underlined |

## Headings and text

| Part | Style |
|---|---|
| Tab title | `Heading 1`, centred, white bold on a navy banner (side padding 12 pt, top and bottom 10.5 pt), 24 pt above, 12 pt below |
| Line under the title | centred, 11 pt bold navy, for example a count of the items |
| Short explanation | centred, 9 pt |
| Section heading | `Heading 2`, 14 pt bold navy, tint background, 4.5 pt slate bar on the left, 16 pt above, 8 pt below |

## Tables

| Part | Style |
|---|---|
| Header row | slate background, 10 pt bold white |
| First column | bold indigo |
| Body | 9 pt text colour (the outline tab uses 10 pt), single line spacing, no space above or below |
| Rows | white and tint in turn, starting again after each group row |
| Borders | 0.5 pt, line colour. Never the default black |
| Cells | vertically centred, padding 4 pt top and bottom, 6 pt left and right |
| Group row | one merged cell across the table, line-colour background, 10 pt bold navy |

After styling, check that no text is white on a white cell, then export the document to PDF and look at the pages.

## Status colours

Only the status cell is filled.

| Status | Fill |
|---|---|
| Done | `#B6D7A8` (green) |
| In progress | `#CFE2F3` (blue) |
| Paused | `#FFE599` (amber) |
| Planned | none |

In the outline tab, a `Yes` in `System Design?` is filled green (`#B6D7A8`).

## The `Case Studies` tab

In this order:

1. Title banner `Case Studies`.
2. Count line: total, done, in progress, paused and planned. Update it with every change of status.
3. One line naming the books and saying what `Rank` means, ending with a link to the subject's generic case study template. There is no overview file (Rule 131).
4. Section heading `All Case Studies`.
5. One table, each system listed once, grouped under these rows: Full product; Core building blocks; Storage and data; Messaging and social; Media; Location; Booking, money and games.

| Column | `#` | Rank | Case Study | Vol 1 | Vol 2 | Staff | Status | Notes | Added On |
|---|---|---|---|---|---|---|---|---|---|
| Width (pt) | 30 | 40 | 168 | 44 | 44 | 44 | 72 | 118 | 88 |

- `Rank`: the order to finish them, 1 first. A dash means done. Bold navy. It does not change the row order.
- `Vol 1`, `Vol 2`, `Staff`: the chapter as `ch N`, or empty.
- `Notes`: the case study and its step count, linked to its folder.
- `#` runs from 1 to the last row without restarting in each group.
