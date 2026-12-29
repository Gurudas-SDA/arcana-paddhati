"""A264b — Satkirti (29.12.2026, msg 11507, rediģēts), burtiski:
«Я не вижу нумерации стихов. Я же тебе сказал: как „Брахма-самхита“, как все наши стихи».
(Runa ir par drukas lappusēm; lietotnē numuri ir.)
Cēlonis: scripts/formats/build_formats.py nodaļas līmeņa blokiem nepadeva «numbered» (apakšnodaļām — padeva), tāpēc drukā/EPUB numuru
nebija nodaļām, kas ir viens teksts: «Ямунаштака», «Брахма-самхита», «Пуруша-сукта», «Мангалачарана Гурудева».
Pieņemšana: drukas HTML (to pašu, ko PDF/EPUB) VISĀS sadaļās ar "numbered": true virs katra panta ir numurs — tāds pats kā lietotnē
(lauks «num», citādi kārtas numurs 1, 2, …): Брахма-самхита 1, 29–56; Ямунаштака 1–9; Пуруша-сукта 1–16; Мангалачарана 1–8; ru-iast un en.
usage: python s_a264b_print_verse_numbers.py
"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
spec = importlib.util.spec_from_file_location("build_formats", os.path.join(REPO, "scripts", "formats", "build_formats.py"))
bf = importlib.util.module_from_spec(spec)
sys.argv = sys.argv[:1]
spec.loader.exec_module(bf)

results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


WANT = {  # fixture no S vārdiem (Brahma-saṁhitā 1, 29–56 kā lietotnē; pārējie 1…N)
    "brahma-samhita": [1] + list(range(29, 57)),
    "yamunastaka": list(range(1, 10)),
    "purusha-sukta": list(range(1, 17)),
    "gurudeva-mangalacarana": list(range(1, 9)),
}
for lang in ("ru-iast", "en"):
    ed = bf.Edition(lang)
    flagged = [s["id"] for s in ed.book["sections"] if s.get("numbered")]
    check(lang, "section.numbered = Ямунаштака, Брахма-самхита, Пуруша-сукта, Мангалачарана Гурудева", sorted(flagged) == sorted(WANT), flagged)
    for si, sec in enumerate(ed.book["sections"]):
        if sec["id"] not in WANT:
            continue
        html = ed.section_html(si, sec)
        for epub in (False, True):
            h = ed.section_html(si, sec, epub=epub)
            nums = [int(x) for x in re.findall(r'<p class="vn">(\d+)', h)]
            check(lang, f"{sec['id']} ({'EPUB' if epub else 'print'}): numbers above the verses = {WANT[sec['id']][0]}…{WANT[sec['id']][-1]} (as in the app)", nums == WANT[sec["id"]], nums)
print(f"A264b: {sum(results)}/{len(results)} PASS", flush=True)
sys.exit(0 if results and all(results) else 1)
