#!/usr/bin/env python3
"""A294c — «Русский стиль, глава 7: три проверки по источникам» (Lipikāra, reģistrs A294c, 01.01.2027; S rīta atskaitē 01.01 «проверяю сам»).

(6) 7.7 Gurudeva citāts (daršans 25.11.2025, 08:08): EN «…and then you can distribute to all the Vaiṣṇavas.» → RU «…а затем можете раздать всем вайшнавам.»
    (nevis «раздать все вайшнавам»). Jēga nemainās — tikai locījums (datīvs «всем» = «to all»). Citāta 1. frāze netiek mainīta.
(7) «маха-прасад» — viena rakstība visā RU grāmatas datos, pēc avota: Vedabase RU (CC Antya 16.59 «называемые маха-прасадом», Madhya 12.197 «маха-прасад»),
    «Арчана-дипика» RU 2024 (29 vietas «маха-прасад», t.sk. satura rādītājs «предложение маха-прасада»); «Стандарты» noteikums 14 — rakstība no vedabase.io.
    «махапрасад» vienā vārdā prozā nedrīkst palikt (data/book.ru*.json, data/pereskaz.ru.json, scripts/moods/moods.json ru/ru-iast). Sanskrits ar diakritiku («маха̄-праса̄дам̇») un citu valodu teksti (uk) netiek aiztikti;
    lekciju CA transkripti (public/transcripts) netiek aiztikti.
(8) Satkirti balss msg 12738: «прасад / маха-прасад» krievu tekstā tiek locīts — nelocītā «…прасадам» vienskaitlī nedrīkst palikt («давая маха-прасад», «предлагают прасад»,
    «приходили получить прасад», «за прасадом приходят»); sanskrits ar diakritiku un «идам асанам» neskarti. Avots: Vedabase RU («маха-прасадом» Антья 16.59, «маха-прасаду» Антья 11.20).
# tehniskais slieksnis Lipikāra, nav S noteikums: nav — visas pārbaudes ir uzdevuma A294c punkti.
usage: python s_a294c_russian_style_ch7.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
MOODS = os.path.join(ROOT, "scripts", "moods", "moods.json")
results = []

ONEWORD = re.compile(r"(?<![\w\u0304\u0323])[Мм]ахапрасад[а-яё]*")
HYPHEN = re.compile(r"(?<![\w\u0304\u0323])[Мм]аха-прасад[а-яё]*")
PRASADAM = re.compile(r"(?<![\w\u0304\u0323])[Пп]расадам(?!\w)")
WANT8 = ["давая маха-прасад,", "предлагают прасад,", "предлагают прасад и так далее", "приходили получить прасад."]
OLD6 = "раздать все вайшнавам"
NEW6 = "раздать всем вайшнавам"


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def strings(o, only_ru_keys=False, key=None):
    """Visas virknes; only_ru_keys — tikai vērtības zem atslēgām ru / ru-iast (moods.json)."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from strings(v, only_ru_keys, k)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v, only_ru_keys, key)
    elif isinstance(o, str):
        if not only_ru_keys or key in ("ru", "ru-iast", "ru_iast"):
            yield o


targets = [
    (os.path.join(DATA, "book.ru.json"), False),
    (os.path.join(DATA, "book.ru-iast.json"), False),
    (os.path.join(DATA, "pereskaz.ru.json"), False),
    (MOODS, True),
]
for path, only_ru in targets:
    fn = os.path.basename(path)
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    texts = list(strings(d, only_ru))
    joined = "\n".join(texts)
    h = ONEWORD.findall(joined)
    check(fn, f"(7) nav «махапрасад…» vienā vārdā prozā ({len(h)})", not h, h[:3])
    check(fn, "(7) «маха-прасад» (ar defisi, kā Vedabase RU) ir", bool(HYPHEN.search(joined)))
    pr = PRASADAM.findall(joined)
    check(fn, f"(8) nav nelocītās «прасадам» ({len(pr)})", not pr)
    if fn == "pereskaz.ru.json":
        check(fn, "(8) «за прасадом приходят»", "за прасадом приходят" in joined)
    else:
        check(fn, "(8) jaunās formas (маха-прасад / прасад) ir", all(w in joined for w in WANT8), [w for w in WANT8 if w not in joined])
    old = [t for t in texts if OLD6 in t]
    check(fn, f"(6) nav «{OLD6}» ({len(old)})", not old)
    if fn != "pereskaz.ru.json":
        new = [t for t in texts if NEW6 in t]
        check(fn, f"(6) ir «{NEW6}»", bool(new))
        check(fn, "(6) 1. frāze «Бхогу Божеству предлагает Гурудев…» nemainīta (ja tāda ir)", all(
            "Итак, эту тарелку с маха-прасадом Радхи и Кришны" in t for t in new) if new else True)

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
