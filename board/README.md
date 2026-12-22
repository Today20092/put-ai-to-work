# The workshop boards

Two Excalidraw files. Don't put names or private information in them: the room sees the live board, and people read this repo.

- `plan.excalidraw`: the plan. Open decisions, the timed morning, what people learn, next courses and what was cut. Not for the room.
- `live-board.excalidraw`: what the room sees. A map, 24 stops (one is the break), a wall for questions and a wall for website links. The lesson is locked. The notes on the walls and the jobs in "Which one would you use?" can move.

- `timer.html`: the timer, with your private notes for each stop. `board.py` writes it from `timer.template.html` and `timer.js`, so its plan always matches the board.

## The timer

Open `timer.html` in Chrome or Edge. Press Start, Pause, Back or Next, or click any stop in the list. The morning is drawn like a calendar day:

- The dark line is now. It moves down through the blocks.
- The thin strip on the left is the plan. The wide blocks are your real morning.
- When a stop runs long, the later blocks slide down. The striped part is time past the plan.
- The top line says how many minutes you are ahead or behind, and when the break will start.

On January 30 it uses the real clock. On any other day it counts as if you started at 10:00, so you can practice at any hour. It remembers its place for 8 hours.

To put it on the board, drag the "Workshop timer" button from that page to your bookmarks bar, once. Then click the bookmark while the board is open.

| Key | What it does |
| --- | --- |
| Page Down or → | Next stop |
| Page Up or ← | The stop before |
| Shift+1 | See the whole board |

A slide clicker works too. Excalidraw has no keys for this in the free version, so they work only after you click the bookmark. Without it, use Back, Map and Next at the bottom of each stop. After you reload the page, click the bookmark again.

"Notes" opens a small window with the timeline, the question to ask, what to show and what people do. To keep it private, set Windows to extend the display (Windows key+P), share only the board, and keep the notes on your laptop.

## On the day

1. Open https://excalidraw.com in a clean browser window. Opening a file replaces the drawing that is there, so save that one first.
2. Open `live-board.excalidraw` from the menu.
3. Press Share, then start a live session. Give people the link or its QR code.
4. Click the "Workshop timer" bookmark.
5. Press Alt+Z to hide the tools and Alt+R for view mode. On the map, click the small arrow at the top right corner of a card to jump to that stop. "Back to map" returns.
6. Press K for the laser, and V for the normal pointer.
7. Save the file at the break and at the end. A live session is not a backup.

Anyone with the session link can edit, and a locked shape can be unlocked. If the board gets messy, open the file again in a new session.

## What the design means

- Color: blue is "I explain", teal is "You do", purple is "I show", grey is a break. Yellow is only for words people say to their agent (in the plan, for open decisions). Red is only for warnings.
- Size: the largest text is the stop's title, the middle size is the lesson, the smallest is a side note.
- Space: each row on the map is one part of the morning. Things that belong together sit close.
