// 一括チェック(2026-12-26 追加)。コードを変えたら `node tools/check.mjs` を実行し、全部「合格」を確かめる。
// npm を入れなくても node だけで動く。画面の中身は変えない(読むだけ)。
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const read = f => readFileSync(join(ROOT, f), 'utf8');
const results = [];
function step(name, fn) {
  const ng = [];
  try { fn(ng); } catch (e) { ng.push(String(e?.stack || e)); }
  results.push([name, ng.length === 0]);
  console.log(`\n=== ${name} === ${ng.length ? '不合格' : '合格'}`);
  ng.forEach(x => console.log('  - ' + x));
}
const js = read('index.html').match(/<script>([\s\S]*)<\/script>/)?.[1] ?? '';

// 1. 文法の誤り(1文字の打ち間違いで、画面が真っ白になるのを防ぐ)
step('文法(index.html の中のJS・sw.js・config.js)', ng => {
  for (const [name, src] of [['index.html', js], ['sw.js', read('sw.js')], ['config.js', read('config.js')]]) {
    try { new vm.Script(src, { filename: name }); } catch (e) { ng.push(`${name}: ${e.message}`); }
  }
});

// 2. データが空でも、すべてのタブの画面が作れるか(通信はせず、ブラウザの部品は形だけ用意する)
step('データが空でも各タブの画面が作れる', ng => {
  const el = () => ({ innerHTML: '', textContent: '', hidden: false, style: {}, classList: { add() {}, remove() {}, toggle() {} },
    addEventListener() {}, querySelector: () => el(), querySelectorAll: () => [], scrollIntoView() {} });
  const store = {};
  const ctx = { console, URL, setTimeout: () => 0, clearTimeout() {}, addEventListener() {}, scrollTo() {}, navigator: {},
    TORI_CONFIG: { SUPABASE_URL: 'https://example.supabase.co', SUPABASE_ANON_KEY: 'x' },
    localStorage: { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } },
    location: { hash: '' }, fetch: async () => ({ ok: false, status: 0, json: async () => ({}) }),
    document: { querySelector: () => el(), getElementById: () => el(), body: el(), documentElement: el(), addEventListener() {}, removeEventListener() {} } };
  ctx.window = ctx;
  vm.createContext(ctx);
  // タブの一覧は render() の中の pages から読む(タブが増減しても直さずに済むように)
  const pages = js.match(/function render\(\)\s*\{\s*const pages = (\{[^}]*\})/)?.[1];
  if (!pages) { ng.push('render() の中に pages の一覧が見つかりません'); return; }
  vm.runInContext(js + `;globalThis.__pages = ${pages};`, ctx);
  for (const [k, f] of Object.entries(ctx.__pages)) {
    try { const h = f(); if (typeof h !== 'string' || !h) ng.push(`${k}: 画面の中身が空です`); } catch (e) { ng.push(`${k}: ${e.message}`); }
  }
});

// 3. 秘密の鍵が書かれていないか(公開してよいのは sb_publishable_ だけ)
step('秘密の鍵が書かれていない', ng => {
  for (const f of ['index.html', 'config.js', 'sw.js']) {
    const s = read(f);
    if (/sb_secret_[A-Za-z0-9_-]{10,}/.test(s)) ng.push(`${f}: Secret key(sb_secret_…)が書かれています`);
    if (/eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}/.test(s)) ng.push(`${f}: 古い形式の鍵(eyJ…)が書かれています`);
  }
});

console.log('\n========== まとめ ==========');
results.forEach(([n, ok]) => console.log(`${ok ? '合格' : '不合格'}  ${n}`));
const allOk = results.every(([, ok]) => ok);
console.log(allOk ? '全部合格。' : '不合格があります。直してからもう一度実行してください。');
process.exit(allOk ? 0 : 1);
