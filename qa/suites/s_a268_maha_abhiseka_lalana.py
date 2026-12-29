"""A268 — Satkirti msg 11482/11485 (29.12.2026), burtiski: «Кришну балуют, Ему нравится, что Его балуют — где-то у нас в книге есть?» → «Да, поставь».
Pieņemšana: 9. nodaļa «Маха-абхишека» (id maha-abhiseka), nodaļas sākuma «Настроение Гурудева» bloks: līdz šim 3 citāti (CA 339, 10079, 3490) — pievienots ČETURTAIS, PĒDĒJAIS (more beigās):
CA 10200 «Appearance Day of Sri Madhavendra Puri», 2026-05-01, «So this is the nature of Krishna… lālanecchā… It bestows the incomparable bliss.» — VESELS fragments (arī «especially the gopīs of Vṛndāvana…
they completely spoil Him»); RU — no DB RU atšifrējuma (CA 10200 RU .docx, rindkopa [00:33:03]); izlīdzināts pēc «Стандарты» r.16: izņemts atkārtojums «And Krishna has this lālanecchā» / «И Кришна имеет эту лаланеччху»,
EN rakstība kā grāmatā (Kṛṣṇa, Vṛndāvana, gopīs), «Его/Он» par Kṛṣṇa ar lielo burtu. Pārējie trīs citāti nemainīti. Skaitītājs «· 4» (1 + len(more)).
Avots: title, date, nr, timecode (EN atšifrējuma bloka sākums 01:38:07 — tas, uz ko norāda saite; RU atšifrējumā tas pats gabals ir [00:33:03]), transcript_url (script_en_url), audio_url (dwnld_url) — no DB.
Transkripta lappuse public/transcripts/10200-en.html + lib/transcripts.json kartējums (kā A205/A211).
Faili: data/book.json, data/book.ru.json, data/book.ru-iast.json, scripts/moods/moods.json.
# tehniskais slieksnis Lipikāra, nav S noteikums: nav — visas pārbaudes ir S vārdi.
usage: python s_a268_maha_abhiseka_lalana.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

EN = ("So this is the nature of Kṛṣṇa. Kṛṣṇa has one quality, it is called lālanecchā. Lālanecchā means the desire to be pampered. Lālana means pamper. "
      "This is the nature of Kṛṣṇa in Vṛndāvana, this lālana, He just wants to be pampered by all of His devotees. "
      "And that's really His mercy because the more the devotees bathe Him, decorate Him, massage Him, smear Him with sandalwood paste, spoil Him, give Him so many preparations and please Him in every way, "
      "especially the gopīs of Vṛndāvana serve Kṛṣṇa in every way, they completely pamper Him, they completely spoil Him, "
      "but the degree to which one fulfills the lālanecchā, the desire to be pampered that Kṛṣṇa has, then to that degree the devotee drowns in the ocean of nectar. It bestows the incomparable bliss.")
RU = ("Такова природа Кришны. Кришна обладает одним качеством, оно называется лаланеччха. Лаланеччха означает желание, чтобы Его баловали. Лалана означает баловать. "
      "Такова природа Кришны во Вриндаване, это лалана, Он просто хочет, чтобы Его баловали все Его преданные. "
      "И это действительно Его милость, потому что чем больше преданные омывают Его, украшают Его, массируют Его, умащают Его сандаловой пастой, балуют Его, дают Ему так много блюд и радуют Его всеми способами, "
      "особенно гопи Вриндавана служат Кришне всеми способами, они полностью балуют Его, они полностью портят Его, "
      "но в той степени, в которой кто-то исполняет лаланеччху, желание быть избалованным, которое есть у Кришны, в той степени преданный тонет в океане нектара. Это дарует несравненное блаженство.")
G = "https://drive.google.com/file/d/%s/view"
SRC = {"title": "Appearance Day of Sri Madhavendra Puri - 2026-05-01 - Sri Prem Prayojan", "date": "2026-05-01", "nr": "10200", "timecode": "01:38:07",
       "transcript_url": G % "1p3I-W1NIFHMkWQfHHexzxmuYVJFcMjkl", "audio_url": G % "1BjQRLBbrHUfCVWcad6mFMInJmIuiIHtA"}
ORDER = ["339", "10079", "3490", "10200"]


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
    n = [x for x in nodes(d) if x["id"] == "maha-abhiseka"][0]
    moods = [b for b in n["content"] if b.get("type") == "mood"]
    check(fn, "maha-abhiseka: viens mood bloks nodaļas sākumā", len(moods) == 1 and n["content"][0] is moods[0], len(moods))
    m = moods[0]
    qs = [m] + (m.get("more") or [])
    check(fn, "4 citāti (skaitītājs «· 4» = 1 + len(more))", len(qs) == 4, len(qs))
    check(fn, "secība CA 339, 10079, 3490, 10200 (jaunais — pēdējais)", [q["source"]["nr"] for q in qs] == ORDER, [q["source"]["nr"] for q in qs])
    q = qs[-1]
    check(fn, "ceturtā citāta EN quote = galīgais teksts", q["quote"] == EN, q["quote"])
    check(fn, "nav atkārtojuma «And Krishna has this lālanecchā» / «Krishna has this lālanecchā»", "has this lālanecchā" not in q["quote"], "")
    if lang:
        check(fn, "RU translation = galīgais teksts", q["translation"] == RU, q["translation"])
        check(fn, "nav atkārtojuma «И Кришна имеет эту лаланеччху»", "имеет эту лаланеччху" not in q["translation"], "")
        check(fn, "«Его» ar lielo burtu par Kṛṣṇa («чтобы Его баловали»), nav «чтобы его»", "чтобы его " not in q["translation"], "")
    else:
        check(fn, "EN: translation tukšs", q["translation"] == "", q["translation"][:40])
    check(fn, "avots = DB dati (title, date, nr, timecode, transcript_url, audio_url)", q["source"] == SRC, q["source"])
    check(fn, "pirmie trīs citāti nav mainīti (CA 339 00:45:02, 10079 01:56:25, 3490 01:02:11)", [(x["source"]["nr"], x["source"]["timecode"]) for x in qs[:3]] == [("339", "00:45:02"), ("10079", "01:56:25"), ("3490", "01:02:11")], "")

mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
e = [x for x in mj if x["target"] == "maha-abhiseka"]
check("moods.json", "viens ieraksts maha-abhiseka ar 4 citātiem (galvenais + 3 more)", len(e) == 1 and len(e[0]["more"]) == 3, len(e))
a = e[0]["more"][-1]
check("moods.json", "pēdējais more = CA 10200, quote un translations ru / ru-iast = galīgais teksts", a["quote"] == EN and a["translation"]["ru"] == RU and a["translation"]["ru-iast"] == RU and str(a["source"]["nr"]) == "10200", "")
check("moods.json", "avots = DB dati", a["source"] == SRC, a["source"])
check("moods.json", "pirmie trīs nemainīti (339, 10079, 3490)", [str(e[0]["source"]["nr"])] + [str(x["source"]["nr"]) for x in e[0]["more"][:2]] == ["339", "10079", "3490"], "")

tr = json.load(open(os.path.join(ROOT, "lib", "transcripts.json"), encoding="utf-8"))
pg = os.path.join(ROOT, "public", "transcripts", "10200-en.html")
check("transcripts", "CA 10200: kartējums uz 10200-en un lappuse ir", tr.get("1p3I-W1NIFHMkWQfHHexzxmuYVJFcMjkl") == "10200-en" and os.path.exists(pg), tr.get("1p3I-W1NIFHMkWQfHHexzxmuYVJFcMjkl"))
if os.path.exists(pg):
    t = open(pg, encoding="utf-8").read()
    check("transcripts", "lappusē ir fragments «lālanecchā means the desire to be pampered»", "means the desire to be pampered" in t, "")
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
