#!/usr/bin/env python3
"""A247 — Satkirti 31.12.2026 (msg 12058, balss), burtiski: «Давай тогда стандарт размера девять пунктов сделай… всю книгу нашу на девять пунктов.
Все девять пунктов — это стандарт.»
Pieņemšana: drukas grāmatas (PDF, A5) pamatteksts ir TIEŠI 9 pt (krievu un angļu); lapa 148 × 210 mm; vāks aizpilda visu 1. lapu;
nekas neiziet ārpus teksta lauka (platāks saturs nesašaurina visu PDF).
# tehniskais slieksnis Lipikāra, nav S noteikums: 9,0 ± 0,1 pt (mērījuma precizitāte), lapas pielaide 1 pt, teksta lauka pielaide 3 pt.
usage: python s_a247_print_9pt.py [<drukas.pdf> ...]   (vai env A247_PDF = ceļi ar ':'); bez PDF — tikai CSS pārbaude."""
import collections
import importlib.util
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {'' if ok else str(info)[:400]}", flush=True)


# 1) CSS: html 9 pt, vāks nav platāks par teksta lauku, platās tabulas nepaplašina lapu
spec = importlib.util.spec_from_file_location("bf_a247", REPO / "scripts" / "formats" / "build_formats.py")
bf = importlib.util.module_from_spec(spec)
sys.modules["bf_a247"] = bf
spec.loader.exec_module(bf)
css = bf.PRINT_CSS
m = re.search(r"html\s*\{\s*font-size:\s*([\d.]+)pt", css)
check("drukas CSS: html font-size = 9pt", bool(m) and abs(float(m.group(1)) - 9.0) < 0.01, m and m.group(1))
m = re.search(r"\.coverpage\s*\{[^}]*width:\s*([\d.]+)mm", css)
check("drukas CSS: vāka bloks ne platāks par teksta lauku (112 mm), citādi Chromium sašaurina visu PDF", bool(m) and float(m.group(1)) <= 112, m and m.group(1))
m = re.search(r"table\.dt\s*\{[^}]*zoom:\s*([\d.]+)", css)
check("drukas CSS: platā datumu tabula table.dt sašaurināta ar zoom", bool(m) and float(m.group(1)) <= 0.9, m and m.group(1))

# 2) PDF
paths = [a for a in sys.argv[1:]] or [p for p in os.environ.get("A247_PDF", "").split(":") if p]
if not paths:
    print("  (PDF ceļš nav dots — PDF pārbaude izlaista)")
else:
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz  # type: ignore
    MM = 72 / 25.4
    for pth in paths:
        name = Path(pth).name
        doc = fitz.open(pth)
        w0, h0 = doc[0].rect.width, doc[0].rect.height
        check(f"{name}: lapa 148 × 210 mm", abs(w0 - 148 * MM) < 1 and abs(h0 - 210 * MM) < 1 and all(abs(p.rect.width - w0) < 1 and abs(p.rect.height - h0) < 1 for p in doc), (w0 / MM, h0 / MM))
        c = collections.Counter()
        out = []
        for pno, p in enumerate(doc):
            for b in p.get_text("dict")["blocks"]:
                for ln in b.get("lines", []):
                    for s in ln["spans"]:
                        t = s["text"].strip()
                        if not t:
                            continue
                        c[round(s["size"], 1)] += len(t)
                        num = pno + 1
                        if num < 5:
                            continue  # vāks, titullapa, izdevuma dati
                        x0, y0, x1, y1 = s["bbox"]
                        right = num % 2 == 1
                        lo = (21 if right else 15) * MM - 3
                        hi = w0 - (15 if right else 21) * MM + 3
                        if y0 < 0 or y1 > h0 or x0 < lo or x1 > hi:
                            out.append((num, round(x0 / MM, 1), round(x1 / MM, 1), t[:30]))
        top = c.most_common(3)
        check(f"{name}: biežākais teksta izmērs = 9,0 pt (± 0,1)", bool(top) and abs(top[0][0] - 9.0) <= 0.1, top)
        pic = doc[0].get_image_info()
        r0 = doc[0].rect
        check(f"{name}: 1. lapas vāka attēls aizpilda visu lapu", any(abs(i["bbox"][0] - r0.x0) < 1 and abs(i["bbox"][1] - r0.y0) < 1 and abs(i["bbox"][2] - r0.x1) < 1 and abs(i["bbox"][3] - r0.y1) < 1 for i in pic), [i["bbox"] for i in pic])
        check(f"{name}: teksts neiziet ārpus teksta lauka", not out, f"{len(out)} vietas, pirmās {out[:5]}")
sys.exit(0 if results and all(results) else 1)
