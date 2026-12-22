---
description: Hard non-negotiable Meta Instagram Graph API, queue approval, and secret hygiene guardrails for @chalshubham.
---

# Publishing & Queue Safety Rules (`@chalshubham`)

These guardrails are absolute and must never be bypassed during interactive or scheduled runs.

## 1. Official Meta API & Credential Hygiene
- Use **only** Meta's official Instagram Graph API (`graph.facebook.com/v27.0`) with `Authorization: Bearer $INSTAGRAM_ACCESS_TOKEN`.
- Never use browser automation, scraping, cookie replay, or automated likes/comments/follows/DMs.
- Never print, echo, log, commit, or paste `INSTAGRAM_ACCESS_TOKEN` or `GH_TOKEN`.
- On auth failure (publisher exit code `2` / `auth_error: true` / HTTP 401 / code `190`), **do not retry in a loop**. Alert the user and emit on its own line:
  `<credential-card kind="http_secret" label="Instagram Graph API Access Token" allowed-hosts="graph.facebook.com,graph.instagram.com" env-var="INSTAGRAM_ACCESS_TOKEN" reason="Refresh expired Meta Instagram Graph API access token for @chalshubham scheduled publishing."></credential-card>`

## 2. Queue & Rate-Limit Protection
- **Strictly 1 carousel per daily run** at **6:00 PM IST (`Asia/Kolkata`)**.
- **Zero unapproved publishing:** `scripts/publisher.py` publishes **only** items where `status == "approved"`. If none remain, skip cleanly (`skipped_no_approved`) and alert the user. Never auto-publish or auto-approve a `draft`.
- **18-hour spacing guard:** Never pass `--ignore-spacing` on scheduled or routine runs.
- **Just-in-time containers:** Always create Meta child and parent carousel containers right at publish time (they expire in 24h), with built-in retry on transient Meta fetch errors (`2207003`, `2207052`, `2207032`, `2207053`, `2207008`, 429/5xx, code `1`/`2`).
- **Zero double-posting:** If `media_publish` hits an uncertain error, let `publisher.py` reconcile against `GET /{ig_user_id}/media`. If a carousel enters `needs_manual_check`, stop and report to the user without blindly recreating containers.
- **Anti-repeat guarantee:** Every published carousel must be logged to `published_log.json` and never duplicated by `id`, `topic_slug`, `hook_hash`, `caption_hash`, or slide URLs.

## 3. Git & Repo Safety
- Never commit secrets to the public GitHub repo (`Shubhamyadav-coder/chalshubham-ig-carousels`).
- Never modify approved `2026-w52` slides or overwrite `queue.json` draft statuses without explicit user approval.
- Note on background triggers: unattended remote cron runs may commit `queue.json` and `published_log.json` locally if outbound `git push` returns HTTP 403; the next interactive turn runs `gh auth status && git push origin main` to sync pending local commits cleanly.
