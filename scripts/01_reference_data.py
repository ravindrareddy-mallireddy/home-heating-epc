"""Build reference tables that need no sign-in.

- dim_district.csv: NG1..NG34 postcode-district centroids from postcodes.io (ONS data, OGL).
- price_cap.csv: Ofgem energy price cap unit rates, typed from Ofgem's published page (see source column).
- dim_band.csv and dim_fuel.csv: small fixed lookups (band D to G count as 'below C').
"""
import csv, json, pathlib, time, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "clean"
OUT.mkdir(parents=True, exist_ok=True)

# Ofgem, "Energy price cap unit rates and standing charges", Direct Debit, Great Britain average.
# Retrieved 2026-12-13 from https://www.ofgem.gov.uk/your-energy-supply/your-energy-bill/energy-price-cap-unit-rates-and-standing-charges
PRICE_CAP = [
    # period, fuel_class, unit_rate_p_per_kwh, standing_charge_p_per_day
    ("Oct-Dec 2026", "Electricity", 26.32, 54.83),
    ("Oct-Dec 2026", "Mains gas", 7.97, 29.68),
    ("Jan-Mar 2027", "Electricity", 32.69, 54.77),
    ("Jan-Mar 2027", "Mains gas", 10.96, 29.65),
]


def outcode(code, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(f"https://api.postcodes.io/outcodes/{code}", timeout=30) as r:
                return json.loads(r.read())["result"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (i + 1))
        except OSError:
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"could not look up {code}")


def main():
    rows = []
    for n in range(1, 35):
        code = f"NG{n}"
        r = outcode(code)
        if r:
            rows.append([code, round(r["latitude"], 5), round(r["longitude"], 5), "; ".join(r.get("admin_district") or [])])
        else:
            print("no such district:", code)
    with open(OUT / "dim_district.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["district", "latitude", "longitude", "local_authorities"])
        w.writerows(rows)
    with open(OUT / "price_cap.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["period", "fuel_class", "unit_rate_p_per_kwh", "standing_charge_p_per_day", "source", "retrieved"])
        for p, fc, u, s in PRICE_CAP:
            w.writerow([p, fc, u, s, "Ofgem price cap page, Direct Debit, GB average", "2026-12-13"])
    BANDS = "ABCDEFG"
    with open(OUT / "dim_band.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["energy_band", "sort", "below_c"])
        w.writerows((b, i, int(b in "DEFG")) for i, b in enumerate(BANDS, 1))
    with open(OUT / "dim_fuel.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["fuel_class"]); w.writerows([["Mains gas"], ["Electricity"], ["Other"]])
    print(len(rows), "districts written")


if __name__ == "__main__":
    main()
