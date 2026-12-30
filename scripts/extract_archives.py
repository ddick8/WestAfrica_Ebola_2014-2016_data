#!/usr/bin/env python3
"""Extract the members this repository uses from the two archived tarballs.

Both tarballs are kept as downloaded under raw/<source_id>/; this script copies
selected members out of them, byte-exact, into raw/<source_id>/extract/ and logs
each one in raw/EXTRACT_MANIFEST.csv (archive, member path, bytes, sha256), so
every extracted file can be traced to an archive whose own checksum is in
raw/MANIFEST.csv.

  rivers_github_ebola                  West Africa data files only: the top-level
                                       CSVs, README.md and LICENSE, and the CSVs
                                       under who_data/, liberia_data/, sl_data/,
                                       guinea_data/ and data_products/ (plus the
                                       one consolidated .xlsx there). Not taken:
                                       drcongo_data/ (a different outbreak),
                                       map_data/ shapefiles, the scanned PDFs, and
                                       web-app code. They stay in the tarball.
  fang2016_sierraleone_via_outbreaks   the .RData holding ebola_sierraleone_2014,
                                       its roxygen source and the package
                                       DESCRIPTION.

Usage:
    python -I scripts/extract_archives.py --root .
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
import tarfile
from pathlib import Path, PurePosixPath

RIVERS_KEEP = re.compile(
    r"^(?:[^/]+\.csv|README\.md|LICENSE"
    r"|who_data/[^/]+\.csv"
    r"|liberia_data/.+\.csv"
    r"|sl_data/.+\.csv"
    r"|guinea_data/[^/]+\.csv"
    r"|data_products/[^/]+\.(?:csv|xlsx))$"
)
OUTBREAKS_KEEP = re.compile(
    r"^(?:data/ebola_sierraleone_2014\.RData|R/ebola_sierraleone_2014\.R|DESCRIPTION)$"
)

ARCHIVES = {
    "rivers_github_ebola": (
        "cmrivers-ebola-ddcbf44475a84b324ad8ca0c075784d070e70d37.tar.gz", RIVERS_KEEP),
    "fang2016_sierraleone_via_outbreaks": ("outbreaks_1.9.0.tar.gz", OUTBREAKS_KEEP),
}


def safe_relpath(name: str) -> PurePosixPath | None:
    """Member path minus the archive's single top folder; None if unsafe."""
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or len(p.parts) < 2:
        return None
    return PurePosixPath(*p.parts[1:])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", required=True, type=Path, help="repository root")
    args = ap.parse_args()
    raw = args.root / "raw"
    rows = []
    for source_id, (tarname, keep) in ARCHIVES.items():
        tar_path = raw / source_id / tarname
        out_root = raw / source_id / "extract"
        n_kept = 0
        with tarfile.open(tar_path, "r:gz") as tf:
            for m in tf.getmembers():
                if not m.isfile():
                    continue
                rel = safe_relpath(m.name)
                if rel is None or not keep.match(rel.as_posix()):
                    continue
                data = tf.extractfile(m).read()
                dest = out_root / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                rows.append({
                    "source_id": source_id, "archive": tarname,
                    "member": rel.as_posix(),
                    "path": dest.relative_to(args.root).as_posix(),
                    "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                })
                n_kept += 1
        print(f"{source_id}: {n_kept} members -> {out_root.relative_to(args.root).as_posix()}")
    rows.sort(key=lambda r: (r["source_id"], r["member"]))
    with (raw / "EXTRACT_MANIFEST.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
