# Home heating in NG postcodes

Power BI portfolio project 2.

**Question:** Which homes near me are expensive to heat, and what would it take to fix them?

**Data**
- Domestic Energy Performance Certificates (EPC), England and Wales, from the government's *Get energy performance of buildings data* service. **You must download this yourself**: the bulk download needs a GOV.UK One Login sign-in. See `docs/data_access.md`.
- Ofgem energy price cap unit rates (typed into `data/clean/price_cap.csv` with source and date).
- Postcode-district centroids from postcodes.io (ONS data), for the map.

## Status
- [x] Reference data (districts, price cap, lookups)
- [x] Cleaning pipeline, **tested only on a small fake sample** (`tests/`)
- [x] Semantic model written (TMDL), checked statically
- [ ] **Download the EPC data** (`docs/data_access.md`)
- [ ] Run the pipeline on the real data and check the summary
- [ ] Load the model in Power BI Desktop, build pages
- [ ] One-page write-up (`docs/writeup_template.md`)

## Layout
- `scripts/` numbered pipeline: reference data, clean EPC, summarise, build model, check model, make docs
- `data/raw/` your downloaded EPC files (**not committed**: address data is under OS and Royal Mail terms)
- `data/clean/` reference tables, plus `fact_property.csv` once you run the cleaner (contains no address, full postcode or UPRN)
- `powerbi/Home_Heating.SemanticModel/` the model as TMDL text files
- `docs/` data access, licensing, data notes, DAX measures, Windows setup, write-up template
- `tests/` a FAKE sample EPC file used only to test the cleaning logic

## Run it
```bash
python3 scripts/01_reference_data.py
# download EPC files into data/raw/ first (docs/data_access.md)
python3 scripts/02_clean_epc.py
python3 scripts/03_summarise.py
python3 scripts/04_build_tmdl.py
python3 scripts/05_check_model.py
```
Before you have real data: `python3 tests/check_with_fixture.py` checks the model against what the cleaner would write.
