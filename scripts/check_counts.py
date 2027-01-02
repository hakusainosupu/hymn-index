#!/usr/bin/env python3
"""歌集数・件数の表記が manifest / ページ / README / メタデータで一致するか確認する。

data/manifest.json を正とし、index.html の本文とメタデータ
(meta description / OGP / Twitter / JSON-LD)、README.md の
「Nの歌集」「全N件」表記が現在の数と一致すること、
紹介文に音源再生と著作権情報への言及があることを確かめる。
更新履歴中の過去の件数は対象外 (メタデータと冒頭の説明のみ見る)。
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
manifest = json.loads((ROOT / "data/manifest.json").read_text(encoding="utf-8"))
books = len(manifest["books"])
total = manifest["total"]
assert sum(b["count"] for b in manifest["books"]) == total, "manifest の合計が合いません"

index = (ROOT / "index.html").read_text(encoding="utf-8")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
errors = []

count_phrases = [f"{books}の歌集", f"全{total:,}件"]
for phrase in count_phrases:
    if phrase not in index:
        errors.append(f"index.html に「{phrase}」がありません")
    if phrase not in readme:
        errors.append(f"README.md に「{phrase}」がありません")

# メタデータの紹介文4か所 (meta / og / twitter / JSON-LD)
head = index.split("</head>", 1)[0]
descriptions = re.findall(r'(?:name="description"|property="og:description"|'
                          r'name="twitter:description") content="([^"]*)"', head)
descriptions += re.findall(r'"description":"([^"]*)"', head)
if len(descriptions) != 4:
    errors.append(f"メタデータの紹介文が4か所ではなく {len(descriptions)} か所です")
for d in descriptions:
    for phrase in count_phrases + ["音源再生", "著作権"]:
        if phrase not in d:
            errors.append(f"メタデータの紹介文に「{phrase}」がありません: {d}")
    # 古い件数が混ざっていないか
    for m in re.findall(r"(\d+)の歌集|全([\d,]+)件", d):
        found_books, found_total = m
        if found_books and int(found_books) != books:
            errors.append(f"メタデータに古い歌集数 {found_books} があります: {d}")
        if found_total and int(found_total.replace(",", "")) != total:
            errors.append(f"メタデータに古い件数 {found_total} があります: {d}")

for phrase in ["音源を再生でき", "著作権情報も表示します", "/ 著作権"]:
    if phrase not in readme:
        errors.append(f"README.md に「{phrase}」がありません")

if errors:
    print("表記のずれがあります:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {books}歌集・全{total:,}件で、ページ・メタデータ・READMEが一致しています。")
