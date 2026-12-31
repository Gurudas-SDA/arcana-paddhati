"""A304 — Satkirti msg 12455 + 12469 («Хорошо, так и делаем… в книгу запускаем этот вариант»): 7. nodaļa «Предложение бхоги».
Ievadā paliek TIKAI 1. rindkopa («Бхога предлагается с мыслью…»); pārējās četras izņemtas no ievada un 7.9 «Пояснения» BEIGĀS (aiz vārdnīcas,
aiz «Третья панча-патра») — otrs bullet-list ar marker «dot» (•, pa kreisi), ar jaunajiem tekstiem (S apstiprināts paraugs: pēc vārdnīcas atstarpe, četri punkti ar «•»).
EN — tā pati jēga, trešā persona/neitrāli (ne pavēle). Vārdnīca paliek bez punktiem (marker none).
Pārbaude data/book.ru-iast.json, book.ru.json, book.json + izskata kods (lietotne, druka/EPUB: dot saraksts bez treknā «lead», atstarpe pēc vārdnīcas).
usage: python s_a304_explanations_rules.py [data mape]
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:400]}".rstrip(), flush=True)


RU = [
    "⟦Гаура-мула-мантру⟧ всегда произносят вместе с ⟦мула-мантрой⟧ ⟦Шри Шри Радха-Кришны⟧, даже если Господа Чайтаньи нет на алтаре.",
    "Если какого-либо предмета нет, пуджари медитирует на него, произносит его ⟦мантру⟧ и предлагает вместо него воду из ⟦панча-патры⟧, сливая её в ⟦висарджана-патру⟧.",
    "Все действия поклонения, включая ачаман, чтение гаятри и служение на алтаре, совершают на ⟦асане⟧ (коврике).",
    "Все действия поклонения совершают, звоня в колокольчик.",
]
EN = [
    "The ⟦gaura-mūla-mantra⟧ is always chanted together with the ⟦mūla-mantra⟧ of ⟦Śrī Śrī Rādhā-Kṛṣṇa⟧, even if Lord Caitanya is not on the altar.",
    "If any article is missing, the pūjārī meditates on it, speaks its ⟦mantra⟧ and offers water from the ⟦pañca-pātra⟧ in its place, pouring it into the ⟦visarjanīya-pātra⟧.",
    "All acts of worship, including ācamana, chanting gāyatrī and service on the altar, are performed on an ⟦āsana⟧ (mat).",
    "All acts of worship are performed while ringing the bell.",
]
FIRST = {"ru": "⟦Бхога⟧ предлагается с мыслью", "en": "Bhoga is offered with the thought"}
OLD = ("произносится всегда вместе", "следует медитировать", "следует совершать", "should be performed", "Perform all acts")
for fn, want, k in (("book.ru-iast.json", RU, "ru"), ("book.ru.json", RU, "ru"), ("book.json", EN, "en")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    sec = [s for s in d["sections"] if s["id"] == "offering-bhoga"][0]
    intro = [b["content"] for b in sec["content"] if b["type"] == "text"]
    check(fn, "1 ievadā tikai 1. rindkopa (bez izmaiņām)", len(intro) == 1 and intro[0].startswith(FIRST[k]), intro)
    ex = [u for u in sec["subsections"] if u["id"] == "explanations"][0]["content"]
    check(fn, "2 7.9: vārdnīca (marker none) + otrs bullet-list marker dot, nekas cits", [(b["type"], b.get("marker")) for b in ex] == [("bullet-list", "none"), ("bullet-list", "dot")], [(b["type"], b.get("marker")) for b in ex])
    last = ex[-1]["content"].split("\n") if len(ex) > 1 else []
    check(fn, "3 četri teksti burtiski (S 12455/12469) aiz «Третья/third panча-patra»", last == want, last)
    check(fn, "4 vārdnīca beidzas ar trešo panča-patru", ex[0]["content"].split("\n")[-1].startswith(("⟦Третья панча-патра⟧", "⟦The third pañca-pātra⟧")), ex[0]["content"][-80:])
    allt = json.dumps(sec, ensure_ascii=False)
    check(fn, "5 vecās formulējuma («следует…», «should be…», «Perform all…») nav", not any(o in allt for o in OLD), [o for o in OLD if o in allt])
# izskats
sc = open(os.path.join(ROOT, "components", "SectionContent.tsx"), encoding="utf-8").read()
bf = open(os.path.join(ROOT, "scripts", "formats", "build_formats.py"), encoding="utf-8").read()
check("kods", "6 lietotne: dot saraksts bez treknā «lead» un ar atstarpi virs (mt-8)", re.search(r'dot \? "mb-3 mt-8', sc) and 'bold={dot ? undefined : "lead"}' in sc, "")
check("kods", "7 druka/EPUB: dot saraksts bez «lead», atstarpe 7 mm pēc vārdnīcas", "ul.bl.none + ul.bl.dot { margin-top: 7mm; }" in bf and "inline(r, lead, True)" in bf and 'lead = "" if it.get("marker") == "dot" else "lead"' in bf, "")
print(f"{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
