# MADE UP, FOR EXECUTION ONLY: every table below is invented; the known answers are worked by hand from the invented values.
import sys, pathlib, math
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "code"))
import chain as c
from link import link

sh = pd.DataFrame({"onetsoc_code": ["11-0001.00", "11-0001.00", "11-0002.00", "11-0002.01"], "task_id": ["1", "2", "3", "4"],
                   "task_statement": ["Write big reports.", "Lift boxes", "Write big reports.", "Sing, loudly"], "time_share": [.5, 1.5, 1., 1.]})
st = pd.DataFrame({"Task": ["Write big reports.", "Sing loudly", "Old lifting text", "Gone"], "Task ID": ["1", "9", "2", "77"]})
mt = pd.DataFrame({"task_20_1": ["Gone"], "task_27_2": ["sing loudly"]})
oews = pd.DataFrame({"O_GROUP": ["total", "detailed", "detailed", "detailed"], "OCC_CODE": ["00-0000", "11-0001", "11-0002", "27-0001"], "OCC_TITLE": list("tabc"),
                     "TOT_EMP": ["3", "1,0", "10", "5"], "A_MEAN": ["1", "100", "300", "*"], "H_MEAN": ["1", "1", "1", "10"]})
t = pd.DataFrame({"records": [300., 160.], "alone_median": [1., 1.], "with_median": [.1, 0.]}, index=["write big reports.", "sing loudly"])
ok = {}
L = link(["write big reports.", "sing loudly", "old lifting text", "gone", "absent"], st, sh, mt).groupby("task").agg(rule=("rule", "first"), n=("row", "size"))
ok["linking rules 1 to 5"] = list(L.loc[["write big reports.", "sing loudly", "old lifting text", "gone", "absent"], "rule"].str[0]) == list("12345") and L.n["write big reports."] == 2
w = c.wages(oews); W = c.occupation_weights(sh.onetsoc_code, w.bill)
ok["an occupation without annual pay is left out"] = len(w) == 2 and len(c.wages(oews, False)) == 3
ok["wage shares sum to one, equal split"] = np.isclose(W.w.sum(), 1) and np.isclose(W.w["11-0002.00"], .375) and np.isclose(W.w["11-0001.00"], .25)
go = lambda x=t, **k: c.total_gain(c.occupation_gain(x, 1e6, sh, st, mt, **k), W)
hand = math.log(10) * (.25 * .25 + .375)
ok["weighted sum, unused task zero, undefined ratio zero"] = np.isclose(go(), hand)
t2 = t.assign(with_median=[.1, .5])
ok["second task enters at 150 records, not at 200"] = np.isclose(go(t2), hand + math.log(2) * .375) and np.isclose(go(t2, rule=200e-6), hand)
from math import exp, factorial
tail = lambda lam: 1 - sum(exp(-lam) * lam ** k / factorial(k) for k in range(15))
ok["chance of 15 records in a draw"] = np.allclose(c.observed(t.records, 1e6, "draw"), [tail(30), tail(16)])
ok["annual rate, both rules"] = np.isclose(c.per_year(1.02 ** 10 - 1), 2) and np.isclose(c.per_year(.2, "simple"), 2)
ok["part of the total: yearly rate over yearly rate"] = np.isclose(c.part_of_total(1.01 ** 10 - 1, 1.02 ** 10 - 1), 50)
out = pathlib.Path(__file__).parent / "RESULT.txt"
out.write_text("".join(f"{'passed' if v else 'failed'}\t{k}\n" for k, v in ok.items()))
print(out.read_text()); sys.exit(not all(ok.values()))
