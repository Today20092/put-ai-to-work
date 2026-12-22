# DesignCraft notes

Learned from building handouts through the DesignCraft MCP server (headless). Through the `artcraft` gateway, each tool named here runs as `craft_call_tool {app: "designcraft", tool, arguments}`. Check `list_commands` with a narrow `filter` when a command here fails; ids change between versions.

## Files

- Paths are absolute, with `/` separators. The gateway's session has no folder limit, so write only inside the project.
- Save the master, the PDF (`file.exportPdf {path, title, tagged: true}`) and the PNG (`export_png {path, scale: 4}`) with explicit paths in the project's exports folder.
- Convert photos or screenshots to greyscale before placing for black-and-white work (`magick in.png -colorspace Gray out.png`).

## Text

- `frame.create {rect: [x0,y0,x1,y1], content: "text", text}` returns `{id, story}`. A new frame's text is not selected, so `type.char` right after it does nothing. Select first: `text.selectStory {frame: id}`, then `type.char {attrs: {fontFamily, fontStyle, size, leading: {kind: "points", value}, tracking, fill}}` and `type.para {attrs: {align, spaceAfter, leftIndent, firstLineIndent, tabs}}`.
- Partial styling (one bold word): `text.select {story, anchor, focus}` with **UTF-8 byte** offsets (→ is 3 bytes, · is 2), then `type.char`.
- `\n` in the text makes a new paragraph. Hanging indent: `leftIndent` plus negative `firstLineIndent` with a tab after the bullet.
- White text on a black box: `fill: "[Paper]"`. Swatches are `[Black]`, `[Paper]`.
- The document's default font is Source Serif 4; set the family on every frame.

## Shapes

- Rectangle: `frame.create {rect, shape: "rectangle", content: "unassigned"}`, then `object.fill {swatch}` and `object.stroke {weight, swatch, type: {kind: "dashed", pattern: [5, 3]}}`. Rounded corners: `object.cornerOptions {shape: "rounded", size}`.
- Lines: `line.create {a: [x,y], b: [x,y]}` then `object.stroke`.
- Nudge: `transform.move {ids, dx, dy}`.

## Batches

- `batch` with a `script` (one `command {json}` per line) runs many commands as one call. `"$N.id"` / `"$N.story"` refer to step N **of that batch**, so each batch must be self-contained; split long layouts at block boundaries.
- There is no file input: generate the script with a small Python file (frames, styles and byte offsets computed in code), then paste each chunk. Keep the generator in the scratchpad so a change means regenerate, not hand-edit.
- `render_page {scale}` after each batch; look before continuing.
