"""The default total again, with the csv module and plain loops, sharing no code with chain.py or link.py. Usage: python3 second.py <inputs folder>"""
import csv, math, re, sys, pathlib
from collections import defaultdict
R = pathlib.Path(sys.argv[1]); csv.field_size_limit(10**9)
key = lambda s: " ".join(re.sub(r"[^a-z0-9]", " ", s.lower()).split())
rd = lambda p: csv.DictReader(open(p, encoding="utf-8-sig", newline=""))
rows = [(r["onetsoc_code"], r["task_id"], r["task_statement"], float(r["time_share"])) for r in rd(R / "timeshare/robot_exposure_tasks.csv")]
raw, txt, tid, tot = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(float)
for i, (o, j, s, h) in enumerate(rows):
    raw[" ".join(s.lower().split())].append(i); txt[key(s)].append(i); tid[j].append(i); tot[o] += h
ids, xw = defaultdict(set), defaultdict(set)
for r in rd(R / "onet/onet_task_statements_20_1.csv"): ids[key(r["Task"])].add(r["Task ID"])
for r in rd(R / "onet/task_matches.csv"):
    if r["task_27_2"]: xw[key(r["task_20_1"])].add(key(r["task_27_2"]))
bill = {}
for r in rd(R / "oews/national_M2024_dl.csv"):
    a = r["A_MEAN"].replace(",", "")
    if r["O_GROUP"] == "detailed" and a[:1].isdigit(): bill[r["OCC_CODE"]] = float(r["TOT_EMP"].replace(",", "")) * float(a)
GROUP = {"13-102": "13-1020", "13-202": "13-2020", "21-101": "21-1018", "25-205": "25-2052", "25-904": "25-9045", "29-201": "29-2010", "31-112": "31-1120",
         "39-701": "39-7010", "47-409": "47-4090", "51-202": "51-2028", "51-209": "51-2090", "53-104": "53-1047"}
soc = lambda o: o[:7] if o[:7] in bill else GROUP.get(o[:6])
n = defaultdict(int)
for o in tot: n[soc(o)] += 1
W = sum(bill.values())
v = defaultdict(dict)
for r in rd(R / "aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv"):
    if r["geography"] == "global" and r["facet"] in ("onet_task", "onet_task::human_only_time", "onet_task::human_with_ai_time"):
        v[r["variable"]][r["cluster_name"]] = float(r["value"])
for cut in (150, 200):
    num, den = defaultdict(float), defaultdict(float)
    for t, c in v["onet_task_count"].items():
        if c < cut or t in ("none", "not_classified"): continue
        a, b = v["onet_task_human_only_time_median"][t], v["onet_task_human_with_ai_time_median"][t]
        g = math.log(60 * a / b) if a > 0 and b > 0 else 0.0
        k = key(t); hit = raw.get(" ".join(t.lower().split())) or txt.get(k) or sorted({i for j in ids[k] for i in tid.get(j, [])}) or sorted({i for x in xw[k] for i in txt.get(x, [])})
        for i in hit: num[i] += g * c; den[i] += c
    G = sum(num[i] / den[i] * rows[i][3] / tot[rows[i][0]] * bill.get(soc(rows[i][0]), 0) / n[soc(rows[i][0])] / W for i in den)
    print(f"{cut} records: ten-year total {G:.4f}, {100 * ((1 + G) ** .1 - 1):.4f} percent a year")
