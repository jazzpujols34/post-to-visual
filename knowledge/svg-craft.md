# SVG craft: stories and recipes behind the SKILL.md gotchas

Read before drawing any SVG in step 3. SKILL.md keeps the one-line rule; this file keeps the full story and the snippets.

## Grid overflow (min-width)
- **An SVG with `min-width` inside a `.grid` card blows out the whole page on phones (cpo-testing, 2026-09-17).** Grid items default to `min-width:auto`, so the column widens to the SVG's min-width even inside an `overflow-x:auto` wrapper. At 400px the page body scrolled to 1016px. Always add `.grid>*,.card-diagram{min-width:0}`. Check with `document.documentElement.scrollWidth` vs `innerWidth` at a 400px viewport.

## Arrowheads
Canonical marker, one per colour: points RIGHT (+x), `markerUnits="userSpaceOnUse"`, fixed ~11px, `orient="auto"`:
`<marker markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" refX="9" refY="5.5" orient="auto"><path d="M0,0 L10.5,5.5 L0,11 z"/></marker>`
- Never define the marker pointing down (`M0 0 L9 0 L4.5 9z`) and combine it with `orient="auto"`: it double-rotates and ends up sideways.
- The default `markerUnits="strokeWidth"` scales the head by the stroke width: a thin curve ends in a fat detached triangle.
- For a one-off arrow, an explicit triangle drawn in the right orientation is also fine.
- **SVG arrowheads part 3: on elbow/curved connectors whose FINAL straight segment is short
  (≲20px), `orient="auto"` can render the head tilted (browser computes the tangent from the
  preceding curve).** When every head in a group points the same direction, use an explicit
  fixed orientation (`orient="0"` for right-pointing) instead of `auto` — tilt becomes
  impossible. Keep `orient="auto"` only where directions genuinely vary AND the final straight
  run is long. Caught twice on agentic-app-server's fan diagram (2026-07-24) — the elbow was
  rebuilt with rounded Q-corners AND still needed `orient="0"` to sit straight.

## Stat tiles
- **Stat-tile mini-charts must be self-explanatory — unlabeled two-bar comparisons and
  bare donuts read as noise.** If the comparison needs context (which bar is which?), draw ONE
  full-width labeled bar chart to real scale instead of three cryptic tiles (memory-hierarchy
  「這三個圖很難理解」, 2026-07-23). Donuts stay for single-percentage tiles where the ring IS
  the number. Label every bar with its value; draw to true scale.

## Technical pieces: mirror the schematic
- **For technical / engineering pieces, mirror the source's schematics with SVG — don't replace
  them with a decorative metaphor.** A nano-banana image put *where a real structure belongs* reads
  as empty/flashy next to a source full of cross-sections. Draw the actual structure (layer-stack
  cross-section, labelled via, CTE-mismatch warpage mechanism) as SVG.
  **This is a rule about SUBSTITUTION, not a cap on image count** (clarified 2026-08-04). SVG and
  nano-banana answer different questions and a good technical page carries both: SVG for "what is
  the exact structure", 示意圖 for "why does this matter / what is this like". Don't let this gotcha
  talk you out of the 2–4 concept 示意圖 step 2 asks for — the failure mode it guards against is a
  metaphor *standing in for* a schematic, not a metaphor *next to* one.

## Solid-fill boxes with white text
- **Solid-fill SVG boxes with white text need a dedicated `*-solid` token.** Normal accent vars
  flip *light* in dark mode (`--green` #15803D → #6FD08C), so a `fill="var(--green)"` rect with
  white text becomes white-on-light = unreadable. Add `--coral-solid/--teal-solid/--green-solid`
  that stay dark enough for white text in BOTH themes, and use those on filled outcome/result
  boxes. Tinted nodes (`*-bg` fill + accent text) are fine — only solid-fill-plus-white-text
  breaks. Caught on the Figma "what-matters-when-anyone-can-build" essay (triad + branching SVGs);
  the light-mode screenshot looked perfect, only the forced-dark screenshot exposed it.

## Signature diagram
- **The signature diagram DRAWS the story's metaphor — never box-and-arrow it.** If the prose
  says 懸崖, draw a terrain cross-section with an actual drop (plateau → dashed capacity limit
  → big fall arrow with the number → low floor); if it says 天平/漏斗/金字塔, draw that shape.
  Generic branch/flow skeletons are for genuinely branching logic ONLY, and max ONE per page —
  the lpddr cliff and the decision tree originally shared the same skeleton and read as slop.
  The money diagram should work standalone as the piece's social-share image.

## Schematic x annotated photo composite
SKILL.md Gotchas carries the lead and the two hard gates; the build recipe follows.
- **示意 × 實物對照註解圖（schematic × annotated-photo composite）— for any PHYSICAL structure,
  the strongest form is both halves wired together.** Flat schematic on one side teaching the
  abstraction, REAL photo on the other anchoring it, and leader lines mapping each schematic
  layer/part onto the actual feature in the photo (pattern adopted from 豐雲學堂's ABF-substrate
  figure, 2026-07-27: 晶片／IC載板／印刷電路板 each labeled once, wired to BOTH the schematic
  layer and the corresponding spot on a real motherboard macro photo). Build it as ONE SVG:
  draw the schematic, embed the photo via `<image href="<slug>-assets/images/…">` in the same
  viewBox so annotations scale with it — never absolutely-position HTML labels over an `<img>`
  (breaks on resize). Labels sit in the gutter, dot at the label end, leader line landing on the
  photo feature in a high-contrast accent that survives the photo's own colors. The figure title
  states the RELATIONSHIP as a claim（「上承晶片、下接印刷電路板，是連接兩者的關鍵中介層」）,
