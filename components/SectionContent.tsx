import ChapterEndSpace from "@/components/ChapterEndSpace";
import PortraitImg from "@/components/PortraitImg";
import MaskedPortrait, { portraitMask, portraitSize } from "@/components/MaskedPortrait";
import React from "react";
import { transcriptLinkProps } from "@/lib/transcripts";
import { BASE_PATH } from "@/lib/basePath";
import { webpFor } from "@/lib/webpImages";
import {
  checklistRows,
  compactItems,
  isMantraRun,
  isShortMantra,
  isMantraList,
  parseInline,
  sanskritLang,
  stripInline,
  subsectionNumber,
  type ContentItem,
  type Section,
  type Subsection,
  type TableRow,
} from "@/lib/book";
import { t, type UiDict } from "@/lib/i18n";
import CollapsibleVerse, { MantraWbw } from "@/components/CollapsibleVerse";

/** A short mantra in a table row («⟦oṁ keśavāya namaḥ⟧», also Cyrillic). */
const MANTRA_RE = /(namaḥ|намах̣)⟧/;
import MoodBlock, { type MoodLabels } from "@/components/MoodBlock";
import { HotspotCell, HotspotFigure, HotspotHit, HotspotProvider, HotspotRow } from "@/components/Hotspots";
import { hotspotsFor, labelNumbers, linkedSpot } from "@/lib/hotspots";

/** A picture whose spots are linked to phrases of the text around it (see lib/hotspots.ts `text`). */
type HsLink = string | undefined;

/** Localised labels of the verse panel chips and of the mood block. */
interface VerseLabels {
  translation: string;
  wbw: string;
  /** verse.toneUp / verse.toneShift — spoken names of the ↑ / → mark next to a verse number (A143). */
  toneUp: string;
  toneShift: string;
  mood: MoodLabels;
  /** reader.close — spoken name of the ✕ of a picture's floating copy. */
  close: string;
}

interface SectionContentProps {
  section: Section;
  /** UI strings of the page's language (verse panel chips). */
  ui: UiDict;
  /** Chapter number ("2"); every section has one (null/absent = unnumbered). */
  num?: string | null;
  /** Shown under the title, e.g. "translation in preparation — shown in English". */
  note?: string;
  /** After the last block (the group's own contents). The chapter steps are in the bottom bar (V17). */
  after?: React.ReactNode;
}

/** Heading scale, one weight + size per level, used everywhere:
 *  h1 section title > h2 subsection title > h3 in-text subtitle block. */
const HEADING_FONT = { fontFamily: "var(--font-book, Georgia, serif)" };
const H1_CLASS = "text-2xl sm:text-3xl font-semibold leading-tight text-[#1a1a1a]";
const H2_CLASS = "text-xl sm:text-[22px] font-semibold leading-snug text-[#1a1a1a]";
const H3_CLASS = "text-[17px] font-semibold leading-snug text-[#2C1810]";
/** Thin beige rule (same colour as the sidebar border). */
const RULE_CLASS = "border-t border-[color:var(--line-hairline)]";
/** Content lists with at least this many blocks get a rule before each
 *  in-text subtitle (h3) group except the first element. */
const LONG_CONTENT_BLOCKS = 8;

/** Running text with ⟦…⟧ runs rendered as inline Sanskrit (see .sa-inline in globals.css).
 *  A234 (Satkirti msg 10651, 10849): inside a sentence a ⟦term⟧ looks like the text around it (.sa-plain). Bold stays for a mantra or
 *  quotation (isMantraRun), and for the name a line begins with: `bold="lead"` = the ⟦…⟧ that opens the
 *  line (list rows), `bold="all"` = every ⟦…⟧ (a paired-list label, the first column of a table). */
function Inline({ text, link, mantra = false, bold, centre = false }: { text: string; link?: HsLink; mantra?: boolean; bold?: "lead" | "all"; centre?: boolean }) {
  const data = link ? hotspotsFor(link) : undefined;
  const runs = parseInline(text);
  // A250 (Satkirti msg 11040 «Мантры тоже по центру»): a line that is only one mantra (a list point, a step, a table cell, a paragraph line) is centred;
  // a mantra that is part of a sentence or of a one-line row (mantra + text) stays in the text.
  const alone =
    centre &&
    runs.filter((r) => r.sanskrit).length === 1 &&
    runs.every((r) => (r.sanskrit ? isMantraRun(r.text) : /^[\s.,;:!…—–-]*$/.test(r.text)));
  const body = (
    <>
      {runs.map((run, i) => {
        if (!run.sanskrit) return <React.Fragment key={i}>{run.text}</React.Fragment>;
        const strong = bold === "all" || (bold === "lead" && i === 0) || isMantraRun(run.text);
        const sa = (
          <span key={i} lang={sanskritLang(run.text)} className={`sa-inline${strong ? "" : " sa-plain"}${mantra && strong ? " mantra-text" : ""}`}>
            {run.text}
          </span>
        );
        const spot = linkedSpot(data, run.text);
        // A mantra that names a spot of the picture nearby (the crown: «oṁ vāsudevāya namaḥ»).
        return spot ? (
          <HotspotRow key={i} as="span" img={link!} nums={[spot]}>
            <HotspotHit focus>{sa}</HotspotHit>
          </HotspotRow>
        ) : (
          sa
        );
      })}
    </>
  );
  return alone ? <span className="mantra-alone">{body}</span> : body;
}

/** A "bullet-list" block: one item per line, rendered as a compact bulleted list. */
function BulletList({ content, dot = false, plain = false }: { content: string; dot?: boolean; plain?: boolean }) {
  const items = content.split("\n").filter((line) => line.trim() !== "");
  if (plain) {
    // marker "none" (A240, Satkirti msg 10897: «в строчку», «не надо там точки», «выделенным толстым шрифтом»): one paragraph per row,
    // no mark, no indent; the name a row begins with is bold in the text colour (css .bl-none). Same on a phone, an iPad and a computer.
    return (
      <ul role="list" className="bl-none my-3 space-y-3 text-[15px] leading-7 text-[#1a1a1a]">
        {items.map((line, i) => (
          <li key={i}>
            <Inline centre text={line} bold="lead" />
          </li>
        ))}
      </ul>
    );
  }
  return (
    <ul role="list" className={dot ? "mb-3 mt-8 space-y-3 text-[15px] leading-7 text-[#1a1a1a]" : "my-3 ml-5 space-y-0.5 text-[15px] leading-7 text-[#1a1a1a]"}>
      {items.map((line, i) => (
        <li key={i} className={dot ? "flex gap-2.5" : "flex gap-2"}>
          {/* marker "dot" (A95 v39, Satkirti: «•» as the chapter's steps): the same bullet as an "instruction" block */}
          <span aria-hidden="true" className={dot ? "shrink-0 select-none text-[#5C3D2E]" : "shrink-0 select-none text-[var(--ap-gold)]"}>
            {dot ? "\u2022" : "\u2013"}
          </span>
          <span className="min-w-0">
            <Inline centre text={line} bold={dot ? undefined : "lead"} />
          </span>
        </li>
      ))}
    </ul>
  );
}

/** A "list" block: one item per line, rendered as a numbered list 1) 2) 3).
 *  Optional `numbers` (one label per line) overrides the running number, e.g.
 *  to match the numbers of an illustration ("4, 5", gaps); "" = no number (–).
 *  Sub-items ("2.1)" … "2.6)") never stick out to the left of the main column
 *  of numbers: they are indented to the main items' text line (rule of
 *  06.10.2026, Satkirti). Label widths are in em, so they scale with «Аа». */
function NumberedList({ content, numbers, hsImage }: { content: string; numbers?: string[]; hsImage?: string }) {
  const items = content.split("\n").filter((line) => line.trim() !== "");
  const labels = items.map((_, i) =>
    numbers ? (numbers[i] ? `${numbers[i]})` : "–") : `${i + 1})`,
  );
  // "2.1)" under "2)", or a letter "а)" / "b)" under its number.
  const isSub = (l: string) => /^(\d+\.\d+|[a-zа-яё])\)/i.test(l);
  const width = (ls: string[]) => `${Math.max(1, ...ls.map((l) => l.length)) * 0.6}em`;
  const mainLabels = labels.filter((l) => !isSub(l));
  const mainW = width(mainLabels.length > 0 ? mainLabels : labels);
  const subW = width(labels.filter(isSub));
  return (
    <ol
      role="list"
      className="numbered-list my-4 space-y-1 text-[15px] leading-7 text-[#1a1a1a]"
      style={{ "--nl-main": mainW } as React.CSSProperties}
    >
      {items.map((line, i) => {
        const sub = isSub(labels[i]);
        const row = (
          <>
            <span
              className="nl-num shrink-0 whitespace-nowrap text-right tabular-nums text-[#5C3D2E]"
              style={{ width: sub ? subW : mainW }}
            >
              <HotspotHit focus>{labels[i]}</HotspotHit>
            </span>
            <span className="min-w-0">
              <HotspotHit>
                <Inline centre text={line} bold="lead" />
              </HotspotHit>
            </span>
          </>
        );
        const nums = hsImage ? labelNumbers(numbers?.[i]) : [];
        const cls = `flex gap-2${sub ? " nl-sub" : ""}`;
        return nums.length > 0 ? (
          <HotspotRow key={i} as="li" img={hsImage!} nums={nums} className={cls}>
            {row}
          </HotspotRow>
        ) : (
          <li key={i} className={cls}>
            {row}
          </li>
        );
      })}
    </ol>
  );
}

/** A "table" block (e.g. the Cāturmāsya calendar). From 640px: a real table
 *  (horizontal scroll inside its own box if it is ever wider than the page);
 *  on phones: one card per row, each value with its column heading. Highlighted
 *  rows get a beige band (cards: also their badge). Nothing is interactive. */
function DataTable({ header, rows }: { header: string[]; rows: TableRow[] }) {
  // A95 v39: `header: []` = a table without a header row (term | explanation): no <thead>; on phones each card is
  // the term (bold) with its explanation below it, no column heading.
  const headless = header.length === 0;
  return (
    <div className="data-table my-5">
      <div className="data-table-wide hidden sm:block overflow-x-auto">
        <table className="w-full border-collapse text-[14px] leading-snug text-[#1a1a1a]">
          {!headless && <thead>
            <tr>
              {header.map((h, i) => (
                <th
                  key={i}
                  scope="col"
                  className="border-b-2 border-[var(--ap-gold)] px-2 py-2 text-left align-bottom text-[12px] font-semibold text-[#5C3D2E]"
                >
                  <Inline text={h} />
                </th>
              ))}
            </tr>
          </thead>}
          <tbody>
            {rows.map((r, ri) => (
              <tr key={ri} className={`border-b border-[color:var(--line-hairline)] ${r.highlight ? "bg-[#FBF0D9]" : ""}`}>
                {r.cells.map((c, ci) =>
                  ci === 0 ? (
                    <th key={ci} scope="row" className="px-2 py-1.5 text-left font-semibold tabular-nums">
                      <Inline centre text={c} bold="all" />
                    </th>
                  ) : (
                    <td key={ci} className={`px-2 py-1.5 tabular-nums ${/\d/.test(c) && c.length <= (ci < r.cells.length - 1 ? 18 : 10) ? "whitespace-nowrap" : ""} ${r.highlight && ci === r.cells.length - 1 ? "font-semibold text-[var(--ap-gold)]" : ""}`}>
                      <Inline centre text={c} bold="lead" />
                    </td>
                  ),
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <ul role="list" className="data-table-cards sm:hidden space-y-3">
        {rows.map((r, ri) => (
          <li
            key={ri}
            className={`rounded-sm border px-3 py-2 ${r.highlight ? "border-[var(--ap-gold)] bg-[#FBF0D9]" : "border-[color:var(--line-hairline)]"}`}
          >
            <p className="flex flex-wrap items-baseline gap-x-2 gap-y-1 text-[16px] font-semibold text-[#1a1a1a]">
              <span className="tabular-nums">
                <Inline text={r.cells[0]} bold="all" />
              </span>
              {r.highlight && r.badge && (
                <span className="rounded-full border border-[var(--ap-gold)] px-2 py-0.5 text-[11px] font-semibold leading-4 text-[var(--ap-gold)]">
                  {r.badge}
                </span>
              )}
            </p>
            <dl className="mt-1 grid grid-cols-[minmax(0,1fr)_auto] gap-x-3 gap-y-0.5 text-[14px] leading-snug">
              {r.cells.slice(1).map((c, ci) => {
                // Only short values (dates like «29 июля», «20–24 нояб.») sit on the label's line, right-aligned and
                // unbroken; everything longer goes below its label and wraps. A longer unbroken value made the
                // value column wider than the card on 360–412 px phones / large «Аа» text («Гуру-пурнима» card:
                // «полнолуние месяца Ашадха» ran off the right edge — Satkirti 06.10, Pixel 7 / S23 FE).
                const long = headless || c.length > 12;
                return (
                  <React.Fragment key={ci}>
                    {!headless && <dt className={`min-w-0 text-[#5C3D2E] [overflow-wrap:anywhere] ${long ? "col-span-2" : ""}`}>
                      <Inline text={header[ci + 1] ?? ""} />
                    </dt>}
                    <dd
                      className={
                        long
                          ? "col-span-2 m-0 mb-1 min-w-0 text-left [overflow-wrap:anywhere]"
                          : "m-0 whitespace-nowrap text-right tabular-nums"
                      }
                    >
                      <Inline centre text={c} bold="lead" />
                    </dd>
                  </React.Fragment>
                );
              })}
            </dl>
          </li>
        ))}
      </ul>
    </div>
  );
}

function ContentBlock({
  item,
  index,
  labels,
  title,
  separated = false,
  hsImage,
  hsText,
  verseNum,
  toneNote = false,
  subId,
}: {
  item: ContentItem;
  /** Id of the subsection the block is in (none at a chapter's start): tells the quote windows apart for the highlights (A306). */
  subId?: string;
  index: number;
  /** Running number of this verse in a numbered subsection (Subsection.numbered), shown above it. */
  verseNum?: number;
  /** A143: this is the first verse of its song with this tone mark — the mark is shown with its words (a legend once). */
  toneNote?: boolean;
  labels: VerseLabels;
  /** Title of the (sub)section the block belongs to (header of the mood overlay). */
  title: string;
  /** Draw a rule above this block (used for h3 groups in long content). */
  separated?: boolean;
  /** Numbered list linked to this picture (file name with hotspot data). */
  hsImage?: string;
  /** The nearby picture whose spots are linked to phrases of the text (lib/hotspots.ts `text`). */
  hsText?: string;
}) {
  switch (item.type) {
    case "verse": {
      // A250 (S msg 11037): every śloka and mantra is centred (.verse-text and .mantra-block alike); a mantra without a translation is only a tighter block.
      const isInlineMantra = item.translation === undefined;
      // A short mantra («oṁ keśavāya namaḥ») has no «пословно» (Satkirti 07.10.2026, Reader v7.8).
      const wbw = isShortMantra(item.sanskrit) ? undefined : item.wbw || undefined;
      const hsData = hsText ? hotspotsFor(hsText) : undefined;
      /** A stanza's lines; consecutive lines linked to the same spot form one row (the crown). */
      const stanzaLines = (stanza: string) => {
        const lines = stanza.split('\n');
        const out: React.ReactNode[] = [];
        for (let li = 0; li < lines.length; ) {
          const spot = linkedSpot(hsData, lines[li]);
          let end = li + 1;
          while (spot && end < lines.length && linkedSpot(hsData, lines[end]) === spot) end++;
          const first = li;
          const body = lines.slice(li, end).map((line, gi) => (
            <React.Fragment key={gi}>
              {spot ? <HotspotHit focus={gi === 0}>{line}</HotspotHit> : line}
              {first + gi < lines.length - 1 && <br />}
            </React.Fragment>
          ));
          out.push(
            spot ? (
              <HotspotRow key={li} as="span" img={hsText!} nums={[spot]} imageLink={false}>
                {body}
              </HotspotRow>
            ) : (
              <React.Fragment key={li}>{body}</React.Fragment>
            ),
          );
          li = end;
        }
        return out;
      };
      const sanskritText = item.sanskrit && (
        <div lang={sanskritLang(item.sanskrit)} className={`sanskrit text-base leading-relaxed text-[#1a1a1a] ${isInlineMantra ? 'mantra-block' : 'verse-text'}${isMantraList(item.sanskrit) ? ' mantra-list' : ''} mb-2`}>
          {isMantraList(item.sanskrit)
            ? /* A250d (S msg 11060): every mantra of the list is its own line-block (hanging indent only for a wrapped line) */
              item.sanskrit.split('\n').map((line, li) => <p key={li}>{line}</p>)
            : item.sanskrit.split('\n\n').map((stanza, si, sarr) => (
                <p key={si} className={si < sarr.length - 1 ? "mb-3" : ""}>
                  {stanzaLines(stanza)}
                </p>
              ))}
        </div>
      );
      // A120 (Satkirti msg 6787/6793/6803): «По середине строки над стихом жирную» — the verse number
      // centred and bold right above the Sanskrit of a numbered subsection.
      const sanskrit = sanskritText && verseNum !== undefined ? (
        <>
          <div className="verse-num">
            {/* A143 (S msg 7447–7450): ↑ «на тон выше» / → «другой тон» beside the number; the number stays centred. */}
            <span className="verse-num-n">
              {verseNum}
              {item.tone && (
                <span className="verse-tone" data-tone={item.tone} role="img" aria-label={item.tone === "up" ? labels.toneUp : labels.toneShift} >
                  {item.tone === "up" ? "↑" : "→"}
                </span>
              )}
            </span>
          </div>
          {sanskritText}
        </>
      ) : (
        sanskritText
      );
      // Verse with a translation and/or word-by-word: collapsible panels.
      if (sanskrit && (item.translation || wbw)) {
        return (
          <CollapsibleVerse
            key={index}
            sanskrit={sanskrit}
            translation={item.translation || undefined}
            wbw={wbw}
            translationLabel={labels.translation}
            wbwLabel={labels.wbw}
          />
        );
      }
      return (
        <div className={`${isInlineMantra ? 'my-2' : 'my-5'}`} key={index}>
          {sanskrit}
          {item.translation !== undefined && item.translation !== "" && (
            <p className="translation text-[15px] leading-relaxed mt-1 pl-4 border-l border-[#999] ml-1">
              <Inline text={item.translation} />
            </p>
          )}
        </div>
      );
    }

    case "ornament":
      // Between the prayers of the Maṅgalācaraṇa: a quiet ornament instead of
      // headings (Satkirti, 06.10.2026 — only the Sanskrit, word-by-word and
      // translation; no titles, no numbers: book etiquette).
      return (
        <div className="verse-ornament" aria-hidden="true" key={index}>
          ❁
        </div>
      );

    case "subtitle":
      return (
        <h3
          className={`${H3_CLASS} ${separated ? `${RULE_CLASS} mt-8 pt-6` : index > 0 ? "mt-6" : "mt-2"} mb-3`}
          key={index}
          style={HEADING_FONT}
        >
          <Inline text={item.content ?? ""} />
        </h3>
      );

    case "instruction":
      return (
        <p
          className="flex gap-2.5 text-[15px] leading-7 text-[#1a1a1a] my-3"
          key={index}
        >
          <span aria-hidden="true" className="shrink-0 select-none text-[#5C3D2E]">
            &bull;
          </span>
          <span className="min-w-0">
            <Inline centre text={item.content ?? ""} link={hsText} />
          </span>
        </p>
      );

    case "checklist":
      // A259 (Satkirti msg 11364/11367 «Памятка пуджари»): a quick-reference sheet part — its name thin and italic at the left, then one
      // bullet per mantra (bold) or action (plain, with « — 3×»); a blank row in the data = a gap between groups. Reusable in any chapter.
      if (item.compact) {
        // A299 (Satkirti msg 12305, «Памятка пуджари — короткая»): the whole part in one paragraph — bold italic name with a colon, items thin, « · » between; no bullets
        return (
          <section key={index} className="checklist checklist-compact">
            <p className="checklist-compact-p text-[15px] leading-6 text-[#1a1a1a]">
              {item.title && (
                <span className="checklist-compact-title text-[#2C1810]" style={HEADING_FONT}>
                  <Inline text={item.title} />
                  {":"}
                </span>
              )}
              {compactItems(item.content ?? "").map((it, ci, all) => (
                <span key={ci}>
                  {" "}
                  <span className="checklist-compact-item">
                    <Inline text={it} bold="all" />
                  </span>
                  {ci < all.length - 1 && (
                    <span aria-hidden="true" className="checklist-compact-sep select-none text-[#5C3D2E]">
                      {" ·"}
                    </span>
                  )}
                </span>
              ))}
            </p>
          </section>
        );
      }
      return (
        <section key={index} className="checklist">
          {item.title && (
            <h3 className="checklist-title text-[#2C1810]" style={HEADING_FONT}>
              <Inline text={item.title} />
            </h3>
          )}
          <div role="list" className="checklist-rows">
            {checklistRows(item.content ?? "").map((row, ri) => (
              <p role="listitem" key={ri} className={`checklist-row flex gap-2.5 text-[15px] leading-6 text-[#1a1a1a]${row.gap ? " checklist-gap" : ""}`}>
                <span aria-hidden="true" className="shrink-0 select-none text-[#5C3D2E]">
                  &bull;
                </span>
                <span className="min-w-0">
                  <Inline text={row.text} bold="all" />
                </span>
              </p>
            ))}
          </div>
        </section>
      );

    case "list":
      return <NumberedList key={index} content={item.content ?? ""} numbers={item.numbers} hsImage={hsImage} />;

    case "bullet-list":
      return <BulletList key={index} content={item.content ?? ""} dot={item.marker === "dot"} plain={item.marker === "none"} />;

    case "paired-list":
      if (item.layout === "vertical") {
        return (
          <div className="my-4 space-y-4" key={index}>
            {item.items?.map((pair, i) => (
              <div key={i}>
                {/* The label is already set as Sanskrit: drop its ⟦…⟧ markers. */}
                <p lang={sanskritLang(pair.label)} className="sanskrit mantra-block text-base leading-relaxed text-[#1a1a1a]">
                  {pair.wbw && MANTRA_RE.test(pair.label) && !isShortMantra(pair.label) ? (
                    <MantraWbw wbw={pair.wbw} label={labels.wbw}>
                      {stripInline(pair.label)}
                    </MantraWbw>
                  ) : (
                    stripInline(pair.label)
                  )}
                </p>
                <p className="translation text-[15px] leading-relaxed mt-1 pl-4 border-l border-[#999] ml-1">
                  <Inline text={pair.value} />
                </p>
              </div>
            ))}
          </div>
        );
      }
      return (
        <div
          className="my-4 grid gap-y-0.5"
          // The label column takes at most ~60% of the width and wraps beyond it; both text columns may
          // shrink (min 0) — with "auto 1fr" a long mantra + its «пословно» chip pushed the value column off
          // the right edge on phones with large «Аа» text (s13, v7.3).
          style={{ gridTemplateColumns: item.numbers ? "auto fit-content(55%) minmax(0,1fr)" : "fit-content(60%) minmax(0,1fr)" }}
          key={index}
        >
          {item.items?.map((pair, i) => {
            const labelMantra = MANTRA_RE.test(pair.label) || isShortMantra(pair.label);
            const valueMantra = MANTRA_RE.test(pair.value) || isShortMantra(pair.value);
            // «пословно» only for a mantra that is not short (Reader v7.8).
            const labelWbw = !!pair.wbw && MANTRA_RE.test(pair.label) && !isShortMantra(pair.label);
            const valueWbw =
              !!pair.wbw && !MANTRA_RE.test(pair.label) && MANTRA_RE.test(pair.value) && !isShortMantra(pair.value);
            // Linked to a picture (the tilak list): the number and the place cells are tap targets over
            // their whole box — the empty space between the place and the mantra included — and the
            // marked row is one band from the number to the end of the mantra (Satkirti 07.10.2026).
            // Right of the mantra the row stays page (UI §1).
            const linked = !!hsImage && labelNumbers(item.numbers?.[i]).length > 0;
            const numText = item.numbers ? (item.numbers[i] ? `${item.numbers[i]})` : "–") : "";
            const cells = (
              <>
                {/* Optional `numbers`: one label per row, e.g. the numbers of an illustration. */}
                {item.numbers &&
                  (linked ? (
                    <HotspotCell focus className="hs-cell-first pr-2 py-0.5 text-right tabular-nums text-[15px] text-[#5C3D2E]">
                      {numText}
                    </HotspotCell>
                  ) : (
                    <span className="pr-2 py-0.5 text-right tabular-nums text-[15px] text-[#5C3D2E]">
                      <HotspotHit focus>{numText}</HotspotHit>
                    </span>
                  ))}
                {linked && !labelWbw ? (
                  <HotspotCell className="min-w-0 pr-4 sm:pr-8 py-0.5 text-[15px] [overflow-wrap:anywhere]">
                    <Inline text={pair.label} mantra={labelMantra} bold="all" />
                  </HotspotCell>
                ) : (
                  <span className="min-w-0 pr-4 sm:pr-8 py-0.5 text-[15px] [overflow-wrap:anywhere]">
                    {labelWbw ? (
                      <MantraWbw wbw={pair.wbw!} label={labels.wbw}>
                        <HotspotHit>
                          <Inline text={pair.label} mantra={labelMantra} bold="all" />
                        </HotspotHit>
                      </MantraWbw>
                    ) : (
                      <HotspotHit>
                        <Inline text={pair.label} mantra={labelMantra} bold="all" />
                      </HotspotHit>
                    )}
                  </span>
                )}
                <span className="min-w-0 py-0.5 text-[15px] [overflow-wrap:anywhere]">
                  {valueWbw ? (
                    <MantraWbw wbw={pair.wbw!} label={labels.wbw}>
                      <HotspotHit>
                        <Inline text={pair.value} mantra={valueMantra} />
                      </HotspotHit>
                    </MantraWbw>
                  ) : (
                    <HotspotHit>
                      <Inline text={pair.value} mantra={valueMantra} />
                    </HotspotHit>
                  )}
                </span>
              </>
            );
            const nums = hsImage ? labelNumbers(item.numbers?.[i]) : [];
            // Linked row: one subgrid row (highlighted as a whole); only its text is tappable.
            return nums.length > 0 ? (
              <HotspotRow key={i} img={hsImage!} nums={nums} className="col-span-full grid grid-cols-subgrid">
                {cells}
              </HotspotRow>
            ) : (
              // One subgrid row per entry, so the alternating band (.pl-row, same as the tilak list's
              // .hs-row) keeps a wrapped label and its value together (Vraja Lila msg 5398/5399, 20.10.2026).
              <div key={i} className="pl-row col-span-full grid grid-cols-subgrid">
                {cells}
              </div>
            );
          })}
        </div>
      );

    case "mood":
      return (
        <MoodBlock
          key={index}
          retell={item.retell}
          sub={item.msub ?? subId}
          quote={item.quote ?? ""}
          translation={item.translation || undefined}
          source={item.source}
          more={item.more}
          verse={item.verse}
          title={title}
          labels={labels.mood}
        />
      );

    case "table":
      return <DataTable key={index} header={item.header ?? []} rows={item.rows ?? []} />;

    case "sources": {
      // Source line of an intro chapter ("This chapter draws on Gurudev's lecture …"): one line per lecture,
      // each followed by its transcript / audio links.
      const lines = (item.content ?? "").split("\n");
      const link = (href: string, label: string, transcript = false) => (
        <>
          {" · "}
          <a
            {...(transcript ? transcriptLinkProps(href) : { href, target: "_blank", rel: "noopener noreferrer" })}
            data-transcript-link={transcript ? "" : undefined}
            className="not-italic text-[var(--ap-gold)] underline decoration-[var(--ap-gold)] underline-offset-2 hover:text-[var(--ap-gold)]"
          >
            {label}
          </a>
        </>
      );
      return (
        <p key={index} className="source-note my-3 text-[13px] italic leading-6 text-[#5C3D2E]">
          {lines.map((line, li) => {
            const l = item.links?.[li];
            return (
              <React.Fragment key={li}>
                <Inline text={line} />
                {l?.transcript_url && link(l.transcript_url, labels.mood.transcript, true)}
                {l?.audio_url && link(l.audio_url, labels.mood.audio)}
                {li < lines.length - 1 && <br />}
              </React.Fragment>
            );
          })}
        </p>
      );
    }

    case "image-row": {
      // A95 v39 (hand gestures, Satkirti msg 10773–10782): 1–3 small pictures in a row, each with a caption under it.
      // The row shrinks with the screen (equal columns, never wider than the text column), so on a phone (≈390 px)
      // three pictures sit side by side without overflowing; the caption wraps inside its own column.
      // width/height (the drawings are 800×600 unless the picture gives its own, A282: 1086×1448): the place is reserved before a picture loads, so the text does not move
      // under the reader and a language switch keeps the reading place (s133).
      const imgs = item.images ?? [];
      return (
        <div
          key={index}
          className={`image-row${imgs.length === 1 ? " image-row-1" : ""}`}
          style={{ "--n": Math.max(1, imgs.length) } as React.CSSProperties}
        >
          {imgs.map((im, i) => {
            const webp = webpFor(im.src);
            return (
              <figure key={i}>
                <picture>
                  {webp && <source srcSet={`${BASE_PATH}/media/${webp}`} type="image/webp" />}
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={`${BASE_PATH}/media/${im.src}`} alt={im.alt || ""} width={im.width ?? 800} height={im.height ?? 600} decoding="async" />
                </picture>
                {im.caption && (
                  <figcaption>
                    <Inline text={im.caption} bold="lead" />
                  </figcaption>
                )}
              </figure>
            );
          })}
        </div>
      );
    }

    case "image": {
      const hs = hotspotsFor(item.src);
      if (hs && item.src) {
        return (
          <HotspotFigure
            key={index}
            src={`${BASE_PATH}/media/${item.src}`}
            webp={webpFor(item.src) && `${BASE_PATH}/media/${webpFor(item.src)}`}
            imgName={item.src}
            alt={item.alt || ""}
            data={hs}
            closeAria={labels.close}
          />
        );
      }
      const webp = webpFor(item.src);
      return (
        // Local static images keep their natural size in the offline export; WebP q58 first (msg 5338).
        <picture key={index}>
          {webp && <source srcSet={`${BASE_PATH}/media/${webp}`} type="image/webp" />}
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={`${BASE_PATH}/media/${item.src}`}
            alt={item.alt || ""}
            className="book-image"
            style={{ maxWidth: "420px" }}
          />
        </picture>
      );
    }

    case "text":
    default:
      return (
        <p
          className="text-[15px] leading-7 text-[#1a1a1a] my-3"
          key={index}
        >
          {item.content && item.content.includes('\n')
            ? item.content.split('\n').map((line, li, arr) => (
                <React.Fragment key={li}>
                  <Inline centre text={line} link={hsText} />
                  {li < arr.length - 1 && <br />}
                </React.Fragment>
              ))
            : <Inline centre text={item.content ?? ""} link={hsText} />}
        </p>
      );
  }
}

function ContentBlocks({
  items,
  labels,
  title,
  numbered = false,
  subId,
}: {
  items: ContentItem[];
  labels: VerseLabels;
  title: string;
  subId?: string;
  /** Number the verses 1, 2, … (Subsection.numbered, A120). */
  numbered?: boolean;
}) {
  // A leading "mood" block (Gurudev's quote) does not count as content for
  // the layout rules below: the next block is still the "first" one.
  const lead = items.findIndex((item) => item.type !== "mood");
  const offset = lead < 0 ? items.length : lead;
  const long = items.length - offset >= LONG_CONTENT_BLOCKS;
  // Numbered pictures (with hotspot data) and the numbered lists linked to
  // them: each list with `numbers` goes with the nearest such picture in the
  // same block list.
  const pictures = items.flatMap((item, idx) =>
    item.type === "image" && hotspotsFor(item.src) ? [{ idx, src: item.src! }] : [],
  );
  const linkedImage = (item: ContentItem, idx: number): string | undefined => {
    if (!pictures.length || !item.numbers || (item.type !== "list" && item.type !== "paired-list")) return undefined;
    if (item.type === "paired-list" && item.layout === "vertical") return undefined;
    return pictures.reduce((a, b) => (Math.abs(b.idx - idx) < Math.abs(a.idx - idx) ? b : a)).src;
  };
  // The picture with text links nearest to a verse / instruction / text block.
  const textPictures = pictures.filter((p) => hotspotsFor(p.src)?.text);
  const linkedText = (item: ContentItem, idx: number): string | undefined => {
    if (!textPictures.length || !["verse", "instruction", "text"].includes(item.type)) return undefined;
    return textPictures.reduce((a, b) => (Math.abs(b.idx - idx) < Math.abs(a.idx - idx) ? b : a)).src;
  };
  const pairedListAt = (i: number) => items[i]?.type === "paired-list" && items[i]?.layout !== "vertical";
  // Running verse numbers of a numbered subsection: 1, 2, … over its verse blocks only.
  let verses = 0;
  const verseNums = items.map((item) => (numbered && item.type === "verse" && item.sanskrit ? (++verses, item.num ?? verses) : undefined));
  // A143: the first verse of each tone kind in this song carries the words of the mark (a one-time legend).
  const seenTone = new Set<string>();
  const toneNotes = items.map((item) => {
    if (!numbered || item.type !== "verse" || !item.tone || seenTone.has(item.tone)) return false;
    seenTone.add(item.tone);
    return true;
  });
  const blocks = items.map((item, idx) => (
    <ContentBlock
      key={idx}
      item={item}
      index={Math.max(0, idx - offset)}
      labels={labels}
      title={title}
      // A rule before an in-text subtitle: in a long block list, and (Vraja Lila msg 5400, 20.10.2026) before
      // every group heading of a two-column list («Reception:», «Bathing & Dressing:» …) — never before the
      // block list's first element (right under the section heading).
      separated={idx > offset && item.type === "subtitle" && (long || pairedListAt(idx + 1))}
      hsImage={linkedImage(item, idx)}
      hsText={linkedText(item, idx)}
      verseNum={verseNums[idx]}
      toneNote={toneNotes[idx]}
      subId={subId}
    />
  ));
  return pictures.length ? <HotspotProvider>{blocks}</HotspotProvider> : <>{blocks}</>;
}

function SubsectionBlock({
  subsection,
  num,
  separated,
  labels,
}: {
  subsection: Subsection;
  /** "2.1"-style subsection number. */
  num: string | null;
  labels: VerseLabels;
  /** Rule above the subsection (every subsection but the page's first element). */
  separated: boolean;
}) {
  return (
    <section
      id={subsection.id}
      data-subsection=""
      className={`scroll-mt-6 ${separated ? `${RULE_CLASS} mt-10 pt-8` : "mt-2"}`}
    >
      <h2 className={`${H2_CLASS} subchapter-title mb-4`} style={HEADING_FONT}>
        {num && <span className="heading-num">{`${num}.`}</span>}
        {subsection.title}
      </h2>
      <ContentBlocks
        items={subsection.content}
        labels={labels}
        title={subsection.title}
        numbered={!!subsection.numbered}
        subId={subsection.id}
      />
    </section>
  );
}

/** Small ornament under a parampara caption (as on the approved page sample, variant A):
 *  thin gold lines, a gold rhombus, two dots — all the one gold token (V47, Vraja Lila: no old gold). */
function CaptionOrnament() {
  return (
    <svg className="portrait-ornament" viewBox="0 0 160 14" width="160" height="14" aria-hidden="true">
      <line x1="0" y1="7" x2="64" y2="7" style={{ stroke: "var(--ap-gold)" }} strokeOpacity="0.6" strokeWidth="1" />
      <line x1="96" y1="7" x2="160" y2="7" style={{ stroke: "var(--ap-gold)" }} strokeOpacity="0.6" strokeWidth="1" />
      <circle cx="69" cy="7" r="2" style={{ fill: "var(--ap-gold)" }} fillOpacity="0.6" />
      <circle cx="91" cy="7" r="2" style={{ fill: "var(--ap-gold)" }} fillOpacity="0.6" />
      <path d="M80 1.5 L85.5 7 L80 12.5 L74.5 7 Z" style={{ fill: "var(--ap-gold)" }} />
    </svg>
  );
}

/**
 * Parampara (Satkirti 06.10 / 07.10.2026): one guru per screen, the portrait in the
 * oval frame (variant A) and the caption under it — no heading, no number. The picture
 * is pre-rendered with the whole figure inside the oval (scripts/parampara/); here it is
 * only ever scaled as a whole (object-fit: contain), never cropped. v8.0: portraits listed in
 * lib/parampara-portraits.json (mode «mask») show the editor's photo in an oval drawn by code (MaskedPortrait).
 */
function PortraitPages({ section, note, after }: { section: Section; note?: string; after?: React.ReactNode }) {
  return (
    <>
    <article className="reader-article portraits-article">
      <h1 className="sr-only">{section.title}</h1>
      {note && <p className="sr-only">{note}</p>}
      {section.content
        .filter((item) => item.type === "portrait")
        .map((item, i) => (
          <figure key={i} className="portrait-page" data-portrait={i + 1}>
            {/* WebP (~1/6 of the PNG, Reader v7.8); the PNG for a browser without WebP. */}
            {/* A WebP that fails to load falls back to the PNG (components/PortraitImg.tsx, v7.8.1). */}
            {/* v8.0: a portrait with Vraja's prepared photo is masked by code (frame = inline SVG, no baking). */}
            {portraitMask(item.src) ? (
              <MaskedPortrait mask={portraitMask(item.src)!} base={BASE_PATH} alt={item.caption ?? ""} eager={i === 0} />
            ) : (
              <PortraitImg
                webp={item.src?.endsWith(".png") ? `${BASE_PATH}/media/${item.src.replace(/\.png$/, ".webp")}` : undefined}
                png={`${BASE_PATH}/media/${item.src}`}
                alt={item.caption ?? ""}
                {...portraitSize(item.src)}
                eager={i === 0 /* 19.10.2026: only the first portrait at once, the others lazily */}
              />
            )}
            <figcaption className="portrait-caption">{item.caption}</figcaption>
            <CaptionOrnament />
          </figure>
        ))}
      {after}
    </article>
    </>
  );
}

export default function SectionContent({ section, ui, num = null, note, after }: SectionContentProps) {
  if (section.layout === "portraits") return <PortraitPages section={section} note={note} after={after} />;
  const labels: VerseLabels = {
    translation: t(ui, "verse.translationHint"),
    wbw: t(ui, "verse.wbwHint"),
    toneUp: t(ui, "verse.toneUp"),
    toneShift: t(ui, "verse.toneShift"),
    mood: {
      button: t(ui, "mood.button"),
      quotes: t(ui, "mood.quotes"),
      words: t(ui, "mood.words"),
      translation: t(ui, "mood.translation"),
      machine: t(ui, "mood.machine"),
      transcript: t(ui, "mood.transcript"),
      audio: t(ui, "mood.audio"),
      close: t(ui, "mood.close"),
    },
    close: t(ui, "reader.close"),
  };
  return (
    <>
    <article className="reader-article">
      {/* Section title */}
      <header className="mb-8">
        <h1 className={`${H1_CLASS} chapter-title`} style={HEADING_FONT}>
          {num && <span className="heading-num">{`${num}.`}</span>}
          {section.title}
        </h1>
        {section.subtitle && (
          <p
            className="text-base text-[#555] mt-2 italic"
            style={{ fontFamily: "var(--font-book, Georgia, serif)" }}
          >
            {section.subtitle}
          </p>
        )}
        <div className="mt-3 h-px bg-[#ccc]" />
        {note && <p className="section-note mt-3 text-[14px] italic leading-6 text-[#5C3D2E]">{note}</p>}
      </header>

      {/* Main content */}
      {section.content.length > 0 && (
        <div>
          <ContentBlocks items={section.content} labels={labels} title={section.title} numbered={!!section.numbered} />
        </div>
      )}

      {/* Subsections */}
      {section.subsections &&
        section.subsections.length > 0 &&
        section.subsections.map((sub, i) => (
          <SubsectionBlock
            key={sub.id}
            subsection={sub}
            num={subsectionNumber(num, i)}
            labels={labels}
            separated={i > 0 || section.content.length > 0}
          />
        ))}

      {after}
    </article>
    {/* Room after the chapter's end (Reader v7.2): the last, short
        subsection can be brought to the top of the screen from the contents.
        After the article: «След. глава ›» stays its last block. */}
    {section.subsections && section.subsections.length > 0 && <ChapterEndSpace />}
    </>
  );
}
