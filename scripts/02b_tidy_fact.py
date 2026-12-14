"""Tidy fact_property.csv after cleaning (safe to run more than once).

1. Drop homes whose postcode district is not in dim_district.csv. The only one in
   the real data is NG30 (1 home); postcodes.io has no such district, so it is
   most likely a typing error on the certificate.
2. Blank annual_kwh when it is above 100,000 kWh a year or not positive. Values
   that high for a home (the maximum was over 1,000,000) are data errors and
   they skew averages. The home stays in every other count; it just has no cost.
"""
import csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
MAX_KWH = 100_000


def main():
    with open(CLEAN / "dim_district.csv", newline="") as f:
        districts = {r["district"] for r in csv.DictReader(f)}
    path = CLEAN / "fact_property.csv"
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        fields = rd.fieldnames
        rows = list(rd)
    kept, dropped, blanked = [], 0, 0
    for r in rows:
        if r["district"] not in districts:
            dropped += 1
            continue
        if r["annual_kwh"]:
            v = float(r["annual_kwh"])
            if v <= 0 or v > MAX_KWH:
                r["annual_kwh"] = ""
                blanked += 1
        kept.append(r)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)
    below = sum(r["energy_band"] in "DEFG" for r in kept)
    print(f"homes kept {len(kept)}, dropped (unknown district) {dropped}, annual_kwh blanked {blanked}")
    print(f"below band C: {below} ({below/len(kept):.1%})")


if __name__ == "__main__":
    main()
