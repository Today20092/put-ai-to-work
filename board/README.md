# The workshop boards

Two Excalidraw files. Don't put names or private information in them: the room sees the live board, and people read this repo.

- `plan.excalidraw`: the plan. Open decisions, the timed morning, what people learn, next courses and what was cut. Not for the room.
- `live-board.excalidraw`: what the room sees. A map, 25 stops (one is the break), 12 side trips, a wall for questions and a wall for website links. The lesson is locked. The notes can move: on the walls, and the jobs in "Which one would you use?".

- `timer.html`: the timer, with your private notes for each stop. `board.py` writes it from `timer.template.html` and `timer.js`, so its plan always matches the board.

## The timer

Open `timer.html` in Chrome or Edge. Press Start, Pause, Back or Next, or click any stop in the list. The morning is drawn like a calendar day:

- Every block stays at its planned time. The filled block is the stop you are on.
- The dark line is now. A red bar shows how far you are behind. A green bar shows how far you are ahead.
- The top line says how many minutes you are ahead or behind, and when the break will start. If you only click through the stops, it says "Looking ahead".

On January 30 it uses the real clock. On any other day it is a practice run: it starts at 10:00, and the line moves only while the timer runs. It remembers its place for 8 hours.

To put it on the board, drag the "Workshop timer" button from that page to your bookmarks bar, once. Then click the bookmark while the board is open.

| Key | What it does |
| --- | --- |
| Page Down or → | Next stop |
| Page Up or ← | The stop before |
| ↓ | The side trips of this stop, one after another |
| ↑ | Back up from a side trip |
| Shift+1 | See the whole board |

A slide clicker works too. Excalidraw has no keys for this in the free version, so they work only after you click the bookmark. Without it, use Back, Map and Next at the bottom of each stop. With it, you can still use those buttons: the timer follows the board. The bookmark holds its own copy of the timer, so drag it again after the timer changes. After you reload the page, click the bookmark again.

"Notes" opens a small window with the timeline, the question to ask, what to show, what people do and the idea to end with. To keep it private, set Windows to extend the display (Windows key+P), share only the board, and keep the notes on your laptop.

## On the day

1. Open https://excalidraw.com in a clean browser window. Opening a file replaces the drawing that is there, so save that one first.
2. Open `live-board.excalidraw` from the menu.
3. Press Share, then start a live session. Give people the link or its QR code. Point `go.ourjamaah.org/ai-board` at it, because the printed worksheet uses that address.
4. Click the "Workshop timer" bookmark.
5. Press Alt+R for view mode, and Alt+Z to hide the tools. In view mode you can click anywhere on a button, also with the laser. In edit mode only the tiny arrow at its corner works.
6. Press K for the laser, and V for the normal pointer.
7. Save the file at the break and at the end. A live session is not a backup.

People who join can write on the two walls. Ask them to double-click a square.

Anyone with the session link can edit, and a locked shape can be unlocked. If the board gets messy, open the file again in a new session.

## What the design means

- Color: each part of the morning has one. Violet is Think, blue is Your agent, green is Your website, orange is What's next. Rose is for you and your values. Yellow is only for words people say to their agent (in the plan, for open decisions). Red is only for warnings.
- Type: Lilita One for titles, Nunito for reading, and the handwriting only for spoken words.
- Icons: the one at the top right says who acts: I explain, You do, or I show. The light bulb at the bottom left is the idea that lasts: say it before you press Next. It stays true when the apps change.
- The map: you are in the middle, because the idea is yours. Each part of the morning is one branch. Read the left side down, then the right side down. No lines cross, so it reads from the back of the room. The small dashed labels are side trips. Open one only if the room needs it. The dashed arrow joins stops 8 and 17, because they are the same idea.

The icons are from [Phosphor](https://phosphoricons.com) (MIT, see `icons/LICENSE`).
