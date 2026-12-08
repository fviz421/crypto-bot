import yfinance as yf, json

T = {"BTC": "BTC-USD", "ETH": "ETH-USD", "SOL": "SOL-USD",
     "XRP": "XRP-USD", "BNB": "BNB-USD"}

def ms(ts):
    return int(ts.timestamp() * 1000)

def r(v):
    v = float(v)
    return round(v, 6 if v < 1 else 2)

out = {}
for sym, t in T.items():
    s = yf.download(t, start="2014-01-01", progress=False, auto_adjust=True)["Close"].squeeze().dropna()

    # each "period" starts on a day that sets a new all-time high
    grp = (s / s.cummax() == 1).cumsum()
    crashes = []
    for k in sorted(grp.unique()):
        g = s[grp == k]
        low = g.min() / g.iloc[0] - 1
        if low <= -0.4:  # only falls of 40% or more
            nxt = s[grp == k + 1]
            crashes.append({
                "peak": str(g.index[0].date()),
                "bottom": str(g.idxmin().date()),
                "drop": round(low * 100, 1),
                "days_down": (g.idxmin() - g.index[0]).days,
                "days_recover": (nxt.index[0] - g.index[0]).days if len(nxt) else None,
                "bottom_ts": ms(g.idxmin()),
                "bottom_price": r(g.min()),
            })

    w = s.resample("W").last().dropna()
    weekly = [[ms(i), r(v)] for i, v in w.items()] + [[ms(s.index[-1]), r(s.iloc[-1])]]
    top = s.idxmax()
    out[sym] = {"weekly": weekly,
                "ath": {"ts": ms(top), "price": r(s.max()), "date": str(top.date())},
                "crashes": crashes}
    print(sym, len(weekly), "weeks,", len(crashes), "big crashes")

with open("history.json", "w") as f:
    json.dump(out, f)
