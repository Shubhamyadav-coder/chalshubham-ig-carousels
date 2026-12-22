# Carousel Design System — `@chalshubham` (Option A: Single Signature Style)

Visual foundation synthesized from `references/1000113925.jpg`, `1000113926.jpg`, `1000113928.jpg`, `1000114046.jpg`, `1000114047.jpg`, and `1000114048.jpg` (slide design language only; all phone status bars, Pinterest UI buttons, and watermarks excluded).

---

## 1. Dimensions, Format & Instagram Graph API Compliance
- **Exact dimensions:** `1080 × 1350` px (`4:5` portrait—the tallest aspect ratio accepted by Meta's Instagram Content Publishing API).
- **File format:** Standard **baseline RGB JPEG** (`format="JPEG"`, `mode="RGB"`, `progressive=False`, `quality=94`, `subsampling=0`, strictly `< 8 MB` per slide).
- **Carousel length:** 5–8 slides (standard 7 slides; Meta API range 2–20).
- **Alt text:** Required on every single slide (`alt_text` sent directly to Meta container creation).
- **Hashtags:** Strictly 3–5 relevant topic hashtags appended to caption (caption ≤ 2,200 chars).

---

## 2. 2026 Profile-Grid & UI Safe Zone (Hard Bounds)
Instagram's 3:4 profile grid trims **~34px off each side** of a `1080×1350` (4:5) cover, and mobile overlays occupy the top-right (`1/N` badge) and bottom (pagination dots / action bar).

| Edge | Minimum Safe Margin | Renderer Default Padding | Automated Enforced Bound |
| :--- | :--- | :--- | :--- |
| Left | `≥ 70px` | `92px` | `minLeft ≥ 76px` |
| Right | `≥ 70px` | `92px` | `maxRight ≤ 1004px` |
| Top | `≥ 90px` | `96px` | `minTop ≥ 90px` |
| Bottom | `≥ 90px` | `96px` | `maxBottom ≤ 1260px` |

- **Top-right corner rule:** Keep top-right clear of headlines and critical text so Instagram's native `1/7` dark pill never collides with content.
- **Overflow guard:** `scripts/renderer.py` verifies zero scroll overflow and checks bounding boxes of every visible text/media element inside headless Chromium before exporting JPEG.

---

## 3. Fixed Color Palette (Single Signature Style)

| Token | Hex / Value | Usage |
| :--- | :--- | :--- |
| `obsidian` | `#0A0B0A` | Primary dark slide canvas (Cover, alternating body slides, CTA) |
| `obsidian-surface` | `#141613` | Dark elevated cards, contrast panels |
| `obsidian-glass` | `rgba(255, 255, 255, 0.07)` | Frosted pill badges (`backdrop-filter: blur(12px)`, border `rgba(255,255,255,0.16)`) |
| `obsidian-rule` | `#232621` | Hairlines and architectural grid on dark slides |
| `chalk` | `#F2F2EE` | Primary light slide canvas (alternating body slides) |
| `chalk-surface` | `#E6E7E0` | Subtle muted card surface on light slides |
| `chalk-rule` | `#D1D3CB` | Hairlines and architectural grid on light slides |
| `volt-lime` | `#CCFF00` | Signature brand accent: highlight phrases, stat numerals, hero feature card, CTA pill |
| `ink-light` | `#F5F5F0` | Primary headline text on dark canvas |
| `ink-light-2` | `#B8BBB2` | Body prose on dark canvas |
| `ink-dark` | `#0A0B0A` | Primary headline text on light canvas and on `#CCFF00` surfaces |
| `ink-dark-2` | `#343732` | Body prose on light canvas |
| `muted-dark` | `#7A7E76` | Metadata / lockup text on dark canvas |
| `muted-light` | `#666A62` | Metadata / lockup text on light canvas |

> **Accessibility rule:** Never render `#CCFF00` text directly on `#F2F2EE` light backgrounds. On light slides, apply `#CCFF00` as a solid highlighter pill/background behind `#0A0B0A` ink, or place `#CCFF00` ink inside a `#0A0B0A` dark panel.

---

## 4. Typography & Inline Formatting
- **Display Headings:** `'Inter Display', 'Inter', sans-serif`, weight `800–900`, tight tracking `-0.04em`, `line-height: 1.02–1.07`, `text-wrap: balance`.
- **Body Prose:** `'Inter', sans-serif`, weight `400–500`, `28px–32px`, `line-height: 1.44`, `text-wrap: pretty`.
- **Editorial Contrast Accent (`_italic_`):** `'IBM Plex Serif', Georgia, serif` italic for sharp magazine emphasis.
- **Metadata / Badges / Counters:** `'DM Mono', 'IBM Plex Mono', monospace`, uppercase with `0.12em` tracking.
- **Typographic Quotes:** Automatic curly editorial quotes (`“”`) and apostrophes (`’`).
- **Highlight Syntax:**
  - `*phrase*` → Volt Lime accent text on dark canvas; crisp Volt Lime highlighter marker pill (`#CCFF00` bg, `#0A0B0A` text) on light canvas.
  - `**bold**` → Bold high-contrast ink.
  - `_italic_` → Editorial serif italic.

---

## 5. Header/Footer Lockup & Alternating Slide Rhythm
- **Header (every slide):** Top-left minimal 3-tile geometric brand mark (Volt Lime + ink) + uppercase pillar/section label (`BUSINESS MECHANICS`). Top-right stays clean.
- **Footer (every slide):** Thin `1px` rule above; bottom-left `@chalshubham`; bottom-right `01 / 07` counter (+ Volt Lime `SWIPE →` pill on Slide 1).
- **Alternating Light/Dark Rhythm (default 7-slide arc):**
  1. **Slide 1 (`cover_hook` · DARK `#0A0B0A`):** 5–10 word punchy headline with ONE `#CCFF00` highlighted phrase + subtle studio visual anchor (ambient glow or dark sculptural object) + short sub-hook.
  2. **Slide 2 (`stat_row` · LIGHT `#F2F2EE`):** Big high-contrast stat/number rows (2–3 rows, bold left numeral badge + crisp right explanation separated by hairlines).
  3. **Slide 3 (`step_pill` · DARK `#0A0B0A`):** Frosted glass `STEP 01` / `MECHANIC 01` pill badge + tight headline + crisp `< 35-word` copy + subtle accent takeaway line.
  4. **Slide 4 (`visual_metaphor` · LIGHT `#F2F2EE` or DARK `#0A0B0A`):** Clean bespoke visual metaphor generated via Nano Banana 3 (`generate_image`), framed cleanly inside safe margins with a Volt Lime caption ticker strip + punchy headline + short body (`< 30 words`).
  5. **Slide 5 (`contrast_split` · DARK `#0A0B0A` or LIGHT `#F2F2EE`):** Crisp 2-part contrast comparison (muted panel vs sharp inverted Volt-Lime-accented panel).
  6. **Slide 6 (`lime_card` or `pill_stack` · DARK `#0A0B0A`):** High-impact rounded `#CCFF00` feature card (`#0A0B0A` ink) or stacked `#CCFF00` takeaway pills—breaks visual monotony before the finale.
  7. **Slide 7 (`cta_close` · DARK `#0A0B0A`):** Clean 1-sentence synthesis + Volt Lime save/follow `@chalshubham` CTA pill.

---

## 6. Copy & Visual Metaphor Discipline
- **Slide 1 headline:** Strictly **5–10 words**—readable at a glance as a small profile-grid thumbnail.
- **Body slide copy (Slides 2–6):** Strictly **≤ 40 words of body copy per slide** (ideal: 20–35 words). Never write dense wall-of-text paragraphs.
- **Layout variety:** Never use the same body layout on two consecutive slides.
- **Nano Banana 3 (`generate_image`) Visual Metaphors:**
  - Minimalist, studio-lit sculptural object or architectural metaphor in matte charcoal/monochrome with a single subtle electric acid-lime (`#CCFF00`) light or element.
  - **ZERO embedded text, letters, numbers, UI chrome, or watermarks** inside generated images (all typography is rendered cleanly in HTML/CSS).
  - Aspect ratio `3:2` or `16:9` for framed top-half visual slides, or `1:1` subtle dark backdrop anchor for covers.

---

## 7. Version 2 Story-First Editorial Fable Standard (`pine_fable_zine_v2` — Approved Active Direction)

Effective starting **`2026-w53`**, `@chalshubham` pivots away from repetitive boxed card templates to **story-first illustrated fables** that a 10-year-old grasps in seconds while preserving full technical depth.

### Visual DNA (Synthesized from `references/`)
- **Palette:** Deep Pine `#122B24`, Off-White Graph Paper `#F7F8F5`, Acid-Lime `#C8E64C`, Muted Sage Gray `#8F9C94`.
- **Typography:**
  - Headlines & narrative prose: `'EB Garamond', 'IBM Plex Serif', Georgia, serif` (bold display + italic *New Yorker* cartoon captions).
  - Structural punchlines & stickers: `'Inter Display', 'Inter', sans-serif`.
  - Margin callouts, arrows & circles: `'DkgHandwriting', 'Comic Neue', cursive` + hand-drawn SVG arrows/ovals.
  - Footer lockup (`@chalshubham` · `01 / 08`): `'DM Mono', monospace`.
- **Reference Mechanics (Never Repeat the Same Layout Twice in a Deck):**
  - Graph-paper notebook cover + bold serif + `#C8E64C` marker sweep + `Swipe →` + tilted cutout card (`@growwithcolby` `6bb3174f` / `cde678cc`).
  - Framed *New Yorker* cartoon panel with italic quote caption (`f028024f`).
  - Full-bleed atmospheric dark editorial zine with hand-circled keyword & margin arrow (`1000114048`).
  - Jagged torn-paper vertical contrast split (`1000113925`).
  - Annotated map/scene with handwritten margin callout chips.
  - Floating cutout sticker/receipt/object collage (`cde678cc`).
  - Hand-circled technical concept reveal on Deep Pine (`1000114048`).

### Mandatory 8-Slide Structure & Production Discipline
- **Slides 1–5:** Pure visual story/fable (zero textbook jargon; concrete characters, stakes, and twists).
- **Slide 6:** Clean transition to the real-world Indian/global mechanism (DMart, Amazon, UPI, ₹4,000 → ₹1,999, printers, Seoul highway, etc.).
- **Slide 7:** Technical concept reveal + razor-sharp takeaway closer.
- **Slide 8 (Mandatory CTA):** Dedicated Version 2 graph-paper editorial CTA with 4 tactile cutout action cards (**Like**, **Save**, contextual **Share**, and **Follow `@chalshubham`**).
- **Zero Em-Dash Rule (Anti-AI-Slop Voice):** NEVER use em-dashes (`—` / `&mdash;`) or en-dashes (`–`) anywhere in slide copy, stickers, CTAs, or Instagram captions. Use clean periods, commas, colons, or crisp line breaks so the writing reads genuinely human.
- **No AI-Slop Rush Rule:** Build, illustrate, and visually inspect **one carousel at a time**. Never force batch output with recycled templates or placeholder graphics when image generation is rate-limited.

