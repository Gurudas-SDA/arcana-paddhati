#!/usr/bin/env python3
"""Build the PRINT (A5 PDF) and E-BOOK (EPUB 3) editions of the book.

The app (Next.js, `npm run build`) is the first format; this script produces
the other two from the same data files (data/book[.<lang>].json, ui.<lang>.json,
public/media/cover/cover.jpg, public/media/*; 19.10.2026 media layout).

    python scripts/formats/build_formats.py                  # ru-iast (= Russian, IAST) + en, all formats
    python scripts/formats/build_formats.py --lang ru-iast,en  # the book's languages (retired ones are skipped)
    python scripts/formats/build_formats.py --formats print  # only the PDF

Output (default): ../Арчана-паддхати — книга/ next to the repo, with
  1 Приложение/  link to the app + readme
  2 Для печати/  <name> — print.pdf
  3 EPUB/        <name>.epub  (EPUB 3: cover, contents page, nav; Kindle takes
                 EPUB via Send to Kindle - no AZW3 is produced any more)

Numbering: chapters are numbered 1, 2, 3, ... and their subsections 2.1, 2.2, ...,
computed here from the section order (same rule as the app, lib/book.ts
sectionNumbers): the front matter (sections before Part I outside any part:
parampara, Maṅgalācaraṇa, the Introduction group) is unnumbered (Satkirti
06.10.2026), Part I starts from 1; the appendix and the verse index stay
unnumbered.

Parampara (section with "layout": "portraits", Reader v7.4, Satkirti 06.10/07.10):
one guru per page — the framed oval portrait (public/media/parampara/NN-<slug>.png,
the whole figure inside the oval; v8.0: a portrait the app masks by code is drawn
here from the same photo with the same frame, see portrait_png()) and the caption; no heading, and in the PDF
no running header and no page number on these pages.
Parts (book.json "parts": Part I Temple worship, II Home worship, III ...) are
a level above the chapters, numbered I, II, III: a part page before the part's
first chapter (an empty part = page with "in preparation"), and a level in the
contents, PDF outline and EPUB nav.

PRINT: HTML + CSS paged media rendered by headless Chrome (--headless=new, no
window), twice: pass 1 finds the page of every section and verse through the
PDF's named destinations (TOC, verse index and appendix entries link to them), pass 2
writes the page numbers into the TOC, the index and the appendix.

Mood blocks ("Gurudev's mood"): the chosen quote is printed in the block; the
other candidate quotes (`more`, shown after it in the app's mood overlay) go to an appendix
chapter "Gurudev's words — all quotes", grouped by block with a page reference
(PDF) or link (EPUB) to the block. Running headers, page numbers and PDF
bookmarks are then added with PyMuPDF.

Requires: Chrome or Edge, Python packages PyMuPDF (fitz) and fontTools,
Noto Serif TTF (Windows ships it).
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import tempfile
import unicodedata
import uuid
import zipfile
from pathlib import Path

import fitz  # PyMuPDF

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data"
PUBLIC = REPO / "public"


def portrait_png(rel: str) -> bytes | None:
    """v8.0 (Vraja Lila 18.10.2026): a parampara portrait the app masks by code (lib/parampara-portraits.json, mode «mask») has no
    baked picture in public/. The PDF / EPUB get it drawn here, at build time, from the same photo with the same
    frame (scripts/parampara/render_parampara.py framed() = render_page()). None for an ordinary image."""
    masks = REPO / "lib" / "parampara-portraits.json"
    if not masks.is_file() or json.loads(masks.read_text(encoding="utf-8"))["portraits"].get(rel, {}).get("mode") != "mask":
        return None
    import importlib.util
    import io
    spec = importlib.util.spec_from_file_location("render_parampara", REPO / "scripts" / "parampara" / "render_parampara.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    buf = io.BytesIO()
    mod.framed(rel).save(buf, "PNG", optimize=True)
    return buf.getvalue()


def image_bytes(rel: str) -> bytes:
    """public/media/<rel>, or the build-time framed portrait for a code-masked parampara page."""
    data = portrait_png(rel)
    return data if data is not None else (PUBLIC / "media" / rel).read_bytes()


def write_masked_portraits(images_dir: Path) -> None:
    """Put the framed code-masked portraits into a copy of public/media (print build)."""
    masks = REPO / "lib" / "parampara-portraits.json"
    if not masks.is_file():
        return
    for rel, ent in json.loads(masks.read_text(encoding="utf-8"))["portraits"].items():
        if ent.get("mode") != "mask":
            continue
        (images_dir / rel).parent.mkdir(parents=True, exist_ok=True)
        (images_dir / rel).write_bytes(portrait_png(rel))
DEFAULT_OUT = REPO.parent / "Арчана-паддхати — книга"
# Night release 21.10.2026 (V8, Vraja Lila msg 742): the cover with the vector Chaitanya Academy logo, drawn by
# scripts/formats/cover_print.py at 2x; the old raster-logo cover only if that file is missing.
_COVER_PRINT = REPO / "masters" / "media" / "cover" / "cover-print.jpg"
COVER = _COVER_PRINT if _COVER_PRINT.is_file() else PUBLIC / "media" / "cover" / "cover.jpg"
APP_URL = "https://gurudas-sda.github.io/arcana-paddhati/"

FONT_FILES = {
    "regular": "NotoSerif-Regular.ttf",
    "bold": "NotoSerif-Bold.ttf",
    "italic": "NotoSerif-Italic.ttf",
    "bolditalic": "NotoSerif-BoldItalic.ttf",
}
FONT_DIRS = [
    Path(os.environ.get("NOTO_FONT_DIR", "")),
    Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
    Path.home() / "AppData/Local/Microsoft/Windows/Fonts",
    Path("/usr/share/fonts/truetype/noto"),
    Path("/usr/share/fonts/noto"),
    Path.home() / "Library/Fonts",
]
CHROME_CANDIDATES = [
    os.environ.get("CHROME_PATH", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium",
]

# Per-language strings of the editions. A language without an entry uses the
# English strings (labels found in data/ui.<lang>.json still win) and the file
# name "Arcana Paddhati (<CODE>)".
LANG_STRINGS = {
    "en": {
        "name": "Arcana Paddhati (EN)",
        "print_suffix": " — print",
        "short_title": "Arcana Paddhati",
        "toc": "Contents",
        "index": "Index of verses",
        "index_note": "First lines of the verses in alphabetical order (IAST), with the page and translation.",
        "index_note_epub": "First lines of the verses in alphabetical order (IAST), with links to their places, word-by-word meanings and translation.",
        "version": "Version of",
        "app": "The book as an app (with search):",
        "cover": "Cover",
        "pages": "p.",
        "appendix": "Gurudev's words — all quotes",
        "appendix_note": "For each “Gurudev's words” frame: the other quotes of Gurudev on the same theme (the frame itself has the chosen one). Verbatim from the lecture transcripts, with the source.",   # A311: the frame is called «Gurudev's words» in print / EPUB (not «mood»)
        "appendix_block": "block on",
    },
    "ru": {
        "name": "Арчана-паддхати (рус.)",
        "print_suffix": " — для печати",
        "short_title": "Арчана-паддхати",
        "toc": "Содержание",
        "index": "Указатель шлок",
        "index_note": "Первые строки шлок в алфавитном порядке, с номером страницы и литературным переводом.",
        "index_note_epub": "Первые строки шлок в алфавитном порядке, со ссылками на место в книге, пословным и литературным переводом.",
        "version": "Версия от",
        "app": "Книга в виде приложения (с поиском):",
        "cover": "Обложка",
        "pages": "с.",
        "appendix": "Цитаты Гурудева — все варианты",
        "appendix_note": "Для каждой рамки «Слова Гурудева» — остальные цитаты Гурудева на ту же тему (в самой рамке напечатана выбранная). Дословно из транскриптов лекций, в переводе на русский, с источником.",   # A311: в печати и EPUB рамка называется «Слова Гурудева» (не «Настроение»)
        "appendix_block": "блок на",
    },
}

# The Russian book is ONE: Russian text with Sanskrit in IAST (Satkirti 05.10 «Русский язык в книге один»,
# 06.10 «Санскрит везде — IAST»): its data is book.ru-iast.json (book.ru.json = legacy Cyrillic mirror).
LANG_STRINGS["ru-iast"] = LANG_STRINGS["ru"]

# IAST alphabet (Sanskrit order); digraphs are single letters.
IAST_ORDER = [
    "a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "ḷ", "ḹ", "e", "ai", "o", "au", "ṁ", "ṃ", "ḥ",
    "k", "kh", "g", "gh", "ṅ", "c", "ch", "j", "jh", "ñ", "ṭ", "ṭh", "ḍ", "ḍh", "ṇ",
    "t", "th", "d", "dh", "n", "p", "ph", "b", "bh", "m", "y", "r", "l", "v", "ś", "ṣ", "s", "h",
]
IAST_RANK = {t: i + 1 for i, t in enumerate(IAST_ORDER)}
RU_ALPHABET = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
RU_RANK = {c: i + 1 for i, c in enumerate(RU_ALPHABET)}


# ---------------------------------------------------------------- helpers

def find_file(candidates):
    for c in candidates:
        if c and Path(c).is_file():
            return Path(c)
    return None


def find_fonts():
    fonts = {}
    for key, name in FONT_FILES.items():
        for d in FONT_DIRS:
            if str(d) and (d / name).is_file():
                fonts[key] = d / name
                break
        else:
            sys.exit(f"Font {name} not found (set NOTO_FONT_DIR)")
    return fonts


def esc(text: str) -> str:
    return html.escape(text or "", quote=True)


_FOLD = re.compile("[\u0300-\u036f]")
_MANTRA_OPEN = {"om", "idam", "etat", "ete", "etani", "esa", "aim", "klim", "srim", "hrim", "ом", "идам", "етат", "ете", "етани",
                "еша", "аим", "клим", "шрим", "хрим"}
_MARKS = re.compile("[\u0301\u0303\u0304\u0307\u0323]")  # transliteration marks only (not «й» breve, «ё» diaeresis)
_NAME_LIKE = re.compile(r"^((sri|шри) (guru|gurudev\w*|гуру\w*)|urdhva-pundra tilaka)$")


def is_mantra_run(text: str) -> bool:
    """A234 (Satkirti msg 10651, 10849): the same rule as isMantraRun() in lib/book.ts — a mantra or quotation stays bold."""
    t = (text or "").strip()
    if not t:
        return False
    if _MANTRA_END.search(unicodedata.normalize("NFC", t)) or re.search(r"(…|\.\.\.)$", t):
        return True
    folded = _FOLD.sub("", unicodedata.normalize("NFD", t)).lower()
    words = folded.split()
    if words[0] in _MANTRA_OPEN or re.fullmatch(r"jaya|джайа|джая", words[-1]):
        return True
    if len(words) < 2 or _NAME_LIKE.match(folded):
        return False
    has_marks = bool(_MARKS.search(unicodedata.normalize("NFD", t))) or bool(re.search(r"['’]", t))
    return has_marks and t[0] == t[0].lower() and t[0] != t[0].upper()


def is_alone_mantra(text: str) -> bool:
    """A250 (Satkirti msg 11040): the line is only one mantra (⟦…⟧ that is_mantra_run, no other words) — it is centred."""
    runs = re.findall(r"⟦([^⟦⟧]*)⟧", text or "")
    rest = re.sub(r"⟦[^⟦⟧]*⟧", "", text or "")
    return len(runs) == 1 and is_mantra_run(runs[0]) and re.fullmatch(r"[\s.,;:!…—–-]*", rest) is not None


def is_mantra_list(sanskrit: str) -> bool:
    """A250d (Satkirti msg 11060, 7.7 «idaṁ mahā-prasādaṁ aiṁ gurave namaḥ …»: «Посередине, по центру окей эта шлока, но начинается слово с каждого предложения
    на одной линии»): a LIST of mantras — one block, ≥ 3 lines (no blank line), every line begins with the same word — stands in the middle as one block,
    its lines begin on one left line. Everywhere (all data/book*.json checked: only the six real lists match); mirror of lib/book.ts isMantraList."""
    s = unicodedata.normalize("NFC", sanskrit or "")
    if "\n\n" in s:
        return False
    lines = s.split("\n")
    return len(lines) >= 3 and all(l.strip() for l in lines) and len({l.split()[0] for l in lines}) == 1


def inline(text: str, bold: str = "", centre: bool = False) -> str:
    """Running text -> HTML; ⟦…⟧ runs: a mantra / quotation, and (bold="lead") the name a line begins with or (bold="all") every
    run stay bold Sanskrit spans; any other ⟦term⟧ in a sentence is ordinary text (A234)."""
    out = esc(text)

    def sub(m):
        strong = bold == "all" or (bold == "lead" and m.start() == 0) or is_mantra_run(html.unescape(m.group(1)))
        return f'<b class="sa">{m.group(1)}</b>' if strong else m.group(1)

    res = re.sub(r"⟦([^⟦⟧]*)⟧", sub, out)
    return f'<span class="mantra-alone">{res}</span>' if centre and is_alone_mantra(text) else res


def checklist_rows(content: str) -> list:
    """A259: the rows of a "checklist" block (mirror of checklistRows() in lib/book.ts) — a «\\n» inside ⟦…⟧ belongs to the mantra; a blank row = a gap before the next row."""
    rows, gap = [], False
    for line in re.split(r"\n(?![^⟦⟧]*⟧)", content):
        if not line.strip():
            gap = bool(rows)
            continue
        rows.append({"text": re.sub(r"[ \u00a0][—–]\u00a0(\d+×)$", "\u00a0–\u00a0\\1", line), "gap": gap})  # « — 3×» never alone on a new line
        gap = False
    return rows


def compact_items(content: str) -> list:
    """A299: the items of a compact "checklist" block (mirror of compactItems() in lib/book.ts) — `content` split at « · »."""
    return [s.strip() for s in (content or "").split(" · ") if s.strip()]


def strip_inline(text: str) -> str:
    return re.sub(r"[⟦⟧]", "", text or "")


def is_cyrillic(text: str) -> bool:
    return bool(re.search(r"[Ѐ-ӿ]", text or ""))


def sa_lang(text: str) -> str:
    return "sa-Cyrl" if is_cyrillic(text) else "sa-Latn"


def lines_br(text: str, fn=inline) -> str:
    lines = (text or "").split("\n")
    if fn is not inline:
        return "<br/>".join(fn(line) for line in lines)
    # A250 (msg 11040): a line that is only one mantra is a centred block (no <br/> next to it)
    out = ""
    for i, line in enumerate(lines):
        if i and not is_alone_mantra(line) and not is_alone_mantra(lines[i - 1]):
            out += "<br/>"
        out += inline(line, centre=True)
    return out


# Short mantra (mirror of lib/book.ts isShortMantra, Reader v7.8 / v7.8.2, Satkirti 07.10.2026): one line,
# 2–6 words, ending in namaḥ / svāhā / phaṭ — no word-by-word in the reader, so none in the PDF / EPUB either.
_MANTRA_END = re.compile("(" + "|".join(unicodedata.normalize("NFC", e) for e in
                                        ("namaḥ", "svāhā", "phaṭ", "намах̣", "сва̄ха̄", "пхат̣")) + r")[.!]?$")


def is_short_mantra(text: str) -> bool:
    s = unicodedata.normalize("NFC", strip_inline(text or "").strip())
    if not s or "\n" in s:
        return False
    words = s.split()
    return 2 <= len(words) <= 6 and bool(_MANTRA_END.search(s))


def verse_wbw(blk) -> str:
    """The word-by-word shown for a verse block ("" for a short mantra)."""
    return "" if is_short_mantra(blk.get("sanskrit", "")) else (blk.get("wbw") or "")


def parse_wbw(wbw: str):
    pairs = []
    for part in (wbw or "").split(";"):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"^(.*?)\s+[—–-]\s+(.*)$", part)
        pairs.append((m.group(1).strip(), m.group(2).strip()) if m else (part, ""))
    return pairs


def wbw_html(wbw: str) -> str:
    out = []
    for word, meaning in parse_wbw(wbw):
        w = f'<span class="w">{esc(word)}</span>'
        out.append(f"{w} — {inline(meaning)}" if meaning else w)
    return "; ".join(out)


def sort_key(first_line: str):
    """Alphabetical key: IAST order for Latin, Russian alphabet for Cyrillic."""
    s = unicodedata.normalize("NFC", first_line.lower())
    s = re.sub(r"^[^\wЀ-ӿ]+", "", s)  # leading quotes, brackets
    s = s.replace("-", "").replace("'", "").replace("’", "").replace("‘", "")
    key = []
    if is_cyrillic(s):
        for ch in s:
            if ch not in "йё":
                ch = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c))
            for c in ch:
                if c == " ":
                    key.append(0)
                elif c in RU_RANK:
                    key.append(RU_RANK[c])
                elif c.isalpha():
                    key.append(100 + ord(c))
        return key
    s = s.replace("ṃ", "ṁ")
    i = 0
    while i < len(s):
        two, one = s[i:i + 2], s[i]
        if two in IAST_RANK:
            key.append(IAST_RANK[two])
            i += 2
            continue
        if one == " ":
            key.append(0)
        elif one in IAST_RANK:
            key.append(IAST_RANK[one])
        elif one.isalpha():
            base = "".join(c for c in unicodedata.normalize("NFD", one) if not unicodedata.combining(c))
            key.append(IAST_RANK.get(base, 1000 + ord(one)))
        i += 1
    return key


def to_roman(n: int) -> str:
    out = ""
    for v, sym in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                   (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += sym
            n -= v
    return out


def toc_layout(section_ids, parts):
    """Reading order [("part", pi) | ("sec", si)] - same rule as lib/book.ts tocLayout():
    each part's page just before its first chapter, empty parts after the previous part."""
    part_of = {sid: pi for pi, prt in enumerate(parts) for sid in prt.get("sections", [])}
    out, emitted = [], 0
    for si, sid in enumerate(section_ids):
        pi = part_of.get(sid)
        if pi is not None:
            while emitted <= pi:
                out.append(("part", emitted))
                emitted += 1
        elif emitted > 0:
            while emitted < len(parts) and not parts[emitted].get("sections"):
                out.append(("part", emitted))
                emitted += 1
        out.append(("sec", si))
    while emitted < len(parts):
        out.append(("part", emitted))
        emitted += 1
    return out


# ---------------------------------------------------------------- data

QUOTE_MODES = ("current", "retell", "first", "all", "none")   # A297: --quotes (print PDF)


class Edition:
    # A242 (Satkirti msg 10923 28.12.2026: «в книге пословного перевода не надо… много места займёт»): the printed book has no
    # word-by-word meanings (they are in the app); the EPUB keeps them.
    show_wbw = True

    def __init__(self, lang: str, include_app_only: bool = False):   # include_app_only: only for tests that render the app-only subsections (A259c)
        self.lang = lang
        f = DATA / ("book.json" if lang == "en" else f"book.{lang}.json")
        if not f.is_file():
            sys.exit(f"No data file for language '{lang}': {f}")
        self.book = json.loads(f.read_text(encoding="utf-8"))
        # A259c (S msg 12394 «Эти памятки в книгу не включаем. В приложение включаем»): a subsection with "appOnly": true stays in the app only -
        # the PDF and the EPUB leave it out here, once, before anything (numbers, contents, index, text) is derived from the book.
        for sec in ([] if include_app_only else self.book["sections"]):
            if any(u.get("appOnly") for u in sec.get("subsections", [])):
                sec["subsections"] = [u for u in sec["subsections"] if not u.get("appOnly")]
        ui = json.loads((DATA / "ui.en.json").read_text(encoding="utf-8"))
        uf = DATA / f"ui.{lang}.json"
        if uf.is_file():
            ui.update(json.loads(uf.read_text(encoding="utf-8")))
        self.ui = ui
        langs = json.loads((REPO / "lib/languages.json").read_text(encoding="utf-8"))
        self.html_lang = next((l["htmlLang"] for l in langs if l["code"] == lang), lang)
        s = dict(LANG_STRINGS["en"])
        s["name"] = f"Arcana Paddhati ({lang.upper()})"
        s["toc"] = ui.get("sidebar.contents", s["toc"])
        s.update(LANG_STRINGS.get(lang, {}))
        self.s = s
        self.version = content_version()
        # Parts (I, II, III): structure from the English book, titles from this language.
        en_parts = json.loads((DATA / "book.json").read_text(encoding="utf-8")).get("parts", [])
        own = {prt["id"]: prt for prt in self.book.get("parts", [])}
        self.parts = [dict(prt, title=own.get(prt["id"], prt)["title"]) for prt in en_parts]
        self.layout = toc_layout([sec["id"] for sec in self.book["sections"]], self.parts)
        part_by_sid = {sid: pi for pi, prt in enumerate(self.parts) for sid in prt["sections"]}
        self.part_of = {si: part_by_sid.get(sec["id"]) for si, sec in enumerate(self.book["sections"])}
        # Chapter numbers (= app, lib/book.ts sectionNumbers): front matter unnumbered, Part I from 1.
        in_part = {sid for prt in self.parts for sid in prt["sections"]}
        first = next((i for i, sec in enumerate(self.book["sections"]) if sec["id"] in in_part), 0)
        front = {i for i, sec in enumerate(self.book["sections"]) if i < first and sec["id"] not in in_part}
        # back matter (= lib/book.ts backMatter): sections after the last chapter of the parts, outside them (Conclusion)
        last = max((i for i, sec in enumerate(self.book["sections"]) if sec["id"] in in_part), default=len(self.book["sections"]))
        front |= {i for i, sec in enumerate(self.book["sections"]) if i > last and sec["id"] not in in_part}
        self.nums, n = [], 0
        for i in range(len(self.book["sections"])):
            if i in front:
                self.nums.append(None)
            else:
                n += 1
                self.nums.append(n)
        # Number every verse once (same ids in PDF and EPUB) and collect the index.
        self.verse_ids = {}
        n = 0
        for si, sec in enumerate(self.book["sections"]):
            for blk in self.all_blocks(sec):
                if blk.get("type") == "verse":
                    n += 1
                    self.verse_ids[id(blk)] = (f"v{n}", si)
        self.index = self.build_index()
        # Mood blocks: anchor id per block; those with other quotes go to the appendix.
        self.mood_ids = {}
        self.appendix = []  # (mood id, section index, subsection index or None, block)
        self.mood_all = []  # A297: the same for every mood block (also those without other quotes)
        n = 0
        for si, sec in enumerate(self.book["sections"]):
            nodes = [(sec, None)] + [(sub, sj) for sj, sub in enumerate(sec.get("subsections", []))]
            for node, sj in nodes:
                for blk in node.get("content", []):
                    if blk.get("type") == "mood":
                        n += 1
                        self.mood_ids[id(blk)] = f"m{n}"
                        self.mood_all.append((f"m{n}", si, sj, blk))
                        if blk.get("more"):
                            self.appendix.append((f"m{n}", si, sj, blk))
        # A297: print only - the variant of Gurudev's quotes (set_quotes); the default «current» is the book as it was
        self.quotes = "current"
        self.appendix_full = list(self.appendix)
        self.retell = {}
        rf = DATA / "pereskaz.ru.json"
        if rf.is_file():
            rd = json.loads(rf.read_text(encoding="utf-8"))
            if rd.get("lang") == lang:
                self.retell = rd["sections"]

    def set_quotes(self, mode: str):
        """A297 (print PDF only; EPUB and app untouched): current = first quote in the chapter, the others in the appendix; retell = sections that have
        a retelling (data/pereskaz.ru.json) print it instead of the frames, the quotes stay in the appendix; first = first quote only, no appendix;
        all = every quote in the chapter in place, no appendix; none = no quotes of Gurudev and no appendix."""
        if mode not in QUOTE_MODES:
            sys.exit(f"--quotes: one of {QUOTE_MODES}")
        self.quotes = mode
        self.appendix = list(self.appendix_full) if mode == "current" else [] if mode != "retell" else [
            e for e in self.mood_all if e[3].get("more") or self.book["sections"][e[1]]["id"] in self.retell]   # retell: every block of a retold section is in the appendix

    def num(self, si, sj=None):
        """'2' for chapter si, '2.1' for its subsection sj."""
        n = self.nums[si]
        if n is None:
            return None
        return str(n) if sj is None else f"{n}.{sj + 1}"

    def _title(self, si, sj):
        sec = self.book["sections"][si]
        return sec["title"] if sj is None else sec["subsections"][sj]["title"]

    def label(self, si, sj=None) -> str:
        """Plain-text title with its number: '2. Title' / '2.1. Title'."""
        n = self.num(si, sj)
        return f"{n}. {self._title(si, sj)}" if n else self._title(si, sj)

    def label_html(self, si, sj=None) -> str:
        """Title with its number as a muted span: <span class="num">2.</span> Title."""
        n = self.num(si, sj)
        return (f'<span class="num">{n}.</span> ' if n else "") + esc(self._title(si, sj))

    def full_title(self) -> str:
        """'Арчана-паддхати — Процесс поклонения Божеству' (name — subtitle)."""
        b = self.book
        return f'{b["title"]} — {b["subtitle"]}' if b.get("subtitle") else b["title"]

    def part_label(self, pi) -> str:
        """'Part I' / 'Часть I' (ui part.label)."""
        return self.ui.get("part.label", "Part {n}").replace("{n}", to_roman(pi + 1))

    def part_title(self, pi) -> str:
        """Plain 'I. Temple worship' for contents / outline / nav."""
        return f"{to_roman(pi + 1)}. {self.parts[pi]['title']}"

    def part_title_html(self, pi) -> str:
        return f'<span class="num">{to_roman(pi + 1)}.</span> {esc(self.parts[pi]["title"])}'

    def part_html(self, pi) -> str:
        """Part page: label, title, and 'in preparation' while the part is empty."""
        empty = "" if self.parts[pi]["sections"] else f'<p class="pe">{esc(self.ui.get("part.empty", ""))}</p>'
        return (f'<section class="part" id="p{pi}"><p class="pl">{esc(self.part_label(pi))}</p>'
                f'<h1>{esc(self.parts[pi]["title"])}</h1>{empty}</section>')

    @staticmethod
    def all_blocks(sec):
        yield from sec.get("content", [])
        for sub in sec.get("subsections", []):
            yield from sub.get("content", [])

    def build_index(self):
        """Verse index: verses with translation/word-by-word, or of 2+ lines
        (one-line procedural mantras are left out). Same first line = one entry."""
        entries = {}
        for sec in self.book["sections"]:
            for blk in self.all_blocks(sec):
                if blk.get("type") != "verse" or not blk.get("sanskrit"):
                    continue
                sk = strip_inline(blk["sanskrit"]).strip()
                lines = [l for l in sk.split("\n") if l.strip()]
                if not (blk.get("translation") or verse_wbw(blk) or len(lines) >= 2):
                    continue
                first = lines[0].strip()
                norm = re.sub(r"\s+", " ", first.lower()).strip(" ,.;|।॥")
                e = entries.setdefault(norm, {"first": first, "ids": [], "wbw": "", "translation": "", "key": sort_key(first)})
                e["ids"].append(self.verse_ids[id(blk)])
                e["wbw"] = e["wbw"] or verse_wbw(blk)
                e["translation"] = e["translation"] or blk.get("translation", "")
        return sorted(entries.values(), key=lambda e: (e["key"], e["first"]))

    # ------------------------------------------------------------ blocks

    def blocks_html(self, items, epub=False, numbered=False) -> str:
        # A120 (Satkirti msg 6787/6793/6803 «По середине строки над стихом жирную»): a subsection with
        # `"numbered": true` gets the running number 1, 2, … of its verses above each verse (as in the app).
        nums, n = [], 0
        seen_tone = set()   # A143: the first verse of each tone kind carries the words of the mark
        for it in items:
            if numbered and it.get("type") == "verse" and it.get("sanskrit"):
                n += 1
                nums.append(it.get("num") or n)   # A229: the verse's own number (Brahma-saṁhitā 5.29 → 29) instead of the running one
            else:
                nums.append(None)
        out = []
        for it, num in zip(items, nums):
            note = bool(num is not None and it.get("tone") and it["tone"] not in seen_tone)
            if note:
                seen_tone.add(it["tone"])
            out.append(self.block_html(it, epub, num, note))
        return "\n".join(out)

    def block_html(self, it, epub, num=None, tone_note=False) -> str:
        t = it.get("type")
        if t == "verse":
            return self.verse_html(it, num, tone_note)
        if t == "subtitle":
            return f'<h3>{inline(it.get("content", ""))}</h3>'
        if t == "instruction":
            return f'<p class="instr">{inline(it.get("content", ""), centre=True)}</p>'
        if t == "list":
            rows = [l for l in (it.get("content") or "").split("\n") if l.strip()]
            nums = it.get("numbers")
            lis = []
            for i, line in enumerate(rows):
                lab = (f"{nums[i]})" if nums[i] else "–") if nums and i < len(nums) else f"{i + 1})"
                lis.append(f'<li><span class="n">{esc(lab)}</span> <span class="t">{inline(line, "lead", True)}</span></li>')
            return '<ol class="list">' + "".join(lis) + "</ol>"
        if t == "checklist" and it.get("compact"):  # A299 (S msg 12305 «Памятка пуджари — короткая»): a whole part in one paragraph, bold italic name + colon, items nowrap, « · » between
            parts = []
            items = compact_items(it.get("content") or "")
            for i, x in enumerate(items):
                parts.append(f'<span class="cl-i">{inline(x, "all")}</span>' + (' <span class="cl-s">·</span>' if i < len(items) - 1 else ""))
            return f'<div class="cl cl-c"><p><b class="clt">{inline(it.get("title", ""))}:</b> ' + " ".join(parts) + "</p></div>"
        if t == "checklist":  # A259 (S msg 11364/11367 «Памятка пуджари»): the sheet part — thin italic name, one bullet per mantra / action
            rows = "".join(f'<p class="cl-r{" gap" if r["gap"] else ""}">{inline(r["text"], "all")}</p>' for r in checklist_rows(it.get("content") or ""))
            return f'<div class="cl"><h3>{inline(it.get("title", ""))}</h3>{rows}</div>'
        if t == "bullet-list":
            rows = [l for l in (it.get("content") or "").split("\n") if l.strip()]
            lead = "" if it.get("marker") == "dot" else "lead"  # A304: the dot list (7.9 general rules) has no bold lead name
            return f'<ul class="bl{" dot" if it.get("marker") == "dot" else " none" if it.get("marker") == "none" else ""}">' + "".join(f"<li>{inline(r, lead, True)}</li>" for r in rows) + "</ul>"
        if t == "paired-list":
            if it.get("layout") == "vertical":
                out = []
                for p in it.get("items", []):
                    out.append(
                        f'<div class="pv"><p class="pv-l" lang="{sa_lang(p["label"])}">{esc(strip_inline(p["label"]))}</p>'
                        f'<p class="pv-v">{inline(p["value"])}</p></div>')
                return '<div class="pvl">' + "".join(out) + "</div>"
            nums = it.get("numbers")  # optional number per row (e.g. the illustration's numbers)
            rows = ""
            for i, p in enumerate(it.get("items", [])):
                num = ""
                if nums:
                    lab = f"{nums[i]})" if i < len(nums) and nums[i] else "–"
                    num = f'<td class="pn">{esc(lab)}</td>'
                rows += f'<tr>{num}<td class="pl">{inline(p["label"], "all")}</td><td>{inline(p["value"])}</td></tr>'
            return f'<table class="pairs"><tbody>{rows}</tbody></table>'
        if t == "table":
            head = "".join(f"<th>{inline(h)}</th>" for h in it.get("header", []))
            body = ""
            for r in it.get("rows", []):
                cells = r.get("cells", [])
                tds = "".join((f"<th>{inline(c, 'all')}</th>" if i == 0 else f"<td>{inline(c, 'lead', True)}</td>") for i, c in enumerate(cells))
                cls = ' class="hl"' if r.get("highlight") else ""
                body += f"<tr{cls}>{tds}</tr>"
            # A95 v39: a table without a header row (header = []) gets no <thead> — never a dark (or any) header band.
            thead = f"<thead><tr>{head}</tr></thead>" if head else ""
            return f'<table class="dt">{thead}<tbody>{body}</tbody></table>'
        if t == "mood":
            if getattr(self, "print_mode", False) and not epub and self.quotes == "none":   # A297
                return ""
            return self.mood_html(it, epub)
        if t == "sources":  # source line of an intro chapter: one line per lecture + its transcript / audio links
            links = it.get("links") or []
            rows = []
            for i, line in enumerate((it.get("content") or "").split("\n")):
                l = links[i] if i < len(links) else None
                rows.append(inline(line) + "".join(
                    f' · <a href="{esc(l[k])}">{esc(self.ui[lab])}</a>'
                    for k, lab in (("transcript_url", "mood.transcript"), ("audio_url", "mood.audio")) if l and l.get(k)))
            return '<p class="srcnote">' + "<br/>".join(rows) + "</p>"
        if t == "image-row":  # A95 v39: hand-gesture drawings side by side (1–3), each with its caption
            figs = "".join(
                f'<figure class="imr-i"><img src="media/{esc(i.get("src", ""))}" alt="{esc(i.get("alt", ""))}"/>'
                f'<figcaption>{inline(i.get("caption", ""), "lead")}</figcaption></figure>'
                for i in it.get("images", []))
            return f'<div class="imr n{len(it.get("images", []))}">{figs}</div>'
        if t == "image":
            return (f'<div class="img"><img src="media/{esc(it.get("src", ""))}" alt="{esc(it.get("alt", ""))}"/></div>')
        content = it.get("content", "")
        return f"<p>{lines_br(content)}</p>"

    def verse_html(self, it, num=None, tone_note=False) -> str:
        vid, _ = self.verse_ids[id(it)]
        sk = it.get("sanskrit", "")
        if is_mantra_list(sk):  # A250d (S msg 11060): every mantra of the list is its own block (hanging indent only for a wrapped line)
            stanzas = "".join(f"<p>{esc(strip_inline(l))}</p>" for l in sk.split("\n"))
        else:
            stanzas = "".join(f"<p>{lines_br(st, lambda l: esc(strip_inline(l)))}</p>" for st in sk.split("\n\n"))
        tr, wbw = it.get("translation"), (verse_wbw(it) if self.show_wbw else "")
        cls = "verse" if (tr or wbw or "\n" in sk) else "verse mantra"
        vn = f'<p class="vn">{num}</p>' if num is not None else ""
        tone = it.get("tone")
        if num is not None and tone:   # A143 (S msg 7447–7450): ↑ a tone higher / → a different tone, beside the number
            vn = (f'<p class="vn">{num}<span class="vt">{"↑" if tone == "up" else "→"}</span></p>')
        out = [f'<div class="{cls}" id="{vid}">{vn}<div class="sk{" mantra-list" if is_mantra_list(sk) else ""}" lang="{sa_lang(sk)}">{stanzas}</div>']
        if wbw:
            out.append(f'<p class="wbw">{wbw_html(wbw)}</p>')
        if tr:
            out.append(f'<p class="tr">{lines_br(tr)}</p>')
        out.append("</div>")
        return "".join(out)

    def mood_cls(self, it) -> str:
        cls = "mood"
        if getattr(self, "print_mode", False):
            # A293f (S msg 12113): a frame splits between pages; a short one (~8 lines of 9 pt, no verse) stays whole (class .short, print only)
            txt = it.get("translation") or it.get("quote", "")
            if not it.get("verse") and len(txt) <= 460:
                cls += " short"
        return cls

    def mood_html(self, it, epub) -> str:
        mid = self.mood_ids.get(id(it))
        attr = f' id="{mid}"' if mid else ""
        out = f'<div class="{self.mood_cls(it)}"{attr}>{self.quote_html(it, epub)}</div>'
        if getattr(self, "print_mode", False) and not epub and self.quotes == "all":   # A297: the other quotes follow in place (no appendix)
            out += "".join(f'<div class="{self.mood_cls(alt)}">{self.quote_html(alt, epub)}</div>' for alt in it.get("more", []))
        return out

    def quote_html(self, it, epub) -> str:
        """Gurudev's words, source line (+ links in EPUB). «Стандарты» 30 (Satkirti 17.10.2026): the book in
        each language is wholly in that language — a book with a translation prints only the translation as
        Gurudev's words; the English original only in the English book (translation "")."""
        ui = self.ui
        def paras(text, cls):
            pm = getattr(self, "print_mode", False)   # A293f: print only - a paragraph shorter than ~6 lines (< 380 characters) is not split inside a frame
            return "".join(f'<p class="{cls}{" gap" if p.strip() == "[…]" else ""}{" nb" if pm and len(p) < 380 else ""}">{esc(p)}</p>'
                           for p in (text or "").split("\n\n"))
        if it.get("translation"):
            # Satkirti 18.10.2026 (msg 4497–4519): no «machine translation» mark at the quotes — a machine-translated
            # book says so once, at the start of the Introduction (section_html, «Стандарты» 76).
            out = [f'<p class="ml">{esc(ui["mood.words"])}</p>', f'<div>{paras(it["translation"], "mq")}</div>']
        else:
            out = [f'<p class="ml">{esc(ui["mood.words"])}</p>',
                   f'<div lang="en">{paras(it.get("quote", ""), "mq")}</div>']
        v = it.get("verse")
        before = 1   # A206 part 2 (S 9833): `verse` is one verse or a list of them; "before" ones go above Gurudev's words, in the list order
        for vv in ([] if not v else v if isinstance(v, list) else [v]):   # A203 (S 9792): the prayer under Gurudev's words, set apart (not part of his quote); A206: place "before" = above them
            at = before if vv.get("place") == "before" else len(out)
            before += vv.get("place") == "before"
            out.insert(at, '<div class="mv"><p class="mv-sa" lang="sa-Latn">' + "<br/>".join(esc(x) for x in vv["sanskrit"].split("\n"))
                       + f'</p><p class="mv-tr{" nb" if getattr(self, "print_mode", False) and len(vv["translation"]) < 380 else ""}">{esc(vv["translation"])}</p><p class="mv-ref">{esc(vv["ref"])}</p></div>')
        src = it.get("source")
        if src:
            line = " · ".join(x for x in [src.get("title"), src.get("date"),
                                          f'№ {src["nr"]}' if src.get("nr") else "", src.get("timecode"), src.get("note")] if x)
            links = ""
            if epub:
                for key, lab in (("transcript_url", "mood.transcript"), ("audio_url", "mood.audio")):
                    if src.get(key):
                        links += f' · <a href="{esc(src[key])}">{esc(ui[lab])}</a>'
            out.append(f'<p class="ms"><span lang="{esc(src.get("lang") or "en")}">{esc(line)}</span>{links}</p>')
        return "".join(out)

    def appendix_html(self, ref) -> str:
        """Appendix chapter: the other quotes of every mood block. `ref(mood_id, si)`
        returns the HTML of the reference to the block (page number or link)."""
        s = self.s
        out = [f'<section class="ap" id="ap"><h1>{esc(s["appendix"])}</h1><p class="note">{esc(s["appendix_note"])}</p>']
        for mid, si, sj, blk in self.appendix:
            title = self.label_html(si, sj)
            ctx = f"{self.label_html(si)} · " if sj is not None else ""
            out.append(f'<div class="ap-block"><h2>{title}</h2>'
                       f'<p class="ap-ref">{ctx}{esc(s["appendix_block"])} {ref(mid, si)}</p>')
            first = [blk] if self.quotes == "retell" and self.book["sections"][si]["id"] in self.retell else []   # A297: the frame left out of the chapter - its own quote first (blk is not changed)
            for alt in first + blk.get("more", []):
                out.append(f'<div class="mood ap-q">{self.quote_html(alt, epub=True)}</div>')
            out.append("</div>")
        out.append("</section>")
        return "\n".join(out)

    def portraits_html(self, si, sec) -> str:
        """Parampara: one guru per page — the oval portrait + caption + small ornament, no heading."""
        out = [f'<section class="chap pp" id="s{si}">']
        for it in sec.get("content", []):
            if it.get("type") != "portrait":
                continue
            out.append(f'<div class="ppage"><div class="pimg"><img src="media/{esc(it["src"])}" alt="{esc(it.get("caption", ""))}"/></div>'
                       f'<p class="pcap">{esc(it.get("caption", ""))}</p>'
                       '<p class="porn"><span class="pln"></span><span class="pdot"></span><span class="prh"></span>'
                       '<span class="pdot"></span><span class="pln"></span></p></div>')
        out.append("</section>")
        return "\n".join(out)

    # A311 (nakts audits 01.01.2027; tehnisks): the book's text says «см. «Настроение Гурудева»» (the app's old window, A306c renamed it there
    # to «Цитаты Гурудева»). Print and EPUB have no such window: the quote is in the chapter's frame «Слова Гурудева» or in the appendix
    # «Цитаты Гурудева — все варианты». The data stays as it is (the app reads it); the reference is rewritten here, per output and per
    # --quotes mode, by where the cited lecture really is: frame (F), appendix (A), or nowhere (the clause is dropped).
    _QREF_SEE = re.compile(r"; (?:см\. «Настроени[ея] Гурудева»|see (?:“Gurudev['’]s Mood”|Gurudev['’]s Mood))")
    _QREF_IN = re.compile(r"; (?:его слова — дословно в «Настроении Гурудева» каждого раздела|his words are quoted verbatim in “Gurudev['’]s Mood” in each section)")

    def _qref_phrase(self, locs, kind) -> str:
        ru = self.lang != "en"
        fr = self.ui["mood.words"].replace("'", "’")
        ap = self.s["appendix"].replace("'", "’")
        if ru:
            ap = ap.split(" — ")[0]   # «Цитаты Гурудева» (the appendix title is «Цитаты Гурудева — все варианты»)
            f, a = f"«{fr}»", f"«{ap}»"
            if kind == "in":
                parts = ([f"в рамках {f}"] if "F" in locs else []) + ([f"в приложении {a}"] if "A" in locs else [])
                return "; его слова — дословно " + " и ".join(parts) + (" каждого раздела" if locs == {"F"} else "")
            parts = ([f"рамку {f}"] if "F" in locs else []) + ([f"приложение {a}"] if "A" in locs else [])
            return "; см. " + " и ".join(parts)
        f, a = f"“{fr}”", f"“{ap}”"
        if kind == "in":
            parts = ([f"the {f} frames"] if "F" in locs else []) + ([f"the appendix {a}"] if "A" in locs else [])
            return "; his words are quoted verbatim in " + " and in ".join(parts) + (" in each section" if locs == {"F"} else "")
        parts = ([f"the {f} frame"] if "F" in locs else []) + ([f"the appendix {a}"] if "A" in locs else [])
        return "; see " + " and ".join(parts)

    def fix_quote_refs(self, orig, shown, sid, epub, scope=()):
        """`shown` (the blocks printed) with the references to the quotes window rewritten; `orig` = the whole content list (with the mood blocks),
        `scope` = the other lists of the chapter (a mood block outside this list). Blocks are copied, the data is not changed."""
        mode = self.quotes if getattr(self, "print_mode", False) and not epub else "current"
        moods = [b for lst in (orig, *scope) for b in lst if b.get("type") == "mood"]   # A311b: the whole chapter (frames / appendix blocks of all its subsections)
        retold = mode == "retell" and sid in self.retell
        frame_nrs = {str((b.get("source") or {}).get("nr")) for b in moods}
        more_nrs = {str((m.get("source") or {}).get("nr")) for b in moods for m in b.get("more", [])} - {"None"}

        def where(nr):
            if mode == "none":
                return "X"
            if nr in frame_nrs:
                return "A" if retold else "F"
            if nr in more_nrs:
                return {"first": "X", "all": "F"}.get(mode, "A")
            return "U"

        out = []
        for b in shown:
            c = b.get("content")
            if b.get("type") in ("mood", "verse") or not isinstance(c, str) or not (self._QREF_SEE.search(c) or self._QREF_IN.search(c)):
                out.append(b)
                continue

            def see(m, c=c):
                par = c[:m.start()]
                par = par[par.rfind("("):]
                nrs = re.findall(r"(?:№|no\.)\s*(\d+)", par)   # A311b: \s (the number follows a no-break space)
                found = [where(n) for n in nrs]
                locs = {x for x in found if x in "FA"}
                if not nrs:   # no lecture number in the sentence: the chapter's own windows; a cited lecture that is in no window of this output -> the clause is dropped
                    locs = {"none": set(), "first": {"F"}, "all": {"F"}, "retell": {"A"} if retold else {"F", "A"}}.get(mode, {"F", "A"})
                    locs = {x for x in locs if x != "A" or self.appendix}
                return self._qref_phrase(locs, "see") if locs else ""

            def inn(m):
                locs = set() if mode == "none" else {"A"} if retold else {"F"}
                return self._qref_phrase(locs, "in") if locs else ""

            out.append({**b, "content": self._QREF_IN.sub(inn, self._QREF_SEE.sub(see, c))})
        return out

    def section_html(self, si, sec, epub=False) -> str:
        if sec.get("layout") == "portraits":
            return self.portraits_html(si, sec)
        out = [f'<section class="chap" id="s{si}"><h1>{self.label_html(si)}</h1>']
        if sec.get("subtitle"):
            out.append(f'<p class="sub">{esc(sec["subtitle"])}</p>')
        # «Стандарты» 76 (Satkirti 18.10.2026): a machine-translated language — the line at the start of the book
        # (ui.<lang>.json «book.machineNote», only those languages have it; the cover stays only the cover — rule 25).
        if sec.get("id") == "introduction" and self.ui.get("book.machineNote") and self.lang != "en":
            out.append(f'<p class="sub machine-note">{esc(self.ui["book.machineNote"])}</p>')
        rt = self.retell.get(sec.get("id")) if getattr(self, "print_mode", False) and not epub and self.quotes == "retell" else None
        content = sec.get("content", [])
        if rt:  # A297 (from the A295 sample cdec98d): the retelling instead of the «Слова Гурудева» frames; the quotes stay in the appendix
            anch = "".join(f'<span id="{self.mood_ids[id(b)]}"></span>' for b in content if b.get("type") == "mood" and id(b) in self.mood_ids)
            content = [b for b in content if b.get("type") != "mood"]
            left = []
            for pre in rt["drop_prefixes"]:   # the paragraphs left out in print: each prefix is exactly one block (Satkirti msg 12139, 12159)
                hit = [b for b in content if str(b.get("content", "")).startswith(pre)]
                assert len(hit) == 1, f"retell: {pre!r} found {len(hit)} times"
                left += hit
            content = [b for b in content if not any(b is o for o in left)]
            out.append(anch)   # the appendix still points to these frames: invisible anchors keep the references
            out.append(f'<p class="pr-l">{esc(rt["label"])}</p><div class="mood pr"><div>'
                       + "".join(f'<p class="mq">{esc(x)}</p>' for x in rt["paragraphs"]) + "</div></div>")   # no source line (Satkirti msg 12159)
        out.append(self.blocks_html(self.fix_quote_refs(sec.get("content", []), content, sec.get("id"), epub, [x.get("content", []) for x in sec.get("subsections", [])]),
                                    epub, bool(sec.get("numbered"))))   # A311: references to the quotes window
        for sj, sub in enumerate(sec.get("subsections", [])):
            subc = [b for b in sub.get("content", []) if not (rt and b.get("type") == "mood")]
            first_blk = (sub.get("content") or [{}])[0]
            sheet = " sheet" if first_blk.get("type") == "checklist" and not first_blk.get("compact") else ""  # A259: a quick-reference sheet starts on a new page (A299: not the compact one — it follows 7.10)
            out.append(f'<section class="subsec{sheet}" id="s{si}-{sj}"><h2>{self.label_html(si, sj)}</h2>')
            if rt:
                out.append("".join(f'<span id="{self.mood_ids[id(b)]}"></span>' for b in sub.get("content", []) if b.get("type") == "mood" and id(b) in self.mood_ids))
            out.append(self.blocks_html(self.fix_quote_refs(sub.get("content", []), subc, sec.get("id"), epub, [sec.get("content", [])] + [x.get("content", []) for x in sec.get("subsections", []) if x is not sub]), epub, bool(sub.get("numbered"))))
            out.append("</section>")
        out.append("</section>")
        return "\n".join(out)


def content_version() -> str:
    """The date the formats are built (v7.8.3: the PDF / EPUB title page said «Версия от 2026-10-07» when rebuilt on
    08.10 — the last data/ commit predates a build made before the data commit). The build date is the version."""
    return dt.date.today().isoformat()


# ---------------------------------------------------------------- shared CSS

BASE_CSS = """
body { font-family: 'Noto Serif', serif; color: #1a1a1a; }
h1, h2, h3 { font-weight: 700; color: #2C1810; }
b.sa { font-weight: 700; font-style: normal; }
.verse .sk, .pv-l { font-weight: 700; }
.verse .sk, .pv-l, .mood .mv-sa { text-align: center; }
.mantra-alone { display: block; text-align: center; }  /* A250 (S msg 11040): a mantra alone on its line (list point, step, table cell, paragraph) */  /* A250 (S msg 11037): every śloka and mantra block centred; the translation, «пословно» and the index stay as they were */
.verse .sk p { margin: 0 0 0.4em 0; }
/* A250d (S msg 11060): a list of mantras (is_mantra_list) — the block in the middle (width = the longest line), the lines begin on one left line */
.verse .sk.mantra-list { display: table; margin: 0 auto; max-width: 100%; text-align: left; }
.verse .sk.mantra-list p { margin: 0; text-align: left; padding-left: 1.2em; text-indent: -1.2em; }  /* margin 0: the row spacing as before (rows were one <p> with <br/>) */
.verse .vn { text-align: center; font-weight: 700; font-size: 1.15em; margin: 0 0 0.25em 0; }
.verse .vn .vt { position: relative; display: inline-block; width: 0; white-space: nowrap; margin-left: 0.4em; }
.verse .vn .vt i { font-weight: 400; font-size: 0.7em; opacity: 0.8; }
.wbw .w { font-weight: 700; font-style: italic; }
.tr { font-style: italic; }
.mood { border-left: 2.5pt solid #B8860B; background: #FBF4E6; }
.mood .ml { font-size: 0.72em; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #8B6508; margin: 0 0 0.3em 0; }
.mood .ml2 { margin-top: 0.7em; padding-top: 0.5em; border-top: 0.5pt solid #E3CFA8; }
.mood .mn { font-weight: 400; text-transform: none; letter-spacing: 0; }
.mood .mq { color: #2C1810; margin: 0 0 0.4em 0; }
.mood .mt { font-style: italic; margin: 0 0 0.4em 0; }
.mood .mv { margin: 0.5em 0; padding: 0.15em 0; }  /* A250: no left rule at a centred śloka */
.mood .mv-sa { font-style: italic; font-weight: 600; margin: 0 0 0.3em 0; }
.mood .mv-tr { margin: 0 0 0.2em 0; }
.mood .mv-ref { font-size: 0.78em; color: #5C3D2E; margin: 0; }
.mood .gap { color: #8B6508; }
.mood .ms { font-size: 0.78em; color: #5C3D2E; border-top: 0.5pt solid #E3CFA8; padding-top: 0.35em; margin: 0.6em 0 0 0; }
.srcnote { font-size: 0.85em; font-style: italic; color: #5C3D2E; }
.srcnote a { color: #8B6508; font-style: normal; }
.img { text-align: center; }
.imr { text-align: center; margin: 0.6em 0; break-inside: avoid; page-break-inside: avoid; }
.imr-i { display: inline-block; vertical-align: top; width: 31%; margin: 0 0.8%; text-align: center; }
.imr.n2 .imr-i { width: 40%; }
.imr.n1 .imr-i { width: 78mm; }   /* A305c (S msg 12499): one wide drawing, centred */
.instr:has(+ .imr) { break-after: avoid; page-break-after: avoid; }   /* the instruction stays with its picture */
.instr:has(+ .imr) { break-inside: avoid; page-break-inside: avoid; }   /* and whole: not one last line alone above the picture (EN p. 117) */
.imr-i img { width: 100%; height: auto; }
.imr-i figcaption { font-size: 0.72em; line-height: 1.25; color: #3a3a3a; margin-top: 0.2em; }
.img img { max-width: 100%; }
table.pairs { border-collapse: collapse; }
table.pairs td { vertical-align: top; padding: 0.1em 0; }
table.pairs td.pl { padding-right: 1.2em; }
table.pairs td.pn { padding-right: 0.5em; text-align: right; color: #5C3D2E; }
table.dt { border-collapse: collapse; width: 100%; font-size: 0.78em; line-height: 1.25; margin: 0.8em 0; }
table.dt th, table.dt td { text-align: left; vertical-align: top; padding: 0.25em 0.3em; border-bottom: 1px solid #E8DCC8; }
table.dt thead th { font-weight: 600; color: #5C3D2E; border-bottom: 1.5px solid #D4A843; vertical-align: bottom; }
table.dt tr.hl { background: #FBF0D9; }
table.dt tr.hl td:last-child { font-weight: 600; color: #8B6508; }
table.dt tr { break-inside: avoid; page-break-inside: avoid; }
ol.list, ul.bl { list-style: none; padding: 0; }
ol.list li { padding-left: 2.6em; text-indent: -2.6em; }
ol.list .n { display: inline-block; width: 2.2em; text-align: right; text-indent: 0; color: #5C3D2E; }
ul.bl li { padding-left: 1.2em; text-indent: -1.2em; }
ul.bl li::before { content: "– "; color: #B8860B; }
ul.bl.dot li::before { content: "•\\00a0\\00a0"; color: #5C3D2E; }
ul.bl.none li { padding-left: 0; text-indent: 0; margin: 0 0 0.6em; }
ul.bl.none li::before { content: none; }
ul.bl.none b.sa { color: inherit; }
ul.bl.none + ul.bl.dot { margin-top: 7mm; }   /* A304 (S msg 12455): 7.9 — clear gap after the glossary before the four general rules */
.instr { padding-left: 1.1em; text-indent: -1.1em; }
.instr::before { content: "•\\00a0\\00a0"; color: #5C3D2E; }
/* A259 «Памятка пуджари»: the name of a sheet part thin italic at the left (never alone at the bottom of a page); one bullet per mantra (bold) / action (plain); .gap = a wider gap between groups */
.cl h3 { font-style: italic; font-weight: 700; color: #9C7A4E; text-align: left; margin: 5mm 0 2.5mm 0; break-after: avoid; page-break-after: avoid; }
.cl-r { text-align: left; margin: 0.7mm 0 0 0; padding-left: 1.1em; text-indent: -1.1em; break-inside: avoid; page-break-inside: avoid; }
.cl-r::before { content: "•"; display: inline-block; width: 1.1em; text-indent: 0; color: #5C3D2E; }  /* fixed width = the text of every line (also after a mantra's own line break) begins at one x */
.cl-r.gap { margin-top: 2.5mm; }   /* A259d (S msg 12488/12494): narrow between rows, larger only around the actions (the sheet is app-only; kept for tests) */
.cl + p { margin-top: 2.5mm; text-align: left; }
.cl { break-inside: avoid; page-break-inside: avoid; }
.cl-r b.sa { white-space: pre-line; text-indent: 0; font-weight: 400; }  /* A259b (S msg 12262/12266): plain mantra weight on the sheet */
/* A299 (S msg 12305 «Памятка пуджари — короткая», v10): a whole part in ONE paragraph — name bold italic + colon, items plain (400), thin « · » between, small gaps between paragraphs; an item never breaks inside */
.cl-c { margin: 0 0 1.5mm 0; }
.cl-c p { margin: 0; text-align: left; text-indent: 0; hyphens: none; }
.cl-c .clt { font-style: italic; font-weight: 700; font-size: 115%; color: #9C7A4E; }  /* A299b (S msg 12358/12363): = .num */
.cl-c .cl-i { white-space: nowrap; }
.cl-c .cl-s { font-weight: 400; color: #5C3D2E; }
.cl-c b.sa { white-space: inherit; text-indent: 0; font-weight: 400; }
.pv-v { margin: 0.2em 0 0.6em 0.2em; padding-left: 0.8em; border-left: 0.6pt solid #999; font-style: italic; }  /* A250: the translation under a centred mantra — as .tr */
.pv-l { margin: 0; }
.sub { font-style: italic; color: #555; }
.ix-entry .ix-first { font-weight: 700; }
.ap .note { font-style: italic; color: #555; }
.ap-ref { font-size: 0.85em; color: #5C3D2E; font-style: italic; }
.ap-ref a { color: #8B6508; }
.ms a { color: #8B6508; }
.num { color: #9C7A4E; }
.part { text-align: center; }
.part .pl { color: #9C7A4E; letter-spacing: 0.14em; text-transform: uppercase; }
.part .pe { font-style: italic; color: #5C3D2E; }
.ppage { text-align: center; }
.pcap { font-style: italic; color: #3C281E; text-align: center; margin: 0; }
.porn { text-align: center; line-height: 1; margin: 0; }
.porn span { display: inline-block; vertical-align: middle; }
.porn .pln { width: 3.2em; border-top: 1px solid #D4A843; }
.porn .pdot { width: 0.25em; height: 0.25em; border-radius: 50%; background: #D4A843; margin: 0 0.3em; }
.porn .prh { width: 0.42em; height: 0.42em; background: #8B6508; transform: rotate(45deg); margin: 0 0.15em; }
"""


def font_face_css(urls: dict) -> str:
    spec = {"regular": (400, "normal"), "bold": (700, "normal"),
            "italic": (400, "italic"), "bolditalic": (700, "italic")}
    return "\n".join(
        f"@font-face {{ font-family: 'Noto Serif'; font-weight: {w}; font-style: {s}; src: url('{urls[k]}'); }}"
        for k, (w, s) in spec.items())


# ---------------------------------------------------------------- PRINT

PRINT_CSS = """
@page { size: 148mm 210mm; }
.imr.n1 .imr-i { width: 60mm; }   /* A328 (S msg 13022; coordinator): print only — the two 7.5 drawings 60 mm (77 % of 78 mm) so that the text with 08 and «Держите…» with 07 fit one page; app and EPUB keep BASE_CSS 78 mm */
@page :right { margin: 19mm 15mm 19mm 21mm; }
@page :left { margin: 19mm 21mm 19mm 15mm; }
@page cover { margin: 0; }
html { font-size: 9pt; }
body { margin: 0; line-height: 1.42; hyphens: manual; text-align: justify; orphans: 2; widows: 2; }
p { margin: 0 0 0.45em 0; }
/* A247 (S msg 12058): 9 pt body. The cover block must not be wider than the text box (112 mm) - otherwise Chromium shrinks the
   WHOLE PDF to ~76 %; the finished cover is drawn over the whole first page afterwards (build_print). Wide date tables: zoom. */
.coverpage { page: cover; break-after: page; width: 112mm; height: 160mm; overflow: hidden; }
.coverpage img { width: 112mm; height: 160mm; object-fit: cover; display: block; }
table.dt { zoom: 0.86; }
.blank { break-after: page; height: 1px; }
.titlepage { break-after: page; text-align: center; padding-top: 38mm; }
.titlepage .t1 { font-size: 21.6pt; font-weight: 700; color: #2C1810; line-height: 1.2; margin-bottom: 6mm; }
.titlepage .t2 { font-size: 11.7pt; font-style: italic; color: #5C3D2E; }
.titlepage .orn { color: #B8860B; font-size: 12.6pt; margin: 9mm 0; }
.titlepage img { width: 22mm; margin-top: 40mm; }
.imprint { break-after: page; padding-top: 140mm; font-size: 7.65pt; color: #5C3D2E; text-align: left; }
.toc { break-after: page; }
.toc h1, .ix h1 { font-size: 14.4pt; text-align: center; margin: 0 0 6mm 0; }
.toc ol { list-style: none; margin: 0; padding: 0; }
.toc li { display: flex; align-items: flex-end; text-align: left; }
.toc li.l1 { font-weight: 700; margin-top: 2.2mm; }
.toc li.l2 { padding-left: 5mm; font-size: 8.1pt; }
.toc li .tt { flex: 0 1 auto; }
.toc li .dots { flex: 1 0 4mm; border-bottom: 0.54pt dotted #999; margin: 0 1.5mm 0.8mm 1.5mm; }
.toc li a { color: inherit; text-decoration: none; }
.toc li .pg { flex: 0 0 auto; min-width: 7mm; text-align: right; font-variant-numeric: tabular-nums; }
.chap { break-before: page; }
.chap > h1 { font-size: 15.3pt; line-height: 1.2; margin: 6mm 0 2mm 0; text-align: center; }
.chap > .sub { margin-bottom: 4mm; }
.chap > h1 + * { margin-top: 5mm; }
h2 { font-size: 11.25pt; line-height: 1.25; margin: 6mm 0 2.5mm 0; text-align: left; break-after: avoid; }
.chap > h1, .subsec > h2 { text-align: center; }  /* A250 (S msg 10992, 10995): chapter and subchapter titles with the number — centred */
h3 { font-size: 9.45pt; margin: 4mm 0 1.5mm 0; text-align: left; break-after: avoid; }
h1, h2, h3 { break-inside: avoid; break-after: avoid; }  /* A293 (S msg 12089): a heading is never torn between pages and is not left alone at the bottom */
.subsec.sheet { break-before: page; border-top: 0; margin-top: 0; }  /* A259: 7.10 starts on a new page (2 pages, not 3) */
.cl { font-size: 95%; }  /* A259: the longest row «idaṁ ācamanīyaṁ klīṁ gaurāya … namaḥ — 3×» fits one line */
.subsec { border-top: 0.45pt solid #E8DCC8; margin-top: 5mm; }
/* A250d (S msg 11063): the space between a subchapter title and its first content is doubled (2.5 mm -> 5 mm; before a «Слова Гурудева» block 3 mm -> 6 mm); above the title unchanged */
.subsec > h2 { margin-bottom: 5mm; }
.subsec > h2 + .mood { margin-top: 6mm; }
.verse { margin: 2.5mm 0 3mm 0; text-align: left; }
/* A293 (S msg 12089, BBT practice): a verse is split at a page boundary only between PAIRS of lines (2+2, 2+4, 4+2 ...), never 1+n; 2-3 line verses
   are never split; a verse may stay at the bottom with its translation on the next page; a lead-in paragraph ending with a colon keeps with the verse */
.verse .sk.nb, .verse .sk.mantra-list { break-inside: avoid; }
.verse .sk .pr { display: block; break-inside: avoid; }
p.kp { break-after: avoid; }
.verse .sk { font-size: 9.5pt; line-height: 1.5; }  /* A293: mantras/ślokas a little larger than the 9 pt text */
.mantra-alone { font-size: 9.5pt; }
/* A293: intro chapters and Conclusion - first-line indent 4 mm, no space between paragraphs (puja instructions keep theirs) */
.lit > p:not(.sub):not(.instr):not(.srcnote), .lit .subsec > p:not(.instr):not(.srcnote) { text-indent: 4mm; margin: 0; }
.lit .mantra-alone { text-indent: 0; }
.verse .vn { font-size: 10.35pt; line-height: 1.3; break-after: avoid; }
.verse.mantra { margin: 1.5mm 0; }
.wbw { font-size: 7.92pt; line-height: 1.42; padding-left: 4mm; border-left: 0.54pt solid #D4B26A; margin: 1.5mm 0 1.5mm 1mm; text-align: left; }
.tr { padding-left: 4mm; border-left: 0.54pt solid #999; margin: 1.5mm 0 0 1mm; text-align: left; }
.mood { padding: 2.5mm 3.5mm; margin: 3mm 0; font-size: 9pt; break-inside: auto; text-align: justify; box-decoration-break: clone; -webkit-box-decoration-break: clone; }  /* A293 (S msg 12081): Gurudev's words 9 pt; S msg 1663: justified with syllable breaks, last line left */
.mood .ms, .mood .mv-ref, .mood .ml { text-align: left; }
.verse .tr, .pv-v { text-align: justify; }  /* S msg 1663: verse translations justified, with syllable breaks */
.mood .ml { font-size: 6pt; }  /* the label and the source line stay as small as before */
.mood .ms, .mood .mv-ref { font-size: 6.5pt; }
/* A293f (S msg 12113, 44а p.8): the frame fills the page - it may split between pages: >= 3 lines of a paragraph on both sides of the cut, the label never
   alone at the bottom (3 text lines after it), the source line never alone on the next page (with the last 3 lines), a verse inside whole; a short frame (class .short,
   ~8 lines) stays whole; the background and the gold line continue on both pages (clone) */
.mood.short, .mood .mv-sa, .mood p.nb { break-inside: avoid; }   /* (a paragraph < 6 lines cannot keep 3 + 3 lines - Chromium then ignores orphans/widows, so it is whole (.nb)) */
.mood .mv-ref { break-before: avoid; }
.mood .mv-sa { break-after: avoid; }   /* the label + verse never end a page without the first 3 lines of the translation */
.mood p { orphans: 3; widows: 3; }
.mood > div:not(.mv) { display: contents; }   /* (the quote wrapper: without a box of its own the paragraphs are siblings of the source line, so Chromium honours its break-before:avoid - it moves the last lines with it) */
.mood .ms { break-before: avoid; }
.img { margin: 3mm 0; break-inside: avoid; }
.img img { max-height: 95mm; }
.pairs { margin: 2mm 0; text-align: left; }
ol.list, ul.bl { margin: 2mm 0; text-align: left; }
h1 + .verse, h2 + .verse, h3 + .verse { break-before: avoid; }
.part { break-before: page; break-after: page; padding-top: 55mm; }
.part .pl { font-size: 9pt; margin: 0 0 4mm 0; }
.part h1 { font-size: 18pt; line-height: 1.25; margin: 0 0 10mm 0; text-align: center; }
.part .pe { font-size: 9.45pt; text-align: center; }
.toc li.l0 { font-weight: 700; margin-top: 4.5mm; text-transform: uppercase; letter-spacing: 0.06em; font-size: 8.1pt; color: #5C3D2E; }
.ix { break-before: page; }
.ix .note { font-size: 7.65pt; font-style: italic; color: #555; text-align: center; margin-bottom: 5mm; }
.ix-entry { margin: 0 0 3mm 0; text-align: left; break-inside: avoid; font-size: 8.1pt; }
.ix-entry .ix-head { display: flex; align-items: baseline; }
.ix-entry .ix-first { flex: 0 1 auto; }
.ix-entry .dots { flex: 1 0 4mm; border-bottom: 0.54pt dotted #999; margin: 0 1.5mm 0.8mm 1.5mm; }
.ix-entry .pg { flex: 0 0 auto; text-align: right; }
.ix-entry .pg a { color: inherit; text-decoration: none; }
.ix-entry .wbw { font-size: 7.47pt; margin: 0.8mm 0 0.8mm 1mm; }
.ix-entry .tr { font-size: 7.74pt; margin: 0.8mm 0 0 1mm; }
.ap { break-before: page; }
.ap > h1 { font-size: 14.4pt; text-align: center; margin: 0 0 4mm 0; }
.ap > .note { font-size: 7.65pt; text-align: center; margin-bottom: 5mm; }
.ap-block { margin: 0 0 4mm 0; }
.ap-block > h2 { border-top: 0.45pt solid #E8DCC8; padding-top: 2mm; margin-top: 5mm; }
.ap-ref { margin: 0 0 2mm 0; text-align: left; }
.mood.ap-q { break-inside: auto; }
.ap-block > h2, .ap-ref, .mood .ml, .mood .ml2 { break-after: avoid; }
.ms a { text-decoration: none; }
.pp .ppage { break-before: page; height: 168mm; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.pp .pimg img { height: 128mm; width: auto; max-width: 100%; object-fit: contain; display: block; }
.pp .pcap { font-size: 11.7pt; line-height: 1.3; margin-top: 6mm; }
.pp .porn { margin-top: 4mm; font-size: 9pt; }
"""


# A293 (S msg 12069): Chromium PDF does not hyphenate (hyphens:auto has no dictionary) - soft hyphens U+00AD are inserted into the print HTML.
_SKIP_CLASS = re.compile(r"\b(toc|ix|sk|sa|vn|part|titlepage|imprint|coverpage|pcap|porn|ml|ml2|ms|mv-sa|mv-ref|mv-l|num|pl|pv-l|ap-ref|ix-entry|pvl|wbw|pairs|cl|cl-r|list|bl|dt|imr|note|ap-q|mantra-alone)\b")
_VOID = {"br", "img", "meta", "hr", "link", "input"}
_WORD = re.compile(r"(?<![\ẁ-ͯ­])([A-Za-z]{6,}|[А-Яа-яЁё]{6,})(?![\ẁ-ͯ­])")
_PYPHEN = {}


_IAST_RUN = re.compile(r"[A-Za-zĀ-ɏḀ-ỿ]{6,}")
_IAST_UNIT = re.compile(r"kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|Kh|Gh|Ch|Jh|Ṭh|Ḍh|Th|Dh|Ph|Bh|[ṁṃḥ]|[aāiīuūṛṝḷḹeoAĀIĪUŪṚṜḶḸEO]|.", re.S)
_IAST_V = set("aāiīuūṛṝḷḹeoAĀIĪUŪṚṜḶḸEO")


def iast_hyphenate(word: str) -> str:
    """A293 (S msg 1663): syllables of an IAST word - a break BEFORE a consonant that is followed by a vowel (kṛṣ-ṇa, bha-ga-vān, sā-dha-na);
    bh kh gh ch jh ṭh ḍh th dh ph are one consonant (never split); ṁ ṃ ḥ stay with the preceding vowel; at least 2 letters on both sides."""
    units = _IAST_UNIT.findall(word)
    out, left = [], 0
    for i, u in enumerate(units):
        is_c = u not in _IAST_V and u not in ("ṁ", "ṃ", "ḥ") and u[0].isalpha()
        nxt_v = i + 1 < len(units) and units[i + 1] in _IAST_V
        # a consonant + r/y/v/l + vowel is one onset (vi-gra-ha, not vig-ra-ha): a break before the consonant, never before the r/y/v/l after a consonant
        onset = i + 2 < len(units) and units[i + 1] in ("r", "y", "v", "l") and units[i + 2] in _IAST_V
        semi_after_c = u in ("r", "y", "v", "l") and i > 0 and units[i - 1] not in _IAST_V and units[i - 1] not in ("ṁ", "ṃ", "ḥ")
        if i > 0 and is_c and (nxt_v or onset) and not semi_after_c and left >= 2:   # (the right piece has at least 2 letters)
            out.append(SHY_CHAR)
            left = 0
        out.append(u)
        left += len(u)
    return "".join(out)


def hyphenate_html(body: str, lang: str, nohyph=frozenset()) -> str:
    """Soft hyphens in running text only: not in headings, contents, index, mantras/ślokas (.sk, b.sa, lang sa-*), words < 6 letters,
    IAST words with diacritics (the word regex needs a pure A–z / А–я run); Latin words only in the English book, Cyrillic only in the others."""
    import pyphen
    en = lang == "en"
    key = "en_US" if en else "ru_RU"
    if key not in _PYPHEN:
        _PYPHEN[key] = pyphen.Pyphen(lang=key, left=3, right=3)
    dic = _PYPHEN[key]
    latin = re.compile(r"[A-Za-z]")

    def fix(m):
        w = m.group(1)
        if bool(latin.match(w)) != en:
            return w
        if w.lower() in nohyph:   # a word that was split across a page boundary - no soft hyphens in it (A293, S msg 12073)
            return w
        return dic.inserted(w, hyphen=SHY_CHAR)

    def part(m):   # a piece between em dashes: a token with a diacritic (IAST word / compound with one) is Sanskrit - syllables by the Sanskrit rule (S msg 1663)
        t = m.group(0)
        if re.search(r"[À-ɏḀ-ỿ̀-ͯ]", t):
            if re.search(r"[-‑]", t):   # an IAST compound with a hyphen breaks only at its own hyphen (sac-cid-ānanda- / vigraha)
                return t
            t = unicodedata.normalize("NFC", t)
            return _IAST_RUN.sub(lambda r: iast_hyphenate(r.group(0)) if r.group(0).lower() not in nohyph else r.group(0), t)
        return _WORD.sub(fix, t)

    def tok(m):
        return re.sub(r"[^—–]+", part, m.group(0))

    out, stack, pos = [], [], 0
    for tm in re.finditer(r"<(/?)([a-zA-Z0-9]+)([^>]*)>", body):
        text = body[pos:tm.start()]
        skip = any(s for _, s in stack)
        out.append(text if skip or not text.strip() else re.sub(r"\S+", tok, text))
        out.append(tm.group(0))
        pos = tm.end()
        closing, tag, attrs = tm.group(1), tm.group(2).lower(), tm.group(3)
        if closing:
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == tag:
                    del stack[i:]
                    break
        elif tag not in _VOID and not attrs.rstrip().endswith("/"):
            cls = re.search(r'class="([^"]*)"', attrs)
            lg = re.search(r'lang="([^"]*)"', attrs)
            skip_this = tag in ("h1", "h2", "h3", "style", "title", "script") or bool(cls and _SKIP_CLASS.search(cls.group(1))) \
                or bool(lg and lg.group(1).startswith("sa"))
            stack.append((tag, skip_this))
    out.append(body[pos:])
    return "".join(out)


SHY_CHAR = "­"


def nbsp_dashes(body: str) -> str:
    """A293 (S msg 12081 sample): a line of the print PDF must not begin with « — » - the space before an em dash becomes U+00A0 in the text
    (not in tags / attributes; a dash with no space before it, e.g. a direct-speech line start, is left alone)."""
    def fix(t):
        t = re.sub(r" +—", "\u00a0—", t)
        # A293 (S msg 12089 «лекция № / 10183»): a number never parts from its sign / abbreviation: «№ 10183», «No. 5», «с. 255», «гл. 7», «т. 1», «p. 12», «ch. 7»
        t = re.sub(r"(№|\bNo\.|\b(?:с|гл|т|стр|ст|рис|пп|лл|лекц|p|pp|ch|vol|Ch|Vol|Fig|fig)\.|\b(?:Lecture|lecture|лекция|лекции)(?= \d)) +(?=\d)", "\\1\u00a0", t)
        return t
    # A293f (S msg 12113, «Стандарты» 44а p.11): a line does not begin with «—» even when the dash has NO space before it («—already», «word</i>—»):
    # U+2060 (word joiner) before such a dash removes the line-break opportunity there; the same between a hyphen and the nbsp before the dash
    # (a break after the hyphen: «sukīrtanānu- — следует»). U+2060 is removed from the PDF text layer in build_print.
    block = re.compile(r"<(?:/?(?:p|div|li|td|th|tr|h[1-6]|section|ol|ul|table)|br)\b", re.I)
    last, out = "\n", []
    for p in re.split(r"(<[^>]*>)", body):
        if p.startswith("<"):
            if block.match(p):
                last = "\n"
            out.append(p)
            continue
        t = fix(p)
        t = re.sub("(?<=[-‐‑‒]) —", "⁠ —", t)
        t = re.sub("—", lambda m, t=t, last=last: ("⁠" if (t[m.start() - 1] if m.start() else last) not in "  ⁠\n\t" else "") + "—", t)
        out.append(t)
        if t:
            last = t[-1]
    return "".join(out)


def pair_verse_lines(body: str, keep_instr: bool = False) -> str:
    """A293: every stanza of a verse/mantra block of >= 4 lines is cut into pairs of lines (<span class="pr">, never broken inside); a block of
    <= 3 lines is one unbreakable block (class nb); a paragraph that ends with a colon before a verse gets class kp (kept with the verse)."""
    def sk(m):
        cls, attrs, inner = m.group(1), m.group(2) or "", m.group(3)
        ps = re.findall(r"<p>(.*?)</p>", inner, re.S)
        if not ps:
            return m.group(0)
        if sum(p.count("<br/>") + 1 for p in ps) <= 3:
            return f'<div class="{cls} nb"{attrs}>{inner}</div>'
        out = []
        for p in ps:
            ls = p.split("<br/>")
            groups, i = [], 0
            while i < len(ls):
                if len(ls) - i == 3:
                    groups.append(ls[i:])
                    break
                groups.append(ls[i:i + 2])
                i += 2
            out.append("<p>" + "".join('<span class="pr">' + "<br/>".join(g) + "</span>" for g in groups) + "</p>")
        return f'<div class="{cls}"{attrs}>' + "".join(out) + "</div>"

    # (a block of the class «sk mantra-list» does not match: it stays one unbreakable block by CSS)
    body = re.sub(r'<div class="(sk)"( lang="[^"]*")?>(.*?)</div>', sk, body, flags=re.S)
    if keep_instr:   # A297 (retell only): an instruction that ends with a colon stays with the next mantra (7.3 «…произнося мантру:»)
        body = re.sub(r'<p class="instr">((?:(?!</p>).)*:)</p>(\s*)<div class="verse', r'<p class="instr kp">\1</p>\2<div class="verse', body, flags=re.S)
    return re.sub(r'<p>((?:(?!</p>).)*:)</p>(\s*)<div class="verse', r'<p class="kp">\1</p>\2<div class="verse', body, flags=re.S)


def page_end_words(doc) -> set:
    """Words split by a (soft-)hyphen break across a page boundary: the last text line of a page ends with U+2010 (Chromium's hyphen at a soft
    hyphen; real hyphens are U+002D) - the word = that fragment + the start of the first line of the next page."""
    mm = 72 / 25.4
    words = set()

    def lines(pg):
        out = []
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).replace("­", "").strip()   # (before the clean-up the text layer still has the invisible soft hyphens)
                if t:
                    out.append((l["bbox"][1], t))
        return sorted(out)

    for pno in range(len(doc) - 1):
        a = lines(doc[pno])
        if not a or not a[-1][1].endswith("‐"):
            continue
        b = lines(doc[pno + 1])
        if not b:
            continue
        pre = re.findall(r"[^\W\d_]+", a[-1][1].split()[-1])
        post = re.findall(r"[^\W\d_]+", b[0][1].split()[0])
        if pre and post:
            words.add((pre[-1] + post[0]).lower())
    return words


# A297: the retelling at the start of a chapter (only --quotes retell; was inline style in the A295 sample)
RETELL_CSS = """
section.chap p.pr-l { text-align: left; font-size: 9pt; font-weight: 700; color: #000; margin: 6.5mm 0 1.5mm 0; break-after: avoid; }
.mood.pr { margin-top: 0; }
"""


def print_html(ed: Edition, fonts_url: dict, toc_pages=None, verse_pages=None, mood_pages=None, nohyph=frozenset()) -> str:
    ed.show_wbw = False  # A242
    ed.print_mode = True  # A293f: frames «Слова Гурудева» get class .short
    s, b = ed.s, ed.book
    pg = (lambda key: str(toc_pages.get(key, ""))) if toc_pages else (lambda key: "000")
    parts = [f'<div class="coverpage"><img src="cover.jpg" alt="{esc(s["cover"])}"/></div>',
             '<div class="blank"></div>',
             f'<div class="titlepage"><div class="t1">{esc(b["title"])}</div>'
             f'<div class="orn">❦</div>' + (f'<div class="t2">{esc(b["subtitle"])}</div>' if b.get("subtitle") else "") +
             f'<img src="media/common/ca-logo.png" alt=""/></div>',
             f'<div class="imprint">' + (f'<p>{esc(b["subtitle"])}</p>' if b.get("subtitle") else "") +
             f'<p>{esc(s["version"])} {ed.version}</p>'
             f'<p>{esc(s["app"])}<br/>{esc(APP_URL)}</p></div>']
    toc = [f'<div class="toc"><h1>{esc(s["toc"])}</h1><ol>']
    for kind, si in ed.layout:
        if kind == "part":
            toc.append(f'<li class="l0"><span class="tt">{ed.part_title_html(si)}</span><span class="dots"></span>'
                       f'<a class="pg" href="#p{si}">{pg(f"p{si}")}</a></li>')
            continue
        sec = b["sections"][si]
        toc.append(f'<li class="l1"><span class="tt">{ed.label_html(si)}</span><span class="dots"></span>'
                   f'<a class="pg" href="#s{si}">{pg(f"s{si}")}</a></li>')
        for sj, sub in enumerate(sec.get("subsections", [])):
            toc.append(f'<li class="l2"><span class="tt">{ed.label_html(si, sj)}</span><span class="dots"></span>'
                       f'<a class="pg" href="#s{si}-{sj}">{pg(f"s{si}-{sj}")}</a></li>')
    if ed.appendix:
        toc.append(f'<li class="l1"><span class="tt">{esc(s["appendix"])}</span><span class="dots"></span>'
                   f'<a class="pg" href="#ap">{pg("ap")}</a></li>')
    toc.append(f'<li class="l1"><span class="tt">{esc(s["index"])}</span><span class="dots"></span>'
               f'<a class="pg" href="#ix">{pg("ix")}</a></li></ol></div>')
    parts.append("".join(toc))
    for kind, si in ed.layout:
        if kind == "part":
            parts.append(ed.part_html(si))
            continue
        sh = ed.section_html(si, b["sections"][si])
        if ed.nums[si] is None and b["sections"][si].get("layout") != "portraits":   # A293: intro chapters and the Conclusion - indented paragraphs
            sh = sh.replace('<section class="chap"', '<section class="chap lit"', 1)
        parts.append(sh)
    if ed.appendix:
        mp = (lambda mid: str(mood_pages.get(mid, ""))) if mood_pages else (lambda mid: "000")
        parts.append(ed.appendix_html(lambda mid, si: f'{esc(s["pages"])}\u00a0<a href="#{mid}">{mp(mid)}</a>'))
    ix = [f'<div class="ix" id="ix"><h1>{esc(s["index"])}</h1><p class="note">{esc(s["index_note"])}</p>']
    for e in ed.index:
        if verse_pages:
            seen, links = set(), []
            for vid, _ in e["ids"]:
                p = verse_pages.get(vid)
                if p and p not in seen:
                    seen.add(p)
                    links.append(f'<a href="#{vid}">{p}</a>')
            nums = ", ".join(links)
        else:
            nums = ", ".join(f'<a href="#{vid}">000</a>' for vid, _ in e["ids"])
        ix.append(f'<div class="ix-entry"><div class="ix-head"><span class="ix-first" lang="{sa_lang(e["first"])}">'
                  f'{esc(e["first"])}</span><span class="dots"></span><span class="pg">{nums}</span></div>')
        if e["translation"]:
            ix.append(f'<p class="tr">{lines_br(e["translation"])}</p>')
        ix.append("</div>")
    ix.append("</div>")
    parts.append("".join(ix))
    css = font_face_css(fonts_url) + BASE_CSS + PRINT_CSS + (RETELL_CSS if ed.quotes == "retell" else "")
    return (f'<!DOCTYPE html><html lang="{ed.html_lang}"><head><meta charset="utf-8"/>'
            f'<title>{esc(b["title"])}</title><style>{css}</style></head><body>\n'
            + hyphenate_html(pair_verse_lines(nbsp_dashes("\n".join(parts)), ed.quotes == "retell"), ed.lang, nohyph) + "\n</body></html>")


def chrome_pdf(chrome: Path, html_file: Path, pdf_file: Path, profile: Path):
    if pdf_file.exists():
        pdf_file.unlink()
    cmd = [str(chrome), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           "--disable-extensions", f"--user-data-dir={profile}", "--no-pdf-header-footer",
           "--run-all-compositor-stages-before-draw", "--virtual-time-budget=20000",
           f"--print-to-pdf={pdf_file}", html_file.resolve().as_uri()]
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    subprocess.run(cmd, check=True, capture_output=True, timeout=600, creationflags=flags)
    if not pdf_file.is_file():
        sys.exit(f"Chrome did not write {pdf_file}")


def dest_pages(doc):
    """1-based page of every link target (Chrome writes named destinations)."""
    return {name: d["page"] + 1 for name, d in doc.resolve_names().items() if d.get("page", -1) >= 0}


def build_print(ed: Edition, fonts: dict, chrome: Path, work: Path, out_pdf: Path):
    work.mkdir(parents=True, exist_ok=True)
    shutil.copy(COVER, work / "cover.jpg")
    shutil.copytree(PUBLIC / "media", work / "media", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("desktop.ini"))
    write_masked_portraits(work / "media")
    furl = {k: Path(v).resolve().as_uri() for k, v in fonts.items()}
    profile = work / "chrome-profile"
    html1, pdf1 = work / "pass1.html", work / "pass1.pdf"
    nohyph: set = set()   # A293: words that Chromium split across a page boundary lose their soft hyphens (repeat until none left)
    for _ in range(8):
        html1.write_text(print_html(ed, furl, nohyph=nohyph), encoding="utf-8")
        chrome_pdf(chrome, html1, pdf1, profile)
        d1 = fitz.open(pdf1)
        new = page_end_words(d1) - nohyph
        if not new:
            break
        nohyph |= new
        d1.close()
    print(f"[{ed.lang}] page-end split words without soft hyphens: {len(nohyph)}", flush=True)
    toc_keys = []
    for si, sec in enumerate(ed.book["sections"]):
        toc_keys.append(f"s{si}")
        toc_keys += [f"s{si}-{sj}" for sj in range(len(sec.get("subsections", [])))]
    toc_keys += [f"p{pi}" for pi in range(len(ed.parts))]
    if ed.appendix:
        toc_keys.append("ap")
    toc_keys.append("ix")
    mood_keys = [mid for mid, *_ in ed.appendix]
    names = dest_pages(d1)
    missing = [k for k in toc_keys if k not in names]
    missing += [vid for e in ed.index for vid, _ in e["ids"] if vid not in names]
    missing += [mid for mid in mood_keys if mid not in names]
    if missing:
        sys.exit(f"pass 1: no PDF destination for {missing[:10]}")
    toc_pages = {k: names[k] for k in toc_keys}
    verse_pages = {vid: names[vid] for e in ed.index for vid, _ in e["ids"]}
    mood_pages = {mid: names[mid] for mid in mood_keys}
    n1 = len(d1)
    d1.close()

    html2, pdf2 = work / "pass2.html", work / "pass2.pdf"
    html2.write_text(print_html(ed, furl, toc_pages, verse_pages, mood_pages, nohyph), encoding="utf-8")
    chrome_pdf(chrome, html2, pdf2, profile)
    doc = fitz.open(pdf2)
    # A293: Chromium writes every soft hyphen that did not break a line as an invisible glyph with ActualText U+00AD into the text layer
    # (search / copy would see «любо­вью»). The glyph is removed (its Td offset stays: it has the position of the next glyph).
    # (also the variant «f·SHY·f» = ligature glyph + the SHY glyph last in the span: the last glyph goes, U+00AD leaves the ActualText)
    _shy = re.compile(rb"/Span\s*<<\s*/ActualText\s*<FEFF((?:[0-9A-Fa-f]{4})*?(?:00AD|2060)(?:[0-9A-Fa-f]{4})*)>\s*>>\s*BDC(.*?)EMC", re.S)   # A293f: U+2060 (word joiner before «—») goes the same way

    def _unshy(m):
        txt = b"".join(m.group(1)[i:i + 4] for i in range(0, len(m.group(1)), 4) if m.group(1)[i:i + 4].upper() not in (b"00AD", b"2060"))
        body = m.group(2)
        last = list(re.finditer(rb"\s*<[0-9A-Fa-f]{4}>\s*Tj", body))
        body = body[:last[-1].start()] + body[last[-1].end():] if last else body
        if not txt:   # the span was only the SHY glyph: no marked content left
            return body
        return b"/Span<</ActualText <FEFF" + txt + b"> >> BDC" + body + b"EMC"

    for page in doc:
        for xr in page.get_contents():
            raw = doc.xref_stream(xr)
            new = _shy.sub(_unshy, raw)
            if new != raw:
                doc.update_stream(xr, new)
    # A293f: a «Слова Гурудева» frame that continues on the next page is stretched by Chromium to the page bottom - the empty tail
    # under the last line (more than the 2.5 mm padding) is painted white, so that the frame ends right after its text.
    for page in doc:
        boxes = [g["rect"] for g in page.get_drawings() if g.get("fill") and tuple(round(c, 2) for c in g["fill"]) == (0.98, 0.96, 0.90) and g["rect"].height > 30]
        if not boxes:
            continue
        ys = [l["bbox"][3] for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) if "".join(s["text"] for s in l["spans"]).strip()]
        for r in boxes:
            inside = [y for y in ys if r.y0 < y <= r.y1 + 1]
            if inside and r.y1 - max(inside) > 16:
                page.draw_rect(fitz.Rect(r.x0 - 2, max(inside) + 7, r.x1 + 2, r.y1 + 1), color=None, fill=(1, 1, 1), width=0)
    # Night 21.10.2026: Chromium on the Linux server lays the cover picture at ~76 % of the page (317 x 451 pt of
    # 420 x 595, also in the 19./20.10 builds) — the cover is drawn again over the whole first page, edge to edge.
    doc[0].insert_image(doc[0].rect, filename=str(work / "cover.jpg"), keep_proportion=False)
    # Check pass 2 kept the layout of pass 1 (section starts).
    # (a verse listed twice on one page is linked once, so it has no destination)
    names2 = dest_pages(doc)
    check = {k: names2.get(k) for k in toc_keys}
    ref_pages = {**verse_pages, **mood_pages}
    if check != toc_pages or any(v in names2 and names2[v] != p for v, p in ref_pages.items()):
        diff = {k: (toc_pages[k], check.get(k)) for k in toc_pages if toc_pages[k] != check.get(k)}
        diff.update({v: (p, names2.get(v)) for v, p in ref_pages.items() if v in names2 and names2[v] != p})
        sys.exit(f"pass 2 layout differs from pass 1: {diff}")

    # Running headers, page numbers, bookmarks.
    sections = ed.book["sections"]
    starts = sorted((toc_pages[f"s{si}"], ed.label(si)) for si in range(len(sections)))
    first_toc_page = 5
    ix_page = toc_pages["ix"]
    ap_page = toc_pages.get("ap", ix_page)
    f_it = fitz.Font(fontfile=str(fonts["italic"]))
    f_rg = fitz.Font(fontfile=str(fonts["regular"]))
    col = (0.36, 0.24, 0.18)
    mm = 72 / 25.4
    # Parampara pages: no running header, no page number (Satkirti 06.10/07.10).
    bare = set()
    for si, sec in enumerate(sections):
        if sec.get("layout") == "portraits":
            p0 = toc_pages[f"s{si}"]
            n_p = sum(1 for it in sec.get("content", []) if it.get("type") == "portrait")
            bare |= set(range(p0, p0 + n_p))
    start_set = ({p for p, _ in starts} | {ix_page, ap_page, first_toc_page}
                 | {toc_pages[f"p{pi}"] for pi in range(len(ed.parts))})
    for pno in range(len(doc)):
        num = pno + 1
        if num < first_toc_page:
            continue
        if num in bare:
            continue
        page = doc[pno]
        page.wrap_contents()  # Chrome leaves its content transform active
        w = page.rect.width
        right = num % 2 == 1
        left_m, right_m = (21 * mm, 15 * mm) if right else (15 * mm, 21 * mm)
        cx = left_m + (w - left_m - right_m) / 2
        tw = fitz.TextWriter(page.rect)
        if num not in start_set:
            if num >= ix_page:
                head = ed.s["index"]
            elif num >= ap_page:
                head = ed.s["appendix"]
            elif num < starts[0][0]:
                head = ed.s["toc"]
            else:
                head = [t for p, t in starts if p <= num][-1]
            size = 7.8
            maxw = w - left_m - right_m
            while f_it.text_length(head, fontsize=size) > maxw and size > 6:
                size -= 0.2
            if f_it.text_length(head, fontsize=size) > maxw:
                while f_it.text_length(head + "…", fontsize=size) > maxw:
                    head = head[:-1]
                head = head.rstrip() + "…"
            hw = f_it.text_length(head, fontsize=size)
            tw.append((cx - hw / 2, 12.5 * mm), head, font=f_it, fontsize=size)
            page.draw_line((left_m, 14.2 * mm), (w - right_m, 14.2 * mm), color=(0.85, 0.78, 0.66), width=0.4)
        label = str(num)
        lw = f_rg.text_length(label, fontsize=8.5)
        tw.append((cx - lw / 2, page.rect.height - 10 * mm), label, font=f_rg, fontsize=8.5)
        tw.write_text(page, color=col)
    toc = [[1, ed.s["cover"], 1], [1, ed.s["toc"], first_toc_page]]
    for kind, si in ed.layout:
        if kind == "part":
            toc.append([1, ed.part_title(si), toc_pages[f"p{si}"]])
            continue
        lvl = 2 if ed.part_of[si] is not None else 1
        toc.append([lvl, ed.label(si), toc_pages[f"s{si}"]])
        for sj, sub in enumerate(sections[si].get("subsections", [])):
            toc.append([lvl + 1, ed.label(si, sj), toc_pages[f"s{si}-{sj}"]])
    if ed.appendix:
        toc.append([1, ed.s["appendix"], ap_page])
    toc.append([1, ed.s["index"], ix_page])
    doc.set_toc(toc)
    doc.set_metadata({"title": ed.full_title(), "author": "Chaitanya Academy",
                      "subject": ed.book.get("subtitle") or ed.book["title"], "creator": "build_formats.py", "producer": "Chrome + PyMuPDF"})
    doc.subset_fonts()
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    tmp = work / "final.pdf"
    doc.save(tmp, garbage=4, deflate=True)
    doc.close()
    shutil.copy(tmp, out_pdf)
    return {"pages": n1, "toc_pages": toc_pages, "mood_pages": mood_pages}


# ---------------------------------------------------------------- EPUB

EPUB_CSS = """
body { margin: 0 3%; line-height: 1.45; }
p { margin: 0 0 0.5em 0; }
h1 { font-size: 1.5em; margin: 0.6em 0 0.4em 0; line-height: 1.2; }
h2 { font-size: 1.2em; margin: 1.4em 0 0.5em 0; line-height: 1.25; page-break-after: avoid; }
h3 { font-size: 1.05em; margin: 1em 0 0.4em 0; page-break-after: avoid; }
.verse { margin: 0.8em 0 1em 0; }
.verse .sk { line-height: 1.55; }
.verse.mantra { margin: 0.4em 0; }
.subsec.sheet { page-break-before: always; break-before: page; }  /* A259 */
.subsec > h2 { margin-bottom: 1em; }  /* A250d (S msg 11063): the space under a subchapter title doubled (0.5em -> 1em) */
.subsec > h2 + .mood { margin-top: 1.2em; }
.chap > h1, .subsec > h2 { text-align: center; }  /* A250 (S msg 10992, 10995): as in print; the ślokas are bold already (BASE_CSS .verse .sk) */
.wbw { font-size: 0.9em; padding-left: 0.8em; border-left: 1px solid #D4B26A; margin: 0.4em 0 0.4em 0.2em; }
.tr { padding-left: 0.8em; border-left: 1px solid #999; margin: 0.4em 0 0 0.2em; }
.mood { padding: 0.6em 0.9em; margin: 0.9em 0; font-size: 0.93em; }
.img { margin: 0.8em 0; }
.pairs { margin: 0.5em 0; }
ol.list, ul.bl { margin: 0.5em 0; }
ul.bl.none + ul.bl.dot { margin-top: 1.4em; }
.cover { text-align: center; margin: 0; padding: 0; }
.cover img { max-width: 100%; max-height: 100%; }
.title { text-align: center; margin-top: 20%; }
.title .t1 { font-size: 1.8em; font-weight: 700; color: #2C1810; }
.title .t2 { font-style: italic; color: #5C3D2E; margin-top: 1em; }
.title .orn { color: #B8860B; font-size: 1.4em; margin: 0.8em 0; }
.title .imp { font-size: 0.8em; color: #5C3D2E; margin-top: 3em; }
.title img { width: 25%; margin-top: 2em; }
nav ol { list-style: none; padding-left: 0; }
nav ol ol { padding-left: 1.2em; }
.ix .note { font-size: 0.85em; font-style: italic; color: #555; }
.ix-entry { margin: 0 0 1em 0; }
.ix-entry .refs { font-size: 0.85em; }
.ap-block > h2 { border-top: 1px solid #E8DCC8; padding-top: 0.5em; }
.ap-ref { margin: 0 0 0.6em 0; }
.part { margin-top: 30%; }
.part .pl { font-size: 0.9em; margin: 0 0 0.6em 0; }
.part h1 { font-size: 1.7em; margin: 0 0 1.5em 0; }
.ppage { page-break-before: always; margin: 0; padding-top: 1em; }
.ppage img { max-width: 100%; max-height: 80vh; height: auto; }
.pcap { font-size: 1.15em; margin-top: 0.8em; }
.porn { margin-top: 0.6em; }
"""


def xhtml(lang: str, title: str, body: str, extra_ns: str = "") -> str:
    return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"{extra_ns} '
            f'lang="{lang}" xml:lang="{lang}"><head><meta charset="utf-8"/><title>{esc(title)}</title>'
            '<link rel="stylesheet" type="text/css" href="style.css"/></head>'
            f"<body>{body}</body></html>")


def subset_font(src: Path, dst: Path, text: str):
    from fontTools import subset
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    font = subset.load_font(str(src), opts)
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    subset.save_font(font, str(dst), opts)


def build_epub(ed: Edition, fonts: dict, out_epub: Path, work: Path):
    ed.show_wbw = True  # A242: only the printed book leaves them out
    b, s, L = ed.book, ed.s, ed.html_lang
    files = {}  # name -> str/bytes
    sec_files = []
    for si, sec in enumerate(b["sections"]):
        name = f"sec{si:02d}.xhtml"
        sec_files.append(name)
        files[name] = xhtml(L, ed.label(si), ed.section_html(si, sec, epub=True))
    # verse index
    vfile = {vid: sec_files[si] for (vid, si) in ed.verse_ids.values()}
    ix = [f'<section class="ix" id="ix"><h1>{esc(s["index"])}</h1><p class="note">{esc(s["index_note_epub"])}</p>']
    for e in ed.index:
        seen, refs = set(), []
        for vid, si in e["ids"]:
            if si in seen:
                continue
            seen.add(si)
            refs.append(f'<a href="{vfile[vid]}#{vid}">{ed.label_html(si)}</a>')
        ix.append(f'<div class="ix-entry"><p class="ix-first" lang="{sa_lang(e["first"])}">{esc(e["first"])}</p>'
                  f'<p class="refs">→ {" · ".join(refs)}</p>')
        if e["wbw"]:
            ix.append(f'<p class="wbw">{wbw_html(e["wbw"])}</p>')
        if e["translation"]:
            ix.append(f'<p class="tr">{lines_br(e["translation"])}</p>')
        ix.append("</div>")
    ix.append("</section>")
    files["index.xhtml"] = xhtml(L, s["index"], "".join(ix))
    if ed.appendix:
        files["appendix.xhtml"] = xhtml(L, s["appendix"], ed.appendix_html(
            lambda mid, si: f'<a href="{sec_files[si]}#{mid}">→ {ed.label_html(si)}</a>'))
    part_files = []
    for pi in range(len(ed.parts)):
        part_files.append(f"part{pi + 1}.xhtml")
        files[part_files[-1]] = xhtml(L, ed.part_title(pi), ed.part_html(pi))
    files["cover.xhtml"] = xhtml(L, s["cover"], f'<div class="cover"><img src="cover.jpg" alt="{esc(s["cover"])}"/></div>')
    files["title.xhtml"] = xhtml(L, b["title"],
        f'<div class="title"><p class="t1">{esc(b["title"])}</p><p class="orn">❦</p>'
        + (f'<p class="t2">{esc(b["subtitle"])}</p>' if b.get("subtitle") else "") +
        f'<p class="imp">{esc(s["version"])} {ed.version}<br/>{esc(s["app"])}<br/><a href="{APP_URL}">{APP_URL}</a></p>'
        f'<img src="media/common/ca-logo.png" alt=""/></div>')
    # nav
    # contents tree: (label, href, children) - front matter, parts > chapters > subsections
    tree, cur = [(b["title"], "title.xhtml", [])], None
    for kind, si in ed.layout:
        if kind == "part":
            cur = (ed.part_title(si), part_files[si], [])
            tree.append(cur)
            continue
        f = sec_files[si]
        node = (ed.label(si), f, [(ed.label(si, sj), f"{f}#s{si}-{sj}", [])
                                  for sj in range(len(b["sections"][si].get("subsections", [])))])
        if ed.part_of[si] is not None and cur is not None:
            cur[2].append(node)
        else:
            cur = None
            tree.append(node)
    if ed.appendix:
        tree.append((s["appendix"], "appendix.xhtml", []))
    tree.append((s["index"], "index.xhtml", []))

    def nav_li(node):
        label, href, kids = node
        sub = ("<ol>" + "".join(nav_li(k) for k in kids) + "</ol>") if kids else ""
        return f'<li><a href="{href}">{esc(label)}</a>{sub}</li>'

    order = 0

    def ncx_point(node):
        nonlocal order
        order += 1
        label, href, kids = node
        me = (f'<navPoint id="np{order}" playOrder="{order}"><navLabel><text>{esc(label)}</text></navLabel>'
              f'<content src="{href}"/>')
        return me + "".join(ncx_point(k) for k in kids) + "</navPoint>"

    nav = [f'<nav epub:type="toc" id="toc"><h1>{esc(s["toc"])}</h1><ol>' + "".join(nav_li(n) for n in tree) + "</ol></nav>"]
    ncx_points = [ncx_point(n) for n in tree]
    nav.append(f'<nav epub:type="landmarks" hidden=""><ol><li><a epub:type="cover" href="cover.xhtml">{esc(s["cover"])}</a></li>'
               f'<li><a epub:type="toc" href="nav.xhtml">{esc(s["toc"])}</a></li>'
               f'<li><a epub:type="bodymatter" href="{sec_files[0]}">{esc(b["sections"][0]["title"])}</a></li>'
               f'<li><a epub:type="index" href="index.xhtml">{esc(s["index"])}</a></li></ol></nav>')
    files["nav.xhtml"] = xhtml(L, s["toc"], "".join(nav))
    book_id = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"{APP_URL}#{ed.lang}"))
    ncx = ('<?xml version="1.0" encoding="utf-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
           f'<head><meta name="dtb:uid" content="{book_id}"/><meta name="dtb:depth" content="3"/></head>'
           f'<docTitle><text>{esc(b["title"])}</text></docTitle><navMap>{"".join(ncx_points)}</navMap></ncx>')
    files["toc.ncx"] = ncx
    # fonts: subset to the characters of the book
    alltext = "".join(v for v in files.values() if isinstance(v, str)) + "0123456789–—…·→❦"
    alltext = html.unescape(re.sub(r"<[^>]+>", " ", alltext))
    fdir = work / "fonts"
    fdir.mkdir(parents=True, exist_ok=True)
    font_names = {}
    for k, p in fonts.items():
        dst = fdir / p.name
        subset_font(p, dst, alltext)
        font_names[k] = f"fonts/{p.name}"
        files[font_names[k]] = dst.read_bytes()
    files["style.css"] = font_face_css(font_names) + BASE_CSS + EPUB_CSS
    files["cover.jpg"] = COVER.read_bytes()
    used_imgs = set(re.findall(r'src="media/([^"]+)"', "".join(v for v in files.values() if isinstance(v, str))))
    for img in sorted(used_imgs):
        files[f"media/{img}"] = image_bytes(img)
    # manifest + spine
    mt = {".xhtml": "application/xhtml+xml", ".css": "text/css", ".jpg": "image/jpeg", ".png": "image/png",
          ".ttf": "font/ttf", ".ncx": "application/x-dtbncx+xml"}
    manifest = []
    for i, name in enumerate(sorted(files)):
        props = []
        if name == "nav.xhtml":
            props.append("nav")
        if name == "cover.jpg":
            props.append("cover-image")
        pid = {"cover.jpg": "cover-img", "toc.ncx": "ncx", "nav.xhtml": "nav"}.get(name, f"i{i}")
        pr = f' properties="{" ".join(props)}"' if props else ""
        manifest.append(f'<item id="{pid}" href="{esc(name)}" media-type="{mt[Path(name).suffix]}"{pr}/>')
    ids = {name: m.split('id="')[1].split('"')[0] for name, m in zip(sorted(files), manifest)}
    body = [part_files[i] if kind == "part" else sec_files[i] for kind, i in ed.layout]
    spine = (["cover.xhtml", "title.xhtml", "nav.xhtml"] + body
             + (["appendix.xhtml"] if ed.appendix else []) + ["index.xhtml"])
    spine_xml = "".join(f'<itemref idref="{ids[n]}"/>' for n in spine)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    opf = ('<?xml version="1.0" encoding="utf-8"?>\n'
           '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" '
           f'xml:lang="{L}"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
           f'<dc:identifier id="bookid">{book_id}</dc:identifier>'
           f'<dc:title>{esc(ed.full_title())}</dc:title>'
           f'<dc:language>{L}</dc:language><dc:creator>Chaitanya Academy</dc:creator>'
           f'<dc:description>{esc(b.get("subtitle") or b["title"])}</dc:description><dc:date>{ed.version}</dc:date>'
           f'<meta property="dcterms:modified">{now}</meta><meta name="cover" content="cover-img"/></metadata>'
           f'<manifest>{"".join(manifest)}</manifest><spine toc="ncx">{spine_xml}</spine>'
           '<guide><reference type="cover" title="Cover" href="cover.xhtml"/>'
           '<reference type="toc" title="Contents" href="nav.xhtml"/></guide></package>')
    container = ('<?xml version="1.0" encoding="utf-8"?>\n<container version="1.0" '
                 'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
                 '<rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
                 '</rootfiles></container>')
    out_epub.parent.mkdir(parents=True, exist_ok=True)
    tmp = work / "book.epub"
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        for name, data in sorted(files.items()):
            z.writestr(f"OEBPS/{name}", data, compress_type=zipfile.ZIP_DEFLATED)
    shutil.copy(tmp, out_epub)
    return tmp


# ---------------------------------------------------------------- app folder

def write_app_folder(out: Path):
    d = out / "1 Приложение"
    d.mkdir(parents=True, exist_ok=True)
    (d / "Ссылка на приложение.url").write_text(f"[InternetShortcut]\r\nURL={APP_URL}\r\n", encoding="utf-8")
    (d / "Прочти меня.txt").write_text(
        "Приложение «Арчана-паддхати» (вся книга на английском и русском языках, с поиском) открывается по ссылке "
        f"{APP_URL} — его можно установить на телефон или компьютер (кнопка «Установить» / «Добавить на главный экран»).\r\n",
        encoding="utf-8-sig")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", default="ru-iast,en", help="comma-separated language codes (en = data/book.json)")
    ap.add_argument("--formats", default="print,epub", help="print (PDF) and/or epub - the only formats produced")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="output folder (default: %(default)s)")
    ap.add_argument("--work", default="", help="keep intermediate files here (default: temp dir)")
    ap.add_argument("--quotes", default="current", choices=QUOTE_MODES, help="print PDF only: Gurudev's quotes variant (A297); current = as the book is")
    args = ap.parse_args()
    langs = [l.strip() for l in args.lang.split(",") if l.strip()]
    # S 23.10.2026 (Padomnieks 934–941): the book is only en + ru-iast; a retired language (lib/languages.json
    # "replacedBy") gets no PDF / EPUB — its data stays in git, giving it back = removing "replacedBy".
    retired = {l["code"]: l["replacedBy"] for l in json.loads((REPO / "lib/languages.json").read_text(encoding="utf-8"))
               if l.get("replacedBy")}
    for l in [l for l in langs if l in retired]:
        print(f"[{l}] skipped: language removed from the book (S 23.10 Padomnieks 934–941) -> {retired[l]}")
    langs = [l for l in langs if l not in retired]
    formats = {f.strip() for f in args.formats.split(",") if f.strip()}
    out = Path(args.out)
    fonts = find_fonts()
    chrome = find_file(CHROME_CANDIDATES) if "print" in formats else None
    if "print" in formats and not chrome:
        sys.exit("Chrome/Edge not found (set CHROME_PATH)")
    unknown = formats - {"print", "epub"}
    if unknown:
        sys.exit(f"Unknown format(s) {sorted(unknown)}: only print (PDF) and epub are produced")
    work_root = Path(args.work) if args.work else Path(tempfile.mkdtemp(prefix="arcana-formats-"))
    write_app_folder(out)
    for lang in langs:
        ed = Edition(lang)
        work = work_root / lang
        work.mkdir(parents=True, exist_ok=True)
        name = ed.s["name"]
        if "print" in formats:
            pdf = out / "2 Для печати" / f'{name}{ed.s["print_suffix"]}.pdf'
            ed.set_quotes(args.quotes)
            info = build_print(ed, fonts, chrome, work / "print", pdf)
            ed.set_quotes("current")   # the EPUB is built from the whole book
            ap = f", appendix p. {info['toc_pages']['ap']} ({len(ed.appendix)} blocks)" if "ap" in info["toc_pages"] else ""
            print(f"[{lang}] PDF  {pdf}  ({info['pages']} pages{ap})")
        if "epub" in formats:
            epub = out / "3 EPUB" / f"{name}.epub"
            build_epub(ed, fonts, epub, work / "epub")
            print(f"[{lang}] EPUB {epub}")
    if not args.work:
        shutil.rmtree(work_root, ignore_errors=True)


if __name__ == "__main__":
    main()
