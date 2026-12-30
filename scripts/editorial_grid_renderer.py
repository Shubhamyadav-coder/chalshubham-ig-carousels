#!/usr/bin/env python3
"""
Graph-Paper Marker-Highlight Editorial Explainer Renderer (`editorial_grid_v1`) for @chalshubham.

Replicates the signature notebook-editorial aesthetic of `@chalshubham`'s high-retention AI & Tech
explainer carousels natively via Playwright HTML/CSS + inline SVG painterly marker strokes:
  - Warm cream graph-paper canvas (#F6F7F1) with 60px square notebook grid (#E6E6DF) & subtle matte grain
  - High-contrast display serif headlines (Fraunces / Playfair Display) paired with Newsreader italic
    eyebrows, Plus Jakarta Sans / Inter clean UI copy, and Patrick Hand / Caveat margin notes
  - Authentic two-pass painterly green (#39BD51 / #68C774) and red (#EF3A39 / #EA5E5C) highlighter
    sweeps, hand-drawn brush underlines, red ink X cross-outs, tilted distressed rubber stamps,
    curved charcoal/green arrows, and tangled-scribble-to-green-arrow CTA lockups
  - Crisp macOS-style window cards (#FFFFFF body + #EFF0EB header bar + soft layered drop shadow)
  - Dark bottom takeaway pill (#161614) and `01 / N` + `Swipe →` / `@chalshubham` footer

Inline text markup supported inside headlines, cards, and callouts:
  - `[[g:text]]`   -> soft painterly green highlighter sweep (body slides)
  - `[[r:text]]`   -> soft painterly red highlighter sweep (body slides)
  - `[[gb:text]]`  -> vivid painterly green highlighter sweep (covers / banners)
  - `[[rb:text]]`  -> vivid painterly red highlighter sweep (covers / banners)
  - `[[x:text]]`   -> red hand-drawn X crossing out a word
  - `[[ug:text]]`  -> hand-drawn green marker underline
  - `[[ur:text]]`  -> hand-drawn red double marker underline

Supported slide archetypes (`type` field in spec JSON):
  1. `cover_vs`       - Bold green vs red highlighted comparison cover + italic `vs` + punchline
  2. `cover_card`     - Left-aligned editorial serif cover + optional prop cutout + bottom teaser card
  3. `cover_marker`   - Playful hand-lettered marker cover + optional prop cutout
  4. `two_col_cards`  - Two-column comparison with underlined headers, optional prop, and window cards
  5. `anatomy_list`   - Single wide window card with numbered rows, check/cross icons & status pills
  6. `checklist_vs`   - Side-by-side marker-banner column checklist comparison
  7. `stacked_flow`   - Two stacked window cards connected by curved left ink arrow + optional stamp/prop
  8. `grid_steps`     - Wide window card with 2x2 numbered visual process tiles + curved arrows + stamp
  9. `bar_chart`      - Window card with painted horizontal probability/comparison bars + handwritten note
  10. `cta_scroll`    - Giant stacked CTA headline + optional top-right prop + scribble arrow + CTA card

Renders 1080x1350 baseline RGB JPEGs (< 8 MB, progressive=False) with automated overflow and
zero em-dash / en-dash verification, plus optional `linkedin_carousel.pdf` generation.
"""

from __future__ import annotations

import argparse
import base64
import html as html_lib
import io
import json
import mimetypes
import re
import urllib.parse
from pathlib import Path
from typing import Any

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
CHROME_EXE = "/usr/bin/google-chrome"

VALID_ARCHETYPES = {
    "cover_vs",
    "cover_card",
    "cover_marker",
    "cover_typo",
    "cover_blur_list",
    "trap_progression",
    "u_curve_diagram",
    "prop_split_cards",
    "pollution_flow",
    "prompt_card_workflow",
    "survival_checklist_cta",
    "two_col_cards",
    "anatomy_list",
    "checklist_vs",
    "stacked_flow",
    "grid_steps",
    "bar_chart",
    "cta_scroll",
}


def b64_uri(path: Path) -> str:
    mime = mimetypes.guess_type(str(path))[0] or "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def svg_data_uri(svg: str) -> str:
    cleaned = re.sub(r"\s+", " ", svg.strip()).encode("utf-8")
    return "data:image/svg+xml;base64," + base64.b64encode(cleaned).decode("ascii")


def make_brush_stroke_uri(
    top_hex: str,
    bot_hex: str,
    mid_hex: str,
    opacity: float = 0.90,
) -> str:
    """Two-pass painterly chisel-tip highlighter stroke SVG with organic feathered tips."""
    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 280 72' preserveAspectRatio='none'>
      <path d='M7 11 C68 6, 196 5, 270 8 L277 12 C273 17, 276 23, 269 27 L273 33 C198 37, 74 37, 9 34 L3 27 C8 21, 2 16, 7 11 Z'
            fill='{top_hex}' fill-opacity='{opacity:.2f}'/>
      <path d='M12 31 C82 28, 204 28, 275 32 L279 41 C273 48, 276 55, 267 61 C195 65, 76 66, 11 63 L5 53 C10 46, 5 39, 12 31 Z'
            fill='{bot_hex}' fill-opacity='{opacity:.2f}'/>
      <path d='M12 29 C92 26, 196 27, 268 31 L264 40 C192 43, 88 42, 13 39 Z'
            fill='{mid_hex}' fill-opacity='{min(0.95, opacity * 0.62):.2f}'/>
      <path d='M256 11 L276 12 M258 24 L274 25 M252 46 L276 47 M4 19 L18 18 M6 54 L20 55'
            stroke='{top_hex}' stroke-width='2.4' stroke-linecap='round' stroke-opacity='0.65'/>
    </svg>"""
    return svg_data_uri(svg)


def make_underline_uri(hex_color: str, double: bool = False) -> str:
    if double:
        svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 22' preserveAspectRatio='none'>
          <path d='M3 9 C55 4, 145 4, 197 7 C198 10, 195 12, 192 12 C140 9, 55 10, 6 13 Z' fill='{hex_color}' fill-opacity='0.92'/>
          <path d='M28 16 C75 13, 130 13, 174 15 C175 18, 170 19, 166 19 C125 17, 78 17, 30 20 Z' fill='{hex_color}' fill-opacity='0.82'/>
        </svg>"""
    else:
        svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 220 16' preserveAspectRatio='none'>
          <path d='M2 10 C55 4, 155 4, 217 8 C219 11, 216 14, 211 14 C155 10, 60 11, 6 15 C2 15, 0 12, 2 10 Z'
                fill='{hex_color}' fill-opacity='0.92'/>
        </svg>"""
    return svg_data_uri(svg)


def make_crossout_uri(hex_color: str = "#D92626") -> str:
    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 140 70' preserveAspectRatio='none'>
      <path d='M6 12 C48 27, 94 42, 134 58' stroke='{hex_color}' stroke-width='6.5' stroke-linecap='round' fill='none'/>
      <path d='M12 18 C52 32, 92 46, 128 60' stroke='{hex_color}' stroke-width='3.2' stroke-linecap='round' stroke-opacity='0.78' fill='none'/>
      <path d='M132 9 C90 25, 48 44, 6 61' stroke='{hex_color}' stroke-width='6.5' stroke-linecap='round' fill='none'/>
      <path d='M126 15 C88 30, 48 47, 13 62' stroke='{hex_color}' stroke-width='3.2' stroke-linecap='round' stroke-opacity='0.78' fill='none'/>
    </svg>"""
    return svg_data_uri(svg)


BRUSH_GREEN_SOFT = make_brush_stroke_uri("#77CE7F", "#65C370", "#49B157", 0.88)
BRUSH_RED_SOFT = make_brush_stroke_uri("#EC6968", "#E45958", "#D64040", 0.88)
BRUSH_GREEN_VIVID = make_brush_stroke_uri("#46C458", "#35B848", "#27A33B", 0.94)
BRUSH_RED_VIVID = make_brush_stroke_uri("#F53D3D", "#EA2C2C", "#D61F1F", 0.94)
UNDERLINE_GREEN = make_underline_uri("#36B352", double=False)
UNDERLINE_RED = make_underline_uri("#E24646", double=False)
UNDERLINE_RED_DOUBLE = make_underline_uri("#DC3C3C", double=True)
CROSSOUT_RED = make_crossout_uri("#D92626")

GRAIN_URI = svg_data_uri(
    "<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'>"
    "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='3' stitchTiles='stitch'/></filter>"
    "<rect width='180' height='180' filter='url(#n)' opacity='0.55'/>"
    "</svg>"
)

TOKEN_RE = re.compile(r"\[\[(gb|rb|ur1|g|r|x|ug|ur):([^\]]+)\]\]")


def format_rich_text(text: str) -> str:
    """Escape HTML and expand inline marker markup tokens into styled spans."""
    if not text:
        return ""
    out: list[str] = []
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            out.append(html_lib.escape(text[pos : m.start()]))
        kind, inner = m.group(1), html_lib.escape(m.group(2))
        cls_map = {
            "g": "hl hl-green",
            "r": "hl hl-red",
            "gb": "hl hl-green-vivid",
            "rb": "hl hl-red-vivid",
            "x": "crossout-red",
            "ug": "u-green",
            "ur1": "u-red",
            "ur": "u-red-double",
        }
        out.append(f'<span class="{cls_map[kind]}">{inner}</span>')
        pos = m.end()
    if pos < len(text):
        out.append(html_lib.escape(text[pos:]))
    return "".join(out).replace("\n", "<br/>")


def icon_svg(kind: str, filled: bool = False, size: int = 34) -> str:
    if kind in ("check", "ok", "yes", "green"):
        if filled:
            return (
                f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" fill="none" class="row-ico">'
                f'<circle cx="16" cy="16" r="14.5" fill="#27AE4D"/>'
                f'<path d="M9.8 16.4L14.1 20.6L22.6 11.8" stroke="#FFFFFF" stroke-width="2.9" stroke-linecap="round" stroke-linejoin="round"/>'
                f"</svg>"
            )
        return (
            f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" fill="none" class="row-ico">'
            f'<circle cx="16" cy="16" r="13.8" stroke="#2FA850" stroke-width="2.2" fill="#F2FBF4"/>'
            f'<path d="M10.2 16.4L14.2 20.4L22.1 12.1" stroke="#2FA850" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f"</svg>"
        )
    if kind in ("cross", "x", "no", "red"):
        if filled:
            return (
                f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" fill="none" class="row-ico">'
                f'<circle cx="16" cy="16" r="14.5" fill="#D93636"/>'
                f'<path d="M11.2 11.2L20.8 20.8M20.8 11.2L11.2 20.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round"/>'
                f"</svg>"
            )
        return (
            f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" fill="none" class="row-ico">'
            f'<circle cx="16" cy="16" r="13.8" stroke="#CE3838" stroke-width="2.2" fill="#FDF3F3"/>'
            f'<path d="M11.4 11.4L20.6 20.6M20.6 11.4L11.4 20.6" stroke="#CE3838" stroke-width="2.4" stroke-linecap="round"/>'
            f"</svg>"
        )
    return ""


def render_rubber_stamp(stamp: dict[str, Any] | None, extra_style: str = "") -> str:
    if not stamp:
        return ""
    text = html_lib.escape(str(stamp.get("text") or "")).replace("\n", "<br/>")
    color = str(stamp.get("color") or "red").lower()
    angle = float(stamp.get("angle", 6.0))
    cls = "rubber-stamp stamp-green" if color == "green" else "rubber-stamp stamp-red"
    return (
        f'<div class="{cls}" style="transform: rotate({angle}deg); {extra_style}">'
        f'<div class="stamp-inner">{text}</div>'
        f"</div>"
    )


def render_prop_img(prop: dict[str, Any] | None, base_dir: Path | None = None, default_style: str = "") -> str:
    if not prop:
        return ""
    raw_path = str(prop.get("path") or "").strip()
    if not raw_path:
        return ""
    p = Path(raw_path)
    if not p.is_absolute():
        if base_dir and (base_dir / p).exists():
            p = base_dir / p
        elif (REPO_ROOT / p).exists():
            p = REPO_ROOT / p
    if not p.exists():
        raise FileNotFoundError(f"Prop image not found: {p}")
    blend = str(prop.get("blend") or "multiply")
    width = prop.get("width")
    extra_css = str(prop.get("css") or "")
    w_css = f"width: {int(width)}px;" if width else ""
    style = f"mix-blend-mode: {blend}; {w_css} {default_style} {extra_css}"
    return f'<img src="{b64_uri(p)}" class="editorial-prop" style="{style}" alt="" />'


def render_footer(index: int, total: int, handle: str = "@chalshubham", is_cover: bool = False) -> str:
    counter = f"{index:02d} / {total:02d}"
    if is_cover:
        right = (
            '<span class="footer-swipe">Swipe '
            '<svg width="34" height="16" viewBox="0 0 34 16" fill="none" style="vertical-align:-2px;margin-left:4px;">'
            '<path d="M2 8.5C10 8.1 21 8.2 31 8.2" stroke="#36B352" stroke-width="2.5" stroke-linecap="round"/>'
            '<path d="M23.5 2.4L31.2 8.2L23.5 13.8" stroke="#36B352" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
            "</svg></span>"
        )
    else:
        right = f'<span class="footer-handle">{html_lib.escape(handle)}</span>'
    return f'<div class="eg-footer"><span class="footer-num">{counter}</span>{right}</div>'


def render_dark_pill(text: str | None) -> str:
    if not text:
        return ""
    return f'<div class="dark-pill">{format_rich_text(text)}</div>'


def render_eyebrow(text: str | None, align: str = "center") -> str:
    if not text:
        return ""
    return f'<div class="eyebrow" style="text-align:{align};">{html_lib.escape(text)}</div>'


def base_styles() -> str:
    return f"""
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
  }}
  .slide {{
    position: relative;
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background-color: #F6F7F1;
    background-image:
      linear-gradient(to right, rgba(22, 24, 20, 0.068) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(22, 24, 20, 0.068) 1px, transparent 1px);
    background-size: 60px 60px;
    background-position: 30px 30px;
    color: #141512;
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    padding: 94px 86px 108px 86px;
    display: flex;
    flex-direction: column;
  }}
  .slide::after {{
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0.032;
    background-image: url("{GRAIN_URI}");
    z-index: 50;
  }}
  .eyebrow {{
    font-family: 'Newsreader', 'EB Garamond', Georgia, serif;
    font-style: italic;
    font-weight: 500;
    font-size: 32px;
    letter-spacing: 0.04em;
    color: #4E5049;
    text-transform: uppercase;
    margin-bottom: 18px;
    position: relative;
    z-index: 4;
  }}
  .headline {{
    font-family: 'Playfair', 'Playfair Display', 'EB Garamond', Georgia, serif;
    font-variation-settings: 'wght' 760, 'wdth' 87.5, 'opsz' 96;
    font-weight: 760;
    color: #141512;
    letter-spacing: -0.022em;
    line-height: 1.07;
    position: relative;
    z-index: 4;
  }}
  .headline-marker {{
    font-family: 'Patrick Hand', 'DkgHandwriting', cursive;
    font-weight: 400;
    -webkit-text-stroke: 1.8px #141512;
    color: #141512;
    line-height: 1.02;
    letter-spacing: 0.01em;
    position: relative;
    z-index: 4;
  }}
  .hl {{
    display: inline-block;
    position: relative;
    padding: 0 18px 5px 16px;
    margin: 0 -8px;
    background-repeat: no-repeat;
    background-size: 100% 96%;
    background-position: center 62%;
    z-index: 1;
  }}
  .hl-green {{ background-image: url("{BRUSH_GREEN_SOFT}"); }}
  .hl-red {{ background-image: url("{BRUSH_RED_SOFT}"); }}
  .hl-green-vivid {{
    background-image: url("{BRUSH_GREEN_VIVID}");
    padding: 4px 32px 10px 30px;
    margin: 0 -10px;
    background-size: 100% 94%;
  }}
  .hl-red-vivid {{
    background-image: url("{BRUSH_RED_VIVID}");
    padding: 4px 32px 10px 30px;
    margin: 0 -10px;
    background-size: 100% 94%;
  }}
  .u-green {{
    display: inline-block;
    padding-bottom: 10px;
    background-image: url("{UNDERLINE_GREEN}");
    background-repeat: no-repeat;
    background-size: 100% 12px;
    background-position: center bottom;
  }}
  .u-red {{
    display: inline-block;
    padding-bottom: 10px;
    background-image: url("{UNDERLINE_RED}");
    background-repeat: no-repeat;
    background-size: 100% 12px;
    background-position: center bottom;
  }}
  .u-red-double {{
    display: inline-block;
    padding-bottom: 13px;
    background-image: url("{UNDERLINE_RED_DOUBLE}");
    background-repeat: no-repeat;
    background-size: 100% 15px;
    background-position: center bottom;
  }}
  .crossout-red {{
    display: inline-block;
    position: relative;
    padding: 0 6px;
  }}
  .crossout-red::after {{
    content: "";
    position: absolute;
    left: -10px;
    right: -10px;
    top: -4px;
    bottom: -6px;
    background-image: url("{CROSSOUT_RED}");
    background-repeat: no-repeat;
    background-size: 100% 100%;
    pointer-events: none;
  }}
  .win-card {{
    background: #FFFFFF;
    border: 1.5px solid #D5D6CF;
    border-radius: 16px;
    box-shadow: 0 12px 28px rgba(20, 21, 18, 0.075), 0 2px 6px rgba(20, 21, 18, 0.04);
    overflow: hidden;
    position: relative;
    z-index: 3;
  }}
  .win-header {{
    background: #EFF0EB;
    border-bottom: 1px solid #DEDFD9;
    padding: 18px 28px;
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 23px;
    font-weight: 700;
    letter-spacing: 0.055em;
    color: #464841;
    text-transform: uppercase;
  }}
  .win-body {{
    padding: 12px 28px;
  }}
  .win-row {{
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 18px 0;
    border-bottom: 1px solid #ECECE7;
    font-size: 28px;
    font-weight: 500;
    color: #181916;
    line-height: 1.3;
  }}
  .win-row:last-child {{
    border-bottom: none;
  }}
  .row-ico {{
    flex-shrink: 0;
  }}
  .status-pill {{
    margin-left: auto;
    flex-shrink: 0;
    font-size: 19px;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 6px 15px;
    border-radius: 8px;
    text-transform: uppercase;
    white-space: nowrap;
  }}
  .pill-red {{
    background: #FCEBEB;
    color: #B93232;
    border: 1.5px solid #DF8C8C;
  }}
  .pill-green {{
    background: #E8F8EC;
    color: #21853D;
    border: 1.5px solid #7ACA8D;
  }}
  .pill-gray {{
    background: #F0F1EC;
    color: #54564F;
    border: 1.5px solid #C8C9C2;
  }}
  .rubber-stamp {{
    position: absolute;
    padding: 6px;
    border-radius: 10px;
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-weight: 800;
    font-size: 26px;
    letter-spacing: 0.045em;
    line-height: 1.15;
    text-transform: uppercase;
    text-align: center;
    z-index: 12;
    opacity: 0.9;
    background: rgba(246, 247, 241, 0.88);
  }}
  .stamp-inner {{
    padding: 8px 18px;
    border-radius: 6px;
  }}
  .stamp-red {{
    color: #B83131;
    border: 3px solid #B83131;
  }}
  .stamp-red .stamp-inner {{
    border: 1.3px solid rgba(184, 49, 49, 0.65);
  }}
  .stamp-green {{
    color: #2B8D46;
    border: 3px solid #2B8D46;
  }}
  .stamp-green .stamp-inner {{
    border: 1.3px solid rgba(43, 141, 70, 0.65);
  }}
  .dark-pill {{
    margin-top: auto;
    background: #161614;
    color: #F6F7F1;
    border-radius: 16px;
    padding: 25px 34px;
    text-align: center;
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 31px;
    font-weight: 600;
    letter-spacing: -0.01em;
    line-height: 1.28;
    box-shadow: 0 8px 20px rgba(20, 21, 18, 0.14);
    position: relative;
    z-index: 6;
  }}
  .byline {{
    font-family: 'Newsreader', 'EB Garamond', Georgia, serif;
    font-style: italic;
    font-size: 31px;
    color: #4F514A;
    margin-top: 20px;
    position: relative;
    z-index: 4;
  }}
  .editorial-prop {{
    display: block;
    object-fit: contain;
    pointer-events: none;
    z-index: 5;
  }}
  .eg-footer {{
    position: absolute;
    left: 86px;
    right: 86px;
    bottom: 34px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 24px;
    color: #555750;
    z-index: 20;
  }}
  .footer-num {{
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-weight: 600;
    letter-spacing: 0.04em;
  }}
  .footer-handle {{
    font-family: 'Newsreader', 'EB Garamond', Georgia, serif;
    font-style: italic;
    font-size: 27px;
    color: #555750;
  }}
  .footer-swipe {{
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-weight: 700;
    font-size: 25px;
    color: #3D3F39;
  }}
"""


def build_cover_vs(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    top_term = str(slide.get("top_term") or "")
    bottom_term = str(slide.get("bottom_term") or "")
    top_color = "hl-red-vivid" if slide.get("top_color") == "red" else "hl-green-vivid"
    bot_color = "hl-green-vivid" if slide.get("bottom_color") == "green" else "hl-red-vivid"
    connector = html_lib.escape(str(slide.get("connector") or "vs"))
    punchline = str(slide.get("punchline") or "")
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))
    eyebrow = slide.get("eyebrow") or "AI EXPLAINED"
    top_size = int(slide.get("term_size", 136))
    punch_size = int(slide.get("punchline_size", 82))

    body = f"""
    <div class="slide" style="justify-content:center; padding-top:110px; padding-bottom:130px;">
      {render_eyebrow(eyebrow, align='left')}
      <div style="margin-top:26px; text-align:center;">
        <div class="headline" style="font-size:{top_size}px; line-height:1.05;">
          <span class="hl {top_color}" style="transform:rotate(-0.8deg);">{html_lib.escape(top_term)}</span>
        </div>
        <div style="font-family:'Newsreader','EB Garamond',Georgia,serif; font-style:italic; font-size:98px; color:#5A5C55; margin:24px 0 20px 0; line-height:1;">
          {connector}
        </div>
        <div class="headline" style="font-size:{top_size}px; line-height:1.05;">
          <span class="hl {bot_color}" style="transform:rotate(0.5deg);">{html_lib.escape(bottom_term)}</span>
        </div>
      </div>
      <div style="margin-top:132px; text-align:left; padding-left:4px;">
        <div class="headline" style="font-size:{punch_size}px; line-height:1.12;">
          {format_rich_text(punchline)}
        </div>
        <div class="byline">{byline}</div>
      </div>
      {render_prop_img(slide.get("prop"), base_dir, "position:absolute; right:76px; bottom:110px;")}
      {render_footer(index, total, handle, is_cover=True)}
    </div>"""
    return body


def build_cover_card(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow") or "AI EXPLAINED"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 114))
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))
    card = slide.get("card") or {}
    card_top = str(card.get("top") or "")
    card_bottom = str(card.get("bottom") or "")
    card_icon = str(card.get("icon") or "")

    card_html = ""
    if card_top or card_bottom:
        ico_html = icon_svg(card_icon, filled=False, size=44) if card_icon else ""
        card_html = f"""
        <div class="win-card" style="margin-top:auto; margin-bottom:28px; padding:32px 36px; border-radius:10px;">
          <div style="font-size:30px; font-weight:500; line-height:1.35; color:#181916; padding-bottom:22px; border-bottom:1.5px solid #E4E5DF;">
            {format_rich_text(card_top)}
          </div>
          <div style="display:flex; align-items:center; gap:18px; padding-top:22px; font-size:30px; font-weight:500; color:#181916;">
            <span>{format_rich_text(card_bottom)}</span>
            {ico_html}
          </div>
        </div>"""

    body = f"""
    <div class="slide" style="padding-top:184px; padding-bottom:96px;">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; line-height:1.06; margin-top:8px;">
        {format_rich_text(headline)}
      </div>
      <div class="byline" style="margin-top:34px;">{byline}</div>
      {render_prop_img(slide.get("prop"), base_dir, "position:absolute; right:96px; top:660px; width:250px;")}
      {card_html}
      {render_footer(index, total, handle, is_cover=True)}
    </div>"""
    return body


def build_cover_marker(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow") or "AI EXPLAINED"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 142))
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))

    body = f"""
    <div class="slide" style="padding-top:148px; padding-bottom:110px;">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline-marker" style="font-size:{hl_size}px; margin-top:26px; line-height:1.08;">
        {format_rich_text(headline)}
      </div>
      <div class="byline" style="margin-top:42px;">{byline}</div>
      {render_prop_img(slide.get("prop"), base_dir, "position:absolute; right:80px; bottom:96px; width:290px;")}
      {render_footer(index, total, handle, is_cover=True)}
    </div>"""
    return body


def build_two_col_cards(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    align = str(slide.get("header_align") or "center")
    hl_size = int(slide.get("headline_size", 86))
    left_col = slide.get("left") or {}
    right_col = slide.get("right") or {}

    def render_col(col: dict[str, Any]) -> str:
        ul_cls = "u-green" if col.get("accent", "green") == "green" else "u-red"
        title = html_lib.escape(str(col.get("title") or ""))
        card_header = html_lib.escape(str(col.get("card_header") or ""))
        filled = bool(col.get("filled_icons", False))
        rows_html = "".join(
            f'<div class="win-row" style="font-size:22.5px; gap:13px; padding:17px 0;">{icon_svg(r.get("icon", "check"), filled=filled, size=28)}<span>{format_rich_text(str(r.get("text") or ""))}</span></div>'
            for r in (col.get("items") or [])
        )
        prop_html = ""
        if col.get("prop"):
            prop_html = (
                '<div style="display:flex; justify-content:center; align-items:center; height:190px; margin-bottom:14px;">'
                + render_prop_img(col.get("prop"), base_dir, "max-height:185px; max-width:260px;")
                + "</div>"
            )
        return f"""
        <div style="flex:1; display:flex; flex-direction:column;">
          <div style="text-align:center; margin-bottom:28px;">
            <span class="{ul_cls}" style="font-size:27px; font-weight:700; letter-spacing:0.02em; color:#181916; text-transform:uppercase;">
              {title}
            </span>
          </div>
          {prop_html}
          <div class="win-card">
            <div class="win-header" style="padding:16px 22px; font-size:18.5px;">{card_header}</div>
            <div class="win-body" style="padding:10px 22px;">{rows_html}</div>
          </div>
        </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align=align)}
      <div class="headline" style="font-size:{hl_size}px; text-align:{align}; margin-bottom:58px;">
        {format_rich_text(headline)}
      </div>
      <div style="display:flex; align-items:stretch; gap:40px; position:relative; flex:1; margin-bottom:36px;">
        {render_col(left_col)}
        <div style="width:1.5px; background:#D4D5CE; margin:6px 0 12px 0; flex-shrink:0;"></div>
        {render_col(right_col)}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_anatomy_list(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    align = str(slide.get("header_align") or "left")
    hl_size = int(slide.get("headline_size", 88))
    card_header = html_lib.escape(str(slide.get("card_header") or "ANATOMY"))
    filled = bool(slide.get("filled_icons", False))

    rows = []
    for item in slide.get("items") or []:
        ico = icon_svg(item.get("icon", "check"), filled=filled, size=44)
        title = format_rich_text(str(item.get("title") or ""))
        sub = format_rich_text(str(item.get("subtitle") or ""))
        badge_text = str(item.get("badge") or "").strip()
        badge_color = str(item.get("badge_color") or "red").lower()
        pill_cls = f"pill-{badge_color}" if badge_color in ("red", "green", "gray") else "pill-gray"
        badge_html = f'<span class="status-pill {pill_cls}">{html_lib.escape(badge_text)}</span>' if badge_text else ""
        rows.append(
            f"""<div class="win-row" style="padding:26px 0; align-items:center; gap:20px;">
              {ico}
              <div style="flex:1;">
                <div style="font-size:29px; font-weight:700; color:#141512; line-height:1.22;">{title}</div>
                <div style="font-size:22px; font-weight:400; color:#484A44; margin-top:6px; line-height:1.3;">{sub}</div>
              </div>
              {badge_html}
            </div>"""
        )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align=align)}
      <div class="headline" style="font-size:{hl_size}px; text-align:{align}; margin-bottom:44px;">
        {format_rich_text(headline)}
      </div>
      <div class="win-card" style="margin-bottom:36px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:10px 32px;">{"".join(rows)}</div>
      </div>
      {render_rubber_stamp(slide.get("stamp"), "right:70px; top:485px;")}
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_checklist_vs(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 84))
    left_col = slide.get("left") or {}
    right_col = slide.get("right") or {}

    def render_banner_col(col: dict[str, Any]) -> str:
        hl_cls = "hl-red" if col.get("accent", "red") == "red" else "hl-green"
        title = html_lib.escape(str(col.get("title") or ""))
        rows = "".join(
            f"""<div style="display:flex; align-items:center; gap:15px; padding:24px 6px; border-bottom:1px solid #DCDBD4; font-size:24.5px; font-weight:500; color:#181916;">
              {icon_svg(r.get("icon", "check"), filled=False, size=31)}
              <span>{format_rich_text(str(r.get("text") or ""))}</span>
            </div>"""
            for r in (col.get("items") or [])
        )
        return f"""
        <div style="flex:1; display:flex; flex-direction:column;">
          <div style="text-align:center; margin-bottom:26px;">
            <span class="hl {hl_cls}" style="font-family:'Playfair','Playfair Display',Georgia,serif; font-variation-settings:'wght' 760,'wdth' 87.5,'opsz' 72; font-weight:760; font-size:36px; letter-spacing:-0.01em; text-transform:uppercase; padding:6px 22px 10px 22px;">
              {title}
            </span>
          </div>
          <div style="display:flex; flex-direction:column;">{rows}</div>
        </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='center')}
      <div class="headline" style="font-size:{hl_size}px; text-align:center; margin-bottom:58px;">
        {format_rich_text(headline)}
      </div>
      <div style="display:flex; align-items:stretch; gap:40px; flex:1; margin-bottom:32px;">
        {render_banner_col(left_col)}
        <div style="width:1.5px; background:#D4D5CE; margin:12px 0 24px 0; flex-shrink:0;"></div>
        {render_banner_col(right_col)}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_stacked_flow(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    has_prop = bool(slide.get("prop"))
    align = str(slide.get("header_align") or ("left" if has_prop else "center"))
    hl_size = int(slide.get("headline_size", 86))
    cards = slide.get("cards") or []
    filled = bool(slide.get("filled_icons", True))

    cards_html = []
    for c_idx, card in enumerate(cards[:2]):
        c_head = html_lib.escape(str(card.get("header") or ""))
        rows = "".join(
            f'<div class="win-row" style="padding:18px 0; font-size:26px;">{icon_svg(r.get("icon", "check"), filled=filled, size=34)}<span>{format_rich_text(str(r.get("text") or ""))}</span></div>'
            for r in (card.get("items") or [])
        )
        mb = "46px" if c_idx == 0 else "0"
        cards_html.append(
            f"""<div class="win-card" style="margin-bottom:{mb};">
              <div class="win-header">{c_head}</div>
              <div class="win-body" style="padding:12px 30px;">{rows}</div>
            </div>"""
        )

    arrow_svg = """
    <svg width="86" height="270" viewBox="0 0 86 270" fill="none" style="position:absolute; left:72px; top:590px; z-index:10; pointer-events:none;">
      <path d="M74 14 C16 66, 8 176, 62 246" stroke="#2D2F2B" stroke-width="4.2" stroke-linecap="round" fill="none"/>
      <path d="M36 239 L64 249 L62 219" stroke="#2D2F2B" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </svg>"""

    body = f"""
    <div class="slide">
      <div style="max-width:{'630px' if has_prop else '100%'};">
        {render_eyebrow(eyebrow, align=align)}
        <div class="headline" style="font-size:{hl_size}px; text-align:{align}; margin-bottom:54px;">
          {format_rich_text(headline)}
        </div>
      </div>
      {render_prop_img(slide.get("prop"), base_dir, "position:absolute; right:76px; top:128px; width:260px;")}
      {arrow_svg}
      <div style="padding:0 36px 0 86px; position:relative; flex:1; display:flex; flex-direction:column; justify-content:center; margin-bottom:32px;">
        {"".join(cards_html)}
        {render_rubber_stamp(slide.get("stamp"), "right:4px; top:50%; margin-top:-26px;")}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_grid_steps(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    align = str(slide.get("header_align") or "center")
    hl_size = int(slide.get("headline_size", 74))
    card_header = html_lib.escape(str(slide.get("card_header") or "PROCESS"))
    arrow_color = "#2FA850" if str(slide.get("arrow_color") or "dark") == "green" else "#2A2C28"
    steps = slide.get("steps") or []

    def render_tile(step: dict[str, Any]) -> str:
        num = html_lib.escape(str(step.get("num") or ""))
        label = html_lib.escape(str(step.get("label") or ""))
        kind = str(step.get("visual") or "box")
        caption = format_rich_text(str(step.get("caption") or ""))
        if kind == "image" and step.get("image"):
            img_tag = render_prop_img({"path": step["image"], "blend": "normal"}, base_dir, "width:100%; height:100%; object-fit:cover;")
            box_inner = img_tag
        elif kind == "noise":
            box_inner = (
                f'<div style="width:100%; height:100%; background:#8A8B88; background-image:url(\'{GRAIN_URI}\'); '
                f'background-size:90px 90px; filter:contrast(175%);"></div>'
            )
        else:
            accent_bg = "#E8F8EC" if step.get("tone") == "green" else ("#FCEBEB" if step.get("tone") == "red" else "#F4F5F0")
            accent_fg = "#1F7A38" if step.get("tone") == "green" else ("#B43030" if step.get("tone") == "red" else "#1B1C19")
            big_val = format_rich_text(str(step.get("big_text") or ""))
            box_inner = (
                f'<div style="width:100%; height:100%; background:{accent_bg}; display:flex; flex-direction:column; '
                f'align-items:center; justify-content:center; padding:18px; text-align:center;">'
                f'<div style="font-family:\'Fraunces\',\'Playfair Display\',serif; font-weight:800; font-size:36px; color:{accent_fg}; line-height:1.15;">{big_val}</div>'
                f'<div style="font-size:20px; color:#484A44; margin-top:10px; line-height:1.3;">{caption}</div>'
                f"</div>"
            )
        return f"""
        <div style="display:flex; flex-direction:column; align-items:center; width:292px;">
          <div style="font-size:22px; font-weight:600; color:#2B2D28; margin-bottom:10px; align-self:flex-start;">
            <span style="color:#777A72; margin-right:6px;">{num}</span>{label}
          </div>
          <div style="width:292px; height:210px; border:1.5px solid #D3D4CD; border-radius:8px; overflow:hidden; background:#FFFFFF; box-shadow:0 4px 12px rgba(20,21,18,0.06);">
            {box_inner}
          </div>
        </div>"""

    s0 = render_tile(steps[0]) if len(steps) > 0 else ""
    s1 = render_tile(steps[1]) if len(steps) > 1 else ""
    s2 = render_tile(steps[2]) if len(steps) > 2 else ""
    s3 = render_tile(steps[3]) if len(steps) > 3 else ""

    h_arrow = (
        f'<svg width="96" height="32" viewBox="0 0 96 32" fill="none">'
        f'<path d="M6 17 C30 14, 62 15, 86 16" stroke="{arrow_color}" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M68 6 L88 16 L68 26" stroke="{arrow_color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        f"</svg>"
    )
    diag_arrow = (
        f'<svg width="110" height="64" viewBox="0 0 110 64" fill="none" style="display:block; margin:-10px auto -6px auto;">'
        f'<path d="M98 8 C64 14, 34 32, 16 54" stroke="{arrow_color}" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M12 31 L14 56 L38 48" stroke="{arrow_color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        f"</svg>"
    )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align=align)}
      <div class="headline" style="font-size:{hl_size}px; text-align:{align}; margin-bottom:36px;">
        {format_rich_text(headline)}
      </div>
      <div style="position:relative; margin-bottom:32px;">
        {render_rubber_stamp(slide.get("stamp"), "right:-10px; top:-42px;")}
        <div class="win-card">
          <div class="win-header">{card_header}</div>
          <div class="win-body" style="padding:26px 42px 32px 42px;">
            <div style="display:flex; align-items:center; justify-content:space-between;">
              {s0}
              <div style="margin-top:26px;">{h_arrow}</div>
              {s1}
            </div>
            {diag_arrow}
            <div style="display:flex; align-items:center; justify-content:space-between;">
              {s2}
              <div style="margin-top:26px;">{h_arrow}</div>
              {s3}
            </div>
          </div>
        </div>
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_bar_chart(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 76))
    card_header = html_lib.escape(str(slide.get("card_header") or "PROBABILITY"))
    prompt_line = format_rich_text(str(slide.get("prompt_line") or ""))
    bars = slide.get("bars") or []

    rows_html = []
    for b in bars:
        pct = max(3, min(100, int(b.get("percent", 50))))
        label = html_lib.escape(str(b.get("label") or ""))
        color = str(b.get("color") or "red").lower()
        ico = icon_svg(b.get("icon", ""), filled=False, size=34) if b.get("icon") else '<span style="width:34px; display:inline-block;"></span>'
        if color == "red":
            bar_bg = f"url('{BRUSH_RED_VIVID}')"
        elif color == "green":
            bar_bg = f"url('{BRUSH_GREEN_VIVID}')"
        else:
            bar_bg = "linear-gradient(90deg, #B2B4AD, #9EA099)"
        note = str(b.get("note") or "").strip()
        note_html = ""
        if note:
            note_html = (
                '<div style="display:flex; align-items:center; gap:8px; margin-left:14px; font-family:\'Patrick Hand\',\'Caveat\',cursive; font-size:27px; color:#232520; line-height:1.05;">'
                '<svg width="34" height="20" viewBox="0 0 34 20" fill="none"><path d="M32 4 C20 6, 12 10, 4 15" stroke="#232520" stroke-width="2.4" stroke-linecap="round"/>'
                '<path d="M9 7 L3 16 L13 17" stroke="#232520" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
                f'<span>{html_lib.escape(note)}</span></div>'
            )
        max_bar_px = 450
        bar_w = max(24, int(round(max_bar_px * pct / 100.0)))
        rows_html.append(
            f"""<div class="win-row" style="padding:26px 0; gap:16px;">
              {ico}
              <span style="min-width:58px; font-size:30px; font-weight:600; color:#181916;">{label}</span>
              <div style="width:{bar_w}px; height:42px; border-radius:6px; background-image:{bar_bg}; background-size:100% 100%; flex-shrink:0;"></div>
              <span style="font-size:29px; font-weight:600; color:#181916; margin-left:4px;">{pct}%</span>
              {note_html}
            </div>"""
        )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='center')}
      <div class="headline" style="font-size:{hl_size}px; text-align:center; margin-bottom:58px;">
        {format_rich_text(headline)}
      </div>
      <div style="position:relative; margin-bottom:44px;">
        {render_rubber_stamp(slide.get("stamp"), "right:-14px; top:-52px;")}
        <div class="win-card">
          <div class="win-header">{card_header}</div>
          <div class="win-body" style="padding:26px 34px;">
            <div style="font-size:29px; font-weight:500; color:#181916; margin-bottom:14px;">{prompt_line}</div>
            {"".join(rows_html)}
          </div>
        </div>
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_cta_scroll(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    eyebrow = slide.get("eyebrow") or "BEFORE YOU SCROLL"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 118))
    card_header = html_lib.escape(str(slide.get("card_header") or "JOIN THE CONVERSATION"))
    filled = bool(slide.get("filled_icons", True))
    rows = "".join(
        f'<div class="win-row" style="padding:21px 0; font-size:26px;">{icon_svg(r.get("icon", "check"), filled=filled, size=34)}<span>{format_rich_text(str(r.get("text") or ""))}</span></div>'
        for r in (slide.get("items") or [])
    )

    scribble_svg = """
    <svg width="520" height="190" viewBox="0 0 520 190" fill="none" style="display:block; margin:12px 0 4px 2px;">
      <path d="M98 92 C52 46, 128 12, 152 68 C176 126, 62 158, 46 92 C32 28, 138 14, 166 78 C192 136, 92 168, 66 106 C44 54, 124 26, 146 82 C164 128, 86 146, 74 88 C64 42, 148 34, 174 86 C198 134, 114 162, 88 112 C66 70, 126 42, 156 92"
            stroke="#1A1B18" stroke-width="3.2" stroke-linecap="round" fill="none"/>
      <path d="M174 96 C234 114, 286 92, 344 94" stroke="#1A1B18" stroke-width="3.8" stroke-linecap="round" fill="none"/>
      <path d="M344 94 C416 96, 456 118, 466 174" stroke="#31B352" stroke-width="4.8" stroke-linecap="round" fill="none"/>
      <path d="M444 154 L467 177 L484 150" stroke="#31B352" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </svg>"""

    body = f"""
    <div class="slide" style="padding-top:138px; padding-bottom:96px;">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; line-height:1.05; max-width:820px;">
        {format_rich_text(headline)}
      </div>
      {render_prop_img(slide.get("prop"), base_dir, "position:absolute; right:82px; top:82px; width:210px;")}
      {scribble_svg}
      <div class="win-card" style="margin-top:auto; margin-bottom:8px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:8px 30px;">{rows}</div>
      </div>
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_cover_typo(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Pure typography-only cover on warm graph paper with editorial hierarchy."""
    eyebrow = slide.get("eyebrow") or "AI MECHANICS, DECODED"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 128))
    subhead = str(slide.get("subhead") or "")
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))

    subhead_html = ""
    if subhead:
        subhead_html = (
            f'<div style="margin-top:44px; padding-top:28px; border-top:1.5px solid #D5D6CE; '
            f'font-size:32px; font-weight:500; line-height:1.38; color:#2F312B; max-width:830px;">'
            f"{format_rich_text(subhead)}</div>"
        )

    body = f"""
    <div class="slide" style="justify-content:center; padding-top:116px; padding-bottom:130px;">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; line-height:1.04; margin-top:10px;">
        {format_rich_text(headline)}
      </div>
      {subhead_html}
      <div class="byline" style="margin-top:34px;">{byline}</div>
      {render_footer(index, total, handle, is_cover=True)}
    </div>"""
    return body


def build_cover_blur_list(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Hook-only cover featuring a large tactile grocery-list/prompt notepad: sharp start, blurred unreadable middle, sharp end."""
    eyebrow = slide.get("eyebrow") or "AI MECHANICS, DECODED"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 94))
    list_title = html_lib.escape(str(slide.get("list_title") or "YOUR PROMPT LIST"))
    start_items = slide.get("start_items") or []
    middle_items = slide.get("middle_items") or []
    end_items = slide.get("end_items") or []
    start_tag = html_lib.escape(str(slide.get("start_tag") or "CLEAR"))
    middle_tag = html_lib.escape(str(slide.get("middle_tag") or "BLURRED · CAN'T RECALL"))
    end_tag = html_lib.escape(str(slide.get("end_tag") or "CLEAR"))
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))

    def render_clear_rows(items: list[dict[str, Any]]) -> str:
        out = []
        for idx_i, it in enumerate(items):
            num = html_lib.escape(str(it.get("num") or ""))
            txt = html_lib.escape(str(it.get("text") or ""))
            bb = "none" if idx_i == len(items) - 1 else "1.5px solid #E5E9EC"
            out.append(
                f"""<div style="display:flex; align-items:center; gap:18px; padding:13px 0; border-bottom:{bb};">
                  <span style="width:28px; height:28px; border-radius:7px; border:2.5px solid #2AA94E; background:#EBF9EF;
                               display:inline-flex; align-items:center; justify-content:center; flex-shrink:0;">
                    <svg width="16" height="16" viewBox="0 0 20 20" fill="none"><path d="M4 10.5L8.2 14.5L16.2 6" stroke="#228B3E" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
                  </span>
                  <span style="font-family:'DM Mono',monospace; font-size:24px; font-weight:700; color:#526356; min-width:44px;">{num}</span>
                  <span style="font-size:32px; font-weight:700; color:#151714; letter-spacing:-0.015em; line-height:1.18;">{txt}</span>
                </div>"""
            )
        return "".join(out)

    def render_blur_rows(items: list[dict[str, Any]]) -> str:
        out = []
        for idx_i, it in enumerate(items):
            num = html_lib.escape(str(it.get("num") or ""))
            txt = html_lib.escape(str(it.get("text") or ""))
            bb = "none" if idx_i == len(items) - 1 else "1.5px solid rgba(217,54,54,0.16)"
            out.append(
                f"""<div style="display:flex; align-items:center; gap:18px; padding:12px 0; border-bottom:{bb};
                                filter:blur(7px); opacity:0.46; user-select:none;">
                  <span style="width:26px; height:26px; border-radius:7px; border:2.5px solid #8A8C85; flex-shrink:0;"></span>
                  <span style="font-family:'DM Mono',monospace; font-size:24px; font-weight:700; color:#555; min-width:44px;">{num}</span>
                  <span style="font-size:32px; font-weight:700; color:#232521;">{txt}</span>
                </div>"""
            )
        return "".join(out)

    holes_html = "".join(
        '<span style="width:16px; height:16px; border-radius:50%; background:#E4E6DE; border:1.5px solid #C6C9BF; box-shadow:inset 0 2px 4px rgba(0,0,0,0.14);"></span>'
        for _ in range(9)
    )

    notepad_html = f"""
    <div style="flex:1; display:flex; flex-direction:column; justify-content:center; margin:18px 0 8px 0; position:relative; z-index:4;">
      <div style="background:#FFFDF8; border:2px solid #D1D3CA; border-radius:20px;
                  box-shadow:0 18px 42px rgba(20,21,18,0.11), 0 4px 12px rgba(20,21,18,0.05);
                  overflow:hidden; position:relative;">
        <!-- Subtle vertical red margin line like a classic lined grocery pad -->
        <div style="position:absolute; left:74px; top:0; bottom:0; width:1.8px; background:rgba(224,96,96,0.22); pointer-events:none; z-index:1;"></div>

        <!-- Notepad top binding bar -->
        <div style="background:#F2F2EB; border-bottom:1.5px solid #DDDFD7; padding:12px 34px 12px 34px; position:relative; z-index:2;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; padding:0 12px;">
            {holes_html}
          </div>
          <div style="display:flex; align-items:center; justify-content:space-between;">
            <span style="font-size:23px; font-weight:800; letter-spacing:0.06em; color:#3F413B; text-transform:uppercase;">{list_title}</span>
            <span style="font-size:20px; font-weight:800; color:#1D7F38; background:#E7F8EC; border:1.5px solid #6ECA84; padding:4px 15px; border-radius:999px;">
              ✓ {start_tag}
            </span>
          </div>
        </div>

        <!-- START CONTEXT (CRYSTAL SHARP) -->
        <div style="padding:4px 34px 4px 34px; position:relative; z-index:2;">
          {render_clear_rows(start_items)}
        </div>

        <!-- MIDDLE CONTEXT (HEAVILY BLURRED BLIND SPOT) -->
        <div style="position:relative; padding:4px 34px; background:rgba(235, 72, 72, 0.085);
                    border-top:2px dashed rgba(210, 52, 52, 0.48); border-bottom:2px dashed rgba(210, 52, 52, 0.48); z-index:2;">
          {render_blur_rows(middle_items)}
          <!-- Crisp centered red stamp floating right over the unreadable blurred middle -->
          <div style="position:absolute; left:50%; top:50%; transform:translate(-50%, -50%) rotate(-2.5deg);
                      background:rgba(255, 253, 248, 0.95); border:3.5px solid #C82E2E; border-radius:12px;
                      padding:10px 26px; box-shadow:0 10px 24px rgba(185,38,38,0.18); text-align:center; white-space:nowrap;">
            <div style="font-size:28px; font-weight:900; letter-spacing:0.055em; color:#B92727; text-transform:uppercase;">
              {middle_tag}
            </div>
          </div>
        </div>

        <!-- END CONTEXT (CRYSTAL SHARP) -->
        <div style="padding:6px 34px 12px 34px; position:relative; z-index:2;">
          <div style="display:flex; justify-content:flex-end; padding-top:4px; margin-bottom:-2px;">
            <span style="font-size:20px; font-weight:800; color:#1D7F38; background:#E7F8EC; border:1.5px solid #6ECA84; padding:4px 15px; border-radius:999px;">
              ✓ {end_tag}
            </span>
          </div>
          {render_clear_rows(end_items)}
        </div>
      </div>
    </div>"""

    body = f"""
    <div class="slide" style="padding-top:64px; padding-bottom:92px;">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; line-height:1.03; margin-top:2px;">
        {format_rich_text(headline)}
      </div>
      {notepad_html}
      <div class="byline" style="margin-top:6px; font-size:28px;">{byline}</div>
      {render_footer(index, total, handle, is_cover=True)}
    </div>"""
    return body


def build_trap_progression(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """3-step progression with studio corner props and straight-green-to-tangled-black ink line."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 88))
    rows = slide.get("rows") or []

    rows_html = []
    for r in rows:
        tag = html_lib.escape(str(r.get("tag") or ""))
        text = format_rich_text(str(r.get("text") or ""))
        tone = str(r.get("tone") or "green").lower()
        if tone == "green":
            dot_col, badge_bg, badge_fg, badge_bd = "#28AD4D", "#E8F8EC", "#1D7F38", "#79CA8C"
        elif tone == "amber":
            dot_col, badge_bg, badge_fg, badge_bd = "#D68A1C", "#FDF4E3", "#9C610C", "#E2B66A"
        else:
            dot_col, badge_bg, badge_fg, badge_bd = "#D93636", "#FCEBEB", "#B52E2E", "#DF8A8A"
        rows_html.append(
            f"""<div class="win-row" style="padding:26px 0; gap:20px; align-items:center;">
              <span style="width:16px; height:16px; border-radius:50%; background:{dot_col}; flex-shrink:0;"></span>
              <span style="font-size:24px; font-weight:800; letter-spacing:0.04em; text-transform:uppercase;
                           padding:8px 18px; border-radius:10px; background:{badge_bg}; color:{badge_fg};
                           border:2px solid {badge_bd}; min-width:154px; text-align:center; flex-shrink:0;">{tag}</span>
              <span style="font-size:35px; font-weight:700; color:#151714; line-height:1.2;">{text}</span>
            </div>"""
        )

    degrade_svg = """
    <div style="margin:12px 0 8px 0; position:relative; z-index:4;">
      <svg width="908" height="156" viewBox="0 16 908 160" fill="none" style="display:block; width:100%; height:156px;">
        <path d="M18 96 L280 96" stroke="#2EAE4F" stroke-width="6.2" stroke-linecap="round"/>
        <circle cx="18" cy="96" r="8.5" fill="#2EAE4F"/>
        <path d="M280 96 C322 96, 344 82, 378 96 C412 110, 434 74, 468 98 C500 120, 520 68, 554 96"
              stroke="#5A6656" stroke-width="5.2" stroke-linecap="round" fill="none"/>
        <path d="M554 96 C590 126, 610 42, 652 78 C692 114, 612 152, 608 102 C604 52, 704 28, 728 84
                 C754 142, 652 172, 646 112 C640 54, 756 26, 782 88 C808 148, 704 178, 700 116
                 C696 58, 804 34, 836 86 C868 136, 766 172, 762 112 C758 60, 846 42, 874 92
                 C894 128, 832 162, 816 122 C800 84, 862 66, 892 98"
              stroke="#191A17" stroke-width="4.4" stroke-linecap="round" fill="none"/>
      </svg>
      <div style="display:flex; justify-content:space-between; margin-top:-4px; padding:0 6px;">
        <span style="font-family:'Patrick Hand','Caveat',cursive; font-size:36px; color:#21853C;">Clear rules</span>
        <span style="font-family:'Patrick Hand','Caveat',cursive; font-size:36px; color:#B83131;">Total drift</span>
      </div>
    </div>"""

    body = f"""
    <div class="slide">
      <div style="max-width:670px;">
        {render_eyebrow(eyebrow, align='left')}
        <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:28px;">
          {format_rich_text(headline)}
        </div>
      </div>
      {render_prop_img(slide.get("top_right_prop"), base_dir, "position:absolute; right:64px; top:52px; width:268px;")}
      <div class="win-card" style="margin-bottom:4px;">
        <div class="win-header">{html_lib.escape(str(slide.get("card_header") or "THE DRIFT"))}</div>
        <div class="win-body" style="padding:6px 30px;">{"".join(rows_html)}</div>
      </div>
      {degrade_svg}
      {render_prop_img(slide.get("bottom_left_prop"), base_dir, "position:absolute; left:80px; bottom:182px; width:146px;")}
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_u_curve_diagram(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Hand-drawn U-shaped attention curve with giant one-glance readable labels."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 86))
    y_label = html_lib.escape(str(slide.get("y_label") or "AI RECALL"))
    x_left = html_lib.escape(str(slide.get("x_left") or "Start"))
    x_mid = html_lib.escape(str(slide.get("x_mid") or "Middle"))
    x_right = html_lib.escape(str(slide.get("x_right") or "Latest"))
    peak_left = html_lib.escape(str(slide.get("peak_left") or "High recall"))
    peak_right = html_lib.escape(str(slide.get("peak_right") or "High recall"))
    dip_title = html_lib.escape(str(slide.get("dip_title") or "THE BLIND SPOT"))
    dip_sub = html_lib.escape(str(slide.get("dip_sub") or "Middle rules fade"))

    diagram_html = f"""
    <div style="position:relative; width:908px; height:640px; margin:20px auto 20px auto;">
      <svg width="908" height="640" viewBox="0 0 908 640" fill="none" style="display:block; width:908px; height:640px;">
        <defs>
          <linearGradient id="blindZone" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#E54848" stop-opacity="0.06"/>
            <stop offset="100%" stop-color="#E54848" stop-opacity="0.24"/>
          </linearGradient>
          <pattern id="redHatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(42)">
            <line x1="0" y1="0" x2="0" y2="14" stroke="#DC3C3C" stroke-width="1.6" stroke-opacity="0.18"/>
          </pattern>
        </defs>

        <!-- Red shaded Blind Spot zone in middle (centered at x=490) -->
        <rect x="306" y="128" width="368" height="404" rx="14" fill="url(#blindZone)"/>
        <rect x="306" y="128" width="368" height="404" rx="14" fill="url(#redHatch)"/>
        <line x1="306" y1="128" x2="306" y2="532" stroke="#D94545" stroke-width="2.4" stroke-dasharray="7 7" stroke-opacity="0.6"/>
        <line x1="674" y1="128" x2="674" y2="532" stroke="#D94545" stroke-width="2.4" stroke-dasharray="7 7" stroke-opacity="0.6"/>

        <!-- Hand-drawn Y & X axes -->
        <path d="M112 536 C111 380, 113 225, 112 72" stroke="#222420" stroke-width="4" stroke-linecap="round"/>
        <path d="M100 92 L112 69 L124 92" stroke="#222420" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M108 532 C340 534, 620 531, 882 533" stroke="#222420" stroke-width="4" stroke-linecap="round"/>
        <path d="M862 521 L885 533 L862 545" stroke="#222420" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>

        <!-- Subtle horizontal recall guide lines -->
        <line x1="116" y1="148" x2="868" y2="148" stroke="#9B9E94" stroke-width="1.6" stroke-dasharray="6 8" stroke-opacity="0.6"/>
        <line x1="116" y1="450" x2="868" y2="450" stroke="#9B9E94" stroke-width="1.6" stroke-dasharray="6 8" stroke-opacity="0.6"/>

        <!-- Hand-drawn U-shaped recall curve -->
        <path d="M150 146 C222 156, 266 296, 322 386 C378 468, 602 470, 658 386 C714 296, 758 156, 830 146"
              stroke="#191B17" stroke-width="7.5" stroke-linecap="round" fill="none"/>

        <!-- Green peak highlight arcs -->
        <path d="M150 146 C192 150, 224 188, 250 244" stroke="#2EAD4E" stroke-width="8.5" stroke-linecap="round" fill="none"/>
        <path d="M730 244 C756 188, 788 150, 830 146" stroke="#2EAD4E" stroke-width="8.5" stroke-linecap="round" fill="none"/>

        <!-- Red blind-spot bottom arc -->
        <path d="M322 386 C378 468, 602 470, 658 386" stroke="#DC3A3A" stroke-width="8.5" stroke-linecap="round" fill="none"/>

        <!-- Peak & trough anchor dots -->
        <circle cx="158" cy="147" r="12" fill="#27AE4D" stroke="#F6F7F1" stroke-width="4"/>
        <circle cx="822" cy="147" r="12" fill="#27AE4D" stroke="#F6F7F1" stroke-width="4"/>
        <circle cx="490" cy="447" r="13" fill="#D93636" stroke="#F6F7F1" stroke-width="4"/>

        <!-- Arrow directly from centered Blind Spot box down to red dot -->
        <path d="M490 306 C490 348, 490 392, 490 422" stroke="#C53030" stroke-width="4" stroke-linecap="round"/>
        <path d="M477 406 L490 426 L503 406" stroke="#C53030" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>

        <!-- Y-Axis Label -->
        <text x="34" y="308" transform="rotate(-90 34 308)" text-anchor="middle"
              font-family="Plus Jakarta Sans, Inter, sans-serif" font-size="29" font-weight="800" fill="#242622" letter-spacing="0.05em">
          {y_label}
        </text>
        <text x="96" y="156" text-anchor="end" font-family="Plus Jakarta Sans, sans-serif" font-size="22" font-weight="800" fill="#464942">HIGH</text>
        <text x="96" y="458" text-anchor="end" font-family="Plus Jakarta Sans, sans-serif" font-size="22" font-weight="800" fill="#464942">LOW</text>

        <!-- X-Axis Labels (GIANT one-glance!) -->
        <text x="180" y="592" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="31" font-weight="800" fill="#181A16">{x_left}</text>
        <text x="335" y="592" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="30" font-weight="700" fill="#7C7F76">→</text>
        <text x="490" y="592" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="31" font-weight="800" fill="#B83131">{x_mid}</text>
        <text x="645" y="592" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="30" font-weight="700" fill="#7C7F76">→</text>
        <text x="800" y="592" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="31" font-weight="800" fill="#181A16">{x_right}</text>
      </svg>

      <!-- Left green peak tag -->
      <div style="position:absolute; left:112px; top:14px; background:#E7F8EC; border:2.5px solid #4FB968; color:#187330;
                  padding:10px 24px; border-radius:999px; font-size:28px; font-weight:800; box-shadow:0 4px 12px rgba(20,21,18,0.07);">
        ✓ {peak_left}
      </div>

      <!-- Right green peak tag -->
      <div style="position:absolute; right:4px; top:14px; background:#E7F8EC; border:2.5px solid #4FB968; color:#187330;
                  padding:10px 24px; border-radius:999px; font-size:28px; font-weight:800; box-shadow:0 4px 12px rgba(20,21,18,0.07);">
        ✓ {peak_right}
      </div>

      <!-- Red Blind Spot center callout (dead-centered at x=490!) -->
      <div style="position:absolute; left:490px; top:154px; transform:translateX(-50%); background:#FFFFFF;
                  border:2.5px solid #DC5E5E; border-radius:16px; padding:20px 26px; text-align:center;
                  box-shadow:0 12px 26px rgba(185, 48, 48, 0.14); width:338px;">
        <div style="font-size:31px; font-weight:900; color:#B92E2E; letter-spacing:0.015em;">{dip_title}</div>
        <div style="font-size:26px; font-weight:600; color:#3F413B; margin-top:6px;">{dip_sub}</div>
      </div>
    </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:10px;">
        {format_rich_text(headline)}
      </div>
      {diagram_html}
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_prop_split_cards(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Two rich split comparison cards with huge studio props and giant one-glance copy."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    subhead = str(slide.get("subhead") or "")
    align = str(slide.get("header_align") or "left")
    hl_size = int(slide.get("headline_size", 84))
    left_card = slide.get("left") or {}
    right_card = slide.get("right") or {}

    def render_split_card(card: dict[str, Any]) -> str:
        tone = str(card.get("dot") or "green").lower()
        dot_hex = "#27AE4D" if tone == "green" else "#D93636"
        border_tint = "#B2DCB9" if tone == "green" else "#E6B4B4"
        hdr_bg = "#EFF8F1" if tone == "green" else "#FBF0F0"
        title = html_lib.escape(str(card.get("title") or ""))
        body_text = format_rich_text(str(card.get("body") or ""))
        prop_h = int(card.get("prop_height", 355))
        prop_html = ""
        if card.get("prop"):
            prop_html = (
                f'<div style="flex:1; min-height:{prop_h}px; display:flex; align-items:center; justify-content:center; '
                f'padding:14px 4px 16px 4px;">'
                + render_prop_img(card.get("prop"), base_dir, f"max-height:{prop_h}px; max-width:94%;")
                + "</div>"
            )
        return f"""
        <div class="win-card" style="flex:1; display:flex; flex-direction:column; border-color:{border_tint};">
          <div class="win-header" style="background:{hdr_bg}; display:flex; align-items:center; gap:14px; padding:20px 24px;">
            <span style="width:16px; height:16px; border-radius:50%; background:{dot_hex}; flex-shrink:0;"></span>
            <span style="font-size:24px; font-weight:800; color:#1D1F1B; letter-spacing:0.045em;">{title}</span>
          </div>
          <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:16px 26px 28px 26px; background:#FFFFFF;">
            {prop_html}
            <div style="font-size:32px; font-weight:700; line-height:1.28; color:#151714; border-top:1.5px solid #E6E7E0; padding-top:22px;">
              {body_text}
            </div>
          </div>
        </div>"""

    subhead_html = ""
    if subhead:
        subhead_html = (
            f'<div style="font-size:28px; font-weight:600; color:#454840; line-height:1.34; '
            f'margin-top:16px; margin-bottom:28px; max-width:860px;">{format_rich_text(subhead)}</div>'
        )
    else:
        subhead_html = '<div style="height:36px;"></div>'

    body = f"""
    <div class="slide">
      <div style="position:relative;">
        {render_eyebrow(eyebrow, align=align)}
        <div class="headline" style="font-size:{hl_size}px; text-align:{align}; max-width:740px;">
          {format_rich_text(headline)}
        </div>
        {render_rubber_stamp(slide.get("stamp"), "right:0px; top:74px;")}
      </div>
      {subhead_html}
      <div style="display:flex; gap:28px; flex:1; position:relative; margin-bottom:32px;">
        {render_split_card(left_card)}
        {render_split_card(right_card)}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_pollution_flow(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Left ink-blot cutout + giant scannable punchlines paired with right chat-thread pollution window card."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 84))
    paragraphs = slide.get("paragraphs") or []
    thread_header = html_lib.escape(str(slide.get("thread_header") or "RE-READS EVERYTHING"))
    messages = slide.get("messages") or []

    paras_html = "".join(
        f'<p style="font-size:32px; font-weight:700; line-height:1.28; color:#181A16; margin-bottom:20px;">{format_rich_text(str(p))}</p>'
        for p in paragraphs
    )

    msgs_html = []
    for m in messages:
        role = html_lib.escape(str(m.get("role") or ""))
        text = format_rich_text(str(m.get("text") or ""))
        state = str(m.get("state") or "bad").lower()
        if state == "bad":
            msgs_html.append(
                f"""<div style="background:#FDF2F2; border:2px solid #E5A0A0; border-radius:14px; padding:16px 20px; margin-bottom:16px;">
                  <div style="font-size:18px; font-weight:800; color:#B93232; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:4px;">✕ {role}</div>
                  <div style="font-size:28px; font-weight:700; color:#8A2D2D; text-decoration:line-through; text-decoration-color:#D93636; text-decoration-thickness:2.8px;">{text}</div>
                </div>"""
            )
        elif state == "user":
            msgs_html.append(
                f"""<div style="background:#F2F3EE; border:2px solid #D2D3CC; border-radius:14px; padding:16px 20px; margin-bottom:16px;">
                  <div style="font-size:18px; font-weight:800; color:#4D5048; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:4px;">{role}</div>
                  <div style="font-size:28px; font-weight:700; color:#171915;">{text}</div>
                </div>"""
            )
        else:
            msgs_html.append(
                f"""<div style="background:#FFF5F5; border:2.5px dashed #D93636; border-radius:14px; padding:17px 20px; margin-top:24px; position:relative;">
                  <div style="font-size:18px; font-weight:900; color:#B93232; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:4px;">{role}</div>
                  <div style="font-size:28px; font-weight:800; color:#151714;">{text}</div>
                </div>"""
            )

    magnet_arrow = """
    <svg width="86" height="350" viewBox="0 0 86 350" fill="none" style="position:absolute; right:-26px; top:58px; z-index:10;">
      <path d="M16 14 C78 62, 78 248, 22 326" stroke="#D13232" stroke-width="5" stroke-linecap="round" fill="none"/>
      <path d="M16 226 C50 238, 60 280, 26 322" stroke="#D13232" stroke-width="3.6" stroke-opacity="0.8" stroke-linecap="round" fill="none"/>
      <path d="M32 298 L17 330 L51 324" stroke="#D13232" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </svg>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:28px;">
        {format_rich_text(headline)}
      </div>
      <div style="display:flex; gap:32px; flex:1; align-items:center; margin-bottom:30px;">
        <!-- Left column: ink blot cutout + giant punchlines -->
        <div style="flex:0.96; display:flex; flex-direction:column; justify-content:center; gap:26px;">
          <div style="display:flex; justify-content:center; align-items:center;">
            {render_prop_img(slide.get("prop"), base_dir, "width:355px; max-height:320px;")}
          </div>
          <div>{paras_html}</div>
        </div>
        <!-- Right column: chat thread card with red magnet feedback loop -->
        <div style="flex:1.12; position:relative; display:flex; flex-direction:column; justify-content:center;">
          <div class="win-card" style="overflow:visible;">
            <div class="win-header" style="border-radius:14px 14px 0 0;">{thread_header}</div>
            <div class="win-body" style="padding:22px 24px 26px 24px; position:relative;">
              {"".join(msgs_html)}
              {magnet_arrow}
            </div>
          </div>
        </div>
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_prompt_card_workflow(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Save-worthy copy-paste prompt UI card + 3 giant one-glance green-check steps."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 86))
    card_header = html_lib.escape(str(slide.get("card_header") or "COPY-PASTE PROMPT"))
    prompt_text = format_rich_text(str(slide.get("prompt_text") or ""))
    steps = slide.get("steps") or []

    steps_html = "".join(
        f"""<div style="display:flex; align-items:center; gap:20px; padding:20px 26px; background:#FFFFFF;
                        border:1.5px solid #D5D6CF; border-radius:16px; box-shadow:0 5px 14px rgba(20,21,18,0.05);">
          {icon_svg("check", filled=True, size=40)}
          <span style="font-size:32px; font-weight:700; color:#151714; line-height:1.22;">{format_rich_text(str(st))}</span>
        </div>"""
        for st in steps
    )

    copy_badge = """
    <span style="margin-left:auto; display:inline-flex; align-items:center; gap:8px; font-size:19px; font-weight:800;
                 color:#1E7E36; background:#E7F8EC; border:2px solid #6ECA84; padding:6px 15px; border-radius:9px; letter-spacing:0.04em;">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><rect x="9" y="9" width="11" height="11" rx="2" stroke="#1E7E36" stroke-width="2.4"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" stroke="#1E7E36" stroke-width="2.4"/></svg>
      COPY
    </span>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:34px;">
        {format_rich_text(headline)}
      </div>
      <div class="win-card" style="border:2px solid #C6C8BF; margin-bottom:28px;">
        <div class="win-header" style="display:flex; align-items:center; gap:12px;">
          <span>{card_header}</span>
          {copy_badge}
        </div>
        <div class="win-body" style="padding:30px 32px; background:#FFFFFF;">
          <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:30px; font-weight:500; line-height:1.45; color:#141512;
                      background:#F7F8F3; border-left:6px solid #35B848; padding:26px 28px; border-radius:0 12px 12px 0;">
            {prompt_text}
          </div>
        </div>
      </div>
      <div style="display:flex; flex-direction:column; gap:16px; margin-bottom:28px;">
        {steps_html}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_survival_checklist_cta(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Two-column DON'T (crimson) vs DO (green) paired survival checklist with giant one-glance text."""
    eyebrow = slide.get("eyebrow") or "SURVIVAL GUIDE"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 82))
    left_title = html_lib.escape(str(slide.get("left_title") or "DON'T"))
    right_title = html_lib.escape(str(slide.get("right_title") or "DO"))
    pairs = slide.get("pairs") or []

    rows_html = []
    for idx_p, p in enumerate(pairs):
        dont_txt = format_rich_text(str(p.get("dont") or ""))
        do_txt = format_rich_text(str(p.get("do") or ""))
        border_b = "none" if idx_p == len(pairs) - 1 else "1.5px solid #E0E1DA"
        rows_html.append(
            f"""<div style="display:flex; align-items:center; gap:16px; padding:27px 0; border-bottom:{border_b};">
              <div style="flex:1; display:flex; align-items:center; gap:14px; font-size:29px; font-weight:600; color:#352727; line-height:1.22;">
                {icon_svg("cross", filled=False, size=34)}
                <span>{dont_txt}</span>
              </div>
              <div style="color:#85897F; font-size:28px; font-weight:800; flex-shrink:0;">→</div>
              <div style="flex:1.12; display:flex; align-items:center; gap:14px; font-size:29px; font-weight:700; color:#141713; line-height:1.22;">
                {icon_svg("check", filled=True, size=34)}
                <span>{do_txt}</span>
              </div>
            </div>"""
        )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:38px;">
        {format_rich_text(headline)}
      </div>
      <div class="win-card" style="padding:26px 32px 10px 32px; margin-bottom:30px;">
        <div style="display:flex; align-items:center; gap:16px; padding-bottom:20px; border-bottom:2px solid #E3E4DD;">
          <div style="flex:1;">
            <span class="hl hl-red" style="font-family:'Playfair','Playfair Display',Georgia,serif; font-variation-settings:'wght' 760,'wdth' 87.5,'opsz' 72; font-weight:760; font-size:40px; text-transform:uppercase; padding:4px 22px 8px 22px;">
              {left_title}
            </span>
          </div>
          <div style="width:28px; flex-shrink:0;"></div>
          <div style="flex:1.12;">
            <span class="hl hl-green" style="font-family:'Playfair','Playfair Display',Georgia,serif; font-variation-settings:'wght' 760,'wdth' 87.5,'opsz' 72; font-weight:760; font-size:40px; text-transform:uppercase; padding:4px 22px 8px 22px;">
              {right_title}
            </span>
          </div>
        </div>
        <div>{"".join(rows_html)}</div>
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


BUILDERS = {
    "cover_vs": build_cover_vs,
    "cover_card": build_cover_card,
    "cover_marker": build_cover_marker,
    "cover_typo": build_cover_typo,
    "cover_blur_list": build_cover_blur_list,
    "trap_progression": build_trap_progression,
    "u_curve_diagram": build_u_curve_diagram,
    "prop_split_cards": build_prop_split_cards,
    "pollution_flow": build_pollution_flow,
    "prompt_card_workflow": build_prompt_card_workflow,
    "survival_checklist_cta": build_survival_checklist_cta,
    "two_col_cards": build_two_col_cards,
    "anatomy_list": build_anatomy_list,
    "checklist_vs": build_checklist_vs,
    "stacked_flow": build_stacked_flow,
    "grid_steps": build_grid_steps,
    "bar_chart": build_bar_chart,
    "cta_scroll": build_cta_scroll,
}


def build_slide_html(
    slide: dict[str, Any],
    *,
    index: int,
    total: int,
    handle: str = "@chalshubham",
    base_dir: Path | None = None,
) -> str:
    kind = str(slide.get("type") or "").strip().lower()
    if kind not in BUILDERS:
        raise ValueError(f"Slide {index}: unknown type '{kind}'. Valid types: {sorted(VALID_ARCHETYPES)}")
    body = BUILDERS[kind](slide, index, total, handle, base_dir)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>{base_styles()}</style>
</head>
<body>{body}</body>
</html>"""


def render_spec_to_dir(
    spec: dict[str, Any],
    out_dir: Path,
    *,
    base_dir: Path | None = None,
    forbid_em_dash: bool = True,
    make_pdf: bool = False,
) -> list[dict[str, Any]]:
    slides = spec.get("slides") or []
    if not slides:
        raise ValueError("Spec contains no slides.")
    handle = str(spec.get("handle") or "@chalshubham")
    out_dir.mkdir(parents=True, exist_ok=True)
    total = len(slides)

    html_docs = [
        build_slide_html(s, index=i, total=total, handle=handle, base_dir=base_dir)
        for i, s in enumerate(slides, start=1)
    ]

    results: list[dict[str, Any]] = []
    pil_images: list[Image.Image] = []

    with sync_playwright() as p:
        launch_kwargs: dict[str, Any] = {"headless": True}
        if Path(CHROME_EXE).exists():
            launch_kwargs["executable_path"] = CHROME_EXE
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)

        for idx, doc in enumerate(html_docs, start=1):
            page.set_content(doc, wait_until="load")
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")

            metrics = page.evaluate(
                """() => {
                  const el = document.querySelector('.slide') || document.body;
                  return {
                    scrollW: el.scrollWidth,
                    scrollH: el.scrollHeight,
                    text: document.body.innerText || ''
                  };
                }"""
            )
            if metrics["scrollW"] > 1080 or metrics["scrollH"] > 1350:
                raise RuntimeError(
                    f"Slide {idx:02d} overflow detected: {metrics['scrollW']}x{metrics['scrollH']} > 1080x1350"
                )
            if forbid_em_dash and ("\u2014" in metrics["text"] or "\u2013" in metrics["text"]):
                raise RuntimeError(f"Slide {idx:02d} contains forbidden em-dash or en-dash in rendered text.")

            png_bytes = page.screenshot(type="png", full_page=False)
            im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
            assert im.size == (1080, 1350), f"Unexpected size {im.size}"
            out_path = out_dir / f"slide_{idx:02d}.jpg"
            im.save(out_path, "JPEG", quality=93, optimize=True, progressive=False, subsampling=0)
            pil_images.append(im)
            results.append(
                {
                    "index": idx,
                    "path": str(out_path),
                    "width": 1080,
                    "height": 1350,
                    "bytes": out_path.stat().st_size,
                }
            )
        browser.close()

    if make_pdf and pil_images:
        pdf_path = out_dir / "linkedin_carousel.pdf"
        pil_images[0].save(pdf_path, "PDF", resolution=150.0, save_all=True, append_images=pil_images[1:])

    return results


def main() -> int:
    ap = argparse.ArgumentParser(description="Render @chalshubham editorial_grid_v1 carousels from JSON spec.")
    ap.add_argument("--spec", required=True, help="Path to editorial_grid JSON spec.")
    ap.add_argument("--out", required=True, help="Output directory for slide_01.jpg .. slide_NN.jpg.")
    ap.add_argument("--pdf", action="store_true", help="Also generate linkedin_carousel.pdf alongside JPEGs.")
    ap.add_argument("--allow-dash", action="store_true", help="Disable strict zero em-dash/en-dash check.")
    args = ap.parse_args()

    spec_path = Path(args.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    results = render_spec_to_dir(
        spec,
        Path(args.out).resolve(),
        base_dir=spec_path.parent,
        forbid_em_dash=not args.allow_dash,
        make_pdf=args.pdf,
    )
    print(json.dumps({"ok": True, "slides": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
