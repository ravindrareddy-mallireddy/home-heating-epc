"""Build powerbi/Home_Heating_data.xlsx: one workbook with every table, for upload to Power BI Web.

Power BI Web turns one uploaded workbook into one semantic model, so all tables go in one file.
Each sheet holds an Excel Table (required for the import). Needs openpyxl (not in the standard library).
Uses write-only mode because fact_property has about 433,000 rows.
"""
import csv, pathlib
from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
TABLES = ["fact_property", "dim_district", "dim_band", "dim_fuel", "price_cap"]
TEXT = {"property_id_text"}


def num(v):
    if v == "":
        return None
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


def col_letter(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


wb = Workbook(write_only=True)
counts = {}
for name in TABLES:
    ws = wb.create_sheet(name)
    rd = csv.reader(open(CLEAN / f"{name}.csv", encoding="utf-8-sig"))
    header = next(rd)
    # Keep these as text even if a value looks numeric (they are labels, not measures).
    textcols = {i for i, h in enumerate(header) if h in ("energy_band", "potential_band", "district", "period",
                                                          "construction_age_band", "tenure", "local_authorities", "source", "retrieved")}
    ws.append(header)
    n = 0
    for row in rd:
        ws.append([v if i in textcols else num(v) for i, v in enumerate(row)])
        n += 1
    t = Table(displayName=name, ref=f"A1:{col_letter(len(header))}{n + 1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
    t._initialise_columns()
    for c, h in zip(t.tableColumns, header):
        c.name = h
    ws.add_table(t)
    counts[name] = n
out = ROOT / "powerbi" / "Home_Heating_data.xlsx"
wb.save(out)
print(out, f"{out.stat().st_size/1e6:.1f} MB", counts)
