# Multi-Agent-Notebook Desktop Applications (`apps/`)

All desktop GUI applications live together in this single folder, each with its own **custom icon**, **silent `.vbs` launcher**, and **Windows taskbar-pinnable `.lnk` shortcut**.

## Applications

| Shortcut (Right-click → Pin to taskbar) | Subfolder | Purpose |
|---|---|---|
| **`Multi-Agent Watcher Control.lnk`** | `apps/watcher_gui/` | Live Mission Control for all **9 background watchers**, PDF Book Library (`Note Sync` + `HTML Sync`), Card 1B pending updates, Rule 168 Auto-Heal, and `🤖 To Agent` dispatch. |
| **`Multi-Agent Architecture and Rules Hub.lnk`** | `apps/docs_gui/` | Live-synced manual for **Content Writing** (`Rule 169` / `Rule 170`, `Sources & Patterns`), **Universal Rules**, and **Dedicated Domain Rules**. |

## How to Pin to Windows Taskbar
1. Open the **`apps/`** folder in File Explorer.
2. Right-click **`Multi-Agent Watcher Control.lnk`** or **`Multi-Agent Architecture and Rules Hub.lnk`**.
3. Click **Show more options → Pin to taskbar** *(or drag it directly onto the taskbar)*.
4. Click the pinned icon anytime — launches silently with zero console popup!

> **Note:** Both `.lnk` shortcuts launch `wscript.exe` targeting their respective `.vbs` file inside `apps/<app>/` and use the matching `.ico` icon. If you move this repository to another PC or folder, run `apps/create_shortcuts.ps1` once to regenerate the `.lnk` shortcuts with the new paths.
