"""A306 + A307 — Satkirti 31.12.2026, burtiski:
msg 12544: «ещё одно окошечко добавить, которое включает в себя обобщение всех цитат, ну, литературный пересказ. Эти окошка остаются,
            только их переименовать на „Цитаты Гурудева“. А вот это окошко, которое тоже должно быть в начале самой главы, его назвать „Настроение Гурудева“».
msg 12568: «Просто в начале главы должно быть всегда настроение Гурудева, то есть литературный пересказ. А вот это окошко уже, цитата Гурудева,
            она должна автоматически переходить на какую-то подглаву».
msg 12574: (uz L priekšlikumu «цитаты в подглаве по смыслу») «Всё, полностью согласен… тебе задание на ночь».
Runa ir par LIETOTNI (telefons, iPad); druka un EPUB nemainās.

Pieņemšana (S vārdi → pārbaude; valodas en un ru-iast):
 1. 7. («offering-bhoga») un 9. («maha-abhiseka») nodaļas sākumā ir VIENS logs «Настроение Гурудева» / «Gurudev's mood» bez skaitļa; logā tikai pārstāsta
    rindkopas (burtiski), bez «Слова Гурудева», bez numuriem, bez avota rindas; galvā — nodaļas virsraksts. RU pārstāsts = S apstiprinātais teksts (sha256).
 2. Nodaļu sākuma citāti pāriet uz apakšnodaļām pēc satura (S 12574): 7.4 «guru-ceremony» = 2, 7.5 «bhoga-procedure» = 2, 7.7 «maha-prasad-distribution» = 4,
    9.3 «abhiseka-bathing» = 5; pārceltie citāti — pirms jau esošajiem, nodaļas sākuma secībā; neviens citāta teksts nav pazudis.
 3. Visi pārējie citātu logi visā lietotnē: «Цитаты Гурудева · N» / «Gurudev's quotes · N» (skaits un vieta kā datos).
 4. Poga ietilpst vienā rindā 360, 412 un 820 px.
 5. Lietotāja jau saglabātie izcēlumi vecajā (nodaļas sākuma) citātu logā parādās jaunajā vietā; jauni izcēlumi — pārstāsta logā un citātu logos.
usage: python s_a306_mood_retelling.py <base-url>   (krīt pirms uz dzīvās grāmatas, iet pēc uz būves); devices: QA_DEVICES
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
LANGS = [l for l in ("en", "ru-iast") if l in qa.ACTIVE_LANGS] or ["en", "ru-iast"]
BOOK_FILE = {"en": "book.json", "ru-iast": "book.ru-iast.json"}
RETELL_NAME = {"en": "Gurudev's mood", "ru-iast": "Настроение Гурудева"}      # S 12544
QUOTES_NAME = {"en": "Gurudev's quotes", "ru-iast": "Цитаты Гурудева"}          # S 12544
WORDS_LABEL = {"en": "Gurudev's words", "ru-iast": "Слова Гурудева"}
# S 12574: the chapter-start quotes of 7 and 9 go to these subsections (quote number in the old window → subsection id)
MOVES = {
    "offering-bhoga": ["guru-ceremony", "bhoga-procedure", "bhoga-procedure", "maha-prasad-distribution"],
    "maha-abhiseka": ["abhiseka-bathing"] * 4,
}
# A306 addition (coordinator, S 12582/12589/12592): the mechanism is general — the chapters tested are the ones in the app's map (lib/moodApp.mjs) and
# in the retelling files (data/pereskaz.<lang>.json); a target "end" = the end of the chapter (after all its text).
import subprocess  # noqa: E402
_m = subprocess.run(["node", "--input-type=module", "-e", "import {MOOD_MAP} from '" + os.path.join(os.path.dirname(qa.DATA), "lib", "moodApp.mjs") + "'; console.log(JSON.stringify(MOOD_MAP))"],
                    capture_output=True, text=True, timeout=60)
APP_MAP = json.loads(_m.stdout)
for _k, _v in MOVES.items():   # the S 12574 placement of 7 and 9 stays fixed in this test
    assert APP_MAP.get(_k) == _v, f"lib/moodApp.mjs map of {_k} differs from S 12574: {APP_MAP.get(_k)}"
HL_CASES = {"offering-bhoga": [(0, "guru-ceremony", 0), (1, "bhoga-procedure", 0), (2, "bhoga-procedure", 1), (3, "maha-prasad-distribution", 0)],
            "maha-abhiseka": [(1, "abhiseka-bathing", 1)]}
EXPECT_COUNT = {("offering-bhoga", "guru-ceremony"): 2, ("offering-bhoga", "bhoga-procedure"): 2, ("offering-bhoga", "maha-prasad-distribution"): 5,
                ("maha-abhiseka", "abhiseka-bathing"): 5}   # S 12574 / task: 7.4 = 2, 7.5 = 2, 7.7 = 5 (A322, S 12872: +CA 452; was 4), 9.3 = 5
RETELL_SHA = {  # sha256 of "\n".join(paragraphs): the texts S approved (7: A295 sample msg 12206; 9: A307 pereskaz9.md)
    "offering-bhoga": "63cde8717f8e04e9026f5d4d5c7a419a950a14666efc9fd3acb8a478a256c789",   # A322 (S 12875 «Годится, маха прасад»): 7th paragraph + sentence «Маха-прасад — нектар уст Кришны… ему служат.» (was 349f6c1a…)   # A294c (S 12738): «махапрасад» → «маха-прасад» in 3 places, the only change to 4d3ffbdc…; A314 changed nothing here
    "maha-abhiseka": "feabe9e4607be65d5d8f976077279f8ad6c37e925440ce7951ee890c0e8fd09f",
}
res = []


def chk(dev, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {'' if ok else json.dumps(info, ensure_ascii=False)[:500]}", flush=True)


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


# General mechanism (coordinator, S 12582/12589/12592): shapes of chapters that are not in the map yet — tried on synthetic chapters
_u = subprocess.run(["node", "--input-type=module", "-e", """
import {applyMoodApp} from '""" + os.path.join(os.path.dirname(qa.DATA), "lib", "moodApp.mjs") + """';
const q = (n) => ({type: 'mood', quote: 'q' + n, more: [{quote: 'q' + (n + 1)}]});
const noSubs = {id: 'x', content: [q(1), {type: 'text', content: 'T'}], subsections: []};
const withSubs = {id: 'y', content: [q(1)], subsections: [{id: 'a', content: [{type: 'text', content: 'A'}]}, {id: 'b', content: [{type: 'text', content: 'B'}]}]};
const onlySubs = {id: 'z', content: [{type: 'text', content: 'T'}], subsections: [{id: 'a', content: [q(5)]}]};
const o = {
  end: applyMoodApp(noSubs, ['p1'], ['end', 'end']),
  endSub: applyMoodApp(withSubs, undefined, ['a', 'end']),
  retellOnly: applyMoodApp(onlySubs, ['p1']),
  none: applyMoodApp(onlySubs, undefined),
  keep: applyMoodApp(withSubs, ['p1']),
};
console.log(JSON.stringify(o));"""], capture_output=True, text=True, timeout=60)
U = json.loads(_u.stdout)
chk("unit", "chapter without subsections, target «end»: quotes after all the text, retelling first", [b["type"] for b in U["end"]["content"]] == ["mood", "text", "mood"] and U["end"]["content"][0].get("retell") == ["p1"] and U["end"]["content"][2].get("msub") == "end" and len(U["end"]["content"][2]["more"]) == 1, U["end"])
chk("unit", "chapter with subsections: «end» = the end of the last subsection, the other quote in its subsection", U["endSub"]["subsections"][1]["content"][-1].get("msub") == "end" and U["endSub"]["subsections"][0]["content"][0].get("quote") == "q1" and not any(b.get("type") == "mood" for b in U["endSub"]["content"]), U["endSub"])
chk("unit", "chapter without chapter-start quotes gets the retelling window first; its subsection quotes stay", U["retellOnly"]["content"][0].get("retell") == ["p1"] and U["retellOnly"]["subsections"][0]["content"][0]["quote"] == "q5", U["retellOnly"])
chk("unit", "no retelling entry and no map: the chapter is unchanged", U["none"] == {"id": "z", "content": [{"type": "text", "content": "T"}], "subsections": [{"id": "a", "content": [{"type": "mood", "quote": "q5", "more": [{"quote": "q6"}]}]}]}, U["none"])
chk("unit", "retelling but no map: the chapter-start quotes stay after the retelling", [b.get("retell") and "r" or b["type"] for b in U["keep"]["content"]] == ["r", "mood"], U["keep"]["content"])


# S 12544 «переименовать на „Цитаты Гурудева“»: the book's own text that sends the reader to the quotes («см. «Настроение Гурудева»») names the new window
_r = subprocess.run(["node", "--input-type=module", "-e", """
import fs from 'node:fs';
import {applyMoodApp} from '""" + os.path.join(os.path.dirname(qa.DATA), "lib", "moodApp.mjs") + """';
const out = {};
for (const f of ['book.json', 'book.ru-iast.json']) {
  const walk = (s) => [s.content ?? [], ...(s.subsections ?? []).map((u) => u.content ?? [])].flat().filter((b) => b.type !== 'mood' && b.type !== 'verse');
  const n = (ss, re) => ss.flatMap(walk).filter((b) => re.test(JSON.stringify(b))).length;
  const raw = JSON.parse(fs.readFileSync('""" + qa.DATA + """/' + f)).sections, app = raw.map((s) => applyMoodApp(s, undefined));
  const old = /«Настроени[ея] Гурудева»|Gurudev['’]s Mood/, now = /«Цитат(ы|ах) Гурудева»|Gurudev’s quotes/;
  out[f] = [n(raw, old), n(app, old), n(app, now)];
}
console.log(JSON.stringify(out));"""], capture_output=True, text=True, timeout=60)
for _f, (_was, _left, _new) in json.loads(_r.stdout).items():
    chk("unit", f"{_f}: every reference in the text to the quotes window has the new name", _was > 0 and _left == 0 and _new >= _was, [_was, _left, _new])

BOOKS = {l: json.load(open(os.path.join(qa.DATA, BOOK_FILE[l]), encoding="utf-8")) for l in LANGS}
PERESK_RU = json.load(open(os.path.join(qa.DATA, "pereskaz.ru.json"), encoding="utf-8"))["sections"]
PERESK_EN_PATH = os.path.join(qa.DATA, "pereskaz.en.json")
PERESK_EN = json.load(open(PERESK_EN_PATH, encoding="utf-8"))["sections"] if os.path.exists(PERESK_EN_PATH) else {}


def quote_text(q):
    return norm(q.get("translation") or q.get("quote") or "")


def moods(node):
    """The quotes of the node's first mood block: [main, *more]."""
    for b in node.get("content", []):
        if b.get("type") == "mood":
            return [b] + list(b.get("more", []))
    return []


def sec(lang, sid):
    return next(s for s in BOOKS[lang]["sections"] if s["id"] == sid)


def url(lang, sid):
    return f"{BASE}/{sid}/" if lang == "en" else f"{BASE}/{lang}/{sid}/"


def retell_ids(lang):
    f = {"en": "pereskaz.en.json", "ru-iast": "pereskaz.ru.json"}[lang]
    pth = os.path.join(qa.DATA, f)
    return set(json.load(open(pth, encoding="utf-8"))["sections"]) if os.path.exists(pth) else set()


def tested_ids(lang):
    return [s["id"] for s in BOOKS[lang]["sections"] if s["id"] in APP_MAP or s["id"] in retell_ids(lang)]


def expected_windows(lang, sid):
    """The windows of the chapter as the app must show them, in page order: [(place, [quote texts] or None for the retelling)];
    place = subsection id, '' = chapter level (start, or the end of a chapter without subsections)."""
    s = sec(lang, sid)
    out = [("", None)] if sid in retell_ids(lang) else []
    top = moods(s) if s.get("content") and s["content"][0].get("type") == "mood" else []
    mp = APP_MAP.get(sid)
    subs = s.get("subsections", [])
    if not (mp and top and len(mp) == len(top) and all(t == "end" or any(u["id"] == t for u in subs) for t in mp)):
        out += [("", [quote_text(q) for q in top])] if top else []
        out += [(u["id"], [quote_text(q) for q in moods(u)]) for u in subs if moods(u)]
        return out
    for u in subs:
        moved = [top[i] for i, t in enumerate(mp) if t == u["id"]]
        own = moods(u)
        if moved or own:
            out.append((u["id"], [quote_text(q) for q in moved + own]))
    ends = [quote_text(top[i]) for i, t in enumerate(mp) if t == "end"]
    if ends:
        out.append((subs[-1]["id"] if subs else "", ends))   # after all the text: the last subsection's end, or the chapter's end
    return out


PAGE_WINDOWS = """() => [...document.querySelectorAll('.app-main .mood-toggle')].map(b => ({
  sub: (b.closest('section[data-subsection]') || {}).id || '', text: b.textContent.replace(/\\s+/g, ' ').trim() }))"""
ONE_LINE = """(el) => {
  const tops = new Set(); const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) { if (!n.data.trim()) continue; const r = document.createRange(); r.selectNodeContents(n);
    for (const q of r.getClientRects()) if (q.width > 0) tops.add(Math.round(q.top / 3)); }
  const b = el.getBoundingClientRect();
  return { lines: tops.size, fits: el.scrollWidth <= el.clientWidth + 1, right: b.right, vw: window.innerWidth }; }"""
DIALOG = """() => { const d = document.querySelector('.mood-dialog'); if (!d) return null;
  return { label: (d.querySelector('.mood-dialog-head .mood-label') || {}).textContent || '', title: (d.querySelector('.mood-dialog-head h2') || {}).textContent || '',
    nums: d.querySelectorAll('.mood-num').length, sources: d.querySelectorAll('.mood-source').length,
    words: [...d.querySelectorAll('.mood-scroll .mood-label')].map(x => x.textContent),
    quotes: [...d.querySelectorAll('.mood-quote')].map(q => q.innerText),
    retell: [...d.querySelectorAll('.mood-retell p')].map(p => p.textContent), text: d.innerText }; }"""
STORE = "() => { try { return JSON.parse(localStorage.getItem('ap.highlights') || 'null'); } catch (e) { return null; } }"
HLSIZE = "() => { let n = 0; for (const k of [0, 1, 2, 3, 4, 'nc']) { const h = CSS.highlights && CSS.highlights.get('hl-' + k); if (h) n += h.size; } return n; }"
SELECT_IN_WINDOW = """(n) => { const q = document.querySelectorAll('.mood-overlay .mood-quote')[n]; if (!q) return null;
  q.scrollIntoView({block: 'center'}); const p = q.querySelector('p'); const node = p.firstChild; const ws = [...node.data.matchAll(/\\S+/g)];
  if (ws.length < 6) return null; const s = ws[0].index, e = ws[5].index + ws[5][0].length;
  const r = document.createRange(); r.setStart(node, s); r.setEnd(node, e); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); return node.data.slice(s, e); }"""


def k_of(exp, i):
    """Index among the windows of the same place (several windows may stand at one place: the retelling and the end of a chapter)."""
    return sum(1 for e in exp[:i] if e[0] == exp[i][0])


def open_toggle(pg, sub, k=0):
    """Click the k-th window button inside subsection `sub` ('' = before the first subsection) and wait for the dialog."""
    pg.evaluate("""([sub, k]) => { const all = [...document.querySelectorAll('.app-main .mood-toggle')].filter(b => ((b.closest('section[data-subsection]') || {}).id || '') === sub);
      all[k].scrollIntoView({block: 'center'}); all[k].click(); }""", [sub, k])
    pg.wait_for_selector(".mood-dialog", timeout=5000)
    pg.wait_for_timeout(350)


def close_dialog(pg):
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(300)
    if pg.locator(".mood-dialog").count():
        pg.locator(".mood-close").first.click()
        pg.wait_for_timeout(300)


def new_page(c, lang, sid):
    pg = c.new_page()
    pg.goto(url(lang, sid), wait_until="load")
    pg.wait_for_timeout(900)
    pg.add_style_tag(content="*,*::before,*::after{animation:none!important;transition:none!important}")
    return pg


def toggle_name(lang, n):
    return f"{QUOTES_NAME[lang]} · {n}"


with sync_playwright() as p:
    for di, (dev, eng, o) in enumerate(qa.devices(["pixel7", "iphone14", "ipad-portrait", "desktop"])):   # S 12630: Android, iPhone, iPad, computer
        b = getattr(p, eng).launch()
        c = b.new_context(service_workers="block", locale="ru-RU", **o)
        c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true')}catch(e){}")
        for lang in LANGS:
            ret_ok = True
            for sid in tested_ids(lang):
                tag = f"{lang}/{sid}"
                try:
                    pg = new_page(c, lang, sid)
                    wins = pg.evaluate(PAGE_WINDOWS)
                    exp = expected_windows(lang, sid)
                    # 1 + 2: the windows of the chapter, in page order, with names and numbers
                    exp_page = [(s_, RETELL_NAME[lang] if qs is None else toggle_name(lang, len(qs))) for s_, qs in exp]
                    got_page = [(w["sub"], w["text"]) for w in wins]
                    chk(dev, f"{tag}: logi nodaļā (vieta, nosaukums, skaitlis) = {exp_page}", got_page == exp_page, got_page)
                    has_retell = any(qs is None for _, qs in exp)
                    chk(dev, f"{tag}: «{RETELL_NAME[lang]}» bez skaitļa — {'viens, nodaļas sākumā' if has_retell else 'nav (nodaļai nav pārstāsta)'}",
                        [w for w in wins if RETELL_NAME[lang] in w["text"]] == ([{"sub": "", "text": RETELL_NAME[lang]}] if has_retell else []) and (not has_retell or wins[0]["text"] == RETELL_NAME[lang]), wins)
                    for (sid_, sub_), want in EXPECT_COUNT.items():
                        if sid_ == sid:
                            got = next((len(qs) for s_, qs in exp if s_ == sub_), None)
                            chk(dev, f"{tag}: {sub_} — {want} citāti (S 12574)", got == want, got)
                    # the retelling window
                    if has_retell:
                        open_toggle(pg, "")
                        d = pg.evaluate(DIALOG)
                        title = sec(lang, sid)["title"]
                        chk(dev, f"{tag}: pārstāsta logs — galva «{RETELL_NAME[lang]}» bez skaitļa, virsraksts = nodaļas nosaukums", d and norm(d["label"]) == RETELL_NAME[lang] and norm(d["title"]) == norm(title), d and [d["label"], d["title"]])
                        chk(dev, f"{tag}: pārstāsta logā nav numuru, avota rindas, «{WORDS_LABEL[lang]}»", d and d["nums"] == 0 and d["sources"] == 0 and not d["words"] and WORDS_LABEL[lang] not in d["text"], d and [d["nums"], d["sources"], d["words"]])
                        paras = [norm(x) for x in (d["retell"] if d else [])]
                        if lang == "ru-iast":
                            want = [norm(x) for x in PERESK_RU[sid]["paragraphs"]]
                            chk(dev, f"{tag}: pārstāsta rindkopas logā = data/pereskaz.ru.json burtiski", paras == want and len(paras) > 0, paras[:2])
                            if sid in RETELL_SHA:
                                chk(dev, f"{tag}: RU pārstāsts = S apstiprinātais teksts (sha256)", hashlib.sha256("\n".join(PERESK_RU[sid]["paragraphs"]).encode()).hexdigest() == RETELL_SHA[sid])
                        else:
                            want = [norm(x) for x in PERESK_EN.get(sid, {}).get("paragraphs", [])]
                            ru_n = len(PERESK_RU[sid]["paragraphs"])
                            chk(dev, f"{tag}: EN pārstāsts logā = data/pereskaz.en.json burtiski, tikpat rindkopu kā RU ({ru_n})", paras == want and len(paras) == ru_n, [len(paras), len(want)])
                            chk(dev, f"{tag}: EN pārstāstā nav kirilicas", not re.search("[А-Яа-яЁё]", " ".join(paras)) and len(paras) > 0)
                        close_dialog(pg)
                    # moved quotes: each subsection window has all its quotes, in the order, with the right number on the button and in the head
                    for ei, (s_, qs) in enumerate(exp):
                        if qs is None:
                            continue
                        open_toggle(pg, s_, k_of(exp, ei))
                        d = pg.evaluate(DIALOG)
                        got = [norm(x) for x in d["quotes"]]
                        ok = len(got) == len(qs) and all(g.startswith(w[:60]) for g, w in zip(got, qs))
                        chk(dev, f"{tag} {s_}: logā {len(qs)} citāti, teksti un secība kā datos (pārceltie pirmie)", ok, [len(got), [g[:40] for g in got]])
                        chk(dev, f"{tag} {s_}: galva «{toggle_name(lang, len(qs))}», {len(qs)} numurēti, ir avota rindas", d["nums"] == len(qs) and norm(d["label"]) == toggle_name(lang, len(qs)) and d["sources"] == len(qs), [d["label"], d["nums"], d["sources"]])
                        close_dialog(pg)
                    # one line at the phone widths (S 12544 names are longer than before)
                    widths = {"pixel7": [(360, 780), (412, 915)], "iphone14": [(390, 844)], "ipad-portrait": [(820, 1180)], "desktop": [(1440, 900)]}[dev]   # S 12630
                    for w_, h_ in widths:
                        pg.set_viewport_size({"width": w_, "height": h_})
                        pg.wait_for_timeout(300)
                        bad = []
                        for i in range(pg.locator(".app-main .mood-toggle").count()):
                            t_ = pg.locator(".app-main .mood-toggle").nth(i)
                            t_.scroll_into_view_if_needed()
                            m_ = t_.evaluate(ONE_LINE)
                            if m_["lines"] != 1 or not m_["fits"] or m_["right"] > m_["vw"] + 1:
                                bad.append([t_.inner_text(), m_])
                        chk(dev, f"{tag}: {w_} px — visas pogas vienā rindā un ietilpst ekrānā", not bad, bad)
                    pg.close()
                except Exception as e:  # noqa: BLE001
                    chk(dev, tag, False, "ERR " + str(e)[:300])

            # 3: every other chapter — names, numbers and places as in the data (first device only: 40 pages)
            if di == 0:
                bad = []
                for s in BOOKS[lang]["sections"]:
                    if s["id"] in tested_ids(lang):
                        continue
                    exp = expected_windows(lang, s["id"])
                    if not exp:
                        continue
                    try:
                        pg = new_page(c, lang, s["id"])
                        got = [(w["sub"], w["text"]) for w in pg.evaluate(PAGE_WINDOWS)]
                        want = [(s_, toggle_name(lang, len(qs))) for s_, qs in exp]
                        if got != want:
                            bad.append([s["id"], got, want])
                        pg.close()
                    except Exception as e:  # noqa: BLE001
                        bad.append([s["id"], "ERR " + str(e)[:150]])
                chk(dev, f"{lang}: visās pārējās nodaļās citātu logi «{QUOTES_NAME[lang]} · N», skaits un vieta kā datos", not bad, bad[:3])

        # 5: highlights (phone only)
        if di == 0:
            for lang in LANGS:
                for sid, cases in HL_CASES.items():
                    for old_idx, sub, new_idx in cases:
                        tag = f"{lang}/{sid} izcēlums: vecais citāts {old_idx + 1} → {sub} #{new_idx + 1}"
                        try:
                            ctx = b.new_context(service_workers="block", locale="ru-RU", **o)
                            ctx.add_init_script("try{if(!sessionStorage.getItem('a306seed')){sessionStorage.setItem('a306seed','1');localStorage.removeItem('ap.highlights');}localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true')}catch(e){}")
                            pg = new_page(ctx, lang, sid)
                            open_toggle(pg, sub)
                            txt = pg.evaluate(SELECT_IN_WINDOW, new_idx)
                            pg.wait_for_selector("[data-hl-menu]", state="visible", timeout=4000)
                            pg.locator("[data-hl-menu] [data-hl-color='1']").click()
                            pg.wait_for_timeout(500)
                            st = pg.evaluate(STORE)
                            it = (st or {}).get("items", [])
                            chk(dev, f"{tag}: jauns izcēlums saglabāts ar logu (msub={sub!r}, mood={new_idx}) un uzkrāsots", len(it) == 1 and it[0].get("msub") == sub and it[0].get("mood") == new_idx and pg.evaluate(HLSIZE) == 1, [it, txt])
                            # a highlight stored BEFORE A306 had no msub and counted in the old chapter-start window (mood = old number)
                            it0 = dict(it[0]); it0.pop("msub", None); it0["mood"] = old_idx
                            pg.evaluate("(o) => localStorage.setItem('ap.highlights', JSON.stringify({v: 1, items: [o]}))", it0)
                            pg.reload(wait_until="load")
                            pg.wait_for_timeout(700)
                            open_toggle(pg, sub)
                            pg.wait_for_timeout(500)
                            chk(dev, f"{tag}: vecais (bez msub) izcēlums atrasts jaunajā vietā", pg.evaluate(HLSIZE) == 1, pg.evaluate(HLSIZE))
                            close_dialog(pg)
                            # … and not in another window of the chapter
                            others = [w for w in pg.evaluate(PAGE_WINDOWS) if w["sub"] != sub]
                            leak = 0
                            for w in others:
                                open_toggle(pg, w["sub"])
                                pg.wait_for_timeout(300)
                                leak += pg.evaluate(HLSIZE)
                                close_dialog(pg)
                            chk(dev, f"{tag}: citos logos neparādās", leak == 0, leak)
                            ctx.close()
                        except Exception as e:  # noqa: BLE001
                            chk(dev, tag, False, "ERR " + str(e)[:300])
                    # the retelling window takes highlights too
                    tag = f"{lang}/{sid} izcēlums pārstāsta logā"
                    try:
                        ctx = b.new_context(service_workers="block", locale="ru-RU", **o)
                        ctx.add_init_script("try{if(!sessionStorage.getItem('a306seed')){sessionStorage.setItem('a306seed','1');localStorage.removeItem('ap.highlights');}localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true')}catch(e){}")
                        pg = new_page(ctx, lang, sid)
                        open_toggle(pg, "")
                        txt = pg.evaluate(SELECT_IN_WINDOW, 0)
                        pg.wait_for_selector("[data-hl-menu]", state="visible", timeout=4000)
                        pg.locator("[data-hl-menu] [data-hl-color='2']").click()
                        pg.wait_for_timeout(500)
                        it = (pg.evaluate(STORE) or {}).get("items", [])
                        chk(dev, f"{tag}: saglabāts (msub='retell') un uzkrāsots", len(it) == 1 and it[0].get("msub") == "retell" and pg.evaluate(HLSIZE) == 1, [it, txt])
                        pg.reload(wait_until="load")
                        pg.wait_for_timeout(700)
                        open_toggle(pg, "")
                        pg.wait_for_timeout(500)
                        chk(dev, f"{tag}: pēc pārlādes uzkrāsots no jauna", pg.evaluate(HLSIZE) == 1, pg.evaluate(HLSIZE))
                        ctx.close()
                    except Exception as e:  # noqa: BLE001
                        chk(dev, tag, False, "ERR " + str(e)[:300])
        b.close()

print(f"\n{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
