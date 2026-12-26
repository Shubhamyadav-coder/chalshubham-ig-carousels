#!/usr/bin/env python3
"""
Version 2 Story-First Editorial Fable Renderer (`pine_fable_zine_v2`) for @chalshubham.

Synthesizes the approved Version 2 visual system from `references/`:
  - Off-White Graph Paper (#F7F8F5), Deep Pine (#122B24), Acid-Lime (#C8E64C), Sage Gray (#8F9C94)
  - EB Garamond display & narrative serif, Inter Display / Inter supporting prose,
    DkgHandwriting margin annotations & hand-drawn SVG arrows/ovals, DM Mono footer lockup
  - Zero repeated NPC card templates: every slide uses a bespoke story-driven layout
  - Mandatory 8-slide structure: Slides 1-7 story + Slide 8 dedicated Like/Save/Share/Follow CTA

Renders 1080x1350 baseline RGB JPEGs (< 8 MB, progressive=False) with automated overflow verification.
"""

from __future__ import annotations

import argparse
import base64
import html
import io
import mimetypes
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
CHROME_EXE = "/usr/bin/google-chrome"


def b64_uri(path: Path) -> str:
    mime = mimetypes.guess_type(str(path))[0] or "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def base_shell(styles: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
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
  }}
  .graph-paper {{
    background-color: #F7F8F5;
    background-image:
      linear-gradient(to right, rgba(18, 43, 36, 0.06) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(18, 43, 36, 0.06) 1px, transparent 1px);
    background-size: 56px 56px;
    color: #122B24;
  }}
  .pine-zine {{
    background-color: #122B24;
    background-image:
      linear-gradient(to right, rgba(247, 248, 245, 0.035) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(247, 248, 245, 0.035) 1px, transparent 1px);
    background-size: 56px 56px;
    color: #F7F8F5;
  }}
  .hand {{
    font-family: 'DkgHandwriting', 'Comic Neue', cursive;
    line-height: 1.15;
  }}
  .hand-bold {{
    font-family: 'DkgHandwriting', 'Comic Neue', cursive;
    line-height: 1.15;
    -webkit-text-stroke: 0.9px currentColor;
    letter-spacing: 0.015em;
  }}
  .serif-display {{
    font-family: 'EB Garamond', 'IBM Plex Serif', Georgia, serif;
  }}
  .marker {{
    background: #C8E64C;
    color: #122B24;
    padding: 2px 16px 6px 14px;
    border-radius: 10px;
    box-decoration-break: clone;
    -webkit-box-decoration-break: clone;
  }}
  .footer-mini {{
    position: absolute;
    left: 88px; right: 88px; bottom: 58px;
    display: flex; align-items: center; justify-content: space-between;
    font-family: 'DM Mono', monospace;
    font-size: 17px; letter-spacing: 0.06em;
    z-index: 20;
  }}
  {styles}
</style>
</head>
<body>
  {body}
</body>
</html>
"""


def build_slide8_cta(
    *,
    cta_kicker: str,
    cta_share_copy: str,
    total_slides: int = 8,
    headline_line1: str = "Keep this fable",
    headline_accent: str = "in your pocket.",
    next_teaser: str = "One sharp fable every evening at 6 PM IST. Zero textbook fluff.",
    bold_readability: bool = False,
) -> str:
    """
    Signature Version 2 Slide 8 Editorial CTA (Off-White Graph Paper + 4 Tactile Cutout Stickers):
    Explicitly covers LIKE, SAVE, SHARE (story-contextual), and FOLLOW @chalshubham.
    """
    kicker_esc = html.escape(cta_kicker)
    share_esc = html.escape(cta_share_copy)
    h1_esc = html.escape(headline_line1)
    h_acc_esc = html.escape(headline_accent)
    teaser_esc = html.escape(next_teaser)
    counter = f"{total_slides:02d} / {total_slides:02d}"
    hand_cls = "hand-bold" if bold_readability else "hand"
    bold_overrides = """
    .v2s8 { padding: 82px 82px 116px 82px; }
    .v2s8-kicker {
      font-size: 42px;
      background: rgba(200, 230, 76, 0.34);
      padding: 6px 18px 15px 18px;
      border-radius: 10px;
      border: 2.2px solid #122B24;
      margin-bottom: 24px;
    }
    .v2s8-h { font-size: 82px; }
    .v2s8-sub { font-size: 30px; font-weight: 600; max-width: 890px; margin-top: 16px; }
    .save-arrow-note { top: -74px; }
    .cta-card { min-height: 250px; padding: 25px 26px 23px 26px; }
    .cta-step-tag { font-size: 17px; opacity: 0.88; }
    .cta-title { font-size: 36px; }
    .cta-title-serif { font-size: 43px; }
    .cta-desc { font-size: 23.5px; font-weight: 600; line-height: 1.34; }
    .footer-mini { left: 82px; right: 82px; font-size: 20px; font-weight: 700; }
    """ if bold_readability else ""
    first_note_sz = "38px" if bold_readability else "32px"

    styles = """
    .v2s8 {
      padding: 92px 88px 126px 88px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .v2s8-kicker {
      font-size: 36px;
      color: #122B24;
      transform: rotate(-1.5deg);
      display: inline-block;
      margin-bottom: 22px;
    }
    .v2s8-h {
      font-family: 'EB Garamond', Georgia, serif;
      font-size: 76px;
      font-weight: 800;
      line-height: 0.99;
      letter-spacing: -0.028em;
      color: #122B24;
    }
    .v2s8-sub {
      margin-top: 18px;
      font-family: 'Inter', sans-serif;
      font-size: 27px;
      font-weight: 500;
      line-height: 1.38;
      color: #2D453E;
      max-width: 820px;
    }
    .cta-grid-wrap {
      position: relative;
      margin-top: 44px;
    }
    .save-arrow-note {
      position: absolute;
      right: 22px;
      top: -64px;
      z-index: 12;
      display: flex;
      align-items: flex-end;
      gap: 6px;
      color: #122B24;
    }
    .cta-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 28px;
    }
    .cta-card {
      position: relative;
      border-radius: 18px;
      padding: 25px 26px 24px 26px;
      min-height: 244px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .cta-card-white {
      background: #FFFFFF;
      border: 2.8px solid #122B24;
      color: #122B24;
      box-shadow: 9px 10px 0px rgba(18, 43, 36, 0.14);
    }
    .cta-card-lime {
      background: #C8E64C;
      border: 3px solid #122B24;
      color: #122B24;
      box-shadow: 10px 10px 0px #122B24;
    }
    .cta-card-pine {
      background: #122B24;
      border: 3px solid #122B24;
      color: #F7F8F5;
      box-shadow: 10px 10px 0px #C8E64C;
    }
    .cta-top-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .cta-step-tag {
      font-family: 'DM Mono', monospace;
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      opacity: 0.72;
    }
    .cta-icon-badge {
      width: 52px;
      height: 52px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .cta-title {
      font-family: 'Inter Display', 'Inter', sans-serif;
      font-size: 33px;
      font-weight: 900;
      letter-spacing: -0.025em;
      line-height: 1.08;
      margin-top: 16px;
    }
    .cta-title-serif {
      font-family: 'EB Garamond', Georgia, serif;
      font-size: 40px;
      font-weight: 800;
      letter-spacing: -0.02em;
      line-height: 1.02;
      margin-top: 14px;
    }
    .cta-desc {
      margin-top: 10px;
      font-family: 'Inter', sans-serif;
      font-size: 21px;
      font-weight: 500;
      line-height: 1.36;
    }
    .v2s8-signoff {
      margin-top: 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-top: 2px dashed rgba(18, 43, 36, 0.22);
      padding-top: 22px;
    }
    .signoff-left {
      display: flex;
      align-items: center;
      gap: 16px;
    }
    .handle-pill {
      display: inline-block;
      background: #122B24;
      color: #C8E64C;
      font-family: 'Inter Display', 'Inter', sans-serif;
      font-size: 24px;
      font-weight: 800;
      padding: 11px 24px;
      border-radius: 999px;
      letter-spacing: -0.01em;
    }
    """ + bold_overrides

    body = f"""
    <div class="slide graph-paper v2s8">
      <div>
        <div class="{hand_cls} v2s8-kicker">{kicker_esc}</div>
        <h2 class="v2s8-h">{h1_esc}<br><span class="marker">{h_acc_esc}</span></h2>
        <p class="v2s8-sub">One simple 60-second story on how money, tech, and power actually work. Zero textbook jargon.</p>
      </div>

      <div class="cta-grid-wrap">
        <div class="save-arrow-note">
          <span class="{hand_cls}" style="font-size:{first_note_sz}; transform:rotate(2deg); padding-bottom:10px;">do this first</span>
          <svg width="46" height="50" viewBox="0 0 46 50" fill="none">
            <path d="M36 4 C34 24, 24 38, 10 44" stroke="#122B24" stroke-width="3.6" stroke-linecap="round"/>
            <path d="M21 47 L8 45 L15 34" stroke="#122B24" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>

        <div class="cta-grid">
          <!-- 01 LIKE -->
          <div class="cta-card cta-card-white" style="transform: rotate(-1.3deg);">
            <div class="cta-top-row">
              <span class="cta-step-tag" style="color:#4D635B;">01 &middot; LIKE</span>
              <div class="cta-icon-badge" style="background:#F0F5E4; border:2px solid #122B24;">
                <svg width="26" height="26" viewBox="0 0 24 24" fill="#C8E64C" stroke="#122B24" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>
                </svg>
              </div>
            </div>
            <div>
              <div class="cta-title">Tap the heart</div>
              <p class="cta-desc" style="color:#364F46;">Tell the feed you want sharper stories, not recycled noise.</p>
            </div>
          </div>

          <!-- 02 SAVE (Hero Acid-Lime Sticker) -->
          <div class="cta-card cta-card-lime" style="transform: rotate(1.1deg);">
            <div class="cta-top-row">
              <span class="cta-step-tag" style="color:#122B24; opacity:0.85;">02 &middot; SAVE</span>
              <div class="cta-icon-badge" style="background:#122B24;">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="#C8E64C" stroke="#C8E64C" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z"/>
                </svg>
              </div>
            </div>
            <div>
              <div class="cta-title">Save for later</div>
              <p class="cta-desc" style="color:#122B24; font-weight:600;">Bookmark this mental model before the scroll buries it.</p>
            </div>
          </div>

          <!-- 03 SHARE (Contextual Story Prompt) -->
          <div class="cta-card cta-card-white" style="transform: rotate(0.9deg);">
            <div class="cta-top-row">
              <span class="cta-step-tag" style="color:#4D635B;">03 &middot; SHARE</span>
              <div class="cta-icon-badge" style="background:#F0F5E4; border:2px solid #122B24;">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="#C8E64C" stroke="#122B24" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="m22 2-7 20-4-9-9-4Z"/>
                  <path d="M22 2 11 13"/>
                </svg>
              </div>
            </div>
            <div>
              <div class="cta-title">Pass it on</div>
              <p class="cta-desc" style="color:#364F46;">{share_esc}</p>
            </div>
          </div>

          <!-- 04 FOLLOW @chalshubham (Deep Pine Anchor Sticker) -->
          <div class="cta-card cta-card-pine" style="transform: rotate(-1.0deg);">
            <div class="cta-top-row">
              <span class="cta-step-tag" style="color:#C8E64C; opacity:1;">04 &middot; FOLLOW</span>
              <div class="cta-icon-badge" style="background:rgba(200,230,76,0.16); border:2px solid #C8E64C;">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#C8E64C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>
                  <circle cx="9" cy="7" r="4"/>
                  <line x1="19" x2="19" y1="8" y2="14"/>
                  <line x1="22" x2="16" y1="11" y2="11"/>
                </svg>
              </div>
            </div>
            <div>
              <div class="cta-title-serif">Follow <span style="color:#C8E64C;">@chalshubham</span></div>
              <p class="cta-desc" style="color:rgba(247,248,245,0.86);">{teaser_esc}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="v2s8-signoff">
        <div class="signoff-left">
          <span class="{hand_cls}" style="font-size:{'41px' if bold_readability else '34px'}; color:#122B24;">{'new fable daily at 6 PM' if bold_readability else 'daily fables at 6 PM IST'}</span>
          <svg width="64" height="24" viewBox="0 0 64 24" fill="none">
            <path d="M3 13 C22 11, 40 12, 57 12" stroke="#122B24" stroke-width="3.4" stroke-linecap="round"/>
            <path d="M47 5 L59 12 L47 19" stroke="#122B24" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <span class="handle-pill" style="{'font-size:26px; padding:12px 26px;' if bold_readability else ''}">@chalshubham</span>
      </div>

      <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
        <span style="color:#122B24;"><strong>@chalshubham</strong></span>
        <span>{counter}</span>
      </div>
    </div>
    """
    return base_shell(styles, body)


def svg_stall_to_scanner_morph() -> str:
    """Layered editorial SVG for Day 1 Slide 6: wooden banana stall morphing into a glowing #C8E64C checkout scanner."""
    return """
    <svg viewBox="0 0 920 470" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0.4">
          <stop offset="0%" stop-color="#C8E64C" stop-opacity="0.95"/>
          <stop offset="55%" stop-color="#C8E64C" stop-opacity="0.32"/>
          <stop offset="100%" stop-color="#C8E64C" stop-opacity="0"/>
        </linearGradient>
        <linearGradient id="wood" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#B98752"/>
          <stop offset="100%" stop-color="#7B532C"/>
        </linearGradient>
        <linearGradient id="pineMetal" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#1E4137"/>
          <stop offset="100%" stop-color="#0D1F1A"/>
        </linearGradient>
        <filter id="glowSoft" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="10" result="b"/>
          <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
        </filter>
        <filter id="shadowCard" x="-15%" y="-15%" width="130%" height="130%">
          <feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#122B24" flood-opacity="0.16"/>
        </filter>
      </defs>
      <ellipse cx="460" cy="422" rx="390" ry="20" fill="#122B24" opacity="0.10"/>
      <g filter="url(#shadowCard)">
        <rect x="74" y="138" width="16" height="270" rx="4" fill="#6E4A27"/>
        <rect x="294" y="138" width="16" height="270" rx="4" fill="#6E4A27"/>
        <path d="M52 146 L74 86 L310 86 L332 146 Z" fill="#122B24"/>
        <path d="M98 86 L90 146 L132 146 L136 86 Z" fill="#C8E64C" opacity="0.9"/>
        <path d="M174 86 L172 146 L214 146 L214 86 Z" fill="#C8E64C" opacity="0.9"/>
        <path d="M250 86 L254 146 L296 146 L288 86 Z" fill="#C8E64C" opacity="0.9"/>
        <rect x="64" y="258" width="256" height="150" rx="8" fill="url(#wood)" stroke="#4E3319" stroke-width="3"/>
        <line x1="66" y1="298" x2="318" y2="298" stroke="#5B3B1E" stroke-width="2.5"/>
        <line x1="66" y1="338" x2="318" y2="338" stroke="#5B3B1E" stroke-width="2.5"/>
        <line x1="66" y1="378" x2="318" y2="378" stroke="#5B3B1E" stroke-width="2.5"/>
        <rect x="52" y="242" width="280" height="22" rx="6" fill="#C8965E" stroke="#4E3319" stroke-width="3"/>
        <g transform="translate(94, 184)">
          <path d="M14 50 C10 18, 36 2, 68 12 C48 20, 42 42, 46 56 Z" fill="#F2D04B" stroke="#5B3B1E" stroke-width="2.5"/>
          <path d="M36 52 C36 16, 68 4, 96 18 C74 24, 68 44, 68 56 Z" fill="#F6DC63" stroke="#5B3B1E" stroke-width="2.5"/>
          <path d="M58 54 C62 22, 92 14, 114 30 C92 34, 84 48, 82 56 Z" fill="#E9C338" stroke="#5B3B1E" stroke-width="2.5"/>
        </g>
        <rect x="234" y="182" width="52" height="60" rx="10" fill="rgba(255,255,255,0.68)" stroke="#122B24" stroke-width="2.5"/>
        <rect x="242" y="172" width="36" height="11" rx="4" fill="#122B24"/>
        <ellipse cx="260" cy="226" rx="18" ry="8" fill="#C8E64C"/>
        <ellipse cx="260" cy="216" rx="17" ry="7" fill="#D5F162" stroke="#122B24" stroke-width="1.2"/>
        <ellipse cx="260" cy="206" rx="16" ry="6.5" fill="#C8E64C" stroke="#122B24" stroke-width="1.2"/>
      </g>
      <g>
        <path d="M352 246 C400 246, 425 225, 488 225" fill="none" stroke="#122B24" stroke-width="3" stroke-dasharray="8 8"/>
        <polygon points="484,217 500,225 484,233" fill="#122B24"/>
        <rect x="364" y="176" width="16" height="16" rx="3" fill="#B98752" opacity="0.8"/>
        <rect x="394" y="154" width="14" height="14" rx="3" fill="#C8E64C" filter="url(#glowSoft)"/>
        <rect x="424" y="188" width="18" height="18" rx="4" fill="#122B24" opacity="0.85"/>
        <rect x="378" y="294" width="14" height="14" rx="3" fill="#122B24" opacity="0.5"/>
        <rect x="418" y="274" width="20" height="12" rx="3" fill="#C8E64C"/>
        <rect x="454" y="160" width="10" height="32" rx="2" fill="#122B24" opacity="0.65"/>
        <rect x="470" y="160" width="5" height="32" rx="1" fill="#122B24" opacity="0.45"/>
        <rect x="448" y="292" width="16" height="16" rx="8" fill="#C8E64C" opacity="0.85"/>
      </g>
      <g filter="url(#shadowCard)">
        <rect x="520" y="274" width="336" height="134" rx="16" fill="url(#pineMetal)"/>
        <rect x="538" y="294" width="180" height="14" rx="7" fill="#2A5448"/>
        <rect x="538" y="320" width="120" height="10" rx="5" fill="#214238"/>
        <rect x="562" y="264" width="136" height="16" rx="4" fill="#0B1915" stroke="#C8E64C" stroke-width="2"/>
        <polygon points="576,264 684,264 726,144 534,144" fill="url(#beam)"/>
        <line x1="566" y1="224" x2="694" y2="224" stroke="#C8E64C" stroke-width="4" filter="url(#glowSoft)"/>
        <g transform="translate(592, 134) rotate(-6)">
          <rect x="0" y="0" width="96" height="96" rx="12" fill="#F7F8F5" stroke="#122B24" stroke-width="3"/>
          <rect x="14" y="16" width="68" height="22" rx="4" fill="#122B24"/>
          <rect x="20" y="23" width="38" height="8" rx="2" fill="#C8E64C"/>
          <g fill="#122B24">
            <rect x="16" y="48" width="5" height="32"/>
            <rect x="25" y="48" width="2" height="32"/>
            <rect x="31" y="48" width="6" height="32"/>
            <rect x="41" y="48" width="3" height="32"/>
            <rect x="48" y="48" width="7" height="32"/>
            <rect x="59" y="48" width="2" height="32"/>
            <rect x="65" y="48" width="5" height="32"/>
            <rect x="74" y="48" width="4" height="32"/>
          </g>
        </g>
        <g transform="translate(722, 114)">
          <path d="M26 160 L58 160 L72 72 L42 66 Z" fill="#122B24"/>
          <rect x="16" y="34" width="92" height="44" rx="14" transform="rotate(-14 62 56)" fill="url(#pineMetal)" stroke="#C8E64C" stroke-width="2.5"/>
          <rect x="14" y="48" width="12" height="26" rx="4" transform="rotate(-14 20 61)" fill="#C8E64C" filter="url(#glowSoft)"/>
        </g>
        <rect x="744" y="314" width="88" height="58" rx="10" fill="#0A1713" stroke="#C8E64C" stroke-width="2"/>
        <circle cx="766" cy="343" r="10" fill="#C8E64C"/>
        <rect x="784" y="335" width="36" height="6" rx="3" fill="#F7F8F5"/>
        <rect x="784" y="347" width="24" height="5" rx="2.5" fill="#8F9C94"/>
      </g>
    </svg>
    """


def build_day1_w53_slides(art_dir: Path) -> list[str]:
    """Day 1 (2026-w53-01-negative-working-capital): Complete 8-slide Version 2 Editorial Fable."""
    uris = {f"s{i}": b64_uri(art_dir / f"s{i}.jpg") for i in (1, 2, 3, 4, 5, 7)}

    # Slide 1 — @growwithcolby Viral Cover + Cutout Card
    s1 = base_shell(
        """
        .v2s1 { padding: 104px 88px 0 88px; }
        .v2s1-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 98px; font-weight: 800; line-height: 0.96; letter-spacing: -0.03em;
          color: #122B24; max-width: 820px;
        }
        .v2s1-sub {
          margin-top: 26px;
          font-family: 'Inter', sans-serif;
          font-size: 31px; font-weight: 500; line-height: 1.38; color: #2D453E;
          max-width: 520px;
        }
        .v2s1-swipe {
          margin-top: 26px;
          font-family: 'Inter Display', sans-serif;
          font-size: 26px; font-weight: 700; color: #122B24;
          display: inline-flex; align-items: center; gap: 10px;
        }
        .v2s1-cutout {
          position: absolute;
          right: 76px; bottom: 132px;
          width: 486px; height: 556px;
          border-radius: 26px;
          overflow: hidden;
          border: 4px solid #122B24;
          box-shadow: 16px 16px 0px #C8E64C;
          background: #122B24;
          transform: rotate(1.5deg);
        }
        .v2s1-cutout img {
          width: 100%; height: 100%; object-fit: cover; object-position: center 88%;
          transform: scale(1.22);
        }
        .v2s1-note {
          position: absolute;
          left: 88px; bottom: 265px;
          width: 390px;
        }
        .v2s1-hand-txt {
          font-size: 44px; color: #122B24; transform: rotate(-4deg);
          display: inline-block;
        }
        """,
        f"""
        <div class="slide graph-paper v2s1">
          <h1 class="v2s1-h">One monkey owns <span class="marker">zero</span> trees.</h1>
          <p class="v2s1-sub">Zero land. Zero savings.<br>Yet he just built the biggest banana empire in the jungle.</p>
          <div class="v2s1-swipe">Swipe &rarr;</div>

          <div class="v2s1-note">
            <span class="hand v2s1-hand-txt">using <span style="background:#C8E64C; padding:0 10px; border-radius:8px;">your coins</span></span>
            <svg width="210" height="105" viewBox="0 0 210 105" fill="none" style="display:block; margin: 10px 0 0 80px;">
              <path d="M12 18 C65 78, 138 78, 192 38" stroke="#122B24" stroke-width="4.5" stroke-linecap="round"/>
              <path d="M168 32 L195 36 L184 62" stroke="#122B24" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="v2s1-cutout">
            <img src="{uris['s1']}" alt="" />
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>01 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 2 — Framed New Yorker Cartoon Panel
    s2 = base_shell(
        """
        .v2s2 { padding: 104px 96px 110px 96px; display: flex; flex-direction: column; justify-content: space-between; }
        .v2s2-hl {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 48px; font-weight: 800; line-height: 1.24; letter-spacing: -0.028em;
          display: inline;
        }
        .v2s2-prose {
          margin-top: 34px;
          font-family: 'EB Garamond', 'IBM Plex Serif', Georgia, serif;
          font-size: 37px; line-height: 1.38; color: #1A2F28;
          display: flex; flex-direction: column; gap: 22px;
        }
        .v2s2-prose strong { color: #122B24; font-weight: 700; }
        .ny-frame {
          margin-top: 26px;
          background: #FFFFFF;
          border: 2.5px solid #122B24;
          padding: 20px 24px 24px 24px;
          box-shadow: 0 12px 28px rgba(18,43,36,0.08);
          display: flex; flex-direction: column; align-items: center;
        }
        .ny-frame img {
          width: 100%; height: 470px; object-fit: contain;
        }
        .ny-cap {
          margin-top: 12px;
          font-family: 'EB Garamond', Georgia, serif;
          font-style: italic; font-size: 27px; color: #122B24; text-align: center;
        }
        """,
        f"""
        <div class="slide graph-paper v2s2">
          <div>
            <div><span class="v2s2-hl marker">1. Shake hands. Pay &ldquo;next season.&rdquo;</span></div>
            <div class="v2s2-prose">
              <p>Every morning, he shakes the farmer monkey&rsquo;s hand and takes his freshest bananas on a promise.</p>
              <p>The farmer beams. <strong>Guaranteed buyer. Easy deal.</strong></p>
            </div>
          </div>

          <div class="ny-frame">
            <img src="{uris['s2']}" alt="" />
            <div class="ny-cap">&ldquo;Give me your freshest bananas. I&rsquo;ll pay you next season.&rdquo;</div>
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>02 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 3 — Full-Bleed Twilight Zine + Hand-Circled Keyword
    s3 = base_shell(
        """
        .v2s3 { background: #122B24; color: #F7F8F5; }
        .v2s3-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .v2s3-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(12,30,26,0.95) 0%, rgba(12,30,26,0.82) 38%, rgba(12,30,26,0.05) 58%, rgba(12,30,26,0.52) 100%);
        }
        .v2s3-copy {
          position: relative; z-index: 6;
          padding: 104px 92px 0 92px;
        }
        .v2s3-kicker {
          font-family: 'DkgHandwriting', cursive; font-size: 36px; color: #C8E64C;
          transform: rotate(-2deg); display: inline-block; margin-bottom: 14px;
        }
        .v2s3-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 72px; font-weight: 800; line-height: 1.02; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .circle-word {
          position: relative; display: inline-block; padding: 0 12px;
        }
        .circle-word svg {
          position: absolute; left: -12px; top: -10px; width: calc(100% + 24px); height: calc(100% + 22px);
          pointer-events: none;
        }
        .v2s3-p {
          margin-top: 26px;
          font-family: 'Inter', sans-serif;
          font-size: 31px; line-height: 1.42; color: rgba(247,248,245,0.88);
          max-width: 780px;
        }
        .v2s3-margin-note {
          position: absolute; right: 92px; top: 472px; z-index: 8;
          text-align: right; color: #C8E64C;
        }
        """,
        f"""
        <div class="slide v2s3">
          <img class="v2s3-art" src="{uris['s3']}" alt="" />
          <div class="v2s3-grad"></div>
          <div class="v2s3-copy">
            <div class="v2s3-kicker">before sunset...</div>
            <h2 class="v2s3-h">
              The whole jungle tosses
              <span class="circle-word">shiny coins
                <svg viewBox="0 0 320 96" fill="none" preserveAspectRatio="none">
                  <path d="M18 54 C14 18, 120 6, 224 12 C304 16, 314 54, 294 74 C264 92, 64 92, 24 68 C8 58, 12 34, 48 22" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                </svg>
              </span>
              into his jar.
            </h2>
            <p class="v2s3-p">The cart is stripped bare before the sky even turns dark.</p>
          </div>
          <div class="v2s3-margin-note">
            <div class="hand" style="font-size:34px; transform:rotate(4deg);">cash hits Day 0</div>
            <svg width="86" height="72" viewBox="0 0 86 72" fill="none" style="margin-left:auto; display:block;">
              <path d="M68 8 C66 36, 48 54, 24 62" stroke="#C8E64C" stroke-width="4" stroke-linecap="round"/>
              <path d="M40 66 L20 63 L31 46" stroke="#C8E64C" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="footer-mini" style="color:rgba(247,248,245,0.62);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>03 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 4 — Torn-Paper Vertical Split
    s4 = base_shell(
        """
        .v2s4 { position: relative; background: #122B24; }
        .split-bg {
          position: absolute; inset: 0; display: grid; grid-template-columns: 1fr 1fr;
        }
        .split-l { background: #8F9C94; }
        .split-r { background: #122B24; }
        .v2s4-art {
          position: absolute; left: 0; top: 248px; width: 1080px; height: 720px;
          object-fit: cover; z-index: 2;
        }
        .torn-seam {
          position: absolute; left: 50%; top: 0; bottom: 0; width: 44px;
          transform: translateX(-50%); z-index: 6; pointer-events: none;
        }
        .v2s4-top {
          position: relative; z-index: 8;
          padding: 94px 88px 0 88px;
          display: grid; grid-template-columns: 1fr 1fr; gap: 48px;
        }
        .v2s4-tag-l {
          font-family: 'DM Mono', monospace; font-size: 16px; letter-spacing: 0.14em; color: #122B24; opacity: 0.72; margin-bottom: 8px;
        }
        .v2s4-say-l {
          font-family: 'EB Garamond', Georgia, serif; font-size: 46px; font-weight: 800; line-height: 1.05; color: #122B24;
        }
        .v2s4-tag-r {
          font-family: 'DM Mono', monospace; font-size: 16px; letter-spacing: 0.14em; color: #C8E64C; margin-bottom: 8px; text-align: right;
        }
        .v2s4-say-r {
          font-family: 'EB Garamond', Georgia, serif; font-size: 46px; font-weight: 800; line-height: 1.05; color: #F7F8F5; text-align: right;
        }
        .v2s4-bottom-banner {
          position: absolute; left: 84px; right: 84px; bottom: 112px; z-index: 10;
          text-align: center;
        }
        .v2s4-big {
          font-family: 'Inter Display', sans-serif;
          font-size: 70px; font-weight: 900; letter-spacing: -0.04em; line-height: 0.96;
          color: #F7F8F5; text-shadow: 0 10px 30px rgba(0,0,0,0.55);
        }
        .v2s4-pill {
          display: inline-block; margin-top: 18px;
          background: #C8E64C; color: #122B24;
          padding: 12px 26px; border-radius: 12px;
          font-family: 'Inter Display', sans-serif; font-size: 27px; font-weight: 800;
          box-shadow: 0 10px 24px rgba(0,0,0,0.3);
        }
        """,
        f"""
        <div class="slide v2s4">
          <div class="split-bg"><div class="split-l"></div><div class="split-r"></div></div>
          <img class="v2s4-art" src="{uris['s4']}" alt="" />
          <svg class="torn-seam" viewBox="0 0 44 1350" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M18 0 L26 42 L15 88 L28 134 L17 185 L27 238 L14 295 L29 348 L16 402 L26 458 L15 516 L28 570 L17 624 L27 680 L14 736 L29 794 L16 850 L26 908 L15 964 L28 1020 L17 1078 L27 1136 L15 1192 L28 1248 L17 1300 L24 1350 L32 1350 L25 1300 L35 1248 L22 1192 L34 1136 L24 1078 L36 1020 L23 964 L34 908 L24 850 L36 794 L22 736 L34 680 L25 624 L35 570 L23 516 L34 458 L24 402 L36 348 L22 295 L34 238 L24 185 L35 134 L23 88 L34 42 L25 0 Z" fill="#F7F8F5"/>
          </svg>

          <div class="v2s4-top">
            <div>
              <div class="v2s4-tag-l">FARMER&rsquo;S HAND</div>
              <div class="v2s4-say-l">Holding a<br><em>promise.</em></div>
            </div>
            <div>
              <div class="v2s4-tag-r">STALL MONKEY&rsquo;S HAND</div>
              <div class="v2s4-say-r">Holding a<br><span style="color:#C8E64C;">coin mountain.</span></div>
            </div>
          </div>

          <div class="v2s4-bottom-banner">
            <div class="v2s4-big">freeze frame.</div>
            <div class="v2s4-pill">He still hasn&rsquo;t spent a single coin of his own.</div>
          </div>

          <div class="footer-mini">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span style="color:#F7F8F5;">04 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 5 — Annotated Overhead Canopy Map
    s5 = base_shell(
        """
        .v2s5 { background: #122B24; color: #F7F8F5; }
        .v2s5-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .v2s5-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.96) 0%, rgba(18,43,36,0.85) 26%, rgba(18,43,36,0.0) 43%, rgba(18,43,36,0.35) 100%);
        }
        .v2s5-copy {
          position: relative; z-index: 6;
          padding: 102px 92px 0 92px;
        }
        .v2s5-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 62px; font-weight: 800; line-height: 1.05; color: #F7F8F5;
        }
        .v2s5-sub {
          margin-top: 22px;
          font-family: 'Inter', sans-serif; font-size: 31px; line-height: 1.38;
          color: rgba(247,248,245,0.88); max-width: 820px;
        }
        .map-callout {
          position: absolute; z-index: 8;
          background: rgba(18, 43, 36, 0.92);
          border: 2px solid #C8E64C;
          color: #C8E64C;
          padding: 7px 16px; border-radius: 10px;
          font-family: 'DkgHandwriting', cursive;
          font-size: 29px;
        }
        """,
        f"""
        <div class="slide v2s5">
          <img class="v2s5-art" src="{uris['s5']}" alt="" />
          <div class="v2s5-grad"></div>
          <div class="v2s5-copy">
            <h2 class="v2s5-h">Wait to pay the farmer back?<br><span class="marker" style="font-family:'Inter Display',sans-serif; font-size:56px;">Never.</span></h2>
            <p class="v2s5-sub">He uses today&rsquo;s cash to build three new stalls tomorrow, turning the whole jungle into his <strong>interest-free bank.</strong></p>
          </div>

          <div class="map-callout" style="left:82px; top:692px; transform:rotate(-3deg);">today&rsquo;s cash &darr;</div>
          <div class="map-callout" style="left:386px; top:452px; transform:rotate(2deg);">3 new stalls &darr;</div>
          <div class="map-callout" style="left:82px; bottom:134px; background:#C8E64C; color:#122B24; transform:rotate(-2deg);">6 stalls &middot; 0% bank loan &rarr;</div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.62);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>05 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 6: Cutout Stickers Collage + Stall-to-Scanner Morph
    s6 = base_shell(
        """
        .v2s6 { padding: 100px 88px 110px 88px; display: flex; flex-direction: column; justify-content: space-between; }
        .v2s6-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 64px; font-weight: 800; line-height: 1.03; letter-spacing: -0.025em;
          color: #122B24;
        }
        .collage-stage {
          position: relative;
          height: 550px;
          margin: 12px -12px;
        }
        .sticker-receipt {
          position: absolute; left: 26px; top: 4px;
          width: 348px; background: #FFFFFF;
          border: 2.5px solid #122B24; border-radius: 14px;
          padding: 16px 20px;
          box-shadow: 10px 12px 0px rgba(18,43,36,0.14);
          transform: rotate(-2.8deg);
          z-index: 6;
        }
        .sticker-invoice {
          position: absolute; right: 20px; bottom: 8px;
          width: 344px; background: #122B24; color: #F7F8F5;
          border: 2.5px solid #122B24; border-radius: 14px;
          padding: 16px 20px;
          box-shadow: 12px 12px 0px #C8E64C;
          transform: rotate(2.2deg);
          z-index: 7;
        }
        .sticker-morph {
          position: absolute; left: 32px; right: 32px; top: 82px; height: 420px;
          z-index: 3;
        }
        .v2s6-bottom {
          font-family: 'Inter Display', sans-serif;
          font-size: 36px; font-weight: 800; line-height: 1.24; letter-spacing: -0.024em;
          color: #122B24;
        }
        """,
        f"""
        <div class="slide graph-paper v2s6">
          <div>
            <div class="hand" style="font-size:34px; color:#122B24; margin-bottom:6px;">now zoom out to the real world &darr;</div>
            <h2 class="v2s6-h">Walk into <span class="marker">DMart</span>, Amazon, or a 10-min app.</h2>
          </div>

          <div class="collage-stage">
            <div class="sticker-receipt">
              <div style="font-family:'DM Mono',monospace; font-size:15px; letter-spacing:0.1em; color:#5A6C64;">CHECKOUT &middot; TONIGHT</div>
              <div style="font-family:'Inter Display',sans-serif; font-size:25px; font-weight:900; color:#122B24; margin-top:6px; white-space:nowrap;">Your UPI hits Day 0 &#10003;</div>
            </div>

            <div class="sticker-morph">
              {svg_stall_to_scanner_morph()}
            </div>

            <div class="sticker-invoice">
              <div style="font-family:'DM Mono',monospace; font-size:15px; letter-spacing:0.1em; color:#C8E64C;">SNACK BRAND INVOICE</div>
              <div style="font-family:'Inter Display',sans-serif; font-size:25px; font-weight:800; color:#F7F8F5; margin-top:6px; white-space:nowrap;">Waits weeks for ₹1</div>
            </div>
          </div>

          <p class="v2s6-bottom">They don&rsquo;t borrow from banks to expand.<br>They expand on <span class="marker">your checkout line.</span></p>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>06 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 7: Deep Pine Technical Reveal (Cleanly hands off to dedicated Slide 8 CTA!)
    s7 = base_shell(
        """
        .v2s7 { background: #122B24; color: #F7F8F5; }
        .v2s7-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .v2s7-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.91) 41%, rgba(18,43,36,0.04) 62%, rgba(18,43,36,0.48) 100%);
        }
        .v2s7-copy {
          position: relative; z-index: 6;
          padding: 106px 92px 0 92px;
        }
        .v2s7-hand-top {
          font-size: 38px; color: #C8E64C; transform: rotate(-2deg); display: inline-block; margin-bottom: 12px;
        }
        .v2s7-term-wrap {
          position: relative; display: inline-block; margin-bottom: 30px;
        }
        .v2s7-term {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 86px; font-weight: 800; line-height: 0.98; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .v2s7-body {
          font-family: 'Inter', sans-serif;
          font-size: 34px; line-height: 1.44; color: rgba(247,248,245,0.92);
          max-width: 840px;
        }
        .v2s7-body strong { color: #C8E64C; font-weight: 700; }
        """,
        f"""
        <div class="slide v2s7">
          <img class="v2s7-art" src="{uris['s7']}" alt="" />
          <div class="v2s7-grad"></div>
          <div class="v2s7-copy">
            <div class="hand v2s7-hand-top">it has a name in finance:</div>
            <div class="v2s7-term-wrap">
              <h2 class="v2s7-term">Negative<br><span style="color:#C8E64C; padding: 0 8px;">Working Capital.</span></h2>
              <svg viewBox="0 0 700 120" fill="none" style="position:absolute; left:-32px; bottom:-20px; width:695px; height:118px; pointer-events:none;">
                <path d="M24 68 C18 20, 240 6, 495 14 C658 20, 686 58, 654 88 C596 112, 160 112, 38 86 C10 78, 16 42, 78 26" stroke="#C8E64C" stroke-width="4.5" stroke-linecap="round" opacity="0.9"/>
              </svg>
            </div>
            <p class="v2s7-body">Amateurs think retail is about selling things.<br>Giants know it&rsquo;s about <strong>holding everyone else&rsquo;s money, without paying interest.</strong></p>
          </div>
          <div class="footer-mini" style="color:rgba(247,248,245,0.62);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>07 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 8 — Dedicated Like / Save / Share / Follow CTA
    s8 = build_slide8_cta(
        cta_kicker="next time you walk into DMart or Amazon...",
        cta_share_copy="Send to a friend who thinks retail is just selling.",
        total_slides=8,
    )

    return [s1, s2, s3, s4, s5, s6, s7, s8]


def build_day2_w53_slides(art_dir: Path) -> list[str]:
    """Day 2 (2026-w53-02-anchoring-mrp-discounts): Complete 8-slide Version 2 Editorial Fable."""
    uris = {f"s{i}": b64_uri(art_dir / f"s{i}.jpg") for i in (1, 2, 3, 4, 5, 7)}

    # Slide 1 — Graph Paper Cover + Wide Horizontal Cutout Card (Smug Coconut Monkey + Smirking Shopkeeper)
    s1 = base_shell(
        """
        .d2s1 { padding: 94px 88px 0 88px; }
        .d2s1-lead {
          font-family: 'Inter', sans-serif;
          font-size: 29px; font-weight: 600; color: #3A544C;
          margin-bottom: 12px;
        }
        .d2s1-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 90px; font-weight: 800; line-height: 0.96; letter-spacing: -0.03em;
          color: #122B24; max-width: 880px;
        }
        .d2s1-sub {
          margin-top: 22px;
          font-family: 'Inter', sans-serif;
          font-size: 30px; font-weight: 500; line-height: 1.38; color: #2D453E;
          max-width: 840px;
        }
        .d2s1-sub strong { color: #122B24; font-weight: 800; }
        .d2s1-meta-row {
          margin-top: 20px;
          display: flex; align-items: center; justify-content: space-between;
        }
        .d2s1-swipe {
          font-family: 'Inter Display', sans-serif;
          font-size: 25px; font-weight: 800; color: #122B24;
        }
        .d2s1-note {
          position: absolute;
          left: 88px; top: 530px;
          z-index: 12;
          display: flex; align-items: flex-end; gap: 6px;
        }
        .d2s1-cutout {
          position: absolute;
          left: 88px; right: 88px; bottom: 118px;
          height: 594px;
          border-radius: 24px;
          overflow: hidden;
          border: 4px solid #122B24;
          box-shadow: 16px 16px 0px #C8E64C;
          background: #F7F8F5;
          transform: rotate(-1.0deg);
          z-index: 5;
        }
        .d2s1-cutout img {
          width: 100%; height: 100%;
          object-fit: cover; object-position: center 62%;
        }
        """,
        f"""
        <div class="slide graph-paper d2s1">
          <p class="d2s1-lead">Monkey walks into the market needing nothing.</p>
          <h1 class="d2s1-h">Walks out grinning:<br><span class="marker">&ldquo;Half price.&rdquo;</span></h1>
          <p class="d2s1-sub">Like he just robbed the shopkeeper.<br><strong>He has no idea who actually got robbed.</strong></p>

          <div class="d2s1-meta-row">
            <span class="d2s1-swipe">Swipe &rarr;</span>
          </div>

          <div class="d2s1-note">
            <span class="hand" style="font-size:35px; color:#122B24; transform:rotate(-3deg); background:#C8E64C; padding:2px 12px; border-radius:8px;">quietly smirking</span>
            <svg width="56" height="62" viewBox="0 0 56 62" fill="none" style="margin-left:-12px; margin-bottom:-34px;">
              <path d="M16 6 C14 24, 16 40, 22 54" stroke="#122B24" stroke-width="4" stroke-linecap="round"/>
              <path d="M9 44 L22 56 L33 42" stroke="#122B24" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="d2s1-cutout">
            <img src="{uris['s1']}" alt="" />
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>01 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 2 — Framed New Yorker Cartoon Panel (The Cold Shoulder: 5 coins)
    s2 = base_shell(
        """
        .d2s2 { padding: 100px 92px 112px 92px; display: flex; flex-direction: column; justify-content: space-between; }
        .d2s2-hl {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 46px; font-weight: 800; line-height: 1.24; letter-spacing: -0.028em;
          display: inline;
        }
        .d2s2-prose {
          margin-top: 30px;
          font-family: 'EB Garamond', 'IBM Plex Serif', Georgia, serif;
          font-size: 37px; line-height: 1.38; color: #1A2F28;
          display: flex; flex-direction: column; gap: 18px;
        }
        .d2s2-prose strong { color: #122B24; font-weight: 700; }
        .d2-ny-frame {
          position: relative;
          margin-top: 20px;
          background: #FFFFFF;
          border: 2.5px solid #122B24;
          padding: 18px 20px 22px 20px;
          box-shadow: 0 12px 28px rgba(18,43,36,0.09);
        }
        .d2-ny-img-wrap {
          position: relative;
          width: 100%;
          aspect-ratio: 3 / 2;
          overflow: hidden;
          background: #FBFBF9;
        }
        .d2-ny-img-wrap img {
          width: 100%; height: 100%; object-fit: cover;
        }
        .tag-num-five {
          position: absolute;
          left: 33.8%; top: 65.8%;
          font-family: 'Inter Display', sans-serif;
          font-size: 24px; font-weight: 800;
          color: #F7F8F5;
          transform: rotate(-14deg);
          pointer-events: none;
          text-shadow: 0 1px 2px rgba(0,0,0,0.45);
        }
        .d2-ny-cap {
          margin-top: 14px;
          font-family: 'EB Garamond', Georgia, serif;
          font-style: italic; font-size: 28px; color: #122B24; text-align: center;
        }
        """,
        f"""
        <div class="slide graph-paper d2s2">
          <div>
            <div><span class="d2s2-hl marker">An hour earlier: 5 coins.</span></div>
            <div class="d2s2-prose">
              <p>The shopkeeper hung a plain tag on that exact same coconut.</p>
              <p>Every monkey walked right past. <strong>&ldquo;Too expensive,&rdquo;</strong> they muttered.</p>
            </div>
          </div>

          <div class="d2-ny-frame">
            <div class="d2-ny-img-wrap">
              <img src="{uris['s2']}" alt="" />
              <span class="tag-num-five">5</span>
            </div>
            <div class="d2-ny-cap">&ldquo;Five coins for a coconut? Keep walking.&rdquo;</div>
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>02 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 3 — Full-Bleed Deep Pine Macro Zine (The Sleight of Hand: 10 slashed to 5)
    s3 = base_shell(
        """
        .d2s3 { background: #122B24; color: #F7F8F5; }
        .d2s3-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 62%;
        }
        .d2s3-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.97) 0%, rgba(18,43,36,0.88) 34%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.34) 100%);
        }
        .d2s3-copy {
          position: relative; z-index: 6;
          padding: 96px 92px 0 92px;
        }
        .d2s3-kicker {
          font-family: 'DkgHandwriting', cursive; font-size: 36px; color: #C8E64C;
          transform: rotate(-2deg); display: inline-block; margin-bottom: 12px;
        }
        .d2s3-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 72px; font-weight: 800; line-height: 1.01; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .circle-word {
          position: relative; display: inline-block; padding: 0 12px;
        }
        .circle-word svg {
          position: absolute; left: -12px; top: -8px; width: calc(100% + 24px); height: calc(100% + 20px);
          pointer-events: none;
        }
        .d2s3-p {
          margin-top: 24px;
          font-family: 'Inter', sans-serif;
          font-size: 30px; line-height: 1.42; color: rgba(247,248,245,0.90);
          max-width: 840px;
        }
        .d2s3-p strong { color: #C8E64C; font-weight: 700; }
        .d2s3-note {
          position: absolute; left: 88px; top: 536px; z-index: 8;
          color: #C8E64C;
        }
        """,
        f"""
        <div class="slide d2s3">
          <img class="d2s3-art" src="{uris['s3']}" alt="" />
          <div class="d2s3-grad"></div>
          <div class="d2s3-copy">
            <div class="d2s3-kicker">the sleight of hand...</div>
            <h2 class="d2s3-h">
              He didn&rsquo;t
              <span class="circle-word">lower
                <svg viewBox="0 0 220 96" fill="none" preserveAspectRatio="none">
                  <path d="M16 54 C12 16, 86 6, 154 12 C208 16, 214 54, 198 74 C176 92, 46 92, 20 68 C8 58, 10 34, 38 22" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                </svg>
              </span>
              the price.
            </h2>
            <p class="d2s3-p">He didn&rsquo;t make the coconut sweeter. He just scribbled <strong>10 coins</strong> in giant letters, slashed a dramatic line through it, and wrote <strong>5 coins</strong> underneath.</p>
          </div>
          <div class="d2s3-note">
            <div class="hand" style="font-size:34px; transform:rotate(-3deg);">exact same coconut!</div>
            <svg width="110" height="68" viewBox="0 0 110 68" fill="none" style="display:block; margin:4px 0 0 42px;">
              <path d="M8 8 C32 34, 62 46, 98 44" stroke="#C8E64C" stroke-width="4" stroke-linecap="round"/>
              <path d="M82 32 L101 44 L85 57" stroke="#C8E64C" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="footer-mini" style="color:rgba(247,248,245,0.62);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>03 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 4 — Full-Bleed Deep Pine Hypnotized Stampede + Jagged Torn-Paper Contrast Card
    s4 = base_shell(
        """
        .d2s4 { background: #122B24; color: #F7F8F5; }
        .d2s4-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 72%;
        }
        .d2s4-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.97) 0%, rgba(18,43,36,0.88) 33%, rgba(18,43,36,0.0) 48%, rgba(18,43,36,0.38) 100%);
        }
        .d2s4-copy {
          position: relative; z-index: 6;
          padding: 92px 92px 0 92px;
        }
        .d2s4-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 64px; font-weight: 800; line-height: 1.02; letter-spacing: -0.025em;
          color: #F7F8F5; max-width: 780px;
        }
        .d2s4-sub {
          margin-top: 14px;
          font-family: 'Inter', sans-serif;
          font-size: 29px; font-weight: 700; color: #C8E64C;
        }
        .torn-card {
          position: relative;
          margin-top: 26px;
          width: 750px;
          display: grid; grid-template-columns: 1fr 1fr;
          border-radius: 16px;
          overflow: hidden;
          border: 3px solid #F7F8F5;
          box-shadow: 0 14px 32px rgba(0,0,0,0.34);
        }
        .torn-side-l {
          background: #8F9C94; color: #122B24;
          padding: 20px 30px 22px 24px;
        }
        .torn-side-r {
          background: #C8E64C; color: #122B24;
          padding: 20px 24px 22px 34px;
        }
        .torn-k {
          font-family: 'DM Mono', monospace; font-size: 14px; font-weight: 700;
          letter-spacing: 0.12em; opacity: 0.78; margin-bottom: 6px;
        }
        .torn-v {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 38px; font-weight: 800; line-height: 1.06;
        }
        .torn-mid {
          position: absolute; left: 50%; top: 0; bottom: 0; width: 26px;
          transform: translateX(-50%); z-index: 8; pointer-events: none;
        }
        .tag-slash-overlay {
          position: absolute;
          left: 804px; top: 584px;
          width: 82px; height: 112px;
          transform: rotate(17deg);
          display: flex; flex-direction: column; align-items: center; justify-content: center;
          z-index: 7; pointer-events: none;
        }
        .d2s4-ignored {
          position: absolute;
          right: 88px; bottom: 266px;
          z-index: 8;
          color: #C8E64C;
          text-align: right;
        }
        """,
        f"""
        <div class="slide d2s4">
          <img class="d2s4-art" src="{uris['s4']}" alt="" />
          <div class="d2s4-grad"></div>

          <!-- Crisp 10 slashed to 5 overlay centered cleanly inside the glowing cream tag -->
          <div class="tag-slash-overlay">
            <div style="position:relative; font-family:'Inter Display',sans-serif; font-size:34px; font-weight:900; color:#122B24; line-height:1;">
              10
              <svg viewBox="0 0 64 40" style="position:absolute; left:-10px; top:-2px; width:64px; height:40px;">
                <path d="M4 34 L60 6" stroke="#C8E64C" stroke-width="7.5" stroke-linecap="round"/>
                <path d="M4 34 L60 6" stroke="#122B24" stroke-width="1.4" stroke-linecap="round" opacity="0.25"/>
              </svg>
            </div>
            <div style="font-family:'Inter Display',sans-serif; font-size:26px; font-weight:900; color:#122B24; margin-top:4px; line-height:1;">5</div>
          </div>

          <div class="d2s4-copy">
            <h2 class="d2s4-h">The exact same monkey stops dead in his tracks.</h2>
            <p class="d2s4-sub">His heart speeds up.</p>

            <div class="torn-card">
              <div class="torn-side-l">
                <div class="torn-k">HE DOESN&rsquo;T SEE</div>
                <div class="torn-v">A 5-coin coconut.</div>
              </div>
              <div class="torn-side-r">
                <div class="torn-k">HE ONLY SEES</div>
                <div class="torn-v">5 coins &ldquo;saved.&rdquo;</div>
              </div>
              <svg class="torn-mid" viewBox="0 0 26 160" preserveAspectRatio="none">
                <path d="M9 0 L17 16 L7 34 L19 52 L8 72 L18 92 L7 112 L19 130 L9 148 L14 160 L20 160 L15 148 L24 130 L13 112 L23 92 L14 72 L24 52 L13 34 L22 16 L15 0 Z" fill="#F7F8F5"/>
              </svg>
            </div>
          </div>

          <div class="d2s4-ignored">
            <div class="hand" style="font-size:31px; transform:rotate(-3deg);">coconut? ignored</div>
            <svg width="46" height="52" viewBox="0 0 46 52" fill="none" style="margin-left:auto; display:block;">
              <path d="M24 4 C26 20, 22 34, 18 44" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M10 34 L17 47 L29 37" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.62);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>04 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 5 — Warm Editorial Zine Poster (The Hijack: Fishing Hook Shadow)
    s5 = base_shell(
        """
        .d2s5 { background: #F7F8F5; color: #122B24; }
        .d2s5-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 62%;
        }
        .d2s5-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(247,248,245,0.97) 0%, rgba(247,248,245,0.88) 28%, rgba(247,248,245,0.0) 40%, rgba(247,248,245,0.0) 100%);
        }
        .d2s5-copy {
          position: relative; z-index: 6;
          padding: 92px 88px 0 88px;
        }
        .d2s5-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 68px; font-weight: 800; line-height: 1.01; letter-spacing: -0.025em;
          color: #122B24;
        }
        .d2s5-p {
          margin-top: 20px;
          font-family: 'Inter', sans-serif;
          font-size: 28px; font-weight: 500; line-height: 1.40; color: #2D453E;
          max-width: 820px;
        }
        .d2s5-pill {
          display: inline-block; margin-top: 20px;
          background: #122B24; color: #C8E64C;
          padding: 12px 24px; border-radius: 12px;
          font-family: 'Inter Display', sans-serif;
          font-size: 25px; font-weight: 800;
          box-shadow: 8px 8px 0px rgba(18,43,36,0.16);
        }
        .d2s5-hook-note {
          position: absolute;
          right: 72px; top: 382px;
          z-index: 8; text-align: right; color: #122B24;
        }
        .d2s5-handle-chip {
          background: rgba(247, 248, 245, 0.88);
          padding: 4px 12px;
          border-radius: 6px;
          color: #122B24;
        }
        """,
        f"""
        <div class="slide d2s5">
          <img class="d2s5-art" src="{uris['s5']}" alt="" />
          <div class="d2s5-grad"></div>
          <div class="d2s5-copy">
            <h2 class="d2s5-h">His brain mistook<br><span class="marker">spending</span> for winning.</h2>
            <p class="d2s5-p">He snatches it before another monkey can and walks home proud, not because he needed it.</p>
            <div class="d2s5-pill">That first number wasn&rsquo;t a price. It was a trapdoor.</div>
          </div>

          <div class="d2s5-hook-note">
            <div class="hand" style="font-size:34px; transform:rotate(3deg);">the hidden hook</div>
            <svg width="64" height="58" viewBox="0 0 64 58" fill="none" style="margin-left:auto; margin-right:18px; display:block;">
              <path d="M44 6 C34 22, 22 36, 12 46" stroke="#122B24" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M26 48 L10 48 L13 32" stroke="#122B24" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.78);">
            <span class="d2s5-handle-chip"><strong>@chalshubham</strong></span>
            <span>05 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 6: cde678cc Tactile Cutout Shopping Tag Collage (₹4,000 -> ₹1,999 · Anchoring)
    s6 = base_shell(
        """
        .d2s6 { padding: 94px 88px 120px 88px; display: flex; flex-direction: column; justify-content: space-between; }
        .d2s6-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 64px; font-weight: 800; line-height: 1.06; letter-spacing: -0.025em;
          color: #122B24;
        }
        .price-sans {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 56px; font-weight: 900; letter-spacing: -0.03em;
        }
        .tag-collage-stage {
          position: relative;
          height: 556px;
          margin: 6px -8px;
        }
        /* Physical Deep Pine Retail Hang Tag */
        .pine-hang-tag {
          position: absolute;
          left: 50%; top: 72px;
          width: 372px; height: 472px;
          transform: translateX(-50%) rotate(-2.5deg);
          background: #122B24;
          border: 3.5px solid #0B1B16;
          border-radius: 26px 26px 22px 22px;
          clip-path: polygon(16% 0%, 84% 0%, 100% 13%, 100% 100%, 0% 100%, 0% 13%);
          box-shadow: 0 24px 44px rgba(18,43,36,0.28);
          padding: 58px 34px 30px 34px;
          display: flex; flex-direction: column; align-items: center; justify-content: space-between;
          z-index: 4;
        }
        .pine-hang-shadow {
          position: absolute;
          left: calc(50% + 14px); top: 86px;
          width: 372px; height: 472px;
          transform: translateX(-50%) rotate(-2.5deg);
          background: #C8E64C;
          clip-path: polygon(16% 0%, 84% 0%, 100% 13%, 100% 100%, 0% 100%, 0% 13%);
          z-index: 2;
        }
        .tag-twine {
          position: absolute; left: 50%; top: -4px;
          transform: translateX(-50%);
          z-index: 5; pointer-events: none;
        }
        .tag-eyelet {
          width: 34px; height: 34px; border-radius: 50%;
          background: #F7F8F5; border: 5px solid #C8A464;
          box-shadow: inset 0 2px 4px rgba(0,0,0,0.35);
        }
        .tag-mrp-wrap {
          position: relative; display: inline-block; margin-top: 8px;
        }
        .tag-mrp {
          font-family: 'Inter Display', sans-serif;
          font-size: 56px; font-weight: 800; letter-spacing: -0.03em;
          color: #8F9C94; opacity: 0.78;
        }
        .tag-sale {
          font-family: 'Inter Display', sans-serif;
          font-size: 82px; font-weight: 900; letter-spacing: -0.04em; line-height: 1;
          color: #C8E64C; margin-top: 6px;
        }
        .tag-barcode {
          width: 100%; padding-top: 16px;
          border-top: 1.5px dashed rgba(247,248,245,0.22);
          display: flex; flex-direction: column; align-items: center; gap: 8px;
        }
        .sticker-anchor {
          position: absolute; left: 4px; top: 66px;
          width: 288px; background: #FFFFFF;
          border: 2.5px solid #122B24; border-radius: 14px;
          padding: 15px 18px;
          box-shadow: 9px 10px 0px rgba(18,43,36,0.14);
          transform: rotate(-4deg);
          z-index: 8;
        }
        .sticker-psych {
          position: absolute; right: 2px; bottom: 20px;
          width: 312px; background: #C8E64C; color: #122B24;
          border: 2.8px solid #122B24; border-radius: 14px;
          padding: 16px 20px;
          box-shadow: 10px 10px 0px #122B24;
          transform: rotate(3.2deg);
          z-index: 8;
        }
        .d2s6-bottom {
          font-family: 'Inter Display', sans-serif;
          font-size: 33px; font-weight: 800; line-height: 1.28; letter-spacing: -0.024em;
          color: #122B24;
        }
        """,
        """
        <div class="slide graph-paper d2s6">
          <div>
            <div class="hand" style="font-size:34px; color:#122B24; margin-bottom:6px;">now zoom out to the real world &darr;</div>
            <h2 class="d2s6-h">That jacket online:<br><span class="price-sans" style="color:#7A8A82; text-decoration:line-through;">₹4,000</span> &nbsp;<span class="price-sans marker">₹1,999.</span></h2>
          </div>

          <div class="tag-collage-stage">
            <!-- Twine loop holding the Deep Pine hang tag -->
            <svg class="tag-twine" width="90" height="120" viewBox="0 0 90 120" fill="none">
              <path d="M44 4 C28 28, 32 74, 42 108" stroke="#9B7748" stroke-width="5" stroke-linecap="round"/>
              <path d="M46 4 C62 28, 56 74, 48 108" stroke="#7A5B33" stroke-width="4.5" stroke-linecap="round"/>
            </svg>

            <div class="pine-hang-shadow"></div>
            <div class="pine-hang-tag">
              <div class="tag-eyelet"></div>
              <div style="text-align:center;">
                <div style="font-family:'DM Mono',monospace; font-size:15px; letter-spacing:0.14em; color:#8F9C94;">ONLINE FESTIVE MRP</div>
                <div class="tag-mrp-wrap">
                  <span class="tag-mrp">₹4,000</span>
                  <svg viewBox="0 0 210 70" style="position:absolute; left:-14px; top:2px; width:calc(100% + 28px); height:64px; pointer-events:none;">
                    <path d="M10 54 L200 12" stroke="#C8E64C" stroke-width="9" stroke-linecap="round"/>
                  </svg>
                </div>
                <div class="tag-sale">₹1,999</div>
              </div>
              <div class="tag-barcode">
                <svg width="240" height="36" viewBox="0 0 240 36" fill="#F7F8F5" opacity="0.65">
                  <rect x="0" y="0" width="6" height="36"/><rect x="10" y="0" width="2" height="36"/><rect x="16" y="0" width="8" height="36"/>
                  <rect x="28" y="0" width="4" height="36"/><rect x="38" y="0" width="2" height="36"/><rect x="44" y="0" width="9" height="36"/>
                  <rect x="58" y="0" width="3" height="36"/><rect x="66" y="0" width="6" height="36"/><rect x="78" y="0" width="2" height="36"/>
                  <rect x="86" y="0" width="8" height="36"/><rect x="100" y="0" width="4" height="36"/><rect x="110" y="0" width="3" height="36"/>
                  <rect x="118" y="0" width="9" height="36"/><rect x="132" y="0" width="2" height="36"/><rect x="140" y="0" width="6" height="36"/>
                  <rect x="152" y="0" width="4" height="36"/><rect x="162" y="0" width="8" height="36"/><rect x="176" y="0" width="3" height="36"/>
                  <rect x="184" y="0" width="6" height="36"/><rect x="196" y="0" width="2" height="36"/><rect x="204" y="0" width="9" height="36"/>
                  <rect x="218" y="0" width="4" height="36"/><rect x="228" y="0" width="7" height="36"/>
                </svg>
                <div style="font-family:'DM Mono',monospace; font-size:13px; letter-spacing:0.16em; color:#8F9C94;">50% OFF &middot; ANCHOR TAG</div>
              </div>
            </div>

            <!-- Left cutout sticker pointing cleanly to the crossed-out MRP -->
            <div class="sticker-anchor">
              <div style="font-family:'DM Mono',monospace; font-size:14px; font-weight:700; letter-spacing:0.1em; color:#5A6C64;">CROSSED-OUT MRP</div>
              <div style="font-family:'Inter Display',sans-serif; font-size:24px; font-weight:900; color:#122B24; margin-top:4px; line-height:1.18;">Never meant to be paid.</div>
            </div>
            <svg width="112" height="74" viewBox="0 0 112 74" fill="none" style="position:absolute; left:156px; top:198px; z-index:9;">
              <path d="M12 8 C20 46, 54 60, 96 54" stroke="#122B24" stroke-width="4" stroke-linecap="round"/>
              <path d="M82 42 L99 54 L84 66" stroke="#122B24" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>

            <!-- Right acid-lime cutout sticker naming Anchoring -->
            <div class="sticker-psych">
              <div style="font-family:'DM Mono',monospace; font-size:14px; font-weight:700; letter-spacing:0.1em; color:#122B24;">PSYCHOLOGY CALLS IT</div>
              <div style="font-family:'EB Garamond',Georgia,serif; font-size:40px; font-weight:800; color:#122B24; line-height:1.0; margin-top:2px;">Anchoring.</div>
              <div style="font-family:'Inter',sans-serif; font-size:19px; font-weight:600; color:#122B24; margin-top:6px; line-height:1.3;">Real price feels like a steal.</div>
            </div>
          </div>

          <p class="d2s6-bottom">Plant a fake high number first,<br>and <span class="marker">any real price underneath</span> feels like a steal.</p>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>06 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 7 — Deep Pine Closer (Thumb Covering Top Half of Price Tag + Hand-Circled Reveal)
    s7 = base_shell(
        """
        .d2s7 { background: #122B24; color: #F7F8F5; }
        .d2s7-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 64%;
        }
        .d2s7-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.92) 39%, rgba(18,43,36,0.0) 54%, rgba(18,43,36,0.34) 100%);
        }
        .d2s7-copy {
          position: relative; z-index: 6;
          padding: 96px 92px 0 92px;
        }
        .d2s7-hand-top {
          font-size: 36px; color: #C8E64C; transform: rotate(-1.8deg); display: inline-block; margin-bottom: 10px;
        }
        .d2s7-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 74px; font-weight: 800; line-height: 1.00; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .circle-thumb {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 10px;
        }
        .circle-thumb svg {
          position: absolute; left: -14px; top: -8px; width: calc(100% + 28px); height: calc(100% + 20px);
          pointer-events: none;
        }
        .d2s7-body {
          margin-top: 26px;
          font-family: 'Inter', sans-serif;
          font-size: 33px; line-height: 1.42; color: rgba(247,248,245,0.92);
          max-width: 840px;
        }
        .d2s7-body strong { color: #C8E64C; font-weight: 800; }
        /* Plain exposed price centered neatly inside the lower half of the glowing cream tag */
        .exposed-price {
          position: absolute;
          left: 416px; top: 966px;
          width: 224px;
          text-align: center;
          z-index: 7;
          pointer-events: none;
        }
        .d2s7-margin {
          position: absolute; left: 92px; top: 760px; z-index: 8; color: #C8E64C;
        }
        """,
        f"""
        <div class="slide d2s7">
          <img class="d2s7-art" src="{uris['s7']}" alt="" />
          <div class="d2s7-grad"></div>

          <div class="d2s7-copy">
            <div class="hand d2s7-hand-top">next time &ldquo;50% OFF&rdquo; makes your pulse jump...</div>
            <h2 class="d2s7-h">
              Cover the top number<br>with your
              <span class="circle-thumb">thumb.
                <svg viewBox="0 0 260 96" fill="none" preserveAspectRatio="none">
                  <path d="M16 54 C12 16, 102 6, 186 12 C244 16, 252 54, 234 74 C208 92, 56 92, 22 68 C8 58, 12 34, 46 22" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                </svg>
              </span>
            </h2>
            <p class="d2s7-body">If the price left still stings&hellip;<br><strong>you didn&rsquo;t find a deal. You found the bait.</strong></p>
          </div>

          <div class="d2s7-margin">
            <div class="hand" style="font-size:33px; transform:rotate(-3deg);">hide the anchor</div>
            <svg width="160" height="44" viewBox="0 0 160 44" fill="none" style="display:block; margin-top:6px;">
              <path d="M8 22 C54 14, 106 16, 148 22" stroke="#C8E64C" stroke-width="3.8" stroke-linecap="round"/>
              <path d="M134 11 L151 22 L134 33" stroke="#C8E64C" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="exposed-price">
            <div style="font-family:'DM Mono',monospace; font-size:14px; font-weight:700; letter-spacing:0.12em; color:#5A6C64; margin-bottom:4px;">PLAIN PRICE</div>
            <div style="font-family:'Inter Display',sans-serif; font-size:48px; font-weight:900; letter-spacing:-0.03em; color:#122B24;">₹1,999</div>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.62);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>07 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 8 — Dedicated Like / Save / Share / Follow CTA (Contextual to Day 2)
    s8 = build_slide8_cta(
        cta_kicker="next time a loud '50% OFF' tag hits your feed...",
        cta_share_copy="Send to the friend who always buys things 'on sale.'",
        headline_line1="Keep this trick",
        headline_accent="in your pocket.",
        total_slides=8,
    )

    return [s1, s2, s3, s4, s5, s6, s7, s8]


def build_day3_w53_slides(art_dir: Path) -> list[str]:
    """Day 3 (2026-w53-03-zero-mdr-upi-funnel): Complete 8-slide Version 2 Editorial Fable. Zero em-dashes."""
    uris = {f"s{i}": b64_uri(art_dir / f"s{i}.jpg") for i in (1, 2, 3, 4, 5, 7)}

    # Slide 1 — Full-Bleed Deep Pine Cover (Sleek Rope Bridge + Glowing FREE Banner + Laughing Monkeys)
    s1 = base_shell(
        """
        .d3s1 { background: #122B24; color: #F7F8F5; }
        .d3s1-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 68%;
        }
        .d3s1-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.92) 34%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.45) 100%);
        }
        .d3s1-copy {
          position: relative; z-index: 6;
          padding: 96px 88px 0 88px;
        }
        .d3s1-lead {
          font-family: 'Inter', sans-serif;
          font-size: 28px; font-weight: 600; color: rgba(247,248,245,0.82);
          margin-bottom: 12px;
        }
        .d3s1-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 86px; font-weight: 800; line-height: 0.96; letter-spacing: -0.028em;
          color: #F7F8F5;
        }
        .d3s1-sub {
          margin-top: 22px;
          font-family: 'Inter', sans-serif;
          font-size: 29px; font-weight: 500; line-height: 1.40; color: rgba(247,248,245,0.88);
          max-width: 820px;
        }
        .d3s1-sub strong { color: #C8E64C; font-weight: 800; }
        .d3s1-swipe {
          margin-top: 20px;
          display: inline-flex; align-items: center; gap: 8px;
          font-family: 'Inter Display', sans-serif;
          font-size: 25px; font-weight: 800; color: #C8E64C;
        }
        .d3s1-note {
          position: absolute;
          right: 84px; top: 642px;
          z-index: 9; text-align: right; color: #C8E64C;
        }
        """,
        f"""
        <div class="slide d3s1">
          <img class="d3s1-art" src="{uris['s1']}" alt="" />
          <div class="d3s1-grad"></div>

          <div class="d3s1-copy">
            <p class="d3s1-lead">A monkey builds the finest bridge in the jungle.</p>
            <h1 class="d3s1-h">Then hangs a sign:<br><span class="marker">&ldquo;FREE FOREVER.&rdquo;</span></h1>
            <p class="d3s1-sub">The other monkeys laugh behind his back.<br><strong>&ldquo;What an idiot. How does he even eat?&rdquo;</strong></p>
            <div class="d3s1-swipe">Swipe &rarr;</div>
          </div>

          <div class="d3s1-note">
            <div class="hand" style="font-size:34px; transform:rotate(3deg);">they have no idea</div>
            <svg width="64" height="58" viewBox="0 0 64 58" fill="none" style="margin-left:auto; margin-right:64px; display:block;">
              <path d="M44 6 C36 24, 24 38, 12 48" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M26 49 L10 49 L14 33" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.72);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>01 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 2 — Light Graph Paper + Framed New Yorker Cartoon Panel (The Habit)
    s2 = base_shell(
        """
        .d3s2 { padding: 100px 92px 112px 92px; display: flex; flex-direction: column; justify-content: space-between; }
        .d3s2-hl {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 46px; font-weight: 800; line-height: 1.24; letter-spacing: -0.028em;
          display: inline;
        }
        .d3s2-prose {
          margin-top: 30px;
          font-family: 'EB Garamond', 'IBM Plex Serif', Georgia, serif;
          font-size: 36px; line-height: 1.38; color: #1A2F28;
          display: flex; flex-direction: column; gap: 18px;
        }
        .d3s2-prose strong { color: #122B24; font-weight: 700; }
        .d3-ny-frame {
          position: relative;
          margin-top: 20px;
          background: #FFFFFF;
          border: 2.5px solid #122B24;
          padding: 18px 20px 22px 20px;
          box-shadow: 0 12px 28px rgba(18,43,36,0.09);
        }
        .d3-ny-img-wrap {
          width: 100%;
          aspect-ratio: 3 / 2;
          overflow: hidden;
          background: #FBFBF9;
        }
        .d3-ny-img-wrap img {
          width: 100%; height: 100%; object-fit: cover;
        }
        .d3-ny-cap {
          margin-top: 14px;
          font-family: 'EB Garamond', Georgia, serif;
          font-style: italic; font-size: 28px; color: #122B24; text-align: center;
        }
        """,
        f"""
        <div class="slide graph-paper d3s2">
          <div>
            <div><span class="d3s2-hl marker">Ten times a day. Zero toll.</span></div>
            <div class="d3s2-prose">
              <p>Soon, every monkey crosses his bridge for a berry, a leaf, or a quick favour. No toll. No friction.</p>
              <p>Within a month, <strong>nobody remembers any other path.</strong></p>
            </div>
          </div>

          <div class="d3-ny-frame">
            <div class="d3-ny-img-wrap">
              <img src="{uris['s2']}" alt="" />
            </div>
            <div class="d3-ny-cap">&ldquo;Why take the long way when this bridge is free?&rdquo;</div>
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>02 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 3 — Full-Bleed Deep Pine Close-Up (The Notebook: Hand-Circled Word + Tally Margin Note)
    s3 = base_shell(
        """
        .d3s3 { background: #122B24; color: #F7F8F5; }
        .d3s3-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 68%;
        }
        .d3s3-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.90) 34%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.40) 100%);
        }
        .d3s3-copy {
          position: relative; z-index: 6;
          padding: 96px 92px 0 92px;
        }
        .d3s3-kicker {
          font-family: 'DkgHandwriting', cursive; font-size: 36px; color: #C8E64C;
          transform: rotate(-1.8deg); display: inline-block; margin-bottom: 10px;
        }
        .d3s3-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 72px; font-weight: 800; line-height: 1.01; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .circle-watch {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 12px;
        }
        .circle-watch svg {
          position: absolute; left: -14px; top: -8px; width: calc(100% + 28px); height: calc(100% + 22px);
          pointer-events: none;
        }
        .d3s3-p {
          margin-top: 24px;
          font-family: 'Inter', sans-serif;
          font-size: 30px; line-height: 1.42; color: rgba(247,248,245,0.90);
          max-width: 840px;
        }
        .d3s3-p strong { color: #C8E64C; font-weight: 700; }
        .d3s3-note {
          position: absolute; left: 88px; top: 534px; z-index: 8; color: #C8E64C;
        }
        """,
        f"""
        <div class="slide d3s3">
          <img class="d3s3-art" src="{uris['s3']}" alt="" />
          <div class="d3s3-grad"></div>

          <div class="d3s3-copy">
            <div class="d3s3-kicker">while the jungle thinks he&rsquo;s running a charity...</div>
            <h2 class="d3s3-h">
              He sits quietly at the gate,<br>
              <span class="circle-watch">watching.
                <svg viewBox="0 0 320 96" fill="none" preserveAspectRatio="none">
                  <path d="M18 54 C14 16, 120 6, 224 12 C298 16, 310 54, 290 74 C258 92, 66 92, 24 68 C8 58, 12 34, 48 22" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                </svg>
              </span>
            </h2>
            <p class="d3s3-p">He sees who crosses with <strong>full pockets,</strong> who crosses broke, and who runs short <strong>every Friday.</strong></p>
          </div>

          <div class="d3s3-note">
            <div class="hand" style="font-size:33px; transform:rotate(-3deg);">quietly tallying every habit</div>
            <svg width="110" height="72" viewBox="0 0 110 72" fill="none" style="display:block; margin:4px 0 0 90px;">
              <path d="M12 8 C34 38, 66 52, 98 56" stroke="#C8E64C" stroke-width="4" stroke-linecap="round"/>
              <path d="M84 44 L101 56 L84 67" stroke="#C8E64C" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.68);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>03 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 4 — Full-Bleed Deep Pine Monsoon Rain (The Rainy Season + Unobstructed Tag Callout)
    s4 = base_shell(
        """
        .d3s4 { background: #122B24; color: #F7F8F5; }
        .d3s4-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 70%;
        }
        .d3s4-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.90) 34%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.40) 100%);
        }
        .d3s4-copy {
          position: relative; z-index: 6;
          padding: 94px 92px 0 92px;
        }
        .d3s4-kicker {
          font-family: 'DkgHandwriting', cursive; font-size: 38px; color: #C8E64C;
          transform: rotate(-1.5deg); display: inline-block; margin-bottom: 10px;
        }
        .d3s4-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 64px; font-weight: 800; line-height: 1.02; letter-spacing: -0.025em;
          color: #F7F8F5; max-width: 860px;
        }
        .d3s4-p {
          margin-top: 22px;
          font-family: 'Inter', sans-serif;
          font-size: 29px; line-height: 1.42; color: rgba(247,248,245,0.90);
          max-width: 840px;
        }
        .d3s4-p strong { color: #C8E64C; font-weight: 800; }
        .d3s4-tag-note {
          position: absolute;
          left: 88px; top: 506px;
          z-index: 9; color: #C8E64C;
        }
        .d3s4-tag-num {
          position: absolute;
          left: 556px; top: 1058px;
          font-family: 'Inter Display', sans-serif;
          font-size: 26px; font-weight: 900; color: #122B24;
          transform: rotate(-16deg);
          z-index: 8; pointer-events: none;
        }
        """,
        f"""
        <div class="slide d3s4">
          <img class="d3s4-art" src="{uris['s4']}" alt="" />
          <div class="d3s4-grad"></div>

          <div class="d3s4-copy">
            <div class="d3s4-kicker">then the monsoon hits.</div>
            <h2 class="d3s4-h">One monkey needs an umbrella.<br>Another needs a loan.</h2>
            <p class="d3s4-p">Who is standing right in front of them, the one face they already trust?<br><strong>The friendly monkey from the free bridge.</strong></p>
          </div>

          <div class="d3s4-tag-note">
            <div class="hand" style="font-size:32px; transform:rotate(-3deg);">spot the handle tag</div>
            <svg width="76" height="54" viewBox="0 0 76 54" fill="none" style="display:block; margin:2px 0 0 64px;">
              <path d="M12 6 C24 26, 42 40, 64 46" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M50 36 L67 46 L53 53" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <span class="d3s4-tag-num">₹₹</span>

          <div class="footer-mini" style="color:rgba(247,248,245,0.72);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>04 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 5 — Light Warm Parchment Aerial Zoom-Out Map (The Real Business + Annotated Map Chips)
    s5 = base_shell(
        """
        .d3s5 { background: #F7F8F5; color: #122B24; }
        .d3s5-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .d3s5-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(247,248,245,0.98) 0%, rgba(247,248,245,0.90) 28%, rgba(247,248,245,0.0) 41%, rgba(247,248,245,0.0) 100%);
        }
        .d3s5-copy {
          position: relative; z-index: 6;
          padding: 92px 88px 0 88px;
        }
        .d3s5-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 68px; font-weight: 800; line-height: 1.01; letter-spacing: -0.025em;
          color: #122B24;
        }
        .d3s5-p {
          margin-top: 20px;
          font-family: 'Inter', sans-serif;
          font-size: 28px; font-weight: 500; line-height: 1.40; color: #2D453E;
          max-width: 850px;
        }
        .d3s5-p strong { color: #122B24; font-weight: 800; }
        .map-chip-dark {
          position: absolute; z-index: 9;
          background: #122B24; color: #C8E64C;
          border: 2.5px solid #122B24;
          padding: 8px 18px; border-radius: 12px;
          font-family: 'DkgHandwriting', cursive; font-size: 30px;
          box-shadow: 6px 6px 0px rgba(18,43,36,0.22);
        }
        .map-chip-lime {
          position: absolute; z-index: 9;
          background: #C8E64C; color: #122B24;
          border: 2.8px solid #122B24;
          padding: 8px 18px; border-radius: 12px;
          font-family: 'DkgHandwriting', cursive; font-size: 30px;
          box-shadow: 7px 7px 0px #122B24;
        }
        .d3s5-handle-chip {
          background: rgba(247, 248, 245, 0.92);
          padding: 4px 12px; border-radius: 6px; color: #122B24;
        }
        """,
        f"""
        <div class="slide d3s5">
          <img class="d3s5-art" src="{uris['s5']}" alt="" />
          <div class="d3s5-grad"></div>

          <div class="d3s5-copy">
            <h2 class="d3s5-h">The bridge was <span class="marker">never</span><br>the business.</h2>
            <p class="d3s5-p">He never needed a coin from the crossing. It was how he moved into their muscle memory, so he stood first in line when <strong>real money moved.</strong></p>
          </div>

          <div class="map-chip-dark" style="left:82px; top:858px; transform:rotate(-3deg);">tiny free bridge &darr;</div>
          <div class="map-chip-lime" style="right:82px; top:456px; transform:rotate(2.5deg);">giant exit marketplace &darr;</div>

          <div class="footer-mini" style="color:#122B24;">
            <span class="d3s5-handle-chip"><strong>@chalshubham</strong></span>
            <span class="d3s5-handle-chip">05 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 6 — cde678cc Tactile Cutout Phone + UPI Funnel Collage (₹20 Chai -> ₹0 -> Loans, Insurance, Credit)
    s6 = base_shell(
        """
        .d3s6 { padding: 92px 88px 118px 88px; display: flex; flex-direction: column; justify-content: space-between; }
        .d3s6-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 62px; font-weight: 800; line-height: 1.05; letter-spacing: -0.025em;
          color: #122B24;
        }
        .price-sans {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 54px; font-weight: 900; letter-spacing: -0.03em;
        }
        .upi-stage {
          position: relative;
          height: 548px;
          margin: 8px -6px;
        }
        /* Minimalist Deep Pine Smartphone Cutout */
        .phone-cutout {
          position: absolute; left: 10px; top: 32px;
          width: 316px; height: 484px;
          background: #122B24;
          border: 4px solid #0B1B16;
          border-radius: 36px;
          box-shadow: 14px 14px 0px #C8E64C;
          transform: rotate(-2.2deg);
          padding: 24px 24px 26px 24px;
          display: flex; flex-direction: column; align-items: center; justify-content: space-between;
          color: #F7F8F5;
          z-index: 6;
        }
        .phone-notch {
          width: 96px; height: 12px; border-radius: 99px;
          background: rgba(247,248,245,0.16);
        }
        .qr-box {
          width: 152px; height: 152px;
          background: #F7F8F5; border-radius: 16px;
          padding: 14px;
          display: flex; align-items: center; justify-content: center;
        }
        .phone-amt {
          font-family: 'Inter Display', sans-serif;
          font-size: 60px; font-weight: 900; letter-spacing: -0.04em; line-height: 1;
          color: #C8E64C;
        }
        .phone-zero-badge {
          width: 100%; text-align: center;
          background: rgba(200,230,76,0.14);
          border: 1.8px solid rgba(200,230,76,0.55);
          border-radius: 10px;
          padding: 9px 10px;
          font-family: 'DM Mono', monospace;
          font-size: 14px; font-weight: 700; letter-spacing: 0.08em;
          color: #C8E64C;
        }
        .funnel-arrows {
          position: absolute; left: 322px; top: 52px;
          width: 168px; height: 444px;
          z-index: 4; pointer-events: none;
        }
        .funnel-stack {
          position: absolute; right: 6px; top: 24px;
          width: 410px;
          display: flex; flex-direction: column; gap: 22px;
          z-index: 7;
        }
        .f-card {
          border-radius: 16px;
          padding: 18px 22px;
          display: flex; align-items: center; gap: 18px;
        }
        .f-card-w {
          background: #FFFFFF; border: 2.8px solid #122B24; color: #122B24;
          box-shadow: 9px 9px 0px rgba(18,43,36,0.14);
        }
        .f-card-l {
          background: #C8E64C; border: 2.8px solid #122B24; color: #122B24;
          box-shadow: 10px 10px 0px #122B24;
        }
        .f-card-p {
          background: #122B24; border: 2.8px solid #122B24; color: #F7F8F5;
          box-shadow: 10px 10px 0px #C8E64C;
        }
        .f-ico {
          width: 56px; height: 56px; border-radius: 14px; flex-shrink: 0;
          display: flex; align-items: center; justify-content: center;
        }
        .f-tag {
          font-family: 'DM Mono', monospace; font-size: 13px; font-weight: 700;
          letter-spacing: 0.12em; opacity: 0.72;
        }
        .f-title {
          font-family: 'Inter Display', sans-serif; font-size: 29px; font-weight: 900;
          letter-spacing: -0.025em; line-height: 1.08; margin-top: 2px;
        }
        .f-sub {
          font-family: 'Inter', sans-serif; font-size: 18px; font-weight: 500;
          line-height: 1.3; margin-top: 4px;
        }
        .d3s6-bottom {
          font-family: 'Inter Display', sans-serif;
          font-size: 31px; font-weight: 800; line-height: 1.28; letter-spacing: -0.022em;
          color: #122B24;
        }
        """,
        """
        <div class="slide graph-paper d3s6">
          <div>
            <div class="hand" style="font-size:34px; color:#122B24; margin-bottom:6px;">now look at your own phone &darr;</div>
            <h2 class="d3s6-h">Your <span class="price-sans">₹20</span> UPI chai earns<br>the app <span class="price-sans marker">₹0.</span></h2>
          </div>

          <div class="upi-stage">
            <!-- Left Deep Pine Phone Cutout -->
            <div class="phone-cutout">
              <div class="phone-notch"></div>
              <div class="qr-box">
                <svg width="120" height="120" viewBox="0 0 120 120" fill="#122B24">
                  <rect x="4" y="4" width="34" height="34" rx="4" fill="none" stroke="#122B24" stroke-width="6"/>
                  <rect x="14" y="14" width="14" height="14" rx="2"/>
                  <rect x="82" y="4" width="34" height="34" rx="4" fill="none" stroke="#122B24" stroke-width="6"/>
                  <rect x="92" y="14" width="14" height="14" rx="2"/>
                  <rect x="4" y="82" width="34" height="34" rx="4" fill="none" stroke="#122B24" stroke-width="6"/>
                  <rect x="14" y="92" width="14" height="14" rx="2"/>
                  <rect x="50" y="8" width="10" height="10"/><rect x="64" y="20" width="10" height="10"/>
                  <rect x="48" y="48" width="24" height="24" rx="4" fill="#C8E64C" stroke="#122B24" stroke-width="4"/>
                  <rect x="8" y="52" width="12" height="12"/><rect x="26" y="60" width="10" height="10"/>
                  <rect x="82" y="50" width="12" height="12"/><rect x="102" y="56" width="12" height="12"/>
                  <rect x="52" y="84" width="12" height="12"/><rect x="70" y="98" width="14" height="14"/>
                  <rect x="92" y="82" width="22" height="10"/><rect x="96" y="100" width="18" height="14"/>
                </svg>
              </div>
              <div style="text-align:center;">
                <div style="font-family:'DM Mono',monospace; font-size:14px; letter-spacing:0.12em; color:#8F9C94;">DAILY CHAI SCAN</div>
                <div class="phone-amt">₹20</div>
              </div>
              <div class="phone-zero-badge">APP EARNS: ₹0 (ZERO MDR)</div>
            </div>

            <!-- Branching Funnel Arrows -->
            <svg class="funnel-arrows" viewBox="0 0 168 444" fill="none">
              <path d="M8 222 C66 222, 76 62, 152 62" stroke="#122B24" stroke-width="4" stroke-dasharray="8 7" stroke-linecap="round"/>
              <path d="M138 50 L156 62 L138 74" stroke="#122B24" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>

              <path d="M8 222 C64 222, 92 222, 152 222" stroke="#122B24" stroke-width="4.5" stroke-linecap="round"/>
              <path d="M138 210 L156 222 L138 234" stroke="#122B24" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>

              <path d="M8 222 C66 222, 76 382, 152 382" stroke="#122B24" stroke-width="4" stroke-dasharray="8 7" stroke-linecap="round"/>
              <path d="M138 370 L156 382 L138 394" stroke="#122B24" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>

            <!-- Right 3 Monetization Cutout Stickers -->
            <div class="funnel-stack">
              <div class="f-card f-card-w" style="transform: rotate(1.4deg);">
                <div class="f-ico" style="background:#F0F5E4; border:2px solid #122B24;">
                  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#122B24" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M6 12h.01M18 12h.01"/>
                  </svg>
                </div>
                <div>
                  <div class="f-tag">FRONT DOOR 01</div>
                  <div class="f-title">Instant Loans</div>
                  <div class="f-sub" style="color:#364F46;">High-margin personal &amp; merchant loans.</div>
                </div>
              </div>

              <div class="f-card f-card-l" style="transform: rotate(-1.5deg);">
                <div class="f-ico" style="background:#122B24;">
                  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#C8E64C" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                  </svg>
                </div>
                <div>
                  <div class="f-tag" style="opacity:0.85;">FRONT DOOR 02</div>
                  <div class="f-title">Insurance</div>
                  <div class="f-sub" style="color:#122B24; font-weight:600;">One-tap bike, health &amp; travel cover.</div>
                </div>
              </div>

              <div class="f-card f-card-p" style="transform: rotate(1.1deg);">
                <div class="f-ico" style="background:rgba(200,230,76,0.16); border:2px solid #C8E64C;">
                  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#C8E64C" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/>
                  </svg>
                </div>
                <div>
                  <div class="f-tag" style="color:#C8E64C; opacity:1;">FRONT DOOR 03</div>
                  <div class="f-title">Credit &amp; Wealth</div>
                  <div class="f-sub" style="color:rgba(247,248,245,0.85);">Co-branded cards &amp; mutual funds.</div>
                </div>
              </div>
            </div>
          </div>

          <p class="d3s6-bottom">You don&rsquo;t open your bank app ten times a day. You open your UPI app without thinking. <span class="marker">That reflex pays for a million free scans.</span></p>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>06 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 7 — Deep Pine Poetic Closer (Tiny Bridge in Distance -> Glowing Exit Doorway + Hand-Circled Reveal)
    s7 = base_shell(
        """
        .d3s7 { background: #122B24; color: #F7F8F5; }
        .d3s7-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 68%;
        }
        .d3s7-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.92) 39%, rgba(18,43,36,0.0) 55%, rgba(18,43,36,0.38) 100%);
        }
        .d3s7-copy {
          position: relative; z-index: 6;
          padding: 96px 92px 0 92px;
        }
        .d3s7-hand-top {
          font-size: 35px; color: #C8E64C; transform: rotate(-1.5deg); display: inline-block; margin-bottom: 14px;
        }
        .d3s7-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 72px; font-weight: 800; line-height: 1.01; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .circle-exit {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 12px;
        }
        .circle-exit svg {
          position: absolute; left: -16px; top: -10px; width: calc(100% + 32px); height: calc(100% + 24px);
          pointer-events: none;
        }
        .d3s7-body {
          margin-top: 26px;
          font-family: 'Inter', sans-serif;
          font-size: 32px; line-height: 1.42; color: rgba(247,248,245,0.92);
          max-width: 840px;
        }
        .d3s7-body strong { color: #C8E64C; font-weight: 800; }
        .d3s7-bridge-note {
          position: absolute; left: 96px; top: 816px; z-index: 8; color: rgba(247,248,245,0.72);
        }
        .d3s7-door-note {
          position: absolute; right: 92px; top: 562px; z-index: 8; color: #C8E64C; text-align: right;
        }
        """,
        f"""
        <div class="slide d3s7">
          <img class="d3s7-art" src="{uris['s7']}" alt="" />
          <div class="d3s7-grad"></div>

          <div class="d3s7-copy">
            <div class="hand d3s7-hand-top">when a billion-dollar company gives it away free...</div>
            <h2 class="d3s7-h">
              Stop asking how they survive.<br>Look
              <span class="circle-exit">at the exit.
                <svg viewBox="0 0 340 96" fill="none" preserveAspectRatio="none">
                  <path d="M18 54 C14 16, 128 6, 240 12 C318 16, 330 54, 308 74 C272 92, 68 92, 24 68 C8 58, 12 34, 52 22" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                </svg>
              </span>
            </h2>
            <p class="d3s7-body">Walk to the end of the free bridge, and see <strong>what they built waiting for you at the exit.</strong></p>
          </div>

          <div class="d3s7-bridge-note">
            <div class="hand" style="font-size:29px; transform:rotate(-3deg);">the free hook &darr;</div>
          </div>

          <div class="d3s7-door-note">
            <div class="hand" style="font-size:34px; transform:rotate(2deg);">the real business</div>
            <svg width="56" height="58" viewBox="0 0 56 58" fill="none" style="margin-left:auto; margin-right:52px; display:block;">
              <path d="M26 4 C28 22, 26 38, 24 50" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M13 40 L24 53 L36 41" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.68);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>07 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 8 — Dedicated Like / Save / Share / Follow CTA (Contextual to Day 3, Zero Em-Dashes)
    s8 = build_slide8_cta(
        cta_kicker="next time an app fights to give you something free...",
        cta_share_copy="Send to someone who wonders how UPI apps make money.",
        headline_line1="Keep this lesson",
        headline_accent="in your pocket.",
        total_slides=8,
    )

    return [s1, s2, s3, s4, s5, s6, s7, s8]


def build_day4_w53_slides(art_dir: Path) -> list[str]:
    """Day 4 (2026-w53-04-zeigarnik-open-loops): Complete 8-slide Version 2 Editorial Fable. Zero em-dashes."""
    uris = {f"s{i}": b64_uri(art_dir / f"s{i}.jpg") for i in (1, 2, 3, 4, 5, 7)}

    # Slide 1 — Dark Deep Pine Split-Night Cover with Torn-Paper Vertical Seam
    s1 = base_shell(
        """
        .d4s1 { background: #122B24; color: #F7F8F5; }
        .d4s1-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 76%;
        }
        .d4s1-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.99) 0%, rgba(18,43,36,0.96) 36%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.44) 100%);
        }
        .d4s1-torn {
          position: absolute; left: 50%; top: 534px; width: 28px; height: 816px;
          transform: translateX(-50%); z-index: 6; pointer-events: none;
        }
        .d4s1-copy {
          position: relative; z-index: 8;
          padding: 92px 88px 0 88px;
        }
        .d4s1-lead {
          font-family: 'Inter', sans-serif;
          font-size: 27px; font-weight: 600; color: rgba(247,248,245,0.82);
          margin-bottom: 12px;
        }
        .d4s1-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 80px; font-weight: 800; line-height: 0.97; letter-spacing: -0.028em;
          color: #F7F8F5;
        }
        .d4s1-sub {
          margin-top: 20px;
          font-family: 'Inter', sans-serif;
          font-size: 28px; font-weight: 500; line-height: 1.40; color: rgba(247,248,245,0.88);
        }
        .d4s1-sub strong { color: #C8E64C; font-weight: 800; }
        .d4s1-swipe {
          margin-top: 18px;
          font-family: 'Inter Display', sans-serif;
          font-size: 25px; font-weight: 800; color: #C8E64C;
        }
        .split-pill-l {
          position: absolute; left: 88px; top: 576px; z-index: 9;
          background: rgba(18,43,36,0.88); border: 2px solid rgba(247,248,245,0.35);
          color: rgba(247,248,245,0.88);
          padding: 7px 16px; border-radius: 10px;
          font-family: 'DM Mono', monospace; font-size: 16px; font-weight: 700; letter-spacing: 0.08em;
        }
        .split-pill-r {
          position: absolute; right: 88px; top: 576px; z-index: 9;
          background: #C8E64C; color: #122B24;
          padding: 7px 16px; border-radius: 10px;
          font-family: 'DM Mono', monospace; font-size: 16px; font-weight: 700; letter-spacing: 0.08em;
          box-shadow: 0 8px 20px rgba(0,0,0,0.35);
        }
        """,
        f"""
        <div class="slide d4s1">
          <img class="d4s1-art" src="{uris['s1']}" alt="" />
          <div class="d4s1-grad"></div>

          <!-- Torn-paper night split seam -->
          <svg class="d4s1-torn" viewBox="0 0 28 820" preserveAspectRatio="none">
            <path d="M10 0 L18 36 L8 78 L20 122 L9 170 L19 220 L8 272 L20 326 L9 380 L19 434 L8 490 L20 546 L9 602 L19 658 L8 714 L20 768 L11 820 L18 820 L25 768 L14 714 L25 658 L15 602 L26 546 L14 490 L25 434 L15 380 L26 326 L14 272 L25 220 L15 170 L26 122 L14 78 L24 36 L17 0 Z" fill="#F7F8F5" opacity="0.92"/>
          </svg>

          <div class="d4s1-copy">
            <p class="d4s1-lead">One monkey harvests 100 mangoes and sleeps like a rock.</p>
            <h1 class="d4s1-h">Another drops <span class="marker">just one</span><br>in the dark.</h1>
            <p class="d4s1-sub">He stares at the canopy until sunrise. <strong>His brain won&rsquo;t let him rest.</strong></p>
            <div class="d4s1-swipe">Swipe &rarr;</div>
          </div>

          <div class="split-pill-l">100 / 100 &middot; ASLEEP</div>
          <div class="split-pill-r">99 / 100 &middot; WIDE AWAKE</div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.72);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>01 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 2 — Light Graph Paper + Framed New Yorker Cartoon (Faded 99 Basket vs Screaming 1 Mango)
    s2 = base_shell(
        """
        .d4s2 { padding: 100px 92px 112px 92px; display: flex; flex-direction: column; justify-content: space-between; }
        .d4s2-hl {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 46px; font-weight: 800; line-height: 1.24; letter-spacing: -0.028em;
          display: inline;
        }
        .d4s2-prose {
          margin-top: 28px;
          font-family: 'EB Garamond', 'IBM Plex Serif', Georgia, serif;
          font-size: 36px; line-height: 1.38; color: #1A2F28;
          display: flex; flex-direction: column; gap: 16px;
        }
        .d4s2-prose strong { color: #122B24; font-weight: 700; }
        .d4-ny-frame {
          position: relative;
          margin-top: 18px;
          background: #FFFFFF;
          border: 2.5px solid #122B24;
          padding: 18px 20px 22px 20px;
          box-shadow: 0 12px 28px rgba(18,43,36,0.09);
        }
        .d4-ny-img-wrap {
          position: relative;
          width: 100%;
          aspect-ratio: 3 / 2;
          overflow: hidden;
          background: #FBFBF9;
        }
        .d4-ny-img-wrap img {
          width: 100%; height: 100%; object-fit: cover;
        }
        .faded-lbl {
          position: absolute; left: 24px; top: 22px;
          font-family: 'DkgHandwriting', cursive; font-size: 30px; color: #7C8B84;
          transform: rotate(-2deg);
        }
        .loud-lbl {
          position: absolute; right: 24px; top: 22px;
          background: #C8E64C; color: #122B24;
          padding: 3px 12px; border-radius: 8px;
          font-family: 'DkgHandwriting', cursive; font-size: 30px;
          transform: rotate(2deg);
        }
        .d4-ny-cap {
          margin-top: 14px;
          font-family: 'EB Garamond', Georgia, serif;
          font-style: italic; font-size: 27px; color: #122B24; text-align: center;
        }
        """,
        f"""
        <div class="slide graph-paper d4s2">
          <div>
            <div><span class="d4s2-hl marker">99 finished. 1 screaming.</span></div>
            <div class="d4s2-prose">
              <p>It doesn&rsquo;t matter that his basket is overflowing. The ninety-nine he finished? His mind already filed them away.</p>
              <p>The one left undone? <strong>It&rsquo;s screaming at full volume.</strong></p>
            </div>
          </div>

          <div class="d4-ny-frame">
            <div class="d4-ny-img-wrap">
              <img src="{uris['s2']}" alt="" />
              <span class="faded-lbl">99 done (archived) &darr;</span>
              <span class="loud-lbl">1 undone (ringing!) &darr;</span>
            </div>
            <div class="d4-ny-cap">&ldquo;Your brain forgets what you finished and amplifies what you dropped.&rdquo;</div>
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>02 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 3 — Full-Bleed Deep Pine Atmospheric Zine (The Invisible Weight: Tiny Glowing Thread)
    s3 = base_shell(
        """
        .d4s3 { background: #122B24; color: #F7F8F5; }
        .d4s3-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 68%;
        }
        .d4s3-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.90) 35%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.38) 100%);
        }
        .d4s3-copy {
          position: relative; z-index: 6;
          padding: 96px 92px 0 92px;
        }
        .d4s3-kicker {
          font-family: 'DkgHandwriting', cursive; font-size: 38px; color: #C8E64C;
          transform: rotate(-1.5deg); display: inline-block; margin-bottom: 10px;
        }
        .d4s3-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 68px; font-weight: 800; line-height: 1.02; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .circle-unfin {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 14px;
        }
        .circle-unfin svg {
          position: absolute; left: -18px; top: -10px; width: calc(100% + 36px); height: calc(100% + 24px);
          pointer-events: none;
        }
        .d4s3-p {
          margin-top: 24px;
          font-family: 'Inter', sans-serif;
          font-size: 30px; line-height: 1.42; color: rgba(247,248,245,0.90);
          max-width: 820px;
        }
        .d4s3-note {
          position: absolute; left: 88px; top: 836px; z-index: 8; color: #C8E64C;
        }
        """,
        f"""
        <div class="slide d4s3">
          <img class="d4s3-art" src="{uris['s3']}" alt="" />
          <div class="d4s3-grad"></div>

          <div class="d4s3-copy">
            <div class="d4s3-kicker">by morning...</div>
            <h2 class="d4s3-h">
              He isn&rsquo;t tired from climbing trees.<br>
              He&rsquo;s carrying one
              <span class="circle-unfin">unfinished
                <svg viewBox="0 0 340 96" fill="none" preserveAspectRatio="none">
                  <path d="M18 54 C14 16, 124 6, 236 12 C314 16, 326 54, 304 74 C268 92, 68 92, 24 68 C8 58, 12 34, 52 22" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                </svg>
              </span>
              thought.
            </h2>
            <p class="d4s3-p">It followed him into every branch, every meal, every silence.</p>
          </div>

          <div class="d4s3-note">
            <div class="hand" style="font-size:33px; transform:rotate(-3deg);">feels like a boulder</div>
            <svg width="78" height="72" viewBox="0 0 78 72" fill="none" style="display:block; margin:4px 0 0 112px;">
              <path d="M22 6 C28 28, 42 46, 56 62" stroke="#C8E64C" stroke-width="3.8" stroke-linecap="round"/>
              <path d="M40 58 L58 64 L57 46" stroke="#C8E64C" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.68);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>03 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 4 — Full-Bleed Deep Pine Wide Canopy (The Burnout Trap: Floating Notification Dots)
    s4 = base_shell(
        """
        .d4s4 { background: #122B24; color: #F7F8F5; }
        .d4s4-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 72%;
        }
        .d4s4-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.92) 34%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.40) 100%);
        }
        .d4s4-copy {
          position: relative; z-index: 6;
          padding: 94px 88px 0 88px;
        }
        .d4s4-lead {
          font-family: 'Inter', sans-serif;
          font-size: 27px; font-weight: 700; color: #C8E64C; margin-bottom: 12px;
        }
        .d4s4-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 66px; font-weight: 800; line-height: 1.02; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .d4s4-pill {
          display: inline-block; margin-top: 24px;
          background: #C8E64C; color: #122B24;
          padding: 13px 24px; border-radius: 12px;
          font-family: 'Inter Display', sans-serif; font-size: 26px; font-weight: 900;
          box-shadow: 0 12px 26px rgba(0,0,0,0.34);
        }
        .d4s4-note {
          position: absolute; right: 186px; top: 572px; z-index: 8;
          color: #C8E64C; text-align: right;
        }
        """,
        f"""
        <div class="slide d4s4">
          <img class="d4s4-art" src="{uris['s4']}" alt="" />
          <div class="d4s4-grad"></div>

          <div class="d4s4-copy">
            <p class="d4s4-lead">Look around the rest of the jungle.</p>
            <h2 class="d4s4-h">Half-built nests. Half-peeled fruit.<br>Half-finished arguments.</h2>
            <div class="d4s4-pill">None of them look busy. Yet every single one is mentally fried.</div>
          </div>

          <div class="d4s4-note">
            <div class="hand" style="font-size:33px; transform:rotate(2deg);">silent mental alarms</div>
            <svg width="64" height="58" viewBox="0 0 64 58" fill="none" style="margin-left:auto; margin-right:52px; display:block;">
              <path d="M44 6 C34 24, 22 38, 12 48" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M26 49 L10 49 L14 33" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.68);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>04 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 5 — Light Graph Paper + Bluma Zeigarnik Two-Doors Editorial Spread
    s5 = base_shell(
        """
        .d4s5 { padding: 90px 88px 116px 88px; display: flex; flex-direction: column; justify-content: space-between; }
        .d4s5-kicker {
          font-family: 'DkgHandwriting', cursive; font-size: 35px; color: #122B24;
          transform: rotate(-1.5deg); display: inline-block; margin-bottom: 16px;
        }
        .d4s5-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 54px; font-weight: 800; line-height: 1.09; letter-spacing: -0.025em;
          color: #122B24;
        }
        .doors-frame {
          position: relative;
          margin: 12px 0;
          background: #FFFFFF;
          border: 2.8px solid #122B24;
          border-radius: 18px;
          padding: 16px;
          box-shadow: 12px 12px 0px rgba(18,43,36,0.12);
        }
        .doors-img-wrap {
          position: relative;
          width: 100%;
          aspect-ratio: 3 / 2;
          overflow: hidden;
          border-radius: 10px;
          background: #FBFBF9;
        }
        .doors-img-wrap img {
          width: 100%; height: 100%; object-fit: cover;
        }
        .door-badge-l {
          position: absolute; left: 16%; top: 18px;
          background: #F7F8F5; color: #4A5B54;
          border: 2px solid #8F9C94;
          padding: 5px 14px; border-radius: 8px;
          font-family: 'DM Mono', monospace; font-size: 14px; font-weight: 700; letter-spacing: 0.1em;
        }
        .door-badge-r {
          position: absolute; right: 15%; top: 18px;
          background: #122B24; color: #C8E64C;
          border: 2px solid #122B24;
          padding: 5px 14px; border-radius: 8px;
          font-family: 'DM Mono', monospace; font-size: 14px; font-weight: 700; letter-spacing: 0.1em;
          box-shadow: 4px 4px 0px #C8E64C;
        }
        .d4s5-bottom {
          font-family: 'Inter Display', sans-serif;
          font-size: 32px; font-weight: 800; line-height: 1.32; letter-spacing: -0.022em;
          color: #122B24;
        }
        """,
        f"""
        <div class="slide graph-paper d4s5">
          <div>
            <div class="d4s5-kicker">psychologist Bluma Zeigarnik noticed it in a caf&eacute;:</div>
            <h2 class="d4s5-h">Waiters remembered unpaid orders word for word.<br>The second the bill was paid, <span class="marker">they forgot.</span></h2>
          </div>

          <div class="doors-frame">
            <div class="doors-img-wrap">
              <img src="{uris['s5']}" alt="" />
              <span class="door-badge-l">PAID &middot; ARCHIVED</span>
              <span class="door-badge-r">OPEN &middot; ALARM ON</span>
            </div>
          </div>

          <p class="d4s5-bottom">Your brain archives closed doors,<br>and puts <span class="marker">loud alarms on open ones.</span></p>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>05 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 6 — cde678cc Tactile Browser Tabs & Draining Mental Battery Collage (All 12 Tabs Visible!)
    s6 = base_shell(
        """
        .d4s6 { padding: 90px 88px 118px 88px; display: flex; flex-direction: column; justify-content: space-between; }
        .d4s6-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 62px; font-weight: 800; line-height: 1.04; letter-spacing: -0.025em;
          color: #122B24;
        }
        .tabs-stage {
          position: relative;
          height: 576px;
          margin: 4px -6px;
        }
        /* Browser Window Cutout — sits cleanly below top-right sticker so all 12 tabs stay visible */
        .browser-win {
          position: absolute; left: 10px; right: 10px; top: 104px;
          height: 364px;
          background: #122B24;
          border: 3.5px solid #0B1B16;
          border-radius: 22px;
          box-shadow: 14px 14px 0px #C8E64C;
          transform: rotate(-1.1deg);
          overflow: hidden;
          display: flex; flex-direction: column;
          z-index: 4;
        }
        .tab-bar {
          background: #0B1B16;
          padding: 14px 14px 0 14px;
          display: flex; align-items: flex-end; gap: 5px;
          border-bottom: 2px solid #1E4137;
        }
        .b-tab {
          flex: 1;
          min-width: 0;
          height: 44px;
          background: #19382F;
          border-radius: 10px 10px 0 0;
          border: 1.5px solid #2A5448;
          border-bottom: none;
          padding: 0 7px;
          display: flex; align-items: center; gap: 5px;
          overflow: hidden;
        }
        .b-tab-active {
          background: #C8E64C;
          border-color: #C8E64C;
        }
        .tab-dot {
          width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
          background: #C8E64C;
        }
        .tab-dot-red { background: #FF5A4E; }
        .tab-lbl {
          font-family: 'DM Mono', monospace; font-size: 11px; font-weight: 700;
          color: rgba(247,248,245,0.84); white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        }
        .browser-body {
          flex: 1;
          padding: 32px 36px 28px 36px;
          display: flex; flex-direction: column; justify-content: space-between;
          color: #F7F8F5;
        }
        .batt-top {
          display: flex; align-items: baseline; justify-content: space-between;
        }
        .batt-kicker {
          font-family: 'DM Mono', monospace; font-size: 16px; font-weight: 700;
          letter-spacing: 0.14em; color: #8F9C94;
        }
        .batt-pct {
          font-family: 'Inter Display', sans-serif; font-size: 56px; font-weight: 900;
          letter-spacing: -0.04em; color: #FF5A4E; line-height: 1;
        }
        .batt-shell {
          display: flex; align-items: center; gap: 10px; margin-top: 10px;
        }
        .batt-track {
          flex: 1; height: 54px; border-radius: 14px;
          background: #0B1B16; border: 3px solid rgba(247,248,245,0.28);
          padding: 6px; display: flex; gap: 6px;
        }
        .batt-seg-red {
          width: 14%; height: 100%; border-radius: 7px;
          background: linear-gradient(90deg, #FF4D42, #FF8A3D);
          box-shadow: 0 0 18px rgba(255,90,78,0.55);
        }
        .batt-seg-dim {
          flex: 1; height: 100%; border-radius: 7px;
          background: repeating-linear-gradient(90deg, rgba(247,248,245,0.06) 0 18px, transparent 18px 26px);
        }
        .batt-cap {
          width: 12px; height: 26px; border-radius: 0 6px 6px 0;
          background: rgba(247,248,245,0.35);
        }
        .batt-warn {
          margin-top: 14px;
          font-family: 'DM Mono', monospace; font-size: 16px; font-weight: 700;
          letter-spacing: 0.08em; color: #C8E64C;
        }
        .sticker-2am {
          position: absolute; right: 6px; top: -4px;
          width: 342px; background: #FFFFFF;
          border: 2.8px solid #122B24; border-radius: 14px;
          padding: 13px 18px;
          box-shadow: 9px 9px 0px rgba(18,43,36,0.16);
          transform: rotate(2.0deg);
          z-index: 8;
        }
        .sticker-5tasks {
          position: absolute; left: 26px; bottom: 0px;
          width: 486px; background: #C8E64C; color: #122B24;
          border: 2.8px solid #122B24; border-radius: 14px;
          padding: 14px 20px;
          box-shadow: 10px 10px 0px #122B24;
          transform: rotate(1.4deg);
          z-index: 9;
        }
        .d4s6-bottom {
          font-family: 'Inter Display', sans-serif;
          font-size: 32px; font-weight: 800; line-height: 1.32; letter-spacing: -0.022em;
          color: #122B24;
        }
        """,
        """
        <div class="slide graph-paper d4s6">
          <div>
            <div class="hand" style="font-size:34px; color:#122B24; margin-bottom:10px;">now look inside your head at 2 AM &darr;</div>
            <h2 class="d4s6-h">Why five <span class="marker">&ldquo;almost done&rdquo;</span> tasks<br>drain your battery faster.</h2>
          </div>

          <div class="tabs-stage">
            <!-- Top-right floating cutout sticker cleanly above tab bar -->
            <div class="sticker-2am">
              <div style="font-family:'DM Mono',monospace; font-size:13px; font-weight:700; letter-spacing:0.1em; color:#5A6C64;">2:00 AM HAUNTING</div>
              <div style="font-family:'Inter Display',sans-serif; font-size:21px; font-weight:900; color:#122B24; margin-top:3px; line-height:1.18;">One unreplied text ruins your sleep.</div>
            </div>

            <!-- Crowded 12-Tab Browser Frame -->
            <div class="browser-win">
              <div class="tab-bar">
                <div class="b-tab b-tab-active"><span class="tab-dot tab-dot-red"></span><span class="tab-lbl" style="color:#122B24;">Text</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">Draft</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">Reply</span></div>
                <div class="b-tab"><span class="tab-dot tab-dot-red"></span><span class="tab-lbl">Bill</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">Call</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">Deck</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">Task</span></div>
                <div class="b-tab"><span class="tab-dot tab-dot-red"></span><span class="tab-lbl">Mail</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">Idea</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">Form</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">Note</span></div>
                <div class="b-tab"><span class="tab-dot"></span><span class="tab-lbl">12</span></div>
              </div>
              <div class="browser-body">
                <div class="batt-top">
                  <span class="batt-kicker">MENTAL BATTERY &middot; 12 HALF-OPEN TABS</span>
                  <span class="batt-pct">12%</span>
                </div>
                <div class="batt-shell">
                  <div class="batt-track">
                    <div class="batt-seg-red"></div>
                    <div class="batt-seg-dim"></div>
                  </div>
                  <div class="batt-cap"></div>
                </div>
                <div class="batt-warn">&#9888; BACKGROUND DRAIN: CLIFFHANGERS &amp; UNFINISHED LOOPS</div>
              </div>
            </div>

            <!-- Bottom-left lime cutout sticker -->
            <div class="sticker-5tasks">
              <div style="font-family:'DM Mono',monospace; font-size:13px; font-weight:700; letter-spacing:0.1em; color:#122B24;">THE ZEIGARNIK EFFECT</div>
              <div style="font-family:'Inter Display',sans-serif; font-size:22px; font-weight:900; color:#122B24; margin-top:4px; line-height:1.2;">5 half-done tasks drain more battery than 1 massive project you actually finished.</div>
            </div>
          </div>

          <p class="d4s6-bottom">Finished work rests quietly.<br><span class="marker">Open loops burn battery all night.</span></p>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>06 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 7 — Light Warm Off-White Canvas Closer (Checkmark Box + Peaceful Sleeping Monkey)
    s7 = base_shell(
        """
        .d4s7 { background: #F7F8F5; color: #122B24; }
        .d4s7-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 62%;
        }
        .d4s7-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(247,248,245,0.98) 0%, rgba(247,248,245,0.92) 34%, rgba(247,248,245,0.0) 47%, rgba(247,248,245,0.0) 100%);
        }
        .d4s7-copy {
          position: relative; z-index: 6;
          padding: 94px 88px 0 88px;
        }
        .d4s7-hand-top {
          font-size: 36px; color: #122B24; transform: rotate(-1.5deg); display: inline-block; margin-bottom: 20px;
        }
        .d4s7-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 72px; font-weight: 800; line-height: 1.01; letter-spacing: -0.025em;
          color: #122B24;
        }
        .d4s7-body {
          margin-top: 24px;
          font-family: 'Inter', sans-serif;
          font-size: 29px; font-weight: 500; line-height: 1.42; color: #2D453E;
          max-width: 840px;
        }
        .d4s7-body strong { color: #122B24; font-weight: 800; }
        .d4s7-note {
          position: absolute; right: 88px; top: 586px; z-index: 8;
          color: #122B24; text-align: right;
        }
        """,
        f"""
        <div class="slide d4s7">
          <img class="d4s7-art" src="{uris['s7']}" alt="" />
          <div class="d4s7-grad"></div>

          <div class="d4s7-copy">
            <div class="hand d4s7-hand-top">the 60-second fix before bed:</div>
            <h2 class="d4s7-h">Clarity isn&rsquo;t doing more.<br>It&rsquo;s <span class="marker">closing the loops.</span></h2>
            <p class="d4s7-body">You don&rsquo;t have to finish everything tonight to shut the alarm off. Just write down the exact next step, and your brain finally believes <strong>the loop is handled.</strong></p>
          </div>

          <div class="d4s7-note">
            <div class="hand" style="font-size:33px; transform:rotate(2deg);">write the next step</div>
            <svg width="96" height="54" viewBox="0 0 96 54" fill="none" style="margin-left:auto; margin-right:64px; display:block;">
              <path d="M84 6 C62 24, 38 36, 12 42" stroke="#122B24" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M26 48 L10 42 L21 30" stroke="#122B24" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.62);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>07 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 8 — Dedicated Like / Save / Share / Follow CTA (Contextual to Day 4, Zero Em-Dashes)
    s8 = build_slide8_cta(
        cta_kicker="before your brain drags 12 open tabs to bed tonight...",
        cta_share_copy="Send to a friend who's mentally fried at 2 AM.",
        headline_line1="Close one loop",
        headline_accent="before you sleep.",
        total_slides=8,
    )

    return [s1, s2, s3, s4, s5, s6, s7, s8]


def build_day5_w53_slides(art_dir: Path) -> list[str]:
    """Day 5 (2026-w53-05-ai-data-moat-myth): Complete 8-slide Version 2 Editorial Fable. Zero em-dashes."""
    uris = {f"s{i}": b64_uri(art_dir / f"s{i}.jpg") for i in (1, 2, 3, 4, 5, 7)}

    # Slide 1 — Dark Deep Pine Hero Cover (Elder Scroll Cave vs Young Monkey with Glowing Compass)
    s1 = base_shell(
        """
        .d5s1 { background: #122B24; color: #F7F8F5; }
        .d5s1-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 72%;
        }
        .d5s1-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.92) 36%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.42) 100%);
        }
        .d5s1-copy {
          position: relative; z-index: 6;
          padding: 92px 88px 0 88px;
        }
        .d5s1-lead {
          font-family: 'Inter', sans-serif;
          font-size: 27px; font-weight: 600; color: rgba(247,248,245,0.82);
          margin-bottom: 12px;
        }
        .d5s1-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 76px; font-weight: 800; line-height: 0.99; letter-spacing: -0.028em;
          color: #F7F8F5;
        }
        .d5s1-sub {
          margin-top: 20px;
          font-family: 'Inter', sans-serif;
          font-size: 29px; font-weight: 500; line-height: 1.40; color: rgba(247,248,245,0.88);
          max-width: 820px;
        }
        .d5s1-sub strong { color: #C8E64C; font-weight: 800; }
        .d5s1-swipe {
          margin-top: 18px;
          font-family: 'Inter Display', sans-serif;
          font-size: 25px; font-weight: 800; color: #C8E64C;
        }
        .d5s1-note {
          position: absolute; right: 54px; top: 626px; z-index: 9;
          text-align: right; color: #C8E64C;
        }
        """,
        f"""
        <div class="slide d5s1">
          <img class="d5s1-art" src="{uris['s1']}" alt="" />
          <div class="d5s1-grad"></div>

          <div class="d5s1-copy">
            <p class="d5s1-lead">An elder monkey guards a cave stacked with ten years of scrolls.</p>
            <h1 class="d5s1-h">&ldquo;Look at my pile.&rdquo;<br>Then a young monkey walks past <span class="marker">empty-handed.</span></h1>
            <p class="d5s1-sub"><strong>And takes his whole crowd in a weekend.</strong></p>
            <div class="d5s1-swipe">Swipe &rarr;</div>
          </div>

          <div class="d5s1-note">
            <div class="hand" style="font-size:33px; transform:rotate(2deg);">just one live compass</div>
            <svg width="58" height="62" viewBox="0 0 58 62" fill="none" style="margin-left:auto; margin-right:18px; display:block;">
              <path d="M22 4 C30 22, 34 38, 34 54" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M22 44 L34 56 L46 44" stroke="#C8E64C" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.72);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>01 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 2 — Light Graph Paper + Framed New Yorker Cartoon (The Old Law: Scroll Hoarders)
    s2 = base_shell(
        """
        .d5s2 { padding: 98px 92px 112px 92px; display: flex; flex-direction: column; justify-content: space-between; }
        .d5s2-hl {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 44px; font-weight: 800; line-height: 1.24; letter-spacing: -0.028em;
          display: inline;
        }
        .d5s2-prose {
          margin-top: 26px;
          font-family: 'EB Garamond', 'IBM Plex Serif', Georgia, serif;
          font-size: 35px; line-height: 1.38; color: #1A2F28;
          display: flex; flex-direction: column; gap: 16px;
        }
        .d5s2-prose strong { color: #122B24; font-weight: 700; }
        .d5-ny-frame {
          position: relative;
          margin-top: 16px;
          background: #FFFFFF;
          border: 2.5px solid #122B24;
          padding: 18px 20px 22px 20px;
          box-shadow: 0 12px 28px rgba(18,43,36,0.09);
        }
        .d5-ny-img-wrap {
          width: 100%;
          aspect-ratio: 3 / 2;
          overflow: hidden;
          background: #FBFBF9;
        }
        .d5-ny-img-wrap img {
          width: 100%; height: 100%; object-fit: cover;
        }
        .d5-ny-cap {
          margin-top: 14px;
          font-family: 'EB Garamond', Georgia, serif;
          font-style: italic; font-size: 27px; color: #122B24; text-align: center;
        }
        """,
        f"""
        <div class="slide graph-paper d5s2">
          <div>
            <div><span class="d5s2-hl marker">The old law: hoard the biggest pile.</span></div>
            <div class="d5s2-prose">
              <p>For years, the jungle ran on one sacred rule: whoever hoards the most old maps wins.</p>
              <p>Every monkey spent seasons stuffing caves with bark and notes, calling it an <strong>&ldquo;unbreakable fortress.&rdquo;</strong></p>
            </div>
          </div>

          <div class="d5-ny-frame">
            <div class="d5-ny-img-wrap">
              <img src="{uris['s2']}" alt="" />
            </div>
            <div class="d5-ny-cap">&ldquo;Quick, check if his scroll pile is taller than mine.&rdquo;</div>
          </div>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>02 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 3 — Full-Bleed Deep Pine Overhead Contour Map (The Overnight Shift + Map Callouts)
    s3 = base_shell(
        """
        .d5s3 { background: #122B24; color: #F7F8F5; }
        .d5s3-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .d5s3-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.90) 35%, rgba(18,43,36,0.0) 49%, rgba(18,43,36,0.0) 82%, rgba(18,43,36,0.68) 100%);
        }
        .d5s3-copy {
          position: relative; z-index: 6;
          padding: 94px 88px 0 88px;
        }
        .d5s3-kicker {
          font-family: 'DkgHandwriting', cursive; font-size: 38px; color: #C8E64C;
          transform: rotate(-1.5deg); display: inline-block; margin-bottom: 12px;
        }
        .d5s3-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 66px; font-weight: 800; line-height: 1.02; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .circle-stop {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 24px 0 18px;
        }
        .circle-stop svg {
          position: absolute; left: -16px; top: -10px; width: calc(100% + 36px); height: calc(100% + 24px);
          pointer-events: none;
        }
        .d5s3-p {
          margin-top: 22px;
          font-family: 'Inter', sans-serif;
          font-size: 29px; line-height: 1.42; color: rgba(247,248,245,0.90);
          max-width: 850px;
        }
        .d5s3-chip {
          position: absolute; z-index: 9;
          background: rgba(18, 43, 36, 0.92);
          border: 2.2px solid #C8E64C;
          color: #C8E64C;
          padding: 7px 16px; border-radius: 10px;
          font-family: 'DkgHandwriting', cursive; font-size: 29px;
        }
        """,
        f"""
        <div class="slide d5s3">
          <img class="d5s3-art" src="{uris['s3']}" alt="" />
          <div class="d5s3-grad"></div>

          <div class="d5s3-copy">
            <div class="d5s3-kicker">then the sky cleared.</div>
            <h2 class="d5s3-h">
              His cave didn&rsquo;t lose a single page.<br>
              It just
              <span class="circle-stop">stopped mattering.
                <svg viewBox="0 0 500 96" fill="none" preserveAspectRatio="none">
                  <path d="M18 54 C12 16, 180 6, 368 12 C486 16, 496 54, 474 74 C412 92, 88 92, 26 68 C8 58, 12 34, 66 22" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                </svg>
              </span>
            </h2>
            <p class="d5s3-p">Suddenly, any monkey in the forest could look up and read the whole terrain without ever opening a scroll.</p>
          </div>

          <div class="d5s3-chip" style="right:84px; top:514px; background:#C8E64C; color:#122B24; transform:rotate(2deg);">entire terrain lit clearly &darr;</div>
          <div class="d5s3-chip" style="left:82px; bottom:296px; transform:rotate(-2.5deg);">10 years of scrolls (tiny) &darr;</div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.86);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>03 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 4 — Full-Bleed Deep Pine Dramatic Close-Up (The Museum: Crumbling Scroll)
    s4 = base_shell(
        """
        .d5s4 { background: #122B24; color: #F7F8F5; }
        .d5s4-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 72%;
        }
        .d5s4-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.92) 34%, rgba(18,43,36,0.0) 50%, rgba(18,43,36,0.40) 100%);
        }
        .d5s4-copy {
          position: relative; z-index: 6;
          padding: 94px 88px 0 88px;
        }
        .d5s4-lead {
          font-family: 'Inter', sans-serif;
          font-size: 27px; font-weight: 700; color: #C8E64C; margin-bottom: 12px;
        }
        .d5s4-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 64px; font-weight: 800; line-height: 1.03; letter-spacing: -0.025em;
          color: #F7F8F5; max-width: 860px;
        }
        .d5s4-sub {
          margin-top: 18px;
          font-family: 'Inter', sans-serif;
          font-size: 29px; line-height: 1.40; color: rgba(247,248,245,0.86);
        }
        .d5s4-pill {
          display: inline-block; margin-top: 22px;
          background: #C8E64C; color: #122B24;
          padding: 13px 24px; border-radius: 12px;
          font-family: 'Inter Display', sans-serif; font-size: 25px; font-weight: 900;
          box-shadow: 0 12px 26px rgba(0,0,0,0.34);
        }
        """,
        f"""
        <div class="slide d5s4">
          <img class="d5s4-art" src="{uris['s4']}" alt="" />
          <div class="d5s4-grad"></div>

          <div class="d5s4-copy">
            <p class="d5s4-lead">Look inside the cave.</p>
            <h2 class="d5s4-h">Half his scrolls mapped rivers that dried up three summers ago.</h2>
            <p class="d5s4-sub">The other half were too messy to read.</p>
            <div class="d5s4-pill">He wasn&rsquo;t guarding a fortress. He was paying rent on a museum.</div>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.72);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>04 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 5 — Light Warm Parchment Storybook Poster (The Real Edge: Live Glowing Trail)
    s5 = base_shell(
        """
        .d5s5 { background: #F7F8F5; color: #122B24; }
        .d5s5-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 68%;
        }
        .d5s5-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(247,248,245,0.98) 0%, rgba(247,248,245,0.92) 30%, rgba(247,248,245,0.0) 44%, rgba(247,248,245,0.0) 100%);
        }
        .d5s5-copy {
          position: relative; z-index: 6;
          padding: 92px 88px 0 88px;
        }
        .d5s5-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 64px; font-weight: 800; line-height: 1.03; letter-spacing: -0.025em;
          color: #122B24;
        }
        .d5s5-p {
          margin-top: 20px;
          font-family: 'Inter', sans-serif;
          font-size: 28px; font-weight: 500; line-height: 1.42; color: #2D453E;
          max-width: 860px;
        }
        .d5s5-p strong { color: #122B24; font-weight: 800; }
        .d5s5-note {
          position: absolute; right: 112px; top: 446px; z-index: 8;
          color: #122B24; text-align: right;
        }
        .d5s5-chip {
          background: rgba(247, 248, 245, 0.92);
          padding: 4px 12px; border-radius: 6px; color: #122B24;
        }
        """,
        f"""
        <div class="slide d5s5">
          <img class="d5s5-art" src="{uris['s5']}" alt="" />
          <div class="d5s5-grad"></div>

          <div class="d5s5-copy">
            <h2 class="d5s5-h">He wasn&rsquo;t hoarding old maps.<br>He was <span class="marker">walking beside them.</span></h2>
            <p class="d5s5-p">Watching every stumble, every shortcut, every turn travelers took today, and redrawing the trail <strong>in real time.</strong></p>
          </div>

          <div class="d5s5-note">
            <div class="hand" style="font-size:33px; transform:rotate(2deg);">watching every shortcut live</div>
            <svg width="72" height="58" viewBox="0 0 72 58" fill="none" style="margin-left:auto; margin-right:64px; display:block;">
              <path d="M54 6 C40 22, 26 36, 14 48" stroke="#122B24" stroke-width="3.6" stroke-linecap="round"/>
              <path d="M28 49 L12 49 L16 33" stroke="#122B24" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini" style="color:#122B24;">
            <span class="d5s5-chip"><strong>@chalshubham</strong></span>
            <span class="d5s5-chip">05 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 6 — Light Graph Paper + Torn-Paper Side-by-Side Architecture Collage (Archive vs Live Workflow)
    s6 = base_shell(
        """
        .d5s6 { padding: 90px 88px 110px 88px; display: flex; flex-direction: column; justify-content: space-between; }
        .d5s6-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 62px; font-weight: 800; line-height: 1.04; letter-spacing: -0.025em;
          color: #122B24;
        }
        .moat-split-wrap {
          position: relative;
          height: 556px;
          margin: 12px -4px;
          display: grid;
          grid-template-columns: 1fr 1fr;
          border-radius: 22px;
          overflow: hidden;
          border: 3.5px solid #122B24;
          box-shadow: 14px 14px 0px rgba(18,43,36,0.16);
        }
        .moat-left {
          background: #E2E7E3;
          color: #2B3B34;
          padding: 36px 40px 34px 34px;
          display: flex; flex-direction: column; justify-content: space-between;
        }
        .moat-right {
          background: #122B24;
          color: #F7F8F5;
          padding: 36px 34px 34px 46px;
          display: flex; flex-direction: column; justify-content: space-between;
        }
        .moat-seam {
          position: absolute; left: 50%; top: 0; width: 32px; height: 556px;
          transform: translateX(-50%); z-index: 8; pointer-events: none;
        }
        .moat-tag {
          font-family: 'DM Mono', monospace; font-size: 14px; font-weight: 700;
          letter-spacing: 0.14em; text-transform: uppercase;
        }
        .moat-title {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 46px; font-weight: 800; line-height: 1.02; margin-top: 6px;
        }
        .moat-visual {
          height: 236px;
          display: flex; align-items: center; justify-content: center;
        }
        .moat-badge-gray {
          display: inline-block; align-self: flex-start;
          background: #C4CEC8; color: #1F3029;
          padding: 9px 16px; border-radius: 10px;
          font-family: 'DM Mono', monospace; font-size: 15px; font-weight: 700; letter-spacing: 0.08em;
        }
        .moat-badge-lime {
          display: inline-block; align-self: flex-start;
          background: #C8E64C; color: #122B24;
          padding: 9px 16px; border-radius: 10px;
          font-family: 'DM Mono', monospace; font-size: 15px; font-weight: 700; letter-spacing: 0.08em;
        }
        .moat-points {
          font-family: 'Inter', sans-serif; font-size: 19px; font-weight: 500; line-height: 1.38;
        }
        .d5s6-bottom {
          font-family: 'Inter Display', sans-serif;
          font-size: 31px; font-weight: 800; line-height: 1.32; letter-spacing: -0.022em;
          color: #122B24;
        }
        """,
        """
        <div class="slide graph-paper d5s6">
          <div>
            <div class="hand" style="font-size:34px; color:#122B24; margin-bottom:20px;">every AI founder still says: &ldquo;our data is our moat.&rdquo;</div>
            <h2 class="d5s6-h">A static database isn&rsquo;t a moat.<br>It&rsquo;s a <span class="marker">storage bill.</span></h2>
          </div>

          <div class="moat-split-wrap">
            <!-- Left: Static Archive -->
            <div class="moat-left">
              <div>
                <div class="moat-tag" style="color:#5A6C64;">OLD PLAYBOOK</div>
                <div class="moat-title">Archive</div>
              </div>

              <div class="moat-visual">
                <svg width="218" height="202" viewBox="0 0 218 202" fill="none">
                  <!-- Stacked dusty static database cylinders -->
                  <ellipse cx="105" cy="162" rx="76" ry="20" fill="#B2BEB7" stroke="#5A6C64" stroke-width="3"/>
                  <path d="M29 128 V162 C29 173 63 182 105 182 C147 182 181 173 181 162 V128" fill="#C6D0CA" stroke="#5A6C64" stroke-width="3"/>
                  <ellipse cx="105" cy="128" rx="76" ry="20" fill="#D4DDD7" stroke="#5A6C64" stroke-width="3"/>

                  <path d="M29 92 V126 C29 137 63 146 105 146 C147 146 181 137 181 126 V92" fill="#C6D0CA" stroke="#5A6C64" stroke-width="3"/>
                  <ellipse cx="105" cy="92" rx="76" ry="20" fill="#D4DDD7" stroke="#5A6C64" stroke-width="3"/>

                  <path d="M29 56 V90 C29 101 63 110 105 110 C147 110 181 101 181 90 V56" fill="#C6D0CA" stroke="#5A6C64" stroke-width="3"/>
                  <ellipse cx="105" cy="56" rx="76" ry="20" fill="#E6ECE8" stroke="#5A6C64" stroke-width="3"/>
                  <!-- Delicate cobweb on top-right shoulder -->
                  <g stroke="#6D7D75" stroke-width="1.6" stroke-linecap="round" opacity="0.78">
                    <line x1="196" y1="16" x2="148" y2="42"/>
                    <line x1="196" y1="16" x2="170" y2="58"/>
                    <line x1="196" y1="16" x2="196" y2="66"/>
                    <path d="M180 25 Q183 34 196 34" fill="none"/>
                    <path d="M164 34 Q173 46 196 50" fill="none"/>
                  </g>
                </svg>
              </div>

              <div>
                <p class="moat-points" style="margin-bottom:14px;">Off-the-shelf AI already reasons out of the box. Old rows decay quietly.</p>
                <span class="moat-badge-gray">STORAGE BILL</span>
              </div>
            </div>

            <!-- Jagged Torn-Paper Vertical Seam -->
            <svg class="moat-seam" viewBox="0 0 32 556" preserveAspectRatio="none">
              <path d="M11 0 L20 28 L9 58 L22 92 L10 126 L21 162 L9 198 L22 236 L10 274 L21 312 L9 352 L22 392 L10 432 L21 474 L9 514 L18 556 L25 556 L17 514 L27 474 L16 432 L28 392 L16 352 L27 312 L16 274 L28 236 L16 198 L27 162 L16 126 L28 92 L16 58 L26 28 L18 0 Z" fill="#F7F8F5"/>
            </svg>

            <!-- Right: Live Workflow Feedback Loop -->
            <div class="moat-right">
              <div>
                <div class="moat-tag" style="color:#C8E64C;">REAL AI MOAT</div>
                <div class="moat-title" style="color:#F7F8F5;">Live Workflow</div>
              </div>

              <div class="moat-visual">
                <svg width="268" height="218" viewBox="0 0 268 218" fill="none">
                  <defs>
                    <filter id="limeGlowLoop" x="-25%" y="-25%" width="150%" height="150%">
                      <feGaussianBlur stdDeviation="5" result="b"/>
                      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
                    </filter>
                  </defs>
                  <!-- Luminous circular feedback arcs -->
                  <path d="M134 26 A82 82 0 0 1 216 108" stroke="#C8E64C" stroke-width="5" stroke-linecap="round" filter="url(#limeGlowLoop)"/>
                  <polygon points="216,118 206,100 226,100" fill="#C8E64C"/>

                  <path d="M216 110 A82 82 0 0 1 134 192" stroke="#C8E64C" stroke-width="5" stroke-linecap="round" filter="url(#limeGlowLoop)"/>
                  <polygon points="124,192 142,182 142,202" fill="#C8E64C"/>

                  <path d="M132 192 A82 82 0 0 1 52 110" stroke="#C8E64C" stroke-width="5" stroke-linecap="round" filter="url(#limeGlowLoop)"/>
                  <polygon points="52,100 42,118 62,118" fill="#C8E64C"/>

                  <path d="M52 108 A82 82 0 0 1 132 26" stroke="#C8E64C" stroke-width="5" stroke-linecap="round" filter="url(#limeGlowLoop)"/>
                  <polygon points="142,26 124,16 124,36" fill="#C8E64C"/>

                  <!-- 4 Crisp Node Pills -->
                  <rect x="86" y="8" width="96" height="32" rx="8" fill="#1A3B31" stroke="#C8E64C" stroke-width="2"/>
                  <text x="134" y="29" text-anchor="middle" fill="#F7F8F5" font-family="DM Mono, monospace" font-size="13" font-weight="700">ACTION</text>

                  <rect x="172" y="92" width="90" height="32" rx="8" fill="#1A3B31" stroke="#C8E64C" stroke-width="2"/>
                  <text x="217" y="113" text-anchor="middle" fill="#F7F8F5" font-family="DM Mono, monospace" font-size="13" font-weight="700">CONTEXT</text>

                  <rect x="86" y="176" width="96" height="32" rx="8" fill="#C8E64C"/>
                  <text x="134" y="197" text-anchor="middle" fill="#122B24" font-family="DM Mono, monospace" font-size="13" font-weight="700">SHARPER</text>

                  <rect x="6" y="92" width="90" height="32" rx="8" fill="#1A3B31" stroke="#C8E64C" stroke-width="2"/>
                  <text x="51" y="113" text-anchor="middle" fill="#F7F8F5" font-family="DM Mono, monospace" font-size="13" font-weight="700">HABIT</text>

                  <!-- Center core spark -->
                  <circle cx="134" cy="109" r="24" fill="rgba(200,230,76,0.14)" stroke="#C8E64C" stroke-width="2"/>
                  <text x="134" y="114" text-anchor="middle" fill="#C8E64C" font-family="Inter Display, sans-serif" font-size="16" font-weight="900">LIVE</text>
                </svg>
              </div>

              <div>
                <p class="moat-points" style="color:rgba(247,248,245,0.88); margin-bottom:14px;">Every user click sharpens the product in real time.</p>
                <span class="moat-badge-lime">COMPOUNDS DAILY</span>
              </div>
            </div>
          </div>

          <p class="d5s6-bottom">Real moats are live workflows where<br><span class="marker">every user action sharpens the product.</span></p>

          <div class="footer-mini" style="color:rgba(18,43,36,0.58);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>06 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 7 — Dark Deep Pine Minimalist Closer (Rearview Mirror -> Forward Glowing Arrow + Hand-Circled Reveal)
    s7 = base_shell(
        """
        .d5s7 { background: #122B24; color: #F7F8F5; }
        .d5s7-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 68%;
        }
        .d5s7-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.92) 39%, rgba(18,43,36,0.0) 54%, rgba(18,43,36,0.34) 100%);
        }
        .d5s7-copy {
          position: relative; z-index: 6;
          padding: 96px 88px 0 88px;
        }
        .d5s7-hand-top {
          font-size: 36px; color: #C8E64C; transform: rotate(-1.5deg); display: inline-block; margin-bottom: 14px;
        }
        .d5s7-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 68px; font-weight: 800; line-height: 1.02; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .circle-wheel {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 24px 0 18px;
        }
        .circle-wheel svg {
          position: absolute; left: -16px; top: -10px; width: calc(100% + 36px); height: calc(100% + 24px);
          pointer-events: none;
        }
        .d5s7-body {
          margin-top: 26px;
          font-family: 'Inter', sans-serif;
          font-size: 31px; line-height: 1.44; color: rgba(247,248,245,0.92);
          max-width: 840px;
        }
        .d5s7-body strong { color: #C8E64C; font-weight: 800; }
        .d5s7-mirror-lbl {
          position: absolute; left: 96px; top: 820px; z-index: 8; color: rgba(247,248,245,0.74);
        }
        .d5s7-arrow-lbl {
          position: absolute; right: 102px; top: 572px; z-index: 8; color: #C8E64C; text-align: right;
        }
        """,
        f"""
        <div class="slide d5s7">
          <img class="d5s7-art" src="{uris['s7']}" alt="" />
          <div class="d5s7-grad"></div>

          <div class="d5s7-copy">
            <div class="hand d5s7-hand-top">old data is a rearview mirror.</div>
            <h2 class="d5s7-h">
              Distribution, trust, and workflow<br>are the
              <span class="circle-wheel">steering wheel.
                <svg viewBox="0 0 430 96" fill="none" preserveAspectRatio="none">
                  <path d="M18 54 C12 16, 154 6, 316 12 C416 16, 426 54, 404 74 C352 92, 78 92, 24 68 C8 58, 12 34, 60 22" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                </svg>
              </span>
            </h2>
            <p class="d5s7-body">Stop bragging about how big your cave is.<br><strong>Ask who actually walks your trail.</strong></p>
          </div>

          <div class="d5s7-mirror-lbl">
            <div class="hand" style="font-size:29px; transform:rotate(-2deg);">old scrolls in the mirror</div>
            <svg width="56" height="54" viewBox="0 0 56 54" fill="none" style="display:block; margin:2px 0 0 54px;">
              <path d="M18 4 C22 20, 26 34, 30 46" stroke="rgba(247,248,245,0.72)" stroke-width="3" stroke-linecap="round"/>
              <path d="M19 39 L30 48 L38 36" stroke="rgba(247,248,245,0.72)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="d5s7-arrow-lbl">
            <div class="hand" style="font-size:33px; transform:rotate(2deg);">where the crowd walks &rarr;</div>
          </div>

          <div class="footer-mini" style="color:rgba(247,248,245,0.68);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>07 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 8 — Dedicated Like / Save / Share / Follow CTA (Contextual to Day 5, Zero Em-Dashes)
    s8 = build_slide8_cta(
        cta_kicker="next time a deck brags about its data moat...",
        cta_share_copy="Send to a founder or builder thinking about AI moats.",
        headline_line1="Keep this lens",
        headline_accent="in your pocket.",
        total_slides=8,
    )

    return [s1, s2, s3, s4, s5, s6, s7, s8]


def build_day6_w53_slides(art_dir: Path) -> list[str]:
    """Day 6 (2026-w53-06-razor-blade-lockin): Complete 8-slide V2 Editorial Fable with enlarged bold readability and zero em-dashes."""
    uris = {f"s{i}": b64_uri(art_dir / f"s{i}.jpg") for i in (1, 2, 3, 4, 5, 7)}

    # Slide 1 — Graph-Paper Magazine Cover + Left Bold Story Stack + Right Tilted Hero Cutout
    s1 = base_shell(
        """
        .d6s1 { padding: 82px 82px 0 82px; }
        .d6s1-lead {
          font-family: 'Inter', sans-serif;
          font-size: 33px; font-weight: 700; line-height: 1.3; color: #264239;
          margin-bottom: 14px; max-width: 900px;
        }
        .d6s1-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 92px; font-weight: 800; line-height: 0.96; letter-spacing: -0.03em;
          color: #122B24; max-width: 910px;
        }
        .d6s1-left {
          margin-top: 42px;
          width: 414px;
          display: flex; flex-direction: column; gap: 22px;
          position: relative; z-index: 8;
        }
        .d6s1-quote {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 42px; font-weight: 700; font-style: italic; line-height: 1.18;
          color: #122B24;
        }
        .d6s1-sub {
          font-family: 'Inter', sans-serif;
          font-size: 34px; font-weight: 600; line-height: 1.34; color: #233C34;
        }
        .d6s1-sub strong {
          color: #122B24; font-weight: 800;
          text-decoration: underline; text-decoration-color: #C8E64C; text-decoration-thickness: 5px;
          text-underline-offset: 5px;
        }
        .d6s1-swipe {
          align-self: flex-start;
          margin-top: 4px;
          background: #122B24; color: #C8E64C;
          padding: 12px 26px; border-radius: 999px;
          font-family: 'Inter Display', sans-serif;
          font-size: 27px; font-weight: 800; letter-spacing: -0.01em;
          box-shadow: 6px 6px 0px #C8E64C;
        }
        .d6s1-note {
          position: absolute;
          left: 82px; bottom: 204px;
          z-index: 12;
        }
        .d6s1-sticker {
          display: inline-block;
          background: #C8E64C; color: #122B24;
          border: 3px solid #122B24;
          box-shadow: 7px 7px 0px #122B24;
          padding: 8px 20px 14px 20px;
          border-radius: 14px;
          font-size: 43px;
          transform: rotate(-2.5deg);
        }
        .d6s1-cutout {
          position: absolute;
          right: 74px; bottom: 124px;
          width: 472px; height: 626px;
          border-radius: 26px;
          overflow: hidden;
          border: 4px solid #122B24;
          box-shadow: 16px 16px 0px #C8E64C;
          background: #F7F8F5;
          transform: rotate(1.3deg);
          z-index: 6;
        }
        .d6s1-cutout img {
          width: 100%; height: 100%;
          object-fit: cover; object-position: 50% 96%;
          transform: scale(1.48);
          transform-origin: 50% 96%;
        }
        .d6-footer {
          left: 82px; right: 82px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide graph-paper d6s1">
          <p class="d6s1-lead">A merchant monkey sells a gorgeous nutcracker for a single coin.</p>
          <h1 class="d6s1-h">The buyer smirks and<br><span class="marker">grabs it fast.</span></h1>

          <div class="d6s1-left">
            <p class="d6s1-quote">&ldquo;What a fool. He&rsquo;s practically giving it away.&rdquo;</p>
            <p class="d6s1-sub">He never checks the <strong>shape of the slot.</strong></p>
            <div class="d6s1-swipe">Swipe &rarr;</div>
          </div>

          <div class="d6s1-note">
            <span class="hand-bold d6s1-sticker">look at the slot</span>
            <svg width="318" height="114" viewBox="0 0 318 114" fill="none" style="display:block; margin: -4px 0 0 182px;">
              <path d="M10 90 C112 98, 224 68, 304 16" stroke="#122B24" stroke-width="5" stroke-linecap="round"/>
              <path d="M277 13 L307 14 L296 41" stroke="#122B24" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="d6s1-cutout">
            <img src="{uris['s1']}" alt="" />
          </div>

          <div class="footer-mini d6-footer" style="color:rgba(18,43,36,0.72);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>01 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 2 — Framed New Yorker Cartoon Panel on Graph Paper (Enlarged Story Prose)
    s2 = base_shell(
        """
        .d6s2 { padding: 86px 84px 112px 84px; display: flex; flex-direction: column; justify-content: space-between; }
        .d6s2-hl {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 50px; font-weight: 900; line-height: 1.22; letter-spacing: -0.028em;
          display: inline;
        }
        .d6s2-prose {
          margin-top: 28px;
          font-family: 'EB Garamond', 'IBM Plex Serif', Georgia, serif;
          font-size: 44px; font-weight: 500; line-height: 1.3; color: #162B24;
          display: flex; flex-direction: column; gap: 18px;
        }
        .d6s2-prose strong { color: #122B24; font-weight: 800; }
        .d6-ny-frame {
          position: relative;
          margin-top: 16px;
          background: #FFFFFF;
          border: 3px solid #122B24;
          border-radius: 14px;
          padding: 18px 20px 22px 20px;
          box-shadow: 12px 12px 0px rgba(18,43,36,0.14);
        }
        .d6-ny-img-wrap {
          width: 100%;
          aspect-ratio: 3 / 2;
          overflow: hidden;
          background: #FBFBF9;
          border-radius: 6px;
        }
        .d6-ny-img-wrap img {
          width: 100%; height: 100%; object-fit: cover;
        }
        .d6-ny-cap {
          margin-top: 16px;
          font-family: 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 700; font-size: 34px; color: #122B24; text-align: center;
        }
        .d6-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide graph-paper d6s2">
          <div>
            <div><span class="d6s2-hl marker">The first week feels like magic.</span></div>
            <div class="d6s2-prose">
              <p>Effortless cracks. Zero sore teeth. He brags to every monkey on his branch.</p>
              <p><strong>&ldquo;Greatest bargain in jungle history.&rdquo;</strong></p>
            </div>
          </div>

          <div class="d6-ny-frame">
            <div class="d6-ny-img-wrap">
              <img src="{uris['s2']}" alt="" />
            </div>
            <div class="d6-ny-cap">&ldquo;One coin! And the fool threw in a starter pack for free.&rdquo;</div>
          </div>

          <div class="footer-mini d6-footer" style="color:rgba(18,43,36,0.72);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>02 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 3 — Full-Bleed Deep Pine Editorial Zine + Hand-Circled Reveal (Round Walnuts vs Square Slot)
    s3 = base_shell(
        """
        .d6s3 { background: #122B24; color: #F7F8F5; }
        .d6s3-art {
          position: absolute; left: 0; top: 48px; width: 1080px; height: 1302px;
          object-fit: cover; object-position: center bottom;
        }
        .d6s3-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.99) 0%, rgba(18,43,36,0.92) 33%, rgba(18,43,36,0.0) 44%, rgba(18,43,36,0.58) 100%);
        }
        .d6s3-copy {
          position: relative; z-index: 6;
          padding: 82px 84px 0 84px;
        }
        .d6s3-kicker {
          font-size: 44px; color: #C8E64C;
          transform: rotate(-1.5deg); display: inline-block; margin-bottom: 20px;
        }
        .d6s3-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 78px; font-weight: 800; line-height: 1.01; letter-spacing: -0.026em;
          color: #F7F8F5;
        }
        .circle-sq {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 26px 0 18px;
        }
        .circle-sq svg {
          position: absolute; left: -16px; top: -10px; width: calc(100% + 36px); height: calc(100% + 24px);
          pointer-events: none;
        }
        .d6s3-p {
          margin-top: 24px;
          font-family: 'Inter', sans-serif;
          font-size: 35px; font-weight: 500; line-height: 1.38; color: rgba(247,248,245,0.94);
          max-width: 890px;
        }
        .d6s3-badge {
          position: absolute; right: 70px; top: 536px; z-index: 9;
          text-align: right;
        }
        .d6s3-chip {
          display: inline-block;
          background: #C8E64C; color: #122B24;
          border: 3px solid #122B24;
          padding: 8px 20px 15px 20px;
          border-radius: 12px;
          font-size: 40px;
          transform: rotate(2deg);
          box-shadow: 0 10px 24px rgba(0,0,0,0.35);
        }
        .d6-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d6s3">
          <img class="d6s3-art" src="{uris['s3']}" alt="" />
          <div class="d6s3-grad"></div>

          <div class="d6s3-copy">
            <div class="hand-bold d6s3-kicker">week 2: his starter pack runs out.</div>
            <h2 class="d6s3-h">
              Normal walnuts don&rsquo;t fit.<br>
              The jaws only take
              <span class="circle-sq">square nuts.
                <svg viewBox="0 0 430 98" fill="none" preserveAspectRatio="none">
                  <path d="M18 54 C12 16, 154 6, 316 12 C416 16, 426 54, 404 75 C352 93, 78 93, 24 69 C8 58, 12 34, 60 22" stroke="#C8E64C" stroke-width="5.5" stroke-linecap="round"/>
                </svg>
              </span>
            </h2>
            <p class="d6s3-p">He grabs round walnuts off the forest floor and squeezes. Not even close.</p>
          </div>

          <div class="d6s3-badge">
            <span class="hand-bold d6s3-chip">round nut won&rsquo;t fit!</span>
            <svg width="118" height="72" viewBox="0 0 118 72" fill="none" style="display:block; margin: 6px 96px 0 auto;">
              <path d="M108 6 C80 36, 48 52, 12 58" stroke="#C8E64C" stroke-width="4.8" stroke-linecap="round"/>
              <path d="M31 67 L10 58 L26 42" stroke="#C8E64C" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini d6-footer" style="color:rgba(247,248,245,0.84);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>03 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 4 — Dramatic Deep Pine Close-Up (The Tollbooth: Merchant + 10x Square Nuts Basket)
    s4 = base_shell(
        """
        .d6s4 { background: #122B24; color: #F7F8F5; }
        .d6s4-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 90%;
        }
        .d6s4-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.99) 0%, rgba(18,43,36,0.93) 38%, rgba(18,43,36,0.0) 53%, rgba(18,43,36,0.62) 100%);
        }
        .d6s4-copy {
          position: relative; z-index: 6;
          padding: 84px 84px 0 84px;
        }
        .d6s4-eyebrow {
          display: inline-block;
          background: rgba(200,230,76,0.16);
          border: 2px solid #C8E64C;
          color: #C8E64C;
          padding: 6px 16px; border-radius: 8px;
          font-family: 'DM Mono', monospace;
          font-size: 20px; font-weight: 700; letter-spacing: 0.12em;
          margin-bottom: 16px;
        }
        .d6s4-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 76px; font-weight: 800; line-height: 1.01; letter-spacing: -0.025em;
          color: #F7F8F5; max-width: 900px;
        }
        .d6s4-sub {
          margin-top: 22px;
          font-family: 'Inter', sans-serif;
          font-size: 35px; font-weight: 500; line-height: 1.38; color: rgba(247,248,245,0.94);
          max-width: 890px;
        }
        .d6s4-sub strong { color: #C8E64C; font-weight: 800; }
        .d6s4-price-tag {
          position: absolute;
          right: 74px; top: 556px;
          z-index: 9;
          text-align: center;
        }
        .d6s4-price-card {
          background: #C8E64C; color: #122B24;
          border: 3.5px solid #122B24;
          border-radius: 16px;
          padding: 12px 24px 14px 24px;
          transform: rotate(3deg);
          box-shadow: 0 14px 30px rgba(0,0,0,0.42);
        }
        .d6-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d6s4">
          <img class="d6s4-art" src="{uris['s4']}" alt="" />
          <div class="d6s4-grad"></div>

          <div class="d6s4-copy">
            <div class="d6s4-eyebrow">BACK AT THE STALL</div>
            <h2 class="d6s4-h">The merchant smiles and slides out a tiny basket.</h2>
            <p class="d6s4-sub">The price? <strong>Ten coins a handful.</strong><br>And nobody else in the forest grows them.</p>
          </div>

          <div class="d6s4-price-tag">
            <div class="d6s4-price-card">
              <div style="font-family:'DM Mono',monospace; font-size:16px; font-weight:700; letter-spacing:0.12em;">SQUARE REFILLS</div>
              <div style="font-family:'Inter Display',sans-serif; font-size:46px; font-weight:900; line-height:1.05; letter-spacing:-0.03em;">10x PRICE</div>
            </div>
            <svg width="78" height="106" viewBox="0 0 78 106" fill="none" style="display:block; margin: 6px auto 0 26px;">
              <path d="M52 6 C54 42, 42 74, 20 96" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
              <path d="M38 94 L17 98 L21 77" stroke="#C8E64C" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini d6-footer" style="color:rgba(247,248,245,0.86);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>04 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 5 — Warm Parchment Storybook Poster (The Leash: Dotted Trail Back to Stall)
    s5 = base_shell(
        """
        .d6s5 { background: #F7F8F5; color: #122B24; }
        .d6s5-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center 94%;
        }
        .d6s5-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(247,248,245,0.99) 0%, rgba(247,248,245,0.95) 34%, rgba(247,248,245,0.0) 47%, rgba(247,248,245,0.0) 100%);
        }
        .d6s5-copy {
          position: relative; z-index: 6;
          padding: 82px 84px 0 84px;
        }
        .d6s5-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 80px; font-weight: 800; line-height: 1.0; letter-spacing: -0.028em;
          color: #122B24;
        }
        .d6s5-p {
          margin-top: 22px;
          font-family: 'Inter', sans-serif;
          font-size: 34px; font-weight: 600; line-height: 1.42; color: #1E372F;
          max-width: 910px;
        }
        .d6s5-p strong {
          color: #122B24; font-weight: 800;
          background: rgba(200,230,76,0.52);
          padding: 2px 12px 4px 12px; border-radius: 8px;
          white-space: nowrap;
        }
        .d6s5-leash-note {
          position: absolute;
          right: 76px; bottom: 136px;
          z-index: 9;
        }
        .d6s5-leash-sticker {
          display: inline-block;
          background: #FFFFFF; color: #122B24;
          border: 3px solid #122B24;
          box-shadow: 8px 8px 0px #C8E64C;
          padding: 8px 20px 14px 20px;
          border-radius: 14px;
          font-size: 40px;
          transform: rotate(-1.8deg);
        }
        .d6s5-foot-chip {
          background: rgba(247, 248, 245, 0.94);
          border: 1.5px solid rgba(18,43,36,0.18);
          padding: 5px 14px; border-radius: 8px; color: #122B24;
        }
        .d6-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d6s5">
          <img class="d6s5-art" src="{uris['s5']}" alt="" />
          <div class="d6s5-grad"></div>

          <div class="d6s5-copy">
            <h2 class="d6s5-h">He never sold him a tool.<br>He sold him <span class="marker">a leash.</span></h2>
            <p class="d6s5-p">Throw it away? Too annoying, he is already used to it.<br>Every week, he walks back and <strong>pays the quiet tax.</strong></p>
          </div>

          <div class="d6s5-leash-note">
            <svg width="76" height="62" viewBox="0 0 76 62" fill="none" style="display:block; margin: 0 0 6px 210px;">
              <path d="M22 56 C26 38, 34 22, 46 8" stroke="#122B24" stroke-width="4.6" stroke-linecap="round"/>
              <path d="M27 14 L47 7 L47 28" stroke="#122B24" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span class="hand-bold d6s5-leash-sticker">tied to the stall every week</span>
          </div>

          <div class="footer-mini d6-footer" style="color:#122B24;">
            <span class="d6s5-foot-chip"><strong>@chalshubham</strong></span>
            <span class="d6s5-foot-chip">05 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 6 — Pure HTML/CSS/SVG Real-World Collage: Tiny ₹3,500 Printer Casting a Massive ₹2,800 Ink Shadow
    s6 = base_shell(
        """
        .d6s6 { padding: 80px 82px 110px 82px; display: flex; flex-direction: column; justify-content: space-between; }
        .d6s6-kicker {
          display: inline-block;
          font-size: 42px; color: #122B24;
          background: rgba(200,230,76,0.36);
          border: 2.2px solid #122B24;
          padding: 6px 18px 15px 18px;
          border-radius: 10px;
          transform: rotate(-1.2deg);
          margin-bottom: 20px;
        }
        .d6s6-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 74px; font-weight: 800; line-height: 1.03; letter-spacing: -0.026em;
          color: #122B24;
        }
        .price-sans {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 64px; font-weight: 900; letter-spacing: -0.03em;
        }
        .shadow-stage {
          position: relative;
          height: 530px;
          margin: 6px 0;
        }
        /* Left Day 1 Cheap Machine Card */
        .bait-card {
          position: absolute;
          left: 0; bottom: 22px;
          width: 344px;
          background: #FFFFFF;
          border: 3.5px solid #122B24;
          border-radius: 22px;
          padding: 24px 24px 22px 24px;
          box-shadow: 10px 10px 0px rgba(18,43,36,0.14);
          z-index: 6;
        }
        .bait-tag {
          font-family: 'DM Mono', monospace;
          font-size: 16px; font-weight: 700; letter-spacing: 0.12em;
          color: #4D635B;
        }
        .bait-price {
          font-family: 'Inter Display', sans-serif;
          font-size: 52px; font-weight: 900; letter-spacing: -0.03em;
          color: #122B24; line-height: 1.05; margin-top: 6px;
        }
        .bait-sub {
          font-family: 'Inter', sans-serif;
          font-size: 22px; font-weight: 600; line-height: 1.3;
          color: #2B433B; margin-top: 8px;
        }
        /* Right Massive Towering Ink Cartridge Tollbooth Monolith */
        .toll-monolith {
          position: absolute;
          right: 0; top: 12px;
          width: 504px; height: 498px;
          background: #122B24;
          color: #F7F8F5;
          border: 4px solid #122B24;
          border-radius: 24px;
          box-shadow: 14px 14px 0px #C8E64C;
          padding: 28px 30px 26px 30px;
          display: flex; flex-direction: column; justify-content: space-between;
          z-index: 5;
        }
        .toll-top {
          display: flex; align-items: center; justify-content: space-between;
        }
        .toll-tag {
          background: #C8E64C; color: #122B24;
          padding: 6px 14px; border-radius: 8px;
          font-family: 'DM Mono', monospace;
          font-size: 17px; font-weight: 700; letter-spacing: 0.1em;
        }
        .toll-big {
          font-family: 'Inter Display', sans-serif;
          font-size: 58px; font-weight: 900; letter-spacing: -0.035em;
          line-height: 1.02; color: #C8E64C; margin-top: 10px;
        }
        .toll-sub {
          font-family: 'Inter', sans-serif;
          font-size: 25px; font-weight: 600; line-height: 1.32;
          color: #F7F8F5; margin-top: 6px;
        }
        .ecosystem-pills {
          display: flex; flex-wrap: wrap; gap: 10px;
          margin-top: 10px;
        }
        .eco-pill {
          background: rgba(200,230,76,0.14);
          border: 2px solid #C8E64C;
          color: #F7F8F5;
          padding: 8px 15px; border-radius: 10px;
          font-family: 'Inter Display', sans-serif;
          font-size: 20px; font-weight: 800;
        }
        .d6s6-bottom {
          font-family: 'Inter Display', sans-serif;
          font-size: 35px; font-weight: 900; line-height: 1.32; letter-spacing: -0.024em;
          color: #122B24;
        }
        .d6-footer {
          left: 82px; right: 82px;
          font-size: 20px; font-weight: 700;
        }
        """,
        """
        <div class="slide graph-paper d6s6">
          <div>
            <div class="hand-bold d6s6-kicker">spot this trap on every shelf:</div>
            <h2 class="d6s6-h">A <span class="price-sans">₹3,500</span> printer.<br>With <span class="price-sans marker">₹2,800</span> ink cartridges.</h2>
          </div>

          <div class="shadow-stage">
            <!-- Diagonal Acid-Lime cast shadow beam connecting tiny printer to massive cartridge tower -->
            <svg width="916" height="530" viewBox="0 0 916 530" fill="none" style="position:absolute; inset:0; z-index:2; pointer-events:none;">
              <polygon points="276,216 422,20 500,498 276,488" fill="#C8E64C" opacity="0.55"/>
              <path d="M292 242 L406 60" stroke="#122B24" stroke-width="3" stroke-dasharray="9 9" opacity="0.55"/>
              <path d="M324 464 L408 480" stroke="#122B24" stroke-width="3" stroke-dasharray="9 9" opacity="0.55"/>
            </svg>

            <!-- Day 1 Cheap Hardware Bait -->
            <div class="bait-card">
              <div class="bait-tag">DAY 1 &middot; THE BAIT</div>
              <div style="margin: 16px 0 12px 0; display:flex; justify-content:center;">
                <svg width="196" height="128" viewBox="0 0 196 128" fill="none">
                  <rect x="44" y="10" width="108" height="36" rx="5" fill="#F7F8F5" stroke="#122B24" stroke-width="3.5"/>
                  <rect x="18" y="40" width="160" height="62" rx="14" fill="#E3EAE5" stroke="#122B24" stroke-width="3.5"/>
                  <rect x="34" y="56" width="84" height="12" rx="6" fill="#122B24"/>
                  <circle cx="152" cy="62" r="8" fill="#C8E64C" stroke="#122B24" stroke-width="2.5"/>
                  <rect x="48" y="88" width="100" height="30" rx="4" fill="#FFFFFF" stroke="#122B24" stroke-width="3.5"/>
                  <line x1="62" y1="100" x2="134" y2="100" stroke="#8F9C94" stroke-width="3" stroke-linecap="round"/>
                  <line x1="62" y1="109" x2="114" y2="109" stroke="#8F9C94" stroke-width="3" stroke-linecap="round"/>
                </svg>
              </div>
              <div class="bait-price">₹3,500</div>
              <div class="bait-sub">Sold at zero profit just to get onto your desk.</div>
            </div>

            <!-- Year 2-4 Towering Proprietary Refill Shadow -->
            <div class="toll-monolith">
              <div>
                <div class="toll-top">
                  <span class="toll-tag">YEARS 2, 3 &amp; 4 &middot; THE SHADOW</span>
                  <!-- Crisp ink cartridge icon -->
                  <svg width="56" height="64" viewBox="0 0 56 64" fill="none">
                    <rect x="8" y="6" width="40" height="44" rx="7" fill="#C8E64C" stroke="#F7F8F5" stroke-width="2.5"/>
                    <rect x="16" y="16" width="24" height="14" rx="3" fill="#122B24"/>
                    <rect x="18" y="50" width="20" height="9" rx="2" fill="#C8E64C"/>
                  </svg>
                </div>
                <div class="toll-big">₹2,800 &times; 10</div>
                <div class="toll-sub">Locked to chipped cartridges nobody else can sell you.</div>
              </div>

              <div>
                <div style="font-family:'DM Mono',monospace; font-size:16px; font-weight:700; letter-spacing:0.12em; color:#C8E64C; margin-bottom:6px;">SAME LOCK-IN PLAYBOOK:</div>
                <div class="ecosystem-pills">
                  <span class="eco-pill">Brand-only coffee pods</span>
                  <span class="eco-pill">Game consoles</span>
                  <span class="eco-pill">Cloud ecosystems</span>
                </div>
              </div>
            </div>
          </div>

          <p class="d6s6-bottom">Lose money on Day 1 to <span class="marker">own your wallet</span><br>for Years 2, 3, and 4.</p>

          <div class="footer-mini d6-footer" style="color:rgba(18,43,36,0.72);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>06 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 7 — Minimalist Deep Pine Closer (Square Nut in Bear Trap + Hand-Circled Reveal + Litmus Question)
    s7 = base_shell(
        """
        .d6s7 { background: #122B24; color: #F7F8F5; }
        .d6s7-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .d6s7-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.99) 0%, rgba(18,43,36,0.95) 45%, rgba(18,43,36,0.0) 60%, rgba(18,43,36,0.52) 100%);
        }
        .d6s7-copy {
          position: relative; z-index: 6;
          padding: 84px 84px 0 84px;
        }
        .d6s7-kicker {
          font-size: 44px; color: #C8E64C;
          transform: rotate(-1.5deg); display: inline-block; margin-bottom: 26px;
        }
        .d6s7-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 82px; font-weight: 800; line-height: 1.01; letter-spacing: -0.026em;
          color: #F7F8F5;
        }
        .circle-trap {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 32px 0 26px;
        }
        .circle-trap svg {
          position: absolute; left: -20px; top: -12px; width: calc(100% + 44px); height: calc(100% + 26px);
          pointer-events: none;
        }
        .d6s7-lead {
          margin-top: 24px;
          font-family: 'Inter', sans-serif;
          font-size: 34px; font-weight: 500; line-height: 1.38; color: rgba(247,248,245,0.92);
          max-width: 900px;
        }
        .d6s7-qbox {
          margin-top: 22px;
          background: rgba(12, 29, 24, 0.90);
          border: 2.5px solid rgba(200,230,76,0.55);
          border-left: 9px solid #C8E64C;
          border-radius: 16px;
          padding: 20px 28px;
          max-width: 912px;
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 43px; font-weight: 700; font-style: italic; line-height: 1.22;
          color: #F7F8F5;
          box-shadow: 0 14px 30px rgba(0,0,0,0.34);
        }
        .d6-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d6s7">
          <img class="d6s7-art" src="{uris['s7']}" alt="" />
          <div class="d6s7-grad"></div>

          <div class="d6s7-copy">
            <div class="hand-bold d6s7-kicker">strategy calls this:</div>
            <h2 class="d6s7-h">
              The
              <span class="circle-trap">Razor-and-Blade
                <svg viewBox="0 0 640 104" fill="none" preserveAspectRatio="none">
                  <path d="M18 58 C10 14, 218 5, 476 11 C616 15, 632 58, 602 80 C520 97, 108 97, 26 72 C8 62, 12 32, 64 19" stroke="#C8E64C" stroke-width="5.5" stroke-linecap="round"/>
                </svg>
              </span><br>
              Trap.
            </h2>
            <p class="d6s7-lead">Before you celebrate a shockingly cheap machine, ask one question:</p>
            <div class="d6s7-qbox">
              &ldquo;Am I buying a product, or signing up for a <span style="color:#C8E64C;">tollbooth?</span>&rdquo;
            </div>
          </div>

          <div class="footer-mini d6-footer" style="color:rgba(247,248,245,0.84);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>07 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 8 — Dedicated Like / Save / Share / Follow CTA (Enlarged Bold Readability, Zero Em-Dashes)
    s8 = build_slide8_cta(
        cta_kicker="before you buy that cheap machine...",
        cta_share_copy="Send to someone about to buy a 'cheap' printer or coffee maker.",
        headline_line1="Keep this filter",
        headline_accent="in your pocket.",
        total_slides=8,
        bold_readability=True,
    )

    return [s1, s2, s3, s4, s5, s6, s7, s8]


def build_day7_w53_slides(art_dir: Path) -> list[str]:
    """Day 7 (2026-w53-07-braess-paradox-traffic): Complete 8-slide V2 Editorial Fable with enlarged bold readability and zero em-dashes."""
    uris = {f"s{i}": b64_uri(art_dir / f"s{i}.jpg") for i in (1, 2, 3, 4, 5, 7)}

    # Slide 1 — Full-Bleed Deep Pine Hero Cover (Jammed Glowing Shortcut Bridge)
    s1 = base_shell(
        """
        .d7s1 { background: #122B24; color: #F7F8F5; }
        .d7s1-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .d7s1-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.99) 0%, rgba(18,43,36,0.94) 37%, rgba(18,43,36,0.0) 51%, rgba(18,43,36,0.64) 100%);
        }
        .d7s1-copy {
          position: relative; z-index: 6;
          padding: 82px 84px 0 84px;
        }
        .d7s1-lead {
          font-family: 'Inter', sans-serif;
          font-size: 32px; font-weight: 600; line-height: 1.32; color: rgba(247,248,245,0.88);
          margin-bottom: 16px; max-width: 900px;
        }
        .d7s1-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 80px; font-weight: 800; line-height: 0.99; letter-spacing: -0.028em;
          color: #F7F8F5; max-width: 916px;
        }
        .d7s1-sub {
          margin-top: 22px;
          font-family: 'Inter', sans-serif;
          font-size: 34px; font-weight: 600; line-height: 1.36; color: rgba(247,248,245,0.94);
          max-width: 870px;
        }
        .d7s1-sub strong { color: #C8E64C; font-weight: 800; }
        .d7s1-meta {
          margin-top: 22px;
          display: flex; align-items: center; justify-content: space-between;
        }
        .d7s1-swipe {
          display: inline-block;
          background: rgba(200,230,76,0.16);
          border: 2.5px solid #C8E64C;
          color: #C8E64C;
          padding: 10px 24px; border-radius: 999px;
          font-family: 'Inter Display', sans-serif;
          font-size: 26px; font-weight: 800;
        }
        .d7s1-note {
          position: absolute;
          right: 78px; top: 536px;
          z-index: 9;
          text-align: right;
        }
        .d7s1-chip {
          display: inline-block;
          background: #C8E64C; color: #122B24;
          border: 3px solid #122B24;
          padding: 8px 20px 15px 20px;
          border-radius: 14px;
          font-size: 40px;
          transform: rotate(2deg);
          box-shadow: 0 12px 26px rgba(0,0,0,0.38);
        }
        .d7-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d7s1">
          <img class="d7s1-art" src="{uris['s1']}" alt="" />
          <div class="d7s1-grad"></div>

          <div class="d7s1-copy">
            <p class="d7s1-lead">Every morning, the jungle jams on the way to the waterfall.</p>
            <h1 class="d7s1-h">So they build a shiny shortcut.<br>Traffic <span class="marker">gets worse.</span></h1>
            <p class="d7s1-sub">Everyone cheers on opening night. <strong>Nobody moves an inch the next morning.</strong></p>
            <div class="d7s1-meta">
              <span class="d7s1-swipe">Swipe &rarr;</span>
            </div>
          </div>

          <div class="d7s1-note">
            <span class="hand-bold d7s1-chip">the brand-new &ldquo;shortcut&rdquo;</span>
            <svg width="76" height="84" viewBox="0 0 76 84" fill="none" style="display:block; margin: 6px 56px 0 auto;">
              <path d="M48 6 C50 34, 40 58, 22 76" stroke="#C8E64C" stroke-width="4.8" stroke-linecap="round"/>
              <path d="M40 73 L19 78 L23 57" stroke="#C8E64C" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>

          <div class="footer-mini d7-footer" style="color:rgba(247,248,245,0.86);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>01 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 2 — Framed New Yorker Map Cartoon on Graph Paper (Before the "Fix": Two Smooth Outer Trails)
    s2 = base_shell(
        """
        .d7s2 { padding: 86px 84px 112px 84px; display: flex; flex-direction: column; justify-content: space-between; }
        .d7s2-hl {
          font-family: 'Inter Display', 'Inter', sans-serif;
          font-size: 48px; font-weight: 900; line-height: 1.22; letter-spacing: -0.028em;
          display: inline;
        }
        .d7s2-prose {
          margin-top: 26px;
          font-family: 'EB Garamond', 'IBM Plex Serif', Georgia, serif;
          font-size: 43px; font-weight: 500; line-height: 1.3; color: #162B24;
          display: flex; flex-direction: column; gap: 16px;
        }
        .d7s2-prose strong { color: #122B24; font-weight: 800; }
        .d7-ny-frame {
          position: relative;
          margin-top: 14px;
          background: #FFFFFF;
          border: 3px solid #122B24;
          border-radius: 14px;
          padding: 18px 20px 22px 20px;
          box-shadow: 12px 12px 0px rgba(18,43,36,0.14);
        }
        .d7-ny-img-wrap {
          width: 100%;
          aspect-ratio: 3 / 2;
          overflow: hidden;
          background: #FBFBF9;
          border-radius: 6px;
        }
        .d7-ny-img-wrap img {
          width: 100%; height: 100%; object-fit: cover;
        }
        .d7-ny-cap {
          margin-top: 16px;
          font-family: 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 700; font-size: 33px; color: #122B24; text-align: center;
        }
        .d7-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide graph-paper d7s2">
          <div>
            <div><span class="d7s2-hl marker">Before the fix: two boring trails.</span></div>
            <div class="d7s2-prose">
              <p>Monkeys split cleanly between two old paths. One was steep. One was muddy.</p>
              <p>Neither felt clever, <strong>but everyone reached the water before noon.</strong></p>
            </div>
          </div>

          <div class="d7-ny-frame">
            <div class="d7-ny-img-wrap">
              <img src="{uris['s2']}" alt="" />
            </div>
            <div class="d7-ny-cap">&ldquo;Steep rocks on the left, mud on the right, steady flow on both.&rdquo;</div>
          </div>

          <div class="footer-mini d7-footer" style="color:rgba(18,43,36,0.72);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>02 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 3 — Full-Bleed Deep Pine Zine + Hand-Circled Phrase + Quote Box (The "Smart" Monkey Echoes)
    s3 = base_shell(
        """
        .d7s3 { background: #122B24; color: #F7F8F5; }
        .d7s3-art {
          position: absolute; left: 0; top: 72px; width: 1080px; height: 1278px;
          object-fit: cover; object-position: center bottom;
        }
        .d7s3-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.99) 0%, rgba(18,43,36,0.94) 36%, rgba(18,43,36,0.0) 46%, rgba(18,43,36,0.58) 100%);
        }
        .d7s3-copy {
          position: relative; z-index: 6;
          padding: 78px 84px 0 84px;
        }
        .d7s3-kicker {
          font-size: 44px; color: #C8E64C;
          transform: rotate(-1.4deg); display: inline-block; margin-bottom: 30px;
        }
        .d7s3-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 76px; font-weight: 800; line-height: 1.01; letter-spacing: -0.026em;
          color: #F7F8F5;
        }
        .circle-smug {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 26px 0 20px;
        }
        .circle-smug svg {
          position: absolute; left: -16px; top: -10px; width: calc(100% + 36px); height: calc(100% + 24px);
          pointer-events: none;
        }
        .d7s3-qbox {
          margin-top: 24px;
          background: rgba(12, 29, 24, 0.90);
          border: 2.5px solid rgba(200,230,76,0.52);
          border-left: 9px solid #C8E64C;
          border-radius: 16px;
          padding: 18px 26px;
          max-width: 908px;
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 40px; font-weight: 700; font-style: italic; line-height: 1.2;
          color: #F7F8F5;
          box-shadow: 0 14px 28px rgba(0,0,0,0.34);
        }
        .d7-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d7s3">
          <img class="d7s3-art" src="{uris['s3']}" alt="" />
          <div class="d7s3-grad"></div>

          <div class="d7s3-copy">
            <div class="hand-bold d7s3-kicker">then the golden bridge opens.</div>
            <h2 class="d7s3-h">
              Every monkey wakes up with<br>
              the
              <span class="circle-smug">exact same
                <svg viewBox="0 0 390 98" fill="none" preserveAspectRatio="none">
                  <path d="M18 54 C12 16, 138 6, 286 12 C376 16, 386 54, 364 75 C318 93, 72 93, 22 69 C8 58, 12 34, 56 22" stroke="#C8E64C" stroke-width="5.5" stroke-linecap="round"/>
                </svg>
              </span>
              smug thought:
            </h2>
            <div class="d7s3-qbox">
              &ldquo;Let the suckers take the old trails. I&rsquo;ll jump the shortcut and beat everyone.&rdquo;
            </div>
          </div>

          <div class="footer-mini d7-footer" style="color:rgba(247,248,245,0.86);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>03 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 4 — Annotated Overhead Topographic Map (Empty Outer Trails vs 100% Jammed Center Rope)
    s4 = base_shell(
        """
        .d7s4 { background: #122B24; color: #F7F8F5; }
        .d7s4-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .d7s4-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.99) 0%, rgba(18,43,36,0.93) 36%, rgba(18,43,36,0.0) 48%, rgba(18,43,36,0.0) 82%, rgba(18,43,36,0.72) 100%);
        }
        .d7s4-copy {
          position: relative; z-index: 6;
          padding: 82px 84px 0 84px;
        }
        .d7s4-eyebrow {
          display: inline-block;
          background: rgba(200,230,76,0.16);
          border: 2px solid #C8E64C;
          color: #C8E64C;
          padding: 6px 16px; border-radius: 8px;
          font-family: 'DM Mono', monospace;
          font-size: 20px; font-weight: 700; letter-spacing: 0.12em;
          margin-bottom: 16px;
        }
        .d7s4-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 72px; font-weight: 800; line-height: 1.02; letter-spacing: -0.025em;
          color: #F7F8F5; max-width: 912px;
        }
        .d7s4-sub {
          margin-top: 20px;
          font-family: 'Inter', sans-serif;
          font-size: 33px; font-weight: 500; line-height: 1.38; color: rgba(247,248,245,0.94);
          max-width: 900px;
        }
        .d7s4-sub strong { color: #C8E64C; font-weight: 800; }
        .d7s4-chip-dark {
          position: absolute; z-index: 9;
          background: rgba(18, 43, 36, 0.94);
          border: 2.5px solid #C8E64C;
          color: #F7F8F5;
          padding: 8px 20px 24px 20px;
          border-radius: 12px;
          font-size: 36px;
          box-shadow: 0 10px 24px rgba(0,0,0,0.4);
        }
        .d7s4-chip-lime {
          position: absolute; z-index: 9;
          background: #C8E64C;
          border: 3px solid #122B24;
          color: #122B24;
          padding: 8px 20px 23px 20px;
          border-radius: 12px;
          font-size: 38px;
          box-shadow: 0 12px 28px rgba(0,0,0,0.42);
        }
        .d7-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d7s4">
          <img class="d7s4-art" src="{uris['s4']}" alt="" />
          <div class="d7s4-grad"></div>

          <div class="d7s4-copy">
            <div class="d7s4-eyebrow">THE PILE-UP</div>
            <h2 class="d7s4-h">When everyone thinks he&rsquo;s the exception, nobody takes the old trails.</h2>
            <p class="d7s4-sub">The entire jungle piles onto <strong>the exact same rope</strong> at the exact same second.</p>
          </div>

          <div class="hand-bold d7s4-chip-dark" style="left:64px; top:668px; transform:rotate(-2deg);">old trail: 0 monkeys &darr;</div>
          <div class="hand-bold d7s4-chip-lime" style="right:74px; top:522px; transform:rotate(2deg);">100% jammed here &swarr;</div>
          <div class="hand-bold d7s4-chip-dark" style="right:68px; bottom:180px; transform:rotate(1.8deg);">&uarr; right trail: empty</div>

          <div class="footer-mini d7-footer" style="color:rgba(247,248,245,0.88);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>04 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 5 — Warm Parchment Storybook Poster (The Paradox: Stuck Above Two Wide-Open Trails)
    s5 = base_shell(
        """
        .d7s5 { background: #F7F8F5; color: #122B24; }
        .d7s5-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
        }
        .d7s5-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(247,248,245,0.99) 0%, rgba(247,248,245,0.95) 36%, rgba(247,248,245,0.0) 48%, rgba(247,248,245,0.0) 100%);
        }
        .d7s5-copy {
          position: relative; z-index: 6;
          padding: 82px 84px 0 84px;
        }
        .d7s5-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 76px; font-weight: 800; line-height: 1.01; letter-spacing: -0.026em;
          color: #122B24;
        }
        .d7s5-p {
          margin-top: 22px;
          font-family: 'Inter', sans-serif;
          font-size: 34px; font-weight: 600; line-height: 1.4; color: #1E372F;
          max-width: 904px;
        }
        .d7s5-p strong {
          color: #122B24; font-weight: 800;
          background: rgba(200,230,76,0.52);
          padding: 2px 12px 4px 12px; border-radius: 8px;
          white-space: nowrap;
        }
        .d7s5-open-note {
          position: absolute;
          left: 50%; bottom: 132px;
          transform: translateX(-50%);
          z-index: 9;
          white-space: nowrap;
        }
        .d7s5-sticker {
          display: inline-block;
          background: #FFFFFF; color: #122B24;
          border: 3px solid #122B24;
          box-shadow: 8px 8px 0px #C8E64C;
          padding: 8px 22px 14px 22px;
          border-radius: 14px;
          font-size: 40px;
          transform: rotate(-1.2deg);
        }
        .d7s5-foot-chip {
          background: rgba(247, 248, 245, 0.94);
          border: 1.5px solid rgba(18,43,36,0.18);
          padding: 5px 14px; border-radius: 8px; color: #122B24;
        }
        .d7-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d7s5">
          <img class="d7s5-art" src="{uris['s5']}" alt="" />
          <div class="d7s5-grad"></div>

          <div class="d7s5-copy">
            <h2 class="d7s5-h">Every monkey made the<br><span class="marker">smartest move</span> for himself.</h2>
            <p class="d7s5-p">And accidentally ruined the trip for everyone.<br>Because the other monkeys are <strong>just as &ldquo;smart&rdquo; as you.</strong></p>
          </div>

          <div class="d7s5-open-note">
            <span class="hand-bold d7s5-sticker">&larr; both old trails sit wide open below &rarr;</span>
          </div>

          <div class="footer-mini d7-footer" style="color:#122B24;">
            <span class="d7s5-foot-chip"><strong>@chalshubham</strong></span>
            <span class="d7s5-foot-chip">05 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 6 — Pure HTML/CSS/SVG Real-World Before/After Network Diagram (Braess's Paradox + Seoul 6-Lane Highway)
    s6 = base_shell(
        """
        .d7s6 { padding: 80px 82px 110px 82px; display: flex; flex-direction: column; justify-content: space-between; }
        .d7s6-kicker {
          display: inline-block;
          font-size: 42px; color: #122B24;
          background: rgba(200,230,76,0.36);
          border: 2.2px solid #122B24;
          padding: 6px 18px 15px 18px;
          border-radius: 10px;
          transform: rotate(-1.2deg);
          margin-bottom: 20px;
        }
        .d7s6-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 74px; font-weight: 800; line-height: 1.02; letter-spacing: -0.026em;
          color: #122B24;
        }
        .braess-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 28px;
          margin: 10px 0;
        }
        .b-card-white {
          background: #FFFFFF;
          border: 3.5px solid #122B24;
          border-radius: 22px;
          padding: 26px 26px 24px 26px;
          box-shadow: 10px 10px 0px rgba(18,43,36,0.14);
          display: flex; flex-direction: column; justify-content: space-between;
          min-height: 518px;
        }
        .b-card-pine {
          background: #122B24;
          color: #F7F8F5;
          border: 3.5px solid #122B24;
          border-radius: 22px;
          padding: 26px 26px 24px 26px;
          box-shadow: 12px 12px 0px #C8E64C;
          display: flex; flex-direction: column; justify-content: space-between;
          min-height: 518px;
        }
        .b-tag-muted {
          display: inline-block; align-self: flex-start;
          background: #E4EBE6; color: #122B24;
          border: 2px solid #122B24;
          padding: 5px 13px; border-radius: 8px;
          font-family: 'DM Mono', monospace;
          font-size: 16px; font-weight: 700; letter-spacing: 0.08em;
        }
        .b-tag-lime {
          display: inline-block; align-self: flex-start;
          background: #C8E64C; color: #122B24;
          padding: 6px 14px; border-radius: 8px;
          font-family: 'DM Mono', monospace;
          font-size: 16px; font-weight: 700; letter-spacing: 0.08em;
        }
        .b-title {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 50px; font-weight: 800; line-height: 1.02; margin-top: 12px;
        }
        .b-desc {
          font-family: 'Inter', sans-serif;
          font-size: 23.5px; font-weight: 600; line-height: 1.34;
        }
        .d7s6-bottom {
          font-family: 'Inter Display', sans-serif;
          font-size: 33px; font-weight: 900; line-height: 1.34; letter-spacing: -0.024em;
          color: #122B24;
        }
        .d7-footer {
          left: 82px; right: 82px;
          font-size: 20px; font-weight: 700;
        }
        """,
        """
        <div class="slide graph-paper d7s6">
          <div>
            <div class="hand-bold d7s6-kicker">real cities hit this exact trap:</div>
            <h2 class="d7s6-h">Adding a new lane can<br>literally <span class="marker">slow a city down.</span></h2>
          </div>

          <div class="braess-grid">
            <!-- Left Card: Adding 1 Shortcut Creates Bottleneck -->
            <div class="b-card-white">
              <div>
                <span class="b-tag-muted">+1 SHORTCUT ADDED</span>
                <div class="b-title" style="color:#122B24;">Total Jam.</div>
              </div>

              <div style="display:flex; justify-content:center; margin: 10px 0;">
                <svg width="376" height="204" viewBox="0 0 376 204" fill="none">
                  <!-- Outer routes ghosted/abandoned -->
                  <path d="M36 102 L188 26 L340 102" stroke="#9AA8A0" stroke-width="4" stroke-dasharray="8 8"/>
                  <path d="M36 102 L188 178 L340 102" stroke="#9AA8A0" stroke-width="4" stroke-dasharray="8 8"/>
                  <!-- Selfish zig-zag shortcut jammed solid -->
                  <path d="M36 102 L188 26 L188 178 L340 102" stroke="#122B24" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
                  <line x1="188" y1="34" x2="188" y2="170" stroke="#C8E64C" stroke-width="5" stroke-dasharray="10 7"/>
                  <!-- Jammed dots on center link -->
                  <circle cx="188" cy="64" r="9" fill="#C8E64C" stroke="#122B24" stroke-width="3"/>
                  <circle cx="188" cy="90" r="9" fill="#C8E64C" stroke="#122B24" stroke-width="3"/>
                  <circle cx="188" cy="116" r="9" fill="#C8E64C" stroke="#122B24" stroke-width="3"/>
                  <circle cx="188" cy="142" r="9" fill="#C8E64C" stroke="#122B24" stroke-width="3"/>
                  <!-- Start & End nodes -->
                  <circle cx="36" cy="102" r="14" fill="#122B24"/>
                  <circle cx="340" cy="102" r="14" fill="#122B24"/>
                  <rect x="210" y="84" width="118" height="34" rx="8" fill="#122B24"/>
                  <text x="269" y="106" text-anchor="middle" fill="#C8E64C" font-family="DM Mono, monospace" font-size="15" font-weight="700">100% JAM</text>
                </svg>
              </div>

              <p class="b-desc" style="color:#263F36;">Dietrich Braess proved one &ldquo;fast&rdquo; middle link pulls every selfish driver into the same choke point.</p>
            </div>

            <!-- Right Card: Seoul Tore Down 6-Lane Highway -> Faster Flow -->
            <div class="b-card-pine">
              <div>
                <span class="b-tag-lime">SEOUL &middot; 6 LANES TORN DOWN</span>
                <div class="b-title" style="color:#C8E64C;">City Sped Up.</div>
              </div>

              <div style="display:flex; justify-content:center; margin: 10px 0;">
                <svg width="376" height="204" viewBox="0 0 376 204" fill="none">
                  <!-- Smooth parallel outer streams flowing fast -->
                  <path d="M36 62 C126 32, 250 32, 340 62" stroke="#C8E64C" stroke-width="7" stroke-linecap="round"/>
                  <polygon points="346,64 328,50 325,69" fill="#C8E64C"/>
                  <path d="M36 142 C126 172, 250 172, 340 142" stroke="#C8E64C" stroke-width="7" stroke-linecap="round"/>
                  <polygon points="346,140 325,135 328,154" fill="#C8E64C"/>

                  <!-- Torn-down middle highway crossed out -->
                  <line x1="72" y1="102" x2="304" y2="102" stroke="#5A7268" stroke-width="6" stroke-dasharray="10 10"/>
                  <g transform="translate(188, 102)">
                    <circle cx="0" cy="0" r="24" fill="#122B24" stroke="#C8E64C" stroke-width="3"/>
                    <path d="M-10 -10 L10 10 M10 -10 L-10 10" stroke="#C8E64C" stroke-width="4" stroke-linecap="round"/>
                  </g>
                </svg>
              </div>

              <p class="b-desc" style="color:rgba(247,248,245,0.92);">When Seoul demolished a 6-lane central highway, traffic spread back out and commute times dropped.</p>
            </div>
          </div>

          <p class="d7s6-bottom">Mathematicians call it <span class="marker">Braess&rsquo;s Paradox.</span><br>More lanes never help when everyone crowds one shortcut.</p>

          <div class="footer-mini d7-footer" style="color:rgba(18,43,36,0.72);">
            <span style="color:#122B24;"><strong>@chalshubham</strong></span>
            <span>06 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 7 — Minimalist Deep Pine Poetic Closer (One Calm Monkey on the Abandoned Outer Trail)
    s7 = base_shell(
        """
        .d7s7 { background: #122B24; color: #F7F8F5; }
        .d7s7-art {
          position: absolute; left: 0; top: 64px; width: 1080px; height: 1286px;
          object-fit: cover; object-position: center bottom;
        }
        .d7s7-grad {
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(18,43,36,0.99) 0%, rgba(18,43,36,0.94) 36%, rgba(18,43,36,0.0) 46%, rgba(18,43,36,0.58) 100%);
        }
        .d7s7-copy {
          position: relative; z-index: 6;
          padding: 80px 84px 0 84px;
        }
        .d7s7-kicker {
          font-size: 44px; color: #C8E64C;
          transform: rotate(-1.5deg); display: inline-block; margin-bottom: 32px;
        }
        .d7s7-h {
          font-family: 'EB Garamond', Georgia, serif;
          font-size: 76px; font-weight: 800; line-height: 1.03; letter-spacing: -0.026em;
          color: #F7F8F5;
        }
        .circle-aban {
          position: relative; display: inline-block; color: #C8E64C; padding: 0 30px 0 22px;
        }
        .circle-aban svg {
          position: absolute; left: -18px; top: -15px; width: calc(100% + 42px); height: calc(100% + 34px);
          pointer-events: none;
        }
        .d7s7-body {
          margin-top: 26px;
          font-family: 'Inter', sans-serif;
          font-size: 34px; font-weight: 500; line-height: 1.4; color: rgba(247,248,245,0.94);
          max-width: 900px;
        }
        .d7s7-body strong { color: #C8E64C; font-weight: 800; }
        .d7s7-jam-note {
          position: absolute;
          right: 74px; top: 544px;
          z-index: 9;
          text-align: right;
          color: #C8E64C;
        }
        .d7-footer {
          left: 84px; right: 84px;
          font-size: 20px; font-weight: 700;
        }
        """,
        f"""
        <div class="slide d7s7">
          <img class="d7s7-art" src="{uris['s7']}" alt="" />
          <div class="d7s7-grad"></div>

          <div class="d7s7-copy">
            <div class="hand-bold d7s7-kicker">traffic, markets, or careers:</div>
            <h2 class="d7s7-h">
              Sometimes the fastest path<br>
              is the trail
              <span class="circle-aban">everyone left.
                <svg viewBox="0 0 470 106" fill="none" preserveAspectRatio="none">
                  <path d="M18 58 C10 14, 168 4, 348 10 C452 14, 464 58, 440 82 C382 101, 84 101, 24 76 C8 64, 12 32, 56 19" stroke="#C8E64C" stroke-width="5.5" stroke-linecap="round"/>
                </svg>
              </span>
            </h2>
            <p class="d7s7-body">When the whole crowd rushes the same <strong>&ldquo;shortcut,&rdquo;</strong> the boring empty road wins.</p>
          </div>

          <div class="d7s7-jam-note">
            <div class="hand-bold" style="font-size:38px; transform:rotate(2deg);">crowd still stuck there &darr;</div>
          </div>

          <div class="footer-mini d7-footer" style="color:rgba(247,248,245,0.86);">
            <span style="color:#F7F8F5;"><strong>@chalshubham</strong></span>
            <span>07 / 08</span>
          </div>
        </div>
        """,
    )

    # Slide 8 — Dedicated Like / Save / Share / Follow CTA (Enlarged Bold Readability, Zero Em-Dashes)
    s8 = build_slide8_cta(
        cta_kicker="next time everyone rushes one shortcut...",
        cta_share_copy="Send to someone stuck in traffic, or chasing the hottest trend.",
        headline_line1="Keep this compass",
        headline_accent="in your pocket.",
        total_slides=8,
        bold_readability=True,
    )

    return [s1, s2, s3, s4, s5, s6, s7, s8]


def render_slides_to_dir(
    html_slides: list[str],
    out_dir: Path,
    label: str = "V2",
    forbid_em_dash: bool = False,
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    launch_kwargs = {"headless": True}
    if Path(CHROME_EXE).exists():
        launch_kwargs["executable_path"] = CHROME_EXE

    outputs: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        try:
            for idx, html_doc in enumerate(html_slides, start=1):
                page.set_content(html_doc, wait_until="load")
                page.evaluate("() => document.fonts.ready")
                if forbid_em_dash:
                    visible_text = page.evaluate("() => document.body.innerText || ''")
                    if "\u2014" in visible_text or "\u2013" in visible_text:
                        raise RuntimeError(f"Slide {idx} contains forbidden em/en-dash character!")
                overflow = page.evaluate(
                    """() => {
                        const s = document.querySelector('.slide');
                        return {
                          scrollW: s.scrollWidth, clientW: s.clientWidth,
                          scrollH: s.scrollHeight, clientH: s.clientHeight
                        };
                    }"""
                )
                if overflow["scrollW"] > 1080 or overflow["scrollH"] > 1350:
                    raise RuntimeError(f"Slide {idx} overflow detected: {overflow}")

                png_bytes = page.screenshot(type="png", full_page=False)
                out_path = out_dir / f"slide_{idx:02d}.jpg"
                with Image.open(io.BytesIO(png_bytes)) as im:
                    rgb = im.convert("RGB")
                    assert rgb.size == (1080, 1350), f"Bad size: {rgb.size}"
                    rgb.save(
                        out_path,
                        format="JPEG",
                        quality=94,
                        subsampling=0,
                        optimize=True,
                        progressive=False,
                    )
                size_bytes = out_path.stat().st_size
                if size_bytes >= 8 * 1024 * 1024:
                    raise RuntimeError(f"Slide {idx} exceeds 8 MB Meta limit ({size_bytes} bytes)")
                print(f"[{label}] slide_{idx:02d}.jpg -> {size_bytes:,} bytes (1080x1350 baseline RGB JPEG)")
                outputs.append(out_path)
        finally:
            browser.close()
    return outputs


def build_copy_of_a_copy_slides(art_dir: Path) -> list[str]:
    """The Copy of a Copy (Model Collapse): 9-slide Kinfolk/New Yorker editorial fable (8 story slides + Slide 9 CTA). Zero em-dashes."""
    uris = {f"s{i}": b64_uri(art_dir / f"s{i}.jpg") for i in (1, 2, 3, 4, 5, 7)}

    grain_css = """
    .kinfolk::after {
      content: "";
      position: absolute;
      inset: 0;
      opacity: 0.032;
      pointer-events: none;
      z-index: 30;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23n)' opacity='1'/%3E%3C/svg%3E");
    }
    .kf-masthead {
      position: relative;
      z-index: 12;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
      font-size: 18px;
      font-weight: 600;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      padding-bottom: 22px;
    }
    .kf-masthead-dark {
      color: rgba(247, 248, 245, 0.62);
      border-bottom: 1px solid rgba(247, 248, 245, 0.16);
    }
    .kf-masthead-light {
      color: rgba(58, 61, 50, 0.68);
      border-bottom: 1px solid rgba(18, 43, 36, 0.16);
    }
    .kf-footer {
      position: absolute;
      left: 84px; right: 84px; bottom: 52px;
      z-index: 20;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
      font-size: 19px; font-weight: 700; letter-spacing: 0.08em;
    }
    """

    # Slide 1 — The Hook (Deep Pine #122B24, Instrument Serif Italic 134px punch + masked horizon artwork)
    s1 = base_shell(
        grain_css
        + """
        .ccs1 {
          background-color: #122B24;
          padding: 74px 84px 0 84px;
          display: flex; flex-direction: column;
        }
        .ccs1-head {
          margin-top: 62px;
          position: relative; z-index: 10;
        }
        .ccs1-setup {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-weight: 500;
          font-size: 56px;
          line-height: 1.1;
          letter-spacing: -0.02em;
          color: #F7F8F5;
        }
        .ccs1-punch {
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic;
          font-weight: 400;
          font-size: 142px;
          line-height: 0.9;
          letter-spacing: -0.015em;
          color: #C8E64C;
          margin-top: 8px;
        }
        .ccs1-sub {
          margin-top: 26px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 31px; font-weight: 500; line-height: 1.38;
          color: rgba(247, 248, 245, 0.84);
          max-width: 780px;
        }
        .ccs1-art {
          position: absolute;
          bottom: 0; left: 0;
          width: 1080px; height: 930px;
          object-fit: cover; object-position: center bottom;
          -webkit-mask-image: linear-gradient(to bottom, transparent 0%, black 26%);
          mask-image: linear-gradient(to bottom, transparent 0%, black 26%);
          z-index: 4;
        }
        .ccs1-bottom-grad {
          position: absolute; left: 0; right: 0; bottom: 0; height: 150px;
          background: linear-gradient(to top, rgba(18,43,36,0.72), transparent);
          z-index: 8; pointer-events: none;
        }
        .ccs1-swipe {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 20px; font-weight: 700; letter-spacing: 0.16em;
          color: #C8E64C;
        }
        """,
        f"""
        <div class="slide kinfolk ccs1">
          <div class="kf-masthead kf-masthead-dark">
            <span>@CHALSHUBHAM &middot; FABLE NO. 08</span>
            <span>01 / 09</span>
          </div>

          <div class="ccs1-head">
            <p class="ccs1-setup">AI is starting to</p>
            <h1 class="ccs1-punch">eat itself.</h1>
            <p class="ccs1-sub">A short story about what happens when copies start copying copies.</p>
          </div>

          <img class="ccs1-art" src="{uris['s1']}" alt="" />
          <div class="ccs1-bottom-grad"></div>

          <div class="kf-footer">
            <span style="color:#F7F8F5;">@chalshubham</span>
            <span class="ccs1-swipe">SWIPE &rarr;</span>
          </div>
        </div>
        """,
    )

    # Slide 2 — The Original (Off-White #F7F8F5, Monkey #1 on cliff painting raw vibrant sunset)
    s2 = base_shell(
        grain_css
        + """
        .ccs2 {
          background-color: #F7F8F5;
          padding: 74px 84px 0 84px;
          color: #122B24;
        }
        .ccs2-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
          z-index: 2;
        }
        .ccs2-mask {
          position: absolute; inset: 0; z-index: 4;
          background: linear-gradient(180deg, #F7F8F5 0%, #F7F8F5 37%, rgba(247,248,245,0) 50%);
        }
        .ccs2-copy {
          position: relative; z-index: 10;
          margin-top: 44px;
        }
        .ccs2-h {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 56px; font-weight: 700; line-height: 1.26; letter-spacing: -0.025em;
          color: #122B24;
        }
        .ccs2-h em {
          display: inline-block;
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 400; font-size: 78px; line-height: 0.94;
          background: #C8E64C; color: #122B24;
          padding: 4px 18px 8px 14px; border-radius: 10px;
          vertical-align: -2px;
        }
        .ccs2-p {
          margin-top: 26px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 33px; font-weight: 500; line-height: 1.42; color: #2F382F;
          max-width: 900px;
        }
        .ccs2-chip {
          background: rgba(247,248,245,0.92);
          padding: 5px 14px; border-radius: 8px;
          border: 1px solid rgba(18,43,36,0.16);
        }
        """,
        f"""
        <div class="slide kinfolk ccs2">
          <img class="ccs2-art" src="{uris['s2']}" alt="" />
          <div class="ccs2-mask"></div>

          <div class="kf-masthead kf-masthead-light">
            <span>01 &middot; THE ORIGINAL</span>
            <span>02 / 09</span>
          </div>

          <div class="ccs2-copy">
            <h2 class="ccs2-h">Monkey #1 climbs the cliff.<br>It isn&rsquo;t neat. It&rsquo;s <em>alive.</em></h2>
            <p class="ccs2-p">He watches the real sky burn. He paints the jagged clouds, the crooked branch, and the weird tint of light nobody else noticed.</p>
          </div>

          <div class="kf-footer" style="color:#122B24;">
            <span class="ccs2-chip">@chalshubham</span>
            <span class="ccs2-chip" style="font-weight:600; color:#3A3D32;">02 / 09</span>
          </div>
        </div>
        """,
    )

    # Slide 3 — The First Copy (Off-White #F7F8F5, Monkey #2 back to window smoothing the brushstrokes)
    s3 = base_shell(
        grain_css
        + """
        .ccs3 {
          background-color: #F7F8F5;
          padding: 74px 84px 0 84px;
          color: #122B24;
        }
        .ccs3-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
          z-index: 2;
        }
        .ccs3-mask {
          position: absolute; inset: 0; z-index: 4;
          background: linear-gradient(180deg, #F7F8F5 0%, #F7F8F5 36%, rgba(247,248,245,0) 48%);
        }
        .ccs3-copy {
          position: relative; z-index: 10;
          margin-top: 40px;
        }
        .ccs3-h {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 52px; font-weight: 700; line-height: 1.1; letter-spacing: -0.025em;
          color: #122B24;
        }
        .ccs3-h em {
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 400; font-size: 78px;
          color: #122B24;
          text-decoration: underline; text-decoration-color: #C8E64C; text-decoration-thickness: 7px;
          text-underline-offset: 6px;
        }
        .ccs3-p {
          margin-top: 22px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 31px; font-weight: 500; line-height: 1.42; color: #2F382F;
          max-width: 900px;
        }
        .ccs3-quote {
          display: inline-block;
          margin-top: 18px;
          background: #122B24; color: #C8E64C;
          padding: 12px 24px; border-radius: 12px;
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-size: 40px; letter-spacing: 0.01em;
        }
        .ccs3-chip {
          background: rgba(247,248,245,0.92);
          padding: 5px 14px; border-radius: 8px;
          border: 1px solid rgba(18,43,36,0.16);
        }
        """,
        f"""
        <div class="slide kinfolk ccs3">
          <img class="ccs3-art" src="{uris['s3']}" alt="" />
          <div class="ccs3-mask"></div>

          <div class="kf-masthead kf-masthead-light">
            <span>02 &middot; THE FIRST COPY</span>
            <span>03 / 09</span>
          </div>

          <div class="ccs3-copy">
            <h2 class="ccs3-h">Monkey #2 skips the cliff.<br>He <em>cleans up</em> the messy strokes.</h2>
            <p class="ccs3-p">Why look at the sky when Monkey #1 already painted it? He copies the canvas, and the jungle applauds:</p>
            <div class="ccs3-quote">&ldquo;So smooth. Even cleaner than the original!&rdquo;</div>
          </div>

          <div class="kf-footer" style="color:#122B24;">
            <span class="ccs3-chip">@chalshubham</span>
            <span class="ccs3-chip" style="font-weight:600; color:#3A3D32;">03 / 09</span>
          </div>
        </div>
        """,
    )

    # Slide 4 — The Quiet Fade (Off-White #F7F8F5, 3 Easels Degrading Left-to-Right + Generation Tags)
    s4 = base_shell(
        grain_css
        + """
        .ccs4 {
          background-color: #F7F8F5;
          padding: 74px 84px 0 84px;
          color: #122B24;
        }
        .ccs4-art {
          position: absolute; left: 0; top: 34px; width: 1080px; height: 1316px;
          object-fit: cover; object-position: center bottom;
          z-index: 2;
        }
        .ccs4-mask {
          position: absolute; inset: 0; z-index: 4;
          background: linear-gradient(180deg, #F7F8F5 0%, #F7F8F5 39%, rgba(247,248,245,0) 51%);
        }
        .ccs4-copy {
          position: relative; z-index: 10;
          margin-top: 40px;
        }
        .ccs4-h {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 52px; font-weight: 700; line-height: 1.28; letter-spacing: -0.025em;
          color: #122B24;
        }
        .ccs4-h em {
          display: inline-block;
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 400; font-size: 74px; line-height: 0.94;
          background: #C8E64C; color: #122B24;
          padding: 4px 16px 8px 12px; border-radius: 10px;
          vertical-align: -2px;
        }
        .ccs4-p {
          margin-top: 22px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 31px; font-weight: 500; line-height: 1.44; color: #2F382F;
          max-width: 904px;
        }
        .ccs4-p strong { color: #122B24; font-weight: 700; }
        .gen-row {
          position: absolute;
          left: 84px; right: 84px; bottom: 118px;
          z-index: 12;
          display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 24px;
          text-align: center;
        }
        .gen-pill {
          display: inline-block;
          font-family: 'DM Mono', monospace;
          font-size: 18px; font-weight: 700; letter-spacing: 0.1em;
          padding: 7px 16px; border-radius: 999px;
          border: 2px solid #3A3D32;
          background: #F7F8F5; color: #122B24;
        }
        """,
        f"""
        <div class="slide kinfolk ccs4">
          <img class="ccs4-art" src="{uris['s4']}" alt="" />
          <div class="ccs4-mask"></div>

          <div class="kf-masthead kf-masthead-light">
            <span>03 &middot; EARLY COLLAPSE</span>
            <span>04 / 09</span>
          </div>

          <div class="ccs4-copy">
            <h2 class="ccs4-h">Monkey #3 copies #2.<br>Nothing looks <em>wrong</em> yet.</h2>
            <p class="ccs4-p">Monkey #4 copies #3. First the weird clouds disappear. Then the crooked branch. <strong>Every rare detail gets sanded down into the safest average.</strong></p>
          </div>

          <div class="gen-row">
            <div><span class="gen-pill" style="background:#C8E64C;">GEN 02 &middot; SMOOTH</span></div>
            <div><span class="gen-pill">GEN 04 &middot; FLAT</span></div>
            <div><span class="gen-pill" style="background:#7E8475; color:#F7F8F5; border-color:#7E8475;">GEN 07 &middot; GREY</span></div>
          </div>

          <div class="kf-footer" style="color:#122B24;">
            <span>@chalshubham</span>
            <span style="font-weight:600; color:#3A3D32;">04 / 09</span>
          </div>
        </div>
        """,
    )

    # Slide 5 — The Collapse (Deep Pine #122B24, Circle of Monkeys Painting Identical Grey Squares + Tiny Lime Window)
    s5 = base_shell(
        grain_css
        + """
        .ccs5 {
          background-color: #122B24;
          padding: 74px 84px 0 84px;
          color: #F7F8F5;
        }
        .ccs5-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
          z-index: 2;
        }
        .ccs5-mask {
          position: absolute; inset: 0; z-index: 4;
          background: linear-gradient(180deg, rgba(18,43,36,0.92) 0%, rgba(18,43,36,0.0) 14%, rgba(18,43,36,0.0) 86%, rgba(18,43,36,0.62) 100%);
        }
        .ccs5-copy {
          position: relative; z-index: 10;
          margin-top: 40px;
          max-width: 780px;
        }
        .ccs5-h {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 52px; font-weight: 700; line-height: 1.09; letter-spacing: -0.025em;
          color: #F7F8F5;
        }
        .ccs5-h em {
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 400; font-size: 80px;
          color: #C8E64C;
        }
        .ccs5-p {
          margin-top: 22px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 31px; font-weight: 500; line-height: 1.44;
          color: rgba(247, 248, 245, 0.9);
          max-width: 770px;
        }
        .ccs5-window-note {
          position: absolute;
          right: 76px; top: 426px;
          z-index: 12;
          display: flex; align-items: center; gap: 8px;
          font-family: 'DM Mono', monospace;
          font-size: 18px; font-weight: 700; letter-spacing: 0.08em;
          color: #C8E64C;
          background: rgba(18,43,36,0.92);
          border: 1.8px solid #C8E64C;
          padding: 7px 14px; border-radius: 8px;
        }
        """,
        f"""
        <div class="slide kinfolk ccs5">
          <img class="ccs5-art" src="{uris['s5']}" alt="" />
          <div class="ccs5-mask"></div>

          <div class="kf-masthead kf-masthead-dark">
            <span>04 &middot; THE COLLAPSE</span>
            <span>05 / 09</span>
          </div>

          <div class="ccs5-copy">
            <h2 class="ccs5-h">By Monkey #10, they copy<br>a <em>blurry grey square.</em></h2>
            <p class="ccs5-p">Nobody in the room has stepped outside in months. They argue over whose grey square is smartest. Not one remembers the real sun.</p>
          </div>

          <div class="ccs5-window-note">REAL SKY &uarr;</div>

          <div class="kf-footer" style="color:rgba(247,248,245,0.86);">
            <span style="color:#F7F8F5;">@chalshubham</span>
            <span>05 / 09</span>
          </div>
        </div>
        """,
    )

    # Slide 6 — The Real World (Off-White #F7F8F5, Pure Swiss Editorial Vector Ouroboros + Waveform -> Flatline)
    s6 = base_shell(
        grain_css
        + """
        .ccs6 {
          background-color: #F7F8F5;
          padding: 74px 84px 104px 84px;
          color: #122B24;
          display: flex; flex-direction: column; justify-content: space-between;
        }
        .ccs6-h {
          margin-top: 34px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 52px; font-weight: 700; line-height: 1.1; letter-spacing: -0.025em;
          color: #122B24;
        }
        .ccs6-h em {
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 400; font-size: 76px;
        }
        .ccs6-h .lime-pill {
          background: #C8E64C; color: #122B24;
          padding: 2px 16px 6px 14px; border-radius: 10px;
          font-weight: 800;
        }
        .ccs6-p {
          margin-top: 22px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 31px; font-weight: 500; line-height: 1.42; color: #2F382F;
          max-width: 904px;
        }
        .swiss-stage {
          background: #FFFFFF;
          border: 2.5px solid #3A3D32;
          border-radius: 20px;
          padding: 34px 36px 30px 36px;
          box-shadow: 12px 12px 0px rgba(18,43,36,0.09);
          display: flex; flex-direction: column; align-items: center; gap: 28px;
        }
        .wave-labels {
          width: 100%;
          display: flex; justify-content: space-between;
          font-family: 'DM Mono', monospace;
          font-size: 17px; font-weight: 700; letter-spacing: 0.1em;
          color: #3A3D32;
          border-top: 1px solid rgba(58,61,50,0.16);
          padding-top: 16px;
        }
        .ccs6-foot-note {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 29px; font-weight: 700; line-height: 1.36; color: #122B24;
        }
        """,
        """
        <div class="slide kinfolk ccs6">
          <div>
            <div class="kf-masthead kf-masthead-light">
              <span>05 &middot; THE REAL WORLD</span>
              <span>06 / 09</span>
            </div>

            <h2 class="ccs6-h">Researchers in <em>Nature</em> call this<br><span class="lime-pill">Model Collapse.</span></h2>
            <p class="ccs6-p">When AI scrapes a web flooded with AI posts and AI art, it trains on photocopies of photocopies. First the weird human edges vanish. Push it far enough, and intelligence unravels.</p>
          </div>

          <div class="swiss-stage">
            <!-- Ouroboros Self-Feeding Loop -->
            <svg width="820" height="236" viewBox="0 0 820 236" fill="none">
              <!-- Outer subtle guide ring -->
              <circle cx="410" cy="118" r="88" stroke="#E4E8E2" stroke-width="22"/>
              <!-- Crisp Electric Lime ouroboros circular arrow biting its own tail -->
              <path d="M410 30 A88 88 0 1 1 327 89" stroke="#C8E64C" stroke-width="18" stroke-linecap="round"/>
              <path d="M410 30 A88 88 0 1 1 327 89" stroke="#3A3D32" stroke-width="3" stroke-linecap="round"/>
              <!-- Arrowhead biting tail -->
              <polygon points="315,72 346,79 322,107" fill="#122B24"/>
              <circle cx="410" cy="30" r="9" fill="#122B24"/>

              <!-- Center label -->
              <text x="410" y="112" text-anchor="middle" fill="#122B24" font-family="Instrument Serif, Georgia, serif" font-style="italic" font-size="38">AI trained</text>
              <text x="410" y="146" text-anchor="middle" fill="#122B24" font-family="Plus Jakarta Sans, sans-serif" font-weight="800" font-size="24">ON AI</text>

              <!-- Side Swiss annotations -->
              <text x="84" y="110" text-anchor="start" fill="#3A3D32" font-family="DM Mono, monospace" font-size="16" font-weight="700">SCRAPED WEB</text>
              <text x="84" y="134" text-anchor="start" fill="#7E8475" font-family="Plus Jakarta Sans, sans-serif" font-size="18" font-weight="600">Unlabeled AI flood</text>
              <line x1="258" y1="118" x2="306" y2="118" stroke="#3A3D32" stroke-width="2" stroke-dasharray="5 5"/>

              <text x="736" y="110" text-anchor="end" fill="#3A3D32" font-family="DM Mono, monospace" font-size="16" font-weight="700">NEXT MODEL</text>
              <text x="736" y="134" text-anchor="end" fill="#7E8475" font-family="Plus Jakarta Sans, sans-serif" font-size="18" font-weight="600">Loses rare tails first</text>
              <line x1="514" y1="118" x2="562" y2="118" stroke="#3A3D32" stroke-width="2" stroke-dasharray="5 5"/>
            </svg>

            <!-- Jagged Human Waveform flattening into dead Sage Gray line -->
            <svg width="820" height="126" viewBox="0 0 820 126" fill="none">
              <defs>
                <linearGradient id="waveFade" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stop-color="#122B24"/>
                  <stop offset="48%" stop-color="#3A3D32"/>
                  <stop offset="100%" stop-color="#7E8475"/>
                </linearGradient>
              </defs>
              <!-- Center reference baseline -->
              <line x1="12" y1="68" x2="808" y2="68" stroke="#D8DFD9" stroke-width="2" stroke-dasharray="6 6"/>
              <!-- Electric lime glow behind early human spikes -->
              <path d="M16 68 L44 16 L76 114 L112 22 L152 108 L194 34 L240 94" stroke="#C8E64C" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>
              <!-- Crisp degrading waveform -->
              <path d="M16 68 L44 16 L76 114 L112 22 L152 108 L194 34 L240 94 L290 48 L342 84 L398 58 L456 75 L518 65 L584 69 L654 68 L806 68" stroke="url(#waveFade)" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>

            <div class="wave-labels">
              <span style="color:#122B24;">HUMAN EDGES &amp; TAILS</span>
              <span style="color:#5B6359;">SAFE POLISHED MIDDLE</span>
              <span style="color:#7E8475;">FLATLINE COLLAPSE</span>
            </div>
          </div>

          <p class="ccs6-foot-note">Shumailov et al. (Nature, 2024): synthetic contamination kills originality long before it turns into gibberish.</p>

          <div class="kf-footer" style="color:#122B24;">
            <span>@chalshubham</span>
            <span style="font-weight:600; color:#3A3D32;">06 / 09</span>
          </div>
        </div>
        """,
    )

    # Slide 7 — The Twist Nobody Tells You (50/50 Split: Sage Gray 3x3 Grid vs Deep Pine Cliff Monkey)
    s7 = base_shell(
        grain_css
        + """
        .ccs7 {
          position: relative;
          background: #122B24;
        }
        .ccs7-art {
          position: absolute; inset: 0; width: 1080px; height: 1350px;
          object-fit: cover; object-position: center bottom;
          z-index: 2;
        }
        .ccs7-top-grad-l {
          position: absolute; left: 0; top: 0; width: 540px; height: 560px;
          background: linear-gradient(180deg, rgba(126,132,117,0.98) 0%, rgba(126,132,117,0.88) 72%, rgba(126,132,117,0) 100%);
          z-index: 4;
        }
        .ccs7-top-grad-r {
          position: absolute; right: 0; top: 0; width: 540px; height: 560px;
          background: linear-gradient(180deg, rgba(18,43,36,0.98) 0%, rgba(18,43,36,0.88) 72%, rgba(18,43,36,0) 100%);
          z-index: 4;
        }
        .ccs7-masthead {
          position: relative; z-index: 10;
          padding: 74px 64px 0 64px;
          display: grid; grid-template-columns: 1fr 1fr; gap: 64px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 18px; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase;
        }
        .ccs7-m-l {
          color: #122B24; padding-bottom: 20px; border-bottom: 1.5px solid rgba(18,43,36,0.28);
        }
        .ccs7-m-r {
          color: rgba(247,248,245,0.72); padding-bottom: 20px; border-bottom: 1.5px solid rgba(247,248,245,0.2);
          text-align: right;
        }
        .ccs7-split-copy {
          position: relative; z-index: 10;
          padding: 36px 64px 0 64px;
          display: grid; grid-template-columns: 1fr 1fr; gap: 64px;
        }
        .ccs7-k-l {
          font-family: 'DM Mono', monospace; font-size: 19px; font-weight: 700;
          letter-spacing: 0.1em; color: #122B24; margin-bottom: 14px;
        }
        .ccs7-list-l {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 40px; font-weight: 700; line-height: 1.24; letter-spacing: -0.02em;
          color: #122B24;
        }
        .ccs7-sub-l {
          margin-top: 18px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 27px; font-weight: 600; line-height: 1.38; color: #1A2B24;
        }
        .ccs7-k-r {
          font-family: 'DM Mono', monospace; font-size: 19px; font-weight: 700;
          letter-spacing: 0.1em; color: #C8E64C; margin-bottom: 8px;
        }
        .ccs7-big-r {
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 400; font-size: 108px; line-height: 0.94;
          color: #C8E64C;
        }
        .ccs7-sub-r {
          margin-top: 20px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 28px; font-weight: 500; line-height: 1.4; color: #F7F8F5;
        }
        .ccs7-sub-r strong { color: #C8E64C; font-weight: 700; }
        """,
        f"""
        <div class="slide kinfolk ccs7">
          <img class="ccs7-art" src="{uris['s7']}" alt="" />
          <div class="ccs7-top-grad-l"></div>
          <div class="ccs7-top-grad-r"></div>

          <div class="ccs7-masthead">
            <div class="ccs7-m-l">06 &middot; WHAT DIED FIRST?</div>
            <div class="ccs7-m-r">07 / 09</div>
          </div>

          <div class="ccs7-split-copy">
            <div>
              <div class="ccs7-k-l">STILL INTACT:</div>
              <div class="ccs7-list-l">Not grammar.<br>Not polish.<br>Not speed.</div>
              <p class="ccs7-sub-l">Machines average what already exists.</p>
            </div>

            <div>
              <div class="ccs7-k-r">VANISHED FIRST:</div>
              <div class="ccs7-big-r">Originality.</div>
              <p class="ccs7-sub-r">The web got painfully average. <strong>Machines never climb the cliff.</strong></p>
            </div>
          </div>

          <div class="kf-footer" style="left:64px; right:64px;">
            <span style="color:#122B24;">@chalshubham</span>
            <span style="color:#F7F8F5;">07 / 09</span>
          </div>
        </div>
        """,
    )

    # Slide 8 — The Closer (Ultra-Minimalist Deep Pine #122B24 + Hand-Painted Imperfect Electric Lime Sun)
    s8 = base_shell(
        grain_css
        + """
        .ccs8 {
          background-color: #122B24;
          padding: 74px 84px 108px 84px;
          color: #F7F8F5;
          display: flex; flex-direction: column; justify-content: space-between;
        }
        .ccs8-body {
          position: relative; z-index: 10;
          margin-top: 64px;
        }
        .ccs8-lead {
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 38px; font-weight: 500; line-height: 1.38;
          color: rgba(247, 248, 245, 0.86);
          max-width: 860px;
        }
        .ccs8-scars {
          margin-top: 38px;
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 400;
          font-size: 62px; line-height: 1.12;
          color: #C8E64C;
        }
        .ccs8-closer {
          margin-top: 36px;
          font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
          font-size: 60px; font-weight: 700; line-height: 1.1; letter-spacing: -0.025em;
          color: #F7F8F5;
          max-width: 900px;
        }
        .ccs8-closer em {
          font-family: 'Instrument Serif', 'EB Garamond', Georgia, serif;
          font-style: italic; font-weight: 400; font-size: 86px;
          color: #C8E64C;
        }
        .ccs8-sun-stage {
          position: relative; z-index: 8;
          height: 330px;
          display: flex; align-items: center; justify-content: flex-end;
          padding-right: 76px;
        }
        """,
        """
        <div class="slide kinfolk ccs8">
          <div>
            <div class="kf-masthead kf-masthead-dark">
              <span>07 &middot; THE RAREST MOAT</span>
              <span>08 / 09</span>
            </div>

            <div class="ccs8-body">
              <p class="ccs8-lead">When every monkey in the jungle is copying a copy, being &ldquo;polished&rdquo; is not a flex anymore.</p>
              <p class="ccs8-scars">Real scars. Weird taste. Looking at the actual sky.</p>
              <h2 class="ccs8-closer">Being unmistakably <em>human</em> is about to be the rarest moat on the internet.</h2>
            </div>
          </div>

          <div class="ccs8-sun-stage">
            <!-- Deliberately imperfect, organic hand-painted Electric Lime sun -->
            <svg width="268" height="268" viewBox="0 0 268 268" fill="none">
              <defs>
                <filter id="roughBrush" x="-15%" y="-15%" width="130%" height="130%">
                  <feTurbulence type="fractalNoise" baseFrequency="0.065" numOctaves="3" result="noise"/>
                  <feDisplacementMap in="SourceGraphic" in2="noise" scale="7" xChannelSelector="R" yChannelSelector="G"/>
                </filter>
                <filter id="sunHalo" x="-30%" y="-30%" width="160%" height="160%">
                  <feGaussianBlur stdDeviation="18" result="blur"/>
                  <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
                </filter>
              </defs>
              <!-- Soft ambient glow -->
              <circle cx="134" cy="134" r="68" fill="#C8E64C" opacity="0.18" filter="url(#sunHalo)"/>
              <!-- Organic uneven painted sun body -->
              <g filter="url(#roughBrush)">
                <path d="M138 66 C174 64, 203 93, 201 131 C199 172, 169 202, 130 200 C91 198, 65 168, 68 128 C71 89, 102 68, 138 66 Z" fill="#C8E64C"/>
                <circle cx="122" cy="116" r="34" fill="#DDF37B" opacity="0.45"/>
                <!-- Hand-drawn uneven rays -->
                <path d="M134 24 L136 48" stroke="#C8E64C" stroke-width="5.5" stroke-linecap="round"/>
                <path d="M132 216 L135 244" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                <path d="M24 132 L50 135" stroke="#C8E64C" stroke-width="5.5" stroke-linecap="round"/>
                <path d="M218 134 L246 131" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                <path d="M56 54 L76 74" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                <path d="M192 190 L214 212" stroke="#C8E64C" stroke-width="5.5" stroke-linecap="round"/>
                <path d="M212 58 L190 78" stroke="#C8E64C" stroke-width="5" stroke-linecap="round"/>
                <path d="M78 192 L54 214" stroke="#C8E64C" stroke-width="4.8" stroke-linecap="round"/>
              </g>
            </svg>
          </div>

          <div class="kf-footer" style="color:rgba(247,248,245,0.82);">
            <span style="color:#F7F8F5;">@chalshubham</span>
            <span>08 / 09</span>
          </div>
        </div>
        """,
    )

    # Slide 9 — Signature @chalshubham Editorial CTA (9th slide, bold readability, zero em-dashes)
    s9 = build_slide8_cta(
        cta_kicker="before everything online sounds identical...",
        cta_share_copy="Send to a creator or builder fighting to stay unmistakably human.",
        headline_line1="Keep your taste",
        headline_accent="unmistakably human.",
        total_slides=9,
        bold_readability=True,
    )

    return [s1, s2, s3, s4, s5, s6, s7, s8, s9]


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Version 2 Story-First Editorial Fable carousels.")
    parser.add_argument("--day", type=int, choices=[1, 2, 3, 4, 5, 6, 7], default=None, help="Day number in 2026-w53 to render.")
    parser.add_argument("--slug", type=str, choices=["copy-of-a-copy"], default=None, help="Named standalone fable slug to render.")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for 1080x1350 JPEGs.")
    args = parser.parse_args()

    if args.slug == "copy-of-a-copy":
        art_dir = REPO_ROOT / "assets" / "story_art" / "2026-w53-08-copy-of-a-copy"
        slides = build_copy_of_a_copy_slides(art_dir)
        render_slides_to_dir(slides, args.out, label="copy-of-a-copy", forbid_em_dash=True)
        return 0

    day = args.day or 1
    if day == 1:
        art_dir = REPO_ROOT / "assets" / "story_art" / "2026-w53-01"
        slides = build_day1_w53_slides(art_dir)
        render_slides_to_dir(slides, args.out, label="2026-w53-01", forbid_em_dash=True)
    elif day == 2:
        art_dir = REPO_ROOT / "assets" / "story_art" / "2026-w53-02"
        slides = build_day2_w53_slides(art_dir)
        render_slides_to_dir(slides, args.out, label="2026-w53-02", forbid_em_dash=True)
    elif day == 3:
        art_dir = REPO_ROOT / "assets" / "story_art" / "2026-w53-03"
        slides = build_day3_w53_slides(art_dir)
        render_slides_to_dir(slides, args.out, label="2026-w53-03", forbid_em_dash=True)
    elif day == 4:
        art_dir = REPO_ROOT / "assets" / "story_art" / "2026-w53-04"
        slides = build_day4_w53_slides(art_dir)
        render_slides_to_dir(slides, args.out, label="2026-w53-04", forbid_em_dash=True)
    elif day == 5:
        art_dir = REPO_ROOT / "assets" / "story_art" / "2026-w53-05"
        slides = build_day5_w53_slides(art_dir)
        render_slides_to_dir(slides, args.out, label="2026-w53-05", forbid_em_dash=True)
    elif day == 6:
        art_dir = REPO_ROOT / "assets" / "story_art" / "2026-w53-06"
        slides = build_day6_w53_slides(art_dir)
        render_slides_to_dir(slides, args.out, label="2026-w53-06", forbid_em_dash=True)
    elif day == 7:
        art_dir = REPO_ROOT / "assets" / "story_art" / "2026-w53-07"
        slides = build_day7_w53_slides(art_dir)
        render_slides_to_dir(slides, args.out, label="2026-w53-07", forbid_em_dash=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
