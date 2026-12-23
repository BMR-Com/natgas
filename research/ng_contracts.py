"""NG per-contract daily closes for contracts that expired 2001-2014, and the long continuous series (TradingView)."""
import time, sys, pandas as pd
from tvDatafeed import TvDatafeed, Interval
tv = TvDatafeed(); C = "FGHJKMNQUVXZ"; F = []
for s in ("NG1!", "NG2!", "NG3!"):
    try:
        d = tv.get_hist(symbol=s, exchange="NYMEX", interval=Interval.in_daily, n_bars=9000); print(s, len(d), d.index[0]); d = d.reset_index(); d["contract"] = s; F.append(d)
    except Exception as e: print(s, e)
    time.sleep(1.5)
miss = []
for y in range(2001, 2015):
    for m in C:
        c = f"NG{m}{y}"; d = None
        for k in range(2):
            try: d = tv.get_hist(symbol=c, exchange="NYMEX", interval=Interval.in_daily, n_bars=800); break
            except Exception as e: time.sleep(4)
        time.sleep(1.1)
        if d is None or not len(d): miss.append(c); continue
        d = d.reset_index(); d["contract"] = c; F.append(d)
o = pd.concat(F)[["contract", "datetime", "open", "high", "low", "close", "volume"]]; o.to_csv("out/ng_old_contracts.csv.gz", index=False); print(o.contract.nunique(), len(o), "missing", miss)
for s, n in (("NG1!", 60),):   # hourly bars, to time the reaction inside the day
    try:
        d = tv.get_hist(symbol=s, exchange="NYMEX", interval=Interval.in_1_hour, n_bars=20000); print("hourly", len(d), d.index[0], d.index[-1]); d.reset_index()[["datetime", "open", "high", "low", "close", "volume"]].to_csv("out/ng_hourly.csv.gz", index=False)
    except Exception as e: print(e)
