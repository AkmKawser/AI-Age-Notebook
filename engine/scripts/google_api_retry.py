"""Reusable Google CLI wrapper with automatic rate-limit retry, jitter, and polite pacing.

Why this exists:
  Antigravity's built-in gdrive/gdocs/gsheets/gslides plugins share a global GCP project
  quota (`defaultPerMinutePerProject = 12,000 req/min`). During busy minutes, Drive/Docs
  calls can transiently fail with HTTP 403 `RATE_LIMIT_EXCEEDED` / `rateLimitExceeded`.

What this helper does:
  - Enforces a polite minimum gap between consecutive calls (default 1.5s) to avoid bursts.
  - Detects transient rate-limit / quota / 429 / 503 errors automatically.
  - Retries with exponential backoff + small random jitter (15s, 30s, 60s, 60s) until the
    next per-minute quota window resets.
  - Supports explicit `account` selection via `AGY_ACCOUNT`.

Usage:
    from google_api_retry import run_google_cli
    rc, out = run_google_cli('gdrive readonly info FILE_ID', account='kawserreading@gmail.com')
"""
from __future__ import annotations

import os
import random
import subprocess
import time

RATE_LIMIT_MARKERS = (
    "RATE_LIMIT_EXCEEDED",
    "rateLimitExceeded",
    "userRateLimitExceeded",
    "Quota exceeded",
    "Error 429",
    "Error 503",
    "Backend Error",
)

_last_call_ts = 0.0


def is_rate_limited(output: str) -> bool:
    low = output.lower()
    return any(m.lower() in low for m in RATE_LIMIT_MARKERS)


def run_google_cli(
    cmd: str,
    *,
    account: str | None = None,
    timeout: int = 60,
    max_retries: int = 4,
    base_wait: float = 15.0,
    min_gap_s: float = 1.5,
    verbose: bool = False,
) -> tuple[int, str]:
    """Run a bare gdrive/gdocs/gsheets/gslides command with pacing and auto-retry."""
    global _last_call_ts

    env = os.environ.copy()
    if account:
        env["AGY_ACCOUNT"] = account

    backoff_schedule = [base_wait, base_wait * 2, 60.0, 60.0]

    for attempt in range(max_retries + 1):
        # Polite pacing between calls so our scripts never burst
        elapsed = time.monotonic() - _last_call_ts
        if _last_call_ts > 0 and elapsed < min_gap_s:
            time.sleep(min_gap_s - elapsed)

        try:
            res = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                env=env,
            )
            _last_call_ts = time.monotonic()
            combined = (res.stdout or "") + (res.stderr or "")
        except subprocess.TimeoutExpired:
            _last_call_ts = time.monotonic()
            if attempt < max_retries:
                wait = backoff_schedule[min(attempt, len(backoff_schedule) - 1)]
                if verbose:
                    print(f"[retry {attempt+1}/{max_retries}] timeout, waiting {wait:.1f}s...")
                time.sleep(wait)
                continue
            return 124, "TIMEOUT"

        if res.returncode == 0 or not is_rate_limited(combined):
            return res.returncode, combined

        if attempt >= max_retries:
            return res.returncode, combined

        wait = backoff_schedule[min(attempt, len(backoff_schedule) - 1)] + random.uniform(1.0, 5.0)
        if verbose:
            print(f"[retry {attempt+1}/{max_retries}] rate limit hit, waiting {wait:.1f}s...")
        time.sleep(wait)

    return 1, "MAX_RETRIES_EXCEEDED"


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python engine/scripts/google_api_retry.py \"<gdrive|gdocs|gsheets|gslides cmd>\"")
        raise SystemExit(1)
    rc, out = run_google_cli(" ".join(sys.argv[1:]), verbose=True)
    print(out, end="")
    raise SystemExit(rc)
