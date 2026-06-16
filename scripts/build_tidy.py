#!/usr/bin/env python3
"""Rebuild the tidy deliverables from the raw pulls fetched by fetch_data.sh.

Outputs:
  gdp_per_capita.csv   GDP per capita, World Bank options 2 & 3 (long format)
  womens_lfp.csv       Female labour-force participation, 3 sources, as-reported

No interpolation or back-casting: every row is a value the source published for
that exact year. Aggregates (World, regions) are dropped via wb_countries.json.
"""
import json, csv, os

ROOT = os.path.join(os.path.dirname(__file__), "..")
path = lambda *p: os.path.join(ROOT, *p)

# real countries only (exclude World Bank regional/income aggregates)
meta = json.load(open(path("wb_countries.json")))[1]
REAL = {c["id"] for c in meta if c["region"]["value"] != "Aggregates"}

def wb_rows(fn):
    return json.load(open(path(fn)))[1] or []

# ---- GDP per capita (options 2 & 3) ----
GDP = [("wb_gdp_kd.json", "gdp_pc_const2015usd"),
       ("wb_gdp_ppkd.json", "gdp_pc_const_ppp_intl")]
with open(path("gdp_per_capita.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["iso3", "country", "year", "measure", "value"])
    for fn, label in GDP:
        for r in wb_rows(fn):
            if r["value"] is None or r["countryiso3code"] not in REAL:
                continue
            w.writerow([r["countryiso3code"], r["country"]["value"], r["date"], label, r["value"]])

# ---- Women's labour-force participation (as-reported, provenance-tagged) ----
with open(path("womens_lfp.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["iso3", "country", "year", "value", "age_group", "source", "method"])

    for fn, source, method in [
        ("wb_flfp_natl.json", "World Bank (national)", "national/survey (as-reported)"),
        ("wb_flfp_mod.json",  "ILO via World Bank (modeled)", "ILO-modeled (imputed)"),
    ]:
        for r in wb_rows(fn):
            if r["value"] is None or r["countryiso3code"] not in REAL:
                continue
            w.writerow([r["countryiso3code"], r["country"]["value"], r["date"],
                        r["value"], "15+", source, method])

    # OECD ALFS — keep the two ages comparable to WB's "15+"
    AGE = {"_T": "OECD total", "Y15T64": "OECD 15-64"}
    for r in csv.DictReader(open(path("oecd_flf_rate.csv"))):
        if r["AGE"] not in AGE or r["REF_AREA"] not in REAL:
            continue
        if r["OBS_VALUE"] in ("", "NaN"):
            continue
        w.writerow([r["REF_AREA"], r["Reference area"], r["TIME_PERIOD"],
                    r["OBS_VALUE"], AGE[r["AGE"]], "OECD", "OECD ALFS (as-reported)"])

print("Wrote gdp_per_capita.csv and womens_lfp.csv")
