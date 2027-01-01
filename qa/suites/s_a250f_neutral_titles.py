#!/usr/bin/env python3
"""A250f — Satkirti msg 11081–11084, 28.12.2026, balss, burtiski:
«Не после трапезы Господа, а после предложения Господу.»
«само название, оно должно быть нейтральным. Это как от третьего лица. Но когда идёт уже действие, да, там можно написать «предложите там то-то, сделайте ачаман»»
«77 пиши предложение маха-прасада»
Satkirti 28.12 msg 11088 neiebilda pret «Омовение» (ru «Омовение», en «Bathing»; id taking-bath, 1.2 «Ежедневные обязанности, совершаемые в брахма-мухурту»).
Pieņemšana: apakšnodaļu nosaukumi (RU, RU-IAST, EN) — 7.6 «После предложения Господу» / «After the offering to the Lord»,
7.7 «Предложение махапрасада» / «Offering mahā-prasād»; id nemainīti; soļu teksts paliek pavēles izteiksmē; vecie nosaukumi grāmatā nekur neparādās.
Citas valodas (lv, uk, de, fr, es, it, hu, pt, lt) nosaukumus tulko nakts izlaidums — šeit netiek pārbaudītas.
usage: python s_a250f_neutral_titles.py [data-dir]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "data")
res = []

WANT = {
    "ru": {"after-lords-meal": "После предложения Господу", "maha-prasad-distribution": "Предложение маха-прасада", "taking-bath": "Омовение"},
    "ru-iast": {"after-lords-meal": "После предложения Господу", "maha-prasad-distribution": "Предложение маха-прасада", "taking-bath": "Омовение"},
    "en": {"after-lords-meal": "After the offering to the Lord", "maha-prasad-distribution": "Offering mahā-prasād", "taking-bath": "Bathing"},
}
OLD = {
    "ru": ["После трапезы Господа", "Предложите маха-прасад Гурудеву и остальным", '"title": "Совершите омовение"'],
    "ru-iast": ["После трапезы Господа", "Предложите маха-прасад Гурудеву и остальным", '"title": "Совершите омовение"'],
    "en": ["After the Lord's meal", "Offer mahā-prasād to Gurudev and others", '"title": "Take a bath"'],
}


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def titles(d):
    out = {}

    def walk(o):
        if isinstance(o, dict):
            if "id" in o and "title" in o:
                out.setdefault(o["id"], []).append(o["title"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d)
    return out


for lang, want in WANT.items():
    fn = "book.json" if lang == "en" else f"book.{lang}.json"
    raw = open(os.path.join(DATA, fn), encoding="utf-8").read()
    t = titles(json.loads(raw))
    for sid, ttl in want.items():
        check(fn, f"{sid}: nosaukums «{ttl}» (S msg 11081–11084)", t.get(sid) == [ttl], t.get(sid))
    for old in OLD[lang]:
        check(fn, f"vecais nosaukums «{old}» grāmatā vairs nav", old not in raw, "")

print(f"A250f: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
