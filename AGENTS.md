---
description: Lean always-on guardrails and skill router for @chalshubham Instagram carousel automation.
---

# `@chalshubham` Carousel Automation (Workspace Rules)

Keep context light: follow the short laws below on every turn, and load the dedicated skill only when performing that workflow.

## Skill Router (Load On Demand)
- **Crafting V2 story fables, generating monkey illustrations, or rendering slides:** Use skill **`chalshubham-fable-studio`** (`.agents/skills/chalshubham-fable-studio/`).
- **Crafting graph-paper marker-highlight editorial explainers (`editorial_grid_v1`):** Use skill **`chalshubham-editorial-grid`** (`.agents/skills/chalshubham-editorial-grid/`) + `scripts/editorial_grid_renderer.py`.
- **Publishing, approving drafts, checking Meta quota, or managing `queue.json`:** Use skill **`chalshubham-ig-ops`** (`.agents/skills/chalshubham-ig-ops/`).
- **Cloning this architecture for another brand or client:** Use skill **`instagram-carousel-automation`**.

## Canonical Files
- Design & voice rules: [`.agents/rules/carousel-design.md`](.agents/rules/carousel-design.md)
- Publishing safety rules: [`.agents/rules/publishing-safety.md`](.agents/rules/publishing-safety.md)
- Visual anchors & layout index: [`references/README.md`](references/README.md)
- Copy-paste fresh-chat prompts: [`references/QUICK_START_PROMPTS.md`](references/QUICK_START_PROMPTS.md)

## Non-Negotiable Core Laws
1. **Account:** `@chalshubham` (`ig_user_id: 17841438932461985`), GitHub `Shubhamyadav-coder/chalshubham-ig-carousels`, daily slot **6:00 PM IST (`Asia/Kolkata`)**.
2. **Voice & Zero Em-Dash Rule:** Natural sharp Hinglish or crisp editorial English with relatable Indian examples (DMart, UPI, Blinkit/Zepto, Zomato/Swiggy, PVR INOX, CRED, Jio) and verified facts. **NEVER use em-dashes (`—` / `&mdash;`) or en-dashes (`–`)** anywhere in slides, stickers, CTAs, captions, or alt text.
3. **Version 2 Story-First Standard (`pine_fable_zine_v2`):** Every new carousel is **8 slides** (Slides 1 to 5 visual fable, Slide 6 real-world mechanism, Slide 7 concept reveal closer, Slide 8 Like/Save/Share/Follow `@chalshubham` CTA) rendered as `1080×1350` baseline RGB JPEGs via `scripts/fable_v2_renderer.py` with `forbid_em_dash=True`. Never repeat NPC boxed templates across slides.
4. **One-by-One Craft Discipline:** Craft, illustrate, and visually inspect **one carousel at a time**. Never rush batch output or substitute low-craft slop if image generation is rate-limited.
5. **Hard Publishing Safety:** Official Meta Graph API `v27.0` only (`Authorization: Bearer $INSTAGRAM_ACCESS_TOKEN`). Strictly 1 `approved` carousel per day, 18h spacing guard, zero auto-publishing of `draft` items, never print secrets, and never modify already-approved `2026-w52` slides.
6. **Mandatory Verification:** Always inspect every rendered JPEG visually via `view_file` before presenting previews, and run `python3 -m unittest discover -s tests -v` after code edits.
