#!/usr/bin/env python3
"""
Minimalist high-contrast editorial magazine slide renderer for @chalshubham.

Renders carousel slide specifications (HTML/CSS) via headless Chromium (Playwright)
and converts them to standard baseline RGB 1080x1350 JPEGs validated for
Instagram's Content Publishing API and UI safe margins.
"""

from __future__ import annotations

import argparse
import html
import io
import json
import re
import sys
from pathlib import Path
from typing import Any

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = REPO_ROOT / "config.json"

SAFE_LEFT = 84
SAFE_RIGHT = 996
SAFE_TOP = 92
SAFE_BOTTOM = 1258
MAX_JPEG_BYTES = 8 * 1024 * 1024  # Instagram Graph API 8 MB limit


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def smart_quotes(text: str) -> str:
    """Convert straight ASCII quotes/apostrophes to typographic editorial quotes."""
    # Double quotes: opening after start/space/opening punctuation/em-dash, closing otherwise
    text = re.sub(r'(^|[\s(\[{—–-])"', "\\1\u201c", text)
    text = text.replace('"', "\u201d")
    # Apostrophes / single quotes
    text = re.sub(r"(^|[\s(\[{—–-])'", "\\1\u2018", text)
    text = text.replace("'", "\u2019")
    return text


def format_inline(text: str) -> str:
    """
    Convert straight quotes to editorial quotes, escape HTML safely, then support:
      **bold**  -> <strong>bold</strong>
      *accent*  -> <span class="accent">accent</span>
      _italic_  -> <em class="serif-em">italic</em>
      \\n        -> <br>
    """
    escaped = html.escape(smart_quotes(text or ""))
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r'<span class="accent">\1</span>', escaped)
    escaped = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r'<em class="serif-em">\1</em>', escaped)
    escaped = escaped.replace("\n", "<br>")
    return escaped


def cover_headline_size(headline: str) -> int:
    plain = re.sub(r"[*_]", "", headline or "").strip()
    n = len(plain)
    if n <= 36:
        return 94
    if n <= 60:
        return 84
    if n <= 78:
        return 74
    return 66


def interior_headline_size(headline: str) -> int:
    plain = re.sub(r"[*_]", "", headline or "").strip()
    n = len(plain)
    if n <= 36:
        return 60
    if n <= 60:
        return 54
    return 48


def render_body_html(slide: dict[str, Any]) -> str:
    layout = (slide.get("layout") or "thesis").lower()

    if layout == "cover":
        headline = slide.get("headline") or ""
        subtitle = slide.get("subtitle") or slide.get("body") or ""
        h_size = cover_headline_size(headline)
        sub_html = (
            f'<p class="cover-sub">{format_inline(subtitle)}</p>'
            if subtitle
            else ""
        )
        return f"""
        <main class="stage stage-cover">
          <div class="cover-block">
            <div class="accent-bar"></div>
            <h1 class="cover-headline" style="font-size: {h_size}px;">{format_inline(headline)}</h1>
            {sub_html}
          </div>
        </main>
        """

    if layout == "stat":
        stat_value = slide.get("stat_value") or ""
        stat_label = slide.get("stat_label") or ""
        headline = slide.get("headline") or ""
        body = slide.get("body") or ""
        callout = slide.get("callout") or ""
        stat_len = len(re.sub(r"[*_]", "", stat_value))
        stat_size = 136 if stat_len <= 6 else (112 if stat_len <= 10 else 88)
        callout_html = (
            f'<div class="callout"><p>{format_inline(callout)}</p></div>'
            if callout
            else ""
        )
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        body_html = "".join(f'<p class="body-copy">{format_inline(p)}</p>' for p in paragraphs)
        return f"""
        <main class="stage stage-stat">
          <div class="stat-hero">
            <div class="stat-number" style="font-size: {stat_size}px;">{format_inline(stat_value)}</div>
            <div class="stat-label">{format_inline(stat_label)}</div>
          </div>
          <div class="rule-mid"></div>
          <h2 class="slide-headline" style="font-size: {interior_headline_size(headline)}px;">{format_inline(headline)}</h2>
          <div class="copy-stack">{body_html}</div>
          {callout_html}
        </main>
        """

    if layout == "contrast":
        headline = slide.get("headline") or ""
        top_label = slide.get("left_label") or slide.get("top_label") or "SURFACE STORY"
        top_text = slide.get("left_text") or slide.get("top_text") or ""
        bottom_label = slide.get("right_label") or slide.get("bottom_label") or "ACTUAL MECHANIC"
        bottom_text = slide.get("right_text") or slide.get("bottom_text") or ""
        note = slide.get("callout") or ""
        note_html = f'<p class="contrast-note">{format_inline(note)}</p>' if note else ""
        return f"""
        <main class="stage stage-contrast">
          <h2 class="slide-headline" style="font-size: {interior_headline_size(headline)}px;">{format_inline(headline)}</h2>
          <div class="contrast-stack">
            <section class="contrast-card contrast-muted">
              <div class="card-label">{format_inline(top_label)}</div>
              <p class="card-copy">{format_inline(top_text)}</p>
            </section>
            <section class="contrast-card contrast-sharp">
              <div class="card-label card-label-accent">{format_inline(bottom_label)}</div>
              <p class="card-copy card-copy-strong">{format_inline(bottom_text)}</p>
            </section>
          </div>
          {note_html}
        </main>
        """

    if layout == "framework":
        headline = slide.get("headline") or ""
        points = slide.get("points") or []
        items_html = []
        for idx, pt in enumerate(points, start=1):
            num = f"{idx:02d}"
            title = pt.get("title") or ""
            detail = pt.get("detail") or ""
            items_html.append(
                f"""
                <div class="fw-item">
                  <div class="fw-num">{num}</div>
                  <div class="fw-content">
                    <div class="fw-title">{format_inline(title)}</div>
                    <p class="fw-detail">{format_inline(detail)}</p>
                  </div>
                </div>
                """
            )
        return f"""
        <main class="stage stage-framework">
          <h2 class="slide-headline" style="font-size: {interior_headline_size(headline)}px;">{format_inline(headline)}</h2>
          <div class="fw-list">{''.join(items_html)}</div>
        </main>
        """

    if layout == "takeaway":
        eyebrow = slide.get("eyebrow") or "THE MENTAL MODEL"
        headline = slide.get("headline") or ""
        body = slide.get("body") or ""
        cta = slide.get("cta") or "Save this for reference. Share it with someone who notices incentives."
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        body_html = "".join(f'<p class="takeaway-body">{format_inline(p)}</p>' for p in paragraphs)
        h_size = 64 if len(re.sub(r"[*_]", "", headline)) <= 58 else 54
        return f"""
        <main class="stage stage-takeaway">
          <div class="takeaway-core">
            <div class="accent-bar"></div>
            <div class="takeaway-eyebrow">{format_inline(eyebrow)}</div>
            <h2 class="takeaway-headline" style="font-size: {h_size}px;">{format_inline(headline)}</h2>
            {body_html}
          </div>
          <div class="cta-strip">
            <p class="cta-text">{format_inline(cta)}</p>
          </div>
        </main>
        """

    # Default: "thesis"
    headline = slide.get("headline") or ""
    body = slide.get("body") or ""
    callout = slide.get("callout") or ""
    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
    body_html = "".join(f'<p class="body-copy">{format_inline(p)}</p>' for p in paragraphs)
    callout_html = (
        f'<div class="callout"><p>{format_inline(callout)}</p></div>'
        if callout
        else ""
    )
    return f"""
    <main class="stage stage-thesis">
      <h2 class="slide-headline" style="font-size: {interior_headline_size(headline)}px;">{format_inline(headline)}</h2>
      <div class="copy-stack">{body_html}</div>
      {callout_html}
    </main>
    """


def build_slide_html(
    slide: dict[str, Any],
    *,
    slide_index: int,
    total_slides: int,
    handle: str = "@chalshubham",
    default_kicker: str = "",
) -> str:
    theme = (slide.get("theme") or ("dark" if slide_index in {1, total_slides} else "light")).lower()
    if theme not in {"dark", "light"}:
        theme = "light"

    kicker = (slide.get("kicker") or default_kicker or "EDITORIAL").upper()
    counter_cur = f"{slide_index:02d}"
    counter_tot = f"{total_slides:02d}"
    swipe_hint = (
        '<span class="swipe-hint">SWIPE &rarr;</span>'
        if slide_index == 1
        else ""
    )

    body_markup = render_body_html(slide)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  :root {{
    --bg: {'#0E0E0D' if theme == 'dark' else '#F5F2EA'};
    --ink: {'#F5F2EA' if theme == 'dark' else '#111110'};
    --ink-2: {'#CFCAC0' if theme == 'dark' else '#36342F'};
    --muted: {'#888378' if theme == 'dark' else '#706B61'};
    --rule: {'#282724' if theme == 'dark' else '#D5CFC3'};
    --accent: {'#E24A33' if theme == 'dark' else '#C43824'};
    --surface: {'#181816' if theme == 'dark' else '#EAE5D9'};
    --surface-strong: {'#1D1C19' if theme == 'dark' else '#FFFFFF'};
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

  /* Strict Instagram UI safe margins: top 104px (clears native 1/7 top-right badge),
     sides 96px (clears edge UI), bottom 108px (clears dots & caption bar). */
  .frame {{
    width: 1080px;
    height: 1350px;
    padding: 104px 96px 108px 96px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
  }}

  /* Top Editorial Chrome (right side intentionally open for IG native 1/N pill) */
  .top-bar {{
    display: flex;
    align-items: center;
    justify-content: flex-start;
    padding-bottom: 24px;
    border-bottom: 1.5px solid var(--rule);
    flex-shrink: 0;
  }}

  .kicker {{
    display: inline-flex;
    align-items: center;
    gap: 14px;
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 19px;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--muted);
  }}

  .kicker-dot {{
    width: 9px;
    height: 9px;
    background: var(--accent);
    display: inline-block;
    flex-shrink: 0;
  }}

  /* Main Stage */
  .stage {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 44px 0;
    min-height: 0;
  }}

  .accent {{
    color: var(--accent);
  }}

  .serif-em {{
    font-family: 'IBM Plex Serif', 'EB Garamond', Georgia, serif;
    font-style: italic;
    font-weight: 500;
  }}

  .accent-bar {{
    width: 72px;
    height: 5px;
    background: var(--accent);
    margin-bottom: 34px;
  }}

  /* Cover Layout (centered squarely inside 1:1 and 4:5 grid crop zone) */
  .stage-cover {{
    justify-content: center;
  }}

  .cover-block {{
    display: flex;
    flex-direction: column;
  }}

  .cover-headline {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-weight: 900;
    letter-spacing: -0.036em;
    line-height: 1.03;
    color: var(--ink);
    margin-bottom: 38px;
    text-wrap: balance;
  }}

  .cover-sub {{
    font-family: 'IBM Plex Serif', Georgia, serif;
    font-size: 32px;
    font-weight: 400;
    line-height: 1.45;
    color: var(--ink-2);
    max-width: 820px;
    text-wrap: pretty;
  }}

  /* Shared Interior Typography */
  .slide-headline {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-weight: 800;
    letter-spacing: -0.028em;
    line-height: 1.09;
    color: var(--ink);
    margin-bottom: 38px;
    text-wrap: balance;
  }}

  .copy-stack {{
    display: flex;
    flex-direction: column;
    gap: 26px;
  }}

  .body-copy {{
    font-family: 'Inter', sans-serif;
    font-size: 31px;
    font-weight: 400;
    line-height: 1.5;
    letter-spacing: -0.008em;
    color: var(--ink-2);
    text-wrap: pretty;
  }}

  .body-copy strong {{
    color: var(--ink);
    font-weight: 700;
  }}

  .callout {{
    margin-top: 42px;
    padding: 28px 32px;
    background: var(--surface);
    border-left: 5px solid var(--accent);
  }}

  .callout p {{
    font-family: 'IBM Plex Serif', Georgia, serif;
    font-size: 27px;
    font-weight: 500;
    line-height: 1.45;
    color: var(--ink);
    text-wrap: pretty;
  }}

  /* Stat Layout */
  .stage-stat {{
    justify-content: center;
  }}

  .stat-hero {{
    margin-bottom: 30px;
  }}

  .stat-number {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-weight: 900;
    letter-spacing: -0.045em;
    line-height: 0.96;
    color: var(--accent);
    margin-bottom: 14px;
  }}

  .stat-label {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 21px;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
  }}

  .rule-mid {{
    width: 100%;
    height: 1.5px;
    background: var(--rule);
    margin: 8px 0 34px 0;
  }}

  /* Contrast Layout */
  .contrast-stack {{
    display: flex;
    flex-direction: column;
    gap: 24px;
  }}

  .contrast-card {{
    padding: 32px 34px;
    border: 1.5px solid var(--rule);
  }}

  .contrast-muted {{
    background: transparent;
  }}

  .contrast-sharp {{
    background: var(--surface);
    border-color: var(--rule);
    border-left: 5px solid var(--accent);
  }}

  .card-label {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 18px;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 14px;
  }}

  .card-label-accent {{
    color: var(--accent);
  }}

  .card-copy {{
    font-family: 'Inter', sans-serif;
    font-size: 29px;
    line-height: 1.44;
    color: var(--ink-2);
    text-wrap: pretty;
  }}

  .card-copy-strong {{
    color: var(--ink);
    font-weight: 500;
  }}

  .contrast-note {{
    margin-top: 28px;
    font-family: 'IBM Plex Serif', Georgia, serif;
    font-style: italic;
    font-size: 26px;
    line-height: 1.45;
    color: var(--muted);
    text-wrap: pretty;
  }}

  /* Framework Layout */
  .fw-list {{
    display: flex;
    flex-direction: column;
  }}

  .fw-item {{
    display: flex;
    align-items: flex-start;
    gap: 28px;
    padding: 28px 0;
    border-top: 1.5px solid var(--rule);
  }}

  .fw-item:last-child {{
    border-bottom: 1.5px solid var(--rule);
  }}

  .fw-num {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 26px;
    font-weight: 500;
    color: var(--accent);
    line-height: 1.3;
    min-width: 44px;
    flex-shrink: 0;
  }}

  .fw-title {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 31px;
    font-weight: 700;
    letter-spacing: -0.018em;
    line-height: 1.25;
    color: var(--ink);
    margin-bottom: 10px;
  }}

  .fw-detail {{
    font-family: 'Inter', sans-serif;
    font-size: 26px;
    line-height: 1.45;
    color: var(--ink-2);
    text-wrap: pretty;
  }}

  /* Takeaway Layout */
  .stage-takeaway {{
    justify-content: center;
    gap: 64px;
    padding: 44px 0;
  }}

  .takeaway-eyebrow {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 19px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 22px;
  }}

  .takeaway-headline {{
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.09;
    color: var(--ink);
    margin-bottom: 32px;
    text-wrap: balance;
  }}

  .takeaway-body {{
    font-family: 'IBM Plex Serif', Georgia, serif;
    font-size: 31px;
    line-height: 1.48;
    color: var(--ink-2);
    margin-bottom: 12px;
    text-wrap: pretty;
  }}

  .cta-strip {{
    padding-top: 28px;
    border-top: 1.5px solid var(--rule);
  }}

  .cta-text {{
    font-family: 'Inter', sans-serif;
    font-size: 24px;
    font-weight: 500;
    line-height: 1.48;
    color: var(--muted);
    text-wrap: pretty;
  }}

  /* Bottom Editorial Chrome */
  .bottom-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 24px;
    border-top: 1.5px solid var(--rule);
    flex-shrink: 0;
  }}

  .bottom-left {{
    display: flex;
    align-items: center;
    gap: 28px;
  }}

  .counter {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 20px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: var(--muted);
  }}

  .counter strong {{
    color: var(--ink);
    font-weight: 500;
  }}

  .swipe-hint {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 18px;
    letter-spacing: 0.14em;
    color: var(--accent);
  }}

  .handle {{
    font-family: 'DM Mono', 'IBM Plex Mono', monospace;
    font-size: 20px;
    font-weight: 400;
    letter-spacing: 0.04em;
    color: var(--muted);
  }}
</style>
</head>
<body>
  <div class="frame" id="slide-frame">
    <header class="top-bar">
      <div class="kicker">
        <span class="kicker-dot"></span>
        <span>{html.escape(kicker)}</span>
      </div>
    </header>
    {body_markup}
    <footer class="bottom-bar">
      <div class="bottom-left">
        <div class="counter"><strong>{counter_cur}</strong> / {counter_tot}</div>
        {swipe_hint}
      </div>
      <div class="handle">{html.escape(handle)}</div>
    </footer>
  </div>
</body>
</html>
"""


def render_carousel(
    carousel_spec: dict[str, Any],
    output_dir: Path,
    *,
    config: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """
    Render all slides of a carousel spec into standard baseline RGB 1080x1350 JPEGs.
    Validates safe-margin bounds and absence of overflow on every slide.
    """
    cfg = config or load_config()
    render_cfg = cfg.get("rendering") or {}
    width = int(render_cfg.get("width", 1080))
    height = int(render_cfg.get("height", 1350))
    jpeg_quality = int(render_cfg.get("jpeg_quality", 94))
    chrome_exe = render_cfg.get("chrome_executable") or "/usr/bin/google-chrome"
    handle = str(cfg.get("handle") or "@chalshubham")
    pillar = str(carousel_spec.get("pillar") or "EDITORIAL")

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
                )
                page.set_content(slide_html, wait_until="load")
                page.evaluate("() => document.fonts.ready")

                # Overflow & safe-margin check inside Chromium
                metrics = page.evaluate(
                    """() => {
                        const frame = document.getElementById('slide-frame');
                        const stage = frame.querySelector('.stage');
                        const textNodes = frame.querySelectorAll('h1, h2, p, .kicker, .counter, .handle, .fw-title, .stat-number, .stat-label');
                        let minLeft = 99999, maxRight = 0, minTop = 99999, maxBottom = 0;
                        for (const el of textNodes) {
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
                    raise RuntimeError(
                        f"Slide {idx} overflowed 1080x1350 frame: {metrics}. Shorten copy slightly."
                    )
                if (
                    metrics["minLeft"] < SAFE_LEFT
                    or metrics["maxRight"] > SAFE_RIGHT
                    or metrics["minTop"] < SAFE_TOP
                    or metrics["maxBottom"] > SAFE_BOTTOM
                ):
                    raise RuntimeError(
                        f"Slide {idx} violated Instagram safe margins: {metrics}"
                    )

                png_bytes = page.screenshot(type="png", full_page=False)
                out_path = output_dir / f"slide_{idx:02d}.jpg"

                # Convert to standard baseline RGB JPEG (Instagram API compliant)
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
    parser = argparse.ArgumentParser(description="Render an editorial Instagram carousel spec JSON to 1080x1350 JPEGs.")
    parser.add_argument("spec_json", help="Path to carousel JSON specification")
    parser.add_argument("--out-dir", required=True, help="Output directory for slide_01.jpg ... slide_NN.jpg")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH), help="Path to config.json")
    args = parser.parse_args(argv)

    spec = json.loads(Path(args.spec_json).read_text(encoding="utf-8"))
    cfg = load_config(Path(args.config))
    rendered = render_carousel(spec, Path(args.out_dir), config=cfg)
    print(json.dumps({"ok": True, "slides": rendered}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
