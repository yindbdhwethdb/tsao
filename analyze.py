# -*- coding: utf-8 -*-
"""分析倉頡碼錶與篆（崇羲篆體）、草（草書）兩字型及聯集的覆蓋率。
結果寫入 report.txt（UTF-8）；covered_chars.txt 維持上游草書版，
union_chars.txt 由 build.py 產生。
"""
from fontTools.ttLib import TTFont

DICT = "cangjie5.dict.yaml"
FONTS = {"seal 篆·崇羲篆體": "chongxi_seal.otf", "tsao 草·草書": "草书.ttf"}
OUT = "report.txt"

lines = open(DICT, encoding="utf-8").read().splitlines()
data_start = next(i + 1 for i, l in enumerate(lines) if l.strip() == "...")

entries = []
for l in lines[data_start:]:
    if not l.strip():
        continue
    parts = l.split("\t")
    if len(parts) < 2:
        continue
    entries.append((parts[0], parts[1]))

single = [(t, c) for t, c in entries if len(t) == 1]
uniq = {}
for t, c in single:
    if t not in uniq:
        uniq[t] = c


def is_cjk(cp):
    return (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF
            or 0x20000 <= cp <= 0x2EBEF or 0xF900 <= cp <= 0xFAFF)


r = ["== 碼錶 (cangjie5.dict.yaml) ==",
     f"資料列總數: {len(entries)}",
     f"單字列數: {len(single)}",
     f"去重後單字數: {len(uniq)}",
     ""]

sets = {}
for label, path in FONTS.items():
    cmap = TTFont(path, lazy=True).getBestCmap()
    hanzi = {chr(cp) for cp in cmap if is_cjk(cp)}
    sets[label] = hanzi
    covered = [ch for ch in uniq if ch in hanzi]
    in_font_not_dict = [ch for ch in hanzi if ch not in uniq]
    r += [f"== 字型 ({label} · {path}) ==",
          f"cmap 總碼點: {len(cmap)}",
          f"其中漢字(含擴展/相容): {len(hanzi)}",
          f"其中非漢字(標點/符號/西文等): {len(cmap) - len(hanzi)}",
          f"碼錶單字中被字型覆蓋(漢字): {len(covered)}",
          f"碼錶單字中未被覆蓋: {len(uniq) - len(covered)}",
          f"覆蓋率(覆蓋/碼錶單字): {len(covered)/len(uniq)*100:.2f}%",
          f"字型漢字但不在碼錶: {len(in_font_not_dict)}",
          "字型有但碼錶無: " + "".join(sorted(in_font_not_dict)),
          ""]

seal = sets["seal 篆·崇羲篆體"]
tsao = sets["tsao 草·草書"]
union = seal | tsao
covered = [ch for ch in union if ch in uniq]
r += ["== 聯集 ==",
      f"聯集漢字: {len(union)}（兩者皆收 {len(seal & tsao)}；"
      f"僅篆 {len(seal - tsao)}；僅草 {len(tsao - seal)}）",
      f"可對應碼錶單字: {len(covered)}",
      f"碼錶覆蓋率: {len(covered)/len(uniq)*100:.2f}%",
      ""]

open(OUT, "w", encoding="utf-8").write("\n".join(r))
print(f"report written to {OUT}")
print("\n".join(r))
