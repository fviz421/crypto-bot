import requests, json, time
from datetime import datetime, timezone

COINS = {"bitcoin": ("BTC", "Bitcoin"), "ethereum": ("ETH", "Ethereum"),
         "solana": ("SOL", "Solana"), "ripple": ("XRP", "XRP"),
         "binancecoin": ("BNB", "BNB")}

# Edit these when big news happens (later, the AI can write them for you)
STORY_DATE = "Dec 3-5, 2026"
STORY = [
    "😱 People got scared that super-smart computers might one day break the secret locks that protect crypto.",
    "💸 Many traders had borrowed money to bet. When prices fell they were forced to sell, which pushed prices down even more.",
    "🏦 Big investment funds took money out, and weak job numbers made investors nervous.",
]

URL = "https://api.coingecko.com/api/v3/coins/{}/market_chart"

def trend(ch):
    if ch <= -20: return "📉 A BIG drop! The price slid down like a slide."
    if ch <= -5:  return "📉 The price drifted down a bit."
    if ch < 5:    return "😴 The price stayed about the same."
    if ch < 20:   return "📈 The price climbed up like stairs."
    return "🚀 A BIG jump! The price shot up like a rocket."

def get_prices(cid):
    for _ in range(4):
        r = requests.get(URL.format(cid), params={"vs_currency": "usd", "days": 14}, timeout=30)
        if r.status_code == 200:
            return r.json()["prices"]
        time.sleep(30)
    r.raise_for_status()

out = {"updated": datetime.now(timezone.utc).isoformat(),
       "story_date": STORY_DATE, "story": STORY, "coins": {}}

for cid, (sym, name) in COINS.items():
    p = get_prices(cid)
    now, first = p[-1][1], p[0][1]
    day_ago = p[-25][1] if len(p) > 25 else first
    ch14 = (now / first - 1) * 100
    series = [[int(t), round(v, 6 if v < 1 else 2)] for t, v in p[::4]]
    series.append([int(p[-1][0]), round(now, 6 if now < 1 else 2)])
    out["coins"][sym] = {"name": name, "price": round(now, 6 if now < 1 else 2),
                         "change24": round((now / day_ago - 1) * 100, 2),
                         "change14": round(ch14, 2), "trend": trend(ch14),
                         "series": series}
    print(sym, round(now, 2), f"{ch14:+.1f}% in 14 days")
    time.sleep(5)

with open("data.json", "w") as f:
    json.dump(out, f)
