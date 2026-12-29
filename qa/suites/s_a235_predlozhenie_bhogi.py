"""A235 — Satkirti msg 10856, 10859 (28.12.2026), burtiski:
«Порядок подношения бхоги» → «Порядок предложения бхоги»; «Пишем „предложение бхоги“».
A235 precizējums (msg 10863): «не „Порядок предложения бхоги“, а просто „Предложение бхоги“» — nodaļas offering-bhoga nosaukums RU/ru-iast = «Предложение бхоги»;
«(см. порядок предложения)» 11:55 un 3:40 (frāzes paliek); EN nosaukums nemainīts.
Pieņemšana (tikai krievu teksts: ru, ru-iast un to avoti; en/citas valodas, URL/id (offering-bhoga) netiek mainīti):
  a) nodaļa offering-bhoga RU/ru-iast: nosaukums «Предложение бхоги»; «Утреннее предложение бхоги и мангала-арати»;
     «Предложение раджа-бхоги и арати»; daršanu nosaukumi «… о предложении бхоги, Вриндаван»;
  b) visā ru/ru-iast datos, moods.json, ch99 avotā (+ en_cache atslēgas), lib/ components/ app/ scripts/formats nav «подношени* бхог*»
     (arī ar vienu vārdu starpā, arī ⟦бхоги⟧; ar ⟦⟧ noņemtiem);
  c) citi «подношение» (Божествам, завтрака, цветов…) NEMAINĪTI: «Подношение завтрака», «подношение цветов» paliek.
usage: python s_a235_predlozhenie_bhogi.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []
RX = re.compile(r"подношени\w*[\s⟦⟧]+(?:[^\s⟦⟧]+[\s⟦⟧]+)?(?:\w+-)?бхог", re.I)


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def find(n, i):
    if isinstance(n, dict):
        if n.get("id") == i and "title" in n:
            return n
        for v in n.values():
            r = find(v, i)
            if r:
                return r
    elif isinstance(n, list):
        for v in n:
            r = find(v, i)
            if r:
                return r
    return None


def titles(n, out):
    if isinstance(n, dict):
        t = n.get("title")
        if isinstance(t, str) and t.startswith("Даршан Шри Прем Прайоджана Прабху о "):
            out.add(t)
        for v in n.values():
            titles(v, out)
    elif isinstance(n, list):
        for v in n:
            titles(v, out)
    return out


for fn in ("book.ru.json", "book.ru-iast.json"):
    b = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    for sid, want in (("offering-bhoga", "Предложение бхоги"), ("morning-bhoga-arati", "Утреннее предложение бхоги и мангала-арати"),
                      ("raja-bhoga-offering", "Предложение раджа-бхоги и арати")):
        n = find(b, sid)
        check(fn, f"a [{sid}] название «{want}»", bool(n) and n["title"] == want, n and n["title"])
    n_all = []
    def alltitles(x):
        if isinstance(x, dict):
            if isinstance(x.get("title"), str):
                n_all.append(x["title"])
            for v in x.values():
                alltitles(v)
        elif isinstance(x, list):
            for v in x:
                alltitles(v)
    alltitles(b)
    check(fn, "a «Предложение бхоги» — ровно один заголовок (нет дубликата)", n_all.count("Предложение бхоги") == 1, n_all.count("Предложение бхоги"))
    # A238 (S msg 10882, 10885: «Пишем „Поклонение Гурудеву“»): guru-ceremony nosaukums; id un EN nemainīti
    n = find(b, "guru-ceremony")
    check(fn, "e [guru-ceremony] название «Поклонение Гурудеву»", bool(n) and n["title"] == "Поклонение Гурудеву", n and n["title"])
    check(fn, "e нет «Церемония для Гурудева»", "Церемония для Гурудева" not in open(os.path.join(DATA, fn), encoding="utf-8").read())
    # A239 (S msg 10888, gala variants 10894: «7.5 „Подношение Божествам“» → «Предложение бхоги Божествам»): bhoga-procedure nosaukums; id un EN nemainīti
    n = find(b, "bhoga-procedure")
    check(fn, "f [bhoga-procedure] название «Предложение бхоги Божествам»", bool(n) and n["title"] == "Предложение бхоги Божествам", n and n["title"])
    check(fn, "f нет заголовка «Подношение Божествам»", '"title": "Подношение Божествам"' not in open(os.path.join(DATA, fn), encoding="utf-8").read())
    ts = titles(b, set())
    check(fn, "a даршан «… о предложении бхоги, Вриндаван»", ts == {"Даршан Шри Прем Прайоджана Прабху о предложении бхоги, Вриндаван"}, ts)
    raw = open(os.path.join(DATA, fn), encoding="utf-8").read()
    # A267 (S msg 11475, 29.12.2026: «везде пишем „предложение“»): 3:40 «Сделайте подношение (см. порядок предложения)» → «Предложите ⟦бхогу⟧ (см. порядок предложения)»
    check(fn, "d «(см. порядок предложения)» 11:55 и 3:40; S 11475: 3:40 «Предложите ⟦бхогу⟧ (см. порядок предложения)»",
          raw.count("(см. порядок предложения)") == 2 and "(см. порядок подношения)" not in raw and "Предложите ⟦бхогу⟧ (см. порядок предложения)" in raw and "Сделайте подношение (см." not in raw)
    bad = RX.findall(open(os.path.join(DATA, fn), encoding="utf-8").read())
    check(fn, "b нет «подношени* бхог*»", not bad, bad[:5])
    # A267 (S msg 11475): «Подношение завтрака» → «Предложение завтрака» (darbība); «подношение цветов» paliek
    check(fn, "c S 11475: «Предложение завтрака» (nevis «Подношение завтрака»)", "Предложение завтрака" in open(os.path.join(DATA, fn), encoding="utf-8").read() and "Подношение завтрака" not in open(os.path.join(DATA, fn), encoding="utf-8").read())

srcs = [os.path.join("scripts", "moods", "moods.json"), os.path.join("scripts", "moods", "apply_moods.py"),
        os.path.join("scripts", "chapters", "ch99_conclusion", "chapter_ru.md"), os.path.join("scripts", "chapters", "ch99_conclusion", "en_cache.json"),
        os.path.join("scripts", "images_webp.py")]
for top in ("lib", "components", "app", os.path.join("scripts", "formats")):
    for dp, _, fs in os.walk(os.path.join(ROOT, top)):
        for f in fs:
            if f.endswith((".ts", ".tsx", ".js", ".mjs", ".py", ".json", ".md", ".css")):
                srcs.append(os.path.relpath(os.path.join(dp, f), ROOT))
for s in srcs:
    p = os.path.join(ROOT, s)
    if os.path.exists(p):
        bad = RX.findall(open(p, encoding="utf-8", errors="ignore").read())
        check(s, "b нет «подношени* бхог*»", not bad, bad[:5])

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
