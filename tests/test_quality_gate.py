import subprocess
import sys
from pathlib import Path

def run_gate(dataset: str) -> subprocess.CompletedProcess:
    tool = Path(__file__).resolve().parents[1] / "tools" / "local_quality_gate.py"
    data = Path(__file__).resolve().parents[1] / "data" / dataset
    return subprocess.run([sys.executable, str(tool), str(data)], capture_output=True, text=True)

def test_quality_gate_passes_on_clean_data():
    r = run_gate("orders_clean.csv")
    assert r.returncode == 0
    assert "PASS" in (r.stdout + r.stderr)

def test_quality_gate_fails_on_bad_data():
    r = run_gate("orders_bad.csv")
    assert r.returncode != 0
    assert "FAIL" in (r.stdout + r.stderr)
