"""A234 — Satkirti msg 10651 (27.12.2026), burtiski: «Бхога», «Шрила Гурудев», «Шриман Махапрабху», «асана», «панча-патра»,
«падья», «ачамания», «мантра» — «в текстах это надо убрать, плохо смотрится» (mantras, virsraksti un tabulas pirmā sleja paliek treknrakstā);
msg 10849 (28.12.2026): «Жирные слова убирай везде в текстах, везде по всей книге. И ставь там, где жирное стоит, в названиях предмета или заголовках.»
Pieņemšana (ru-iast; komponents kopīgs visām valodām):
  1) teikumos un rindkopās ⟦…⟧ vārdi (.sa-inline) ir tāds pats svars un krāsa kā apkārtējam tekstam (getComputedStyle), gaišā un nakts tēmā;
  2) treknraksts paliek: mantrām (…namaḥ / svāhā / phaṭ, oṁ…, idaṁ…, citāts ar «…»), saraksta rindas SĀKUMA nosaukumam («**дипа**, лампа…»);
     tajā pašā rindā tālākie ⟦…⟧ ir parasti («**пуджа-патра** для Шри Гурудева»); tabulas šūnas sākuma termins («**niśānta-līlā** — конец ночи», conclusion) trekns.
  3) kartītes «Памятка пуджари» (7.10, 7.11; .checklist): mantras parastā rakstā, 400 — Satkirti msg 12262/12266 (31.12.2026), aizstāj 11364.
Nodaļas: offering-bhoga, daily-duties-brahma-muhurta, daily-deity-schedule, worship-sixteen-articles, main-worship-sixteen-items (tilaka — 1. nodaļas apakšnodaļa).
# tehniskais slieksnis Lipikāra, nav S noteikums: «mantra» tests = regulārā izteiksme zemāk (neatkarīga no koda); rindas sākums = pirms izcēluma
# tajā pašā rindas konteinerā nav teksta.
usage: python s_a234_plain_sanskrit_words.py <base-url>
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
DEVICES = qa.devices(["pixel7"])
CHAPTERS = ["offering-bhoga", "daily-duties-brahma-muhurta", "daily-deity-schedule", "worship-sixteen-articles",
            "main-worship-sixteen-items", "conclusion"]
results = []


def check(dev, name, ok, evidence=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {'' if ok else json.dumps(evidence, ensure_ascii=False)[:900]}", flush=True)


PROBE = r"""() => {
  const MANTRA = /(namaḥ|svāhā|phaṭ|намах̣|сва̄ха̄|пхат̣)$|(…|\.\.\.)$|^(oṁ|ом̇|idaṁ|идам̇|etat|eṣa|eṣā|ete|etāni)(\s|$)/i;
  // Mantras / quotations that stay bold, written out literally (independent of the app code): A234 acceptance 4.
  const QUOTES = new Set(['śrī viṣṇu', 'prabho kṛpayā svāgataṁ kuru', 'jaya oṁ viṣṇupāda', 'kī jaya',
    'Śrī Śrī Guru-Gaurāṅga Gāndharvikā-Giridhārī Śrī Śrī Rādhā-Vinoda-bihārījī kī jaya',
    'мантрой puṣpe puṣpe mahā-puṣpe...', 'панча-патре мантрой gaṅge ca yamune caiva...',
    'cāmara ḍulāye', 'rādhikāra dāsī yadi hoy abhimāna, śīghra milāiba tomāye gokula-kān', 'uṭho, nidrā chāḍi’ uṭha jīva',
    'āvāhayāmi sthāpayāmi prabho kṛpayā svāgataṁ kuru']);
  const out = [];
  for (const e of document.querySelectorAll('.app-main article .sa-inline')) {
    const txt = e.textContent.trim();
    const cs = getComputedStyle(e);
    const par = getComputedStyle(e.parentElement);
    const li = e.closest('li, td, dd, figcaption');
    let lead = false;
    if (li) {
      const box = e.closest('.min-w-0') || li;
      const r = document.createRange(); r.setStart(box, 0); r.setEndBefore(e);
      // 7.9 (A304, msg 12469): the row is a whole sentence «Гаура-мула-мантру всегда произносят…», not a name — plain (msg 10849)
      lead = r.toString().trim() === '' && !/^Гаура-мула-мантру всегда произносят/.test(box.textContent.replace(/­/g, '').replace(/^[\s•]+/, ''));
    }
    const inGrid = !!e.closest('[style*="grid-template-columns"], thead, th');
    const sheet = !!e.closest('.checklist');
    out.push({txt, w: +cs.fontWeight, pw: +par.fontWeight, c: cs.color, pc: par.color, mantra: MANTRA.test(txt) || QUOTES.has(txt), lead, inGrid, sheet});
  }
  return out;
}"""

with sync_playwright() as p:
    for dev, eng, opts in DEVICES:
        b = getattr(p, eng).launch()
        for theme in ("light", "night"):
            for chap in CHAPTERS:
                tag = f"[{chap}] {theme}"
                try:
                    c = b.new_context(service_workers="block", locale="ru-RU", **opts)
                    c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');}catch(e){}")
                    pg = c.new_page()
                    pg.goto(f"{BASE}/ru-iast/{chap}/", wait_until="networkidle")
                    qa.wait_app_ready(pg)
                    pg.wait_for_selector(".app-main article .sa-inline", timeout=30000)
                    if theme == "night":
                        pg.evaluate("document.documentElement.setAttribute('data-reader-theme','night')")
                    pg.wait_for_timeout(500)
                    spans = pg.evaluate(PROBE)
                    plain, bold = [], []
                    sheet = [s for s in spans if s["sheet"]]
                    for s in spans:
                        if s["sheet"]:
                            continue
                        if s["mantra"] or s["lead"]:
                            bold.append(s)
                        elif not s["inGrid"]:
                            plain.append(s)
                    bad_plain = [(s["txt"], s["w"], s["pw"], s["c"], s["pc"]) for s in plain if s["w"] != s["pw"] or s["c"] != s["pc"]]
                    bad_bold = [(s["txt"], s["w"], s["pw"]) for s in bold if not (s["w"] > s["pw"])]
                    check(dev, f"{tag} teikuma vārdi parasti ({len(plain)} vārdi)", len(plain) > 0 and not bad_plain, bad_plain[:6])
                    check(dev, f"{tag} mantras un saraksta sākuma nosaukumi treknrakstā ({len(bold)})", not bad_bold, bad_bold[:6])
                    if chap == "offering-bhoga":
                        bad_sheet = [(s["txt"], s["w"]) for s in sheet if s["w"] != 400]
                        check(dev, f"{tag} «Памятка пуджари»: mantras parastā rakstā ({len(sheet)})", len(sheet) > 0 and not bad_sheet, bad_sheet[:6])
                    c.close()
                except Exception as e:  # noqa: BLE001
                    check(dev, tag, False, f"error: {e}")
        b.close()

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
