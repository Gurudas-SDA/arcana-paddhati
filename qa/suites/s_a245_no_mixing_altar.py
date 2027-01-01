#!/usr/bin/env python3
"""A245 Satkirti msg 10944 (28.12.2026), burtiski: «С тарелки вы можете переложить приготовленные блюда обратно в кастрюли — всё становится
махапрасадом. Вот это „и смешать их с тем, что [не] находится на алтаре“ не надо писать. Потому что это такие моменты, их нельзя на публику
говорить».

Nod. 7.7, Gurudeva citāts (daršans 25.11.2025, 08:08): nevienā valodā — ne EN oriģinālā, ne tulkojumā (data/book*.json, scripts/moods/moods.json,
meklēšanas indekss public/search-index.*.json, ja eksistē; tas ir .gitignore un tiek ģenerēts būvē no data/) nav domas «sajaukt ar to, kas
nebija uz altāra». RU teikums — tieši tas, ko S nosauca; pārējais citāts nemainās."""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RU = "С тарелки вы можете переложить приготовленные блюда обратно в кастрюли — всё становится маха-прасадом."
EN = "put the preparations back into the pots — everything becomes mahā-prasāda."
# vecais teikuma fragments katrā valodā (nedrīkst palikt) un jaunais (jābūt)
OLD = {
    "ru": r"смешать их с тем", "ru-iast": r"смешать их с тем",
    "en": r"mix with what was not on the altar", "lv": r"sajaukt ar to, kas nebija uz altāra",
    "de": r"mit dem vermischen, was nicht auf dem Altar war", "fr": r"mélanger avec ce qui n’était pas sur l’autel",
    "es": r"mezclarlas con lo que no estaba en el altar", "it": r"mescolarle con ciò che non era sull’altare",
    "uk": r"змішати з тим, що не було на вівтарі", "hu": r"összekeverheted azzal, ami nem volt az oltáron",
    "pt": r"misturá-los com o que não estava no altar", "lt": r"sumaišyti su tuo, ko nebuvo ant altoriaus",
}
NEW = {
    "lv": "salikt sagatavotos ēdienus atpakaļ katlos — viss kļūst par mahāprasādu.",
    "de": "die Zubereitungen zurück in die Töpfe geben; alles wird zu mahā-prasāda.",
    "fr": "remettre les préparations dans les marmites : tout devient mahā-prasāda.",
    "es": "volver a poner las preparaciones en las ollas; todo se vuelve mahā-prasāda.",
    "it": "rimettere le preparazioni nelle pentole; ogni cosa diventa mahā-prasāda.",
    "uk": "покласти страви назад у каструлі — усе стає маха-прасадом.",
    "hu": "visszateheted az ételeket az edényekbe, és minden mahā-prasādává válik.",
    "pt": "colocar os preparos de volta nas panelas; tudo se torna mahā-prasāda.",
    "lt": "sudėti patiekalus atgal į puodus – viskas tampa mahā-prasādu.",
}
NEW["hu"] = "az ételeket visszateheted az edényekbe, és minden mahā-prasādává válik."
ALL_OLD = re.compile("|".join(OLD.values()))
results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {'' if ok else info}")


def lang_of(p):
    n = p.name
    return "en" if n == "book.json" else n[5:-5]


files = sorted((REPO / "data").glob("book*.json")) + [REPO / "scripts/moods/moods.json"] + sorted((REPO / "public").glob("search-index.*.json"))
for f in files:
    t = f.read_text(encoding="utf-8")
    hits = ALL_OLD.findall(t)
    check(f"a {f.relative_to(REPO)}: nav «sajaukt ar to, kas nebija uz altāra» ({len(hits)})", not hits, hits[:3])

for f in sorted((REPO / "data").glob("book*.json")):
    lang = lang_of(f)
    t = f.read_text(encoding="utf-8")
    if lang in ("ru", "ru-iast"):
        check(f"b {lang}: RU teikums tieši kā S nosauca", RU in t, "")
    else:
        check(f"b {lang}: EN oriģināla teikums bez maisīšanas", EN in t, "")
    if lang in NEW:
        check(f"b {lang}: tulkojuma teikums bez maisīšanas", NEW[lang] in t, "")
    # pārējais citāta teksts nemainīts
    if lang in ("ru", "ru-iast"):
        check(f"c {lang}: «Вымойте тарелку Кришны, уберите ее, а затем можете раздать всем вайшнавам.» paliek", "Вымойте тарелку Кришны, уберите ее, а затем можете раздать всем вайшнавам." in t, "")
print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
