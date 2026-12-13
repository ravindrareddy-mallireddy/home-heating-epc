# Licensing and what is committed

- All EPC fields **other than address and postcode** are published under the Open Government Licence v3.0 (including Ordnance Survey UPRNs).
- **Address and postcode data** (address 1-3, postcode) is processed against Ordnance Survey AddressBase Premium, which incorporates Royal Mail PAF. The service allows it only for stated purposes related to the energy performance of buildings (including research and understanding the energy efficiency of buildings) and requires that you include the copyright notice when you share the data. The full notice and permitted purposes are on the service's *Licensing restrictions* page.

## How this repo handles it
- Raw EPC files are **not committed** (`data/raw/` is ignored).
- `data/clean/fact_property.csv` keeps **no address lines, no full postcode, no UPRN**. Location is reduced to the postcode **district** (for example NG17).
- If you ever publish anything containing address data, include the Ordnance Survey and Royal Mail notice from the licensing page, and check the permitted purposes first.

Contains OS data © Crown copyright and database right and Royal Mail data © Royal Mail copyright and database right, as supplied through the EPC service. Contains public sector information licensed under the Open Government Licence v3.0.
