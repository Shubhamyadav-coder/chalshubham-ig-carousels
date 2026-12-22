---
name: chalshubham-fable-studio
description: >-
  Craft story-first 8-slide Instagram fable carousels and generate matching
  gouache/ink monkey-universe illustrations for @chalshubham (pine_fable_zine_v2:
  Deep Pine #122B24, Off-White #F7F8F5, Acid-Lime #C8E64C, zero em-dashes).
  Use when the user asks to craft a day or fable carousel, generate matching
  fable illustrations, write a new @chalshubham monkey story, or edit/re-render slides.
---

# `@chalshubham` Fable Studio (`pine_fable_zine_v2`)

Craft **one** 8-slide story-first editorial fable carousel at a time with bespoke illustrations, zero repeated boxed layouts, and zero em-dashes.

## Bundled References (Read Only What You Need)
- Image generation prompts & visual anchors: [references/image_prompt_cookbook.md](references/image_prompt_cookbook.md)
- Non-repeating V2 slide layout patterns & CSS gotchas: [references/layout_archetypes.md](references/layout_archetypes.md)
- Final 10-point visual & voice QA checklist: [references/qa_checklist.md](references/qa_checklist.md)

## Step 0: Repo & Environment Check (Works in Any New Chat)
Run once at the start of a fresh chat:
```bash
REPO=/home/antigravity/chalshubham-ig-carousels
test -d "$REPO" || gh repo clone Shubhamyadav-coder/chalshubham-ig-carousels "$REPO"
fc-list : family | grep -qi "EB Garamond" || sudo apt-get update && sudo apt-get install -y fonts-ebgaramond fonts-inter fonts-dkg-handwriting fonts-dm-mono fonts-ibm-plex
python3 -c "import PIL, playwright" 2>/dev/null || pip install pillow playwright
```

## Step 1: Load or Write One Story Script
1. If crafting a planned day in `2026-w53`, read that single entry from `$REPO/specs/2026-w53_fables.json`.
2. If creating a brand-new topic, verify real-world numbers/facts first via web search, then draft an **8-slide fable** using relatable Indian examples (DMart, UPI, Blinkit, Zomato, PVR INOX, CRED, Jio) where a 10-year-old grasps the story in seconds while keeping full technical depth:
   - **Slides 1 to 5:** Pure story (concrete monkey/character stakes, twist, engine; zero textbook jargon).
   - **Slide 6:** Real-world Indian/global mechanism transition.
   - **Slide 7:** Technical concept reveal + sharp closing mental model.
   - **Slide 8:** Mandatory Like / Save / contextual Share / Follow `@chalshubham` CTA via `build_slide8_cta()`.
3. **Hard Voice Rule:** Strip every em-dash (`—` / `&mdash;`) and en-dash (`–`) from all slide text, stickers, captions, and alt text. Use periods, commas, colons, or clean line breaks.

## Step 2: Generate 6 Cohesive Zero-Text Illustrations
Read [references/image_prompt_cookbook.md](references/image_prompt_cookbook.md) before calling `generate_image`.
1. Generate **6 illustrations** (`s1`, `s2`, `s3`, `s4`, `s5`, `s7`) in two clean batches of 3 (Slide 6 uses crisp HTML/CSS/SVG tactile collage; Slide 8 uses `build_slide8_cta()`).
2. Always pass the matching JPEG from `$REPO/references/style_anchors/` in `ImagePaths` to lock brush texture, palette, and character style. For recurring characters inside the same fable, also pass your newly generated `s1` image in `ImagePaths`.
3. Enforce **ZERO embedded text, letters, numbers, labels, logos, or watermarks** inside every prompt.
4. If `generate_image` hits a rate limit, **stop immediately and report the retry window**. Never substitute rushed slop.
5. Visually inspect every generated image via `view_file` and copy clean outputs to `$REPO/assets/story_art/<carousel-id>/s{1,2,3,4,5,7}.jpg`.

## Step 3: Build Non-Repeating V2 Slide HTML
Read [references/layout_archetypes.md](references/layout_archetypes.md) to pick distinct layouts for Slides 1 to 7 (never repeat the same layout twice in a deck).
1. Add a builder function (e.g., `build_day6_w53_slides(art_dir)` or `build_<slug>_slides(art_dir)`) and CLI option in `$REPO/scripts/fable_v2_renderer.py`.
2. Always call `build_slide8_cta(...)` with a **strictly single-line** `cta_kicker` (<= 48 chars) and story-specific `cta_share_copy`.
3. Always pass `forbid_em_dash=True` to `render_slides_to_dir(...)`.

## Step 4: Render & Visually QA Every Slide
1. Render `1080x1350` baseline RGB JPEGs into `<ArtifactDir>/<slug>_v2/`:
   ```bash
   python3 "$REPO/scripts/fable_v2_renderer.py" --day <N> --out <ArtifactDir>/<slug>_v2
   ```
2. Open **ALL 8 JPEGs** via `view_file` and verify every item in [references/qa_checklist.md](references/qa_checklist.md).
3. Apply surgical CSS/copy micro-fixes, re-render, and re-verify every edited slide until all 8/8 slides are spotless.

## Step 5: Preview Artifact, Tests & Clean Push
1. Write a user-facing preview artifact `<ArtifactDir>/<slug>_v2_preview.md` with:
   - All 8 slides embedded in a swipeable ````carousel```` block
   - Draft em-dash-free story caption + **3 to 5 relevant hashtags** (total <= 2,200 chars)
   - Descriptive per-slide **alt text** for all 8 slides
2. Run unit tests: `python3 -m unittest discover -s tests -v`.
3. Stage ONLY `scripts/fable_v2_renderer.py` and `assets/story_art/<carousel-id>/` (never modify `queue.json` or `2026-w52` without explicit user sign-off), commit, and run `gh auth status && git push origin main`.
4. Ask the user for tweaks or permission before moving to the next carousel.
