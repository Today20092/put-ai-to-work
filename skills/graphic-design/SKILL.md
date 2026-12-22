---
name: graphic-design
description: >-
  Design graphics and documents with ArtCraft apps (DesignCraft, VectorCraft,
  PhotoCraft, DeckCraft, FigCraft) or any layout tool: flyers, handouts,
  trifolds, posters, social posts, banners, slides, illustrations. Applies
  grid systems, hierarchy, typography, colour and medium theory. Use when
  creating, rebuilding, critiquing or polishing a visual piece for print or
  screen, including printable PDFs, reports and proposals, even when the user
  only asks for a layout fix or doesn't name this skill.
targets:
  - '*'
---
# Graphic design

Design is deciding what the viewer sees first, second and third, and making that order feel inevitable. The ideas below explain *why* layouts work; the numbers in the reference files are their consequences. Apply an idea where it serves the piece, and when you depart from one, do it visibly and be able to say why.

Reference files, read when the branch applies:

- Building any grid (every layout with more than one block): [grid.md](grid.md), Müller-Brockmann's construction method with worked numbers.
- Paper or PDF for printing: [print.md](print.md).
- Screens (social posts, banners, thumbnails, slides): [screen.md](screen.md).
- Any ArtCraft app, before the first call: [craft-cli.md](craft-cli.md), batch CLI or MCP tools.
- DesignCraft through MCP: [designcraft-notes.md](designcraft-notes.md).


## The ideas

### Order

Order is the point of a layout. Information set out clearly is read faster, understood better, remembered longer, and believed more (Müller-Brockmann). Every other idea here serves order.

### Grid

A grid divides the **type area** into **fields**: each field is one column wide and a whole number of text lines deep, separated by whole empty lines. Because the field is made of lines, a picture placed in a field starts and ends on a text line, and every column lines up with every other. That shared alignment is what makes separate elements read as one system.

- The grid comes from the job. Inventory the content (amount of text, number and importance of pictures), the format and the medium first, then derive the grid; a stock grid forces the content into the wrong shape.
- **Line pitch** is the master unit. Body size plus leading sets it (10/12 gives a 12 pt pitch). Every other style's pitch is a factor or multiple of it (captions 7/8 and titles 20/24 both meet a 12 pt pitch every 24 pt), and every vertical gap is a whole number of lines. Half-line gaps are what make columns drift.
- Fewer fields and fewer picture sizes give a calmer page. Choose the fewest fields that hold the content.
- The grid is an instrument, not a guarantee. It makes good decisions easier; it does not make them.

### Hierarchy

The viewer glances before deciding to read, and in that glance one thing must win. Rank content by what the viewer needs first, then spend contrast in that order: size, weight, colour, space and position. Make each step unmistakable: a size or weight one step away from its neighbour reads as an error. White space alone can mark a title. Test by blurring the render: the order you see is the order the viewer gets.

### Proximity

Space says what belongs together before a word is read. The gap inside a group (title to its text) is clearly smaller than the gap between groups. Equal relationships get equal gaps across the whole piece. On a grid, these gaps are whole lines.

### Typography

Type carries the message and the tone. One family for text, at most one more for display, never two similar faces (two grotesques, two old-style serifs) side by side. A measure of 50–65 characters (7–10 words) per line; long lines tire the eye, short ones force constant line changes. Leading tight enough that lines cohere, open enough that the eye finds the next line. Display type may break the measure rules because its job is to stand out. Flush left, ragged right for reading; normal letterspacing. Cut copy before shrinking type.

### Margins

Margins frame the type area and absorb trimming error. Unequal margins with the deepest at the foot look settled; equal margins look indecisive, and a type area set low looks as if it is falling off the page. Start from head 1.5 : inner 1 : outer 2 : foot 3 and adapt.

### Optical alignment

Mathematical and perceived alignment differ. Align text by baselines, pictures by cap height at the top and descenders at the bottom, markers by the visible ink of the line beside them. Get the numbers right, then check the render and correct by eye.

### Contrast and colour

Contrast does the ranking; colour adds meaning. Set the ranking in lightness first, so it holds in colour and in greyscale alike, then add hue. Use few colours with roles: a neutral, one accent for what matters. Compute text contrast with the WCAG 2.2 formula rather than judging it: 4.5:1 for text, 3:1 for large text (18 pt, or 14 pt bold) and for graphics needed to understand the content, 7:1 for small or important text.

### Pictures

Size pictures by importance, in a few formats that each span whole fields. Leave white space between pictures so their forms stay separate; butt them together only to make one atmospheric image. Anchor cut-out shapes to a field with a tint, frame or rules, because a free-floating shape looks unplaced. Vector for type, logos, icons, diagrams, QR codes and illustration; raster only for photographs and screenshots.

### Unity

Repeat a few decisions (one rule weight, one corner radius, one icon style, one grid across cover and inside, slide master and slides) so the work looks made by one hand. Reuse an existing style before adding one.

### Deviation

A bled photo, a display line wider than the measure, butted pictures: these are choices. Make a departure large enough to read as intent, and name its reason. A near miss (2 pt off the grid) reads as a mistake.

## Process

1. **Brief.** Who sees it, where, from how far, for how long, and the one thing they should do or know. For print, which output: full colour, black and white, or colour that will also be photocopied. Final copy in hand, every fact verified against its source. Done when the copy is final, each item has a rank, and the output is named.
2. **Medium.** Read print.md or screen.md and set up the canvas: format, margins, bleed or safe zones, colour mode, reading distance. Done when the geometry exists as guides.
3. **Grid.** Follow grid.md: line pitch, type area, columns, fields, type scale on the pitch, palette with roles. Write the numbers into the generator script or a notes file. Done when every style, gap and field is a whole-line value and the arithmetic closes (fields × lines + gaps = type-area lines).
4. **Sketch.** Two or three arrangements, small but true to scale; keep the strongest and build it at full size. Done when one arrangement is chosen for a stated reason.
5. **Compose.** Place content in rank order on the fields. Done when every edge sits on a column or field line, every baseline on the pitch, and each departure has a reason.
6. **Critique.** Render at real size and zoomed. Blur test, then check the piece against every idea above, fixing the largest problem first. Done when you can say why each element is where it is and no idea above is violated without a reason.
7. **Deliver.** Run the medium's preflight. Save the editable master and exports together in the project's exports folder. Done when the files open and the remaining physical or platform checks are named.

## Sensitive content

Passwords, logins and personal data are hard to take back once printed or posted. Put them in a marked staff-only area, keep the files out of public folders and git, and tell the user what the piece contains.
