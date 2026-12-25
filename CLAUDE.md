# CLAUDE.md(tori-mobile)

## 目的
- TORI TRADING TERMINAL のスマホ版です。GitHub Pages で配り、データは Supabase の snapshots 表から読みます(ログインつき)。
- 中身を作るのは TT 側です(`..\tori-trading-terminal\backend\mobile\`)。この画面は表示だけで、注文は出しません。

## 主要ファイル
- `index.html`:画面とロジックが1つに入っている。`APP_VERSION` が画面の版。
- `sw.js`:オフライン用のキャッシュ。`CACHE` の名前に版を入れる。
- `config.js`:Supabase の URL と Publishable key(公開してよい鍵だけ。Secret key は書かない)。
- `manifest.json`、`icon-*.png`

## 変えるときの決まりと検証
- 画面を変えたら、`index.html` の `APP_VERSION` と `sw.js` の `CACHE` を同じ版に上げる(古いキャッシュが残らないように)。
- 確かめ方:ローカルで `index.html` を開き、表示を目で確かめる。画面写真を残すときは、TT の `docs/screenshots/` に置く。
  - データの形を変えたら、TT 側の `python tools/check.py`(test_mobile_*)も通す。
- 定数の名前は、Supabase の `SB` などとぶつからないようにする(前に画面が真っ白になった)。

## 守る決まり
- 答えは日本語で書く。
- 発注・入出金・ログイン・有料・削除はしないで、本人に聞く。
- **git push(GitHub Pages への公開)は毎回、本人の確認を得てから。** コミットはローカルまで。
- 大きい作業は計画を先に出す。
- 共通ルールは `C:\_Work\AGENTS.md`(写しは Notion「AI共通ルール(AGENTS.md)」)と、Notion「トークン節約ガイド(AI共通)」。
