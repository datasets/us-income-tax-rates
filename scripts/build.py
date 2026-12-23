"""Build data/us-income-tax-rates.csv from archive/.
    python3 scripts/build.py        (standard library only)

One row per tax year. 1913-2018 come from the IRS table, 2019 on from the IRS's yearly notices (archive/additions.csv).
To add a year: add its line to archive/additions.csv, raise LAST, run fetch.py (for prices) and then this.
"""
import csv, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAST_IRS, LAST, BASE = 2018, 2027, 2026  # BASE: the year whose average prices the "2026_usd" columns use
IRS = {"exemption_single": "exemption_single_usd", "exemption_married": "exemption_married_usd", "exemption_dependent": "exemption_dependent_usd",
       "lowest_rate": "lowest_rate_pct", "lowest_under": "lowest_rate_up_to_usd", "highest_rate": "highest_rate_pct", "highest_over": "highest_rate_over_usd"}
FIELDS = ["year", "applies_to", "lowest_rate_pct", "lowest_rate_up_to_usd", "highest_rate_pct", "highest_rate_over_usd", "highest_rate_over_2026_usd",
          "exemption_single_usd", "exemption_married_usd", "exemption_dependent_usd", "exemption_single_2026_usd",
          "standard_deduction_single_usd", "standard_deduction_married_usd", "notes", "irs_footnotes", "source"]


def stop(msg):
    raise SystemExit("build: " + msg)


def read(name):
    return list(csv.DictReader(open(ROOT / "archive" / name)))


def cell(s):
    """'[31, 35] 29,750' -> (29750.0, {31, 35}); 'N/A' -> (None, ...)"""
    m = re.fullmatch(r"(?:\[([\d, ]+)\])? *([\d.,]+|N/A)", s)
    if not m:
        stop(f"cannot read cell {s!r}")
    return None if m[2] == "N/A" else float(m[2].replace(",", "")), {int(x) for x in re.findall(r"\d+", m[1] or "")}


D = {}
known = {int(r["footnote"]) for r in read("irs-footnotes.csv") if r["footnote"].isdigit()}
for r in read("irs-table-23.csv"):
    y, d, marks = int(r["year"]), {}, set()
    if y in D:
        stop(f"{y} repeated")
    for k, name in IRS.items():
        d[name], m = cell(r[k])
        marks |= m
    if not marks <= known:
        stop(f"{y}: footnotes {marks - known} have no text")
    d["irs_footnotes"] = " ".join(map(str, sorted(marks)))
    d["source"] = "IRS Historical Table 23"
    D[y] = d
if sorted(D) != list(range(1913, LAST_IRS + 1)):
    stop("the IRS table's years have changed")

for r in read("corrections.csv"):
    d = D[int(r["year"])]
    if d[r["column"]] != float(r["irs_table"]):
        stop(f"correction for {r['year']} no longer matches the IRS table")
    d[r["column"]] = float(r["used"])
    d["correction"] = f"The IRS table has ${int(r['irs_table']):,} for {r['column']}, corrected here (see archive/corrections.csv)."
    d["source"] += f"; {r['document']}"

for r in read("additions.csv"):
    y = int(r["year"])
    new = {"lowest_rate_pct": float(r["lowest_rate"]), "lowest_rate_up_to_usd": float(r["lowest_up_to"]), "highest_rate_pct": float(r["highest_rate"]),
           "highest_rate_over_usd": float(r["highest_over"])}
    if y in D and any(D[y][k] != v for k, v in new.items()):
        stop(f"{y}: the notice and the IRS table disagree")
    d = D.setdefault(y, {"irs_footnotes": "", "source": ""})
    d.update(new, standard_deduction_single_usd=float(r["standard_deduction_single"]), standard_deduction_married_usd=float(r["standard_deduction_married"]))
    d["source"] = "; ".join(x for x in (d["source"], r["document"]) if x)
if sorted(D) != list(range(1913, LAST + 1)):
    stop(f"years missing: {sorted(set(range(1913, LAST + 1)) - set(D))}")

months = {}
for r in read("cpi.csv"):
    if r["CPIAUCNS"]:
        months.setdefault(int(r["observation_date"][:4]), {})[r["observation_date"][:7]] = float(r["CPIAUCNS"])
for y in D:  # October 2025 is missing from the series and December 2026 is not out yet
    if y < LAST and len(months.get(y, {})) < 11:
        stop(f"{y}: too few months of prices")
cpi = {y: sum(m.values()) / len(m) for y, m in months.items() if y < LAST}

notes = [(int(r["from"]), int(r["to"]), r["note"]) for r in read("notes.csv")]
n = lambda v: "" if v is None else f"{v:g}" if v < 1000 else str(round(v))  # noqa: E731
real = lambda v, y: None if v is None or y not in cpi else round(v * cpi[BASE] / cpi[y], -2)  # noqa: E731
rows = []
for y in sorted(D):
    d = D[y]
    if not (0 < d["lowest_rate_pct"] < d["highest_rate_pct"] < 100 and 0 < d["lowest_rate_up_to_usd"] <= d["highest_rate_over_usd"]):
        stop(f"{y}: rates or incomes out of order: {d}")
    if y > 2013 and d["highest_rate_over_usd"] <= D[y - 1]["highest_rate_over_usd"]:
        stop(f"{y}: the top threshold did not rise")
    if y >= 1944 and d.get("exemption_single_usd") and d["exemption_married_usd"] != 2 * d["exemption_single_usd"]:
        stop(f"{y}: a couple's exemption is not twice a single person's")
    if d.get("standard_deduction_married_usd") != (2 * d["standard_deduction_single_usd"] if "standard_deduction_single_usd" in d else None):
        stop(f"{y}: a couple's standard deduction is not twice a single person's")
    note = [t for a, b, t in notes if a <= y <= b] + ([d["correction"]] if "correction" in d else [])
    rows.append([y, "everyone" if y < 1948 else "married couples filing jointly"] + [n(d.get(k)) for k in FIELDS[2:6]] + [n(real(d["highest_rate_over_usd"], y))]
                + [n(d.get(k)) for k in FIELDS[7:10]] + [n(real(d.get("exemption_single_usd"), y))] + [n(d.get(k)) for k in FIELDS[11:13]]
                + [" ".join(note), d["irs_footnotes"], d["source"]])
with open(ROOT / "data" / "us-income-tax-rates.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(FIELDS)
    w.writerows(rows)
print("us-income-tax-rates.csv", len(rows))
