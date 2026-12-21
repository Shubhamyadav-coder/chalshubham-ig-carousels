#!/usr/bin/env python3
"""
Queue, approval, anti-repeat, and mid-week swap manager for @chalshubham carousels.

Manages:
  - queue.json         (ordered carousels with statuses: draft | approved | published | needs_manual_check)
  - published_log.json (append-only history preventing repeated topics, hooks, captions, and slide URLs)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import renderer  # noqa: E402

DEFAULT_CONFIG_PATH = REPO_ROOT / "config.json"
DEFAULT_QUEUE_PATH = REPO_ROOT / "queue.json"
DEFAULT_LOG_PATH = REPO_ROOT / "published_log.json"

STOPWORDS = {
    "the", "and", "for", "that", "with", "this", "from", "your", "into", "about",
    "what", "when", "where", "which", "while", "how", "why", "who", "are", "was",
    "were", "been", "being", "have", "has", "had", "does", "did", "not", "but",
    "you", "they", "their", "them", "our", "out", "all", "can", "will", "just",
    "than", "then", "more", "most", "very", "only", "also", "over", "most", "really",
}


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def save_json_atomic(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    tmp_path.replace(path)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s[:64] or "untitled"


def normalize_text(text: str) -> str:
    cleaned = re.sub(r"[*_]", "", text or "")
    return re.sub(r"\s+", " ", cleaned.strip()).lower()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def tokenize_meaningful(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]{3,}", normalize_text(text))
    return {w for w in words if w not in STOPWORDS}


def jaccard_similarity(a: str, b: str) -> float:
    ta = tokenize_meaningful(a)
    tb = tokenize_meaningful(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def count_hashtags(text: str) -> int:
    return len(re.findall(r"(?<!\w)#[A-Za-z0-9_]+", text or ""))


def build_raw_github_url(config: dict[str, Any], rel_path: str) -> str:
    gh = config.get("github") or {}
    owner = str(gh.get("owner") or "").strip()
    repo = str(gh.get("repo") or "").strip()
    branch = str(gh.get("branch") or "main").strip()
    clean_rel = rel_path.lstrip("/")
    quoted_rel = "/".join(urllib.parse.quote(seg) for seg in clean_rel.split("/"))
    return f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{quoted_rel}"


def full_caption_text(carousel: dict[str, Any]) -> str:
    caption = (carousel.get("caption") or "").strip()
    hashtags = carousel.get("hashtags") or []
    if not hashtags:
        return caption
    normalized_tags = [
        t.strip() if t.strip().startswith("#") else f"#{t.strip()}"
        for t in hashtags
        if str(t).strip()
    ]
    # Avoid appending hashtags twice if already present at end of caption
    existing = set(re.findall(r"(?<!\w)#[A-Za-z0-9_]+", caption.lower()))
    missing = [t for t in normalized_tags if t.lower() not in existing]
    if not missing:
        return caption
    tag_line = " ".join(missing)
    return f"{caption}\n\n{tag_line}" if caption else tag_line


def check_duplicates(
    *,
    topic: str,
    topic_slug: str,
    hook: str,
    caption: str,
    queue_data: dict[str, Any],
    log_data: dict[str, Any],
    ignore_id: str | None = None,
) -> list[str]:
    """
    Verify that topic, topic_slug, hook, and caption do not repeat anything
    in published_log.json or active items in queue.json.
    """
    errors: list[str] = []
    norm_hook = normalize_text(hook)
    hook_hash = sha256_text(norm_hook) if norm_hook else ""
    norm_caption = normalize_text(caption)
    caption_hash = sha256_text(norm_caption) if norm_caption else ""

    records: list[tuple[str, dict[str, Any]]] = []
    for entry in log_data.get("entries") or []:
        records.append(("published_log", entry))
    for item in queue_data.get("carousels") or []:
        if ignore_id and item.get("id") == ignore_id:
            continue
        if item.get("status") == "dropped":
            continue
        records.append(("queue", item))

    for source, rec in records:
        rec_id = rec.get("id") or "unknown"
        rec_slug = rec.get("topic_slug") or slugify(rec.get("topic") or "")
        if topic_slug and rec_slug and topic_slug == rec_slug:
            errors.append(f"Duplicate topic_slug '{topic_slug}' already exists in {source} ({rec_id}).")
            continue

        rec_hook = rec.get("hook") or ""
        rec_hook_hash = rec.get("hook_hash") or (sha256_text(normalize_text(rec_hook)) if rec_hook else "")
        if hook_hash and rec_hook_hash and hook_hash == rec_hook_hash:
            errors.append(f"Duplicate hook already exists in {source} ({rec_id}).")
            continue

        rec_caption_hash = rec.get("caption_hash") or (
            sha256_text(normalize_text(full_caption_text(rec))) if rec.get("caption") else ""
        )
        if caption_hash and len(norm_caption) >= 20 and rec_caption_hash == caption_hash:
            errors.append(f"Duplicate caption already exists in {source} ({rec_id}).")
            continue

        topic_sim = jaccard_similarity(topic, rec.get("topic") or "")
        if topic_sim >= 0.65:
            errors.append(
                f"Topic too similar ({topic_sim:.0%} overlap) to existing {source} item '{rec_id}': {rec.get('topic')}"
            )
            continue

        hook_sim = jaccard_similarity(hook, rec_hook)
        if hook_sim >= 0.70:
            errors.append(
                f"Hook too similar ({hook_sim:.0%} overlap) to existing {source} item '{rec_id}': {rec_hook}"
            )

    return errors


def validate_carousel_spec(
    spec: dict[str, Any],
    *,
    config: dict[str, Any],
    queue_data: dict[str, Any],
    log_data: dict[str, Any],
    ignore_id: str | None = None,
) -> list[str]:
    errors: list[str] = []
    pub_cfg = config.get("publishing") or {}
    ren_cfg = config.get("rendering") or {}
    min_tags = int(pub_cfg.get("min_hashtags", 3))
    max_tags = int(pub_cfg.get("max_hashtags", 5))
    max_caption = int(pub_cfg.get("max_caption_length", 2200))
    cover_min_w = int(ren_cfg.get("cover_headline_min_words", 5))
    cover_max_w = int(ren_cfg.get("cover_headline_max_words", 10))
    body_max_w = int(ren_cfg.get("body_max_words", 40))

    for field in ("id", "topic", "pillar", "hook", "caption"):
        if not str(spec.get(field) or "").strip():
            errors.append(f"Missing required field '{field}'.")

    slides = spec.get("slides") or []
    if not (2 <= len(slides) <= 20):
        errors.append(f"Carousel requires 2–20 slides (got {len(slides)}).")
    else:
        prev_body_layout = None
        for idx, s in enumerate(slides, start=1):
            layout = (s.get("layout") or "").lower()
            if layout not in renderer.VALID_LAYOUTS:
                errors.append(
                    f"Slide {idx} has invalid layout '{layout}'. Valid: {sorted(renderer.VALID_LAYOUTS)}."
                )
            if not str(s.get("alt_text") or "").strip():
                errors.append(f"Slide {idx} is missing required 'alt_text'.")
            if idx == 1:
                hl_words = renderer.count_words(str(s.get("headline") or ""))
                if not (cover_min_w <= hl_words <= cover_max_w):
                    errors.append(
                        f"Slide 1 headline has {hl_words} words; Option A requires {cover_min_w}–{cover_max_w} words."
                    )
            elif idx < len(slides):
                body_words = renderer.count_slide_body_words(s)
                if body_words > body_max_w:
                    errors.append(
                        f"Slide {idx} body copy has {body_words} words (max {body_max_w} words per slide)."
                    )
                if prev_body_layout and layout == prev_body_layout:
                    errors.append(
                        f"Slides {idx - 1} and {idx} repeat layout '{layout}'; mix layouts across body slides."
                    )
                prev_body_layout = layout

    combined_caption = full_caption_text(spec)
    if len(combined_caption) > max_caption:
        errors.append(f"Combined caption is {len(combined_caption)} chars (max {max_caption}).")

    tag_count = count_hashtags(combined_caption)
    if not (min_tags <= tag_count <= max_tags):
        errors.append(
            f"Combined caption has {tag_count} hashtags; policy requires {min_tags}–{max_tags} relevant hashtags."
        )

    topic_slug = spec.get("topic_slug") or slugify(spec.get("topic") or "")
    errors.extend(
        check_duplicates(
            topic=str(spec.get("topic") or ""),
            topic_slug=topic_slug,
            hook=str(spec.get("hook") or ""),
            caption=combined_caption,
            queue_data=queue_data,
            log_data=log_data,
            ignore_id=ignore_id,
        )
    )
    return errors


def build_carousel_entry(
    spec: dict[str, Any],
    *,
    config: dict[str, Any],
    repo_root: Path,
    approve: bool = False,
) -> dict[str, Any]:
    carousel_id = str(spec["id"]).strip()
    out_dir = repo_root / "assets" / carousel_id
    rendered = renderer.render_carousel(spec, out_dir, config=config, base_dir=repo_root)

    slides_out: list[dict[str, Any]] = []
    for raw_slide, meta in zip(spec["slides"], rendered):
        rel_path = f"assets/{carousel_id}/slide_{meta['index']:02d}.jpg"
        slide_copy = dict(raw_slide)
        slide_copy["index"] = meta["index"]
        slide_copy["local_path"] = rel_path
        slide_copy["public_url"] = build_raw_github_url(config, rel_path)
        slide_copy["width"] = meta["width"]
        slide_copy["height"] = meta["height"]
        slide_copy["bytes"] = meta["bytes"]
        slides_out.append(slide_copy)

    now_iso = datetime.now(timezone.utc).isoformat()
    combined_caption = full_caption_text(spec)
    topic_slug = spec.get("topic_slug") or slugify(spec["topic"])

    entry: dict[str, Any] = {
        "id": carousel_id,
        "batch_id": spec.get("batch_id") or datetime.now(timezone.utc).strftime("%Y-w%W"),
        "status": "approved" if approve else "draft",
        "topic": str(spec["topic"]).strip(),
        "topic_slug": topic_slug,
        "pillar": str(spec["pillar"]).strip(),
        "hook": str(spec["hook"]).strip(),
        "hook_hash": sha256_text(normalize_text(spec["hook"])),
        "caption": str(spec["caption"]).strip(),
        "hashtags": list(spec.get("hashtags") or []),
        "caption_hash": sha256_text(normalize_text(combined_caption)),
        "slides": slides_out,
        "created_at": now_iso,
        "approved_at": now_iso if approve else None,
        "published_at": None,
        "container_id": None,
        "published_media_id": None,
        "permalink": None,
        "last_error": None,
    }
    for opt_key in ("scheduled_date", "scheduled_time_ist", "mechanism", "target_slide_count", "style_pack"):
        if spec.get(opt_key) is not None:
            entry[opt_key] = spec[opt_key]
    return entry


def cmd_add_draft(args: argparse.Namespace) -> int:
    config = load_json(Path(args.config))
    queue_path = Path(args.queue)
    log_path = Path(args.log)
    repo_root = Path(args.repo_root)

    queue_data = load_json(queue_path)
    log_data = load_json(log_path)
    spec = load_json(Path(args.spec_json))

    existing_ids = {c.get("id") for c in queue_data.get("carousels") or []}
    if spec.get("id") in existing_ids and not args.replace:
        print(json.dumps({"ok": False, "errors": [f"Carousel id '{spec.get('id')}' already exists. Use --replace to overwrite draft."]}, indent=2))
        return 1

    existing_stub: dict[str, Any] | None = None
    if args.replace:
        for c in queue_data.get("carousels") or []:
            if c.get("id") == spec.get("id"):
                if c.get("status") == "published":
                    print(json.dumps({"ok": False, "errors": [f"Cannot replace already published carousel '{spec.get('id')}'."]}, indent=2))
                    return 1
                existing_stub = c
                break

    if existing_stub:
        for carry_key in ("batch_id", "scheduled_date", "scheduled_time_ist", "mechanism", "target_slide_count", "style_pack"):
            if spec.get(carry_key) is None and existing_stub.get(carry_key) is not None:
                spec[carry_key] = existing_stub[carry_key]

    errors = validate_carousel_spec(
        spec,
        config=config,
        queue_data=queue_data,
        log_data=log_data,
        ignore_id=spec.get("id") if args.replace else None,
    )
    if errors:
        print(json.dumps({"ok": False, "errors": errors}, indent=2))
        return 1

    entry = build_carousel_entry(spec, config=config, repo_root=repo_root, approve=bool(args.approve))
    carousels: list[dict[str, Any]] = queue_data.setdefault("carousels", [])

    if args.replace:
        replaced = False
        for i, c in enumerate(carousels):
            if c.get("id") == entry["id"]:
                carousels[i] = entry
                replaced = True
                break
        if not replaced:
            if args.front:
                carousels.insert(0, entry)
            else:
                carousels.append(entry)
    else:
        if args.front:
            carousels.insert(0, entry)
        else:
            carousels.append(entry)

    save_json_atomic(queue_path, queue_data)
    print(
        json.dumps(
            {
                "ok": True,
                "id": entry["id"],
                "status": entry["status"],
                "slide_count": len(entry["slides"]),
                "slides": [s["local_path"] for s in entry["slides"]],
            },
            indent=2,
        )
    )
    return 0


def cmd_rerender(args: argparse.Namespace) -> int:
    config = load_json(Path(args.config))
    queue_path = Path(args.queue)
    repo_root = Path(args.repo_root)
    queue_data = load_json(queue_path)

    target = None
    for c in queue_data.get("carousels") or []:
        if c.get("id") == args.id:
            target = c
            break

    if not target:
        print(json.dumps({"ok": False, "error": f"Carousel '{args.id}' not found."}, indent=2))
        return 1
    if target.get("status") == "published":
        print(json.dumps({"ok": False, "error": f"Refusing to re-render published carousel '{args.id}'."}, indent=2))
        return 1

    out_dir = repo_root / "assets" / args.id
    rendered = renderer.render_carousel(target, out_dir, config=config, base_dir=repo_root)
    for slide_obj, meta in zip(target["slides"], rendered):
        rel_path = f"assets/{args.id}/slide_{meta['index']:02d}.jpg"
        slide_obj["local_path"] = rel_path
        slide_obj["public_url"] = build_raw_github_url(config, rel_path)
        slide_obj["width"] = meta["width"]
        slide_obj["height"] = meta["height"]
        slide_obj["bytes"] = meta["bytes"]

    save_json_atomic(queue_path, queue_data)
    print(json.dumps({"ok": True, "id": args.id, "rendered_slides": len(rendered)}, indent=2))
    return 0


def cmd_approve(args: argparse.Namespace) -> int:
    queue_path = Path(args.queue)
    queue_data = load_json(queue_path)
    carousels = queue_data.get("carousels") or []
    now_iso = datetime.now(timezone.utc).isoformat()

    approved_ids: list[str] = []
    skipped_unrendered: list[str] = []
    target_ids = set(args.ids or [])

    for c in carousels:
        match_id = c.get("id") in target_ids
        match_batch = bool(args.batch and c.get("batch_id") == args.batch)
        if not (match_id or match_batch):
            continue
        if c.get("status") == "draft":
            if len(c.get("slides") or []) < 2:
                skipped_unrendered.append(str(c.get("id")))
                continue
            c["status"] = "approved"
            c["approved_at"] = now_iso
            approved_ids.append(c["id"])

    if not approved_ids:
        err = (
            f"Refused to approve unrendered draft(s): {', '.join(skipped_unrendered)}. Render slides first."
            if skipped_unrendered
            else "No matching rendered draft carousels found to approve."
        )
        print(json.dumps({"ok": False, "error": err, "skipped_unrendered": skipped_unrendered}, indent=2))
        return 1

    save_json_atomic(queue_path, queue_data)
    print(json.dumps({"ok": True, "approved": approved_ids, "skipped_unrendered": skipped_unrendered}, indent=2))
    return 0


def cmd_promote(args: argparse.Namespace) -> int:
    """Move a carousel to the very front of the queue for mid-week timely publishing."""
    queue_path = Path(args.queue)
    queue_data = load_json(queue_path)
    carousels: list[dict[str, Any]] = queue_data.get("carousels") or []

    idx = next((i for i, c in enumerate(carousels) if c.get("id") == args.id), None)
    if idx is None:
        print(json.dumps({"ok": False, "error": f"Carousel '{args.id}' not found."}, indent=2))
        return 1

    item = carousels[idx]
    if item.get("status") == "published":
        print(json.dumps({"ok": False, "error": f"Carousel '{args.id}' is already published."}, indent=2))
        return 1

    if item.get("status") == "draft":
        if not args.approve:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": f"Carousel '{args.id}' is still a draft. Pass --approve to approve and move to front.",
                    },
                    indent=2,
                )
            )
            return 1
        if len(item.get("slides") or []) < 2:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": f"Carousel '{args.id}' has no rendered slides yet. Render it before approving.",
                    },
                    indent=2,
                )
            )
            return 1
        item["status"] = "approved"
        item["approved_at"] = datetime.now(timezone.utc).isoformat()

    carousels.pop(idx)
    carousels.insert(0, item)
    save_json_atomic(queue_path, queue_data)
    print(json.dumps({"ok": True, "promoted_to_front": item["id"], "status": item["status"]}, indent=2))
    return 0


def cmd_swap(args: argparse.Namespace) -> int:
    queue_path = Path(args.queue)
    queue_data = load_json(queue_path)
    carousels: list[dict[str, Any]] = queue_data.get("carousels") or []

    i1 = next((i for i, c in enumerate(carousels) if c.get("id") == args.id1), None)
    i2 = next((i for i, c in enumerate(carousels) if c.get("id") == args.id2), None)
    if i1 is None or i2 is None:
        print(json.dumps({"ok": False, "error": "One or both carousel IDs were not found."}, indent=2))
        return 1

    carousels[i1], carousels[i2] = carousels[i2], carousels[i1]
    save_json_atomic(queue_path, queue_data)
    print(json.dumps({"ok": True, "swapped": [args.id1, args.id2]}, indent=2))
    return 0


def cmd_drop(args: argparse.Namespace) -> int:
    queue_path = Path(args.queue)
    repo_root = Path(args.repo_root)
    queue_data = load_json(queue_path)
    carousels: list[dict[str, Any]] = queue_data.get("carousels") or []

    idx = next((i for i, c in enumerate(carousels) if c.get("id") == args.id), None)
    if idx is None:
        print(json.dumps({"ok": False, "error": f"Carousel '{args.id}' not found."}, indent=2))
        return 1

    if carousels[idx].get("status") == "published":
        print(json.dumps({"ok": False, "error": f"Cannot drop already published carousel '{args.id}'."}, indent=2))
        return 1

    carousels.pop(idx)
    save_json_atomic(queue_path, queue_data)

    deleted_dir = False
    if args.delete_assets:
        asset_dir = repo_root / "assets" / args.id
        if asset_dir.exists():
            shutil.rmtree(asset_dir)
            deleted_dir = True

    print(json.dumps({"ok": True, "dropped": args.id, "deleted_assets": deleted_dir}, indent=2))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    queue_data = load_json(Path(args.queue))
    log_data = load_json(Path(args.log))
    carousels = queue_data.get("carousels") or []

    def brief(c: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": c.get("id"),
            "batch_id": c.get("batch_id"),
            "scheduled_date": c.get("scheduled_date"),
            "pillar": c.get("pillar"),
            "topic": c.get("topic"),
            "hook": c.get("hook"),
            "slides": len(c.get("slides") or []),
            "target_slide_count": c.get("target_slide_count"),
            "status": c.get("status"),
            "permalink": c.get("permalink"),
            "last_error": c.get("last_error"),
        }

    approved = [brief(c) for c in carousels if c.get("status") == "approved"]
    drafts_rendered = [
        brief(c) for c in carousels if c.get("status") == "draft" and len(c.get("slides") or []) >= 2
    ]
    drafts_planned = [
        brief(c) for c in carousels if c.get("status") == "draft" and len(c.get("slides") or []) < 2
    ]
    published = [brief(c) for c in carousels if c.get("status") == "published"]
    attention = [
        brief(c)
        for c in carousels
        if c.get("status") not in {"approved", "draft", "published"}
    ]

    print(
        json.dumps(
            {
                "approved_in_order": approved,
                "drafts_awaiting_review": drafts_rendered,
                "unrendered_planned_drafts": len(drafts_planned),
                "unrendered_batches": sorted({c["batch_id"] for c in drafts_planned if c.get("batch_id")}),
                "published_in_queue": len(published),
                "published_log_total": len(log_data.get("entries") or []),
                "attention_needed": attention,
            },
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage @chalshubham editorial carousel queue and approvals.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH))
    parser.add_argument("--queue", default=str(DEFAULT_QUEUE_PATH))
    parser.add_argument("--log", default=str(DEFAULT_LOG_PATH))
    parser.add_argument("--repo-root", default=str(REPO_ROOT))

    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add-draft", help="Validate, render, and add a carousel spec to queue.json")
    p_add.add_argument("spec_json", help="Path to carousel spec JSON")
    p_add.add_argument("--approve", action="store_true", help="Mark approved immediately (only when user explicitly approves)")
    p_add.add_argument("--front", action="store_true", help="Insert at front of queue (for timely mid-week posts)")
    p_add.add_argument("--replace", action="store_true", help="Replace existing unpublished carousel with same ID")
    p_add.set_defaults(func=cmd_add_draft)

    p_re = sub.add_parser("rerender", help="Re-render JPEGs for an unpublished carousel from queue.json")
    p_re.add_argument("id")
    p_re.set_defaults(func=cmd_rerender)

    p_app = sub.add_parser("approve", help="Approve one or more draft carousels")
    p_app.add_argument("ids", nargs="*", help="Carousel IDs to approve")
    p_app.add_argument("--batch", default=None, help="Approve all drafts in this batch_id")
    p_app.set_defaults(func=cmd_approve)

    p_pro = sub.add_parser("promote", help="Move a carousel to the front of the queue so it publishes next")
    p_pro.add_argument("id")
    p_pro.add_argument("--approve", action="store_true", help="Approve if currently a draft")
    p_pro.set_defaults(func=cmd_promote)

    p_swap = sub.add_parser("swap", help="Swap queue positions of two carousels")
    p_swap.add_argument("id1")
    p_swap.add_argument("id2")
    p_swap.set_defaults(func=cmd_swap)

    p_drop = sub.add_parser("drop", help="Remove an unpublished carousel from queue.json")
    p_drop.add_argument("id")
    p_drop.add_argument("--delete-assets", action="store_true", help="Also delete rendered slide directory")
    p_drop.set_defaults(func=cmd_drop)

    p_st = sub.add_parser("status", help="Inspect queue and published_log status")
    p_st.set_defaults(func=cmd_status)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
