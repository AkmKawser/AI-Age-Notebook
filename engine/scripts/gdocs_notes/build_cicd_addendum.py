"""Build the append-only 'Addendum A. CI/CD Tools Compared (Tool-Neutral)' for note 0.2.
Phase A: python build_cicd_addendum.py A <endIndexOfDoc>   -> SM_A.json (text, styles, tables, images)
Phase B: python build_cicd_addendum.py B <readfile>        -> SM_B.json (fill and style table cells)
"""
import json, re, sys
SP = "C:/Users/USER/AppData/Local/Temp/claude/s/047093116169/scratchpad"
RAW = "https://raw.githubusercontent.com/AkmKawser/System-Design/main/engine/scripts/cache/alex_xu_diagrams/"
TAB = "t.0"
def rgb(r, g, b): return {"color": {"rgbColor": {"red": r, "green": g, "blue": b}}}
BODY = rgb(.1176, .1608, .2314); NAVY = rgb(.1216, .2314, .5412); INDIGO = rgb(.1882, .1804, .5098)
BLUE = rgb(.1137, .3059, .8471); YEL = rgb(1, .9608, .6157); WHITE = rgb(1, 1, 1)
SL = {"color": rgb(.2784, .3294, .4118), "dashStyle": "SOLID", "padding": {"magnitude": 6, "unit": "PT"}, "width": {"magnitude": 4.5, "unit": "PT"}}
TEAL = {"color": rgb(.051, .5804, .5333), "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 3, "unit": "PT"}}
HDR = rgb(.2784, .3294, .4118); ZEB = rgb(.9490, .9608, .9804); BRD = rgb(.7961, .8353, .8824)

CODE = {
"gha": "on: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - run: npm ci\n      - run: npm test",
"gl": "test:\n  image: node:20\n  script:\n    - npm ci\n    - npm test",
"jk": "pipeline {\n  agent any\n  stages {\n    stage('Test') {\n      steps { sh 'npm ci && npm test' }\n    }\n  }\n}",
}
T1 = (["Tool", "Where it runs", "Pipeline defined in", "Best for", "Main trade-off"], [100, 118, 120, 150, 160], [
 ["GitHub Actions", "GitHub-hosted or your own runners", ".github/workflows/*.yml", "Code already on GitHub", "Tied to GitHub; build minutes are billed"],
 ["GitLab CI/CD", "GitLab cloud or your own GitLab server", ".gitlab-ci.yml", "Teams on GitLab; registry and scans built in", "Best value only inside GitLab"],
 ["Jenkins", "Your own server", "Jenkinsfile (Groovy) or the web UI", "Full control, very large plugin choice", "You patch, scale and secure it yourself"],
 ["CircleCI, Buildkite", "Hosted service; Buildkite runs jobs on your own agents", "config.yml or pipeline.yml", "Speed focus, CI separate from the code host", "One more vendor and bill"],
 ["Azure DevOps Pipelines", "Microsoft cloud or your own agents", "azure-pipelines.yml", "Microsoft and Azure teams", "Strongest inside the Microsoft world"],
 ["AWS CodePipeline and CodeBuild, Google Cloud Build", "Inside that cloud", "Console settings or YAML", "Apps that deploy to that cloud", "Cloud lock-in"],
 ["Argo CD, Flux", "Inside a Kubernetes cluster", "A Git repository of manifests", "The CD half for Kubernetes (GitOps)", "Deploys only; does not build or test"],
 ["Netlify, Render", "Built into the host", "Git connection plus settings", "Simple sites and apps", "Limited customisation"],
])
T2 = (["Situation", "Pick", "Why"], [210, 150, 288], [
 ["Code on GitHub, small or medium team", "GitHub Actions", "No extra server; secrets and pull request checks are built in"],
 ["Code on GitLab", "GitLab CI/CD", "Pipelines, registry and security scans in one place"],
 ["Strict rules: own servers, closed network, special hardware", "Jenkins or self-hosted runners", "Full control, but your team patches and scales it"],
 ["Deploying to Kubernetes", "Add Argo CD or Flux after any CI tool", "Git becomes the source of truth for what runs ⟦GitOps: the Git repository describes the live system and a tool keeps the cluster equal to it⟧"],
 ["Everything lives in one cloud", "That cloud's own tool", "Native sign-in and less glue code, at the cost of lock-in"],
 ["Static site or simple app on a managed host", "The host's built-in deploy", "No pipeline to maintain"],
])
BLOCKS = [
 ("h2", "Addendum A. CI/CD Tools Compared (Tool-Neutral)"),
 ("p", "Sections 1 to 22 above use GitHub Actions for most examples because it is easy to start with. This addendum shows that «CI/CD is a practice, not a product»: many tools can run it. That is, you can move the same pipeline from one tool to another without changing the idea behind it."),
 ("p", "This addendum was added later so the note does not read as GitHub-only. Nothing above it was changed."),
 ("h3", "A.1 The idea does not depend on the tool"),
 ("p", "Every CI/CD tool does three things: it hears about a code change, it runs your build and tests on a clean machine, and it ships the result if everything passes. Hearing about the change uses a «webhook» ⟦a message the Git host sends to the CI/CD tool when code is pushed⟧. By this I mean, the tool is only the engine in the middle of Diagram A1."),
 ("img", "cd02_n1.png", 411, 161),
 ("h3", "A.2 The main tools at a glance"),
 ("p", "The table lists the common choices. «Where it runs» matters most for cost and control, and «how the pipeline is defined» matters most when you migrate. That is, a pipeline kept as a file in Git (YAML or a Jenkinsfile) can be reviewed and versioned like any other code."),
 ("tbl", T1),
 ("h3", "A.3 The same job in three tools"),
 ("p", "Each snippet does one job: install the packages and run the tests of a Node.js project. A deploy stage is added the same way in all three. That is, once you know one tool, the others are mostly a change of syntax."),
 ("lab", "GitHub Actions (file .github/workflows/ci.yml)"), ("code", "gha"),
 ("lab", "GitLab CI/CD (file .gitlab-ci.yml)"), ("code", "gl"),
 ("lab", "Jenkins (file Jenkinsfile)"), ("code", "jk"),
 ("h3", "A.4 How to choose"),
 ("p", "Start from where your code lives, then check cost, control and team skills. The simplest rule is to «choose the engine that sits next to your code», because it needs the least setup for webhooks, sign-in and permissions. That is, a team on GitLab gains little by adding Jenkins."),
 ("img", "cd02_n2.png", 411, 205),
 ("tbl", T2),
 ("h3", "A.5 Mistakes to avoid"),
 ("p", "«Writing the real steps only in one vendor's syntax.» Keep the real work in scripts (npm scripts or a Makefile) and let the YAML only call them. That is, switching tools later means rewriting a few lines, not the whole build."),
 ("p", "«Treating CI and CD as one tool.» Building and testing (CI) and releasing to servers (CD) can use different tools, for example GitHub Actions for CI and Argo CD for CD. By this I mean, you can replace one half without touching the other."),
 ("h3", "A.6 Check yourself"),
 ("p", "Question: your company moves from GitHub to GitLab. What changes in the pipeline and what stays? Answer: «only the file name and the syntax change»; the stages (test, build, scan, deploy), the scripts and the quality gates stay the same."),
 ("h3", "A.7 References"),
 ("ref", "[4] GitHub, GitHub Actions documentation ", "(docs.github.com/actions)", " — workflow syntax and runners."),
 ("ref", "[5] GitLab, GitLab CI/CD documentation ", "(docs.gitlab.com/ci)", " — pipeline configuration."),
 ("ref", "[6] Jenkins project, Jenkins documentation ", "(jenkins.io/doc)", " — Pipeline and the Jenkinsfile."),
 ("ref", "[7] Argo Project, Argo CD documentation ", "(argo-cd.readthedocs.io)", " — GitOps continuous delivery for Kubernetes."),
]

def parse(s):
    """strip «» (highlight) and ⟦⟧ (blue definition); return clean text and ranges"""
    out, hl, df, i = "", [], [], 0
    hs = ds = None
    for ch in s:
        if ch == "«": hs = len(out)
        elif ch == "»": hl.append((hs, len(out)))
        elif ch == "⟦": ds = len(out); out += "["
        elif ch == "⟧": out += "]"; df.append((ds, len(out)))
        else: out += ch
    return out, hl, df

def phaseA(P):
    text, ops, repl = "", [], []
    def add(t): nonlocal text; s = P + len(text); text += t; return s, P + len(text)
    for b in BLOCKS:
        k = b[0]
        if k in ("h2", "h3"):
            s, e = add(b[1] + "\n")
            if k == "h2":
                ops.append(("para", s, e, {"namedStyleType": "HEADING_2", "borderLeft": SL, "shading": {"backgroundColor": ZEB}, "spaceAbove": {"magnitude": 18, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}, "alignment": "START"}))
                ops.append(("txt", s, e - 1, {"bold": True, "fontSize": {"magnitude": 14, "unit": "PT"}, "foregroundColor": NAVY}))
            else:
                ops.append(("para", s, e, {"namedStyleType": "HEADING_3", "spaceAbove": {"magnitude": 12, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}, "alignment": "START"}))
                ops.append(("txt", s, e - 1, {"bold": True, "fontSize": {"magnitude": 12, "unit": "PT"}, "foregroundColor": INDIGO}))
        elif k in ("p", "lab"):
            clean, hl, df = parse(b[1]); s, e = add(clean + "\n")
            ops.append(("para", s, e, {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 122, "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}, "alignment": "START"}))
            ops.append(("txt", s, e - 1, {"bold": k == "lab", "italic": False, "fontSize": {"magnitude": 11 if k == "p" else 10, "unit": "PT"}, "foregroundColor": BODY if k == "p" else INDIGO, "backgroundColor": {}}))
            for a, z in hl: ops.append(("txt", s + a, s + z, {"backgroundColor": YEL}))
            for a, z in df: ops.append(("txt", s + a, s + z, {"foregroundColor": BLUE}))
        elif k == "code":
            body = CODE[b[1]].replace("\n", "\x0b"); s, e = add(body + "\n")
            ops.append(("para", s, e, {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 100, "shading": {"backgroundColor": rgb(.949, .9608, .9686)}, "borderLeft": TEAL, "spaceBelow": {"magnitude": 8, "unit": "PT"}, "alignment": "START"}))
            ops.append(("txt", s, e - 1, {"bold": False, "fontSize": {"magnitude": 9, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Consolas"}, "foregroundColor": BODY}))
        elif k == "ref":
            s, e = add(b[1] + b[2] + b[3] + "\n")
            ops.append(("para", s, e, {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 122, "spaceBelow": {"magnitude": 6, "unit": "PT"}, "alignment": "START"}))
            ops.append(("txt", s, e - 1, {"bold": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": BODY}))
            u = s + len(b[1]); ops.append(("txt", u, u + len(b[2]), {"foregroundColor": BLUE}))
        elif k in ("img", "tbl"):
            ph = "[[%s%d]]" % (k, len(repl)); s, e = add(ph + "\n")
            ops.append(("para", s, e, {"namedStyleType": "NORMAL_TEXT", "alignment": "CENTER" if k == "img" else "START", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 3, "unit": "PT"}}))
            repl.append((k, s, s + len(ph), b))
    R = [{"insertText": {"text": text, "location": {"index": P, "tabId": TAB}}}]
    for o in ops:
        rg = {"startIndex": o[1], "endIndex": o[2], "tabId": TAB}
        if o[0] == "para": R.append({"updateParagraphStyle": {"range": rg, "paragraphStyle": o[3], "fields": ",".join(o[3].keys())}})
        else:
            st = {k: v for k, v in o[3].items() if v != {}}
            f = ",".join(o[3].keys())
            R.append({"updateTextStyle": {"range": rg, "textStyle": st, "fields": f}})
    for kind, s, e, b in reversed(repl):
        R.append({"deleteContentRange": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB}}})
        if kind == "img": R.append({"insertInlineImage": {"uri": RAW + b[1], "objectSize": {"width": {"magnitude": b[2], "unit": "PT"}, "height": {"magnitude": b[3], "unit": "PT"}}, "location": {"index": s, "tabId": TAB}}})
        else: R.append({"insertTable": {"rows": len(b[1][2]) + 1, "columns": len(b[1][1]), "location": {"index": s, "tabId": TAB}}})
    return R

def cellstyle(r, hdr, col0, s, widths):
    bd = {"color": {"color": BRD["color"] if False else rgb(.7961, .8353, .8824)}, "width": {"magnitude": .5, "unit": "PT"}, "dashStyle": "SOLID"}
    bg = HDR if hdr else (rgb(1, 1, 1) if r % 2 == 1 else ZEB)
    return {"updateTableCellStyle": {"tableStartLocation": {"index": s, "tabId": TAB}, "tableCellStyle": {"backgroundColor": bg, "borderTop": bd, "borderBottom": bd, "borderLeft": bd, "borderRight": bd, "paddingTop": {"magnitude": 5, "unit": "PT"}, "paddingBottom": {"magnitude": 5, "unit": "PT"}, "paddingLeft": {"magnitude": 8, "unit": "PT"}, "paddingRight": {"magnitude": 8, "unit": "PT"}, "contentAlignment": "MIDDLE"}, "fields": "backgroundColor,borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight,contentAlignment"}}

def phaseB(readfile, first_new_index):
    d = json.load(open(readfile, encoding="utf-8"))["content"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]
    tables = [el for el in body if "table" in el and el["startIndex"] >= first_new_index]
    specs = [b[1] for b in BLOCKS if b[0] == "tbl"]
    assert len(tables) == len(specs), (len(tables), len(specs))
    pre, ins, sty, shift = [], [], [], 0
    cells = []
    for el, (hdrs, widths, rows) in zip(tables, specs):
        s = el["startIndex"]
        pre.append({"updateTableColumnProperties": {"tableStartLocation": {"index": s, "tabId": TAB}, "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 0, "unit": "PT"}}, "fields": "widthType,width"}}) if False else None
        for ci, w in enumerate(widths):
            pre.append({"updateTableColumnProperties": {"tableStartLocation": {"index": s, "tabId": TAB}, "columnIndices": [ci], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w, "unit": "PT"}}, "fields": "widthType,width"}})
        allrows = [hdrs] + rows
        for ri, row in enumerate(el["table"]["tableRows"]):
            pre.append(None) if False else None
            for ci, cell in enumerate(row["tableCells"]):
                cells.append((cell["content"][0]["startIndex"], allrows[ri][ci], ri, ci))
        for r in range(len(allrows)): pre.append(cellstyle(r, r == 0, False, s, widths)["updateTableCellStyle"] and {"updateTableCellStyle": {**cellstyle(r, r == 0, False, s, widths)["updateTableCellStyle"], "tableRange": {"tableCellLocation": {"tableStartLocation": {"index": s, "tabId": TAB}, "rowIndex": r, "columnIndex": 0}, "rowSpan": 1, "columnSpan": len(widths)}}})
    for p in pre:
        if p and "updateTableCellStyle" in p: p["updateTableCellStyle"].pop("tableStartLocation", None)
    for idx, t, ri, ci in sorted(cells, reverse=True):
        clean, hl, df = parse(t)
        ins.append({"insertText": {"text": clean, "location": {"index": idx, "tabId": TAB}}})
    for idx, t, ri, ci in sorted(cells):
        clean, hl, df = parse(t); s = idx + shift; e = s + len(clean)
        stl = {"bold": ri == 0 or ci == 0, "fontSize": {"magnitude": 9.5, "unit": "PT"}, "foregroundColor": WHITE if ri == 0 else (INDIGO if ci == 0 else BODY)}
        sty.append({"updateTextStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB}, "textStyle": stl, "fields": "bold,fontSize,foregroundColor"}})
        sty.append({"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB}, "paragraphStyle": {"alignment": "START", "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 0, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}})
        for a, z in df: sty.append({"updateTextStyle": {"range": {"startIndex": s + a, "endIndex": s + z, "tabId": TAB}, "textStyle": {"foregroundColor": BLUE}, "fields": "foregroundColor"}})
        shift += len(clean)
    return [p for p in pre if p] + ins + sty

if __name__ == "__main__":
    if sys.argv[1] == "A":
        R = phaseA(int(sys.argv[2])); open(SP + "/SM_A.json", "w", encoding="utf-8").write(json.dumps(R, ensure_ascii=False, separators=(",", ":")))
    else:
        R = phaseB(sys.argv[2], int(sys.argv[3])); open(SP + "/SM_B.json", "w", encoding="utf-8").write(json.dumps(R, ensure_ascii=False, separators=(",", ":")))
    print(len(R), "requests")
