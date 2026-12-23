"""Download the IRS table, the consumer price index and the IRS inflation notices.
    pip install xlrd && python3 scripts/fetch.py

Writes archive/histab23.xls, archive/irs-table-23.csv (cells as printed, footnote marks included),
archive/irs-footnotes.csv, archive/cpi.csv and archive/sources.json.
The notices are only hashed. The figures read from them by hand are in archive/additions.csv and
archive/corrections.csv, and the plain-English notes on each year are in archive/notes.csv.
"""
import csv, datetime, hashlib, io, json, pathlib, re, time, urllib.request
import xlrd

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
TABLE = "https://www.irs.gov/pub/irs-soi/histab23.xls"
CPI = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS"


def get(url):
    for attempt in range(1, 5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 4:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


def save(name, head, rows):
    with open(ARCHIVE / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


files = []


def note(url, body, kept):
    files.append({"url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "kept": kept})


body = get(TABLE)
(ARCHIVE / "histab23.xls").write_bytes(body)
note(TABLE, body, "histab23.xls as served; irs-table-23.csv and irs-footnotes.csv made from it")
sheet = xlrd.open_workbook(file_contents=body).sheet_by_index(0)
text = lambda v: f"{v:g}" if isinstance(v, float) and abs(v) < 1000 else str(int(v)) if isinstance(v, float) else " ".join(str(v).split())  # noqa: E731
rows, foot, current = [], [], None
for r in range(sheet.nrows):
    cells = [text(c) for c in sheet.row_values(r)[:8]]
    if re.fullmatch(r"(19|20)\d\d", cells[0]):
        rows.append(cells)
    elif rows and cells[0].startswith("SOURCE"):
        foot.append(["source", cells[0]])
    elif rows and (m := re.match(r"\[(\d+)\] *(.*)", cells[0])):
        foot.append([m[1], m[2]])
    elif foot and cells[0]:
        foot[-1][1] += " " + cells[0]
save("irs-table-23.csv", ["year", "exemption_single", "exemption_married", "exemption_dependent", "lowest_rate", "lowest_under", "highest_rate", "highest_over"], rows)
save("irs-footnotes.csv", ["footnote", "text"], foot)

body = get(CPI)
note(CPI, body, "cpi.csv, as served")
(ARCHIVE / "cpi.csv").write_bytes(body)
for url in sorted({r["url"] for n in ("additions.csv", "corrections.csv") for r in csv.DictReader(open(ARCHIVE / n))}):
    note(url, get(url), "hash only")
    time.sleep(1)
(ARCHIVE / "sources.json").write_text(json.dumps({"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}, indent=2) + "\n")
print(len(rows), "years,", len(foot), "footnotes,", len(files), "files")
