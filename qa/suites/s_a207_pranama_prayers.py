"""A207 — Satkirti msg 9851 (25.12.2026), burtiski: «апарадха-кшамапана-мантру используем только один раз, вечером, когда Божества уложены отдыхать… В конце пуджи… не надо…
Падья-панчака и вигьяпти-панчака — в конце пуджи Радхе-Кришне… тоже внеси у нас».
Pārbaude data/book.json (en), book.ru-iast.json (ru-iast):
  a) «Подношение махапрасада» (arcana-procedure → offering-maha-prasada): pēdējās instrukcijas «Прочитайте ⟦мантры апарадха-кшамапана⟧…» nav; saturs = mood, instruction, verse;
  b) «Пранама (поклоны)» (16-pranama): aiz trešā panta (mahābhāva-svarūpā…) — instrukcija, subtitle «Padya-pañcaka» + 5 panti, subtitle «Vijñapti-pañcaka» + 5 panti (IAST pēc Arcana-dīpikā 2024 / 2017);
      tulkojumi (RU — Arcana-dīpikā rus. 2024, EN — Arcana-dīpikā 2017) un «пословно» nav tukši; ru-iast: zemsvītras piezīme «* Имеются в виду плоды…» 2. padya tulkojuma beigās (bloku struktūra visās valodās vienāda, L27);
  c) NEAIZTIKTAS vietas (SHA bez mood blokiem): vakara укладывание, Туласи (leaves-flowers, arati), Маха-абхишека, «Молитвы о прощении оскорблений», «Заключение».
usage: python s_a207_pranama_prayers.py
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data")
SA_P = ["saṁsāra-sāgarān nātha\nputra-mitra-gṛhāṅganāt\ngoptārau me yuvām eva\nprapanna-bhaya-bhañjanau", "yo 'haṁ mamāsti yat kiñcid\niha loke paratra ca\ntat sarvaṁ bhavato 'dyaiva\ncaraṇeṣu samarpitam", "aham apy aparādhānām\nālayas tyakta-sādhanaḥ\nagatiś ca tato nāthau\nbhavantau me parā gatiḥ", "tavāsmi rādhikā-nātha\nkarmaṇā manasā girā\nkṛṣṇa-kānte tavaivāsmi\nyuvām eva gatir mama", "śaraṇaṁ vāṁ prapanno 'smi\nkaruṇā-nikarākarau\nprasādaṁ kuru dāsyaṁ bho\nmayi duṣṭe 'parādhini"]
SA_V = ["mat-samo nāsti pāpātmā\nnāparādhī ca kaścana\nparihāre 'pi lajjā me\nkiṁ bruve puruṣottama", "yuvatīnāṁ yathā yūni\nyūnāṁ ca yuvatau yathā\nmano 'bhiramate tadvat\nmano me ramatāṁ tvayi", "bhūmau skhalita-pādānāṁ\nbhūmir evāvalambanam\ntvayi jātāparādhānāṁ\ntvam eva śaraṇaṁ prabho", "govinda-vallabhe rādhe\nprārthaye tvām ahaṁ sadā\ntvadīyam iti jānātu\ngovindo māṁ tvayā saha", "rādhe vṛndāvanādhīśe\nkaruṇāmṛta-vāhini\nkṛpayā nija-pādābja-\ndāsyaṁ mahyaṁ pradīyatām"]
RU_P = ["О мои повелители! Вы одни можете спасти меня из океана материального бытия, где я привязан к детям, друзьям и дому. Тех, кто предаётся Вам, Вы уберегаете от всего, что их страшит.", "Я приношу к Вашим стопам всего себя и всё, чем владею в этом мире*. * Имеются в виду плоды благочестивой деятельности, как в этой жизни, так и в последующих.", "Я погряз в бесчисленных оскорблениях и далёк от какой бы то ни было духовной практики, и потому мне нет спасения. О мои повелители! Вы — моя единственная надежда и высшая цель.", "О господин Шримати Радхики! Я принадлежу Тебе своими делами, мыслями и словами. О Шримати Радхика, возлюбленная Шри Кришны, я полностью принадлежу Тебе. Вы — моя единственная цель.", "О безгранично милостивые Шри Шри Радха-Кришна! Я полностью предаюсь Вам. Так будьте же довольны мной и примите как Своего слугу, несмотря на все мои оскорбления и недостатки."]
RU_V = ["О Пурушоттама! На свете не найти большего грешника и оскорбителя, чем я. Мне даже стыдно молить о прощении. Что же мне ещё сказать, о безупречный Господь?", "Подобно тому, как ум молодой девушки привлекается юношей, а ум юноши привлекается молодой девушкой, пусть мой ум будет всецело поглощен Тобой.", "Как земля — единственная опора для ног, топчущих её, так Ты, о Господь, — единственное прибежище для тех, кто оскорбил Тебя.", "О Шримати Радхика, возлюбленная Говинды! Снова и снова я молю Тебя о том, чтобы Ты приняла меня Своей служанкой и чтобы Говинда знал, что я принадлежу Тебе.", "О Шримати Радхика, царица Вриндавана! Ты — сладостная река сострадания. Молю, даруй мне служение Твоим лотосным стопам!"]
EN_P = ["O Śrī Rādhā-Kṛṣṇa, You are my protectors from the ocean of material existence, which is characterized by selfish attachment to sons, friends, household and land. Therefore, You are known as the destroyers of fear for those who are surrendered unto You.", "O Your Lordships, I now offer unto Your lotus feet myself and whatever little I possess in this world, as well as the next.", "O Your Lordships, I am certainly the abode of many offences and completely devoid of any devotional practice. I do not have any other shelter; therefore, I regard You as my ultimate goal.", "O master of Śrīmatī Rādhikā, I am Yours by actions, mind and words. O lover of Śrī Kṛṣṇa, Śrīmatī Rādhikā, I belong to You alone. Both of You are my only destination.", "O Śrī Rādhā-Kṛṣṇa, O oceans of mercy, I am taking shelter of You. Although I am fallen and an offender, kindly be pleased with me and make me Your servant."]
EN_V = ["O Puruṣottama, there is no one as sinful and offensive as I am. How can I describe myself? I am embarrassed to admit my sins, and I am hesitant to give them up.", "Just as the minds of young ladies take pleasure in thinking of young men, and the minds of young men take pleasure in thinking of young women, kindly let my mind take pleasure in You alone.", "Just as the ground is the only support for those whose feet have slipped, so You alone are the only shelter, even for those who have offended You.", "O Śrīmatī Rādhikā, dearest of Lord Govinda, this is always my request to You; may You and Govinda consider me to be Yours.", "O Śrīmatī Rādhikā, O queen of Vṛndāvana, You are a flowing river of nectarean compassion. Please be merciful to me and grant me the service of Your lotus feet."]
INS = {"en": "After the obeisances, recite the prayers to Śrī Śrī Rādhā-Kṛṣṇa: ⟦padya-pañcaka⟧ (surrender) and ⟦vijñapti-pañcaka⟧ (begging for forgiveness, mercy and service).", "ru-iast": "После поклонов прочитайте молитвы Шри Шри Радха-Кришне: ⟦падья-панчаку⟧ (предание себя) и ⟦вигьяпти-панчаку⟧ (мольба о прощении, милости и служении)."}
FN = "* Имеются в виду плоды благочестивой деятельности, как в этой жизни, так и в последующих."
# A254 (S msg 11201/11204, commit c220cf5): avota norāde «[Garuḍa Purāṇa]» → «(Garuḍa Purāṇa)» (apaļās iekavas) — tikai en tulasi-leaves-flowers (wbw/translation); hash 86e813bbc271 → 7de58d17cc43
HASH = {"en": {"putting-deities-to-rest-evening": "86f04124db6e", "tulasi-arati": "9196cb2a8b4f", "tulasi-leaves-flowers": "7de58d17cc43", "maha-abhiseka": "602c789c87bb", "prayers-forgiveness": "d36e583d73e0", "conclusion": "97d170e1550e"}, "ru-iast": {"putting-deities-to-rest-evening": "968d1896ca25", "tulasi-arati": "6514f4b73998", "tulasi-leaves-flowers": "444d343316d3", "maha-abhiseka": "d474b8bd01d8", "prayers-forgiveness": "a33b002119bd", "conclusion": "97d170e1550e"}}
# A314 (S msg 12747, 01.01.2027): ru-iast tulasi-arati «Туласи-деви»→«Туласидеви», «Вринда-деви»→«Вриндадеви» (Vedabase RU/BBT); hash 3a141906e278 → e83529fdf188 → 6514f4b73998 (+ «Вринде-деви»→«Вриндадеви»)
IDS = ["putting-deities-to-rest-evening", "tulasi-leaves-flowers", "tulasi-arati", "maha-abhiseka", "prayers-forgiveness", "conclusion"]
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


for lang, fn in (("en", "book.json"), ("ru-iast", "book.ru-iast.json")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    by = {n["id"]: n for n in nodes(d)}
    om = by["offering-maha-prasada"]["content"]
    check(fn, "a offering-maha-prasada: nav aparādha-kṣamāpana instrukcijas (mood, instruction, verse)", [x["type"] for x in om] == ["mood", "instruction", "verse"]
          and not re.search(r"kṣamāpana|кшамапана", json.dumps(om, ensure_ascii=False)), [x["type"] for x in om])
    c = by["16-pranama"]["content"]
    t = [x["type"] for x in c]
    exp_t = ["instruction", "subtitle", "verse", "subtitle", "verse", "verse", "verse", "verse", "instruction", "subtitle"] + ["verse"] * 5 + ["subtitle"] + ["verse"] * 5
    check(fn, "b 16-pranama bloku secība (pirmie 8 nemainīti + jaunie)", t == exp_t, t)
    if t != exp_t:
        continue
    check(fn, "b pirmais jaunais: mahābhāva-svarūpā ir 8. (pēdējais vecais)", c[7]["sanskrit"].startswith("mahābhāva-svarūpā tvaṁ"), c[7]["sanskrit"][:30])
    check(fn, "b instrukcija burtiski", c[8]["content"] == INS[lang], c[8]["content"])
    check(fn, "b subtitle Padya-pañcaka", c[9]["content"] == "Padya-pañcaka", c[9]["content"])
    k = 10
    for i in range(5):
        v = c[k + i]
        check(fn, f"b padya {i + 1} IAST", v["sanskrit"] == SA_P[i], v["sanskrit"])
        check(fn, f"b padya {i + 1} tulkojums burtiski", v["translation"] == (EN_P[i] if lang == "en" else RU_P[i]), v["translation"][:60])
        check(fn, f"b padya {i + 1} «пословно» nav tukšs", len(v.get("wbw", "")) > 20 and v["wbw"].endswith("."), v.get("wbw"))
    k = 15
    if lang == "ru-iast":
        check(fn, "b zemsvītras piezīme (* Имеются в виду плоды…) tajā pašā 2. padya tulkojuma blokā", c[11]["translation"].endswith(FN), c[11]["translation"][-80:])
    check(fn, "b subtitle Vijñapti-pañcaka", c[k]["content"] == "Vijñapti-pañcaka", c[k]["content"])
    for i in range(5):
        v = c[k + 1 + i]
        check(fn, f"b vijñapti {i + 1} IAST", v["sanskrit"] == SA_V[i], v["sanskrit"])
        check(fn, f"b vijñapti {i + 1} tulkojums burtiski", v["translation"] == (EN_V[i] if lang == "en" else RU_V[i]), v["translation"][:60])
        check(fn, f"b vijñapti {i + 1} «пословно» nav tukšs", len(v.get("wbw", "")) > 20 and v["wbw"].endswith("."), v.get("wbw"))
    check(fn, "b nav BBT/ББТ", not re.search(r"BBT|ББТ", json.dumps(c, ensure_ascii=False)), "")
    for nid in IDS:
        if nid not in by:
            continue
        # A316 (S msg 12823): lietotnes sadalīšanas atzīme `appSplit` nav teksts — hash bez tās (pamatteksts, wbw, tulkojums nemainīti)
        cc = [{k: v for k, v in x.items() if k != "appSplit"} for x in by[nid]["content"] if x.get("type") != "mood"]
        h = hashlib.sha1(json.dumps(cc, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
        check(fn, f"c {nid} nemainīts", h == HASH[lang][nid], h)
print(f"A207: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
