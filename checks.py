"""Step 2: check. Bad data is stopped here, before it reaches the store or the alerts."""
import datetime as dt, re, urllib.request
from collect import CURRENCIES

ECB = 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml'


def reject(new):
    """Drop any day that is incomplete or holds a value that cannot be a price. It will be downloaded again tomorrow."""
    days = {day for day, _ in new}
    bad = {d for d in days if any(not isinstance(new.get((d, c)), (int, float)) or new[d, c] <= 0 for c in CURRENCIES)}
    return {k: v for k, v in new.items() if k[0] not in bad}, sorted(bad)


def ecb_rand():
    """The one currency here that the European Central Bank also publishes: rand per dollar, from a second source."""
    with urllib.request.urlopen(ECB, timeout=20) as r:
        page = r.read().decode()
    rate = {c: float(v) for c, v in re.findall(r"currency='(\w+)' rate='([\d.]+)'", page)}
    return re.search(r"time='([\d-]+)'", page)[1], rate['ZAR'] / rate['USD']


def problems(rates, today, second_opinion=ecb_rand):
    """Things a person should look at. An empty list means all is well."""
    out = []
    newest = max(day for day, _ in rates)
    age = (today - dt.date.fromisoformat(newest)).days
    if age > 4:
        out.append(f'nothing new for {age} days (newest is {newest})')
    day, rand = second_opinion()
    if (day, 'ZAR') in rates and abs(rates[day, 'ZAR'] / rand - 1) > .03:
        out.append(f"the rand on {day} is {rates[day, 'ZAR']:.2f} here but {rand:.2f} at the European Central Bank")
    return out
