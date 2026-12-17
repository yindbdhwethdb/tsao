# -*- coding: utf-8 -*-
"""產生 index.html 與 README.md（篆 · 草成對展示版）。

Fork 自 sujmao/tsao（草書單字型版）。本版：
- 左篆（崇羲篆體 chongxi_seal.otf）右草（草書 caoshu.woff2），每字成對展示
- 字集 = 兩字型漢字聯集，依倉頡五代碼字母順序平鋪；無碼者列入補遺
- 預設只顯示兩字型皆收的字；頁首開關開啟後顯示全部聯集（?all=1 可分享該狀態）
- 某字型未收該字時，該側顯示「—」，不以系統字型冒充
- 崇羲篆體為 CC BY-ND 3.0 TW：字型檔按原樣提供，未轉檔、未子集化、未修改
- 現代化載入（Modern Web Guidance 原則）：head 內即開始 fetch 字型、不遮罩阻擋、
  真實進度（MB／百分比／預估秒數）、各字型到達即揭示、Cache Storage 讓回訪即時載入、
  深色模式、黏性分節標題、reduced-motion／forced-colors 支援；無 JS 時顯示全部＋襯線兜底
- 搜尋交給瀏覽器內建 Ctrl+F；content-visibility 跳過屏外渲染
"""
from fontTools.ttLib import TTFont
import hashlib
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
    both_font = ch in seal and ch in tsao
    cls = "cell both" if both_font else "cell only"
    hidden = "" if both_font else ' hidden="until-found"'
    return (f'<div class="{cls}"{hidden} title="{esc(title)}"><div class="inner">'
            f'<span class="pair">{seal_html}{tsao_html}</span>{code_html}</div></div>')


sections_html = []
for letter, cells in groups:
    body = "".join(cell_html(ch, cj[ch]) for ch in cells)
    n_both = sum(1 for ch in cells if ch in seal and ch in tsao)
    sections_html.append(
        f'<section id="{esc(letter)}" data-both="{n_both}" data-all="{len(cells)}">'
        f'<h2><span class="l" data-label="{esc(letter)}">{esc(letter)} · {n_both:,}</span></h2>'
        f'<div class="grid">{body}</div></section>')

extras_body = "".join(cell_html(ch, None) for ch in extras)
extras_both = sum(1 for ch in extras if ch in seal and ch in tsao)
sections_html.append(
    f'<section id="extras" data-both="{extras_both}" data-all="{len(extras)}">'
    f'<h2><span class="l" data-label="Extras · in font, no code">'
    f'Extras · in font, no code · {extras_both:,}</span></h2>'
    f'<div class="grid">{extras_body}</div></section>')
sections_all = "\n".join(sections_html)

seal_mb = os.path.getsize(SEAL_FONT) / 1048576
woff2_mb = os.path.getsize(TSAO_WOFF2) / 1048576
seal_bytes = os.path.getsize(SEAL_FONT)
woff2_bytes = os.path.getsize(TSAO_WOFF2)
_h = hashlib.sha256()
for _f in (SEAL_FONT, TSAO_WOFF2):
    with open(_f, "rb") as _fh:
        for _chunk in iter(lambda: _fh.read(1 << 20), b""):
            _h.update(_chunk)
font_cache_ver = _h.hexdigest()[:12]

css = """
:root{
  color-scheme:light dark;
  --bg:oklch(98.5% .012 92); --surface:oklch(100% 0 0);
  --ink:oklch(24% .02 75); --muted:oklch(52% .03 80);
  --faint:oklch(62% .03 82); --line:oklch(90% .025 88);
  --accent:oklch(50% .16 30); --accent-soft:oklch(92% .04 35);
  --miss:oklch(80% .03 88); --track:oklch(88% .02 88);
  --shadow:0 6px 24px oklch(30% .03 80 / .14);
}
@media (prefers-color-scheme:dark){
  :root{
    --bg:oklch(19% .012 80); --surface:oklch(24% .014 80);
    --ink:oklch(92% .015 88); --muted:oklch(72% .025 84);
    --faint:oklch(64% .025 84); --line:oklch(34% .02 82);
    --accent:oklch(72% .14 32); --accent-soft:oklch(32% .05 32);
    --miss:oklch(42% .02 84); --track:oklch(36% .02 82);
    --shadow:0 6px 24px oklch(0% 0 0 / .45);
  }
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scrollbar-gutter:stable;
  scrollbar-color:var(--faint) var(--bg)}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Songti TC","Noto Serif CJK TC","PMingLiU",Georgia,"Times New Roman",serif;
  line-height:1.5}
header{text-align:center;padding:44px 16px 6px}
h1{margin:0;font-size:34px;letter-spacing:.22em;font-weight:500;text-wrap:balance}
.sub{margin:10px auto 0;max-width:760px;font-size:14px;color:var(--muted);
  padding:0 8px;text-wrap:pretty}
.legend{margin:8px auto 0;font-size:14px;color:var(--muted)}
.legend .seal{font-family:"chongxi-seal",serif;font-size:26px;color:var(--ink);
  font-size-adjust:from-font}
.legend .tsao{font-family:"caoshu",serif;font-size:26px;color:var(--ink);
  font-size-adjust:from-font}
.readme{margin:14px auto 0}
.readme a{color:var(--accent);font-size:14px;text-decoration:none;
  border-bottom:1px solid var(--accent-soft)}
.readme a:hover{border-bottom-color:var(--accent)}
a:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
/* show-all switch: native <input type=checkbox switch> (Safari) + role=switch
   fallback semantics elsewhere, styled consistently (Modern Web Guidance) */
.controls{margin:18px auto 2px;display:flex;justify-content:center}
#show-all-label{display:inline-flex;align-items:center;gap:12px;cursor:pointer;
  font-size:15px;color:var(--ink);background:var(--surface);
  border:1px solid var(--line);border-radius:999px;padding:9px 18px 9px 10px;
  box-shadow:var(--shadow);transition:border-color .2s,background .2s}
#show-all-label:hover{border-color:var(--accent)}
#show-all{appearance:none;-webkit-appearance:none;flex:none;margin:0;cursor:pointer;
  width:52px;height:30px;border-radius:999px;background:var(--track);
  accent-color:var(--accent);position:relative;transition:background .25s}
#show-all::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;
  border-radius:50%;background:var(--surface);box-shadow:0 1px 4px oklch(0% 0 0/.25);
  transition:transform .25s cubic-bezier(.4,1.6,.4,1)}
#show-all:checked{background:var(--accent)}
#show-all:checked::after{transform:translateX(22px)}
#show-all:focus-visible{outline:3px solid var(--accent);outline-offset:4px}
#show-all-label .count{color:var(--muted);font-size:13px;white-space:nowrap;margin-left:10px}
main{max-width:1240px;margin:0 auto;padding:0 14px 70px}
main section:not(:first-of-type){content-visibility:auto;
  contain-intrinsic-size:auto 800px}
body:not(.show-all) section[data-both="0"]{display:none}
h2{position:sticky;top:0;z-index:10;margin:16px 0 8px;padding:7px 12px;
  font-size:17px;font-weight:500;letter-spacing:.05em;
  background:color-mix(in oklch,var(--bg) 86%,transparent);
  -webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);
  border-bottom:1px solid var(--line)}
h2 .l{color:var(--faint);font-weight:500;font-size:14px;letter-spacing:.06em}
.grid{display:flex;flex-wrap:wrap;margin:0 -4px;--cols:8}
@media (max-width:1100px){.grid{--cols:7}}
@media (max-width:950px){.grid{--cols:6}}
@media (max-width:820px){.grid{--cols:5}}
@media (max-width:700px){.grid{--cols:4}}
@media (max-width:600px){.grid{--cols:4}}
@media (max-width:470px){.grid{--cols:3}}
/* fixed fraction of the row: last-line cards keep normal width, never stretch */
.cell{flex:0 0 calc(100%/var(--cols))}
/* hidden=until-found cells must collapse fully (no blank slots) yet stay
   findable: zero flex basis, visual styling on the inner wrapper */
.cell[hidden="until-found"]{flex:0 0 0;max-width:0}
.inner{height:calc(100% - 8px);margin:4px;background:var(--surface);
  border:1px solid var(--line);border-radius:8px;
  padding:7px 2px 5px;text-align:center}
.pair{display:flex;align-items:center;justify-content:center;gap:2px}
.cell .g{display:grid;place-items:center;width:64px;height:1.25em;
  font-size:56px;line-height:1.25;color:var(--ink);transition:opacity .45s ease;
  font-size-adjust:from-font}
.cell .g.seal{font-family:"chongxi-seal",serif}
.cell .g.tsao{font-family:"caoshu",serif}
.cell .g.miss{color:var(--miss);font-family:"Songti TC","PMingLiU",serif;font-size:30px}
/* while a font downloads its glyphs show faintly in fallback, then reveal */
html:not(.seal-ready) .g.seal,html:not(.seal-ready) .legend .seal{opacity:.25}
html:not(.tsao-ready) .g.tsao,html:not(.tsao-ready) .legend .tsao{opacity:.25}
.cell .c{display:block;font-size:11px;color:var(--faint);
  font-family:"Songti TC","PMingLiU",serif;letter-spacing:.02em;margin-top:2px}
#pager{position:fixed;right:16px;bottom:16px;z-index:100;display:flex;
  flex-direction:column;gap:6px}
#pager a{display:flex;align-items:center;justify-content:center;width:34px;height:34px;
  background:var(--ink);color:var(--bg);text-decoration:none;border-radius:8px;
  font-size:15px;line-height:1;user-select:none}
#pager a:hover{background:var(--accent);color:oklch(100% 0 0)}
/* font loading: thin top bar + non-blocking pill (page stays usable) */
#fontbar{position:fixed;top:0;left:0;right:0;height:3px;z-index:1000;
  background:transparent;pointer-events:none;transition:opacity .4s}
#fontbar i{display:block;height:100%;background:var(--accent);
  transform-origin:0 50%;transform:scaleX(0);transition:transform .15s linear}
#fontbar.done{opacity:0}
#fontpill{position:fixed;left:16px;bottom:16px;z-index:1000;max-width:min(92vw,430px);
  display:flex;align-items:center;gap:10px;background:var(--surface);color:var(--ink);
  border:1px solid var(--line);border-radius:999px;padding:8px 16px 8px 12px;
  box-shadow:var(--shadow);font-size:13px;transition:opacity .4s,transform .4s}
#fontpill .spin{flex:none;width:16px;height:16px;border-radius:50%;
  border:2px solid var(--track);border-top-color:var(--accent);
  animation:spin .8s linear infinite}
#fontpill.done{opacity:0;transform:translateY(8px);pointer-events:none}
#fontpill.done .spin{animation:none;border-color:var(--accent)}
#fontpill progress{width:90px;height:6px;appearance:none;border:none;
  background:var(--track);border-radius:99px;overflow:hidden}
#fontpill progress::-webkit-progress-bar{background:transparent}
#fontpill progress::-webkit-progress-value{background:var(--accent);border-radius:99px}
#fontpill progress::-moz-progress-bar{background:var(--accent);border-radius:99px}
@keyframes spin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.01ms!important;
    animation-iteration-count:1!important;transition-duration:.01ms!important}
}
@media (forced-colors:active){
  #show-all{border:1px solid ButtonText;forced-color-adjust:none;
    background:Canvas}
  #show-all::after{background:ButtonText}
  #show-all:checked{background:Highlight}
  #show-all:checked::after{background:HighlightText}
  #fontbar i{background:Highlight}
  #fontpill .spin{forced-color-adjust:none;border-color:CanvasText;
    border-top-color:Highlight}
}
@media (max-width:640px){
  header{padding:30px 12px 4px}
  h1{font-size:26px;letter-spacing:.16em}
  .sub{font-size:13px}
  #show-all-label{font-size:14px;padding:8px 14px 8px 8px}
  #show-all-label .count{display:block;text-align:left;margin-left:0}
  main{padding:0 8px 60px}
  h2{font-size:15px;padding:6px 10px;margin:12px 0 6px}
  .grid{margin:0 -3px}
  .cell[hidden="until-found"]{flex:0 0 0;max-width:0}
  .inner{height:calc(100% - 6px);margin:3px;padding:5px 1px 4px;border-radius:6px}
  .cell .g{width:52px;font-size:44px}
  .cell .g.miss{font-size:18px}
  .cell .c{font-size:10px}
  #pager{right:10px;bottom:10px;gap:5px}
  #pager a{width:30px;height:30px;font-size:13px}
  #fontpill{left:10px;bottom:10px;font-size:12px}
  #fontpill progress{display:none}
}
"""

boot_js = """
(function(){
  var CACHE='seal-tsao-fonts-__VER__';
  var fonts=[
    {key:'seal',family:'chongxi-seal',url:'chongxi_seal.otf',label:'篆',
     total:__SEAL_BYTES__,loaded:0,done:false,cached:false},
    {key:'tsao',family:'caoshu',url:'caoshu.woff2',label:'草',
     total:__TSAO_BYTES__,loaded:0,done:false,cached:false}];
  var state={fonts:fonts,started:performance.now(),done:false};
  window.__fontState=state;
  function emit(){document.dispatchEvent(new CustomEvent('fontprogress',{detail:state}));}
  function ready(f){
    f.done=true;f.loaded=f.total;
    document.documentElement.classList.add(f.key+'-ready');
    if(fonts.every(function(x){return x.done;})){
      state.done=true;document.documentElement.classList.add('fonts-ready');
    }
    emit();
  }
  function fromBlob(f,blob){
    return blob.arrayBuffer().then(function(ab){
      var face=new FontFace(f.family,ab,{display:'swap'});
      document.fonts.add(face);
      return face.load();
    }).then(function(){ready(f);});
  }
  function fallback(f){
    var s=document.createElement('style');
    s.textContent='@font-face{font-family:"'+f.family+'";src:url("'+f.url+
      '");font-display:swap}';
    document.head.appendChild(s);
    var p=(document.fonts&&document.fonts.load)
      ?document.fonts.load('40px "'+f.family+'"',f.label):Promise.resolve();
    p.then(function(){ready(f);},function(){ready(f);});
  }
  function load(f){
    var cacheP=('caches' in window)?caches.open(CACHE).catch(function(){return null;})
      :Promise.resolve(null);
    return cacheP.then(function(cache){
      if(cache)return cache.match(f.url).then(function(hit){
        if(hit){f.cached=true;return hit.blob().then(function(b){return fromBlob(f,b);});}
        return download(f,cache);
      });
      return download(f,null);
    }).catch(function(){fallback(f);});
  }
  function download(f,cache){
    return fetch(f.url,{priority:'high'}).then(function(r){
      if(!r.ok)throw new Error(r.status);
      f.total=+r.headers.get('Content-Length')||f.total;
      if(!r.body||!r.body.getReader)return r.blob().then(function(b){return store(f,cache,b);});
      var chunks=[],reader=r.body.getReader();
      function go(){return reader.read().then(function(x){
        if(x.done)return store(f,cache,new Blob(chunks));
        chunks.push(x.value);f.loaded+=x.value.length;emit();
        return go();
      });}
      return go();
    });
  }
  function store(f,cache,blob){
    if(cache){
      cache.put(f.url,new Response(blob.slice(),{headers:{
        'Content-Type':f.url.endsWith('.woff2')?'font/woff2':'font/otf'}}))
        .catch(function(){});
    }
    return fromBlob(f,blob);
  }
  if('caches' in window){
    caches.keys().then(function(keys){
      keys.forEach(function(k){
        if(k.indexOf('seal-tsao-fonts-')===0&&k!==CACHE)caches.delete(k);
      });
    }).catch(function(){});
  }
  fonts.forEach(load);
  emit();
})();
""".replace("__VER__", font_cache_ver) \
   .replace("__SEAL_BYTES__", str(seal_bytes)) \
   .replace("__TSAO_BYTES__", str(woff2_bytes))

js = """
(function(){
  /* ---- font loading progress (non-blocking) ---- */
  var pill=document.getElementById('fontpill'),
      pillText=document.getElementById('fontpill-text'),
      pillBar=document.getElementById('fontpill-bar'),
      topBar=document.getElementById('fontbar'),
      topFill=document.getElementById('fontbar-fill'),
      hideTimer=null;
  function mb(n){return (n/1048576).toFixed(1);}
  function render(state){
    if(!state||!pill)return;
    var total=0,loaded=0;
    state.fonts.forEach(function(f){total+=f.total;loaded+=Math.min(f.loaded,f.total);});
    var pct=total?Math.round(loaded/total*100):0;
    topFill.style.transform='scaleX('+(total?loaded/total:0)+')';
    pillBar.value=pct;
    if(state.done){
      var cached=state.fonts.every(function(f){return f.cached;});
      pillText.textContent=cached?'Fonts ready · from cache 篆 · 草':'Fonts ready 篆 · 草';
      pill.classList.add('done');topBar.classList.add('done');
      clearTimeout(hideTimer);
      hideTimer=setTimeout(function(){pill.remove();topBar.remove();},700);
      return;
    }
    var parts=state.fonts.map(function(f){
      return f.done?f.label+' ✓':f.label+' '+mb(f.loaded)+'/'+mb(f.total)+' MB';
    });
    var eta='';
    var elapsed=(performance.now()-state.started)/1000;
    if(elapsed>1.5&&loaded>0&&loaded<total){
      var remain=(total-loaded)/(loaded/elapsed);
      if(isFinite(remain)&&remain>1)eta=' · ~'+Math.ceil(remain)+'s left';
    }
    pillText.textContent='Loading fonts · '+parts.join(' · ')+' · '+pct+'%'+eta;
  }
  document.addEventListener('fontprogress',function(e){render(e.detail);});
  render(window.__fontState);

  /* ---- show-all switch: default both-fonts only ---- */
  var btn=document.getElementById('show-all'),
      showing=document.getElementById('showing'),
      note=document.getElementById('mode-note'),
      BOTH=__BOTH__,ALL=__ALL__,SEAL_ONLY=__SEAL_ONLY__,TSAO_ONLY=__TSAO_ONLY__;
  function fmt(n){return n.toLocaleString('en-US');}
  var onlyCells=[].slice.call(document.querySelectorAll('.cell.only'));
  var applyGen=0;
  function applyCells(showAll,gen){
    var i=0;
    function step(){
      if(gen!==applyGen)return;
      var end=Math.min(i+2500,onlyCells.length);
      for(;i<end;i++){
        if(showAll)onlyCells[i].removeAttribute('hidden');
        else onlyCells[i].setAttribute('hidden','until-found');
      }
      if(i<onlyCells.length){
        if(window.scheduler&&scheduler.yield)scheduler.yield().then(step);
        else setTimeout(step,0);
      }
    }
    step();
  }
  var current=null;
  function apply(showAll,updateUrl){
    document.body.classList.toggle('show-all',showAll);
    btn.checked=showAll;
    /* cells ship hidden=until-found, so initial off needs no DOM work */
    if(current!==showAll&&!(current===null&&!showAll))applyCells(showAll,++applyGen);
    current=showAll;
    showing.textContent=showAll
      ?fmt(ALL)+' characters · all'
      :fmt(BOTH)+' in both fonts';
    note.textContent=showAll
      ?'Showing all '+fmt(ALL)+' hanzi in the union of the two fonts — including '+
       fmt(SEAL_ONLY)+' seal-only and '+fmt(TSAO_ONLY)+' cursive-only (— = not in that font).'+
       ' Sorted by Cangjie code · search with Ctrl+F.'
      :'Showing the '+fmt(BOTH)+' hanzi covered by both fonts, paired per character.'+
       ' Turn the switch on to show all '+fmt(ALL)+' (including seal-only and cursive-only).'+
       ' Sorted by Cangjie code · search with Ctrl+F.';
    document.querySelectorAll('section[data-both]').forEach(function(sec){
      var label=sec.querySelector('.l');
      var n=+(showAll?sec.dataset.all:sec.dataset.both);
      label.textContent=label.dataset.label+' · '+fmt(n);
    });
    if(updateUrl){
      var url=new URL(location.href);
      if(showAll)url.searchParams.set('all','1');else url.searchParams.delete('all');
      try{history.replaceState(null,'',url);}catch(e){}
    }
  }
  var initial=new URLSearchParams(location.search).get('all')==='1';
  apply(initial,false);
  btn.addEventListener('change',function(){apply(btn.checked,true);});
  /* Ctrl+F can find single-font characters while the switch is off
     (hidden=until-found); a match turns the switch on to stay in sync. */
  document.querySelector('main').addEventListener('beforematch',function(){
    if(!btn.checked)apply(true,true);
  });

  /* ---- pager ---- */
  function on(id,fn){var el=document.getElementById(id);
    if(el)el.addEventListener('click',function(e){e.preventDefault();fn();});}
  function vh(){return window.innerHeight||document.documentElement.clientHeight;}
  on('pg-top',function(){window.scrollTo(0,0);});
  on('pg-prev',function(){window.scrollBy(0,-vh());});
  on('pg-next',function(){window.scrollBy(0,vh());});
  on('pg-last',function(){window.scrollTo(0,document.documentElement.scrollHeight);});
})();
""".replace("__BOTH__", str(len(both))).replace("__ALL__", str(len(union))) \
   .replace("__SEAL_ONLY__", str(len(seal_only))) \
   .replace("__TSAO_ONLY__", str(len(tsao_only)))

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#fbf9f3">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#211d16">
<title>篆 · 草 — Seal &amp; Cursive · All Hanzi</title>
<meta name="description" content="{len(both):,} hanzi covered by both Chong Xi Small Seal (left) and mikhailcai cursive (right), paired per character in Cangjie code order; switch to show all {len(union):,} in the union.">
<script>{boot_js}</script>
<style>{css}</style>
<noscript><style>
@font-face{{font-family:"chongxi-seal";src:url("chongxi_seal.otf") format("opentype");font-display:swap}}
@font-face{{font-family:"caoshu";src:url("caoshu.woff2") format("woff2");font-display:swap}}
.cell.only,section[data-both="0"]{{display:block!important}}
.cell.only{{flex:0 0 calc(100%/var(--cols))!important}}
.g,.legend .seal,.legend .tsao{{opacity:1!important}}
#show-all-label,#fontpill,#fontbar{{display:none!important}}
</style></noscript>
</head>
<body>
<div id="fontbar" aria-hidden="true"><i id="fontbar-fill"></i></div>
<header>
  <h1>篆 · 草</h1>
  <p class="sub" id="mode-note">Showing the {len(both):,} hanzi covered by both fonts, paired per character.
  Turn the switch on to show all {len(union):,} (including seal-only and cursive-only).
  Sorted by Cangjie code · search with Ctrl+F.</p>
  <p class="legend">left <span class="seal">篆</span> Chong Xi Small Seal ·
  right <span class="tsao">草</span> cursive · — = not in that font</p>
  <div class="controls">
    <label id="show-all-label" for="show-all">
      <input id="show-all" type="checkbox" switch role="switch"
        aria-label="Show all characters, including those in only one font">
      <span>Show all characters
        <span class="count" id="showing" aria-live="polite">{len(both):,} in both fonts</span>
      </span>
    </label>
  </div>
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
<div id="fontpill" role="status">
  <span class="spin" aria-hidden="true"></span>
  <span id="fontpill-text">Loading fonts ({seal_mb + woff2_mb:.1f} MB)…</span>
  <progress id="fontpill-bar" max="100" value="0" aria-label="Font download progress"></progress>
</div>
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
  無自訂搜尋，直接使用瀏覽器內建 Ctrl+F。**預設只顯示兩字型皆收的
  {len(both):,} 字**；頁首開關（Show all characters）開啟後顯示全部聯集
  {len(union):,} 字（含僅篆 {len(seal_only):,}、僅草 {len(tsao_only):,}），
  分節計數隨之更新，狀態可分享（`?all=1`）。關閉時單字型字以
  `hidden="until-found"` 隱藏，Ctrl+F 仍可找到並自動開啟開關。
- 載入體驗（Modern Web Guidance 原則）：**不遮罩阻擋**——`<head>` 內即以
  高優先級 `fetch()` 並行下載兩字型（篆體原檔約 {seal_mb:.1f} MB + 草書 woff2
  約 {woff2_mb:.1f} MB，合計約 {seal_mb + woff2_mb:.1f} MB），頁面先以淡色
  兜底字形呈現、可瀏覽可搜尋，頂部進度條與左下進度膠囊顯示真實進度
  （MB／百分比／預估秒數），各字型到達即以 CSS Font Loading API 揭示該側字形；
  字型存入 Cache Storage，回訪即時載入。篆體因 CC BY-ND 不得改作，
  故不轉 woff2、不子集化，首次載入較重。另支援深色模式、黏性分節標題、
  `prefers-reduced-motion`／`forced-colors`；無 JS 時顯示全部字＋系統襯線兜底；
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

## 更新紀錄

- **2026-12-18** —— 字形放大看細節：卡片內篆／草由 38px 增至 56px
  （小螢幕 30px 增至 44px），每行欄數相應減少（桌面 11→8 欄）。

- **2026-12-17** —— 建立本專案：fork 上游草書單字型版，加入崇羲篆體，
  左篆右草成對展示兩字型漢字聯集 {len(union):,} 字（皆收 {len(both):,}、
  僅篆 {len(seal_only):,}、僅草 {len(tsao_only):,}），更新覆蓋統計；
  配套 MDict 字典另建 repo 發布。
- **2026-12-18** —— 頁首新增開關（Show all characters）：預設只顯示兩字型
  皆收的 {len(both):,} 字，開啟後顯示全部 {len(union):,} 字，分節計數同步
  更新，狀態可分享（`?all=1`）。字型載入現代化：不遮罩阻擋、`<head>` 內
  高優先級 fetch、進度條／進度膠囊（MB／百分比／預估秒數）、逐字型揭示、
  Cache Storage 回訪即時載入、深色模式、黏性分節標題、
  `prefers-reduced-motion`／`forced-colors` 支援。
- **2026-12-18** —— 依 Modern Web Guidance 審計再修：原生
  `<input type="checkbox" switch>` 開關、`font-size-adjust: from-font`、
  單字型字改 `hidden="until-found"`（開關關閉時 Ctrl+F 仍可找到，
  命中自動開啟開關）、首分節不用 `content-visibility`、切換分批
  `scheduler.yield()` 不阻塞輸入。
- **2026-12-18** —— 每字母區塊末行卡片不再拉寬填滿：卡片固定為行寬的
  固定比例（桌面 11 欄，窄螢幕依寬度減欄），末行與正常行同寬、靠左排列。

## 使用的 Google skill：Modern Web Guidance

本站 2026-12-18 的現代化升級使用 Chrome for Developers 的
**Modern Web Guidance** agent skill（Google／Chrome 官方）：

- 文件：https://developer.chrome.com/docs/modern-web-guidance
- 原始碼：https://github.com/GoogleChrome/modern-web-guidance
- 用法：`npx -y modern-web-guidance@latest search "<use case>"` 搜尋指南，
  `npx -y modern-web-guidance@latest retrieve "<guide-id>"` 取得指南全文；
  本站執行時以 `DISABLE_TELEMETRY=1` 關閉遙測，
  skill 版本 `2026_12_03-43a3eefc`。
- 本站檢索並落實的指南：`visually-stable-font-fallbacks`、
  `optimize-preload-priority`、`switch`、`defer-rendering-heavy-content`、
  `dark-mode`、`progress`、`spinner`、`search-hidden-content`、
  `performance`。
"""

open("README.md", "w", encoding="utf-8").write(readme)

print(f"union={len(union)} both={len(both)} seal_only={len(seal_only)} tsao_only={len(tsao_only)}")
print(f"seal={s} tsao={t} union_stat={u}")
print(f"items={len(items)} extras={len(extras)} index.html={os.path.getsize('index.html'):,} bytes")
