#!/usr/bin/env python3
"""
Generates playbook/Instagram_Automation_Blueprint.pdf — an 8-page magazine-grade
A4 technical & agency cheat-code manual for cloning and monetizing the reach-safe
Instagram carousel automation pipeline.

Renders via headless Chromium (Playwright) with automated per-page overflow checks.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PLAYBOOK_DIR = Path(__file__).resolve().parent
DEFAULT_OUT_PDF = PLAYBOOK_DIR / "Instagram_Automation_Blueprint.pdf"
CHROME_EXECUTABLE = "/usr/bin/google-chrome"


def build_html() -> str:
    return r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>The Reach-Safe Instagram Automation Cheat Code</title>
<style>
  @page {
    size: A4 portrait;
    margin: 0;
  }

  :root {
    --obsidian: #0A0B0A;
    --obsidian-2: #141613;
    --obsidian-3: #1C1F1A;
    --obsidian-rule: #252922;
    --chalk: #F4F4F0;
    --chalk-2: #E8E9E2;
    --chalk-rule: #D3D5CC;
    --lime: #CCFF00;
    --ember: #FF451A;
    --vermilion: #D9381E;
    --ink-dark: #0A0B0A;
    --ink-dark-2: #323630;
    --ink-muted: #5F645B;
    --ink-light: #F5F5F0;
    --ink-light-2: #B9BDB4;
    --ink-light-muted: #7C8177;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }

  body {
    background: #1B1D1A;
    font-family: 'Inter', 'Liberation Sans', sans-serif;
    color: var(--ink-dark);
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }

  .page {
    width: 210mm;
    height: 297mm;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 13mm 14mm 12mm 14mm;
  }

  .page:last-child {
    page-break-after: auto;
    break-after: auto;
  }

  .page-light {
    background-color: var(--chalk);
    background-image:
      linear-gradient(to right, rgba(10,11,10,0.03) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(10,11,10,0.03) 1px, transparent 1px);
    background-size: 14mm 14mm;
    color: var(--ink-dark);
  }

  .page-dark {
    background-color: var(--obsidian);
    background-image:
      linear-gradient(to right, rgba(255,255,255,0.028) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(255,255,255,0.028) 1px, transparent 1px);
    background-size: 14mm 14mm;
    color: var(--ink-light);
  }

  /* Running Header & Footer */
  .p-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 3.5mm;
    border-bottom: 1px solid var(--chalk-rule);
    flex-shrink: 0;
  }

  .page-dark .p-header {
    border-bottom-color: var(--obsidian-rule);
  }

  .p-brand {
    display: inline-flex;
    align-items: center;
    gap: 2.5mm;
    font-family: 'DM Mono', monospace;
    font-size: 7.5pt;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--ink-muted);
  }

  .page-dark .p-brand {
    color: var(--ink-light-muted);
  }

  .p-section-tag {
    font-family: 'DM Mono', monospace;
    font-size: 7.5pt;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--ink-dark);
    background: var(--lime);
    padding: 1mm 2.6mm;
    border-radius: 999px;
    font-weight: 500;
  }

  .p-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4.2mm;
    padding: 4.5mm 0 3.5mm 0;
    min-height: 0;
  }

  .p-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 3mm;
    border-top: 1px solid var(--chalk-rule);
    font-family: 'DM Mono', monospace;
    font-size: 7pt;
    letter-spacing: 0.08em;
    color: var(--ink-muted);
    flex-shrink: 0;
  }

  .page-dark .p-footer {
    border-top-color: var(--obsidian-rule);
    color: var(--ink-light-muted);
  }

  .p-footer strong {
    color: var(--ink-dark);
  }

  .page-dark .p-footer strong {
    color: var(--ink-light);
  }

  /* Typography */
  .h1-page {
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 20pt;
    font-weight: 900;
    letter-spacing: -0.035em;
    line-height: 1.05;
    color: var(--ink-dark);
  }

  .page-dark .h1-page {
    color: var(--ink-light);
  }

  .h1-sub {
    font-size: 9pt;
    line-height: 1.42;
    color: var(--ink-dark-2);
    margin-top: 1.4mm;
  }

  .page-dark .h1-sub {
    color: var(--ink-light-2);
  }

  .hl-light {
    background: var(--lime);
    color: var(--ink-dark);
    padding: 0 1.4mm 0.4mm 1.4mm;
    border-radius: 1.2mm;
  }

  .hl-dark {
    color: var(--lime);
  }

  .serif-em {
    font-family: 'IBM Plex Serif', Georgia, serif;
    font-style: italic;
    font-weight: 500;
  }

  .sec-label {
    font-family: 'DM Mono', monospace;
    font-size: 7.2pt;
    font-weight: 500;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    color: var(--ink-muted);
    margin-bottom: 1.8mm;
  }

  .page-dark .sec-label {
    color: var(--lime);
  }

  /* Cards & Grids */
  .grid-2 {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 3.6mm;
  }

  .grid-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 3.2mm;
  }

  .grid-4 {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 2.8mm;
  }

  .grid-2 > *, .grid-3 > *, .grid-4 > * {
    min-width: 0;
  }

  .card {
    background: #FFFFFF;
    border: 1px solid var(--chalk-rule);
    border-radius: 3mm;
    padding: 3.4mm 3.8mm;
  }

  .card-muted {
    background: var(--chalk-2);
    border: 1px solid var(--chalk-rule);
    border-radius: 3mm;
    padding: 3.4mm 3.8mm;
  }

  .card-dark {
    background: var(--obsidian);
    color: var(--ink-light);
    border: 1px solid var(--obsidian-rule);
    border-radius: 3mm;
    padding: 3.6mm 4mm;
  }

  .page-dark .card-dark {
    background: var(--obsidian-2);
  }

  .card-lime {
    background: var(--lime);
    color: var(--ink-dark);
    border-radius: 3mm;
    padding: 3.6mm 4mm;
  }

  .card-accent-bar {
    position: relative;
    overflow: hidden;
    padding-left: 5mm;
  }

  .card-accent-bar::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 1.4mm;
    background: var(--lime);
  }

  .card-title {
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 9.8pt;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.18;
    margin-bottom: 1.3mm;
  }

  .card-copy {
    font-size: 8pt;
    line-height: 1.42;
    color: var(--ink-dark-2);
  }

  .card-dark .card-copy {
    color: var(--ink-light-2);
  }

  .card-lime .card-copy {
    color: rgba(10, 11, 10, 0.82);
  }

  /* Tables */
  table.tbl {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.5pt;
    line-height: 1.35;
    background: #FFFFFF;
    border-radius: 2.6mm;
    overflow: hidden;
    border: 1px solid var(--chalk-rule);
  }

  table.tbl th {
    background: var(--obsidian);
    color: var(--ink-light);
    font-family: 'DM Mono', monospace;
    font-size: 6.8pt;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    text-align: left;
    padding: 2.1mm 2.5mm;
    font-weight: 500;
  }

  table.tbl td {
    padding: 1.9mm 2.5mm;
    border-top: 1px solid var(--chalk-rule);
    vertical-align: top;
    color: var(--ink-dark-2);
  }

  table.tbl tr:nth-child(even) td {
    background: #FAFBF8;
  }

  table.tbl td strong, table.tbl td b {
    color: var(--ink-dark);
  }

  /* Code Blocks */
  pre.code {
    background: #0F110E;
    color: #E7EBE2;
    border: 1px solid #262A23;
    border-radius: 2.6mm;
    padding: 3mm 3.6mm;
    font-family: 'DM Mono', monospace;
    font-size: 6.6pt;
    line-height: 1.46;
    white-space: pre-wrap;
    word-break: break-word;
    overflow: hidden;
  }

  .c-com { color: #757B70; }
  .c-key { color: #CCFF00; }
  .c-str { color: #9BE7FF; }
  .c-num { color: #FF9472; }

  code.ic {
    font-family: 'DM Mono', monospace;
    font-size: 7.1pt;
    background: rgba(10,11,10,0.075);
    color: var(--ink-dark);
    padding: 0.25mm 1.1mm;
    border-radius: 1mm;
    overflow-wrap: anywhere;
  }

  .card-dark code.ic, .page-dark code.ic, .svg-wrap-dark code.ic {
    background: rgba(204,255,0,0.14);
    color: var(--lime);
  }

  .card-lime code.ic {
    background: rgba(10,11,10,0.12);
    color: var(--ink-dark);
  }

  .pill-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'DM Mono', monospace;
    font-size: 7pt;
    font-weight: 500;
    background: var(--obsidian);
    color: var(--lime);
    padding: 0.4mm 1.6mm;
    border-radius: 1.2mm;
    margin-bottom: 1.4mm;
  }

  .page-dark .pill-num {
    background: var(--lime);
    color: var(--obsidian);
  }

  /* Cover-specific */
  .cover-glow {
    position: absolute;
    width: 145mm;
    height: 145mm;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(204,255,0,0.18) 0%, rgba(204,255,0,0.04) 45%, rgba(204,255,0,0) 72%);
    top: -32mm;
    right: -32mm;
    pointer-events: none;
  }

  .cover-badge {
    display: inline-flex;
    align-items: center;
    gap: 2.2mm;
    padding: 1.6mm 3.8mm;
    border-radius: 999px;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.16);
    font-family: 'DM Mono', monospace;
    font-size: 7.5pt;
    letter-spacing: 0.14em;
    color: var(--ink-light);
    align-self: flex-start;
  }

  .dot-lime {
    width: 2.2mm;
    height: 2.2mm;
    border-radius: 50%;
    background: var(--lime);
  }

  .cover-title {
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 36pt;
    font-weight: 900;
    letter-spacing: -0.045em;
    line-height: 0.99;
    color: var(--ink-light);
    margin-top: 6mm;
  }

  .cover-lead {
    font-size: 11.2pt;
    line-height: 1.48;
    color: var(--ink-light-2);
    max-width: 155mm;
    margin-top: 5mm;
  }

  .kpi-strip {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 3mm;
    margin-top: 7mm;
  }

  .kpi-box {
    background: var(--obsidian-2);
    border: 1px solid var(--obsidian-rule);
    border-radius: 2.8mm;
    padding: 3.4mm 3.6mm;
  }

  .kpi-val {
    font-family: 'Inter Display', 'Inter', sans-serif;
    font-size: 16pt;
    font-weight: 900;
    letter-spacing: -0.03em;
    color: var(--lime);
    line-height: 1.05;
  }

  .kpi-lbl {
    font-family: 'DM Mono', monospace;
    font-size: 6.8pt;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ink-light-muted);
    margin-top: 1.4mm;
  }

  .toc-box {
    background: var(--obsidian-2);
    border: 1px solid var(--obsidian-rule);
    border-radius: 3.4mm;
    padding: 4.5mm 5mm;
    margin-top: auto;
  }

  .toc-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.4mm 6mm;
    margin-top: 2.5mm;
  }

  .toc-row {
    display: flex;
    align-items: baseline;
    gap: 2.5mm;
    padding-bottom: 1.8mm;
    border-bottom: 1px solid var(--obsidian-rule);
    font-size: 8.3pt;
  }

  .toc-num {
    font-family: 'DM Mono', monospace;
    font-size: 7.6pt;
    color: var(--lime);
    flex-shrink: 0;
  }

  .toc-txt {
    color: var(--ink-light);
    font-weight: 600;
  }

  .toc-desc {
    color: var(--ink-light-muted);
    font-size: 7.3pt;
    font-weight: 400;
    display: block;
    margin-top: 0.4mm;
  }

  /* Lists */
  ul.clean {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 1.4mm;
  }

  ul.clean li {
    position: relative;
    padding-left: 3.6mm;
    font-size: 7.9pt;
    line-height: 1.38;
    color: var(--ink-dark-2);
  }

  ul.clean li::before {
    content: '▪';
    position: absolute;
    left: 0;
    top: 0;
    color: var(--obsidian);
    font-size: 7.5pt;
  }

  .card-dark ul.clean li, .page-dark ul.clean li {
    color: var(--ink-light-2);
  }

  .card-dark ul.clean li::before, .page-dark ul.clean li::before {
    color: var(--lime);
  }

  .card-lime ul.clean li {
    color: var(--obsidian);
  }

  .card-lime ul.clean li::before {
    color: var(--obsidian);
  }

  .swatch-row {
    display: flex;
    align-items: center;
    gap: 2mm;
    margin-top: 1.6mm;
  }

  .swatch {
    width: 5.5mm;
    height: 5.5mm;
    border-radius: 1.2mm;
    border: 1px solid rgba(0,0,0,0.18);
  }

  .badge-mini {
    display: inline-block;
    font-family: 'DM Mono', monospace;
    font-size: 6.4pt;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.4mm 1.5mm;
    border-radius: 1mm;
    background: var(--obsidian);
    color: var(--lime);
  }

  .badge-warn {
    background: #3A1610;
    color: #FF8C6B;
  }

  .svg-wrap {
    background: #FFFFFF;
    border: 1px solid var(--chalk-rule);
    border-radius: 3mm;
    padding: 2.6mm 3mm;
  }

  .svg-wrap-dark {
    background: var(--obsidian);
    border: 1px solid var(--obsidian-rule);
    border-radius: 3mm;
    padding: 2.8mm 3.2mm;
  }
</style>
</head>
<body>

<!-- ==================== PAGE 1: COVER ==================== -->
<section class="page page-dark" data-page="1">
  <div style="position:absolute; inset:0; overflow:hidden; pointer-events:none; z-index:0;">
    <div class="cover-glow"></div>
  </div>
  <header class="p-header" style="position:relative; z-index:2;">
    <div class="p-brand">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
        <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="#2D312A"/>
        <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#F5F5F0"/>
      </svg>
      <span>INSTAGRAM CAROUSEL ENGINE · PLAYBOOK</span>
    </div>
    <span class="p-section-tag">EDITION 2026</span>
  </header>

  <main class="p-body" style="position:relative; z-index:2; justify-content: flex-start; padding-top: 9mm;">
    <div class="cover-badge">
      <span class="dot-lime"></span>
      <span>ENGINEERING BLUEPRINT &amp; AGENCY MONETIZATION CHEAT CODE</span>
    </div>

    <h1 class="cover-title">
      THE <span class="hl-dark">REACH-SAFE</span><br>
      INSTAGRAM<br>
      AUTOMATION<br>
      <span class="serif-em" style="font-weight:400;">BLUEPRINT.</span>
    </h1>

    <p class="cover-lead">
      A complete, build-from-zero architecture manual for creating, designing, hosting,
      approving, and daily auto-publishing editorial 4:5 Instagram carousels via Meta&rsquo;s
      official Graph API <code class="ic">v27.0</code>&mdash;with zero bot risk, $0/month hosting,
      and repeatable agency margins.
    </p>

    <div class="kpi-strip">
      <div class="kpi-box">
        <div class="kpi-val">1080&times;1350</div>
        <div class="kpi-lbl">4:5 Baseline JPEG + 2026 Safe Zone</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-val">v27.0</div>
        <div class="kpi-lbl">Official Meta Graph API Bearer Only</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-val">0% Bot</div>
        <div class="kpi-lbl">Zero Draft Auto-Post &middot; 18h Guard</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-val">$0 / mo</div>
        <div class="kpi-lbl">GitHub Raw CDN + Actions Cron</div>
      </div>
    </div>

    <div class="toc-box">
      <div class="sec-label" style="margin-bottom:0;">INSIDE THIS CHEAT CODE (8-PAGE SYSTEM MANUAL)</div>
      <div class="toc-grid">
        <div class="toc-row">
          <span class="toc-num">02</span>
          <div><span class="toc-txt">End-to-End Architecture &amp; Safety Laws</span>
            <span class="toc-desc">Full pipeline topology, 6 reach-protection rules &amp; repo anatomy</span>
          </div>
        </div>
        <div class="toc-row">
          <span class="toc-num">03</span>
          <div><span class="toc-txt">Design Engine &amp; 2026 Safe-Zone Spec</span>
            <span class="toc-desc">Playwright HTML&rarr;JPEG, 3:4 grid crop math, 8 layouts &amp; 3 style packs</span>
          </div>
        </div>
        <div class="toc-row">
          <span class="toc-num">04</span>
          <div><span class="toc-txt">Queue State Machine &amp; Anti-Repeat Engine</span>
            <span class="toc-desc">5-layer duplicate detection, approval gate &amp; operator CLI reference</span>
          </div>
        </div>
        <div class="toc-row">
          <span class="toc-num">05</span>
          <div><span class="toc-txt">Meta Graph API v27.0 &amp; Error Recovery</span>
            <span class="toc-desc">2-step containers, 2207052 retries, 24/2207006 reconciliation</span>
          </div>
        </div>
        <div class="toc-row">
          <span class="toc-num">06</span>
          <div><span class="toc-txt">Client Meta SOP &amp; 3 Deployment Modes</span>
            <span class="toc-desc">Zero-expiry System User tokens, GitHub Actions, Triggers &amp; VPS</span>
          </div>
        </div>
        <div class="toc-row">
          <span class="toc-num">07</span>
          <div><span class="toc-txt">15-Minute Client Clone &amp; AI Prompt</span>
            <span class="toc-desc">Build-from-zero checklist, brand extraction &amp; copy-paste agent prompt</span>
          </div>
        </div>
        <div class="toc-row" style="grid-column: 1 / -1; border-bottom:none; padding-bottom:0;">
          <span class="toc-num">08</span>
          <div><span class="toc-txt">Monetization, Pricing Ladder &amp; Weekly Agency Delivery SOP</span>
            <span class="toc-desc">INR &amp; USD productized packages, >92% unit economics, founder pitch angles &amp; Sunday&rarr;Saturday cadence</span>
          </div>
        </div>
      </div>
    </div>
  </main>

  <footer class="p-footer" style="position:relative; z-index:2;">
    <span>PRODUCTION REFERENCE ARCHITECTURE &middot; SANITIZED FOR CLIENT REPLICATION</span>
    <span><strong>01</strong> / 08</span>
  </footer>
</section>

<!-- ==================== PAGE 2: SYSTEM ARCHITECTURE ==================== -->
<section class="page page-light" data-page="2">
  <header class="p-header">
    <div class="p-brand">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none">
        <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="#C6C8BF"/>
        <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#0A0B0A"/>
      </svg>
      <span>INSTAGRAM CAROUSEL AUTOMATION BLUEPRINT</span>
    </div>
    <span class="p-section-tag">01 · ARCHITECTURE</span>
  </header>

  <main class="p-body">
    <div>
      <h1 class="h1-page">Weekly Batch &rarr; <span class="hl-light">Daily Auto-Publish</span> Architecture</h1>
      <p class="h1-sub">Decouple creative production (Sundays, human-approved) from publishing execution (daily 6:00 PM via official Graph API). Zero bots, zero unapproved posts, zero hosting bills.</p>
    </div>

    <!-- Custom SVG Architecture Diagram -->
    <div class="svg-wrap-dark">
      <svg viewBox="0 0 700 226" width="100%" xmlns="http://www.w3.org/2000/svg" style="display:block;">
        <!-- Lane 1 Label -->
        <rect x="8" y="8" width="684" height="92" rx="8" fill="#141613" stroke="#252922"/>
        <text x="20" y="25" fill="#CCFF00" font-family="DM Mono, monospace" font-size="8.5" letter-spacing="1.2">PHASE A · WEEKLY BATCH PRODUCTION (SUNDAYS — HUMAN-IN-THE-LOOP)</text>

        <!-- Boxes Phase A -->
        <rect x="20" y="34" width="122" height="54" rx="6" fill="#1D211B" stroke="#30352D"/>
        <text x="30" y="51" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="9.5" font-weight="700">1. Ideate &amp; Spec</text>
        <text x="30" y="64" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="7.5">7 non-repeating specs</text>
        <text x="30" y="75" fill="#7C8177" font-family="DM Mono, monospace" font-size="6.8">fact-check + alt_text</text>

        <path d="M144 61 L160 61" stroke="#CCFF00" stroke-width="1.6" marker-end="url(#arrL)"/>

        <rect x="164" y="34" width="144" height="54" rx="6" fill="#1D211B" stroke="#30352D"/>
        <text x="174" y="51" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="9.5" font-weight="700">2. Render &amp; Validate</text>
        <text x="174" y="64" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="7.5">Playwright + Pillow JPEG</text>
        <text x="174" y="75" fill="#CCFF00" font-family="DM Mono, monospace" font-size="6.8">1080×1350 · safe margins</text>

        <path d="M310 61 L326 61" stroke="#CCFF00" stroke-width="1.6"/>
        <polygon points="324,57 332,61 324,65" fill="#CCFF00"/>

        <rect x="334" y="34" width="146" height="54" rx="6" fill="#1D211B" stroke="#CCFF00" stroke-width="1.2"/>
        <text x="344" y="51" fill="#CCFF00" font-family="Inter, sans-serif" font-size="9.5" font-weight="700">3. Human Review Gate</text>
        <text x="344" y="64" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="7.5">status: "draft" &rarr; "approved"</text>
        <text x="344" y="75" fill="#B9BDB4" font-family="DM Mono, monospace" font-size="6.8">tweak / swap / promote</text>

        <path d="M482 61 L498 61" stroke="#CCFF00" stroke-width="1.6"/>
        <polygon points="496,57 504,61 496,65" fill="#CCFF00"/>

        <rect x="506" y="34" width="174" height="54" rx="6" fill="#CCFF00"/>
        <text x="516" y="51" fill="#0A0B0A" font-family="Inter, sans-serif" font-size="9.5" font-weight="800">4. Public GitHub Repo</text>
        <text x="516" y="64" fill="#0A0B0A" font-family="Inter, sans-serif" font-size="7.5">raw.githubusercontent.com</text>
        <text x="516" y="75" fill="#252922" font-family="DM Mono, monospace" font-size="6.8">$0 CDN + queue.json state</text>

        <!-- Vertical connector from GitHub to Phase B -->
        <path d="M593 88 L593 112 L81 112 L81 124" fill="none" stroke="#CCFF00" stroke-width="1.5" stroke-dasharray="4 3"/>
        <polygon points="77,122 81,129 85,122" fill="#CCFF00"/>
        <rect x="255" y="103" width="190" height="16" rx="8" fill="#0A0B0A" stroke="#CCFF00" stroke-width="0.9"/>
        <text x="350" y="114" text-anchor="middle" fill="#CCFF00" font-family="DM Mono, monospace" font-size="7">PUBLIC HTTPS JPEGS + APPROVED QUEUE</text>

        <!-- Lane 2 -->
        <rect x="8" y="128" width="684" height="90" rx="8" fill="#141613" stroke="#252922"/>
        <text x="20" y="145" fill="#9BE7FF" font-family="DM Mono, monospace" font-size="8.5" letter-spacing="1.2">PHASE B · DAILY AUTO-PUBLISH (6:00 PM LOCAL — STRICTLY 1 APPROVED CAROUSEL)</text>

        <rect x="20" y="154" width="132" height="54" rx="6" fill="#1D211B" stroke="#30352D"/>
        <text x="30" y="171" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="9.5" font-weight="700">5. Cron / Trigger</text>
        <text x="30" y="184" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="7.5">GitHub Actions / AGY</text>
        <text x="30" y="195" fill="#7C8177" font-family="DM Mono, monospace" font-size="6.8">18h spacing + quota chk</text>

        <path d="M154 181 L170 181" stroke="#9BE7FF" stroke-width="1.6"/>
        <polygon points="168,177 176,181 168,185" fill="#9BE7FF"/>

        <rect x="178" y="154" width="160" height="54" rx="6" fill="#1D211B" stroke="#30352D"/>
        <text x="188" y="171" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="9.5" font-weight="700">6. Meta 2-Step Containers</text>
        <text x="188" y="184" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="7.5">Child × N &rarr; Parent CAROUSEL</text>
        <text x="188" y="195" fill="#9BE7FF" font-family="DM Mono, monospace" font-size="6.8">created at pub time + retry</text>

        <path d="M340 181 L356 181" stroke="#9BE7FF" stroke-width="1.6"/>
        <polygon points="354,177 362,181 354,185" fill="#9BE7FF"/>

        <rect x="364" y="154" width="148" height="54" rx="6" fill="#1D211B" stroke="#30352D"/>
        <text x="374" y="171" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="9.5" font-weight="700">7. Publish &amp; Reconcile</text>
        <text x="374" y="184" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="7.5">POST /media_publish</text>
        <text x="374" y="195" fill="#FF9472" font-family="DM Mono, monospace" font-size="6.8">0 duplicates on 5xx/2207006</text>

        <path d="M514 181 L530 181" stroke="#9BE7FF" stroke-width="1.6"/>
        <polygon points="528,177 536,181 528,185" fill="#9BE7FF"/>

        <rect x="538" y="154" width="142" height="54" rx="6" fill="#1D211B" stroke="#9BE7FF" stroke-width="1.2"/>
        <text x="548" y="171" fill="#9BE7FF" font-family="Inter, sans-serif" font-size="9.5" font-weight="700">8. Log &amp; Git Sync</text>
        <text x="548" y="184" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="7.5">published_log.json</text>
        <text x="548" y="195" fill="#B9BDB4" font-family="DM Mono, monospace" font-size="6.8">permalink + anti-repeat</text>

        <defs>
          <marker id="arrL" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#CCFF00"/>
          </marker>
        </defs>
      </svg>
    </div>

    <!-- 6 Non-Negotiable Safety Laws -->
    <div>
      <div class="sec-label">THE 6 NON-NEGOTIABLE REACH-SAFETY LAWS</div>
      <div class="grid-3">
        <div class="card card-accent-bar">
          <div class="pill-num">LAW 01</div>
          <div class="card-title">Official Graph API Only</div>
          <p class="card-copy">Strictly <code class="ic">graph.facebook.com/v27.0</code> with <code class="ic">Bearer</code> headers. Zero headless login bots, cookie scraping, or auto-DMs/likes.</p>
        </div>
        <div class="card card-accent-bar">
          <div class="pill-num">LAW 02</div>
          <div class="card-title">Zero Unapproved Posts</div>
          <p class="card-copy">Publisher filters strictly for <code class="ic">status == "approved"</code>. If empty at 6 PM, it skips cleanly and alerts you&mdash;never touches a <code class="ic">draft</code>.</p>
        </div>
        <div class="card card-accent-bar">
          <div class="pill-num">LAW 03</div>
          <div class="card-title">1 Post/Day + 18h Guard</div>
          <p class="card-copy">Hard cap of 1 carousel per run plus an 18-hour minimum spacing check against <code class="ic">published_log.json</code> to stop burst posting.</p>
        </div>
        <div class="card card-accent-bar">
          <div class="pill-num">LAW 04</div>
          <div class="card-title">Just-In-Time Containers</div>
          <p class="card-copy">Meta deletes unused media containers after 24h. Always create child &amp; parent containers right at 6:00 PM with retry backoff.</p>
        </div>
        <div class="card card-accent-bar">
          <div class="pill-num">LAW 05</div>
          <div class="card-title">Reconcile Before Retry</div>
          <p class="card-copy">On uncertain <code class="ic">media_publish</code> errors, verify recent live posts via <code class="ic">GET /media</code> first so you never double-publish.</p>
        </div>
        <div class="card card-accent-bar">
          <div class="pill-num">LAW 06</div>
          <div class="card-title">Zero Repeated Content</div>
          <p class="card-copy">Every topic slug, hook hash, caption hash, slide URL hash, and Jaccard similarity is checked against <code class="ic">published_log.json</code>.</p>
        </div>
      </div>
    </div>

    <!-- Repo File Anatomy -->
    <div class="grid-2" style="margin-top:auto;">
      <div class="card-dark" style="padding:3.2mm 3.6mm;">
        <div class="sec-label">REPOSITORY ANATOMY (SELF-CONTAINED REPO)</div>
        <pre class="code" style="border:none; padding:0; background:transparent; font-size:6.1pt; line-height:1.48;"><span class="c-key">client-ig-carousels/</span>
├── <span class="c-str">AGENTS.md</span>                <span class="c-com"># AI voice &amp; weekly SOP</span>
├── <span class="c-str">.agents/rules/</span>           <span class="c-com"># carousel-design.md</span>
├── <span class="c-str">config.json</span>              <span class="c-com"># IG ID, repo &amp; guards</span>
├── <span class="c-str">queue.json</span>               <span class="c-com"># draft/approved/published</span>
├── <span class="c-str">published_log.json</span>       <span class="c-com"># anti-repeat ledger</span>
├── <span class="c-str">assets/&lt;id&gt;/slide_01..07</span> <span class="c-com"># public 1080×1350 JPEGs</span>
├── <span class="c-str">scripts/</span>                 <span class="c-com"># renderer, queue, publisher</span>
├── <span class="c-str">tests/test_pipeline.py</span>   <span class="c-com"># mock-Meta unit suite</span>
└── <span class="c-str">.github/workflows/</span>       <span class="c-com"># daily-publish.yml ($0)</span></pre>
      </div>
      <div class="card">
        <div class="sec-label">WHY GITHUB RAW AS THE IMAGE CDN?</div>
        <ul class="clean">
          <li><strong>Meta requires public HTTPS URLs</strong> returning <code class="ic">image/jpeg</code> &lt; 8 MB (Meta&rsquo;s servers pull the images; you do not upload binary bytes).</li>
          <li><strong>$0/month forever</strong> on a public GitHub repo via <code class="ic">raw.githubusercontent.com/&lt;owner&gt;/&lt;repo&gt;/main/assets/...</code>.</li>
          <li><strong>Full Git audit trail:</strong> every slide version, approval timestamp, and published permalink is tracked in Git commits.</li>
          <li><strong>Security rule:</strong> keep the asset repo public, and <em>never</em> commit tokens&mdash;store <code class="ic">INSTAGRAM_ACCESS_TOKEN</code> exclusively in GitHub Secrets / env vars.</li>
        </ul>
      </div>
    </div>
  </main>

  <footer class="p-footer">
    <span>SECTION 01 &middot; END-TO-END SYSTEM ARCHITECTURE</span>
    <span><strong>02</strong> / 08</span>
  </footer>
</section>

<!-- ==================== PAGE 3: DESIGN ENGINE & SAFE ZONE ==================== -->
<section class="page page-light" data-page="3">
  <header class="p-header">
    <div class="p-brand">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none">
        <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="#C6C8BF"/>
        <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#0A0B0A"/>
      </svg>
      <span>INSTAGRAM CAROUSEL AUTOMATION BLUEPRINT</span>
    </div>
    <span class="p-section-tag">02 · DESIGN ENGINE</span>
  </header>

  <main class="p-body">
    <div>
      <h1 class="h1-page">Programmatic <span class="hl-light">1080&times;1350</span> Engine &amp; 2026 Safe Zone</h1>
      <p class="h1-sub">Render editorial HTML/CSS in headless Chromium + Pillow for real kerning, balanced line wraps, frosted pills, and automated pixel-exact bounding-box QA on every slide.</p>
    </div>

    <div class="grid-2" style="grid-template-columns: minmax(0, 0.84fr) minmax(0, 1.16fr); gap: 3.2mm;">
      <!-- Left: 2026 Safe Zone Blueprint SVG -->
      <div class="svg-wrap-dark" style="display:flex; flex-direction:column; justify-content:space-between; padding:2.4mm 2.8mm;">
        <div class="sec-label" style="margin-bottom:1mm;">2026 PROFILE-GRID SAFE ZONE (4:5 &rarr; 3:4)</div>
        <svg viewBox="0 0 270 330" width="100%" style="display:block; max-height:92mm; margin:0 auto;" xmlns="http://www.w3.org/2000/svg">
          <!-- Outer 1080x1350 frame scaled 0.222 -> 240x300 at (15,15) -->
          <rect x="15" y="15" width="240" height="300" rx="6" fill="#0A0B0A" stroke="#5A6056" stroke-width="1.2"/>
          <!-- 3:4 Profile Grid Crop Trim (~34px each side => ~7.6px each side in SVG) -->
          <rect x="15" y="15" width="8" height="300" fill="rgba(255,69,26,0.28)"/>
          <rect x="247" y="15" width="8" height="300" fill="rgba(255,69,26,0.28)"/>
          <line x1="23" y1="15" x2="23" y2="315" stroke="#FF451A" stroke-width="1" stroke-dasharray="3 2"/>
          <line x1="247" y1="15" x2="247" y2="315" stroke="#FF451A" stroke-width="1" stroke-dasharray="3 2"/>

          <!-- Hard min safe zone (70px X -> 15.5px, 90px Y -> 20px) -->
          <rect x="31" y="35" width="208" height="260" fill="none" stroke="#9BE7FF" stroke-width="0.9" stroke-dasharray="4 2"/>

          <!-- Renderer Default Padding (92px X -> 20.4px, 96px Y -> 21.3px) -->
          <rect x="36" y="37" width="198" height="256" rx="4" fill="#141613" stroke="#CCFF00" stroke-width="1.3"/>

          <!-- Native Instagram 1/7 Badge Exclusion -->
          <rect x="208" y="21" width="32" height="14" rx="7" fill="rgba(255,255,255,0.16)" stroke="#FF9472" stroke-width="0.8"/>
          <text x="224" y="31" text-anchor="middle" fill="#FF9472" font-family="DM Mono, monospace" font-size="7">1/7</text>

          <!-- Top Header Lockup inside safe zone -->
          <rect x="44" y="45" width="8" height="8" rx="1.5" fill="#CCFF00"/>
          <text x="57" y="52" fill="#8C9187" font-family="DM Mono, monospace" font-size="7">BUSINESS MECHANICS</text>
          <line x1="44" y1="60" x2="226" y2="60" stroke="#252922" stroke-width="1"/>

          <!-- Sample Cover Visual + Headline -->
          <rect x="44" y="70" width="182" height="72" rx="6" fill="#1D211B" stroke="#2C3029"/>
          <circle cx="135" cy="106" r="22" fill="none" stroke="#CCFF00" stroke-width="2"/>
          <rect x="125" y="96" width="20" height="20" rx="3" fill="rgba(204,255,0,0.25)"/>

          <text x="44" y="166" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="14" font-weight="900">Why &ldquo;unlimited&rdquo;</text>
          <text x="44" y="184" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="14" font-weight="900">plans <tspan fill="#CCFF00">quietly</tspan></text>
          <text x="44" y="202" fill="#F5F5F0" font-family="Inter, sans-serif" font-size="14" font-weight="900">broke in AI.</text>
          <text x="44" y="220" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="7.8">5–10 words · readable as grid thumb</text>

          <!-- Bottom Footer Lockup inside safe zone -->
          <line x1="44" y1="268" x2="226" y2="268" stroke="#252922" stroke-width="1"/>
          <text x="44" y="282" fill="#F5F5F0" font-family="DM Mono, monospace" font-size="7.5">@clienthandle</text>
          <rect x="155" y="273" width="38" height="12" rx="6" fill="#CCFF00"/>
          <text x="174" y="282" text-anchor="middle" fill="#0A0B0A" font-family="DM Mono, monospace" font-size="6.5" font-weight="700">SWIPE &rarr;</text>
          <text x="200" y="282" fill="#B9BDB4" font-family="DM Mono, monospace" font-size="7">01/07</text>

          <!-- Dimension Labels -->
          <text x="135" y="11" text-anchor="middle" fill="#B9BDB4" font-family="DM Mono, monospace" font-size="7">1080 px (4:5 PORTRAIT)</text>
          <text x="135" y="326" text-anchor="middle" fill="#FF451A" font-family="DM Mono, monospace" font-size="6.7">RED = 34px 3:4 TRIM · BLUE = 70/90px MIN · LIME = 92/96px PAD</text>
        </svg>
      </div>

      <!-- Right: Engine specs + 3 Style Packs -->
      <div style="display:flex; flex-direction:column; gap:2.6mm;">
        <div class="card" style="padding:2.8mm 3.4mm;">
          <div class="sec-label" style="margin-bottom:1.2mm;">RENDER PIPELINE &amp; AUTOMATED QA (<code class="ic">scripts/renderer.py</code>)</div>
          <ul class="clean" style="gap:1mm;">
            <li style="font-size:7.5pt; line-height:1.34;"><strong>Viewport &amp; Format:</strong> <code class="ic">1080&times;1350</code> &rarr; Pillow baseline RGB JPEG (<code class="ic">progressive=False</code>, <code class="ic">quality=94</code>, <code class="ic">subsampling=0</code>, <code class="ic">&lt; 8 MB</code>).</li>
            <li style="font-size:7.5pt; line-height:1.34;"><strong>Zero-Overflow JS Guard:</strong> Checks <code class="ic">getBoundingClientRect()</code> across all headings, cards &amp; lockups; aborts if <code class="ic">x &lt; 70</code>, <code class="ic">x &gt; 1010</code>, <code class="ic">y &lt; 90</code>, <code class="ic">y &gt; 1260</code>.</li>
            <li style="font-size:7.5pt; line-height:1.34;"><strong>System Fonts (apt):</strong> <code class="ic">fonts-inter</code> (<code class="ic">Inter Display</code>), <code class="ic">fonts-ibm-plex</code> (serif italic), <code class="ic">fonts-dm-mono</code>.</li>
            <li style="font-size:7.5pt; line-height:1.34;"><strong>Inline Syntax:</strong> <code class="ic">*accent*</code> (neon ink on dark / solid highlight on light), <code class="ic">**bold**</code>, <code class="ic">_italic_</code> + smart curly quotes.</li>
            <li style="font-size:7.5pt; line-height:1.34;"><strong>AI Visual Metaphors:</strong> Studio objects with <strong>zero embedded text</strong>; all crisp typography rendered in HTML/CSS.</li>
          </ul>
        </div>

        <div class="card" style="padding:2.8mm 3.4mm;">
          <div class="sec-label" style="margin-bottom:1.4mm;">3 BUILT-IN WEEKLY STYLE PACKS (1-KEY THEME SWITCH)</div>
          <div class="grid-3" style="gap:2mm;">
            <div style="background:#0A0B0A; color:#F5F5F0; border-radius:2mm; padding:2.1mm;">
              <div style="font-family:'DM Mono',monospace; font-size:6.3pt; color:#CCFF00;">volt_lime</div>
              <div style="font-size:6.4pt; color:#B9BDB4; margin-top:0.6mm;">Obsidian &middot; Chalk &middot; Lime</div>
              <div class="swatch-row" style="margin-top:1.3mm;">
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#0A0B0A; border-color:#444;"></span>
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#F2F2EE;"></span>
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#CCFF00;"></span>
              </div>
            </div>
            <div style="background:#09090B; color:#F5F5F0; border-radius:2mm; padding:2.1mm;">
              <div style="font-family:'DM Mono',monospace; font-size:6.3pt; color:#FF451A;">solar_ember</div>
              <div style="font-size:6.4pt; color:#B9BDB4; margin-top:0.6mm;">Carbon &middot; Alabaster &middot; Ember</div>
              <div class="swatch-row" style="margin-top:1.3mm;">
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#09090B; border-color:#444;"></span>
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#F6F4F0;"></span>
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#FF451A;"></span>
              </div>
            </div>
            <div style="background:#0F0E0D; color:#F5F5F0; border-radius:2mm; padding:2.1mm;">
              <div style="font-family:'DM Mono',monospace; font-size:5.7pt; letter-spacing:-0.02em; color:#F27457;">editorial_vermilion</div>
              <div style="font-size:6.4pt; color:#B9BDB4; margin-top:0.6mm;">Ink &middot; Cream &middot; Vermilion</div>
              <div class="swatch-row" style="margin-top:1.3mm;">
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#0F0E0D; border-color:#444;"></span>
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#F3EFE6;"></span>
                <span class="swatch" style="width:4.8mm; height:4.8mm; background:#D9381E;"></span>
              </div>
            </div>
          </div>
          <p class="card-copy" style="margin-top:1.5mm; font-size:7pt; line-height:1.34;">Add any client palette in <code class="ic">STYLE_PACKS</code> (12 tokens) &mdash; <code class="ic">accent_ink</code> automatically guarantees WCAG contrast on light highlighter blocks &amp; cards.</p>
        </div>
      </div>
    </div>

    <!-- 8 Modular Layouts Table -->
    <div style="margin-top:auto;">
      <div class="sec-label" style="margin-bottom:1.3mm;">THE 8 MODULAR SLIDE LAYOUTS (NEVER REPEAT CONSECUTIVE BODY LAYOUTS)</div>
      <table class="tbl" style="font-size:7.1pt; line-height:1.28;">
        <thead>
          <tr>
            <th style="width:17%; padding:1.7mm 2.2mm;">Layout Key</th>
            <th style="width:14%; padding:1.7mm 2.2mm;">Typical Role</th>
            <th style="width:36%; padding:1.7mm 2.2mm;">JSON Spec Fields</th>
            <th style="width:33%; padding:1.7mm 2.2mm;">Visual Signature &amp; Rhythm</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">cover_hook</code></td>
            <td style="padding:1.45mm 2.2mm;">Slide 1 (Dark)</td>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">headline</code> (5–10w), <code class="ic">subtitle</code>, <code class="ic">badge</code>, opt <code class="ic">image_path</code></td>
            <td style="padding:1.45mm 2.2mm;">Ambient glow + geometric/image anchor + <code class="ic">SWIPE &rarr;</code> pill</td>
          </tr>
          <tr>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">stat_row</code></td>
            <td style="padding:1.45mm 2.2mm;">Proof (Light)</td>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">headline</code>, <code class="ic">rows[{value,label,detail}]</code>, <code class="ic">note</code></td>
            <td style="padding:1.45mm 2.2mm;">Bold left display numerals separated by editorial hairlines</td>
          </tr>
          <tr>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">step_pill</code></td>
            <td style="padding:1.45mm 2.2mm;">Mechanic (Dark)</td>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">badge</code>, <code class="ic">headline</code>, <code class="ic">body</code>, opt <code class="ic">callout</code></td>
            <td style="padding:1.45mm 2.2mm;">Frosted glass pill + serif takeaway with <code class="ic">::before</code> bar</td>
          </tr>
          <tr>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">visual_metaphor</code></td>
            <td style="padding:1.45mm 2.2mm;">Break (L/D)</td>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">image_path</code>, <code class="ic">ribbon</code>, <code class="ic">headline</code>, <code class="ic">body</code></td>
            <td style="padding:1.45mm 2.2mm;">Framed 3:2 studio metaphor + solid accent ticker strip</td>
          </tr>
          <tr>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">contrast_split</code></td>
            <td style="padding:1.45mm 2.2mm;">Compare (Light)</td>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">left_label/text</code>, <code class="ic">right_label/text</code>, <code class="ic">note</code></td>
            <td style="padding:1.45mm 2.2mm;">Muted card stacked over inverted accent-bordered card</td>
          </tr>
          <tr>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">lime_card</code></td>
            <td style="padding:1.45mm 2.2mm;">Checklist (Dark)</td>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">badge</code>, <code class="ic">headline</code>, <code class="ic">points[{title,detail}]</code></td>
            <td style="padding:1.45mm 2.2mm;">High-impact solid accent card with numbered badges</td>
          </tr>
          <tr>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">pill_stack</code></td>
            <td style="padding:1.45mm 2.2mm;">Takeaways</td>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">headline</code>, <code class="ic">body</code>, <code class="ic">pills["...", "..."]</code></td>
            <td style="padding:1.45mm 2.2mm;">Stacked numbered solid accent horizontal takeaway pills</td>
          </tr>
          <tr>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">cta_close</code></td>
            <td style="padding:1.45mm 2.2mm;">Final (Dark)</td>
            <td style="padding:1.45mm 2.2mm;"><code class="ic">eyebrow</code>, <code class="ic">headline</code>, <code class="ic">body</code>, <code class="ic">cta_button</code></td>
            <td style="padding:1.45mm 2.2mm;">Large accent quote glyph + mental model + CTA pill</td>
          </tr>
        </tbody>
      </table>
    </div>
  </main>

  <footer class="p-footer">
    <span>SECTION 02 &middot; DESIGN ENGINE &amp; 2026 SAFE-ZONE SPECIFICATION</span>
    <span><strong>03</strong> / 08</span>
  </footer>
</section>

<!-- ==================== PAGE 4: QUEUE, ANTI-REPEAT & CLI ==================== -->
<section class="page page-light" data-page="4">
  <header class="p-header">
    <div class="p-brand">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none">
        <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="#C6C8BF"/>
        <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#0A0B0A"/>
      </svg>
      <span>INSTAGRAM CAROUSEL AUTOMATION BLUEPRINT</span>
    </div>
    <span class="p-section-tag">03 · QUEUE &amp; CLI</span>
  </header>

  <main class="p-body">
    <div>
      <h1 class="h1-page">Queue State Machine, <span class="hl-light">Anti-Repeat</span> &amp; CLI</h1>
      <p class="h1-sub">Atomic JSON persistence, strict human approval gating, mid-week urgent post promotion, and 5-layer duplicate blocking ensure zero content fatigue or corrupted queues.</p>
    </div>

    <!-- State Machine SVG -->
    <div class="svg-wrap-dark">
      <div class="sec-label" style="margin-bottom:1.2mm;">CAROUSEL LIFECYCLE STATE MACHINE (<code class="ic">queue.json</code> &rarr; <code class="ic">published_log.json</code>)</div>
      <svg viewBox="0 0 700 118" width="100%" xmlns="http://www.w3.org/2000/svg" style="display:block;">
        <!-- Node 1: Planned Stub -->
        <rect x="10" y="22" width="114" height="48" rx="6" fill="#1D211B" stroke="#5A6056" stroke-dasharray="4 2"/>
        <text x="67" y="42" text-anchor="middle" fill="#B9BDB4" font-family="DM Mono, monospace" font-size="8">draft (stub)</text>
        <text x="67" y="56" text-anchor="middle" fill="#7C8177" font-family="Inter, sans-serif" font-size="7">slides: [] (roadmap)</text>

        <path d="M126 46 L150 46" stroke="#CCFF00" stroke-width="1.5"/>
        <polygon points="148,42 155,46 148,50" fill="#CCFF00"/>
        <text x="140" y="36" text-anchor="middle" fill="#9FA59A" font-family="DM Mono, monospace" font-size="5.8">render</text>

        <!-- Node 2: Rendered Draft -->
        <rect x="157" y="22" width="118" height="48" rx="6" fill="#1D211B" stroke="#9BE7FF"/>
        <text x="216" y="42" text-anchor="middle" fill="#9BE7FF" font-family="DM Mono, monospace" font-size="8">draft (ready)</text>
        <text x="216" y="56" text-anchor="middle" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="7">7 JPEGs · NEVER auto-pub</text>

        <path d="M277 46 L307 46" stroke="#CCFF00" stroke-width="1.5"/>
        <polygon points="305,42 312,46 305,50" fill="#CCFF00"/>
        <text x="294" y="38" text-anchor="middle" fill="#CCFF00" font-family="DM Mono, monospace" font-size="6">approve</text>

        <!-- Node 3: Approved -->
        <rect x="314" y="22" width="114" height="48" rx="6" fill="#CCFF00"/>
        <text x="371" y="42" text-anchor="middle" fill="#0A0B0A" font-family="DM Mono, monospace" font-size="8.5" font-weight="700">approved</text>
        <text x="371" y="56" text-anchor="middle" fill="#252922" font-family="Inter, sans-serif" font-size="7">promote / swap OK</text>

        <path d="M430 46 L458 46" stroke="#CCFF00" stroke-width="1.5"/>
        <polygon points="456,42 463,46 456,50" fill="#CCFF00"/>
        <text x="446" y="38" text-anchor="middle" fill="#7C8177" font-family="DM Mono, monospace" font-size="6">6 PM run</text>

        <!-- Node 4: Publishing -->
        <rect x="465" y="22" width="104" height="48" rx="6" fill="#1D211B" stroke="#FF9472"/>
        <text x="517" y="42" text-anchor="middle" fill="#FF9472" font-family="DM Mono, monospace" font-size="8">publishing</text>
        <text x="517" y="56" text-anchor="middle" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="7">container_id saved</text>

        <!-- OK branch -->
        <path d="M571 36 L596 36" stroke="#CCFF00" stroke-width="1.5"/>
        <polygon points="594,32 601,36 594,40" fill="#CCFF00"/>

        <rect x="603" y="12" width="88" height="44" rx="6" fill="#16301C" stroke="#4ADE80"/>
        <text x="647" y="31" text-anchor="middle" fill="#4ADE80" font-family="DM Mono, monospace" font-size="8.2" font-weight="700">published</text>
        <text x="647" y="45" text-anchor="middle" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="6.8">+ log &amp; permalink</text>

        <!-- Uncertain branch -->
        <path d="M571 58 L586 58 L586 88 L596 88" fill="none" stroke="#FF451A" stroke-width="1.3"/>
        <polygon points="594,84 601,88 594,92" fill="#FF451A"/>

        <rect x="603" y="68" width="88" height="40" rx="6" fill="#321612" stroke="#FF451A"/>
        <text x="647" y="85" text-anchor="middle" fill="#FF8C6B" font-family="DM Mono, monospace" font-size="6.8">needs_manual</text>
        <text x="647" y="98" text-anchor="middle" fill="#B9BDB4" font-family="Inter, sans-serif" font-size="6.5">halt (0 dupes)</text>

        <!-- Auth / pre-publish revert arrow -->
        <path d="M517 70 L517 95 L371 95 L371 74" fill="none" stroke="#9BE7FF" stroke-width="1.1" stroke-dasharray="3 2"/>
        <polygon points="367,76 371,70 375,76" fill="#9BE7FF"/>
        <text x="444" y="108" text-anchor="middle" fill="#9BE7FF" font-family="DM Mono, monospace" font-size="6.5">auth / non-uncertain error reverts safely to approved</text>
      </svg>
    </div>

    <!-- 2-Column Split: 5-Layer Duplicate Engine + Option A Quality Gate -->
    <div class="grid-2">
      <div class="card">
        <div class="sec-label">5-LAYER ANTI-REPEAT ENGINE (<code class="ic">check_duplicates</code>)</div>
        <p class="card-copy" style="margin-bottom:2mm;">Runs at <code class="ic">add-draft</code> AND again right before <code class="ic">publisher.py</code> posts, checking both <code class="ic">queue.json</code> and <code class="ic">published_log.json</code>:</p>
        <ul class="clean">
          <li><strong>Layer 1 &mdash; Topic Slug:</strong> Exact match on normalized <code class="ic">topic_slug</code>.</li>
          <li><strong>Layer 2 &mdash; Hook Fingerprint:</strong> SHA-256 of lowercase, markup-stripped hook.</li>
          <li><strong>Layer 3 &mdash; Caption Fingerprint:</strong> SHA-256 of combined caption + hashtags.</li>
          <li><strong>Layer 4 &mdash; Topic Similarity:</strong> Meaningful-token Jaccard overlap <code class="ic">&ge; 65%</code> rejected.</li>
          <li><strong>Layer 5 &mdash; Hook &amp; Media Hash:</strong> Jaccard hook <code class="ic">&ge; 70%</code> + slide URLs <code class="ic">media_hash</code> rejected.</li>
        </ul>
      </div>

      <div class="card">
        <div class="sec-label">AUTOMATED CONTENT QUALITY GATE (<code class="ic">validate_carousel_spec</code>)</div>
        <p class="card-copy" style="margin-bottom:2mm;">Bad AI output fails fast before rendering a single pixel:</p>
        <ul class="clean">
          <li><strong>Slide Count:</strong> Strictly <code class="ic">2–20</code> slides (recommended editorial arc: <code class="ic">7</code> slides).</li>
          <li><strong>Slide 1 Hook Length:</strong> Strictly <code class="ic">5–10 words</code> for thumbnail legibility.</li>
          <li><strong>Body Slide Density:</strong> Strictly <code class="ic">&le; 40 words</code> per slide (target 20–35).</li>
          <li><strong>Layout Variety:</strong> Rejects identical layouts on consecutive body slides.</li>
          <li><strong>Accessibility &amp; SEO:</strong> Mandatory <code class="ic">alt_text</code> on every slide; strictly <code class="ic">3–5</code> hashtags; combined caption <code class="ic">&le; 2,200</code> chars.</li>
          <li><strong>Stub Guard:</strong> <code class="ic">approve</code> refuses any draft with <code class="ic">&lt; 2</code> rendered slides.</li>
        </ul>
      </div>
    </div>

    <!-- CLI Cheat Sheet -->
    <div class="card-dark" style="margin-top:auto;">
      <div class="sec-label">COMPLETE OPERATOR CLI CHEAT SHEET</div>
      <pre class="code" style="border:none; padding:0; background:transparent; font-size:7pt;"><span class="c-com"># 1. Inspect approved queue, rendered drafts, unrendered roadmap stubs &amp; published total</span>
python3 scripts/queue_manager.py <span class="c-key">status</span>

<span class="c-com"># 2. Validate, render 1080x1350 JPEGs &amp; enqueue draft (use --replace to fill a planned stub)</span>
python3 scripts/queue_manager.py <span class="c-key">add-draft</span> specs/c01.json <span class="c-str">--replace</span>

<span class="c-com"># 3. Approve a full weekly batch AFTER human review (refuses unrendered stubs)</span>
python3 scripts/queue_manager.py <span class="c-key">approve</span> <span class="c-str">--batch 2026-w53</span>

<span class="c-com"># 4. Mid-week urgent post: insert at front OR promote/swap existing carousel</span>
python3 scripts/queue_manager.py <span class="c-key">add-draft</span> timely.json <span class="c-str">--front --approve</span>
python3 scripts/queue_manager.py <span class="c-key">promote</span> &lt;id&gt; [<span class="c-str">--approve</span>]  |  <span class="c-key">swap</span> &lt;id1&gt; &lt;id2&gt;  |  <span class="c-key">drop</span> &lt;id&gt; <span class="c-str">--delete-assets</span>

<span class="c-com"># 5. Verify live Meta token &amp; 24h quota | Dry-run next approved | Live publish + git commit/push</span>
python3 scripts/publisher.py <span class="c-key">verify</span>
python3 scripts/publisher.py <span class="c-key">run</span> <span class="c-str">--dry-run</span>
python3 scripts/publisher.py <span class="c-key">run</span> <span class="c-str">--git-sync</span>

<span class="c-com"># 6. Run full mock-Meta integration test suite (zero live API calls needed)</span>
python3 -m unittest discover -s tests -v</pre>
    </div>
  </main>

  <footer class="p-footer">
    <span>SECTION 03 &middot; QUEUE STATE MACHINE, ANTI-REPEAT &amp; CLI</span>
    <span><strong>04</strong> / 08</span>
  </footer>
</section>

<!-- ==================== PAGE 5: META GRAPH API & GOTCHAS ==================== -->
<section class="page page-light" data-page="5">
  <header class="p-header">
    <div class="p-brand">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none">
        <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="#C6C8BF"/>
        <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#0A0B0A"/>
      </svg>
      <span>INSTAGRAM CAROUSEL AUTOMATION BLUEPRINT</span>
    </div>
    <span class="p-section-tag">04 · META API v27.0</span>
  </header>

  <main class="p-body">
    <div>
      <h1 class="h1-page">Meta Graph API <span class="hl-light">v27.0</span> &amp; Production Error Playbook</h1>
      <p class="h1-sub">Exact publish-time container choreography, Bearer-only authentication, and every real-world edge case that breaks naive Instagram automation scripts.</p>
    </div>

    <!-- 4-Step Publish Sequence Cards -->
    <div class="grid-4">
      <div class="card-dark">
        <div class="pill-num">STEP 01</div>
        <div class="card-title">Live Quota Check</div>
        <p class="card-copy"><code class="ic" style="font-size:6.3pt;">GET /{uid}/content_<wbr>publishing_limit</code><br><br>Reads live <code class="ic">quota_total</code> (50 or 100) &amp; <code class="ic">quota_usage</code>. Skips if <code class="ic">remaining &le; 0</code>.</p>
      </div>
      <div class="card-dark">
        <div class="pill-num">STEP 02</div>
        <div class="card-title">Child Containers</div>
        <p class="card-copy"><code class="ic">POST /{uid}/media</code><br><br>One per slide with <code class="ic">is_carousel_item: true</code>, <code class="ic">image_url</code>, and native <code class="ic">alt_text</code>. Poll &rarr; <code class="ic">FINISHED</code>.</p>
      </div>
      <div class="card-dark">
        <div class="pill-num">STEP 03</div>
        <div class="card-title">Parent Container</div>
        <p class="card-copy"><code class="ic">POST /{uid}/media</code><br><br><code class="ic">media_type: "CAROUSEL"</code>, <code class="ic">children: [...]</code>, <code class="ic">caption</code>. Save <code class="ic">container_id</code> before publish.</p>
      </div>
      <div class="card-dark">
        <div class="pill-num">STEP 04</div>
        <div class="card-title">Publish &amp; Verify</div>
        <p class="card-copy"><code class="ic">POST /{uid}/media_publish</code><br><br>Pass <code class="ic">creation_id</code>. Fetch live <code class="ic">permalink</code> via <code class="ic">GET /{media_id}</code> &amp; write log.</p>
      </div>
    </div>

    <!-- Exact JSON Payloads -->
    <div class="grid-2">
      <div class="card-dark">
        <div class="sec-label">CHILD SLIDE REQUEST (BEARER HEADER ONLY)</div>
        <pre class="code" style="border:none; padding:0; background:transparent; font-size:6.8pt;"><span class="c-key">POST</span> https://graph.facebook.com/v27.0/{ig_user_id}/media
<span class="c-str">Authorization:</span> Bearer $INSTAGRAM_ACCESS_TOKEN
<span class="c-str">Content-Type:</span> application/json

{
  <span class="c-key">"is_carousel_item"</span>: <span class="c-num">true</span>,
  <span class="c-key">"image_url"</span>: <span class="c-str">"https://raw.githubusercontent.com/.../slide_01.jpg"</span>,
  <span class="c-key">"alt_text"</span>: <span class="c-str">"Cover slide explaining negative working capital."</span>
}</pre>
      </div>
      <div class="card-dark">
        <div class="sec-label">PARENT CAROUSEL &amp; PUBLISH PAYLOADS</div>
        <pre class="code" style="border:none; padding:0; background:transparent; font-size:6.8pt;"><span class="c-com">// 1. Create CAROUSEL parent container (poll status_code == FINISHED)</span>
{
  <span class="c-key">"media_type"</span>: <span class="c-str">"CAROUSEL"</span>,
  <span class="c-key">"children"</span>: [<span class="c-str">"cid_1"</span>, <span class="c-str">"cid_2"</span>, <span class="c-str">"..."</span>, <span class="c-str">"cid_7"</span>],
  <span class="c-key">"caption"</span>: <span class="c-str">"Editorial caption...\n\n#tag1 #tag2 #tag3"</span>
}
<span class="c-com">// 2. Publish live (reconcile on 5xx / code 1,2 / 24-2207006!)</span>
<span class="c-key">POST</span> /{ig_user_id}/media_publish  {"creation_id": "parent_cid"}</pre>
      </div>
    </div>

    <!-- Battle-Tested Error & Gotchas Table -->
    <div style="margin-top:auto;">
      <div class="sec-label">BATTLE-TESTED PRODUCTION GOTCHAS &amp; RECOVERY MATRIX</div>
      <table class="tbl">
        <thead>
          <tr>
            <th style="width:22%;">Error / Failure Mode</th>
            <th style="width:32%;">Root Cause (Why Naive Bots Break)</th>
            <th style="width:46%;">Exact Engineered Fix in This Pipeline</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><span class="badge-mini badge-warn">code 190 / HTTP 401</span></td>
            <td>Access token expired, revoked, or missing permissions.</td>
            <td><strong>Zero retry loop.</strong> Revert item to <code class="ic">approved</code>, emit <code class="ic">auth_error: true</code>, exit code <code class="ic">2</code> to trigger instant operator alert.</td>
          </tr>
          <tr>
            <td><span class="badge-mini">2207052 / 2207003</span><br><span style="font-size:6.5pt;">2207032 · 2207053 · 2207008</span></td>
            <td>Meta&rsquo;s crawler transiently failed or timed out fetching JPEG from CDN.</td>
            <td>Automatic container creation + poll retry up to <strong>3 attempts</strong> with exponential backoff (<code class="ic">[5s, 15s, 30s]</code>).</td>
          </tr>
          <tr>
            <td><span class="badge-mini badge-warn">24 / 2207006 · 5xx · 1/2</span><br><span style="font-size:6.5pt;">on media_publish</span></td>
            <td><strong>Silent Double-Post Trap:</strong> Meta sometimes publishes the post live while returning an error &amp; keeping status <code class="ic">FINISHED</code>.</td>
            <td><code class="ic">reconcile_uncertain_publish()</code> checks <code class="ic">GET /{uid}/media?limit=5</code> within 5 min matching normalized caption; if unconfirmed, marks <code class="ic">needs_manual_check</code> &amp; halts.</td>
          </tr>
          <tr>
            <td><span class="badge-mini">HTTP 400 (#100)</span><br><span style="font-size:6.5pt;">field account_type</span></td>
            <td><code class="ic">account_type</code> exists on <code class="ic">graph.instagram.com</code>, NOT <code class="ic">graph.facebook.com</code> IG User nodes.</td>
            <td>Query strictly <code class="ic">fields=id,username</code> in <code class="ic">get_account_info()</code> for cross-host stability.</td>
          </tr>
          <tr>
            <td><span class="badge-mini">Errno -3 DNS Block</span><br><span style="font-size:6.5pt;">raw.githubusercontent</span></td>
            <td>Restricted/unattended VMs may allow <code class="ic">api.github.com</code> + Meta, but block <code class="ic">raw.githubusercontent.com</code> locally.</td>
            <td><code class="ic">check_slide_url()</code> falls back automatically to <code class="ic">gh api repos/{owner}/{repo}/contents/{path}?ref={branch}</code> while Meta fetches raw URLs publicly.</td>
          </tr>
          <tr>
            <td><span class="badge-mini">CSS &amp; JPEG Traps</span></td>
            <td>Progressive JPEGs rejected by Meta; <code class="ic">border-left</code> tapers around rounded corners; raw <code class="ic">r"\1\u201c"</code> crashes Python 3.12.</td>
            <td>Force Pillow <code class="ic">RGB</code> + <code class="ic">progressive=False</code>; use <code class="ic">::before</code> absolute accent bar; non-raw <code class="ic">"\\1\u201c"</code> in <code class="ic">smart_quotes()</code>.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </main>

  <footer class="p-footer">
    <span>SECTION 04 &middot; META GRAPH API v27.0 PROTOCOL &amp; ERROR RECOVERY</span>
    <span><strong>05</strong> / 08</span>
  </footer>
</section>

<!-- ==================== PAGE 6: CLIENT META SOP & DEPLOYMENT ==================== -->
<section class="page page-light" data-page="6">
  <header class="p-header">
    <div class="p-brand">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none">
        <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="#C6C8BF"/>
        <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#0A0B0A"/>
      </svg>
      <span>INSTAGRAM CAROUSEL AUTOMATION BLUEPRINT</span>
    </div>
    <span class="p-section-tag">05 · SETUP &amp; DEPLOY</span>
  </header>

  <main class="p-body">
    <div>
      <h1 class="h1-page">Zero-Expiry Meta Setup &amp; <span class="hl-light">3 Deployment Modes</span></h1>
      <p class="h1-sub">Onboard any client without waiting for Meta App Review, eliminate 60-day token churn with System User tokens, and choose the right hosting mode per tier.</p>
    </div>

    <!-- Meta Token Setup SOP -->
    <div class="grid-2" style="grid-template-columns: 1.25fr 0.75fr;">
      <div class="card">
        <div class="sec-label">5-STEP ZERO-EXPIRY CLIENT META TOKEN SOP</div>
        <ul class="clean">
          <li><strong>1. Professional Account + FB Page:</strong> Switch client IG to Business/Creator and link it to a Facebook Page inside their Meta Business Portfolio (<code class="ic">business.facebook.com</code>).</li>
          <li><strong>2. Create Business Meta App:</strong> At <code class="ic">developers.facebook.com</code>, create a <em>Business</em> app owned by that Business Portfolio and add the Instagram / FB Login for Business product.</li>
          <li><strong>3. Add Admin System User:</strong> In <em>Business Settings &rarr; Users &rarr; System Users</em>, create <code class="ic">IG Carousel Publisher</code> (Admin) and assign <strong>Full Control</strong> to the Page, IG Account, and Meta App.</li>
          <li><strong>4. Generate Never-Expiring Token:</strong> Select strictly 4 minimal scopes: <code class="ic">instagram_basic</code>, <code class="ic">instagram_content_publish</code>, <code class="ic">pages_show_list</code>, <code class="ic">pages_read_engagement</code>.</li>
          <li><strong>5. Pull <code class="ic">ig_user_id</code> &amp; Verify:</strong> Call <code class="ic">GET /v27.0/me/accounts?fields=id,name,instagram_business_account{id,username}</code> with Bearer header, copy the 17-digit ID to <code class="ic">config.json</code>, run <code class="ic">publisher.py verify</code>.</li>
        </ul>
      </div>

      <div class="card-lime" style="display:flex; flex-direction:column; justify-content:space-between;">
        <div>
          <div class="pill-num" style="background:#0A0B0A; color:#CCFF00;">AGENCY CHEAT CODE</div>
          <div class="card-title" style="font-size:11pt;">Skip Meta App Review Completely</div>
          <p class="card-copy" style="margin-top:1.5mm;">
            When the Meta App lives inside the <strong>client&rsquo;s own Business Portfolio</strong> (or your agency portfolio with Partner Access), its System User publishes directly to owned IG accounts in <strong>Standard Access</strong> mode&mdash;<strong>no Meta App Review required!</strong>
          </p>
        </div>
        <div style="border-top:1px solid rgba(10,11,10,0.2); padding-top:2.4mm; margin-top:2.5mm; font-family:'DM Mono',monospace; font-size:7pt;">
          TIME TO CONNECT: ~10 MINUTES<br>
          TOKEN LIFETIME: NEVER EXPIRES
        </div>
      </div>
    </div>

    <!-- 3 Deployment Modes -->
    <div>
      <div class="sec-label">CHOOSE YOUR DEPLOYMENT ARCHITECTURE</div>
      <table class="tbl">
        <thead>
          <tr>
            <th style="width:24%;">Deployment Mode</th>
            <th style="width:14%;">Infra Cost</th>
            <th style="width:31%;">How It Works</th>
            <th style="width:31%;">Best Client Fit</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>1. GitHub Actions Cron</strong><br><span class="badge-mini">CLIENT-OWNED</span></td>
            <td><strong>$0 / mo</strong><br>(public repo)</td>
            <td>Workflow runs daily at <code class="ic">12:30 UTC</code> (6:00 PM IST), executes <code class="ic">publisher.py run --git-sync</code> using Repo Secret, commits state back automatically.</td>
            <td><strong>Tier 1 Setup &amp; Handover</strong> clients who want zero recurring server fees and full ownership.</td>
          </tr>
          <tr>
            <td><strong>2. Antigravity Triggers</strong><br><span class="badge-mini">AI RETAINER</span></td>
            <td>Included in AGY</td>
            <td>Sunday 11 AM trigger drafts 7 carousels in chat; Daily 6 PM trigger runs publisher, inspects JSON output, and sends rich alerts.</td>
            <td><strong>Tier 2 High-Ticket Retainers</strong> where you supervise AI batch production + publishing end-to-end.</td>
          </tr>
          <tr>
            <td><strong>3. Agency Linux VPS</strong><br><span class="badge-mini">MULTI-CLIENT</span></td>
            <td><strong>$5 / mo</strong><br>(10–30 clients)</td>
            <td>Single Ubuntu VPS with per-client clones under <code class="ic">/srv/clients/&lt;name&gt;</code>, <code class="ic">chmod 600</code> env files, staggered cron + Telegram/Slack alerts.</td>
            <td><strong>Scaling Agencies</strong> managing 10+ client brands centrally with unified monitoring.</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Drop-In GitHub Actions YAML -->
    <div class="card-dark" style="margin-top:auto;">
      <div class="sec-label">DROP-IN ZERO-COST GITHUB ACTIONS WORKFLOW (<code class="ic">.github/workflows/daily-publish.yml</code>)</div>
      <pre class="code" style="border:none; padding:0; background:transparent; font-size:6.8pt;"><span class="c-key">name:</span> Daily Reach-Safe Instagram Publisher
<span class="c-key">on:</span>
  <span class="c-key">schedule:</span>   [{ <span class="c-key">cron:</span> <span class="c-str">"30 12 * * *"</span> }]  <span class="c-com"># 12:30 UTC == 6:00 PM IST (adjust for client TZ)</span>
  <span class="c-key">workflow_dispatch:</span> {}                 <span class="c-com"># Manual test button inside GitHub UI</span>
<span class="c-key">permissions:</span> { <span class="c-key">contents:</span> write }        <span class="c-com"># Allows committing queue.json &amp; published_log.json</span>
<span class="c-key">jobs:</span>
  <span class="c-key">publish:</span>
    <span class="c-key">runs-on:</span> ubuntu-latest
    <span class="c-key">steps:</span>
      - <span class="c-key">uses:</span> actions/checkout@v4
      - <span class="c-key">uses:</span> actions/setup-python@v5
        <span class="c-key">with:</span> { <span class="c-key">python-version:</span> <span class="c-str">"3.12"</span> }
      - <span class="c-key">env:</span>  { <span class="c-key">INSTAGRAM_ACCESS_TOKEN:</span> <span class="c-str">${{ secrets.INSTAGRAM_ACCESS_TOKEN }}</span> }
        <span class="c-key">run:</span> |
          git config user.name "ig-carousel-bot[bot]" &amp;&amp; git config user.email "bot@users.noreply.github.com"
          python3 scripts/publisher.py run --git-sync   <span class="c-com"># Full template in playbook/starter_template/</span></pre>
    </div>
  </main>

  <footer class="p-footer">
    <span>SECTION 05 &middot; CLIENT META API SETUP &amp; PRODUCTION DEPLOYMENT</span>
    <span><strong>06</strong> / 08</span>
  </footer>
</section>

<!-- ==================== PAGE 7: 15-MIN CLONE & AI PROMPT ==================== -->
<section class="page page-light" data-page="7">
  <header class="p-header">
    <div class="p-brand">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none">
        <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="#C6C8BF"/>
        <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#0A0B0A"/>
      </svg>
      <span>INSTAGRAM CAROUSEL AUTOMATION BLUEPRINT</span>
    </div>
    <span class="p-section-tag">06 · CLONE KIT</span>
  </header>

  <main class="p-body">
    <div>
      <h1 class="h1-page">15-Minute Client Clone &amp; <span class="hl-light">Build-From-Zero</span> Guide</h1>
      <p class="h1-sub">Everything a developer or AI coding agent needs to replicate this entire architecture for a brand-new paying client in one focused session.</p>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="sec-label">8-STEP BUILD-FROM-ZERO CHECKLIST</div>
        <ul class="clean">
          <li><strong>1. Provision Linux + Fonts:</strong> Install Python 3.12, <code class="ic">playwright</code>, <code class="ic">Pillow</code>, Chromium, plus <code class="ic">fonts-inter</code>, <code class="ic">fonts-ibm-plex</code>, <code class="ic">fonts-dm-mono</code>.</li>
          <li><strong>2. Bootstrap Client Repo:</strong> Run <code class="ic">playbook/starter_template/setup_client.sh --dir ../client-repo --handle @client ...</code> to clone scripts, tests, templates &amp; Actions YAML.</li>
          <li><strong>3. Brand System Extraction:</strong> Drop 4–6 client screenshots into <code class="ic">references/</code>; add their palette to <code class="ic">STYLE_PACKS</code> in <code class="ic">renderer.py</code> &amp; update <code class="ic">brand_mark_svg()</code>.</li>
          <li><strong>4. Lock Voice Rules:</strong> Customize <code class="ic">AGENTS.md</code> with the client&rsquo;s 4–6 pillars, audience language (English/Hinglish), regional examples, and fact-check rule.</li>
          <li><strong>5. Run Offline Unit Suite:</strong> Execute <code class="ic">python3 -m unittest discover -s tests -v</code> &mdash; verifies rendering, safe zones, duplicate guards, retries &amp; reconciliation.</li>
          <li><strong>6. Render Carousel #1 ONLY:</strong> Inspect all 7 JPEGs + a 3:4 profile grid preview with the client; lock visual polish and tone before batching 7 posts.</li>
          <li><strong>7. Connect Meta &amp; GitHub:</strong> Push to public GitHub repo, add <code class="ic">INSTAGRAM_ACCESS_TOKEN</code> to GitHub Secrets, run <code class="ic">publisher.py verify</code> &amp; <code class="ic">run --dry-run</code>.</li>
          <li><strong>8. Go Live on Schedule:</strong> Approve Week 1 (<code class="ic">approve --batch YYYY-wWW</code>), push <code class="ic">queue.json</code>, verify Day 1 live permalink at 6:00 PM.</li>
        </ul>
      </div>

      <div style="display:flex; flex-direction:column; gap:3.2mm;">
        <div class="card">
          <div class="sec-label">15-MINUTE BRAND EXTRACTION FORMULA</div>
          <p class="card-copy" style="margin-bottom:2mm;">Synthesize client screenshots into <strong>Option A (Single Signature Style)</strong>&mdash;ignore screenshot UI chrome, status bars, and watermarks:</p>
          <ul class="clean">
            <li><strong>3 Core Surfaces:</strong> 1 deep dark canvas, 1 warm light editorial canvas, 1 signature pop accent + high-contrast <code class="ic">accent_ink</code>.</li>
            <li><strong>Fixed Header/Footer Lockup:</strong> Top-left icon + pillar kicker; bottom-left <code class="ic">@handle</code>; bottom-right <code class="ic">01 / 07</code>; top-right always clean.</li>
            <li><strong>Weekly Style Rotation:</strong> Keep identical typography &amp; lockup, swap <code class="ic">style_pack</code> weekly (e.g. Week 1 Lime, Week 2 Ember) for feed freshness without breaking brand recognition.</li>
          </ul>
        </div>

        <div class="card-muted">
          <div class="sec-label">ONE-LINE CLIENT BOOTSTRAP COMMAND</div>
          <pre class="code" style="font-size:6.6pt; padding:2.5mm 3mm;">bash playbook/starter_template/setup_client.sh \
  --dir ../acme-ig-carousels \
  --handle <span class="c-str">"@acmebrand"</span> \
  --ig-user-id <span class="c-str">"17841400000000000"</span> \
  --gh-owner <span class="c-str">"AcmeOrg"</span> \
  --gh-repo <span class="c-str">"acme-ig-carousels"</span> \
  --timezone <span class="c-str">"Asia/Kolkata"</span></pre>
        </div>
      </div>
    </div>

    <!-- Pre-Launch Verification & Client Handover Strip -->
    <div>
      <div class="sec-label">PRE-LAUNCH VERIFICATION GATE (CHECK ALL 3 BEFORE HANDOVER)</div>
      <div class="grid-3">
        <div class="card card-accent-bar">
          <div class="pill-num">GATE 01 · CODE</div>
          <div class="card-title">Mock-Meta Unit Suite</div>
          <p class="card-copy">Run <code class="ic">unittest discover -s tests -v</code>: verifies baseline RGB JPEGs, safe bounds, draft lock, 2207052 retry &amp; reconciliation.</p>
        </div>
        <div class="card card-accent-bar">
          <div class="pill-num">GATE 02 · AUTH</div>
          <div class="card-title">Live Verify + Dry-Run</div>
          <p class="card-copy">Run <code class="ic">publisher.py verify</code> (<code class="ic">ok: true</code>, quota &gt; 0) and <code class="ic">run --dry-run</code> confirming public <code class="ic">image/jpeg</code> URLs.</p>
        </div>
        <div class="card card-accent-bar">
          <div class="pill-num">GATE 03 · CRAFT</div>
          <div class="card-title">3:4 Grid &amp; Tone Sign-Off</div>
          <p class="card-copy">Send Carousel #1 + simulated 3:4 profile grid crop; lock hook punchiness &amp; spacing before generating the full 7-day batch.</p>
        </div>
      </div>
    </div>

    <!-- Copy-Paste AI Prompt Cheat Code -->
    <div class="card-dark card-accent-bar" style="margin-top:auto;">
      <div class="sec-label">COPY-PASTE AI AGENT PROMPT &mdash; SPIN UP A NEW CLIENT IN ONE CHAT</div>
      <p class="card-copy" style="font-family:'DM Mono',monospace; font-size:7pt; line-height:1.48; color:#E7EBE2;">
        &ldquo;Build a reach-safe Instagram carousel automation repo for <span style="color:#CCFF00;">@[CLIENT_HANDLE]</span> in <span style="color:#CCFF00;">[NICHE]</span> using our <span style="color:#CCFF00;">instagram-carousel-automation</span> architecture. Synthesize the attached <span style="color:#CCFF00;">references/</span> screenshots into Option A (fixed dark/light/accent palette, Inter Display + Inter + IBM Plex Serif + DM Mono, consistent header/footer lockup). Enforce 1080&times;1350 baseline RGB JPEGs, 2026 3:4 profile-grid safe margins (&ge;70px sides, &ge;90px top/bottom), 5–10w Slide 1 hooks, &le;40w body slides, non-repeating modular layouts, alt_text, and 3–5 hashtags. Host assets in a public GitHub repo, publish strictly 1 <span style="color:#CCFF00;">approved</span> carousel/day at 6:00 PM <span style="color:#CCFF00;">[TIMEZONE]</span> via Meta Graph API v27.0 Bearer headers with 18h spacing, transient fetch retry (2207052), and uncertain media_publish reconciliation (never auto-publish drafts). Generate <strong>Carousel #1 ONLY</strong> first for my visual and tone approval.&rdquo;
      </p>
    </div>
  </main>

  <footer class="p-footer">
    <span>SECTION 06 &middot; 15-MINUTE CLIENT CLONE KIT &amp; AGENT PROMPT</span>
    <span><strong>07</strong> / 08</span>
  </footer>
</section>

<!-- ==================== PAGE 8: MONETIZATION & AGENCY SOP ==================== -->
<section class="page page-dark" data-page="8">
  <header class="p-header">
    <div class="p-brand">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none">
        <rect x="2" y="2" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="13.5" y="2" width="8.5" height="8.5" rx="1.5" fill="#2D312A"/>
        <rect x="13.5" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#CCFF00"/>
        <rect x="2" y="13.5" width="8.5" height="8.5" rx="1.5" fill="#F5F5F0"/>
      </svg>
      <span>INSTAGRAM CAROUSEL AUTOMATION BLUEPRINT</span>
    </div>
    <span class="p-section-tag">07 · MONETIZATION</span>
  </header>

  <main class="p-body">
    <div>
      <h1 class="h1-page">Turn This Pipeline Into a <span class="hl-dark">High-Margin</span> Agency Offer</h1>
      <p class="h1-sub">Never sell &ldquo;a Python script.&rdquo; Sell a Done-For-You, Reach-Safe Daily Authority Engine where founders spend 5 minutes on Sunday and ship 30 high-craft posts a month.</p>
    </div>

    <!-- 3 Pricing Tiers -->
    <div class="grid-3">
      <div class="card-dark" style="border-color:#30352D;">
        <div class="pill-num">TIER 01 · ONE-TIME</div>
        <div class="card-title" style="color:#F5F5F0; font-size:11pt;">Done-For-You Setup</div>
        <div style="font-family:'Inter Display',sans-serif; font-size:15.5pt; font-weight:900; color:#CCFF00; margin-top:1.6mm; line-height:1.05;">₹25k–₹60k</div>
        <div style="font-family:'DM Mono',monospace; font-size:7pt; color:#B9BDB4; margin:0.8mm 0 2.4mm 0;">GLOBAL: $750–$2,000 ONE-TIME</div>
        <ul class="clean">
          <li>Custom Option A brand engine &amp; 8 layouts</li>
          <li>Public GitHub CDN + Meta System User token</li>
          <li>GitHub Actions $0/mo daily publisher</li>
          <li>First 7 carousels live + handover SOP</li>
        </ul>
      </div>

      <div class="card-lime">
        <div class="pill-num" style="background:#0A0B0A; color:#CCFF00;">TIER 02 · BEST MARGIN</div>
        <div class="card-title" style="font-size:11pt;">Growth Engine Retainer</div>
        <div style="font-family:'Inter Display',sans-serif; font-size:15.5pt; font-weight:900; color:#0A0B0A; margin-top:1.6mm; line-height:1.05;">₹35k–₹80k / mo</div>
        <div style="font-family:'DM Mono',monospace; font-size:7pt; color:rgba(10,11,10,0.72); margin:0.8mm 0 2.4mm 0;">GLOBAL: $1,000–$2,500 / MO</div>
        <ul class="clean">
          <li><strong>28–30 custom carousels/month</strong></li>
          <li>Fact-checked copy + AI studio metaphors</li>
          <li>Sunday approval gallery + weekly style pack</li>
          <li>Mid-week timely swaps + daily monitoring</li>
        </ul>
      </div>

      <div class="card-dark" style="border-color:#30352D;">
        <div class="pill-num">TIER 03 · SCALE</div>
        <div class="card-title" style="color:#F5F5F0; font-size:11pt;">Founder + Brand Bundle</div>
        <div style="font-family:'Inter Display',sans-serif; font-size:15.5pt; font-weight:900; color:#CCFF00; margin-top:1.6mm; line-height:1.05;">₹60k–₹1.25L / mo</div>
        <div style="font-family:'DM Mono',monospace; font-size:7pt; color:#B9BDB4; margin:0.8mm 0 2.4mm 0;">GLOBAL: $2,000–$4,000 / MO</div>
        <ul class="clean">
          <li>2 accounts (Founder + Company page)</li>
          <li>Shared research, 2 distinct brand systems</li>
          <li>60 posts/mo on synced approval cadence</li>
          <li>Monthly saves/shares pillar teardown</li>
        </ul>
      </div>
    </div>

    <!-- Unit Economics + Sales Angles -->
    <div class="grid-2">
      <div class="card-dark">
        <div class="sec-label">UNIT ECONOMICS PER RETAINER CLIENT</div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:2.4mm; margin-bottom:2.4mm;">
          <div style="background:#0A0B0A; border:1px solid #252922; border-radius:2mm; padding:2.4mm;">
            <div style="font-family:'Inter Display',sans-serif; font-size:14pt; font-weight:900; color:#CCFF00;">&gt;92%</div>
            <div style="font-family:'DM Mono',monospace; font-size:6.5pt; color:#B9BDB4;">GROSS MARGIN</div>
          </div>
          <div style="background:#0A0B0A; border:1px solid #252922; border-radius:2mm; padding:2.4mm;">
            <div style="font-family:'Inter Display',sans-serif; font-size:14pt; font-weight:900; color:#9BE7FF;">~45 min</div>
            <div style="font-family:'DM Mono',monospace; font-size:6.5pt; color:#B9BDB4;">WEEKLY OPS / CLIENT</div>
          </div>
        </div>
        <ul class="clean">
          <li><strong>Hard Infra Cost:</strong> $0 GitHub CDN + $0 Meta API + ~$10/mo AI visuals.</li>
          <li><strong>5 Retainer Clients</strong> at ₹50k/mo ($1.5k/mo) = <strong>₹2.5L/mo ($7.5k/mo)</strong> in ~4–5 focused hours every Sunday.</li>
          <li><strong>Zero Designer Bottleneck:</strong> HTML/CSS + Playwright eliminates manual Figma/Canva export labor.</li>
        </ul>
      </div>

      <div class="card-dark">
        <div class="sec-label">4 PITCH ANGLES THAT CLOSE FOUNDERS FAST</div>
        <ul class="clean">
          <li><strong>&ldquo;Zero Shadowban Guarantee&rdquo;:</strong> Official Meta Graph API v27.0 + native <code class="ic">alt_text</code> + 18h spacing guard. Never touch client passwords or bots.</li>
          <li><strong>&ldquo;Nothing Publishes Without Your Yes&rdquo;:</strong> Hard-coded <code class="ic">approved</code> gate removes every founder&rsquo;s #1 fear about AI content automation.</li>
          <li><strong>&ldquo;2026 3:4 Grid Ready&rdquo;:</strong> Show a live 3:4 profile grid preview on the sales call&mdash;instantly separates you from generic Canva freelancers.</li>
          <li><strong>&ldquo;5 Minutes Sunday &rarr; 7 Days Live&rdquo;:</strong> Sell back their calendar and consistency, not technical plumbing.</li>
        </ul>
      </div>
    </div>

    <!-- Weekly Agency Delivery Cadence -->
    <div class="card-dark card-accent-bar" style="margin-top:auto;">
      <div class="sec-label">WEEKLY AGENCY OPERATING CADENCE (REPEAT EVERY WEEK)</div>
      <div class="grid-4" style="gap:2.6mm; margin-top:1mm;">
        <div style="background:#0A0B0A; border:1px solid #252922; border-radius:2.2mm; padding:2.6mm;">
          <div style="font-family:'DM Mono',monospace; font-size:7pt; color:#CCFF00;">SUNDAY 11 AM</div>
          <div style="font-size:8.2pt; font-weight:700; color:#F5F5F0; margin:1mm 0;">Batch Generate</div>
          <div style="font-size:7pt; color:#B9BDB4; line-height:1.35;">Draft 7 fact-checked posts from roadmap, render JPEGs + 3:4 grid, send gallery.</div>
        </div>
        <div style="background:#0A0B0A; border:1px solid #252922; border-radius:2.2mm; padding:2.6mm;">
          <div style="font-family:'DM Mono',monospace; font-size:7pt; color:#CCFF00;">SUNDAY EVENING</div>
          <div style="font-size:8.2pt; font-weight:700; color:#F5F5F0; margin:1mm 0;">5-Min Approval</div>
          <div style="font-size:7pt; color:#B9BDB4; line-height:1.35;">Client replies &ldquo;Approve all 7&rdquo;. Run <code class="ic">approve --batch</code> &amp; push <code class="ic">main</code>.</div>
        </div>
        <div style="background:#0A0B0A; border:1px solid #252922; border-radius:2.2mm; padding:2.6mm;">
          <div style="font-family:'DM Mono',monospace; font-size:7pt; color:#9BE7FF;">MON–SUN 6 PM</div>
          <div style="font-size:8.2pt; font-weight:700; color:#F5F5F0; margin:1mm 0;">Auto-Publish</div>
          <div style="font-size:7pt; color:#B9BDB4; line-height:1.35;">Strictly 1 approved post/day via Meta API v27.0, logged &amp; synced automatically.</div>
        </div>
        <div style="background:#0A0B0A; border:1px solid #252922; border-radius:2.2mm; padding:2.6mm;">
          <div style="font-family:'DM Mono',monospace; font-size:7pt; color:#FF9472;">MID-WEEK / EOM</div>
          <div style="font-size:8.2pt; font-weight:700; color:#F5F5F0; margin:1mm 0;">Swap &amp; Compound</div>
          <div style="font-size:7pt; color:#B9BDB4; line-height:1.35;"><code class="ic">promote</code> timely news to index 0; review saves/shares to seed next 28-day roadmap.</div>
        </div>
      </div>
    </div>
  </main>

  <footer class="p-footer">
    <span>SECTION 07 &middot; AGENCY MONETIZATION, PRICING &amp; WEEKLY DELIVERY SOP</span>
    <span><strong>08</strong> / 08</span>
  </footer>
</section>

</body>
</html>
"""


def render_pdf(out_pdf: Path, preview_dir: Path | None = None) -> None:
    html_content = build_html()
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    if preview_dir:
        preview_dir.mkdir(parents=True, exist_ok=True)

    launch_kwargs: dict = {"headless": True}
    if Path(CHROME_EXECUTABLE).exists():
        launch_kwargs["executable_path"] = CHROME_EXECUTABLE

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        # 210mm x 297mm at 96dpi => 794 x 1123 CSS px
        page = browser.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=2)
        try:
            page.set_content(html_content, wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.emulate_media(media="print")

            overflows = page.evaluate(
                """() => {
                    const issues = [];
                    const pages = document.querySelectorAll('.page');
                    for (const el of pages) {
                        const num = el.getAttribute('data-page');
                        const body = el.querySelector('.p-body');
                        const pageOver = el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2;
                        const bodyOver = body && (body.scrollHeight > body.clientHeight + 2 || body.scrollWidth > body.clientWidth + 2);
                        if (pageOver || bodyOver) {
                            issues.push({
                                page: num,
                                pageScroll: [el.scrollWidth, el.scrollHeight],
                                pageClient: [el.clientWidth, el.clientHeight],
                                bodyScroll: body ? [body.scrollWidth, body.scrollHeight] : null,
                                bodyClient: body ? [body.clientWidth, body.clientHeight] : null,
                            });
                        }
                    }
                    return { totalPages: pages.length, issues };
                }"""
            )

            if overflows["issues"]:
                raise RuntimeError(f"PDF page overflow detected: {overflows['issues']}")

            page.pdf(
                path=str(out_pdf),
                format="A4",
                print_background=True,
                prefer_css_page_size=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            )

            if preview_dir:
                page.emulate_media(media="screen")
                locators = page.locator(".page")
                count = locators.count()
                for i in range(count):
                    locators.nth(i).screenshot(path=str(preview_dir / f"page_{i + 1:02d}.png"))

            print(
                f"OK: rendered {overflows['totalPages']} pages -> {out_pdf} "
                f"({out_pdf.stat().st_size:,} bytes, 0 overflows)"
            )
        finally:
            browser.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the Instagram Automation Blueprint PDF.")
    parser.add_argument("--out", default=str(DEFAULT_OUT_PDF))
    parser.add_argument("--preview-dir", default=None, help="Optional directory to dump PNG previews of every page")
    args = parser.parse_args()
    render_pdf(Path(args.out), Path(args.preview_dir) if args.preview_dir else None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
