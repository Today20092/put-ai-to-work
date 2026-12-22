# ArtCraft CLIs

Get the apps at https://getartcraft.com. Without them, use another layout tool, such as HTML printed to PDF. The paths below are for Windows.

Every ArtCraft app ships `<app>-cli.exe`. None is on `PATH`; take its path from `%LOCALAPPDATA%\ArtCraft\mcp\apps.json`. `<app>-cli --help` and `<app>-cli commands` are the reference for flags and command ids.

## Build from a script: the batch CLI

Build a piece you lay out from code with the app's batch command. It runs without a window, reads and writes any path, and makes the steps file the editable source: change the generator, run it again.

- VectorCraft: `vectorcraft-cli run --in FILE --commands steps.json --export out.png --export out.pdf --scale 2`. `steps.json` is a JSON array of `{"command": id, "params": {...}}`; leave out `--in` to start a new document. Prints one JSON result per step. Tested 2026-12-09: edit and export in under a second.
- DesignCraft: `designcraft-cli script FILE --in X --save OUT --export OUT`.
- DeckCraft, FigCraft, LightCraft: `<app>-cli run`; LightCraft also `render IN -o OUT`.

Write the steps file from a small generator script in the scratchpad, so coordinates and styles are computed, not hand-typed. Look at the exported PNG after each run.

## Look and adjust: the MCP tools

The `artcraft` MCP tools suit a short look-and-adjust loop on a piece that already exists. Every app's MCP server runs headless, never in the user's open window, and PhotoCraft and FigCraft read and write only `Documents/ArtCraft/Agents/<App>`, so copy files in and out of that folder.

- Keep each `command_batch` to about 15 steps. A 31-step batch dropped the connection to the VectorCraft window (os error 10053) and applied nothing.
- VectorCraft `text.create`: `y` is the first baseline for point type and the top edge for area type (`area: {width, height}`).
