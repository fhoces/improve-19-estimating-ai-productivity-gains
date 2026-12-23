"""From time per task to the implied yearly gain in labor productivity (the note, pp. 14, 15 and 21 of the PDF edition)."""
import numpy as np
import pandas as pd
from link import link

# OEWS May 2024 publishes some O*NET/SOC 2018 codes only as a combined code
OEWS_COMBINED = {"13-1021": "13-1020", "13-1022": "13-1020", "13-1023": "13-1020", "13-2022": "13-2020", "13-2023": "13-2020",
                 "21-1011": "21-1018", "21-1014": "21-1018", "25-2055": "25-2052", "25-2056": "25-2052",
                 "25-9042": "25-9045", "25-9043": "25-9045", "29-2011": "29-2010", "29-2012": "29-2010",
                 "31-1121": "31-1120", "31-1122": "31-1120", "39-7011": "39-7010", "39-7012": "39-7010",
                 "47-4091": "47-4090", "47-4099": "47-4090", "51-2022": "51-2028", "51-2023": "51-2028", "51-2092": "51-2090",
                 "53-1042": "53-1047", "53-1043": "53-1047", "53-1044": "53-1047"}
SPECIAL = {"none", "not_classified"}


def read_usage(path):
    """One row per O*NET task (whole world): records, median and mean hours alone and with AI."""
    d = pd.read_csv(path, usecols=["geography", "facet", "variable", "cluster_name", "value"], low_memory=False)
    d = d[d.geography == "global"]

    def pick(facet, variable):
        x = d[(d.facet == facet) & (d.variable == variable)]
        assert not x.cluster_name.duplicated().any()
        return x.set_index("cluster_name").value
    t = pd.DataFrame({"records": pick("onet_task", "onet_task_count")})
    total = t.records.sum()                      # every record, with "none" and "not_classified"
    for s in ("median", "mean"):
        t["alone_" + s] = pick("onet_task::human_only_time", f"onet_task_human_only_time_{s}")
        t["with_" + s] = pick("onet_task::human_with_ai_time", f"onet_task_human_with_ai_time_{s}") / 60
    return t[~t.index.isin(SPECIAL)], total


def wages(oews, need_annual=True):
    """Detailed occupations: jobs, mean pay, wage bill. need_annual keeps those with a published annual mean wage, as Figure 7 does."""
    d = oews[oews.O_GROUP == "detailed"]
    num = lambda s: pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce")
    pay = num(d.A_MEAN)
    if not need_annual:
        pay = pay.fillna(num(d.H_MEAN) * 2080)
    w = pd.DataFrame({"title": d.OCC_TITLE.values, "jobs": num(d.TOT_EMP).values, "pay": pay.values}, index=d.OCC_CODE.values).dropna()
    w["bill"] = w.jobs * w.pay
    return w


def occupation_weights(codes, bill):
    """Share of the wage bill for each O*NET code. Codes that share one OEWS code split it equally. No wage data: zero."""
    c = pd.DataFrame({"code": sorted(set(codes))})
    c["soc"] = c.code.str[:7].map(lambda s: s if s in bill.index else OEWS_COMBINED.get(s))
    c["w"] = c.soc.map(bill) / c.groupby("soc").code.transform("size") / bill.sum()
    return c.set_index("code")[["soc", "w"]].fillna({"w": 0.0})


def observed(records, total, rule):
    """Weight of each task's gain. A number: 1 when the task's share of all records reaches it. 'draw': the chance of 15 or more
    records in a sample of 100,000 (Poisson)."""
    p = records / total
    if rule == "draw":
        lam = (1e5 * p).values[:, None]
        k = np.arange(15)
        logfact = np.cumsum(np.log(np.maximum(k, 1)))
        return pd.Series(1 - np.exp(k * np.log(lam) - lam - logfact).sum(1), index=records.index)
    return (records >= rule * 1e6).astype(float)     # the file is a sample of 1 million


def occupation_gain(t, total, shares, statements, matches, rule=150e-6, stat="median", links=4, time_weights=True):
    """Time-weighted ln(time alone / time with AI) of each occupation; a task not observed counts as zero."""
    seen = observed(t.records, total, rule)
    k = t[seen > 0]
    r = k["alone_" + stat] / k["with_" + stat]
    ok = np.isfinite(r) & (r > 0)                    # an undefined ratio counts as not observed
    gain = np.log(r.where(ok, 1.0)) * seen[k.index]
    x = link(k.index, statements, shares, matches)
    x = x[(x.row >= 0) & (x.rule.str[0].astype(int) <= links)]
    x = x.assign(n=k.records.reindex(x.task).values, g=gain.reindex(x.task).values)
    x["gn"] = x.g * x.n
    s = x.groupby("row")[["gn", "n"]].sum()          # two usage tasks on one row: their record-weighted mean
    g = np.zeros(len(shares)); g[s.index] = s.gn / s.n
    h = shares.time_share if time_weights else pd.Series(1.0, index=shares.index)
    h = h / h.groupby(shares.onetsoc_code).transform("sum")
    return (h * g).groupby(shares.onetsoc_code).sum()


def total_gain(occ, weights):
    return float((occ * weights.w.reindex(occ.index).fillna(0)).sum())


def per_year(g, rule="compound", years=10):
    """Percent a year from the ten-year total g."""
    return 100 * ((1 + g) ** (1 / years) - 1 if rule == "compound" else g / years)


def part_of_total(part, total):
    """An occupation's part of the total in percent, as on p. 17: its own yearly rate over the yearly rate of the whole economy.
    (Not part / total of the ten-year sums: Figure 7 gives 0.34 / 1.80 = 19 percent for software developers that way, and 17.6 by sums.)"""
    return 100 * per_year(part) / per_year(total)
