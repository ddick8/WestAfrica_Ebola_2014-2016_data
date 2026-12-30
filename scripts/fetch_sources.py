#!/usr/bin/env python3
"""Download every upstream source into raw/<source_id>/, byte-exact, and record it.

Each file is written exactly as received (no decoding, no newline changes) and
logged in raw/MANIFEST.csv with its URL, the URL it resolved to, the UTC time of
retrieval, its size, sha256 and md5, and the checksum the publisher states for it
where one is published (figshare, Dryad and WHO IRIS publish md5).

A file that is already present is not downloaded again unless --force is given,
so the archive is append-only by default: a re-run on a later date verifies what
is held rather than silently replacing it. With --verify the script downloads
nothing and only re-checks held files against the manifest.

The SOURCES table below is the single list of what this repository holds. Its
citation, licence and coverage notes live in SOURCES.md, keyed by source_id.

Usage:
    python -I scripts/fetch_sources.py --root .            # fetch what is missing
    python -I scripts/fetch_sources.py --root . --verify   # check held files
    python -I scripts/fetch_sources.py --root . --only garske2017_linelist
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import sys
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "westafrica-ebola-data-fetch/1.0 (+python-urllib)"

# source_id -> list of (url, filename, publisher_md5 or None)
SOURCES: dict[str, list[tuple[str, str, str | None]]] = {
    # WHO, final regular situation report of the epidemic (IRIS handle 10665/208883).
    "who_sitrep_2016-06-10": [
        ("https://iris.who.int/server/api/core/bitstreams/"
         "215feb7c-6e72-42fe-85e3-4c3dc6249472/content",
         "ebolasitrep_10Jun2016_eng.pdf", "6049029bfd3af88f2c47dac7a81562a0"),
    ],
    # WHO situation-report national cumulative series, as compiled on HDX.
    "hdx_who_sitrep_national": [
        ("https://data.humdata.org/dataset/0d089fa0-3567-4b01-9c03-39d340ff34e3/"
         "resource/c59b5722-ca4b-41ca-a446-472d6d824d01/download/ebola_data_db_format.csv",
         "ebola_data_db_format.csv", None),
        ("https://data.humdata.org/dataset/0d089fa0-3567-4b01-9c03-39d340ff34e3/"
         "resource/a8b51b81-1fa7-499d-a9f2-3d0bce06b5b5/download/ebola_data_db_format.xlsx",
         "ebola_data_db_format.xlsx", None),
        ("https://data.humdata.org/dataset/0d089fa0-3567-4b01-9c03-39d340ff34e3/"
         "resource/76defd41-cca7-4dda-8363-2d2d51d6e877/download/"
         "ebola-cases-and-deaths-who-gar-sitrep.xls",
         "ebola-cases-and-deaths-who-gar-sitrep.xls", None),
    ],
    # OCHA ROWCA sub-national cumulative time series (HDX rowca-ebola-cases).
    "hdx_ocha_rowca_subnational": [
        ("https://data.humdata.org/dataset/f326cf9d-8e37-437d-9b85-5ea3d36e3d39/"
         "resource/9b68ab69-e0b3-4ff5-b2d8-90bf446acd52/download/data-ebola-public.xlsx",
         "data-ebola-public.xlsx", None),
    ],
    # Garske et al. 2017, Phil Trans R Soc B, ESM 1 (line list) and ESM 2 (dictionary).
    "garske2017_linelist": [
        ("https://ndownloader.figshare.com/files/7676596",
         "rstb20160308_si_001.csv", "9298fd6c0753f554dcd616c41aa2540f"),
        ("https://ndownloader.figshare.com/files/7676605",
         "rstb20160308_si_002.xlsx", "298b2d081ef11a2f998aeacbf1015530"),
    ],
    # Fang et al. 2016 PNAS Sierra Leone line list, as shipped in the CRAN
    # release of the R package 'outbreaks' (object ebola_sierraleone_2014).
    # 1.9.0 is CRAN's current release; once superseded it moves to
    # https://cran.r-project.org/src/contrib/Archive/outbreaks/outbreaks_1.9.0.tar.gz
    "fang2016_sierraleone_via_outbreaks": [
        ("https://cran.r-project.org/src/contrib/outbreaks_1.9.0.tar.gz",
         "outbreaks_1.9.0.tar.gz", None),
    ],
    # Caitlin Rivers' hand-digitised MoH / WHO series, pinned to the final commit.
    "rivers_github_ebola": [
        ("https://codeload.github.com/cmrivers/ebola/tar.gz/"
         "ddcbf44475a84b324ad8ca0c075784d070e70d37",
         "cmrivers-ebola-ddcbf44475a84b324ad8ca0c075784d070e70d37.tar.gz", None),
    ],
}

MANIFEST_FIELDS = ["source_id", "file", "url", "final_url", "retrieved_utc",
                   "bytes", "sha256", "md5", "publisher_md5", "publisher_md5_match"]


def digests(path: Path) -> tuple[int, str, str]:
    sha, md5, n = hashlib.sha256(), hashlib.md5(), 0
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            sha.update(chunk)
            md5.update(chunk)
            n += len(chunk)
    return n, sha.hexdigest(), md5.hexdigest()


def download(url: str, dest: Path) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=300) as resp, tmp.open("wb") as out:
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status} for {url}")
        ctype = resp.headers.get("Content-Type", "")
        final = resp.geturl()
        while chunk := resp.read(1 << 20):
            out.write(chunk)
    # A data file served as an HTML page means a landing page or an error, not data.
    if "text/html" in ctype and not dest.name.endswith((".html", ".htm")):
        tmp.unlink()
        raise RuntimeError(f"{url} served HTML ({ctype}), not the file")
    tmp.replace(dest)
    return final


def read_manifest(path: Path) -> dict[tuple[str, str], dict]:
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as fh:
        return {(r["source_id"], r["file"]): r for r in csv.DictReader(fh)}


def strip_query(url: str) -> str:
    """Drop the query string: figshare and HDX redirect to presigned S3 URLs whose
    query carries short-lived credentials, which must not be published."""
    parts = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def write_manifest(path: Path, rows: dict[tuple[str, str], dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=MANIFEST_FIELDS, lineterminator="\n")
        w.writeheader()
        for key in sorted(rows):
            w.writerow({**rows[key], "final_url": strip_query(rows[key]["final_url"])})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", required=True, type=Path, help="repository root")
    ap.add_argument("--only", nargs="+", choices=sorted(SOURCES), help="limit to these sources")
    ap.add_argument("--force", action="store_true", help="re-download files already held")
    ap.add_argument("--verify", action="store_true", help="download nothing; check held files")
    args = ap.parse_args()
    if args.force and args.verify:
        ap.error("--force and --verify are mutually exclusive")

    raw = args.root / "raw"
    manifest_path = raw / "MANIFEST.csv"
    manifest = read_manifest(manifest_path)
    problems = 0

    for source_id in args.only or sorted(SOURCES):
        for url, fname, pub_md5 in SOURCES[source_id]:
            dest = raw / source_id / fname
            key = (source_id, fname)
            if args.verify:
                if not dest.exists():
                    print(f"MISSING  {source_id}/{fname}")
                    problems += 1
                    continue
                n, sha, _ = digests(dest)
                held = manifest.get(key, {})
                ok = held.get("sha256") == sha and str(held.get("bytes")) == str(n)
                print(f"{'OK      ' if ok else 'CHANGED '} {source_id}/{fname}")
                problems += not ok
                continue
            if dest.exists() and not args.force:
                print(f"held     {source_id}/{fname}")
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            try:
                final = download(url, dest)
            except Exception as exc:  # report and carry on with the other sources
                print(f"FAILED   {source_id}/{fname}: {exc}")
                problems += 1
                continue
            n, sha, md5 = digests(dest)
            held = manifest.get(key)
            if held and held.get("sha256") == sha:
                # Same bytes as recorded (e.g. the uncommitted tarball re-fetched
                # in a fresh clone): keep the original retrieval record.
                print(f"fetched  {source_id}/{fname}  identical to the manifest record")
                continue
            if held:
                print(f"CHANGED  {source_id}/{fname}: sha256 differs from the manifest "
                      f"record of {held.get('retrieved_utc')}; the record is replaced")
                problems += 1
            match = "" if pub_md5 is None else str(md5 == pub_md5).lower()
            manifest[key] = {
                "source_id": source_id, "file": fname, "url": url, "final_url": final,
                "retrieved_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "bytes": n, "sha256": sha, "md5": md5,
                "publisher_md5": pub_md5 or "", "publisher_md5_match": match,
            }
            flag = "" if match in ("", "true") else "  <-- publisher md5 MISMATCH"
            print(f"fetched  {source_id}/{fname}  {n:,} bytes  sha256 {sha[:12]}{flag}")
            problems += match == "false"

    if not args.verify:
        write_manifest(manifest_path, manifest)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
