"""Generate docs/dax_measures.md from the TMDL model."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
tmdl = next((ROOT / "powerbi").glob("*.SemanticModel")) / "definition" / "tables" / "_Measures.tmdl"
blocks = re.findall(r"(?:\t/// (.*)\n)?\tmeasure '([^']+)' = (.*)\n(?:\t\tformatString: (.*)\n)?\t\tdisplayFolder: (.*)\n", tmdl.read_text())
out = ["# DAX measures (copy and paste)", "",
       "Generated from the TMDL model, so it matches `powerbi/`. In Power BI Desktop choose **Home → New measure**, paste one block, press Enter.",
       "**Create them in the order shown**: later measures use earlier ones. Then set Format and Display folder from the line under each block.", ""]
for desc, n, e, f, d in blocks:
    out += [f"## {n}", "", "```dax", f"{n} = {e}", "```", (f"- Format: `{f}`" if f else "- Format: none (text measure)") + f"  |  Display folder: {d}" + (f"  |  {desc}" if desc else ""), ""]
(ROOT / "docs" / "dax_measures.md").write_text("\n".join(out))
print(len(blocks), "measures")
