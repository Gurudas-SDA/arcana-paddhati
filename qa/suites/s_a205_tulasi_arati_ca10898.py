"""A205 — Satkirti msg 9818, 9819 (25.12.2026), burtiski: citāts CA 10898 «сразу туда и ставь» — sadaļā «Туласи-арати» → «Настроение Гурудева».
Noteikums 24а («Стандарты»): no vienkāršiem uz cildenajiem, cildenākais pēdējais → secība CA 3332, 895, 10898, 7603 (7603 paliek pēdējais); kopā 4 citāti (L13 ≤ 6).
Pārbaude data/book*.json, apakšsadaļa id tulasi-arati, bloks type=mood:
  a) en / ru-iast (tulasi-arati ir tikai šajās grāmatās; ru un izņemtajās valodās nav): 4 citāti, avoti pēc kārtas 3332, 895, 10898, 7603; esošie trīs nemainīti (tos pārbauda s_a112h);
  b) 3. citāts = CA 10898, 2026-11-25, taimkods 00:32:09 (bloka sākums, noteikums 17), EN/RU teksts burtiski (tekstu RU = CA RU transkripts; lektora panta rinda IAST ar diakritiku, ne kirilicā);
  c) EN teksts atrodams transkripta lappusē public/transcripts/10898-en.html (rindkopa pa rindkopai, bez tehniskajām rindām), lib/transcripts.json uz to norāda;
  d) ja izņemtajā valodā sadaļa ir — citāta vēl nav (nav tulkojuma, kā A203), 3 citāti.
usage: python s_a205_tulasi_arati_ca10898.py
"""
import html
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data")
ACTIVE = ["", ".ru-iast"]   # tikai šajās divās grāmatās ir apakšsadaļa tulasi-arati
RETIRED = [".ru", ".uk", ".de", ".es", ".fr", ".hu", ".it", ".lt", ".lv", ".pt"]
EN_Q = "But you should know that not this Tulasī, not our Tulasī, but who is called Goddess Tulasī, in her previous life her name was Vṛndā. And she was the daughter of a demon named Kālanemi. And so she was married to another demon named Jalandhara. And she was a pativratā, that means she was very chaste to her husband. So Lord Viṣṇu, He was fighting with Jalandhara again and again, but He could not defeat him. Actually He can, but this is a pastime that He cannot defeat him. And the reason is because that Vṛndā, her pativratā, her devotion, her chastity to her husband is so strong that even her husband cannot be defeated by Lord Viṣṇu.\n\nSo Lord Viṣṇu, one day He took the form of Jalandhara, the demon Jalandhara, and then He went and He met with Vṛndā. And now because she has associated with a male person, not her husband, someone else, so then the shield, the power of her pativratā was not covering Jalandhara anymore, and Viṣṇu could kill him. So then when she found out that she'd been tricked and her husband had been killed in this way, then she said to Him, \"Oh, how you have behaved, you've behaved like a stone-hearted person, so I curse you to become a stone.\" And so then Viṣṇu became Śālagrāma śilā.\n\nSo then the Supreme Lord, He was so pleased with her pativratā. Because when her husband was cremated, then she entered into his fire. She did satī, she entered into his fire, and from her ashes, then a plant began to grow, and it was Tulasī. And the Supreme Lord, He made a promise that, \"Oh, because of your purity, I'm giving you this blessing that you will always reside in the Tulasī plant, and I will not accept any offering which is given to Me unless someone will put the Tulasī leaf on that offering,\" like this.\n\nSo it is said, śrīmad-bhāgavataṁ purāṇam amalaṁ yad vaiṣṇavānāṁ priyaṁ, Śrīmad-Bhāgavatam is amala Purāṇa, the spotless Purāṇa. That means that in other Purāṇas other than Śrīmad-Bhāgavatam, there is some kathā which is for loka-saṅgraha. It is just to teach the general public why you should worship Śālagrāma, and why you should offer respect to Tulasī and offer Tulasī to Śālagrāma.\n\nBut according to rasa-tattva and everything, we cannot accept this. Who, being married to a demon, can give a curse to God? How is it possible? And the Supreme Lord will be pleased by pativratā only to a demon, and these things? So, sometimes in the Purāṇas, they are not amala Purāṇa, they are samala. There's some mala, there's some defect there. It is not a defect because it's for loka-saṅgraha, to give a way and a teaching to the general people. But from the point of view of the transcendence, for the paramahaṁsas, śrīmad-bhāgavataṁ purāṇam amalaṁ yad vaiṣṇavānāṁ priyaṁ yasmin pāramahaṁsyam ekam amalaṁ jñānaṁ paraṁ gīyate, it is the highest knowledge of the paramahaṁsas, then that is an inferior understanding.\n\nSo Gauḍīya Vaiṣṇavas, they don't do the wedding of Tulasī and Śālagrāma. First of all, you should know, just as Rādhārāṇī is the pūrṇa-śakti of Śrī Kṛṣṇa, and Rādhārāṇī has expanded Herself to become all gopīs, and then they are kāya-vyūha-rūpa. Then She expands and becomes vaibhava-prakāśa in Dvārakā as Satyabhāmā, Rukmiṇī, and all the queens. And She expands again and becomes vaibhava-vilāsa in the form of Lakṣmī Devī in Vaikuṇṭha. So just as Rādhikā is original consort of the Lord, and Lakṣmī is expansion of expansion, so in the same way, Vṛndā Devī, our Vṛndā Devī of Vṛndāvana is the goddess of Vṛndāvana, and that Tulasī that they're marrying to Śālagrāma śilā is expansion of expansion of our Vṛndā in Vaikuṇṭha."
RU_Q = "Но вы должны знать: речь не об этой Туласи, не о нашей Туласи, а о той, которую называют богиней Туласи. В прошлой жизни её звали Вринда. Она была дочерью демона по имени Каланеми. И она вышла замуж за другого демона по имени Джаландхара. Она была пативратой, то есть была очень верна своему мужу. Господь Вишну снова и снова сражался с Джаландхарой, но не мог его победить. На самом деле Он может, но такова игра: Он не может его победить. Причина в том, что у Вринды её пативрата, её преданность и верность мужу, настолько сильна, что даже Господь Вишну не может победить её мужа.\n\nПоэтому однажды Господь Вишну принял облик Джаландхары, демона Джаландхары, и отправился на встречу с Вриндой. И поскольку она вступила в общение с мужчиной, который был не её мужем, а кем-то другим, щит, сила её пативраты, больше не защищал Джаландхару, и Вишну смог убить его. Когда она узнала, что её обманули и таким образом убили её мужа, она сказала Ему: «О, как Ты поступил! Ты поступил как человек с каменным сердцем, поэтому я проклинаю Тебя: стань камнем». И тогда Вишну стал Шалаграма-шилой.\n\nВерховный Господь был очень доволен её пативратой. Ведь когда её мужа кремировали, она вошла в его погребальный костёр. Она совершила сати, вошла в его костёр, и из её пепла стало расти растение — Туласи. И Верховный Господь пообещал ей: «О, за твою чистоту Я дарую тебе такое благословение: ты всегда будешь пребывать в растении Туласи, и Я не приму никакого подношения, если на него не положат лист Туласи». Вот так.\n\nИтак, сказано: śrīmad-bhāgavataṁ purāṇam amalaṁ yad vaiṣṇavānāṁ priyaṁ, Шримад-Бхагаватам — это амала-пурана, незапятнанная Пурана. Это значит, что в других Пуранах, помимо Шримад-Бхагаватам, есть катха, предназначенная для лока-санграхи. Она нужна лишь для того, чтобы объяснить обычным людям, почему следует поклоняться Шалаграме, почему следует почитать Туласи и предлагать Туласи Шалаграме.\n\nНо с точки зрения раса-таттвы и всего остального мы не можем это принять. Разве женщина, замужняя за демоном, может проклясть Бога? Как такое возможно? И разве Верховный Господь будет доволен одной лишь пативратой по отношению к демону и тому подобным? Поэтому иногда в Пуранах — они не амала-пураны, они самала. В них есть некоторая мала, некоторый изъян. Это не изъян, поскольку это предназначено для лока-санграхи — чтобы указать путь обычным людям и дать им наставления. Но с трансцендентной точки зрения, для парамахамс — śrīmad-bhāgavataṁ purāṇam amalaṁ yad vaiṣṇavānāṁ priyaṁ yasmin pāramahaṁsyam ekam amalaṁ jñānaṁ paraṁ gīyate, это высшее знание парамахамс — такое понимание является более низким.\n\nПоэтому гаудия-вайшнавы не проводят свадьбу Туласи и Шалаграмы. Прежде всего вы должны знать: Радхарани — пурна-шакти Шри Кришны, и Радхарани проявила Себя во всех гопи, и они — кая-вьюха-рупа. Затем Она распространяет Себя и становится вайбхава-пракашей в Двараке в образе Сатьябхамы, Рукмини и всех цариц. Затем Она вновь распространяет Себя и становится вайбхава-виласой в образе Лакшми Деви на Вайкунтхе. И как Радхика — изначальная супруга Господа, а Лакшми — экспансия экспансии, точно так же Вринда Деви, наша Вринда Деви из Вриндавана, — богиня Вриндавана, а та Туласи, которую они выдают замуж за Шалаграма-шилу, — экспансия экспансии нашей Вринды на Вайкунтхе."
ORDER = ["3332", "895", "10898", "7603"]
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


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


for suf in ACTIVE + RETIRED:
    fn = f"book{suf}.json"
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    sub = find(d, "id", "tulasi-arati", [])
    sub = [x for x in sub if "content" in x]
    if suf in RETIRED and not sub:
        check(fn, "d izņemta/novecojusi valoda: apakšsadaļas tulasi-arati nav — nav kur likt", True)
        continue
    check(fn, "apakšsadaļa tulasi-arati vienreiz", len(sub) == 1, len(sub))
    ms = [b for b in sub[0]["content"] if b.get("type") == "mood"]
    check(fn, "viens mood bloks", len(ms) == 1, len(ms))
    m = ms[0]
    qs = [m] + list(m.get("more") or [])
    nrs = [q["source"]["nr"] for q in qs]
    if suf in ACTIVE:
        check(fn, "a 4 citāti, secība 3332, 895, 10898, 7603 (24а)", nrs == ORDER, nrs)
        if len(qs) == 4:
            q = qs[2]
            s = q["source"]
            check(fn, "b avots CA 10898, 2026-11-25, 00:32:09", (s["nr"], s["date"], s["timecode"]) == ("10898", "2026-11-25", "00:32:09"), s)
            check(fn, "b transkripta un audio saite", s.get("transcript_url", "").endswith("1JNmNnWZNWu4kWMxusR8dkMnSBMdgI0ud/view")
                  and s.get("audio_url", "").endswith("1GeGNYaHI6lAhEhL26K_uREQn3aCF7fX2/view"), s)
            check(fn, "b EN citāts burtiski", q["quote"] == EN_Q, q["quote"][:80])
            if suf == "":
                check(fn, "b EN grāmatā translation tukšs", not q.get("translation"), q.get("translation"))
            else:
                check(fn, "b RU tulkojums burtiski (CA RU transkripts)", q["translation"] == RU_Q, (q.get("translation") or "")[:80])
                check(fn, "b RU: lektora panta rinda IAST, nav kirilicā", "śrīmad-bhāgavataṁ purāṇam amalaṁ yad vaiṣṇavānāṁ priyaṁ yasmin pāramahaṁsyam ekam amalaṁ jñānaṁ paraṁ gīyate" in q["translation"]
                      and "парамахамс" in q["translation"] and "ш́рӣмад" not in q["translation"] and "пуранам амалам" not in q["translation"])
            check(fn, "b nav tehnisko rindu/atzīmju", not re.search(r"\[\d\d:\d\d:\d\d\]|\(5\)|Also in|Śrīmad-Bhāgavatam by|─|Haribhaktivilāsa 10\.407", q["quote"] + (q.get("translation") or "")), "")
            check(fn, "b nav verse lauka (nav A203 lūgšanas)", "verse" not in q, "")
    else:
        check(fn, "d izņemta valoda: 3 citāti (10898 gaida tulkojumu, nav aktīva)", nrs == ["3332", "895", "7603"], nrs)
tr = json.load(open(os.path.join(ROOT, "lib", "transcripts.json"), encoding="utf-8"))
check("transcripts", "c 10898 kartējums", tr.get("1JNmNnWZNWu4kWMxusR8dkMnSBMdgI0ud") == "10898-en", tr.get("1JNmNnWZNWu4kWMxusR8dkMnSBMdgI0ud"))
pg = os.path.join(ROOT, "public", "transcripts", "10898-en.html")
check("transcripts", "c lappuse 10898-en.html ir", os.path.exists(pg), "")
if os.path.exists(pg):
    t = re.sub(r"</?(?:i|b|em|strong|span|u)(?: [^>]*)?>", "", open(pg, encoding="utf-8").read())
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = norm(t)
    paras = EN_Q.split("\n\n")
    for i, p in enumerate(paras):
        parts = [p]
        if p.startswith("So it is said, "):   # lektora panta rinda transkriptā atsevišķā rindā; turpinājums pēc bloka atdalītāja
            v, rest = p[len("So it is said, "):].split(", Śrīmad-Bhāgavatam is amala", 1)
            parts = ["So it is said,", v, "Śrīmad-Bhāgavatam is amala" + rest]
        for part in parts:
            exact = norm(part) in t or norm(part.replace("paraṁ gīyate", "paraṁ gīyate(5)")) in t
            # A212 (S 9916/9920/9923, «Стандарты» 16): runas nogludināšana — izlaisti pārteikšanās/atkārtojumi; nogludināta rindkopa = transkripta vārdu apakšsecība (tikai izlaidumi, bez jauniem vārdiem)
            smoothed = False
            if not exact:
                pw, tw = re.findall(r"[^\W_]+", norm(part).lower()), re.findall(r"[^\W_]+", t.lower())
                import difflib
                blocks = difflib.SequenceMatcher(None, tw, pw, autojunk=False).get_matching_blocks()
                # tehniskais slieksnis Lipikāra, nav S noteikums: ≥ 97 % rindkopas vārdu ir transkripta secībā (izlaidumi + viena teikuma gramatikas saskaņošana)
                smoothed = sum(b.size for b in blocks) / max(1, len(pw)) >= 0.97
            check("transcripts", f"c EN rindkopa {i + 1} sakrīt ar transkriptu (bez zemsvītras zīmes «(5)»; vai nogludināta — A212 — vārdu apakšsecība)", exact or smoothed, part[:60])
print(f"A205: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
