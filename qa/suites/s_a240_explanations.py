"""A240 — Satkirti msg 10897 (28.12.2026, balss), burtiski:
«7.8 „Завершение“… заканчивается на „Вымойте тарелки“. Потом делаем дополнительный подраздел 7.9, называется „Пояснения“.
И там пишем: „Упачара“ выделяем… чёрным шрифтом. В скобках на латинице: upacāra. И потом: предмет, который предлагают…
Дальше, как продолжение, идёт первая панча-патра. Не надо там точки. „Первая панча-патра“ — выделенным толстым шрифтом, потому что это тоже
обозначение… вторая, третья… как глоссарий… сейчас оно выглядит слитно. Второе: я читаю в айпаде… „Упачара“, потом оно почему-то сдвигается…
Наверное, написать надо: „Упачара — предмет, который предлагается“, „предмет“ с маленькой буквы, в строчку, и всё.»
Pieņemšana:
  a) offering-bhoga: «concluding-duties» (7.8) beidzas ar «Вымойте тарелки…» (bez tabulas un saraksta); aiz tās apakšnodaļa «explanations» (7.9,
     «Пояснения» / «Explanations») — viens saraksts (bullet-list, marker «none») ar 8 rindām burtiski (ru = ru-iast = RU teksts; en = EN);
  b) pārlūkā 412 px un 820×1180 (iPad): katra rinda — atsevišķa rindkopa vienā plūstošā rindā, visas sākas ar vienu x, bez «•» un atkāpes nobīdes,
     ar atstarpi starp rindkopām; rindas sākuma nosaukums trekns un TEKSTA krāsā (ne brūns), «(upacāra)» un pārējais — parasts; aiz nosaukuma tajā
     pašā rindā seko «(» vai «—»; nakts tēmā nosaukuma krāsa = apkārtējā teksta krāsa.
# tehniskais slieksnis Lipikāra, nav S noteikums: atstarpe starp rindkopām ≥ 6 px; x pielaide 1 px.
usage: python s_a240_explanations.py <base-url>   (bez base-url — tikai dati)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
DATA = os.environ.get("DATA_DIR") or os.path.join(HERE, "..", "..", "data")
results = []

# S msg 11271, 29.12.2026 (A257): «7.9 „Пояснения“: поменять местами панча-патру и висарджана-патру; „Их три“ (без „смотрите ниже“); дальше первая, вторая, третья панча-патра.»
RU = [
    "⟦Упачара⟧ (⟦upacāra⟧) — предмет, который предлагают Господу: асана, вода, цветы, благовония, лампада и другие.",
    "⟦Падья⟧ (⟦pādya⟧) — вода из панча-патры для омовения стоп.",
    "⟦Ачаман⟧ (⟦ācamana⟧) — предварительное ритуальное очищение самого пуджари перед служением, совершаемое с помощью воды из панча-патры.",
    "⟦Висарджана-патра⟧ (⟦visarjana-pātra⟧) — сосуд, куда сливают предложенную воду.",
    "⟦Панча-патра⟧ (⟦pañca-pātra⟧) — сосуд с водой, в которую призваны священные реки (Ганга, Ямуна, Годавари, Сарасвати и другие). Таких сосудов три.",
    "⟦Первая панча-патра⟧ — предназначена для ачамана пуджари и очищения рук. Находится вне пространства алтаря.",
    "⟦Вторая панча-патра⟧ — используется для очищения колокольчика и рук, а также для окропления места поклонения и предметов служения. Находится на алтаре.",
    "⟦Третья панча-патра⟧ — предназначена для предложения Господу и ⟦Гурудеву⟧ воды для омовения стоп (⟦pādya⟧), омовения рта (⟦ācamanīya⟧), а также для совершения других упачар, предусматривающих использование воды. Находится на алтаре.",
]
EN = [
    "⟦Upacāra⟧ — an article offered to the Lord: an āsana, water, flowers, incense, a lamp and other items.",
    "⟦Pādya⟧ — water from the pañca-pātra for washing the feet.",
    "⟦Ācamana⟧ — the pūjārī’s preliminary ritual purification before service, performed with water from the pañca-pātra.",
    "⟦Visarjanīya-pātra⟧ — a vessel into which the offered water is poured.",
    "⟦Pañca-pātra⟧ — a vessel of water into which the sacred rivers are invoked (Gaṅgā, Yamunā, Godāvarī, Sarasvatī and others). There are three.",
    "⟦The first pañca-pātra⟧ — meant for the pūjārī’s ācamana and for cleansing the hands. It is kept outside the altar area.",
    "⟦The second pañca-pātra⟧ — used to cleanse the bell and the hands, and to sprinkle the place of worship and the articles of service. It is kept on the altar.",
    "⟦The third pañca-pātra⟧ — for offering the Lord and ⟦Gurudeva⟧ water for washing the feet (⟦pādya⟧), rinsing the mouth (⟦ācamanīya⟧), and performing other upacāras that involve water. It is kept on the altar.",
]
FILES = [("book.ru.json", RU, "Пояснения"), ("book.ru-iast.json", RU, "Пояснения"), ("book.json", EN, "Explanations")]


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else json.dumps(info, ensure_ascii=False)[:600]}".rstrip(), flush=True)


def find(n, i):
    if isinstance(n, dict):
        if n.get("id") == i and "subsections" in n:
            return n
        for v in n.values():
            r = find(v, i)
            if r:
                return r
    elif isinstance(n, list):
        for v in n:
            r = find(v, i)
            if r:
                return r
    return None


for fn, rows, title in FILES:
    sec = find(json.load(open(os.path.join(DATA, fn), encoding="utf-8")), "offering-bhoga")
    subs = sec["subsections"]
    ids = [u["id"] for u in subs]
    # A259 (S msg 11364/11367, 29.12.2026): aiz 7.9 «explanations» — jauna PĒDĒJĀ apakšnodaļa 7.10 «pujari-sheet» («Памятка пуджари»); «explanations» paliek tūlīt aiz 7.8
    check(fn, "a 7.8 «concluding-duties», tūlīt aiz tās 7.9 «explanations» (A259: pēc tās vēl tikai 7.10 «pujari-sheet»)", ids[-4:] == ["concluding-duties", "explanations", "pujari-sheet", "pujari-sheet-short"], ids)  # A299 (S msg 12305): + 7.11
    cd = [u for u in subs if u["id"] == "concluding-duties"][0]["content"]
    check(fn, "a «concluding-duties»: tikai 5 soļi (instruction), bez tabulas un saraksta", [b["type"] for b in cd] == ["instruction"] * 5, [b["type"] for b in cd])
    check(fn, "a «concluding-duties» beidzas ar «Вымойте тарелки…» / «Wash Kṛṣṇa’s plates…»",
          cd[-1]["content"].startswith("Вымойте тарелки Кришны" if fn != "book.json" else "Wash Kṛṣṇa’s plates"), cd[-1]["content"])
    ex = [u for u in subs if u["id"] == "explanations"]
    if not ex:
        check(fn, "a «explanations» eksistē", False, ids)
        continue
    ex = ex[0]
    check(fn, f"a virsraksts «{title}»", ex["title"] == title, ex["title"])
    check(fn, "a viens bloks — bullet-list, marker «none»", [(b["type"], b.get("marker")) for b in ex["content"]] == [("bullet-list", "none")] or [(b["type"], b.get("marker")) for b in ex["content"]] == [("bullet-list", "none"), ("bullet-list", "dot")], ex["content"])  # A304: + otrs dot saraksts (s_a304)
    got = ex["content"][0]["content"].split("\n") if ex["content"] else []
    check(fn, "a 8 rindas burtiski (S msg 10897)", got == rows, got)

if len(sys.argv) > 1:
    from playwright.sync_api import sync_playwright  # noqa: E402
    import qa  # noqa: E402

    BASE = sys.argv[1].rstrip("/")
    PROBE = r"""() => {
      const h = document.getElementById('explanations');
      if (!h) return {err: 'nav #explanations'};
      const uls = [...document.querySelectorAll('.app-main article ul')].filter(u => h.compareDocumentPosition(u) & Node.DOCUMENT_POSITION_FOLLOWING);
      const ul = uls[0];
      if (!ul) return {err: 'nav ul'};
      const heading = (h.matches('h1,h2,h3,h4') ? h : h.querySelector('h1,h2,h3,h4') || h).innerText.replace(/\s+/g, ' ').trim();
      const rows = [...ul.children].map(li => {
        const lead = li.querySelector('.sa-inline');
        const r = document.createRange(); r.selectNodeContents(li);
        const rect = r.getClientRects()[0];
        const cs = getComputedStyle(li), ls = getComputedStyle(lead), us = getComputedStyle(ul);
        const after = li.textContent.slice(lead.textContent.length).trimStart();
        const before = getComputedStyle(li, '::before').content;
        return {x: rect.left, top: li.getBoundingClientRect().top, bottom: li.getBoundingClientRect().bottom, w: +ls.fontWeight, c: ls.color,
                lc: cs.color, lw: +cs.fontWeight, after: after.slice(0, 2), txt: li.textContent.slice(0, 30), bullet: /[•–]/.test(li.innerText.slice(0, 2)),
                before, ltype: cs.listStyleType, pl: cs.paddingLeft, ml: us.marginLeft, upl: us.paddingLeft,
                nsa: li.querySelectorAll('.sa-inline').length,
                plain: [...li.querySelectorAll('.sa-inline')].slice(1).map(e => [+getComputedStyle(e).fontWeight, getComputedStyle(e).color])};
      });
      return {heading, rows, x: ul.getBoundingClientRect().left, art: ul.closest('article').getBoundingClientRect().left};
    }"""
    with sync_playwright() as p:
        for dev, eng, opts in qa.devices(["pixel7", "ipad-portrait"]):
            b = getattr(p, eng).launch()
            for theme in ("light", "night"):
                tag = f"{dev} {theme}"
                try:
                    c = b.new_context(service_workers="block", locale="ru-RU", **opts)
                    c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');}catch(e){}")
                    pg = c.new_page()
                    pg.goto(f"{BASE}/ru-iast/offering-bhoga/", wait_until="networkidle")
                    qa.wait_app_ready(pg)
                    pg.wait_for_selector("#explanations", state="attached", timeout=30000)
                    if theme == "night":
                        pg.evaluate("document.documentElement.setAttribute('data-reader-theme','night')")
                    pg.evaluate("document.getElementById('explanations').scrollIntoView({block:'start'})")
                    pg.wait_for_timeout(800)
                    d = pg.evaluate(PROBE)
                    if d.get("err"):
                        check(dev, f"{tag} 7.9 atrasts", False, d)
                        continue
                    rows = d["rows"]
                    check(dev, f"{tag} 7.9 virsraksts «Пояснения» (numurs 7.9)", "Пояснения" in d["heading"] and "7.9" in d["heading"], d["heading"])
                    check(dev, f"{tag} 8 rindas", len(rows) == 8, len(rows))
                    xs = [r["x"] for r in rows]
                    check(dev, f"{tag} visas rindas sākas ar vienu x", max(xs) - min(xs) <= 1, xs)
                    check(dev, f"{tag} nav «•»/«–», nav list-style, nav atkāpes nobīdes", not any(r["bullet"] or r["ltype"] != "none" or r["before"] not in ("none", "normal", '""') or r["pl"] != "0px" for r in rows),
                          [(r["bullet"], r["ltype"], r["before"], r["pl"]) for r in rows[:2]])
                    check(dev, f"{tag} sarakstam nav ieļaujuma (ml/pl 0)", all(r["ml"] == "0px" and r["upl"] == "0px" for r in rows), rows[0]["ml"])
                    check(dev, f"{tag} aiz nosaukuma tajā pašā rindā «(» vai «—»", all(r["after"][:1] in ("(", "—") for r in rows), [r["after"] for r in rows])
                    check(dev, f"{tag} nosaukums trekns (≥700) un teksta krāsā (nav brūns)", all(r["w"] >= 700 and r["c"] == r["lc"] for r in rows), [(r["w"], r["c"], r["lc"]) for r in rows[:3]])
                    check(dev, f"{tag} pārējais rindā parasts svars un krāsa (nav treknraksta)", all(r["lw"] < 700 and all(pw < 700 and pc == r["lc"] for pw, pc in r["plain"]) for r in rows),
                          [(r["lw"], r["plain"]) for r in rows[:3]])
                    gaps = [rows[i + 1]["top"] - rows[i]["bottom"] for i in range(len(rows) - 1)]
                    check(dev, f"{tag} atstarpe starp rindkopām ≥ 6 px", all(g >= 6 for g in gaps), gaps)
                    c.close()
                except Exception as e:  # noqa: BLE001
                    check(dev, tag, False, f"error: {e}")
            b.close()

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
