# DAX measures (copy and paste)

Generated from the TMDL model, so it matches `powerbi/`. In Power BI Desktop choose **Home → New measure**, paste one block, press Enter.
**Create them in the order shown**: later measures use earlier ones. Then set Format and Display folder from the line under each block.

## Homes

```dax
Homes = COUNTROWS(fact_property)
```
- Format: `#,0`  |  Display folder: Homes  |  Properties with an EPC, latest certificate per property. Only homes that have a certificate are counted.

## Homes Below C

```dax
Homes Below C = CALCULATE([Homes], dim_band[below_c] = 1)
```
- Format: `#,0`  |  Display folder: Homes  |  Current band D, E, F or G.

## Share Below C

```dax
Share Below C = DIVIDE([Homes Below C], [Homes])
```
- Format: `0.0%`  |  Display folder: Homes

## Share Below C (min 200 homes)

```dax
Share Below C (min 200 homes) = IF([Homes] >= 200, [Share Below C])
```
- Format: `0.0%`  |  Display folder: Ranking  |  Blank for areas with fewer than 200 homes so small areas do not top the ranking.

## District Rank by Share Below C

```dax
District Rank by Share Below C = IF(NOT ISBLANK([Share Below C (min 200 homes)]), RANKX(ALL(dim_district[district]), [Share Below C (min 200 homes)], , DESC, DENSE))
```
- Format: `0`  |  Display folder: Ranking  |  1 = highest share of homes below band C. Blank for districts with fewer than 200 homes.

## Homes Below C That Could Reach C

```dax
Homes Below C That Could Reach C = CALCULATE([Homes], dim_band[below_c] = 1, fact_property[potential_band] IN {"A", "B", "C"})
```
- Format: `#,0`  |  Display folder: What it takes  |  Homes below C whose EPC potential rating after recommended improvements is C or better.

## Share of Below-C Homes That Could Reach C

```dax
Share of Below-C Homes That Could Reach C = DIVIDE([Homes Below C That Could Reach C], [Homes Below C])
```
- Format: `0.0%`  |  Display folder: What it takes

## Heating Type Share

```dax
Heating Type Share = DIVIDE([Homes], CALCULATE([Homes], ALL(fact_property[heating_type])))
```
- Format: `0.0%`  |  Display folder: Heating

## Average Floor Area (m2)

```dax
Average Floor Area (m2) = AVERAGE(fact_property[floor_area_m2])
```
- Format: `0`  |  Display folder: Homes

## Annual kWh

```dax
Annual kWh = SUM(fact_property[annual_kwh])
```
- Format: `#,0`  |  Display folder: Cost  |  Estimated delivered energy (heating, hot water and lighting): the certificate's modelled primary energy times floor area, divided by the primary energy factor for the fuel (scripts/02b_tidy_fact.py).

## Homes With Cost Estimate

```dax
Homes With Cost Estimate = CALCULATE([Homes], dim_fuel[fuel_class] IN {"Mains gas", "Electricity"}, fact_property[annual_kwh] <> BLANK())
```
- Format: `#,0`  |  Display folder: Cost  |  Homes on mains gas or electricity with a modelled kWh figure. Oil, LPG and solid-fuel homes have no price cap and are excluded.

## Cost Estimate Coverage

```dax
Cost Estimate Coverage = DIVIDE([Homes With Cost Estimate], [Homes])
```
- Format: `0.0%`  |  Display folder: Cost

## Est Annual Cost Oct-Dec 2026 Cap (GBP)

```dax
Est Annual Cost Oct-Dec 2026 Cap (GBP) = SUMX(VALUES(dim_fuel[fuel_class]), [Annual kWh] * LOOKUPVALUE(price_cap[unit_rate_p_per_kwh], price_cap[period], "Oct-Dec 2026", price_cap[fuel_class], dim_fuel[fuel_class]) / 100)
```
- Format: `£#,0`  |  Display folder: Cost  |  Unit rates only (no standing charge), GB-average Direct Debit rates from Ofgem. A modelled cost, not a bill.

## Est Annual Cost Jan-Mar 2027 Cap (GBP)

```dax
Est Annual Cost Jan-Mar 2027 Cap (GBP) = SUMX(VALUES(dim_fuel[fuel_class]), [Annual kWh] * LOOKUPVALUE(price_cap[unit_rate_p_per_kwh], price_cap[period], "Jan-Mar 2027", price_cap[fuel_class], dim_fuel[fuel_class]) / 100)
```
- Format: `£#,0`  |  Display folder: Cost  |  Same method with the cap announced for Jan-Mar 2027.

## Est Cost per Home Oct-Dec 2026 Cap (GBP)

```dax
Est Cost per Home Oct-Dec 2026 Cap (GBP) = DIVIDE([Est Annual Cost Oct-Dec 2026 Cap (GBP)], [Homes With Cost Estimate])
```
- Format: `£#,0`  |  Display folder: Cost

## Est Cost per Home Jan-Mar 2027 Cap (GBP)

```dax
Est Cost per Home Jan-Mar 2027 Cap (GBP) = DIVIDE([Est Annual Cost Jan-Mar 2027 Cap (GBP)], [Homes With Cost Estimate])
```
- Format: `£#,0`  |  Display folder: Cost

## Est Cost per Home Label

```dax
Est Cost per Home Label = FORMAT([Est Cost per Home Oct-Dec 2026 Cap (GBP)], "£#,0")
```
- Format: none (text measure)  |  Display folder: Cost  |  Text version of the cost per home, so the card shows the full figure instead of a rounded 1K.

## EPC Stated Heating Cost per Home (GBP)

```dax
EPC Stated Heating Cost per Home (GBP) = AVERAGE(fact_property[epc_heating_cost_gbp])
```
- Format: `£#,0`  |  Display folder: Cost  |  The heating cost printed on the certificate, based on fuel prices when it was lodged, so it is not comparable to the cap-based estimate.

## CO2 per Home (tonnes)

```dax
CO2 per Home (tonnes) = AVERAGE(fact_property[co2_tonnes])
```
- Format: `0.0`  |  Display folder: Homes  |  Average over homes whose certificate has a CO2 figure.
