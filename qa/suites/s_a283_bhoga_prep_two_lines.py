"""A283 — Satkirti msg 11710 (30.12.2026), burtiski: nodaļa 7 «Предложение бхоги», 7.1 «Подготовка» (offering-bhoga / preparation), divas rindas:
1) bija «…произнесите ⟦мантру⟧ очищения:» → «…прочитайте ⟦мантру⟧ очищения:» (tikai viens vārds)
2) bija «Произнося «⟦ш́рӣ виш̣н̣у⟧», окропите этой водой голову:» → «Произнося три раза «⟦ш́рӣ виш̣н̣у⟧», окропите голову водой:»
Pieņemšana: ru, ru-iast, en (en: «recite» 1. rindā, «three times» 2. rindā; pārējais EN teksts nemainīts).
# tehniskais slieksnis Lipikāra, nav S noteikums: bloki meklēti pēc apakšnodaļas id (preparation).
usage: python s_a283_bhoga_prep_two_lines.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


R1 = "Налейте из ⟦панча-патры⟧ немного воды в правую ладонь и, держа её на уровне сердца, прочитайте ⟦мантру⟧ очищения:"
CASES = (
    ("book.ru.json", R1, "Произнося три раза «⟦ш́рӣ виш̣н̣у⟧», окропите голову водой:", "произнесите ⟦мантру⟧ очищения", "окропите этой водой голову"),
    ("book.ru-iast.json", R1, "Произнося три раза «⟦śrī viṣṇu⟧», окропите голову водой:", "произнесите ⟦мантру⟧ очищения", "окропите этой водой голову"),
    ("book.json",
     "Pour a little water from the ⟦pañca-pātra⟧ into your right palm and, holding it at heart level, recite the ⟦mantra⟧ of purification:",
     "While saying “⟦śrī viṣṇu⟧” three times, sprinkle water on your head:",
     "say the ⟦mantra⟧ of purification", "sprinkle this water on your head"),
)


def find(o, sid):
    if isinstance(o, dict):
        if o.get("id") == sid and "content" in o:
            return o
        for v in o.values():
            r = find(v, sid)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = find(v, sid)
            if r:
                return r
    return None


for fn, new1, new2, old1, old2 in CASES:
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    ch = find(d, "offering-bhoga")
    sub = {s["id"]: s for s in ch["subsections"]}
    pre = [b["content"] for b in sub["preparation"]["content"] if isinstance(b.get("content"), str)]
    check(fn, "1 7.1 «…прочитайте/recite мантру очищения:»", new1 in pre and not any(old1 in t for t in pre), pre[:4])
    check(fn, "2 7.1 «…три раза / three times… голову водой:»", new2 in pre and not any(old2 in t for t in pre), pre[:6])
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
