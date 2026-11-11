# linkedin-post-builder

A Claude Code skill that turns an idea or draft into a ready-to-post LinkedIn
update for **the user**:

- a branded green-serif **quote card** image (1080×1350 PNG → iCloud Drive, plus
  an editable Claude Design canvas), and
- an **algorithm-tuned caption** written for the 2026 LinkedIn algorithm.

## Use

Say things like "make a LinkedIn post from this", "turn this into a post card",
or "write a LinkedIn caption" in Claude Code. The skill triggers automatically.

## Contents

| File | Purpose |
|---|---|
| `SKILL.md` | The skill: workflow, triggers, instructions |
| `reference/render_card.py` | Builds the card HTML from a JSON config (for headless-Chrome → PNG) |
| `reference/card-template.dc.html` | Claude Design canvas artboard template |
| `reference/algorithm-tips.md` | 2026 LinkedIn algorithm do's/don'ts for the caption |
| `reference/brand.md` | Fixed brand values (name, headline, colors, fonts, paths) |

## Render a card manually

```bash
python3 -I reference/render_card.py cfg.json render.html
# then screenshot render.html at 1080x1350 with headless Chrome
```

`cfg.json`: `{photo, name, headline, teaser, line1, line2, payoff, accent}`

## Install

Copy this folder into `~/.claude/skills/` (user-level) or a project's
`.claude/skills/` directory.
