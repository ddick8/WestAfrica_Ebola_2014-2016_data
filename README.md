# West Africa Ebola epidemic 2013–2016: source data archive

The publicly available case data for the 2013–2016 Ebola virus disease (Zaire
ebolavirus, Makona variant) epidemic in **Guinea, Liberia and Sierra Leone**,
gathered in one place with full provenance. Each file is held byte-exact as
published. Every download's checksum is recorded, and each source has its
citation, licence and known quirks written down.

WHO's final count: **28,616 confirmed, probable and suspected cases and 11,310
deaths** (situation report of 10 June 2016).

Nothing here is new data. It is an archive of what others published, made
reproducible. Some of it has already disappeared from its original home: WHO's
Global Health Observatory Ebola pages were retired, and the copies on HDX now
point at a WHO "legacy" page.

## What is here

| source_id | What | Level | Period | Rows |
|---|---|---|---|---|
| `garske2017_linelist` | WHO VHF database line list (Garske et al. 2017) | Case, with district | Dec 2013 to 28 Sep 2015 | 33,338 |
| `fang2016_sierraleone_via_outbreaks` | Sierra Leone line list (Fang et al. 2016) | Case, with chiefdom | May 2014 to Sep 2015 | 11,903 |
| `hdx_who_sitrep_national` | WHO situation-report cumulative counts | National | Aug 2014 to Mar 2016 | 17,585 |
| `hdx_ocha_rowca_subnational` | OCHA ROWCA compilation of MoH and WHO reports | Prefecture, county, district | Mar 2014 to Mar 2015 | 58,635 |
| `rivers_github_ebola` | C. Rivers' hand-digitised MoH and WHO reports | National and sub-national | Mar 2014 to Jan 2015 | 259 files |
| `who_sitrep_2016-06-10` | WHO final situation report (PDF) | Three-country total | to 10 Jun 2016 | |

- [SOURCES.md](SOURCES.md) gives, for every source, the citation, licence,
  verification and known quirks, plus what was looked for and is **not** here.
- [docs/INVENTORY.md](docs/INVENTORY.md) gives row counts, date ranges and
  totals, generated from the files. It includes a reconciliation of the WHO
  series against the final total.
- [docs/PLAN.md](docs/PLAN.md) covers the open decisions and the next steps.

### Which source for what

| You want | Use | Watch for |
|---|---|---|
| Epidemic curve by **symptom onset**, by district, all three countries | `garske2017_linelist` | Stops 28 Sep 2015; includes suspected cases |
| **Onset-to-report** or onset-to-outcome delays | `garske2017_linelist` | Onset missing for 6,195 rows (`DateOnsetInferred` fills it) |
| Sierra Leone below district (chiefdom) | `fang2016_sierraleone_via_outbreaks` | Not checked against the PNAS supplement |
| National cumulative counts **to the end** | `hdx_who_sitrep_national` | `Liberia 2` and `Guinea 2` labels; non-commercial terms |
| Sub-national counts **as reported at the time** | `hdx_ocha_rowca_subnational`, `rivers_github_ebola` | Free-text place names; both stop in early 2015 or before |
| The official final total | `who_sitrep_2016-06-10` | Three-country total only |

**Do not add sources together.** They overlap: they are different views of the
same surveillance.

## Layout

```
raw/<source_id>/            files exactly as downloaded
raw/<source_id>/extract/    members copied byte-exact out of an archived tarball
raw/MANIFEST.csv            url, retrieval time, bytes, sha256, md5, publisher md5 + match
raw/EXTRACT_MANIFEST.csv    sha256 of every extracted member, and its archive
data/                       plain-CSV exports of data held in other formats
docs/INVENTORY.md           generated measurements of every source
scripts/                    fetch, extract, export and inventory (below)
```

## Reproduce

Requires Python 3.10+ with `pandas` and `openpyxl`, R for the Sierra Leone
export, and `pdftotext` (optional; used to read the final total from the PDF).
Run from the repository root:

```sh
python -I scripts/fetch_sources.py --root .           # download whatever is missing
python -I scripts/fetch_sources.py --root . --verify  # re-check held files against the manifest
python -I scripts/extract_archives.py --root .        # tarball members -> raw/*/extract/
Rscript scripts/export_fang2016.R                     # -> data/fang2016_sierraleone_linelist.csv
python -I scripts/inventory.py --root .               # -> docs/INVENTORY.md
```

`fetch_sources.py` never overwrites a held file unless given `--force`. On a
later date it verifies the archive rather than replacing it. The 66 MB Rivers
tarball is fetched but not committed (see SOURCES.md); its extract is
committed.

## Licence

**Each source keeps its publisher's terms**, summarised here and set out in full
in SOURCES.md:

- Garske line list: CC BY 4.0.
- OCHA ROWCA series: CC0.
- Rivers compilation: its own share-alike licence.
- outbreaks package: GPL (>= 2).
- WHO situation-report series and PDF: © WHO, research and non-commercial use.

The scripts in `scripts/` are MIT and this repository's own documentation is
CC BY 4.0; see [LICENSE](LICENSE). Because of the WHO material, **do not use
the repository as a whole for commercial purposes** without checking each
source's terms.

## Citing

Cite the primary source(s) you use; SOURCES.md gives the reference for each. To
cite this archive as well, use [CITATION.cff](CITATION.cff).
