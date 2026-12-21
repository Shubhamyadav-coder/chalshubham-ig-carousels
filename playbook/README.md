# Instagram Carousel Automation — Agency Playbook & Technical Blueprint

Welcome to the complete **build-it-from-scratch & sell-it-to-clients** guide for the reach-safe Instagram carousel automation system originally built for `@chalshubham`.

Everything in this folder is sanitized (zero API tokens or credentials) and structured so you—or any engineer/freelancer reading it—can clone, rebrand, deploy, and monetize this exact pipeline for paying clients in under an hour.

---

## What's Inside `playbook/`

| File | Purpose | Best Used For |
| :--- | :--- | :--- |
| **[`Instagram_Automation_Blueprint.pdf`](./Instagram_Automation_Blueprint.pdf)** | **7-page magazine-grade Cheat-Code PDF** with SVG architecture & 2026 safe-zone diagrams, Meta Graph API v27.0 payloads, error-handling tables, deployment modes, and pricing tiers. | Reading end-to-end, printing/saving on tablet, or handing to a developer/VA to replicate the architecture. |
| **[`01_ARCHITECTURE_CHEATSHEET.md`](./01_ARCHITECTURE_CHEATSHEET.md)** | Deep technical blueprint: file-by-file breakdown, HTML/CSS→JPEG renderer internals, 8 modular layouts, queue state machine, Meta Graph API v27.0 protocol, and 3 hosting/deployment options. | Building or modifying the codebase, debugging Meta API errors, or deploying via GitHub Actions / VPS. |
| **[`02_CLIENT_ONBOARDING_AND_MONETIZATION.md`](./02_CLIENT_ONBOARDING_AND_MONETIZATION.md)** | Client Meta Business Portfolio & System User Token SOP, 15-minute brand extraction workflow, productized pricing tiers (INR & USD), sales positioning, and weekly agency delivery SOP. | Selling this system as a setup fee + monthly retainer service and onboarding new clients smoothly. |
| **[`starter_template/`](./starter_template/)** | Ready-to-copy client starter files (`config.template.json`, `queue.template.json`, `published_log.template.json`, `carousel_spec.template.json`, `github_actions_daily_publish.yml.template`, `setup_client.sh`). | Bootstrapping a brand-new client repository in ~15 minutes. |
| **[`build_pdf.py`](./build_pdf.py)** | Reproducible Playwright Chromium HTML→A4 PDF generator for `Instagram_Automation_Blueprint.pdf`. | Updating or white-labeling the PDF with your own agency name/branding later. |

---

## Why This Architecture Protects Reach (and Sells Easily)

Most cheap Instagram automation tools use browser bots, session-cookie spoofing, or spammy engagement pods—triggering Meta's anti-automation systems, throttling reach, or getting accounts locked.

This pipeline takes the opposite approach:

1. **100% Official Meta Instagram Graph API (`v27.0`)** — zero browser automation, zero scraping, zero automated likes/DMs/comments.
2. **Human-in-the-Loop Approval Gate** — weekly batches are created as `"status": "draft"`. The daily publisher physically refuses to touch any `draft`; only `"status": "approved"` items can ever publish.
3. **Strictly 1 Carousel/Day + 18-Hour Spacing Guard** — prevents accidental burst posting and enforces natural cadence.
4. **2026 Instagram 3:4 Profile-Grid Safe Zone Enforced in Code** — every slide is `1080×1350` (4:5 baseline RGB JPEG), and headless Chromium verifies bounding boxes (`≥ 70px` left/right, `≥ 90px` top/bottom) so nothing is clipped on the 3:4 profile grid or hidden behind Instagram's native `1/7` pill.
5. **Zero-Cost Public Asset CDN via GitHub** — Meta's Graph API requires public HTTPS JPEG URLs. Hosting rendered JPEGs in a public GitHub repository (`raw.githubusercontent.com`) costs **\$0/month**, versions every asset, and requires zero S3/Cloudflare billing.
6. **Zero Double-Posting & Anti-Repeat Engine** — live quota check, transient Meta fetch retry (`2207052`, `2207003`, 5xx), uncertain `media_publish` reconciliation (`24/2207006`, code `1`/`2`), plus 5-layer duplicate detection across `queue.json` and `published_log.json`.

---

## 15-Minute Quick-Start: Clone for a New Client

```bash
# 1. Create a new public GitHub repo for the client (e.g., client-ig-carousels)
# 2. Copy scripts/, tests/, .agents/, AGENTS.md, and starter_template/ into it
# 3. Run the bootstrap helper (or edit config.json manually):
bash playbook/starter_template/setup_client.sh \
  --dir ../client-ig-carousels \
  --handle "@clienthandle" \
  --ig-user-id "17841400000000000" \
  --gh-owner "YourGitHubOrg" \
  --gh-repo "client-ig-carousels" \
  --timezone "Asia/Kolkata"

# 4. Run the automated mock-Meta integration test suite (requires zero live token):
cd ../client-ig-carousels
python3 -m unittest discover -s tests -v

# 5. Export the client's Meta token (never commit it!) and verify live Graph API access:
export INSTAGRAM_ACCESS_TOKEN="EAAG..."
python3 scripts/publisher.py verify

# 6. Render Carousel #1 from the starter spec, review JPEGs, approve, push, and dry-run:
python3 scripts/queue_manager.py add-draft carousel_spec.example.json
python3 scripts/queue_manager.py approve 2027-w01-01-sample-carousel
git add . && git commit -m "feat: add first client carousel" && git push origin main
python3 scripts/publisher.py run --dry-run
```

---

## Core Daily & Weekly Commands Cheat Sheet

```bash
# Inspect queue & published stats
python3 scripts/queue_manager.py status

# Validate, render 1080x1350 JPEGs, and enqueue a draft (or fill a planned stub with --replace)
python3 scripts/queue_manager.py add-draft path/to/spec.json [--replace] [--front]

# Approve a full weekly batch (refuses unrendered stubs automatically)
python3 scripts/queue_manager.py approve --batch 2026-w53

# Mid-week urgent swap: move an item to the very front of the queue
python3 scripts/queue_manager.py promote <carousel_id> [--approve]
python3 scripts/queue_manager.py swap <id_1> <id_2>
python3 scripts/queue_manager.py drop <carousel_id> --delete-assets

# Verify Meta token + live 24h quota
python3 scripts/publisher.py verify

# Daily publisher (dry-run vs live publish + git sync)
python3 scripts/publisher.py run --dry-run
python3 scripts/publisher.py run --git-sync
```
