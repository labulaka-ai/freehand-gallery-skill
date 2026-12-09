# freehand-gallery-skill

**一条命令彻底告别黑底霓虹 AI 廉价图与杂乱封面。**

这是一个开箱即用的开源 Agent Skill + 轻量化 Python 渲染器，让 **Claude Code、Codex、Cursor、Antigravity 及任意 Agent Skill 运行时** 直接输出两套高审美、确定性可控的出版级视觉体系：

1. **System 1：Pure-White Freehand 极简纯白技术数据图**（`16:9` / `4:5`）
2. **System 2：Minimalist Gallery 极简浅灰白画廊杂志封面**（`3:4` / `16:9` / `5:2` X Article 自动锁定手机端安全区）

[English](README.md) · [简体中文](README_ZH.md)

[![MIT License](https://img.shields.io/badge/License-MIT-111111.svg)](LICENSE)
[![YouTube @labulaka_ka](https://img.shields.io/badge/YouTube-@labulaka__ka-FF0000?logo=youtube&logoColor=white)](https://www.youtube.com/@labulaka_ka)
[![X EN @Labulakaai](https://img.shields.io/badge/X_(EN)-@Labulakaai-000000?logo=x&logoColor=white)](https://x.com/Labulakaai)
[![X CN @labulaka_ai](https://img.shields.io/badge/X_(CN)-@labulaka__ai-000000?logo=x&logoColor=white)](https://x.com/labulaka_ai)
[![Bilibili 拉布拉卡hh](https://img.shields.io/badge/Bilibili-%E6%8B%89%E5%B8%83%E6%8B%89%E5%8D%A1hh-00A1D6?logo=bilibili&logoColor=white)](https://search.bilibili.com/upuser?keyword=%E6%8B%89%E5%B8%83%E6%8B%89%E5%8D%A1hh)

![Before and After: 黑底霓虹 AI 廉价图 vs Freehand + Gallery Skill](assets/before_after_showcase.png)

---

## 为什么要做这个 Skill

让大模型直接画技术架构图或文章封面时，默认几乎都会吐出满屏黑底霓虹发光框和彩虹配色，读者滑过信息流 0.2 秒就能认出是 AI 敷衍产物。更坑的是，X 长文（X Article）的 `5:2` 封面在手机端会被强行压上**底部 42% 暗色标题遮罩**，并且**左右各裁掉 12%**，辛辛苦苦放底部的封面大字直接被切得稀碎。

与其跟生图提示词死磕半小时抽盲盒，不如把审美规则写死进 `SKILL.md` 和确定性渲染脚本里，用一个极简 JSON 秒出零错字、零裁切的成品图。

---

## 3 行一键安装（Claude Code / Codex / Cursor）

```bash
# 1. 克隆到你的 Agent Skills 目录
git clone https://github.com/labulaka-ai/freehand-gallery-skill.git ~/.agents/skills/freehand-gallery-skill

# 2. 可选：启用直接导出高清 PNG（若只需纯 HTML/SVG 静态导出可跳过）
pip install playwright && playwright install chromium

# 3. 一条命令跑出第一张成品图
python3 ~/.agents/skills/freehand-gallery-skill/scripts/render_card.py \
  --config ~/.agents/skills/freehand-gallery-skill/examples/01_freehand_benchmark.json \
  --output chart.png
```

> **各工具安装路径提示**：
> - **Claude Code**：`~/.claude/skills/freehand-gallery-skill`
> - **Codex / 通用 Agent**：`~/.agents/skills/freehand-gallery-skill`
> - **Cursor**：放进 `.cursor/rules/` 或项目内 `skills/freehand-gallery-skill`

装好后直接跟你的 Agent 说：「用 `freehand-gallery-skill` 把这组对比数据画成纯白 Freehand 技术图」或「生成一张锁死手机端安全区的 5:2 X 长文画廊封面」。

---

## 两套内置视觉体系

### System 1：Pure-White Freehand 技术数据图（`freehand_bars`, `freehand_arch`）
- 严格 `#FFFFFF` 纯白画布，保证 `>= 30%` 呼吸大留白
- 零边框卡片、零投影、零多余网格线
- 所有陪衬项与基线统一用暖浅灰 `#E6E5E1`
- **唯一主角法则**：整张图只给最核心的一个元素赋予柔和霞光渐变（`#FF5E8A` -> `#FF8C42` -> `#7A5CFF` -> `#4A6CFF`），实现 0.5 秒焦点锁定
- 支持 `16:9`（`1600x900`）与 `4:5`（`1080x1350`），支持国际纯英文标注或国内纯中文标注

### System 2：Minimalist Gallery 极简画廊杂志封面（`gallery_cover`）
- 哑光浅灰白画廊纸底（`#EFEFED`）叠加细腻单色纸纹颗粒
- 顶部仅留单行克制等宽品牌小标，拒绝廉价角标堆砌
- 中央精密等轴测线框 / 建筑雕塑 SVG（内置 `isometric_bypass`、`isometric_stack`、`prism_monolith`，也支持 `custom_svg_path` 传入自定义 SVG）
- 底部采用经典高对比 **Didot / Bodoni 斜体衬线大字**（`3:4` 与 `16:9` 模式）
- **`5:2` X Article 手机端安全区自动锁死**：自动将核心主体锁进 `x = 14%-86%, y = 8%-56%`，并强制禁止底部放字，彻底避开 X 手机端底部 42% 遮罩与左右 12% 裁切

---

## 极简 JSON 示例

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

常用参数：`--html-only`（零依赖纯 HTML 输出）、`--scale 2`（2 倍视网膜高清输出）、`--debug-safezone`（在 `5:2` 封面上叠加 X 手机端裁切与遮罩预览线）。

---

## 实测成品示例（`examples/`）

以下三张图片均由 `scripts/render_card.py` 直接从 `examples/` 里的对应 JSON 一键渲染生成：

### 1. System 1：Pure-White Freehand 技术对比与架构图（`1600x900`）
![Pure-White Freehand 技术对比图](examples/01_freehand_benchmark.png)

### 2. System 2：极简画廊杂志封面（`3:4`，`1200x1600`）
<p align="center">
  <img src="examples/02_gallery_cover_3x4.png" alt="3:4 极简画廊杂志封面" width="460" />
</p>

### 3. System 2：X Article 手机端安全区锁死封面（`5:2`，`1500x600`）
![5:2 X Article 手机端安全区封面](examples/03_gallery_cover_x_5x2.png)

---

## 开源协议

MIT License，由 **Labulaka** 开源维护。欢迎 Star、Fork 与 PR。
