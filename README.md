# Home heating in NG postcodes

**Live interactive version:** https://data-projects-showcase.vercel.app/heating (explore the home heating data in the browser). The code for it is in `site/`: plain HTML, CSS and JavaScript with SVG charts, no build step. Open `site/index.html` through any static server, for example `python3 -m http.server` inside that folder.

Power BI portfolio project 2.

**Question:** Which homes near me are expensive to heat, and what would it take to fix them?

**Data**
- Domestic Energy Performance Certificates (EPC), England and Wales, from the government's *Get energy performance of buildings data* service. **You must download this yourself**: the bulk download needs a GOV.UK One Login sign-in. See `docs/data_access.md`.
- Ofgem energy price cap unit rates (typed into `data/clean/price_cap.csv` with source and date).
- Postcode-district centroids from postcodes.io (ONS data), for the map.

## Result (433,134 homes with an EPC, 29 NG postcode districts)

- 50.6% of them (219,262) are rated below band C.
- Of those, 88.9% could reach band C if they did every improvement the certificate recommends.
- 84.3% heat with a gas boiler; 1.7% use a heat pump.
- Before 1900 homes: about 85% are below band C. Homes built 2007 or later: under 5%.
- The worst districts are NG32, NG33, NG23 and NG10 (about 60-70% below band C); NG1 is the best at 24%.

Report pages (screenshots in `docs/screenshots/`): Overview, Districts, Cost and age. The one-page write-up is `docs/one_page_writeup.md`, and how I built it is `docs/plan.md`.

## Status
- [x] Reference data, cleaning pipeline and semantic model (TMDL)
- [x] Real EPC download (8.34 GB) cleaned and checked: `docs/data_notes.md`
- [x] Model and 3-page report built in Power BI on the web, numbers checked against the pipeline
- [x] One-page write-up
- [x] Price cap rates checked against the Ofgem page (14 December 2026)
- [x] Cost figures use delivered energy, not primary energy (`docs/data_notes.md`)

## Layout
- `scripts/` numbered pipeline: reference data, clean EPC, summarise, build model, check model, make docs
- `data/raw/` the EPC download (**not committed**: address data is under OS and Royal Mail terms)
- `data/clean/` reference tables, plus `fact_property.csv` once you run the cleaner (contains no address, full postcode or UPRN)
- `powerbi/Home_Heating.SemanticModel/` the model as TMDL text files
- `docs/` plan, one-page write-up, data access, licensing, data notes, DAX measures, Windows setup, screenshots
- `tests/` a FAKE sample EPC file used only to test the cleaning logic

## Run it
```bash
python3 scripts/01_reference_data.py
# put the EPC download into data/raw/ first (docs/data_access.md)
python3 scripts/02_clean_epc.py
python3 scripts/02b_tidy_fact.py
python3 scripts/03_summarise.py
python3 scripts/04_build_tmdl.py
python3 scripts/05_check_model.py
```
`python3 tests/check_with_fixture.py` checks the model against a small fake sample without needing the real data.

`scripts/07_make_excel.py` packs the clean tables into one Excel workbook. I used it because Power BI on the web (free licence) cannot read local CSV files, so I uploaded the workbook to OneDrive and pointed the model at it.
