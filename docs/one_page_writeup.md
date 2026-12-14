# Home heating in the NG postcodes

**Question:** Which homes in the NG postcodes are expensive to heat, and what would it take to fix them?

**Why it matters:** Heating firms, landlords and councils need to know where the least efficient homes are to target upgrades and funding. I have worked in the heating trade, so I wanted to see this for my own area.

**Data:** Domestic Energy Performance Certificates (EPC) from the government register, cleaned with Python to the latest certificate for each property: 433,135 homes across 30 NG postcode districts. Cost estimates use Ofgem price cap unit rates (retrieved 13 December 2026). The report is in Power BI with a star schema and 18 DAX measures.

## What I found

- **Half of homes are below band C:** 50.6% (219,263 homes).
- **Most could be fixed:** 88.9% of those could reach band C if they did every improvement their certificate recommends.
- **Age matters most:** about 85% of pre-1900 homes are below band C, against under 5% of homes built since 2007.
- **It varies by district:** NG32, NG33, NG23 and NG10 have about 60-70% below band C; NG1 (city centre) has 24%.
- **Heating:** 84.3% of homes use a gas boiler and only 1.7% a heat pump, so most of the area still depends on gas.

![Overview](screenshots/01_overview.jpg)
![Districts](screenshots/02_districts.jpg)
![Cost and age](screenshots/03_cost_and_age.jpg)

## What I would do about it

1. Start with the pre-1930 homes in the worst districts (NG32, NG33, NG23, NG10): the share below C is highest there.
2. For the below-C homes that could reach C, offer a fabric-first survey before a heating swap, because the certificates say most can get there.

## What is weak

- Only homes with an EPC are included, and homes that were sold or let are over-represented.
- Energy use is modelled for standard occupancy, not measured. It covers heating, hot water and lighting.
- Costs use Great Britain average rates without standing charges, and cover mains gas and electric homes only (95% of homes).
- The cost chart shows very high figures for electric storage heating (about 6.5 thousand pounds a year) and for the 544 homes with no heating type recorded. I have not checked these against another source, so I would not quote them.
- District-level areas are large, and NG30 (1 home) is missing from my district reference table.
- The price cap rates were typed in by me from the Ofgem page, so check them before relying on the cost figures.

## Tools and skills shown

Python (streaming an 8 GB download, deduplication, text cleaning), star-schema modelling, DAX, TMDL scripting, Power BI report design, and checking report numbers against the pipeline.
