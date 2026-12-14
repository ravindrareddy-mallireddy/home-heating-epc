"""Run the model checker using the reference CSVs plus a fact_property.csv built from the FAKE sample.

Use this before you have downloaded real EPC data, to prove the model matches what the cleaner writes.
"""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
tmp = pathlib.Path(tempfile.mkdtemp())
for f in (ROOT / "data" / "clean").glob("*.csv"):
    shutil.copy(f, tmp / f.name)
raw = tmp / "raw"; raw.mkdir()
shutil.copy(ROOT / "tests" / "fixtures" / "sample_fake_epc.csv", raw)
subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "02_clean_epc.py"), "--raw", str(raw), "--out", str(tmp)], check=True, stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "02b_tidy_fact.py"), "--clean", str(tmp)], check=True, stdout=subprocess.DEVNULL)
sys.exit(subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "05_check_model.py"), "--clean", str(tmp)]).returncode)
