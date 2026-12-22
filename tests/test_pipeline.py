import datetime as dt, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import alerts, checks, collect

MON, TUE = dt.date(2024, 3, 4), dt.date(2024, 3, 5)
full = lambda day, v=100.0: {(day, c): v for c in collect.CURRENCIES}


def series(values):
    start = dt.date(2025, 1, 1)
    return {(str(start + dt.timedelta(i)), 'KES'): v for i, v in enumerate(values)}


CALM = [100 + .1 * (i % 2) for i in range(120)]


def test_only_missing_weekdays_are_asked_for():
    assert collect.missing_days(full('2024-03-04'), dt.date(2024, 3, 11)) == ['2024-03-05', '2024-03-06', '2024-03-07', '2024-03-08', '2024-03-11']


def test_second_run_downloads_nothing():
    asked = []
    collect.collect(full('2024-03-04'), MON, get=lambda d: asked.append(d))
    assert asked == []


def test_a_day_nobody_has_is_reported_not_invented():
    new, missing = collect.collect({}, TUE, get=lambda d: full(d) if d == '2024-03-04' else None)
    assert {d for d, _ in new} == {'2024-03-04'} and missing == ['2024-03-05']


def test_store_survives_a_round_trip(tmp_path):
    collect.write(tmp_path / 's.csv', full('2024-03-04', 129.5))
    assert collect.read(tmp_path / 's.csv') == full('2024-03-04', 129.5)


def test_bad_days_are_rejected_whole():
    gap = full('2024-03-05'); del gap['2024-03-05', 'KES']
    zero = full('2024-03-06') | {('2024-03-06', 'UGX'): 0}
    good, bad = checks.reject(full('2024-03-04') | gap | zero)
    assert good == full('2024-03-04') and bad == ['2024-03-05', '2024-03-06']


def test_stale_and_disagreeing_data_is_noticed():
    fine = lambda: ('2024-03-04', 100.0)
    assert checks.problems(full('2024-03-04'), TUE, fine) == []
    assert len(checks.problems(full('2024-03-04'), dt.date(2024, 3, 20), fine)) == 1
    assert len(checks.problems(full('2024-03-04'), TUE, lambda: ('2024-03-04', 90.0))) == 1


def test_a_calm_currency_raises_no_alarm():
    assert alerts.find(series(CALM)) == []


def test_a_real_fall_stays():
    (a,) = alerts.find(series(CALM + [130, 130, 130, 130]))
    assert a['verdict'] == 'stayed' and a['move'] < 0            # more shillings per dollar = a weaker shilling


def test_a_data_error_comes_back():
    found = alerts.find(series(CALM + [130, 100, 100, 100, 100]))
    assert found[-1]['verdict'].startswith('came back')


def test_yesterdays_alarm_waits_for_evidence():
    assert alerts.find(series(CALM + [130]))[0]['verdict'] == 'too soon to say'


def test_tiny_moves_in_a_frozen_currency_are_ignored():
    frozen = [100 + .0001 * (i % 2) for i in range(120)]
    assert alerts.find(series(frozen + [100.5, 100.5, 100.5, 100.5])) == []
