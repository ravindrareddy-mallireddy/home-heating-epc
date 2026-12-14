"""Tidy fact_property.csv after cleaning (safe to run more than once).

1. Drop homes whose postcode district is not in dim_district.csv. The only one in
   the real data is NG30 (1 home); postcodes.io has no such district, so it is
   most likely a typing error on the certificate.
2. Keep the certificate's energy figure as primary_kwh and blank it when it is
   above 100,000 kWh a year or not positive. Values that high for a home (the
   maximum was over 1,000,000) are data errors. The home stays in every other
   count; it just has no cost.
3. Turn primary energy into delivered energy (what the meter records), because
   the price cap is a price per delivered kWh. The certificate field
   ENERGY_CONSUMPTION_CURRENT is primary energy, so electric homes looked about
   three times too expensive. annual_kwh = primary_kwh / primary energy factor.

Primary energy factors (SAP 2012 version 9.92 Table 12, SAP 10.2 Table 12):
    mains gas    1.22  /  1.130
    electricity  3.07  /  1.501
    oil and LPG  1.10  /  1.18   (approximate; these homes are not priced)
The certificates do not say which version of the method was used. I worked it
out from the data: for electric homes, CO2 per kWh of primary energy is about
0.169 (0.519/3.07) under SAP 2012 and about 0.091 (0.136/1.501) under SAP 10.2,
and the two groups separate cleanly at 0.13. Certificates lodged in 2026 follow
SAP 10.2; earlier ones follow SAP 2012. Gas homes use the lodgement year, since
the two gas ratios are too close to tell apart (a difference of about 8%).
"""
import argparse, csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
MAX_KWH = 100_000
SAP10_FROM_YEAR = 2026
ELEC_RATIO_SPLIT = 0.13  # kg CO2 per kWh of primary energy


def factor(r, primary):
    year = int(r["lodgement_year"] or 0)
    new = year >= SAP10_FROM_YEAR
    fuel = r["fuel_class"]
    if fuel == "Electricity":
        co2 = float(r["co2_tonnes"] or 0)
        if co2 > 0:
            new = co2 * 1000 / primary < ELEC_RATIO_SPLIT
        return 1.501 if new else 3.07
    if fuel == "Mains gas":
        return 1.130 if new else 1.22
    return 1.18 if new else 1.10


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clean", default=str(CLEAN))
    clean = pathlib.Path(ap.parse_args().clean)
    with open(clean / "dim_district.csv", newline="") as f:
        districts = {r["district"] for r in csv.DictReader(f)}
    path = clean / "fact_property.csv"
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        fields = list(rd.fieldnames)
        rows = list(rd)
    first_run = "primary_kwh" not in fields
    if first_run:
        fields.insert(fields.index("annual_kwh"), "primary_kwh")
        for r in rows:
            r["primary_kwh"] = r["annual_kwh"]
    kept, dropped, blanked, converted = [], 0, 0, 0
    for r in rows:
        if r["district"] not in districts:
            dropped += 1
            continue
        if r["primary_kwh"]:
            v = float(r["primary_kwh"])
            if v <= 0 or v > MAX_KWH:
                r["primary_kwh"] = ""
                blanked += 1
        if r["primary_kwh"]:
            v = float(r["primary_kwh"])
            r["annual_kwh"] = str(round(v / factor(r, v)))
            converted += 1
        else:
            r["annual_kwh"] = ""
        kept.append(r)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)
    below = sum(r["energy_band"] in "DEFG" for r in kept)
    print(f"homes kept {len(kept)}, dropped (unknown district) {dropped}, primary_kwh blanked {blanked}, converted to delivered kWh {converted}")
    print(f"below band C: {below} ({below/len(kept):.1%})")


if __name__ == "__main__":
    main()
