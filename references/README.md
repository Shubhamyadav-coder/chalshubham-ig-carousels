# `@chalshubham` Visual Reference Library

Use this folder to keep **layout diversity** and **illustration continuity** identical across different chats without re-explaining the aesthetic.

---

## 1. Illustration Style Anchors (`references/style_anchors/`)

Pass one of these JPEGs into `generate_image(ImagePaths=[...])` when generating new fable scenes so the brush texture, gouache/ink line work, monkey proportions, and exact Deep Pine / Off-White / Acid-Lime palette stay 100% consistent.

| File | Exact Palette & Mood | Best Used For |
| :--- | :--- | :--- |
| `references/style_anchors/dark_pine_monkey_anchor.jpg` | Deep Pine `#122B24` shadow canvas, warm earthy brown fur, single glowing `#C8E64C` accent focal object | Dark covers (Slide 1), dramatic close-ups (Slides 3, 4), poetic closers (Slide 7) |
| `references/style_anchors/light_parchment_monkey_anchor.jpg` | Clean `#F7F8F5` warm off-white storybook ink + watercolor gouache | Framed *New Yorker* cartoon panels (Slide 2), bright storybook posters (Slide 5) |
| `references/style_anchors/editorial_split_anchor.jpg` | Muted Sage Gray `#8F9C94` side vs Deep Pine + `#C8E64C` glowing contrast side | Split-frame twist slides and side-by-side comparisons (Slide 4 / Slide 6) |
| `references/style_anchors/aerial_map_anchor.jpg` | Overhead Deep Pine `#122B24` canopy/valley with glowing `#C8E64C` contour lines and trails | System-level zoom-out maps, network bottlenecks, and flow diagrams (Slide 3 / Slide 5) |

> **Character Continuity Tip:** Inside any single carousel where the same character returns across multiple slides (for example, an elder monkey or merchant), pass Slide 1's newly generated image as a second `ImagePaths` reference alongside the palette anchor so the character's face and outfit stay locked.

---

## 2. Editorial Layout Inspiration (`references/*.jpg`)

Ignore phone status bars, Pinterest chrome, and watermarks in these screenshots. Extract **only** the editorial grid, typography rhythm, and composition mechanics:

| File | Design Mechanic Extracted | Used In Version 2 |
| :--- | :--- | :--- |
| `references/6bb3174f-2395-4817-8cc5-0ecdc68d288b.jpg` | Off-white graph-paper notebook cover, bold serif headline, lime highlighter marker sweep, `Swipe →` arrow | Light Hook Covers & Story Openers |
| `references/cde678cc-ac39-4e39-89b3-e2d66f023d59.jpg` | Tactile tilted cutout stickers/cards with hard offset drop shadows on graph paper | Slide 6 Real-World Collages & Slide 8 CTA Cards |
| `references/f028024f-5708-45df-a4ca-14d504212892.jpg` | Thin black-bordered *New Yorker* editorial cartoon panel with italic quote caption below | Slide 2 Setup Panels |
| `references/1000114048.jpg` | Full-bleed dark editorial zine layout with hand-drawn lime oval circling one punchline word + handwritten margin note | Slide 3 Tension & Slide 7 Closer Reveals |
| `references/1000113925.jpg` | High-contrast jagged torn-paper vertical split contrasting two opposing states | Slide 1 / Slide 4 / Slide 6 Contrast Splits |
| `references/1000113926.jpg`, `1000113928.jpg`, `1000114046.jpg`, `1000114047.jpg` | Clean editorial typography hierarchy, breathing room, and minimalist framing | Baseline 2026 safe-zone & visual clarity standards |

---

## 3. Graph-Paper Editorial Explainer Style Anchors (`references/editorial_grid_anchors/`)

Visual anchors for the **`editorial_grid_v1`** style pack rendered natively by `scripts/editorial_grid_renderer.py` (skill: `chalshubham-editorial-grid`):

| File | Archetype (`type`) | Visual Mechanics |
| :--- | :--- | :--- |
| `references/editorial_grid_anchors/cover_vs_anchor.jpg` | `cover_vs` | Vivid green vs red painterly highlight blocks, italic `vs`, red X cross-out punchline |
| `references/editorial_grid_anchors/cover_card_prop_anchor.jpg` | `cover_card` | Bold left-aligned serif cover, red brush highlight, floating photo prop, bottom teaser card |
| `references/editorial_grid_anchors/two_col_cards_anchor.jpg` | `two_col_cards` | Two columns with green/red brush underlines, vertical divider, macOS window cards, dark bottom pill |
| `references/editorial_grid_anchors/anatomy_list_anchor.jpg` | `anatomy_list` | Wide window card with numbered rows, check/cross icons, right-aligned `SHARED`/`LOCKED` pills |
| `references/editorial_grid_anchors/checklist_vs_anchor.jpg` | `checklist_vs` | Side-by-side red/green marker-banner headings with 5 comparison checklist rows |
| `references/editorial_grid_anchors/stacked_flow_stamp_anchor.jpg` | `stacked_flow` | Two stacked window cards linked by curved left ink arrow + tilted distressed rubber stamp |
| `references/editorial_grid_anchors/grid_steps_anchor.jpg` | `grid_steps` | 2x2 visual step tiles connected by curved arrows + tilted rubber stamp |
| `references/editorial_grid_anchors/bar_chart_anchor.jpg` | `bar_chart` | Painted horizontal probability/comparison bars + handwritten margin arrow + rubber stamp |
| `references/editorial_grid_anchors/cta_scroll_anchor.jpg` | `cta_scroll` | `BEFORE YOU SCROLL` giant stacked headline + tangled-scribble-to-green-arrow + CTA card |
