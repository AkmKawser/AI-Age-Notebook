# AI-Age-Notebook Desktop Applications (`apps/`)

All desktop GUI applications live together in this single folder, each with its own **custom icon**, **silent `.vbs` launcher**, and **Windows taskbar-pinnable `.lnk` shortcut**.

## Applications

| Shortcut (Right-click → Pin to taskbar) | Subfolder | Purpose |
|---|---|---|
| **`AI-Age Watcher Control.lnk`** | `apps/watcher_gui/` | Live Mission Control for all **9 background watchers**, PDF Book Library (`Note Sync` + `HTML Sync`), Card 1B pending updates, Rule 168 Auto-Heal, and `🤖 To Agent` dispatch. |
| **`AI-Age Architecture & Rules Hub.lnk`** | `apps/docs_gui/` | Live-synced documentation hub for Architecture, Content Writing (`Rule 169` / `Rule 170`), Universal Rules, 3 Domain Rules, PDF Books, Courses (`SOURCE_ONLY`), Multi-Agent guides, and Diagrams. |

## How to Pin to Windows Taskbar
1. Open the **`apps/`** folder in File Explorer.
2. Right-click **`AI-Age Watcher Control.lnk`** or **`AI-Age Architecture & Rules Hub.lnk`**.
3. Click **Show more options → Pin to taskbar** *(or drag it directly onto the taskbar)*.
4. Click the pinned icon anytime — launches silently with zero console popup!

> **Note:** Both `.lnk` shortcuts launch `wscript.exe` targeting their respective `.vbs` file inside `apps/<app>/` and use the matching `.ico` icon. If you move this repository to another PC or folder, run `apps/create_shortcuts.ps1` once to regenerate the `.lnk` shortcuts with the new paths.
