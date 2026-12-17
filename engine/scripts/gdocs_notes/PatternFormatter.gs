/**
 * PatternFormatter.gs — One-click in-place Google Docs formatter for Rules 49, 56, 83, 86, 87, 88.
 *
 * Eliminates expensive browser re-pastes and image re-uploads when applying formatting/rule updates
 * across existing Google Docs tabs. Paste into Extensions -> Apps Script in any Google Doc.
 */

function onOpen() {
  DocumentApp.getUi()
    .createMenu("Pattern Formatter")
    .addItem("Format active tab (11pt, Landscape 648pt, Blue brackets, Diagram highlight)", "formatActiveTab")
    .addItem("Format ALL tabs in document", "formatAllTabs")
    .addToUi();
}

function formatActiveTab() {
  var doc = DocumentApp.getActiveDocument();
  var tab = doc.getActiveTab();
  if (tab) {
    formatBody_(tab.asDocumentTab().getBody());
  } else {
    formatBody_(doc.getBody());
  }
}

function formatAllTabs() {
  var doc = DocumentApp.getActiveDocument();
  var tabs = doc.getTabs ? doc.getTabs() : null;
  if (!tabs || tabs.length === 0) {
    formatBody_(doc.getBody());
    return;
  }
  function walk_(tabList) {
    for (var i = 0; i < tabList.length; i++) {
      var t = tabList[i];
      formatBody_(t.asDocumentTab().getBody());
      var children = t.getChildTabs ? t.getChildTabs() : [];
      if (children.length > 0) walk_(children);
    }
  }
  walk_(tabs);
}

function formatBody_(body) {
  // Rule 86: US Letter Landscape (792pt x 612pt), 1.0" margins (72pt) => 648pt printable width
  body.setPageWidth(792);
  body.setPageHeight(612);
  body.setMarginTop(72);
  body.setMarginBottom(72);
  body.setMarginLeft(72);
  body.setMarginRight(72);

  var numChildren = body.getNumChildren();
  for (var i = 0; i < numChildren; i++) {
    var el = body.getChild(i);
    var type = el.getType();

    if (type === DocumentApp.ElementType.PARAGRAPH) {
      formatParagraph_(el.asParagraph());
    } else if (type === DocumentApp.ElementType.LIST_ITEM) {
      formatListItem_(el.asListItem());
    } else if (type === DocumentApp.ElementType.TABLE) {
      formatTable_(el.asTable());
    }
  }
}

function formatParagraph_(p) {
  var heading = p.getHeading();
  if (
    heading === DocumentApp.ParagraphHeading.HEADING1 ||
    heading === DocumentApp.ParagraphHeading.HEADING2 ||
    heading === DocumentApp.ParagraphHeading.HEADING3
  ) {
    return;
  }

  // Center and cap inline images (Rule 49)
  for (var c = 0; c < p.getNumChildren(); c++) {
    var child = p.getChild(c);
    if (child.getType() === DocumentApp.ElementType.INLINE_IMAGE) {
      var img = child.asInlineImage();
      p.setAlignment(DocumentApp.HorizontalAlignment.CENTER);
      var w = img.getWidth();
      var h = img.getHeight();
      // 411pt ~= 548px at 96dpi
      if (w > 548) {
        var ratio = 548 / w;
        img.setWidth(548);
        img.setHeight(Math.round(h * ratio));
      }
      return;
    }
  }

  var text = p.getText();
  if (!text || text.trim() === "") return;

  var textObj = p.editAsText();
  var font = textObj.getFontFamily(0);
  // Skip Consolas code blocks, italic captions, and dark-navy Rule 60 banners
  if (font && font.toLowerCase().indexOf("consolas") !== -1) return;
  if (text.indexOf("Diagram ") === 0 && textObj.isItalic(0)) return;
  var bg = p.getAttributes()[DocumentApp.Attribute.BACKGROUND_COLOR];
  if (bg && String(bg).toLowerCase() === "#1f3b8a") return;

  // Rule 87: 11pt Arial body text
  textObj.setFontFamily("Arial");
  textObj.setFontSize(11);

  // Rule 88: Highlight "How to read Diagram N:" walkthroughs
  if (text.indexOf("How to read Diagram") === 0) {
    var attrs = {};
    attrs[DocumentApp.Attribute.BACKGROUND_COLOR] = "#E0F2FE";
    p.setAttributes(attrs);
    textObj.setBackgroundColor(0, text.length - 1, "#E0F2FE");
  }

  // Rule 83: Color inline parenthetical explanations (...) in #1D4ED8 blue
  applyBlueBrackets_(textObj, text);
}

function formatListItem_(li) {
  var text = li.getText();
  if (!text || text.trim() === "") return;
  var textObj = li.editAsText();
  textObj.setFontFamily("Arial");
  textObj.setFontSize(11);
  applyBlueBrackets_(textObj, text);
}

function applyBlueBrackets_(textObj, text) {
  var re = /\([^()]{2,}\)/g;
  var match;
  while ((match = re.exec(text)) !== null) {
    var start = match.index;
    var end = start + match[0].length - 1;
    var f = textObj.getFontFamily(start);
    if (!f || f.toLowerCase().indexOf("consolas") === -1) {
      textObj.setForegroundColor(start, end, "#1D4ED8");
    }
  }
}

function formatTable_(table) {
  var numRows = table.getNumRows();
  if (numRows === 0) return;

  // Center table
  var tAttrs = {};
  tAttrs[DocumentApp.Attribute.HORIZONTAL_ALIGNMENT] = DocumentApp.HorizontalAlignment.CENTER;
  table.setAttributes(tAttrs);

  // Scale column widths to 648pt (Rule 56 / Rule 86 Landscape)
  var numCols = table.getRow(0).getNumCells();
  if (numCols > 0) {
    var totalW = 0;
    var widths = [];
    for (var c = 0; c < numCols; c++) {
      var cw = table.getColumnWidth(c) || (648 / numCols);
      widths.push(cw);
      totalW += cw;
    }
    if (totalW > 0) {
      var scale = 648 / totalW;
      for (var c2 = 0; c2 < numCols; c2++) {
        table.setColumnWidth(c2, Math.round(widths[c2] * scale));
      }
    }
  }

  // Middle vertical alignment on every cell (Rule 56)
  for (var r = 0; r < numRows; r++) {
    var row = table.getRow(r);
    for (var c3 = 0; c3 < row.getNumCells(); c3++) {
      row.getCell(c3).setVerticalAlignment(DocumentApp.VerticalAlignment.CENTER);
    }
  }
}
