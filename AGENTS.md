# Working on this repo

Workshop material for beginners. Plain words, short sentences. No private names, numbers, student data or client work.

- Change the board only in `board/board.py`, then run `python board/board.py`. It writes both `.excalidraw` files, `lessons.md` and `board/timer.html` (edit `timer.js` or `timer.template.html`, never `timer.html`), updates the shared canvas and prints the stops that changed. Then draw those: `node board/shots.mjs <ids>` (first time: `pnpm install` in `board/`). Look at the pictures in `board/shots/`.
- After a change to a button or link, run `node board/check.mjs`. It presses every button on excalidraw.com. Text drawn on top of a button's clear layer blocks the click, so `hit()` comes last.
- If it stops because someone moved things on the canvas, copy those changes into `board.py` first. `--force` overwrites them.
- The canvas is `mcp-excalidraw-server`; put its address in `board/.canvas-url` (not in Git). With the canvas off, the files are still written.
- Workshop facts (date, price, setup steps) live on events.ourjamaah.org. Link to them.
- Edit `README.md` and `tools.md` by hand. Check each link and command before you add it.
