# Currency watch

A small pipeline that looks after itself. Every weekday it collects the dollar rate of ten African currencies, checks the
data, and speaks up when one of them does something very unusual. Most of them are missing from the European Central Bank's
free daily list, which is where many projects like this start.

**[See the latest report](../../tree/data)**: today's rates, and every unusual day since 2024.

```
collect  ->  check  ->  store  ->  alert  ->  report
only the     drop bad    one CSV,    5 times the    a page, and an
days that    days, ask   written     usual move,    issue if today
are missing  a 2nd bank  safely      and over 1%    was unusual
```

## The part I like most: is it news, or a mistake?

On 27 February 2026 this source had the Ethiopian birr jumping 10% against the dollar. The next weekday it was back. On
1 August 2024 it had the birr losing 27%, and that stayed: Ethiopia had just let its currency float.

To an alarm the two look the same. So each alert is followed for three weekdays. If the rate goes more than half way back, the
report says *maybe a data error*. If not, it says *stayed*.

## What can go wrong, and what happens

| If... | then... |
|---|---|
| a run is missed, or GitHub is down | the next run finds every missing day and fills it in |
| it runs twice | the second run changes nothing |
| the source is down | a second address is tried, then the day waits for tomorrow |
| a day arrives with a gap or a zero | the whole day is rejected and asked for again |
| the source goes stale, or disagrees with the European Central Bank on the rand by over 3% | the run fails, and GitHub sends an email |
| it stops half way through saving | the old file is still whole |

## The code

[`collect.py`](collect.py), [`checks.py`](checks.py), [`alerts.py`](alerts.py) and [`run.py`](run.py), in that order. It needs
only Python. [`daily.yml`](.github/workflows/daily.yml) runs it, and the results live on their own `data` branch.

```bash
python run.py                                  # the first run collects everything since March 2024
pip install pytest && python -m pytest         # 11 checks, none of which need the internet
```

## What this cannot say

- These are free daily reference rates, not prices you can trade at, and the source does not say how each one is made.
- Weekday holidays are not marked, so a quiet day may be a holiday.
- "Maybe a data error" is a rule of thumb. A real move can also reverse in three days.

Data: [currency-api](https://github.com/fawazahmed0/exchange-api). Second opinion: [European Central Bank](https://www.ecb.europa.eu/stats/eurofxref/).
