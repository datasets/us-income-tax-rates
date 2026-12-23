"""Print the figures quoted in README.md, datapackage.json and the chart titles, from data/.
    python3 scripts/facts.py
"""
import csv, itertools, pathlib

R = list(csv.DictReader(open(pathlib.Path(__file__).resolve().parent.parent / "data" / "us-income-tax-rates.csv")))
D = {int(r["year"]): {k: float(v) if v else None for k, v in r.items() if k.endswith(("_pct", "_usd"))} for r in R}


def runs(k):
    for v, g in itertools.groupby(D, key=lambda y: D[y][k]):
        g = list(g)
        yield f"{g[0]}-{g[-1]}: {v:g}" if len(g) > 1 else f"{g[0]}: {v:g}"


lo, hi, th, rth = "lowest_rate_pct", "highest_rate_pct", "highest_rate_over_usd", "highest_rate_over_2026_usd"
print("highest rate:", "; ".join(runs(hi)))
print("lowest rate:", "; ".join(runs(lo)))
print("years at 70% or more:", [y for y in D if D[y][hi] >= 70])
print("years at 90% or more:", [y for y in D if D[y][hi] >= 90])
print("lowest top rate since 1932:", min((D[y][hi], y) for y in D if y >= 1932), "| years below 37 since 1932:", [y for y in D if y >= 1932 and D[y][hi] < 37])
print("lowest rate, min and max:", min((D[y][lo], y) for y in D), max((D[y][lo], y) for y in D))
s = sorted((D[y][rth], y) for y in D if D[y][rth])
print("top threshold in 2026 dollars, smallest:", s[:6], "largest:", s[-8:])
for y in (1913, 1916, 1918, 1925, 1932, 1935, 1936, 1939, 1941, 1942, 1944, 1948, 1955, 1963, 1964, 1965, 1980, 1981, 1982, 1987, 1988, 1990, 1992, 1993, 2012, 2013, 2017, 2018, 2025, 2026, 2027):
    print(y, {k: v for k, v in D[y].items() if v is not None})
e = "exemption_single_2026_usd"
s = sorted((D[y][e], y) for y in D if D[y][e])
print("single exemption in 2026 dollars, smallest:", s[:4], "largest:", s[-4:], "| 2017:", D[2017][e])
