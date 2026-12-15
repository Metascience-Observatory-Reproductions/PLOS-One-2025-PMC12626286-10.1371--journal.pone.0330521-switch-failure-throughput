# Reproducing data in "Agile cyber defense: Enhancing digital substation resilience with SDN-based smart switching" with a random number generator

**Summary**

- S1 File of the paper is a ZIP of code and data. Its `switch_fail_3.csv` is a per-second "Transfer (GBytes)" series. Its last 258 rows (00:05:40 to 00:09:57, file lines 342–599) are equal, digit for digit, to NumPy's `np.random.uniform(0, 0.185)` after `np.random.seed(0)`, draws 258–515.
- The 340 rows before them (00:00:00 to 00:05:39) are printed to two decimals and lie between 1.00 and 1.23 GBytes. The series drops to the generated values at 00:05:40 and stays there to the end of the file.
- The paper says network metrics "have been obtained using the iperf3 tool under different network conditions", and calls S1 File "the data used to support the findings of this study". A Python script in the same ZIP loads this file as an "iperf3 measurement file". Neither the paper nor the script says that any values were generated.
- Two other CSV files in the ZIP (`1packetloss.csv`, `10packetloss.csv`) each have a block of 103 rows printed at full precision, in both columns. No generator we tried reproduces them (see "Not explained").

## Paper

Sultan H. Almotiri. "Agile cyber defense: Enhancing digital substation resilience with SDN-based smart switching." *PLOS One* 20(11): e0330521 (2025). DOI: [10.1371/journal.pone.0330521](https://doi.org/10.1371/journal.pone.0330521). Europe PMC: [PMC12626286](https://europepmc.org/article/PMC/PMC12626286).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download S1 File, `pone.0330521.s001.zip`, from the article page (<https://doi.org/10.1371/journal.pone.0330521>, Supporting information) or from the PMC Open Access copy at <https://pmc-oa-opendata.s3.amazonaws.com/PMC12626286.1/pone.0330521.s001.zip>. Unzip it and open `Virtualized Controller Implementation and Testing for Software-Defined IEC 61850/Dependability_Assessment/Data/switch_fail_3.csv`. The matched values are column `Transfer (GBytes)`, rows `00:05:40` to `00:09:57` (file lines 342–599; line 1 is the header). `switch_fail_3.csv` in this repository is a byte-for-byte copy of that file, and `data_other/` holds copies of the five other CSV files from the same `Data` folder.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2025-PMC12626286-10.1371--journal.pone.0330521-switch-failure-throughput.git
   cd PLOS-One-2025-PMC12626286-10.1371--journal.pone.0330521-switch-failure-throughput
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (what `np.random.seed` sets), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   switch_fail_3.csv: 598 rows, 00:00:00 to 00:09:57
   rows 00:00:00-00:05:39: 340 values, 1.0-1.23 GBytes, not compared
   rows 00:05:40-00:09:57: np.random.seed(0); np.random.uniform(0, 0.185), draws 258-515
   largest |published - generated|: 0.0e+00
   wrote compare.csv
   258 of 258 published values reproduced exactly (printed text = repr of the generated float).
   ```
   Success is the last line `258 of 258 published values reproduced exactly ...` and exit status 0. It writes `compare.csv`, which holds the published value, the generated value and their difference for every one of the 258 cells.
5. **Check it by hand, without this repository's code.** Paste this into a Python session that has NumPy:
   ```python
   import numpy as np
   np.random.seed(0)
   np.random.uniform(0, 0.185, 258)          # draws 0-257 (not in the file)
   x = np.random.uniform(0, 0.185, 258)      # draws 258-515
   for v in x[:4]: print(repr(float(v)))
   print(repr(float(x[-1])))
   ```
   It prints:
   ```
   0.17795823003123737
   0.054047292456621536
   0.04455332428435766
   0.018554379319117097
   0.13144775450363394
   ```
   These equal the published cells of `switch_fail_3.csv`:

   | printed value | published cell |
   |---|---|
   | 0.17795823003123737 | line 342, Time `00:05:40` |
   | 0.054047292456621536 | line 343, Time `00:05:41` |
   | 0.04455332428435766 | line 344, Time `00:05:42` |
   | 0.018554379319117097 | line 345, Time `00:05:43` |
   | 0.13144775450363394 | line 599, Time `00:09:57` |

## Dataset

The paper evaluates virtual intelligent electronic devices (vIEDs) and a software-defined network (SDN) for a digital substation. Its network tests run in a Mininet emulation. Section "3.4 Performance validation of the software-defined communication network" says:

> "A combination of tools was used to monitor and analyze network performance, iperf3 and Wireshark. Key performance metrics such as latency, bandwidth and round-trip time have been obtained using the iperf3 tool under different network conditions. For example, this tool was particularly useful in observing how network events, such as link failures, network congestion, and so forth, disrupted overall communication performance."

The same section goes on: "To generate the network's performance metrics visual representations the data gathered in these dynamic tests were processed with an iperf3 plotter and preprocessor tools."

The Data Availability statement reads: "The data used to support the findings of this study are available within this submission with the name “Virtualized Controller IEC.zip”." The Supporting information lists one item: "S1 File. Virtualized Controller IEC. (ZIP)".

The ZIP contains a folder `Dependability_Assessment/Data` with six iperf3-style CSV files (`baseline`, `baselineploss1`, `baselineploss10`, `1packetloss`, `10packetloss`, `switch_fail_3`). It also has a script `Dependability_Assessment/tnsm_source_code.py` that loads all six files, with the comment "#Importing iperf3 measurement files from the proof of concept simulation testbed (pre-processed files)". It plots `switch_fail_3.csv` against the baseline under the comment "#Observing the switch behaviour amid stochastic failure" and the title "The effect of Switch Failures on Data Transfer Rates Over Time". The script's header gives the author as "Agrippina W. Mwangi" (Utrecht University, "November 2023"). The paper's reference 19 is Kabbara N, Mwangi A, Ştefanov A, Gibescu M, "A real-time implementation and testing of virtualized controllers for software-defined IEC 61850 digital substations" (IEEE Open Journal of Industry Applications, 2024).

The paper does not report a number or a figure that is taken from `switch_fail_3.csv`.

## Finding

```python
import numpy as np

np.random.seed(0)

# Draws 0-257: these values appear nowhere in S1 File
first_block = np.random.uniform(0, 0.185, 258)

# Draws 258-515: switch_fail_3.csv, column 'Transfer (GBytes)',
# one value per second from 00:05:40 to 00:09:57 (file lines 342-599)
switch_failure = np.random.uniform(0, 0.185, 258)

start = 5 * 60 + 40   # 00:05:40 in seconds
for k in range(258):
    t = start + k
    time = f"00:{t // 60:02d}:{t % 60:02d}"
    print(f"{time},{repr(float(switch_failure[k]))}")
```

- **Distribution.** Continuous uniform on [0, 0.185). The 258 values range from 0.0021 to 0.1840 and their mean is 0.0920 (check 2). Each value is stored at full double precision (15–19 significant decimals), while every other row of the file has one or two decimals.
- **Stream positions.** The values are draws 258–515 of the seed-0 stream, in order, one per row. Draws 0–257 do not appear as a printed cell in any of the six CSV files (check 21). One explanation that fits is a generating call made twice, but this is not established.
- **No derived columns.** `switch_fail_3.csv` has only `Time` and `Transfer (GBytes)`. The other five files also have a `Bandwidth (Gbits/sec)` column, which `switch_fail_3.csv` lacks.
- **Disclosure.** We found no statement in the paper, its Data Availability statement or the S1 script that these transfer values were generated with a random-number generator.

Running and checking it: see "How to reproduce".

## Published vs generated values

From `compare.csv` (first five and last three rows):

| file line | Time | draw | published | generated | diff |
|---|---|---|---|---|---|
| 342 | 00:05:40 | 258 | 0.17795823003123737 | 0.17795823003123737 | 0 |
| 343 | 00:05:41 | 259 | 0.054047292456621536 | 0.054047292456621536 | 0 |
| 344 | 00:05:42 | 260 | 0.04455332428435766 | 0.04455332428435766 | 0 |
| 345 | 00:05:43 | 261 | 0.018554379319117097 | 0.018554379319117097 | 0 |
| 346 | 00:05:44 | 262 | 0.003039481474422728 | 0.003039481474422728 | 0 |
| | (rows 00:05:45-00:09:54: see `compare.csv`) | | | | |
| 597 | 00:09:55 | 513 | 0.12589517901142278 | 0.12589517901142278 | 0 |
| 598 | 00:09:56 | 514 | 0.1151411192847109 | 0.1151411192847109 | 0 |
| 599 | 00:09:57 | 515 | 0.13144775450363394 | 0.13144775450363394 | 0 |

All 258 cells are identical as text to `repr()` of the generated double.

## Supporting observations

`python checks.py` prints 21 numbered observations. The main ones:

1. **Layout** (checks 1–2). `switch_fail_3.csv` has 598 rows at 1-second steps, 00:00:00 to 00:09:57. Exactly the 258 contiguous rows 00:05:40–00:09:57 are printed with more than two decimals. The 340 rows before them hold 1.00–1.23 GBytes (mean 1.0824). At 00:05:40 the series drops from 1.08 to 0.1780 and stays below 0.185 to the end.
2. **The rows before the block repeat another file** (checks 3–5). Rows 00:00:00–00:05:39 of `switch_fail_3.csv` equal `1packetloss.csv` (and `10packetloss.csv`) in 237 of 340 cells. The 103 cells that differ are exactly rows 00:02:00–00:03:42, where the packet-loss files have their own full-precision block. Only 14 of 340 cells agree with `baseline.csv`.
3. **Full-precision blocks in the packet-loss files** (checks 6–15). `1packetloss.csv` rows 00:02:00–00:03:42 (103 rows) have full-precision values in both columns, with Transfer 0.9001–0.9996 and Bandwidth 0.9008–0.9997. `10packetloss.csv` has the same rows at Transfer 0.6560–0.8468 and Bandwidth 0.6502–0.8440. Every other row of every file, and all of `baseline*.csv`, has at most two decimals.
4. **Bandwidth and transfer disagree inside those blocks** (checks 16–18). In two-decimal rows, Bandwidth/Transfer is 8.52–8.66, as expected (1 GByte/s = 8.59 Gbit/s). Inside the 103-row blocks it is 0.904–1.102 (`1packetloss`) and 0.783–1.237 (`10packetloss`).
5. **Duplicate files** (check 19). `baselineploss1.csv` and `baselineploss10.csv` are identical, and both equal the first 340 rows of `baseline.csv`. `1packetloss.csv` and `10packetloss.csv` are identical outside rows 00:02:00–00:03:42.
6. **No paper statistic to recheck.** The paper's Table 1 (response times) and its figures (Fig 11 response times, Fig 12 flow duration, Fig 13 latency in μs) do not use the transfer series. We found no number in the text taken from it.

## No figure comparison

The paper has no figure or table that plots `switch_fail_3.csv`, so there is no published panel to compare with. The S1 script `tnsm_source_code.py` draws such a plot, but the paper does not include it.

## Not explained

- **Draws 0–257 of the seed-0 stream.** They appear nowhere in the six CSV files (check 21), and we do not know what used them.
- **The 103-row blocks in `1packetloss.csv` and `10packetloss.csv`** (rows 00:02:00–00:03:42, both columns). We checked these against several generators and none reproduces them:
  - `rngdetect` 0.6.1 screens of each block and of each whole file against its main index: 31 stream types (NumPy, Python `random`, MATLAB, R, Stata) and 1,105 seeds, in stored order, sorted order and as trend plus noise. Each found nothing. The outputs are in `screen/`;
  - a direct search of NumPy legacy uniform, seeds 0–1000, at any offset and with any affine map, column by column and with the two columns interleaved row by row (check 20, which also finds the switch-failure block as a positive control).

  Their value ranges (about 0.90–1.00, and about 0.65–0.85) and full-precision storage resemble the switch-failure block. Their origin is not established.
- **Which work the S1 data come from.** The script header names an author who is not an author of this paper. The folder name resembles the title of reference 19, and the script file is named `tnsm_source_code.py`. We have not compared the S1 data with any publication by that group.

## Open checks

- Check whether reference 19 (Kabbara et al. 2024), or another publication by the same group, shows the switch-failure throughput plot or releases the same CSV files. If so, check whether its version has the full-precision rows.
- Check whether the 103-row packet-loss blocks come from an unseeded or differently seeded generator, for example Python's `random.uniform` (which the ZIP's `ECP_Node/PUB/LDAQ_MQTT.py` uses for other values) or a seed outside the indexed range.
- Run the order-free `--deep` screen on the two 103-row blocks on a GPU. A CPU run timed out after 600 s per file, so it is not included here.
- Find out whether any analysis in the paper used `switch_fail_3.csv`.

## Status

- Found with `rngdetect` version 0.6.1 (Europe PMC table screen, which also read the supplementary CSV, 2026-12-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper's supplementary data.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `np.random.uniform(0, 0.185, n)` computes `0 + 0.185 * u` from `random_sample` doubles (53-bit, two 32-bit Mersenne Twister words each), so draw k uses words 2k and 2k+1 of the seed-0 stream.
- Pandas' default CSV parser (`float_precision=None`) can differ from Python's `float()` in the last bit. Read the file with `float_precision='round_trip'`, or compare as text as `replay.py` does.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'Transfer (GBytes)' | `np.random.seed(0)`, then `0 + 0.185 * np.random.random_sample(516)` | — | 258–515 | 258 of 258 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `switch_fail_3.csv` | copy of S1 File `Dependability_Assessment/Data/switch_fail_3.csv` |
| `data_other/*.csv` | copies of the other five CSV files in the same S1 folder |
| `replay.py` | regenerates the 258 values with NumPy and writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | data row, file line, Time, draw, published, generated, diff |
| `checks.py` | file layout, cross-file comparisons, ratio checks, seed search on the packet-loss blocks |
| `screen/` | `rngdetect` screen outputs for four of the other CSV files (copies in `data_other/`) and for the two 103-row blocks (extracts in `screen/`) |
| `requirements.txt` | NumPy |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) received no specific funding for this work."
