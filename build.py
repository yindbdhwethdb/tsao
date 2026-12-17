# -*- coding: utf-8 -*-
"""產生 index.html 與 README.md（篆 · 草成對展示版）。

Fork 自 sujmao/tsao（草書單字型版）。本版：
- 左篆（崇羲篆體 chongxi_seal.otf）右草（草書 caoshu.woff2），每字成對展示
- 字集 = 兩字型漢字聯集，依倉頡五代碼字母順序平鋪；無碼者列入補遺
- 某字型未收該字時，該側顯示「—」，不以系統字型冒充
- 崇羲篆體為 CC BY-ND 3.0 TW：字型檔按原樣提供，未轉檔、未子集化、未修改
- 全螢幕遮罩 + fetch 真實進度（兩字型合計下載量）；無 JS 時襯線兜底
- 搜尋交給瀏覽器內建 Ctrl+F；content-visibility 跳過屏外渲染
"""
from fontTools.ttLib import TTFont
import html as _html
import json
import os

SEAL_FONT = "chongxi_seal.otf"   # 崇羲篆體，原檔未修改（CC BY-ND）
TSAO_FONT = "草书.ttf"           # 草書原始字型（統計用）
TSAO_WOFF2 = "caoshu.woff2"      # 草書網頁字型（上游轉出）
COV = "coverage_stats.json"


def esc(s):
    return _html.escape(s, quote=True)


def is_cjk(cp):
    return (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF
            or 0x20000 <= cp <= 0x2EBEF or 0xF900 <= cp <= 0xFAFF)


def hanzi_set(path):
    cmap = TTFont(path, lazy=True).getBestCmap()
    return {chr(cp) for cp in cmap if is_cjk(cp)}, len(cmap)


seal, seal_cmap_total = hanzi_set(SEAL_FONT)
tsao, tsao_cmap_total = hanzi_set(TSAO_FONT)
union = seal | tsao
both = seal & tsao
seal_only = seal - tsao
tsao_only = tsao - seal

# ---- 倉頡五代單字碼錶 ----
lines = open("cangjie5.dict.yaml", encoding="utf-8").read().splitlines()
start = next(i + 1 for i, l in enumerate(lines) if l.strip() == "...")
cj = {}
for line in lines[start:]:
    p = line.split("\t")
    if len(p) >= 2 and len(p[0]) == 1 and p[0] not in cj:
        cj[p[0]] = p[1]

items = sorted((ch for ch in union if ch in cj), key=lambda ch: (cj[ch], ord(ch)))
extras = sorted(ch for ch in union if ch not in cj)

# 聯集字表（字 \t 碼 \t 篆/草收錄旗標），供查核與字典共用同一來源
with open("union_chars.txt", "w", encoding="utf-8") as f:
    for ch in items + extras:
        f.write(f"{ch}\t{cj.get(ch, '')}\t{'篆' if ch in seal else '-'}{'草' if ch in tsao else '-'}\n")

# ---- 覆蓋統計（coverage.py 產出；缺檔時即時計算）----
if os.path.exists(COV):
    cov = json.load(open(COV, encoding="utf-8"))
else:
    cov = {}


def stat(font_set):
    in_cj = sum(1 for ch in font_set if ch in cj)
    return {
        "hanzi": len(font_set),
        "in_cangjie": in_cj,
        "no_code": len(font_set) - in_cj,
        "cangjie_rate": in_cj / len(cj),
    }


stats = {"seal": stat(seal), "tsao": stat(tsao), "union": stat(union)}


def pct(rate):
    return f"{rate * 100:.2f}%"


def table_cell(table, who):
    d = cov[table][who]
    return f"{d['covered']:,} / {d['total']:,}（{pct(d['rate'])}）"


# ---- 依首字母分組 ----
groups = []
cur = None
for ch in items:
    letter = cj[ch][0]
    if letter != cur:
        groups.append([letter, []])
        cur = letter
    groups[-1][1].append(ch)


def cell_html(ch, code):
    seal_html = (f'<span class="g seal">{esc(ch)}</span>' if ch in seal
                 else '<span class="g miss" title="崇羲篆體未收">—</span>')
    tsao_html = (f'<span class="g tsao">{esc(ch)}</span>' if ch in tsao
                 else '<span class="g miss" title="草書未收">—</span>')
    avail = f"篆{'✓' if ch in seal else '未收'} · 草{'✓' if ch in tsao else '未收'}"
    title = f"{ch} U+{ord(ch):04X}" + (f" · {code}" if code else "") + f" · {avail}"
    code_html = f'<span class="c">{esc(code)}</span>' if code else '<span class="c">&nbsp;</span>'
    return (f'<div class="cell" title="{esc(title)}">'
            f'<span class="pair">{seal_html}{tsao_html}</span>{code_html}</div>')


sections_html = []
for letter, cells in groups:
    body = "".join(cell_html(ch, cj[ch]) for ch in cells)
    sections_html.append(
        f'<section id="{esc(letter)}"><h2><span class="l">{esc(letter)} · {len(cells):,}</span></h2>'
        f'<div class="grid">{body}</div></section>')

extras_body = "".join(cell_html(ch, None) for ch in extras)
sections_html.append(
    f'<section id="extras"><h2><span class="l">Extras · in font, no code · {len(extras)}</span></h2>'
    f'<div class="grid">{extras_body}</div></section>')
sections_all = "\n".join(sections_html)

seal_mb = os.path.getsize(SEAL_FONT) / 1048576
woff2_mb = os.path.getsize(TSAO_WOFF2) / 1048576

css = """
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:#fbf9f3;color:#221b12;
  font-family:"Songti TC","Noto Serif CJK TC","PMingLiU",Georgia,"Times New Roman",serif;
  line-height:1.5}
header{text-align:center;padding:44px 16px 6px}
h1{margin:0;font-size:34px;letter-spacing:.22em;font-weight:500}
.sub{margin:10px auto 0;max-width:760px;font-size:14px;color:#837763;padding:0 8px}
.legend{margin:8px auto 0;font-size:14px;color:#837763}
.legend .seal{font-family:"chongxi-seal",serif;font-size:20px;color:#221b12}
.legend .tsao{font-family:"caoshu",serif;font-size:20px;color:#221b12}
.readme{margin:16px auto 0}
.readme a{color:#b23a2e;font-size:14px;text-decoration:none;border-bottom:1px solid #e7c9c4}
.readme a:hover{border-color:#b23a2e}
main{max-width:1240px;margin:0 auto;padding:0 14px 70px}
section{content-visibility:auto;contain-intrinsic-size:auto 600px}
h2{margin:16px 0 8px;padding:7px 12px;font-size:17px;font-weight:500;
  background:#fbf9f3;border-bottom:1px solid #e7dfcd;letter-spacing:.05em}
h2 .l{color:#9a8f7a;font-weight:500;font-size:14px;letter-spacing:.06em}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px}
.cell{background:#fff;border:1px solid #ece5d3;border-radius:6px;
  padding:7px 2px 5px;text-align:center}
.pair{display:flex;align-items:center;justify-content:center;gap:2px}
.cell .g{display:block;width:44px;font-size:38px;line-height:1.25;color:#221b12}
.cell .g.seal{font-family:"chongxi-seal",serif}
.cell .g.tsao{font-family:"caoshu",serif}
.cell .g.miss{color:#c9bfa8;font-family:"Songti TC","PMingLiU",serif;font-size:22px}
.cell .c{display:block;font-size:11px;color:#9a8f7a;
  font-family:"Songti TC","PMingLiU",serif;letter-spacing:.02em;margin-top:2px}
#pager{position:fixed;right:16px;bottom:16px;z-index:100;display:flex;flex-direction:column;gap:6px}
#pager a{display:flex;align-items:center;justify-content:center;width:34px;height:34px;
  background:#221b12;color:#fbf9f3;text-decoration:none;border-radius:8px;font-size:15px;
  line-height:1;user-select:none}
#pager a:hover{background:#b23a2e}
#mask{position:fixed;inset:0;z-index:999;background:#fbf9f3;display:flex;flex-direction:column;
  align-items:center;justify-content:center;gap:18px;transition:opacity .3s}
#mask .brand{font-size:54px;color:#b23a2e;letter-spacing:.18em;
  font-family:"Songti TC","PMingLiU",serif}
#mask .note{font-size:13px;color:#837763;text-align:center;padding:0 16px}
#mask .bar{width:220px;height:2px;background:#e7dfcd;overflow:hidden}
#mask #fill{display:block;height:100%;width:0;background:#b23a2e;transition:width .1s linear}
#mask #fill.indet{width:40%;animation:indet 1.2s linear infinite}
#mask #pct{font-size:13px;color:#837763;min-width:48px;text-align:center}
@keyframes indet{0%{margin-left:-40%}100%{margin-left:100%}}
@media (max-width:640px){
  header{padding:30px 12px 4px}
  h1{font-size:26px;letter-spacing:.16em}
  .sub{font-size:13px}
  main{padding:0 8px 60px}
  h2{font-size:15px;padding:6px 10px;margin:12px 0 6px}
  .grid{grid-template-columns:repeat(auto-fill,minmax(78px,1fr));gap:6px}
  .cell{padding:5px 1px 4px;border-radius:5px}
  .cell .g{width:36px;font-size:30px}
  .cell .g.miss{font-size:18px}
  .cell .c{font-size:10px}
  #pager{right:10px;bottom:10px;gap:5px}
  #pager a{width:30px;height:30px;font-size:13px}
}
"""

js = """
(function(){
  var m=document.getElementById('mask'),f=document.getElementById('fill'),
      p=document.getElementById('pct'),done=false;
  function hide(){if(done)return;done=true;m.style.opacity='0';
    setTimeout(function(){m.remove();},300);}
  var fonts=[['chongxi-seal','chongxi_seal.otf'],['caoshu','caoshu.woff2']];
  function fallback(){
    var s=document.createElement('style');
    s.textContent='@font-face{font-family:"chongxi-seal";src:url("chongxi_seal.otf") format("opentype");font-display:swap}'
      +'@font-face{font-family:"caoshu";src:url("caoshu.woff2") format("woff2");font-display:swap}';
    document.head.appendChild(s);
    f.classList.add('indet');p.textContent='Loading…';
    var pr=(document.fonts&&document.fonts.load)
      ?Promise.all([document.fonts.load('40px "chongxi-seal"','篆'),
                    document.fonts.load('40px "caoshu"','草')])
      :Promise.resolve();
    pr.then(hide,hide);
  }
  var totals=[0,0],loaded=[0,0];
  function progress(){
    var t=totals[0]+totals[1],n=loaded[0]+loaded[1];
    if(t){var q=Math.round(n/t*100);f.style.width=q+'%';p.textContent=q+'%';}
  }
  function loadOne(i){
    return fetch(fonts[i][1]).then(function(r){
      if(!r.ok) throw new Error(r.status);
      totals[i]=+r.headers.get('Content-Length')||0;
      if(!totals[i]){f.classList.add('indet');p.textContent='Loading…';}
      var c=[],rd=r.body.getReader();
      function go(){return rd.read().then(function(x){
        if(x.done){
          return new Blob(c).arrayBuffer().then(function(ab){
            var font=new FontFace(fonts[i][0],ab);
            document.fonts.add(font);
            return font.load();
          });
        }
        c.push(x.value);loaded[i]+=x.value.length;progress();
        return go();
      });}
      return go();
    });
  }
  Promise.all([loadOne(0),loadOne(1)]).then(hide).catch(fallback);
})();
(function(){
  function on(id,fn){var el=document.getElementById(id);
    if(el)el.addEventListener('click',function(e){e.preventDefault();fn();});}
  function vh(){return window.innerHeight||document.documentElement.clientHeight;}
  on('pg-top',function(){window.scrollTo(0,0);});
  on('pg-prev',function(){window.scrollBy(0,-vh());});
  on('pg-next',function(){window.scrollBy(0,vh());});
  on('pg-last',function(){window.scrollTo(0,document.documentElement.scrollHeight);});
})();
"""

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>篆 · 草 — Seal &amp; Cursive · All Hanzi</title>
<meta name="description" content="All {len(union):,} hanzi in the union of Chong Xi Small Seal (left) and mikhailcai cursive (right), paired per character, in Cangjie code order.">
<style>{css}</style>
</head>
<body>
<div id="mask"><div class="brand">篆 · 草</div>
<div class="note">Loading two fonts ({seal_mb + woff2_mb:.1f} MB) — seal font served unmodified</div>
<div class="bar"><i id="fill"></i></div><div id="pct">0%</div></div>
<noscript><style>#mask{{display:none}}</style></noscript>
<header>
  <h1>篆 · 草</h1>
  <p class="sub">All {len(union):,} hanzi in the union of the two fonts, paired per character ·
  sorted by Cangjie code · search with Ctrl+F</p>
  <p class="legend">left <span class="seal">篆</span> Chong Xi Small Seal ·
  right <span class="tsao">草</span> cursive · — = not in that font</p>
  <p class="readme"><a href="https://github.com/yindbdhwethdb/tsao" target="_blank" rel="noopener">Read the README →</a></p>
</header>
<main>
{sections_all}
</main>
<nav id="pager" aria-label="Page navigation">
  <a href="#" id="pg-top" title="Top">⏫</a>
  <a href="#" id="pg-prev" title="Previous page">▲</a>
  <a href="#" id="pg-next" title="Next page">▼</a>
  <a href="#" id="pg-last" title="Bottom">⏬</a>
</nav>
<script>{js}</script>
</body>
</html>
"""

open("index.html", "w", encoding="utf-8").write(html)

s, t, u = stats["seal"], stats["tsao"], stats["union"]
readme = f"""# 篆 · 草 — 篆書／草書字型全漢字成對展示

左**篆**、右**草**：把兩個字型的全部漢字（聯集）依**倉頡碼字母順序**平鋪於一頁，
每字成對展示篆體與草書字形。釋出於 GitHub Pages。

本專案 fork 自 [sujmao/tsao](https://github.com/sujmao/tsao)（草書單字型版，
https://sujmao.github.io/tsao/），在其頁面與資料基礎上加入篆體字型成對展示。

## 這是什麼

- 左（篆）：**崇羲篆體**（Chong Xi Small Seal，`chongxi_seal.otf`），王心怡書寫，
  謝清俊、莊德明、季旭昇參與製作，中央研究院小學堂發布，小篆字形以《說文解字》為依據。
  授權 **CC BY-ND 3.0 TW 及其後版本**；本專案按原樣提供字型檔，
  **未轉檔、未子集化、未作任何修改**。來源：https://xiaoxue.iis.sinica.edu.tw/chongxi/
- 右（草）：**草書**（草书.ttf／caoshu.woff2），由字體吧（百度貼吧）網友 **mikhailcai**
  製作，模仿**孫過庭**狂草書風，作者已**放棄版權**、可免費商用（來源整理見下）。
- 碼錶：**倉頡五代單字碼表**（cangjie5.dict.yaml，GPL），作為排序依據。
- 字集：兩字型漢字**聯集 {len(union):,} 字**（兩者皆收 {len(both):,} 字；
  僅篆體收 {len(seal_only):,} 字；僅草書收 {len(tsao_only):,} 字）。
  某字型未收該字時，該側顯示「—」，不以系統字型冒充。
- 展示方式：單一靜態 HTML，每字左篆右草成對呈現，下方以字母標註倉頡碼；
  無自訂搜尋，直接使用瀏覽器內建 Ctrl+F。
- 載入體驗：頁面開啟即顯示**全螢幕遮罩 + 真實下載進度**——用 `fetch()` 並行下載
  兩字型（篆體原檔約 {seal_mb:.1f} MB + 草書 woff2 約 {woff2_mb:.1f} MB，
  合計約 {seal_mb + woff2_mb:.1f} MB）並計算進度，完成後以 CSS Font Loading API
  掛上兩字型、淡出遮罩。篆體因 CC BY-ND 不得改作，故不轉 woff2、不子集化，
  首次載入較重，之後由瀏覽器快取。無 JS 時以系統襯線兜底；
  `content-visibility` 跳過屏外渲染、支援行動版。

## 覆蓋率（漢字）

| 項目 | 篆 · 崇羲篆體 | 草 · 草書 | 合併（聯集） |
|------|------|------|------|
| 字型收錄漢字（含擴展/相容） | **{s['hanzi']:,}** | **{t['hanzi']:,}** | **{u['hanzi']:,}** |
| 其中可對應碼錶單字 | {s['in_cangjie']:,} | {t['in_cangjie']:,} | {u['in_cangjie']:,} |
| 字型有、碼錶無碼（補遺） | {s['no_code']} | {t['no_code']} | {u['no_code']} |
| 碼錶單字總數 | {len(cj):,} | {len(cj):,} | {len(cj):,} |
| 碼錶覆蓋率 | **{pct(s['cangjie_rate'])}** | **{pct(t['cangjie_rate'])}** | **{pct(u['cangjie_rate'])}** |

### 常用字表覆蓋率

| 常用字表 | 篆 · 崇羲篆體 | 草 · 草書 | 合併（聯集） |
|----------|------|------|------|
| 臺灣常用字（甲表 4808） | {table_cell('tw_common', 'seal')} | {table_cell('tw_common', 'tsao')} | {table_cell('tw_common', 'union')} |
| 臺灣次常用字（乙表 6334） | {table_cell('tw_less_common', 'seal')} | {table_cell('tw_less_common', 'tsao')} | {table_cell('tw_less_common', 'union')} |
| 香港常用字字形表（4762 條，含異體 4825 字） | {table_cell('hk_common', 'seal')} | {table_cell('hk_common', 'tsao')} | {table_cell('hk_common', 'union')} |

未覆蓋字已輸出至 `missing_*.txt`（草書）、`missing_seal_*.txt`（篆體）、
`missing_union_*.txt`（聯集）；聯集字表與每字收錄旗標見 `union_chars.txt`。

## 線上預覽

開啟 `index.html` 即可，或透過 GitHub Pages 檢視：

```
https://yindbdhwethdb.github.io/tsao/
```

原草書單字型版：https://sujmao.github.io/tsao/

## 配套字典

同一字集、同一左篆右草成對展示的 MDict 字典（單字查閱）：
https://github.com/yindbdhwethdb/seal-tsao-dict （Release 下載 mdx/mdd）。

## 檔案

- `index.html` —— 頁面本體（內嵌樣式與載入腳本）
- `chongxi_seal.otf` —— 崇羲篆體原檔（未修改，CC BY-ND 3.0 TW 或其後版本）
- `caoshu.woff2` —— 由草书.ttf 轉出的網頁字型（上游）
- `草书.ttf` —— 草書原始字型
- `cangjie5.dict.yaml` —— 倉頡五代碼錶（排序依據）
- `union_chars.txt` —— 聯集字表（字、倉頡碼、篆/草收錄旗標）
- `covered_chars.txt` —— 草書已覆蓋字＋碼（上游）
- `variant-WordCharacter.json` / `hk_common_raw.txt` —— 臺港常用字表原始資料
- `coverage.py` / `build.py` / `analyze.py` —— 分析與產生腳本

## 字型來源

### 篆 · 崇羲篆體

- 中央研究院小學堂：https://xiaoxue.iis.sinica.edu.tw/chongxi/
- 作者：王心怡書寫，謝清俊、莊德明、季旭昇參與製作；中央研究院發布。
- 授權：CC 姓名標示-禁止改作 3.0 台灣及其後版本
  （CC BY-ND 3.0 TW or later）https://creativecommons.org/licenses/by-nd/3.0/tw/
- 本專案提供的 `chongxi_seal.otf` 與發布原件完全一致，未作任何修改。

### 草 · 草書（原版繁體中文，僅支援繁體，需切換輸入法）

**證明資訊來源（作者 mikhailcai、模仿孫過庭、免費放棄版權）**

- https://pptland.com/font/info/545
- https://www.maoken.com/freefonts/10811.html
- https://font.jz52.com/freefont/994.html
- https://www.maoken.com/all-fonts
- https://www.100font.com/thread-427.htm

**原版下載頁面（繁體版，非衍生版）**

- https://pptland.com/font/info/545
- https://www.maoken.com/freefonts/10811.html
- https://font.jz52.com/freefont/994.html
- https://font.nuanque.com/fanti/1630.html

這些連結均指向**原版繁體「草書」**（非简入繁出衍生版），檔案多為 4.5MB 左右的 .zip，
安裝後字體名稱顯示為「草書」。
"""

open("README.md", "w", encoding="utf-8").write(readme)

print(f"union={len(union)} both={len(both)} seal_only={len(seal_only)} tsao_only={len(tsao_only)}")
print(f"seal={s} tsao={t} union_stat={u}")
print(f"items={len(items)} extras={len(extras)} index.html={os.path.getsize('index.html'):,} bytes")
