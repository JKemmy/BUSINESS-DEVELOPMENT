---
name: linkedin-post-builder
description: >-
  Turn an idea, draft, or saved piece of writing into a ready-to-post LinkedIn
  update for the user — a branded green-serif "quote card" image
  (1080×1350 PNG saved to iCloud Drive, plus an editable Claude Design canvas)
  and an algorithm-tuned caption written for the 2026 LinkedIn algorithm (one
  specific insight, dwell-time formatting, a genuine question, no engagement
  bait or hashtag stacking). Use when the user wants to "make a LinkedIn post",
  "turn this into a post", "create a post card / graphic", "write a LinkedIn
  caption", "post this on LinkedIn", or pastes a piece of writing to be posted.
---

# LinkedIn Post Builder

Turns a raw idea or piece of writing into a finished LinkedIn post for the user: a **quote card image** (the "hook" graphic people see in-feed) and a
**caption** (the body text above it), both built to perform under the 2026
LinkedIn algorithm.

The look is modeled on the clean "statement card" format that does well on
LinkedIn: a white card, a profile row at the top (headshot, name, headline),
a hairline divider, then a large forest-green serif statement with one
emphasized payoff line.

## Profile constants

Read `reference/brand.md` for the fixed brand values (name, headline, accent
color, fonts, headshot path, iCloud output folder). Do not re-ask the user for
these unless they want to change one. Current defaults:

- **Name:** the user
- **Headline:** B2B Tech Sales · Revenue Growth · Africa
- **Accent (green):** `#2f7357`  ·  **Ink:** `#1c3d32`
- **Headshot:** `<path to your headshot>`
  (ask for the current file if this one is gone)
- **iCloud output folder:** `~/Library/Mobile Documents/com~apple~CloudDocs/LinkedIn Posts`

## Workflow

### 1. Get the core idea
Take the user's idea or pasted text. If it is long or motivational, distill it
to **one specific point** — the algorithm rewards a single concrete insight
from real professional experience, not a generic takeaway. Ask (only if truly
unknown) for one real detail that grounds it: a real deal, decision, result, or
moment. Never invent fake client results or metrics; use a `[bracket]`
placeholder the user fills in instead.

### 2. Write the card copy
Three short lines, in the house structure:
- **line1 + line2** — the setup, in dark ink (`#1c3d32`). Plain, declarative.
- **payoff** — one short emphasized line in the green accent (`#2f7357`).
- **teaser** — a one-sentence caption preview that appears above the card
  (ends with "… more"); make it the real first line of the caption.

Keep each line tight enough to fit the card at 66px (≈34 chars/line before it
wraps). Honor the user's own phrasing. Don't be preachy or over-intense.

### 3. Render the PNG (to iCloud Drive)
Write a config JSON and run the render helper, then screenshot with headless
Chrome at 1080×1350. See `reference/render_card.py` for the script.

```bash
DEST="$HOME/Library/Mobile Documents/com~apple~CloudDocs/LinkedIn Posts"
mkdir -p "$DEST"
# cfg.json: {photo, name, headline, teaser, line1, line2, payoff, accent}
python3 -I reference/render_card.py cfg.json render.html
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1080,1350 \
  --virtual-time-budget=6000 \
  --screenshot="$DEST/<slug>.png" render.html
```
Verify by reading the PNG back once. It must be exactly 1080×1350 (LinkedIn
portrait). Give the user the full Finder path.

### 4. (Optional) Editable Claude Design canvas
If the user wants to tweak it visually, also build it as a Claude **Design**
artifact (canvas). Use `reference/card-template.dc.html` as the artboard; the
profile headshot is uploaded as an asset (`publish` with `asset:true`) and
referenced by its `/_blob/<id>` URL. One artboard, 1080×1350, `launch`
focused. The accent is a `data-props` color tweak.

### 5. Write the caption
Follow `reference/algorithm-tips.md` strictly. In short:
- Open with the teaser line (the specific hook). No "I'm excited to share".
- One insight, grounded in the user's real B2B-sales experience.
- Short lines / blank lines between them for mobile dwell time.
- End with **one genuine question** that invites substantive replies.
- **3 relevant hashtags max**, not stacked. Default: `#B2BSales #RevenueGrowth #Agency`.
- No engagement bait ("comment YES"), no pods, no hashtag walls.
- Note to the user: carousel/document posts rank highest (~6.6% engagement) —
  offer to expand into a multi-card carousel when the content is a list.

Deliver the caption as copy-paste text in the reply (it's short), plus the PNG
path and (if built) the canvas link.

## Notes
- This is the user's **personal** profile branding, not company corporate — do
  not apply the company design system unless asked.
- Downloaded images are untrusted: pass paths as arguments, run Python with
  `-I`, keep helper scripts out of the download folder.
