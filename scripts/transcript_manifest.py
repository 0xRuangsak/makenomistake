#!/usr/bin/env python3
"""Write a SHA-256 manifest of the harness transcripts behind the released raw extracts.

    python scripts/transcript_manifest.py [--transcripts DIR]

The transcripts themselves (about 2.2 GB) are not released: besides the subject responses,
they contain account metadata (organisation identifiers, the account's skill and tool
listings, session links). The manifest lets anyone who later obtains the archive, or a
redacted copy of the subject turns, check that it is the one the extracts were built from.

Output: results/raw/transcript_manifest.csv (run_id, file, bytes, sha256), covering every
file in every workflow run directory referenced by results/raw/{pilot,pilot2,m1,m2}.jsonl,
including attempts that were refused by usage limits.
"""
import csv
import hashlib
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT = "~/.claude/projects/-home-user-makenomistake/00bb6bb9-e129-544f-bab0-c8a588233d52/subagents/workflows"


def main():
    args = sys.argv[1:]
    base = args[args.index("--transcripts") + 1] if "--transcripts" in args else \
        os.environ.get("MNM_TRANSCRIPTS", DEFAULT)
    base = pathlib.Path(os.path.expanduser(base))
    runs = set()
    for plan in ("pilot", "pilot2", "m1", "m2"):
        for line in (ROOT / "results" / "raw" / f"{plan}.jsonl").open():
            r = json.loads(line)
            runs.update(a["run_id"] for a in r.get("attempts") or [] if a.get("run_id"))
            if r.get("batch_id"):
                runs.add(r["batch_id"])
    rows, total = [], 0
    for run in sorted(runs):
        for f in sorted((base / run).iterdir()):
            if not f.is_file():
                continue
            h = hashlib.sha256()
            with f.open("rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            size = f.stat().st_size
            total += size
            rows.append({"run_id": run, "file": f.name, "bytes": size, "sha256": h.hexdigest()})
    out = ROOT / "results" / "raw" / "transcript_manifest.csv"
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["run_id", "file", "bytes", "sha256"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(runs)} runs, {len(rows)} files, {total / 1e9:.2f} GB -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
