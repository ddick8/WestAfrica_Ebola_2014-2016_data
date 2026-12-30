#!/usr/bin/env python3
"""Measure every held source and write docs/INVENTORY.md.

Every number in INVENTORY.md is computed here from the files under raw/ and
data/, so the document can be regenerated after any change and never drifts
from the data. Nothing is cleaned or recoded: the counts describe the files as
published, quirks included.

Usage:
    python -I scripts/inventory.py --root .
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ALL_CASES = "Cumulative number of confirmed, probable and suspected Ebola cases"
ALL_DEATHS = "Cumulative number of confirmed, probable and suspected Ebola deaths"
CORE = ["Guinea", "Liberia", "Sierra Leone"]


def d(x) -> str:
    return "" if pd.isna(x) else pd.Timestamp(x).strftime("%Y-%m-%d")


def n(x) -> str:
    return f"{int(x):,}"


def table(rows: list[list], header: list[str]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def garske(root: Path) -> str:
    g = pd.read_csv(root / "raw/garske2017_linelist/rstb20160308_si_001.csv", low_memory=False)
    ct = pd.crosstab(g.Country, g.EpiCaseDef)
    rows = [[c, n(ct.loc[c].sum()), n(ct.loc[c, "confirmed"]), n(ct.loc[c, "probable"]),
             n(ct.loc[c, "suspected"]), g.loc[g.Country == c, "CL_DistrictRes"].nunique()]
            for c in ct.index]
    rows.append(["**All**", n(len(g)), n(ct["confirmed"].sum()), n(ct["probable"].sum()),
                 n(ct["suspected"].sum()), g.CL_DistrictRes.nunique()])
    dates = []
    for c in ["DateOnset", "DateOnsetInferred", "DateReport", "DateOutcomeComp",
              "DateHospitalCurrentAdmit"]:
        s = pd.to_datetime(g[c], errors="coerce")
        dates.append([f"`{c}`", d(s.min()), d(s.max()), n(s.isna().sum())])
    fs = g.FinalStatus.value_counts(dropna=False)
    return "\n\n".join([
        f"**{n(len(g))} rows x {g.shape[1]} columns.** One row per case.",
        table(rows, ["Country", "Cases", "Confirmed", "Probable", "Suspected", "Districts"]),
        table(dates, ["Date column", "Earliest", "Latest", "Missing"]),
        f"Outcome (`FinalStatus`): Dead {n(fs.get('Dead', 0))}, Alive {n(fs.get('Alive', 0))}, "
        f"missing {n(fs.get(float('nan'), g.FinalStatus.isna().sum()))}. "
        f"District missing (`CL_DistrictRes`): {n(g.CL_DistrictRes.isna().sum())}. "
        f"`retrospective` = TRUE: {n(g.retrospective.sum())}.",
    ])


def fang(root: Path) -> str:
    f = pd.read_csv(root / "data/fang2016_sierraleone_linelist.csv")
    on, sa = pd.to_datetime(f.date_of_onset), pd.to_datetime(f.date_of_sample)
    st = f.status.value_counts()
    return "\n\n".join([
        f"**{n(len(f))} rows x {f.shape[1]} columns.** One row per case, Sierra Leone only.",
        f"Confirmed {n(st.get('confirmed', 0))}, suspected {n(st.get('suspected', 0))}. "
        f"Onset {d(on.min())} to {d(on.max())} (missing {n(on.isna().sum())}); "
        f"sample date {d(sa.min())} to {d(sa.max())}. "
        f"{f.district.nunique()} districts, {f.chiefdom.nunique()} chiefdom spellings. "
        f"Age missing {n(f.age.isna().sum())}, sex missing {n(f.sex.isna().sum())}.",
    ])


def who_hdx(root: Path) -> tuple[str, pd.DataFrame]:
    w = pd.read_csv(root / "raw/hdx_who_sitrep_national/ebola_data_db_format.csv")
    w["Date"] = pd.to_datetime(w.Date)
    sub = w[w.Indicator.isin([ALL_CASES, ALL_DEATHS])]
    last = sub.sort_values("Date").groupby(["Country", "Indicator"]).tail(1)
    piv = last.pivot(index="Country", columns="Indicator", values="value")
    first = sub.groupby("Country").Date.min()
    lastd = sub.groupby("Country").Date.max()
    ndates = sub.groupby("Country").Date.nunique()
    order = CORE + ["Guinea 2", "Liberia 2"] + sorted(set(piv.index) - set(CORE) - {"Guinea 2", "Liberia 2"})
    rows = [[c, d(first[c]), d(lastd[c]), ndates[c], n(piv.loc[c, ALL_CASES]), n(piv.loc[c, ALL_DEATHS])]
            for c in order if c in piv.index]
    text = "\n\n".join([
        f"**{n(len(w))} rows** in long format (`Indicator`, `Country`, `Date`, `value`); "
        f"{w.Indicator.nunique()} indicators, {w.Country.nunique()} country labels, "
        f"{w.Date.nunique()} report dates from {d(w.Date.min())} to {d(w.Date.max())}. "
        f"Duplicate (indicator, country, date) keys: {w.duplicated(['Indicator', 'Country', 'Date']).sum()}.",
        "Cumulative confirmed + probable + suspected, at each label's last report date:",
        table(rows, ["Country label", "First date", "Last date", "Dates", "Cases", "Deaths"]),
    ])
    return text, piv


def rowca(root: Path) -> str:
    r = pd.read_excel(root / "raw/hdx_ocha_rowca_subnational/data-ebola-public.xlsx",
                      sheet_name="ROWCA Ebola All Sec Review")
    r["Date"] = pd.to_datetime(r.Date, errors="coerce")
    bad = r.Date.dt.year < 2013
    ok = r[~bad]
    rows = []
    for c, s in ok.groupby("Country"):
        rows.append([c, n(len(s)), d(s.Date.min()), d(s.Date.max()),
                     s.Localite.astype(str).str.strip().nunique()])
    cats = r.Category.value_counts()
    srcs = r.Sources.astype(str).str.strip().str.lower().value_counts()
    return "\n\n".join([
        f"**{n(len(r))} rows** in long format (`Country`, `Localite`, `Category`, `Value`, `Date`, "
        f"`Sources`, `Link`), from {d(ok.Date.min())} to **{d(ok.Date.max())}**. "
        f"Rows dated before 2013 (spreadsheet date errors): {n(bad.sum())}. "
        f"Values that are not numbers: {n(pd.to_numeric(r.Value, errors='coerce').isna().sum())}.",
        table(rows, ["Country", "Rows", "First date", "Last date", "Locality labels (trimmed)"]),
        "Category labels as published: " + ", ".join(f"{k} ({n(v)})" for k, v in cats.items()) + ".",
        "Source labels (case-folded): " + ", ".join(f"{k} ({n(v)})" for k, v in srcs.items()) + ".",
    ])


def rivers(root: Path) -> str:
    base = root / "raw/rivers_github_ebola/extract"
    ts = pd.read_csv(base / "country_timeseries.csv")
    ts["Date"] = pd.to_datetime(ts.Date, format="%m/%d/%Y")
    rows = [["`country_timeseries.csv`", n(len(ts)), d(ts.Date.min()), d(ts.Date.max()),
             "national cumulative cases and deaths, WHO and MoH reports"]]
    pat = re.compile(r"(\d{4}-\d{2}-\d{2})")
    for folder, what in [("sl_data", "Sierra Leone MoH daily sitrep, by district"),
                         ("liberia_data", "Liberia MoH sitrep, by county"),
                         ("guinea_data", "Guinea MoH sitrep, by prefecture")]:
        files = sorted((base / folder).rglob("*.csv"))
        dated = sorted(m.group(1) for f in files if (m := pat.search(f.name)))
        rows.append([f"`{folder}/`", f"{len(files)} files", dated[0], dated[-1], what])
    who = sorted((base / "who_data").glob("*.csv"))
    pkgs = set()
    for f in who:
        with f.open(newline="", encoding="utf-8") as fh:
            pkgs |= {r["Data package ID"] for r in csv.DictReader(fh)}
    rows.append(["`who_data/`", f"{len(who)} files", "", "",
                 "WHO weekly new cases, sitrep vs patient database, national and capital: "
                 + ", ".join(sorted(pkgs))])
    return "\n\n".join([
        table(rows, ["File(s)", "Rows / files", "First", "Last", "Content"]),
        "Dates for the per-country folders come from the file names (one file per report).",
    ])


def final_sitrep(root: Path, piv: pd.DataFrame) -> str:
    pdf = root / "raw/who_sitrep_2016-06-10/ebolasitrep_10Jun2016_eng.pdf"
    try:
        txt = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True,
                             check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        txt = ""
    m = re.search(r"total of ([\d\s]+?) confirmed, probable and suspected\s+cases.*?with ([\d\s]+?) deaths",
                  txt, flags=re.S)
    if m:
        fc, fd = (int(re.sub(r"\s", "", g)) for g in m.groups())
        src = "parsed from the PDF text by this script"
    else:
        fc, fd = 28616, 11310
        src = "pdftotext unavailable; values as printed on page 1, typed in"
    core_c = sum(piv.loc[c, ALL_CASES] for c in CORE)
    core_d = sum(piv.loc[c, ALL_DEATHS] for c in CORE)
    flare_c = sum(piv.loc[c, ALL_CASES] for c in ["Guinea 2", "Liberia 2"] if c in piv.index)
    flare_d = sum(piv.loc[c, ALL_DEATHS] for c in ["Guinea 2", "Liberia 2"] if c in piv.index)
    rows = [
        ["WHO final situation report, 10 June 2016 (three countries)", n(fc), n(fd)],
        ["HDX WHO series at 2016-03-23: Guinea + Liberia + Sierra Leone", n(core_c), n(core_d)],
        ["... plus the `Guinea 2` and `Liberia 2` labels", n(core_c + flare_c), n(core_d + flare_d)],
        ["Difference, final report minus the line above", n(fc - core_c - flare_c), n(fd - core_d - flare_d)],
    ]
    return "\n\n".join([
        f"Headline totals ({src}):",
        table(rows, ["", "Cases", "Deaths"]),
        "The final report prints only the three-country total, not a per-country split, and it "
        "post-dates the HDX series by eleven weeks, which includes the March-April 2016 cluster in "
        "Guinea and Liberia. The difference is reported here as measured; it is not attributed.",
    ])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", required=True, type=Path, help="repository root")
    args = ap.parse_args()
    root = args.root
    who_text, piv = who_hdx(root)
    parts = [
        "# Inventory",
        "Generated by `scripts/inventory.py` from the files in `raw/` and `data/`. "
        "Do not edit by hand; re-run the script. Counts describe the files as published, "
        "before any cleaning. See `SOURCES.md` for citations, licences and caveats.",
        "## Reconciliation with the final WHO total", final_sitrep(root, piv),
        "## `garske2017_linelist`: WHO VHF database line list (Garske et al. 2017)", garske(root),
        "## `fang2016_sierraleone_via_outbreaks`: Sierra Leone line list (Fang et al. 2016)", fang(root),
        "## `hdx_who_sitrep_national`: WHO situation-report series (HDX)", who_text,
        "## `hdx_ocha_rowca_subnational`: OCHA ROWCA sub-national series (HDX)", rowca(root),
        "## `rivers_github_ebola`: hand-digitised MoH and WHO reports (C. Rivers)", rivers(root),
    ]
    out = root / "docs/INVENTORY.md"
    out.write_text("\n\n".join(parts) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
