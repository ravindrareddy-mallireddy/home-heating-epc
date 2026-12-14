# Data notes

## Cleaning rules (`scripts/02_clean_epc.py`)
- Keep postcodes in the NG area (pattern `NG` + 1-2 digits + space + digit + 2 letters).
- Keep the **latest certificate per property**: by UPRN, else by address plus postcode, ordered by lodgement time. The register holds expired and replaced certificates, so skipping this double-counts homes.
- Drop rows whose current rating is not A to G (the data contains `INVALID!` and similar values).
- Location is reduced to postcode district. Address, full postcode and UPRN are dropped (see `docs/licensing_notice.md`).
- `heating_type` is derived from `MAINHEAT_DESCRIPTION` and `MAIN_FUEL` with simple text rules. The real run gave a small `Other` share (see the results below).
- `annual_kwh` = `ENERGY_CONSUMPTION_CURRENT` (kWh/m2/year) times `TOTAL_FLOOR_AREA`.

## Cost model
- Cost = annual kWh x Ofgem unit rate, for mains-gas and electricity homes only. Oil, LPG and solid-fuel homes have no price cap and are excluded from the cost measures, so `Cost Estimate Coverage` shows how many homes the cost covers.
- Rates are the **Great Britain average Direct Debit** unit rates, not East Midlands regional ones, and **exclude standing charges**. Two periods are provided: Oct-Dec 2026 (electricity 26.32 p/kWh, gas 7.97 p/kWh) and Jan-Mar 2027 (electricity 32.69, gas 10.96). Source: Ofgem, retrieved 2026-12-13.
- EPC energy use is a **modelled** figure for standard occupancy and covers heating, hot water and lighting. It is not a measured bill, and it covers more than heating.
- The certificate's own `HEATING_COST_CURRENT` uses fuel prices from when it was lodged, so it is shown separately and is not comparable to the cap-based estimate.

## Results of the real run
- 30,678,860 certificate rows read; 677,846 had an NG postcode; 433,135 properties remain after keeping the latest certificate each. `scripts/02b_tidy_fact.py` then drops 1 home (see below), leaving 433,134.
- Energy bands: D 36.6%, C 35.8%, B 12.5%, E 11.6%, F 2.0%, A 1.1%, G 0.4%. Below C: 50.6% (219,262).
- Heating: gas boiler 84.3%, heat pump 1.7%.
- Fuel class: mains gas 85.8%, electricity 9.8%, other 4.4%.
- Tenure: owner-occupied 45.3%, unknown 19.9%, rented (social) 17.5%, rented (private) 17.2%.
- Construction age and tenure text in the real data is messy (for example "England and Wales: 1967-1975", plain years, "Pre-1900"), so the cleaner groups them into 12 age bands and 4 tenure classes.
- Cost estimate coverage: 95% of homes (the rest are oil, LPG or solid fuel).

## Tidy step (`scripts/02b_tidy_fact.py`)
- Drops the 1 home with district NG30. postcodes.io has no such district, so it is most likely a typing error on the certificate.
- Blanks `annual_kwh` when it is above 100,000 kWh a year or not positive (964 homes). The largest value was over 1,000,000, which is a data error, and values like that skewed the average cost. These homes stay in every other count; they just have no cost estimate.
- The cost chart in the report leaves out three heating groups: "None recorded" (544 homes) and the vague "Other" and "Other room heater" groups, because they are small and not meaningful.

## Limits to state in the write-up
- Only homes with an EPC are in the data. This is not the whole housing stock, and homes sold or let are over-represented.
- Some certificates are old. Conditions may have changed.
- District-level areas are large. The worst-10 ranking only includes districts with at least 200 homes.
- The data dictionary's description of `CURRENT_ENERGY_EFFICIENCY` (a cost per m2) looks inconsistent with how the field is normally used. This project uses the rating band, not that field.
