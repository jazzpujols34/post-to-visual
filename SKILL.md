---
name: post-to-visual
description: Turn an article, post, or long note into a 圖文好讀版 — a single-file, illustrated, easy-to-read HTML page with AI-generated editorial illustrations and SVG data-viz, optionally translated to 繁體中文. Use when the user wants to "make this readable", "turn this post into a nice page", "圖文版", "visualize this article", or share a writeup with a team. NOT for slide decks or standalone image generation.
---

# Skill: Post → Visual (圖文好讀版)

> Orchestration checklist, not a template. The skill is the order you combine things in:
> the nano-banana image recipe, a themeable SVG recipe library, optional interactive widgets,
> a static verifier, and the bundled writing/structure knowledge — see "What ships" below.

## When to use

User has a post / article / dense note and wants a pretty, navigable HTML version to
re-read or share. Output is one self-contained HTML file + an `assets/images/` folder.

## What this skill is (and isn't)

- It **is** the pipeline order + the nano-banana recipe + a toolkit.
- It is **not** an HTML template: don't templatize HTML — decide what the artifact does and
  prompt for it. Structure each post on its own merits.


## What ships with the skill

- `scripts/gen_illustrations.py` — nano-banana (Gemini) editorial illustrations from a JSON spec (step 2).
- `assets/svg-recipes/recipes.html` — living catalog of 8 themeable, light/dark-safe SVG diagram
  recipes + a "which chart when" guide (step 3). Open it, copy a pattern, adapt.
- `assets/themes.css` + `assets/themes.html` — 3 vetted light+dark palettes (editorial / pine / slate),
  each pre-checked for the `--*-solid` white-text rule. Preview + switch in `themes.html` (step 4).
- `assets/components/components.html` — 6 optional, self-contained vanilla-JS widgets (self-assessment,
  before/after slider, copy-as-prompt, tabs, expandable glossary, jargon↔白話 toggle). Earn it, don't
  default to it (step 4). Copy = standalone block.
- `scripts/verify.py` — dependency-free static checker that catches the recurring ship bugs (step 7).
- `scripts/gen_palette.py` — build a contrast-safe light+dark palette from one accent hex
  (`p2v palette "#7C3AED"`); solids auto-darkened until white text clears 4:1.
- `scripts/cli.py` (`p2v`) — standalone CLI (new / palette / images / verify / gallery / serve)
  so non-Claude-Code users can scaffold + check pages. `README.md` has the quickstart; `LICENSE` is MIT.
- `knowledge/{nano-banana-images,v2-standalone-structure,anti-ai-writing}.md` — bundled so the
  skill is self-contained (writing rules + single-file-HTML structure rules). It also bundles
  `svg-craft.md` (SVG stories and recipes, read at step 3) and `page-craft.md` (page format and voice rules, read at steps 4 and 6).
- `README.md` — quickstart + config. `examples/` — a runnable, no-API-key sample.

## The pipeline

### 1. Read + structure
Read the source. Break it into 4-8 sections. For each section decide: what's the ONE
visual that makes it click — a metaphor image, a data diagram, or a number tile? Most
sections need a diagram, not an image. Sections that are pure prose stay prose.

### 1.4 Source intake — can you actually retrieve it?
Before anything, decide how the source comes in:
- **Publicly retrievable** (TrendForce Substack, most blogs) → WebFetch the text + browse for
  figures (step 1.5).
- **Not retrievable** (paywalled, login-walled, or an X/Twitter article the agent can't open) →
  **don't guess from the URL.** Ask the user for a local file: have them paste the full article
  into an `.md` and attach the images alongside it. Then the source of record IS that local md +
  its images — read those for both the text and the figure pass. (This is the standard path
  for X posts: paste the whole thread/article into md so it can be made visual.)

### 1.5 Read the source's own images — WebFetch is text-only
WebFetch converts the page to markdown and never *sees* images; charts, comparison
tables-rendered-as-images, and architecture diagrams are invisible to it. After the text
fetch, do an **image pass**: browse the live page (gstack-browse), **scroll to trigger
lazy-loaded images**, list every `<img>` with `naturalWidth >= ~300`, then screenshot +
Read the data-bearing ones (charts, tables, diagrams). Skip logos / avatars / hero photos.
Substack-CDN images 403 on bare `curl` — screenshot the rendered element instead
(`$B screenshot "#id"` after tagging via JS). Capture any number or relationship that
exists *only* in a figure into the provenance post before building. (Non-retrievable source?
Read the local md + attached images from step 1.4 instead of browsing.)

### 1.6 Web-search anything newer than your training
A post-to-visual source is often *news* — a just-announced product, a recent event, fresh
specs (e.g. a COMPUTEX-2026 part like BlueField-4 STX / HBM5 / AIM 3.0). The model was never
trained on those, so explaining them from memory = confident hallucination. **Before writing
the plain-language explanation of any term, product, or event that may post-date training,
web-search it** and base the gloss on what you find. Most fundamentals (what HBM is, what TSV
is) are already known and fine to explain directly — search the *novel* specifics, not the
textbook basics. When a fact can't be confirmed by search, say so rather than invent it.

### 2. Generate illustrations (the captured part) — DEFAULT ON for concepts
For metaphor / hero / atmospheric visuals **and for every concept the reader can't picture**,
generate with nano banana.

**Reach for 示意圖 more often than feels natural.** Before building the page,
list what it asserts that has no photographable referent — a mechanism, a process over time, an
analogy, a force/flow, a before-vs-after — and draw each one. **2–4 concept 示意圖 on a normal
piece** is the target, not one token hero. The decision test is **"could a camera have taken
this?"**: yes → find the REAL photo and never generate it; no → nano-banana it. (This does not
reopen the ban on generated stand-ins for real products, or on decorative metaphors replacing a
schematic the source actually published — see the "technical / engineering pieces" gotcha.)

**Read `knowledge/nano-banana-images.md` first** — it has the env recipe (which
venv, model name, key location) and the prompt patterns (fixed palette, "no text"
constraint, isometric flat vector, one-scene-per-job).

**No key / no image budget? Run SVG-only — this is a first-class mode, not a degraded one.**
A post-to-visual page is fully valid with zero AI images: carry it on the `assets/svg-recipes`
diagrams + strong typography + pull-quotes. Pure-prose essays often look *better* without
stock-feel illustrations. Just skip this step and lean on step 3.

**The key is configurable** (env var, `--env`, or an auto-discovered `.env`; provider `gemini` with an API key or keyless `vertex`).
No key → `gen_illustrations.py` exits with the SVG-only instructions above. Details in `knowledge/nano-banana-images.md`.

Write a JSON spec and run the reusable script (any Python with `google-genai` +
`python-dotenv`):
```bash
python3 scripts/gen_illustrations.py path/to/<slug>.spec.json
```
Spec shape (`jobs` = name → prompt; `palette` appended to every job; `out_dir` relative to the spec file): see `knowledge/nano-banana-images.md`.
Generate to background if >2 images; build HTML while it runs. **View each PNG after**
(Read tool) to confirm no garbled text — regenerate if any slipped in.

### 3. Diagrams (data, labels, flows)
Anything with real numbers, labels, matrices, or flows → a themeable SVG, not an AI image.
**Start from `assets/svg-recipes/recipes.html`** — a living catalog of 8 vetted patterns,
each already light/dark-safe (CSS-var fills, `--*-solid` tokens for white-text boxes), with
the layout math baked in (unique marker ids, two-line labels, computed viewBox, `min-width`).

Pick with the "which chart when" guide at the top of that file:
- **numbers/data** → `tiles` (one/few hero stats) · `bar` (compare by length)
- **a sequence** → `flow` (linear steps) · `ladder` (levels that build on each other)
- **a trade-off / contrast** → `matrix-2x2` (two axes) · `branch` (one start → two outcomes) ·
  `panels` (N options side by side)
- **N inputs → one result** → `converge`
- **a pure idea, no data** → no chart; use a pull-quote + typography

Copy the recipe's SVG and adapt it — it's a recipe set, **not a template engine** (still
compose per post). For anything outside the 8, the `svg-diagram` skill has the raw layout
math. Open `recipes.html` and toggle its theme to confirm a diagram reads in BOTH modes
before shipping (catches the dark-mode contrast trap early).
**Read `knowledge/svg-craft.md` before drawing any SVG** (arrowhead markers, paint order, grid overflow, dark-mode contrast).

### 4. Assemble the HTML page
**Follow `knowledge/v2-standalone-structure.md`**: single file, light+dark themes
via `prefers-color-scheme`, sticky nav whose links match section IDs, 2-col card grid
(even card count per section), tables wrapped in `overflow-x:auto`. Web fonts (Noto Sans
TC + a mono) are fine for a shareable page; keep a system fallback.
**Pick a palette from `assets/themes.css`** (editorial / pine / slate) — copy its LIGHT block
into `:root{}` and its DARK block into the `prefers-color-scheme: dark` block. The token names
are accent slots, so the svg-recipes keep working; only the hues change. Default to `editorial`
unless the piece wants a different feel. (`nav a`, not `.nav a` — verify.py lints this.)
Add interactivity where it earns its keep (e.g. a self-assessment quiz) — vanilla JS, no deps.
Page format, hero rhythm and section-title rules: `knowledge/page-craft.md`.

### 5. Head: favicon + Open Graph (never skip — a bare `<head>` looks fake)
Every page gets a favicon and social-share meta. Both go in `<head>`, right after `<title>`.

**Favicon — inline SVG data-URI** (self-contained, travels with the file; reuse the
article's nav-brand glyph on a rounded accent square):
```html
<link rel="icon" href="data:image/svg+xml,%3Csvg.../%3E">
```
URL-encode the SVG (`#`→`%23`, spaces→`%20`, `<`→`%3C`, `>`→`%3E`). Don't link to the
host site's `/favicon.svg` — that breaks when the file is opened off-domain.

**Open Graph + Twitter — point `og:image` at the first raster image of the page:**
```html
<meta name="description" content="<1-2 sentence summary>">
<meta property="og:type" content="article">
<meta property="og:title" content="<title>">
<meta property="og:description" content="<same summary>">
<meta property="og:url" content="<ABSOLUTE page url>">
<meta property="og:image" content="<ABSOLUTE url of first raster image>">
<meta property="og:image:width" content="<W>"><meta property="og:image:height" content="<H>">
<meta property="og:image:alt" content="<alt>">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="<same ABSOLUTE image url>">
```
Rules that make it actually work:
- **`og:image` and `og:url` MUST be absolute** (`https://…`). Crawlers (FB/LinkedIn/Slack/X)
  ignore relative paths → blank preview. Ask the user for their public base URL; build the
  URLs as `<base>/<slug>` for the page and `<base>/<slug>-assets/images/<name>` for assets.
  (e.g. base = `https://yoursite.com/posts`.)
- **First _raster_ image**, not the first visual. An inline SVG diagram can't be an OG
  image. If the page leads with SVG and has no `<img>`, fall back to a site-default OG image.
- Set explicit `og:image:width/height` (read with `sips -g pixelWidth -g pixelHeight`) so
  previews render without the crawler fetching the file. Nano-banana heroes are ~1376×768,
  close enough to the ideal 1200×630 (platforms center-crop).

### 6. Translate (if requested)
Default English. If the user asks for 中文, write 繁體中文 and **read
`knowledge/anti-ai-writing.md` first** — no 三段排比, no 重要性膨脹, no AI vocab
clusters. Technical terms stay in English with Chinese parentheticals.
Register: natural 繁中 tech-writing, not literal translation or chat-speak (`knowledge/page-craft.md`).

### 7. Verify
**First run the static checker — it catches the recurring bugs mechanically:**
```bash
python3 scripts/verify.py path/to/page.html
```
It checks tag balance, nav `href="#id"`→`id` resolution (ignoring code samples), absolute
`og:image`/`og:url`, favicon present, every `<img>` exists + extension matches real bytes
(the JPEG-named-.png / LINE trap), duplicate SVG marker ids, the `.nav a` selector bug, and
the white-text-on-non-`*-solid` dark-mode contrast trap. Exit 1 on any FAIL; WARNs never
block. Pure stdlib — runs anywhere. (`--json` emits a parseable result; `--serve` also runs a headless console-error check if a
gstack browse binary is present.) **Fix every FAIL before continuing.**

Then the eyeball pass: serve over HTTP (`python3 -m http.server`, then `localhost/...`) —
`file://` is blocked by gstack-browse. Screenshot the hero, each SVG, and any interactive
widget, in light AND forced-dark. The checker can't judge composition (text collisions,
crowding, whether the metaphor reads) — you still look.

### 8. Coverage + comprehension review (content gate)
Step 7 proves the page *renders*; step 8 proves it does its job. The page has two jobs and
both must pass: **capture everything the source says**, and **make it understandable to a
non-specialist**. The reader uses these to build real understanding, so a sentence they
can't follow is a failure, not a nitpick. Apply strict review discipline: ENUMERATE FIRST,
check EACH, never "the main points".

**A. Completeness — did we drop anything from the source?**
1. Build the checklist from BOTH inputs — the text fetch AND the step-1.5 figure pass.
   Figure-only facts (rankings, spec tables, numbers that live only in a chart) are the
   easiest to silently drop, so they MUST be on the list. Use the provenance post as record.
2. Enumerate every checkable item — each company, product/model number, spec/number, named
   technology, named relationship, section — **including every number drawn INSIDE a diagram,
   cross-checked against the prose beside it.** A figure's baked-in numbers must match the
   body's numbers for the same claim (a figure that contradicts its own prose is a classic miss). State the
   total: "N items to verify."
3. Mark each `COVERED` / `PARTIAL` / `MISSING` against the built HTML. No skipping. Add back
   every `MISSING`/`PARTIAL`, or note in one line why it's deliberately out of scope.

**B. Comprehension — can a non-specialist actually follow it?**
4. Walk every acronym / jargon term on the page. Each must be glossed in plain 白話 at first
   use (one parenthetical) AND appear in the 名詞小抄 glossary if the piece is jargon-dense.
   A naked acronym (TSV, D2D PHY, KV cache, TOPS…) is a dead end for a lay reader — expand it.
5. Re-read each section as if you don't work in semiconductors. Any sentence that needs prior
   domain knowledge to parse → add a plain-language line or analogy. **More explanation is the
   point; richer is better.** For any term/product/event that may be newer than training,
   **web-search it before writing the gloss** (step 1.6) — don't explain a just-announced part
   from memory.

**Accuracy note:** adding explanation and examples beyond the source is encouraged — that's
the whole value. The only rule on additions: any *fact* you add (a spec, a number) must be
correct, not invented. A wrong number is worse than a missing one — it poisons the learning.
If unsure, verify or leave it out. (No provenance-tagging needed — we don't care whether a
line came from the post, only that it's right and it helps the reader understand.)

**Report.** Findings = (`MISSING` + `PARTIAL`) + (un-glossed terms) + (sentences a layperson
can't follow). Fix them all, then restate the final counts. "Looks thorough" is not a result.

## Reference implementation

`examples/art-of-war-laying-plans/laying-plans.html` (+ its `source.md`) — Sun Tzu's
"Laying Plans" turned into a 圖文好讀版 carried entirely on hand-drawn SVG diagrams +
typography (favicon + OG, light + dark, **no API key**). Open it to see the target quality;
it's fully reproducible with zero key.

## Gotchas

SVG work: read `knowledge/svg-craft.md` first (full stories, arrowhead and `*-solid` recipes, composite figures). Page-format and voice stories: `knowledge/page-craft.md`.

- **An SVG with `min-width` inside a `.grid` card blows out the page on phones.** Always add `.grid>*,.card-diagram{min-width:0}`; check `document.documentElement.scrollWidth` vs `innerWidth` at a 400px viewport.
- **Don't use `fill="context-stroke"` in SVG arrow markers.** Browser support is uneven. Define one marker per colour with an explicit `fill` instead.
- **SVG paint order: draw the substrate rect BEFORE the thin lines that sit on it.** A waveguide line drawn before the wafer rect was painted over and silently vanished; it showed only as a label pointing at nothing.

- **Locked page format:** every `sec-lead` / `hero-sub` / TLDR is short paragraphs, one idea each (hook line, then one paragraph per concept opening with the **bold term**, then a closing consequence line), never a wall of text; rich 白話 with analogies and 2-3 levels of why-depth, no padding; any vendor/self-defined metric gets an honest-scope paragraph（它能與不能告訴你什麼）plus a plain-language analogy.
- **Translation register: natural 繁中 tech-writing, not literal/colloquial coinages.** Read every heading and lead aloud in a sell-side-report register; if it sounds like translated English or chat-speak, rewrite it.
- **SVG arrowheads: one canonical marker per colour, pointing RIGHT (+x), `orient="auto"`, `markerUnits="userSpaceOnUse"`, fixed ~11px; never a down-pointing path with `orient="auto"`.** `<marker markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" refX="9" refY="5.5" orient="auto"><path d="M0,0 L10.5,5.5 L0,11 z"/></marker>`. On elbow/curved connectors whose final straight segment is short (≲20px), or when every head in a group points the same way, use `orient="0"` instead of `auto`.
- **Stat-tile mini-charts must be self-explanatory.** Unlabeled two-bar comparisons and bare donuts read as noise; draw ONE full-width labeled bar chart to true scale instead. Donuts only for single-percentage tiles.
- **名詞小抄 markup is a locked convention (2026-07-11):** always use the `gitem` dialect —
  `<dl class="gloss">` + `<div class="gitem"><dt>TERM <span class="en">EN</span></dt><dd>DEF</dd></div>`,
  inside `<section id="glossary">`. Nothing new may add another dialect; a page whose 名詞小抄 yields 0 parsed terms can fail a downstream site build that extracts glossaries.
- Image gen needs `google-genai` + `python-dotenv` (`pip install google-genai python-dotenv`).
  If your system Python lacks them, use a venv (or pipx) that has them installed.
- Nano banana garbles text — every image prompt MUST say "no text, no letters". Put
  labels in HTML/SVG, never in the image.
- Nano banana returns **JPEG bytes** — files come out `.jpg` (the script derives the
  extension from mime). Reference `.jpg` in `og:image`/`twitter:image`/`<img>`. A
  JPEG-named-`.png` makes **LINE drop the OG image**. Verify with `file <img>` if unsure.
- **For technical / engineering pieces, mirror the source's schematics with SVG — don't replace them with a decorative metaphor.** This is a rule about SUBSTITUTION, not a cap on image count: SVG for the exact structure, 示意圖 for why it matters; a metaphor *next to* a schematic is fine.
- `prefers-color-scheme` dark must define every accent token, or dark mode breaks.
- **Solid-fill SVG boxes with white text need a dedicated `*-solid` token** (`--coral-solid`, `--teal-solid`, `--green-solid`) that stays dark enough in BOTH themes: normal accent vars flip light in dark mode, so `fill="var(--green)"` plus white text becomes unreadable. Tinted `*-bg` fill + accent text is fine. Check in forced-dark.
- **Nav links: style with `nav a`, NOT `.nav a`.** The element is `<nav>` (a tag); a class selector matches nothing and links fall back to browser-default blue-underline. Same for the `:not(.nav-key)` mobile-collapse rule.
- **`.sec-num` ("01") must scale with the `h2`.** At a fixed 13px next to a 34px heading it reads
  like a stray subscript. Use `clamp(22px,3vw,30px)` + weight 700 so it sits as a real companion
  on the shared baseline (`.sec-head` is `align-items:baseline`).
- **Gloss the jargon.** Define every industry acronym at first use (one parenthetical) and add a compact 名詞小抄 glossary card for jargon-dense pieces; a naked acronym is a dead end for a lay reader.
- **No investment-disclaimer boilerplate in tech-explainers** (非投資建議／未獨立查證／DYOR): keep source attribution only; the hedging clutters an educational page.
- **Keep build-input specs out of the deliverable folder.** `spec.json` lives in a sibling `specs/` folder (`out_dir` points back at the page's `<slug>-assets/images`, resolved relative to the spec file), never in `pages/` or `*-assets/`, so a deploy that copies the assets folder cannot ship prompts.
- **Name the local asset folder with the live slug only: `<slug>-assets/`**, so `<img src>`, OG tags and the deployed path agree and deploy needs zero rename work.

### Anti-slop visual + prose standard

- **The signature diagram DRAWS the story's metaphor — never box-and-arrow it.** A 懸崖 is a terrain cross-section with a real drop, a 天平/漏斗/金字塔 is that shape. Generic branch/flow skeletons only for genuinely branching logic, max ONE per page. The money diagram should work standalone as the share image.
- **示意 × 實物對照註解圖（schematic × annotated-photo composite）— for any PHYSICAL structure,
  the strongest form is both halves wired together.** Flat schematic on one side teaching the
  Build it as ONE SVG with the photo embedded via `<image>` in the same viewBox; the figure title states the RELATIONSHIP as a claim (full recipe: `knowledge/svg-craft.md`),
  never just the object name. Photo credit under the figure. Two hard gates: (1) VERIFY what each
  photo region actually is before pointing at it — a leader line to the wrong component is worse
  than no photo (same family as the mechanism-verify rule in ptv-build); (2) no verifiable photo
  → ship schematic-only, never annotate a guess. Note: `<image>` inside SVG is NOT an `<img>` —
  the page still needs a real raster `<img>` somewhere for og:image.
- **Never repeat the same chart skeleton for two adjacent datasets.** Two 4-bar charts in a row
  (std vs 3x load) look like copy-paste even when the data differs. Ask what the SECOND figure
  uniquely says — if it's "how things changed", encode the change itself (dumbbell/shift arrows:
  open dot = before → arrow → value = after, color = worsened/converged, off-scale values get a
  break glyph). One form per message.
- **Panel/comparison diagrams: ONE consistent visual encoding across all panels.** Three
  memory types each drawn with a different internal graphic (vertical bar / horizontal bars /
  small block) = 「圖片怪怪的」. Same mark type, same baseline, only the measured dimension
  varies (e.g. bar height = bandwidth). Qualitative charts get an explicit「示意，非實測數值」.
- **No lonely stat tile — and pair the stats that only make sense together.** A single tile
  stretched full-width reads as broken layout. Tiles ship in 2+; the strongest pairing completes
  a synthesis the reader would otherwise have to do (6.8% "DRAM share of system power WITH
  LPDDR" is misleadingly small until tile 2 adds "swap back to DDR5 → ≈4.3×, 兩成以上").
  Two numbers whose meaning depends on each other must sit side by side.
- **Hero prose rhythm:** short declarative lead lines; enumerations one item per line (`<br>` list), not a comma run-on; tease the dramatic number in the hero and save its explanation for the body; transitions into diagrams as short questions on their own line.
- **Section titles carry the story's tension, not a table of contents.** If a heading could sit on any article unchanged, rewrite it; the PAGE title too (question-hook + scope clause earns the click, a bare topic label undersells a strong piece).
- **Data-bearing / signature SVG diagrams get a small baked-in corner credit** (`<source> · <YYYY.MM>`, optionally the site URL) in muted `--text-tertiary`, bottom-right inside the viewBox, so sourcing survives screenshots and reposts. Scope: the signature diagram and any chart carrying real numbers; skip simple flow/branch/decoration SVGs. Nano-banana images stay text-free; their credit stays in the HTML caption.
