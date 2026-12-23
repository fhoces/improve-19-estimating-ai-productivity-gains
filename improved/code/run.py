"""Default run and variants. Usage: python3 run.py <inputs folder> <output folder>"""
import sys, pathlib
import numpy as np, pandas as pd
import chain as c

R, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
st = pd.read_csv(R / "onet/onet_task_statements_20_1.csv", dtype=str)
mt = pd.read_csv(R / "onet/task_matches.csv", dtype=str)
sh = pd.read_csv(R / "timeshare/robot_exposure_tasks.csv", usecols=["onetsoc_code", "occupation_title", "task_id", "task_statement", "time_share"], dtype={"task_id": str})
f = R / "oews/national_M2024_dl.csv"
oews = pd.read_csv(f, dtype=str) if f.exists() else pd.read_excel(f.with_suffix(".xlsx"), dtype=str)
t, total = c.read_usage(R / "aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv")
w = c.wages(oews); W = c.occupation_weights(sh.onetsoc_code, w.bill)
wall = c.occupation_weights(sh.onetsoc_code, c.wages(oews, False).bill)
V = {"DEFAULT: tasks with 0.015 percent of records": {}, "tasks with 0.02 percent (chosen by the later report to give 1.8)": dict(rule=200e-6),
     "chance of 15 records in a draw of 100,000": dict(rule="draw"), "every task in the file (15 records of 1 million)": dict(rule=0),
     "mean times": dict(stat="mean"), "exact text links only": dict(links=1), "equal time per task (no stand-in shares)": dict(time_weights=False)}
rows = []
for name, kw in V.items():
    occ = c.occupation_gain(t, total, sh, st, mt, **kw)
    g = c.total_gain(occ, W)
    n = int((t.records >= kw.get("rule", 150e-6) * 1e6).sum()) if kw.get("rule", 150e-6) != "draw" else ""
    rows.append((name, n, g, c.per_year(g), c.per_year(g, "simple")))
    if name.startswith("DEFAULT"):
        occ0 = occ; rows.append(("default, five occupations without annual pay kept", n, g1 := c.total_gain(occ, wall), c.per_year(g1), c.per_year(g1, "simple")))
    if "0.02" in name: occ200 = occ
n0 = rows[0][1]
soc = W.soc.fillna("")
one = W.assign(w=W.groupby(soc).w.transform("sum").where(~soc.duplicated(), 0.0))
for name, x in (("default, the first of the O*NET codes on one OEWS code takes its whole wage bill", one),
                ("default, occupations without a task list left out of the wage bill", W.assign(w=W.w / W.w.sum()))):
    g = c.total_gain(occ0, x)
    rows.append((name, n0, g, c.per_year(g), c.per_year(g, "simple")))
res = pd.DataFrame(rows, columns=["variant", "tasks", "ten_year_total", "percent_a_year", "percent_a_year_if_divided_by_ten"])
res.to_csv(O / "results.csv", index=False, float_format="%.4f")
print(f"records {total:.0f}, tasks {len(t)}\n" + res.round(3).to_string(index=False))
out = W.assign(gain_default=occ0, gain_200=occ200)
out["part_default"], out["part_200"] = out.w * out.gain_default, out.w * out.gain_200
out.to_csv(O / "occupations.csv", float_format="%.6f")
