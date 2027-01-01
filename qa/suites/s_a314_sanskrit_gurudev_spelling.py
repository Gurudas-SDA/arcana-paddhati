#!/usr/bin/env python3
"""A314 — «Правописание санскритских слов и „Гурудев“» (Lipikāra, reģistrs A314, 01.01.2027).

Satkirti, 01.01.2027, balss msg 12741 (burtiski, fragments): «… также Гурудев на русском … чтобы он в книге тоже правильно склонялся.
Именительный Гурудев, а от него уже всё склоняется. Мой Гурудев, не мой Гурудева».
Avotu secība (msg 12747): «должна быть первый авторитетный источник — это BBT»; «Стандарты» 14 (rakstība) — Vedabase RU pirmā.

(1) «Гурудев» ir vīriešu dzimtes vārds, nominatīvs «Гурудев»: Гурудев, Гурудева, Гурудеву, Гурудевом, о Гурудеве.
    Nominatīvā / uzrunā «Гурудева» nedrīkst stāvēt («Гурудева, пожалуйста…», «Джая Гурудева!»); datīvā nedrīkst būt «Гурудеве»
    («нашему/своему Гурудеве», «дать Гурудеве»); nav «Гурудевы/Гурудевой»; akuzatīvā «омывать Гурудева» (nevis «Гурудеву»);
    salikteņi «парама-гурудев…» (nominatīvs sarakstā, datīvs «-гурудеву» pēc «предшествовавшим ему»).
    «Джая Вьясадева!» netiek mainīts (krievu «Вьясадева» — nominatīvs, Vedabase RU).
(2) Sanskrita vārdu rakstība kirilicā (punkts 1): viena rakstība visā grāmatā pēc pirmā avota — Vedabase RU (BBT), ja tur vārda nav — «Арчана-дипика» RU 2024
    (Satkirti msg 12747 «должна быть первый авторитетный источник — это BBT»; «Стандарты» 14). Vedabase RU: «гопи-чанданы», «хари-катху», «йога-питхи»,
    «Риг-веда/Сама-веда/Яджур-веда/Атхарва-веда», «Вамшивата», «Гаудия-матхе», «Нарада Муни», «Вриндадеви», «Шри Шука», «мадана-мохана»; AD: «иштадеву».
    Vedabase RU (BBT) pārsvars, Satkirti msg 12747 (01.01.2027): «Туласидеви» (7), «Джахнавидеви» (1), «Лакшмидеви» (23 pret 12), «махабхава» (25 pret 16),
    «Нандимукхи» (3), «Шривасангане» (1), «Сандипани Муни» (48).
    Vedabase pati raksta dažādi vai avota nav (Госвами-пада, Нанда-бхавана, Гаура-премананда, гири-говардхана, чхатра-дхара, Гаудия-патрика) — netiek mainīts (saraksts «спорные»).
Izņēmums: «Эмблема Гаудия-матха» (S msg 6038 «Эмблему не трогаешь, только стих») — «Риши «Ригведы» молятся» netiek mainīts.
Tikai rakstība un locījums: mantras, IAST, EN, transkripti (public/transcripts) un 7.7 citāta pirmā frāze netiek mainīti.
# tehniskais slieksnis Lipikāra, nav S noteikums: nav — visas pārbaudes ir uzdevuma A314 punkti.
usage: python s_a314_sanskrit_gurudev_spelling.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
MOODS = os.path.join(ROOT, "scripts", "moods", "moods.json")
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def strings(o, only_ru_keys=False, key=None):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from strings(v, only_ru_keys, k)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v, only_ru_keys, key)
    elif isinstance(o, str):
        if not only_ru_keys or key in ("ru", "ru-iast", "ru_iast"):
            yield o


W = r"(?<![А-Яа-яЁё])"
E = r"(?![А-Яа-яЁё])"
# (nosaukums, regex) — katrs trāpījums = kļūda
BAD = [
    ("datīvs «Гурудеве» (jābūt «Гурудеву»; «о/при Гурудеве» atļauts)", re.compile(r"(?<!\bо )(?<!\bоб )(?<!\bпри )(?<!\bв )(?<!\bна )" + W + r"[Гг]урудеве" + E)),
    ("«Гурудевы»/«Гурудевой» (nav vārda formas)", re.compile(W + r"[Гг]урудев(?:ы|ой)" + E)),
    ("uzruna/nominatīvs «Гурудева,»/«Гурудева!» teikuma sākumā vai pēc «Джая»", re.compile(r"(?:Джая |«|„|^)Гурудева(?:[,!]| пожалуйста)")),
    ("«омывать Гурудеву» (akuzatīvs: «омывать Гурудева»)", re.compile(r"омывать Гурудеву")),
    ("salikteņi datīvā/nominatīvā ar «-гурудеве/-гурудева»", re.compile(W + r"(?:парама|парамештхи|паратпара)-(?:паратпара-)?гурудеве" + E)),
    ("nominatīvs sarakstā «Гурудев, парама-гурудева,»", re.compile(r"Гурудев, парама-гурудева,")),
]
# obligāti jābūt (pēc labojuma)
WANT = [
    "Гурудев, пожалуйста, предложите эту бхогу",
    "Джая Вьясадева! Джая Гурудев! Джая Прабхупада!",
    "нашему Гурудеву",
    "своему Гурудеву",
    "Можно дать Гурудеву туласи",
    "у Гурудева разрешения служить",
    "моим Гурудевом в Её сварупе",
    "омывать Гурудева",
    "парама-гурудеву, парамештхи-гурудеву, паратпара-гурудеву и парама-паратпара-гурудеву",
    "Гурудев, парама-гурудев, парамештхи-гуру",
]

# (2) vecās rakstības — katrs trāpījums = kļūda; jaunās — obligāti
NB = r"(?<![А-Яа-яЁё\u0300-\u036f\-])"
TERM_BAD = [
    ("«гопичандана» (Vedabase: гопи-чанданы)", re.compile(NB + r"[Гг]опичандан")),
    ("«харикатха» (Vedabase: хари-катху)", re.compile(NB + r"[Хх]арикатх")),
    ("«Йогапитха» (Vedabase: йога-питхи)", re.compile(NB + r"[Йй]огапитх")),
    ("«Ригведа/Самаведа/Яджурведа/Атхарваведа» (Vedabase: Риг-веда …)", re.compile(NB + r"(?:Риг|Сама|Яджур|Атхарва)вед")),
    ("«Вамши-вата» (Vedabase: Вамшивата)", re.compile(NB + r"Вамши-ват")),
    ("«Гаудия Матхе» (Vedabase: Гаудия-матхе)", re.compile(NB + r"Гаудия Матхе")),
    ("«Нарада-муни» (Vedabase: Нарада Муни)", re.compile(NB + r"Нарада-муни")),
    ("«Вринда-деви / Вринда Деви» (Vedabase: Вриндадеви)", re.compile(NB + r"Вринда[- ]Деви(?![А-Яа-яЁё])", re.I)),
    ("«Шри-Шука» (Vedabase: Шри Шука)", re.compile(NB + r"Шри-Шука(?![А-Яа-яЁё])")),
    ("«Мадана-Мохан» (Vedabase: мадана-мохана)", re.compile(NB + r"Мадана-Мохан")),
    ("«ишта-дева» (AD: иштадеву)", re.compile(NB + r"ишта-дев")),
    ("«Туласи-деви» (Vedabase: Туласидеви)", re.compile(NB + r"Туласи-деви")),
    ("«Джахнави-деви» (Vedabase: Джахнавидеви)", re.compile(NB + r"Джахнави-деви")),
    ("«Лакшми-деви / Лакшми Деви» (Vedabase: Лакшмидеви)", re.compile(NB + r"Лакшми[- ][Дд]еви")),
    ("«маха-бхава» (Vedabase: махабхава)", re.compile(NB + r"[Мм]аха-бхав")),
    ("«Нанди-мукхи» (Vedabase: Нандимукхи)", re.compile(NB + r"Нанди-мукхи")),
    ("«Шривас-ангане» (Vedabase: Шривасангане)", re.compile(NB + r"Шривас-ангане")),
    ("«Вринде-деви / Вринду Деви / Вринды-деви» (Vedabase «Вриндадеви» не склоняется)", re.compile(NB + r"Вринд[аеуы][- ][Дд]еви(?![А-Яа-яЁё\u0300-\u036f\-])")),
    # «хари-джана» — vienīgā vieta ir sadaļā «gaudiya-emblem» (S msg 6038 «Эмблему не трогаешь»): netiek mainīts; s101 to sargā
    ("«Сандипани-муни» (Vedabase: Сандипани Муни)", re.compile(NB + r"Сандипани-муни")),
]
TERM_WANT = ["гопи-чандана", "хари-катху", "Йога-питхи", "Риг-веда", "Сама-веда", "Яджур-веда", "Атхарва-веда", "Вамшивату", "Гаудия-матхе", "Нарада Муни",
             "Вриндадеви", "Шри Шука", "Мадана-мохан", "иштадев",
             "Туласидеви", "Джахнавидеви", "Лакшмидеви", "махабхав", "Нандимукхи", "Шривасангане", "Сандипани Муни"]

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
    for name, rx in BAD:
        hits = [m.group(0) + " ← " + t[max(0, m.start() - 25):m.end() + 25] for t in texts for m in rx.finditer(t)]
        check(fn, f"(1) nav: {name} ({len(hits)})", not hits, hits[:3])
    for name, rx in TERM_BAD:
        # S msg 6038 (21.10): «Эмблему не трогаешь, только стих» — «Риши «Ригведы» молятся» (gaudiya-emblem) netiek mainīts
        hits = [m.group(0) + " ← " + t[max(0, m.start() - 25):m.end() + 25] for t in texts if "Риши «Ригведы» молятся" not in t for m in rx.finditer(t)]
        check(fn, f"(2) nav: {name} ({len(hits)})", not hits, hits[:3])
    if fn in ("book.ru.json", "book.ru-iast.json"):
        joined = "\n".join(texts)
        miss = [w for w in WANT if w not in joined]
        check(fn, "(1) pareizās formas ir", not miss, miss)
        check(fn, "(1) «Джая Вьясадева!» nemainīts", "Джая Вьясадева!" in joined)
        miss2 = [w for w in TERM_WANT if w not in joined]
        check(fn, "(2) jaunās rakstības ir", not miss2, miss2)
        check(fn, "(1) 7.7 citāta pirmā frāze nemainīta", "Итак, эту тарелку с маха-прасадом Радхи и Кришны" in joined)

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
