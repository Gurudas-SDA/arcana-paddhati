"""A200 — Satkirti msg 9656 (24.12.2026), burtiski:
«давай убираем её [апарадха-шодхана]… убирай -s в mantras. И там, где это затрагивает, перепиши, как ты предложил»
(msg 9650 — tas pats uzdevums.)
Pārbaude visās 12 valodu datnēs (data/book*.json):
  a) nodaļā «Молитвы о прощении оскорблений» (id prayers-forgiveness) nav apakšsadaļas «Краткая молитва о прощении оскорблений»
     (id short-version-forgiveness; aparādha-śodhana + aṅga-hīnaṁ… + mahā-mantra); palikušas 6 mantras (verse);
  b) nodaļas apakšvirsraksts bez gala «-s» (aparādha-kṣamāpana-mantra; ru.json/uk — kirilicā, hu — «-mantra»);
  c) «Порядок арчаны» → «Подношение махапрасад»: saite «⟦…aparādha-kṣamāpana…⟧» (nevis «…śodhana…») — A207 (S 9851) to izņēma; A222 (S 10179): en/ru/ru-iast divas saites tikai lielajās ceremonijās (Маха-абхишека, Порядок Вьяса-пуджи; vietas pārbauda s_a222);
  d) nekur grāmatā nav «aparādha-śodhana» (nedz kirilicā «апарадха-шодхана»).
usage: python s_a200_aparadha_shodhana_removed.py
"""
import json
import os
import re
import sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
LANGS = ["", ".ru", ".ru-iast", ".uk", ".de", ".es", ".fr", ".hu", ".it", ".lt", ".lv", ".pt"]
SUBTITLE = {
    "": "aparādha-kṣamāpana-mantra",
    ".ru": "апара̄дха-кш̣ама̄пана-мантра",
    ".ru-iast": "aparādha-kṣamāpana-mantra",
    ".uk": "апарадга-кшамапана-мантра",
    ".hu": "aparādha-kṣamāpana-mantra",
}
LINK = {  # fragment that must stand inside the ⟦…⟧ run of the «Порядок арчаны» instruction
    "": "⟦aparādha-kṣamāpana mantras⟧",
    ".ru": "⟦мантры апарадха-кшамапана⟧",
    ".ru-iast": "⟦мантры апарадха-кшамапана⟧",
    ".uk": "⟦мантри апарадга-кшамапана⟧",
}
BAD = re.compile(r"aparādha-[śš]odhana|апарадх?а-шодх?ана|апарадга-шодгана|aṅga-hīnaṁ kriyā-hīnaṁ|short-version-forgiveness")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def find(n, key, val, out):
    if isinstance(n, dict):
        if n.get(key) == val:
            out.append(n)
        for v in n.values():
            find(v, key, val, out)
    elif isinstance(n, list):
        for v in n:
            find(v, key, val, out)
    return out


def instruction_links(n, out):
    if isinstance(n, dict):
        c = n.get("content")
        if n.get("type") == "instruction" and isinstance(c, str) and "⟦" in c and re.search(r"[śš]odhana|шодх?ана|шодгана|kṣamāpana|кшамапана", c):
            out.append(c)
        for v in n.values():
            instruction_links(v, out)
    elif isinstance(n, list):
        for v in n:
            instruction_links(v, out)
    return out


for suf in LANGS:
    fn = f"book{suf}.json"
    raw = open(os.path.join(DATA, fn), encoding="utf-8").read()
    d = json.loads(raw)
    ch = find(d, "id", "prayers-forgiveness", [])
    check(fn, "chapter prayers-forgiveness found once", len(ch) == 1, len(ch))
    ch = ch[0]
    check(fn, "a nav apakšsadaļas «Краткая молитва…» (subsections == [])", ch.get("subsections") == [], [s.get("id") for s in ch.get("subsections", [])])
    check(fn, "a palikušas 6 mantras (verse)", len([b for b in ch["content"] if b.get("type") == "verse"]) == 6, len([b for b in ch["content"] if b.get("type") == "verse"]))
    sub = ch.get("subtitle", "")
    if suf in SUBTITLE:
        check(fn, f"b apakšvirsraksts = «{SUBTITLE[suf]}»", sub == SUBTITLE[suf], repr(sub))
    else:
        check(fn, "b apakšvirsraksts = «aparādha-kṣamāpana-mantra» bez -s", sub == "aparādha-kṣamāpana-mantra", repr(sub))
    links = instruction_links(d, [])
    # A207 (S 9851): the instruction «Прочитайте ⟦мантры апарадха-кшамапана⟧…» at the end of «Подношение махапрасад» was removed —
    # the aparādha-kṣamāpana mantras are used only once, in the evening (S: «в конце пуджи… не надо»); so no such link remains (was: exactly one).
    # A222 (S 10179): «включи всё-таки после маха-абхишеки и сапта-панчака» — two links in the active languages, placement checked in s_a222.
    exp = 2 if suf in ("", ".ru", ".ru-iast") else 0
    check(fn, f"c (A207/A222) saites ⟦…aparādha-kṣamāpana…⟧ — {exp}", len(links) == exp, links)
    bad = sorted(set(m.group(0) for m in BAD.finditer(raw)))
    check(fn, "d nav «aparādha-śodhana», aṅga-hīnaṁ pants, id short-version-forgiveness", not bad, bad)
sys.exit(0 if all(res) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
