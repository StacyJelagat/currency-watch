"""Step 1: collect. Finds which weekdays are missing from the store and downloads only those."""
import csv, datetime as dt, json, pathlib, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

FIRST_DAY = dt.date(2024, 3, 4)
CURRENCIES = ['KES', 'UGX', 'TZS', 'RWF', 'ETB', 'NGN', 'GHS', 'ZMW', 'EGP', 'ZAR']
SOURCES = ['https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@{}/v1/currencies/usd.min.json',
           'https://{}.currency-api.pages.dev/v1/currencies/usd.min.json']           # the same data, second address


def read(store):
    """The store is one CSV: day, currency, units per US dollar."""
    if not pathlib.Path(store).exists():
        return {}
    with open(store, newline='') as f:
        return {(r['day'], r['currency']): float(r['per_usd']) for r in csv.DictReader(f)}


def write(store, rates):
    """Written to a second file first, then swapped in, so a crash half way never leaves a broken store."""
    temp = pathlib.Path(f'{store}.tmp')
    with open(temp, 'w', newline='') as f:
        csv.writer(f).writerows([('day', 'currency', 'per_usd'), *((d, c, v) for (d, c), v in sorted(rates.items()))])
    temp.replace(store)


def missing_days(rates, today):
    have = {day for day, _ in rates}
    days = (FIRST_DAY + dt.timedelta(n) for n in range((today - FIRST_DAY).days + 1))
    return [d.isoformat() for d in days if d.weekday() < 5 and d.isoformat() not in have]


def download(day):
    """One day's rates, or None if neither address has it. A missing day is normal; it is tried again tomorrow."""
    for source in SOURCES:
        try:
            req = urllib.request.Request(source.format(day), headers={'User-Agent': 'currency-watch'})
            with urllib.request.urlopen(req, timeout=20) as r:
                page = json.load(r)
            return {(day, c): page['usd'][c.lower()] for c in CURRENCIES if c.lower() in page['usd']}
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError):
            continue
    return None


def collect(rates, today, get=download):
    days = missing_days(rates, today)
    with ThreadPoolExecutor(8) as pool:
        found = {day: got for day, got in zip(days, pool.map(get, days)) if got}
    return {k: v for got in found.values() for k, v in got.items()}, [d for d in days if d not in found]
