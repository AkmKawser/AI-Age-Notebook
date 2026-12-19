"""Organize all 21 Google Docs inside Drive '1. Fundamentals' into per-topic subfolders."""

import json
import subprocess
import time

FUNDAMENTALS_ID = "1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"

FOLDER_MAP = {
    "API": [
        "1Q9fS4UbytNT5wmWJApUvnF0RgcPkZtIfVsx6__D1VH0",  # API Collection
        "1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0",  # API Overview & Communication Patterns
    ],
    "Cloud Computing": [
        "1nKiacEMbbbRpAAnh0jW8QwMXU38HS9MwS6oZK5d70Lg",  # Linux, Containers & Cloud Basics
        "1xZtjqrK4C28xBTjWbtE1_CIUv-4lNS6SEMauJ8ZxL5s",  # Cloud Fundamentals, IaC & FinOps
        "13PQV-njWip1uYwwjbH6AE2UPAigyYnbFge7oEMRnG4M",  # Cloud Computing: Containers & Orchestration
        "17l7Z4ksMfU4KOek_kWub0acIVqGjNK94qtj8zET4tLU",  # Cloud Computing: AWS Core Services & Cloud Architecture
    ],
    "Data & Databases": [
        "1j2BU6EDEr0qXDDlqVps3VkZVvqFjdFKfok9wNslFkDk",  # Data
        "1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI",  # Single-Node Database Fundamentals (SQL & ACID)
        "1nM9ZCyLwKibkDOcLuYvNSVX7J45l2FFSFdBfnGcZXdM",  # Data Serialization, Encoding & Compression
    ],
    "Networking": [
        "1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg",  # Networking
    ],
    "Operating Systems & Concurrency": [
        "1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0",  # Operating Systems & Concurrency Basics
    ],
    "SDLC": [
        "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8",  # SDLC
    ],
    "Security and IAM": [
        "1VXGqTgVZV6illasdMG_l1jk0crKA1AeoCNWSYF60h4E",  # Security and IAM
    ],
    "Software Architecture & Principles": [
        "1Iv3bC7F_fAeaFgfPEOX4ZVgyrtI3-2DNI9uq1A6ZtO8",  # Software Architecture and Modeling
        "1wGZ5hVUlV5qhUde0p8dzkxc1EFZM0KqWG36YCzG0788",  # Software Principles
        "1SxzJSuixNXHRsbFWQfgMoRJ4aaif8BduNH-GCHfAJg4",  # System Requirements & SLA Thinking
        "1_eMbYhKOQv-XKpoRPKChH9UYbxMplma6yAUJ4Tzz3o0",  # Tab 14
    ],
    "Testing": [
        "1UyspjMhlqqOSjb6vV-gC_yOthsm9BXHmL5uqkx444hU",  # Testing & Load Testing for Backend Systems
    ],
    "Frameworks, Frontend & Tech Stack": [
        "19p1xvc54cTzRmdBTxolF1oezTDF4QTKamZoHQjRxG0Y",  # Science of Backend Language Frameworks
        "1sPeRsoNnr1bgwZJoFd5amaG9xxtD6uGcMpfXmQtXEuE",  # Frontend & Design System Fundamentals
        "1324TP0Ddn97tmI4bvRkkXQOVGVI_pyx5VhkEG6lpgR0",  # Technology Stack Selection
    ],
}


def run_gdrive(args: str) -> str:
    res = subprocess.run(f"gdrive {args}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"gdrive failed: {res.stderr or res.stdout}")
    return res.stdout.strip()


def main():
    existing = json.loads(run_gdrive(f"readonly ls {FUNDAMENTALS_ID} --max 100 --json"))
    existing_folders = {item["name"]: item["id"] for item in existing if item.get("mime_type") == "application/vnd.google-apps.folder" or item.get("type") == "folder"}
    existing_ids = {item["id"] for item in existing}

    for folder_name, doc_ids in FOLDER_MAP.items():
        if folder_name in existing_folders:
            fid = existing_folders[folder_name]
            print(f"[Folder] Reusing '{folder_name}' ({fid})", flush=True)
        else:
            out = json.loads(run_gdrive(f'mutate mkdir "{folder_name}" --parent {FUNDAMENTALS_ID} --json'))
            fid = out["id"]
            print(f"[Folder] Created '{folder_name}' ({fid})", flush=True)
            time.sleep(0.5)

        for did in doc_ids:
            if did in existing_ids:
                run_gdrive(f"mutate mv {did} {fid}")
                print(f"  -> Moved {did} into '{folder_name}'", flush=True)
                time.sleep(0.5)
            else:
                print(f"  -> {did} already moved out of root; skipping.", flush=True)

    after = json.loads(run_gdrive(f"readonly ls {FUNDAMENTALS_ID} --max 100 --json"))
    print(f"\n[Verify] 1. Fundamentals root now has {len(after)} item(s):", [i["name"] for i in after], flush=True)


if __name__ == "__main__":
    main()
