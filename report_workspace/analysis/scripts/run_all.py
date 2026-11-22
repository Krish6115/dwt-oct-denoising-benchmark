"""Run all analyses in order (A01..A09). Usage: python run_all.py   (from anywhere; set CV_ROOT if the project root differs)."""
import subprocess, sys, pathlib
here = pathlib.Path(__file__).resolve().parent
for s in sorted(here.glob("A0*.py")):
    print("==", s.name); subprocess.run([sys.executable, str(s)], check=True)
