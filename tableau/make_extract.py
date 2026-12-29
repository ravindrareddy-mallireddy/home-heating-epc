"""Build the only fact file that goes to Tableau Public: counts and sums, no per-home rows."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
f = pd.read_csv(ROOT / "data/clean/fact_property.csv")
rates = pd.read_csv(ROOT / "data/clean/price_cap.csv").set_index(["period", "fuel_class"]).unit_rate_p_per_kwh

below = f.energy_band.isin(list("DEFG"))
f["homes"] = 1
f["homes_below_c"] = below.astype(int)
f["homes_could_reach_c"] = (below & f.potential_band.isin(list("ABC"))).astype(int)
# Oil, LPG and solid fuel boilers and unrecorded systems are not priced, whatever fuel the certificate lists.
unpriced = f.heating_type.isin(["Oil/LPG/solid fuel boiler", "None recorded"])
priced = f.fuel_class.isin(["Mains gas", "Electricity"]) & f.annual_kwh.notna() & ~unpriced
f["homes_costed"] = priced.astype(int)
for col, period in [("cost_oct_dec_2026", "Oct-Dec 2026"), ("cost_jan_mar_2027", "Jan-Mar 2027")]:
    rate = f.fuel_class.map({c: rates[(period, c)] for c in ["Mains gas", "Electricity"]})
    f[col] = (f.annual_kwh * rate / 100).where(priced, 0)

keys = ["district", "construction_age_band", "tenure", "heating_type"]
vals = ["homes", "homes_below_c", "homes_could_reach_c", "homes_costed", "cost_oct_dec_2026", "cost_jan_mar_2027"]
f["tenure"] = f.tenure.str[0].str.upper() + f.tenure.str[1:]
agg = f.groupby(keys, dropna=False, as_index=False)[vals].sum()

assert all(agg[v].sum().round(0) == f[v].sum().round(0) for v in vals)
for k in ["district", "tenure"]:
    assert (agg.groupby(k)[vals[:4]].sum() == f.groupby(k)[vals[:4]].sum()).all().all()
agg[vals[-2:]] = agg[vals[-2:]].round(2).where(agg.homes_costed > 0)  # blank, not zero, when unpriced
order = ["Before 1900", "1900-1929", "1930-1949", "1950-1966", "1967-1975", "1976-1982",
         "1983-1990", "1991-1995", "1996-2002", "2003-2006", "2007 onwards", "Unknown"]
agg["age_order"] = agg.construction_age_band.map({a: i for i, a in enumerate(order, 1)})
assert agg.age_order.notna().all()
agg.to_csv(ROOT / "tableau/epc_district_summary.csv", index=False)

def show(name, d):
    h, b, c, n = d.homes.sum(), d.homes_below_c.sum(), d.homes_could_reach_c.sum(), d.homes_costed.sum()
    print(f"{name}: homes {h:,} below {b:,} ({b/h:.2%}) reach {c:,} ({c/b:.2%} of below) costed {n:,} "
          f"cost/home oct £{d.cost_oct_dec_2026.sum()/n:,.2f} jan £{d.cost_jan_mar_2027.sum()/n:,.2f}")

print("rows", len(agg))
show("ALL", agg)
for k in ["district", "tenure", "construction_age_band", "heating_type"]:
    g = agg.groupby(k)[vals].sum()
    g["share_below"] = g.homes_below_c / g.homes
    g["cost"] = g.cost_oct_dec_2026 / g.homes_costed
    print(g.sort_values("homes_could_reach_c", ascending=False)[["homes", "homes_below_c", "homes_could_reach_c", "share_below", "cost"]].round(3).head(12).to_string())
for k, v in [("district", "NG17"), ("tenure", "Rented (private)")]:
    show(v, agg[agg[k] == v])
