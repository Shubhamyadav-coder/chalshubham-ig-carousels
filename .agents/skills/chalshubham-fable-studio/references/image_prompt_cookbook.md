# Image Prompt Cookbook (`@chalshubham` Monkey Fable Universe)

Use these exact visual anchors and prompt templates with `generate_image` so illustrations look like one cohesive editorial picture book across every chat.

## 1. Visual Anchors (`ImagePaths`)
Always pass at least one anchor from `/home/antigravity/chalshubham-ig-carousels/references/style_anchors/`:

| Scene Type | Anchor Path (`ImagePaths`) | Recommended `AspectRatio` |
| :--- | :--- | :--- |
| Dark Pine Hero Cover (Slide 1), Dramatic Close-Up (Slide 3/4), Poetic Closer (Slide 7) | `/home/antigravity/chalshubham-ig-carousels/references/style_anchors/dark_pine_monkey_anchor.jpg` | `3:4` |
| Off-White Framed *New Yorker* Cartoon (Slide 2) | `/home/antigravity/chalshubham-ig-carousels/references/style_anchors/light_parchment_monkey_anchor.jpg` | `3:2` |
| Bright Storybook Poster (Slide 5) | `/home/antigravity/chalshubham-ig-carousels/references/style_anchors/light_parchment_monkey_anchor.jpg` | `3:4` |
| Split-Frame Contrast Scene (Slide 4 / Twist) | `/home/antigravity/chalshubham-ig-carousels/references/style_anchors/editorial_split_anchor.jpg` | `3:4` |
| Overhead Glowing Contour / Canopy Map (Slide 3 / Slide 5) | `/home/antigravity/chalshubham-ig-carousels/references/style_anchors/aerial_map_anchor.jpg` | `3:4` |

**Character Continuity Rule:** Once Slide 1 (`s1`) is generated for a carousel, pass **both** the palette anchor AND the newly generated `s1` image in `ImagePaths` for later slides featuring that same character (max 3 images in `ImagePaths`).

## 2. Mandatory Composition & Negative Rules (Include in Every Prompt)
- **Top Safe Headroom:** For `3:4` full-bleed slides (Slides 1, 3, 4, 5, 7), always reserve the **top 38% to 42% of the canvas as clean uncluttered negative space** (solid Deep Pine `#122B24` shadow or clean Off-White `#F7F8F5` paper) so HTML serif headlines sit over crisp background with zero collision against characters.
- **Zero Embedded Text:** End every prompt with:
  `Strictly NO text, NO letters, NO numbers, NO signs with writing, NO speech bubbles, NO watermarks, NO logos, NO UI chrome anywhere in the image.`
- **Brush & Palette Lock:** Specify `hand-painted editorial picture-book gouache and clean ink linework matching the reference illustration style; strictly limited palette of Deep Pine (#122B24), Off-White (#F7F8F5), muted Sage Gray (#8F9C94), warm earthy chestnut fur tones, and a single luminous Acid-Lime (#C8E64C) focal glow.`

## 3. Copy-Paste Prompt Skeletons

### A. Full-Bleed Dark Pine Scene (Slide 1 / 3 / 4 / 7, `AspectRatio: "3:4"`)
> Hand-painted editorial storybook gouache and crisp ink illustration matching the reference style. Deep Pine (`#122B24`) dark atmospheric canvas with the top 42% left completely open, calm dark pine shadow for typography overlay. In the lower 58% of the frame, [DESCRIBE MONKEY POSE, EXPRESSION, AND PROPS]. A single glowing Acid-Lime (`#C8E64C`) highlight radiates from [FOCAL OBJECT]. Rich matte paper grain, understated clever mood, warm chestnut fur and muted sage-gray shadows. Strictly NO text, NO letters, NO numbers, NO watermarks, NO UI chrome anywhere in the image.

### B. Framed *New Yorker* Cartoon Panel (Slide 2, `AspectRatio: "3:2"`)
> Hand-painted editorial New Yorker magazine cartoon illustration in ink and soft watercolor gouache on clean warm Off-White (`#F7F8F5`) paper matching the reference style. Wide horizontal composition showing [DESCRIBE SETUP SCENE WITH EXPRESSIVE MONKEYS]. Warm earthy browns, muted sage-gray foliage, clean negative-space margin around the vignette, subtle single Acid-Lime (`#C8E64C`) accent detail if appropriate. Crisp expressive character faces, zero clutter. Strictly NO text, NO letters, NO numbers, NO speech bubbles, NO borders, NO watermarks anywhere in the image.

### C. Overhead Glowing Map / System View (Slide 3 or 5, `AspectRatio: "3:4"`)
> Editorial overhead topographic illustration in hand-drawn ink and gouache matching the reference map style. Deep Pine (`#122B24`) canvas with the top 40% fading smoothly into solid uncluttered Deep Pine sky/shadow for headline placement. Below, [DESCRIBE OVERHEAD NETWORK / TRAILS / BOTTLENECK / CANOPY] illuminated with delicate glowing Acid-Lime (`#C8E64C`) contour lines and paths. Clean visual hierarchy, crisp silhouette clarity. Strictly NO text, NO letters, NO numbers, NO labels, NO compass letters, NO watermarks anywhere in the image.

### D. Light Storybook Poster (Slide 5, `AspectRatio: "3:4"`)
> Hand-painted editorial storybook gouache and ink illustration on warm Off-White (`#F7F8F5`) paper matching the reference style. Keep the top 40% pure clean Off-White background for headline placement. In the lower 60%, a richly detailed vignette of [DESCRIBE ACTION SCENE] with a crisp glowing Acid-Lime (`#C8E64C`) visual trail or focal prop. Soft faded vignette edges blending into Off-White. Strictly NO text, NO letters, NO numbers, NO watermarks anywhere in the image.

## 4. Quota Pacing Rule
- Generate at most **6 images per carousel** (`s1`, `s2`, `s3`, `s4`, `s5`, `s7`), in 2 parallel batches of 3.
- Always build **Slide 6 (The Real World)** as crisp HTML/CSS/SVG tactile cutouts (price tags, phone screens, browser tabs, architecture diagrams) so rupee prices (`₹`) and crisp labels stay vector-sharp AND we conserve image generation quota.
