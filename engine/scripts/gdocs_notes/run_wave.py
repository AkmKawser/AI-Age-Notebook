import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    topics = sys.argv[1:]
    if not topics:
        print("Usage: python run_wave.py 2_2 2_3 2_4", file=sys.stderr)
        sys.exit(1)

    for slug in topics:
        script = HERE / f"topic_{slug}.py"
        print(f"\n>>> LAUNCHING {script.name} <<<", flush=True)
        res = subprocess.run([sys.executable, "-u", str(script)], text=True)
        if res.returncode != 0:
            print(f"WAVE STOPPED ON {script.name} (exit={res.returncode})", file=sys.stderr, flush=True)
            sys.exit(res.returncode)
        print(f">>> FINISHED & VERIFIED {script.name} <<<", flush=True)

    print(f"\nALL TOPICS IN WAVE PASSED: {topics}", flush=True)


if __name__ == "__main__":
    main()
