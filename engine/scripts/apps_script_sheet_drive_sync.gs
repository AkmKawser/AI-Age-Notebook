/**
 * Two-Way Sheet <-> Drive Sync with Approval Popups + Email/Telegram Alerts (Option C)
 *
 * Purpose:
 *   Runs 100% inside Google Sheets (`Extensions -> Apps Script`) under the Sheet owner's
 *   account (kawserreading@gmail.com) — works 24x7 even when the PC is off.
 *   Enforces Rule 135 (NEVER auto-delete or auto-restore without explicit user approval)
 *   and Rule 136 (NEVER send files to Drive Trash; ALWAYS move to `.trash` folder).
 *
 * Features:
 *   1. Custom menu: `Notebook Sync` -> Delete Selected Row (+ Drive File) with synchronous modal.
 *   2. Installable `onChange` trigger detects manual right-click row deletions via `_SyncBackup`.
 *   3. 5-minute time trigger checks Google Drive for trashed or `.trash`-moved Docs/Slides.
 *   4. Highlights affected rows red, sends ONE email alert (+ optional Telegram push),
 *      and pops up an approval dialog on next Sheet open (`YES / NO / RESTORE`).
 */

const CONFIG = {
  PILLAR_TABS: ["1. Fundamentals", "2. HLD", "4. Projects"],
  TRASH_FOLDER_ID: "1GmS_PTv9_7HL0xYuA7ixZzkXg3-DLcbj", // Rule 136: .trash quarantine folder
  BACKUP_TAB: "_SyncBackup",
  PENDING_TAB: "_PendingApprovals",
  ALERT_EMAIL: "kawserreading@gmail.com",
  // Optional Telegram phone push alerts (leave blank to use Email only):
  TELEGRAM_BOT_TOKEN: "",
  TELEGRAM_CHAT_ID: "",
  // Exact column indices (0-based) matching A:L after Backend Pillar(s) moved to Col C:
  COL_SUB: 0,      // A: Sub-Topic
  COL_TITLE: 1,    // B: Sub-Sub-Topic (Doc hyperlink)
  COL_PILLAR: 2,   // C: Backend Pillar(s)
  COL_TYPE: 3,     // D: Note Type
  COL_STATUS: 4,   // E: Status
  COL_ADDED: 5,    // F: Added On
  COL_SD: 6,       // G: System Design?
  COL_SYNC: 7,     // H: Standards Sync
  COL_SLIDES: 8,   // I: Slides Link (Slides hyperlink)
};

const DOC_RE = /docs\.google\.com\/document\/d\/([A-Za-z0-9_-]{25,})/;
const SLIDE_RE = /docs\.google\.com\/presentation\/d\/([A-Za-z0-9_-]{25,})/;

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu("Notebook Sync")
    .addItem("🗑 Delete Selected Row (+ Drive File)", "deleteSelectedRowWithApproval")
    .addItem("🔔 Review Pending Approvals", "reviewPendingApprovals")
    .addSeparator()
    .addItem("🔍 Run Drive → Sheet Check Now", "checkDriveToSheet")
    .addItem("💾 Refresh Backup Snapshot", "saveBackupSnapshot")
    .addItem("⚙ Setup Auto-Triggers (Run Once)", "setupTriggers")
    .addToUi();

  // If any deletions happened while away, prompt gently on open (Rule 135)
  const pending = getPendingRows_();
  if (pending.length > 0) {
    reviewPendingApprovals();
  }
}

/** One-time setup: saves baseline snapshot & installs onChange + 5-min Drive check triggers. */
function setupTriggers() {
  const ss = SpreadsheetApp.getActive();
  ScriptApp.getProjectTriggers().forEach((t) => {
    const fn = t.getHandlerFunction();
    if (fn === "onSheetChange" || fn === "checkDriveToSheet") {
      ScriptApp.deleteTrigger(t);
    }
  });

  ScriptApp.newTrigger("onSheetChange").forSpreadsheet(ss).onChange().create();
  ScriptApp.newTrigger("checkDriveToSheet").timeBased().everyMinutes(5).create();
  saveBackupSnapshot();

  SpreadsheetApp.getUi().alert(
    "Setup Complete",
    "Backup snapshot saved.\n" +
      "Installed triggers:\n" +
      "• Sheet onChange (detects manual row deletes)\n" +
      "• Drive → Sheet check every 5 minutes\n\n" +
      "Alerts will be sent to: " + CONFIG.ALERT_EMAIL,
    SpreadsheetApp.getUi().ButtonSet.OK
  );
}

/** Synchronous menu-driven deletion: true YES / NO / CANCEL modal BEFORE deleting. */
function deleteSelectedRowWithApproval() {
  const ui = SpreadsheetApp.getUi();
  const ss = SpreadsheetApp.getActive();
  const sheet = ss.getActiveSheet();
  const tab = sheet.getName();

  if (!CONFIG.PILLAR_TABS.includes(tab)) {
    ui.alert("Switch to a pillar tab (1. Fundamentals, 2. HLD, or 4. Projects) and select a topic row.");
    return;
  }

  const rowIdx = sheet.getActiveRange().getRow();
  if (rowIdx < 2) {
    ui.alert("Select a topic row (not the header).");
    return;
  }

  const formulas = sheet.getRange(rowIdx, 1, 1, 12).getFormulas()[0];
  const values = sheet.getRange(rowIdx, 1, 1, 12).getDisplayValues()[0];
  if (!values[CONFIG.COL_SUB] || values[CONFIG.COL_SUB].startsWith("▸")) {
    ui.alert("Select a topic row (not a category banner or blank row).");
    return;
  }

  const title = values[CONFIG.COL_TITLE] || values[CONFIG.COL_SUB];
  const docId = extractId_(formulas[CONFIG.COL_TITLE], DOC_RE) || extractId_(formulas[CONFIG.COL_SUB], DOC_RE);
  const slideId = extractId_(formulas[CONFIG.COL_SLIDES], SLIDE_RE);

  const msg =
    `Topic: ${title}\n` +
    `Tab: ${tab} (Row ${rowIdx})\n\n` +
    `Linked Doc: ${docId || "None"}\n` +
    `Linked Slides: ${slideId || "None"}\n\n` +
    `YES  = Delete Sheet row AND move linked Drive file(s) to .trash (Rule 136)\n` +
    `NO   = Delete Sheet row ONLY (keep Drive file(s) safe)\n` +
    `CANCEL = Do nothing`;

  const resp = ui.alert("⚠ Confirm Deletion (Rule 135)", msg, ui.ButtonSet.YES_NO_CANCEL);
  if (resp === ui.Button.CANCEL || resp === ui.Button.CLOSE) return;

  if (resp === ui.Button.YES) {
    const moved = [];
    if (docId) moved.push(moveToQuarantine_(docId, "Doc"));
    if (slideId) moved.push(moveToQuarantine_(slideId, "Slides"));
    sendAlert_(
      `[Notebook Sync] Deleted row + moved to .trash: ${title}`,
      `Deleted from ${tab} (Row ${rowIdx}).\n${moved.join("\n") || "No linked files."}`
    );
  } else {
    sendAlert_(
      `[Notebook Sync] Deleted row only (kept Drive safe): ${title}`,
      `Deleted from ${tab} (Row ${rowIdx}). Linked Doc (${docId || "none"}) & Slides (${slideId || "none"}) kept safe.`
    );
  }

  sheet.deleteRow(rowIdx);
  refreshBannerCountAbove_(sheet, rowIdx - 1);
  saveBackupSnapshot();
}

/** Installable onChange trigger: catches manual right-click deletions against `_SyncBackup`. */
function onSheetChange(e) {
  if (e && e.changeType && !["REMOVE_ROW", "EDIT", "OTHER"].includes(e.changeType)) {
    return;
  }
  const prev = loadBackupMap_();
  const curr = readLiveMap_();
  if (!Object.keys(prev).length || !Object.keys(curr).length) return;

  for (const key of Object.keys(prev)) {
    if (!curr[key]) {
      const old = prev[key];
      const added = addPending_({
        direction: "Sheet → Drive (Row Deleted)",
        tab: old.tab,
        row: old.row,
        title: old.title,
        docId: old.docId,
        slideId: old.slideId,
        formulasJson: JSON.stringify(old.formulas),
      });
      if (added) {
        sendAlert_(
          `⚠ [Approval Needed] Row deleted: ${old.title}`,
          `You deleted "${old.title}" from ${old.tab} (Row ${old.row}).\n\n` +
            `Linked Doc: ${old.docId ? "https://docs.google.com/document/d/" + old.docId + "/edit" : "None"}\n` +
            `Linked Slides: ${old.slideId ? "https://docs.google.com/presentation/d/" + old.slideId + "/edit" : "None"}\n\n` +
            `Nothing was auto-deleted or auto-restored (Rule 135).\n` +
            `Open the Master Sheet to approve: Delete Linked / Keep Safe / Restore Row.`
        );
      }
    }
  }
  // Only refresh backup when NO deletions are pending so deleted rows stay recoverable
  if (getPendingRows_().length === 0) {
    saveBackupSnapshot();
  }
}

/** 5-minute time trigger: checks whether any linked Doc/Slides is trashed or inside `.trash`. */
function checkDriveToSheet() {
  const ss = SpreadsheetApp.getActive();
  const curr = readLiveMap_();
  const trashId = CONFIG.TRASH_FOLDER_ID;

  for (const item of Object.values(curr)) {
    for (const [fid, label] of [[item.docId, "Doc"], [item.slideId, "Slides"]]) {
      if (!fid) continue;
      const status = getDriveFileState_(fid, trashId);
      if (status === "TRASHED" || status === "IN_TRASH_FOLDER" || status === "MISSING") {
        const added = addPending_({
          direction: `Drive → Sheet (${label} ${status})`,
          tab: item.tab,
          row: item.row,
          title: item.title,
          docId: label === "Doc" ? fid : item.docId,
          slideId: label === "Slides" ? fid : item.slideId,
          formulasJson: JSON.stringify(item.formulas),
        });
        if (added) {
          // Highlight affected row light red so it stands out immediately
          ss.getSheetByName(item.tab).getRange(item.row, 1, 1, 12).setBackground("#FEE2E2");
          sendAlert_(
            `⚠ [Approval Needed] ${label} removed in Drive: ${item.title}`,
            `Linked ${label} (${fid}) for "${item.title}" in ${item.tab} (Row ${item.row}) is ${status}.\n\n` +
              `Nothing was auto-deleted (Rule 135). Open the Master Sheet to choose:\n` +
              `• YES = Remove Row from Sheet\n` +
              `• NO  = Keep Row Safe\n` +
              `• CANCEL = Leave Pending / Review Later`
          );
        }
      }
    }
  }
}

/** Interactive approval popup walking through every pending deletion event. */
function reviewPendingApprovals() {
  const ui = SpreadsheetApp.getUi();
  const ss = SpreadsheetApp.getActive();
  const pending = getPendingRows_();
  if (!pending.length) {
    ui.alert("Notebook Sync", "No pending deletion approvals. Everything is in sync!", ui.ButtonSet.OK);
    return;
  }

  for (const p of pending) {
    const isSheetToDrive = p.direction.startsWith("Sheet → Drive");
    const msg =
      `Direction: ${p.direction}\n` +
      `Topic: ${p.title}\n` +
      `Tab: ${p.tab} (Row ${p.row})\n` +
      `Doc: ${p.docId || "None"}\n` +
      `Slides: ${p.slideId || "None"}\n` +
      `Detected: ${p.detectedAt}\n\n` +
      (isSheetToDrive
        ? "YES = Move Linked Drive file(s) to .trash\nNO  = Keep Linked Drive file(s) safe\nCANCEL = Restore deleted row back into Sheet"
        : "YES = Remove this row from Sheet\nNO  = Keep row safe (clear red highlight)\nCANCEL = Decide later");

    const resp = ui.alert("⚠ Deletion Approval Required (Rule 135)", msg, ui.ButtonSet.YES_NO_CANCEL);

    if (isSheetToDrive) {
      if (resp === ui.Button.YES) {
        if (p.docId) moveToQuarantine_(p.docId, "Doc");
        if (p.slideId) moveToQuarantine_(p.slideId, "Slides");
        removePending_(p.key);
      } else if (resp === ui.Button.NO) {
        removePending_(p.key);
      } else if (resp === ui.Button.CANCEL) {
        // Restore deleted row from backup formulas
        const formulas = JSON.parse(p.formulasJson || "[]");
        const sheet = ss.getSheetByName(p.tab);
        if (sheet && formulas.length) {
          sheet.insertRowBefore(Math.min(Math.max(2, p.row), sheet.getLastRow() + 1));
          sheet.getRange(Math.min(Math.max(2, p.row), sheet.getLastRow()), 1, 1, formulas.length).setValues([formulas]);
          refreshBannerCountAbove_(sheet, p.row);
        }
        removePending_(p.key);
      }
    } else {
      if (resp === ui.Button.YES) {
        const sheet = ss.getSheetByName(p.tab);
        if (sheet) {
          sheet.deleteRow(p.row);
          refreshBannerCountAbove_(sheet, p.row - 1);
        }
        removePending_(p.key);
      } else if (resp === ui.Button.NO) {
        const sheet = ss.getSheetByName(p.tab);
        if (sheet) sheet.getRange(p.row, 1, 1, 12).setBackground(null);
        removePending_(p.key);
      }
      // CANCEL leaves pending for later review
    }
  }
  saveBackupSnapshot();
}

/* ==================== HELPERS ==================== */

function moveToQuarantine_(fileId, label) {
  try {
    const file = DriveApp.getFileById(fileId);
    const trash = DriveApp.getFolderById(CONFIG.TRASH_FOLDER_ID);
    file.moveTo(trash); // Rule 136: NEVER call file.setTrashed(true)
    return `Moved ${label} ${fileId} to .trash`;
  } catch (err) {
    return `Could not move ${label} ${fileId}: ${err.message}`;
  }
}

function getDriveFileState_(fileId, trashFolderId) {
  try {
    const file = DriveApp.getFileById(fileId);
    if (file.isTrashed()) return "TRASHED";
    const parents = file.getParents();
    while (parents.hasNext()) {
      if (parents.next().getId() === trashFolderId) return "IN_TRASH_FOLDER";
    }
    return "OK";
  } catch (_) {
    return "MISSING";
  }
}

function sendAlert_(subject, body) {
  try {
    if (CONFIG.ALERT_EMAIL) {
      MailApp.sendEmail(CONFIG.ALERT_EMAIL, subject, body);
    }
  } catch (_) {}

  // Optional Telegram phone push alert
  if (CONFIG.TELEGRAM_BOT_TOKEN && CONFIG.TELEGRAM_CHAT_ID) {
    try {
      UrlFetchApp.fetch(`https://api.telegram.org/bot${CONFIG.TELEGRAM_BOT_TOKEN}/sendMessage`, {
        method: "post",
        contentType: "application/json",
        payload: JSON.stringify({ chat_id: CONFIG.TELEGRAM_CHAT_ID, text: `${subject}\n\n${body}` }),
        muteHttpExceptions: true,
      });
    } catch (_) {}
  }
}

function extractId_(formula, re) {
  if (!formula) return "";
  const m = String(formula).match(re);
  return m ? m[1] : "";
}

function readLiveMap_() {
  const ss = SpreadsheetApp.getActive();
  const map = {};
  for (const tab of CONFIG.PILLAR_TABS) {
    const sheet = ss.getSheetByName(tab);
    if (!sheet) continue;
    const last = sheet.getLastRow();
    if (last < 2) continue;
    const vals = sheet.getRange(2, 1, last - 1, 12).getDisplayValues();
    const forms = sheet.getRange(2, 1, last - 1, 12).getFormulas();
    for (let i = 0; i < vals.length; i++) {
      const a = (vals[i][0] || "").trim();
      if (!a || a.startsWith("▸")) continue;
      const title = (vals[i][CONFIG.COL_TITLE] || a).trim();
      const rowData = vals[i].map((v, ci) => forms[i][ci] || v);
      const docId = extractId_(forms[i][CONFIG.COL_TITLE], DOC_RE) || extractId_(forms[i][CONFIG.COL_SUB], DOC_RE);
      const slideId = extractId_(forms[i][CONFIG.COL_SLIDES], SLIDE_RE);
      map[`${tab}::${title}`] = { tab, row: i + 2, title, docId, slideId, formulas: rowData };
    }
  }
  return map;
}

function saveBackupSnapshot() {
  const ss = SpreadsheetApp.getActive();
  let sh = ss.getSheetByName(CONFIG.BACKUP_TAB);
  if (!sh) {
    sh = ss.insertSheet(CONFIG.BACKUP_TAB);
    sh.hideSheet();
  }
  sh.clear();
  const map = readLiveMap_();
  const rows = [["Key", "Tab", "Row", "Title", "DocId", "SlideId", "FormulasJson"]];
  for (const [k, v] of Object.entries(map)) {
    rows.push([k, v.tab, v.row, v.title, v.docId, v.slideId, JSON.stringify(v.formulas)]);
  }
  sh.getRange(1, 1, rows.length, 7).setValues(rows);
}

function loadBackupMap_() {
  const sh = SpreadsheetApp.getActive().getSheetByName(CONFIG.BACKUP_TAB);
  if (!sh || sh.getLastRow() < 2) return {};
  const data = sh.getRange(2, 1, sh.getLastRow() - 1, 7).getValues();
  const map = {};
  for (const r of data) {
    map[r[0]] = { tab: r[1], row: Number(r[2]), title: r[3], docId: r[4], slideId: r[5], formulas: JSON.parse(r[6] || "[]") };
  }
  return map;
}

function getPendingSheet_() {
  const ss = SpreadsheetApp.getActive();
  let sh = ss.getSheetByName(CONFIG.PENDING_TAB);
  if (!sh) {
    sh = ss.insertSheet(CONFIG.PENDING_TAB);
    sh.hideSheet();
    sh.appendRow(["Key", "Direction", "Tab", "Row", "Title", "DocId", "SlideId", "FormulasJson", "DetectedAt"]);
  }
  return sh;
}

function addPending_(ev) {
  const sh = getPendingSheet_();
  const key = `${ev.direction}::${ev.tab}::${ev.title}`;
  const existing = sh.getLastRow() > 1 ? sh.getRange(2, 1, sh.getLastRow() - 1, 1).getValues().flat() : [];
  if (existing.includes(key)) return false;
  sh.appendRow([key, ev.direction, ev.tab, ev.row, ev.title, ev.docId || "", ev.slideId || "", ev.formulasJson || "[]", new Date().toISOString()]);
  return true;
}

function getPendingRows_() {
  const sh = SpreadsheetApp.getActive().getSheetByName(CONFIG.PENDING_TAB);
  if (!sh || sh.getLastRow() < 2) return [];
  return sh.getRange(2, 1, sh.getLastRow() - 1, 9).getValues().map((r) => ({
    key: r[0], direction: r[1], tab: r[2], row: Number(r[3]), title: r[4],
    docId: r[5], slideId: r[6], formulasJson: r[7], detectedAt: r[8],
  }));
}

function removePending_(key) {
  const sh = getPendingSheet_();
  if (sh.getLastRow() < 2) return;
  const keys = sh.getRange(2, 1, sh.getLastRow() - 1, 1).getValues().flat();
  for (let i = keys.length - 1; i >= 0; i--) {
    if (keys[i] === key) sh.deleteRow(i + 2);
  }
}

function refreshBannerCountAbove_(sheet, startRow) {
  const last = sheet.getLastRow();
  if (last < 2) return;
  const colA = sheet.getRange(1, 1, last, 1).getDisplayValues().flat();
  for (let r = Math.min(startRow - 1, colA.length - 1); r >= 1; r--) {
    if (colA[r].startsWith("▸")) {
      let count = 0;
      for (let j = r + 1; j < colA.length && !colA[j].startsWith("▸"); j++) {
        if (colA[j].trim()) count++;
      }
      const prefix = colA[r].split("·")[0].trim();
      const word = count === 1 ? "topic" : "topics";
      sheet.getRange(r + 1, 1).setValue(`${prefix}   ·   ${count} ${word}`);
      break;
    }
  }
}
