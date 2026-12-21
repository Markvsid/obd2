"""Check staged board geometry and schematic parity. Open nets are expected here."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

base = Path(__file__).resolve().parent
cli = shutil.which("kicad-cli") or "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
for script in (["check.py", "--inventory"], ["purchasing.py"]):
    subprocess.run([sys.executable, *script], cwd=base, check=True)

def rows(file):
    with (base / file).open() as f:
        return list(csv.DictReader(f))

fitted = Counter()
for row in rows("Purchasing.csv"):
    if not row["OffBoard"] and not row["DNP"]:
        fitted[row["MPN"]] += int(row["Quantity"])
for row in rows("Accessories.csv"):
    if row["Assembly"] == "PCB":
        fitted[row["MPN"]] += int(row["Quantity"])
sourcing = rows("JLC_Sourcing.csv")
if len(fitted) != len(sourcing) or fitted != {r["MPN"]: int(r["Per PCB"]) for r in sourcing}:
    sys.exit("Sourcing snapshot and fitted BOM disagree")
with tempfile.TemporaryDirectory() as folder:
    report = Path(folder) / "pcb.json"
    subprocess.run([cli, "pcb", "drc", "--schematic-parity", "--format", "json",
                    "-o", report, base / "VCI.kicad_pcb"], cwd=base, check=True)
    d = json.loads(report.read_text())
    findings = d["violations"] + d["schematic_parity"]
    for item in findings[:20]:
        print(item["description"])
    if findings:
        sys.exit("Check PCB geometry and schematic parity")
    if d["unconnected_items"]:
        print("Unrouted connections remain. Placement check only. Hold fabrication.")
