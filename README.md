# Instagram Carousel Automation

A Python-based workflow for preparing, reviewing, queuing, and publishing editorial Instagram carousels through Meta's official Instagram Graph API.

Built to make publishing repeatable without removing the human review step.

## What it does

- Prepares a weekly batch of seven carousel posts.
- Uses an eight-slide, story-first format for each carousel, exported as 1080 × 1350 (4:5) JPEG slides.
- Keeps each post in a queue with an explicit `draft` or `approved` status.
- Supports reviewing, approving, dropping, and reordering queued posts.
- Publishes at most one approved carousel in the daily 6:00 PM IST publishing slot.
- Records publishing history, uses public GitHub raw URLs for hosted carousel assets, and can sync queue state back to GitHub.
- Skips publishing when there is no approved post ready. Drafts are never published automatically.

## Publishing workflow

```text
Weekly content batch
        ↓
Create drafts in queue.json
        ↓
Preview and review each carousel
        ↓
Approve selected posts
        ↓
Daily publisher checks the queue
        ↓
Publish one approved post or safely skip
        ↓
Record result in published_log.json
```

The daily publishing slot uses the `Asia/Kolkata` timezone. The publisher also applies a spacing guard between posts; the current operating rules specify an 18-hour minimum interval.

## Common commands

Run these commands from the repository root.

### Inspect the queue

```bash
python3 scripts/queue_manager.py status
```

### Add a draft from a carousel specification

```bash
python3 scripts/queue_manager.py add-draft path/to/spec.json
```

### Approve a post

```bash
python3 scripts/queue_manager.py approve <carousel-id>
```

Approve a weekly batch:

```bash
python3 scripts/queue_manager.py approve --batch <batch-id>
```

### Move a timely post to the front of the queue

```bash
python3 scripts/queue_manager.py promote <carousel-id>
```

### Verify the Meta connection and quota

```bash
python3 scripts/publisher.py verify
```

### Preview the next approved post without publishing

```bash
python3 scripts/publisher.py run --dry-run
```

### Publish the next approved post and sync repository state

```bash
python3 scripts/publisher.py run --git-sync
```

Use the dry run before a live publish. Do not treat a successful local dry run as proof that Meta will accept a live post.

## Safety rules

1. Only posts explicitly marked `approved` are eligible for publishing.
2. A `draft` must never be auto-published.
3. The publisher handles no more than one approved post in a daily run.
4. If no approved post is available, the correct behavior is to skip publishing.
5. Keep access tokens and other credentials out of Git. The publisher authenticates with the `INSTAGRAM_ACCESS_TOKEN` environment variable.
6. Follow the repository's publishing-safety rules before changing automation or running a live publish.

## Repository map

| Path | Purpose |
| --- | --- |
| `assets/` | Carousel assets and generated media |
| `playbook/` | Operational and content workflow material |
| `references/` | Visual references and working guides |
| `scripts/` | Queue management and publishing automation |
| `specs/` | Project and implementation specifications |
| `tests/` | Automated tests |
| `.agents/rules/` | Design and publishing guardrails |
| `AGENTS.md` | High-level workspace rules and skill routing |
| `config.json` | Project configuration |
| `queue.json` | Current publishing queue |
| `published_log.json` | Publishing history |

## Design and operating documentation

The implementation is intentionally governed by repository-local documentation. Read these before modifying the workflow:

- [`AGENTS.md`](AGENTS.md) — workspace rules and workflow router.
- [Carousel design rules](.agents/rules/carousel-design.md) — visual system and content format.
- [Publishing safety rules](.agents/rules/publishing-safety.md) — publishing constraints and secret handling.
- [`references/`](references/) — visual references and operating guides.

## Requirements and credentials

This project integrates with Meta's Instagram Graph API; the current repository operating rules specify Graph API v27.0. A valid Instagram professional account, correctly configured Meta app, appropriate API permissions, and a valid access token are required for live publishing. API versions and permissions can change, so verify the current requirements against Meta's official documentation before setting up credentials or running a live publish.

For local execution, configure `INSTAGRAM_ACCESS_TOKEN` in your shell or a local, untracked environment file. Never paste a real token into this README, source files, screenshots, or commit history.

## Important distinction

This repository is an automation pipeline, not an Instagram content generator that should publish without review. The queue, approval state, safety checks, and human review are deliberate parts of the system.
