r"""EA の外からの見張り(本番前の守り C、2026-12-26)。GitHub Actions(.github/workflows/ea_watch.yml)が平日 7:50〜11:10(日本時間)に10分ごとに動かす。

- Supabase の関数 ea_watch_status() を公開用の鍵(config.js にある publishable の鍵。行の制限で表そのものは読めない)で呼び、
  PC の合図(ea_bridge の at)が10分より古ければ Discord に1回知らせる(建玉の有無と「スマホのMT4で決済」だけ)。
  合図が戻ったら次に古くなったとき、また1回知らせる。
- 定時実行の遅れ(10分の区切りから何分遅れて動いたか)を記録し、ジョブの要約に書く。
- 使う secret:DISCORD_WEBHOOK_URL(本人がリポジトリの Settings → Secrets に入れる)。注文は出さない。
    python tools/ea_watch.py --state .ea_state.json [--now 2026-12-28T09:00:00+09:00] [--dry]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
HERE = Path(__file__).resolve().parent
MAX_AGE_MIN = 10


def config() -> tuple[str, str]:
    t = (HERE.parent / "config.js").read_text(encoding="utf-8")
    return re.search(r'SUPABASE_URL:\s*"([^"]+)"', t).group(1), re.search(r'SUPABASE_ANON_KEY:\s*"([^"]+)"', t).group(1)


def in_window(now: datetime) -> bool:
    j = now.astimezone(JST)
    return j.weekday() < 5 and (7, 50) <= (j.hour, j.minute) <= (11, 10)


def fetch_status(url: str, key: str) -> list[dict]:
    req = urllib.request.Request(f"{url}/rest/v1/rpc/ea_watch_status", data=b"{}", method="POST",
                                 headers={"apikey": key, "Content-Type": "application/json", "User-Agent": "tori-ea-watch"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode() or "[]")


def decide(rows: list[dict], now: datetime, state: dict) -> tuple[str | None, dict]:
    """(知らせる文 か None, 次の状態)。"""
    row = next((r for r in rows if r.get("name") == "ea_bridge"), None)
    if row is None:
        age = None
    else:
        at = datetime.fromisoformat(row["at"].replace("Z", "+00:00"))
        age = (now - at).total_seconds() / 60
    stale = age is None or age > MAX_AGE_MIN
    st = {**state, "last_age_min": None if age is None else round(age, 1)}
    if not stale:
        st["alerted"] = False
        return None, st
    if state.get("alerted"):
        return None, st
    st["alerted"] = True
    pos = bool((row or {}).get("has_position"))
    since = "記録がありません" if age is None else f"{int(age)}分止まっています"
    msg = (f"⚠️ TORI の PC からの合図が{since}(日本時間 {now.astimezone(JST):%H:%M})。"
           f"EA の建玉:{'あり' if pos else 'なし'}。"
           + ("スマホの楽天MT4アプリで決済してください。" if pos else "EA は2分で新規を止めます。PC を確かめてください。"))
    return msg, st


def delay_min(now: datetime) -> int:
    j = now.astimezone(JST)
    return j.minute % 10


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=".ea_state.json")
    ap.add_argument("--now", default=None)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    sp = Path(a.state)
    state = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
    delays = (state.get("delays") or [])[-49:] + [{"at": now.astimezone(JST).isoformat(timespec="minutes"), "late_min": delay_min(now)}]
    state["delays"] = delays
    summary = [f"- 動いた時刻(日本時間) {now.astimezone(JST):%m/%d %H:%M}、10分の区切りから {delay_min(now)}分遅れ"]
    if not in_window(now):
        summary.append("- 見る時間(平日 7:50〜11:10)の外なので見ない")
    else:
        url, key = config()
        try:
            rows = fetch_status(url, key)
        except Exception as e:  # noqa: BLE001
            rows = []
            summary.append(f"- Supabase を読めない:{type(e).__name__}")
        msg, state = decide(rows, now, {**state, "delays": delays})
        summary.append(f"- 合図の古さ:{state.get('last_age_min')}分")
        if msg:
            summary.append(f"- 知らせる:{msg}")
            hook = os.environ.get("DISCORD_WEBHOOK_URL", "")
            if hook and not a.dry:
                req = urllib.request.Request(hook, data=json.dumps({"content": msg}).encode(), method="POST",
                                             headers={"Content-Type": "application/json", "User-Agent": "tori-ea-watch"})
                urllib.request.urlopen(req, timeout=20).read()
            elif not hook:
                summary.append("- DISCORD_WEBHOOK_URL が未設定なので送れない")
    sp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write("\n".join(summary) + "\n")
    print("\n".join(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
