# Google Sheet Gold Standard (Rules 173, 177, 178, 179, 180, 181)

**Canonical Reference Sheets (1:1 Identical Visual Standard):**
- `Developing Index 2027` (`1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0`)
- `Artificial Intelligence Index 2027` (`1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM`)

Every new subject Master Sheet created in this repository (e.g., `Coding`, `AI`, `Development`, or any future domain) **MUST** follow this exact 3-tab structure, 3-layer visual hierarchy, column order, color palette, typography, and formatting standard.

---

## 1. Exact Tab Count & Visibility (3 Tabs Total: 2 Visible + 1 Hidden)

> **NO `Dashboard` or `Standards Changelog` Tabs:** Live metrics, watcher status, rules, and standards documentation live inside **Notebook Watcher Control** (`apps/watcher_gui/watcher_control_gui.py`) and **Multi-Agent Architecture and Rules Hub** (`apps/docs_gui/docs_hub_gui.py`), never as extra Google Sheet tabs.

| # | Tab Name | Visibility | Frozen Panes | Purpose |
|---|---|---|---|---|
| 1 | **`Outline`** | **Visible** | Row `1` + Cols `A–B` | Primary 3-layer topic outline, `Source Mode` (Col `C`), Doc/HTML deck links, status, resources, and Teal Source Switcher. |
| 2 | **`Source Links`** | **Visible** | Row `1` | Master registry of all user-provided books, courses, docs, and links (Google Drive URLs only — Rule 176). |
| 3 | **`_NoteSourcesDB`** | **Hidden (`hidden: true`)** | Row `1` | Normalized backing table powering the clickable `Ref # ▼` Teal Source Switcher and `PDF Book Library Watcher`. **Always kept hidden** so the tab bar stays clean. |

---

## 2. Tab 1 — `Outline` Exact 3-Layer Visual Standard (`Developing Index 2027` Style)

### Header Row (Row 1 · Frozen)
- **Core + Resources Header (`Cols A:M`):** Background `#000000` (Pure Black) · Font `Arial 18pt Bold` · Text `#FFFFFF` · `horizontalAlignment = CENTER` · `verticalAlignment = MIDDLE` · `wrapStrategy = WRAP`.
- **Teal Source Switcher Header (`Cols N:U`):** Background `#0E756E` (Teal) · Font `Arial 12pt Bold` · Text `#FFFFFF` · `horizontalAlignment = CENTER` · `verticalAlignment = MIDDLE` · `wrapStrategy = WRAP`.

### 3-Layer Row Styling Rules (Mandatory for ALL Future Sheets)
- **Layer 1 — Root Domain Banner:** **Col `A`:** Magenta `#FF00FF` fill, `Arial 15pt Bold`, Black `#000000` text, **ALL CAPS (Rule 180)**, zero topic counts, zero `▸` prefixes · **Cols `B:U`:** Dark Gray `#434343` fill · `verticalAlignment = MIDDLE` · `wrapStrategy = WRAP` · Tall & prominent via `autoResizeDimensions`.
- **Layer 2 — Sub-Section Banner (when present):** **Cols `A:U`:** Bright Green `#00FF00` fill, `Arial 12pt Bold`, Black `#000000` text, **ALL CAPS (Rule 180)** · `verticalAlignment = MIDDLE` · `wrapStrategy = WRAP` · Tall & prominent via `autoResizeDimensions`.
- **Layer 3 — Child Topic Rows:**
  - **Cols `A:B`:** Bright Yellow `#FFFF00` fill (`Arial 9pt`, `Col A` **ALWAYS BLANK** per Rule 179 unless the user explicitly writes there; `Col B` uses native `Ctrl+K` `textFormatRuns.link.uri` clickable links + `hyperlinkDisplayType = LINKED`).
  - **Cols `C:M`:** Clean White `#FFFFFF` fill (`Arial 9pt`, `verticalAlignment = MIDDLE`, `wrapStrategy = WRAP`).
  - **Cols `N:U` (Teal Source Switcher):** Clean White `#FFFFFF` fill, `wrapStrategy = CLIP` (so verbose `What Was Used` text never stretches row height).
- **Symmetric Row Spacing (Rule 173):** Always set `verticalAlignment = MIDDLE` across every row and run Google Sheets' native `autoResizeDimensions` so top & bottom breathing space is equal for 1-line, 2-line, and 3-line cells.
- **Uniform Borders:** Thin `#C7CCD6` borders across the entire table.
- **Dropdown Color Coding:**
  - **`Source Mode` (ALWAYS Col `C`, directly after `Sub-Sub-Topic` — Rule 181):** `User Sources + Organizer [B+C+U+R]` (`#E0E7FF`/`#3730A3`), `Full Hybrid [B+C+U+W+R]` (`#CCFBF1`/`#115E59`), `Strict Source-Only [B+C+U]` (`#FEF3C7`/`#92400E`), `Web + User URLs [U+W+R]` (`#E0F2FE`/`#075985`), `Book + Reasoning [B+R]` (`#F3E8FF`/`#6B21A8`).
  - **`Doc Sync` & `Slide Sync`:** `Synced` → Emerald Mint (`#A7F3D0`/`#064E3B`), `Needs Update` → Light Red (`#FECACA`/`#991B1B`), `Pending` → Light Orange (`#FED7AA`/`#9A3412`), `—` → Soft Slate (`#F1F5F9`/`#64748B`).

| Col | Header | Group | Notes |
|---|---|---|---|
| `A` | `Sub-Topic` | Core | Frozen |
| `B` | `Sub-Sub-Topic` | Core | Frozen · Clickable Google Doc link when written |
| `C` | `Source Mode` | Core | **Official position: always directly after `Sub-Sub-Topic`** (Rule 181). Enabled on **all** rows including Purple/Magenta & Green section banners (child rows inherit from their parent banner unless explicitly overridden!). Color-coded dropdown: `User Sources + Organizer [B+C+U+R]`, `Full Hybrid [B+C+U+W+R]`, `Strict Source-Only [B+C+U]`, `Web + User URLs [U+W+R]`, `Book + Reasoning [B+R]` |
| `D` | `Slides Link` | Core | Direct interactive HTML deck Drive URL (Rule 159) |
| `E` | `Note Type` | Core | Dropdown: `Concept`, `Concept + Comparison`, `Catalog`, `Pattern`, `Walkthrough`, `Case Study`, `Project`, `Step` (no `Overview`, Rule 137; blueprints in `documentation/content-types-standard.md`, Rule 182) |
| `F` | `Status` | Core | Dropdown: `Planned`, `In Progress`, `Written` |
| `G` | `Added On` | Core | 12-hour `AM/PM` format (`dd/mm/yyyy hh:mm AM/PM`) |
| `H` | `Doc Sync` | Core | `Synced` / `Needs Update` / `Pending` / `—` |
| `I` | `📌 User URLs (Must-Use)` | Core | Topic-specific URLs pasted by the user (auto-read & extracted by agents before writing that note — Rule 129) |
| `J` | `Slide Sync` | Core | `Synced` / `Needs Update` / `Pending` / `—` |
| `K` | `GitHub Repos / Notes` | Resources | Curated GitHub links |
| `L` | `Docs / Articles` | Resources | Official docs & engineering articles |
| `M` | `Videos / Books` | Resources | Books & video links |
| `N` | `Ref # ▼` | Teal Switcher | Dropdown (`1..N`) selecting which source to display in `O:U` |
| `O` | `Source Name` | Teal Switcher | Formula lookup from `_NoteSourcesDB` |
| `P` | `Source Type` | Teal Switcher | Formula lookup from `_NoteSourcesDB` |
| `Q` | `Source URL` | Teal Switcher | Clickable `HYPERLINK` from `_NoteSourcesDB` |
| `R` | `Section / Chapter` | Teal Switcher | Formula lookup from `_NoteSourcesDB` |
| `S` | `Coverage %` | Teal Switcher | Formula lookup from `_NoteSourcesDB` |
| `T` | `What Was Used` | Teal Switcher | Formula lookup from `_NoteSourcesDB` |
| `U` | `Course %` | Teal Switcher | Formula lookup from `_NoteSourcesDB` |

### Row Styling Rules on `1. Outline`
- **Section Banner Rows (`▸  SECTION NAME`):** Fill `#0E1729` (Dark Navy) · Font `Arial 10pt Bold` · Text `#FBD34D` (Gold) · `verticalAlignment = MIDDLE` · `wrapStrategy = CLIP` · Symmetric Rule 173 height (`ceil(lines * font_pt * 1.45) + 20` px).
- **Topic / Data Rows:** Fill `#FFFFFF` (White) · Font `Arial 9pt` · **`verticalAlignment = MIDDLE`** (equal top & bottom breathing space!) · `wrapStrategy = WRAP` on `A:L` (`CLIP` on far-right switcher `M:T`) · `hyperlinkDisplayType = LINKED` · **Symmetric Rule 173 height:** `ceil(lines * 9 * 1.45) + 12` px (`25px` 1-line / `38px` 2-line / `51px` 3-line).
- **Zero Banner Bleed:** Never insert a topic row directly above a `#0E1729` banner without copying canonical data-row formatting (`PASTE_FORMAT` + `PASTE_DATA_VALIDATION`) from an existing data row (Rule 177).
- **Blank Column `A` on Child Rows (Rule 179):** Underneath a section/sub-section banner, leave Column `A` completely blank on child topic rows unless the user explicitly writes something there.
- **ALL CAPS on Section Banners (Rule 180):** Every Purple/Magenta (`#FF00FF`), Green (`#00FF00`), and `▸` section banner MUST be `UPPERCASE`. Paste the `onEdit(e)` Apps Script below once under **Extensions → Apps Script** to auto-uppercase live manual edits:
  ```javascript
  function onEdit(e) {
    const r = e.range;
    if (r.getColumn() !== 1 || r.getRow() <= 1) return;
    const bg = r.getBackground().toLowerCase();
    const val = String(r.getValue() || "");
    if ((bg === "#ff00ff" || bg === "#00ff00" || val.trim().startsWith("▸")) && val !== val.toUpperCase()) {
      r.setValue(val.toUpperCase());
    }
  }
  ```

---

## 3. Tab 2 — `Source Links` Exact Columns & Styling (`A:H`)

- **Header Row (Row 1 · Frozen):** Fill `#91400D` (Warm Brown) · Font `Arial 9pt Bold` · Text `#FFFFFF` · `verticalAlignment = MIDDLE` · `wrapStrategy = WRAP`
- **Columns:** `A` `Category / Topic` · `B` `Source Name` · `C` `Source Type` · `D` `Author / Creator` · `E` `URL / Drive Link` · `F` `Coverage / Notes` · `G` `Added On` · `H` `Status`
- **Data Rows:** Font `Arial 10pt` (**Col `B` Bold**) · `verticalAlignment = TOP` · `wrapStrategy = WRAP` · Dynamic zero-clipping row heights (Rule 173) · Canonical Google Drive URLs only (Rule 176).

---

## 4. Tab 3 — `_NoteSourcesDB` (Hidden Backend Table · `A:L`)

- **Visibility:** `hidden: true` (always hidden from the tab bar; never deleted while `M:T` switcher formulas exist).
- **Header Row (Row 1 · Frozen):** Fill `#334054` (Slate) · Font `Arial 9pt Bold` · Text `#FFFFFF`
- **Columns:** `A` `Key (Note|Ref#)` · `B` `Tab` · `C` `Note Title` · `D` `Ref #` · `E` `Source Name` · `F` `Source Type` · `G` `Source URL Label` · `H` `Raw URL` · `I` `Section / Chapter` · `J` `Coverage %` · `K` `What Was Used` · `L` `Course % (Concept)`
- **Data Rows:** Font `Arial 10pt` · `verticalAlignment = TOP` · `wrapStrategy = WRAP` · Dynamic row heights.

---

## 5. Mandatory Enforcement Gate (Rule 177)

After creating any new Google Sheet or inserting/appending rows to an existing one, always run:
```powershell
python engine/scripts/audit_sheet_formatting.py --xlsx <exported.xlsx> --sheet ai|dev
```
Pass `--emit-fix <path.json>` + `gsheets mutate raw-batch <SHEET_ID> -f <path.json>` until the audit reports **`0 issue(s) found`** and zero formula errors.
