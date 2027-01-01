"""A212 — «Настроение Гурудева» visā grāmatā: runas nogludināšana (Satkirti msg 9916/9920/9923, 25.12.2026, balss).

«Стандарты» 16 (burtiski, mainīts 25.12.2026):
«Слова Гурудева приводим без пересказа и «коротких выдержек», с указанием источника: лекция, дата, номер, таймкод, ссылка на расшифровку.
В «Настроении Гурудева» устную речь сглаживаем: убираем скобки «(..)» и «[…]», многоточия на месте пауз, оговорки, повторы и обрывки фраз.
Смысл и порядок мыслей не меняем, от себя ничего не добавляем; каждую сглаженную цитату сверяем с лекцией.
Дословный текст остаётся в транскрипте по ссылке.»
S 9916 (balss): «скобки квадратные… многоточия… Гурудев хочет сказать одно, потом перескакивает на другое… его надо как-то сгладить».
S 9920: «Идеально… Все вот эти муды вот таким образом сделай. Только это сделай на ночь».  S 9923: «Да… чтобы оно отражалось в твоей работе» (noteikums 16 + tests VISIEM citātiem, arī turpmākajiem).

Pārbaude: data/book.json (EN), book.ru.json, book.ru-iast.json — KATRS bloks type=mood (galvenais + more), ARĪ turpmākie (tests iet pa visu grāmatu, ne pa sarakstu):
  a) nevienā citātā (EN / RU / ru-iast) nav «(..)», «(...)», «[…]», «[...]», daudzpunktes («…», «..»), taimkoda «[HH:MM:SS]», starpsauciena «Мм?/Hmm?/Mm»,
     atkārtota vārda («очень, очень»; «the the») vai divu vārdu atkārtojuma, aprauta beigu (bez . ! ? » ” ) ") vai sākuma (mazais burts);
  b) pret «было» (qa/suites/s_a212_orig.json): citātu skaits, secība, CA numurs, taimkods, datums, avots, panti (verse) NEMAINĀS;
  c) neko nepievieno: ≥ 85 % jauno vārdformu ir oriģinālā; nesaīsina domu: ≥ 75 % oriģināla vārdu paliek;
  d) RU un ru-iast savstarpēji atbilst (tie paši krievu vārdi; atšķiras tikai sanskrita rakstība);
  e) scripts/moods/moods.json = grāmatu teksts (citādi apply_moods.py atgriež veco).
A211 bloks (prayers-forgiveness) šeit iekļauts (jau nogludināts).
usage: python s_a212_smooth_quotes.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
DATA = os.path.join(ROOT, "data")
ORIG = json.load(open(os.path.join(HERE, "s_a212_orig.json"), encoding="utf-8"))["items"]
FILES = {"en": "book.json", "ru": "book.ru.json", "ru-iast": "book.ru-iast.json"}
res = []

# ---- (a) defekti ----
MARK_RX = [
    ("(..)", re.compile(r"\(\.\.\.?\)|\(\.\?\.\)|\(\^\)")),
    ("[…]", re.compile(r"\[…\]|\[\.\.\.?\]")),
    ("daudzpunkte", re.compile(r"…|\.\.+")),
    ("taimkods tekstā", re.compile(r"\[\d\d:\d\d:\d\d\]")),
    ("Mm?/Hmm?", re.compile(r"\b(?:Mm+|Hmm+|Hm+|Uh+|Um+|Er+|Ah+)\b[?,.!]|\b(?:Мм+|Хмм*|Эм+|Ээ+)\b[?,.!]")),
    ("starpsauciens", re.compile(r"(?:^|[.!?] )(?:Right|Okay|OK|Yes|No|Correct|Good)\?")),
    ("transkripta atzīme", re.compile(r"VERSE NOT FOUND|ПРОВЕРЕН|\(\?\)")),
]
WORD = r"[\w’'ā-ūṁṇṭḍṣśñṅṛḥ]{1,24}"
REPEAT1 = re.compile(r"\b(%s)(?:[,\s—-]+)\1\b" % WORD, re.I | re.U)
REPEAT2 = re.compile(r"\b(%s %s)(?:[,\s—-]+)\1\b" % (WORD, WORD), re.I | re.U)
# nosaukumi/mantras, ko atkārto pēc būtības (nevis runas atkārtojums) — izņēmums, ne noteikums
REPEAT_OK = {"hare", "kṛṣṇa", "rāma", "rādhe", "rādhā", "gaura", "nitāi", "jaya", "govinda", "hari", "bol", "haribol", "хари", "рама", "радхе", "гаура",
             "джая", "говинда", "харибол", "кришна", "радха", "харе"}
# A211 (jau nogludināts un nosūtīts S, f7b003a/05e0e8f) — retoriski atkārtojumi, ko A212 nemaina; Lipikāra izlemj (ziņots Mantrī statusā «šaubas»)
REPEAT_PHRASE_OK = {"и снова и снова", "молитвы — молитвы", "я гопи, я гопи"}
END_OK =re.compile(r"[.!?»”\"')\]]$")
START_BAD = re.compile(r"^[a-zа-яё]", re.U)
# «.»/«?» pēc beigu pēdiņas, piem. «…». / …» — arī OK (END_OK to jau sedz)


# A212 (25.12.2026) — konkrēti izņēmumi (citāta id + iemesls). Likums nav atslābināts: jauns citāts ar tādu pašu «defektu» krīt.
# (a) atkārtojums: (citāta id, atkārtojuma teksts mazajiem burtiem, kā tas parādās defektā) → iemesls
REPEAT_EXC = {
    ("upadesha-sara#2", "krameṇa, krameṇa"): "sanskrita vārds, ko lektors apzināti atkārto, skaidrojot pantu (krameṇa = pa posmiem)",
    ("upadesha-sara#2", "krameṇa — krameṇa"): "tas pats ru-iast tulkojumā",
    ("applying-tilaka#4", "rādhikā, rādhikā"): "retorisks atkārtojums — «vienmēr Rādhikā, Rādhikā, Rādhikā» (Noteikums 16: retoriski atkārtojumi paliek)",
    ("applying-tilaka#4", "радхика, радхика"): "tas pats RU",
    ("vigraha-service-for-all#0", "it, it"): "gramatiski pareizi: «when you offer it, it's free»",
    ("vigraha-service-for-all#0", "это, это"): "gramatiski pareizi: «когда вы предлагаете это, это бесплатно»",
    ("vigraha-tota-gopinatha#0", "словно ганга, словно ганга"): "lektora salīdzinājums ar atkārtojumu («как Ганга, как Ганга» — asaru straume)",
    ("waking-the-lord#1", "слуги слуги"): "dāsa-dāsānudāsa = «слуга слуги слуги» (trīs pakāpes, nav atkārtojums)",
    ("atma-dhyana#0", "слуги слуги"): "dāsa-dāsānudāsa = «слуга слуги слуги»",
    ("arcana-sri-guru#1", "слуги слуги"): "dāsa-dāsānudāsa = «слуга слуги слуги»",
    ("waking-the-lord#3", "his mercy, his mercy"): "retorisks akcents «by his mercy, his mercy will awaken» (S noteikums 16: nemaina domu; skat. Mantrī šaubas)",
    ("waking-the-lord#4", "śrī śrī"): "Dievību pāra nosaukums «Śrī Śrī Rādhā-Śyāmasundara»",
    ("waking-the-lord#4", "шри шри"): "Dievību pāra nosaukums «Шри Шри»",
    ("rupa-gosvami-festival#2", "śrī śrī"): "Dievību pāra nosaukums «Śrī Śrī Rādhā-Gopīnātha»",
    ("rupa-gosvami-festival#2", "шри шри"): "Dievību pāra nosaukums «Шри Шри»",
    ("raja-bhoga-offering#1", "you, you"): "gramatiski pareizi: «offering one light to You, You offer some light to me» (divi teikumi)",
    ("tulasi-arati#2", "expansion of expansion of"): "«expansion of an expansion» — lektora formulējums, nozīme: paplašinājuma paplašinājums",
    ("maha-prasad-distribution#3", "it, it"): "gramatiski pareizi: «You cannot even see it, it's looking at you» (divi teikuma daļas; A322, S 12872)",
    ("worship-sixteen-articles#0", "it, it"): "gramatiski pareizi: «why you're doing it, it will also not…»",
    ("arcana-sri-guru#0", "by permission, by permission"): "retorisks akcents «by permission, by permission only»",
    ("brahmacari-sannyasi-vows#0", "no, no"): "citētas iebildes «Oh no, no, no, our ācāryas…» (tiešā runa)",
    ("brahmacari-sannyasi-vows#0", "нет, нет"): "tas pats RU «О нет, нет, нет»",
    ("offering-maha-prasada#0", "то то"): "gramatiski pareizi: «то, что остаётся… — это уччхишта»",  # S 11470: bijušais #1 pēc pirmā citāta izņemšanas ir #0
    ("offering-bhoga#1", "лист — лист"): "apzīmējums: «лист — лист туласи» (nav atkārtojums)",
    ("major-festivals#1", "дни, дни"): "apzīmējums: «святые дни, дни явления и ухода вайшнавов»",
    ("guru-purnima-festival#0", "день — день"): "apzīmējums: «в этот день — день Его явления»",
    ("sandhya-arati#1", "сияние — сияние"): "apzīmējums: «золотое сияние — сияние Радхарани»",
    ("tulasi-arati#3", "листья, листья"): "apzīmējums: «листья, листья Туласи» (leaves, Tulasī leaves)",
}
# (a) citāts beidzas ar ievadu pantam («Krishna said,» / «Rūpa Gosvāmī said:»), un šī paša citāta bloka verse (BG 9.26 / Vidagdha-mādhava) stāv tieši pēc tā — ievads nav aprauts.
# Pārējie 5 citāti (vigraha-not-idol#0, -fourth-form#0, -diksa#0, -not-symbol#0, -darsana-greed#1) 26.12 saīsināti līdz pēdējam pabeigtajam teikumam (S 9916).
END_EXC = {"vigraha-service-for-all#0", "sandhya-arati#1"}
# (a) «Ah, Gurudeva!» — citēta cita cilvēka izsaukuma tiešā runa, nav lektora starpsauciens
INTERJ_EXC = {"janmastami-nandotsava#2"}
# (c) «nepievieno» slieksnis: «[…]» aizvietots ar lekcijas pantu/rindu (Noteikums 16 / instrukcija p.4) → jauni vārdi ir tieši lekcijas teksts
C_EXC = {
    "waking-the-lord#0": "«[…]» → lekcijas pants uttiṣṭhottiṣṭha… (2 rindas)",
    "atma-dhyana#0": "«[…]» → pants nāhaṁ vipro… (4 rindas)",
    "waking-the-lord#1": "ru-iast: ievietotais pants IAST (nāhaṁ vipro…) pret kirilicas «было»",
    "worship-sixteen-articles#0": "S 11475 (A267): «подношение» → «предложение» (В предложение / Поэтому предложение / медитацией…) — locījumu maiņa pēc S noteikuma",
}
# (d) ru ↔ ru-iast: ru pants kirilicā, ru-iast — IAST (tā tam jābūt)
D_EXC = {"waking-the-lord#0": "pants uttiṣṭhottiṣṭha… kirilicā ru / IAST ru-iast"}


def defects(t, key=None):
    out = []
    s = t.strip()
    for name, rx in MARK_RX:
        if rx.search(s):
            if name == "Mm?/Hmm?" and key in INTERJ_EXC:
                continue
            out.append(name)
    for rx in (REPEAT1, REPEAT2):
        for m in rx.finditer(s):
            if (not set(w.lower() for w in m.group(1).split()) <= REPEAT_OK and not m.group(1).isdigit()
                    and m.group(0).lower() not in REPEAT_PHRASE_OK
                    and (key, m.group(0).lower()) not in REPEAT_EXC):
                out.append("atkārtojums «%s»" % m.group(0))
    if not END_OK.search(s) and key not in END_EXC:
        out.append("aprauta beigas")
    if START_BAD.match(s):
        out.append("aprauts sākums")
    return out


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def nodes(book):
    for s in book["sections"]:
        yield s
        for sub in s.get("subsections") or []:
            yield sub


# A95, S msg 10431 (26.12.2026): «Порядок предложения бхоги» pārbūvēta — mood citāti pārvietoti uz jaunajām apakšnodaļām (en, ru, ru-iast).
# Citāti nemainīti, tāpēc tie šeit tiek atpazīti pa VECO atslēgu (apakšnodaļa#№), pēc kuras ir s_a212_orig.json un scripts/moods/moods.json.
# A95q (S msg 10651, 27.12.2026): offering-bhoga bez CA 565 (vecā pozīcija 1) — pozīcijas 1–3 = vecās 2–4; 7.5 bhoga-procedure bez citātiem.
A95_OLD = {("guru-ceremony", 0): ("bhoga-procedure", 0), ("offering-bhoga", 1): ("offering-bhoga", 2), ("offering-bhoga", 2): ("offering-bhoga", 3),
           ("offering-bhoga", 3): ("offering-bhoga", 4),
           ("maha-prasad-distribution", 0): ("bhoga-procedure", 4), ("maha-prasad-distribution", 1): ("maha-prasad-distribution", 0),
           ("maha-prasad-distribution", 2): ("maha-prasad-distribution", 1)}


def moods_of(lang):
    """[(node id, idx, texts dict {quote, source, verse})] — katrs mood bloks, galvenais + more, grāmatas secībā."""
    book = json.load(open(os.path.join(DATA, FILES[lang]), encoding="utf-8"))
    out = []
    for n in nodes(book):
        for b in n["content"]:
            if b.get("type") == "mood":
                for i, q in enumerate([b] + list(b.get("more") or [])):
                    out.append(A95_OLD.get((n["id"], i), (n["id"], i)) + (q,))
    return out


def fields_of(lang, q):
    """[(lauks, teksts, «orig» atslēga)]: EN grāmatā — quote; ru/ru-iast grāmatā — quote (EN oriģināls) UN translation (krieviski)."""
    if lang == "en":
        return [("quote", q["quote"], "en")]
    return [("quote", q["quote"], "en"), ("translation", q["translation"], "ru" if lang == "ru" else "ru_iast")]


def toks(s):
    return re.findall(r"[^\W\d_]+", s.lower(), re.U)


def plain_ru(s):
    """Krievu vārdi bez sanskrita transliterācijas zīmēm un bez latīņu (ru un ru-iast kopīgā daļa)."""
    out = []
    for w in s.split():
        w = w.strip(".,;:!?«»„“”\"'()—-–")
        if re.fullmatch(r"[а-яёА-ЯЁ]+(?:-[а-яёА-ЯЁ]+)*", w) and not re.search(r"[̀-ͯ]", w):
            out.append(w.lower())
    return out


IAST_VERSE = {}


def main():
    IAST_VERSE.update({"%s#%d" % (t, i): q.get("verse") for t, i, q in moods_of("ru-iast")})
    by_key = {x["key"]: x for x in ORIG}
    for lang in ("en", "ru", "ru-iast"):
        items = moods_of(lang)
        exp = [x for x in ORIG if x.get("in_book_" + lang)]
        # (b) struktūra
        check(lang, "b citātu skaits kā «было» (%d)" % len(exp), len(items) == len(exp), "%d" % len(items))
        got_keys = ["%s#%d" % (t, i) for t, i, _ in items]
        exp_keys = [x["key"] for x in exp]
        # A95: citāts 08:08 (vecais bhoga-procedure#4) tagad stāv maha-prasad-distribution sākumā, t.i., pēc citāta CA 1327 (bhoga-procedure#5)
        if "bhoga-procedure#4" in exp_keys and "bhoga-procedure#5" in exp_keys:
            ia, ib = exp_keys.index("bhoga-procedure#4"), exp_keys.index("bhoga-procedure#5")
            exp_keys[ia], exp_keys[ib] = exp_keys[ib], exp_keys[ia]
        check(lang, "b secība (nodaļas un citāta numurs) kā «было»", got_keys == exp_keys,
              "pirmā atšķirība: " + str(next(((a, b) for a, b in zip(got_keys, exp_keys) if a != b), "")))
        for (tid, i, q), k in zip(items, got_keys):
            o = by_key.get(k)
            if o is None:
                continue
            s, so = q.get("source") or {}, (o["source_book"] or {}).get(lang) or {}
            check(lang, f"b {k} CA {o['ca_nr']} {o['timecode']}: avots nemainīts (nr, taimkods, datums, saites)", s == so, f"{s} ≠ {so}")
            check(lang, f"b {k}: pants (verse) nemainīts", q.get("verse") == (o["verse_book"] or {}).get(lang), "")
        # (a) + (c)
        for (tid, i, q), k in zip(items, got_keys):
            o = by_key.get(k)
            for fld, t, okey in fields_of(lang, q):
                d = defects(t, k)
                check(lang, f"a {k} {fld}: nav (..) / […] / daudzpunktes / starpsaucienu / atkārtojumu / apraušanas", not d, "; ".join(d))
                # (a2) 26.12 (S 9916, «Стандарты» 16 «обрывки фраз»): citāts bez sava panta nedrīkst beigties ar ievadu pantam («…it is said,»)
                vs = q.get("verse") or (IAST_VERSE.get(k) if lang == "ru" else None)  # book.ru.json (pāradresācija uz ru-iast) pantu laukus neglabā
                vs = vs if isinstance(vs, list) else ([vs] if vs else [])
                tail = t.strip()[-1:]
                check(lang, f"a2 {k} {fld}: bez sava panta nebeidzas ar , : ;", bool(vs) or tail not in (",", ":", ";"), repr(t.strip()[-50:]))
                if k in END_EXC and fld == "quote":
                    check(lang, f"a2 {k}: ievada pants ir bloka verse un stāv PĒC citāta (place ≠ before)", bool(vs) and all(v.get("place") != "before" for v in vs), "")
                if o is None:
                    continue
                tn, to = toks(t), toks(o[okey])
                known = sum(1 for w in tn if w in set(to)) / max(1, len(tn))
                # tehniskais slieksnis Lipikāra, nav S noteikums: ≥ 85 % vārdformu ir oriģinālā (RU locījuma/rakstības labojumi pieļauti)
                check(lang, f"c {k} {fld}: nepievieno (vārdformu daļa oriģinālā {known:.0%} ≥ 85 %)", known >= 0.85 or k in C_EXC, "%.0f %%" % (known * 100))
                kept = len(tn) / max(1, len(to))
                # tehniskais slieksnis Lipikāra, nav S noteikums: ≥ 75 % oriģināla vārdu skaita (neizmet domas)
                check(lang, f"c {k} {fld}: nesaīsina domu (vārdu skaits {kept:.0%} ≥ 75 %)", kept >= 0.75, "%.0f %%" % (kept * 100))
            if lang != "en":
                en_q = next((x for t2, i2, x in moods_of("en") if (t2, i2) == (tid, i)), None)
                check(lang, f"c {k}: quote (EN) = EN grāmatas quote", en_q is not None and en_q["quote"] == q["quote"], "")
    # (d) RU ↔ ru-iast
    ru, ia = moods_of("ru"), moods_of("ru-iast")
    iad = {"%s#%d" % (t, i): q for t, i, q in ia}
    for t, i, q in ru:
        k = "%s#%d" % (t, i)
        a, b = plain_ru(q["translation"]), plain_ru(iad[k]["translation"]) if k in iad else None
        # tehniskais slieksnis Lipikāra, nav S noteikums: krievu vārdu (bez sanskrita transliterācijas) saraksti sakrīt ≥ 90 %
        if b is None:
            check("ru/ru-iast", f"d {k}: ir abās valodās", False, "nav ru-iast")
            continue
        common = sum(1 for w in a if w in b)
        ratio = common / max(1, max(len(a), len(b)))
        check("ru/ru-iast", f"d {k}: krievu teksts sakrīt ({ratio:.0%} ≥ 90 %)", ratio >= 0.9 or k in D_EXC, "%.0f %%" % (ratio * 100))
    # (e) moods.json = grāmatas
    mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
    for lang in ("en", "ru", "ru-iast"):
        book = json.load(open(os.path.join(DATA, FILES[lang]), encoding="utf-8"))
        node_ids = {n["id"] for n in nodes(book)}
        # A95 (S msg 10431): ieraksts var būt `relocate` (citā apakšnodaļā, ja valodā ir mezgls `when`); vairāki ieraksti vienam mezglam = viens bloks
        # moods.json secībā (pirmais galvenais, pārējie «more») — tieši tā, kā to veido scripts/moods/apply_moods.py
        exp = {}
        for m in mj:
            tgt = m["target"]
            if m.get("skip_when") and m["skip_when"] in node_ids:   # A95q (S msg 10651): citāts šajā valodā nav grāmatā
                continue
            if m.get("relocate") and m["relocate"]["when"] in node_ids:
                tgt = m["relocate"]["target"]
            if tgt not in node_ids:
                continue
            lst = exp.setdefault(tgt, [])
            if not lst:
                lst.append((m["quote"], m["translations"].get(lang)))
                lst += [(a["quote"], a["translation"].get(lang)) for a in m.get("more", [])]
            else:
                lst.append((m["quote"], m["translations"].get(lang)))
        seen = {}
        for n in nodes(book):
            for b in n["content"]:
                if b.get("type") == "mood":
                    for i, q in enumerate([b] + list(b.get("more") or [])):
                        tid = n["id"]
                        e = exp.get(tid, [])
                        if i >= len(e):
                            check(lang, f"e {tid}#{i}: ir moods.json", False, "nav moods.json")
                            continue
                        check(lang, f"e {tid}#{i} quote: moods.json = grāmata", e[i][0] == q["quote"], "moods.json ≠ grāmata")
                        if lang != "en":
                            check(lang, f"e {tid}#{i} translation: moods.json = grāmata", e[i][1] == q["translation"], "moods.json ≠ grāmata")
                    seen[n["id"]] = 1 + len(b.get("more") or [])
        for tid, e in exp.items():
            if tid in seen:
                check(lang, f"e {tid}: citātu skaits moods.json = grāmata ({len(e)})", seen[tid] == len(e), f"{seen[tid]} ≠ {len(e)}")
    print(f"A212: {sum(res)}/{len(res)} PASS", flush=True)
    sys.exit(0 if all(res) else 1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
