"""Clean the domestic EPC bulk download for NG postcodes.

Input: the CSV files (or zips of CSVs) you downloaded from the Get Energy Performance of Buildings
Data service, placed in data/raw/. Column names follow the service's domestic data dictionary.

Steps:
1. Keep rows whose POSTCODE is in the NG area.
2. Keep the latest certificate per property (UPRN, else address + postcode), by lodgement time.
3. Derive heating_type, fuel_class and annual_kwh.
4. Write ONLY non-address fields to data/clean/fact_property.csv. Full postcode, address lines and
   UPRN are dropped, because address data is covered by Ordnance Survey / Royal Mail terms.

Usage: python3 scripts/02_clean_epc.py [--raw DIR] [--out DIR]
"""
import argparse, csv, glob, io, pathlib, re, sys, zipfile, collections

ROOT = pathlib.Path(__file__).resolve().parent.parent
NG = re.compile(r"^(NG\d{1,2})\s*(\d)[A-Z]{2}$")
NEEDED = ["CERTIFICATE_NUMBER", "POSTCODE", "CURRENT_ENERGY_RATING", "POTENTIAL_ENERGY_RATING", "PROPERTY_TYPE",
          "BUILT_FORM", "CONSTRUCTION_AGE_BAND", "TENURE", "MAINHEAT_DESCRIPTION", "MAIN_FUEL",
          "TOTAL_FLOOR_AREA", "ENERGY_CONSUMPTION_CURRENT", "HEATING_COST_CURRENT", "CO2_EMISSIONS_CURRENT",
          "LODGEMENT_DATE"]
OPTIONAL = ["UPRN", "ADDRESS", "ADDRESS1", "LODGEMENT_DATETIME"]
BANDS = "ABCDEFG"


def heating_type(desc, fuel):
    d, f = (desc or "").lower(), (fuel or "").lower()
    if "heat pump" in d: return "Heat pump"
    if "community" in d or "district" in d: return "Community scheme"
    if "no system" in d or d.strip() in ("", "none"): return "None recorded"
    if "storage heater" in d or "electric underfloor" in d or "ceiling" in d: return "Electric storage/direct"
    if "boiler" in d:
        if "mains gas" in d or "mains gas" in f: return "Gas boiler"
        if any(k in d or k in f for k in ("oil", "lpg", "bottled", "coal", "wood", "anthracite", "smokeless", "biomass", "solid")): return "Oil/LPG/solid fuel boiler"
        if "electric" in d: return "Electric boiler"
        return "Other boiler"
    if "room heater" in d:
        return "Gas room heater" if "gas" in d else "Electric room heater" if "electric" in d else "Other room heater"
    if "electric" in d: return "Electric storage/direct"
    if "gas" in d: return "Gas boiler"
    return "Other"


def fuel_class(fuel, desc):
    t = f"{fuel or ''} {desc or ''}".lower()
    if "mains gas" in t: return "Mains gas"
    if "electric" in t: return "Electricity"
    return "Other"


AGE_EDGES = [(1900, "Before 1900"), (1930, "1900-1929"), (1950, "1930-1949"), (1967, "1950-1966"), (1976, "1967-1975"),
             (1983, "1976-1982"), (1991, "1983-1990"), (1996, "1991-1995"), (2003, "1996-2002"), (2007, "2003-2006")]


def age_band(v):
    """Map the mixed formats in the download (ranges, single years, Pre-1900, onwards) to one set of bands."""
    t = (v or "").replace("England and Wales:", "").strip().lower()
    if not t: return "Unknown"
    if t.startswith(("pre", "before")): return "Before 1900"
    if t.startswith("post") or "onwards" in t: return "2007 onwards"
    m = re.match(r"^(\d{4})(?:-(\d{4}))?$", t)
    if not m: return "Unknown"
    y = int(m.group(1))
    if y > 2026: return "Unknown"
    for edge, label in AGE_EDGES:
        if y < edge: return label
    return "2007 onwards"


def tenure_class(v):
    t = (v or "").strip().lower()
    return t if t in ("owner-occupied", "rented (social)", "rented (private)") else "unknown"


def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def reader(fh):
    """DictReader with upper-case headers: the real download uses lower-case names."""
    rd = csv.reader(fh)
    names = [h.strip().upper() for h in next(rd, [])]
    rows = (dict(zip(names, r)) for r in rd)
    return names, rows


def rows_from(raw):
    files = sorted(glob.glob(str(raw / "**" / "*.csv"), recursive=True)) + sorted(glob.glob(str(raw / "**" / "*.zip"), recursive=True))
    if not files:
        sys.exit(f"No CSV or ZIP files found in {raw}. See docs/data_access.md.")
    for f in files:
        if f.endswith(".zip"):
            z = zipfile.ZipFile(f)
            for n in z.namelist():
                if n.lower().endswith(".csv"):
                    yield f"{f}:{n}", reader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig", newline=""))
        else:
            yield f, reader(open(f, encoding="utf-8-sig", newline=""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "data" / "raw"))
    ap.add_argument("--out", default=str(ROOT / "data" / "clean"))
    a = ap.parse_args()
    raw, out = pathlib.Path(a.raw), pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    best, stats = {}, collections.Counter()
    for name, (fieldnames, rd) in rows_from(raw):
        print("reading", name, flush=True)
        missing = [c for c in NEEDED if c not in fieldnames]
        if missing:
            print(f"skipping {name}: missing columns {missing}", file=sys.stderr)
            stats["files_skipped"] += 1
            continue
        for r in rd:
            stats["rows_read"] += 1
            m = NG.match((r["POSTCODE"] or "").upper().strip())
            if not m:
                continue
            stats["rows_ng"] += 1
            key = (r.get("UPRN") or "").strip() or f"{(r.get('ADDRESS') or r.get('ADDRESS1') or '').upper()}|{r['POSTCODE'].upper()}"
            stamp = r.get("LODGEMENT_DATETIME") or r["LODGEMENT_DATE"] or ""
            if key not in best or stamp > best[key][0]:
                best[key] = (stamp, m.group(1), r)
    stats["certificates_ng"] = stats["rows_ng"]
    stats["properties_ng"] = len(best)
    rows, dropped_band = [], 0
    for stamp, district, r in sorted(best.values(), key=lambda t: t[2]["CERTIFICATE_NUMBER"]):
        band, pot = r["CURRENT_ENERGY_RATING"].strip().upper(), r["POTENTIAL_ENERGY_RATING"].strip().upper()
        if band not in BANDS:
            dropped_band += 1
            continue
        area, kwh_m2 = to_float(r["TOTAL_FLOOR_AREA"]), to_float(r["ENERGY_CONSUMPTION_CURRENT"])
        fc = fuel_class(r["MAIN_FUEL"], r["MAINHEAT_DESCRIPTION"])
        rows.append([len(rows) + 1, district, band, pot if pot in BANDS else "", r["PROPERTY_TYPE"], r["BUILT_FORM"],
                     age_band(r["CONSTRUCTION_AGE_BAND"]), tenure_class(r["TENURE"]), heating_type(r["MAINHEAT_DESCRIPTION"], r["MAIN_FUEL"]), fc,
                     area if area and area > 0 else "", round(area * kwh_m2) if area and area > 0 and kwh_m2 and kwh_m2 > 0 else "",
                     to_float(r["HEATING_COST_CURRENT"]) or "", to_float(r["CO2_EMISSIONS_CURRENT"]) or "",
                     stamp[:4]])
    with open(out / "fact_property.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["property_id", "district", "energy_band", "potential_band", "property_type", "built_form",
                    "construction_age_band", "tenure", "heating_type", "fuel_class", "floor_area_m2", "annual_kwh",
                    "epc_heating_cost_gbp", "co2_tonnes", "lodgement_year"])
        w.writerows(rows)
    print(dict(stats), "bad_band_dropped:", dropped_band, "fact rows:", len(rows))


if __name__ == "__main__":
    main()
