import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import extract_topic_images

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
IMG_ROOT = SCRATCH / "icon_tile_231"


def run_gdocs(cmd: str, max_retries: int = 5) -> str:
    for attempt in range(1, max_retries + 1):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        out = (res.stdout or "") + "\n" + (res.stderr or "")
        if res.returncode == 0:
            return res.stdout
        low = out.lower()
        if any(tok in low for tok in ("429", "ratelimit", "rate_limit", "quota", "user-rate", "too many requests")):
            wait_s = 65
            print(f"    [Rate limit attempt {attempt}/{max_retries}] sleeping {wait_s}s...", flush=True)
            time.sleep(wait_s)
            continue
        if attempt < max_retries:
            print(f"    [Transient error attempt {attempt}/{max_retries}]: {out.strip()[:200]} -> retrying in 15s", flush=True)
            time.sleep(15)
            continue
        raise RuntimeError(f"Command failed after {max_retries} attempts:\nCMD: {cmd}\nOUT: {out}")
    raise RuntimeError(f"Exhausted retries for: {cmd}")


def dump_live_body(dump_path: Path, doc_id: str, tab_id: str) -> None:
    print(f"Dumping live body of {doc_id} --tab {tab_id}...", flush=True)
    stdout = run_gdocs(f'gdocs readonly dump-body {doc_id} --tab {tab_id}')
    dump_path.write_text(stdout, encoding="utf-8")
    print(f"Live body dumped ({len(stdout):,} chars) -> {dump_path}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topics", nargs="+", required=True, help="Topics to replace, e.g. 2.10 2.9 2.8 2.7")
    ap.add_argument("--doc-id", default=DOC_ID)
    ap.add_argument("--tab", default=TAB_ID)
    ap.add_argument("--sleep", type=float, default=2.5)
    ap.add_argument("--max-index", type=int, default=None, help="Only process images with startIndex <= max-index")
    ap.add_argument("--diagrams", nargs="+", type=int, default=None, help="Only replace specific diagram numbers (1..21), e.g. 5 6 11 19 20 21")
    ap.add_argument("--dump-file", type=str, default=None, help="Use an existing fresh dump JSON instead of re-dumping")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.dump_file:
        dump_path = Path(args.dump_file)
        print(f"Using fresh dump file: {dump_path}", flush=True)
    else:
        dump_path = SCRATCH / f"live_wave_{'_'.join(t.replace('.', '_') for t in args.topics)}.json"
        dump_live_body(dump_path, args.doc_id, args.tab)

    by_topic = extract_topic_images(dump_path)
    jobs = []
    for t in args.topics:
        items = by_topic.get(t, [])
        if len(items) != 21:
            raise RuntimeError(f"Topic {t} has {len(items)} images (expected 21)! Aborting.")
        slug = t.replace(".", "_")
        for d_idx, item in enumerate(items, 1):
            s = item["startIndex"]
            assert s > 85000, f"Safety guard triggered: index {s} is inside 1.1/1.2!"
            png = IMG_ROOT / slug / f"d{d_idx:02d}.png"
            if not png.exists():
                raise FileNotFoundError(f"Missing PNG: {png}")
            if args.max_index is not None and s > args.max_index:
                continue
            if args.diagrams is not None and d_idx not in args.diagrams:
                continue
            jobs.append((s, t, d_idx, png, item["caption"][:60]))

    # Strictly descending by startIndex so lower indices never shift
    jobs.sort(key=lambda x: x[0], reverse=True)
    print(f"Prepared {len(jobs)} image replacements across topics {args.topics} (highest index {jobs[0][0]} -> lowest {jobs[-1][0]}).", flush=True)

    if args.dry_run:
        for s, t, d_idx, png, cap in jobs[:5]:
            print(f"  DRY-RUN: {t} d{d_idx:02d} @ {s} <- {png.name} ({cap})")
        return

    t0 = time.time()
    for i, (s, t, d_idx, png, cap) in enumerate(jobs, 1):
        run_gdocs(f'gdocs mutate delete {args.doc_id} {s} {s + 1} --confirm --tab {args.tab}')
        run_gdocs(f'gdocs mutate insert-image-from-file {args.doc_id} "{png}" --index {s} --tab {args.tab}')
        elapsed = time.time() - t0
        rate = elapsed / i
        eta = rate * (len(jobs) - i)
        print(f"  [{i:3d}/{len(jobs)}] {t} d{d_idx:02d} @ {s} OK  (avg {rate:.1f}s/img, ETA {eta/60:.1f}m)", flush=True)
        time.sleep(args.sleep)

    print(f"WAVE COMPLETE: Replaced {len(jobs)} diagrams in {(time.time() - t0)/60:.1f} min!", flush=True)


if __name__ == "__main__":
    main()
