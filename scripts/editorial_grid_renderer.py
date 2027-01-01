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
    "cover_shrink_hook",
    "size_problem_visual",
    "number_round_compare",
    "size_bars_analogy",
    "teacher_student_flow",
    "two_tricks_combo",
    "big_wins_list",
    "cover_gps_map",
    "word_to_gps_flow",
    "meaning_map_2d",
    "word_math_map",
    "search_compare_cards",
    "everything_one_map",
    "cover_hook_cutout",
    "cover_poster_hook",
    "moe_all_awake",
    "moe_hospital_split",
    "moe_router_diagram",
    "moe_brain_meter",
    "moe_grid_compare",
    "gpu_simple_math",
    "gpu_kitchen_split",
    "gpu_lanes_race",
    "gpu_pixels_to_ai",
    "gpu_nvidia_moat",
    "voice_lag_timeline",
    "voice_relay_race",
    "voice_lost_tone",
    "voice_native_wire",
    "voice_interrupt_split",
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


def make_poster_brush_uri(top_hex: str, bot_hex: str, mid_hex: str, opacity: float = 0.88) -> str:
    """Two-pass broad chisel-tip poster highlighter stroke with stepped dual-swipe edges."""
    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 96' preserveAspectRatio='none'>
      <path d='M7 14 C86 9, 224 7, 304 8 C312 8, 315 13, 312 22 C310 30, 307 38, 300 44 C222 47, 88 48, 12 45 C5 44, 3 34, 4 24 C5 17, 5 14, 7 14 Z'
            fill='{top_hex}' fill-opacity='{opacity:.2f}'/>
      <path d='M16 46 C94 42, 232 41, 310 43 C317 44, 319 52, 316 62 C313 72, 311 81, 302 84 C220 88, 92 90, 17 88 C10 88, 8 79, 9 68 C10 57, 10 47, 16 46 Z'
            fill='{bot_hex}' fill-opacity='{opacity:.2f}'/>
      <path d='M14 41 C98 37, 226 37, 302 40 L298 52 C222 55, 96 55, 15 52 Z'
            fill='{mid_hex}' fill-opacity='{min(0.95, opacity * 0.50):.2f}'/>
      <path d='M286 12 L310 11 M284 26 L308 25 M288 52 L315 51 M282 74 L308 75 M5 24 L25 23 M10 72 L30 71'
            stroke='{top_hex}' stroke-width='3' stroke-linecap='round' stroke-opacity='0.52'/>
    </svg>"""
    return svg_data_uri(svg)


POSTER_BRUSH_GREEN = make_poster_brush_uri("#3DC552", "#2EB744", "#1FA236", 0.88)
POSTER_BRUSH_RED = make_poster_brush_uri("#FA242A", "#EE1B22", "#D91018", 0.88)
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
  .poster-headline {{
    font-family: 'Fraunces', 'Playfair', 'Playfair Display', Georgia, serif;
    font-variation-settings: 'wght' 760, 'opsz' 96, 'SOFT' 72, 'WONK' 0;
    font-weight: 760;
    color: #111210;
    letter-spacing: -0.03em;
    line-height: 1.22;
    text-align: center;
  }}
  .poster-line {{
    white-space: nowrap;
  }}
  .poster-plain {{
    display: inline-block;
    transform: scaleY(1.15);
    transform-origin: center center;
  }}
  .poster-hl {{
    display: inline-block;
    position: relative;
    padding: 0 18px;
    margin: 0 -6px;
  }}
  .poster-brush {{
    position: absolute;
    left: -34px;
    right: -34px;
    top: 7%;
    bottom: 5%;
    background-repeat: no-repeat;
    background-size: 100% 100%;
    background-position: center center;
    mix-blend-mode: multiply;
    pointer-events: none;
  }}
  .poster-brush-red {{
    background-image: url("{POSTER_BRUSH_RED}");
    transform: rotate(-0.75deg);
  }}
  .poster-brush-green {{
    background-image: url("{POSTER_BRUSH_GREEN}");
    transform: rotate(-0.55deg);
  }}
  .poster-ink {{
    display: inline-block;
    position: relative;
    transform: scaleY(1.15);
    transform-origin: center center;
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


def build_cover_shrink_hook(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Visual hook cover: Giant AI server room shrinking through 2 tricks into a pocket phone."""
    eyebrow = slide.get("eyebrow") or "AI EXPLAINED SIMPLY"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 86))
    left_label = html_lib.escape(str(slide.get("left_label") or "GIANT AI"))
    left_size = html_lib.escape(str(slide.get("left_size") or "500 GB"))
    left_sub = html_lib.escape(str(slide.get("left_sub") or "Whole room of computers"))
    mid_pill = html_lib.escape(str(slide.get("mid_pill") or "2 TRICKS"))
    mid_sub = html_lib.escape(str(slide.get("mid_sub") or "100x SMALLER"))
    right_label = html_lib.escape(str(slide.get("right_label") or "YOUR PHONE"))
    right_size = html_lib.escape(str(slide.get("right_size") or "4 GB"))
    right_sub = html_lib.escape(str(slide.get("right_sub") or "Fits in your pocket"))
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))

    server_svg = """
    <svg width="260" height="226" viewBox="0 0 248 214" fill="none">
      <rect x="14" y="10" width="220" height="56" rx="10" fill="#1E201D" stroke="#141512" stroke-width="3"/>
      <circle cx="44" cy="38" r="7" fill="#F04848"/>
      <circle cx="68" cy="38" r="7" fill="#F2B84B"/>
      <rect x="96" y="30" width="114" height="16" rx="5" fill="#3B3E38"/>

      <rect x="14" y="79" width="220" height="56" rx="10" fill="#1E201D" stroke="#141512" stroke-width="3"/>
      <circle cx="44" cy="107" r="7" fill="#F04848"/>
      <circle cx="68" cy="107" r="7" fill="#F2B84B"/>
      <rect x="96" y="99" width="114" height="16" rx="5" fill="#3B3E38"/>

      <rect x="14" y="148" width="220" height="56" rx="10" fill="#1E201D" stroke="#141512" stroke-width="3"/>
      <circle cx="44" cy="176" r="7" fill="#F04848"/>
      <circle cx="68" cy="176" r="7" fill="#F2B84B"/>
      <rect x="96" y="168" width="114" height="16" rx="5" fill="#3B3E38"/>
    </svg>"""

    funnel_svg = """
    <svg width="160" height="196" viewBox="0 0 160 196" fill="none">
      <!-- Clean unified shrinking funnel + bold right chevron (zero overlapping strokes) -->
      <path d="M6 16 L102 64 L102 44 L152 98 L102 152 L102 132 L6 180 Z"
            fill="#E3F7E8" stroke="#26A246" stroke-width="4" stroke-linejoin="round"/>
      <path d="M32 98 L120 98" stroke="#1F8D3C" stroke-width="6.5" stroke-linecap="round"/>
      <path d="M104 82 L123 98 L104 114" stroke="#1F8D3C" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""

    visual_html = f"""
    <div style="flex:1; display:flex; align-items:center; justify-content:space-between; gap:14px; margin:16px 0 8px 0; position:relative; z-index:4;">
      <!-- LEFT: Giant AI Room Card -->
      <div class="win-card" style="width:394px; height:580px; border:2.5px solid #E3A8A8; display:flex; flex-direction:column;">
        <div class="win-header" style="background:#FBF0F0; display:flex; align-items:center; gap:12px; padding:18px 24px;">
          <span style="width:16px; height:16px; border-radius:50%; background:#D93636; flex-shrink:0;"></span>
          <span style="font-size:24px; font-weight:800; color:#9C2424; letter-spacing:0.05em;">{left_label}</span>
        </div>
        <div style="flex:1; display:flex; flex-direction:column; align-items:center; justify-content:space-between; padding:30px 24px 32px 24px; text-align:center; background:#FFFFFF;">
          {server_svg}
          <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:62px; font-weight:700; color:#C52B2B; line-height:1; letter-spacing:-0.03em;">
            {left_size}
          </div>
          <div style="font-size:32px; font-weight:700; color:#181A16; line-height:1.2;">
            {left_sub}
          </div>
        </div>
      </div>

      <!-- CENTER: Tapered Shrink Funnel -->
      <div style="width:168px; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:18px; flex-shrink:0;">
        <div style="background:#E7F8EC; border:2.5px solid #4FB968; color:#187330; font-size:23px; font-weight:900;
                    letter-spacing:0.05em; padding:10px 20px; border-radius:999px; white-space:nowrap; box-shadow:0 6px 14px rgba(34,153,66,0.12);">
          {mid_pill}
        </div>
        {funnel_svg}
        <div style="font-size:25px; font-weight:900; color:#1B7B34; letter-spacing:0.03em; text-align:center; line-height:1.15;">
          {mid_sub}
        </div>
      </div>

      <!-- RIGHT: Sleek Pocket Phone Frame -->
      <div style="width:318px; height:474px; background:#FFFFFF; border:8px solid #181A17; border-radius:42px;
                  box-shadow:0 20px 40px rgba(20,21,18,0.16); display:flex; flex-direction:column; align-items:center;
                  justify-content:space-between; padding:20px 24px 32px 24px; text-align:center; position:relative;">
        <div style="width:94px; height:14px; border-radius:999px; background:#181A17;"></div>
        <div style="display:flex; flex-direction:column; align-items:center; gap:16px; margin-top:4px;">
          {icon_svg("check", filled=True, size=70)}
          <div style="font-size:25px; font-weight:900; color:#1B7B34; letter-spacing:0.05em; text-transform:uppercase;">
            {right_label}
          </div>
          <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:66px; font-weight:700; color:#141512; line-height:1; letter-spacing:-0.03em;">
            {right_size}
          </div>
        </div>
        <div style="font-size:31px; font-weight:700; color:#181A16; line-height:1.2; padding-top:16px; border-top:2px solid #E5E7E0; width:100%;">
          {right_sub}
        </div>
      </div>
    </div>"""

    body = f"""
    <div class="slide" style="padding-top:78px; padding-bottom:96px;">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; line-height:1.05; margin-top:6px;">
        {format_rich_text(headline)}
      </div>
      {visual_html}
      <div class="byline" style="margin-top:8px; font-size:29px;">{byline}</div>
      {render_footer(index, total, handle, is_cover=True)}
    </div>"""
    return body


def build_size_problem_visual(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Zero-cutout size scale comparison bar + 3 giant toddler-clear numbered rules."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 76))
    big_label = html_lib.escape(str(slide.get("big_label") or "GIANT AI"))
    big_bar_text = html_lib.escape(str(slide.get("big_bar_text") or "WHOLE ROOM OF COMPUTERS"))
    small_label = html_lib.escape(str(slide.get("small_label") or "YOUR PHONE"))
    small_callout = html_lib.escape(str(slide.get("small_callout") or "100x smaller space!"))
    card_header = html_lib.escape(str(slide.get("card_header") or "WHY IT DOESN'T FIT"))
    points = slide.get("points") or []

    scale_html = f"""
    <div class="win-card" style="padding:30px 34px; margin-bottom:32px;">
      <div style="margin-bottom:26px;">
        <div style="display:flex; justify-content:space-between; align-items:baseline; margin-bottom:10px;">
          <span style="font-size:27px; font-weight:800; color:#B52C2C; letter-spacing:0.04em; text-transform:uppercase;">{big_label}</span>
          <span style="font-family:'DM Mono',monospace; font-size:27px; font-weight:700; color:#B52C2C;">500+ GB</span>
        </div>
        <div style="width:100%; height:62px; border-radius:10px; background-image:url('{BRUSH_RED_VIVID}'); background-size:100% 100%;
                    display:flex; align-items:center; padding:0 36px;">
          <span style="font-size:28px; font-weight:800; color:#FFFFFF; letter-spacing:0.02em; text-shadow:0 1px 4px rgba(0,0,0,0.22);">{big_bar_text}</span>
        </div>
      </div>

      <div>
        <div style="display:flex; justify-content:space-between; align-items:baseline; margin-bottom:10px;">
          <span style="font-size:27px; font-weight:800; color:#1D7F38; letter-spacing:0.04em; text-transform:uppercase;">{small_label}</span>
          <span style="font-family:'DM Mono',monospace; font-size:27px; font-weight:700; color:#1D7F38;">4 GB</span>
        </div>
        <div style="display:flex; align-items:center; gap:18px;">
          <div style="width:56px; height:56px; border-radius:10px; background-image:url('{BRUSH_GREEN_VIVID}'); background-size:100% 100%; flex-shrink:0;"></div>
          <svg width="46" height="22" viewBox="0 0 46 22" fill="none" style="flex-shrink:0;">
            <path d="M44 11 L6 11" stroke="#1D7F38" stroke-width="4" stroke-linecap="round"/>
            <path d="M16 3 L5 11 L16 19" stroke="#1D7F38" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span style="font-size:32px; font-weight:800; color:#1D7F38;">{small_callout}</span>
        </div>
      </div>
    </div>"""

    rows_html = []
    for idx_p, pt in enumerate(points, start=1):
        border_b = "none" if idx_p == len(points) else "1.5px solid #E8E9E2"
        rows_html.append(
            f"""<div style="display:flex; align-items:center; gap:22px; padding:28px 0; border-bottom:{border_b};">
              <span style="width:50px; height:50px; border-radius:50%; background:#161614; color:#F6F7F1;
                           display:inline-flex; align-items:center; justify-content:center; font-size:27px; font-weight:800; flex-shrink:0;">{idx_p}</span>
              <span style="font-size:35px; font-weight:700; color:#151714; line-height:1.22;">{format_rich_text(str(pt))}</span>
            </div>"""
        )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:36px;">
        {format_rich_text(headline)}
      </div>
      {scale_html}
      <div class="win-card" style="margin-bottom:28px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:10px 32px;">{"".join(rows_html)}</div>
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_number_round_compare(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Zero-cutout giant number rounding visual (e.g., 0.38492014 -> 0.38) for Quantization."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 82))
    top_title = html_lib.escape(str(slide.get("top_title") or "LONG NUMBER · TOO BIG"))
    keep_digits = html_lib.escape(str(slide.get("keep_digits") or "0.38"))
    drop_digits = html_lib.escape(str(slide.get("drop_digits") or "492014"))
    top_desc = format_rich_text(str(slide.get("top_desc") or ""))
    arrow_label = html_lib.escape(str(slide.get("arrow_label") or "ROUND IT DOWN · 4x SMALLER"))
    bot_title = html_lib.escape(str(slide.get("bot_title") or "SHORT NUMBER · JUST RIGHT"))
    bot_badge = html_lib.escape(str(slide.get("bot_badge") or "4x SMALLER"))
    bot_desc = format_rich_text(str(slide.get("bot_desc") or ""))

    arrow_html = f"""
    <div style="display:flex; align-items:center; justify-content:center; gap:20px; margin:24px 0;">
      <svg width="46" height="60" viewBox="0 0 46 60" fill="none">
        <path d="M23 4 L23 48" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M8 34 L23 51 L38 34" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <div style="background:#E7F8EC; border:2.5px solid #4FB968; color:#187330; font-size:26px; font-weight:900;
                  letter-spacing:0.045em; padding:13px 28px; border-radius:999px; text-transform:uppercase;">
        {arrow_label}
      </div>
      <svg width="46" height="60" viewBox="0 0 46 60" fill="none">
        <path d="M23 4 L23 48" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M8 34 L23 51 L38 34" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:36px;">
        {format_rich_text(headline)}
      </div>

      <!-- TOP CARD: Long Heavy Number -->
      <div class="win-card" style="border:2px solid #E4B2B2;">
        <div class="win-header" style="background:#FBF0F0; display:flex; align-items:center; gap:14px;">
          <span style="width:16px; height:16px; border-radius:50%; background:#D93636;"></span>
          <span style="color:#9E2424;">{top_title}</span>
        </div>
        <div class="win-body" style="padding:32px 34px 36px 34px; text-align:center;">
          <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:76px; font-weight:700; letter-spacing:-0.02em; line-height:1.05; margin-bottom:18px;">
            <span style="color:#141512;">{keep_digits}</span><span style="color:#D63636; opacity:0.58; text-decoration:line-through; text-decoration-thickness:6px; text-decoration-color:#D92626;">{drop_digits}</span>
          </div>
          <div style="font-size:34px; font-weight:700; color:#232521; line-height:1.25;">{top_desc}</div>
        </div>
      </div>

      {arrow_html}

      <!-- BOTTOM CARD: Short Rounded Number -->
      <div class="win-card" style="border:2.5px solid #8CD19B; margin-bottom:30px;">
        <div class="win-header" style="background:#EAF8EE; display:flex; align-items:center; gap:14px;">
          <span style="width:16px; height:16px; border-radius:50%; background:#27AE4D;"></span>
          <span style="color:#187330;">{bot_title}</span>
          <span class="status-pill pill-green" style="font-size:21px; padding:6px 16px;">{bot_badge}</span>
        </div>
        <div class="win-body" style="padding:32px 34px 36px 34px; text-align:center;">
          <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:86px; font-weight:700; color:#1B7E35; letter-spacing:-0.02em; line-height:1.02; margin-bottom:16px;">
            {keep_digits}
          </div>
          <div style="font-size:34px; font-weight:700; color:#151714; line-height:1.25;">{bot_desc}</div>
        </div>
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_size_bars_analogy(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Enlarged 4-row horizontal memory-vs-smartness bar chart + giant everyday analogy callout."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 82))
    card_header = html_lib.escape(str(slide.get("card_header") or "SIZE VS. SMARTNESS"))
    bars = slide.get("bars") or []
    analogy_tag = html_lib.escape(str(slide.get("analogy_tag") or "REAL-LIFE TEST"))
    analogy_text = format_rich_text(str(slide.get("analogy_text") or ""))

    rows_html = []
    for idx_b, b in enumerate(bars):
        label = html_lib.escape(str(b.get("label") or ""))
        pct = max(6, min(100, int(b.get("percent", 50))))
        verdict = html_lib.escape(str(b.get("verdict") or ""))
        tone = str(b.get("tone") or "gray").lower()
        highlight_row = tone == "green"
        if tone == "green":
            bar_bg = f"url('{BRUSH_GREEN_VIVID}')"
            verdict_col = "#17722F"
            row_bg = "#F1FBF4"
            ico = icon_svg("check", filled=True, size=36)
        elif tone == "red":
            bar_bg = f"url('{BRUSH_RED_VIVID}')"
            verdict_col = "#B92B2B"
            row_bg = "#FFF6F6"
            ico = icon_svg("cross", filled=True, size=36)
        else:
            bar_bg = "linear-gradient(90deg, #989B92, #83867E)"
            verdict_col = "#3C3E38"
            row_bg = "transparent"
            ico = ""

        bar_w = max(28, int(round(270 * pct / 100.0)))
        border_b = "none" if idx_b == len(bars) - 1 else "1.5px solid #EAEBE4"
        rows_html.append(
            f"""<div style="display:flex; align-items:center; gap:18px; padding:26px 20px; border-bottom:{border_b};
                            background:{row_bg}; border-radius:{'12px' if highlight_row else '0'};">
              <span style="min-width:118px; font-family:'DM Mono',monospace; font-size:30px; font-weight:700; color:#141512; flex-shrink:0;">{label}</span>
              <div style="width:274px; flex-shrink:0; display:flex; align-items:center;">
                <div style="width:{bar_w}px; height:40px; border-radius:8px; background-image:{bar_bg}; background-size:100% 100%;"></div>
              </div>
              <div style="flex:1; display:flex; align-items:center; gap:10px; font-size:30px; font-weight:800; color:{verdict_col}; line-height:1.18;">
                {ico}
                <span>{verdict}</span>
              </div>
            </div>"""
        )

    analogy_html = f"""
    <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #2EAD4E; border-radius:16px;
                padding:28px 32px; box-shadow:0 8px 20px rgba(20,21,18,0.06); margin-bottom:28px;">
      <div style="display:inline-block; font-size:21px; font-weight:900; letter-spacing:0.06em; text-transform:uppercase;
                  color:#187330; background:#E7F8EC; border:1.5px solid #75CA8A; padding:6px 15px; border-radius:8px; margin-bottom:14px;">
        {analogy_tag}
      </div>
      <div style="font-size:34px; font-weight:700; color:#141512; line-height:1.28;">
        {analogy_text}
      </div>
    </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:34px;">
        {format_rich_text(headline)}
      </div>
      <div class="win-card" style="margin-bottom:28px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:12px 18px;">{"".join(rows_html)}</div>
      </div>
      {analogy_html}
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_teacher_student_flow(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Zero-cutout Teacher -> Student vertical flow with bold geometric icons and giant copy."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 80))
    top_title = html_lib.escape(str(slide.get("top_title") or "GIANT TEACHER AI"))
    top_badge = html_lib.escape(str(slide.get("top_badge") or "HUGE & SLOW"))
    top_main = format_rich_text(str(slide.get("top_main") or ""))
    top_sub = format_rich_text(str(slide.get("top_sub") or ""))
    arrow_label = html_lib.escape(str(slide.get("arrow_label") or "SHARES ONLY THE BEST LESSONS"))
    bot_title = html_lib.escape(str(slide.get("bot_title") or "TINY STUDENT AI"))
    bot_badge = html_lib.escape(str(slide.get("bot_badge") or "SMALL & FAST"))
    bot_main = format_rich_text(str(slide.get("bot_main") or ""))
    bot_sub = format_rich_text(str(slide.get("bot_sub") or ""))

    teacher_icon = """
    <div style="width:124px; height:124px; border-radius:24px; background:#FBF0F0; border:2.5px solid #E3A0A0;
                display:flex; align-items:center; justify-content:center; flex-shrink:0;">
      <svg width="72" height="72" viewBox="0 0 64 64" fill="none">
        <path d="M32 10 L58 23 L32 36 L6 23 Z" fill="#D93636" fill-opacity="0.18" stroke="#B82929" stroke-width="3.5" stroke-linejoin="round"/>
        <path d="M16 29 V44 C16 49 23 53 32 53 C41 53 48 49 48 44 V29" stroke="#B82929" stroke-width="3.5" stroke-linecap="round"/>
        <path d="M56 24 V42" stroke="#B82929" stroke-width="3.5" stroke-linecap="round"/>
      </svg>
    </div>"""

    student_icon = """
    <div style="width:124px; height:124px; border-radius:24px; background:#E9F8ED; border:2.5px solid #75CA8A;
                display:flex; align-items:center; justify-content:center; flex-shrink:0;">
      <svg width="72" height="72" viewBox="0 0 64 64" fill="none">
        <rect x="14" y="10" width="36" height="44" rx="8" fill="#27AE4D" fill-opacity="0.16" stroke="#1C7F37" stroke-width="3.5"/>
        <path d="M23 23 H41 M23 33 H41 M23 43 H34" stroke="#1C7F37" stroke-width="3.5" stroke-linecap="round"/>
        <circle cx="46" cy="46" r="11" fill="#27AE4D"/>
        <path d="M41.5 46.2 L44.7 49.4 L51 43" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </div>"""

    arrow_html = f"""
    <div style="display:flex; align-items:center; justify-content:center; gap:18px; margin:28px 0;">
      <svg width="46" height="64" viewBox="0 0 46 64" fill="none">
        <path d="M23 4 L23 52" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M8 38 L23 56 L38 38" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <div style="background:#E7F8EC; border:2.5px solid #4FB968; color:#187330; font-size:26px; font-weight:900;
                  letter-spacing:0.04em; padding:14px 28px; border-radius:999px; text-transform:uppercase;">
        {arrow_label}
      </div>
      <svg width="46" height="64" viewBox="0 0 46 64" fill="none">
        <path d="M23 4 L23 52" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M8 38 L23 56 L38 38" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:38px;">
        {format_rich_text(headline)}
      </div>

      <!-- TOP CARD: Giant Teacher AI -->
      <div class="win-card" style="border:2px solid #E4B2B2;">
        <div class="win-header" style="background:#FBF0F0; display:flex; align-items:center; gap:14px;">
          <span style="width:16px; height:16px; border-radius:50%; background:#D93636;"></span>
          <span style="color:#9E2424;">{top_title}</span>
          <span class="status-pill pill-red" style="font-size:20px;">{top_badge}</span>
        </div>
        <div class="win-body" style="padding:36px 34px; display:flex; align-items:center; gap:28px;">
          {teacher_icon}
          <div>
            <div style="font-size:36px; font-weight:800; color:#141512; line-height:1.2;">{top_main}</div>
            <div style="font-size:31px; font-weight:600; color:#474A43; margin-top:12px; line-height:1.25;">{top_sub}</div>
          </div>
        </div>
      </div>

      {arrow_html}

      <!-- BOTTOM CARD: Tiny Student AI -->
      <div class="win-card" style="border:2.5px solid #8CD19B; margin-bottom:32px;">
        <div class="win-header" style="background:#EAF8EE; display:flex; align-items:center; gap:14px;">
          <span style="width:16px; height:16px; border-radius:50%; background:#27AE4D;"></span>
          <span style="color:#187330;">{bot_title}</span>
          <span class="status-pill pill-green" style="font-size:20px;">{bot_badge}</span>
        </div>
        <div class="win-body" style="padding:36px 34px; display:flex; align-items:center; gap:28px;">
          {student_icon}
          <div>
            <div style="font-size:36px; font-weight:800; color:#141512; line-height:1.2;">{bot_main}</div>
            <div style="font-size:31px; font-weight:600; color:#1D7233; margin-top:12px; line-height:1.25;">{bot_sub}</div>
          </div>
        </div>
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_two_tricks_combo(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Zero-cutout clean 2-card side-by-side comparison with crisp vector concept graphics and giant text."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 80))
    left_card = slide.get("left") or {}
    right_card = slide.get("right") or {}

    squeeze_svg = """
    <svg width="286" height="214" viewBox="0 0 240 180" fill="none">
      <rect x="26" y="16" width="188" height="148" rx="18" stroke="#9EA297" stroke-width="3" stroke-dasharray="8 7" fill="#FFFFFF"/>
      <rect x="76" y="48" width="88" height="84" rx="14" fill="#27AE4D" fill-opacity="0.18" stroke="#1E8B3D" stroke-width="4.2"/>
      <text x="120" y="99" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="27" font-weight="800" fill="#17722F">4x</text>
      <path d="M8 90 H62 M48 77 L64 90 L48 103" stroke="#1E8B3D" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M232 90 H178 M192 77 L176 90 L192 103" stroke="#1E8B3D" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M120 4 V38 M108 26 L120 40 L132 26" stroke="#1E8B3D" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M120 176 V142 M108 154 L120 140 L132 154" stroke="#1E8B3D" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""

    teach_svg = """
    <svg width="296" height="214" viewBox="0 0 256 180" fill="none">
      <circle cx="72" cy="90" r="60" fill="#FCEBEB" stroke="#D13636" stroke-width="4.2"/>
      <text x="72" y="99" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="25" font-weight="800" fill="#B52B2B">GIANT</text>
      <path d="M136 90 H172" stroke="#229942" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M158 76 L175 90 L158 104" stroke="#229942" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="212" cy="90" r="36" fill="#E7F8EC" stroke="#229942" stroke-width="4.5"/>
      <text x="212" y="98" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="21" font-weight="900" fill="#17722F">MINI</text>
    </svg>"""

    def render_card(card: dict[str, Any], icon_svg_str: str) -> str:
        tone = str(card.get("dot") or "green").lower()
        dot_hex = "#27AE4D" if tone == "green" else "#D93636"
        border_tint = "#9DD4A8" if tone == "green" else "#E5AEAE"
        hdr_bg = "#EAF8EE" if tone == "green" else "#FBF0F0"
        hdr_fg = "#187330" if tone == "green" else "#9E2424"
        stage_bg = "#F5FAF6" if tone == "green" else "#FDF7F7"
        badge_bg = "#E7F8EC" if tone == "green" else "#FCEBEB"
        badge_fg = "#187330" if tone == "green" else "#B52B2B"
        title = html_lib.escape(str(card.get("title") or ""))
        badge = html_lib.escape(str(card.get("badge") or ""))
        main_txt = format_rich_text(str(card.get("main") or ""))
        sub_txt = format_rich_text(str(card.get("sub") or ""))
        return f"""
        <div class="win-card" style="flex:1; display:flex; flex-direction:column; border:2px solid {border_tint};">
          <div class="win-header" style="background:{hdr_bg}; display:flex; align-items:center; gap:12px; padding:20px 24px;">
            <span style="width:16px; height:16px; border-radius:50%; background:{dot_hex}; flex-shrink:0;"></span>
            <span style="font-size:24px; font-weight:800; color:{hdr_fg}; letter-spacing:0.04em;">{title}</span>
          </div>
          <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:26px 26px 30px 26px; background:#FFFFFF;">
            <div style="display:flex; justify-content:center; align-items:center; flex:1; background:{stage_bg};
                        border-radius:16px; border:1.5px solid #EAECE6; margin-bottom:24px; padding:18px;">
              {icon_svg_str}
            </div>
            <div>
              <div style="display:inline-block; background:{badge_bg}; color:{badge_fg}; font-size:23px; font-weight:900;
                          letter-spacing:0.04em; padding:7px 18px; border-radius:10px; text-transform:uppercase; margin-bottom:16px;">
                {badge}
              </div>
              <div style="font-size:33px; font-weight:800; color:#141512; line-height:1.24; margin-bottom:14px;">
                {main_txt}
              </div>
              <div style="font-size:29px; font-weight:600; color:#484B43; line-height:1.28; padding-top:14px; border-top:1.5px solid #E6E7E0;">
                {sub_txt}
              </div>
            </div>
          </div>
        </div>"""

    body = f"""
    <div class="slide">
      <div style="position:relative;">
        {render_eyebrow(eyebrow, align='left')}
        <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:36px;">
          {format_rich_text(headline)}
        </div>
        {render_rubber_stamp(slide.get("stamp"), "right:-6px; top:6px;")}
      </div>
      <div style="display:flex; gap:28px; flex:1; margin-bottom:32px;">
        {render_card(left_card, squeeze_svg)}
        {render_card(right_card, teach_svg)}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_big_wins_list(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """High-readability 3-row real-world wins card with giant titles & 1-glance plain explanations."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 82))
    card_header = html_lib.escape(str(slide.get("card_header") or "3 HUGE WINS FOR YOU"))
    items = slide.get("items") or []

    rows_html = []
    for idx_i, it in enumerate(items):
        title = format_rich_text(str(it.get("title") or ""))
        sub = format_rich_text(str(it.get("subtitle") or ""))
        border_b = "none" if idx_i == len(items) - 1 else "1.5px solid #E5E6DF"
        rows_html.append(
            f"""<div style="display:flex; align-items:flex-start; gap:24px; padding:42px 0; border-bottom:{border_b};">
              <div style="margin-top:4px;">{icon_svg("check", filled=True, size=52)}</div>
              <div style="flex:1;">
                <div style="font-size:39px; font-weight:800; color:#141512; line-height:1.18;">{title}</div>
                <div style="font-size:32px; font-weight:600; color:#454840; margin-top:12px; line-height:1.28;">{sub}</div>
              </div>
            </div>"""
        )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:36px;">
        {format_rich_text(headline)}
      </div>
      <div class="win-card" style="flex:1; display:flex; flex-direction:column; margin-bottom:32px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:center; padding:8px 36px;">
          {"".join(rows_html)}
        </div>
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_cover_gps_map(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Visual hook cover: 2D GPS-pin neighborhood map showing Coffee/Chai and King/Queen."""
    eyebrow = slide.get("eyebrow") or "AI EXPLAINED SIMPLY"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 82))
    map_header = html_lib.escape(str(slide.get("map_header") or "THE AI MEANING MAP · GPS FOR WORDS"))
    map_footer = html_lib.escape(str(slide.get("map_footer") or "Similar meaning = same neighborhood on the map"))
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))

    def pin_svg(x: int, y: int, label: str, coords: str, color: str = "#1F9640") -> str:
        return f"""
        <g transform="translate({x}, {y})">
          <!-- Crisp GPS Map Pin -->
          <path d="M0 -34 C-11 -34 -19 -26 -19 -15 C-19 -2 0 12 0 12 C0 12 19 -2 19 -15 C19 -26 11 -34 0 -34 Z"
                fill="{color}" stroke="#FFFFFF" stroke-width="3"/>
          <circle cx="0" cy="-16" r="6.5" fill="#FFFFFF"/>
          <!-- Crisp pill label below pin -->
          <rect x="-66" y="18" width="132" height="54" rx="12" fill="#FFFFFF" stroke="#D1D5CA" stroke-width="2"/>
          <text x="0" y="43" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="25" font-weight="800" fill="#141512">{html_lib.escape(label)}</text>
          <text x="0" y="64" text-anchor="middle" font-family="DM Mono, monospace" font-size="18" font-weight="700" fill="#5A5F56">{html_lib.escape(coords)}</text>
        </g>"""

    map_svg = f"""
    <svg width="904" height="534" viewBox="0 0 904 534" fill="none" style="display:block; width:100%; height:534px; background:#FAFBF6;">
      <defs>
        <pattern id="coverGrid" width="44" height="44" patternUnits="userSpaceOnUse">
          <path d="M 44 0 L 0 0 0 44" fill="none" stroke="rgba(22,24,20,0.065)" stroke-width="1"/>
        </pattern>
      </defs>
      <rect width="904" height="534" fill="url(#coverGrid)"/>

      <!-- Soft neighborhood ellipses with crisp diagonal separation -->
      <ellipse cx="228" cy="356" rx="198" ry="136" fill="#E8F8EC" fill-opacity="0.72" stroke="#5BC075" stroke-width="2.5" stroke-dasharray="8 6"/>
      <ellipse cx="676" cy="180" rx="198" ry="136" fill="#E8F8EC" fill-opacity="0.72" stroke="#5BC075" stroke-width="2.5" stroke-dasharray="8 6"/>

      <!-- Crisp generously padded neighborhood capsules -->
      <rect x="118" y="200" width="220" height="40" rx="20" fill="#17722F"/>
      <text x="228" y="227" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="20" font-weight="800" fill="#FFFFFF" letter-spacing="0.06em">ROYAL ZONE</text>

      <rect x="560" y="24" width="232" height="40" rx="20" fill="#17722F"/>
      <text x="676" y="51" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="20" font-weight="800" fill="#FFFFFF" letter-spacing="0.06em">DRINKS ZONE</text>

      <!-- Clean dashed line showing distance between unrelated clusters -->
      <line x1="382" y1="290" x2="522" y2="234" stroke="#D13636" stroke-width="3.5" stroke-dasharray="8 7"/>
      <rect x="380" y="244" width="144" height="38" rx="12" fill="#FCEBEB" stroke="#DF8C8C" stroke-width="2.2"/>
      <text x="452" y="270" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#B52B2B">FAR APART</text>

      <!-- Royal pins -->
      {pin_svg(142, 336, "King", "(2, 3)", "#1F9640")}
      {pin_svg(312, 366, "Queen", "(3, 4)", "#1F9640")}

      <!-- Drinks pins -->
      {pin_svg(592, 156, "Coffee", "(8, 9)", "#1F9640")}
      {pin_svg(762, 186, "Chai", "(9, 8)", "#1F9640")}
    </svg>"""

    body = f"""
    <div class="slide" style="padding-top:72px; padding-bottom:94px;">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; line-height:1.05; margin-top:4px; margin-bottom:28px;">
        {format_rich_text(headline)}
      </div>
      <div class="win-card" style="border:2px solid #C8CCC1; margin-bottom:16px;">
        <div class="win-header" style="display:flex; align-items:center; justify-content:space-between;">
          <span>{map_header}</span>
          <span style="font-size:19px; font-weight:800; color:#187330; background:#E7F8EC; border:1.5px solid #6ECA84; padding:4px 14px; border-radius:999px;">2D MAP</span>
        </div>
        {map_svg}
        <div style="background:#EAF8EE; border-top:1.5px solid #B5DFBF; padding:20px 28px; display:flex; align-items:center; justify-content:center; gap:14px;">
          {icon_svg("check", filled=True, size=34)}
          <span style="font-size:29px; font-weight:800; color:#166B2C;">{map_footer}</span>
        </div>
      </div>
      <div class="byline" style="margin-top:8px; font-size:29px;">{byline}</div>
      {render_footer(index, total, handle, is_cover=True)}
    </div>"""
    return body


def build_word_to_gps_flow(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Zero-cutout Word -> Coordinate Numbers (Embedding) visual card + toddler-clear callout."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 80))
    card_header = html_lib.escape(str(slide.get("card_header") or "WORDS TURN INTO MAP ADDRESSES"))
    rows = slide.get("rows") or []
    callout_tag = html_lib.escape(str(slide.get("callout_tag") or "WHAT THIS IS CALLED"))
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    rows_html = []
    for idx_r, r in enumerate(rows):
        word = html_lib.escape(str(r.get("word") or ""))
        coords = html_lib.escape(str(r.get("coords") or ""))
        badge = html_lib.escape(str(r.get("badge") or ""))
        tone = str(r.get("tone") or "green").lower()
        if tone == "green":
            row_bg, arr_col, pill_cls, word_bg, word_bd = "#F3FBF5", "#229942", "pill-green", "#FFFFFF", "#79CA8C"
        else:
            row_bg, arr_col, pill_cls, word_bg, word_bd = "#FFF6F6", "#D13636", "pill-red", "#FFFFFF", "#E49C9C"
        border_b = "none" if idx_r == len(rows) - 1 else "1.5px solid #E6E7E0"
        rows_html.append(
            f"""<div style="display:flex; align-items:center; gap:18px; padding:26px 20px; background:{row_bg};
                            border-bottom:{border_b};">
              <div style="min-width:176px; background:{word_bg}; border:2.5px solid {word_bd}; border-radius:14px;
                          padding:12px 18px; text-align:center; font-size:33px; font-weight:800; color:#141512; flex-shrink:0;">
                "{word}"
              </div>
              <svg width="54" height="24" viewBox="0 0 54 24" fill="none" style="flex-shrink:0;">
                <path d="M4 12 H46" stroke="{arr_col}" stroke-width="5" stroke-linecap="round"/>
                <path d="M35 3 L48 12 L35 21" stroke="{arr_col}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
              <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:32px; font-weight:700; color:#141512; letter-spacing:-0.02em; white-space:nowrap;">
                {coords}
              </div>
              <span class="status-pill {pill_cls}" style="font-size:21px; padding:7px 16px;">{badge}</span>
            </div>"""
        )

    callout_html = f"""
    <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #2EAD4E; border-radius:16px;
                padding:28px 32px; box-shadow:0 8px 20px rgba(20,21,18,0.06); margin-bottom:28px;">
      <div style="display:inline-block; font-size:21px; font-weight:900; letter-spacing:0.06em; text-transform:uppercase;
                  color:#187330; background:#E7F8EC; border:1.5px solid #75CA8A; padding:6px 15px; border-radius:8px; margin-bottom:14px;">
        {callout_tag}
      </div>
      <div style="font-size:34px; font-weight:700; color:#141512; line-height:1.28;">
        {callout_text}
      </div>
    </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:34px;">
        {format_rich_text(headline)}
      </div>
      <div class="win-card" style="margin-bottom:28px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:0;">{"".join(rows_html)}</div>
      </div>
      {callout_html}
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_meaning_map_2d(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Hero 2D graph-paper scatter plot of word neighborhoods (Doctor/Hospital vs Coffee/Chai vs Scooter/Car)."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 80))
    card_header = html_lib.escape(str(slide.get("card_header") or "2D MEANING MAP · DISTANCE = MEANING"))

    def dot_node(x: int, y: int, label: str, dx: int = 0, dy: int = 38, color: str = "#1F9640") -> str:
        return f"""
        <circle cx="{x}" cy="{y}" r="11" fill="{color}" stroke="#FFFFFF" stroke-width="3.5"/>
        <text x="{x + dx}" y="{y + dy}" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="27" font-weight="800" fill="#141512">{html_lib.escape(label)}</text>"""

    map_svg = f"""
    <svg width="904" height="584" viewBox="0 0 904 584" fill="none" style="display:block; width:100%; height:584px; background:#FAFBF6;">
      <defs>
        <pattern id="mapGrid2d" width="44" height="44" patternUnits="userSpaceOnUse">
          <path d="M 44 0 L 0 0 0 44" fill="none" stroke="rgba(22,24,20,0.065)" stroke-width="1"/>
        </pattern>
      </defs>
      <rect width="904" height="584" fill="url(#mapGrid2d)"/>

      <!-- Subtle X / Y axes -->
      <path d="M46 544 V34" stroke="#9EA297" stroke-width="2.5" stroke-linecap="round"/>
      <path d="M37 48 L46 31 L55 48" stroke="#9EA297" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M46 544 H868" stroke="#9EA297" stroke-width="2.5" stroke-linecap="round"/>
      <path d="M854 535 L871 544 L854 553" stroke="#9EA297" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>

      <!-- Cluster 1: HEALTH (Top-Left) -->
      <ellipse cx="256" cy="202" rx="194" ry="144" fill="#E8F8EC" fill-opacity="0.72" stroke="#4FB968" stroke-width="2.5" stroke-dasharray="8 6"/>
      <rect x="180" y="68" width="152" height="38" rx="19" fill="#17722F"/>
      <text x="256" y="94" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#FFFFFF" letter-spacing="0.06em">HEALTH</text>

      <!-- Cluster 2: FOOD & DRINK (Top-Right) -->
      <ellipse cx="704" cy="176" rx="164" ry="128" fill="#E8F8EC" fill-opacity="0.72" stroke="#4FB968" stroke-width="2.5" stroke-dasharray="8 6"/>
      <rect x="606" y="58" width="196" height="38" rx="19" fill="#17722F"/>
      <text x="704" y="84" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#FFFFFF" letter-spacing="0.06em">FOOD &amp; DRINK</text>

      <!-- Cluster 3: VEHICLES (Bottom-Right, generous separation from badge) -->
      <ellipse cx="688" cy="448" rx="172" ry="86" fill="#FCEBEB" fill-opacity="0.75" stroke="#DF8A8A" stroke-width="2.5" stroke-dasharray="8 6"/>
      <rect x="612" y="370" width="152" height="38" rx="19" fill="#B52B2B"/>
      <text x="688" y="396" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#FFFFFF" letter-spacing="0.06em">VEHICLES</text>

      <!-- Short green link: Doctor <-> Hospital -->
      <line x1="176" y1="168" x2="334" y2="206" stroke="#1E963F" stroke-width="5" stroke-linecap="round"/>

      <!-- Long red dashed distance line: Hospital <-> Car -->
      <line x1="334" y1="206" x2="612" y2="452" stroke="#D13636" stroke-width="4" stroke-dasharray="10 8"/>

      <!-- Dots & labels (Nurse cleanly left so green pointer never crosses text!) -->
      {dot_node(176, 168, "Doctor", 0, -22, "#1E963F")}
      {dot_node(334, 206, "Hospital", 0, -22, "#1E963F")}
      {dot_node(148, 258, "Nurse", 0, 36, "#1E963F")}

      {dot_node(632, 164, "Coffee", 0, -22, "#1E963F")}
      {dot_node(774, 174, "Chai", 0, -22, "#1E963F")}
      {dot_node(704, 236, "Cafe", 0, 36, "#1E963F")}

      {dot_node(612, 452, "Car", 0, 38, "#D13636")}
      {dot_node(754, 456, "Scooter", 0, 38, "#D13636")}

      <!-- Crisp green badge: CLOSE = RELATED with clean uncrossed pointer arrow -->
      <path d="M256 414 C258 342, 258 264, 256 204" stroke="#1E963F" stroke-width="3.8" stroke-linecap="round" fill="none"/>
      <path d="M245 220 L256 200 L267 220" stroke="#1E963F" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
      <rect x="82" y="414" width="310" height="56" rx="14" fill="#FFFFFF" stroke="#4FB968" stroke-width="3"/>
      <text x="237" y="450" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="24" font-weight="900" fill="#17722F">✓ CLOSE = RELATED</text>

      <!-- Crisp red badge centered on long dashed line with zero overlap -->
      <rect x="306" y="294" width="286" height="56" rx="14" fill="#FFFFFF" stroke="#D94545" stroke-width="3"/>
      <text x="449" y="330" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="24" font-weight="900" fill="#B52B2B">✕ FAR = UNRELATED</text>
    </svg>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:28px;">
        {format_rich_text(headline)}
      </div>
      <div class="win-card" style="margin-bottom:28px;">
        <div class="win-header">{card_header}</div>
        {map_svg}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_word_math_map(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Visual King - Man + Woman = Queen equation paired with parallel 2D vector jump diagram."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 80))
    eq_header = html_lib.escape(str(slide.get("eq_header") or "FAMOUS MEANING EQUATION"))
    map_header = html_lib.escape(str(slide.get("map_header") or "HOW IT LOOKS ON THE MAP"))
    map_note = format_rich_text(str(slide.get("map_note") or "Same arrow. Same step. AI lands straight on Queen!"))

    eq_html = f"""
    <div class="win-card" style="margin-bottom:28px;">
      <div class="win-header">{eq_header}</div>
      <div class="win-body" style="padding:30px 24px; display:flex; align-items:center; justify-content:center; gap:14px;">
        <span style="background:#F4F5F0; border:2.5px solid #C8CAC1; border-radius:14px; padding:12px 22px; font-size:35px; font-weight:800; color:#141512;">King</span>
        <span style="font-size:40px; font-weight:900; color:#C52B2B;">−</span>
        <span style="background:#FBF0F0; border:2.5px solid #E3A0A0; border-radius:14px; padding:12px 22px; font-size:35px; font-weight:800; color:#9E2424;">Man</span>
        <span style="font-size:40px; font-weight:900; color:#1E963F;">+</span>
        <span style="background:#F4F5F0; border:2.5px solid #C8CAC1; border-radius:14px; padding:12px 22px; font-size:35px; font-weight:800; color:#141512;">Woman</span>
        <span style="font-size:40px; font-weight:900; color:#141512;">=</span>
        <span style="background:#E7F8EC; border:3px solid #27AE4D; border-radius:14px; padding:12px 24px; font-size:37px; font-weight:900; color:#15702D; box-shadow:0 6px 16px rgba(39,174,77,0.18);">Queen</span>
      </div>
    </div>"""

    jump_svg = """
    <svg width="840" height="292" viewBox="0 0 840 292" fill="none" style="display:block; margin:0 auto;">
      <!-- Subtle coordinate grid -->
      <defs>
        <pattern id="jumpGrid" width="40" height="40" patternUnits="userSpaceOnUse">
          <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(22,24,20,0.055)" stroke-width="1"/>
        </pattern>
      </defs>
      <rect width="840" height="292" rx="14" fill="#FAFBF6"/>
      <rect width="840" height="292" rx="14" fill="url(#jumpGrid)"/>

      <!-- Left vertical arrow: Man -> King -->
      <line x1="210" y1="224" x2="210" y2="86" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
      <path d="M194 104 L210 80 L226 104" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="34" y="132" width="154" height="40" rx="10" fill="#E7F8EC" stroke="#6ECA84" stroke-width="2"/>
      <text x="111" y="159" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="21" font-weight="800" fill="#17722F">+ ROYALTY</text>

      <!-- Right parallel vertical arrow: Woman -> Queen -->
      <line x1="608" y1="224" x2="608" y2="86" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
      <path d="M592 104 L608 80 L624 104" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="632" y="132" width="174" height="40" rx="10" fill="#E7F8EC" stroke="#6ECA84" stroke-width="2"/>
      <text x="719" y="159" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="21" font-weight="800" fill="#17722F">SAME STEP!</text>

      <!-- Bottom dashed horizontal shift: Man -> Woman -->
      <line x1="234" y1="234" x2="584" y2="234" stroke="#6E7268" stroke-width="3.5" stroke-dasharray="9 8"/>
      <path d="M570 223 L588 234 L570 245" stroke="#6E7268" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="314" y="214" width="190" height="38" rx="10" fill="#FFFFFF" stroke="#C9CCC2" stroke-width="2"/>
      <text x="409" y="240" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="20" font-weight="800" fill="#464942">GENDER SHIFT →</text>

      <!-- Points & Giant Labels -->
      <circle cx="210" cy="234" r="12" fill="#1E201C" stroke="#FFFFFF" stroke-width="3.5"/>
      <text x="210" y="278" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="30" font-weight="800" fill="#141512">Man</text>

      <circle cx="210" cy="64" r="12" fill="#1E201C" stroke="#FFFFFF" stroke-width="3.5"/>
      <text x="210" y="40" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="31" font-weight="800" fill="#141512">King</text>

      <circle cx="608" cy="234" r="12" fill="#1E201C" stroke="#FFFFFF" stroke-width="3.5"/>
      <text x="608" y="278" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="30" font-weight="800" fill="#141512">Woman</text>

      <circle cx="608" cy="64" r="15" fill="#27AE4D" stroke="#FFFFFF" stroke-width="4"/>
      <text x="608" y="38" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="33" font-weight="900" fill="#15702D">Queen ✓</text>
    </svg>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:30px;">
        {format_rich_text(headline)}
      </div>
      {eq_html}
      <div class="win-card" style="margin-bottom:28px;">
        <div class="win-header">{map_header}</div>
        <div class="win-body" style="padding:22px 28px 26px 28px;">
          {jump_svg}
          <div style="text-align:center; font-size:31px; font-weight:700; color:#181A16; margin-top:20px; line-height:1.25;">
            {map_note}
          </div>
        </div>
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_search_compare_cards(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Zero-cutout query bar + side-by-side Keyword Search (fail) vs AI Map Search (match)."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    query_text = html_lib.escape(str(slide.get("query") or "How to fix a slow phone"))
    left_card = slide.get("left") or {}
    right_card = slide.get("right") or {}

    query_bar = f"""
    <div style="background:#FFFFFF; border:2.5px solid #161614; border-radius:16px; padding:20px 28px;
                display:flex; align-items:center; gap:18px; margin-bottom:28px; box-shadow:0 8px 20px rgba(20,21,18,0.07);">
      <svg width="34" height="34" viewBox="0 0 24 24" fill="none" style="flex-shrink:0;">
        <circle cx="11" cy="11" r="7.5" stroke="#161614" stroke-width="2.6"/>
        <path d="M16.8 16.8 L21.5 21.5" stroke="#161614" stroke-width="2.8" stroke-linecap="round"/>
      </svg>
      <span style="font-size:22px; font-weight:800; color:#5A5C55; letter-spacing:0.05em; text-transform:uppercase; flex-shrink:0;">YOU SEARCH:</span>
      <span style="font-size:32px; font-weight:800; color:#141512;">"{query_text}"</span>
    </div>"""

    def render_side(card: dict[str, Any]) -> str:
        tone = str(card.get("dot") or "red").lower()
        is_green = tone == "green"
        dot_hex = "#27AE4D" if is_green else "#D93636"
        border_col = "#9DD4A8" if is_green else "#E5AEAE"
        hdr_bg = "#EAF8EE" if is_green else "#FBF0F0"
        hdr_fg = "#187330" if is_green else "#9E2424"
        box_bg = "#F2FBF4" if is_green else "#FDF3F3"
        box_bd = "#79CA8C" if is_green else "#E5A0A0"
        pill_cls = "pill-green" if is_green else "pill-red"
        ico = icon_svg("check" if is_green else "cross", filled=True, size=40)
        title = html_lib.escape(str(card.get("title") or ""))
        step = format_rich_text(str(card.get("step") or ""))
        doc_title = html_lib.escape(str(card.get("doc_title") or ""))
        badge = html_lib.escape(str(card.get("badge") or ""))
        verdict = format_rich_text(str(card.get("verdict") or ""))
        return f"""
        <div class="win-card" style="flex:1; display:flex; flex-direction:column; border:2px solid {border_col};">
          <div class="win-header" style="background:{hdr_bg}; display:flex; align-items:center; gap:12px; padding:20px 24px;">
            <span style="width:16px; height:16px; border-radius:50%; background:{dot_hex}; flex-shrink:0;"></span>
            <span style="font-size:23px; font-weight:800; color:{hdr_fg}; letter-spacing:0.04em;">{title}</span>
          </div>
          <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:26px 26px 30px 26px;">
            <div style="font-size:30px; font-weight:600; color:#3C3E38; line-height:1.28;">
              {step}
            </div>
            <div style="background:{box_bg}; border:2px solid {box_bd}; border-radius:16px; padding:24px 22px; margin:20px 0;">
              <div style="font-size:19px; font-weight:800; color:#5A5D55; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:10px;">
                PAGE TITLE:
              </div>
              <div style="font-size:30px; font-weight:800; color:#141512; line-height:1.22; margin-bottom:18px;">
                "{doc_title}"
              </div>
              <div style="display:flex; align-items:center; gap:12px;">
                {ico}
                <span class="status-pill {pill_cls}" style="margin-left:0; font-size:21px; padding:7px 16px;">{badge}</span>
              </div>
            </div>
            <div style="font-size:32px; font-weight:800; color:#141512; line-height:1.24; padding-top:16px; border-top:1.5px solid #E6E7E0;">
              {verdict}
            </div>
          </div>
        </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:28px;">
        {format_rich_text(headline)}
      </div>
      {query_bar}
      <div style="display:flex; gap:26px; flex:1; margin-bottom:28px;">
        {render_side(left_card)}
        {render_side(right_card)}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_everything_one_map(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Zero-cutout multimodal convergence graphic: Text + Photo + Audio landing on ONE GPS spot."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "ONE SHARED NEIGHBORHOOD"))
    text_sample = html_lib.escape(str(slide.get("text_sample") or "\"beach sunset\""))
    photo_sample = html_lib.escape(str(slide.get("photo_sample") or "Your sunset pic"))
    audio_sample = html_lib.escape(str(slide.get("audio_sample") or "Chill ocean song"))
    target_coords = html_lib.escape(str(slide.get("target_coords") or "( 0.8 , 0.9 )"))
    target_caption = html_lib.escape(str(slide.get("target_caption") or "All 3 land on the exact same spot!"))
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    text_ico = """
    <svg width="46" height="46" viewBox="0 0 48 48" fill="none">
      <rect x="6" y="6" width="36" height="36" rx="9" fill="#E8F8EC" stroke="#1E8B3D" stroke-width="3"/>
      <path d="M14 18 H34 M14 25 H34 M14 32 H26" stroke="#1E8B3D" stroke-width="3.2" stroke-linecap="round"/>
    </svg>"""

    photo_ico = """
    <svg width="46" height="46" viewBox="0 0 48 48" fill="none">
      <rect x="6" y="8" width="36" height="32" rx="9" fill="#E8F8EC" stroke="#1E8B3D" stroke-width="3"/>
      <circle cx="17" cy="18" r="4" fill="#27AE4D"/>
      <path d="M10 34 L21 23 L29 31 L34 26 L40 34" stroke="#1E8B3D" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""

    audio_ico = """
    <svg width="46" height="46" viewBox="0 0 48 48" fill="none">
      <rect x="6" y="6" width="36" height="36" rx="9" fill="#E8F8EC" stroke="#1E8B3D" stroke-width="3"/>
      <path d="M15 28 V20 M21 33 V15 M27 30 V18 M33 26 V22" stroke="#1E8B3D" stroke-width="3.6" stroke-linecap="round"/>
    </svg>"""

    converge_svg = """
    <svg width="96" height="340" viewBox="0 0 96 340" fill="none" style="flex-shrink:0;">
      <path d="M4 54 C44 54, 48 164, 84 170" stroke="#229942" stroke-width="5" stroke-linecap="round" fill="none"/>
      <path d="M4 170 H84" stroke="#229942" stroke-width="5" stroke-linecap="round" fill="none"/>
      <path d="M4 286 C44 286, 48 176, 84 170" stroke="#229942" stroke-width="5" stroke-linecap="round" fill="none"/>
      <path d="M68 156 L87 170 L68 184" stroke="#229942" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </svg>"""

    pin_big = """
    <svg width="72" height="72" viewBox="0 0 64 64" fill="none">
      <path d="M32 6 C20 6 11 15 11 27 C11 41 32 58 32 58 C32 58 53 41 53 27 C53 15 44 6 32 6 Z"
            fill="#27AE4D" stroke="#FFFFFF" stroke-width="3"/>
      <circle cx="32" cy="26" r="8" fill="#FFFFFF"/>
    </svg>"""

    def input_tile(ico: str, tag: str, sample: str) -> str:
        return f"""
        <div style="background:#FAFBF6; border:2px solid #D4D7CD; border-radius:16px; padding:18px 22px;
                    display:flex; align-items:center; gap:18px;">
          {ico}
          <div>
            <div style="font-size:19px; font-weight:900; color:#187330; letter-spacing:0.06em;">{tag}</div>
            <div style="font-size:30px; font-weight:800; color:#141512; line-height:1.18;">{sample}</div>
          </div>
        </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:30px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="margin-bottom:26px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:28px 30px; display:flex; align-items:center; justify-content:space-between; gap:8px;">
          <div style="width:414px; display:flex; flex-direction:column; gap:18px;">
            {input_tile(text_ico, "TEXT", text_sample)}
            {input_tile(photo_ico, "PHOTO", photo_sample)}
            {input_tile(audio_ico, "SONG", audio_sample)}
          </div>
          {converge_svg}
          <div style="width:316px; background:#EAF8EE; border:3px solid #4FB968; border-radius:22px; padding:28px 22px;
                      display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:14px;">
            {pin_big}
            <div style="font-size:21px; font-weight:900; color:#17722F; letter-spacing:0.05em;">SAME GPS SPOT</div>
            <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:34px; font-weight:700; color:#141512;">
              {target_coords}
            </div>
            <div style="font-size:27px; font-weight:700; color:#1A201B; line-height:1.22;">
              {target_caption}
            </div>
          </div>
        </div>
      </div>

      <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #2EAD4E; border-radius:16px;
                  padding:24px 30px; font-size:32px; font-weight:700; color:#141512; line-height:1.28; margin-bottom:26px;
                  box-shadow:0 8px 20px rgba(20,21,18,0.05);">
        {callout_text}
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_cover_hook_cutout(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Pure hook-only cover: compact eyebrow + bold headline + ONE large isolated studio cutout on graph paper."""
    eyebrow = slide.get("eyebrow") or "AI EXPLAINED SIMPLY"
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 82))
    prop = slide.get("prop")
    prop_max_h = int(slide.get("prop_max_height", 680))
    prop_w = int(slide.get("prop_width", 900))
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))

    cutout_html = ""
    if prop:
        cutout_html = (
            f'<div style="flex:1; display:flex; align-items:center; justify-content:center; margin:18px 0 12px 0;">'
            + render_prop_img(prop, base_dir, f"width:{prop_w}px; max-width:100%; max-height:{prop_max_h}px; z-index:auto;")
            + "</div>"
        )

    body = f"""
    <div class="slide" style="padding-top:78px; padding-bottom:96px;">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; line-height:1.05; margin-top:6px;">
        {format_rich_text(headline)}
      </div>
      {cutout_html}
      <div class="byline" style="margin-top:6px; font-size:29px;">{byline}</div>
      {render_footer(index, total, handle, is_cover=True)}
    </div>"""
    return body


def format_poster_rich_text(text: str) -> str:
    """Expand inline marker tokens into translucent multiply two-pass poster brush spans."""
    if not text:
        return ""
    lines = text.split("\n")
    rendered_lines: list[str] = []
    for line in lines:
        out: list[str] = []
        pos = 0
        for m in TOKEN_RE.finditer(line):
            if m.start() > pos:
                out.append(f'<span class="poster-plain">{html_lib.escape(line[pos : m.start()])}</span>')
            kind, inner = m.group(1), html_lib.escape(m.group(2))
            if kind in ("rb", "r"):
                out.append(
                    f'<span class="poster-hl">'
                    f'<span class="poster-brush poster-brush-red" aria-hidden="true"></span>'
                    f'<span class="poster-ink">{inner}</span>'
                    f"</span>"
                )
            elif kind in ("gb", "g"):
                out.append(
                    f'<span class="poster-hl">'
                    f'<span class="poster-brush poster-brush-green" aria-hidden="true"></span>'
                    f'<span class="poster-ink">{inner}</span>'
                    f"</span>"
                )
            else:
                out.append(format_rich_text(m.group(0)))
            pos = m.end()
        if pos < len(line):
            out.append(f'<span class="poster-plain">{html_lib.escape(line[pos:])}</span>')
        rendered_lines.append(f'<div class="poster-line">{"".join(out)}</div>')
    return "".join(rendered_lines)


def build_cover_poster_hook(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Pure typography poster cover: giant centered stacked serif hook + two-pass red & green marker sweeps."""
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 164))
    line_height = float(slide.get("line_height", 1.10))
    byline = html_lib.escape(str(slide.get("byline") or f"Written by {handle}"))
    counter = f"{index:02d} / {total:02d}"

    footer_html = (
        f'<div class="eg-footer" style="left:52px; right:52px; bottom:32px;">'
        f'<span class="footer-num" style="font-size:26px; color:#4A4C45;">{counter}</span>'
        f'<span class="footer-swipe" style="font-size:26px; color:#3A3D36;">Swipe '
        f'<svg width="32" height="16" viewBox="0 0 34 16" fill="none" style="vertical-align:-2px;margin-left:4px;">'
        f'<path d="M2 8.2C10 8.0 21 8.1 30.5 8.1" stroke="#3A3D36" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M23.5 2.6L30.8 8.1L23.5 13.6" stroke="#3A3D36" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        f"</svg></span></div>"
    )

    body = f"""
    <div class="slide" style="padding:88px 44px 92px 44px; justify-content:space-between; align-items:center;">
      <div style="flex:1; width:100%; display:flex; flex-direction:column; align-items:center; justify-content:center;">
        <div class="poster-headline" style="font-size:{hl_size}px; line-height:{line_height:.2f};">
          {format_poster_rich_text(headline)}
        </div>
      </div>
      <div style="font-family:'Newsreader','EB Garamond',Georgia,serif; font-style:italic; font-weight:500;
                  font-size:30px; color:#232520; text-align:center; margin-top:14px; margin-bottom:6px;">
        {byline}
      </div>
      {footer_html}
    </div>"""
    return body


def build_moe_all_awake(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Slide 2 for MoE: Prompt bar + 2x4 grid of ALL 8 specialists forced awake in red."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    query = html_lib.escape(str(slide.get("query") or "What is 2 + 2?"))
    card_header = html_lib.escape(str(slide.get("card_header") or "ALL 8 EXPERTS FORCED AWAKE"))
    card_badge = html_lib.escape(str(slide.get("card_badge") or "100% BRAIN ON"))
    experts = slide.get("experts") or ["Coding", "Poetry", "Math", "History", "Law", "Cooking", "Music", "Science"]
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    query_bar = f"""
    <div style="background:#FFFFFF; border:2.5px solid #161614; border-radius:16px; padding:18px 28px;
                display:flex; align-items:center; gap:18px; margin-bottom:24px; box-shadow:0 8px 18px rgba(20,21,18,0.06);">
      <span style="font-size:21px; font-weight:900; color:#5A5C55; letter-spacing:0.06em; text-transform:uppercase; flex-shrink:0;">YOU ASK:</span>
      <span style="font-size:33px; font-weight:800; color:#141512;">"{query}"</span>
    </div>"""

    chips_html = "".join(
        f"""<div style="background:#FFF3F3; border:2.2px solid #E58C8C; border-radius:14px; padding:18px 14px;
                        display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px;">
              <div style="display:flex; align-items:center; gap:9px;">
                <span style="width:13px; height:13px; border-radius:50%; background:#E03535; box-shadow:0 0 0 4px rgba(224,53,53,0.18);"></span>
                <span style="font-size:27px; font-weight:800; color:#141512;">{html_lib.escape(str(exp))}</span>
              </div>
              <span style="font-size:17px; font-weight:900; color:#B52B2B; letter-spacing:0.06em; text-transform:uppercase;">AWAKE!</span>
            </div>"""
        for exp in experts[:8]
    )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:26px;">
        {format_rich_text(headline)}
      </div>
      {query_bar}
      <div class="win-card" style="border:2px solid #E4B2B2; margin-bottom:24px;">
        <div class="win-header" style="background:#FBF0F0; display:flex; align-items:center; gap:12px;">
          <span style="width:15px; height:15px; border-radius:50%; background:#D93636;"></span>
          <span style="color:#9E2424;">{card_header}</span>
          <span class="status-pill pill-red" style="font-size:19px;">{card_badge}</span>
        </div>
        <div class="win-body" style="padding:24px 26px;">
          <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:16px;">
            {chips_html}
          </div>
        </div>
      </div>
      <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #D93636; border-radius:16px;
                  padding:24px 30px; font-size:32px; font-weight:700; color:#141512; line-height:1.28; margin-bottom:26px;">
        {callout_text}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_moe_hospital_split(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Hospital triage analogy split: 100 crowded doctors vs 1 front desk routing straight to the dentist."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    left_card = slide.get("left") or {}
    right_card = slide.get("right") or {}

    crowded_svg = """
    <svg width="310" height="224" viewBox="0 0 310 224" fill="none">
      <!-- Center patient circle -->
      <circle cx="155" cy="112" r="34" fill="#181A17"/>
      <text x="155" y="120" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="21" font-weight="800" fill="#FFFFFF">YOU</text>
      <!-- 8 crowded red doctor circles surrounding patient -->
      <circle cx="155" cy="28" r="18" fill="#FCEBEB" stroke="#D93636" stroke-width="3.5"/>
      <circle cx="232" cy="48" r="18" fill="#FCEBEB" stroke="#D93636" stroke-width="3.5"/>
      <circle cx="268" cy="112" r="18" fill="#FCEBEB" stroke="#D93636" stroke-width="3.5"/>
      <circle cx="232" cy="176" r="18" fill="#FCEBEB" stroke="#D93636" stroke-width="3.5"/>
      <circle cx="155" cy="196" r="18" fill="#FCEBEB" stroke="#D93636" stroke-width="3.5"/>
      <circle cx="78" cy="176" r="18" fill="#FCEBEB" stroke="#D93636" stroke-width="3.5"/>
      <circle cx="42" cy="112" r="18" fill="#FCEBEB" stroke="#D93636" stroke-width="3.5"/>
      <circle cx="78" cy="48" r="18" fill="#FCEBEB" stroke="#D93636" stroke-width="3.5"/>
      <!-- Red crowding arrows -->
      <line x1="155" y1="48" x2="155" y2="74" stroke="#D93636" stroke-width="3.5" stroke-linecap="round"/>
      <line x1="216" y1="60" x2="184" y2="86" stroke="#D93636" stroke-width="3.5" stroke-linecap="round"/>
      <line x1="248" y1="112" x2="194" y2="112" stroke="#D93636" stroke-width="3.5" stroke-linecap="round"/>
      <line x1="216" y1="164" x2="184" y2="138" stroke="#D93636" stroke-width="3.5" stroke-linecap="round"/>
      <line x1="155" y1="176" x2="155" y2="150" stroke="#D93636" stroke-width="3.5" stroke-linecap="round"/>
      <line x1="94" y1="164" x2="126" y2="138" stroke="#D93636" stroke-width="3.5" stroke-linecap="round"/>
      <line x1="62" y1="112" x2="116" y2="112" stroke="#D93636" stroke-width="3.5" stroke-linecap="round"/>
      <line x1="94" y1="60" x2="126" y2="86" stroke="#D93636" stroke-width="3.5" stroke-linecap="round"/>
      <!-- Red medical crosses inside all 8 doctor circles -->
      <path d="M155 21 V35 M148 28 H162" stroke="#D93636" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M232 41 V55 M225 48 H239" stroke="#D93636" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M268 105 V119 M261 112 H275" stroke="#D93636" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M232 169 V183 M225 176 H239" stroke="#D93636" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M155 189 V203 M148 196 H162" stroke="#D93636" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M78 169 V183 M71 176 H85" stroke="#D93636" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M42 105 V119 M35 112 H49" stroke="#D93636" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M78 41 V55 M71 48 H85" stroke="#D93636" stroke-width="2.6" stroke-linecap="round"/>
    </svg>"""

    routed_svg = """
    <svg width="310" height="224" viewBox="0 0 310 224" fill="none">
      <!-- Left: YOU -> DESK -->
      <rect x="12" y="84" width="114" height="56" rx="14" fill="#181A17"/>
      <text x="69" y="120" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="21" font-weight="800" fill="#FFFFFF">DESK</text>
      <!-- Bold green arrow straight to DENTIST -->
      <path d="M128 112 H182" stroke="#229942" stroke-width="6" stroke-linecap="round"/>
      <path d="M168 99 L185 112 L168 125" stroke="#229942" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
      <!-- Top muted sleeping specialist -->
      <rect x="192" y="16" width="108" height="46" rx="12" fill="#F1F2ED" stroke="#CED0C8" stroke-width="2.2"/>
      <text x="246" y="46" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="18" font-weight="700" fill="#8C9086">EYE (OFF)</text>
      <!-- Middle bright green active DENTIST -->
      <rect x="192" y="84" width="108" height="56" rx="14" fill="#E7F8EC" stroke="#27AE4D" stroke-width="3.8"/>
      <text x="246" y="120" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="20" font-weight="900" fill="#15702D">DENTIST</text>
      <!-- Bottom muted sleeping specialist -->
      <rect x="192" y="162" width="108" height="46" rx="12" fill="#F1F2ED" stroke="#CED0C8" stroke-width="2.2"/>
      <text x="246" y="192" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="18" font-weight="700" fill="#8C9086">SKIN (OFF)</text>
    </svg>"""

    def render_side(card: dict[str, Any], svg_str: str) -> str:
        is_green = str(card.get("dot") or "red").lower() == "green"
        dot_hex = "#27AE4D" if is_green else "#D93636"
        border_col = "#9DD4A8" if is_green else "#E5AEAE"
        hdr_bg = "#EAF8EE" if is_green else "#FBF0F0"
        hdr_fg = "#187330" if is_green else "#9E2424"
        stage_bg = "#F5FAF6" if is_green else "#FDF7F7"
        pill_cls = "pill-green" if is_green else "pill-red"
        title = html_lib.escape(str(card.get("title") or ""))
        main = format_rich_text(str(card.get("main") or ""))
        verdict = html_lib.escape(str(card.get("verdict") or ""))
        return f"""
        <div class="win-card" style="flex:1; display:flex; flex-direction:column; border:2px solid {border_col};">
          <div class="win-header" style="background:{hdr_bg}; display:flex; align-items:center; gap:12px; padding:20px 24px;">
            <span style="width:16px; height:16px; border-radius:50%; background:{dot_hex}; flex-shrink:0;"></span>
            <span style="font-size:24px; font-weight:800; color:{hdr_fg}; letter-spacing:0.04em;">{title}</span>
          </div>
          <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:26px 26px 30px 26px;">
            <div style="flex:1; display:flex; align-items:center; justify-content:center; background:{stage_bg};
                        border:1.5px solid #EAECE6; border-radius:16px; padding:18px; margin-bottom:24px;">
              {svg_str}
            </div>
            <div>
              <div style="font-size:33px; font-weight:800; color:#141512; line-height:1.25; margin-bottom:20px;">
                {main}
              </div>
              <div class="status-pill {pill_cls}" style="display:block; margin-left:0; text-align:center; font-size:22px; padding:11px 16px;">
                {verdict}
              </div>
            </div>
          </div>
        </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:34px;">
        {format_rich_text(headline)}
      </div>
      <div style="display:flex; gap:26px; flex:1; margin-bottom:30px;">
        {render_side(left_card, crowded_svg)}
        {render_side(right_card, routed_svg)}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_moe_router_diagram(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Clean vertical MoE router flow: Prompt -> Tiny Router -> 2 Awake Green Experts + 4 Sleeping Gray Experts."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "HOW MIXTURE OF EXPERTS ROUTES YOUR MESSAGE"))
    query = html_lib.escape(str(slide.get("query") or "Fix my Python bug"))
    router_note = html_lib.escape(str(slide.get("router_note") or "Needs Coding + Logic!"))
    experts = slide.get("experts") or []

    tiles = []
    for exp in experts[:6]:
        name = html_lib.escape(str(exp.get("name") or ""))
        awake = bool(exp.get("awake", False))
        if awake:
            tiles.append(
                f"""<div style="background:#EAF8EE; border:3px solid #27AE4D; border-radius:16px; padding:20px 16px;
                                text-align:center; box-shadow:0 8px 18px rgba(39,174,77,0.14);">
                      <div style="display:flex; align-items:center; justify-content:center; gap:10px; margin-bottom:8px;">
                        {icon_svg("check", filled=True, size=30)}
                        <span style="font-size:30px; font-weight:800; color:#141512;">{name}</span>
                      </div>
                      <span style="font-size:19px; font-weight:900; color:#15702D; letter-spacing:0.06em;">AWAKE</span>
                    </div>"""
            )
        else:
            tiles.append(
                f"""<div style="background:#F4F5F0; border:2px solid #D8DAD2; border-radius:16px; padding:20px 16px;
                                text-align:center; opacity:0.78;">
                      <div style="font-size:29px; font-weight:700; color:#777A72; margin-bottom:8px;">{name}</div>
                      <span style="font-size:18px; font-weight:800; color:#8B8F86; letter-spacing:0.05em;">ZZZ ASLEEP</span>
                    </div>"""
            )

    down_arrow = """
    <svg width="42" height="44" viewBox="0 0 42 44" fill="none" style="display:block; margin:10px auto;">
      <path d="M21 4 V35" stroke="#229942" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M10 24 L21 37 L32 24" stroke="#229942" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:28px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="flex:1; display:flex; flex-direction:column; margin-bottom:28px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:center; padding:24px 30px;">
          <!-- Step 1: Prompt -->
          <div style="background:#FAFBF6; border:2.5px solid #181A17; border-radius:14px; padding:16px 26px; text-align:center;">
            <span style="font-size:21px; font-weight:800; color:#5A5C55; letter-spacing:0.05em; margin-right:12px;">PROMPT:</span>
            <span style="font-size:32px; font-weight:800; color:#141512;">"{query}"</span>
          </div>

          {down_arrow}

          <!-- Step 2: Tiny Router -->
          <div style="background:#161614; border-radius:16px; padding:18px 28px; display:flex; align-items:center; justify-content:space-between;">
            <span style="font-size:25px; font-weight:900; color:#65D882; letter-spacing:0.05em; text-transform:uppercase;">ROUTER (FRONT DESK)</span>
            <span style="font-size:27px; font-weight:700; color:#F6F7F1;">"{router_note}"</span>
          </div>

          {down_arrow}

          <!-- Step 3: 6 Specialist Boxes (2 Green Awake, 4 Gray Asleep) -->
          <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:16px;">
            {"".join(tiles)}
          </div>
        </div>
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_moe_brain_meter(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Proportional 100% Stored Brain vs ~10% Active Per Word bar visual + superpower callout."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "BRAIN STORED VS. BRAIN USED"))
    total_label = html_lib.escape(str(slide.get("total_label") or "TOTAL KNOWLEDGE STORED"))
    total_bar_text = html_lib.escape(str(slide.get("total_bar_text") or "GIANT LIBRARY OF EXPERTS"))
    active_label = html_lib.escape(str(slide.get("active_label") or "AWAKE FOR YOUR MESSAGE"))
    active_callout = html_lib.escape(str(slide.get("active_callout") or "Only ~10% awake per word!"))
    callout_tag = html_lib.escape(str(slide.get("callout_tag") or "THE SUPERPOWER"))
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:34px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="margin-bottom:30px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:32px 34px 36px 34px;">
          <div style="margin-bottom:34px;">
            <div style="display:flex; justify-content:space-between; align-items:baseline; margin-bottom:12px;">
              <span style="font-size:26px; font-weight:800; color:#3D4039; letter-spacing:0.04em; text-transform:uppercase;">{total_label}</span>
              <span style="font-family:'DM Mono',monospace; font-size:34px; font-weight:700; color:#141512;">100%</span>
            </div>
            <div style="width:100%; height:68px; border-radius:12px; background:linear-gradient(90deg, #4B4E47, #686B63);
                        display:flex; align-items:center; padding:0 28px;">
              <span style="font-size:28px; font-weight:800; color:#FFFFFF; letter-spacing:0.02em;">{total_bar_text}</span>
            </div>
          </div>

          <div>
            <div style="display:flex; justify-content:space-between; align-items:baseline; margin-bottom:12px;">
              <span style="font-size:26px; font-weight:800; color:#17722F; letter-spacing:0.04em; text-transform:uppercase;">{active_label}</span>
              <span style="font-family:'DM Mono',monospace; font-size:34px; font-weight:700; color:#17722F;">~10%</span>
            </div>
            <div style="display:flex; align-items:center; gap:20px;">
              <div style="width:94px; height:68px; border-radius:12px; background-image:url('{BRUSH_GREEN_VIVID}'); background-size:100% 100%; flex-shrink:0;"></div>
              <svg width="48" height="24" viewBox="0 0 48 24" fill="none" style="flex-shrink:0;">
                <path d="M44 12 H6" stroke="#1D7F38" stroke-width="4.5" stroke-linecap="round"/>
                <path d="M17 4 L6 12 L17 20" stroke="#1D7F38" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
              <span style="font-size:33px; font-weight:800; color:#17722F;">{active_callout}</span>
            </div>
          </div>
        </div>
      </div>

      <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #2EAD4E; border-radius:16px;
                  padding:30px 32px; box-shadow:0 8px 20px rgba(20,21,18,0.06); margin-bottom:30px;">
        <div style="display:inline-block; font-size:21px; font-weight:900; letter-spacing:0.06em; text-transform:uppercase;
                    color:#187330; background:#E7F8EC; border:1.5px solid #75CA8A; padding:6px 15px; border-radius:8px; margin-bottom:14px;">
          {callout_tag}
        </div>
        <div style="font-size:35px; font-weight:700; color:#141512; line-height:1.28;">
          {callout_text}
        </div>
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_moe_grid_compare(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Side-by-side Dense (all 12 dots red) vs MoE (only 2 of 12 dots green) comparison."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    left_card = slide.get("left") or {}
    right_card = slide.get("right") or {}

    def dot_grid_svg(active_indices: set[int], active_color: str) -> str:
        dots = []
        idx_d = 0
        for r in range(3):
            for c in range(4):
                cx = 46 + c * 62
                cy = 44 + r * 58
                if idx_d in active_indices:
                    dots.append(
                        f'<circle cx="{cx}" cy="{cy}" r="18" fill="{active_color}" stroke="#FFFFFF" stroke-width="3"/>'
                    )
                else:
                    dots.append(
                        f'<circle cx="{cx}" cy="{cy}" r="16" fill="#E3E5DD" stroke="#C7CAC0" stroke-width="2.5"/>'
                    )
                idx_d += 1
        return f'<svg width="280" height="204" viewBox="0 0 280 204" fill="none">{"".join(dots)}</svg>'

    dense_svg = dot_grid_svg(set(range(12)), "#DC3838")
    moe_svg = dot_grid_svg({1, 6}, "#27AE4D")

    def render_card(card: dict[str, Any], svg_str: str) -> str:
        is_green = str(card.get("dot") or "red").lower() == "green"
        dot_hex = "#27AE4D" if is_green else "#D93636"
        border_col = "#9DD4A8" if is_green else "#E5AEAE"
        hdr_bg = "#EAF8EE" if is_green else "#FBF0F0"
        hdr_fg = "#187330" if is_green else "#9E2424"
        stage_bg = "#F5FAF6" if is_green else "#FDF7F7"
        badge_bg = "#E7F8EC" if is_green else "#FCEBEB"
        badge_fg = "#187330" if is_green else "#B52B2B"
        title = html_lib.escape(str(card.get("title") or ""))
        badge = html_lib.escape(str(card.get("badge") or ""))
        main = format_rich_text(str(card.get("main") or ""))
        sub = format_rich_text(str(card.get("sub") or ""))
        return f"""
        <div class="win-card" style="flex:1; display:flex; flex-direction:column; border:2px solid {border_col};">
          <div class="win-header" style="background:{hdr_bg}; display:flex; align-items:center; gap:12px; padding:20px 24px;">
            <span style="width:16px; height:16px; border-radius:50%; background:{dot_hex}; flex-shrink:0;"></span>
            <span style="font-size:23px; font-weight:800; color:{hdr_fg}; letter-spacing:0.04em;">{title}</span>
          </div>
          <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:26px 26px 30px 26px;">
            <div style="flex:1; display:flex; align-items:center; justify-content:center; background:{stage_bg};
                        border:1.5px solid #EAECE6; border-radius:16px; padding:14px; margin-bottom:22px;">
              {svg_str}
            </div>
            <div>
              <div style="display:inline-block; background:{badge_bg}; color:{badge_fg}; font-size:22px; font-weight:900;
                          letter-spacing:0.04em; padding:7px 18px; border-radius:10px; text-transform:uppercase; margin-bottom:16px;">
                {badge}
              </div>
              <div style="font-size:32px; font-weight:800; color:#141512; line-height:1.24; margin-bottom:14px;">
                {main}
              </div>
              <div style="font-size:29px; font-weight:600; color:#484B43; line-height:1.28; padding-top:14px; border-top:1.5px solid #E6E7E0;">
                {sub}
              </div>
            </div>
          </div>
        </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:34px;">
        {format_rich_text(headline)}
      </div>
      <div style="display:flex; gap:26px; flex:1; margin-bottom:30px;">
        {render_card(left_card, dense_svg)}
        {render_card(right_card, moe_svg)}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_gpu_simple_math(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Slide 2 for CPU vs GPU: 2x3 grid of tiny elementary multiplications + x100 BILLION AT ONCE banner."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "WHAT AI CALCULATES EVERY SECOND"))
    examples = slide.get("examples") or ["2 × 3 = 6", "4 × 5 = 20", "0.8 × 2 = 1.6", "7 × 1 = 7", "3 × 9 = 27", "0.5 × 6 = 3"]
    banner_text = html_lib.escape(str(slide.get("banner_text") or "× 100 BILLION TIMES AT ONCE!"))
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    tiles = "".join(
        f"""<div style="background:#FAFBF6; border:2px solid #D4D7CD; border-radius:14px; padding:22px 14px;
                        text-align:center; font-family:'DM Mono','IBM Plex Mono',monospace; font-size:31px; font-weight:700; color:#141512;">
              {html_lib.escape(str(ex))}
            </div>"""
        for ex in examples[:6]
    )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:32px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="margin-bottom:28px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:28px 28px 24px 28px;">
          <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:18px; margin-bottom:24px;">
            {tiles}
          </div>
          <div style="background:#EAF8EE; border:2.5px solid #4FB968; border-radius:14px; padding:18px 24px;
                      text-align:center; font-size:29px; font-weight:900; color:#15702D; letter-spacing:0.04em; text-transform:uppercase;">
            {banner_text}
          </div>
        </div>
      </div>

      <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #2EAD4E; border-radius:16px;
                  padding:26px 32px; font-size:33px; font-weight:700; color:#141512; line-height:1.28; margin-bottom:28px;
                  box-shadow:0 8px 20px rgba(20,21,18,0.05);">
        {callout_text}
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_gpu_kitchen_split(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """CPU (8 big cores / master chefs) vs GPU (5,000 tiny parallel cores / line cooks) side-by-side."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    left_card = slide.get("left") or {}
    right_card = slide.get("right") or {}

    cpu_svg = """
    <svg width="286" height="206" viewBox="0 0 286 206" fill="none">
      <rect x="26" y="14" width="234" height="178" rx="18" fill="#FFFFFF" stroke="#D93636" stroke-width="3.5"/>
      <!-- 4 big complex CPU cores (representing 8 master chefs) -->
      <rect x="46" y="34" width="88" height="62" rx="12" fill="#FCEBEB" stroke="#D93636" stroke-width="3"/>
      <rect x="152" y="34" width="88" height="62" rx="12" fill="#FCEBEB" stroke="#D93636" stroke-width="3"/>
      <rect x="46" y="110" width="88" height="62" rx="12" fill="#FCEBEB" stroke="#D93636" stroke-width="3"/>
      <rect x="152" y="110" width="88" height="62" rx="12" fill="#FCEBEB" stroke="#D93636" stroke-width="3"/>
      <text x="90" y="72" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#9E2424">BIG</text>
      <text x="196" y="72" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#9E2424">BIG</text>
      <text x="90" y="148" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#9E2424">BIG</text>
      <text x="196" y="148" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#9E2424">BIG</text>
    </svg>"""

    tiny_cores = []
    for r in range(6):
        for c in range(8):
            x = 42 + c * 26
            y = 30 + r * 25
            tiny_cores.append(f'<rect x="{x}" y="{y}" width="19" height="18" rx="4" fill="#27AE4D"/>')
    gpu_svg = (
        '<svg width="286" height="206" viewBox="0 0 286 206" fill="none">'
        '<rect x="26" y="14" width="234" height="178" rx="18" fill="#FFFFFF" stroke="#27AE4D" stroke-width="3.5"/>'
        + "".join(tiny_cores)
        + "</svg>"
    )

    def render_side(card: dict[str, Any], svg_str: str) -> str:
        is_green = str(card.get("dot") or "red").lower() == "green"
        dot_hex = "#27AE4D" if is_green else "#D93636"
        border_col = "#9DD4A8" if is_green else "#E5AEAE"
        hdr_bg = "#EAF8EE" if is_green else "#FBF0F0"
        hdr_fg = "#187330" if is_green else "#9E2424"
        stage_bg = "#F5FAF6" if is_green else "#FDF7F7"
        pill_cls = "pill-green" if is_green else "pill-red"
        title = html_lib.escape(str(card.get("title") or ""))
        main = format_rich_text(str(card.get("main") or ""))
        badge = html_lib.escape(str(card.get("badge") or ""))
        return f"""
        <div class="win-card" style="flex:1; display:flex; flex-direction:column; border:2px solid {border_col};">
          <div class="win-header" style="background:{hdr_bg}; display:flex; align-items:center; gap:12px; padding:20px 24px;">
            <span style="width:16px; height:16px; border-radius:50%; background:{dot_hex}; flex-shrink:0;"></span>
            <span style="font-size:23px; font-weight:800; color:{hdr_fg}; letter-spacing:0.04em;">{title}</span>
          </div>
          <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:26px 26px 30px 26px;">
            <div style="flex:1; display:flex; align-items:center; justify-content:center; background:{stage_bg};
                        border:1.5px solid #EAECE6; border-radius:16px; padding:16px; margin-bottom:24px;">
              {svg_str}
            </div>
            <div>
              <div style="font-size:33px; font-weight:800; color:#141512; line-height:1.25; margin-bottom:20px;">
                {main}
              </div>
              <div class="status-pill {pill_cls}" style="display:block; margin-left:0; text-align:center; font-size:21px; padding:11px 14px;">
                {badge}
              </div>
            </div>
          </div>
        </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:34px;">
        {format_rich_text(headline)}
      </div>
      <div style="display:flex; gap:26px; flex:1; margin-bottom:30px;">
        {render_side(left_card, cpu_svg)}
        {render_side(right_card, gpu_svg)}
      </div>
      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_gpu_lanes_race(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Serial (1 lane queue) vs Parallel (5 simultaneous lanes) visual race diagram."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "FINISHING 1,000,000 SIMPLE MATH STEPS"))
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    serial_svg = """
    <svg width="836" height="84" viewBox="0 0 836 84" fill="none" style="display:block; width:100%;">
      <rect x="2" y="14" width="600" height="56" rx="12" fill="#FFF4F4" stroke="#E49C9C" stroke-width="2.5"/>
      <rect x="18" y="25" width="78" height="34" rx="8" fill="#DC3838"/>
      <text x="57" y="49" text-anchor="middle" font-family="DM Mono, monospace" font-size="22" font-weight="700" fill="#FFFFFF">#1</text>
      <path d="M106 42 H130 M122 34 L132 42 L122 50" stroke="#B52B2B" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="142" y="25" width="78" height="34" rx="8" fill="#DC3838" fill-opacity="0.78"/>
      <text x="181" y="49" text-anchor="middle" font-family="DM Mono, monospace" font-size="22" font-weight="700" fill="#FFFFFF">#2</text>
      <path d="M230 42 H254 M246 34 L256 42 L246 50" stroke="#B52B2B" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="266" y="25" width="78" height="34" rx="8" fill="#DC3838" fill-opacity="0.56"/>
      <text x="305" y="49" text-anchor="middle" font-family="DM Mono, monospace" font-size="22" font-weight="700" fill="#FFFFFF">#3</text>
      <path d="M354 42 H378 M370 34 L380 42 L370 50" stroke="#B52B2B" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="390" y="25" width="78" height="34" rx="8" fill="#DC3838" fill-opacity="0.38"/>
      <text x="429" y="49" text-anchor="middle" font-family="DM Mono, monospace" font-size="22" font-weight="700" fill="#FFFFFF">#4</text>
      <text x="530" y="50" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="24" font-weight="800" fill="#B52B2B">. . .</text>
      <rect x="624" y="16" width="208" height="52" rx="12" fill="#FCEBEB" stroke="#DF8C8C" stroke-width="2.2"/>
      <text x="728" y="49" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="21" font-weight="900" fill="#B52B2B">SLOW FOR AI</text>
    </svg>"""

    lanes = []
    for idx_l in range(5):
        y = 10 + idx_l * 34
        lanes.append(
            f'<rect x="2" y="{y}" width="600" height="24" rx="7" fill="#EAF8EE" stroke="#85CF97" stroke-width="1.8"/>'
            f'<rect x="14" y="{y + 4}" width="470" height="16" rx="5" fill="#27AE4D"/>'
            f'<path d="M498 {y + 12} H576 M564 {y + 5} L578 {y + 12} L564 {y + 19}" stroke="#17722F" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    parallel_svg = (
        '<svg width="836" height="184" viewBox="0 0 836 184" fill="none" style="display:block; width:100%;">'
        + "".join(lanes)
        + '<rect x="624" y="56" width="208" height="72" rx="14" fill="#E7F8EC" stroke="#4FB968" stroke-width="2.8"/>'
        + '<text x="728" y="88" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="25" font-weight="900" fill="#15702D">100x</text>'
        + '<text x="728" y="115" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="20" font-weight="900" fill="#15702D">FASTER!</text>'
        + "</svg>"
    )

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:30px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="margin-bottom:26px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:26px 32px 30px 32px;">
          <div style="margin-bottom:26px;">
            <div style="font-size:23px; font-weight:800; color:#B52B2B; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:8px;">
              ● CPU · 1 AT A TIME (SERIAL)
            </div>
            {serial_svg}
          </div>
          <div style="padding-top:22px; border-top:1.5px solid #E6E7E0;">
            <div style="font-size:23px; font-weight:800; color:#17722F; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:10px;">
              ● GPU · THOUSANDS AT ONCE (PARALLEL)
            </div>
            {parallel_svg}
          </div>
        </div>
      </div>

      <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #2EAD4E; border-radius:16px;
                  padding:24px 30px; font-size:32px; font-weight:700; color:#141512; line-height:1.28; margin-bottom:26px;">
        {callout_text}
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_gpu_pixels_to_ai(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """2-card vertical bridge: Video Game Pixel Math -> Exact Same Matrix Math -> Modern AI."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    top_title = html_lib.escape(str(slide.get("top_title") or "1. VIDEO GAMES"))
    top_badge = html_lib.escape(str(slide.get("top_badge") or "THE ORIGIN"))
    top_main = format_rich_text(str(slide.get("top_main") or ""))
    top_sub = format_rich_text(str(slide.get("top_sub") or ""))
    arrow_label = html_lib.escape(str(slide.get("arrow_label") or "EXACT SAME MATRIX MATH!"))
    bot_title = html_lib.escape(str(slide.get("bot_title") or "2. MODERN AI"))
    bot_badge = html_lib.escape(str(slide.get("bot_badge") or "THE BREAKTHROUGH"))
    bot_main = format_rich_text(str(slide.get("bot_main") or ""))
    bot_sub = format_rich_text(str(slide.get("bot_sub") or ""))

    pixel_icon = """
    <div style="width:124px; height:124px; border-radius:24px; background:#FBF0F0; border:2.5px solid #E3A0A0;
                display:flex; align-items:center; justify-content:center; flex-shrink:0;">
      <svg width="74" height="74" viewBox="0 0 64 64" fill="none">
        <rect x="8" y="8" width="14" height="14" rx="3" fill="#D93636"/>
        <rect x="25" y="8" width="14" height="14" rx="3" fill="#D93636" fill-opacity="0.65"/>
        <rect x="42" y="8" width="14" height="14" rx="3" fill="#D93636" fill-opacity="0.35"/>
        <rect x="8" y="25" width="14" height="14" rx="3" fill="#D93636" fill-opacity="0.65"/>
        <rect x="25" y="25" width="14" height="14" rx="3" fill="#D93636"/>
        <rect x="42" y="25" width="14" height="14" rx="3" fill="#D93636" fill-opacity="0.65"/>
        <rect x="8" y="42" width="14" height="14" rx="3" fill="#D93636" fill-opacity="0.35"/>
        <rect x="25" y="42" width="14" height="14" rx="3" fill="#D93636" fill-opacity="0.65"/>
        <rect x="42" y="42" width="14" height="14" rx="3" fill="#D93636"/>
      </svg>
    </div>"""

    ai_icon = """
    <div style="width:124px; height:124px; border-radius:24px; background:#E9F8ED; border:2.5px solid #75CA8A;
                display:flex; align-items:center; justify-content:center; flex-shrink:0;">
      <svg width="74" height="74" viewBox="0 0 64 64" fill="none">
        <line x1="16" y1="16" x2="48" y2="16" stroke="#1E8B3D" stroke-width="3"/>
        <line x1="16" y1="16" x2="48" y2="48" stroke="#1E8B3D" stroke-width="3"/>
        <line x1="16" y1="48" x2="48" y2="16" stroke="#1E8B3D" stroke-width="3"/>
        <line x1="16" y1="48" x2="48" y2="48" stroke="#1E8B3D" stroke-width="3"/>
        <line x1="16" y1="32" x2="48" y2="32" stroke="#1E8B3D" stroke-width="3"/>
        <circle cx="16" cy="16" r="6" fill="#27AE4D"/>
        <circle cx="16" cy="32" r="6" fill="#27AE4D"/>
        <circle cx="16" cy="48" r="6" fill="#27AE4D"/>
        <circle cx="48" cy="16" r="6" fill="#27AE4D"/>
        <circle cx="48" cy="32" r="6" fill="#27AE4D"/>
        <circle cx="48" cy="48" r="6" fill="#27AE4D"/>
      </svg>
    </div>"""

    arrow_html = f"""
    <div style="display:flex; align-items:center; justify-content:center; gap:18px; margin:28px 0;">
      <svg width="46" height="64" viewBox="0 0 46 64" fill="none">
        <path d="M23 4 L23 52" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M8 38 L23 56 L38 38" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <div style="background:#E7F8EC; border:2.5px solid #4FB968; color:#187330; font-size:26px; font-weight:900;
                  letter-spacing:0.04em; padding:14px 28px; border-radius:999px; text-transform:uppercase;">
        {arrow_label}
      </div>
      <svg width="46" height="64" viewBox="0 0 46 64" fill="none">
        <path d="M23 4 L23 52" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
        <path d="M8 38 L23 56 L38 38" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:36px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="border:2px solid #E4B2B2;">
        <div class="win-header" style="background:#FBF0F0; display:flex; align-items:center; gap:14px;">
          <span style="width:16px; height:16px; border-radius:50%; background:#D93636;"></span>
          <span style="color:#9E2424;">{top_title}</span>
          <span class="status-pill pill-red" style="font-size:20px;">{top_badge}</span>
        </div>
        <div class="win-body" style="padding:36px 34px; display:flex; align-items:center; gap:28px;">
          {pixel_icon}
          <div>
            <div style="font-size:35px; font-weight:800; color:#141512; line-height:1.2;">{top_main}</div>
            <div style="font-size:30px; font-weight:600; color:#474A43; margin-top:12px; line-height:1.25;">{top_sub}</div>
          </div>
        </div>
      </div>

      {arrow_html}

      <div class="win-card" style="border:2.5px solid #8CD19B; margin-bottom:32px;">
        <div class="win-header" style="background:#EAF8EE; display:flex; align-items:center; gap:14px;">
          <span style="width:16px; height:16px; border-radius:50%; background:#27AE4D;"></span>
          <span style="color:#187330;">{bot_title}</span>
          <span class="status-pill pill-green" style="font-size:20px;">{bot_badge}</span>
        </div>
        <div class="win-body" style="padding:36px 34px; display:flex; align-items:center; gap:28px;">
          {ai_icon}
          <div>
            <div style="font-size:35px; font-weight:800; color:#141512; line-height:1.2;">{bot_main}</div>
            <div style="font-size:30px; font-weight:600; color:#1D7233; margin-top:12px; line-height:1.25;">{bot_sub}</div>
          </div>
        </div>
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_gpu_nvidia_moat(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """2-layer Hardware + CUDA Software moat stack explaining why Nvidia stayed ahead."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "WHY NOBODY CAUGHT UP FAST"))
    top_label = html_lib.escape(str(slide.get("top_label") or "CUDA SOFTWARE (2006)"))
    top_badge = html_lib.escape(str(slide.get("top_badge") or "THE REAL MOAT"))
    top_main = format_rich_text(str(slide.get("top_main") or ""))
    top_sub = format_rich_text(str(slide.get("top_sub") or ""))
    bot_label = html_lib.escape(str(slide.get("bot_label") or "NVIDIA GPU HARDWARE"))
    bot_badge = html_lib.escape(str(slide.get("bot_badge") or "THE ENGINE"))
    bot_main = format_rich_text(str(slide.get("bot_main") or ""))
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:32px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="margin-bottom:26px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:28px 30px 30px 30px;">
          <!-- Layer 1: CUDA Software Moat -->
          <div style="background:#EAF8EE; border:3px solid #27AE4D; border-radius:18px; padding:26px 28px;">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:14px;">
              <span style="font-size:24px; font-weight:900; color:#15702D; letter-spacing:0.04em;">{top_label}</span>
              <span class="status-pill pill-green" style="font-size:19px;">{top_badge}</span>
            </div>
            <div style="font-size:34px; font-weight:800; color:#141512; line-height:1.22;">{top_main}</div>
            <div style="font-size:29px; font-weight:600; color:#1F5A2E; margin-top:10px; line-height:1.26;">{top_sub}</div>
          </div>

          <div style="text-align:center; padding:14px 0; font-size:22px; font-weight:900; color:#5A5D55; letter-spacing:0.06em;">
            ↓ LOCKED DIRECTLY ON TOP OF ↓
          </div>

          <!-- Layer 2: GPU Hardware -->
          <div style="background:#181A17; border-radius:18px; padding:26px 28px;">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:12px;">
              <span style="font-size:24px; font-weight:900; color:#65D882; letter-spacing:0.04em;">{bot_label}</span>
              <span style="font-size:19px; font-weight:800; color:#F6F7F1; background:rgba(255,255,255,0.14); padding:6px 14px; border-radius:8px; letter-spacing:0.04em;">{bot_badge}</span>
            </div>
            <div style="font-size:32px; font-weight:700; color:#F6F7F1; line-height:1.25;">{bot_main}</div>
          </div>
        </div>
      </div>

      <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #2EAD4E; border-radius:16px;
                  padding:22px 30px; font-size:31px; font-weight:700; color:#141512; line-height:1.28; margin-bottom:26px;">
        {callout_text}
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_voice_lag_timeline(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Slide 2 for Voice AI: 3-step awkward silence conversation timeline (0.0s -> 3.0s pause -> 3.4s robot reply)."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "WHAT EVERY OLD VOICE BOT FELT LIKE"))
    user_line = html_lib.escape(str(slide.get("user_line") or "\"Hey, check my flight status.\""))
    pause_badge = html_lib.escape(str(slide.get("pause_badge") or "3.0s AWKWARD SILENCE"))
    pause_sub = html_lib.escape(str(slide.get("pause_sub") or "Spinning while you stare at the screen..."))
    bot_line = html_lib.escape(str(slide.get("bot_line") or "\"Your. Flight. Is. On. Time.\""))

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:32px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="flex:1; display:flex; flex-direction:column; margin-bottom:30px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:30px 32px;">
          <!-- Step 1: You speak -->
          <div style="background:#F4F5F0; border:2px solid #D3D5CD; border-radius:16px; padding:24px 28px;">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:10px;">
              <span style="font-size:21px; font-weight:900; color:#3E4039; letter-spacing:0.05em;">YOU SPEAK</span>
              <span style="font-family:'DM Mono',monospace; font-size:22px; font-weight:700; color:#187330; background:#E7F8EC; padding:4px 12px; border-radius:8px;">0.0s</span>
            </div>
            <div style="font-size:34px; font-weight:800; color:#141512; line-height:1.2;">{user_line}</div>
          </div>

          <!-- Step 2: Giant Awkward 3-Second Red Pause -->
          <div style="background:#FFF3F3; border:2.8px dashed #D94545; border-radius:16px; padding:28px 28px; text-align:center;">
            <div style="display:flex; align-items:center; justify-content:center; gap:18px; margin-bottom:14px;">
              <span style="width:20px; height:20px; border-radius:50%; background:#DC3838;"></span>
              <span style="width:20px; height:20px; border-radius:50%; background:#DC3838; opacity:0.65;"></span>
              <span style="width:20px; height:20px; border-radius:50%; background:#DC3838; opacity:0.35;"></span>
              <span class="status-pill pill-red" style="margin-left:10px; font-size:22px; padding:8px 18px;">{pause_badge}</span>
            </div>
            <div style="font-size:30px; font-weight:700; color:#9E2424;">{pause_sub}</div>
          </div>

          <!-- Step 3: Flat Robot Reply -->
          <div style="background:#F4F5F0; border:2px solid #D3D5CD; border-radius:16px; padding:24px 28px;">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:10px;">
              <span style="font-size:21px; font-weight:900; color:#6D7068; letter-spacing:0.05em;">FLAT ROBOT REPLY</span>
              <span style="font-family:'DM Mono',monospace; font-size:22px; font-weight:700; color:#B52B2B; background:#FCEBEB; padding:4px 12px; border-radius:8px;">3.4s</span>
            </div>
            <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:31px; font-weight:600; color:#484B43; line-height:1.25;">{bot_line}</div>
          </div>
        </div>
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_voice_relay_race(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Slide 3 for Voice AI: 3-stage cascaded relay pipeline (Speech-to-Text -> Text AI -> Text-to-Speech)."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "CASCADED PIPELINE · ~3,000ms TOTAL LAG"))
    stages = slide.get("stages") or []

    arrow = """
    <svg width="36" height="38" viewBox="0 0 36 38" fill="none" style="display:block; margin:6px auto;">
      <path d="M18 3 V30" stroke="#D13636" stroke-width="5" stroke-linecap="round"/>
      <path d="M8 20 L18 32 L28 20" stroke="#D13636" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""

    blocks = []
    for idx_s, st in enumerate(stages[:3], start=1):
        title = html_lib.escape(str(st.get("title") or ""))
        lag = html_lib.escape(str(st.get("lag") or ""))
        desc = format_rich_text(str(st.get("desc") or ""))
        blocks.append(
            f"""<div style="background:#FFF6F6; border:2.2px solid #E5A0A0; border-radius:16px; padding:22px 26px;">
                  <div style="display:flex; align-items:center; gap:14px; margin-bottom:10px;">
                    <span style="width:40px; height:40px; border-radius:50%; background:#D93636; color:#FFFFFF;
                                 display:inline-flex; align-items:center; justify-content:center; font-size:22px; font-weight:900; flex-shrink:0;">{idx_s}</span>
                    <span style="font-size:24px; font-weight:900; color:#9E2424; letter-spacing:0.04em; text-transform:uppercase;">{title}</span>
                    <span class="status-pill pill-red" style="font-size:21px; padding:6px 15px;">{lag}</span>
                  </div>
                  <div style="font-size:32px; font-weight:700; color:#141512; line-height:1.24; padding-left:54px;">{desc}</div>
                </div>"""
        )
        if idx_s < len(stages[:3]):
            blocks.append(arrow)

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:30px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="flex:1; display:flex; flex-direction:column; margin-bottom:28px;">
        <div class="win-header" style="background:#FBF0F0; color:#9E2424;">{card_header}</div>
        <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:center; padding:24px 30px;">
          {"".join(blocks)}
        </div>
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_voice_lost_tone(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Slide 4 for Voice AI: Two totally different emotional voices flattened into the exact same plain text."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "WHAT GOT ERASED IN TRANSLATION"))
    top_tone = html_lib.escape(str(slide.get("top_tone") or "ANGRY SIGH"))
    top_quote = html_lib.escape(str(slide.get("top_quote") or "\"Fine...\""))
    bot_tone = html_lib.escape(str(slide.get("bot_tone") or "HAPPY LAUGH"))
    bot_quote = html_lib.escape(str(slide.get("bot_quote") or "\"Fine!\""))
    flat_text = html_lib.escape(str(slide.get("flat_text") or "\"Fine.\""))
    flat_badge = html_lib.escape(str(slide.get("flat_badge") or "EXACT SAME TEXT!"))
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    wave_red = """
    <svg width="56" height="44" viewBox="0 0 56 44" fill="none" style="flex-shrink:0;">
      <path d="M6 26 V18 M14 34 V10 M22 28 V16 M30 38 V6 M38 29 V15 M46 33 V11" stroke="#D93636" stroke-width="4.5" stroke-linecap="round"/>
    </svg>"""

    wave_green = """
    <svg width="56" height="44" viewBox="0 0 56 44" fill="none" style="flex-shrink:0;">
      <path d="M6 26 V18 M14 32 V12 M22 38 V6 M30 30 V14 M38 36 V8 M46 28 V16" stroke="#27AE4D" stroke-width="4.5" stroke-linecap="round"/>
    </svg>"""

    converge_red = """
    <svg width="96" height="270" viewBox="0 0 96 270" fill="none" style="flex-shrink:0;">
      <path d="M4 62 C44 62, 48 130, 84 135" stroke="#D13636" stroke-width="5" stroke-linecap="round" fill="none"/>
      <path d="M4 208 C44 208, 48 140, 84 135" stroke="#D13636" stroke-width="5" stroke-linecap="round" fill="none"/>
      <path d="M68 121 L87 135 L68 149" stroke="#D13636" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </svg>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:30px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="margin-bottom:26px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:30px 30px; display:flex; align-items:center; justify-content:space-between; gap:8px;">
          <div style="width:404px; display:flex; flex-direction:column; gap:24px;">
            <div style="background:#FFF3F3; border:2.5px solid #E59B9B; border-radius:16px; padding:22px 24px; display:flex; align-items:center; gap:18px;">
              {wave_red}
              <div>
                <div style="font-size:19px; font-weight:900; color:#B52B2B; letter-spacing:0.06em;">{top_tone}</div>
                <div style="font-size:36px; font-weight:800; color:#141512;">{top_quote}</div>
              </div>
            </div>
            <div style="background:#EAF8EE; border:2.5px solid #79CA8C; border-radius:16px; padding:22px 24px; display:flex; align-items:center; gap:18px;">
              {wave_green}
              <div>
                <div style="font-size:19px; font-weight:900; color:#17722F; letter-spacing:0.06em;">{bot_tone}</div>
                <div style="font-size:36px; font-weight:800; color:#141512;">{bot_quote}</div>
              </div>
            </div>
          </div>

          {converge_red}

          <div style="width:324px; background:#F2F3EE; border:3px dashed #B5B8AE; border-radius:20px; padding:34px 22px;
                      display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:16px;">
            <div style="font-size:19px; font-weight:900; color:#666960; letter-spacing:0.06em;">WHAT OLD AI SAW</div>
            <div style="font-family:'DM Mono','IBM Plex Mono',monospace; font-size:48px; font-weight:700; color:#141512;">
              {flat_text}
            </div>
            <span class="status-pill pill-red" style="margin-left:0; font-size:20px; padding:8px 16px;">{flat_badge}</span>
          </div>
        </div>
      </div>

      <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #D93636; border-radius:16px;
                  padding:26px 30px; font-size:33px; font-weight:700; color:#141512; line-height:1.28; margin-bottom:26px;">
        {callout_text}
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_voice_native_wire(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Slide 5 for Voice AI: 3-step Cascaded Relay (~3,000ms) vs Single Direct Native Audio Wire (~300ms)."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    card_header = html_lib.escape(str(slide.get("card_header") or "RELAY RACE VS. DIRECT WIRE"))
    callout_text = format_rich_text(str(slide.get("callout_text") or ""))

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:30px;">
        {format_rich_text(headline)}
      </div>

      <div class="win-card" style="margin-bottom:26px;">
        <div class="win-header">{card_header}</div>
        <div class="win-body" style="padding:28px 30px 30px 30px;">
          <!-- OLD: 3-step chain -->
          <div style="background:#FFF4F4; border:2.5px solid #E5A0A0; border-radius:18px; padding:24px 26px; margin-bottom:26px;">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:18px;">
              <span style="font-size:23px; font-weight:900; color:#B52B2B; letter-spacing:0.04em;">OLD · 3 HANDOFFS</span>
              <span class="status-pill pill-red" style="font-size:22px; padding:7px 16px;">~3,000 ms</span>
            </div>
            <div style="display:flex; align-items:center; justify-content:space-between; gap:8px;">
              <span style="background:#FFFFFF; border:2px solid #E49C9C; border-radius:10px; padding:10px 16px; font-size:25px; font-weight:800; color:#141512;">Voice</span>
              <span style="font-size:26px; font-weight:900; color:#D13636;">→</span>
              <span style="background:#FFFFFF; border:2px solid #E49C9C; border-radius:10px; padding:10px 16px; font-size:25px; font-weight:800; color:#9E2424;">Text</span>
              <span style="font-size:26px; font-weight:900; color:#D13636;">→</span>
              <span style="background:#FFFFFF; border:2px solid #E49C9C; border-radius:10px; padding:10px 16px; font-size:25px; font-weight:800; color:#141512;">Brain</span>
              <span style="font-size:26px; font-weight:900; color:#D13636;">→</span>
              <span style="background:#FFFFFF; border:2px solid #E49C9C; border-radius:10px; padding:10px 16px; font-size:25px; font-weight:800; color:#9E2424;">Text</span>
              <span style="font-size:26px; font-weight:900; color:#D13636;">→</span>
              <span style="background:#FFFFFF; border:2px solid #E49C9C; border-radius:10px; padding:10px 16px; font-size:25px; font-weight:800; color:#141512;">Voice</span>
            </div>
          </div>

          <!-- NEW: Native Direct Audio Wire -->
          <div style="background:#EAF8EE; border:3px solid #27AE4D; border-radius:18px; padding:26px 26px;">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:20px;">
              <span style="font-size:23px; font-weight:900; color:#15702D; letter-spacing:0.04em;">NEW · NATIVE AUDIO</span>
              <span class="status-pill pill-green" style="font-size:22px; padding:7px 16px;">~300 ms · 10x FASTER!</span>
            </div>
            <div style="display:flex; align-items:center; justify-content:space-between; gap:14px;">
              <span style="background:#FFFFFF; border:2.5px solid #27AE4D; border-radius:12px; padding:14px 26px; font-size:29px; font-weight:800; color:#141512;">Voice</span>
              <svg width="150" height="26" viewBox="0 0 150 26" fill="none" style="flex:1;">
                <path d="M4 13 H140" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
                <path d="M126 4 L142 13 L126 22" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
              <span style="background:#161614; border-radius:12px; padding:14px 28px; font-size:29px; font-weight:800; color:#65D882;">AI Brain</span>
              <svg width="150" height="26" viewBox="0 0 150 26" fill="none" style="flex:1;">
                <path d="M4 13 H140" stroke="#229942" stroke-width="6.5" stroke-linecap="round"/>
                <path d="M126 4 L142 13 L126 22" stroke="#229942" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
              <span style="background:#FFFFFF; border:2.5px solid #27AE4D; border-radius:12px; padding:14px 26px; font-size:29px; font-weight:800; color:#141512;">Voice</span>
            </div>
          </div>
        </div>
      </div>

      <div style="background:#FFFFFF; border:2px solid #C8CCC0; border-left:8px solid #2EAD4E; border-radius:16px;
                  padding:26px 30px; font-size:33px; font-weight:700; color:#141512; line-height:1.28; margin-bottom:26px;">
        {callout_text}
      </div>

      {render_dark_pill(slide.get("takeaway"))}
      {render_footer(index, total, handle)}
    </div>"""
    return body


def build_voice_interrupt_split(slide: dict[str, Any], index: int, total: int, handle: str, base_dir: Path | None) -> str:
    """Slide 6 for Voice AI: Walkie-Talkie (one way at a time) vs Real Phone Call (listens while talking)."""
    eyebrow = slide.get("eyebrow")
    headline = str(slide.get("headline") or "")
    hl_size = int(slide.get("headline_size", 78))
    left_card = slide.get("left") or {}
    right_card = slide.get("right") or {}

    walkie_svg = """
    <svg width="290" height="204" viewBox="0 0 290 204" fill="none">
      <!-- YOU box -->
      <rect x="14" y="34" width="102" height="54" rx="14" fill="#181A17"/>
      <text x="65" y="69" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="22" font-weight="800" fill="#FFFFFF">YOU</text>
      <!-- One-way stop arrow -->
      <path d="M122 61 H172" stroke="#D93636" stroke-width="5" stroke-linecap="round"/>
      <line x1="172" y1="43" x2="172" y2="79" stroke="#D93636" stroke-width="5.5" stroke-linecap="round"/>
      <text x="230" y="69" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="20" font-weight="900" fill="#B52B2B">WAIT...</text>
      <!-- BOT box below -->
      <rect x="174" y="116" width="102" height="54" rx="14" fill="#FCEBEB" stroke="#D93636" stroke-width="3"/>
      <text x="225" y="151" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="22" font-weight="800" fill="#9E2424">BOT</text>
      <path d="M166 143 H116" stroke="#D93636" stroke-width="5" stroke-linecap="round"/>
      <path d="M128 132 L114 143 L128 154" stroke="#D93636" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
      <text x="64" y="151" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#8C9086">LOCKED</text>
    </svg>"""

    call_svg = """
    <svg width="290" height="204" viewBox="0 0 290 204" fill="none">
      <rect x="14" y="72" width="90" height="60" rx="16" fill="#181A17"/>
      <text x="59" y="110" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="22" font-weight="800" fill="#FFFFFF">YOU</text>
      <rect x="186" y="72" width="90" height="60" rx="16" fill="#E7F8EC" stroke="#27AE4D" stroke-width="3.5"/>
      <text x="231" y="110" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="23" font-weight="900" fill="#15702D">AI</text>
      <!-- Two-way simultaneous live arrows -->
      <path d="M112 88 H174" stroke="#229942" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M162 77 L176 88 L162 99" stroke="#229942" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M178 118 H116" stroke="#229942" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M128 107 L114 118 L128 129" stroke="#229942" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
      <text x="145" y="44" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="20" font-weight="900" fill="#17722F">LIVE 2-WAY</text>
      <text x="145" y="176" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="19" font-weight="800" fill="#17722F">INSTANT STOP</text>
    </svg>"""

    def render_side(card: dict[str, Any], svg_str: str) -> str:
        is_green = str(card.get("dot") or "red").lower() == "green"
        dot_hex = "#27AE4D" if is_green else "#D93636"
        border_col = "#9DD4A8" if is_green else "#E5AEAE"
        hdr_bg = "#EAF8EE" if is_green else "#FBF0F0"
        hdr_fg = "#187330" if is_green else "#9E2424"
        stage_bg = "#F5FAF6" if is_green else "#FDF7F7"
        pill_cls = "pill-green" if is_green else "pill-red"
        title = html_lib.escape(str(card.get("title") or ""))
        main = format_rich_text(str(card.get("main") or ""))
        badge = html_lib.escape(str(card.get("badge") or ""))
        return f"""
        <div class="win-card" style="flex:1; display:flex; flex-direction:column; border:2px solid {border_col};">
          <div class="win-header" style="background:{hdr_bg}; display:flex; align-items:center; gap:12px; padding:20px 24px;">
            <span style="width:16px; height:16px; border-radius:50%; background:{dot_hex}; flex-shrink:0;"></span>
            <span style="font-size:23px; font-weight:800; color:{hdr_fg}; letter-spacing:0.04em;">{title}</span>
          </div>
          <div class="win-body" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:26px 26px 30px 26px;">
            <div style="flex:1; display:flex; align-items:center; justify-content:center; background:{stage_bg};
                        border:1.5px solid #EAECE6; border-radius:16px; padding:16px; margin-bottom:24px;">
              {svg_str}
            </div>
            <div>
              <div style="font-size:33px; font-weight:800; color:#141512; line-height:1.25; margin-bottom:20px;">
                {main}
              </div>
              <div class="status-pill {pill_cls}" style="display:block; margin-left:0; text-align:center; font-size:21px; padding:11px 14px;">
                {badge}
              </div>
            </div>
          </div>
        </div>"""

    body = f"""
    <div class="slide">
      {render_eyebrow(eyebrow, align='left')}
      <div class="headline" style="font-size:{hl_size}px; text-align:left; margin-bottom:34px;">
        {format_rich_text(headline)}
      </div>
      <div style="display:flex; gap:26px; flex:1; margin-bottom:30px;">
        {render_side(left_card, walkie_svg)}
        {render_side(right_card, call_svg)}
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
    "cover_shrink_hook": build_cover_shrink_hook,
    "size_problem_visual": build_size_problem_visual,
    "number_round_compare": build_number_round_compare,
    "size_bars_analogy": build_size_bars_analogy,
    "teacher_student_flow": build_teacher_student_flow,
    "two_tricks_combo": build_two_tricks_combo,
    "big_wins_list": build_big_wins_list,
    "cover_gps_map": build_cover_gps_map,
    "word_to_gps_flow": build_word_to_gps_flow,
    "meaning_map_2d": build_meaning_map_2d,
    "word_math_map": build_word_math_map,
    "search_compare_cards": build_search_compare_cards,
    "everything_one_map": build_everything_one_map,
    "cover_hook_cutout": build_cover_hook_cutout,
    "cover_poster_hook": build_cover_poster_hook,
    "moe_all_awake": build_moe_all_awake,
    "moe_hospital_split": build_moe_hospital_split,
    "moe_router_diagram": build_moe_router_diagram,
    "moe_brain_meter": build_moe_brain_meter,
    "moe_grid_compare": build_moe_grid_compare,
    "gpu_simple_math": build_gpu_simple_math,
    "gpu_kitchen_split": build_gpu_kitchen_split,
    "gpu_lanes_race": build_gpu_lanes_race,
    "gpu_pixels_to_ai": build_gpu_pixels_to_ai,
    "gpu_nvidia_moat": build_gpu_nvidia_moat,
    "voice_lag_timeline": build_voice_lag_timeline,
    "voice_relay_race": build_voice_relay_race,
    "voice_lost_tone": build_voice_lost_tone,
    "voice_native_wire": build_voice_native_wire,
    "voice_interrupt_split": build_voice_interrupt_split,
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
