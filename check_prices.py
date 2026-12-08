import requests, csv, os
from datetime import datetime, timezone

COINS = {"bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL",
         "ripple": "XRP", "binancecoin": "BNB"}
ALERT_PCT = 5  # flag moves bigger than this in 24h

r = requests.get(
    "https://api.coingecko.com/api/v3/simple/price",
    params={"ids": ",".join(COINS), "vs_currencies": "usd",
            "include_24hr_change": "true"},
    timeout=30,
)
r.raise_for_status()
data = r.json()

now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
new_file = not os.path.exists("price_log.csv")

with open("price_log.csv", "a", newline="") as f:
    w = csv.writer(f)
    if new_file:
        w.writerow(["time_utc", "coin", "price_usd", "change_24h_pct"])
    for cid, sym in COINS.items():
        price = data[cid]["usd"]
        chg = data[cid]["usd_24h_change"]
        w.writerow([now, sym, price, round(chg, 2)])
        print(f"{sym}: ${price:,.2f} ({chg:+.2f}% in 24h)")
        if abs(chg) >= ALERT_PCT:
            print(f"ALERT: {sym} moved {chg:+.2f}% in 24h")
