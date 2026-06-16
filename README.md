# olympic-medals

Linking modern Olympic medal results to country-level **GDP per capita** and
**women's labour-force participation**, by country and year.

## Data sources

| Domain | Source | Series / indicator | Coverage |
|---|---|---|---|
| Olympic results | [Olympedia](https://www.olympedia.org/) via [Kaggle](https://www.kaggle.com/datasets/josephcheng123456/olympic-historical-dataset-from-olympediaorg) | every medal & result, 1896–2022 | full modern era |
| GDP per capita | [World Bank WDI](https://data.worldbank.org) | `NY.GDP.PCAP.KD` (constant 2015 US$) | **1960–2024** |
| GDP per capita | [World Bank WDI](https://data.worldbank.org) | `NY.GDP.PCAP.PP.KD` (constant PPP int'l $) | **1990–2024** ⚠️ |
| Women's LFP | [World Bank — national est.](https://data.worldbank.org/indicator/SL.TLF.CACT.FE.NE.ZS) | `SL.TLF.CACT.FE.NE.ZS` (% female 15+) — **measured** | 1960–2024, sparse |
| Women's LFP | [OECD ALFS](https://data-explorer.oecd.org) | `DSD_LFS@DF_LFS_INDIC` `LF_RATE`, female — **measured** | 1960–2024 |
| Women's LFP | [ILO via World Bank](https://data.worldbank.org/indicator/SL.TLF.CACT.FE.ZS) | `SL.TLF.CACT.FE.ZS` — **modeled / imputed** | 1990–2024 |

## Repository layout

```
gdp_per_capita.csv      # tidy deliverable (GDP options 2 & 3)
womens_lfp.csv          # tidy deliverable (3 sources, provenance-tagged)
wb_*.json               # raw World Bank API pulls
oecd_flf_rate.csv       # raw OECD female participation-rate pull
owid_flfp.csv           # Our World in Data FLFP (comparison only)
wb_countries.json       # ISO3 <-> name/region crosswalk (excludes aggregates)
kaggle-olympedia/       # Olympic medal CSVs (gitignored; see below)
scripts/fetch_data.sh   # re-download every raw source
scripts/build_tidy.py   # rebuild the two tidy deliverables from raw
```

## Deliverable schemas

**`gdp_per_capita.csv`** — `iso3, country, year, measure, value`
`measure` ∈ {`gdp_pc_const2015usd`, `gdp_pc_const_ppp_intl`}

**`womens_lfp.csv`** — `iso3, country, year, value, age_group, source, method`
`method` ∈ {`national/survey (as-reported)`, `OECD ALFS (as-reported)`, `ILO-modeled (imputed)`}.
All values are as-reported by the source for that year — **no interpolation or back-casting**.
For strictly measured data, filter out `method == 'ILO-modeled (imputed)'`.

## Caveats

- **PPP GDP only starts in 1990** — for 1960+ use `gdp_pc_const2015usd`.
- **Measured women's LFP is thin before ~1990** — national estimates cluster on
  census years; OECD coverage ramps from 1 country (1960) to ~25 (1988). A broad
  panel only fills out from the 1980s onward.
- **Join key mismatch** — Olympedia uses NOC codes, WB/OECD use ISO-3. Most match,
  but historical entities (`GER/FRG/GDR`, `URS/EUN`, `YUG`, `TCH`, `ROC`) need a
  manual crosswalk.

## Reproduce

```bash
bash scripts/fetch_data.sh     # download all raw sources (incl. gitignored Kaggle data)
python3 scripts/build_tidy.py  # rebuild gdp_per_capita.csv and womens_lfp.csv
```
