#!/usr/bin/env python3
"""А294, S msg 12230, 12253, 12298, 12299, 12313 (31.12.2026; 12313 «Провожать, не сопровождать»: 7.6, 7.7): 7. nodaļa «Предложение бхоги» (offering-bhoga) — Satkirti apstiprinātie teksta labojumi (ru un ru-iast; en tikai 4, 6, 8).
Katrs jaunais teikums ir abos RU failos tieši vienu reizi savā vietā, vecie teikumi 7. nodaļā nav nekur, 7.7 «Произнесите соответствующую мантру…» nemainīts,
retell prefiksi (data/pereskaz.ru.json drop_prefixes) atrodas (katrs tieši vienā blokā) — citādi `--quotes retell` krīt ar assert.
# tehniskais slieksnis Lipikāra, nav S noteikums: p.7 nemainīšanas atbalsts = sha1 no 7.7 apakšnodaļas bez 6./8. bloka.
usage: python s_a294_bhoga_text_fixes.py   (DATA_DIR env = cita data mape)"""
import hashlib
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def load(f):
    d = json.load(open(os.path.join(DATA, f), encoding="utf-8"))
    return [x for x in d["sections"] if x["id"] == "offering-bhoga"][0]


def sub(sec, sid):
    return [u for u in sec["subsections"] if u["id"] == sid][0]


def texts(o, skip_quotes=True):
    """visas teksta virknes (bez Gurudeva citātiem «quote»/«translation» mood blokos)."""
    out = []
    if isinstance(o, str):
        out.append(o)
    elif isinstance(o, dict):
        for k, v in o.items():
            if skip_quotes and o.get("type") == "mood" and k in ("more", "quote", "translation", "source"):
                continue
            out += texts(v, skip_quotes)
    elif isinstance(o, list):
        for v in o:
            out += texts(v, skip_quotes)
    return out


def count(sec, s):
    return sum(t.count(s) for t in texts(sec))


NEW = dict(  # (apakšnodaļa, bloks) -> jaunais teksts (S msg 12230, 12253, 12298, 12299, 12313)
    intro1="Если какого-либо предмета нет, следует медитировать на него и, произнося его ⟦мантру⟧, предложить вместо него воду из ⟦панча-патры⟧, слив её в ⟦висарджана-патру⟧.",
    intro2="Все действия поклонения следует совершать, звоня в колокольчик.",
    s74="Предложите ⟦пушпанджали⟧ лотосным стопам ⟦Гурудева⟧:",
    s75="Выйдите из комнаты Божеств и закройте за собой дверь. Сядьте на ⟦асану⟧ и повторите десять раз ⟦кама-гаятри⟧, затем десять раз ⟦гаура-гаятри⟧. "
        "Если время предложения совпало со временем повторения ваших ⟦мантр⟧, можно повторить все свои ⟦мантры⟧ (⟦дикша-гаятри⟧). "
        "Закончив повторять ⟦мантры⟧, совершите поклон.",
    # A319, S 12852/12853 (01.01.2027): «Не укажите… Указывая путь»; «Там же где Гурудев та же самая история: не укажите, а указывая путь»
    s76="Медитируйте на то, как ⟦Гурудев⟧ провожает Божества на алтарь, указывая путь жестом руки, и произнесите:",
    s77="Медитируйте на то, как вы провожаете ⟦Гурудева⟧ на его место на алтаре, указывая путь жестом руки, и произнесите:",
    s78="Окропите водой из ⟦панча-патры⟧ место, где было предложение, и протрите его.",
    s79="(Ганга, Ямуна, Годавари, Сарасвати и другие). Таких сосудов три.",
)
OLD = [
    "медитируйте на него", "предложите вместо него воду",
    "Все действия поклонения совершайте", "⟦пушпанджали⟧ к лотосным стопам", "закройте за собой дверь, сядьте",
    "Закончив читать", "вернуться на", "жестом руки направление", "Окропите водой из ⟦панча-патры⟧ и протрите место", "и другие). Их три.",
    "⟦Гурудев⟧ сопровождает Божества", "вы сопровождаете ⟦Гурудева⟧",  # S msg 12313 «Провожать, не сопровождать»
]
RETELL_PRE = ["⟦Бхога⟧ предлагается с мыслью"]   # A304 (S msg 12455/12469): pārējās 4 ievada rindkopas pārceltas uz 7.9
SHA77 = {"book.ru.json": "d6bc0192a797", "book.ru-iast.json": "b27936bdd52d", "book.json": "5a7cd613fa4b"}   # A322 (S 12872) 01.01.2027: +CA 452 citāts 7.7 «Настроение» blokā (tikai tas; pirms — 1ed89cc7fba7 / cd9c4b5cc870 / bb4fc0086087)   # 7.7 bez 6. bloka (Попросите Гурудева…)   # A294c 01.01.2027: jauns sha pēc «маха-прасад» rakstības un «раздать всем вайшнавам» (tikai šīs divas izmaiņas) (+ «давая маха-прасад», msg 12738) (+ A320, S 12857: «после служения маха-прасаду», en «after his service to»)

for f in ("book.ru.json", "book.ru-iast.json"):
    sec = load(f)
    w = f
    # A304: intro1/intro2 pārrakstīti un pārcelti uz 7.9 (s_a304) — vecie teksti nav
    check(w, "ievads: vecie intro1/intro2 teksti nav (A304)", all(count(sec, NEW[k]) == 0 for k in ("intro1", "intro2")), [count(sec, NEW[k]) for k in ("intro1", "intro2")])
    ids = [(k, sid, i) for k, sid, i in (("s74", "guru-ceremony", 1), ("s75", "bhoga-procedure", 18), ("s76", "after-lords-meal", 6),  # A305c (S msg 12499): s75 bloks pārvietots par 1 (attēls aiz instrukcijas); A328 (S msg 13022): vēl par 1 (attēls «раковина» aiz tulkojuma)
                                         ("s77", "maha-prasad-distribution", 5), ("s78", "concluding-duties", 1))]
    for k, sid, i in ids:
        b = sub(sec, sid)["content"][i]
        check(w, f"{k}: bloks {sid}[{i}] = jaunais teksts", b.get("content") == NEW[k], b.get("content"))
        check(w, f"{k}: jaunais teksts nodaļā tieši vienu reizi", count(sec, NEW[k]) == 1, count(sec, NEW[k]))
    expl = sub(sec, "explanations")["content"][0]["content"]
    check(w, "7.9: «…и другие). Таких сосудов три.» tieši vienu reizi", expl.count(NEW["s79"]) == 1 and count(sec, "Их три") == 0,
          (expl.count(NEW["s79"]), count(sec, "Их три")))
    left = [o for o in OLD if o in "\n".join(texts(sec)) + "\n"]
    check(w, "vecie teikumi 7. nodaļā (ārpus Gurudeva citātiem) nav nekur", not left, left)
    u = json.loads(json.dumps(sub(sec, "maha-prasad-distribution")))
    del u["content"][5]
    sha = hashlib.sha1(json.dumps(u, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
    check(w, "7.7: «Произнесите соответствующую мантру…» un pārējais nemainīts", sha == SHA77[f] and "Произнесите соответствующую" in json.dumps(u, ensure_ascii=False), sha)
    for pre in RETELL_PRE:
        hit = [b for b in sec["content"] if str(b.get("content", "")).startswith(pre)]
        check(w, f"retell prefikss atrasts tieši vienā blokā: {pre[:40]}", len(hit) == 1, len(hit))

# pārstāsta prefiksi failā = tie, ko meklē grāmata
rd = json.load(open(os.path.join(DATA, "pereskaz.ru.json"), encoding="utf-8"))
check("pereskaz.ru.json", "drop_prefixes = 1 (A304)", rd["sections"]["offering-bhoga"]["drop_prefixes"] == RETELL_PRE, rd["sections"]["offering-bhoga"]["drop_prefixes"])

# en: tikai 4, 6, 8
sec = load("book.json")
en = {
    "s75": "Leave the Deity room, close the door behind you, sit on the ⟦āsana⟧ and repeat the ⟦kāma-gāyatrī⟧ ten times, then the ⟦gaura-gāyatrī⟧ ten times. "
           "If the time of the offering coincides with the time of your japa, you may repeat all your ⟦mantras⟧ (⟦dīkṣā-gāyatrī⟧). When you finish the ⟦mantras⟧, offer obeisances.",
    "s76": "Meditate on ⟦Gurudeva⟧ escorting the Deities to the altar, showing the way with a gesture of the hand, and say:",
    "s77": "Meditate on escorting ⟦Gurudeva⟧ to his place on the altar, showing the way with a gesture of the hand, and say:",
}
for k, sid, i in (("s75", "bhoga-procedure", 18), ("s76", "after-lords-meal", 6), ("s77", "maha-prasad-distribution", 5)):
    b = sub(sec, sid)["content"][i]
    check("book.json", f"en {k}: jaunais teksts un tieši vienu reizi", b.get("content") == en[k] and count(sec, en[k]) == 1, b.get("content"))
u = json.loads(json.dumps(sub(sec, "maha-prasad-distribution")))
del u["content"][5]
check("book.json", "en 7.7 pārējais nemainīts", hashlib.sha1(json.dumps(u, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12] == SHA77["book.json"])

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
