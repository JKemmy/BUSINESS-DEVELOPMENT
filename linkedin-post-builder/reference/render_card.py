"""Render a LinkedIn quote card to a standalone HTML file (for headless-Chrome
screenshotting to a 1080x1350 PNG).

Usage:
    python3 -I render_card.py cfg.json render.html

cfg.json fields (all optional except the statement lines):
    photo     path to a headshot image (jpg/png); omit for a monogram circle
    name      default "the user"
    headline  default "B2B Tech Sales · Revenue Growth · Africa"
    teaser    caption-preview line shown above the card (ends with "… more")
    line1     statement line 1 (dark ink)
    line2     statement line 2 (dark ink)
    payoff    emphasized payoff line (accent green)
    accent    hex accent, default "#2f7357"
    ink       hex dark ink, default "#1c3d32"
"""
import base64, json, sys, os, html as _html

cfg_path, out_path = sys.argv[1], sys.argv[2]
with open(cfg_path, encoding="utf-8") as f:
    cfg = json.load(f)

accent = cfg.get("accent", "#2f7357")
ink = cfg.get("ink", "#1c3d32")
name = cfg.get("name", "the user")
headline = cfg.get("headline", "B2B Tech Sales · Revenue Growth · Africa")
teaser = cfg.get("teaser", "")
line1 = cfg.get("line1", "")
line2 = cfg.get("line2", "")
payoff = cfg.get("payoff", "")

# avatar: embedded photo if given, else a monogram from the initials
photo = cfg.get("photo")
if photo and os.path.exists(photo):
    with open(photo, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    ext = "png" if photo.lower().endswith(".png") else "jpeg"
    avatar = (f'<img src="data:image/{ext};base64,{b64}" alt="{_html.escape(name)}" '
              f'style="width:132px;height:132px;flex:0 0 132px;border-radius:50%;'
              f'border:4px solid {accent};object-fit:cover;">')
else:
    initials = "".join(w[0] for w in name.split()[:2]).upper()
    avatar = (f'<div style="width:132px;height:132px;flex:0 0 132px;border-radius:50%;'
              f'border:4px solid {accent};background:#e8efe9;display:flex;'
              f'align-items:center;justify-content:center;font-weight:600;'
              f'font-size:50px;color:{accent};">{_html.escape(initials)}</div>')

e = _html.escape
doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap">
<style>
  html, body {{ margin: 0; padding: 0; }}
  .card {{ width: 1080px; height: 1350px; box-sizing: border-box; background: #ffffff;
    padding: 96px 100px; display: flex; flex-direction: column;
    font-family: 'Source Serif 4', Georgia, 'Times New Roman', serif; }}
  .teaser {{ margin: 0 0 56px; font-family: -apple-system,'Helvetica Neue',Helvetica,Arial,sans-serif;
    font-size: 30px; line-height: 1.45; color: #313b36; }}
  .teaser .more {{ color: #6b7570; }}
  .profile {{ display: flex; align-items: center; gap: 30px; padding-bottom: 40px;
    border-bottom: 2px solid #e3e6e3; }}
  .name {{ margin: 0; font-weight: 700; font-size: 52px; line-height: 1.05;
    letter-spacing: -0.01em; color: {ink}; }}
  .headline {{ margin: 10px 0 0; font-family: -apple-system,'Helvetica Neue',Helvetica,Arial,sans-serif;
    font-size: 28px; line-height: 1.3; color: #6b7570; }}
  .statement {{ display: flex; flex-direction: column; margin-top: 76px; }}
  .line {{ margin: 0 0 44px; font-weight: 600; font-size: 66px; line-height: 1.2;
    letter-spacing: -0.015em; color: {ink}; }}
  .rule {{ width: 92px; height: 6px; border-radius: 3px; background: {accent}; margin: 8px 0 48px; }}
  .payoff {{ margin: 0; font-weight: 600; font-size: 66px; line-height: 1.2;
    letter-spacing: -0.015em; color: {accent}; }}
</style>
</head>
<body>
<div class="card">
  <p class="teaser">{e(teaser)}&nbsp;<span class="more">more</span></p>
  <div class="profile">
    {avatar}
    <div style="min-width:0;">
      <p class="name">{e(name)}</p>
      <p class="headline">{e(headline)}</p>
    </div>
  </div>
  <div class="statement">
    <p class="line">{e(line1)}</p>
    <p class="line">{e(line2)}</p>
    <div class="rule"></div>
    <p class="payoff">{e(payoff)}</p>
  </div>
</div>
</body>
</html>
"""
with open(out_path, "w", encoding="utf-8") as f:
    f.write(doc)
print("wrote", out_path)
