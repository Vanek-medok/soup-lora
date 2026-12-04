#!/usr/bin/env python3
"""Upper bound of the per-scenario ratio r for a service S times faster than the baseline
(perfect packing, no queue stalls, last job needs ~10 s after the last arrival).
Usage: python ceiling.py reference.json"""
import json
import sys

ref = json.load(open(sys.argv[1]))
by = {}
for k, v in ref["jobs"].items():
    by.setdefault(v.get("scenario"), []).append(v)
speeds = (1.0, 1.3, 1.6, 2.0, 3.0)
print("keys of ref['metrics'][name]:", list(next(iter(ref["metrics"].values())).keys()))
print(f"{'scenario':8} {'n':>3} {'last_arr':>8} {'sum_t':>7} {'ref_mk':>7} {'ref/GPUh':>8} | r at speedup {speeds}")
rs = {s: [] for s in speeds}
for name, m in ref["metrics"].items():
    js = by.get(name, [])
    if not js:
        continue
    n, last = len(js), max(j["arrival_s"] for j in js)
    tot = sum(j["t_train_s"] for j in js)
    row = []
    for s in speeds:
        work = tot / (2 * s)
        mk = max(last + 10, work)
        n_ok = n if (name != "burst" or work <= 360) else min(n, 2 * s * 360 / (tot / n))
        r = (n_ok / (2 * mk / 3600)) / m["in_sla_per_gpu_hour"]
        rs[s].append(r)
        row.append(round(r, 2))
    print(f"{name:8} {n:>3} {last:>8.0f} {tot:>7.0f} {m['makespan_s']:>7.0f} {m['in_sla_per_gpu_hour']:>8} | {row}")
print("geomean (equal weights):", {s: round((lambda p: p ** (1 / len(v)))(__import__('math').prod(v)), 2)
                                   for s, v in rs.items() if v})