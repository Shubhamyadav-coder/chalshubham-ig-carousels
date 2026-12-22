# Version 2 Layout Archetypes & Solved CSS Gotchas

Never repeat the same layout twice inside one 8-slide carousel. Mix from these proven archetypes in `scripts/fable_v2_renderer.py`:

## 1. The 8-Slide Visual Rhythm Menu
1. **Slide 1 (Hook Cover):** Alternate between:
   - *Dark Full-Bleed Pine Cover* (`d5s1`, `d3s1`): Top fade gradient (`rgba(18,43,36,0.98)` -> `0%` at 50%), bold `EB Garamond` `72px–80px` hook, single `.marker` lime sweep, `Swipe →`, and 1 handwritten callout arrow pointing at the hero prop.
   - *Graph-Paper Notebook Cover* (`d1s1`, `d2s1`): `.graph-paper` top headline + `.marker` sweep + `Swipe →` + tilted framed cutout hero illustration card.
   - *Torn-Paper Split Night Cover* (`d4s1`): Full-bleed split art divided by a vertical jagged torn-paper SVG seam + two contrasting `DM Mono` status pills.
2. **Slide 2 (Setup):** *New Yorker Framed Panel* on `.graph-paper`: Top `.marker` sans bar (`44px–46px` Inter Display) + 2 short `EB Garamond` `35px` story paragraphs + sharp `2.5px solid #122B24` white frame wrapping the `3:2` art + centered italic quote caption below.
3. **Slide 3 (Turn / Escalation):** *Dark Deep Pine Editorial Zine* (`1000114048` style): Handwritten `#C8E64C` kicker + bold serif headline with **hand-drawn lime SVG oval** around the punchline word + handwritten margin arrow/chips over full-bleed art.
4. **Slide 4 (Twist / Climax):** Pick one distinct from Slide 3:
   - *Dramatic Full-Bleed Close-Up + Acid-Lime Punchline Pill* (`d5s4`).
   - *Jagged Torn-Paper Vertical Contrast Split* (`d1s4`).
   - *Wide-Shot Atmospheric Scene with Overhead Margin Callout* (`d3s4`, `d4s4`).
5. **Slide 5 (Engine / Discovery):** Light `#F7F8F5` *Storybook Poster* or *Annotated Aerial Map* (`d3s5`, `d5s5`) or *Architectural Split Diagram* (`d4s5`) with tactile callout chips or handwritten note.
6. **Slide 6 (Real World — Pure HTML/CSS/SVG Collage):** Never reuse the same widget on consecutive days! Rotate among:
   - Floating cutout shopping price tag (`₹4,000 -> ₹1,999`, `d2s6`)
   - Tilted smartphone QR scan + 3-card monetization funnel (`d3s6`)
   - Tilted browser window with 12 crowded tabs + draining battery bar (`d4s6`)
   - Jagged torn-paper side-by-side architecture card (`Archive` vs `Live Workflow`, `d5s6`)
   - Giant receipt / invoice / shadow comparison card (ideal for Day 6 printer vs ink!)
   - Before/after network highway diagram (ideal for Day 7 Braess's Paradox!)
7. **Slide 7 (Closer):** Minimalist Deep Pine or serene Off-White closing poster with hand-circled technical term or crisp final mental model.
8. **Slide 8 (Mandatory CTA):** Always use `build_slide8_cta(...)` from `scripts/fable_v2_renderer.py`.

## 2. Hard-Won CSS & Typography Gotchas (Never Repeat These!)
1. **Hand-drawn SVG oval clipping right letters:** Always give circled word spans `padding: 0 24px 0 18px;` and set the SVG to `left: -16px; top: -10px; width: calc(100% + 36px); height: calc(100% + 24px);` with the SVG curve extending to ~98% of the `viewBox` width.
2. **`DkgHandwriting` descenders colliding with serif headlines:** Letters `f`, `g`, `p`, `q`, `y` have deep descenders. Always give handwritten kickers at least `margin-bottom: 18px` to `22px` above serif headings.
3. **Slide 8 handwritten kicker wrapping to 2 lines:** Keep `cta_kicker` strictly **<= 48 characters** so it stays on ONE crisp line above `Keep this ...`.
4. **`EB Garamond` missing `₹` glyph height mismatch:** Always wrap Indian rupee prices in `.price-sans` (`font-family: 'Inter Display', 'Inter', sans-serif; font-weight: 900;`).
5. **Unbroken `.marker` lime highlighter pills:** Never let a 2-word `.marker` span break awkwardly with 1 orphan word on line 2; insert `<br>` right before `<span class="marker">...</span>`.
6. **Torn-paper SVG causing `scrollH > 1350` overflow:** Never combine `top: Xpx; bottom: 0;` with a taller SVG `viewBox`. Always compute exact `height: calc(1350 - X)px` matching the container height so `scrollH === 1350`.
7. **Footer readability over bright/dark art:**
   - On light illustrated slides with mossy/textured bottoms, wrap `@chalshubham` and `05 / 08` in translucent cream chips (`background: rgba(247,248,245,0.92); padding: 4px 12px; border-radius: 6px;`).
   - On dark illustrated slides with bright lines near the bottom, deepen the bottom gradient stop to `rgba(18,43,36,0.68)` at `100%`.
8. **Zero Em-Dashes Enforced Automatically:** Always call `render_slides_to_dir(..., forbid_em_dash=True)`.
