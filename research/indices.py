"""Daily circulation indices (CPC, PSL), 10 hPa winds (NASA), CPC gas-weighted degree days."""
import requests, os
H = {"User-Agent": "BMR-Com energy desk research (github.com/BMR-Com/natgas)"}
U = {"ao.csv": "https://ftp.cpc.ncep.noaa.gov/cwlinks/norm.daily.ao.cdas.z1000.19500101_current.csv", "nao.csv": "https://ftp.cpc.ncep.noaa.gov/cwlinks/norm.daily.nao.cdas.z500.19500101_current.csv",
 "pna.csv": "https://ftp.cpc.ncep.noaa.gov/cwlinks/norm.daily.pna.cdas.z500.19500101_current.csv",
 "epo.txt": "https://downloads.psl.noaa.gov/Public/map/teleconnections/epo.reanalysis.t10trunc.1948-present.txt", "wpo.txt": "https://downloads.psl.noaa.gov/Public/map/teleconnections/wpo.reanalysis.t10trunc.1948-present.txt",
 "oni.txt": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", "rmm.txt": "http://www.bom.gov.au/clim_data/IDCKGEM000/rmm.74toRealtime.txt",
 "dd_index.html": "https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_data/2025/"}
for f, u in U.items():
    try:
        r = requests.get(u, headers=H, timeout=90); print(f, r.status_code, len(r.text), r.text[:90].replace("\n", " | "))
        if r.status_code == 200: open("out/" + f, "w").write(r.text)
    except Exception as e: print(f, e)
rows = {}
for y in range(1999, 2027):
    for nm in ("UtilityGas.Heating.txt", "Population.Heating.txt"):
        u = f"https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_data/{y}/{nm}"
        try:
            r = requests.get(u, headers=H, timeout=60)
            if r.status_code != 200: print(y, nm, r.status_code); continue
            os.makedirs("out/cpcdd", exist_ok=True); open(f"out/cpcdd/{y}.{nm}", "w").write(r.text)
        except Exception as e: print(y, nm, e)
for k in ("U60N_10_merra2", ):
    for y in range(2000, 2027):
        pass
