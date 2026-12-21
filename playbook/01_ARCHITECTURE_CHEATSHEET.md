# 01 — Complete Technical Architecture Cheat Sheet

This document explains every layer of the Instagram carousel automation pipeline so you can rebuild it from scratch in Python, audit every safety guardrail, or deploy it across multiple client accounts.

---

## 1. End-to-End Architecture & Data Flow

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│                     WEEKLY BATCH PHASE (e.g., Sundays)                       │
│                                                                              │
│  [1. Roadmap / Topic Ideation + Fact Check]                                  │
│                 │                                                            │
│                 ▼                                                            │
│  [2. Carousel Spec JSON (7 slides, layouts, alt_text, caption, 3-5 tags)]    │
│                 │  (+ optional studio visual metaphor PNG/JPG)               │
│                 ▼                                                            │
│  [3. queue_manager.py add-draft] ──► 5-Layer Duplicate Check vs queue & log  │
│                 │                    + Option A copy/layout/hashtag checks    │
│                 ▼                                                            │
│  [4. renderer.py (Headless Chromium + Pillow)]                               │
│        • HTML/CSS template + Style Pack CSS vars                             │
│        • JS DOM bounding-box check (overflow == 0, x >= 70px, y >= 90px)     │
│        • PNG capture -> Baseline RGB 1080x1350 JPEG (quality=94, < 8MB)      │
│                 │                                                            │
│                 ▼                                                            │
│  [5. assets/<carousel_id>/slide_01..07.jpg  +  queue.json (status="draft")]  │
│                 │                                                            │
│                 ▼                                                            │
│  [6. Human Review Gate]  ──► Client approves / tweaks / swaps / drops        │
│                 │                                                            │
│                 ▼                                                            │
│  [7. queue_manager.py approve --batch YYYY-wWW]  ──► git push origin main    │
└─────────────────┼────────────────────────────────────────────────────────────┘
                  │  Public HTTPS URLs live at:
                  │  https://raw.githubusercontent.com/<owner>/<repo>/main/assets/...
                  ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                  DAILY AUTO-PUBLISH PHASE (6:00 PM Local)                    │
│                                                                              │
│  [8. Scheduler: GitHub Actions / Antigravity Trigger / VPS Cron]             │
│                 │                                                            │
│                 ▼                                                            │
│  [9. publisher.py run --git-sync]                                            │
│        ① Filter queue.json STRICTLY for status == "approved" (NEVER draft!)  │
│        ② 18h Spacing Guard against published_log.json                        │
│        ③ Anti-repeat check (topic_slug, hook, caption, slide URL hash)       │
│        ④ Pre-flight media URL check (HEAD/GET -> gh api fallback if DNS blk) │
│        ⑤ Meta API: GET /{ig_user_id}/content_publishing_limit (live quota)   │
│        ⑥ Meta API: POST /{ig_user_id}/media (child x N, right at pub time)   │
│            • Includes image_url + is_carousel_item=true + alt_text           │
│            • Polls status_code until FINISHED                                │
│            • Retries transient fetch subcodes (2207052, 2207003, 5xx, 1/2)   │
│        ⑦ Meta API: POST /{ig_user_id}/media (parent CAROUSEL + caption)      │
│        ⑧ Persist container_id & status="publishing" atomically to queue.json │
│        ⑨ Meta API: POST /{ig_user_id}/media_publish                          │
│            • On uncertain error (1/2, 5xx, 24/2207006): reconcile against    │
│              GET /{ig_user_id}/media BEFORE retrying -> zero double-posts!   │
│        ⑩ Atomic update: queue.json -> "published" + append published_log.json│
│        ⑪ git commit & push updated state                                     │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Repository File Map

```text
<client-ig-carousels>/
├── AGENTS.md                        # AI agent operating rules, voice, roadmap protocol
├── .agents/rules/carousel-design.md # Canonical design tokens, typography, safe-zone math
├── config.json                      # Account ID, API host/version, GitHub repo, guards
├── queue.json                       # Ordered publishing queue (draft/approved/published)
├── published_log.json               # Append-only history for anti-repeat & spacing guards
├── references/                      # Client visual inspiration screenshots (design source)
├── assets/
│   └── <carousel_id>/
│       ├── slide_01.jpg ... slide_07.jpg  # 1080x1350 baseline RGB JPEGs
│       └── metaphor.jpg                   # Optional bespoke studio visual
├── scripts/
│   ├── renderer.py                  # HTML/CSS -> Playwright -> Pillow JPEG renderer
│   ├── queue_manager.py             # Validation, anti-repeat, approvals, mid-week swaps
│   └── publisher.py                 # Reach-safe Meta Graph API v27.0 publisher
├── tests/
│   └── test_pipeline.py             # End-to-end mock Meta server integration tests
└── .github/workflows/
    └── daily-publish.yml            # (Optional) Standalone zero-cost GitHub Actions cron
```

---

## 3. Component Deep Dive

### A. `scripts/renderer.py` — Programmatic Editorial Design Engine

Instead of Canva exports or brittle PIL text-drawing coordinates, every slide is rendered as clean **HTML5 + modern CSS** inside headless Chromium (`Playwright`) at an exact `1080×1350` viewport (`device_scale_factor=1`), captured losslessly as PNG, and converted via Pillow to a Meta-compliant **baseline RGB JPEG**.

**Why HTML/CSS + Playwright beats PIL/ImageMagick/Canva:**
- Real typographic kerning (`letter-spacing: -0.04em`), balanced headlines (`text-wrap: balance`), `backdrop-filter: blur(14px)` frosted glass pills, inline multi-font emphasis (`*accent*`, `**bold**`, `_serif italic_`), and crisp SVG brand marks.
- Deterministic, version-controlled, 100% programmable by an AI or script—0.6 seconds per slide.
- Built-in **automated layout QA**: before saving any JPEG, `renderer.py` runs `page.evaluate(...)` inside Chromium to inspect `getBoundingClientRect()` on every visible headline, paragraph, card, image, and lockup element:
  - Fails fast if `scrollHeight > 1350` or `stage.scrollHeight > stage.clientHeight + 2` (zero clipped text).
  - Fails fast if `minLeft < 70`, `maxRight > 1010`, `minTop < 90`, or `maxBottom > 1260` (2026 Instagram 3:4 profile-grid safe zone).

**System Fonts Installed (Linux / Ubuntu 24.04):**
```bash
sudo apt-get update && sudo apt-get install -y \
  fonts-inter fonts-ibm-plex fonts-ebgaramond fonts-dm-mono
```
- **Display Headings:** `Inter Display` (800/900, `-0.04em` tracking)
- **Body Copy:** `Inter` (400/500, `28–31px`, `line-height: 1.44`)
- **Editorial Italic Accent (`_text_`):** `IBM Plex Serif` italic
- **Metadata / Counters / Pills:** `DM Mono` uppercase (`0.12–0.14em` tracking)

**The 8 Modular Slide Layouts (`VALID_LAYOUTS`):**

| Layout Name | Role | Required / Key Fields | Visual Rhythm |
| :--- | :--- | :--- | :--- |
| `cover_hook` | Slide 1 (Hook) | `headline` (5–10 words), `subtitle`, optional `badge` & `image_path` | Dark canvas + accent glow + `SWIPE →` pill |
| `stat_row` | Data proof | `headline`, `rows: [{value, label, detail}]`, optional `note` | Light canvas, bold left numerals + hairlines |
| `step_pill` | Core mechanic | `badge` (`STEP 01`), `headline`, `body`, optional `callout` | Dark canvas, frosted pill + left-bar callout strip |
| `visual_metaphor` | Pattern break | `image_path` (no text inside image!), `ribbon`, `headline`, `body` | Framed 3:2 visual + full-width accent ticker strip |
| `contrast_split` | Myth vs Reality | `headline`, `left_label`/`left_text`, `right_label`/`right_text`, `note` | Muted card stacked over sharp inverted accent card |
| `lime_card` | Checklist / Signals | `badge`, `headline`, `points: [{title, detail}]`, optional `body` | Full high-contrast accent rounded feature card |
| `pill_stack` | Rapid takeaways | `headline`, `body`, `pills: ["...", "..."]` | Numbered solid accent pill bars |
| `cta_close` | Final Slide | `eyebrow`, `headline`, `body`, `cta_button`, `cta_sub` | Dark canvas + large quote mark + pill CTA |

**Built-in Weekly Style Packs (`STYLE_PACKS`):**
Switch a client's or week's entire visual vibe with a single `"style_pack"` field in the carousel spec—all layouts, contrast rules, and safe zones adapt automatically via CSS variables:
- `volt_lime`: Obsidian `#0A0B0A` · Chalk `#F2F2EE` · Volt Lime `#CCFF00` (dark ink `#0A0B0A` on accent)
- `solar_ember`: Deep Carbon `#09090B` · Alabaster `#F6F4F0` · Solar Ember `#FF451A` (white ink `#FFFFFF` on accent)
- `editorial_vermilion`: Warm Ink `#0F0E0D` · Magazine Cream `#F3EFE6` · Vermilion `#D9381E` (white ink `#FFFFFF` on accent)

**Hard-Won Renderer Tricks (Save Hours of Debugging):**
1. **Never use `border-left: 6px solid var(--accent)` on a rounded card (`border-radius: 16px`)** — Chromium tapers the border join around the corner curves. Instead use `position: relative; overflow: hidden;` with a `::before { position: absolute; left: 0; top: 0; bottom: 0; width: 6px; }` bar.
2. **Baseline JPEG Only (`progressive=False`)** — Meta's media ingestion occasionally rejects progressive JPEGs or RGBA PNGs renamed `.jpg`. Always convert to `RGB` and save with `format="JPEG", quality=94, subsampling=0, optimize=True, progressive=False` and assert size `< 8 MB`.
3. **Smart Quotes in Python `re.sub`** — Use `"\\1\u201c"` (regular string), never raw `r"\1\u201c"` (Python 3.12 raises `re.error: bad escape \u`).
4. **WCAG Contrast on Light Slides** — Never render neon accent text directly on `#F2F2EE`. Render `*phrase*` as bright accent text on dark slides, and as a solid accent highlighter pill (`background: var(--lime); color: var(--accent-ink);`) on light slides.

---

### B. `scripts/queue_manager.py` — Queue, Approvals & Anti-Repeat Engine

Manages `queue.json` and `published_log.json` with **atomic JSON writes** (`write to .tmp` → `os.replace`) so crashes never corrupt state.

**Carousel Lifecycle State Machine:**
```text
  [planned stub: draft, slides=[]]
         │  add-draft <spec.json> --replace
         ▼
  [rendered draft: status="draft", slides=[7 JPEGs]]
         │  human reviews previews -> approve --batch <id>
         │  (approve REFUSES stubs with < 2 slides!)
         ▼
  [status="approved"]  ◄──►  promote / swap / drop (mid-week changes)
         │  publisher.py run (at 6:00 PM)
         ▼
  [status="publishing" + container_id persisted]
         ├──► media_publish OK (or reconciled live) ──► [status="published" + logged]
         ├──► definite pre-publish / auth error     ──► reverted to "approved"
         └──► uncertain publish & not found live    ──► [status="needs_manual_check"]
```

**5-Layer Anti-Repeat Guard (`check_duplicates`):**
Runs against both `published_log.json` and active items in `queue.json`:
1. Exact `topic_slug` match
2. Exact SHA-256 `hook_hash` (normalized lowercase, markup stripped)
3. Exact SHA-256 `caption_hash` (combined caption + hashtags)
4. Meaningful-token Jaccard topic similarity `≥ 65%`
5. Meaningful-token Jaccard hook similarity `≥ 70%`
*(Plus `publisher.py` checks `media_hash = sha256("|".join(slide_urls))` before publishing.)*

**Content Quality Validators (`validate_carousel_spec`):**
- Slide count strictly `2–20`
- Every slide must declare a valid layout and non-empty `alt_text`
- Slide 1 headline strictly `5–10` words
- Body slides strictly `≤ 40` words each
- No two consecutive body slides may repeat the same `layout`
- Combined caption `≤ 2,200` characters with `3–5` hashtags

---

### C. `scripts/publisher.py` — Reach-Safe Meta Graph API v27.0 Publisher

**Exact Meta Graph API Sequence (Executed Right at Publish Time):**

Every request uses **Bearer header authentication only** (`Authorization: Bearer $INSTAGRAM_ACCESS_TOKEN`). Never place the token in query strings or log output.

| Step | Endpoint | Payload / Params | Purpose & Safety Logic |
| :--- | :--- | :--- | :--- |
| **1. Verify Quota** | `GET /{ig_user_id}/content_publishing_limit` | `?fields=config,quota_usage` | Reads live 24h cap (`quota_total`, typically 50 or 100). Skips cleanly if `quota_remaining <= 0`. |
| **2. Create Child × N** | `POST /{ig_user_id}/media` | `{"is_carousel_item": true, "image_url": "https://raw.githubusercontent.com/...", "alt_text": "..."}` | Created right at publish time (containers expire in 24h). Polls `GET /{cid}?fields=status_code,status` until `FINISHED`. Retries transient fetch failures up to 3× (`[5, 15, 30]s`). |
| **3. Create Parent** | `POST /{ig_user_id}/media` | `{"media_type": "CAROUSEL", "children": [cid1, ...], "caption": "..."}` | Polls until `FINISHED`. Persists `container_id` and `status="publishing"` to `queue.json` **before** calling publish. |
| **4. Publish** | `POST /{ig_user_id}/media_publish` | `{"creation_id": parent_cid}` | Publishes carousel live. Fetches `permalink` via `GET /{media_id}?fields=id,permalink,timestamp,caption`. |

**Battle-Tested Meta API Error & Recovery Table:**

| Condition / Code | Meaning | How `publisher.py` Handles It |
| :--- | :--- | :--- |
| `code == 190` or HTTP `401` | Access token expired or revoked | Stops immediately (no retry loop), reverts status to `approved`, exits with code `2` (`auth_error: true`). |
| Subcodes `2207003`, `2207052`, `2207032`, `2207053`, `2207008`, HTTP `429`/`5xx`, `code 1/2` during container creation | Meta CDN temporarily failed to fetch the image URL | Automatically retries creating + polling that container with backoff (`5s`, `15s`, `30s`). |
| `code 1/2`, HTTP `5xx`, timeout, or `code 24 / subcode 2207006` during `media_publish` | **Uncertain publish** — Meta sometimes publishes the post live even while returning an error and leaving container status as `FINISHED`! | Calls `reconcile_uncertain_publish()`: checks container status, then inspects `GET /{ig_user_id}/media?fields=id,caption,timestamp,permalink&limit=5` within a 5-minute window matching normalized caption. If live, marks `published`; if not confirmed, sets `status="needs_manual_check"` and halts to **guarantee zero double-posting**. |
| `(#100) Tried accessing nonexisting field (account_type)` | `account_type` exists on `graph.instagram.com`, **not** `graph.facebook.com` IG User nodes | `verify` queries `fields=id,username` only so it works identically on both hosts. |
| Local VM DNS block on `raw.githubusercontent.com` (`Errno -3`) | Sandboxed/unattended runners sometimes allow `api.github.com` and `graph.facebook.com` but block `raw.githubusercontent.com` | `check_slide_url()` automatically falls back to `check_raw_github_via_gh_api()` (`gh api repos/{owner}/{repo}/contents/{path}?ref={branch}`) to verify the JPEG exists and is non-empty on GitHub before Meta fetches it publicly. |

---

## 4. Three Production Deployment Modes (Choose Per Client)

| Mode | Best For | Infra Cost | How Scheduling Works |
| :--- | :--- | :--- | :--- |
| **1. GitHub Actions (Recommended for Standalone Clients)** | Clients who want to own the pipeline in their own GitHub account with zero servers. | **\$0 / month** (free on public repos) | Drop [`starter_template/github_actions_daily_publish.yml.template`](./starter_template/github_actions_daily_publish.yml.template) into `.github/workflows/daily-publish.yml`, add `INSTAGRAM_ACCESS_TOKEN` in Repo Settings → Secrets → Actions. Runs daily at `12:30 UTC` (6:00 PM IST), publishes 1 approved carousel, and commits updated `queue.json` & `published_log.json` back automatically. |
| **2. Antigravity Remote Scheduled Triggers (AI Retainer Mode)** | High-ticket retainer clients where you want AI to both generate Sunday weekly batches AND supervise daily publishing with smart alerts. | Included in Antigravity | Configure two triggers (`cron "0 11 * * 0"` Sunday batch generation + `cron "0 18 * * *"` daily publish) in a dedicated project per client, with `INSTAGRAM_ACCESS_TOKEN` stored securely as an `http_secret`. |
| **3. Single Agency Linux VPS + Cron / `systemd`** | Managing 10–30 clients centrally on one Ubuntu server. | **\$5–\$10 / month** total | Clone each client's repo under `/srv/clients/<client>/`, store each token in `/etc/ig-agency/<client>.env` (`chmod 600`), and schedule staggered `cron` jobs (e.g., 18:00, 18:05, 18:10) with Telegram/Slack webhook notifications on exit code ≠ 0 or `skipped_no_approved`. |

---

## 5. Verification Checklist Before Going Live on Any Client

1. `python3 -m unittest discover -s tests -v` → passes 100% (tests 1080×1350 baseline JPEG format, duplicate blocking, draft-never-published guard, promote-to-front, `2207052` retry, 18h spacing guard, uncertain `media_publish` reconciliation, and `401` auth handling).
2. `python3 scripts/publisher.py verify` → returns `"ok": true`, correct `@handle`, and live `quota_remaining > 0`.
3. `python3 scripts/publisher.py run --dry-run` → returns `"action": "dry_run_ready"` and confirms every slide URL is reachable as `image/jpeg`.
4. Visually inspect all slides of Carousel #1 **and** simulate a 3:4 profile grid crop before enabling the daily cron.
