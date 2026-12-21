#!/usr/bin/env python3
"""
Option A Single Signature Style Slide Renderer for @chalshubham.

Visual system synthesized from references/ and locked in .agents/rules/carousel-design.md:
  - Canvas: strictly 1080x1350 (4:5 portrait, standard baseline RGB JPEG)
  - 2026 profile-grid safe zone: >= 70px left/right (92px default), >= 90px top/bottom (96px default)
  - Fixed palette: Obsidian (#0A0B0A), Chalk Paper (#F2F2EE), Volt Lime (#CCFF00)
  - Typography: Inter Display (tight geometric headings), Inter (clean body),
    IBM Plex Serif (italic contrast), DM Mono (metadata, pills, counters)
  - Modular slide layouts:
      cover_hook, stat_row, step_pill, visual_metaphor, contrast_split,
      lime_card, pill_stack, cta_close
"""

from __future__ import annotations

import argparse
import base64
import html
import io
import json
import mimetypes
import re
import sys
from pathlib import Path
from typing import Any

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = REPO_ROOT / "config.json"

MAX_JPEG_BYTES = 8 * 1024 * 1024  # Meta Content Publishing API limit
VALID_LAYOUTS = {
    "cover_hook",
    "stat_row",
    "step_pill",
    "visual_metaphor",
    "contrast_split",
    "lime_card",
    "pill_stack",
    "cta_close",
}

STYLE_PACKS: dict[str, dict[str, str]] = {
    "volt_lime": {
        "dark_bg": "#0A0B0A",
        "dark_surface": "#141613",
        "dark_surface_invert": "#181B16",
        "dark_rule": "#232621",
        "light_bg": "#F2F2EE",
        "light_surface": "#E6E7E0",
        "light_rule": "#D1D3CB",
        "accent": "#CCFF00",
        "accent_ink": "#0A0B0A",
        "accent_ink_muted": "rgba(10, 11, 10, 0.76)",
        "accent_rule": "rgba(10, 11, 10, 0.16)",
        "accent_glow_rgb": "204, 255, 0",
    },
    # Inspired by references/1000113926.jpg & 1000114047.jpg — planned for 2026-w53 (Dec 28 - Jan 3)
    "solar_ember": {
        "dark_bg": "#09090B",
        "dark_surface": "#151211",
        "dark_surface_invert": "#1B1412",
        "dark_rule": "#2A211E",
        "light_bg": "#F6F4F0",
        "light_surface": "#EAE5DE",
        "light_rule": "#D5CEC4",
        "accent": "#FF451A",
        "accent_ink": "#FFFFFF",
        "accent_ink_muted": "rgba(255, 255, 255, 0.84)",
        "accent_rule": "rgba(255, 255, 255, 0.22)",
        "accent_glow_rgb": "255, 69, 26",
    },
    # Inspired by references/1000114048.jpg — warm editorial magazine cream & vermilion
    "editorial_vermilion": {
        "dark_bg": "#0F0E0D",
        "dark_surface": "#191715",
        "dark_surface_invert": "#211D1A",
        "dark_rule": "#2E2A26",
        "light_bg": "#F3EFE6",
        "light_surface": "#E7E1D4",
        "light_rule": "#D2C9B8",
        "accent": "#D9381E",
        "accent_ink": "#FFFFFF",
        "accent_ink_muted": "rgba(255, 255, 255, 0.86)",
        "accent_rule": "rgba(255, 255, 255, 0.22)",
        "accent_glow_rgb": "217, 56, 30",
    },
}


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def smart_quotes(text: str) -> str:
    """Convert straight ASCII quotes/apostrophes to typographic editorial quotes."""
    text = re.sub(r'(^|[\s(\[{—–-])"', "\\1\u201c", text)
    text = text.replace('"', "\u201d")
    text = re.sub(r"(^|[\s(\[{—–-])'", "\\1\u2018", text)
    text = text.replace("'", "\u2019")
    return text


def strip_markup(text: str) -> str:
    return re.sub(r"[*_]", "", text or "").strip()


def count_words(text: str) -> int:
    clean = strip_markup(text)
    return len(re.findall(r"[A-Za-z0-9$₹%]+(?:['’-][A-Za-z0-9]+)*", clean))


def count_slide_body_words(slide: dict[str, Any]) -> int:
    """Count body copy words on a slide (excluding kicker, badge label, and alt_text)."""
    layout = (slide.get("layout") or "step_pill").lower()
    chunks: list[str] = []

    if layout == "stat_row":
        for row in slide.get("rows") or []:
            chunks.append(str(row.get("label") or ""))
            chunks.append(str(row.get("detail") or ""))
        if slide.get("note"):
            chunks.append(str(slide["note"]))
    elif layout == "contrast_split":
        chunks.append(str(slide.get("left_text") or slide.get("top_text") or ""))
        chunks.append(str(slide.get("right_text") or slide.get("bottom_text") or ""))
        if slide.get("note"):
            chunks.append(str(slide["note"]))
    elif layout == "lime_card":
        if slide.get("body"):
            chunks.append(str(slide["body"]))
        for pt in slide.get("points") or []:
            chunks.append(str(pt.get("title") or ""))
            chunks.append(str(pt.get("detail") or ""))
    elif layout == "pill_stack":
        if slide.get("body"):
            chunks.append(str(slide["body"]))
        for item in slide.get("pills") or []:
            chunks.append(str(item))
    else:
        if slide.get("body"):
            chunks.append(str(slide["body"]))
        if slide.get("callout"):
            chunks.append(str(slide["callout"]))
        if slide.get("subtitle"):
            chunks.append(str(slide["subtitle"]))

    return sum(count_words(c) for c in chunks if c)


def format_inline(text: str) -> str:
    """
    Convert straight quotes to editorial quotes, escape HTML safely, then support:
      **bold**  -> <strong>bold</strong>
      *accent*  -> <span class="hl">accent</span>
      _italic_  -> <em class="serif-em">italic</em>
      \\n        -> <br>
    """
    escaped = html.escape(smart_quotes(text or ""))
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r'<span class="hl">\1</span>', escaped)
    escaped = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r'<em class="serif-em">\1</em>', escaped)
    escaped = escaped.replace("\n", "<br>")
    return escaped


def image_to_data_uri(image_path: str, base_dir: Path) -> str:
    p = Path(image_path)
    if not p.is_absolute():
        p = (base_dir / p).resolve()
    if not p.exists():
        raise FileNotFoundError(f"Slide visual asset not found: {p}")
    mime, _ = mimetypes.guess_type(str(p))
    mime = mime or "image/png"
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def brand_mark_svg(size: int = 22) -> str:
    """Signature 3-tile minimal geometric mark inspired by references/1000113928 & 1000113926."""
    return f"""
    <svg class="brand-mark" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="var(--mark-accent)"/>
      <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="var(--mark-muted)"/>
      <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="var(--mark-accent)"/>
      <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="var(--mark-primary)"/>
    </svg>
    """


def cover_headline_size(headline: str) -> int:
    n = len(strip_markup(headline))
    if n <= 30:
        return 94
    if n <= 46:
        return 84
    if n <= 62:
        return 74
    return 66


def interior_headline_size(headline: str) -> int:
    n = len(strip_markup(headline))
    if n <= 34:
        return 60
    if n <= 52:
        return 54
    return 48


def render_stage_html(slide: dict[str, Any], *, base_dir: Path) -> str:
    layout = (slide.get("layout") or "step_pill").lower()

    if layout == "cover_hook":
        headline = slide.get("headline") or ""
        subtitle = slide.get("subtitle") or slide.get("body") or ""
        badge = slide.get("badge") or ""
        img_path = slide.get("image_path") or ""
        h_size = cover_headline_size(headline)

        visual_html = ""
        if img_path:
            data_uri = image_to_data_uri(img_path, base_dir)
            visual_html = f"""
            <div class="cover-visual-wrap">
              <img class="cover-visual" src="{data_uri}" alt="" />
              <div class="cover-visual-fade"></div>
            </div>
            """
        else:
            # Subtle minimalist architectural visual anchor when no image is provided
            visual_html = """
            <div class="cover-geo-anchor" aria-hidden="true">
              <div class="geo-ring"></div>
              <div class="geo-tile geo-tile-a"></div>
              <div class="geo-tile geo-tile-b"></div>
            </div>
            """

        badge_html = (
            f'<div class="frosted-pill cover-pill"><span class="pill-dot"></span><span>{html.escape(badge.upper())}</span></div>'
            if badge
            else ""
        )
        sub_html = f'<p class="cover-sub">{format_inline(subtitle)}</p>' if subtitle else ""

        return f"""
        <main class="stage stage-cover {'stage-cover-with-img' if img_path else ''}">
          {visual_html}
          <div class="cover-copy">
            {badge_html}
            <h1 class="cover-headline" style="font-size: {h_size}px;">{format_inline(headline)}</h1>
            {sub_html}
          </div>
        </main>
        """

    if layout == "stat_row":
        headline = slide.get("headline") or ""
        rows = slide.get("rows") or []
        note = slide.get("note") or ""
        rows_html = []
        for row in rows:
            val = str(row.get("value") or "")
            label = str(row.get("label") or "")
            detail = str(row.get("detail") or "")
            val_len = len(strip_markup(val))
            val_size = 78 if val_len <= 5 else (66 if val_len <= 7 else 56)
            rows_html.append(
                f"""
                <div class="stat-row-item">
                  <div class="stat-row-val" style="font-size: {val_size}px;">{format_inline(val)}</div>
                  <div class="stat-row-meta">
                    <div class="stat-row-label">{format_inline(label)}</div>
                    {f'<p class="stat-row-detail">{format_inline(detail)}</p>' if detail else ''}
                  </div>
                </div>
                """
            )
        note_html = f'<div class="stat-note">{format_inline(note)}</div>' if note else ""
        return f"""
        <main class="stage stage-stat-row">
          <h2 class="slide-headline" style="font-size: {interior_headline_size(headline)}px;">{format_inline(headline)}</h2>
          <div class="stat-rows">{''.join(rows_html)}</div>
          {note_html}
        </main>
        """

    if layout == "step_pill":
        pill_text = slide.get("badge") or "STEP 01"
        headline = slide.get("headline") or ""
        body = slide.get("body") or ""
        callout = slide.get("callout") or ""
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        body_html = "".join(f'<p class="body-copy">{format_inline(p)}</p>' for p in paragraphs)
        callout_html = (
            f'<div class="callout-strip"><p>{format_inline(callout)}</p></div>'
            if callout
            else ""
        )
        return f"""
        <main class="stage stage-step">
          <div class="frosted-pill"><span class="pill-dot"></span><span>{html.escape(pill_text.upper())}</span></div>
          <h2 class="slide-headline" style="font-size: {interior_headline_size(headline)}px;">{format_inline(headline)}</h2>
          <div class="copy-stack">{body_html}</div>
          {callout_html}
        </main>
        """

    if layout == "visual_metaphor":
        img_path = slide.get("image_path") or ""
        if not img_path:
            raise ValueError("visual_metaphor layout requires 'image_path'.")
        data_uri = image_to_data_uri(img_path, base_dir)
        ribbon = slide.get("ribbon") or slide.get("badge") or "THE REAL MECHANIC"
        headline = slide.get("headline") or ""
        body = slide.get("body") or ""
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        body_html = "".join(f'<p class="visual-body">{format_inline(p)}</p>' for p in paragraphs)
        return f"""
        <main class="stage stage-visual">
          <div class="visual-frame">
            <img class="visual-img" src="{data_uri}" alt="" />
          </div>
          <div class="lime-ribbon">
            <span class="ribbon-text">{html.escape(ribbon.upper())}</span>
            <span class="ribbon-dot"></span>
          </div>
          <h2 class="visual-headline">{format_inline(headline)}</h2>
          <div class="visual-copy-stack">{body_html}</div>
        </main>
        """

    if layout == "contrast_split":
        headline = slide.get("headline") or ""
        left_label = slide.get("left_label") or slide.get("top_label") or "OLD PLAYBOOK"
        left_text = slide.get("left_text") or slide.get("top_text") or ""
        right_label = slide.get("right_label") or slide.get("bottom_label") or "NEW REALITY"
        right_text = slide.get("right_text") or slide.get("bottom_text") or ""
        note = slide.get("note") or slide.get("callout") or ""
        note_html = f'<p class="contrast-note">{format_inline(note)}</p>' if note else ""
        return f"""
        <main class="stage stage-contrast">
          <h2 class="slide-headline" style="font-size: {interior_headline_size(headline)}px;">{format_inline(headline)}</h2>
          <div class="contrast-stack">
            <section class="contrast-card contrast-muted">
              <div class="card-tag">{html.escape(left_label.upper())}</div>
              <p class="card-copy">{format_inline(left_text)}</p>
            </section>
            <section class="contrast-card contrast-sharp">
              <div class="card-tag card-tag-accent">{html.escape(right_label.upper())}</div>
              <p class="card-copy card-copy-strong">{format_inline(right_text)}</p>
            </section>
          </div>
          {note_html}
        </main>
        """

    if layout == "lime_card":
        badge = slide.get("badge") or "CHECKLIST"
        headline = slide.get("headline") or ""
        points = slide.get("points") or []
        body = slide.get("body") or ""
        items_html = []
        for idx, pt in enumerate(points, start=1):
            title = str(pt.get("title") or "")
            detail = str(pt.get("detail") or "")
            items_html.append(
                f"""
                <div class="lc-item">
                  <div class="lc-num">{idx:02d}</div>
                  <div class="lc-text">
                    <div class="lc-title">{format_inline(title)}</div>
                    {f'<p class="lc-detail">{format_inline(detail)}</p>' if detail else ''}
                  </div>
                </div>
                """
            )
        body_html = f'<p class="lc-lead">{format_inline(body)}</p>' if body else ""
        return f"""
        <main class="stage stage-lime-card">
          <div class="lime-feature-card">
            <div class="lc-top">
              <span class="lc-badge">{html.escape(badge.upper())}</span>
              <span class="lc-corner-icon" aria-hidden="true">&#8599;</span>
            </div>
            <h2 class="lc-headline">{format_inline(headline)}</h2>
            {body_html}
            <div class="lc-list">{''.join(items_html)}</div>
          </div>
        </main>
        """

    if layout == "pill_stack":
        headline = slide.get("headline") or ""
        body = slide.get("body") or ""
        pills = slide.get("pills") or []
        pills_html = "".join(
            f'<div class="stack-pill"><span class="stack-pill-num">{i:02d}</span><span class="stack-pill-text">{format_inline(str(p))}</span></div>'
            for i, p in enumerate(pills, start=1)
        )
        body_html = f'<p class="body-copy pill-stack-sub">{format_inline(body)}</p>' if body else ""
        return f"""
        <main class="stage stage-pill-stack">
          <h2 class="slide-headline" style="font-size: {interior_headline_size(headline)}px;">{format_inline(headline)}</h2>
          {body_html}
          <div class="stack-pill-list">{pills_html}</div>
        </main>
        """

    if layout == "cta_close":
        eyebrow = slide.get("eyebrow") or "THE MENTAL MODEL"
        headline = slide.get("headline") or ""
        body = slide.get("body") or ""
        cta_primary = slide.get("cta_button") or "Save this · Follow @chalshubham"
        cta_sub = slide.get("cta_sub") or "New breakdown every day at 6 PM IST."
        h_size = 62 if len(strip_markup(headline)) <= 56 else 54
        return f"""
        <main class="stage stage-cta">
          <div class="cta-core">
            <div class="cta-quote-mark" aria-hidden="true">&ldquo;</div>
            <div class="cta-eyebrow">{html.escape(eyebrow.upper())}</div>
            <h2 class="cta-headline" style="font-size: {h_size}px;">{format_inline(headline)}</h2>
            {f'<p class="cta-body">{format_inline(body)}</p>' if body else ''}
          </div>
          <div class="cta-action-block">
            <div class="cta-lime-btn">
              <span>{html.escape(cta_primary)}</span>
              <span class="cta-arrow">&rarr;</span>
            </div>
            <p class="cta-sub">{format_inline(cta_sub)}</p>
          </div>
        </main>
        """

    raise ValueError(f"Unsupported slide layout '{layout}'. Valid layouts: {sorted(VALID_LAYOUTS)}")


def build_slide_html(
    slide: dict[str, Any],
    *,
    slide_index: int,
    total_slides: int,
    handle: str = "@chalshubham",
    default_kicker: str = "BUSINESS MECHANICS",
    base_dir: Path = REPO_ROOT,
    style_pack: str = "volt_lime",
) -> str:
    pack = STYLE_PACKS.get((style_pack or "volt_lime").lower(), STYLE_PACKS["volt_lime"])
    glow_rgb = pack["accent_glow_rgb"]
    layout = (slide.get("layout") or "step_pill").lower()
    default_theme = "dark" if (slide_index in {1, total_slides} or layout in {"cover_hook", "lime_card", "cta_close"}) else (
        "light" if slide_index % 2 == 0 else "dark"
    )
    theme = (slide.get("theme") or default_theme).lower()
    if theme not in {"dark", "light"}:
        theme = default_theme

    kicker = (slide.get("kicker") or default_kicker).upper()
    cur_str = f"{slide_index:02d}"
    tot_str = f"{total_slides:02d}"
    show_glow = theme == "dark" and layout in {"cover_hook", "cta_close", "step_pill"}

    swipe_badge = (
        '<span class="swipe-pill">SWIPE &rarr;</span>'
        if slide_index == 1
        else ""
    )

    stage_markup = render_stage_html(slide, base_dir=base_dir)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  :root {{
    --bg: {pack['dark_bg'] if theme == 'dark' else pack['light_bg']};
    --surface: {pack['dark_surface'] if theme == 'dark' else pack['light_surface']};
    --surface-invert: {pack['dark_surface_invert'] if theme == 'dark' else pack['dark_bg']};
    --ink: {'#F5F5F0' if theme == 'dark' else '#0A0B0A'};
    --ink-2: {'#B8BBB2' if theme == 'dark' else '#343732'};
    --muted: {'#7A7E76' if theme == 'dark' else '#666A62'};
    --rule: {pack['dark_rule'] if theme == 'dark' else pack['light_rule']};
    --grid-line: {'rgba(255, 255, 255, 0.032)' if theme == 'dark' else 'rgba(10, 11, 10, 0.04)'};
    --lime: {pack['accent']};
    --accent-ink: {pack['accent_ink']};
    --accent-ink-muted: {pack['accent_ink_muted']};
    --accent-rule: {pack['accent_rule']};
    --obsidian: {pack['dark_bg']};
    --mark-accent: {pack['accent']};
    --mark-primary: {'#F5F5F0' if theme == 'dark' else '#0A0B0A'};
    --mark-muted: {'#2D312A' if theme == 'dark' else '#C6C8BF'};
    --glass-bg: {'rgba(255, 255, 255, 0.07)' if theme == 'dark' else 'rgba(10, 11, 10, 0.06)'};
    --glass-border: {'rgba(255, 255, 255, 0.16)' if theme == 'dark' else 'rgba(10, 11, 10, 0.14)'};
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: var(--bg);
    color: var(--ink);
    font-family: 'Inter', 'Liberation Sans', sans-serif;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }}

  /* Architectural subtle background grid + optional accent ambient glow */
  .canvas {{
    width: 1080px;
    height: 1350px;
    position: relative;
    background-color: var(--bg);
    background-image:
      linear-gradient(to right, var(--grid-line) 1px, transparent 1px),
      linear-gradient(to bottom, var(--grid-line) 1px, transparent 1px);
    background-size: 90px 90px;
  }}

  .ambient-glow {{
    position: absolute;
    pointer-events: none;
    width: 680px;
    height: 680px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba({glow_rgb}, 0.16) 0%, rgba({glow_rgb}, 0.04) 42%, rgba({glow_rgb}, 0) 72%);
    top: {'-140px' if layout == 'cover_hook' else 'auto'};
    bottom: {'-180px' if layout == 'cta_close' else 'auto'};
    right: {'-160px' if layout in ('cover_hook', 'step_pill') else '190px'};
    {'top: 120px;' if layout == 'step_pill' else ''}
    z-index: 0;
  }}

  /* 2026 Instagram 3:4 profile-grid safe zone:
     92px sides (>= 70px min, comfortably clears ~34px/side crop)
     96px top/bottom (>= 90px min, top-right clear for native 1/7 badge) */
  .frame {{
    position: relative;
    z-index: 1;
    width: 1080px;
    height: 1350px;
    padding: 96px 92px 96px 92px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  /* Consistent Header Lockup */
  .top-bar {{
    display: flex;
    align-items: center;
    justify-content: flex-start;
    padding-bottom: 22px;
    border-bottom: 1.5px solid var(--rule);
    flex-shrink: 0;
  }}

  .kicker-wrap {{
    display: inline-flex;
    align-items: center;
    gap: 14px;
  }}

  .kicker-text {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 18px;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--muted);
  }}

  /* Inline Editorial Highlights (WCAG high-contrast on both themes) */
  .hl {{
    {'color: var(--lime);' if theme == 'dark' else 'background: var(--lime); color: var(--accent-ink); padding: 0 12px 3px 12px; border-radius: 6px; box-decoration-break: clone; -webkit-box-decoration-break: clone;'}
  }}

  .serif-em {{
    font-family: 'IBM Plex Serif', 'EB Garamond', Georgia, serif;
    font-style: italic;
    font-weight: 500;
  }}

  /* Main Stage */
  .stage {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 34px 0;
    min-height: 0;
  }}

  /* Frosted Glass Pill Badge */
  .frosted-pill {{
    display: inline-flex;
    align-items: center;
    align-self: flex-start;
    gap: 12px;
    padding: 11px 22px;
    border-radius: 999px;
    background: var(--glass-bg);
    border: 1.5px solid var(--glass-border);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 18px;
    font-weight: 500;
    letter-spacing: 0.13em;
    color: var(--ink);
    margin-bottom: 30px;
  }}

  .pill-dot {{
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--lime);
    box-shadow: 0 0 10px rgba({glow_rgb}, 0.7);
    flex-shrink: 0;
  }}

  /* Shared Interior Headline & Body */
  .slide-headline {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-weight: 800;
    letter-spacing: -0.034em;
    line-height: 1.07;
    color: var(--ink);
    margin-bottom: 34px;
    text-wrap: balance;
  }}

  .copy-stack {{
    display: flex;
    flex-direction: column;
    gap: 22px;
  }}

  .body-copy {{
    font-family: 'Inter', sans-serif;
    font-size: 31px;
    font-weight: 400;
    line-height: 1.46;
    letter-spacing: -0.01em;
    color: var(--ink-2);
    text-wrap: pretty;
  }}

  .body-copy strong {{
    color: var(--ink);
    font-weight: 700;
  }}

  /* === LAYOUT 1: COVER HOOK === */
  .stage-cover {{
    justify-content: center;
    gap: 34px;
  }}

  .stage-cover-with-img {{
    justify-content: center;
    gap: 36px;
  }}

  .cover-visual-wrap {{
    position: relative;
    width: 100%;
    height: 360px;
    border-radius: 22px;
    overflow: hidden;
    border: 1.5px solid var(--rule);
    background: #111310;
  }}

  .cover-visual {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}

  .cover-visual-fade {{
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(10,11,10,0.04) 40%, rgba(10,11,10,0.45) 100%);
    pointer-events: none;
  }}

  .cover-geo-anchor {{
    position: relative;
    width: 112px;
    height: 76px;
    margin-bottom: 6px;
  }}

  .geo-ring {{
    position: absolute;
    left: 0;
    top: 8px;
    width: 60px;
    height: 60px;
    border-radius: 50%;
    border: 3px solid var(--lime);
  }}

  .geo-tile {{
    position: absolute;
    border-radius: 6px;
  }}

  .geo-tile-a {{
    left: 44px;
    top: 4px;
    width: 30px;
    height: 30px;
    background: var(--lime);
  }}

  .geo-tile-b {{
    left: 74px;
    top: 34px;
    width: 22px;
    height: 22px;
    background: rgba(245, 245, 240, 0.2);
  }}

  .cover-copy {{
    display: flex;
    flex-direction: column;
  }}

  .cover-pill {{
    margin-bottom: 24px;
  }}

  .cover-headline {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-weight: 900;
    letter-spacing: -0.04em;
    line-height: 1.02;
    color: var(--ink);
    margin-bottom: 26px;
    text-wrap: balance;
  }}

  .cover-sub {{
    font-family: 'Inter', sans-serif;
    font-size: 30px;
    font-weight: 400;
    line-height: 1.42;
    color: var(--ink-2);
    max-width: 820px;
    text-wrap: pretty;
  }}

  /* === LAYOUT 2: STAT ROW === */
  .stat-rows {{
    display: flex;
    flex-direction: column;
  }}

  .stat-row-item {{
    display: flex;
    align-items: center;
    gap: 36px;
    padding: 32px 0;
    border-top: 1.5px solid var(--rule);
  }}

  .stat-row-item:last-child {{
    border-bottom: 1.5px solid var(--rule);
  }}

  .stat-row-val {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-weight: 900;
    letter-spacing: -0.045em;
    line-height: 1;
    min-width: 240px;
    flex-shrink: 0;
    {'color: var(--lime);' if theme == 'dark' else 'color: var(--obsidian);'}
  }}

  .stat-row-meta {{
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}

  .stat-row-label {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 28px;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.22;
    color: var(--ink);
  }}

  .stat-row-detail {{
    font-family: 'Inter', sans-serif;
    font-size: 24px;
    line-height: 1.4;
    color: var(--ink-2);
    text-wrap: pretty;
  }}

  .stat-note {{
    margin-top: 30px;
    display: inline-block;
    align-self: flex-start;
    padding: 12px 20px;
    border-radius: 10px;
    background: {'var(--surface)' if theme == 'dark' else 'var(--obsidian)'};
    color: {'var(--lime)' if theme == 'dark' else 'var(--lime)'};
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 19px;
    font-weight: 500;
    letter-spacing: 0.02em;
  }}

  /* === LAYOUT 3: STEP PILL === */
  .callout-strip {{
    position: relative;
    overflow: hidden;
    margin-top: 38px;
    padding: 26px 32px 26px 36px;
    border-radius: 16px;
    background: var(--surface);
    border: 1.5px solid var(--rule);
  }}

  .callout-strip::before {{
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 6px;
    background: var(--lime);
  }}

  .callout-strip p {{
    font-family: 'IBM Plex Serif', Georgia, serif;
    font-size: 27px;
    font-weight: 500;
    line-height: 1.42;
    color: var(--ink);
    text-wrap: pretty;
  }}

  /* === LAYOUT 4: VISUAL METAPHOR === */
  .stage-visual {{
    justify-content: center;
  }}

  .visual-frame {{
    width: 100%;
    height: 455px;
    border-radius: 22px;
    overflow: hidden;
    border: 1.5px solid var(--rule);
    background: #111310;
    margin-bottom: 22px;
  }}

  .visual-img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}

  .lime-ribbon {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--lime);
    color: var(--accent-ink);
    padding: 13px 22px;
    border-radius: 10px;
    margin-bottom: 28px;
  }}

  .ribbon-text {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 18px;
    font-weight: 500;
    letter-spacing: 0.12em;
  }}

  .ribbon-dot {{
    width: 10px;
    height: 10px;
    border-radius: 2px;
    background: var(--accent-ink);
  }}

  .visual-headline {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 52px;
    font-weight: 800;
    letter-spacing: -0.034em;
    line-height: 1.07;
    color: var(--ink);
    margin-bottom: 18px;
    text-wrap: balance;
  }}

  .visual-body {{
    font-family: 'Inter', sans-serif;
    font-size: 28px;
    line-height: 1.44;
    color: var(--ink-2);
    text-wrap: pretty;
  }}

  /* === LAYOUT 5: CONTRAST SPLIT === */
  .contrast-stack {{
    display: flex;
    flex-direction: column;
    gap: 24px;
  }}

  .contrast-card {{
    position: relative;
    overflow: hidden;
    padding: 32px 36px;
    border-radius: 20px;
    border: 1.5px solid var(--rule);
  }}

  .contrast-muted {{
    background: var(--surface);
  }}

  .contrast-sharp {{
    background: var(--surface-invert);
    border-color: {f'rgba({glow_rgb}, 0.38)' if theme == 'dark' else pack['dark_bg']};
    padding-left: 40px;
  }}

  .contrast-sharp::before {{
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 6px;
    background: var(--lime);
  }}

  .card-tag {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 17px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: var(--muted);
    margin-bottom: 14px;
  }}

  .card-tag-accent {{
    color: var(--lime);
  }}

  .card-copy {{
    font-family: 'Inter', sans-serif;
    font-size: 29px;
    line-height: 1.42;
    color: var(--ink-2);
    text-wrap: pretty;
  }}

  .card-copy-strong {{
    color: #F5F5F0;
    font-weight: 500;
  }}

  .contrast-note {{
    margin-top: 26px;
    font-family: 'IBM Plex Serif', Georgia, serif;
    font-style: italic;
    font-size: 25px;
    line-height: 1.42;
    color: var(--muted);
    text-wrap: pretty;
  }}

  /* === LAYOUT 6: VOLT LIME FEATURE CARD (inspired by 1000113928 slide 2) === */
  .stage-lime-card {{
    justify-content: center;
  }}

  .lime-feature-card {{
    background: var(--lime);
    color: var(--accent-ink);
    border-radius: 28px;
    padding: 46px 46px 42px 46px;
  }}

  .lc-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
  }}

  .lc-badge {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 18px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: var(--accent-ink-muted);
  }}

  .lc-corner-icon {{
    width: 46px;
    height: 46px;
    border-radius: 50%;
    background: var(--obsidian);
    color: var(--lime);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    font-weight: 700;
  }}

  .lc-headline {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 52px;
    font-weight: 900;
    letter-spacing: -0.038em;
    line-height: 1.05;
    color: var(--accent-ink);
    margin-bottom: 28px;
    text-wrap: balance;
  }}

  .lc-lead {{
    font-family: 'Inter', sans-serif;
    font-size: 26px;
    line-height: 1.42;
    color: var(--accent-ink-muted);
    margin-bottom: 26px;
  }}

  .lc-list {{
    display: flex;
    flex-direction: column;
  }}

  .lc-item {{
    display: flex;
    align-items: flex-start;
    gap: 22px;
    padding: 22px 0;
    border-top: 1.5px solid var(--accent-rule);
  }}

  .lc-num {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 22px;
    font-weight: 500;
    background: var(--obsidian);
    color: var(--lime);
    padding: 4px 10px;
    border-radius: 6px;
    line-height: 1.2;
    flex-shrink: 0;
    margin-top: 2px;
  }}

  .lc-title {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.2;
    color: var(--accent-ink);
    margin-bottom: 6px;
  }}

  .lc-detail {{
    font-family: 'Inter', sans-serif;
    font-size: 24px;
    line-height: 1.38;
    color: var(--accent-ink-muted);
    text-wrap: pretty;
  }}

  /* === LAYOUT 7: PILL STACK === */
  .pill-stack-sub {{
    margin-top: -16px;
    margin-bottom: 32px;
  }}

  .stack-pill-list {{
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}

  .stack-pill {{
    display: flex;
    align-items: center;
    gap: 20px;
    background: var(--lime);
    color: var(--accent-ink);
    padding: 22px 28px;
    border-radius: 14px;
  }}

  .stack-pill-num {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 20px;
    font-weight: 500;
    opacity: 0.72;
  }}

  .stack-pill-text {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 28px;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.25;
  }}

  /* === LAYOUT 8: CTA CLOSE === */
  .stage-cta {{
    justify-content: center;
    gap: 54px;
  }}

  .cta-quote-mark {{
    font-family: 'Inter Display', sans-serif;
    font-size: 112px;
    font-weight: 900;
    line-height: 0.72;
    color: var(--lime);
    margin-bottom: 18px;
  }}

  .cta-eyebrow {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 18px;
    letter-spacing: 0.14em;
    color: var(--muted);
    margin-bottom: 18px;
  }}

  .cta-headline {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-weight: 900;
    letter-spacing: -0.036em;
    line-height: 1.06;
    color: var(--ink);
    margin-bottom: 24px;
    text-wrap: balance;
  }}

  .cta-body {{
    font-family: 'Inter', sans-serif;
    font-size: 29px;
    line-height: 1.46;
    color: var(--ink-2);
    text-wrap: pretty;
  }}

  .cta-action-block {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 18px;
  }}

  .cta-lime-btn {{
    display: inline-flex;
    align-items: center;
    gap: 18px;
    background: var(--lime);
    color: var(--accent-ink);
    padding: 20px 32px;
    border-radius: 999px;
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 25px;
    font-weight: 800;
    letter-spacing: -0.015em;
  }}

  .cta-arrow {{
    font-size: 26px;
    line-height: 1;
  }}

  .cta-sub {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 18px;
    letter-spacing: 0.06em;
    color: var(--muted);
  }}

  /* Consistent Footer Lockup */
  .bottom-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 22px;
    border-top: 1.5px solid var(--rule);
    flex-shrink: 0;
  }}

  .handle {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 20px;
    font-weight: 500;
    letter-spacing: 0.04em;
    color: var(--ink);
  }}

  .bottom-right {{
    display: flex;
    align-items: center;
    gap: 18px;
  }}

  .swipe-pill {{
    background: var(--lime);
    color: var(--accent-ink);
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 16px;
    font-weight: 500;
    letter-spacing: 0.12em;
    padding: 6px 14px;
    border-radius: 999px;
  }}

  .counter {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 19px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: var(--muted);
  }}

  .counter strong {{
    color: var(--ink);
    font-weight: 500;
  }}
</style>
</head>
<body>
  <div class="canvas">
    {'<div class="ambient-glow"></div>' if show_glow else ''}
    <div class="frame" id="slide-frame">
      <header class="top-bar">
        <div class="kicker-wrap">
          {brand_mark_svg(22)}
          <span class="kicker-text">{html.escape(kicker)}</span>
        </div>
      </header>
      {stage_markup}
      <footer class="bottom-bar">
        <div class="handle">{html.escape(handle)}</div>
        <div class="bottom-right">
          {swipe_badge}
          <div class="counter"><strong>{cur_str}</strong> / {tot_str}</div>
        </div>
      </footer>
    </div>
  </div>
</body>
</html>
"""


def render_carousel(
    carousel_spec: dict[str, Any],
    output_dir: Path,
    *,
    config: dict[str, Any] | None = None,
    base_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """
    Render all slides into standard baseline RGB 1080x1350 JPEGs.
    Enforces 2026 profile-grid safe margins (>=70px sides, >=90px top/bottom)
    and zero text overflow.
    """
    cfg = config or load_config()
    render_cfg = cfg.get("rendering") or {}
    width = int(render_cfg.get("width", 1080))
    height = int(render_cfg.get("height", 1350))
    jpeg_quality = int(render_cfg.get("jpeg_quality", 94))
    safe_x = int(render_cfg.get("safe_margin_x", 70))
    safe_y = int(render_cfg.get("safe_margin_y", 90))
    chrome_exe = render_cfg.get("chrome_executable") or "/usr/bin/google-chrome"
    handle = str(cfg.get("handle") or "@chalshubham")
    pillar = str(carousel_spec.get("pillar") or "BUSINESS MECHANICS")
    resolve_root = base_dir or REPO_ROOT

    slides = carousel_spec.get("slides") or []
    if not (2 <= len(slides) <= 20):
        raise ValueError(f"Carousel must have between 2 and 20 slides (got {len(slides)}).")

    output_dir.mkdir(parents=True, exist_ok=True)
    rendered_meta: list[dict[str, Any]] = []

    launch_kwargs: dict[str, Any] = {"headless": True}
    if Path(chrome_exe).exists():
        launch_kwargs["executable_path"] = chrome_exe

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        try:
            for idx, slide in enumerate(slides, start=1):
                slide_html = build_slide_html(
                    slide,
                    slide_index=idx,
                    total_slides=len(slides),
                    handle=handle,
                    default_kicker=pillar,
                    base_dir=resolve_root,
                    style_pack=str(carousel_spec.get("style_pack") or "volt_lime"),
                )
                page.set_content(slide_html, wait_until="load")
                page.evaluate("() => document.fonts.ready")

                metrics = page.evaluate(
                    """() => {
                        const frame = document.getElementById('slide-frame');
                        const stage = frame.querySelector('.stage');
                        const nodes = frame.querySelectorAll('h1, h2, p, .kicker-text, .counter, .handle, .frosted-pill, .lime-feature-card, .visual-frame, .cta-lime-btn, .contrast-card, .stat-row-item');
                        let minLeft = 99999, maxRight = 0, minTop = 99999, maxBottom = 0;
                        for (const el of nodes) {
                            const r = el.getBoundingClientRect();
                            if (r.width === 0 && r.height === 0) continue;
                            minLeft = Math.min(minLeft, r.left);
                            maxRight = Math.max(maxRight, r.right);
                            minTop = Math.min(minTop, r.top);
                            maxBottom = Math.max(maxBottom, r.bottom);
                        }
                        return {
                            scrollWidth: frame.scrollWidth,
                            scrollHeight: frame.scrollHeight,
                            stageOverflow: stage ? (stage.scrollHeight > stage.clientHeight + 2) : false,
                            minLeft, maxRight, minTop, maxBottom
                        };
                    }"""
                )

                if metrics["scrollHeight"] > height + 1 or metrics["scrollWidth"] > width + 1 or metrics["stageOverflow"]:
                    raise RuntimeError(f"Slide {idx} overflowed 1080x1350 frame: {metrics}")
                if (
                    metrics["minLeft"] < safe_x
                    or metrics["maxRight"] > (width - safe_x)
                    or metrics["minTop"] < safe_y
                    or metrics["maxBottom"] > (height - safe_y)
                ):
                    raise RuntimeError(
                        f"Slide {idx} violated 2026 safe margins (x>={safe_x}, y>={safe_y}): {metrics}"
                    )

                png_bytes = page.screenshot(type="png", full_page=False)
                out_path = output_dir / f"slide_{idx:02d}.jpg"

                with Image.open(io.BytesIO(png_bytes)) as img:
                    rgb = img.convert("RGB")
                    if rgb.size != (width, height):
                        raise RuntimeError(f"Expected {width}x{height}, got {rgb.size}")
                    rgb.save(
                        out_path,
                        format="JPEG",
                        quality=jpeg_quality,
                        subsampling=0,
                        optimize=True,
                        progressive=False,
                    )

                size_bytes = out_path.stat().st_size
                if size_bytes > MAX_JPEG_BYTES:
                    raise RuntimeError(f"Slide {idx} JPEG exceeds 8 MB ({size_bytes} bytes)")

                rendered_meta.append(
                    {
                        "index": idx,
                        "path": str(out_path),
                        "width": width,
                        "height": height,
                        "bytes": size_bytes,
                        "body_words": count_slide_body_words(slide),
                        "bounds": {
                            "min_left": round(metrics["minLeft"], 1),
                            "max_right": round(metrics["maxRight"], 1),
                            "min_top": round(metrics["minTop"], 1),
                            "max_bottom": round(metrics["maxBottom"], 1),
                        },
                    }
                )
        finally:
            browser.close()

    return rendered_meta


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render an Option A @chalshubham carousel spec to 1080x1350 JPEGs.")
    parser.add_argument("spec_json")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH))
    parser.add_argument("--base-dir", default=str(REPO_ROOT))
    args = parser.parse_args(argv)

    spec = json.loads(Path(args.spec_json).read_text(encoding="utf-8"))
    cfg = load_config(Path(args.config))
    rendered = render_carousel(spec, Path(args.out_dir), config=cfg, base_dir=Path(args.base_dir))
    print(json.dumps({"ok": True, "slides": rendered}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
