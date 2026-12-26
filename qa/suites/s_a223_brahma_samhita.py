"""A223 — Satkirti msg 10196/10197 (26.12.2026, balss), burtiski:
«…Брахма-самхиту, её нужно поставить в раздел арати после Ямуна-аштака перед Мангалачарана Гурудева. И там последние стихи
большие этой Брахма-самхиты две шлоки объединены, их раздели.» «…пятьдесят шестой стих… его надо разделить, потому что
визуально будет легче читать. И проверь по источникам, правда ли это один стих… Если подтверждается, тогда просто раздели.»
Pārbaude (vedabase.io/en/library/bs/5/56/ — viens pants, 8 rindas; 5.57 ir cits): numurs paliek 56, starp 4. un 5. rindu viena tukša rinda.
Dati: data/book.json (EN) un data/book.ru-iast.json (RU); book.ru.json — atcelts spogulis, tajā sadaļas nav.
  a) sadaļa «brahma-samhita» ir tieši pēc «yamunastaka» un tieši pirms «gurudeva-mangalacarana» — gan parts → arati, gan sections;
  b) 29 panti: «Текст/Text» virsraksti 1, 29–56; pirmais bloks «Пятая глава, тексты 1, 29–56» / «Fifth chapter, texts 1, 29–56»;
  c) 56. pantam sanskrit — tieši viena tukša rinda pēc 4. rindas (8 rindas kopā), nav «57»;
  d) katram pantam wbw un translation nav tukši; 29–55 refrēns «govindam … bhajāmi» wbw beigās;
  e) nav kirilicas sanskrita ar diakritiku (ru-iast), nav PDF drukas kļūdas (‘ apostrofs).
usage: python s_a223_brahma_samhita.py            (DATA_DIR env = cita data mape, sarkanajam skrējienam uz a221-skupym)
"""
import json
import os
import re
import sys

DATA = os.environ.get("DATA_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
CID = "brahma-samhita"
NUMS = [1] + list(range(29, 57))
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


bad = re.compile("[а-яА-ЯёЁ][̣̄̃̇́]")
for fn, title, intro, lab in (("book.ru-iast.json", "Брахма-самхита", "Пятая глава, тексты 1, 29–56", "Текст"),
                              ("book.json", "Brahma-saṁhitā", "Fifth chapter, texts 1, 29–56", "Text")):
    b = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    secs = {s["id"]: s for s in b["sections"]}
    ids = [s["id"] for s in b["sections"]]
    part = next(p for p in b["parts"] if p["id"] == "arati")["sections"]
    check(fn, "a parts→arati: yamunastaka, brahma-samhita, gurudeva-mangalacarana tieši pēc kārtas",
          CID in part and part[part.index(CID) - 1] == "yamunastaka" and part[part.index(CID) + 1] == "gurudeva-mangalacarana", part)
    check(fn, "a sections: tieši pēc yamunastaka un tieši pirms gurudeva-mangalacarana",
          CID in ids and ids[ids.index(CID) - 1] == "yamunastaka" and ids[ids.index(CID) + 1] == "gurudeva-mangalacarana")
    c = secs.get(CID)
    if not c:
        continue
    check(fn, f"b title «{title}»", c["title"] == title, c["title"])
    cont = c.get("content") or []
    check(fn, f"b first block text «{intro}»", cont and cont[0]["type"] == "text" and cont[0]["content"] == intro, cont[:1])
    subs = [x["content"] for x in cont if x["type"] == "subtitle"]
    check(fn, "b subtitles «%s N» for 1, 29–56" % lab, subs == [f"{lab} {n}" for n in NUMS], subs)
    vs = [x for x in cont if x["type"] == "verse"]
    check(fn, "b 29 verses", len(vs) == 29, len(vs))
    if len(vs) != 29:
        continue
    # each subtitle directly before its verse
    pairs = [(cont[i]["content"], cont[i + 1]["type"]) for i in range(len(cont) - 1) if cont[i]["type"] == "subtitle"]
    check(fn, "b every «Текст N» is directly followed by its verse", all(t == "verse" for _, t in pairs) and len(pairs) == 29)
    check(fn, "b chapter not auto-numbered (numbers are the source ones)", not c.get("numbered"))
    for n, v in zip(NUMS, vs):
        check(fn, f"d verse {n}: wbw and translation not empty", len((v.get("wbw") or "").strip()) > 5 and len((v.get("translation") or "").strip()) > 20)
        check(fn, f"d verse {n}: wbw «слово — значение»" + (", bez iekavām un «или» (Стандарты 82)" if fn.endswith("iast.json") else " (BBT burtiski)"),
              " — " in v["wbw"] and (not re.search(r"\(|\bили\b", v["wbw"]) or not fn.endswith("iast.json")))
        if 29 <= n <= 55:
            check(fn, f"d verse {n}: refrain «govindam … bhajāmi» at the end of the wbw",
                  re.search(r"govindam — [^;]+; ādi-puruṣa[ṁm] — [^;]+; tam — [^;]+; aha[ṁm] — [^;]+; bhajāmi — [^;]+$", v["wbw"]) is not None, v["wbw"][-120:])
            check(fn, f"d verse {n}: sanskrit ends «govindam ādi-puruṣaṁ tam ahaṁ bhajāmi», 4 lines", v["sanskrit"].endswith("govindam ādi-puruṣaṁ tam ahaṁ bhajāmi") and v["sanskrit"].count("\n") == 3, v["sanskrit"])
        check(fn, f"e verse {n}: no ‘ ’ PDF apostrophe/line-final garbage, no Cyrillic+diacritics", "‘" not in v["sanskrit"] and not bad.search(v["sanskrit"] + v["wbw"]))
    v56 = vs[-1]
    lines = v56["sanskrit"].split("\n")
    check(fn, "c 56: 9 lines = 8 + one empty line after the 4th", len(lines) == 9 and lines[4] == "" and all(lines[i] for i in (0, 1, 2, 3, 5, 6, 7, 8)), lines)
    check(fn, "c 56: 4th line ends «…vaṁśī priya-sakhi»? (5th printed line starts «sa yatra»)", len(lines) == 9 and lines[0].startswith("śriyaḥ kāntāḥ") and lines[5].startswith("sa yatra"))
    check(fn, "c 56 is the last verse, no «57»", subs[-1] == f"{lab} 56" and f"{lab} 57" not in subs and "57" not in "".join(subs))
    check(fn, "c 56 translation and wbw cover the whole verse (wbw ends «katipaye»)", re.search(r"katipaye — [^;]+$", v56["wbw"]) is not None, v56["wbw"][-80:])
    if fn.endswith("iast.json"):   # A223 round 2 (coordinator, 26.12.2026): RU text corrections
        alltxt = " ".join(v["translation"] + " " + v["wbw"] for v in vs)
        check(fn, "r2.1 5.1 translation = ЧЧ Ади 2.107 burtiski", vs[0]["translation"].startswith("Кришна, Говинда, — верховный властелин. Его тело духовно"), vs[0]["translation"][:60])
        check(fn, "r2.2 5.30: «Купидон» → «бог(ов) любви»", "Купидон" not in alltxt and "богов любви" in vs[2]["translation"] and "бога любви" in vs[2]["wbw"])
        t38 = vs[10]
        check(fn, "r2.4 5.38 = text from «Виграха-таттва» (no «(«Брахма-самхита» 5.38)»; wbw «изначальная форма», refrain as 29–55)",
              "Брахма-самхита" not in t38["translation"] and t38["translation"].endswith("бальзамом любви.") and "бальзамом" in t38["wbw"] and t38["wbw"].endswith("govindam — Говинду; ādi-puruṣam — изначальную личность; tam — Его; aham — я; bhajāmi — поклоняюсь"), t38["wbw"][-120:])
        check(fn, "r2.5 no «субстанци/субъективн», no capitalised relative «Котор»/«Чей»", not re.search(r"субстанци|субъективн|Котор|\bЧе[йь]", alltxt), re.findall(r"субстанци\w*|субъективн\w*|Котор\w*", alltxt))
        check(fn, "r2.5 «форма/формы» not for Govinda's body in 5.31–5.33, 5.37", not re.search(r"форм", " ".join(v["translation"] + v["wbw"] for v in vs[3:6])) and "в Своей форме" not in vs[9]["wbw"])
        w29 = vs[1]["wbw"]
        check(fn, "r2.3 5.29 wbw: «множество», «коров сурабхи», «пасущего»", "prakara — множество" in w29 and "surabhīḥ — коров сурабхи" in w29 and "abhipālayantam — пасущего" in w29, w29[:200])
        w31 = vs[3]["wbw"]
        check(fn, "r2.3 5.31 wbw accusative: «всегда наслаждающегося», «Шьямасундару», «украшенного драгоценностями»", all(x in w31 for x in ("всегда наслаждающегося", "Шьямасундару", "украшенного драгоценностями", "согнутого", "грациозного", "проявленного")), w31)
        w33 = vs[5]["wbw"]
        check(fn, "r2.3 5.33 wbw accusative: «цветущего юностью»", "nava-yauvanam — цветущего юностью" in w33, w33)
print(f"A223: {sum(results)}/{len(results)} PASS", flush=True)
sys.exit(0 if all(results) else 1)
