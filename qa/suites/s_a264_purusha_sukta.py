"""A264 — Satkirti (balss 29.12.2026, redaktēts), burtiski:
«Поставь „Пуруша-сукту“ в нашу книгу сразу после „Брахма-самхиты“, в таком же виде: с пословным переводом и с литературным,
который ты взял из „Арчана-дипики“, — все 16 текстов. Последовательность и номера не меняй, всё по стандарту».
Fixture (nevis no pašreizējiem datiem): pantu teksts = A263 (Отчёты/_исходники/2026.12.29_А263 Пуруша-сукта.md, sacopts ar avotiem);
RU tulkojums = «Арчана-дипика» rus. 3-е изд., Москва 2024, с. 207–213 (A263 teksts); EN tulkojums = «Arcana-dipika» 3rd ed., GVP 2017, p. 107–112
(divas acīmredzamas drukas kļūdas labotas: «Puruṣa. Himself» -> «Puruṣa Himself», «( yajña-rūpa)» -> «(yajña-rūpa)»).
Pieņemšana:
  a) sadaļa «purusha-sukta» TIEŠI starp «brahma-samhita» un «gurudeva-mangalacarana» — parts→arati un sections, ru-iast un en;
  b) 16 panti Ṛg-vēdas secībā, teksts kā A263; nodaļa «numbered» kā Брахма-самхита/Ямунаштака, bez «Текст N» virsrakstiem un bez lauka «num»
     (virs panta skaitlis 1–16 automātiski);
  c) tulkojumi burtiski kā augstāk (RU/ru-iast = RU, EN = EN);
  d) katram pantam wbw «слово — простое значение»: nav iekavu, nav «или»/«or», nav 3+ daļu salikteņu atslēgu; 1. pantā nav «Хираньягарбха»;
  e) nav kirilicas sanskrita ar diakritiku (ru-iast);
  f) lietotne (ar <base-url>): .verse-num «1,2,…16», stils kā Ямунаштака, poga «пословно» katram pantam.
usage: python s_a264_purusha_sukta.py [<base-url>]   (DATA_DIR env = cita data mape, sarkanajam skrējienam)
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else None
DATA = os.environ.get("DATA_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
CID = "purusha-sukta"
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


SA = [
    "sahasra-śīrṣā puruṣaḥ sahasrākṣaḥ sahasra-pāt sa bhūmiṁ viśvato vṛtvāty atiṣṭhad daśāṅgulam",
    "puruṣa evedaṁ sarvaṁ yad bhūtaṁ yac ca bhavyam utāmṛtatvasyeśāno yad annenātirohati",
    "etāvān asya mahimāto jyāyāṁś ca puruṣaḥ pādo 'sya viśvā bhūtāni tripād asyāmṛtaṁ divi",
    "tripād ūrdhva udait puruṣaḥ pādo 'syehābhavat punaḥ tato viśvaṅ vyakrāmat sāśanānaśane abhi",
    "tasmād virāḍ ajāyata virājo adhi puruṣaḥ sa jāto atyaricyata paścād bhūmim atho puraḥ",
    "yat puruṣeṇa haviṣā devā yajñam atanvata vasanto asyāsīd ājyaṁ grīṣma idhmaḥ śarad dhaviḥ",
    "taṁ yajñaṁ barhiṣi praukṣan puruṣaṁ jātam agrataḥ tena devā ayajanta sādhyā ṛṣayaś ca ye",
    "tasmād yajñāt sarva-hutaḥ sambhṛtaṁ pṛṣad-ājyam paśūn tāṁś cakre vāyavyān āraṇyān grāmyāś ca ye",
    "tasmād yajñāt sarva-huta ṛcaḥ sāmāni jajñire chandāṁsi jajñire tasmād yajus tasmād ajāyata",
    "tasmād aśvā ajāyanta ye ke cobhayādataḥ gāvo ha jajñire tasmāt tasmāj jātā ajāvayaḥ",
    "yat puruṣaṁ vyadadhuḥ katidhā vyakalpayan mukhaṁ kim asya kau bāhū kā ūrū pādā ucyete",
    "brāhmaṇo 'sya mukham āsīd bāhū rājanyaḥ kṛtaḥ ūrū tad asya yad vaiśyaḥ padbhyāṁ śūdro ajāyata",
    "candramā manaso jātaś cakṣoḥ sūryo ajāyata mukhād indraś cāgniś ca prāṇād vāyur ajāyata",
    "nābhyā āsīd antarikṣaṁ śīrṣṇo dyauḥ samavartata padbhyāṁ bhūmir diśaḥ śrotrāt tathā lokān akalpayan",
    "saptāsyāsan paridhayas triḥ sapta samidhaḥ kṛtāḥ devā yad yajñaṁ tanvānā abadhnan puruṣaṁ paśum",
    "yajñena yajñam ayajanta devās tāni dharmāṇi prathamāny āsan te ha nākaṁ mahimānaḥ sacanta yatra pūrve sādhyāḥ santi devāḥ",
]
TR_RU = [
    "Хираньягарбха, Сверхдуша этой вселенной — вторая Пуруша-аватара — обладает бесконечным количеством голов, глаз и ног. Он пронизывает всю вселенную и по Своему положению превосходит Сверхдушу, пребывающую в сердце всех живых существ.",
    "Вся вселенная, в её прошлом, настоящем и будущем, — это Сам Пуруша или Его частичное проявление. Пуруша — владыка бессмертия. Он — за пределами этого временного материального творения, поддерживаемого зерновыми, и продолжает существовать даже после его разрушения.",
    "Слава Пуруши выходит далеко за пределы этого временного материального творения, которое составляет всего лишь четверть Его полного величия. Остальные три четверти — это вечная трансцендентная обитель, именуемая Вайкунтхой и гораздо превосходящая мир материи. И всё же Сам Пуруша даже ещё более велик, чем всё Его величие вместе взятое.",
    "Пуруша вечно присутствует в Своей трансцендентной обители, Вайкунтхе, которая составляет три четверти Его величия. В материальной сфере проявляется лишь четверть Его величия. Таким образом, Он явил Своё непревзойдённое могущество, пронизывая оба мира: мир вечности и бессмертия и этот временный, бренный мир.",
    "Из Пуруши проявилась вират-рупа (вселенская форма). Пуруша, обладающий тысячами голов, — Верховное Божество этой гигантской формы. Вират-рупа во всех отношениях превосходит вселенную. Это значит, что вся вселенная, как до её сотворения, так и после, не существует отдельно от проявленной вират-рупы.",
    "Жертвоприношение было совершено полубогами благодаря Пуруше, который является источником всех компонентов для жертвоприношения. В этом жертвоприношении гхи представляет собой весну, дрова — лето, а все другие компоненты — осень.",
    "В начале жертвоприношения все необходимые предметы и ингредиенты [представляющие собой Пурушу] раскладывают на траве куша и очищают, сбрызнув водой. Так, благодаря Пуруше, который является олицетворённой формой жертвоприношения (ягья-рупой), или жертвенными предметами и ингредиентами, мудрецы и полубоги могли совершать ягью.",
    "Пуруша — воплощение подношений во время жертвоприношения. Из Пуруши, воплощения жертвоприношений, происходят все продукты питания. Все животные и птицы, живущие в лесу, деревнях или в воздухе, произошли от Него.",
    "Из Пуруши, воплощения жертвоприношений и объекта всеобщего поклонения, произошли Риг-, Сама-, Яджур- и Атхарва-веда.",
    "Из Пуруши, воплощения жертвоприношений, произошли лошади и другие живые существа, обладающие двумя рядами зубов, все виды коров, козлов и птиц.",
    "Когда йоги и полубоги, познавшие истину, мысленно созерцали Пурушу в виде гигантской вселенской формы, как именно они представляли себе каждую часть Его тела? Как возможно воспринять этот гигантский образ? Что можно сказать о Его лице, руках, бёдрах, стопах?",
    "Согласно мнению великих мудрецов, брахманы представляют собой лицо Пуруши, кшатрии — Его руки, вайшьи — Его бёдра. А шудры — стопы.",
    "Из ума Пуруши произошёл Чандра, бог луны. Из Его глаз — бог солнца Сурья, из Его лица — царь полубогов Индра и бог огня Агни, а из Его дыхания родился бог ветра Вайю.",
    "Из Его пупка произошло космическое пространство, лежащее между Землёй и небесами (антарикша или бхувар-лока), из Его головы — небеса (сварга-лока), из Его стоп — Земля (бху-лока), из Его ушей — десять сторон света. Таким образом, все 14 планетных систем йоги воспринимали как вселенское тело Господа.",
    "Во время ягьи, совершаемой полубогами, жертвенное животное [представляющее Пурушу] связывают верёвкой. Семь окружностей жертвоприношения соответствуют семи ведическим стихотворным размерам во главе с гаятри, а количество дров равно двадцати одному (двенадцать месяцев, шесть времён года, три мира).",
    "Совершив ягью, полубоги тем самым осуществили поклонение ягья-пуруше. Такой вид деятельности (поклонение Верховному Господу) — первостепенная обязанность каждого. По милости Пуруши (Гарбходакашайи Вишну) эти полубоги достигли такого же положения на райских планетах, что и мудрецы предыдущих веков и настоящего времени, где они служат и по сей день.",
]
TR_EN = [
    "Hiraṇyagarbha, who is the Supersoul of this universe, is the second puruṣa-avatāra and endowed with unlimited heads, eyes and feet. He pervades the entire universe and is situated in a superior position to the Supersoul, who resides within the heart of the living entity.",
    "The entire universe, in the past, present and future, is none other than the Puruṣa, or His plenary portions. The Puruṣa Himself is the Lord of immortality. That is, He is beyond this temporary material creation, which is maintained by grains, and He continues to exist after its destruction.",
    "The glory, or majesty, of this Puruṣa is such that the temporary material creation is but one-quarter of His total majesty. The remaining three-quarters of His majesty exists as an eternal, transcendental abode named Vaikuṇṭha, beyond this illusory creation. Still, the Puruṣa Himself is greater than the sum total of all His majesties.",
    "The Puruṣa is eternally present in His transcendental abode, Vaikuṇṭha, which is the realm comprising three-quarters of His majesty. In this mundane sphere, one-quarter portion of His majesty repeatedly manifests. Thus He has displayed His excellence by pervading both the eternal, immortal world, as well as the temporary, mortal world.",
    "From the Puruṣa, the virāṭ-rūpa (Universal Form) came into being. The Puruṣa, who is endowed with thousands of heads, is the presiding deity of this gigantic form. This virāṭ-rūpa is always superior to the universe. This means that the entire universe, before and after its creation, has no separate existence from the manifest virāṭ-rūpa.",
    "The sacrifice was accomplished by the demigods through the Puruṣa, who was the source of the ingredients for the sacrifice. In this sacrifice, the ghee was the spring season, wood was the summer season, and the other ingredients were the autumn season.",
    "In the beginning, those suitable for performing sacrifice placed the sacrificial ingredients [representing the Puruṣa] on kuśa grass, and sprinkled them with water for purification. Thus, by the Puruṣa, who is the embodiment of sacrifice (yajña-rūpa), or in other words, by the sacrificial ingredients, the sages and demigods were able to perform yajña.",
    "The Puruṣa is the embodiment of the oblations for sacrifice. From this Puruṣa, who is the embodiment of sacrifice, all eatables have come into existence. Both animals and birds dwelling either in the forests, villages or air were produced by Him.",
    "From this Puruṣa, who is the embodiment of sacrifice and who is worshipable for everyone, the Ṛg, Sāma, Yajur and Atharva Vedas have come into existence.",
    "From the Puruṣa who embodies sacrifice, horses and living entities possessing two rows of teeth, all types of cows, goats and birds have come into being.",
    "When, within their mind, the demigods and yogīs who have seen the Truth conceived of the Puruṣa in the gigantic form of the universe, in how many ways did they imagine His each and every limb? How is one to perceive this gigantic form? What is stated about His face, hands, thighs and feet?",
    "The great sages conceived the brāhmaṇas to be the face of the Puruṣa, the kṣatriyas to be His two arms, and the vaiśyas to be His two thighs. The śūdras were born from His feet.",
    "From the mind of the Puruṣa, Candra, the moon-god, came into existence; from His eyes, Sūrya the sun-god; from His face, Indra the king of the demigods and Agni the fire-god; and from His breath, Vāyu the wind-god took birth.",
    "From His navel, the space between earth and heaven came into existence; from His head, the heavens; from His feet, the Earth; and from His ears, the ten directions were produced. Thus, the yogīs perceived the fourteen planetary systems in the Universal Form of the Lord.",
    "In the yajña performed by the demigods, the sacrificial animal [representing the puruṣa] was bound, just as a domesticated animal is bound with rope. The seven circumferences of the sacrifice were the seven Vedic metres headed by gāyatrī, and the fuel sticks numbered twenty-one (twelve months, six seasons and the three worlds).",
    "Through the performance of yajña, the demigods worshipped the yajña-puruṣa. This performance of sacrifice (worship of the Supreme Lord) is the sole, primary occupation of everyone. By the mercy of the Puruṣa (Garbhodakaśāyī Viṣṇu), these demigods attained the destination of the same heavenly planets as those attained by sages of previous ages, where they serve to this day.",
]

BAD_CYR = re.compile("[а-яА-ЯёЁ][̣̄̃̇́]")
for fn, title, intro, trs in (("book.ru-iast.json", "Пуруша-сукта", "Риг-веда 10.90", TR_RU), ("book.json", "Puruṣa-sūkta", "Ṛg-veda 10.90", TR_EN)):
    b = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    secs = {s["id"]: s for s in b["sections"]}
    ids = [s["id"] for s in b["sections"]]
    part = next(p for p in b["parts"] if p["id"] == "arati")["sections"]
    check(fn, "a parts→arati: brahma-samhita, purusha-sukta, gurudeva-mangalacarana tieši pēc kārtas",
          CID in part and part[part.index(CID) - 1] == "brahma-samhita" and part[part.index(CID) + 1] == "gurudeva-mangalacarana", part)
    check(fn, "a sections: tieši pēc brahma-samhita un tieši pirms gurudeva-mangalacarana",
          CID in ids and ids[ids.index(CID) - 1] == "brahma-samhita" and ids[ids.index(CID) + 1] == "gurudeva-mangalacarana")
    c = secs.get(CID)
    if not c:
        continue
    check(fn, f"a title «{title}»", c["title"] == title, c["title"])
    cont = c.get("content") or []
    check(fn, f"b first block text «{intro}»", cont and cont[0]["type"] == "text" and cont[0]["content"] == intro, cont[:1])
    vs = [x for x in cont if x["type"] == "verse"]
    check(fn, "b 16 verses", len(vs) == 16, len(vs))
    check(fn, "b chapter numbered like Брахма-самхита/Ямунаштака; no «Текст N» subtitle lines, no «num» (1–16 automatic)",
          c.get("numbered") is True and not [x for x in cont if x["type"] == "subtitle"] and all("num" not in v for v in vs)
          and not re.search(r"(Текст|Text) \d+", json.dumps(c, ensure_ascii=False)))
    if len(vs) != 16:
        continue
    for n, (v, sa, tr) in enumerate(zip(vs, SA, trs), 1):
        check(fn, f"b verse {n}: sanskrit = A263 (Ṛg-vēdas secība)", re.sub(r"\s+", " ", v["sanskrit"]).strip() == sa, v["sanskrit"])
        check(fn, f"c verse {n}: translation burtiski", v["translation"] == tr, v["translation"][:80])
        w = v.get("wbw") or ""
        ents = [e.partition(" — ") for e in w.split("; ")]
        check(fn, f"d verse {n}: wbw «слово — простое значение», bez iekavām un «или»/«or»",
              w and all(k.strip() and sep and val.strip() for k, sep, val in ents) and not re.search(r"[()\[\]]|\bили\b|\bor\b", w), w[:100])
        check(fn, f"d verse {n}: nav salikteņa atslēgu ar 3+ daļām (2+ defises)", all(k.count("-") < 2 for k, _, _ in ents), [k for k, _, _ in ents if k.count("-") >= 2])
        check(fn, f"d verse {n}: wbw aptver visus vārdus (≥ vārdu skaits)", len(ents) >= len(sa.split()) - 1, (len(ents), len(sa.split())))
        check(fn, f"e verse {n}: nav kirilicas sanskrita ar diakritiku", not BAD_CYR.search(v["sanskrit"] + w))
    check(fn, "d verse 1: nav «Хираньягарбха»/«Hiraṇyagarbha» (nav panta vārds)", not re.search("Хираньягарбх|Hiraṇyagarbha", vs[0]["wbw"]), vs[0]["wbw"])

if BASE is None:
    print(f"A264: {sum(results)}/{len(results)} PASS", flush=True)
    sys.exit(0 if results and all(results) else 1)

from playwright.sync_api import sync_playwright  # noqa: E402

JS = """() => { const n = document.querySelector('.verse-num'); const t = document.querySelector('.verse-text'); const cs = getComputedStyle(n);
  const r = n.getBoundingClientRect(), rt = t.getBoundingClientRect(), ra = document.querySelector('.reader-article').getBoundingClientRect();
  return {nums: [...document.querySelectorAll('.verse-num')].map(e => e.textContent.trim()).join(','),
          text: /(Текст|Text) \\d+/.test(document.querySelector('.reader-article').innerText),
          style: [cs.fontFamily, cs.fontSize, cs.fontWeight, cs.textAlign, cs.color, cs.marginBottom].join('|'),
          above: r.bottom <= rt.top + 1, centred: Math.abs((r.left + r.width / 2) - (ra.left + ra.width / 2)) < 3 || cs.textAlign === 'center',
          verses: document.querySelectorAll('.verse-text').length,
          wbwButtons: [...document.querySelectorAll('button')].filter(b => /пословно|word[ -]by[ -]word/i.test(b.textContent + (b.getAttribute('aria-label') || ''))).length}; }"""
with sync_playwright() as p:
    for device, engine, options in qa.devices(["iphone14", "desktop"]):
        browser = getattr(p, engine).launch()
        context = browser.new_context(service_workers="block", **options)
        page = context.new_page()
        for lang in ("", "ru-iast/"):
            tag = f"{device} {lang or 'en/'}"
            got = {}
            for ch in ("brahma-samhita", CID):
                page.goto(f"{BASE}/{lang}{ch}/", wait_until="load")
                page.wait_for_selector(".verse-text", state="attached", timeout=15000)
                got[ch] = page.evaluate(JS)
            g = got[CID]
            check(tag, "f verse numbers 1–16", g["nums"] == ",".join(map(str, range(1, 17))), g["nums"])
            check(tag, "f no «Текст N»/«Text N» text", not g["text"])
            check(tag, "f computed number style = Брахма-самхита (= Ямунаштака)", g["style"] == got["brahma-samhita"]["style"], (g["style"], got["brahma-samhita"]["style"]))
            check(tag, "f number centred above the verse", g["above"] and g["centred"], g)
            check(tag, "f 16 verses on the page; «пословно» button on each", g["verses"] == 16 and g["wbwButtons"] >= 16, (g["verses"], g["wbwButtons"]))
        context.close()
        browser.close()
print(f"A264: {sum(results)}/{len(results)} PASS", flush=True)
sys.exit(0 if results and all(results) else 1)
