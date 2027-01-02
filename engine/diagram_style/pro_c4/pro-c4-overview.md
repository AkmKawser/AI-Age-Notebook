# Pro C4-Plus Diagram Library

Default diagram standard for **Multi-Agent-Notebook** (Rule 113, adopted 2026-12-27).

## Folder Layout

| Folder | Contents |
|---|---|
| `badges/svg/` | All **36** Pro C4-Plus icon badge cards (pure vector `.svg`) |
| `badges/png/` | All **36** Pro C4-Plus icon badge cards (lossless 4× Retina `.png`) |
| `templates/svg/` | **5** core architecture templates (pure vector `.svg`) |
| `templates/png/` | **5** core architecture templates (lossless 4× Retina `.png`) |
| `gallery/` | Visual catalog sheets showing all 36 icons 3-way |

## Color & Line-Style Standard (Color-Blind Safe)

- **Solid Indigo (`#3730A3`)**: Write path / primary request
- **Dashed Teal (`#0F766E`)**: Read path / edge route
- **Dotted Amber (`#B45309`)**: Async WAL / replication
- **Solid Green (`#15803D`)**: Success / allow / `200 OK` / `COMMIT`
- **Dashed Red (`#DC2626`)**: Failure / reject / `429` / `5xx`

## How to Draw New Diagrams

Use `engine/scripts/pro_c4_diagrams.py` (`ProC4`, `load_icon`, `render_svg_to_png`).
Regenerate this entire asset folder anytime with:

```bash
python engine/scripts/build_pro_c4_library.py
```

Legacy Alex Xu complete set (all 36 icons + scripts + gallery) is archived at `Archived/alex_xu_diagram_set/`.
