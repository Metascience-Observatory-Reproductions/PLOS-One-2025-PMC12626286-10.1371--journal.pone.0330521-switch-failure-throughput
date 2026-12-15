"""Consistency checks on the iperf3 CSV files of S1 File that need no generator, except
check 7, which tests whether two blocks the screen did not report come from simple NumPy
seeds.

Files: switch_fail_3.csv and data_other/*.csv are copies of
`Dependability_Assessment/Data/*.csv` from S1 File (pone.0330521.s001.zip).
"""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COLT, COLB = "Transfer (GBytes)", "Bandwidth (Gbits/sec)"


def load(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ndec(s):
    return len(s.split(".")[1]) if "." in s else 0


def secs(t):
    h, m, s = map(int, t.split(":"))
    return 3600 * h + 60 * m + s


sf = load(HERE / "switch_fail_3.csv")
other = {n: load(HERE / "data_other" / f"{n}.csv")
         for n in ["baseline", "baselineploss1", "baselineploss10", "1packetloss", "10packetloss"]}

n = 0


def obs(text):
    global n
    n += 1
    print(f"{n}. {text}")


# 1. layout of switch_fail_3.csv
t = [secs(r["Time"]) for r in sf]
steps = {int(k): c for k, c in Counter(np.diff(t)).items()}
v = [r[COLT] for r in sf]
full = [i for i, s in enumerate(v) if ndec(s) > 2]
obs(f"switch_fail_3.csv has {len(sf)} rows, {sf[0]['Time']} to {sf[-1]['Time']}, time steps {dict(steps)} s. "
    f"Rows printed with more than 2 decimals: {len(full)}, data rows {full[0]}-{full[-1]} "
    f"({sf[full[0]]['Time']}-{sf[full[-1]]['Time']}), contiguous: {full == list(range(full[0], full[-1] + 1))}.")

# 2. values before and in the block
pre = [float(s) for s in v[:full[0]]]
blk = [float(s) for s in v[full[0]:]]
obs(f"Rows 0-{full[0] - 1}: {dict(sorted(Counter(ndec(s) for s in v[:full[0]]).items()))} (decimals: rows), range {min(pre)}-{max(pre)}, "
    f"mean {np.mean(pre):.4f} GBytes. Rows {full[0]}-{full[-1]}: {dict(sorted(Counter(ndec(s) for s in v[full[0]:]).items()))} (decimals: rows), "
    f"range {min(blk):.4f}-{max(blk):.4f}, mean {np.mean(blk):.4f} GBytes (uniform(0, 0.185) has mean 0.0925). "
    f"The series drops from {pre[-1]} at {sf[full[0] - 1]['Time']} to {blk[0]:.4f} at {sf[full[0]]['Time']} "
    "and stays below 0.185 to the end of the file.")

# 3. the rows before the block equal 1packetloss.csv except where that file has its own block
for name in ["1packetloss", "10packetloss", "baseline"]:
    o = other[name]
    m = min(len(o), full[0])
    eq = [i for i in range(m) if o[i][COLT] == v[i]]
    ne = [i for i in range(m) if o[i][COLT] != v[i]]
    rng = f"{ne[0]}-{ne[-1]} ({o[ne[0]]['Time']}-{o[ne[-1]]['Time']})" if ne else "none"
    obs(f"switch_fail_3.csv rows 0-{m - 1} vs {name}.csv '{COLT}': {len(eq)} of {m} cells identical as printed; "
        f"differing rows {rng}, contiguous: {ne == list(range(ne[0], ne[-1] + 1)) if ne else True}.")

# 4. full-precision blocks in the packet-loss files
for name in ["1packetloss", "10packetloss", "baseline", "baselineploss1", "baselineploss10"]:
    o = other[name]
    for col in [COLT, COLB]:
        idx = [i for i, r in enumerate(o) if ndec(r[col]) > 2]
        if not idx:
            obs(f"{name}.csv '{col}': {len(o)} rows, every value printed with at most 2 decimals.")
            continue
        x = [float(o[i][col]) for i in idx]
        obs(f"{name}.csv '{col}': {len(idx)} of {len(o)} rows printed with more than 2 decimals, data rows "
            f"{idx[0]}-{idx[-1]} ({o[idx[0]]['Time']}-{o[idx[-1]]['Time']}), range {min(x):.4f}-{max(x):.4f}.")

# 5. bandwidth / transfer ratio inside and outside those blocks
for name in ["baseline", "1packetloss", "10packetloss"]:
    o = other[name]
    ins = [float(r[COLB]) / float(r[COLT]) for r in o if ndec(r[COLT]) > 2]
    outs = [float(r[COLB]) / float(r[COLT]) for r in o if ndec(r[COLT]) <= 2]
    txt = f"{name}.csv Bandwidth/Transfer: 2-decimal rows {min(outs):.3f}-{max(outs):.3f} (n={len(outs)})"
    if ins:
        txt += f"; full-precision rows {min(ins):.3f}-{max(ins):.3f} (n={len(ins)})"
    obs(txt + ". One GByte per second is 8.59 Gbit/s (2^30 bytes x 8 / 10^9).")

# 6. duplicated files
obs(f"baselineploss1.csv and baselineploss10.csv identical: {other['baselineploss1'] == other['baselineploss10']}; "
    f"baseline.csv rows 0-339 equal baselineploss1.csv: {other['baseline'][:340] == other['baselineploss1']}; "
    f"1packetloss.csv and 10packetloss.csv identical outside data rows 120-222: "
    f"{all(a == b for k, (a, b) in enumerate(zip(other['1packetloss'], other['10packetloss'])) if not 120 <= k <= 222)}.")


# 7. the packet-loss blocks are not NumPy-legacy uniform draws from seeds 0-1000 (any offset,
#    any affine map), read column by column or row by row (Transfer, Bandwidth interleaved)
def affine_hit(vals, max_seed=1000, length=1500):
    vals = np.asarray(vals)
    for seed in range(max_seed + 1):
        u = np.random.RandomState(seed).random_sample(length)
        U = np.lib.stride_tricks.sliding_window_view(u, len(vals))
        b = (vals[1] - vals[0]) / (U[:, 1] - U[:, 0])
        a = vals[0] - b * U[:, 0]
        for k in np.where(np.abs(a + b * U[:, 2] - vals[2]) < 1e-9)[0]:
            if np.abs(a[k] + b[k] * U[k] - vals).max() < 1e-9:
                return seed, int(k)
    return None


res = [f"control, switch_fail_3 rows 340-597: {affine_hit(blk)} (seed, offset)"]
for name in ["1packetloss", "10packetloss"]:
    o = other[name][120:223]
    T = [float(r[COLT]) for r in o]
    B = [float(r[COLB]) for r in o]
    inter = [x for pair in zip(T, B) for x in pair]
    for label, vals in [("Transfer", T), ("Bandwidth", B), ("interleaved", inter)]:
        res.append(f"{name} {label}: {affine_hit(vals)}")
obs("NumPy legacy uniform, seeds 0-1000, any stream offset and affine map, rows 120-222 "
    "(None = no match): " + "; ".join(res) + ". The saved rngdetect screens of these blocks are in screen/.")

# 8. the first 258 draws of seed 0 do not appear in any S1 CSV
np.random.seed(0)
first = [repr(float(x)) for x in np.random.uniform(0, 0.185, 258)]
cells = {r[c] for rows in [sf, *other.values()] for r in rows for c in r if c != "Time"}
obs(f"Draws 0-257 of np.random.seed(0) as uniform(0, 0.185): {sum(x in cells for x in first)} of 258 "
    "appear as a printed cell in any of the six S1 CSV files.")
