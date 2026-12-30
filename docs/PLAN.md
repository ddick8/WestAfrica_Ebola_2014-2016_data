# Plan: sharing this archive as its own repository

## Status, 2026-12-30

- Six sources (nine files) are fetched byte-exact, checksummed and documented.
  The three publisher checksums that exist all match.
- It is a local git repository only: no remote, nothing pushed.
- A fresh clone rebuilds `data/` and `docs/INVENTORY.md` with the commands in the
  README, given network access for the one uncommitted file (the Rivers tarball,
  which `extract_archives.py` needs).

## Decisions before publishing

| # | Decision | Options | Recommendation |
|---|---|---|---|
| 1 | Name and owner | e.g. `ddick8/WestAfrica_Ebola_2014-2016_data`, alongside `ddick8/BDBV2026_data` | Keep the folder name |
| 2 | Public or private | Public needs the licensing below to be right | Public, once 3 is settled |
| 3 | WHO material (non-commercial terms): `hdx_who_sitrep_national`, `who_sitrep_2016-06-10` | (a) redistribute with the terms stated, as now; (b) leave out and fetch on demand | (a). HDX already redistributes the series under the same notice, and the WHO original is gone, which is why it is worth archiving |
| 4 | Rivers full tarball, 66 MB with scanned Guinea and Liberia MoH sitreps | (a) not committed, as now; (b) Git LFS; (c) attach to a GitHub release | (c) if the scanned sitreps matter; otherwise (a) |
| 5 | Kramer et al. 2016 (CC0, Dryad) | Download by hand in a browser into `raw/kramer2016_dryad/` and check against Dryad's md5s (listed below) | Yes, if it holds the WHO district series (see 6) |
| 6 | WHO weekly district series (sitrep and patient database), the main gap | (a) look for Wayback captures by hand; (b) ask the Cori/Imperial group about licensing their `who_sl_*` snapshots; (c) do without, and derive district weekly counts from Garske | (c) now; (a) as a follow-up |
| 7 | Archive DOI | Zenodo's GitHub integration mints one per release | Yes, at v1.0 |

Dryad's published md5s, from its API on 2026-12-30, for decision 5:

| File | Bytes | md5 |
|---|---|---|
| `DataAndCode.zip` | 36,671,668 | `b1c65f2f707a72e757999eb8dabfd89d` |
| `data.zip` (model output: infection-probability trajectories) | 2,700,834 | `ef180c0d29c01431b19528a25a242e43` |
| `README_for_DataAndCode.TXT` | 5,517 | `9d98049c5f5ec0f17cc0f52e46cc5db0` |
| `README_for_data.pdf` | 319,440 | `be201163af5d4ae4be092e8ec1ade824` |

## Phase 2: a tidy layer (proposed, not started)

Everything so far is raw. A usable analysis layer would add, each built by a
script from `raw/` and never edited by hand:

1. `data/garske_district_weekly.csv`: counts by country, district, ISO week and
   case definition, by onset and by report date. This gives district epidemic
   curves for all three countries, and it covers the onset-against-report
   question.
2. `data/who_national_cumulative.csv`: the HDX WHO series in tidy wide form, with
   the `Liberia 2` and `Guinea 2` labels resolved and documented.
3. `reference/district_crosswalk.csv`: one row per district, prefecture or
   county, with every spelling used by Garske, Fang, ROWCA and Rivers mapped to
   OCHA COD-AB p-codes. This needs the COD-AB boundaries for GIN, LBR and SLE
   (CC BY-IGO, from HDX).
4. Checks, run in CI or by hand: the reconciliation in INVENTORY.md, flags where
   cumulative counts fall, and agreement between the two Sierra Leone line lists
   by district and month.

## Release checklist

- [ ] Decisions 1–4 made
- [ ] `python -I scripts/fetch_sources.py --root . --verify` passes
- [ ] `docs/INVENTORY.md` regenerated and committed
- [ ] CITATION.cff checked (e.g. with `cffconvert --validate`)
- [ ] Remote created, pushed, tagged `v1.0`
- [ ] Zenodo DOI added to README and CITATION.cff
