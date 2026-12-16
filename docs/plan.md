# How I built this

1. **Question.** Which homes in the NG postcodes are expensive to heat, and what would it take to fix them? I chose it because of my heating-trade background.
2. **Data.** I downloaded the domestic EPC bulk file (8.34 GB) from the government's Get energy performance of buildings data service after signing in with GOV.UK One Login. Price cap unit rates come from Ofgem (typed into `data/clean/price_cap.csv` with source and date).
3. **Cleaning** (`scripts/02_clean_epc.py`, then `scripts/02b_tidy_fact.py`). Stream every certificate file, keep NG postcodes, keep the latest certificate per property, drop invalid ratings, reduce location to postcode district (no address, full postcode or UPRN is kept), and group the messy age and tenure text. The tidy step drops one home with a district that does not exist (NG30), blanks impossible energy values (over 100,000 kWh a year) and converts the certificate's primary energy into delivered energy so it can be priced with the price cap.
4. **Checks.** `03_summarise.py` prints counts and shares; `tests/check_with_fixture.py` tests the logic on a fake sample.
5. **Model** (`04_build_tmdl.py`). A star schema: `fact_property` with `dim_district`, `dim_band` and `dim_fuel`, plus `price_cap` and a hidden `_Measures` table with 19 DAX measures (`docs/dax_measures.md`). `05_check_model.py` checks the TMDL.
6. **Getting it into Power BI.** I am on a free licence with no Desktop, so I built in Power BI on the web. It cannot read local CSVs, so `07_make_excel.py` writes one Excel workbook that I uploaded to OneDrive. I created the model from it, fixed the column types with TMDL scripting, and refreshed it.
7. **Checking the model.** DAX queries in the web editor gave 433,134 homes and 219,262 below band C, matching the pipeline.
8. **Report.** Three pages: Overview (cards, energy bands, heating types, district dropdown), Districts (ranked bar chart and table) and Cost and age (cost per home by heating type, share below C by age band). The age chart uses `age_band`, a calculated column sorted oldest first by `age_band_order`, and leaves out the 107 homes with an unknown age.
9. **Write-up.** `docs/one_page_writeup.md`.
10. **Web page.** `08_make_site_data.py` writes district totals to `site/data.js`, and `site/` shows them as an interactive map and charts in plain HTML, CSS and JavaScript.
