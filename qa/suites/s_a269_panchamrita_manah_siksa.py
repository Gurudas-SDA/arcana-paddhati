"""A269 — Satkirti msg 11487/11490 (29.12.2026), burtiski (А262, шестое): «„Панчамрита“, стих Рагхунатхи даса Госвами, „Манах-шикша“: пять нектаров — арчана, санкиртана, дхьяна, шравана, нати.
И Гурудев объясняет, что также есть пять ингредиентов. Эта цитата у нас где-то есть?» → «Ставь» (piedāvāts: 9.3, blakus «Панчамрита-снана»: pants ar tulkojumu un zem tā Gurudeva vārdi).
Pieņemšana: apakšnodaļa 9.3 «Порядок проведения омовения абхишека» (id abhiseka-bathing): «Настроение Гурудева» bloks ar citātu CA 9910 («Manaḥ-śikṣā part 27», 2026-03-21, 00:30:52) un lauku «verse»
(Manaḥ-śikṣā 11, Śrīla Raghunātha dāsa Gosvāmī; place «before» — pants virs Gurudeva vārdiem). Citāts — VESELS rindkopas [00:30:52] teksts, ieskaitot saikni «pieci produkti ↔ pieci pakalpojumi» (… these are the five types of nectar).
Mood bloks stāv 9.3 SĀKUMĀ (apply_moods.py ievieto mood blokus apakšnodaļas sākumā; lietotne un drukas ģenerators gan spēj attēlot arī vidū, bet ģenerators pārbūvē to atpakaļ sākumā).
Pants — Gaudiya Vedanta (GVP) izdevuma lasījums: GGG 7. izd. 2016 (lpp. 377) = Versebase nr. 32488 (Bhaktivedānta Nārāyaṇa Gosvāmī Mahārāja izdevums): 4 rindas (pa padām), «samaṁ», «nītyā», «anudinaṁ tvaṁ».
Nesakrīt ar A262 failā (Versebase nr. 152, Ślokāmṛtam-bindu): 8 rindas, «samam», «nityā», «anudinam tvam». Mood pantiem «пословно» nav (A203/A206b prakse: sanskrits + tulkojums + avots).
Tulkojums: EN — no izdevuma (Versebase 32488, bez redaktora ievada [..]); RU — nav izdota GVP RU tulkojuma bibliotēkā; tulkojums sagatavots no EN pēc A262 faila varianta (Lipikāra), book.ru.json mood pantus neglabā (kā visiem).
Citāts: EN no EN atšifrējuma, RU no DB RU atšifrējuma; izlīdzināts pēc «Стандарты» r.16 (Божество/Его ar lielo burtu; «Ījā/ākhya» → «Ijyā/ākhyā» kā pantā).
# tehniskais slieksnis Lipikāra, nav S noteikums: nav — visas pārbaudes ir S vārdi un avoti.
usage: python s_a269_panchamrita_manah_siksa.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

SANSKRIT = ("samaṁ śrī-rūpeṇa smara-vivaśa-rādhā-giribhṛtor\n"
            "vraje sākṣāt-sevā-labhana-vidhaye tad-gaṇa-yujoḥ\n"
            "tad-ijyākhyā-dhyāna-śravaṇa-nati-pañcāmṛtam idaṁ\n"
            "dhayan nītyā govardhanam anudinaṁ tvaṁ bhaja manaḥ")
VERSE_EN = ("O my dear mind, in order to obtain the direct service of Śrī Śrī Rādhā-Giridhārī, who are always entranced by amorous desire, and the service of Their eternal associates in Vraja, "
            "one should drink the pañcāmṛta of service to Them in accordance with the method prescribed by Śrī Rūpa Gosvāmī. "
            "This pañcāmṛta is ambrosial nectar comprised of the following five ingredients: worship of the Divine Couple (arcana), "
            "chanting the glories of Their transcendental names, forms, qualities and pastimes (saṅkīrtana), meditating upon Them (dhyāna), "
            "hearing the glories of Their names, forms, qualities and pastimes (śravaṇa), and offering obeisances unto Them. "
            "In addition one should worship Śrī Govardhana daily in accordance with the precepts of devotion.")
VERSE_RU = ("О мой дорогой ум, чтобы обрести непосредственное служение Шри Шри Радха-Гиридхари, всегда охваченным любовным желанием, и Их вечным спутникам во Врадже, "
            "пей панчамриту служения Им по методу, предписанному Шри Рупой Госвами. "
            "Эта панчамрита — нектар из пяти составляющих: поклонение Божественной Чете (арчана), воспевание славы Их трансцендентных имён, форм, качеств и игр (санкиртана), "
            "медитация на Них (дхьяна), слушание славы Их имён, форм, качеств и игр (шравана) и поклоны Им (нати). "
            "Кроме того, каждый день поклоняйся Шри Говардхану в соответствии с наставлениями бхакти.")
REF_EN = "Śrī Manaḥ-śikṣā 11 (Śrīla Raghunātha dāsa Gosvāmī)"
REF_RU = "Шри Манах-шикша, 11 (Шрила Рагхунатха дас Госвами)"
EN = ("So this is a very beautiful metaphor. If somebody is worshiping the Govardhana-śilā or worshiping their deity, then every day they will bathe them and they can bathe them in the pañcāmṛta, offering milk. "
      "Pañcāmṛta means five types of nectar: milk, yogurt, honey, jaggery, which is sugar, and ghee. So these things are called the pañcāmṛta. And after bathing them, then one can drink that pañcāmṛta. "
      "So here, Raghunātha dāsa Gosvāmīpāda is giving a metaphor that you should drink the pañcāmṛta of five types of service to Rādhā and Kṛṣṇa every day. "
      "So, what are those five types of service? Tad-ijyākhyā-dhyāna-śravaṇa-nati. Ijyā, ākhyā, dhyāna, śravaṇa, and nati, these are the five types of nectar.")
RU = ("Это очень красивая метафора. Если кто-то поклоняется Говардхана-шиле или поклоняется своему Божеству, то каждый день он будет омывать Его и может омывать Его в панчамрите, предлагая молоко. "
      "Панчамрита означает пять видов нектара: молоко, йогурт, мёд, джаггери (тростниковый сахар) и гхи. Эти продукты называются панчамритой. И после омовения можно выпить эту панчамриту. "
      "Итак, здесь Рагхунатха дас Госвамипада приводит метафору, что вы должны пить панчамриту пяти видов служения Радхе и Кришне каждый день. "
      "Итак, что это за пять видов служения? Тад-иджьякхья-дхьяна-шравана-нати. Иджья, акхья, дхьяна, шравана и нати — вот эти пять видов нектара.")
G = "https://drive.google.com/file/d/%s/view"
SRC = {"title": "2026.03.21_Manaḥ-śikṣā part 27", "date": "2026-03-21", "nr": "9910", "timecode": "00:30:52",
       "transcript_url": G % "1lOCkp9P_awFOdJ8MRhnsssyW0DiRthoy", "audio_url": G % "1Qny2AeMXBXaZdbvG3n0q866kHh2VN55v"}


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


for fn, lang in (("book.json", "en"), ("book.ru.json", "ru"), ("book.ru-iast.json", "ru-iast")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    n = [x for x in nodes(d) if x["id"] == "abhiseka-bathing"][0]
    moods = [b for b in n["content"] if b.get("type") == "mood"]
    check(fn, "abhiseka-bathing (9.3): viens mood bloks apakšnodaļas sākumā", len(moods) == 1 and n["content"][0] is moods[0], len(moods))
    m = moods[0]
    check(fn, "citāts CA 9910: quote (EN) = galīgais teksts", m["quote"] == EN, m["quote"])
    check(fn, "nav «more» (viens citāts)", "more" not in m, m.get("more"))
    if lang == "en":
        check(fn, "EN: translation tukšs", m["translation"] == "", m["translation"][:40])
    else:
        check(fn, "RU translation = galīgais teksts (ar «Божеству», «Его»)", m["translation"] == RU, m["translation"])
    check(fn, "avots = DB dati (title, date, nr, timecode, transcript_url, audio_url)", m["source"] == SRC, m["source"])
    if lang == "ru":
        check(fn, "book.ru.json: mood pantus neglabā (kā visiem citātiem)", "verse" not in m, m.get("verse"))
    else:
        v = m.get("verse")
        want = {"sanskrit": SANSKRIT, "translation": VERSE_EN if lang == "en" else VERSE_RU, "ref": REF_EN if lang == "en" else REF_RU, "place": "before"}
        check(fn, "verse = Manaḥ-śikṣā 11 (GVP izdevums), tulkojums, avots, place «before»", v == want, v)
    check(fn, "nav «wbw» mood pantam (A206b prakse)", "wbw" not in (m.get("verse") or {}), "")
    sub = [c["type"] for c in n["content"]]
    check(fn, "pārējais 9.3 saturs nemainīts: pirmais bloks pēc mood = instruction «Откройте занавес…»/«Open…»", n["content"][1]["type"] == "instruction", sub[:3])
    # S nevēlas citu: tas pats citāts nav citur grāmatā
    others = [x["id"] for x in nodes(d) if x["id"] != "abhiseka-bathing" and any(q.get("source", {}).get("nr") == "9910" for b in x["content"] if b.get("type") == "mood" for q in [b] + (b.get("more") or []))]
    check(fn, "CA 9910 citāts nav nevienā citā apakšnodaļā", not others, others)

mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
e = [x for x in mj if x["target"] == "abhiseka-bathing"]
check("moods.json", "viens ieraksts abhiseka-bathing", len(e) == 1, len(e))
e = e[0]
check("moods.json", "quote, translations ru / ru-iast = galīgais teksts; machine tukšs", e["quote"] == EN and e["translations"] == {"ru": RU, "ru-iast": RU} and e.get("machine") == [], "")
check("moods.json", "source = DB dati", e["source"] == SRC, e["source"])
v = e.get("verse") or {}
check("moods.json", "verse: sanskrits, ref un tulkojums en/ru/ru-iast, place before", v.get("sanskrit") == SANSKRIT and v.get("place") == "before"
      and v.get("ref") == {"en": REF_EN, "ru": REF_RU, "ru-iast": REF_RU} and v.get("translation") == {"en": VERSE_EN, "ru": VERSE_RU, "ru-iast": VERSE_RU}, v)
check("moods.json", "nav more", not e.get("more"), "")

tr = json.load(open(os.path.join(ROOT, "lib", "transcripts.json"), encoding="utf-8"))
pg = os.path.join(ROOT, "public", "transcripts", "9910-en.html")
check("transcripts", "CA 9910: kartējums uz 9910-en un lappuse ir", tr.get("1lOCkp9P_awFOdJ8MRhnsssyW0DiRthoy") == "9910-en" and os.path.exists(pg), tr.get("1lOCkp9P_awFOdJ8MRhnsssyW0DiRthoy"))
if os.path.exists(pg):
    check("transcripts", "lappusē ir «a very beautiful metaphor»", "a very beautiful metaphor" in open(pg, encoding="utf-8").read(), "")
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
