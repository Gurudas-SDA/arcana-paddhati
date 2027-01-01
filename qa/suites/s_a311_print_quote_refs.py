#!/usr/bin/env python3
"""A311 — nakts audits 01.01.2027, A311 (tehnisks, nav S noteikums): drukas PDF un EPUB (ru-iast un en) tekstā atsauces «см. «Настроение Гурудева»»
12.–14. nodaļā (ievada «в «Настроении Гурудева»» arī) ved uz logu, kura drukā un EPUB NAV: tur ir rāmis «Слова Гурудева» (EN “Gurudev's words”)
un pielikums «Цитаты Гурудева — все варианты» (EN “Gurudev's words — all quotes”). Lietotnē atsauces jau pareizas (1d6d9e6, A306c, S 12544).
Kritērijs (neatkarīgs no būves koda — tiek lasīta ĪSTĀ izvade): katra atsauce uz citātu logu
  (1) nenosauc veco nosaukumu «Настроение Гурудева» / “Gurudev's Mood” nevienā formā (arī pielikuma ievadā);
  (2) nosauc tikai to, kas tajā pašā formātā un režīmā tiešām ir: rāmi (nodaļā ir rāmis ar šo uzrakstu) un/vai pielikumu (izvadē ir pielikums ar šādu virsrakstu);
  (3) lekciju numuri, ko atsauce min un kas ir nodaļas rāmī, — rāmis ir nosaukts; kas pielikumā (šīs nodaļas bloku) — pielikums ir nosaukts.
  (4) A311b: nosauktajā vietā ir vismaz viena atsaucē minētā lekcija (rāmis — nodaļas rāmī, pielikums — šīs nodaļas pielikumā); ja neviena minētā lekcija nav
      ne rāmī, ne pielikumā (12.2: № 5589; № 5488, 2888, 8567 nekur) — atsauce nenosauc neko (teikuma daļa izņemta, lekciju numuri un datumi tekstā paliek).
Režīmi (druka, --quotes): current|retell|first|all|none; EPUB — vienmēr current.
# tehniskais slieksnis Lipikāra, nav S noteikums: nav (nav skaitļu sliekšņu).
usage: python s_a311_print_quote_refs.py"""
import html as htmllib
import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {'' if ok else str(info)[:500]}", flush=True)


spec = importlib.util.spec_from_file_location("bf_a311", REPO / "scripts" / "formats" / "build_formats.py")
bf = importlib.util.module_from_spec(spec)
sys.modules["bf_a311"] = bf
spec.loader.exec_module(bf)

OLD = re.compile(r"Настроени[а-яё]*\s+Гурудева|Gurudev['’]s\s+Mood", re.I)
KEY = re.compile(r"(?:см\. |see |дословно в |verbatim in )([^)]*?)(?:\)|\.(?:\s|$))")


def norm(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").replace(" ", " ")).strip()


def text_of(h):
    t = htmllib.unescape(re.sub(r"<[^>]*>", "", re.sub(r"</(?:p|div|li|h\d)>", "\n", h)))
    return t.replace("­", "").replace("⁠", "")   # the print HTML has soft hyphens (A293) and word joiners


def chapters(body):
    """{chapter title text: html} of the chapters; appendix = the part from <section class="ap"> (print: its own section)."""
    out = {}
    for m in re.finditer(r'<section class="chap[^"]*" id="s(\d+)">(.*?)(?=<section class="chap[^"]*" id="s\d+">|<section class="ap"|<div class="ix"|$)', body, re.S):
        h1 = re.search(r"<h1>(.*?)</h1>", m.group(2), re.S)
        if h1:
            out[norm(text_of(h1.group(1)))] = m.group(2)
    return out


def appendix_nrs(appx):
    """{chapter title: set of lecture numbers in the appendix blocks of that chapter}"""
    out = {}
    if not appx:
        return out
    for blk in re.split(r'<div class="ap-block">', appx)[1:]:
        h2 = norm(text_of(re.search(r"<h2>(.*?)</h2>", blk, re.S).group(1)))
        ref = text_of(re.search(r'<p class="ap-ref">(.*?)</p>', blk, re.S).group(1))
        ctx = norm(ref.split(" · ")[0]) if " · " in ref else h2
        out.setdefault(ctx, set()).update(re.findall(r"№\s*(\d+)", text_of(blk)))
    return out


def audit(tag, ed, body, appx):
    """body = html of all chapters, appx = html of the appendix ('' if none)."""
    # --quotes retell: the retelling block itself IS called «Настроение Гурудева» (label .pr-l, as the app's window) - that is a real window, not a reference
    flat_all = text_of(re.sub(r'<p class="pr-l">.*?</p>', "", body, flags=re.S) + appx)
    old = OLD.findall(flat_all)
    check(f"{tag}: nav vecā nosaukuma «Настроение Гурудева» / “Gurudev's Mood” (arī pielikuma ievadā)", not old, old[:4])
    chs = chapters(body)
    ap_nrs = appendix_nrs(appx)
    s, ui = ed.s, ed.ui
    frame_name, ap_name = norm(ui["mood.words"]), norm(s["appendix"])
    has_ap = bool(appx)
    n_refs = bad = 0
    n_cited = [0]
    for title, ch in chs.items():
        fr_nrs = set(re.findall(r"№\s*(\d+)", "".join(text_of(x) for x in re.findall(r'<p class="ms">.*?</p>', ch, re.S))))
        has_frame = any(norm(text_of(x)) == frame_name for x in re.findall(r'<p class="ml">(.*?)</p>', ch, re.S))
        for p in re.findall(r"<p[ >].*?</p>", ch, re.S):
            t = text_of(p)
            for m in KEY.finditer(t):
                mention = norm(m.group(1))
                says_frame = bool(re.search(r"рамк|frame", mention))
                says_ap = bool(re.search(r"приложени|appendix", mention))
                if not (says_frame or says_ap):
                    continue
                n_refs += 1
                pre = t[:m.start()]
                par = pre[pre.rfind("("):] if "(" in pre else ""
                cited = re.findall(r"(?:no\.|№)\s*(\d+)", par)
                why = []
                if says_frame and not has_frame:
                    why.append("nosauc rāmi, bet nodaļā rāmja nav")
                if says_frame and frame_name not in mention.replace("“", "").replace("”", "").replace("«", "").replace("»", ""):
                    why.append(f"rāmja nosaukums nav «{frame_name}»")
                if says_ap and not has_ap:
                    why.append("nosauc pielikumu, bet izvadē pielikuma nav")
                if says_ap and has_ap and (ap_name not in mention.replace("“", "").replace("”", "").replace("«", "").replace("»", "")
                                           and not (ed.lang != "en" and "Цитаты Гурудева" in mention and ap_name.startswith("Цитаты Гурудева"))):
                    why.append(f"pielikuma nosaukums nav «{ap_name}»")
                found = [n for n in cited if n in fr_nrs or n in ap_nrs.get(title, set())]
                for n in cited:
                    if n in fr_nrs and not says_frame:
                        why.append(f"№ {n} ir nodaļas rāmī, atsauce rāmi nenosauc")
                    if n in ap_nrs.get(title, set()) and n not in fr_nrs and not says_ap:
                        why.append(f"№ {n} ir pielikumā, atsauce pielikumu nenosauc")
                # A311b (S-free technical check): the named place must contain a lecture the sentence cites (5589/5488/2888/8567 are in no window)
                if cited and not found:
                    why.append(f"neviens minētais numurs {cited} nav ne rāmī, ne pielikumā — atsaucei te nav ko nosaukt")
                if cited and says_frame and not any(n in fr_nrs for n in cited):
                    why.append(f"nosauc rāmi, bet neviens no {cited} nav nodaļas rāmī")
                if cited and says_ap and not any(n in ap_nrs.get(title, set()) for n in cited):
                    why.append(f"nosauc pielikumu, bet neviens no {cited} nav šīs nodaļas pielikumā")
                n_cited[0] += bool(cited)
                if why:
                    bad += 1
                    print(f"      · {title[:40]} | {mention[:110]} | {why}")
    check(f"{tag}: katra atsauce uz citātu logu ved uz to, kas šajā formātā ir (atsauču ar nosaukto vietu: {n_refs})", bad == 0, f"{bad} sliktas")
    audit.cited = n_cited[0]
    return n_refs


furl = {k: "x.ttf" for k in ("regular", "bold", "italic", "bolditalic")}
for lang in ("ru-iast", "en"):
    # PRINT: five modes of --quotes
    for mode in bf.QUOTE_MODES:
        ed = bf.Edition(lang)
        ed.set_quotes(mode)
        h = bf.print_html(ed, furl)
        body = h[h.index("<body>"):]
        i = body.find('<section class="ap"')
        j = body.find('<div class="ix"')
        appx = body[i:j] if i >= 0 else ""
        main = body[:i] if i >= 0 else body[:j]
        n = audit(f"{lang} druka --quotes {mode}", ed, main, appx)
        if mode == "current":
            check(f"{lang} druka current: atsauču ar nosaukto vietu ir vismaz 12 (datos 14)", n >= 12, n)
            check(f"{lang} druka current: atsaucēs ar lekciju numuriem tie tiek salīdzināti ar izvadi (nav tukša pārbaude)", audit.cited >= 8, audit.cited)
        if mode in ("first", "none"):
            check(f"{lang} druka {mode}: nav pielikuma un atsaucēs uz to nav", not appx)
    # EPUB: always the whole book (current) with the appendix
    ed = bf.Edition(lang)
    body = "\n".join(ed.section_html(si, ed.book["sections"][si], epub=True) for kind, si in ed.layout if kind != "part")
    appx = ed.appendix_html(lambda mid, si: "") if ed.appendix else ""
    n = audit(f"{lang} EPUB", ed, body, appx)
    check(f"{lang} EPUB: atsauču ar nosaukto vietu ir vismaz 12 (datos 14)", n >= 12, n)

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
