# Windows setup: build the report in Power BI Desktop

Power BI Desktop is free and runs only on Windows. A free licence is enough to build and save the report locally.

**Before this**: download the EPC data and run the pipeline (`docs/data_access.md`). `data/clean/fact_property.csv` must exist.

## 1. Load the data
Clone the repo (or copy it across, including `data\clean\`). In Desktop: **Home → Get data → Text/CSV** and load `fact_property.csv`, `dim_district.csv`, `dim_band.csv`, `dim_fuel.csv`, `price_cap.csv`. Check types: `primary_kwh` and `annual_kwh` Whole number, `floor_area_m2` and `co2_tonnes` Decimal, `latitude`/`longitude` Decimal.

## 2. Model
- Sort `dim_band[energy_band]` by `sort`. Set `dim_district[latitude]`/`[longitude]` data categories to Latitude/Longitude.
- Relationships (many-to-one, single direction): `fact_property[district]` → `dim_district[district]`; `fact_property[energy_band]` → `dim_band[energy_band]`; `fact_property[fuel_class]` → `dim_fuel[fuel_class]`.
- `price_cap` stays **unconnected**: the cost measures look it up with `LOOKUPVALUE`.

## 3. Measures
Paste each from `docs/dax_measures.md`, in order.

## 4. Check
Run `python3 scripts/03_summarise.py` and compare: `Homes` must equal the homes count, and `Share Below C` must equal the below-band-C percentage it prints. If they differ, check the column types from step 1 before going further.

## 5. Report pages (suggested)
1. **Where:** map of districts sized by `Homes`, coloured by `Share Below C`, plus a table of `District Rank by Share Below C` (top 10).
2. **What heats them:** `Heating Type Share` by `heating_type`, split by `dim_band[energy_band]`.
3. **Cost:** `Est Cost per Home` for both price periods by band, with `Cost Estimate Coverage` visible and the cost assumptions stated on the page.
4. **What it takes:** `Share of Below-C Homes That Could Reach C`, by tenure and property type.

## 6. Save and share
Save as `powerbi\Home_Heating.pbix`. Export PDF and screenshots. Do not publish anything containing address data.
