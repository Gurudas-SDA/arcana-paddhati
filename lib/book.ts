// Book types and client-safe helpers. Loading the book (per language) is
// server-only: see lib/content.ts.

interface PairedItem {
  label: string;
  value: string;
  /** Word-by-word of the mantra in this row (a «пословно» chip). */
  wbw?: string;
}

/** Source of a "mood" quote: the lecture it was taken from. */
export interface MoodSource {
  title: string;
  date?: string;
  /** Archive number of the lecture. */
  nr?: string;
  /** Start of the transcript block containing the quote (hh:mm:ss). */
  timecode?: string;
  transcript_url?: string;
  audio_url?: string;
  /** Shown after the source line, e.g. for a private recording without public links. */
  note?: string;
  /** Language of title/note when not English (BCP 47; default "en"). */
  lang?: string;
}

/** One more candidate quote of a "mood" block (shown after the chosen one in the overlay). */
export interface MoodQuote {
  quote: string;
  translation?: string;
  /** "machine" when `translation` is a machine translation. */
  translation_note?: string;
  source?: MoodSource;
  /** A203 (S 9792): the prayer Gurudev speaks about — Sanskrit (IAST, lines "\n"), its translation, the reference. Shown under his words
   *  (`place` absent) or, with `place: "before"` (A206, S 9833), above them — the verse he recites before the quoted words; set apart.
   *  A206 part 2 (S 9833): a list when the quote rests on several verses (each with its own `place`; shown in the list order). */
  verse?: MoodVerse | MoodVerse[];
}

/** A verse shown next to a mood quote (A203 / A206). `place`: "before" = above Gurudev's words; absent = under them. */
export interface MoodVerse {
  sanskrit: string;
  translation: string;
  ref: string;
  place?: "before";
}

/** The verses of a mood quote as a list (`verse` is one verse or, A206 part 2, a list of them). */
export function moodVerses(v: MoodVerse | MoodVerse[] | undefined): MoodVerse[] {
  return !v ? [] : Array.isArray(v) ? v : [v];
}

export interface ContentItem {
  type: string;
  content?: string;
  sanskrit?: string;
  translation?: string;
  /** Word-by-word meanings of a verse: "word — meaning; word — meaning; …". */
  wbw?: string;
  /** "verse" block with two stanzas (A316, S 12823): in the APP it is shown as two verses, each with its own word-by-word and translation
   *  (lib/moodApp.mjs splitVerse); print and EPUB read the block as it is. `wbw` / `translation` = the text where the 2nd part begins. */
  appSplit?: { wbw: string; translation: string };
  /** "verse" block (A143, S msg 7447–7450): the verse is sung to another tune — "up" = ↑ a tone higher,
   *  "shift" = → a different tone. Layout flag (shown next to the verse number), never translated. */
  tone?: "up" | "shift";
  /** "verse" block (A229): the verse number printed above it in a "numbered" (sub)section instead of the running 1, 2, …
   *  (e.g. Brahma-saṁhitā 5.29 → 29). Absent = the running number. */
  num?: number;
  src?: string;
  alt?: string;
  items?: PairedItem[];
  layout?: string;
  /** "list" block: explicit number label per line (e.g. picture numbers "4, 5"); "" = unnumbered.
   *  "paired-list" block (table layout): number label per row, e.g. the numbers of the illustration. */
  numbers?: string[];
  /** "mood" block: Gurudev's own words (English, verbatim). */
  quote?: string;
  /** "mood" block: "machine" when `translation` is a machine translation. */
  translation_note?: string;
  source?: MoodSource;
  /** "mood" block: the other quotes for this block (shown after the chosen one in the overlay, best first). */
  more?: MoodQuote[];
  /** "mood" block: the verse(s) of the chosen (main) quote — see MoodQuote.verse (A206). */
  verse?: MoodVerse | MoodVerse[];
  /** "mood" block of the APP (A306, S 12544/12568): the retelling «Настроение Гурудева» — paragraphs; no quotes, no source (lib/moodApp.mjs). */
  retell?: string[];
  /** "mood" block of the APP (A306): the window's id for the highlights when it is not a subsection's ("end" = a chapter's end). */
  msub?: string;
  /** "table" block: column headings (the first column labels each row, e.g. the year). */
  header?: string[];
  /** "table" block: rows; `highlight` marks a row (e.g. a year with Puruṣottama-māsa), `badge` is shown with it. */
  rows?: TableRow[];
  /** "sources" block (the source line of an intro chapter): links per line of `content`, shown after that line. */
  links?: (SourceLinks | null)[];
  /** "bullet-list" block: "dot" = «•» like the steps of a chapter (A95 v39); "none" = no mark, one paragraph per row, the name a row
   *  begins with in bold in the text colour (A240 «Пояснения»); absent = the gold dash «–». */
  marker?: "dot" | "none";
  /** "image-row" block (A95 v39): 1–3 small pictures side by side, each with a caption (Sanskrit parts in ⟦…⟧) and alt text. */
  images?: { src: string; alt?: string; caption?: string; width?: number; height?: number }[];
  /** "portrait" block (parampara page): the name under the portrait (`src` = the framed oval picture). */
  caption?: string;
  /** "checklist" block (A259, a quick-reference sheet such as «Памятка пуджари»): the part's name, shown thin and italic at the left. */
  title?: string;
  /** "checklist" block, compact form (A299, Satkirti msg 12305, «Памятка пуджари — короткая»): the whole part in ONE paragraph — the name in bold italic with a colon,
   *  then the items of `content` separated by « · » (thin); no bullets; a line breaks only at « · ». */
  compact?: boolean;
}

/**
 * "checklist" block (A259, Satkirti msg 11364/11367): `content` = the rows of one part of a quick-reference sheet, one bullet each —
 * a mantra (⟦…⟧, bold; its own line breaks stay) or an action (plain text), optionally followed by « — 3×». A blank row between two rows
 * = a gap between groups (`gap: true` on the first row after it). The line break «\n» inside ⟦…⟧ belongs to the mantra, not to the row split.
 * The same split is in scripts/formats/build_formats.py (checklist_rows).
 */
export function checklistRows(content: string): { text: string; gap: boolean }[] {
  const rows: { text: string; gap: boolean }[] = [];
  let gap = false;
  for (const line of content.split(/\n(?![^⟦⟧]*⟧)/)) {
    if (line.trim() === "") {
      gap = rows.length > 0;
      continue;
    }
    // « – 3×» (A259d, S msg 12488: the shorter en dash) never stands alone on a new line: the space before the dash is a no-break space (A259, same in build_formats.py); a browser may still break after an en dash, so a word joiner (U+2060) follows it
    rows.push({ text: line.replace(/[ \u00a0][—–]\u00a0(\d+×)$/, "\u00a0–\u2060\u00a0$1"), gap });
    gap = false;
  }
  return rows;
}

/** Items of a compact "checklist" block (A299): `content` split at « · » (same split in scripts/formats/build_formats.py, compact_items). */
export function compactItems(content: string): string[] {
  return content.split(" · ").map((s) => s.trim()).filter(Boolean);
}

/** Transcript / audio links of one lecture in a "sources" block. */
interface SourceLinks {
  transcript_url?: string;
  audio_url?: string;
}

/** One row of a "table" block. */
export interface TableRow {
  cells: string[];
  highlight?: boolean;
  /** Short label shown on a highlighted row (phone cards) — e.g. "Puruṣottama-māsa". */
  badge?: string;
}

export interface Subsection {
  id: string;
  title: string;
  content: ContentItem[];
  /** Number the subsection's verses 1, 2, … — the number centred and bold above each verse
   *  (A120, Satkirti msg 6787/6793/6803 «По середине строки над стихом жирную»). Switched on per
   *  subsection in data/book*.json (the chapter generator's source); a layout flag, not translated. */
  numbered?: boolean;
  /** A259c (Satkirti msg 12394 «Эти памятки в книгу не включаем. В приложение включаем»): the subsection is in the app only —
   *  scripts/formats/build_formats.py (Edition.__init__) leaves it out of the printed PDF and the EPUB. */
  appOnly?: boolean;
}

export interface Section {
  id: string;
  title: string;
  subtitle?: string | null;
  page: string;
  /** "portraits": a parampara section — one portrait per screen/page, no visible heading
   *  (Satkirti 06.10/07.10.2026: portrait + caption only, no headings, no page numbers). */
  layout?: string;
  content: ContentItem[];
  /** Number the chapter's own verses 1, 2, … (A127: a chapter that is one bhajan, no subsection) — see Subsection.numbered. */
  numbered?: boolean;
  subsections: Subsection[];
}

/**
 * A part of the book (Part I "Temple worship", II "Home worship", …): a
 * grouping level above the chapters. `sections` lists the ids of its
 * chapters in order; an empty list = part still in preparation. Front matter
 * belongs to no part and comes before Part I.
 */
interface Part {
  id: string;
  title: string;
  sections: string[];
}

export interface Book {
  title: string;
  subtitle: string;
  parts?: Part[];
  sections: Section[];
}

/** Slim part shape for client components; numeral = "I", "II", … */
export interface TocPart {
  id: string;
  title: string;
  numeral: string;
  sections: string[];
}

/** One row of the reading order: a part heading or a section. */
export type TocItem = { kind: "part"; id: string } | { kind: "section"; id: string };

/**
 * Reading order of sections and part headings: sections in book order; each
 * part's heading is placed just before its first section (parts without
 * sections — in preparation — right after the previous part's sections,
 * remaining ones at the end).
 */
export function tocLayout(sectionIds: string[], parts: { id: string; sections: string[] }[]): TocItem[] {
  const partOf = new Map<string, number>();
  parts.forEach((p, i) => p.sections.forEach((id) => partOf.set(id, i)));
  const out: TocItem[] = [];
  let emitted = 0;
  for (const id of sectionIds) {
    const p = partOf.get(id);
    if (p !== undefined) {
      while (emitted <= p) out.push({ kind: "part", id: parts[emitted++].id });
    } else if (emitted > 0) {
      // A section outside any part after Part I has started: flush empty parts first.
      while (emitted < parts.length && parts[emitted].sections.length === 0) {
        out.push({ kind: "part", id: parts[emitted++].id });
      }
    }
    out.push({ kind: "section", id });
  }
  while (emitted < parts.length) out.push({ kind: "part", id: parts[emitted++].id });
  return out;
}

/**
 * The pages «‹ Назад» / «Вперёд ›» of the bottom bar step through (V17, Vraja
 * Lila msg 796, 20.10.2026): the pages of the contents in its order (tocLayout).
 * V45 (Vraja Lila msg 6178 / 1412, 22.10.2026): a SECTION (a part, the
 * Introduction) no longer has a page of its own — its row in «Содержание» only
 * opens / closes its chapters — so the parts are not in this order, nor a
 * section whose own text is empty (`noText`: the Introduction once its verse
 * has moved to the page after the cover). A section that still has text of its
 * own stays («Назад» и «Вперёд» проходят через текст раздела). Data, not a list.
 */
export function readingOrder(
  sectionIds: string[],
  parts: { id: string; sections: string[] }[],
  noText: ReadonlySet<string> = new Set(),
): string[] {
  return tocLayout(sectionIds, parts)
    .filter((item) => item.kind === "section" && !noText.has(item.id))
    .map((item) => item.id);
}

/**
 * The pages before and after `id` in readingOrder (undefined: none — first / last page).
 * `id` null = the cover: no «‹ Назад», «Вперёд ›» = the first page after the cover
 * (V45, Vraja Lila msg 6191). An id that is not a page (a part's heading in «Лента»,
 * an old link to a part's page): its neighbours in the contents' order (`layout`).
 */
export function chapterNeighbours(
  order: string[],
  id: string | null,
  layout: string[] = [],
): { prev?: string | null; next?: string } {
  if (id === null) return { next: order[0] };
  const i = order.indexOf(id);
  if (i >= 0) return { prev: i > 0 ? order[i - 1] : null, next: i < order.length - 1 ? order[i + 1] : undefined };
  const at = layout.indexOf(id);
  if (at < 0) return {};
  const pages = new Set(order);
  const before = layout.slice(0, at).filter((x) => pages.has(x));
  const after = layout.slice(at + 1).find((x) => pages.has(x));
  return { prev: before.length ? before[before.length - 1] : null, next: after };
}

/** 1 -> "I", 4 -> "IV", … (part numbers). */
export function toRoman(n: number): string {
  const table: [number, string][] = [
    [1000, "M"], [900, "CM"], [500, "D"], [400, "CD"], [100, "C"], [90, "XC"],
    [50, "L"], [40, "XL"], [10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"],
  ];
  let out = "";
  for (const [v, s] of table) {
    while (n >= v) {
      out += s;
      n -= v;
    }
  }
  return out;
}

/** Slim table-of-contents shape passed to client components (no body text). */
export interface TocSection {
  id: string;
  title: string;
  page: string;
  /** Chapter number ("1", "2", …). See sectionNumbers(). */
  num: string | null;
  /** num = "2.1", "2.2", … */
  subsections: { id: string; title: string; num: string | null }[];
  /** Head of the front-matter group (the Introduction): ids of the chapters
   *  inside it (Emblem, Vigraha-tattva). See frontGroup(). */
  members?: string[];
  /** A chapter inside the front-matter group: the group head's id. */
  group?: string;
  /** No text of its own (no blocks, no subsections): not a page of «Назад» / «Вперёд» (V45). */
  noText?: boolean;
}

/**
 * The Introduction is an expandable group of the contents, like a part
 * (Satkirti, 06.10.2026): the front matter (the sections before Part I's
 * first chapter, outside any part) — its first section is the group's head
 * ("Introduction"), the rest are its chapters (Emblem, Vigraha-tattva,
 * Maṅgalācaraṇa) and have no chapter numbers of their own.
 */
export function frontGroup(
  sectionIds: string[],
  parts: { sections: string[] }[],
): { head: string; members: string[] } | null {
  const inPart = new Set(parts.flatMap((p) => p.sections));
  const front: string[] = [];
  for (const id of sectionIds) {
    if (inPart.has(id)) break;
    front.push(id);
  }
  // Front matter before the Introduction (the Maṅgalācaraṇa — Satkirti,
  // 06.10.2026: cover → maṅgalācaraṇa → Introduction) stands on its own.
  const at = front.indexOf(INTRO_ID);
  const h = at >= 0 ? at : 0;
  const members = front.slice(h + 1);
  return members.length >= 1 ? { head: front[h], members } : null;
}

/** Id of the Introduction (head of the front-matter group). */
const INTRO_ID = "introduction";

/** Sections before Part I's first chapter, outside any part (no chapter numbers). */
function frontMatter(sectionIds: string[], parts: { sections: string[] }[]): string[] {
  const inPart = new Set(parts.flatMap((p) => p.sections));
  const front: string[] = [];
  for (const id of sectionIds) {
    if (inPart.has(id)) break;
    front.push(id);
  }
  return front;
}

/**
 * Chapter numbers computed from the section order (never stored in the book
 * texts, so every language gets the same numbers). The front matter (the
 * Introduction group: Introduction, Emblem, Vigraha-tattva, Maṅgalācaraṇa)
 * has no chapter numbers (Satkirti, 06.10.2026); the chapters of the parts
 * are numbered 1, 2, … in reading order.
 */
export function sectionNumbers(
  sections: { id: string }[],
  parts: { sections: string[] }[] = [],
): (number | null)[] {
  // All the front matter (Maṅgalācaraṇa, the Introduction group) is unnumbered,
  // and so is the back matter (the Conclusion — Satkirti msg 6065, 22.10.2026).
  const ids = sections.map((s) => s.id);
  const front = new Set(parts.length ? frontMatter(ids, parts) : []);
  const back = new Set(parts.length ? backMatter(ids, parts) : []);
  let n = 0;
  return sections.map((s) => (front.has(s.id) || back.has(s.id) ? null : ++n));
}

/** Sections after the last chapter of the parts, outside any part (the Conclusion): no chapter numbers. */
export function backMatter(sectionIds: string[], parts: { sections: string[] }[]): string[] {
  const inPart = new Set(parts.flatMap((p) => p.sections));
  const back: string[] = [];
  for (let i = sectionIds.length - 1; i >= 0 && !inPart.has(sectionIds[i]); i--) back.unshift(sectionIds[i]);
  return back.length === sectionIds.length ? [] : back;
}

/** "2.1"-style number of the i-th (0-based) subsection of chapter `num`;
 *  in an unnumbered chapter (front matter) simply "1", "2", …. */
export function subsectionNumber(num: number | string | null, i: number): string {
  return num == null ? String(i + 1) : `${num}.${i + 1}`;
}

/** One entry of public/search-index.<lang>.json (see scripts/build-search-index.mjs). */
export interface SearchEntry {
  section: string;
  anchor?: string;
  title: string;
  sectionTitle: string;
  text: string;
}

/** Lowercase and strip combining diacritics (NFD). */
export function normalizeText(text: string): string {
  return text
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");
}

/** Sanskrit is given in IAST or (Russian/Ukrainian editions) in Cyrillic. */
export function sanskritLang(text: string | undefined) {
  return text && /[Ѐ-ӿ]/.test(text) ? "sa-Cyrl" : "sa-Latn";
}

export interface WbwPair {
  word: string;
  /** Empty when the entry has no " — meaning" part. */
  meaning: string;
}

/** Split a verse's `wbw` string ("word — meaning; word — meaning") into pairs. */
export function parseWbw(wbw: string): WbwPair[] {
  return wbw
    .split(";")
    .map((part) => part.trim())
    .filter(Boolean)
    .map((part) => {
      const m = part.match(/^(.*?)\s+[—–-]\s+(.*)$/);
      return m ? { word: m[1].trim(), meaning: m[2].trim() } : { word: part, meaning: "" };
    });
}

export interface TextRun {
  text: string;
  /** True for a ⟦…⟧ run (Sanskrit / mantra fragment). */
  sanskrit: boolean;
}

/** V57 (Vraja Lila msg 1732): a double hyphen «--» between words is SHOWN as the typographic dash «—»
 *  (en/ru typography); the source texts keep «--». «a--b», URLs and ids (word characters on BOTH sides) stay; «--es» / «guru--,» (one side open) become «—». */
export function typoDash(text: string): string {
  return text.replace(/(?<![-\w])--(?!-)|(?<!-)--(?![-\w])/g, "\u2014");
}

/** Split running text into plain and ⟦Sanskrit⟧ runs. */
export function parseInline(text: string): TextRun[] {
  const runs: TextRun[] = [];
  const re = /⟦([^⟦⟧]*)⟧/g;
  let last = 0;
  for (let m = re.exec(text); m; m = re.exec(text)) {
    if (m.index > last) runs.push({ text: typoDash(text.slice(last, m.index)), sanskrit: false });
    runs.push({ text: m[1], sanskrit: true });
    last = m.index + m[0].length;
  }
  if (last < text.length) runs.push({ text: typoDash(text.slice(last)), sanskrit: false });
  return runs;
}

/** Running text without the ⟦…⟧ markers. */
export function stripInline(text: string): string {
  return text.replace(/[⟦⟧]/g, "");
}

/**
 * A short mantra (Satkirti 07.10.2026, Reader v7.8; widened in v7.8.2): one
 * line, 2–6 words, ending in namaḥ / svāhā / phaṭ (also «namo namaḥ») — with
 * or without a bīja: «oṁ keśavāya namaḥ», «idaṁ ācamanīyaṁ aiṁ gurave namaḥ».
 * Such a mantra has no «пословно» button in the reader (its words are
 * self-evident); the data keep their word-by-word text.
 */
const MANTRA_END = new RegExp(`(${["namaḥ", "svāhā", "phaṭ", "намах̣", "сва̄ха̄", "пхат̣"].map((e) => e.normalize("NFC")).join("|")})[.!]?$`);
export function isShortMantra(text: string | undefined): boolean {
  const s = stripInline(text ?? "").trim().normalize("NFC");
  if (!s || s.includes("\n")) return false;
  const words = s.split(/\s+/);
  return words.length >= 2 && words.length <= 6 && MANTRA_END.test(s);
}

/**
 * A250d (Satkirti msg 11060, 28.12, 7.7 «idaṁ mahā-prasādaṁ aiṁ gurave namaḥ …»: «оно отцентрализовано, и оно так плохо смотрится. Лучше бы каждое начало
 * предложения… на одной линии. Посередине, по центру окей эта шлока, но начинается слово с каждого предложения на одной линии»):
 * a LIST of mantras — one block, ≥ 3 lines (no blank line), every line begins with the same word — stands in the middle of the page as one block,
 * the lines begin on one left line. Other ślokas and mantras (1–2 lines, stanzas) stay centred line by line.
 * Everywhere (no restriction to a start line; all data/book*.json checked: only the six real lists match, no ordinary verse); the same in scripts/formats/build_formats.py (is_mantra_list).
 */
export function isMantraList(sanskrit: string | undefined): boolean {
  const s = (sanskrit ?? "").normalize("NFC");
  if (s.includes("\n\n")) return false;
  const lines = s.split("\n");
  return lines.length >= 3 && lines.every((l) => l.trim() !== "") && new Set(lines.map((l) => l.trim().split(/\s+/)[0])).size === 1;
}

/**
 * A234 (Satkirti msg 10651 27.12, 10849 28.12: «Жирные слова убирай везде в текстах»): a ⟦…⟧ term inside a sentence is shown as
 * ordinary text. What stays bold is a mantra or a quotation: ends with namaḥ / svāhā / phaṭ or with «…», begins with a bīja or
 * «oṁ / idaṁ / etat / eṣa…», ends with «jaya», or is a lower-case phrase of ≥ 2 words in IAST (a verse line, «guruḥ gauḍīyaḥ»);
 * «śrī guru(deva)» is a name, not a phrase. The same rule is in scripts/formats/build_formats.py (is_mantra_run).
 */
const FOLD_MARKS = /[\u0300-\u036f]/g;
// transliteration marks only (acute, tilde, macron, dot above/below) — not the breve of «й» or the diaeresis of «ё»
const HAS_MARK = /[\u0301\u0303\u0304\u0307\u0323]/;
const MANTRA_OPEN = new Set(["om", "idam", "etat", "ete", "etani", "esa", "aim", "klim", "srim", "hrim", "ом", "идам", "етат", "ете", "етани", "еша", "аим", "клим", "шрим", "хрим"]);
const NAME_LIKE = /^((sri|шри) (guru|gurudev\w*|гуру\w*)|urdhva-pundra tilaka)$/;
export function isMantraRun(text: string | undefined): boolean {
  const t = (text ?? "").trim();
  if (!t) return false;
  if (MANTRA_END.test(t.normalize("NFC")) || /(…|\.\.\.)$/.test(t)) return true;
  const folded = t.normalize("NFD").replace(FOLD_MARKS, "").toLowerCase();
  const words = folded.split(/\s+/);
  if (MANTRA_OPEN.has(words[0]) || /^(jaya|джайа|джая)$/.test(words[words.length - 1])) return true;
  if (words.length < 2 || NAME_LIKE.test(folded)) return false;
  const first = t[0];
  const hasMarks = HAS_MARK.test(t.normalize("NFD")) || /['’]/.test(t);
  return hasMarks && first === first.toLowerCase() && first !== first.toUpperCase();
}

/** Where `nq` (a normalizeText()-ed query) occurs in `text`: [start, end) ranges of
 *  the ORIGINAL text, matched as normalizeText does (case and diacritics ignored). */
export function matchRanges(text: string, nq: string): [number, number][] {
  if (!nq) return [];
  let n = "";
  const map: number[] = [];
  for (let i = 0; i < text.length; i++) {
    const c = normalizeText(text[i]);
    for (let k = 0; k < c.length; k++) map.push(i);
    n += c;
  }
  const out: [number, number][] = [];
  for (let at = n.indexOf(nq); at >= 0; at = n.indexOf(nq, at + nq.length)) {
    out.push([map[at], map[at + nq.length - 1] + 1]);
  }
  return out;
}
