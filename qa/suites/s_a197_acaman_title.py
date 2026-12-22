"""A197 — S msg 9276 (22.12): «Ачаман — вкушение воды» заменить на «Ачаман — очищение водой»
Заголовок подраздела (Храмовый стандарт → Ежедневные обязанности в брахма-мухурту): book.ru.json и book.ru-iast.json
содержат «Ачаман — очищение водой» и не содержат «Совершение ачамана: вкушение воды для очищения».
usage: python s_a197_acaman_title.py
"""
import json
import os
import sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
NEW = "Ачаман — очищение водой"
OLD = "Совершение ачамана: вкушение воды для очищения"
res = []


def titles(n, out):
    if isinstance(n, dict):
        t = n.get("title")
        if isinstance(t, str):
            out.append(t)
        for v in n.values():
            titles(v, out)
    elif isinstance(n, list):
        for v in n:
            titles(v, out)
    return out


for fn in ("book.ru.json", "book.ru-iast.json"):
    t = titles(json.load(open(os.path.join(DATA, fn), encoding="utf-8")), [])
    ok1 = NEW in t
    ok2 = OLD not in t
    res += [ok1, ok2]
    print(f"  [{'PASS' if ok1 else 'FAIL'}] {fn} содержит «{NEW}»", flush=True)
    print(f"  [{'PASS' if ok2 else 'FAIL'}] {fn} не содержит «{OLD}»", flush=True)
sys.exit(0 if all(res) else 1)
