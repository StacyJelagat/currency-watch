"""Step 3: alert. Finds days that were far outside a currency's normal range, and says whether the move was real."""
import math, statistics

WINDOW = 90          # normal = the 90 weekdays before
SIGMAS = 5           # at least five times the usual daily move
SMALLEST = .01       # and at least 1%, or a currency that never moves would raise an alarm over nothing


def verdict(series, i):
    """A wrong number usually puts itself right. Did the rate go more than half way back within three days?"""
    before, after = series[i - 1][1], series[i][1]
    later = [v for _, v in series[i + 1:i + 4]]
    if any(abs(v - before) < abs(after - before) / 2 for v in later):
        return 'came back: maybe a data error'
    return 'stayed' if len(later) == 3 else 'too soon to say'


def find(rates):
    out = []
    for currency in sorted({c for _, c in rates}):
        series = sorted((d, v) for (d, c), v in rates.items() if c == currency)
        moves = [math.log(b[1] / a[1]) for a, b in zip(series, series[1:])]
        previous = ''
        for i in range(WINDOW, len(moves)):
            usual = statistics.stdev(moves[i - WINDOW:i])
            if abs(moves[i]) >= max(SIGMAS * usual, SMALLEST):
                said = verdict(series, i + 1)
                if previous.startswith('came back') and moves[i] * moves[i - 1] < 0:
                    said = 'the return from the day before'
                # the source counts units per dollar, so a rise there is a fall in the currency
                out.append({'day': series[i + 1][0], 'currency': currency, 'move': math.exp(-moves[i]) - 1,
                            'sigmas': abs(moves[i]) / usual, 'verdict': said})
                previous = said
            else:
                previous = ''
    return sorted(out, key=lambda a: a['day'], reverse=True)
