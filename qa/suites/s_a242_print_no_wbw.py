#!/usr/bin/env python3
"""A242 Satkirti msg 10923 (28.12.2026, balss), burtiski: «Слушай, в книге пословного перевода не надо. Это как правило пиши.
Это очень много места займёт пословный перевод. Люди могут зайти сюда в приложение и увидеть пословный перевод.»

Drukas grāmatas HTML (scripts/formats/build_formats.py print_html) nav vārdu tulkojumu; literārie tulkojumi paliek;
lietotnes datos vārdu tulkojumi ir. EPUB netiek mainīts (ed.show_wbw = True)."""
import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("bf_a242", REPO / "scripts" / "formats" / "build_formats.py")
bf = importlib.util.module_from_spec(spec)
sys.modules["bf_a242"] = bf
spec.loader.exec_module(bf)
results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {'' if ok else info}")


for lang in ("ru-iast", "en"):
    ed = bf.Edition(lang)
    html = bf.print_html(ed, {k: "x" for k in bf.FONT_FILES})
    body = html.split("</style>")[-1]
    n = len(re.findall(r'class="wbw"', body))
    tr = len(re.findall(r'<p class="tr">', body))
    check(f"{lang}: drukā nav vārdu tulkojumu", n == 0, f"{n} bloki")
    check(f"{lang}: literārie tulkojumi drukā ir ({tr})", tr > 200, tr)
    check(f"{lang}: rādītāja piezīmē nav solīts vārdu tulkojums", not re.search(r"пословн|word-by-word", ed.s["index_note"]), ed.s["index_note"])
    ed.show_wbw = True
    sec = "".join(ed.section_html(i, x, epub=True) for i, x in enumerate(ed.book["sections"]))
    check(f"{lang}: EPUB vārdu tulkojumi paliek", 'class="wbw"' in sec)
print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
