"""ea_watch の試験(2026-12-26)。期待の値は依頼の文から:平日 7:50〜11:10 だけ見る/10分より古ければ1回だけ知らせる/
建玉があれば「スマホのMT4で決済」/戻ったら次にまた知らせる。ネットにはつながない。"""
from datetime import datetime, timedelta, timezone

import ea_watch as w

JST = timezone(timedelta(hours=9))
NOW = datetime(2026, 12, 28, 9, 0, tzinfo=JST)


def row(min_ago, pos=0):
    return [{"name": "ea_bridge", "at": (NOW - timedelta(minutes=min_ago)).isoformat(), "has_position": pos > 0}]


def test_window_weekdays_0750_1110():
    assert w.in_window(datetime(2026, 12, 28, 7, 50, tzinfo=JST)) and w.in_window(datetime(2026, 12, 28, 11, 10, tzinfo=JST))
    assert not w.in_window(datetime(2026, 12, 28, 7, 49, tzinfo=JST)) and not w.in_window(datetime(2026, 12, 28, 11, 11, tzinfo=JST))
    assert not w.in_window(datetime(2026, 12, 26, 9, 0, tzinfo=JST))  # 土曜


def test_fresh_no_alert_stale_alerts_once_then_again_after_recovery():
    m, s = w.decide(row(9.9), NOW, {})
    assert m is None
    m, s = w.decide(row(10.5, pos=1), NOW, s)
    assert m and "スマホの楽天MT4アプリで決済" in m and "建玉:あり" in m
    m, s = w.decide(row(20, pos=1), NOW, s)
    assert m is None                       # 2回目は知らせない
    m, s = w.decide(row(1), NOW, s)
    m, s = w.decide(row(11), NOW, s)
    assert m and "建玉:なし" in m          # 戻ったあと、また古くなれば知らせる


def test_missing_row_is_stale():
    m, _ = w.decide([], NOW, {})
    assert m and "記録がありません" in m


def test_delay_minutes():
    assert w.delay_min(datetime(2026, 12, 28, 9, 13, tzinfo=JST)) == 3
