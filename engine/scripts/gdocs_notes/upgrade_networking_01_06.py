"""Retroactive Rule 56, 82, 83, and HTML Hygiene upgrade for Networking 0.1-0.6 HTML notes.

Per Rule 84 (Automatic Retroactive Propagation), updates all six generated
Networking HTML notes in scratch/ so they:
  1. Convert any raw Markdown backticks (`...`) and bold (**...**) in prose to
     <code>...</code> and <b>...</b>.
  2. Apply Rule 82 (Anatomy-Before-Action) to DNS resolution in 0.1 Stage 2.
  3. Re-wrap with html_note_base.wrap_note_html(..., blue_brackets=True) for
     Rule 56 (698pt centered, middle-aligned tables) and Rule 83 (#1D4ED8 blue
     parenthetical explanations).
"""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent.parent.parent
SCRATCH = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
)
sys.path.insert(0, str(Path(__file__).resolve().parent))

from html_note_base import wrap_note_html

TARGET_FILES = [
    "networking_22step_note.html",
    "tcp_udp_sockets_22step_note.html",
    "tls_https_22step_note.html",
    "proxies_routing_22step_note.html",
    "net_perf_http3_22step_note.html",
    "realtime_streaming_22step_note.html",
]

OLD_DNS_STAGE2 = (
    '<p><span class="step-lbl">Stage 2 — How DNS Resolves Names Globally:</span> '
    "A single DNS server cannot store every domain on Earth. Instead, DNS uses a four-layer tree: "
    "your <b>Recursive Resolver</b> (usually your ISP or <code>8.8.8.8</code>) checks its cache first; "
    "if missing, it asks a <b>Root (.)</b> server, then a <b>TLD (.com)</b> server, and finally your "
    "domain's <b>Authoritative</b> nameserver, caching the answer for its <b>TTL</b> "
    "(Time to Live, the seconds a cached answer stays valid) [1].</p>"
)

NEW_DNS_STAGE2 = (
    '<p><span class="step-lbl">Stage 2 — How DNS Resolves Names Globally:</span> '
    "A single DNS server cannot store every domain name on Earth, so DNS splits the lookup across four specialized layers [1]. "
    "First, inside your internet provider or a public DNS service like <code>8.8.8.8</code> runs a helper server called a <b>Recursive Resolver</b> "
    "(a middleman computer whose job is to hunt down IP addresses on your behalf). "
    "Inside that helper sits a fast temporary memory notebook called a <b>cache</b> "
    "(a short-term lookup table holding domain-to-IP answers that other users asked for recently) so it does not have to query global servers from scratch every time. "
    "When your browser asks for <code>api.myapp.com</code>, the Recursive Resolver looks inside its own temporary notebook first. "
    "If the answer is missing, it walks a three-step directory tree one hop at a time: first it asks a <b>Root server</b> "
    "(a top-level directory that knows where every domain ending like <code>.com</code> or <code>.org</code> lives), "
    "which points it to a <b>TLD server</b> (Top-Level Domain server, the registry holding addresses for all <code>.com</code> domains), "
    "which finally points it to your domain's <b>Authoritative nameserver</b> (the official server owned by your company that holds the real IP address for <code>api.myapp.com</code>). "
    "Before replying to your browser, the Recursive Resolver writes that IP into its temporary notebook for a set countdown called a <b>TTL</b> "
    "(Time to Live, the number of seconds a cached answer stays valid before expiring) [1].</p>"
)


def _clean_markdown_in_prose(body_html: str) -> str:
    """Convert raw Markdown `code` and **bold** in prose, skipping code boxes & tags."""
    protected: list[str] = []

    def _stash(m: re.Match) -> str:
        protected.append(m.group(0))
        return f"@@MDPROT_{len(protected) - 1}@@"

    masked = re.sub(
        r'<div class="code-box">.*?</div>|<code>.*?</code>|</?[a-zA-Z][a-zA-Z0-9-]*(?:\s+[^>]*)?/?>',
        _stash,
        body_html,
        flags=re.DOTALL | re.I,
    )
    masked = re.sub(r"\*\*([^*\n]+?)\*\*", r"<b>\1</b>", masked)
    masked = re.sub(r"`([^`]+?)`", lambda m: f"<code>{m.group(1).strip()}</code>", masked, flags=re.DOTALL)
    for idx, val in enumerate(protected):
        masked = masked.replace(f"@@MDPROT_{idx}@@", val)
    return masked


def upgrade_file(path: Path) -> None:
    src = path.read_text(encoding="utf-8")
    m = re.search(r"<body[^>]*>(.*)</body>", src, flags=re.DOTALL | re.I)
    body = m.group(1).strip() if m else src
    if path.name == "networking_22step_note.html" and OLD_DNS_STAGE2 in body:
        body = body.replace(OLD_DNS_STAGE2, NEW_DNS_STAGE2)
    body = _clean_markdown_in_prose(body)
    # Remove any pre-existing <span class="brk"> so wrap_note_html applies cleanly once
    body = re.sub(r'<span class="brk">(.*?)</span>', r"\1", body, flags=re.DOTALL)
    upgraded = wrap_note_html(body, blue_brackets=True)
    path.write_text(upgraded, encoding="utf-8")
    print(f"Upgraded {path.name}")


def main() -> None:
    for fname in TARGET_FILES:
        p = SCRATCH / fname
        if p.exists():
            upgrade_file(p)
        else:
            print(f"MISSING: {p}")


if __name__ == "__main__":
    main()
