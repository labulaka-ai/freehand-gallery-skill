# freehand-gallery-skill

**Kill dark-neon "AI slop" charts and cluttered covers in one command.**

An open-source Agent Skill + zero-bloat Python renderer that gives **Claude Code, Codex, Cursor, Antigravity, and any Agent Skill runner** two deterministic, publication-grade visual systems:

1. **System 1: Pure-White Freehand Technical Charts** (`16:9` / `4:5`)
2. **System 2: Minimalist Gallery Magazine Covers** (`3:4` / `16:9` / `5:2` X Article with automatic mobile safe-zone locking)

[English](README.md) · [简体中文](README_ZH.md)

[![MIT License](https://img.shields.io/badge/License-MIT-111111.svg)](LICENSE)
[![YouTube @labulaka_ka](https://img.shields.io/badge/YouTube-@labulaka__ka-FF0000?logo=youtube&logoColor=white)](https://www.youtube.com/@labulaka_ka)
[![X EN @Labulakaai](https://img.shields.io/badge/X_(EN)-@Labulakaai-000000?logo=x&logoColor=white)](https://x.com/Labulakaai)
[![X CN @labulaka_ai](https://img.shields.io/badge/X_(CN)-@labulaka__ai-000000?logo=x&logoColor=white)](https://x.com/labulaka_ai)
[![Bilibili 拉布拉卡hh](https://img.shields.io/badge/Bilibili-%E6%8B%89%E5%B8%83%E6%8B%89%E5%8D%A1hh-00A1D6?logo=bilibili&logoColor=white)](https://search.bilibili.com/upuser?keyword=%E6%8B%89%E5%B8%83%E6%8B%89%E5%8D%A1hh)

![Before and After: Default AI Slop vs. Freehand + Gallery Skill](assets/before_after_showcase.png)

---

## Why This Exists

Ask an LLM to make a technical diagram or article cover and it almost always outputs the same dark-navy neon-glow clutter that readers scroll past in 0.2 seconds. Worse, X Article `5:2` headers on mobile get hit with a **42% bottom title scrim** and **12% left/right edge cropping**, slicing right through bottom cover text.

Instead of fighting image prompts for 25 minutes, drop this skill into your coding agent and render crisp charts and gallery covers directly from minimal JSON.

---

## 3-Line Install (Claude Code / Codex / Cursor)

```bash
# 1. Clone into your agent's skills directory (Claude Code / Codex / Cursor)
git clone https://github.com/labulaka-ai/freehand-gallery-skill.git ~/.agents/skills/freehand-gallery-skill

# 2. Optional: enable direct PNG export (skip if you only want standalone HTML/SVG)
pip install playwright && playwright install chromium

# 3. Render your first chart or cover in one command
python3 ~/.agents/skills/freehand-gallery-skill/scripts/render_card.py \
  --config ~/.agents/skills/freehand-gallery-skill/examples/01_freehand_benchmark.json \
  --output chart.png
```

> **Agent path note**:
> - **Claude Code**: `~/.claude/skills/freehand-gallery-skill`
> - **Codex / Universal Agents**: `~/.agents/skills/freehand-gallery-skill`
> - **Cursor**: `.cursor/rules/` or project-local `skills/freehand-gallery-skill`

Once installed, simply tell your agent: *"Use `freehand-gallery-skill` to draw a pure-white Freehand comparison chart for these numbers"* or *"Generate a 5:2 X Article gallery cover with mobile safe-zone lock."*

---

## Two Deterministic Visual Systems

### System 1: Pure-White Freehand Technical Charts (`freehand_bars`, `freehand_arch`)
- Strict `#FFFFFF` background with `>= 30%` open breathing whitespace
- Zero box borders, zero drop shadows, zero noisy gridlines
- Warm light gray (`#E6E5E1`) for all peers and baselines
- **1-Hero Rule**: exactly ONE element gets the warm sunset-aura gradient (`#FF5E8A` -> `#FF8C42` -> `#7A5CFF` -> `#4A6CFF`) for a 0.5-second focal lock
- Supports `16:9` (`1600x900`) and `4:5` (`1080x1350`), English or Chinese labels

### System 2: Minimalist Gallery Magazine Covers (`gallery_cover`)
- Matte warm archival gallery paper (`#EFEFED`) with subtle monochrome paper grain
- Single restrained top monospace brand mark (zero stacked clickbait badges)
- Centerpiece precision isometric wireframe or architectural sculpture (`isometric_bypass`, `isometric_stack`, `prism_monolith`, or your own `custom_svg_path`)
- High-contrast **Didot / Bodoni italic serif** bottom typography (`3:4` and `16:9`)
- **Automatic `5:2` X Article Mobile Safe-Zone Lock**: locks all artwork inside `x = 14%-86%, y = 8%-56%` and suppresses bottom text so X mobile's 42% bottom scrim never clips your cover

---

## Minimal JSON Example

```json
{
  "type": "gallery_cover",
  "ratio": "3:4",
  "brand_mark": "LABULAKA",
  "sculpture": "isometric_stack",
  "sculpture_labels": {
    "layer_1": "01 · PURE SPEC",
    "layer_2": "02 · AURA FOCUS",
    "layer_3": "03 · SAFE ZONE",
    "layer_4": "04 · ARCHIVAL OUT"
  },
  "title": "Zero Slop",
  "subtitle": "EDITORIAL ARCHITECTURE FOR TECHNICAL VISUALS"
}
```

Pass `--html-only` for zero-dependency HTML output, `--scale 2` for retina 2x PNG, or `--debug-safezone` to preview X mobile crop guides on `5:2` covers.

---

## Real Rendered Examples (`examples/`)

Every image below was rendered directly by `scripts/render_card.py` from its matching JSON file in `examples/`.

### 1. System 1: Pure-White Freehand Chart & Architecture (`1600x900`)
![Pure-White Freehand Benchmark](examples/01_freehand_benchmark.png)

### 2. System 2: Minimalist Gallery Magazine Cover (`3:4`, `1200x1600`)
<p align="center">
  <img src="examples/02_gallery_cover_3x4.png" alt="3:4 Minimalist Gallery Magazine Cover" width="460" />
</p>

### 3. System 2: X Article Safe-Zone Cover (`5:2`, `1500x600`)
![5:2 X Article Safe-Zone Cover](examples/03_gallery_cover_x_5x2.png)

---

## Repository Structure

```text
freehand-gallery-skill/
├── SKILL.md                          # Agent Skill specification (Claude Code / Codex / Cursor)
├── scripts/
│   └── render_card.py                # Deterministic JSON -> HTML / PNG renderer
├── assets/
│   └── before_after_showcase.png     # 1600x900 side-by-side showcase
├── examples/
│   ├── 01_freehand_benchmark.json    # System 1 architecture + metric bars spec
│   ├── 01_freehand_benchmark.png
│   ├── 02_gallery_cover_3x4.json     # System 2 3:4 editorial cover spec
│   ├── 02_gallery_cover_3x4.png
│   ├── 03_gallery_cover_x_5x2.json   # System 2 5:2 X Article mobile safe-zone spec
│   ├── 03_gallery_cover_x_5x2.png
│   └── 04_freehand_multipanel.json   # System 1 3-panel benchmark bar chart spec
├── requirements.txt
├── LICENSE                           # MIT
├── README.md
└── README_ZH.md
```

---

## License

MIT License. Built and open-sourced by **Labulaka**.
