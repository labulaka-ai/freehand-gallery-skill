---
name: freehand-gallery-skill
description: >
  Generate publication-grade Pure-White Freehand technical charts/diagrams and
  Minimalist Gallery Magazine Covers (3:4, 16:9, and 5:2 X Article with automatic
  mobile safe-zone locking). Use whenever creating technical charts, architecture
  comparisons, benchmark visuals, or editorial article covers without AI-slop
  dark-neon clutter.
---

# Freehand & Gallery Visual Design Skill

Kill default "dark-navy + glowing neon box" AI slop charts and cluttered covers.
This skill locks two deterministic visual systems backed by an executable renderer (`scripts/render_card.py`).

## Quick Execution

Render any JSON spec directly to crisp retina PNG (2x DPR) or standalone HTML:

```bash
python3 scripts/render_card.py --config examples/01_freehand_benchmark.json --output out.png
python3 scripts/render_card.py --config examples/02_gallery_cover_3x4.json --output cover_3x4.png
python3 scripts/render_card.py --config examples/03_gallery_cover_x_5x2.json --output cover_5x2.png
```

Use `--html-only` for zero-dependency HTML/SVG output without Playwright, or `--debug-safezone` to overlay X mobile crop and bottom-scrim guides on `5:2` covers.

---

## System 1: Pure-White Freehand Technical Charts (`freehand_bars`, `freehand_arch`)

Designed for engineering benchmarks, latency/cost comparisons, and architecture pipelines that lock human attention in 0.5 seconds.

### Non-Negotiable Visual Rules
1. **Canvas & Whitespace**: Strict `#FFFFFF` background. Keep at least **30% open whitespace** across the frame. Never draw outer borders, drop shadows, or background gridlines.
2. **Aspect Ratios**:
   - `16:9` (`1600x900`, default): X timeline, GitHub README, slides, blog inline figures.
   - `4:5` (`1080x1350`): Portrait editorial feeds and vertical cards.
3. **Strict Color Discipline (1-Hero Rule)**:
   - All baseline / peer elements use warm muted gray `#E6E5E1` (or soft container `#F5F4F0`).
   - Primary dark anchor (optional final outcome block): matte ink `#141413`.
   - **Exactly ONE focal hero element** receives color: the warm sunset-aura mesh gradient (`#FF5E8A` -> `#FF8C42` -> `#7A5CFF` -> `#4A6CFF`). Never color 3+ competing bars in rainbow palettes.
4. **Typography & 0.5-Second Focal Lock**:
   - Crisp sans-serif hierarchy (`SF Pro Display` / `Helvetica Neue` / `Inter` / `PingFang SC`).
   - One sharp kicker (`14-15px` uppercase), one short title (`<= 10` English words or `<= 16` Chinese chars), one quiet subtitle.
   - Direct data labels above bars (`32px` bold). Zero legend boxes when direct labels suffice.
5. **Language Isolation**:
   - **International / X / GitHub**: Pure concise English labels inside images (even when post text is non-English, readers translate text but cannot translate baked-in image text).
   - **Domestic Chinese platforms**: Pure Simplified Chinese labels, zero awkward mixed fragments.
6. **Hard Bans (Reject Immediately)**:
   - Dark navy / black backgrounds with neon cyan/purple glow.
   - 1px box borders around every number.
   - 3+ competing highlight colors or rainbow gradients.
   - Em-dashes (`U+2014`), decorative emojis inside technical diagrams, or unverified fake percentages.

---

## System 2: Minimalist Gallery Magazine Covers (`gallery_cover`)

Designed for high-taste editorial headers, essays, technical papers, and social articles that feel like a Swiss architecture monograph rather than clickbait.

### Non-Negotiable Visual Rules
1. **Gallery Paper Surface**: Matte warm light-gray archival paper (`#EFEFED` with soft overhead gallery radial illumination `#F7F7F5 -> #EFEFED -> #E7E6E2` and subtle monochrome paper grain `opacity: 0.045`).
2. **Top Brand Mark**: Single restrained monospace line at the top margin (`11-12px`, `letter-spacing: 0.16em`, `#7D7C77`). Never stack badges, pills, or promotional tags.
3. **Centerpiece Sculpture**: Precision isometric wireframe or architectural diagram SVG rendered in crisp `#111110` hairlines, matte `#FFFFFF` / `#E9E8E3` / `#D4D3CD` facets, and at most one subtle aura-gradient signal path or focal accent.
   - Built-in parametric sculptures: `isometric_bypass` (compute <-> zero-copy bus <-> storage), `isometric_stack` (layered system monolith), `prism_monolith` (refraction / distillation slab), or pass `custom_svg_path` / `custom_svg`.
4. **Bottom Editorial Typography (`3:4` & `16:9` only)**:
   - Classic high-contrast **Didot / Bodoni italic serif** hero title (`font-style: italic; font-weight: 400; color: #111110`).
   - Optional single-line subtitle flanked by two fine `1px` hairlines (`#8D8B85`).
5. **5:2 X Article Mobile Safe-Zone Lock (CRITICAL)**:
   - On X mobile apps, `5:2` (`1500x600`) article header images suffer a **bottom 42% dark title overlay scrim** (`y > 58%`) and **left/right 12% edge cropping** (`x < 12%`, `x > 88%`).
   - Therefore, whenever `ratio == "5:2"`, the renderer **automatically locks** the entire centerpiece strictly inside **`x = 14%-86%, y = 8%-56%`** and **forbids any text in the bottom half** (`y > 56%`).
   - Never place the Didot serif title at the bottom of a `5:2` X Article cover; X renders the article title over that exact region on mobile.

---

## Agent Workflow When Invoked

1. Choose the system:
   - Explaining data, benchmarks, costs, or architecture flow -> **System 1** (`freehand_bars` or `freehand_arch`).
   - Creating an article cover, essay header, or 3:4 feed cover -> **System 2** (`gallery_cover` in `3:4`, `16:9`, or `5:2`).
2. Write a clean JSON spec (see `examples/` for schema).
3. Run `python3 scripts/render_card.py --config spec.json --output result.png`.
4. Visually inspect the rendered PNG before delivering:
   - Check whitespace (`>= 30%`), zero text overlap, zero clipped edges.
   - For `5:2` covers, verify nothing sits inside `y > 56%` or outside `x = 14%-86%`.
   - For System 1, verify only ONE element uses the warm aura gradient.
