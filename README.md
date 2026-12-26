# tori-mobile
TORI TRADING TERMINAL のスマホ版(表示と、PC への操作の依頼だけ。注文は出さない)。

## EA の停止(v12.4、2026-12-26)
- 今日の画面「自動売買(EA)」の「新規を止める」「全部決済して止める」「解除する」は、PC(tori_mobile_sync)を通して EA に伝える。
- `.github/workflows/ea_watch.yml`:平日 7:50〜11:10(日本時間)に10分ごと、PC の合図が10分より古ければ Discord に1回知らせる(`tools/ea_watch.py`)。
  secret の `DISCORD_WEBHOOK_URL` は本人がリポジトリの Settings → Secrets and variables → Actions に入れる。Supabase は `config.js` の公開用の鍵だけを使う。
