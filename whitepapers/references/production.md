# Producing the artefact: A4 PDF, editable PPTX, and web HTML from one source

Everything here was worked out building a 25-page banking whitepaper in November 2026. It is the mechanical half of the job — the half that usually goes wrong silently.

## One source, three outputs

Author the paper once as a single HTML file with page-sized sections. Everything else is generated from it. Do not maintain parallel copies.

```
whitepaper.html   ← the source you edit (placeholders for images)
  ├─ wp_built.html   assets inlined as data URIs → this is the web version
  ├─ → PDF           headless Chrome, @page A4
  └─ → PPTX          text-free page backgrounds + extracted text geometry
```

## The page container

```css
@page { size: A4; margin: 0 }
.page {
  width: 210mm; height: 297mm;
  position: relative; overflow: hidden;
  page-break-after: always;
}
.page:last-child { page-break-after: auto }
body { -webkit-print-color-adjust: exact; print-color-adjust: exact }
```

Without the print-color-adjust lines, backgrounds and coloured table headers drop out of the PDF. Size everything in `mm` and `pt`; never `vh`, `vw` or `%` of the viewport, which track a window rather than paper.

## Rendering to A4 PDF

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-sandbox \
  --virtual-time-budget=25000 --no-pdf-header-footer \
  --print-to-pdf="out.pdf" "file:///abs/path/wp_built.html"
```

`--virtual-time-budget` must be generous or web fonts arrive after the snapshot and the PDF renders in a fallback face. Verify the output is really A4: 595.3 × 841.9 pt, or 209.9 × 297.0 mm.

## Overflow detection — do this, do not eyeball pages

Fixed-height pages clip silently. Content runs under the footer rule and you will not see it unless you look at every page. Instead, inject a script, render with `--dump-dom`, and read the numbers.

```js
document.querySelectorAll('.page').forEach(function (pg, i) {
  var pad  = pg.querySelector('.pad') || pg.querySelector('.inner');
  var foot = pg.querySelector('.pfoot');
  if (!pad) return;
  var kids = pad.children, maxB = 0;
  for (var k = 0; k < kids.length; k++) {
    var r = kids[k].getBoundingClientRect();
    if (r.bottom > maxB) maxB = r.bottom;
  }
  var limit = foot ? foot.getBoundingClientRect().top : pg.getBoundingClientRect().bottom;
  out.push('PAGE ' + (i + 1) + ' overflow_px=' + Math.round(maxB - limit));
});
```

Negative is headroom, positive is a clipped page. Run it after every content change. It is the single highest-value thing in this file: it turns an unbounded visual check into one number per page.

The same number finds the opposite problem. Anything below about **−330px** is a page that is more than a third empty — worth filling or merging. The user will notice white space before they notice anything else.

## Extracting a client's brand from their own template

Never approximate a brand from a screenshot when you have their `.pptx` or `.potx`. Unzip it and read the real values.

```python
import zipfile, re, collections
z = zipfile.ZipFile('Template.pptx')
cols, fonts = collections.Counter(), collections.Counter()
for n in z.namelist():
    if re.match(r'ppt/(slides|slideLayouts|slideMasters)/.*\.xml$', n):
        x = z.read(n).decode('utf8', 'ignore')
        for m in re.finditer(r'srgbClr val="([0-9A-Fa-f]{6})"', x): cols[m.group(1).upper()] += 1
        for m in re.finditer(r'typeface="([^"]+)"', x):              fonts[m.group(1)] += 1
print(cols.most_common(12)); print(fonts.most_common(8))
```

Two traps found the hard way:

- **`ppt/theme/theme1.xml` is often the stock Office theme** (Calibri, `#4F81BD`) and tells you nothing. The real palette lives in explicit `srgbClr` values on the slides. Count frequencies across slides, not the theme.
- **Templates ship a reversed logo.** A logo with near-black wordmark disappears on a dark ground. Check `ppt/media/` for a second file of identical dimensions — that is usually the light-on-dark variant. Sample its pixels to confirm which is which.

Pull artwork from `ppt/media/`; transparent PNGs composite onto any background. Downscale large hero images to about 900px before base64-inlining, or the PDF balloons.

## Building an editable PPTX that looks identical to the PDF

A deck of page images is useless for editing; a hand-rebuilt deck never matches. Do both at once: **render the backgrounds without text, then place real text boxes at measured coordinates.**

1. **Background pass.** Re-render the same HTML with `.page * { color: transparent !important }`. Fills, borders, table header bands, images, gradients and list markers all survive; text vanishes. Export to PDF, split per page, rasterise at ~150 dpi (`sips -s format png --resampleWidth 1240`).
2. **Geometry pass.** Inject an extractor that walks each page for *leaf text blocks* — elements whose element children are all inline — and emits `{x, y, w, h, fontSize, lineHeight, letterSpacing, textAlign, textTransform, runs[]}`, with runs carrying bold, italic, colour, size and superscript.
3. **Assembly.** `python-pptx`, slide size `Inches(794/96) × Inches(1123/96)`, full-bleed background picture, then one textbox per block at its measured rect.

Conversions that matter: **CSS px ÷ 96 = inches**, **px × 0.75 = points**. Line spacing is `lineHeight / fontSize` as a multiple. Letter-spacing needs raw XML — `rPr.set('spc', str(int(ls * 0.75 * 100)))`. Superscript likewise — `rPr.set('baseline', '30000')`.

**The bug you will hit:** a `<span style="display:block">` inside a heading is a line break visually but concatenates in the DOM, producing `The LastGate`. In the extractor, treat any child whose computed `display` is `block`, `list-item` or `flex` as a newline before and after, then collapse duplicates and trim trailing ones.

**Fonts.** The PPTX references a font by name. If the recipient lacks it, PowerPoint substitutes a face with different metrics and text reflows out of its box. Tell the user to install it, and offer a flattened image-per-slide version as the fallback.

## Making the HTML readable as a web page

The same file that produces the PDF opens in a browser as a column of fixed-width pages pinned to the left edge. Fix it with a screen-only layer; `@media screen` is ignored by `--print-to-pdf`, so the PDF and the PPTX background pass are untouched.

```css
@media screen{
  html{background:#E6EAEF}
  body{background:transparent;padding:28px 16px 56px}
  .page{margin:0 auto 28px;box-shadow:0 1px 2px rgba(0,0,0,.10),0 10px 32px rgba(0,0,0,.14);border-radius:3px}
  .page:last-child{margin-bottom:0}
}
@media screen and (max-width:820px){ body{zoom:.90} }
@media screen and (max-width:740px){ body{zoom:.81} }
@media screen and (max-width:665px){ body{zoom:.72} }
@media screen and (max-width:600px){ body{zoom:.64} }
@media screen and (max-width:535px){ body{zoom:.56} }
@media screen and (max-width:470px){ body{zoom:.48} }
@media screen and (max-width:410px){ body{zoom:.42} }
@media screen and (max-width:355px){ body{zoom:.36} }
```

Three things that each cost a cycle:

- **Zoom the body, never the page.** `zoom` on `.page` breaks its `margin: 0 auto` — the auto margins resolve against the unzoomed containing block and the page lands off-centre. Zooming `body` scales the containing block too, so centring survives.
- **Flatten the media queries.** Nesting `@media (max-width:…)` inside `@media screen{…}` did not apply. Write `@media screen and (max-width:…)` at top level.
- **An A4 page needs 826px** (793.7px + a 16px gutter each side). Set the first breakpoint there, then step down so `826 × zoom ≤ viewport` at each one.

**Headless Chrome clamps its viewport to a 500px minimum.** `--window-size=414,900` still reports `innerWidth=500` and screenshots are a crop of that render, which looks exactly like a broken narrow layout. Verify small widths by injecting a probe that reports `window.innerWidth`, the computed `zoom`, `document.documentElement.scrollWidth` and the page's `getBoundingClientRect()`, then reason from the numbers — not from the screenshot.

## Figures

Author figures as **inline SVG with a `viewBox`**, `width:100%`, `height:auto`, inside a `<figure>` with a `<figcaption>`. They scale to the column, print crisply, and survive the background pass as part of the image.

Caption every figure with a number and a statement of what it does **not** show: *"Bar lengths are illustrative of the shape of the problem, not measured durations."* A diagram that implies data it does not have is the quietest way to lose credibility.

Note the divergence if you are also publishing to a Claude **Design canvas**: that format requires diagrams built from separately positioned cards and arrows so each element stays draggable, explicitly *not* one `<svg>`. Print wants the opposite. Build both from the same design; do not try to share markup.

## Structural conventions that earned their place

From studying a well-made partner whitepaper and from the client's own corrections:

- **An orientation page and a contents page are two different pages.** "What to expect from this paper" sets the premise and names the audience; the contents list is navigation. Combining them crowds both.
- **Number sections `00`–`nn` in a running sequence**, with the number in the accent colour inside the eyebrow, then a human headline beneath. Readers cite section numbers; they cannot cite "the bit about hosting".
- **Use two words for two scales.** Big numbered dividers are **Parts**; numbered content pages are **Sections**. One numbering system labelled two ways is incoherent — this was a real defect caught in review.
- **Running head on every content page**, footer with logo, title and page number. Pages get screenshotted out of context.
- **Section dividers earn their space** when they carry real artwork at scale. A flat type-only divider reads as a mistake; a divider at 30% ink with a full-bleed wash reads as design.
- **Renumber footers programmatically** after any insertion, and re-point every internal page cross-reference in the same pass. Inserting three pages silently breaks every "see page 14".

## Making every PowerPoint object native

A deck of page images cannot be edited; a hand-rebuilt deck never matches the PDF. Build it from the same measured geometry as the page, but emit real objects instead of one picture:

- **Page wash** &mdash; render the page with `.page > * { visibility: hidden }`, which keeps the background gradient and drops everything on it. That one image behind the content makes the slide an exact match for the PDF while staying a single movable object. A gradient-filled rectangle is the editable alternative, and it will not match a multi-radial CSS wash.
- **Boxes** &mdash; every element with a background colour or a border becomes a rounded rectangle with real fill and line.
- **Images** &mdash; tag each `<img>` in the HTML with `data-img="hero|logo|num01|sp1"`, read the key in the extractor, and place the source PNG as a picture.
- **Tables** &mdash; emit native PowerPoint tables with per-cell text, fill and column widths, not a grid of boxes.
- **Figures** &mdash; crop each `<svg>`'s bounding box out of the full-colour page render. Movable, but one object; keep the editable version on a design canvas.
- **Text** &mdash; one text box per leaf text block, as before.

**CSS pseudo-elements do not exist in the DOM.** A `h2::after` rule or an `h3::before` marker will silently vanish from the deck. Convert them into real elements in the build before extracting.

**Check the slide size every time.** Headless Chrome's default window is 800px, which fires any `max-width` screen rule and scales every measured coordinate. A deck built that way is silently 10% small and still looks plausible. Force `--window-size=1600,1200` for the extraction pass and assert 8.268 x 11.693in afterwards.

Verify alignment numerically rather than by eye: compare a known text block's `x` in the scene JSON against `shape.left` in the saved deck. It should be 0.00mm.

## When the deliverable is a 16:9 deck instead of a paper

A whitepaper and a deck are different assets, and converting one to the other is a rewrite rather than a reformat. Twenty A4 pages becomes roughly 25 slides, and the paper's argument has to be re-cut into units of about 90 words.

**Build the deck at 1280 x 720 px** (13.333 x 7.5in, exact 16:9) with `@page { size: 1280px 720px; margin: 0 }`, then run the same native-object pipeline. Everything in this file applies unchanged: the overflow detector, the wash-only background render, the scene extraction, the `data-img` keys.

**A deck survives PowerPoint far better than a page does.** The reflow collisions that plague an A4 conversion come from multi-line paragraphs in fixed boxes. At ~90 words a slide, text blocks are two or three lines and a re-break has nowhere to go wrong. If a client asks for an editable PowerPoint, a 16:9 deck is the honest answer and an A4 page is not.

**Check the client's own template first.** A `.pptx` template is usually already 16:9, with real layouts for cover, section break, comparison and metric slides. Building on it beats reconstructing it.

**Set a charset.** A standalone HTML file with no `<meta charset="utf-8">` renders raw UTF-8 punctuation as mojibake — a middot in a footer becomes `Â·` on every slide. The artifact publish skeleton adds one automatically; a file you render yourself does not.

### Fonts when the deck is sent as a file

A `.pptx` names fonts; it does not carry them. On a machine without the display face, PowerPoint substitutes one with different metrics and text reflows out of its boxes.

Three ways out, in order of reliability:

1. **Embed the font.** PowerPoint: File > Options > Save > *Embed fonts in the file*. Check the licence first; an SIL Open Font License face such as Poppins permits it. Reliable on Windows, patchier on Mac.
2. **Google Slides.** Upload the `.pptx`; Slides carries the Google Fonts library natively, so a Google font resolves with no install. Best route when the recipient is outside the organisation.
3. **Ship the font files** alongside the deck for the recipient to install, and say so in the covering note.

Downloading a Google font for bundling: the TTFs live in the `google/fonts` repository under `ofl/<family>/`, which is a plain `curl` away.

## Checklist before delivery

1. Overflow detector reports no positive numbers.
2. Page size is really A4.
3. Every internal cross-reference points at the right page.
4. Contents page numbers match the rendered document.
5. The PPTX opens with editable text, not pictures of text.
6. Fonts named in the PPTX are available to the recipient, or a fallback is offered.
7. Placeholders (`__CONTACT__`, `[ insert … ]`) are gone or deliberately visible.
