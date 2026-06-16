#!/usr/bin/env bash
# Re-download every raw data source used in this project.
# Safe to re-run; overwrites existing raw files.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "[1/3] Olympic medal data (Olympedia via Kaggle)..."
curl -sL -o olympedia.zip \
  "https://www.kaggle.com/api/v1/datasets/download/josephcheng123456/olympic-historical-dataset-from-olympediaorg"
mkdir -p kaggle-olympedia
unzip -o -q olympedia.zip -d kaggle-olympedia
rm -f olympedia.zip

echo "[2/3] World Bank indicators..."
wb() { # $1=indicator code  $2=output file
  curl -s "https://api.worldbank.org/v2/country/all/indicator/$1?format=json&date=1960:2024&per_page=25000" -o "$2"
}
curl -s "https://api.worldbank.org/v2/country?format=json&per_page=400" -o wb_countries.json
wb NY.GDP.PCAP.KD        wb_gdp_kd.json
wb NY.GDP.PCAP.PP.KD     wb_gdp_ppkd.json
wb SL.TLF.CACT.FE.NE.ZS  wb_flfp_natl.json   # national estimate (measured)
wb SL.TLF.CACT.FE.ZS     wb_flfp_mod.json    # ILO modeled (imputed)
curl -sL "https://ourworldindata.org/grapher/female-labor-force-participation-rates.csv" -o owid_flfp.csv

echo "[3/3] OECD ALFS female labour-force participation rate..."
curl -s "https://sdmx.oecd.org/public/rest/data/OECD.ELS.SAE,DSD_LFS@DF_LFS_INDIC,/.LF_RATE..F..?startPeriod=1960&endPeriod=2024&format=csvfilewithlabels" \
  -o oecd_flf_rate.csv

echo "Done. Now run: python3 scripts/build_tidy.py"
