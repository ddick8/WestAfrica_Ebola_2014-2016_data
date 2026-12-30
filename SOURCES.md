# Sources, provenance and terms

This repository **redistributes third-party data**. Nothing in it is original
observation. Each source keeps its publisher's terms, listed below. This
repository's own scripts and documentation are licensed separately (see
[LICENSE](LICENSE)).

All files were retrieved on **2026-12-30** (UTC). The exact time, URL, size,
sha256 and md5 of every file are in [raw/MANIFEST.csv](raw/MANIFEST.csv). Where a
publisher states a checksum (figshare and WHO IRIS publish md5), the manifest
records it and whether the download matched. All three published checksums
matched. Files extracted from the two tarballs are listed with their own sha256 in
[raw/EXTRACT_MANIFEST.csv](raw/EXTRACT_MANIFEST.csv).

Row counts, date ranges and totals for every source are in
[docs/INVENTORY.md](docs/INVENTORY.md), generated from the files by
`scripts/inventory.py`.

| source_id | What | Level | Period | Terms |
|---|---|---|---|---|
| `garske2017_linelist` | WHO VHF database line list, 33,338 cases | Case, with district | Dec 2013 to 28 Sep 2015 | CC BY 4.0 |
| `fang2016_sierraleone_via_outbreaks` | Sierra Leone line list, 11,903 cases | Case, with chiefdom | May 2014 to Sep 2015 | GPL (>= 2) as packaged |
| `hdx_who_sitrep_national` | WHO situation-report cumulative counts | National | Aug 2014 to Mar 2016 | WHO terms, non-commercial |
| `hdx_ocha_rowca_subnational` | OCHA ROWCA compiled MoH and WHO counts | Sub-national | Mar 2014 to Mar 2015 | CC0 |
| `rivers_github_ebola` | Hand-digitised MoH and WHO reports | National and sub-national | Mar 2014 to Jan 2015 | Custom, share-alike |
| `who_sitrep_2016-06-10` | WHO final situation report (PDF) | Three-country total | to 10 Jun 2016 | © WHO |

**The sources overlap.** They describe the same epidemic through different
reporting systems. Do not add them together. The two line lists both contain
Sierra Leone cases from national surveillance. The aggregate series are
different transcriptions of overlapping ministry and WHO reports.

---

## `garske2017_linelist`

**What it is.** The WHO viral haemorrhagic fever (VHF) database as cleaned by the
WHO Ebola Response Team: one row per confirmed, probable or suspected case
officially reported to WHO by 28 September 2015, for Guinea, Liberia and Sierra
Leone. It has onset (observed and inferred), report, hospitalisation and outcome
dates, age, cleaned district of residence, treatment-centre type and an
anonymised treatment centre. **It is the only public line list for all three
countries with both onset and report dates.**

**Cite.** Garske T, Cori A, Ariyarajah A, Blake IM, Dorigatti I, Eckmanns T,
Fraser C, Hinsley W, Jombart T, Mills HL, Nedjati-Gilani G, Newton E, Nouvellet P,
Perkins D, Riley S, Schumacher D, Shah A, Van Kerkhove MD, Dye C, Ferguson NM,
Donnelly CA. Heterogeneities in the case fatality ratio in the West African Ebola
outbreak 2013–2016. *Phil. Trans. R. Soc. B* 2017;372(1721):20160308.
<https://doi.org/10.1098/rstb.2016.0308>

**Data records.**
- ESM 1, line list: <https://doi.org/10.6084/m9.figshare.4702261.v1> → `raw/garske2017_linelist/rstb20160308_si_001.csv`
- ESM 2, data dictionary: <https://doi.org/10.6084/m9.figshare.4702270.v1> → `raw/garske2017_linelist/rstb20160308_si_002.xlsx`
- Host: The Royal Society on figshare, collection 3704719. Published 2017-02-28, version 1.

**Licence.** CC BY 4.0 (stated on both figshare records). Attribution required.

**Verified.** Both files match figshare's published md5.

**Known quirks (as published, not corrected here).**
- The column header is `TreatmentCendreType`; the dictionary calls it `TreatmentCentreType`.
- `HospitalizedEver` holds `Yes`/`No`; the dictionary says `TRUE`/`FALSE`.
- It stops at 28 September 2015, so it misses the late-2015 and 2016 flare-ups.
  WHO's cumulative three-country total was 28,371 on 2015-09-28
  (`hdx_who_sitrep_national`) against 28,616 at the end, so about 245 cases
  (under 1%) were reported after the cut-off.
- 12,984 of the 33,338 rows are *suspected* cases. Many of these were never
  confirmed, and WHO's final counts reclassified some of them. The paper's
  case-fatality analysis uses confirmed and probable cases with a known outcome
  and excludes `retrospective` cases.
- `TreatmentCentre` is anonymised as `<district>-<n>`.
- District is missing for 984 rows; 55 districts appear in all.
- `DateOnsetInferred` fills missing onsets. The method is in the dictionary's
  references (WHO Ebola Response Team, *NEJM* 2014 and 2015).

**Personal data.** De-identified as published: there are no names or locations
finer than district. Do not attempt re-identification.

---

## `fang2016_sierraleone_via_outbreaks`

**What it is.** A line list of confirmed and suspected cases in Sierra Leone with
symptom-onset and sample dates, age, sex, district and chiefdom. It was
assembled by Fang et al. from national surveillance and is held here as shipped
in the R package **outbreaks** (object `ebola_sierraleone_2014`). `data/fang2016_sierraleone_linelist.csv`
is a plain-CSV export of that object, values unchanged, written by
`scripts/export_fang2016.R`.

**Cite the paper.** Fang L-Q, Yang Y, Jiang J-F, Yao H-W, Kargbo D, Li X-L, et al.
Transmission dynamics of Ebola virus disease and intervention effectiveness in
Sierra Leone. *PNAS* 2016;113(16):4488–4493.
<https://doi.org/10.1073/pnas.1518587113> (PMID 27035948).

**And the package.** Jombart T, Frost S, Nouvellet P, Campbell F, Sudre B.
*outbreaks: A Collection of Disease Outbreak Data*, version 1.9.0 (CRAN,
2020-09-28); this dataset was transferred to R and documented by Finlay Campbell. → `raw/fang2016_sierraleone_via_outbreaks/outbreaks_1.9.0.tar.gz`
from <https://cran.r-project.org/src/contrib/outbreaks_1.9.0.tar.gz>. Once CRAN
supersedes 1.9.0, the tarball moves to `src/contrib/Archive/outbreaks/`.

**Licence.** The CRAN 1.9.0 release is GPL (>= 2). The package's GitHub master has
since moved to MIT, but the release held here is GPL. The terms of the original
PNAS supplementary data were **not verified**: pnas.org refuses automated access.

**Verified.** The object loads with 11,903 rows and unique `id`s; the export
script checks the column names and row count. **Not verified against the PNAS
supplement**: compare by hand before treating this as the authors' release.

**Known quirks.**
- The package documentation gives the paper a shortened title ("Ebola virus
  disease in Sierra Leone"), says there are **8,538** confirmed cases and says
  onsets run to 2015-09-13. The data hold **8,358** confirmed (8,358 + 3,545
  suspected = 11,903 rows, so 8,538 looks like a transposition in the
  documentation). The latest onset is 2015-09-12; 2015-09-13 is the latest
  *sample* date.
- Chiefdom labels are as given, not harmonised (142 labels, including `W/Urban`,
  `W/Rural` and `Freetowm`).
- Age is missing for 956 rows and sex for 2,075.

**Personal data.** De-identified as published (no names). Do not attempt
re-identification.

---

## `hdx_who_sitrep_national`

**What it is.** WHO's cumulative counts of confirmed, probable and suspected cases
and deaths by country, as published in the WHO Ebola situation reports and the
WHO "Ebola data and statistics" pages. Compiled into a long table by the HDX
team. It covers the three intense-transmission countries plus the importation
countries (Mali, Nigeria, Senegal, Spain, UK, USA, Italy), 259 report dates from
2014-08-29 to 2016-03-23.

**Source.** HDX dataset "Number of Ebola Cases and Deaths in Affected Countries"
(`ebola-cases-2014`), contributed by HDX, source WHO:
<https://data.humdata.org/dataset/ebola-cases-2014>.
- `ebola_data_db_format.csv` and `ebola_data_db_format.xlsx`: the same long table in two formats.
- `ebola-cases-and-deaths-who-gar-sitrep.xls`: an earlier spreadsheet published
  alongside. It is held byte-exact but not parsed by the scripts here, because
  reading .xls needs `xlrd`.

**Licence.** HDX lists the licence as "Other": the WHO website copyright notice.
Quoted from HDX: *"Extracts of the information in the various pages of the WHO
web site ... may be reviewed, reproduced or translated for research or private
study but not for sale or for use in conjunction with commercial purposes."*
That means **research and non-commercial use only**. The WHO pages it came from
(apps.who.int/gho/... and apps.who.int/ebola/...) have since been retired and
now redirect to a WHO "legacy" page.

**Known quirks.**
- HDX notes: *"Liberia contain reported before May 9, 2015. Liberia 2 refers to
  cases reported after May 9, 2015."* and *"Guinea 2 refers to cases reported
  after March 23, 2016."* In the data, `Liberia 2` runs from 2015-07-03 and
  `Guinea 2` has a single date, 2016-03-23. The plain `Liberia` series also
  continues to 2016-03-23, so read the two labels together with care.
- Cumulative counts can fall between reports when cases are reclassified.
- National level only.

---

## `hdx_ocha_rowca_subnational`

**What it is.** Cumulative and new cases (confirmed, probable, suspected) and
deaths, by country and sub-national unit (Guinea prefecture, Liberia county,
Sierra Leone district), compiled by hand by OCHA's Regional Office for West and
Central Africa from ministry and WHO reports. **Every row carries a source label
and most carry a link to the report it was read from.**

**Source.** HDX dataset "Sub-national time series data on Ebola cases and deaths
in Guinea, Liberia, Sierra Leone, Nigeria, Senegal and Mali since March 2014"
(`rowca-ebola-cases`), OCHA West and Central Africa (ROWCA):
<https://data.humdata.org/dataset/rowca-ebola-cases> → `raw/hdx_ocha_rowca_subnational/data-ebola-public.xlsx`
(sheet `ROWCA Ebola All Sec Review`; sheet `Intro` holds the metadata).

**Licence.** Public domain / CC0 (as stated on HDX).

**Known quirks.**
- **The data end on 2015-03-28**, although the dataset page says *"Updated by
  OCHA ROWCA every working day"* and the resource is dated 2015-11-24. The
  updates stopped; there is nothing after March 2015.
- Locality labels are free text: they have trailing spaces, mixed accent
  encodings (e.g. `For�cariah`) and early multi-prefecture labels such as
  `Guekedou, Macenta, Nzerekore and Kissidougou`. `National` rows sit alongside
  sub-national rows.
- Category labels differ in case (`New cases` and `New Cases`; `Suspected cases`
  and `Suspected Cases`).
- 425 values are not numbers, and 3 rows carry 1900 dates (spreadsheet date errors).

---

## `rivers_github_ebola`

**What it is.** Caitlin Rivers' widely used compilation from 2014–15, digitised
by hand (and sometimes with Tabula) from ministry and WHO reports:
- `country_timeseries.csv`: national cumulative cases and deaths, 2014-03-22 to 2015-01-05.
- `sl_data/`: Sierra Leone MoH daily sitreps by district, 2014-08-12 to 2014-12-13.
- `liberia_data/`: Liberia MoH sitreps by county, 2014-06-16 to 2014-12-09.
- `guinea_data/`: Guinea MoH sitreps, 2014-08-04 to 2014-10-01.
- `who_data/`: WHO weekly new cases from a single GHO data package
  (2014-11-12), comparing situation-report counts with patient-database counts
  for three countries and three capital areas.
- `line_list.csv`: compiled from media reports. In the author's words, it *"is
  unverified and almost certainly contains errors. Use with extreme caution."*

**Source.** <https://github.com/cmrivers/ebola>, pinned to commit
`ddcbf44475a84b324ad8ca0c075784d070e70d37` (2018-05-14, the repository's last
commit). The author stopped updating on 15 December 2015.

**What is held.** The full GitHub tarball of that commit (66 MB) is fetched to
`raw/rivers_github_ebola/` but **not committed**, because of its size; its sha256
is in the manifest. The West Africa data files (259 CSVs plus README and LICENSE,
2.3 MB) are extracted byte-exact to `raw/rivers_github_ebola/extract/` and
committed. The tarball also contains scanned Guinea and Liberia MoH sitrep PDFs,
2014 DRC outbreak files and shapefiles, which are not extracted. GitHub does not
guarantee byte-identical tarballs across re-downloads, so the **commit SHA is the
stable identifier**, not the tarball checksum.

**Licence.** The repository's own licence, quoted in full: *"You may copy and
redistribute the data. You may make derivative works from the data. You may use
the data for commercial purposes. You may not sublicence the data when
redistributing it. You may not redistribute the data under a different license.
Source attribution on any use of this data: Must refer source."* These files are
redistributed here under that licence, which is kept at
`raw/rivers_github_ebola/extract/LICENSE`.

**Caveat (the author's).** *"I cannot guarantee the accuracy of this data ...
there may be data entry errors; there may also be changes and errors in the
source data."* For Liberia: *"the data are somewhat inconsistent. Cross-check the
data when analyzing."*

---

## `who_sitrep_2016-06-10`

**What it is.** WHO, *Ebola virus disease situation report*, 10 June 2016: the
last of WHO's regular Ebola situation reports. It gives the final total of
**28,616 confirmed, probable and suspected cases and 11,310 deaths** in Guinea,
Liberia and Sierra Leone, and describes the March–April 2016 cluster and the end
of transmission (Guinea 1 June, Liberia 9 June 2016).

**Source.** WHO IRIS, handle 10665/208883: <https://iris.who.int/handle/10665/208883>
→ `raw/who_sitrep_2016-06-10/ebolasitrep_10Jun2016_eng.pdf`.

**Licence.** © World Health Organization. The IRIS record states no licence.
WHO publications of this period are generally CC BY-NC-SA 3.0 IGO
(<https://www.who.int/about/policies/publishing/copyright>). Archived unmodified,
for research and reproducibility.

**Verified.** The download matches IRIS's published md5.

---

## Not held

These were looked for and are **not** in this repository. See
[docs/PLAN.md](docs/PLAN.md) for what to do about each.

| What | Why not | Where it is |
|---|---|---|
| WHO weekly new cases **by district**, all three countries, situation report and patient database (the GHO "ebola-country" downloads) | WHO retired the GHO Ebola pages, and the links on HDX (`evd-cases-by-district`) now redirect to a legacy page. The Wayback Machine rate-limited automated lookups. | Possibly in Wayback captures; weekly Sierra Leone snapshots in [annecori/mRIIDSprocessData](https://github.com/annecori/mRIIDSprocessData) (`data/CaseCounts/raw/who_sl_*.csv`), but that repository states no licence, so it is not redistributed here |
| Kramer et al. 2016, data and code (CC0) | Dryad refuses automated downloads (HTTP 403; its API now needs a token) | <https://doi.org/10.5061/dryad.k95j3>; paper <https://doi.org/10.1098/rsos.160294> |
| Fang et al. 2016 original supplementary data | pnas.org refuses automated access (HTTP 403) | <https://doi.org/10.1073/pnas.1518587113> |
| Individual patient data beyond the published line lists | Access by application only, with ethics approval | IDDO Ebola Data Platform, <https://www.iddo.org/research-themes/ebola> |
| Any line list after 28 September 2015 | Not published | The flare-ups appear only in the WHO situation reports |
| Administrative boundaries | Not yet added | OCHA COD-AB for GIN, LBR and SLE on HDX |
