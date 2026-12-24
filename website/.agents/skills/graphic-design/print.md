# Print

Paper is read at 30–35 cm, under whatever light is there, often by someone who did not ask for it, and nothing can be fixed after printing.

## Geometry

- **Trim, bleed, safe area.** Trimming wanders by 1–5 mm, so edges need slack. Use the printer's official product template; a preflight tool does not check safe zones or folds. Commercial bleed is often 0.125 in (9 pt): extend backgrounds into it and keep text, QR codes and faces inside the safe area. Office printers cannot print to the edge; keep ink at least 0.25 in (18 pt) inside.
- **Folds.** Guides at each fold; each panel is its own page with its own margins, and panel headings and QR codes stay clear of folds. A letter trifold's inside flap is narrower; take panel widths from the template. Make a folded mock-up and read it in order before approving.
- **Format.** Use standard sizes (US Letter in the US, A-series elsewhere); they fit presses, envelopes and filing.

## Type sizes

GOV.UK accessible-print guidance: body at least 12 pt, 14 pt when readers may have sight loss, 16 pt and above is large print. Some faces look larger than others at the same size. Reduce text before reducing size. Staff-only reference sheets can go to 10 pt body; captions no smaller than 8 pt.

## Ink

The brief fixes one of three outputs: **full colour**, **black and white**, or **colour that will also be photocopied** (flyers, handouts and anything left on a table). Build for that output; the last one meets both lists below.

- **Small text in 100% black (K only)** in every output. It overprints and survives plate misregistration; rich black or registration black on small type shows colour fringes. Use rich black only for large solids.

### Full colour

- **Specify colour in print values.** Use the CMYK or spot values the brand gives; otherwise the printer converts RGB to CMYK, and saturated screen colours (bright blues, greens, oranges) fall outside CMYK and print duller.
- **Dark colours and large solids shift most.** Navy, deep green and maroon go muddy, darker or banded on toner printers; uncoated paper dulls every colour. Proof on the real printer and stock before the run.
- **Contrast is an estimate.** Ratios computed in sRGB shift with paper and press; keep a margin above 4.5:1 for text printed on colour.
- **Commercial print:** export PDF/X-4 with the printer's output intent, and ask for a printed proof when a colour must match.

### Black and white

- Grey panels at 10–20% (office printers lose tints below about 8%).
- Convert photos and screenshots to greyscale and check they still read.
- Prefer outlines and light tints to large solid black, which wastes toner and streaks.

### Colour that will be photocopied

Design in full colour, then check a greyscale render: the ranking still reads, text keeps its contrast, and nothing depends on hue alone. Fix by changing lightness or adding a label, and keep the colour version.

## Resolution

Effective resolution = image pixels ÷ placed inches; enlarging an image in the layout lowers it. 300 ppi for anything held in the hand (flyers, cards, handouts), 150 ppi for posters viewed from across a room. Keep type and vector art as vectors in the PDF; an image of text is already rasterised.

## Preflight

1. No overset text, no missing or substituted fonts.
2. Render at 2–4×: clipping, collisions, uneven gaps, widows, grid drift.
3. Export the PDF: PDF/X-4 for commercial print (carries everything the press needs plus an output intent), or the printer's stated standard; plain PDF for office printing. Make the PNG preview from that same PDF. Decode any QR code from the render.
4. Print one copy at 100% on the real printer and stock; fold it if it folds. Read at arm's length; check colours match the proof, dark solids did not go muddy or band, and greys and fine lines survived.
5. Record which checks were digital and which physical.
