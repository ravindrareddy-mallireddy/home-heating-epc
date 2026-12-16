# Home heating in the NG postcodes

**Question:** Which homes in the NG postcodes are expensive to heat, and what would it take to fix them?

**Why it matters:** Heating firms, landlords and councils need to know where the least efficient homes are to target upgrades and funding. I have worked in the heating trade, so I wanted to see this for my own area.

**Data:** Domestic Energy Performance Certificates (EPC) from the government register, cleaned with Python to the latest certificate for each property: 433,134 homes across 29 NG postcode districts. Cost estimates use Ofgem price cap unit rates (retrieved 13 December 2026). The report is in Power BI with a star schema and 19 DAX measures.

## What I found

- **Half of homes are below band C:** 50.6% (219,262 homes).
- **Most could be fixed:** 88.9% of those could reach band C if they did every improvement their certificate recommends.
- **Age matters most:** about 85% of pre-1900 homes are below band C, against under 5% of homes built since 2007.
- **It varies by district:** NG32, NG33, NG23 and NG10 have about 60-70% below band C; NG1 (city centre) has 24%.
- **Heating:** 84.3% of homes use a gas boiler and only 1.7% a heat pump, so most of the area still depends on gas.
- **Cost:** at the October to December 2026 price cap a typical gas-boiler home uses about 1,300 pounds of energy a year, against about 2,200 for electric storage heating and about 1,100 for a heat pump. Across all homes with a gas or electric supply the average is about 1,320 pounds.

![Overview](screenshots/01_overview.jpg)
![Districts](screenshots/02_districts.jpg)
![Cost and age](screenshots/03_cost_and_age.jpg)

## What I would do about it

1. Start with the pre-1930 homes in the worst districts (NG32, NG33, NG23, NG10): the share below C is highest there.
2. For the below-C homes that could reach C, offer a fabric-first survey before a heating swap, because the certificates say most can get there.

## What is weak

- Only homes with an EPC are included, and homes that were sold or let are over-represented.
- Energy use is modelled for standard occupancy, not measured. It covers heating, hot water and lighting, so the cost figures are not a household bill.
- The certificates give primary energy, so I convert it to delivered energy with the official factors (gas 1.22 or 1.130, electricity 3.07 or 1.501). The certificate does not say which version of the method it used, so I worked that out from the data. For gas homes this can be out by about 8% in the year of the switch.
- Costs use Great Britain average rates without standing charges, and cover mains gas and electric homes only (95% of homes). I checked the rates against the Ofgem page on 14 December 2026.
- I removed 964 homes' energy figures that were impossible (over 100,000 kWh a year) and 1 home with a district that does not exist (NG30). The cost chart shows only the five heating types where nearly every home has a cost.
- District-level areas are large.

## Tools and skills shown

Python (streaming an 8 GB download, deduplication, text cleaning), star-schema modelling, DAX, TMDL scripting, Power BI report design, and checking report numbers against the pipeline.
