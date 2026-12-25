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


def defects(t):
    out = []
    s = t.strip()
    for name, rx in MARK_RX:
        if rx.search(s):
            out.append(name)
    for rx in (REPEAT1, REPEAT2):
        for m in rx.finditer(s):
            if (not set(w.lower() for w in m.group(1).split()) <= REPEAT_OK and not m.group(1).isdigit()
                    and m.group(0).lower() not in REPEAT_PHRASE_OK):
                out.append("atkārtojums «%s»" % m.group(0))
    if not END_OK.search(s):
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


def moods_of(lang):
    """[(node id, idx, texts dict {quote, source, verse})] — katrs mood bloks, galvenais + more, grāmatas secībā."""
    book = json.load(open(os.path.join(DATA, FILES[lang]), encoding="utf-8"))
    out = []
    for n in nodes(book):
        for b in n["content"]:
            if b.get("type") == "mood":
                for i, q in enumerate([b] + list(b.get("more") or [])):
                    out.append((n["id"], i, q))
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


def main():
    by_key = {x["key"]: x for x in ORIG}
    for lang in ("en", "ru", "ru-iast"):
        items = moods_of(lang)
        exp = [x for x in ORIG if x.get("in_book_" + lang)]
        # (b) struktūra
        check(lang, "b citātu skaits kā «было» (%d)" % len(exp), len(items) == len(exp), "%d" % len(items))
        got_keys = ["%s#%d" % (t, i) for t, i, _ in items]
        check(lang, "b secība (nodaļas un citāta numurs) kā «было»", got_keys == [x["key"] for x in exp],
              "pirmā atšķirība: " + str(next(((a, b) for a, b in zip(got_keys, [x["key"] for x in exp]) if a != b), "")))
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
                d = defects(t)
                check(lang, f"a {k} {fld}: nav (..) / […] / daudzpunktes / starpsaucienu / atkārtojumu / apraušanas", not d, "; ".join(d))
                if o is None:
                    continue
                tn, to = toks(t), toks(o[okey])
                known = sum(1 for w in tn if w in set(to)) / max(1, len(tn))
                # tehniskais slieksnis Lipikāra, nav S noteikums: ≥ 85 % vārdformu ir oriģinālā (RU locījuma/rakstības labojumi pieļauti)
                check(lang, f"c {k} {fld}: nepievieno (vārdformu daļa oriģinālā {known:.0%} ≥ 85 %)", known >= 0.85, "%.0f %%" % (known * 100))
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
        check("ru/ru-iast", f"d {k}: krievu teksts sakrīt ({ratio:.0%} ≥ 90 %)", ratio >= 0.9, "%.0f %%" % (ratio * 100))
    # (e) moods.json = grāmatas
    mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
    mby = {m["target"]: m for m in mj}
    for lang in ("en", "ru", "ru-iast"):
        for tid, i, q in moods_of(lang):
            m = mby.get(tid)
            if m is None:
                check(lang, f"e {tid}#{i}: ir moods.json", False, "nav moods.json")
                continue
            e = ([m] + list(m.get("more") or []))[i]
            check(lang, f"e {tid}#{i} quote: moods.json = grāmata", e["quote"] == q["quote"], "moods.json ≠ grāmata")
            if lang != "en":
                mt = m["translations"][lang] if i == 0 else e["translation"][lang]
                check(lang, f"e {tid}#{i} translation: moods.json = grāmata", mt == q["translation"], "moods.json ≠ grāmata")
    print(f"A212: {sum(res)}/{len(res)} PASS", flush=True)
    sys.exit(0 if all(res) else 1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
