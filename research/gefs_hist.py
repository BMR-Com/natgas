"""Archived GEFS ensemble-mean 2 m temperature at 21 metros, every winter run since 2017 (NOAA open data, s3://noaa-gefs-pds).
usage: gefs_hist.py <first date> <last date> <out.npz>"""
import sys, re, io, datetime as dt, threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests, eccodes as ec
CITIES = [("Chicago",41.88,-87.63),("New York",40.71,-74.01),("Detroit",42.33,-83.05),("Philadelphia",39.95,-75.17),("Boston",42.36,-71.06),("Minneapolis",44.98,-93.27),
 ("Cleveland",41.50,-81.69),("Pittsburgh",40.44,-79.996),("St. Louis",38.63,-90.20),("Kansas City",39.10,-94.58),("Indianapolis",39.77,-86.16),("Cincinnati",39.10,-84.51),
 ("Denver",39.74,-104.99),("Salt Lake City",40.76,-111.89),("Washington DC",38.91,-77.04),("Atlanta",33.75,-84.39),("Charlotte",35.23,-80.84),("Nashville",36.16,-86.78),
 ("Dallas",32.78,-96.80),("Houston",29.76,-95.37),("Seattle",47.61,-122.33)]
B = "https://noaa-gefs-pds.s3.amazonaws.com/"
loc = threading.local()
def S():
    if not hasattr(loc, "s"):
        loc.s = requests.Session(); loc.s.mount("https://", requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=4, max_retries=3))
    return loc.s
MEM = ["avg"]
def key(d, cc, h, m="avg"):
    y = d.strftime("%Y%m%d")
    if d >= dt.date(2020, 9, 23): return f"gefs.{y}/{cc}/atmos/pgrb2ap5/geavg.t{cc}z.pgrb2a.0p50.f{h:03d}"
    sub = "pgrb2a/" if d >= dt.date(2018, 7, 27) else ""
    return [f"gefs.{y}/{cc}/{sub}ge{m}.t{cc}z.pgrb2af{h:03d}", f"gefs.{y}/{cc}/{sub}ge{m}.t{cc}z.pgrb2af{h:02d}"]
def field(k):
    if isinstance(k, list):
        for x in k:
            v = field(x)
            if v is not None: return v
        return None
    for _ in range(3):
        try:
            r = S().get(B + k + ".idx", timeout=30)
            if r.status_code == 404 or r.status_code == 403: return None
            r.raise_for_status(); L = r.text.splitlines()
            i = next((i for i, x in enumerate(L) if ":TMP:2 m above ground:" in x), None)
            if i is None: return None
            a = int(L[i].split(":")[1]); b = int(L[i + 1].split(":")[1]) - 1 if i + 1 < len(L) else ""
            g = S().get(B + k, headers={"Range": f"bytes={a}-{b}"}, timeout=60); g.raise_for_status()
            h = ec.codes_new_from_message(g.content)
            ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj"); v = ec.codes_get_values(h).reshape(nj, ni)
            la0 = ec.codes_get(h, "latitudeOfFirstGridPointInDegrees"); dla = ec.codes_get(h, "jDirectionIncrementInDegrees"); dlo = ec.codes_get(h, "iDirectionIncrementInDegrees"); scan = ec.codes_get(h, "jScansPositively")
            ec.codes_release(h); out = []
            for _, la, lo in CITIES:            # bilinear
                y = (la - la0) / dla if scan else (la0 - la) / dla; x = (lo % 360) / dlo
                j, i2 = int(y), int(x); fy, fx = y - j, x - i2; i3 = (i2 + 1) % ni
                out.append(v[j, i2] * (1 - fy) * (1 - fx) + v[j, i3] * (1 - fy) * fx + v[j + 1, i2] * fy * (1 - fx) + v[j + 1, i3] * fy * fx)
            return (np.array(out) - 273.15) * 9 / 5 + 32
        except Exception as e:
            err = e
    print("fail", k, err); return None
def main():
    a, b = dt.date.fromisoformat(sys.argv[1]), dt.date.fromisoformat(sys.argv[2])
    leads = list(range(6, 385, 6)); runs = [(a + dt.timedelta(i), cc) for i in range((b - a).days + 1) for cc in ("00", "12")]
    old = b < dt.date(2020, 9, 23); mem = ["c00"] + [f"p{i:02d}" for i in range(1, 11)] if old else ["avg"]
    Z = np.full((len(runs), len(leads), len(mem), len(CITIES)), np.nan, np.float32)
    def job(t):
        r, l, m = t; v = field(key(*runs[r], leads[l], mem[m]) if old else key(*runs[r], leads[l]))
        if v is not None: Z[r, l, m] = v
    with ThreadPoolExecutor(64) as ex: list(ex.map(job, [(r, l, m) for r in range(len(runs)) for l in range(len(leads)) for m in range(len(mem))]))
    n = np.isfinite(Z).all(3).sum(2); A = np.where(n[..., None] >= (6 if old else 1), np.nanmean(Z, axis=2), np.nan)
    ok = np.isfinite(A).all(2).mean(1)
    print("runs", len(runs), "complete", int((ok > .9).sum()), "missing", [f"{d}{c}" for (d, c), o in zip(runs, ok) if o < .5][:40])
    np.savez_compressed(sys.argv[3], t10=np.where(np.isfinite(A), np.round(A * 10), -32768).astype(np.int16), runs=np.array([f"{d}T{c}" for d, c in runs]), leads=np.array(leads), cities=np.array([c[0] for c in CITIES]))
main()
