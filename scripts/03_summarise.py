"""Print a sanity summary of data/clean/fact_property.csv after you have run 02_clean_epc.py and 02b_tidy_fact.py.

Read the output to check the data looks right before building the report.
"""
import collections, csv, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
p = ROOT / "data" / "clean" / "fact_property.csv"
if not p.exists():
    sys.exit("data/clean/fact_property.csv not found. Run scripts/02_clean_epc.py first.")
rows = list(csv.DictReader(open(p)))
n = len(rows)
print(f"homes: {n:,}")
for col in ("energy_band", "heating_type", "fuel_class", "tenure", "lodgement_year"):
    c = collections.Counter(r[col] or "(blank)" for r in rows)
    print(f"\n{col}:", ", ".join(f"{k} {v:,} ({v/n:.1%})" for k, v in sorted(c.items(), key=lambda kv: -kv[1])[:12]))
below = sum(r["energy_band"] in "DEFG" for r in rows)
print(f"\nbelow band C: {below:,} ({below/n:.1%})")
for col in ("floor_area_m2", "annual_kwh", "epc_heating_cost_gbp", "co2_tonnes"):
    miss = sum(1 for r in rows if not r[col])
    print(f"missing {col}: {miss:,} ({miss/n:.1%})")
d = collections.Counter(r["district"] for r in rows)
print("\nhomes by district:", ", ".join(f"{k} {v:,}" for k, v in sorted(d.items(), key=lambda kv: -kv[1])))
small = [k for k, v in d.items() if v < 200]
print("districts under 200 homes (excluded from ranking):", small)
