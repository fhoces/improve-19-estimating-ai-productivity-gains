"""The same chain on the publisher's monthly file (release 2026-10, v1.0): means only, classifier Sonnet 4.6, O*NET 30.2. Usage: python3 monthly.py <inputs> <output>"""
import sys, pathlib
import numpy as np, pandas as pd
import chain as c

R, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
d = pd.read_csv(R / "monthly/claude_ai_global_2025_autumn.csv", dtype={"node_external_id": str})
d = d[(d.geo_id == "GLOBAL") & (d.category_name == "onet") & (d.hierarchy_level == 0)]
st = pd.read_csv(R / "onet/onet_task_statements_20_1.csv", dtype=str); mt = pd.read_csv(R / "onet/task_matches.csv", dtype=str)
sh = pd.read_csv(R / "timeshare/robot_exposure_tasks.csv", usecols=["onetsoc_code", "task_id", "task_statement", "time_share"], dtype={"task_id": str})
f = R / "oews/national_M2024_dl.csv"
W = c.occupation_weights(sh.onetsoc_code, c.wages(pd.read_csv(f, dtype=str) if f.exists() else pd.read_excel(f.with_suffix(".xlsx"), dtype=str)).bill)
for m, x in d.groupby("date_start"):
    p = x.pivot_table(index="node_name", columns="metric_id", values="value", aggfunc="first")
    t = pd.DataFrame({"records": p.pct * 1e4, "alone_mean": p.human_only_time_mean, "with_mean": p.human_with_ai_time_mean / 60})   # share of 1 million; the file rounds it to 100
    t = t[t.records.notna() & ~t.index.str.lower().isin(c.SPECIAL)]
    linked = c.link(t.index[t.records >= 150], st, sh, mt)
    g = c.total_gain(c.occupation_gain(t, 1e6, sh, st, mt, stat="mean"), W)
    k = t[t.records >= 150]
    s = 100 * (1 - k.with_mean / k.alone_mean)
    print(f"{m}: {len(t)} tasks in the file, {len(k)} with 0.015 percent or more (printed as 0.02), {linked[linked.row >= 0].task.nunique()} linked; median task saving from means {s.median():.1f}; total {g:.3f}, {c.per_year(g):.2f} percent a year")
