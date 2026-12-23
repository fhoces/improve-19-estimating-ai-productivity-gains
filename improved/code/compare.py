"""Everything the note prints that the inputs can give. Usage: python3 compare.py <inputs folder> <output folder> (after run.py)."""
import sys, pathlib
import numpy as np, pandas as pd
import chain as c
from link import bare, link

R, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
P = pathlib.Path(__file__).resolve().parents[1] / "printed"      # values read from the note's figures and text
f7 = pd.read_csv(P / "figure7.csv", index_col=0)
p = pd.read_csv(P / "tasks.csv")
f = R / "oews/national_M2024_dl.csv"
oews = pd.read_csv(f, dtype=str) if f.exists() else pd.read_excel(f.with_suffix(".xlsx"), dtype=str)
w = c.wages(oews)
occ = pd.read_csv(O / "occupations.csv", index_col=0)

print("A. The last step on printed values: OEWS and the printed ln ratio (the authors' step, their values)")
tot, ten = f7.loc["TOTAL"], f7.drop("TOTAL")
print(f"   jobs {w.jobs.sum()/1e6:.2f}M vs {tot.jobs_m}M; wage bill {w.bill.sum()/1e12:.3f}T vs {tot.bill_bn/1e3}T; {len(w)} occupations")
o = w.loc[ten.index]
a = pd.DataFrame({"occupation": ten.occupation, "jobs": (o.jobs / 1e6).round(2), "jobs_printed": ten.jobs_m, "bill": (o.bill / 1e9).round(2), "bill_printed": ten.bill_bn,
                  "part": (100 * o.bill / w.bill.sum() * ten.ln_ratio / 10).round(3), "part_printed": ten.contrib_pct})
a["compounded"] = [round(c.per_year(o.bill[i] / w.bill.sum() * ten.ln_ratio[i]), 3) for i in ten.index]
print(a.to_string(index=False))
s = (o.bill / w.bill.sum() * ten.ln_ratio).sum()
print(f"   the ten together: {s:.4f} of the printed total 0.196 ({100*s/tot.ln_ratio:.0f} percent). The other occupations are not printed.")
for lab, g in (("0.1955", .1955), ("0.196", .196), ("0.1965", .1965)):
    print(f"   annual rate from a total of {lab}: compounded {c.per_year(g):.3f}, divided by ten {c.per_year(g,'simple'):.3f}, exp then compounded {100*(np.exp(g/10)-1):.3f}; printed 1.80")

print("\nB. ln ratio by occupation: stand-in inputs against Figure 7")
g = occ.groupby("soc")[["part_default", "part_200", "w"]].sum()
b = pd.DataFrame({"occupation": ten.occupation, "printed": ten.ln_ratio, "default": g.part_default / g.w, "at_200": g.part_200 / g.w}).loc[ten.index]
b["ratio_default"], b["ratio_200"] = b.default / b.printed, b.at_200 / b.printed
print(b.round(3).to_string(index=False))
print(f"   the ten: default {100*g.part_default[ten.index].sum()/g.part_default.sum():.0f} percent of the total, at 200 {100*g.part_200[ten.index].sum()/g.part_200.sum():.0f}, printed {100*s/tot.ln_ratio:.0f}")
top = (100 * g.part_200 / g.part_200.sum()).nlargest(10)
print("   largest parts at 200:", "; ".join(f"{w.title[i]} {v:.1f}" for i, v in top.items()))

x = pd.read_csv(P / "parts.csv", index_col=0)
x.insert(0, "occupation", ten.occupation[x.index])
bill = w.bill / w.bill.sum()
x["from_figure7"] = [c.part_of_total(bill[i] * ten.ln_ratio[i], tot.ln_ratio) for i in x.index]
x["ours"] = [c.part_of_total(g.part_default[i], g.part_default.sum()) for i in x.index]
x["ours_by_ten_year_sums"] = 100 * g.part_default[x.index] / g.part_default.sum()
print("\nParts of the total (p. 17), percent: yearly rate of the occupation over the yearly rate of the economy")
print(x.round(1).to_string(index=False))

print("\nC. Time per task and time shares: stand-ins against Figures 4 and 9")
t, total = c.read_usage(R / "aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv")
t["saving"] = 100 * (1 - t.with_median / t.alone_median)
key = pd.Series(t.index.map(bare), index=t.index)
sh = pd.read_csv(R / "timeshare/robot_exposure_tasks.csv", usecols=["onetsoc_code", "task_id", "task_statement", "time_share"], dtype={"task_id": str})
sh["h"] = 100 * sh.time_share / sh.groupby("onetsoc_code").time_share.transform("sum")
st = pd.read_csv(R / "onet/onet_task_statements_20_1.csv", dtype=str); st["k"] = st.Task.map(bare)
out = []
for r in p.itertuples():
    k = bare(r.task_start)
    hit = t[key.str.startswith(k)].sort_values("records", ascending=False)
    v = hit.iloc[0] if len(hit) else None
    x = sh[(sh.onetsoc_code.str[:7] == r.soc) & sh.task_statement.map(bare).str.startswith(k)] if isinstance(r.soc, str) else sh.iloc[:0]
    if isinstance(r.soc, str) and not len(x):      # wording changed between editions: the statement's Task ID
        ids = set(st[st.k.str.startswith(k)]["Task ID"]); x = sh[(sh.onetsoc_code.str[:7] == r.soc) & sh.task_id.isin(ids)]
    out.append((r.figure, r.task_start[:48], len(hit), int(v.records) if v is not None else 0, r.hours_alone, v.alone_median if v is not None else np.nan, r.saving_pct,
                v.saving if v is not None else np.nan, r.time_share_pct, x.h.sum() if len(x) else np.nan))
q = pd.DataFrame(out, columns=["fig", "task", "matches", "records", "alone_printed", "alone", "saving_printed", "saving", "share_printed", "share"])
q.to_csv(O / "tasks_compared.csv", index=False, float_format="%.3f")
print(q.round(1).to_string(index=False))
d = q.dropna(subset=["saving_printed", "saving"]); print(f"   savings: {len(d)} pairs, mean absolute gap {(d.saving-d.saving_printed).abs().mean():.1f} points, correlation {d.saving.corr(d.saving_printed):.2f}")
d = q.dropna(subset=["share_printed", "share"]); print(f"   time shares: {len(d)} pairs, mean absolute gap {(d.share-d.share_printed).abs().mean():.1f} points, correlation {d.share.corr(d.share_printed):.2f}")
for r in (150, 200): print(f"   median over tasks with {r} records of the median saving: {t[t.records>=r].saving.median():.1f} vs 81 (Figure 6)")

print("\nD. Mean hourly wage of the 22 major groups: OEWS against the table on p. 11")
q = pd.read_csv(P / "wages.csv", index_col=0)
m = oews[oews.O_GROUP == "major"].set_index("OCC_CODE").H_MEAN.astype(float).reindex(q.index)
print(f"   {int((np.floor(m + .5) == q.hourly_wage).sum())} of {len(q)} equal after rounding to the dollar")
