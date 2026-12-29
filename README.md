# Home heating in NG postcodes

**Question:** Which homes in the NG postcodes are expensive to heat, and what would it take to fix them?

**Live interactive version:** https://home-heating-ng-postcodes.vercel.app (pick a district on the map to filter every chart).

**Tableau Public version:** https://public.tableau.com/views/HomeheatinginNGpostcodesupgradestobandC/NGhomeheating
It is one dashboard on where upgrades to band C would reach the most homes: a district map with a city inset, a ranked bar chart, a table by building age and tenure, and filters for age, heating type and tenure. It loads counts and sums by district, age, tenure and heating type, built by `tableau/make_extract.py`, and no per-home rows.

![Overview page of the Power BI report](docs/screenshots/01_overview.jpg)

## What I found (433,134 homes with an EPC, 29 NG postcode districts)

- **Half are below band C:** 50.6% (219,262 homes) are rated D to G.
- **Most could reach band C:** 88.9% of those could get there with every improvement their certificate recommends.
- **Older homes do worse:** about 85% of homes built before 1900 are below band C, against 4% of homes built from 2007.
- **It varies by district:** NG32, NG33, NG23 and NG10 have the highest share below band C (60-70%); NG1 (city centre) has 24%. By number of homes that could reach band C, NG5, NG9 and NG17 come first.
- **Gas dominates:** 84.3% heat with a gas boiler and 1.7% with a heat pump.
- **Cost:** at the October to December 2026 price cap the modelled energy cost is about £1,300 a year for a gas-boiler home, £2,200 for electric storage heating and £1,100 for a heat pump. The average across gas and electric homes is about £1,320.

The one-page write-up with recommendations is [`docs/one_page_writeup.md`](docs/one_page_writeup.md).

## Data
- **Domestic Energy Performance Certificates** (England and Wales) from the government's *Get energy performance of buildings data* service: 30.7 million certificate rows, an 8.34 GB download that needs a GOV.UK One Login sign-in ([`docs/data_access.md`](docs/data_access.md)).
- **Ofgem price cap unit rates** for Oct-Dec 2026 and Jan-Mar 2027, typed into `data/clean/price_cap.csv` with source and date.
- **Postcode-district centroids** from postcodes.io (ONS data), for the map.

## Method
1. **Clean in Python** (`scripts/02_clean_epc.py`): stream the zip, keep NG postcodes, keep the latest certificate per property (the register also holds replaced ones), drop invalid ratings, cut location down to postcode district and group the messy age and tenure text.
2. **Tidy** (`scripts/02b_tidy_fact.py`): drop 1 home in a district that does not exist (NG30), blank 964 impossible energy values (over 100,000 kWh a year), and convert the certificate's *primary* energy to *delivered* energy with the official SAP factors so it can be priced at the price cap. Without this step, electric homes came out about three times too expensive.
3. **Model** (`scripts/04_build_tmdl.py`): a star schema written as TMDL, with `fact_property`, district, band and fuel dimensions, an unconnected price cap table and 19 DAX measures ([`docs/dax_measures.md`](docs/dax_measures.md)).
4. **Check**: `scripts/05_check_model.py` checks the TMDL against the CSVs, and DAX queries in Power BI gave the same 433,134 homes and 219,262 below band C as the pipeline.
5. **Report**: three Power BI pages (Overview, Districts, Cost and age), built in Power BI on the web on a free licence. The steps are in [`docs/plan.md`](docs/plan.md), and every cleaning rule is in [`docs/data_notes.md`](docs/data_notes.md).

## Limits
- Only homes with an EPC are included, and homes that have been sold or let are over-represented.
- Energy use is modelled for standard occupancy, not metered, and covers heating, hot water and lighting. The cost is not a household bill.
- Costs use Great Britain average Direct Debit unit rates without standing charges, and cover mains-gas and electric homes only (95% of homes). Oil, LPG and solid fuel boilers and homes with no heating recorded are not priced. The Power BI report was built before that second rule and shows an average of £1,323 where the web page and Tableau show £1,318.
- The certificates do not say which version of the SAP method they used, so I inferred it from the data. For gas homes this can be out by about 8% around the switch.
- Postcode districts are large areas.

## Licence and credits
Contains public sector information licensed under the Open Government Licence v3.0. Contains OS data © Crown copyright and database right, Royal Mail data © Royal Mail copyright and database right and National Statistics data © Crown copyright and database right.

## Layout
- `scripts/` numbered pipeline: reference data, clean, tidy, summarise, build model, check model, make docs, Excel workbook, site data
- `data/raw/` the EPC download (**not committed**: address and postcode data is under Ordnance Survey and Royal Mail terms, see [`docs/licensing_notice.md`](docs/licensing_notice.md))
- `data/clean/` reference tables and `fact_property.csv` (one row per home: no address, full postcode or UPRN, location is the postcode district only)
- `tableau/` the script that builds the Tableau data, and the source and limits text
- `powerbi/` the semantic model as TMDL text files, and the report theme
- `site/` the live page: plain HTML, CSS and JavaScript with SVG charts, no build step. `site/data.js` holds district totals only.
- `docs/` write-up, plan, data notes, DAX measures, data access, licensing, Windows setup, screenshots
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
python3 scripts/08_make_site_data.py
```
`python3 tests/check_with_fixture.py` runs the cleaner on a small fake sample and checks the model against it, without the real data.

`scripts/07_make_excel.py` packs the clean tables into one Excel workbook (needs `openpyxl`). Power BI on the web cannot read local CSV files, so I uploaded the workbook to OneDrive and built the model from it. To serve the site locally, run `python3 -m http.server` inside `site/`.
