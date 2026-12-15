"""Regenerate the switch-failure rows of S1 File `switch_fail_3.csv` with NumPy and compare.

S1 File of the paper (pone.0330521.s001.zip) holds
`Dependability_Assessment/Data/switch_fail_3.csv`, a per-second 'Transfer (GBytes)' series.
Its rows 00:05:40 to 00:09:57 (data rows 340-597, file lines 342-599) equal draws 258-515 of
NumPy's legacy generator after np.random.seed(0), as np.random.uniform(0, 0.185).

The published values are compared as text: each printed cell must equal repr() of the
generated float, digit for digit. Writes compare.csv; exits non-zero on any mismatch.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# --- the published file (a copy of S1 File's switch_fail_3.csv) ------------------------
with open(HERE / "switch_fail_3.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
COL = "Transfer (GBytes)"
FIRST = 340          # data row of 00:05:40, the first row printed at full precision
N = 258              # rows 00:05:40 to 00:09:57

# --- the generator -----------------------------------------------------------------------
np.random.seed(0)
unused = np.random.uniform(0, 0.185, N)      # draws 0-257: appear nowhere in S1 File
failure = np.random.uniform(0, 0.185, N)     # draws 258-515: rows 00:05:40 to 00:09:57

# --- compare -------------------------------------------------------------------------
out, ok = [], 0
for k in range(N):
    i = FIRST + k
    r = rows[i]
    pub_text = r[COL]
    gen = float(failure[k])
    d = float(pub_text) - gen
    same = pub_text == repr(gen)
    ok += same
    out.append({
        "data_row": i,
        "file_line": i + 2,          # line in the CSV file, header = line 1
        "Time": r["Time"],
        "draw": N + k,
        "published": pub_text,
        "generated": repr(gen),
        "diff": "0" if d == 0 else f"{d:.2e}",
    })

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

# the rows before the block are printed to two decimals and are not generated values
before = [r[COL] for r in rows[:FIRST]]
print(f"switch_fail_3.csv: {len(rows)} rows, {rows[0]['Time']} to {rows[-1]['Time']}")
print(f"rows {rows[0]['Time']}-{rows[FIRST - 1]['Time']}: {len(before)} values, "
      f"{min(map(float, before))}-{max(map(float, before))} GBytes, not compared")
print(f"rows {rows[FIRST]['Time']}-{rows[FIRST + N - 1]['Time']}: "
      "np.random.seed(0); np.random.uniform(0, 0.185), draws 258-515")
print(f"largest |published - generated|: {max(abs(float(o['published']) - float(o['generated'])) for o in out):.1e}")
print("wrote compare.csv")
print(f"{ok} of {N} published values reproduced exactly (printed text = repr of the generated float).")
sys.exit(0 if ok == N else 1)
