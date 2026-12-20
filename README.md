# `@chalshubham` — Editorial Instagram Carousel Pipeline

Weekly Batch → Daily 6:00 PM IST Auto-Publish automation powered by Meta's official Instagram Graph API, Option A unified signature slide design, and public GitHub raw asset hosting.

## Design System & Rules
- Brand & workflow rules: [`AGENTS.md`](AGENTS.md)
- Full visual design specification (palette, typography, 2026 safe margins, modular layouts): [`.agents/rules/carousel-design.md`](.agents/rules/carousel-design.md)
- Visual reference screenshots: [`references/`](references/)

## Workflow
1. **Weekly Batch (Sundays):** Generate 7 non-repeating Option A carousels (`1080×1350` 4:5 baseline JPEGs + captions + per-slide alt text + 3–5 hashtags) into `queue.json` with `status: "draft"`.
2. **Review & Approval:** Preview slides in chat, request edits or drops, then approve (`status: "approved"`).
3. **Mid-Week Timely Swaps:** Use `scripts/queue_manager.py promote <id>` (or `add-draft --front --approve`) to move a timely carousel to the front of `queue.json`.
4. **Daily Auto-Publish (6:00 PM IST / `Asia/Kolkata`):** `scripts/publisher.py run --git-sync` creates Meta Graph API containers at publish time (with retry on transient image-fetch errors), publishes **strictly 1** next `approved` carousel, logs to `published_log.json`, and syncs state to GitHub.
5. **Hard Safety Rule:** If no `approved` carousel remains at 6:00 PM IST, publishing is skipped and you are notified—`draft` carousels are never auto-published.

## Commands

```bash
# Render and add a draft carousel from a JSON spec
python3 scripts/queue_manager.py add-draft path/to/spec.json

# Inspect queue and history
python3 scripts/queue_manager.py status

# Approve specific IDs or an entire weekly batch
python3 scripts/queue_manager.py approve <carousel-id>
python3 scripts/queue_manager.py approve --batch 2026-w52

# Swap a timely post to the front of the queue
python3 scripts/queue_manager.py promote <carousel-id>

# Verify live Meta API connection & daily quota
python3 scripts/publisher.py verify

# Dry-run next approved carousel
python3 scripts/publisher.py run --dry-run

# Publish strictly 1 next approved carousel
python3 scripts/publisher.py run --git-sync
```
