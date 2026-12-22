# `@chalshubham` Carousel Automation — Agent Rules & Brand System

> **Canonical design rules live in [`.agents/rules/carousel-design.md`](.agents/rules/carousel-design.md).** Every carousel generated, rendered, queued, or published in this repository MUST follow both this file and `.agents/rules/carousel-design.md`.

## 1. Account & Niche
- **Handle:** `@chalshubham` (Instagram Professional Account ID `17841438932461985`)
- **Pillars:** Business mechanics, behavioral economics, psychology, tech/AI, startup incentives, and how the world actually works.
- **Voice:** Use natural, sharp Hinglish or crisp editorial English: sharp curiosity/contrarian hooks, relatable Indian examples (DMart, UPI/PhonePe/GPay, Blinkit/Zepto, Zomato/Swiggy, PVR INOX, CRED, Jio) alongside global benchmarks, verified real-world numbers/facts (always fact-check via web search before drafting), high save/share utility, zero fluff, zero generic "AI-polished" filler or emoji clutter, and **NEVER use em-dashes (`—` / `&mdash;`)** anywhere in slides or captions (use periods, commas, colons, or crisp line breaks instead).

## 2. Hard Publishing Safety Rules (Non-Negotiable)
1. **Official Meta Instagram Graph API only** (`graph.facebook.com/v27.0` with `Authorization: Bearer $INSTAGRAM_ACCESS_TOKEN`). Never use browser automation, scraping, or automated likes/comments/follows/DMs.
2. **Strictly 1 carousel per daily run** at **6:00 PM IST (`Asia/Kolkata`)** with an 18-hour minimum spacing guard against `published_log.json`.
3. **Zero unapproved publishing:** `scripts/publisher.py` ONLY publishes items with `"status": "approved"` in `queue.json`. If no `approved` carousel exists at 6:00 PM IST, skip publishing and notify the user—**never** publish a `draft`.
4. **Create containers right at publish time:** Never pre-create Meta media containers days ahead (they expire in 24h). Retry transient Meta image-fetch errors (`2207003`, `2207052`, `2207032`, `2207053`, 5xx, code `1`/`2`) with backoff.
5. **Never double-publish:** Reconcile uncertain `media_publish` errors against `GET /{ig_user_id}/media` before ever retrying, and log every published carousel to `published_log.json` so topics, hooks, captions, and slide URLs never repeat.
6. **Mid-week flexibility:** Support swapping or inserting a timely post to the front of `queue.json` via `scripts/queue_manager.py promote <id>` or `add-draft --front --approve`.

## 3. Visual Foundation (Option A — Single Signature Style)
All carousels synthesize the visual language extracted from `references/` (ignoring screenshot UI chrome, status bars, and watermarks) into **one fixed brand design system**:
- **Dark Canvas (`Obsidian`):** `#0A0B0A` (elevated surface `#141613`, hairline `#232621`)
- **Light Canvas (`Chalk Paper`):** `#F2F2EE` (elevated surface `#E6E7E0`, hairline `#D1D3CB`)
- **Signature Accent (`Volt Lime`):** `#CCFF00` (glow `rgba(204, 255, 0, 0.14)`)
- **Ink:** `#F5F5F0` / `#B4B7AF` on dark; `#0A0B0A` / `#383B35` on light. On light canvases, use `#CCFF00` as a high-contrast highlighter block with `#0A0B0A` ink—never low-contrast lime text on light backgrounds.
- **Typography:** Tight geometric sans-serif headings (`Inter Display` 800/900, `-0.04em` tracking), clean body (`Inter` 400/500), crisp editorial italic contrast (`IBM Plex Serif` italic), and technical metadata/counters (`DM Mono`).
- **Consistent Lockup:** Minimal geometric mark + pillar kicker top-left; `@chalshubham` bottom-left and `01 / 07` counter bottom-right; top-right stays clean for Instagram's native `1/N` badge.

## 4. Mandatory Format, Safe Zones & Copy Limits
- **Dimensions & Format:** Strictly **`1080×1350`** (4:5 portrait), standard baseline RGB **JPEG** (`progressive=False`, `< 8 MB`), hosted publicly on GitHub (`raw.githubusercontent.com/Shubhamyadav-coder/chalshubham-ig-carousels/main/assets/...`).
- **2026 Instagram 3:4 Profile-Grid Safe Zone:** Keep all cover headlines and key elements **at least `70px` from left/right edges** (renderer enforces `≥ 84px` / `92px` padding) and **at least `90px` from top/bottom edges** (renderer enforces `≥ 90px` / `96px` padding), protecting against Instagram's 3:4 profile grid trimming ~34px off each side of a 4:5 cover.
- **Slide Role & Layout Variety:**
  - **Slide 1 (`cover_hook`):** 5–10 word punchy headline with one `#CCFF00` accent-highlighted phrase + subtle visual anchor.
  - **Body Slides (Slides 2–6):** Mix modular layouts (`stat_row`, `step_pill`, `visual_metaphor`, `contrast_split`, `lime_card`, `pill_stack`)—never repeat the same box layout on consecutive slides. **Strictly ≤ 40 words of body copy per slide** (target 20–35 words).
  - **Final Slide (`cta_close`):** Crisp 1-sentence mental model + save/follow `@chalshubham` CTA pill.
- **Metadata:** Every slide requires descriptive `alt_text`. Every caption uses **3–5 relevant hashtags** (total caption ≤ 2,200 chars).

## 5. Weekly Batch Roadmap Protocol & Verification
1. **Use pre-planned roadmap weeks first:** Every Sunday (starting **Sunday, 2026-12-27** for `2026-w53` covering Dec 28–Jan 3, then `2027-w01`, `2027-w02`, `2027-w03`), inspect `queue.json` and `scripts/queue_manager.py status`. Unrendered roadmap stubs (`status == "draft"` with `slides == []`) are **not** finished drafts—fact-check all numbers/claims via web search, write natural sharp Hinglish or crisp editorial English (preferring relatable Indian examples), generate bespoke studio visuals matching that week's `style_pack`, and render all 7 via `scripts/queue_manager.py add-draft <spec.json> --replace` keeping `status: "draft"`.
2. **Weekly Visual Style Packs (`scripts/renderer.py` & Story-First V2):**
   - `2026-w52` (Dec 21–27): `volt_lime` (`#0A0B0A` Obsidian · `#F2F2EE` Chalk · `#CCFF00` Volt Lime) — **LOCKED / APPROVED, DO NOT MODIFY**.
   - `2026-w53` (Dec 28–Jan 3): **`pine_fable_zine_v2`** (Deep Pine `#122B24` · Off-White Graph Paper `#F7F8F5` · Acid-Lime `#C8E64C` · Muted Sage Gray `#8F9C94`; synthesized from `references/6bb3174f...`, `f028024f...`, `cde678cc...`, `1000113925.jpg`, and `1000114048.jpg`). Every carousel is **8 slides** (Slides 1–7 story-first fable + Slide 8 dedicated Like/Save/Share/Follow `@chalshubham` editorial CTA), with **zero repeated box layouts** and canonical scripts stored in `specs/2026-w53_fables.json`.
   - **One-by-One Quality Discipline:** Craft, illustrate, and visually QA one carousel at a time—never rush or force AI-slop batches when image generation is on cooldown.
   - Future weeks (`2027-w01+`): Carry forward the story-first 8-slide editorial fable format (no repetitive NPC box templates) while rotating fresh editorial palettes per user preference.
3. **After roadmap weeks are exhausted:** Once no unrendered planned week remains in `queue.json`, invent 7 fresh non-repeating story-first fables for the next ISO week (`YYYY-wWW`) and craft them as `draft`.
4. **Never auto-approve:** Present rendered carousels in chat so the user can review, tweak, approve, reorder, or drop them before Monday's 6:00 PM IST publish.
5. **Tests & QA:** Run `python3 -m unittest discover -s tests -v` after any renderer, queue, or publisher change, and visually inspect every rendered JPEG before presenting drafts.
