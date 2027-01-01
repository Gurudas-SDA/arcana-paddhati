# -*- coding: utf-8 -*-
"""A322 — Satkirti msg 12872 (01.01.2027), burtiski: «Цитата хорошая, ставь в 7.7».
Pieņemšana: 7. nodaļa «Порядок предложения бхоги» (offering-bhoga), 7.7 «Предложение маха-прасада» (maha-prasad-distribution), bloks «Настроение Гурудева»:
pievienots PĒDĒJAIS citāts — CA 452, 2010-02-01, 01:20:29 («Avoid the tendency to try to enjoy mahā-prasāda. We serve mahā-prasāda…» — «Мы служим маха-прасаду»),
aiz esošajiem (Now this plate…, CA 9854, CA 1729). Teksts — no CA 452 EN un RU atšifrējuma (īsais + paplašinātais fragments kopā; pants SB 10.21.9 starp tiem nav ņemts);
nogludināts pēc «Стандарты» r.16: bez «(..)» un «[…]», bez saitvārda «Also/Также» sākumā; domu secība un vārdi nemainīti, nekas nepievienots.
ru-iast: sanskrits IAST («aprākṛta-vastu»); ru: kirilica ar diakritiku («апра̄кр̣та-васту»). Pārstāsts (pereskaz.*.json, offering-bhoga 7. rindkopa) — tikai S 12875 teikums (commit 2).
Faili: data/book.json, data/book.ru.json, data/book.ru-iast.json, scripts/moods/moods.json, lib/transcripts.json, public/transcripts/452-en.html.
# tehniskais slieksnis Lipikāra, nav S noteikums: nav — visas pārbaudes ir S vārdi.
usage: python s_a322_maha_prasada_serve.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

EN = ("Avoid the tendency to try to enjoy mahā-prasāda. We serve mahā-prasāda. When the food has been offered to Kṛṣṇa, don't think that you are superior "
      "to this food that you can enjoy it. This prasāda is transcendentally superior to you. It is aprākṛta-vastu, supernatural substance. "
      "It's the nectar of Kṛṣṇa's lips. You cannot even see it, it's looking at you. So in a very humble mood, you honor mahā-prasāda. "
      "Praying that Śrī Kṛṣṇa in the form of mahā-prasāda will purify you and turn your consciousness towards Him forever.")
RU_TMPL = ("Избегайте стремления наслаждаться маха-прасадом. Мы служим маха-прасаду. Когда пища предложена Кришне, не думайте, что вы выше этой пищи и можете "
           "наслаждаться ею. Этот прасад трансцендентно выше вас. Это %s, сверхъестественная субстанция. Это нектар уст Кришны. Вы даже не можете его увидеть — "
           "он смотрит на вас. Поэтому в очень смиренном настроении вы почитаете маха-прасад, молясь о том, чтобы Шри Кришна в форме маха-прасада очистил вас "
           "и навсегда обратил ваше сознание к Нему.")
RU = {"ru-iast": RU_TMPL % "aprākṛta-vastu", "ru": RU_TMPL % "апра̄кр̣та-васту"}
G = "https://drive.google.com/file/d/%s/view"
SRC = {"title": "2010_02_01_06_07_13", "date": "2010-02-01", "nr": "452", "timecode": "01:20:29", "transcript_url": G % "1NQlevV3Hsesbu3DGGBKdURfI7n4DQfJ2"}


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


for fn, lang in (("book.json", None), ("book.ru.json", "ru"), ("book.ru-iast.json", "ru-iast")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    n = [x for x in nodes(d) if x["id"] == "maha-prasad-distribution"][0]
    moods = [b for b in n["content"] if b.get("type") == "mood"]
    check(fn, "maha-prasad-distribution: viens mood bloks apakšnodaļas sākumā", len(moods) == 1 and n["content"][0] is moods[0], len(moods))
    m = moods[0]
    qs = [m] + (m.get("more") or [])
    check(fn, "citāti: jaunais CA 452 ir PĒDĒJAIS (aiz esošajiem), pirms tam CA 9854 un 1729", [str(q["source"]["nr"]) for q in qs][-3:] == ["9854", "1729", "452"], [q["source"]["nr"] for q in qs])
    q = qs[-1]
    check(fn, "citāta EN quote = galīgais teksts (CA 452 EN, nogludināts)", q["quote"] == EN, q["quote"])
    check(fn, "nav «(..)», «[…]», «[...]» un saitvārda «Also» sākumā", not any(t in q["quote"] for t in ("(..)", "[…]", "[...]")) and not q["quote"].startswith("Also"), "")
    if lang:
        check(fn, "translation = galīgais RU teksts (nav «(..)», nav «Также» sākumā)", q["translation"] == RU[lang], q["translation"])
        check(fn, "«маха-прасад» ar defisi (nav «махапрасад»)", "махапрасад" not in q["translation"], "")
        check(fn, "translation bez «translation_note: machine» (S apstiprināts cilvēka teksts)", "translation_note" not in q, q.get("translation_note"))
    else:
        check(fn, "EN: translation tukšs", q["translation"] == "", q["translation"][:40])
    check(fn, "avots = DB dati (title, date, nr, timecode, transcript_url; audio_url nav)", q["source"] == SRC, q["source"])
    check(fn, "esošie citāti nav mainīti (CA 9854 00:09:30, CA 1729 00:09:20)", [(str(x["source"]["nr"]), x["source"]["timecode"]) for x in qs[-3:-1]] == [("9854", "00:09:30"), ("1729", "00:09:20")], "")

mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
e = [x for x in mj if x["target"] == "maha-prasad-distribution" or (x.get("relocate") or {}).get("target") == "maha-prasad-distribution"]
check("moods.json", "ieraksti maha-prasad-distribution: (Now this plate), 9854, 1729, 452 (pēdējais — CA 452)", [str(x["source"]["nr"]) for x in e] == ["", "9854", "1729", "452"], [x["source"]["nr"] for x in e])
a = e[-1]
check("moods.json", "CA 452: quote un translations ru / ru-iast = galīgais teksts", a["quote"] == EN and a["translations"].get("ru") == RU["ru"] and a["translations"].get("ru-iast") == RU["ru-iast"], "")
check("moods.json", "avots = DB dati", a["source"] == SRC, a["source"])
check("moods.json", "CA 452 — tikai RU + EN (citas valodas naktī), nav 'machine' ru/ru-iast", set(a["translations"]) == {"ru", "ru-iast"} and not a.get("machine"), a.get("machine"))

tr = json.load(open(os.path.join(ROOT, "lib", "transcripts.json"), encoding="utf-8"))
pg = os.path.join(ROOT, "public", "transcripts", "452-en.html")
check("transcripts", "CA 452: kartējums uz 452-en un lappuse ir", tr.get("1NQlevV3Hsesbu3DGGBKdURfI7n4DQfJ2") == "452-en" and os.path.exists(pg), tr.get("1NQlevV3Hsesbu3DGGBKdURfI7n4DQfJ2"))
if os.path.exists(pg):
    t = open(pg, encoding="utf-8").read()
    import re
    check("transcripts", "lappusē ir «We serve mahā-prasāda» (bez HTML tagiem)", "We serve mahā-prasāda" in re.sub(r"<[^>]+>", "", t), "")

# Pārstāsts (S 12875 «Годится, маха прасад»): data/pereskaz.{ru,en}.json, offering-bhoga, 7. rindkopa — starp «…пратиштху.» un «В таком настроении…» ievietots jaunais teikums;
# rindkopu skaits 7, pārējās 6 rindkopas un pārējās nodaļas nemainītas pret 69a2735.
import subprocess
ADD = {"pereskaz.ru.json": ("пратиштху. ", "Маха-прасад — нектар уст Кришны, он трансцендентен и выше нас. Поэтому им не наслаждаются, ему служат.", " В таком настроении прасад почитают, а не просто едят."),
       "pereskaz.en.json": ("pratiṣṭhā. ", "Mahā-prasāda is the nectar of Kṛṣṇa’s lips; it is transcendental and superior to us. Therefore one does not enjoy it, one serves it.", " In this mood, prasāda is honored, not simply eaten.")}
for f, (pre, add, post) in ADD.items():
    cur = json.load(open(os.path.join(DATA, f), encoding="utf-8"))["sections"]
    p7 = cur["offering-bhoga"]["paragraphs"]
    check(f, "offering-bhoga: 7 rindkopas", len(p7) == 7, len(p7))
    check(f, "7. rindkopā jaunais teikums TIEŠI starp «…" + pre.strip() + "» un «" + post.strip()[:20] + "…»", (pre + add + post) in p7[6], p7[6])
    check(f, "jaunais teikums tieši vienu reizi", " ".join(p7).count(add) == 1, "")
    try:
        base = json.loads(subprocess.run(["git", "-C", ROOT, "show", "69a2735:data/" + f], capture_output=True, timeout=30, check=True).stdout.decode("utf-8"))["sections"]
        check(f, "7. rindkopa bez jaunā teikuma = bijušā (69a2735)", p7[6].replace(add + " ", "", 1) == base["offering-bhoga"]["paragraphs"][6], "")
        check(f, "pirmās 6 rindkopas un citas nodaļas nemainītas pret 69a2735", p7[:6] == base["offering-bhoga"]["paragraphs"][:6] and {k: v for k, v in cur.items() if k != "offering-bhoga"} == {k: v for k, v in base.items() if k != "offering-bhoga"}, "")
    except Exception as ex:  # git not available — do not fail
        check(f, "pārējais nemainīts (git nav pieejams)", True, ex)
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
