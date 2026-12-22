---
description: Version 2 visual, typography, layout diversity, safe-zone, and anti-AI-slop rules for @chalshubham carousels.
---

# Carousel Design Standard (`@chalshubham` · `pine_fable_zine_v2`)

Active visual system synthesized from `references/` (layout mechanics only; ignore all screenshot UI chrome, status bars, and watermarks). See [`references/README.md`](../../references/README.md) for exact image anchor paths.

## 1. Meta Format & 2026 Profile-Grid Safe Zone
- **Exact size:** `1080 × 1350` px (`4:5` portrait).
- **File spec:** Baseline RGB JPEG (`mode="RGB"`, `progressive=False`, `quality=94`, `subsampling=0`, strictly `< 8 MB`).
- **2026 3:4 grid safe bounds:** Keep all headlines and key elements **>= 70px** from left/right edges (default `88px` to `92px` padding; Instagram's 3:4 grid trims ~34px per side) and **>= 90px** from top/bottom edges. Keep the top-right clear for Instagram's native `1/N` badge.
- **Overflow & dash guards:** `scripts/fable_v2_renderer.py` enforces `scrollW <= 1080`, `scrollH <= 1350`, and `forbid_em_dash=True` (rejects `\u2014` and `\u2013` in rendered DOM text).

## 2. Active Version 2 Palette (`pine_fable_zine_v2`)
| Token | Hex | Role |
| :--- | :--- | :--- |
| Deep Pine | `#122B24` | Dark full-bleed canvases, dark split panels, ink on light slides |
| Off-White Graph Paper | `#F7F8F5` | Light canvases with `56px` `rgba(18,43,36,0.06)` notebook grid |
| Acid-Lime | `#C8E64C` | Highlighter marker sweeps (`.marker`), glowing story focal props, hand-drawn ovals, CTA accent |
| Muted Sage Gray | `#8F9C94` | Secondary muted contrast side, subdued archive states, subtle metadata |

- **Contrast rule:** Never render `#C8E64C` text directly on `#F7F8F5` light backgrounds. On light slides, always use `#C8E64C` as a solid highlighter pill or card behind `#122B24` ink.

## 3. Typography Stack
Install if missing on a fresh VM: `sudo apt-get install -y fonts-ebgaramond fonts-inter fonts-dkg-handwriting fonts-dm-mono fonts-ibm-plex`

- **Headlines & narrative prose:** `'EB Garamond', 'IBM Plex Serif', Georgia, serif` (bold display; italic for *New Yorker* cartoon captions).
- **Punchlines, UI cards & `₹` numerals:** `'Inter Display', 'Inter', sans-serif` (always wrap `₹` prices in `.price-sans` because `EB Garamond` lacks a matching rupee glyph).
- **Margin notes & handwritten kickers:** `'DkgHandwriting', 'Comic Neue', cursive` + hand-drawn SVG arrows/ovals. Keep descenders (`f`, `g`, `p`, `y`) at least `16px` to `22px` clear of serif headlines below.
- **Footer lockup:** `'DM Mono', monospace` (`@chalshubham` bottom-left, `01 / 08` bottom-right). On bright mossy art slides, wrap footer text in translucent cream chips (`rgba(247,248,245,0.92)`).

## 4. Mandatory 8-Slide Narrative Arc & Layout Diversity
Never repeat the same boxed template on consecutive slides. Every carousel uses **8 slides**:
1. **Slide 1 (The Hook):** Punchy story cover on Deep Pine or Off-White Graph Paper, readable at small 3:4 profile-grid thumbnail size.
2. **Slides 2 to 5 (The Fable):** Pure visual story with zero textbook jargon (concrete characters, stakes, twist). Mix archetypes: framed *New Yorker* cartoon panel, full-bleed dark editorial zine with hand-circled word, jagged torn-paper contrast split, overhead contour map with callout chips, light storybook poster.
3. **Slide 6 (The Real World):** Clean visual transition to relatable Indian/global mechanics (custom HTML/CSS/SVG tactile collage: price tag, phone QR funnel, browser tab bar, split workflow architecture).
4. **Slide 7 (The Closer):** Technical concept reveal with hand-circled keyword + sharp final mental model.
5. **Slide 8 (Mandatory CTA):** Built with `build_slide8_cta()` on Off-White Graph Paper featuring a **strictly single-line** handwritten kicker + 4 tilted cutout cards (**Like**, **Save**, story-specific **Share**, **Follow `@chalshubham`**).

## 5. Voice, Illustrations & Craft Guardrails
- **Zero Em-Dash Rule:** Never use `—` (`&mdash;`) or `–` (`&ndash;`) in slide copy, stickers, CTAs, captions, or alt text. Use periods, commas, colons, or clean line breaks.
- **Zero Embedded Text in AI Art:** Every `generate_image` call must explicitly forbid embedded text, letters, numbers, logos, or watermarks inside the illustration; render all typography cleanly in HTML/CSS.
- **Illustration Pacing:** Generate 6 cohesive illustrations per carousel (`s1`, `s2`, `s3`, `s4`, `s5`, `s7`) using `references/style_anchors/` in `ImagePaths`, and build Slide 6 as crisp HTML/CSS/SVG collage + Slide 8 via `build_slide8_cta()`.
- **Metadata:** Every slide requires descriptive `alt_text`. Every caption uses **3 to 5 relevant hashtags** (total caption <= 2,200 chars).
- **Legacy `2026-w52` Lock:** `2026-w52` (`volt_lime` 7-slide decks in `scripts/renderer.py`) is already approved and live. Do not modify `2026-w52` assets or entries.
