# -*- coding: utf-8 -*-
"""計算篆（崇羲篆體）、草（草書）及兩者聯集對臺灣甲/乙表與
香港常用字字形表的覆蓋率，並輸出未覆蓋字。

輸出：
- coverage_stats.json：{字表: {seal/tsao/union: {label,total,covered,rate,missing}}}
- list_*.txt：乾淨字表
- missing_*.txt（草書，沿用上游檔名）、missing_seal_*.txt、missing_union_*.txt
- coverage_missing.txt：三者摘要
"""
import json
from fontTools.ttLib import TTFont

FONTS = {
    "seal": "chongxi_seal.otf",
    "tsao": "草书.ttf",
}
LABELS = {"seal": "篆·崇羲篆體", "tsao": "草·草書", "union": "聯集"}
TW_JSON = "variant-WordCharacter.json"
HK_RAW = "hk_common_raw.txt"


def is_cjk(cp):
    return (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF
            or 0x20000 <= cp <= 0x2EBEF or 0xF900 <= cp <= 0xFAFF)


sets = {}
for who, path in FONTS.items():
    cmap = TTFont(path, lazy=True).getBestCmap()
    sets[who] = {chr(cp) for cp in cmap if is_cjk(cp)}
sets["union"] = sets["seal"] | sets["tsao"]

tw = json.load(open(TW_JSON, encoding="utf-8"))
tw_a = [ch for k, ch in tw.items() if k.startswith("A")]
tw_b = [ch for k, ch in tw.items() if k.startswith("B")]

hk_chars = []
for line in open(HK_RAW, encoding="utf-8"):
    line = line.rstrip("\n")
    if "\t" not in line:
        continue
    ch = line.split("\t")[0]
    if ch:
        hk_chars.append(ch)
hk = list(dict.fromkeys(hk_chars))


def uniq(chars):
    return list(dict.fromkeys(chars))


tables = {
    "tw_common": ("臺灣常用字(甲表)", uniq(tw_a)),
    "tw_less_common": ("臺灣次常用字(乙表)", uniq(tw_b)),
    "hk_common": ("香港常用字字形表", hk),
}

res = {}
summary_lines = []
for name, (label, chars) in tables.items():
    res[name] = {}
    with open(f"list_{name}.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(chars) + "\n")
    for who in ("seal", "tsao", "union"):
        cov = [ch for ch in chars if ch in sets[who]]
        miss = [ch for ch in chars if ch not in sets[who]]
        res[name][who] = {
            "label": label, "total": len(chars), "covered": len(cov),
            "rate": len(cov) / len(chars) if chars else 0.0,
            "missing": len(miss),
        }
        print(f"{name} ({label}) {LABELS[who]}: {len(cov)}/{len(chars)} "
              f"= {len(cov)/len(chars)*100:.2f}%  (缺 {len(miss)})")
        prefix = {"seal": "missing_seal_", "tsao": "missing_",
                  "union": "missing_union_"}[who]
        with open(f"{prefix}{name}.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(miss) + ("\n" if miss else ""))
        summary_lines.append(
            f"{label} {LABELS[who]}：{len(cov)}/{len(chars)} "
            f"= {len(cov)/len(chars)*100:.2f}%，未覆蓋 {len(miss)} 字：")
        summary_lines.append("".join(miss))
        summary_lines.append("")

json.dump(res, open("coverage_stats.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
open("coverage_missing.txt", "w", encoding="utf-8").write("\n".join(summary_lines))
print("saved: coverage_stats.json, list_*.txt, missing_*.txt, "
      "missing_seal_*.txt, missing_union_*.txt, coverage_missing.txt")
