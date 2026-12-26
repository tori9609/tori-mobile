# 短期・中期・長期の画面に出すデータ(v13.0)

スマホ版は Supabase の `snapshots`(section, data)を読みます。v13.0 で次の2つの区画を読むようにしました。
まだPCから届いていないので、画面には「まだデータがありません」と出ます。数字は画面の側では作りません。

## section = `auto`(短期=自動売買の結果)

```json
{
  "products": {
    "fx": {
      "mode": "paper",            // paper=紙上 / demo=デモ / live=本番
      "running": true,            // 今、新規を出せる状態か
      "stop_reason": "",          // 止まっているときの理由
      "since": "2026-12-22",      // 記録を数え始めた日
      "updated_at": "2026-12-26T10:35:00+09:00",
      "today": {
        "pnl": 120,               // 今日の損益(円、費用込み)
        "trades": [
          { "symbol": "USDJPY", "side": "買い", "method": "仲値O 10:30",
            "entry_at": "…", "exit_at": "…", "qty": 1000, "unit": "通貨",
            "entry": 157.12, "exit": 157.24, "pnl": 120 }
        ]
      },
      "total": { "n": 4, "wins": 3, "pnl": 300, "pf": 1.8 },
      "methods": [ { "name": "仲値O 10:30", "n": 4, "pnl": 300, "stopped": false, "note": "" } ]
    },
    "fut": { },                   // 先物(形は fx と同じ)
    "stock": { }                  // 個別株(形は fx と同じ)
  }
}
```

## section = `picks`(中期・長期の候補と、持ち株の点検)

```json
{
  "mid":  { "fut": [ 候補 ], "fx": [ 候補 ] },
  "long": { "stock": [ 候補 ], "fut": [ 候補 ], "fx": [ 候補 ],
            "check": [ { "code": "2222", "name": "…", "verdict": "待つ", "reason": "…" } ],
            "check_at": "2027-01-02" }
}
```

候補1件の形(注文の中身は必ず付ける。発注はしない):

```json
{ "code": "4444", "name": "…", "why": "選んだ理由を1行で", "status": "買う",
  "order": { "type": "指値", "side": "現物買", "qty": 100, "unit": "株",
             "limit": 1200, "stop": 1080, "target": null,
             "until": "2027-01-09",          // または "period": "当日"
             "text": "SBIにそのまま入れる1行" } }
```

- 中期の個別株は、今までどおり `decide.candidates` を使います(注文の中身は buy・stop・target・shares・deadline・order から出します)。
- 長期の個別株の候補は `picks.long.stock` が無ければ `decide.long_candidates` を読みます。
- 持っている株は `decide.today.holdings` を、損切りを置いている分(no_stop でない)を中期、`no_stop` の分と投信を長期に出します。
