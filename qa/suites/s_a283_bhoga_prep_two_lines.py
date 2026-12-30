"""A283 v3 — Satkirti msg 11724 (30.12.2026), burtiski: «Не произнести мантру очищения, я тебе говорил, а прочитать мантру очищения» — 1. rinda «…прочитайте ⟦мантру⟧ очищения:» / EN «recite the ⟦mantra⟧ of purification:»; 2. rinda kā v2.
A283 v2 — Satkirti msg 11716 (30.12.2026, atceļ 11710), burtiski (tr-11716.txt): «Не так. Произнесите мантру очищения… Затем окропите этой водой голову, произнося Шри Вишну, Шри Вишну, Шри Вишну»
Nodaļa 7 «Предложение бхоги», 7.1 «Подготовка» (offering-bhoga / preparation):
1) 1. rinda paliek sākotnējā: «…произнесите ⟦мантру⟧ очищения:» (EN «say the ⟦mantra⟧ of purification:»)
2) 2. rinda: ru/ru-iast «Затем окропите этой водой голову, произнося:»; EN «Then sprinkle this water on your head, saying:»; mantras bloks zem tās («śrī viṣṇu» ×3) nemainīts.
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
    ("book.ru.json", R1, "Затем окропите этой водой голову, произнося:", "произнесите ⟦мантру⟧", "Произнося"),
    ("book.ru-iast.json", R1, "Затем окропите этой водой голову, произнося:", "произнесите ⟦мантру⟧", "Произнося"),
    ("book.json",
     "Pour a little water from the ⟦pañca-pātra⟧ into your right palm and, holding it at heart level, recite the ⟦mantra⟧ of purification:",
     "Then sprinkle this water on your head, saying:",
     "say the ⟦mantra⟧", "While saying"),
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
    check(fn, "1 7.1 «…прочитайте/recite мантру очищения:» (v3, 11724)", new1 in pre and not any(old1 in t for t in pre), pre[:4])
    check(fn, "2 7.1 «Затем окропите этой водой голову, произнося:» / «Then sprinkle…, saying:»", new2 in pre and not any(old2 in t for t in pre), pre[:6])
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
