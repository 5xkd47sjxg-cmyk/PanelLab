"""Recompute the four cell means independently. Python 3.8+, no packages."""
import csv
from math import isclose, sin
from pathlib import Path
from statistics import mean

groups = {(t, p): [] for t in (0, 1) for p in (0, 1)}
seen = set()
with Path(__file__).with_name("synthetic.csv").open(encoding="utf-8", newline="") as f:
    for firm, year, treated, post, policy, y in list(csv.reader(f))[1:]:
        i, yr = int(firm), int(year)
        t, p = int(i <= 10), int(yr >= 2019)
        expected = .2*i + .06*(yr-2016) + .5*t*p + sin(yr*i)/5
        if ((i, yr) in seen or not (1 <= i <= 20 and 2016 <= yr <= 2021)
                or (int(treated), int(post), int(policy)) != (t, p, t*p)
                or not isclose(float(y), expected, abs_tol=1e-10, rel_tol=0)):
            raise ValueError(f"Unexpected row at firm {i}, year {yr}")
        seen.add((i, yr))
        groups[t, p].append(float(y))

if len(seen) != 120:
    raise ValueError("Expected a complete 20 x 6 panel")
changes = []
for t, name in enumerate(("Control", "Treated")):
    before, after = (mean(groups[t, p]) for p in (0, 1))
    changes.append(after - before)
    print(f"{name}: {before:.6f} -> {after:.6f}  change={changes[t]:.6f}")
did = changes[1] - changes[0]
if round(did, 6) != 0.569987:
    raise ValueError("DID does not match the Stata estimate")
print(f"DID = {did:.6f} | PanelLab: PASS")
