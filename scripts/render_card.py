#!/usr/bin/env python3
"""Freehand & Gallery Card Renderer (MIT License, Labulaka).

Generates publication-grade visuals from minimal JSON configs:
  1. System 1 (Pure-White Freehand):
     - type: "freehand_bars"  (1-3 panel benchmark bar charts, 16:9 or 4:5)
     - type: "freehand_arch"  (metric bars + architecture pipeline comparison, 16:9 or 4:5)
  2. System 2 (Minimalist Gallery Magazine Cover):
     - type: "gallery_cover"  (3:4, 16:9, or 5:2 X Article with automatic mobile safe-zone lock)

Zero third-party dependencies for --html-only output.
PNG export uses Playwright (headless Chromium) when installed.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

CANVAS_SIZES: Dict[str, Dict[str, Tuple[int, int]]] = {
    "freehand": {
        "16:9": (1600, 900),
        "4:5": (1080, 1350),
    },
    "gallery_cover": {
        "3:4": (1200, 1600),
        "16:9": (1600, 900),
        "5:2": (1500, 600),
    },
}


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


# ---------------------------------------------------------------------------
# System 1: Pure-White Freehand Technical Charts
# ---------------------------------------------------------------------------

FREEHAND_BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: __W__px;
  height: __H__px;
  background: #FFFFFF;
  color: #111111;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter",
               "Helvetica Neue", "PingFang SC", "Noto Sans CJK SC", Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}
body {
  padding: __PAD__;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.mono { font-family: "SF Mono", Menlo, Monaco, Consolas, monospace; }
.hero-grad {
  background:
    radial-gradient(circle at 22% 28%, rgba(255, 138, 76, 0.94), transparent 56%),
    radial-gradient(circle at 80% 18%, rgba(255, 86, 138, 0.90), transparent 54%),
    radial-gradient(circle at 24% 86%, rgba(74, 108, 255, 0.95), transparent 62%),
    linear-gradient(158deg, #FF5E8A 0%, #FF8C42 44%, #7A5CFF 82%, #4A6CFF 100%);
}
.hero-text {
  background: linear-gradient(95deg, #F0527E 0%, #FF7838 45%, #5B5CF6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.muted-fill { background: #E6E5E1; }
.soft-fill { background: #F5F4F0; }
.dark-fill { background: #141413; color: #FFFFFF; }

.top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 28px;
}
.kicker {
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 0.10em;
  color: #7C7A74;
  text-transform: uppercase;
  margin-bottom: 10px;
}
h1 {
  font-size: __H1__px;
  font-weight: 800;
  letter-spacing: -0.025em;
  line-height: 1.12;
  color: #111111;
  margin-bottom: 10px;
}
.sub {
  font-size: 20px;
  color: #63625C;
  font-weight: 400;
  line-height: 1.38;
}
.badge-pill {
  font-size: 15px;
  font-weight: 700;
  color: #52514C;
  background: #F5F4F0;
  padding: 10px 18px;
  border-radius: 999px;
  white-space: nowrap;
  margin-top: 6px;
}
.foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 18px;
  border-top: 1px solid #ECEBE7;
  font-size: 14.5px;
  color: #7E7C76;
}
"""


def render_freehand_bars(cfg: Dict[str, Any]) -> Tuple[str, int, int]:
    ratio = cfg.get("ratio", "16:9")
    if ratio not in CANVAS_SIZES["freehand"]:
        raise ValueError(f"Unsupported ratio '{ratio}' for freehand_bars. Choose from 16:9, 4:5.")
    w, h = CANVAS_SIZES["freehand"][ratio]
    portrait = ratio == "4:5"
    panels: List[Dict[str, Any]] = cfg.get("panels", [])
    if not panels:
        raise ValueError("freehand_bars requires a non-empty 'panels' list.")

    cols = 1 if portrait else min(len(panels), 3)
    max_bar_h = 260 if (portrait and len(panels) > 1) else (420 if portrait else 360)

    panels_html: List[str] = []
    for panel in panels:
        items = panel.get("items", [])
        if not items:
            continue
        max_val = max(float(it.get("value", 0)) for it in items) or 1.0
        min_px = 52
        bars_html: List[str] = []
        for it in items:
            val = float(it.get("value", 0))
            is_hero = bool(it.get("hero", False))
            bar_h = max(min_px, int(round((val / max_val) * max_bar_h)))
            val_cls = "bval hero-text" if is_hero else "bval"
            bar_cls = "bar hero-grad" if is_hero else "bar muted-fill"
            lbl_cls = "blabel hero-lbl" if is_hero else "blabel"
            note = it.get("note", "")
            note_html = (
                f'<div class="bnote{" hero" if is_hero else ""}">{esc(note)}</div>'
                if note
                else ""
            )
            sub_lbl = it.get("sublabel", "")
            sub_html = f'<div class="bsub">{esc(sub_lbl)}</div>' if sub_lbl else ""
            bars_html.append(
                f"""
                <div class="bcol">
                  <div class="{val_cls}">{esc(it.get("display", val))}</div>
                  {note_html}
                  <div class="{bar_cls}" style="height: {bar_h}px;"></div>
                  <div class="{lbl_cls}">{esc(it.get("label", ""))}</div>
                  {sub_html}
                </div>
                """
            )
        p_sub = panel.get("subtitle", "")
        panels_html.append(
            f"""
            <div class="panel">
              <div class="p-head">
                <div class="p-title">{esc(panel.get("title", ""))}</div>
                {f'<div class="p-sub">{esc(p_sub)}</div>' if p_sub else ''}
              </div>
              <div class="bars">{''.join(bars_html)}</div>
            </div>
            """
        )

    extra_css = f"""
    .panels {{
      display: grid;
      grid-template-columns: repeat({cols}, 1fr);
      gap: {54 if cols >= 3 else 72}px;
      align-items: end;
      flex: 1;
      margin: 26px 0 20px;
    }}
    .panel {{
      display: flex;
      flex-direction: column;
      justify-content: flex-end;
      height: 100%;
    }}
    .p-head {{ margin-bottom: 22px; }}
    .p-title {{ font-size: {26 if cols <= 2 else 23}px; font-weight: 800; color: #111111; letter-spacing: -0.018em; margin-bottom: 6px; }}
    .p-sub {{ font-size: 16px; color: #787670; line-height: 1.35; }}
    .bars {{
      display: flex;
      align-items: flex-end;
      gap: {16 if cols >= 3 else 24}px;
      height: {max_bar_h + 135}px;
    }}
    .bcol {{
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      height: 100%;
    }}
    .bval {{
      font-size: {26 if cols >= 3 else 30}px;
      font-weight: 800;
      letter-spacing: -0.02em;
      color: #4A4945;
      margin-bottom: 6px;
      white-space: nowrap;
    }}
    .bnote {{ font-size: 13.5px; font-weight: 600; color: #7C7A74; margin-bottom: 10px; text-align: center; }}
    .bnote.hero {{ color: #E84B7A; font-weight: 700; }}
    .bar {{ width: 100%; border-radius: 16px 16px 8px 8px; }}
    .blabel {{ margin-top: 14px; font-size: {15 if cols >= 3 else 17}px; font-weight: 600; color: #4A4945; text-align: center; line-height: 1.25; }}
    .blabel.hero-lbl {{ font-weight: 800; color: #111111; }}
    .bsub {{ margin-top: 4px; font-size: 13px; color: #8A8882; text-align: center; }}
    """

    badge_html = f'<div class="badge-pill">{esc(cfg["badge"])}</div>' if cfg.get("badge") else ""
    body_html = f"""
    <div class="top">
      <div>
        {f'<div class="kicker">{esc(cfg["kicker"])}</div>' if cfg.get("kicker") else ''}
        <h1>{esc(cfg.get("title", ""))}</h1>
        {f'<div class="sub">{esc(cfg["subtitle"])}</div>' if cfg.get("subtitle") else ''}
      </div>
      {badge_html}
    </div>
    <div class="panels">{''.join(panels_html)}</div>
    <div class="foot">
      <span>{esc(cfg.get("footer_left", ""))}</span>
      <span>{esc(cfg.get("footer_right", ""))}</span>
    </div>
    """

    css = (
        FREEHAND_BASE_CSS
        .replace("__W__", str(w))
        .replace("__H__", str(h))
        .replace("__PAD__", "64px 64px 48px" if portrait else "56px 76px 44px")
        .replace("__H1__", "42" if portrait else "44")
    )
    doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{css}\n{extra_css}</style></head><body>{body_html}</body></html>"
    return doc, w, h


def render_freehand_arch(cfg: Dict[str, Any]) -> Tuple[str, int, int]:
    ratio = cfg.get("ratio", "16:9")
    if ratio not in CANVAS_SIZES["freehand"]:
        raise ValueError(f"Unsupported ratio '{ratio}' for freehand_arch. Choose from 16:9, 4:5.")
    w, h = CANVAS_SIZES["freehand"][ratio]
    portrait = ratio == "4:5"

    left_panel = cfg.get("left_bars")
    tracks: List[Dict[str, Any]] = cfg.get("tracks", [])
    if not tracks:
        raise ValueError("freehand_arch requires a non-empty 'tracks' list.")

    left_html = ""
    if left_panel:
        items = left_panel.get("items", [])
        max_val = max((float(it.get("value", 0)) for it in items), default=1.0) or 1.0
        max_bar_h = 265 if not portrait else 220
        bars_parts: List[str] = []
        for it in items:
            val = float(it.get("value", 0))
            is_hero = bool(it.get("hero", False))
            bar_h = max(56, int(round((val / max_val) * max_bar_h)))
            bars_parts.append(
                f"""
                <div class="bcol">
                  <div class="bval{' hero-text' if is_hero else ''}">{esc(it.get("display", val))}</div>
                  {f'<div class="bnote{" hero" if is_hero else ""}">{esc(it["note"])}</div>' if it.get("note") else ''}
                  <div class="bar {'hero-grad' if is_hero else 'muted-fill'}" style="height: {bar_h}px;"></div>
                  <div class="blabel">{esc(it.get("label", ""))}</div>
                  {f'<div class="bsub">{esc(it["sublabel"])}</div>' if it.get("sublabel") else ''}
                </div>
                """
            )
        left_html = f"""
        <div class="panel">
          <div class="p-title">{esc(left_panel.get("title", ""))}</div>
          <div class="p-sub">{esc(left_panel.get("subtitle", ""))}</div>
          <div class="bars">{''.join(bars_parts)}</div>
        </div>
        """

    tracks_parts: List[str] = []
    for tr in tracks:
        active = bool(tr.get("active", False))
        nodes = tr.get("nodes", [])
        row_parts: List[str] = []
        for idx, nd in enumerate(nodes):
            tone = nd.get("tone", "soft")  # soft | muted | hero | dark
            cls_map = {
                "soft": "soft-fill",
                "muted": "muted-fill",
                "hero": "hero-grad",
                "dark": "dark-fill",
            }
            n_cls = cls_map.get(tone, "soft-fill")
            mono_cls = " mono" if nd.get("mono") else ""
            row_parts.append(
                f"""
                <div class="node {n_cls}">
                  {f'<div class="n-k">{esc(nd["kicker"])}</div>' if nd.get("kicker") else ''}
                  <div class="n-t{mono_cls}">{esc(nd.get("title", ""))}</div>
                  {f'<div class="n-d">{esc(nd["desc"])}</div>' if nd.get("desc") else ''}
                </div>
                """
            )
            if idx < len(nodes) - 1:
                row_parts.append(f'<div class="arr{" dark" if active else ""}">→</div>')
        tracks_parts.append(
            f"""
            <div>
              <div class="track-label">
                <span class="tl-main{' active' if active else ''}">{esc(tr.get("title", ""))}</span>
                <span class="tl-stat{' hero' if active else ''}">{esc(tr.get("stat", ""))}</span>
              </div>
              <div class="row">{''.join(row_parts)}</div>
            </div>
            """
        )

    grid_cols = "1fr" if (portrait or not left_panel) else "470px 1fr"
    extra_css = f"""
    .grid {{
      display: grid;
      grid-template-columns: {grid_cols};
      gap: {44 if portrait else 70}px;
      align-items: stretch;
      flex: 1;
      margin: 26px 0 18px;
    }}
    .panel {{ display: flex; flex-direction: column; justify-content: flex-end; }}
    .p-title {{ font-size: 24px; font-weight: 800; color: #111111; margin-bottom: 6px; letter-spacing: -0.015em; }}
    .p-sub {{ font-size: 16px; color: #787670; margin-bottom: 26px; }}
    .bars {{ display: flex; align-items: flex-end; gap: 38px; height: {395 if not portrait else 320}px; }}
    .bcol {{ flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; height: 100%; }}
    .bval {{ font-size: 32px; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 6px; color: #4A4945; }}
    .bnote {{ font-size: 14.5px; font-weight: 600; color: #7C7A74; margin-bottom: 14px; text-align: center; }}
    .bnote.hero {{ color: #E84B7A; font-weight: 700; }}
    .bar {{ width: 100%; border-radius: 18px 18px 10px 10px; }}
    .blabel {{ margin-top: 16px; font-size: 18px; font-weight: 800; color: #111111; text-align: center; }}
    .bsub {{ margin-top: 4px; font-size: 14px; color: #787670; text-align: center; }}

    .flows {{ display: flex; flex-direction: column; justify-content: flex-end; gap: 28px; min-height: {395 if not portrait else 340}px; }}
    .track-label {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 12px; gap: 16px; }}
    .tl-main {{ font-size: 19px; font-weight: 800; color: #4A4945; }}
    .tl-main.active {{ color: #111111; }}
    .tl-stat {{ font-size: 15px; font-weight: 700; color: #8A8882; }}
    .tl-stat.hero {{ color: #E84B7A; }}
    .row {{ display: flex; align-items: center; gap: 14px; }}
    .node {{ flex: 1; border-radius: 16px; padding: 20px 22px; min-height: 124px; display: flex; flex-direction: column; justify-content: center; }}
    .n-k {{ font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #7C7A74; margin-bottom: 6px; }}
    .n-t {{ font-size: 19px; font-weight: 800; color: #111111; margin-bottom: 5px; line-height: 1.22; }}
    .n-d {{ font-size: 14px; color: #63625C; line-height: 1.38; }}
    .node.hero-grad .n-k {{ color: rgba(255,255,255,0.88); }}
    .node.hero-grad .n-t {{ color: #FFFFFF; }}
    .node.hero-grad .n-d {{ color: rgba(255,255,255,0.92); }}
    .node.dark-fill .n-k {{ color: #A6A49E; }}
    .node.dark-fill .n-t {{ color: #FFFFFF; }}
    .node.dark-fill .n-d {{ color: #C9C7C1; }}
    .arr {{ font-size: 22px; font-weight: 700; color: #B4B2AC; flex-shrink: 0; }}
    .arr.dark {{ color: #111111; }}
    """

    right_title = cfg.get("right_title", "Architecture Flow")
    right_sub = cfg.get("right_subtitle", "")
    badge_html = f'<div class="badge-pill">{esc(cfg["badge"])}</div>' if cfg.get("badge") else ""
    body_html = f"""
    <div class="top">
      <div>
        {f'<div class="kicker">{esc(cfg["kicker"])}</div>' if cfg.get("kicker") else ''}
        <h1>{esc(cfg.get("title", ""))}</h1>
        {f'<div class="sub">{esc(cfg["subtitle"])}</div>' if cfg.get("subtitle") else ''}
      </div>
      {badge_html}
    </div>
    <div class="grid">
      {left_html}
      <div class="panel">
        <div class="p-title">{esc(right_title)}</div>
        <div class="p-sub">{esc(right_sub)}</div>
        <div class="flows">{''.join(tracks_parts)}</div>
      </div>
    </div>
    <div class="foot">
      <span>{esc(cfg.get("footer_left", ""))}</span>
      <span>{esc(cfg.get("footer_right", ""))}</span>
    </div>
    """

    css = (
        FREEHAND_BASE_CSS
        .replace("__W__", str(w))
        .replace("__H__", str(h))
        .replace("__PAD__", "60px 60px 44px" if portrait else "56px 76px 44px")
        .replace("__H1__", "40" if portrait else "44")
    )
    doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{css}\n{extra_css}</style></head><body>{body_html}</body></html>"
    return doc, w, h


# ---------------------------------------------------------------------------
# System 2: Minimalist Gallery Magazine Covers
# ---------------------------------------------------------------------------

def _svg_isometric_bypass(labels: Dict[str, str]) -> str:
    left_top = esc(labels.get("left_top", "COMPUTE DIE"))
    left_sub = esc(labels.get("left_sub", "TENSOR CORE MATRIX"))
    mid_top = esc(labels.get("mid_top", "LEGACY PATH BYPASSED"))
    mid_nodes = [
        esc(labels.get("hop_1", "SPEC")),
        esc(labels.get("hop_2", "GATE")),
        esc(labels.get("hop_3", "OUT")),
    ]
    mid_caption = esc(labels.get("mid_caption", "DIRECT ZERO-COPY PIPELINE"))
    right_top = esc(labels.get("right_top", "STORAGE ARRAY"))
    right_sub = esc(labels.get("right_sub", "4 KiB DIRECT POOL"))

    return f"""
    <svg viewBox="0 0 1120 340" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="directBeam" x1="360" y1="185" x2="760" y2="185" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FF5E8A"/>
          <stop offset="50%" stop-color="#FF7F3E"/>
          <stop offset="100%" stop-color="#4A6CFF"/>
        </linearGradient>
        <linearGradient id="beamSoft" x1="360" y1="185" x2="760" y2="185" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FF5E8A" stop-opacity="0.16"/>
          <stop offset="50%" stop-color="#FF8C42" stop-opacity="0.14"/>
          <stop offset="100%" stop-color="#4A6CFF" stop-opacity="0.18"/>
        </linearGradient>
      </defs>

      <!-- Architectural drafting axes -->
      <g opacity="0.22" stroke="#7A7974" stroke-width="0.75">
        <line x1="40" y1="296" x2="1080" y2="296"/>
        <line x1="90" y1="54" x2="1030" y2="54" stroke-dasharray="3 6"/>
        <line x1="560" y1="24" x2="560" y2="318" stroke-dasharray="2 5"/>
      </g>

      <!-- LEFT: Exploded Isometric Compute Die -->
      <g transform="translate(36, 18)">
        <!-- Substrate -->
        <polygon points="184,230 332,168 206,116 58,178" fill="#E6E5E0" fill-opacity="0.55" stroke="#2C2B28" stroke-width="1.15"/>
        <polygon points="58,178 184,230 184,242 58,190" fill="#DCDBD5" stroke="#2C2B28" stroke-width="1.0"/>
        <polygon points="184,230 332,168 332,180 184,242" fill="#D2D0CA" stroke="#2C2B28" stroke-width="1.0"/>
        <!-- Vertical drop alignment -->
        <g stroke="#8E8C86" stroke-width="0.8" stroke-dasharray="3 3">
          <line x1="92" y1="126" x2="92" y2="178"/>
          <line x1="186" y1="168" x2="186" y2="220"/>
          <line x1="298" y1="120" x2="298" y2="168"/>
        </g>
        <!-- Interposer -->
        <polygon points="186,184 306,134 202,90 82,140" fill="#F4F4F1" fill-opacity="0.92" stroke="#1F1F1D" stroke-width="1.2"/>
        <polygon points="82,140 186,184 186,192 82,148" fill="#E3E2DD" stroke="#1F1F1D" stroke-width="1.0"/>
        <polygon points="186,184 306,134 306,142 186,192" fill="#D5D4CE" stroke="#1F1F1D" stroke-width="1.0"/>
        <!-- Top Die with fine grid -->
        <polygon points="190,138 258,110 200,85 132,113" fill="#FFFFFF" stroke="#111110" stroke-width="1.45"/>
        <polygon points="132,113 190,138 190,148 132,123" fill="#232321" fill-opacity="0.14" stroke="#111110" stroke-width="1.1"/>
        <polygon points="190,138 258,110 258,120 190,148" fill="#232321" fill-opacity="0.22" stroke="#111110" stroke-width="1.1"/>
        <g stroke="#2C2B28" stroke-width="0.65" opacity="0.65">
          <line x1="148" y1="106" x2="206" y2="131"/>
          <line x1="165" y1="99" x2="223" y2="124"/>
          <line x1="182" y1="92" x2="240" y2="117"/>
          <line x1="150" y1="120" x2="218" y2="92"/>
          <line x1="168" y1="128" x2="236" y2="100"/>
        </g>
        <!-- Flanking memory towers -->
        <g stroke="#1A1A18" stroke-width="1.05">
          <polygon points="118,144 142,134 122,125 98,135" fill="#FFFFFF"/>
          <polygon points="98,135 118,144 118,162 98,153" fill="#E9E8E3"/>
          <polygon points="118,144 142,134 142,152 118,162" fill="#D4D3CD"/>
        </g>
        <g stroke="#1A1A18" stroke-width="1.05">
          <polygon points="274,104 298,94 278,85 254,95" fill="#FFFFFF"/>
          <polygon points="254,95 274,104 274,120 254,111" fill="#E9E8E3"/>
          <polygon points="274,104 298,94 298,110 274,120" fill="#D4D3CD"/>
        </g>
        <!-- Callout -->
        <polyline points="172,96 146,56 124,56" stroke="#4D4C48" stroke-width="0.85"/>
        <circle cx="172" cy="96" r="2.5" fill="#111110"/>
        <text x="116" y="51" text-anchor="end" font-family="SF Mono, Menlo, monospace" font-size="11" font-weight="600" letter-spacing="1.2" fill="#1A1A18">{left_top}</text>
        <text x="116" y="67" text-anchor="end" font-family="SF Mono, Menlo, monospace" font-size="9.5" letter-spacing="0.9" fill="#6E6C66">{left_sub}</text>
      </g>

      <!-- CENTER: Bypassed Legacy Box + Direct Aura Bus -->
      <g>
        <rect x="468" y="66" width="184" height="44" rx="5" fill="#EFEFED" stroke="#AAA8A1" stroke-width="1" stroke-dasharray="4 3"/>
        <line x1="460" y1="112" x2="660" y2="64" stroke="#E0607E" stroke-width="1" opacity="0.65"/>
        <text x="560" y="92" text-anchor="middle" font-family="SF Mono, Menlo, monospace" font-size="10" letter-spacing="1.1" fill="#8C8A84">{mid_top}</text>

        <!-- Glowing direct aura beam -->
        <rect x="374" y="168" width="372" height="32" rx="16" fill="url(#beamSoft)"/>
        <line x1="384" y1="176" x2="736" y2="176" stroke="url(#directBeam)" stroke-width="1.6"/>
        <line x1="384" y1="184" x2="736" y2="184" stroke="url(#directBeam)" stroke-width="2.4"/>
        <line x1="384" y1="192" x2="736" y2="192" stroke="url(#directBeam)" stroke-width="1.6"/>
        <circle cx="384" cy="184" r="5" fill="#FF5E8A"/>
        <circle cx="736" cy="184" r="5" fill="#4A6CFF"/>

        <!-- 3 Crisp Packet Nodes -->
        <rect x="434" y="166" width="66" height="36" rx="6" fill="#FFFFFF" stroke="#181816" stroke-width="1.35"/>
        <text x="467" y="188" text-anchor="middle" font-family="SF Mono, Menlo, monospace" font-size="11" font-weight="700" fill="#111110">{mid_nodes[0]}</text>

        <rect x="527" y="166" width="66" height="36" rx="6" fill="#141413" stroke="#141413" stroke-width="1.35"/>
        <text x="560" y="188" text-anchor="middle" font-family="SF Mono, Menlo, monospace" font-size="11" font-weight="700" fill="#FFFFFF">{mid_nodes[1]}</text>

        <rect x="620" y="166" width="66" height="36" rx="6" fill="#FFFFFF" stroke="#181816" stroke-width="1.35"/>
        <text x="653" y="188" text-anchor="middle" font-family="SF Mono, Menlo, monospace" font-size="11" font-weight="700" fill="#111110">{mid_nodes[2]}</text>

        <text x="560" y="232" text-anchor="middle" font-family="SF Mono, Menlo, monospace" font-size="11" font-weight="700" letter-spacing="1.4" fill="#1A1A18">{mid_caption}</text>
      </g>

      <!-- RIGHT: Isometric Modular Array -->
      <g transform="translate(744, 22)">
        <!-- Carrier PCB -->
        <polygon points="168,236 320,172 190,116 38,180" fill="#EAE9E4" stroke="#1E1E1C" stroke-width="1.2"/>
        <polygon points="38,180 168,236 168,248 38,192" fill="#DCDBD5" stroke="#1E1E1C" stroke-width="1.05"/>
        <polygon points="168,236 320,172 320,184 168,248" fill="#CECDC7" stroke="#1E1E1C" stroke-width="1.05"/>
        <!-- Matte dark controller block -->
        <g stroke="#111110" stroke-width="1.15">
          <polygon points="104,174 150,154 118,140 72,160" fill="#232321"/>
          <polygon points="72,160 104,174 104,186 72,172" fill="#141413"/>
          <polygon points="104,174 150,154 150,166 104,186" fill="#2E2E2B"/>
          <circle cx="111" cy="157" r="2.6" fill="#FF5E8A"/>
        </g>
        <!-- 4 Elevated Clean Modules -->
        <g stroke="#1A1A18" stroke-width="1.15">
          <polygon points="168,148 214,128 182,114 136,134" fill="#FFFFFF"/>
          <polygon points="136,134 168,148 168,158 136,144" fill="#E8E7E2"/>
          <polygon points="168,148 214,128 214,138 168,158" fill="#D5D4CE"/>

          <polygon points="222,125 268,105 236,91 190,111" fill="#FFFFFF"/>
          <polygon points="190,111 222,125 222,135 190,121" fill="#E8E7E2"/>
          <polygon points="222,125 268,105 268,115 222,135" fill="#D5D4CE"/>

          <polygon points="212,168 258,148 226,134 180,154" fill="#FFFFFF"/>
          <polygon points="180,154 212,168 212,178 180,164" fill="#E8E7E2"/>
          <polygon points="212,168 258,148 258,158 212,178" fill="#D5D4CE"/>

          <polygon points="266,145 312,125 280,111 234,131" fill="#FFFFFF"/>
          <polygon points="234,131 266,145 266,155 234,141" fill="#E8E7E2"/>
          <polygon points="266,145 312,125 312,135 266,155" fill="#D5D4CE"/>
        </g>
        <!-- Callout -->
        <polyline points="236,104 218,58 192,58" stroke="#4D4C48" stroke-width="0.85"/>
        <circle cx="236" cy="104" r="2.5" fill="#111110"/>
        <text x="184" y="53" text-anchor="end" font-family="SF Mono, Menlo, monospace" font-size="11" font-weight="600" letter-spacing="1.2" fill="#1A1A18">{right_top}</text>
        <text x="184" y="69" text-anchor="end" font-family="SF Mono, Menlo, monospace" font-size="9.5" letter-spacing="0.9" fill="#6E6C66">{right_sub}</text>
      </g>
    </svg>
    """


def _svg_isometric_stack(labels: Dict[str, str]) -> str:
    l1 = esc(labels.get("layer_1", "01 · SPECIFICATION"))
    l2 = esc(labels.get("layer_2", "02 · DETERMINISTIC RENDER"))
    l3 = esc(labels.get("layer_3", "03 · SAFE-ZONE LOCK"))
    l4 = esc(labels.get("layer_4", "04 · PUBLICATION OUTPUT"))
    return f"""
    <svg viewBox="76 0 704 660" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="stackAura" x1="170" y1="260" x2="510" y2="390" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FF5E8A"/>
          <stop offset="48%" stop-color="#FF8C42"/>
          <stop offset="100%" stop-color="#4A6CFF"/>
        </linearGradient>
      </defs>

      <!-- Vertical drafting centerlines -->
      <g stroke="#8E8C86" stroke-width="0.85" stroke-dasharray="3 4" opacity="0.65">
        <line x1="340" y1="52" x2="340" y2="596"/>
        <line x1="170" y1="150" x2="170" y2="490"/>
        <line x1="510" y1="150" x2="510" y2="490"/>
      </g>

      <!-- Layer 4 (Bottom Base) -->
      <g transform="translate(0, 345)">
        <polygon points="340,224 510,152 340,80 170,152" fill="#E4E3DE" stroke="#222220" stroke-width="1.25"/>
        <polygon points="170,152 340,224 340,242 170,170" fill="#D7D6D0" stroke="#222220" stroke-width="1.1"/>
        <polygon points="340,224 510,152 510,170 340,242" fill="#C9C8C1" stroke="#222220" stroke-width="1.1"/>
        <line x1="510" y1="160" x2="564" y2="160" stroke="#5A5954" stroke-width="0.9"/>
        <circle cx="510" cy="160" r="2.5" fill="#111110"/>
        <text x="574" y="164" font-family="SF Mono, Menlo, monospace" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="#3A3936">{l4}</text>
      </g>

      <!-- Layer 3 (Middle Matte) -->
      <g transform="translate(0, 232)">
        <polygon points="340,224 510,152 340,80 170,152" fill="#F2F2EE" fill-opacity="0.94" stroke="#1E1E1C" stroke-width="1.3"/>
        <polygon points="170,152 340,224 340,238 170,166" fill="#E2E1DC" stroke="#1E1E1C" stroke-width="1.1"/>
        <polygon points="340,224 510,152 510,166 340,238" fill="#D3D2CC" stroke="#1E1E1C" stroke-width="1.1"/>
        <line x1="510" y1="158" x2="564" y2="158" stroke="#5A5954" stroke-width="0.9"/>
        <circle cx="510" cy="158" r="2.5" fill="#111110"/>
        <text x="574" y="162" font-family="SF Mono, Menlo, monospace" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="#3A3936">{l3}</text>
      </g>

      <!-- Layer 2 (HERO AURA ACCENT LAYER) -->
      <g transform="translate(0, 118)">
        <polygon points="340,224 510,152 340,80 170,152" fill="url(#stackAura)" fill-opacity="0.92" stroke="#141413" stroke-width="1.35"/>
        <polygon points="170,152 340,224 340,238 170,166" fill="#141413" fill-opacity="0.22" stroke="#141413" stroke-width="1.1"/>
        <polygon points="340,224 510,152 510,166 340,238" fill="#141413" fill-opacity="0.34" stroke="#141413" stroke-width="1.1"/>
        <line x1="510" y1="158" x2="564" y2="158" stroke="#E84B7A" stroke-width="1.1"/>
        <circle cx="510" cy="158" r="3" fill="#E84B7A"/>
        <text x="574" y="162" font-family="SF Mono, Menlo, monospace" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="#111110">{l2}</text>
      </g>

      <!-- Layer 1 (Top Precision Wireframe Die) -->
      <g transform="translate(0, 8)">
        <polygon points="340,224 510,152 340,80 170,152" fill="#FFFFFF" stroke="#111110" stroke-width="1.5"/>
        <polygon points="170,152 340,224 340,236 170,164" fill="#ECEBE6" stroke="#111110" stroke-width="1.15"/>
        <polygon points="340,224 510,152 510,164 340,236" fill="#DCDBD5" stroke="#111110" stroke-width="1.15"/>
        <!-- Fine architectural coordinate grid on top face -->
        <g stroke="#2C2B28" stroke-width="0.65" opacity="0.45">
          <line x1="212" y1="134" x2="382" y2="206"/>
          <line x1="255" y1="116" x2="425" y2="188"/>
          <line x1="298" y1="98" x2="468" y2="170"/>
          <line x1="212" y1="170" x2="382" y2="98"/>
          <line x1="255" y1="188" x2="425" y2="116"/>
          <line x1="298" y1="206" x2="468" y2="134"/>
        </g>
        <line x1="510" y1="158" x2="564" y2="158" stroke="#5A5954" stroke-width="0.9"/>
        <circle cx="510" cy="158" r="2.5" fill="#111110"/>
        <text x="574" y="162" font-family="SF Mono, Menlo, monospace" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="#3A3936">{l1}</text>
      </g>
    </svg>
    """


def _svg_prism_monolith(labels: Dict[str, str]) -> str:
    left_lbl = esc(labels.get("left", "RAW SIGNAL"))
    right_lbl = esc(labels.get("right", "DISTILLED FORM"))
    return f"""
    <svg viewBox="0 0 920 420" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="refract" x1="460" y1="180" x2="770" y2="250" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FF5E8A"/>
          <stop offset="48%" stop-color="#FF8C42"/>
          <stop offset="100%" stop-color="#4A6CFF"/>
        </linearGradient>
      </defs>
      <!-- Plinth shadow plane -->
      <polygon points="290,348 612,348 656,374 246,374" fill="#E3E2DD" stroke="#222220" stroke-width="1.15"/>
      <!-- Incoming crisp beam -->
      <polygon points="108,196 456,196 456,216 108,216" fill="#141413" fill-opacity="0.88"/>
      <text x="112" y="180" font-family="SF Mono, Menlo, monospace" font-size="11" letter-spacing="1.4" fill="#6E6C66">{left_lbl}</text>
      <!-- Refracted aura rays -->
      <g stroke="url(#refract)" stroke-width="2.2" opacity="0.9">
        <line x1="484" y1="196" x2="788" y2="128"/>
        <line x1="484" y1="204" x2="808" y2="188"/>
        <line x1="484" y1="212" x2="796" y2="254"/>
        <line x1="484" y1="218" x2="764" y2="310"/>
      </g>
      <text x="806" y="172" text-anchor="end" font-family="SF Mono, Menlo, monospace" font-size="11" font-weight="700" letter-spacing="1.4" fill="#1A1A18">{right_lbl}</text>
      <!-- Tall Vertical Translucent Monolith Slab -->
      <polygon points="444,54 494,74 494,358 444,338" fill="#1A1A18" fill-opacity="0.14" stroke="#111110" stroke-width="1.5"/>
      <polygon points="444,54 456,50 506,70 494,74" fill="#FFFFFF" stroke="#111110" stroke-width="1.2"/>
      <polygon points="494,74 506,70 506,354 494,358" fill="#2A2A27" fill-opacity="0.26" stroke="#111110" stroke-width="1.2"/>
    </svg>
    """


def _resolve_sculpture_svg(cfg: Dict[str, Any], base_dir: Path) -> str:
    if cfg.get("custom_svg"):
        return str(cfg["custom_svg"])
    if cfg.get("custom_svg_path"):
        svg_path = Path(cfg["custom_svg_path"])
        if not svg_path.is_absolute():
            svg_path = (base_dir / svg_path).resolve()
        return svg_path.read_text(encoding="utf-8")
    preset = cfg.get("sculpture", "isometric_bypass")
    labels = cfg.get("sculpture_labels", {})
    if preset == "isometric_bypass":
        return _svg_isometric_bypass(labels)
    if preset == "isometric_stack":
        return _svg_isometric_stack(labels)
    if preset == "prism_monolith":
        return _svg_prism_monolith(labels)
    raise ValueError(f"Unknown sculpture preset '{preset}'. Choose isometric_bypass, isometric_stack, or prism_monolith.")


def render_gallery_cover(cfg: Dict[str, Any], base_dir: Path, debug_safezone: bool = False) -> Tuple[str, int, int]:
    ratio = cfg.get("ratio", "3:4")
    if ratio not in CANVAS_SIZES["gallery_cover"]:
        raise ValueError(f"Unsupported ratio '{ratio}' for gallery_cover. Choose from 3:4, 16:9, 5:2.")
    w, h = CANVAS_SIZES["gallery_cover"][ratio]

    brand = cfg.get("brand_mark", "LABULAKA")
    title = cfg.get("title", "")
    subtitle = cfg.get("subtitle", "")
    sculpture_svg = _resolve_sculpture_svg(cfg, base_dir)

    is_x_5x2 = ratio == "5:2"
    if is_x_5x2 and (title or subtitle):
        print(
            "[safe-zone] ratio=5:2 enforces X mobile safe-zone lock (x=14%-86%, y=8%-56%). "
            "Bottom title/subtitle automatically suppressed to prevent collision with X mobile 42% bottom scrim.",
            file=sys.stderr,
        )

    # Layout geometry per aspect ratio
    if is_x_5x2:
        # Strict X mobile safe-zone lock: x=14%..86% (210..1290px), y=8%..56% (48..336px)
        top_meta_css = """
        position: absolute;
        top: 58px;
        left: 220px;
        right: 220px;
        text-align: center;
        font-family: "SF Mono", Menlo, monospace;
        font-size: 11px;
        letter-spacing: 0.22em;
        color: #7D7C77;
        text-transform: uppercase;
        """
        art_box_css = """
        position: absolute;
        left: 215px;
        width: 1070px;
        top: 78px;
        height: 254px;
        display: flex;
        align-items: center;
        justify-content: center;
        """
        title_block_html = """
        <div style="position:absolute;left:220px;right:220px;top:346px;height:1px;background:rgba(141,139,133,0.28);"></div>
        """
    elif ratio == "3:4":
        top_meta_css = """
        position: absolute;
        top: 58px;
        left: 72px;
        right: 72px;
        text-align: center;
        font-family: "SF Mono", Menlo, monospace;
        font-size: 12px;
        letter-spacing: 0.24em;
        color: #7D7C77;
        text-transform: uppercase;
        """
        art_box_css = """
        position: absolute;
        left: 96px;
        right: 96px;
        top: 138px;
        height: 980px;
        display: flex;
        align-items: center;
        justify-content: center;
        """
        sub_html = (
            f"""
            <div class="sub-rule">
              <span class="hairline"></span>
              <span class="sub-text">{esc(subtitle)}</span>
              <span class="hairline"></span>
            </div>
            """
            if subtitle
            else ""
        )
        title_block_html = f"""
        <div class="title-block" style="bottom: 108px;">
          <div class="hero-serif" style="font-size: 116px;">{esc(title)}</div>
          {sub_html}
        </div>
        """
    else:  # 16:9
        top_meta_css = """
        position: absolute;
        top: 38px;
        left: 68px;
        right: 68px;
        text-align: center;
        font-family: "SF Mono", Menlo, monospace;
        font-size: 11.5px;
        letter-spacing: 0.22em;
        color: #7D7C77;
        text-transform: uppercase;
        """
        art_box_css = """
        position: absolute;
        left: 110px;
        right: 110px;
        top: 84px;
        height: 520px;
        display: flex;
        align-items: center;
        justify-content: center;
        """
        sub_html = (
            f"""
            <div class="sub-rule">
              <span class="hairline"></span>
              <span class="sub-text">{esc(subtitle)}</span>
              <span class="hairline"></span>
            </div>
            """
            if subtitle
            else ""
        )
        title_block_html = f"""
        <div class="title-block" style="bottom: 54px;">
          <div class="hero-serif" style="font-size: 108px;">{esc(title)}</div>
          {sub_html}
        </div>
        """

    debug_overlay = ""
    if debug_safezone and is_x_5x2:
        debug_overlay = """
        <div style="position:absolute;inset:0;pointer-events:none;">
          <div style="position:absolute;left:0;top:0;bottom:0;width:12%;background:rgba(232,75,122,0.14);border-right:1px dashed #E84B7A;"></div>
          <div style="position:absolute;right:0;top:0;bottom:0;width:12%;background:rgba(232,75,122,0.14);border-left:1px dashed #E84B7A;"></div>
          <div style="position:absolute;left:0;right:0;bottom:0;height:42%;background:rgba(20,20,19,0.22);border-top:1.5px dashed #E84B7A;display:flex;align-items:center;justify-content:center;font-family:SF Mono,Menlo,monospace;font-size:13px;color:#111;letter-spacing:0.12em;">X MOBILE 42% BOTTOM SCRIM ZONE (TEXT FORBIDDEN)</div>
          <div style="position:absolute;left:14%;width:72%;top:8%;height:48%;border:2px dashed #16A34A;">
            <span style="position:absolute;top:6px;left:10px;font-family:SF Mono,Menlo,monospace;font-size:11px;color:#15803D;background:rgba(255,255,255,0.85);padding:2px 6px;border-radius:4px;">SAFE ZONE x=14%-86%, y=8%-56%</span>
          </div>
        </div>
        """

    doc = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {w}px;
  height: {h}px;
  overflow: hidden;
  background: #EFEFED;
  color: #141413;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", sans-serif;
  -webkit-font-smoothing: antialiased;
}}
.canvas {{
  width: {w}px;
  height: {h}px;
  position: relative;
  background: radial-gradient(ellipse 74% 60% at 50% 36%, #F7F7F5 0%, #EFEFED 62%, #E6E5E1 100%);
}}
.grain {{
  position: absolute;
  inset: 0;
  opacity: 0.045;
  pointer-events: none;
}}
.top-meta {{ {top_meta_css} }}
.art-wrap {{ {art_box_css} }}
.title-block {{
  position: absolute;
  left: 72px;
  right: 72px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}}
.hero-serif {{
  font-family: "Didot", "Bodoni 72", "Playfair Display", "Bodoni MT", Georgia, serif;
  font-style: italic;
  font-weight: 400;
  line-height: 0.96;
  letter-spacing: -0.02em;
  color: #111110;
  margin-bottom: 20px;
}}
.sub-rule {{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 18px;
}}
.hairline {{
  width: 64px;
  height: 1px;
  background: #8D8B85;
}}
.sub-text {{
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", sans-serif;
  font-size: 19px;
  font-weight: 500;
  letter-spacing: 0.14em;
  color: #363532;
  text-transform: uppercase;
}}
</style>
</head>
<body>
<div class="canvas">
  <div class="top-meta">{esc(brand)}</div>
  <div class="art-wrap">{sculpture_svg}</div>
  {title_block_html}
  {debug_overlay}
  <svg class="grain" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">
    <filter id="archivalGrain">
      <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="3" stitchTiles="stitch"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
    <rect width="100%" height="100%" filter="url(#archivalGrain)"/>
  </svg>
</div>
</body>
</html>
"""
    return doc, w, h


def export_png(html_content: str, output_png: Path, width: int, height: int, scale: int = 1) -> None:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is not installed. Run:\n"
            "  pip install playwright && playwright install chromium\n"
            "Or pass --html-only to export standalone HTML with zero dependencies."
        ) from exc

    output_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=True) as tmp:
        tmp.write(html_content)
        tmp.flush()
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(
                viewport={"width": width, "height": height},
                device_scale_factor=scale,
            )
            page.goto(f"file://{tmp.name}", wait_until="networkidle")
            page.wait_for_timeout(150)
            page.screenshot(path=str(output_png), full_page=False)
            browser.close()


def render_from_config(
    config_path: Path,
    output_path: Path,
    html_only: bool = False,
    keep_html: bool = False,
    scale: int = 1,
    debug_safezone: bool = False,
) -> Dict[str, Any]:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    card_type = cfg.get("type", "freehand_bars")

    if card_type == "freehand_bars":
        html_doc, w, h = render_freehand_bars(cfg)
    elif card_type == "freehand_arch":
        html_doc, w, h = render_freehand_arch(cfg)
    elif card_type == "gallery_cover":
        html_doc, w, h = render_gallery_cover(cfg, config_path.parent, debug_safezone=debug_safezone)
    else:
        raise ValueError(f"Unsupported type '{card_type}'. Choose freehand_bars, freehand_arch, or gallery_cover.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if html_only or output_path.suffix.lower() == ".html":
        html_out = output_path if output_path.suffix.lower() == ".html" else output_path.with_suffix(".html")
        html_out.write_text(html_doc, encoding="utf-8")
        return {"output": str(html_out), "width": w, "height": h, "type": card_type, "format": "html"}

    if keep_html:
        output_path.with_suffix(".html").write_text(html_doc, encoding="utf-8")

    export_png(html_doc, output_path, width=w, height=h, scale=scale)
    return {
        "output": str(output_path),
        "width": w * scale,
        "height": h * scale,
        "type": card_type,
        "format": "png",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render Pure-White Freehand technical charts and Minimalist Gallery Magazine Covers."
    )
    parser.add_argument("--config", required=True, type=Path, help="Path to JSON card specification.")
    parser.add_argument("--output", required=True, type=Path, help="Output .png or .html file path.")
    parser.add_argument("--html-only", action="store_true", help="Write standalone HTML without invoking Playwright.")
    parser.add_argument("--keep-html", action="store_true", help="Also write a sidecar .html next to the PNG.")
    parser.add_argument("--scale", type=int, default=1, choices=(1, 2), help="Device scale factor (1=exact px, 2=retina 2x).")
    parser.add_argument(
        "--debug-safezone",
        action="store_true",
        help="Overlay X mobile 42%% bottom scrim and 12%% side crop guides on 5:2 gallery covers.",
    )
    args = parser.parse_args()

    try:
        meta = render_from_config(
            config_path=args.config,
            output_path=args.output,
            html_only=args.html_only,
            keep_html=args.keep_html,
            scale=args.scale,
            debug_safezone=args.debug_safezone,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(meta, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
