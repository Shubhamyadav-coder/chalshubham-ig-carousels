# `@chalshubham` Triggers, Roadmap & V2 Queue Finalization

## 1. Account, Repo & Active Remote Triggers
- **Instagram Handle:** `@chalshubham` (`ig_user_id: 17841438932461985`, Graph API `v27.0` on `graph.facebook.com`)
- **Public GitHub Asset Repo:** `https://github.com/Shubhamyadav-coder/chalshubham-ig-carousels` (`branch: main`)
- **Antigravity Project ID:** `dcdf9ab5-e56c-4c65-a65b-949670d4d3ca`
- **Daily 6:00 PM IST Publisher Trigger:** `d130f37f-34c7-538e-ab84-4d8c083af745` (`0 18 * * *` `Asia/Kolkata`)
- **Weekly Sunday 11:00 AM IST Batch Check Trigger:** `8e173873-871f-53b6-bda5-bd201d9dd6b4` (`0 11 * * 0` `Asia/Kolkata`)

## 2. Content Roadmap Structure (`queue.json`)
- **`2026-w52` (Dec 21 to Dec 27, 2026):** Locked & approved (`volt_lime` 7-slide decks). Publishing daily at 6:00 PM IST. Do not modify.
- **`2026-w53` (Dec 28, 2026 to Jan 3, 2027):** Version 2 story-first 8-slide monkey fables (`pine_fable_zine_v2`), canonical scripts in `specs/2026-w53_fables.json`, crafted one by one with user review before approval.
- **`2027-w01` to `2027-w03` (Jan 4 to Jan 24, 2027):** 21 pre-planned `draft` roadmap stubs (`slides: []`) ready to be crafted one week at a time in Version 2 story-first format.

## 3. Finalizing Crafted V2 Carousels Into `queue.json` (Once All 7 Days Are Approved)
Before flipping `2026-w53` from `draft` to `approved`:
1. **Em-Dash Cleanup Check (Day 1 & Day 2):** Before final export of `2026-w53`, strip any legacy em-dashes from `build_day1_w53_slides()` and `build_day2_w53_slides()` in `scripts/fable_v2_renderer.py`, enable `forbid_em_dash=True` on Days 1 and 2, and visually verify the re-rendered slides.
2. **Export All 8 Slides Into Public Repo Assets:** Render each approved day's 8 JPEGs (`slide_01.jpg` through `slide_08.jpg`) directly into `/home/antigravity/chalshubham-ig-carousels/assets/<carousel-id>/` (removing any stale legacy `metaphor.jpg` or old 7-slide outputs).
3. **Update `queue.json` Cleanly:** Update each `2026-w53` entry with:
   - Exact 8 `raw.githubusercontent.com/Shubhamyadav-coder/chalshubham-ig-carousels/main/assets/<carousel-id>/slide_0{1..8}.jpg` slide entries + descriptive `alt_text`
   - Final em-dash-free story caption + 3 to 5 hashtags (<= 2,200 chars) + recomputed SHA-256 hashes (`hook_hash`, `caption_hash`, `media_hash`)
   - `style_pack: "pine_fable_zine_v2"` and `slide_count: 8`
   - Keep `status: "draft"` until user explicitly approves, then run `python3 scripts/queue_manager.py approve <ids...>`.
4. **Verify & Push:** Run `python3 -m unittest discover -s tests -v`, commit cleanly, run `gh auth status && git push origin main`, and confirm `python3 scripts/publisher.py verify` + `python3 scripts/queue_manager.py status`.
