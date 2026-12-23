"""Third computation, from the second check: tasks linked by exact text only, occupations that OEWS publishes one by one.
The first line shares no code with chain.py; the second is chain.py on the same tasks and occupations. Usage: python3 third.py <inputs folder>"""
import sys
import numpy as np, pandas as pd
import chain as c

R = sys.argv[1]
usage = R + "/aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv"
s = pd.read_csv(R + "/timeshare/robot_exposure_tasks.csv", usecols=["onetsoc_code", "task_id", "task_statement", "time_share"], dtype={"task_id": str})
oews = pd.read_csv(R + "/oews/national_M2024_dl.csv", dtype=str)

d = pd.read_csv(usage, low_memory=False)
V = ["onet_task_count", "onet_task_human_only_time_median", "onet_task_human_with_ai_time_median"]
p = d[(d.geography == "global") & d.variable.isin(V)].pivot_table(index="cluster_name", columns="variable", values="value")
p = p[(p[V[0]] >= 150) & ~p.index.isin(["none", "not_classified"])]
gain = np.log(60 * p[V[1]] / p[V[2]]).rename("g")
k = s.assign(k=s.task_statement.str.lower().str.replace(r"\s+", " ", regex=True).str.strip()).merge(gain, left_on="k", right_index=True, how="left").fillna({"g": 0})
occ = (k.g * k.time_share).groupby(k.onetsoc_code).sum() / k.groupby("onetsoc_code").time_share.sum()
o = oews[(oews.O_GROUP == "detailed") & oews.A_MEAN.str.replace(",", "").str.isnumeric()]
bill = pd.Series((o.TOT_EMP.str.replace(",", "").astype(float) * o.A_MEAN.str.replace(",", "").astype(float)).values, index=o.OCC_CODE)
print(f"third computation: ten-year total {(occ.groupby(occ.index.str[:7]).mean() * bill).sum() / bill.sum():.5f}")

t, total = c.read_usage(usage)
W = c.occupation_weights(s.onetsoc_code, c.wages(oews).bill)
x = c.occupation_gain(t, total, s, pd.read_csv(R + "/onet/onet_task_statements_20_1.csv", dtype=str), pd.read_csv(R + "/onet/task_matches.csv", dtype=str), links=1)
print(f"chain.py:          ten-year total {(x * W.w)[W.soc == W.index.str[:7]].sum():.5f}")
