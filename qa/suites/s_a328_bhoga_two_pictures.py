"""A328 — Satkirti msg 13022 (01.01.2027, balss), burtiski:
«Первая картинка у нас уже в книге есть. Это предложение бхоги. Но ты возьми ту картинку, замени на эту. Мы там немножко доделали её. И вторая картинка —
это там, где уже идёт предложение и мы окропляем подношение водичкой из раковины. Там есть такое действие. Туда нужно поставить эту картинку. Пришли мне скриншот.»
7. nodaļa «Предложение бхоги», 7.5 «bhoga-procedure»:
 1. esošais image-row (aiz «Держите правую руку над подношением…», A305c) — attēls aizstāts ar Rasamritas pabeigto zīmējumu «руки над подношением»:
    jauns faila nosaukums bhoga/gesture-7-hands-over-bhoga-v2.jpg (jauns webp hash → kešs nerāda veco); paraksts un alt NEMAINĪTI; vecie faili izņemti;
 2. jauns image-row ar zīmējumu «раковина и колокольчик» (bhoga/gesture-8-conch-sprinkle.jpg): TŪLĪT aiz soļa «Пуджари наматывает брахманский шнур… окропляет подношение…»,
    tā mantras un tulkojuma «Я предлагаю эту пищу вместе с листьями туласи и водой», PIRMS «Держите правую руку…»; mantra no ievada «произнесите:» neatrauta.
    Paraksts RU «окропите подношение водой из раковины», alt RU «Пуджари окропляет подношение водой из раковины»;
    EN paraksts «sprinkle the offering with water from the conch», alt «The pūjārī sprinkles the offering with water from the conch»; ru-iast = tas pats RU teksts.
S msg 13059 (01.01.2027, balss), burtiski: «Это же этот процесс происходит одновременно с колокольчиком. Правильно ты заметил, надо дописать обязательно. … И там где-то надо
написать, что он одновременно звонит в колокольчик.» .
S msg 13062 (01.01.2027, balss), burtiski: «берёт маленькую раковину с водой … Звоня в колокольчик, окропляет подношение несколькими каплями. Это правильно … Не надо там зачерпывать
ложечкой воду из панча-патры, слишком много … А это уже он пусть сам решает» → «…(шанкху) с водой и, звоня в колокольчик, окропляет подношение несколькими каплями».
Nekāds cits teksts nemainīts (ne soļu skaits, ne pārējie bloki).
Ar adresi (http://…) — papildus pārlūkā: abi attēli ielādējas (iPhone 14 / Pixel 7 / iPad / dators), secība lapā, paraksti redzami. Druka: print_html satur abus attēlus.
# tehniskais slieksnis Lipikāra, nav S noteikums: bloki meklēti pēc apakšnodaļas id (bhoga-procedure) un teksta sākuma.
usage: python s_a328_bhoga_two_pictures.py [base-url]   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 and sys.argv[1].startswith("http") else None
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else json.dumps(info, ensure_ascii=False)[:300]}".rstrip(), flush=True)


N7 = "bhoga/gesture-7-hands-over-bhoga-v2.jpg"
N8 = "bhoga/gesture-8-conch-sprinkle.jpg"
OLD7 = "bhoga/gesture-7-hands-over-bhoga.jpg"
# (fails, soļa sākums, tulkojuma teksts, nākamā instrukcija, 08 paraksts, 08 alt, 07 paraksts, 07 alt)
CASES = (
    ("book.ru.json", "Пуджари наматывает брахманский шнур", "«Я предлагаю эту пищу вместе с листьями туласи и водой».", "Держите правую руку над подношением",
     "окропите подношение водой из раковины", "Пуджари окропляет подношение водой из раковины",
     "повторите ⟦гопала-мантру⟧ восемь раз", "Пуджари держит руки над подношением"),
    ("book.ru-iast.json", "Пуджари наматывает брахманский шнур", "«Я предлагаю эту пищу вместе с листьями туласи и водой».", "Держите правую руку над подношением",
     "окропите подношение водой из раковины", "Пуджари окропляет подношение водой из раковины",
     "повторите ⟦гопала-мантру⟧ восемь раз", "Пуджари держит руки над подношением"),
    ("book.json", "The pūjārī winds the brāhmaṇa thread", "“I offer this food together with tulasī leaves and water.”", "Hold your right hand over the offering",
     "sprinkle the offering with water from the conch", "The pūjārī sprinkles the offering with water from the conch",
     "chant the ⟦gopāla-mantra⟧ eight times", "The pūjārī holds his hands over the offering"),
)


def proc(fn):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    sec = [s for s in d["sections"] if s["id"] == "offering-bhoga"][0]
    return json.dumps(d, ensure_ascii=False), [u for u in sec["subsections"] if u["id"] == "bhoga-procedure"][0]["content"]


for fn, start, trans, nxt, cap8, alt8, cap7, alt7 in CASES:
    raw, c = proc(fn)
    i = next((k for k, b in enumerate(c) if b["type"] == "instruction" and b["content"].startswith(start)), -1)
    types = [b["type"] for b in c[i:i + 6]] if i >= 0 else []
    check(fn, "1 secība 7.5: soļš «" + start + "…» → mantra (verse) → tulkojums (text) → image-row → «" + nxt + "…» → image-row",
          types == ["instruction", "verse", "text", "image-row", "instruction", "image-row"], types)
    if i < 0 or types != ["instruction", "verse", "text", "image-row", "instruction", "image-row"]:
        continue
    check(fn, "2 tulkojums «" + trans[:22] + "…» ir tieši pirms jaunā attēla", c[i + 2]["content"] == trans, c[i + 2]["content"])
    check(fn, "2b mantra no ievada «произнесите:» neatrauta (ievads beidzas ar «:», verse seko tūlīt)", c[i]["content"].rstrip().endswith(":"), c[i]["content"][-40:])
    bell = "and, ringing the bell, sprinkles the offering with a few drops." if fn == "book.json" else "с водой и, звоня в колокольчик, окропляет подношение несколькими каплями."
    check(fn, "2c solī ir zvaniņš (S msg 13059)", bell in c[i]["content"], c[i]["content"])
    im8 = c[i + 3]["images"]
    check(fn, "3 jaunais attēls: viens, src", len(im8) == 1 and im8[0]["src"] == N8, im8)
    check(fn, "4 paraksts burtiski (S: «окропляем подношение водичкой из раковины»)", im8[0].get("caption") == cap8, im8[0].get("caption"))
    check(fn, "5 alt burtiski", im8[0].get("alt") == alt8, im8[0].get("alt"))
    check(fn, "6 width/height 1448×1086", (im8[0].get("width"), im8[0].get("height")) == (1448, 1086), im8[0])
    check(fn, "7 nākamā instrukcija «" + nxt + "…» nemainīta (aiz attēla)", c[i + 4]["content"].startswith(nxt), c[i + 4]["content"][:60])
    im7 = c[i + 5]["images"]
    check(fn, "8 esošais attēls aizstāts: src = jaunais nosaukums", len(im7) == 1 and im7[0]["src"] == N7, im7)
    check(fn, "9 paraksts un alt pie tā NEMAINĪTI", im7[0].get("caption") == cap7 and im7[0].get("alt") == alt7, im7[0])
    check(fn, "10 width/height 1448×1086", (im7[0].get("width"), im7[0].get("height")) == (1448, 1086), im7[0])
    check(fn, "11 vecā faila nosaukuma datos nav", OLD7 not in raw, "")
    rows = [b for b in c if b["type"] == "image-row"]
    srcs = [im["src"] for r in rows for im in r["images"]]
    check(fn, "12 7.5: 08 un 07 katrs tieši vienu reizi (7.5 ir vēl viena agrāka rinda — s_a95)", srcs.count(N8) == 1 and srcs.count(N7) == 1, srcs)

wm = json.load(open(os.path.join(ROOT, "lib", "webp-images.json"), encoding="utf-8"))
for n in (N7, N8):
    p, m = os.path.join(ROOT, "public", "media", n), os.path.join(ROOT, "masters", "media", n)
    check(n, "13 public jpg 1448×1086", os.path.exists(p) and Image.open(p).size == (1448, 1086), p)
    check(n, "14 masters jpg", os.path.exists(m), m)
    w = wm.get(n)
    check(n, "15 webp kartē, fails eksistē 1448×1086", bool(w) and os.path.exists(os.path.join(ROOT, "public", "media", w)) and Image.open(os.path.join(ROOT, "public", "media", w)).size == (1448, 1086), w)
left = [f for d in ("public", "masters") for f in os.listdir(os.path.join(ROOT, d, "media", "bhoga")) if f.startswith("gesture-7-hands-over-bhoga") and "-v2" not in f]
check(OLD7, "16 vecie faili (jpg/webp, public + masters) izņemti, kartē un skriptā nav",
      not left and OLD7 not in wm and OLD7 not in open(os.path.join(ROOT, "scripts", "images_webp.py"), encoding="utf-8").read(), left)
check("images_webp.py", "17 abi jaunie attēli ir PICTURES sarakstā", N7 in open(os.path.join(ROOT, "scripts", "images_webp.py"), encoding="utf-8").read() and N8 in open(os.path.join(ROOT, "scripts", "images_webp.py"), encoding="utf-8").read(), "")

# druka / EPUB: tas pats bloka renderētājs; print_html satur abus attēlus pareizā secībā
sys.path.insert(0, os.path.join(ROOT, "scripts", "formats"))
try:
    import build_formats as bf  # noqa: E402
    furl = {k: "file:///x" for k in bf.FONT_FILES}   # fonti HTML tekstam nav vajadzīgi (tikai URL atslēgas)
    for lang, cap8, cap7 in (("ru-iast", "окропите подношение водой из раковины", "повторите"), ("en", "sprinkle the offering with water from the conch", "chant the")):
        ed = bf.Edition(lang)
        h = bf.print_html(ed, furl)
        p8, p7 = h.find("gesture-8-conch-sprinkle.jpg"), h.find("gesture-7-hands-over-bhoga-v2.jpg")
        check("druka " + lang, "18 drukas HTML: abi attēli ir, 08 pirms 07, katrs vienreiz", p8 > 0 and p7 > p8 and h.count("gesture-8-conch-sprinkle.jpg") == 1 and h.count("gesture-7-hands-over-bhoga-v2.jpg") == 1, (p8, p7))
        check("druka " + lang, "19 paraksti drukā", ("<figcaption>" + cap8) in h and ("<figcaption>" + cap7) in h, "")
        check("druka " + lang, "20 veco nosaukumu drukā nav", OLD7 not in h, "")
        k = h.find("gesture-8-conch-sprinkle.jpg")
        seg = h[max(0, k - 200):k]
        check("druka " + lang, "21 drukā: 08 rinda ir viens attēls centrā (imr n1), pirms tās tulkojums (ne instrukcija)", k > 0 and 'class="imr n1"' in seg, seg[-120:])
except Exception as e:  # noqa: BLE001
    check("druka", "18-21 print_html", False, repr(e))

_bf = open(os.path.join(ROOT, "scripts", "formats", "build_formats.py"), encoding="utf-8").read()
_pc = _bf[_bf.index('PRINT_CSS = """'):]
check("build_formats.py", "29 druka: 7.5 attēli 60 mm tikai PRINT_CSS (≥75 % no 78 mm = 58,5 mm; lietotne/EPUB paliek 78 mm BASE_CSS)",
      ".imr.n1 .imr-i { width: 60mm; }" in _pc[:400] and ".imr.n1 .imr-i { width: 78mm; }" in _bf[:_bf.index('PRINT_CSS = """')], "")  # tehniskais slieksnis Lipikāra (koordinators), nav S noteikums

if BASE:
    sys.path.insert(0, os.path.join(ROOT, "qa", "lib"))
    import qa  # noqa: E402
    from playwright.sync_api import sync_playwright  # noqa: E402
    PROBE = """async () => {
      const mn = document.querySelector('.app-main');
      const find = k => [...document.querySelectorAll('.app-main img')].find(i => (i.currentSrc || i.src).includes(k));
      const out = {};
      for (const [k, key] of [['gesture-8-conch-sprinkle', 'a'], ['gesture-7-hands-over-bhoga-v2', 'b']]) {
        let im = find(k); if (!im) { out[key] = null; continue; }
        im.scrollIntoView({block: 'center'});
        for (let t = 0; t < 40 && !(im.complete && im.naturalWidth > 0); t++) await new Promise(r => setTimeout(r, 150));
        const fig = im.closest('figure'); const row = im.closest('.image-row');
        const b = im.getBoundingClientRect();
        out[key] = {src: (im.currentSrc || im.src).split('/').pop(), ok: im.complete && im.naturalWidth > 0, nw: im.naturalWidth, nh: im.naturalHeight,
          w: Math.round(b.width), h: Math.round(b.height), vw: innerWidth, cap: fig ? (fig.querySelector('figcaption') || {}).textContent : null,
          alt: im.alt, inView: b.left >= -1 && b.right <= innerWidth + 1,
          prev: row && row.previousElementSibling ? row.previousElementSibling.textContent.slice(0, 80) : null,
          next: row && row.nextElementSibling ? row.nextElementSibling.textContent.slice(0, 60) : null,
          top: b.top + (mn ? mn.scrollTop : scrollY)};
      }
      return out; }"""
    with sync_playwright() as p:
        for dev, eng, opts in qa.devices(["iphone14", "pixel7", "ipad-portrait", "desktop"]):
            br = getattr(p, eng).launch()
            try:
                ctx = br.new_context(service_workers="block", locale="ru-RU", **opts)
                ctx.add_init_script("localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');")
                pg = ctx.new_page()
                pg.goto(f"{BASE}/ru-iast/offering-bhoga/", wait_until="domcontentloaded")
                try:
                    pg.wait_for_load_state("networkidle", timeout=20000)
                except Exception:  # noqa: BLE001
                    pass
                pg.wait_for_timeout(1500)
                r = pg.evaluate(PROBE)
                a, b = r.get("a"), r.get("b")
                check(dev, "22 abi attēli atrasti lapā", bool(a) and bool(b), r)
                if a and b:
                    check(dev, "23 08 un 07 ielādējušies (naturalWidth 1448)", a["ok"] and b["ok"] and a["nw"] == 1448 and b["nw"] == 1448, (a, b))
                    check(dev, "24 attēli ietilpst ekrānā (nav horizontāla izbīdīšanās)", a["inView"] and b["inView"], (a["w"], b["w"], a["vw"]))
                    check(dev, "25 secība: 08 virs 07", a["top"] < b["top"], (a["top"], b["top"]))
                    check(dev, "26 paraksti redzami burtiski", a["cap"] == "окропите подношение водой из раковины" and b["cap"] == "повторите гопала-мантру восемь раз", (a["cap"], b["cap"]))
                    check(dev, "27 pirms 08 — tulkojums «…туласи и водой», pēc 08 — «Держите правую руку…»", "туласи и водой" in (a["prev"] or "") and "Держите правую руку" in (a["next"] or ""), (a["prev"], a["next"]))
                    check(dev, "28 alt", a["alt"] == "Пуджари окропляет подношение водой из раковины" and b["alt"] == "Пуджари держит руки над подношением", (a["alt"], b["alt"]))
                ctx.close()
            except Exception as e:  # noqa: BLE001
                check(dev, "EXCEPTION", False, repr(e))
            br.close()

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
