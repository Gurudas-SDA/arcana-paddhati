"""A235 — Satkirti msg 10856, 10859 (28.12.2026), burtiski:
«Порядок подношения бхоги» → «Порядок предложения бхоги»; «Пишем „предложение бхоги“».
Pieņemšana (tikai krievu teksts: ru, ru-iast un to avoti; en/citas valodas, URL/id (offering-bhoga) netiek mainīti):
  a) nodaļa offering-bhoga RU/ru-iast: nosaukums «Порядок предложения бхоги»; «Утреннее предложение бхоги и мангала-арати»;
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
    for sid, want in (("offering-bhoga", "Порядок предложения бхоги"), ("morning-bhoga-arati", "Утреннее предложение бхоги и мангала-арати"),
                      ("raja-bhoga-offering", "Предложение раджа-бхоги и арати")):
        n = find(b, sid)
        check(fn, f"a [{sid}] название «{want}»", bool(n) and n["title"] == want, n and n["title"])
    ts = titles(b, set())
    check(fn, "a даршан «… о предложении бхоги, Вриндаван»", ts == {"Даршан Шри Прем Прайоджана Прабху о предложении бхоги, Вриндаван"}, ts)
    bad = RX.findall(open(os.path.join(DATA, fn), encoding="utf-8").read())
    check(fn, "b нет «подношени* бхог*»", not bad, bad[:5])
    check(fn, "c «Подношение завтрака» и «подношение цветов» не тронуты", "Подношение завтрака" in open(os.path.join(DATA, fn), encoding="utf-8").read())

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
