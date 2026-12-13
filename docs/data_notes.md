# Data notes

## Cleaning rules (`scripts/02_clean_epc.py`)
- Keep postcodes in the NG area (pattern `NG` + 1-2 digits + space + digit + 2 letters).
- Keep the **latest certificate per property**: by UPRN, else by address plus postcode, ordered by lodgement time. The register holds expired and replaced certificates, so skipping this double-counts homes.
- Drop rows whose current rating is not A to G (the data contains `INVALID!` and similar values).
- Location is reduced to postcode district. Address, full postcode and UPRN are dropped (see `docs/licensing_notice.md`).
- `heating_type` is derived from `MAINHEAT_DESCRIPTION` and `MAIN_FUEL` with simple text rules. Check the summary for a large `Other` share and tell me if so.
- `annual_kwh` = `ENERGY_CONSUMPTION_CURRENT` (kWh/m2/year) times `TOTAL_FLOOR_AREA`.

## Cost model
- Cost = annual kWh x Ofgem unit rate, for mains-gas and electricity homes only. Oil, LPG and solid-fuel homes have no price cap and are excluded from the cost measures, so `Cost Estimate Coverage` shows how many homes the cost covers.
- Rates are the **Great Britain average Direct Debit** unit rates, not East Midlands regional ones, and **exclude standing charges**. Two periods are provided: Oct-Dec 2026 (electricity 26.32 p/kWh, gas 7.97 p/kWh) and Jan-Mar 2027 (electricity 32.69, gas 10.96). Source: Ofgem, retrieved 2026-12-13.
- EPC energy use is a **modelled** figure for standard occupancy and covers heating, hot water and lighting. It is not a measured bill, and it covers more than heating.
- The certificate's own `HEATING_COST_CURRENT` uses fuel prices from when it was lodged, so it is shown separately and is not comparable to the cap-based estimate.

## Limits to state in the write-up
- Only homes with an EPC are in the data. This is not the whole housing stock, and homes sold or let are over-represented.
- Some certificates are old. Conditions may have changed.
- District-level areas are large. The worst-10 ranking only includes districts with at least 200 homes.
- The data dictionary's description of `CURRENT_ENERGY_EFFICIENCY` (a cost per m2) looks inconsistent with how the field is normally used. This project uses the rating band, not that field.
