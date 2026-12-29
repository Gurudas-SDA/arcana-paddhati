"""A255 — Satkirti 27.12 «Упачара: не „лампа“, а „лампада“» (msg 11211, vēlāk pārsūtīts L).
Pieņemšana: RU un ru-iast (data/book.ru.json, data/book.ru-iast.json) — visās vietās, arī virsrakstos, nav formas «лампа / лампу / лампы / лампой …» (\\bламп(?!ад));
vienmēr «лампада» attiecīgajā locījumā (piem. «Дипа (лампада с топленым маслом)», «Предложите лампаду с топленым маслом», «как символ лампады», «камфорная лампада», «с камфорной лампадой»).
# tehniskais slieksnis Lipikāra, nav S noteikums: kontroles frāzes zemāk — vietas, kas bija origin/main.
usage: python s_a255_lampada.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []
PHRASES = ["Дипа (лампада с топленым маслом)", "Предложите лампаду с топленым маслом.", "как символ лампады с топленым маслом",
           "камфорная лампада, лампада с топленым маслом", "с камфорной лампадой", "Лампада с топленым маслом"]


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)
    elif isinstance(o, str):
        yield o


for fn in ("book.ru.json", "book.ru-iast.json"):
    blob = "\n".join(strings(json.load(open(os.path.join(DATA, fn), encoding="utf-8"))))
    bad = [m.group(0) for m in re.finditer(r"(?i)\bламп(?!ад)\w*", blob)]
    check(fn, "nav formu «лампа/лампу/лампы/лампой» (\\bламп(?!ад))", not bad, bad)
    for p in PHRASES:
        check(fn, f"ir «{p}»", p in blob, p)
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
