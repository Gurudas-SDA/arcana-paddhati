"""A266 — Satkirti msg 11470 (balss, 29.12.2026), burtiski: «5.17 „Подношение махапрасада“, „Настроение Гурудева“. Первую цитату нужно убрать полностью.
Оставить только вторую, где „Уччхишта означает остатки“. Очень хорошая цитата».
Pieņemšana: sadaļā «offering-maha-prasada» («Подношение махапрасада») «mood» blokā pirmais citāts (CA 49, 00:37:56, «Out of all the types of suffering…») izņemts pilnībā — ar avotu
un pantu (verse, CC Madhya 8.248); citāts CA 6028 (01:40:00, «Ucchiṣṭa means remnant…») ir bloka vienīgais galvenais citāts (quote/translation/source augšējā līmenī; «more» nav).
RU translation: «шри-рупа-манджари-караарчита-пада-падма» → ru-iast: IAST «śrī-rūpa-mañjarī-karārcita-pāda-padma» (kā EN quote); ru: sanskrits kā šajā failā pieņemts (kirilicā, nemainīts).
Pārējais citāta teksts burtiski nemainīts. Faili: data/book.json, data/book.ru.json, data/book.ru-iast.json un scripts/moods/moods.json (ģenerators).
# tehniskais slieksnis Lipikāra, nav S noteikums: nav — visas pārbaudes ir S vārdi.
usage: python s_a266_maha_prasada_mood.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

EN = ("Ucchiṣṭa means remnant. If Gurudeva is eating, then what is left on his plate, this is ucchiṣṭa, and the disciple wants to take the ucchiṣṭa, the remnant of Gurudeva. "
      "But the actual desire of taking the ucchiṣṭa is: \"Oh, Gurudeva, when will you give me your ucchiṣṭa-sevā, the remnant of your service to Rādhikā?\" "
      "So, this prayer, śrī-rūpa-mañjarī-karārcita-pāda-padma, is very sweet, because Raghunātha dāsa Gosvāmī is praying for the ucchiṣṭa-sevā of his śikṣā-guru, Rūpa Gosvāmī. "
      "It is extraordinarily beautiful and sweet because it is the extremity of ānugatyamayī-sevā, being in ānugatya. "
      "Not only to serve under the guidance, but actually to take up the remnant of the very service. So, this is the picture of rūpānuga-bhajana.")
RU_PRE = ("Уччхишта означает остатки. Если Гурудев ест, то то, что остаётся на его тарелке, — это уччхишта, и ученик хочет принять уччхишту — остатки Гурудева. "
          "Но истинное желание принять уччхишту таково: «О Гурудев, когда же ты дашь мне свою уччхишта-севу — остаток твоего служения Радхике?» Поэтому эта молитва, ")
RU_POST = (", очень сладостна, потому что Рагхунатха дас Госвами молится о уччхишта-севе своего шикша-гуру, Рупы Госвами. "
           "Это необычайно прекрасно и сладостно, потому что это высшее проявление анугатйамайи-севы, пребывания в анугатье. "
           "Не просто служить под руководством, но действительно принять остаток самого служения. Такова картина рупануга-бхаджаны.")
RU_OLD = "шри-рупа-манджари-караарчита-пада-падма"      # kā šajā failā pieņemts (kirilicā) — ru
RU_IAST = "śrī-rūpa-mañjarī-karārcita-pāda-padma"       # S 11470: IAST kā EN quote — ru-iast
WANT = {"book.json": None, "book.ru.json": RU_PRE + RU_OLD + RU_POST, "book.ru-iast.json": RU_PRE + RU_IAST + RU_POST}


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


GONE = ("Out of all the types of suffering", "Separation from the Vaiṣṇava", "duḥkha-madhye", "8.248", "Gauranga Bolite Habe", "Разлука с вайшнавом", "Рамананда Рай ответил")

for fn, ru in WANT.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    n = [x for x in nodes(d) if x["id"] == "offering-maha-prasada"][0]
    moods = [b for b in n["content"] if b.get("type") == "mood"]
    check(fn, "offering-maha-prasada: viens mood bloks, pirmais", len(moods) == 1 and n["content"][0] is moods[0], len(moods))
    m = moods[0]
    check(fn, "galvenais citāts = CA 6028 «Ucchiṣṭa means remnant…» (quote burtiski)", m["quote"] == EN, m["quote"][:80])
    check(fn, "avots CA 6028 01:40:00 augšējā līmenī", str(m["source"]["nr"]) == "6028" and m["source"]["timecode"] == "01:40:00", m["source"])
    check(fn, "nav «more» (bloks ar vienu citātu)", "more" not in m, m.get("more"))
    check(fn, "nav lauka verse (CC Madhya 8.248)", "verse" not in m, m.get("verse"))
    check(fn, "nav pirmā citāta (CA 49, 00:37:56) ne tekstā, ne avotā, ne pantā", not any(g in json.dumps(m, ensure_ascii=False) for g in GONE) and str(m["source"]["nr"]) != "49", "")
    if ru is None:
        check(fn, "EN: translation tukšs", m["translation"] == "", m["translation"][:60])
    else:
        check(fn, "translation = galīgais teksts (pārējais burtiski nemainīts)", m["translation"] == ru, m["translation"])
    if fn == "book.ru-iast.json":
        check(fn, "translation: IAST «śrī-rūpa-mañjarī-karārcita-pāda-padma», nav kirilicas «шри-рупа-манджари…»", RU_IAST in m["translation"] and "шри-рупа-манджари" not in m["translation"], "")
    if fn == "book.ru.json":
        check(fn, "translation: sanskrits kā šajā failā pieņemts (kirilicā, nemainīts)", RU_OLD in m["translation"], "")
    others = [b["type"] for b in n["content"] if b.get("type") != "mood"]
    check(fn, "sadaļas pārējie bloki nemainīti (instruction, verse)", others == ["instruction", "verse"], others)

mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
e = [x for x in mj if x["target"] == "offering-maha-prasada"]
check("moods.json", "viens ieraksts offering-maha-prasada", len(e) == 1, len(e))
e = e[0]
check("moods.json", "quote = CA 6028", e["quote"] == EN and str(e["source"]["nr"]) == "6028", e["quote"][:60])
check("moods.json", "translations ru / ru-iast = galīgais teksts", e["translations"]["ru"] == WANT["book.ru.json"] and e["translations"]["ru-iast"] == WANT["book.ru-iast.json"], "")
check("moods.json", "nav verse un nav more (pārbūve neatgriež veco)", "verse" not in e and not e.get("more"), "")
check("moods.json", "nav CA 49 / 8.248 / duḥkha-madhye nekur ieraksta", not any(g in json.dumps(e, ensure_ascii=False) for g in GONE), "")
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
