---
name: chalshubham-editorial-grid
description: >-
  Craft crisp 6-to-8-slide Graph-Paper Marker-Highlight Editorial Explainer
  carousels for @chalshubham (`editorial_grid_v1`: warm #F6F7F1 60px graph paper,
  condensed Playfair display serif, two-pass painted green/red highlighter sweeps,
  macOS window cards, distressed rubber stamps, dark takeaway pill, zero watermarks,
  zero em-dashes). Use when the user asks to create a carousel in the graph-paper
  explainer / marker-highlight / editorial grid style.
---

# `@chalshubham` Editorial Grid Studio (`editorial_grid_v1`)

Natively craft and render watermark-free `1080x1350` Graph-Paper Marker-Highlight Editorial Explainer carousels (plus `linkedin_carousel.pdf`) matching the visual system in `references/editorial_grid_anchors/`.

## Step 0: Repo & Font Check (Works in Any New Chat)
Run once on a fresh VM before rendering:
```bash
REPO=/home/antigravity/Shubhamyadav-coder/chalshubham-ig-carousels
test -d "$REPO" || REPO=/home/antigravity/chalshubham-ig-carousels
mkdir -p ~/.local/share/fonts
test -f ~/.local/share/fonts/Playfair-Var.ttf || curl -fsSL "https://raw.githubusercontent.com/google/fonts/main/ofl/playfair/Playfair%5Bopsz%2Cwdth%2Cwght%5D.ttf" -o ~/.local/share/fonts/Playfair-Var.ttf
test -f ~/.local/share/fonts/Newsreader-Italic.ttf || curl -fsSL "https://raw.githubusercontent.com/google/fonts/main/ofl/newsreader/Newsreader-Italic%5Bopsz%2Cwght%5D.ttf" -o ~/.local/share/fonts/Newsreader-Italic.ttf
test -f ~/.local/share/fonts/PlusJakartaSans.ttf || curl -fsSL "https://raw.githubusercontent.com/google/fonts/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf" -o ~/.local/share/fonts/PlusJakartaSans.ttf
test -f ~/.local/share/fonts/PatrickHand-Regular.ttf || curl -fsSL "https://raw.githubusercontent.com/google/fonts/main/ofl/patrickhand/PatrickHand-Regular.ttf" -o ~/.local/share/fonts/PatrickHand-Regular.ttf
fc-cache -f ~/.local/share/fonts
```

## Exact Visual DNA (`editorial_grid_v1`)
| Element | Exact Token / Rule |
| :--- | :--- |
| Canvas | `#F6F7F1` warm editorial cream with `60px x 60px` square grid (`rgba(22,24,20,0.068)`) + `3.2%` fine matte print grain |
| Primary Ink / Metadata | `#141512` rich charcoal ink / `#54564F` slate gray eyebrows & footer |
| Display Serif Headline | `Playfair` variable (`wght: 760`, `wdth: 87.5` condensed, `opsz: 96`, `letter-spacing: -0.022em`) |
| Italic Eyebrow & Handle | `Newsreader` italic uppercase (`29px`) for section eyebrows (`THE 10-SECOND EXPLANATION`, `BEFORE YOU SCROLL`) and `Written by @chalshubham` |
| UI Cards & Takeaway Pill | `Plus Jakarta Sans` / `Inter` inside `#FFFFFF` cards with `#EFF0EB` header bar, `#D5D6CF` border, soft elevation shadow, and `#161614` bottom takeaway pill |
| Highlighter Sweeps | Two-pass painterly SVG chisel-tip strokes: green (`#46C458`/`#77CE7F`) for truth/solution, red (`#F53D3D`/`#EC6968`) for myth/trap/hidden |
| Zero Em-Dash Rule | **NEVER** use `—` or `–` anywhere in slide JSON, captions, or alt text. `editorial_grid_renderer.py` enforces `forbid_em_dash=True` by default. |

## Inline Marker Markup (Inside JSON Strings)
- `[[g:phrase]]` -> soft green painterly highlighter sweep (body slides)
- `[[r:phrase]]` -> soft red painterly highlighter sweep (body slides)
- `[[gb:phrase]]` -> vivid green highlighter sweep (covers & CTA slides)
- `[[rb:phrase]]` -> vivid red highlighter sweep (covers & CTA slides)
- `[[x:word]]` -> bold hand-drawn red ink X crossing out a word
- `[[ug:phrase]]` -> hand-drawn green marker underline
- `[[ur:phrase]]` -> hand-drawn red double marker underline

## 10 Built-In Non-Repeating Slide Archetypes (`scripts/editorial_grid_renderer.py`)
Never repeat the same archetype back-to-back in a carousel. Typical 6-slide arc:
1. **Slide 1 (Hook Cover):** `cover_vs` (green vs red comparison + `vs` + strikethrough punchline), `cover_card` (giant serif headline + optional prop + bottom teaser card), or `cover_marker` (hand-lettered `Patrick Hand` cover).
2. **Slide 2 (Core Contrast / Myth vs Reality):** `two_col_cards` (two columns with underlined headers, optional photo prop, and window cards).
3. **Slide 3 (Anatomy / Mechanism):** `anatomy_list` (wide window card with numbered rows + right-aligned `SHARED`/`LOCKED` pills) OR `grid_steps` (2x2 visual step tiles with curved arrows & tilted rubber stamp).
4. **Slide 4 (Proof / Comparison):** `checklist_vs` (side-by-side red/green marker banners with 5 checklist rows) OR `bar_chart` (painted horizontal probability/comparison bars + handwritten annotation + stamp).
5. **Slide 5 (Motive / Mental Model):** `stacked_flow` (2 stacked window cards linked by curved left charcoal arrow + tilted distressed rubber stamp + optional top-right prop).
6. **Slide 6 (Closing CTA):** `cta_scroll` (`BEFORE YOU SCROLL` + giant stacked highlighted headline + optional top-right prop + tangled-scribble-to-green-arrow SVG + `JOIN THE CONVERSATION` card).

## Optional Isolated Photo Prop Cookbook (`generate_image`)
When a slide benefits from a tactile real-world object (cake slice, marble block, brass padlock, strawberry, paintbrush, scissors), pass a single zero-text prop prompt to `generate_image`:
> `Studio top-down / three-quarter macro photograph of a single [object, e.g., brass padlock / rough white marble cube / slice of vanilla layer cake on a white plate], isolated cleanly on a pure solid flat #FFFFFF white background, soft natural diffuse contact shadow directly beneath the object, ultra-crisp editorial magazine photography, zero text, zero labels, zero watermark, generous empty pure white margin around the object.`

Attach it in the slide JSON as:
```json
"prop": { "path": "assets/story_art/<slug>/prop_padlock.jpg", "width": 220, "blend": "multiply" }
```
Because the canvas is warm off-white `#F6F7F1`, `"blend": "multiply"` makes the pure white studio background vanish completely while keeping the natural contact shadow crisp on top of the graph paper grid!

## Rendering & Verification Command
```bash
python3 "$REPO/scripts/editorial_grid_renderer.py" \
  --spec <spec.json> \
  --out <output_dir> \
  --pdf
```
1. Inspect **every rendered JPEG** via `view_file` to verify zero clipping, crisp marker overlap, balanced whitespace, and clean typography.
2. Write a swipeable preview artifact (`<slug>_preview.md`) with Instagram caption (zero em-dashes), LinkedIn caption, and per-slide `alt_text`.
3. Only commit into `assets/<carousel-id>/` and `queue.json` (status `draft` until user approves) after visual QA passes, then run `python3 -m unittest discover -s tests -v`.
