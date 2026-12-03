# Knowledge: Nano Banana (Gemini) Editorial Illustrations

> How to generate clean editorial illustrations for HTML pages / posts / decks.
> Read this before generating any illustration with `scripts/gen_illustrations.py`.

## When to reach for this (updated 2026-08-04)

**Standing preference: use nano-banana 示意圖 MORE often than feels natural.** The 2026-08-04 rule is to draw 示意圖 for concepts far more readily than the old "sparing / one hero at
most" guidance allowed. On a normal explainer or thesis, budget **2–4 concept images**.

Decision test — **"could a camera have taken this?"**

| Answer | Medium |
|---|---|
| Yes, and the real thing exists | **REAL photo** — web-search it, credit it. Never generate a stand-in. |
| No — it's an idea, mechanism, analogy, force, mood, before/after | **nano-banana 示意圖** ← default here, and take it often |
| No — it's a labelled structure, exact proportion, or data | **SVG** (`svg-diagram` skill) |

The one thing still banned is **substitution**: a generated image sitting where a real photo or a
real schematic belongs. A 示意圖 *next to* a cross-section is good; a 示意圖 *instead of* one is the
"empty and quite meaningless" failure from 2026-07-20. Also still true: images must carry no text
(the model garbles it) — always Read every generated PNG before shipping.

## The env recipe (the part you forget)

- **Model:** `gemini-nano-banana-2.1` ("nano banana"; override with `NANO_BANANA_MODEL`). Never downgrade to 2.0.
  `gemini-3.1-flash-image-preview` is gone on Vertex AI (404, checked 2026-12-03).
- **Interpreter:** a base/system Python often lacks `google.genai`. Use a venv that has it
  (`pip install google-genai python-dotenv`); check with `python3 -c "import google.genai"`.
- **Auth, two providers:** `gemini` = `GEMINI_API_KEY`; `vertex` = Vertex AI with no key
  (`P2V_PROVIDER=vertex`, `GOOGLE_CLOUD_PROJECT`, optional `GOOGLE_CLOUD_LOCATION` (default
  `global`) and `P2V_GCLOUD_ACCOUNT` to use that gcloud account's token instead of ADC). The
  reusable script (`scripts/gen_illustrations.py`) reads these from the environment or from a
  `.env` near the spec, up to the repo root, or at `~/.config/post-to-visual/.env`.
- **Call shape:** `client.models.generate_content_stream(model=..., contents=prompt,
  config=types.GenerateContentConfig(temperature=0.7, response_modalities=["IMAGE","TEXT"]))`,
  then read `chunk.parts[].inline_data.data` (PNG bytes). Wrap in a SIGALRM timeout
  (~150s) — it occasionally hangs.

## Prompt patterns that actually worked

These produced clean, on-brand results in practice:

1. **"Absolutely no text, no letters, no numbers, no labels anywhere in the image."**
   This is the single most important line. Nano banana garbles any text it tries to
   render. Convey meaning with icon-shapes (a pen, a magnifying glass, a shield, a
   rocket), not words.
2. **Pin the palette.** Give 3-5 named hexes + "flat editorial vector illustration,
   subtle paper grain, thin clean linework, generous negative space, no gradients,
   no glow." Repeat the palette block on every job so a multi-image set stays cohesive.
3. **State the aspect + composition in words** ("a wide 16:9 isometric illustration
   of ..."). There's no reliable aspect-ratio flag; describe it.
4. **Isometric + flat vector** reads as "editorial tech explainer" and matches the
   v2-standalone HTML look. Good default for concept/metaphor images.
5. **One scene per job.** For a before/after, ask for a single split-scene with a
   vertical divider ("LEFT HALF: ... RIGHT HALF: ...") rather than two images.
6. **Concept > literal.** "five-step ascending staircase, a lone human with hand
   tools at the bottom, progressively more robots and fewer humans climbing up" beats
   any literal diagram — and for literal data, use the `svg-diagram` skill instead.

## Division of labor: image vs SVG

- **Nano banana** → atmospheric / metaphor / hero illustrations. Not data, not text.
- **`svg-diagram` skill** → anything with labels, real numbers, matrices, flows.
  Crisp, themeable (light/dark via CSS vars), editable. A typical page uses AI images for
  the hero/metaphor and hand-built SVG for the data matrices and spectra.

## Object + overlay (Track C2) — the hybrid, added 2026-08-17

There is a **third** mode, and it beats both of the above whenever the subject is a physical
artefact (a busbar, a breaker, an FAU, a connector, a cold plate). It was added after a busway
explainer page. Full spec: the `svg-diagram` skill's `references/annotated-object-style.md`.

**The split: nano banana draws the OBJECT, SVG draws the PHYSICS.**

1. Generate a clean product-style render of the object — one job, no text, plain background,
   3/4 or isometric view, consistent lighting. Prompt shape:
   > "A clean 3D product render of ⟨object⟩, three-quarter view, neutral studio lighting,
   > plain uniform background, no scene, no environment, no people. Absolutely no text, no
   > letters, no numbers, no labels, no logos anywhere in the image."
2. **Reuse that ONE render across all three panels.** Same object, three different overlays —
   that repetition is the whole teaching mechanism. Regenerating a new object per panel throws
   it away and the reader will see three unrelated pictures.
3. Overlay in SVG/HTML on top of the `<img>`: flow arrows on panel 1, exploded drop-in dashed
   line + ghost outline on panel 2, wavy heat arrows on panel 3. Plus the HUD-bracket title chip
   and the body copy. Everything text-shaped stays in the DOM.
4. Position the overlay with a wrapper (`position:relative` + absolutely-positioned SVG at
   `inset:0`, `viewBox` matched to the image aspect) so it scales with the render.

Why bother: the image model gives you an object that looks real, which no SVG will; the DOM
overlay keeps the labels crisp, selectable, translatable and theme-aware, which no PNG will.
Neither half works alone.

## Gotchas

- **Nano banana returns JPEG bytes, not PNG.** If you save them as `*.png`, the file is a JPEG-named-`.png`. Browsers tolerate it, but strict OG crawlers — **LINE especially** — try to decode it as PNG, fail, and drop the social-preview image (favicon shows, hero doesn't). `gen_illustrations.py` now derives the extension from `inline_data.mime_type` (→ `.jpg`), so reference `.jpg` in your HTML (`og:image`, `twitter:image`, `<img src>`). If you ever hand-save, run `file *.png` to check the real bytes. Fix for already-shipped pages: rename `hero.png`→`hero.jpg`, update the 3 refs; the OG URL still matches, CF then serves `image/jpeg`. On LINE, bust its cache by sharing with a `?v=2` suffix (no re-scrape tool there).
- A system Python may fail with `ModuleNotFoundError: google.genai` — use a venv that has google-genai installed.
- Images come back as PNG bytes in a streamed chunk; if `chunk.parts is None`, skip it.
- Aspect ratio is a suggestion, not a guarantee. The model targets ~16:9 but crops
  vary; `object-fit:cover` on the `<img>` absorbs the difference.
- If text sneaks into an image anyway, regenerate — don't ship garbled glyphs.
- Browse/QA over `file://` is blocked by gstack-browse; serve with
  `python3 -m http.server` and hit `localhost` to screenshot-verify.

## Key configuration (moved from SKILL.md step 2)
**The key is configurable** (no longer pinned to one machine): `gen_illustrations.py` reads
`GEMINI_API_KEY` from the env, or `--env path/to/.env`, or auto-discovers a `.env` in the
spec's folder / up to the repo root / `~/.config/post-to-visual/.env`. No key → it exits with
the SVG-only instructions above. Provider: `"provider"` in the spec, `--provider`, or env
`P2V_PROVIDER`; `gemini` (API key) and `vertex` (keyless, see the env recipe) ship today, with a
seam to add OpenAI/Flux/local later.

## Spec JSON shape
Write a JSON spec and run `python3 scripts/gen_illustrations.py path/to/<slug>.spec.json`:
Spec shape (`jobs` = name → prompt; `palette` is appended to every job; `out_dir` is
relative to the spec file):
```json
{
  "out_dir": "<slug>-assets/images",
  "palette": "Limited flat palette: deep indigo (#4F46E5), teal (#0D9488), amber (#F59E0B), coral (#F87171), on off-white (#FAFAF8). Flat editorial vector, thin linework, generous negative space, no gradients. Absolutely no text, no letters, no numbers, no labels anywhere.",
  "jobs": { "hero": "A wide 16:9 isometric illustration of ...", "metaphor": "A split-scene ..." }
}
```

## Spec folder layout
- Keep the build-input spec in a sibling `specs/` folder (`specs/<slug>.spec.json`) with `"out_dir": "../pages/<slug>-assets/images"` (resolved relative to the spec file), never inside the deliverable folder or `*-assets/`, so a deploy that copies the assets folder cannot ship prompts.
- Name the asset folder with the live slug only: `<slug>-assets/`.
