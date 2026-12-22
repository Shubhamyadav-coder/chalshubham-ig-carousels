---
name: chalshubham-ig-ops
description: >-
  Operate, verify, approve, reorder, ingest, and publish @chalshubham Instagram
  carousels via Meta Graph API v27.0 and queue.json. Use when the user asks to
  check queue status, verify Meta token or quota, publish today's 6 PM IST post,
  approve a weekly batch, promote or swap a timely post, or finalize V2 carousels
  into queue.json.
---

# `@chalshubham` Instagram Operations Runbook

Operate the reach-safe **Weekly Batch -> Human Approval -> Daily 6:00 PM IST Publish** pipeline for `@chalshubham` (`ig_user_id: 17841438932461985`).

## Bundled Reference
- Live triggers, roadmap weeks & V2 queue finalization procedure: [references/roadmap_and_triggers.md](references/roadmap_and_triggers.md)

## Step 0: Repo & Auth Bootstrap (Works in Any New Chat)
```bash
REPO=/home/antigravity/chalshubham-ig-carousels
gh auth status
test -d "$REPO" || gh repo clone Shubhamyadav-coder/chalshubham-ig-carousels "$REPO"
cd "$REPO" && git status --short
```
- Never discard uncommitted local edits. If the working tree is clean and behind remote, run `git pull --ff-only`.

## Common Operational Commands (Run from `/home/antigravity/chalshubham-ig-carousels`)

| Task | Command |
| :--- | :--- |
| Check queue status (`approved`, `draft`, `published`, alerts) | `python3 scripts/queue_manager.py status` |
| Verify Meta token & live 24h publishing quota | `python3 scripts/publisher.py verify` |
| Dry-run next publish without posting | `python3 scripts/publisher.py run --dry-run` |
| Execute daily publish (strictly 1 `approved` post + git sync) | `python3 scripts/publisher.py run --git-sync` |
| Approve specific carousel IDs (only after user sign-off!) | `python3 scripts/queue_manager.py approve <id1> <id2> ...` |
| Promote a timely carousel to the front of the queue | `python3 scripts/queue_manager.py promote <id>` |
| Swap two queued carousels | `python3 scripts/queue_manager.py swap <id_a> <id_b>` |
| Ingest or replace a rendered draft spec | `python3 scripts/queue_manager.py add-draft <spec.json> --replace` |
| Run mock-Meta pipeline safety tests | `python3 -m unittest discover -s tests -v` |

## Non-Negotiable Safety Guardrails
1. **Never bypass guards:** Never pass `--ignore-spacing`, never auto-approve or publish a `draft`, never bypass duplicate checks, and never print `INSTAGRAM_ACCESS_TOKEN`.
2. **Strictly 1 carousel per daily run** at **6:00 PM IST (`Asia/Kolkata`)** with an 18-hour minimum spacing check against `published_log.json`.
3. **Never modify `2026-w52`:** Approved `2026-w52` slides are locked and actively publishing.

## Outcome & Error Recovery Matrix

| Outcome / Exit Code | Exact Action |
| :--- | :--- |
| `action == "published"` (exit `0`) | Report carousel ID, topic, slide count, IG media ID, live permalink, retries, git sync status, and remaining `approved` count. Warn if `0` or `1` approved remain. |
| `action == "skipped_no_approved"` | Alert user immediately that nothing published at 6 PM IST because no `approved` carousels remain (drafts are never auto-published) and list pending drafts. |
| `auth_error: true` (exit `2`, HTTP 401 / code `190`) | **Do NOT retry.** Alert user that `INSTAGRAM_ACCESS_TOKEN` expired/revoked and emit `<credential-card kind="http_secret" label="Instagram Graph API Access Token" allowed-hosts="graph.facebook.com,graph.instagram.com" env-var="INSTAGRAM_ACCESS_TOKEN" reason="Refresh expired Meta Instagram Graph API access token for @chalshubham scheduled publishing."></credential-card>` on its own line. |
| `needs_manual_check` | Stop immediately. Do NOT recreate containers or force-republish. Report container ID and instruct manual Instagram check before resolving status. |
| Background cron `git push` returned HTTP 403 | Local commit succeeded (`queue.json` & `published_log.json` safe locally). On the next interactive chat turn, run `gh auth status && git push origin main` to sync cleanly. |
