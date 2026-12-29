"""A256 — Satkirti msg 11223 (grāmatas saturs), burtiski: «Написано: «Встреча божеств». Надо писать «Приветствие божеств»».
Pieņemšana: apakšnodaļas 2.6 virsraksts RU un ru-iast = «Шрингара-арати — приветствие Божеств» (data/book.ru.json, data/book.ru-iast.json); vecā «встреча Божеств» virsrakstā nav; id nemainās.
# tehniskais slieksnis Lipikāra, nav S noteikums: apakšnodaļa atrasta pēc virsraksta «Шрингара-арати».
usage: python s_a256_greeting_deities.py   (DATA_DIR env = cita data mape)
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


def titles(o):
    if isinstance(o, dict):
        if isinstance(o.get("title"), str):
            yield o["title"]
        for v in o.values():
            yield from titles(v)
    elif isinstance(o, list):
        for v in o:
            yield from titles(v)


for fn in ("book.ru.json", "book.ru-iast.json"):
    ts = [t for t in titles(json.load(open(os.path.join(DATA, fn), encoding="utf-8"))) if t.startswith("Шрингара-арати")]
    check(fn, "virsraksts «Шрингара-арати — приветствие Божеств» ir", "Шрингара-арати — приветствие Божеств" in ts, ts)
    check(fn, "virsrakstā nav «встреча Божеств»", not any("встреча Божеств" in t for t in ts), ts)
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
