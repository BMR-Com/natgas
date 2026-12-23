"""NOAA GEFSv12 reforecast (open data, s3://noaa-gefs-retrospective): 2 m temperature at 21 metros, 00Z runs, control + 2 members, two valid times a day.
usage: refc.py <winter> <out.npz>   winter = year of the October"""
import sys, re, threading, datetime as dt, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests, eccodes as ec
sys.path.insert(0, "research")
src = open("research/gefs_hist.py").read(); exec(src[src.index("CITIES ="):src.index("B = ")])
B = "https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast/"
loc = threading.local()
def S():
    if not hasattr(loc, "s"): loc.s = requests.Session(); loc.s.mount("https://", requests.adapters.HTTPAdapter(pool_connections=2, pool_maxsize=2, max_retries=3))
    return loc.s
def decode(b):
    h = ec.codes_new_from_message(b); ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj"); v = ec.codes_get_values(h).reshape(nj, ni)
    la0 = ec.codes_get(h, "latitudeOfFirstGridPointInDegrees"); dla = ec.codes_get(h, "jDirectionIncrementInDegrees"); dlo = ec.codes_get(h, "iDirectionIncrementInDegrees"); scan = ec.codes_get(h, "jScansPositively"); ec.codes_release(h); o = []
    for _, la, lo in CITIES:
        y = (la - la0) / dla if scan else (la0 - la) / dla; x = (lo % 360) / dlo; j, i = int(y), int(x); fy, fx = y - j, x - i; k = (i + 1) % ni
        o.append(v[j, i] * (1 - fy) * (1 - fx) + v[j, k] * (1 - fy) * fx + v[j + 1, i] * fy * (1 - fx) + v[j + 1, k] * fy * fx)
    return (np.array(o) - 273.15) * 9 / 5 + 32
LEADS = [h for h in range(6, 373, 12)]           # valid 06Z and 18Z, about the daily minimum and maximum
MEM = ["c00", "p01", "p02"]
def file(d, m, part):
    k = f"{d.year}/{d:%Y%m%d}00/{m}/Days:{part}/tmp_2m_{d:%Y%m%d}00_{m}.grib2"; out = {}
    try:
        r = S().get(B + k + ".idx", timeout=40)
        if r.status_code != 200: return out
        L = r.text.splitlines(); off = [int(x.split(":")[1]) for x in L]
        for i, x in enumerate(L):
            q = re.search(r":(\d+) hour fcst", x) or re.search(r":(\d+) day fcst", x)
            if not q: continue
            h = int(q.group(1)) * (24 if "day fcst" in x else 1)
            if h in LEADS and (h <= 240) == (part == "1-10"):
                for t in range(4):
                    try:
                        g = S().get(B + k, headers={"Range": f"bytes={off[i]}-{off[i+1]-1 if i+1 < len(L) else ''}"}, timeout=90); g.raise_for_status(); out[h] = decode(g.content); break
                    except Exception as e: time.sleep(1 + t)
    except Exception as e: print("fail", k, e)
    return out
y = int(sys.argv[1]); a, b = dt.date(y, 10, 1), min(dt.date(y + 1, 2, 16), dt.date(2019, 12, 31)); runs = [a + dt.timedelta(i) for i in range((b - a).days + 1)]
A = np.full((len(runs), len(LEADS), len(MEM), len(CITIES)), np.nan, np.float32)
def job(t):
    r, m, p = t
    for h, v in file(runs[r], MEM[m], p).items(): A[r, LEADS.index(h), m] = v
with ThreadPoolExecutor(32) as ex: list(ex.map(job, [(r, m, p) for r in range(len(runs)) for m in range(len(MEM)) for p in ("1-10", "10-16")]))
M = np.nanmean(A, axis=2); ok = np.isfinite(M).all(2).mean(1); print("winter", y, "runs", len(runs), "complete", int((ok > .95).sum()), "leads present", np.isfinite(M).all(2).mean(0).round(2)[[0, 5, 10, 18, 19, 20, 25, 30]])
np.savez_compressed(sys.argv[2], t10=np.where(np.isfinite(M), np.round(M * 10), -32768).astype(np.int16), runs=np.array([str(d) for d in runs]), leads=np.array(LEADS), cities=np.array([c[0] for c in CITIES]))
