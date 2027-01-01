"""A303 — Satkirti msg 12441 + 12445; vārdu secība 2. rindā — msg 12846, 01.01.2027: «7.1, измени действие „совершите поклон перед входом в комнату божеств“ — просто поменяй» (+ 7.5 «совершите поклон», 31.12) («Идеально, вноси это в книгу»): 7. nodaļa «Предложение бхоги», 7.1 «Подготовка».
Instruction bloki pēc «Подготовьте тарелки с бхогой.» TIEŠI šādā secībā (burtiski no S vārdiem):
RU: 1. Подготовьте тарелки с бхогой. 2. Совершите поклон перед входом в комнату Божеств. 3. Очистите руки водой из панча-патры.
    4. Постучите… войдите в комнату Божеств. 5. Очистите колокольчик водой из панча-патры. 6. Звоня в колокольчик, закройте занавес алтаря.
    7. Очистите столик водой из панча-патры.
EN: 2. Before entering the Deity room, offer obeisances. 3. Purify your hands with water from the ⟦pañca-pātra⟧.
    5. Purify the bell with water from the ⟦pañca-pātra⟧.  Vecā rinda («затем колокольчик» / «then the bell») nav.
Pārbaude data/book.ru-iast.json, book.ru.json (kirilicas ⟦⟧ forma kā blakus rindām), book.json (EN).
usage: python s_a303_bhoga_prep_obeisance.py [data mape]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "data")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:400]}".rstrip(), flush=True)


RU = [
    "Подготовьте тарелки с ⟦бхогой⟧.",
    "Совершите поклон перед входом в комнату Божеств.",
    "Очистите руки водой из ⟦панча-патры⟧.",
    "Постучите, или хлопните в ладоши, или позвоните в колокольчик и, прославляя Господа Его именем, войдите в комнату Божеств.",
    "Очистите колокольчик водой из ⟦панча-патры⟧.",
    "Звоня в колокольчик, закройте занавес алтаря.",
    "Очистите столик водой из ⟦панча-патры⟧.",
]
EN = [
    "Prepare the plates with ⟦bhoga⟧.",
    "Before entering the Deity room, offer obeisances.",
    "Purify your hands with water from the ⟦pañca-pātra⟧.",
    "Knock, or clap your hands, or ring the bell and, glorifying the Lord by His name, enter the Deity room.",
    "Purify the bell with water from the ⟦pañca-pātra⟧.",
    "While ringing the bell, close the altar curtain.",
    "Purify the small table with water from the ⟦pañca-pātra⟧.",
]
for fn, want in (("book.ru-iast.json", RU), ("book.ru.json", RU), ("book.json", EN)):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    sec = [s for s in d["sections"] if s["id"] == "offering-bhoga"][0]
    sub = [u for u in sec["subsections"] if u["id"] == "preparation"][0]
    ins = [b["content"] for b in sub["content"] if b["type"] == "instruction"]
    ins = ins[ins.index(want[0]):] if want[0] in ins else ins
    check(fn, "1 7.1 instruction bloki = 7 rindas S secībā (msg 12441/12445)", ins == want, ins)
    txt = json.dumps(sec, ensure_ascii=False)
    check(fn, "2 vecās rindas «затем колокольчик» / «then the bell» nav", "затем колокольчик" not in txt and "then the bell" not in txt, "")
    check(fn, "3 7. nodaļā nav «сделайте поклон» (noteikums 40б p. 8: viena darbība — viens nosaukums; 7.5 «совершите поклон»)", "сделайте поклон" not in txt.lower(), "")
    if fn != "book.json":
        t75 = [b["content"] for u in sec["subsections"] if u["id"] == "bhoga-procedure" for b in u["content"] if isinstance(b.get("content"), str)]
        check(fn, "4 7.5 «Закончив повторять ⟦мантры⟧, совершите поклон.»", any("Закончив повторять ⟦мантры⟧, совершите поклон." in t for t in t75), t75)
print(f"{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
