"""Collect, check, store, alert, report. Safe to run as often as you like: a second run on the same day changes nothing."""
import datetime as dt, pathlib, sys
import alerts, checks, collect

NAMES = {'KES': 'Kenyan shilling', 'UGX': 'Ugandan shilling', 'TZS': 'Tanzanian shilling', 'RWF': 'Rwandan franc', 'ETB': 'Ethiopian birr',
         'NGN': 'Nigerian naira', 'GHS': 'Ghanaian cedi', 'ZMW': 'Zambian kwacha', 'EGP': 'Egyptian pound', 'ZAR': 'South African rand'}


def report(rates, found, trouble):
    days = sorted({d for d, _ in rates})
    last, before = days[-1], days[-2]
    year_ago = max(d for d in days if d <= str(dt.date.fromisoformat(last) - dt.timedelta(365)))
    change = lambda c, then: rates[then, c] / rates[last, c] - 1
    lines = [f'# African currencies on {last}', '', '**All checks passed.**' if not trouble else '**Needs a look:** ' + '; '.join(trouble), '',
             '| currency | for one US dollar | since the day before | over a year |', '| --- | ---: | ---: | ---: |']
    lines += [f'| {NAMES[c]} | {rates[last, c]:,.2f} | {change(c, before):+.1%} | {change(c, year_ago):+.1%} |' for c in collect.CURRENCIES]
    lines += ['', '## Days far outside the normal range', '', '| day | currency | move | times its usual size | what happened next |', '| --- | --- | ---: | ---: | --- |']
    lines += [f"| {a['day']} | {NAMES[a['currency']]} | {a['move']:+.1%} | {a['sigmas']:.0f} | {a['verdict']} |" for a in found]
    return '\n'.join(lines) + '\n'


def main(folder='store', today=None):
    today = today or dt.datetime.now(dt.timezone.utc).date()
    folder = pathlib.Path(folder)
    folder.mkdir(exist_ok=True)
    rates = collect.read(folder / 'rates.csv')

    new, not_there = collect.collect(rates, today)
    new, rejected = checks.reject(new)
    print(f'{len(new)} new rates, {len(not_there)} days not published, {len(rejected)} days rejected')
    rates |= new
    collect.write(folder / 'rates.csv', rates)

    trouble = checks.problems(rates, today)
    found = alerts.find(rates)
    (folder / 'README.md').write_text(report(rates, found, trouble))

    fresh = [a for a in found if a['day'] == max(d for d, _ in rates) and (a['day'], a['currency']) in new]
    (folder / 'alert.txt').unlink(missing_ok=True)
    if fresh:
        (folder / 'alert.txt').write_text('\n'.join(f"{NAMES[a['currency']]} moved {a['move']:+.1%} on {a['day']}, {a['sigmas']:.0f} times its usual size." for a in fresh))
    for t in trouble:
        print('PROBLEM:', t)
    return 1 if trouble else 0           # a failed run makes GitHub send an email


if __name__ == '__main__':
    sys.exit(main())
