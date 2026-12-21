# 02 — Client Onboarding, Meta API Setup & Monetization Playbook

This guide covers the **business and operational side**: how to connect a paying client's Instagram account safely via Meta's official API, extract their brand identity in 15 minutes, price and package the system, and run weekly delivery with minimal time spent.

---

## 1. Client Prerequisites Checklist (Send Before Kickoff)

Before you touch code, confirm the client has these 3 items ready:

1. **Instagram Professional Account** (Business or Creator — *Personal accounts are NOT supported by Meta's Graph API*).
2. **Linked Facebook Page** — In the Instagram app: *Settings → Account Type & Tools / Business Tools → Linked Facebook Page* (required for the stable `graph.facebook.com` publishing path and non-expiring System User tokens).
3. **Meta Business Portfolio** (formerly Business Manager at `business.facebook.com`) owning both the Facebook Page and the connected Instagram account.

---

## 2. Meta API Setup SOP (Zero-Expiry Production Token)

> **Agency Pro Tip:** Never leave a client on a 1-hour Graph API Explorer token, and avoid 60-day user tokens when possible. Use a **Meta Business Portfolio System User Token** (non-expiring) so the automation runs silently for months without auth breaks.

### Step-by-Step Setup

1. **Create a Meta App** at `developers.facebook.com/apps`:
   - Choose **Business** app type (or "Other → Business") linked to the client's (or your agency's) Meta Business Portfolio.
   - Add the **Instagram** / **Facebook Login for Business** product.
2. **Create a System User** in Meta Business Settings (`business.facebook.com/settings/system-users`):
   - Click **Add** → Name: `IG Carousel Publisher` → Role: **Admin**.
   - Click **Assign Assets** → grant **Full Control** on:
     - The client's **Facebook Page**
     - The connected **Instagram Account**
     - The **Meta App** created in Step 1
3. **Generate the Access Token**:
   - Select the System User → **Generate New Token** → pick the Meta App → Expiration: **Never** (or 60 days if required by policy).
   - Select strictly these minimal permissions:
     - `instagram_basic`
     - `instagram_content_publish`
     - `pages_show_list`
     - `pages_read_engagement`
4. **Fetch the Client's `ig_user_id`** (one quick API call — never log the token):
   ```bash
   # List connected Facebook Pages and their linked instagram_business_account ID
   curl -sS -H "Authorization: Bearer $INSTAGRAM_ACCESS_TOKEN" \
     "https://graph.facebook.com/v27.0/me/accounts?fields=id,name,instagram_business_account{id,username}"
   ```
   Copy `instagram_business_account.id` (a 17-digit string like `178414...`) into `config.json → ig_user_id`.
5. **Verify Live Access & Quota**:
   ```bash
   python3 scripts/publisher.py verify
   ```
   Confirm `"ok": true`, matching `username`, and `quota_remaining > 0`.

### Standard Access vs. Meta App Review (Important for Multi-Client Agencies!)
- **If the Meta App lives inside the Client's Business Portfolio:** You do **NOT** need Meta App Review! An app owned by a Business Portfolio can publish directly to Pages/IG accounts owned by that same Business Portfolio using its own System User in **Development or Standard Access** mode. **This is the fastest, cleanest setup for client work (takes 10 minutes).**
- **If you want ONE centralized SaaS app serving external strangers:** You must submit the app for Meta App Review (screencast + Business Verification) for Advanced Access to `instagram_content_publish`. For productized agency clients (1–30 retainers), setting up the app inside each client's Business Portfolio (or having them grant Partner Access to your Business Portfolio) avoids App Review entirely.

---

## 3. 15-Minute Client Brand Extraction Workflow

When onboarding a new client, run this exact intake sequence:

1. **Collect 4–6 Visual Reference Slides** the client admires (from Instagram, Pinterest, or their own deck). Save them to `references/`.
2. **Lock Option A (Single Signature Brand System)** in `AGENTS.md` + `.agents/rules/carousel-design.md`:
   - **Dark Canvas:** e.g. `#0A0B0A` or deep brand navy `#0B1020`
   - **Light Canvas:** warm paper `#F2F2EE`, alabaster `#F6F4F0`, or crisp editorial cream `#F3EFE6`
   - **Brand Accent:** client's signature pop color (e.g., `#CCFF00`, `#FF451A`, `#2563EB`, `#10B981`) + WCAG-safe `accent_ink` (`#0A0B0A` for light accents, `#FFFFFF` for saturated/dark accents)
   - **Typography:** geometric display sans (`Inter Display` / `Space Grotesk`) + clean body (`Inter`) + editorial serif italic (`IBM Plex Serif`) + mono metadata (`DM Mono`)
   - **Brand Mark:** swap the 4-rect inline SVG in `brand_mark_svg()` (`scripts/renderer.py`) with the client's 24×24 SVG icon
3. **Define 4–6 Content Pillars & Voice Guardrails**:
   - Niche pillars (e.g., for a fintech founder: *Unit Economics, Regulatory Mechanics, Growth Teardowns, Consumer Psychology, Product Strategy*).
   - Audience language (crisp English, sharp Hinglish, Indian vs US examples, banned cliché phrases).
4. **Generate Carousel #1 ONLY first**:
   - Send the 7 rendered JPEGs + caption + alt text + 3:4 profile grid crop preview to the client.
   - Lock visual tweaks and tone on Carousel #1 **before** generating the full 7-carousel weekly batch.

---

## 4. Productized Packaging & Pricing Playbook

Do **not** sell this as "a Python script." Sell the business outcome: **a Done-For-You, Reach-Safe Daily Authority Engine on Instagram.**

### Recommended Offer Ladder

| Tier | What the Client Gets | India Pricing (INR) | Global / US / UK Pricing (USD) | Your Weekly Effort |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Setup & Handover** *(One-Time Build)* | Custom brand design system (`renderer.py` + 8 layouts + 2–3 style packs), dedicated GitHub asset repo, Meta Business API + zero-expiry token setup, GitHub Actions daily publisher, 2026 safe-zone QA, + first 7 carousels live. | **₹25,000 – ₹60,000** *(one-time)* | **\$750 – \$2,000** *(one-time)* | ~3–5 hours once |
| **Tier 2: Growth Engine Retainer** *(Most Profitable)* | Everything in Tier 1 + **28–30 custom carousels/month** (weekly batch of 7 delivered every Sunday for 1-click WhatsApp/Slack approval), fact-checked research, bespoke AI studio visuals, weekly style rotation, timely mid-week swaps, daily 6 PM publishing & uptime monitoring. | **₹35,000 – ₹80,000 / mo** | **\$1,000 – \$2,500 / mo** | ~45–60 min/week per client |
| **Tier 3: Multi-Brand / Founder + Company Bundle** | 2 accounts (e.g., Founder personal brand + Startup company page) sharing research with distinct brand palettes, synchronized weekly batches, and monthly performance teardown. | **₹60,000 – ₹1,25,000 / mo** | **\$2,000 – \$4,000 / mo** | ~90 min/week |

### Unit Economics & Margin Reality
- **Hard Infrastructure Cost per Client:**
  - GitHub public asset repo + GitHub Actions daily cron: **\$0/month**
  - Meta Instagram Graph API: **\$0/month**
  - AI copy + bespoke visual generation (7 carousels × 4 weeks): **~\$5–\$15/month**
  - **Gross margin:** **> 92%** on retainers.
- At just **5 retainer clients** at ₹50,000/mo (or \$1,500/mo), that's **₹2.5 Lakh/month (\$7,500/mo)** running on ~4–5 hours of creative direction every Sunday.

---

## 5. High-Converting Sales Angles (How to Pitch It)

1. **"Zero Shadowban / Zero Bot Risk":** Explain that you use Meta's official Graph API v27.0 with `Authorization: Bearer` headers, native slide `alt_text`, and an 18-hour spacing guard—never gray-hat Chrome extensions or password sharing.
2. **"Zero Unapproved Posts — Ever":** Founders and agencies are terrified of AI posting embarrassing content automatically. Show them the hard-coded `status == "approved"` rule: if they forget to approve on Sunday, the bot skips safely and pings them instead of publishing a draft.
3. **"Built for Instagram's 2026 3:4 Profile Grid":** Most Canva designers still ignore the 34px horizontal trim on 4:5 covers. Showing a live 3:4 grid mockup immediately signals deep craft.
4. **"5-Minute Sunday Approval, 7 Days of Daily Authority":** Busy founders hate daily content anxiety. They spend 5 minutes on Sunday replying `"Approve all 7"` (or `"Swap #3 and #5"`), and their account ships like clockwork every evening at 6:00 PM.

---

## 6. Weekly Agency Operating Cadence (SOP)

| Day | Action | Tool / Command |
| :--- | :--- | :--- |
| **Sunday Morning** | Generate 7 fact-checked carousels from the client's 4-week roadmap (`queue.json`), render JPEGs + 3:4 grid preview, push to GitHub, send review gallery to client. | `queue_manager.py add-draft ... --replace` |
| **Sunday Evening** | Client replies `"Approve all 7"` (or requests tweaks). Run approval command and push `queue.json`. | `queue_manager.py approve --batch YYYY-wWW && git push` |
| **Mon–Sun 6:00 PM** | Daily scheduler publishes **strictly 1** approved carousel, logs permalink to `published_log.json`, and commits state automatically. | `publisher.py run --git-sync` (via GitHub Actions or Trigger) |
| **Mid-Week (Optional)** | Client has breaking news or a launch? Draft 1 timely carousel and push it to index 0 so it publishes tonight at 6 PM without disturbing the rest of the week. | `queue_manager.py add-draft timely.json --front --approve` |
| **End of Month** | Check `published_log.json` + Instagram Insights (saves & shares per pillar), double down on top-performing hooks for the next 28-day roadmap. | `queue_manager.py status` |

---

## 7. Real-World Gotchas Checklist (Lessons Already Paid For)

- **Token Expiry Alerts:** If using a 60-day token instead of a non-expiring System User token, set a calendar reminder at Day 50 to rotate it; `publisher.py` exits with code `2` on `code 190 / HTTP 401` so monitoring alerts you immediately.
- **Public Repo Only for `raw.githubusercontent.com`:** Private GitHub repos return HTTP 404 to Meta's servers because Meta cannot send your GitHub token. Always keep the **asset repo public** (never commit tokens or `.env` files to it!). If a client demands a private code repo, host only the rendered `assets/` in a public repo or Cloudflare R2 bucket.
- **Never Pre-Create Containers Days Ahead:** Meta deletes unused containers after 24 hours. Always create child and parent containers right at publish time.
- **Never Blindly Retry `media_publish`:** Meta occasionally publishes a carousel live and still returns HTTP 500 or `code 24 / subcode 2207006`. Always let `publisher.py` reconcile against `GET /{ig_user_id}/media` before touching anything manually.
