# Data notes

## Cleaning rules (`scripts/02_clean_epc.py`)
- Keep postcodes in the NG area (pattern `NG` + 1-2 digits + space + digit + 2 letters).
- Keep the **latest certificate per property**: by UPRN, else by address plus postcode, ordered by lodgement time. The register holds expired and replaced certificates, so skipping this double-counts homes.
- Drop rows whose current rating is not A to G (the data contains `INVALID!` and similar values).
- Location is reduced to postcode district. Address, full postcode and UPRN are dropped (see `docs/licensing_notice.md`).
- `heating_type` is derived from `MAINHEAT_DESCRIPTION` and `MAIN_FUEL` with simple text rules. The real run gave a small `Other` share (see the results below).
- `annual_kwh` = `ENERGY_CONSUMPTION_CURRENT` (kWh/m2/year) times `TOTAL_FLOOR_AREA`. This is still primary energy; the tidy step below converts it to delivered energy.

## Cost model
- **The energy figure is primary energy, so I convert it.** The certificate field `ENERGY_CONSUMPTION_CURRENT` (kWh per m2 per year) is primary energy, which counts the energy lost making and delivering the fuel. The price cap is a price per delivered kWh. Using primary energy directly made electric homes look about three times too expensive (electric storage came out near 6,300 pounds a year). `scripts/02b_tidy_fact.py` divides by the primary energy factor for the fuel, giving `annual_kwh` (estimated delivered energy). The original value is kept as `primary_kwh`.
- **Factors** (from Table 12 of the government's SAP specification, SAP 2012 version 9.92 and SAP 10.2): mains gas 1.22 or 1.130; electricity 3.07 or 1.501; oil and LPG about 1.10 or 1.18 (those homes are not priced).
- **Which version a certificate used.** The certificates do not say. I worked it out from the data: for electric homes, CO2 per kWh of primary energy is about 0.169 under SAP 2012 (0.519 / 3.07) and about 0.091 under SAP 10.2 (0.136 / 1.501). Certificates lodged before 2026 sit at 0.169 and those lodged in 2026 at 0.093, so I use the SAP 10.2 factors for 2026 certificates, and for any electric home whose own ratio is below 0.13. Gas homes use the lodgement year, because the two gas ratios are too close to separate (the factors differ by about 8%).
- **Cost** = delivered kWh x Ofgem unit rate, for mains-gas and electricity homes only. Oil, LPG and solid-fuel homes have no price cap and are left out, so `Cost Estimate Coverage` shows how many homes the cost covers (95%). The web page and Tableau also leave out oil/LPG/solid fuel boilers and homes with no heating recorded when the certificate lists gas or electricity as the fuel (2,394 homes). The Power BI measures do not, so they show £1,323 where the other two show £1,318.
- **Rates** are the Great Britain average Direct Debit unit rates, not East Midlands ones, and exclude standing charges: Oct-Dec 2026 electricity 26.32 p/kWh and gas 7.97; Jan-Mar 2027 electricity 32.69 and gas 10.96. I checked all four rates and the standing charges against the Ofgem page on 14 December 2026 and they match. Gas includes 5% VAT; electricity has no VAT until 30 June 2027.
- The certificate's energy figure covers heating, hot water and lighting. It is a modelled figure for standard occupancy, not a measured bill.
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
- Blanks the energy figure when the primary value is above 100,000 kWh a year or not positive (964 homes). The largest value was over 1,000,000, which is a data error, and values like that skewed the average cost. These homes stay in every other count; they just have no cost estimate.
- Converts primary energy to delivered energy (see the cost model above). Running the script again gives the same result.
- The cost chart in the report shows only the five heating types where almost every home has a cost: gas boiler, electric room heater, electric storage, heat pump and gas room heater. It leaves out "Community scheme" (47% of homes priced), "Oil/LPG/solid fuel boiler" (12% priced) and the small, vague groups "None recorded", "Other" and "Other room heater".

## Limits to state in the write-up
- Only homes with an EPC are in the data. This is not the whole housing stock, and homes sold or let are over-represented.
- Some certificates are old. Conditions may have changed.
- District-level areas are large. The worst-10 ranking only includes districts with at least 200 homes.
- The data dictionary's description of `CURRENT_ENERGY_EFFICIENCY` (a cost per m2) looks inconsistent with how the field is normally used. This project uses the rating band, not that field.
