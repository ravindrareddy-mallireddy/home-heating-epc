"""Write the semantic model as TMDL files under powerbi/Home_Heating.SemanticModel."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from tmdl_lib import Model

ROOT = pathlib.Path(__file__).resolve().parent.parent
m = Model(ROOT / "powerbi", "Home_Heating")
I, S, D = "int64", "string", "double"
MI, MT, MN = "Int64.Type", "type text", "type number"

fact_cols = [("property_id", I, MI), ("district", S, MT), ("energy_band", S, MT), ("potential_band", S, MT),
             ("property_type", S, MT), ("built_form", S, MT), ("construction_age_band", S, MT), ("tenure", S, MT),
             ("heating_type", S, MT), ("fuel_class", S, MT), ("floor_area_m2", D, MN), ("primary_kwh", I, MI), ("annual_kwh", I, MI),
             ("epc_heating_cost_gbp", D, MN), ("co2_tonnes", D, MN), ("lodgement_year", I, MI)]
visible = {"property_type", "built_form", "construction_age_band", "tenure", "heating_type", "lodgement_year", "potential_band"}
AGE = "fact_property[construction_age_band]"
# Power BI will not sort a column by a calculated column built from it, so age_band copies the band and sorts by age_band_order.
age_cols = [("age_band_order", I, f'IF({AGE} = "Before 1900", 1899, IFERROR(VALUE(LEFT({AGE}, 4)), 9999))',
             "Sort order for construction_age_band: first year of the band, Before 1900 first, Unknown last."),
            ("age_band", S, AGE, "Construction age band, sorted oldest first. Use this on chart axes.")]
m.csv_table("fact_property", "fact_property.csv", fact_cols,
            hidden_cols={c for c, _, _ in fact_cols if c not in visible} | {"age_band_order"},
            sorts={"age_band": "age_band_order"}, calc_cols=age_cols)
m.csv_table("dim_district", "dim_district.csv", [("district", S, MT), ("latitude", D, MN), ("longitude", D, MN), ("local_authorities", S, MT)],
            keys={"district"}, categories={"latitude": "Latitude", "longitude": "Longitude"},
            formats={"latitude": "0.00000", "longitude": "0.00000"})
m.csv_table("dim_band", "dim_band.csv", [("energy_band", S, MT), ("sort", I, MI), ("below_c", I, MI)],
            keys={"energy_band"}, sorts={"energy_band": "sort"}, hidden_cols={"sort"})
m.csv_table("dim_fuel", "dim_fuel.csv", [("fuel_class", S, MT)], keys={"fuel_class"})
m.csv_table("price_cap", "price_cap.csv", [("period", S, MT), ("fuel_class", S, MT), ("unit_rate_p_per_kwh", D, MN),
                                           ("standing_charge_p_per_day", D, MN), ("source", S, MT), ("retrieved", S, MT)])

F = "fact_property"
def cost(period):
    return (f'SUMX(VALUES(dim_fuel[fuel_class]), [Annual kWh] * LOOKUPVALUE(price_cap[unit_rate_p_per_kwh], '
            f'price_cap[period], "{period}", price_cap[fuel_class], dim_fuel[fuel_class]) / 100)')
GE = 'dim_fuel[fuel_class] IN {"Mains gas", "Electricity"}, fact_property[annual_kwh] <> BLANK()'
m.measures_table([
 ("Homes", f"COUNTROWS({F})", "#,0", "Homes", "Properties with an EPC, latest certificate per property. Only homes that have a certificate are counted."),
 ("Homes Below C", "CALCULATE([Homes], dim_band[below_c] = 1)", "#,0", "Homes", "Current band D, E, F or G."),
 ("Share Below C", "DIVIDE([Homes Below C], [Homes])", "0.0%", "Homes", None),
 ("Share Below C (min 200 homes)", "IF([Homes] >= 200, [Share Below C])", "0.0%", "Ranking", "Blank for areas with fewer than 200 homes so small areas do not top the ranking."),
 ("District Rank by Share Below C", "IF(NOT ISBLANK([Share Below C (min 200 homes)]), RANKX(ALL(dim_district[district]), [Share Below C (min 200 homes)], , DESC, DENSE))", "0", "Ranking", "1 = highest share of homes below band C. Blank for districts with fewer than 200 homes."),
 ("Homes Below C That Could Reach C", 'CALCULATE([Homes], dim_band[below_c] = 1, fact_property[potential_band] IN {"A", "B", "C"})', "#,0", "What it takes", "Homes below C whose EPC potential rating after recommended improvements is C or better."),
 ("Share of Below-C Homes That Could Reach C", "DIVIDE([Homes Below C That Could Reach C], [Homes Below C])", "0.0%", "What it takes", None),
 ("Heating Type Share", f"DIVIDE([Homes], CALCULATE([Homes], ALL({F}[heating_type])))", "0.0%", "Heating", None),
 ("Average Floor Area (m2)", f"AVERAGE({F}[floor_area_m2])", "0", "Homes", None),
 ("Annual kWh", f"SUM({F}[annual_kwh])", "#,0", "Cost", "Estimated delivered energy (heating, hot water and lighting): the certificate's modelled primary energy times floor area, divided by the primary energy factor for the fuel (scripts/02b_tidy_fact.py)."),
 ("Homes With Cost Estimate", f"CALCULATE([Homes], {GE})", "#,0", "Cost", "Homes on mains gas or electricity with a modelled kWh figure. Oil, LPG and solid-fuel homes have no price cap and are excluded."),
 ("Cost Estimate Coverage", "DIVIDE([Homes With Cost Estimate], [Homes])", "0.0%", "Cost", None),
 ("Est Annual Cost Oct-Dec 2026 Cap (GBP)", cost("Oct-Dec 2026"), "£#,0", "Cost", "Unit rates only (no standing charge), GB-average Direct Debit rates from Ofgem. A modelled cost, not a bill."),
 ("Est Annual Cost Jan-Mar 2027 Cap (GBP)", cost("Jan-Mar 2027"), "£#,0", "Cost", "Same method with the cap announced for Jan-Mar 2027."),
 ("Est Cost per Home Oct-Dec 2026 Cap (GBP)", "DIVIDE([Est Annual Cost Oct-Dec 2026 Cap (GBP)], [Homes With Cost Estimate])", "£#,0", "Cost", None),
 ("Est Cost per Home Jan-Mar 2027 Cap (GBP)", "DIVIDE([Est Annual Cost Jan-Mar 2027 Cap (GBP)], [Homes With Cost Estimate])", "£#,0", "Cost", None),
 ("Est Cost per Home Label", 'FORMAT([Est Cost per Home Oct-Dec 2026 Cap (GBP)], "£#,0")', None, "Cost", "Text version of the cost per home, so the card shows the full figure instead of a rounded 1K."),
 ("EPC Stated Heating Cost per Home (GBP)", f"AVERAGE({F}[epc_heating_cost_gbp])", "£#,0", "Cost", "The heating cost printed on the certificate, based on fuel prices when it was lodged, so it is not comparable to the cap-based estimate."),
 ("CO2 per Home (tonnes)", f"AVERAGE({F}[co2_tonnes])", "0.0", "Homes", "Average over homes whose certificate has a CO2 figure."),
])
m.finish([
    ("fact_to_dim_district", f"{F}.district", "dim_district.district"),
    ("fact_to_dim_band", f"{F}.energy_band", "dim_band.energy_band"),
    ("fact_to_dim_fuel", f"{F}.fuel_class", "dim_fuel.fuel_class"),
], "C:\\path\\to\\home-heating-epc\\data\\clean\\")
print("written", ", ".join(m.tables))
