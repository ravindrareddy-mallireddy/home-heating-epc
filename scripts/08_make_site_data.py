"""Build site/data.js: district-level totals for the web page.

Only counts and averages per postcode district go into the file, never single certificates.
For each district (and "NG" for the whole area): homes, homes below band C, below-C homes
that could reach C, homes per band A to G, homes per heating type, homes and below-C homes
per construction age band, average estimated cost per home at the Oct-Dec 2026 price cap
(gas and electric homes with an energy figure, excluding oil/LPG/solid
fuel boilers and homes with no heating recorded), average CO2 per home, and the centroid.

Usage: python3 scripts/08_make_site_data.py [--check]
--check compares with the existing site/data.js and exits 1 if they differ.
"""
import argparse, collections, csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "site" / "data.js"
PERIOD = "Oct-Dec 2026"
UNPRICED = ("Oil/LPG/solid fuel boiler", "None recorded")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    check = ap.parse_args().check
    rate = {r["fuel_class"]: float(r["unit_rate_p_per_kwh"]) for r in csv.DictReader(open(CLEAN / "price_cap.csv")) if r["period"] == PERIOD}
    dims = {r["district"]: r for r in csv.DictReader(open(CLEAN / "dim_district.csv"))}
    groups = collections.defaultdict(list)
    for r in csv.DictReader(open(CLEAN / "fact_property.csv")):
        groups[r["district"]].append(r)
        groups["NG"].append(r)
    out = {}
    for d, rows in groups.items():
        below = [r for r in rows if r["energy_band"] in "DEFG"]
        heat = collections.Counter(r["heating_type"] for r in rows)
        age = collections.defaultdict(lambda: [0, 0])
        for r in rows:
            a = age[r["construction_age_band"]]
            a[0] += 1
            a[1] += r["energy_band"] in "DEFG"
        costs = [float(r["annual_kwh"]) * rate[r["fuel_class"]] / 100 for r in rows if r["fuel_class"] in rate and r["annual_kwh"] and r["heating_type"] not in UNPRICED]
        co2 = [float(r["co2_tonnes"]) for r in rows if r["co2_tonnes"]]
        e = {
            "n": len(rows),
            "below": len(below),
            "reach": sum(r["potential_band"] in "ABC" for r in below),
            "bands": [sum(r["energy_band"] == b for r in rows) for b in "ABCDEFG"],
            "heat": dict(heat.most_common()),
            "age": dict(age),
            "cost": round(sum(costs) / len(costs)) if costs else None,
            "co2": round(sum(co2) / len(co2), 1) if co2 else None,
        }
        if d != "NG":
            m = dims[d]
            e.update(lat=float(m["latitude"]), lon=float(m["longitude"]), las=m["local_authorities"])
        out[d] = e
    if check:
        old = json.loads(OUT.read_text().strip().removeprefix("window.DATA=").rstrip(";"))["epc"]
        diff = [k for k in set(old) | set(out) if old.get(k) != out.get(k)]
        print("site/data.js matches the clean data" if not diff else f"differs for: {sorted(diff)}")
        sys.exit(1 if diff else 0)
    OUT.write_text("window.DATA=" + json.dumps({"epc": out}, separators=(",", ":")) + ";\n")
    print(f"wrote {OUT} ({len(out) - 1} districts)")


if __name__ == "__main__":
    main()
