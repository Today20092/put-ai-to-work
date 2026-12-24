// The workshop timer. Runs on its own (timer.html) or on top of excalidraw.com (the bookmark in timer.html).
// board.py puts the plan in STOPS: [{id,min,kind,title,col:[pale,ink],more:[[id,title]],show,they,ask,last}].
(() => {
  if (window.__workshop) return window.__workshop.notes();
  const STOPS = __STOPS__;
  const START = 10 * 60, DAY = "2027-01-30", PRAYER = 12 * 60 + 43 - START, KEY = "workshop-timer-2", PX = 10;
  const PLAN = STOPS.map((s, i) => STOPS.slice(0, i).reduce((a, b) => a + b.min, 0));
  const TOTAL = STOPS.reduce((a, b) => a + b.min, 0), BREAK = STOPS.findIndex((s) => s.kind === "break");
  const onBoard = location.hostname === "excalidraw.com";
  // i: the stop. m: its open side trip, or -1. log: what really happened, as [stop, from, to]. An open entry (to is null) means the timer runs.
  const fresh = () => ({ i: 0, m: -1, log: [], t0: null });
  let st = fresh();
  try { const old = JSON.parse(localStorage.getItem(KEY)); if (old && old.log && STOPS[old.i] && Date.now() - (old.t0 || 0) < 8 * 36e5) st = old; } catch {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch {} };
  const open = () => { const l = st.log[st.log.length - 1]; return l && l[2] == null ? l : null; };
  const spent = (i) => st.log.reduce((a, [n, from, to]) => a + (n === i ? (to ?? Date.now()) - from : 0), 0);
  const left = (i) => STOPS[i].min * 6e4 - spent(i);
  const mmss = (ms) => { const s = Math.ceil(Math.abs(ms) / 1000); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
  // Every time below is in minutes after 10:00. On the day that is the real clock. A practice run counts only while the timer runs.
  const minute = () => {
    const d = new Date(st.t0 || Date.now()), day = new Date(DAY + "T10:00");
    if (d.toDateString() === day.toDateString() && d.getHours() >= 9) return (Date.now() - day) / 6e4;
    return st.log.reduce((a, [, from, to]) => a + (to ?? Date.now()) - from, 0) / 6e4;
  };
  const clock = (m) => { const t = Math.round(m) + START; return `${((Math.floor(t / 60) + 11) % 12) + 1}:${String(t % 60).padStart(2, "0")}`; };
  const rem = (i) => Math.max(0, left(i)) / 6e4;
  // When stop n begins if every stop from here takes its planned time.
  const eta = (n) => { let t = minute() + rem(st.i); for (let i = st.i + 1; i < n; i++) t += rem(i); return t; };

  // ---- the board
  let app;
  const findApp = () => {
    const el = document.querySelector(".excalidraw"), k = el && Object.keys(el).find((k) => k.startsWith("__reactFiber$"));
    for (let f = k && el[k]; f; f = f.return) { const n = f.stateNode; if (n && n.scene && n.state && "selectedElementIds" in n.state) return n; }
  };
  const jump = () => {
    if (!onBoard) return;
    const id = st.m < 0 ? STOPS[st.i].id : STOPS[st.i].more[st.m][0];
    app = findApp();
    const frame = app && app.scene.getNonDeletedElements().find((e) => e.id === id);
    problem = !app ? "Can't reach the board. Use Next on the board." : !frame ? "This stop isn't on the board. Open live-board.excalidraw first." : "";
    if (!frame) return;
    try {
      const v = app.viewport && app.viewport.setViewport ? app.viewport : app.api && app.api.setViewport ? app.api : null;
      if (v) v.setViewport({ target: frame, fit: "contain", animation: true });
      else app.scrollToContent(frame, { fitToViewport: true, viewportZoomFactor: 0.95, animate: true, duration: 300 });
    } catch { problem = "Excalidraw changed. Use Next on the board."; }
  };
  let problem = "", seen = "", taken = "";
  // The buttons on the board move the view too. When the view rests on another stop, the timer follows.
  const follow = () => {
    app = app || findApp(); if (!app) return;
    const { scrollX, scrollY, width, height, zoom: { value: z } } = app.state, pos = [scrollX, scrollY, z].join();
    if (pos !== seen) return void (seen = pos); if (pos === taken) return; taken = pos;
    const x = width / 2 / z - scrollX, y = height / 2 / z - scrollY;
    const f = app.scene.getNonDeletedElements().find((e) => e.type === "frame" && x > e.x && x < e.x + e.width && y > e.y && y < e.y + e.height);
    if (!f || (f.width * z < width / 2 && f.height * z < height / 2)) return;
    const i = STOPS.findIndex((s) => s.id === f.id || s.more.some(([id]) => id === f.id)); if (i < 0) return;
    const m = STOPS[i].more.findIndex(([id]) => id === f.id);
    if (i !== st.i) go(i, true); if (m !== st.m) { st.m = m; save(); draw(); }
  };

  // ---- actions
  const close = () => { const l = open(); if (l) l[2] = Date.now(); return !!l; };
  const start = () => { st.t0 = st.t0 || Date.now(); st.log.push([st.i, Date.now(), null]); };
  const go = (i, stay) => { if (i < 0 || i >= STOPS.length || i === st.i) return; const ran = close(); st.i = i; st.m = -1; if (ran) start(); save(); if (!stay) jump(); draw(); };
  const side = (m) => { if (m < -1 || m >= STOPS[st.i].more.length) return; st.m = m; save(); jump(); draw(); };
  const toggle = () => {
    if (!close()) start();
    save(); draw(); if (open() && navigator.wakeLock) navigator.wakeLock.request("screen").catch(() => {});
  };
  const typing = (e) => /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable;
  const keys = (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || typing(e)) return;
    const board = onBoard && e.view === window, busy = board && app && Object.keys(app.state.selectedElementIds).length;
    let act;
    if (e.key === "PageDown" || (e.key === "ArrowRight" && !busy)) act = () => go(st.i + 1);
    else if (e.key === "PageUp" || (e.key === "ArrowLeft" && !busy)) act = () => go(st.i - 1);
    else if (onBoard && !busy && e.key === "ArrowDown" && !(e.target.closest && e.target.closest(".scroll"))) act = () => side(st.m + 1);
    else if (onBoard && !busy && e.key === "ArrowUp" && !(e.target.closest && e.target.closest(".scroll"))) act = () => side(st.m - 1);
    else if (e.key === " " && !board && e.target.tagName !== "BUTTON") act = toggle;
    if (act) { e.preventDefault(); e.stopImmediatePropagation(); act(); }
  };

  // ---- the screen
  const CSS = `
    :host,.wt{all:initial}:host{display:block}
    .wt,.wt *{box-sizing:border-box;font-family:system-ui,sans-serif}
    .wt{container-type:size;display:block;background:#fff;color:#1f3461;height:100%;font-size:16px;line-height:1.35}
    .in{display:grid;height:100%;grid-template:auto minmax(0,1fr) 190px/minmax(0,1fr)}
    .head{padding:14px 16px 12px;border-bottom:1px solid #d5d9e1}
    .top{display:flex;justify-content:space-between;gap:12px;white-space:nowrap;color:#5a6478;font-size:15px}.top b{color:#1f3461}
    .btns{display:grid;grid-template-columns:1fr 1.4fr 1fr;gap:8px;margin:10px 0}
    .now{display:flex;align-items:baseline;gap:12px}
    .time{font-size:40px;font-weight:700;line-height:1;font-variant-numeric:tabular-nums;letter-spacing:-1px;min-width:112px}
    .title{font-size:20px;font-weight:700;line-height:1.2;margin:0;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
    button{appearance:none;font:600 17px system-ui,sans-serif;min-height:48px;border-radius:10px;border:1px solid #8a93a5;background:#fff;color:#1f3461;cursor:pointer}
    button:hover{background:#eef1f6}button:focus-visible,.scroll:focus-visible{outline:3px solid #a8741a;outline-offset:-3px}button:disabled{color:#5a6478;border-color:#d5d9e1;cursor:default}
    button.main{background:#1f3461;color:#fff;border-color:#1f3461}button.main:hover{background:#2c4884}
    .mid{position:relative;min-height:0}.scroll{height:100%;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin}
    .day{position:relative;margin:16px 12px 16px 0}
    .hr{position:absolute;left:0;right:0;border-top:1px solid #e4e7ec}.hr span{position:absolute;left:0;top:-9px;width:46px;text-align:right;font-size:13px;color:#5a6478;background:#fff}
    .hr.half{border-top-style:dashed;left:52px}.hr.half span{left:-52px}
    .gap{position:absolute;left:54px;width:8px;border-radius:4px;background:#a63f1d;z-index:2}.gap.early{background:#0f6b65}
    .day ol{list-style:none;margin:0;padding:0}
    .ev{position:absolute;left:68px;right:0;margin:0;border:0;border-radius:6px;background:var(--pale);color:#1f3461;min-height:0;padding:0 10px;display:flex;justify-content:space-between;gap:8px;align-items:flex-start;text-align:left;font:600 14px/18px system-ui,sans-serif;overflow:hidden}
    .ev:hover{background:var(--pale);box-shadow:inset 0 0 0 2px var(--ink)}.ev span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ev .m{font-weight:400;flex:none;font-variant-numeric:tabular-nums}
    .ev.done{background:#f1f3f6;color:#5a6478;font-weight:400}
    .ev[aria-current]{background:var(--ink);color:#fff;font-weight:700}
    .line{position:absolute;left:0;right:-12px;height:0;border-top:3px solid #1f3461;z-index:3;pointer-events:none;box-shadow:0 0 0 1px #fff}
    .line span{position:absolute;left:2px;top:-13px;background:#1f3461;color:#fff;font:700 13px/22px system-ui,sans-serif;padding:0 6px;border-radius:11px;min-width:46px;text-align:center}
    .sun{position:absolute;left:52px;right:0;border-top:2px dotted #7a5b0b;z-index:2;pointer-events:none}.sun span{position:absolute;right:6px;top:-11px;background:#fff3cf;color:#7a5b0b;font:600 13px/20px system-ui,sans-serif;padding:0 8px;border-radius:10px}
    .find{position:absolute;right:20px;bottom:12px;min-height:40px;padding:0 14px;font-size:15px;box-shadow:0 2px 8px #1f346133;z-index:4}
    .foot{border-top:1px solid #d5d9e1;padding:12px 16px;overflow-y:auto}
    dl{margin:0;display:grid;gap:8px}dt{font-size:13px;color:#5a6478}dd{margin:0}dd b{display:block}.ask dd{font-size:19px;font-weight:600;line-height:1.25}
    [hidden]{display:none!important}
    .warn{color:#a63f1d;font-weight:600;margin:0 0 8px}
    .again{min-height:36px;padding:0 12px;font-size:14px;margin-top:14px}
    @container (min-width:760px){.in{grid-template:auto minmax(0,1fr)/minmax(300px,2fr) 3fr}.head{border:0;padding:20px}.mid{grid-area:1/2/3/3;border-left:1px solid #d5d9e1}.foot{border:0;padding:12px 20px}.now{display:block}.time{font-size:84px;letter-spacing:-2px;margin-top:20px}.title{font-size:26px;white-space:normal;margin-top:8px}.ask dd{font-size:24px}dl{gap:16px}}
    .chip{all:initial;position:fixed;left:50%;transform:translateX(-50%);bottom:16px;z-index:99999;display:flex;gap:6px;align-items:center;background:#fff;border:1px solid #8a93a5;border-radius:14px;padding:6px;font-family:system-ui,sans-serif}
    .chip button{min-height:40px;min-width:44px;padding:0 12px;font-size:15px}.chip .play{width:80px;padding:0}.chip span{font:700 22px system-ui,sans-serif;color:#1f3461;width:92px;text-align:center;font-variant-numeric:tabular-nums}`;
  const make = (doc, tag, cls, text) => { const e = doc.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const button = (doc, text, fn, cls, label) => { const b = make(doc, "button", cls, text); b.type = "button"; b.onclick = fn; if (label) b.setAttribute("aria-label", label); return b; };
  const sheet = (win, root) => { const s = new win.CSSStyleSheet(); s.replaceSync(CSS); root.adoptedStyleSheets = [s]; };
  const views = new Set();
  const draw = () => views.forEach((v) => v());

  const panel = (win, host) => {
    const doc = win.document, root = make(doc, "main", "wt"), box = make(doc, "div", "in"), P = {};
    const add = (to, tag, cls, text) => { const e = make(doc, tag, cls, text); to.append(e); return e; };
    // The buttons come before everything that changes size, so they never move.
    const head = add(box, "div", "head"), top = add(head, "div", "top"); P.pace = add(top, "b"); P.next = add(top, "span");
    const btns = add(head, "div", "btns"); P.back = button(doc, "Back", () => go(st.i - 1)); P.go = button(doc, "Start", toggle, "main"); P.fwd = button(doc, "Next", () => go(st.i + 1)); btns.append(P.back, P.go, P.fwd);
    const now = add(head, "div", "now"); P.time = add(now, "div", "time"); P.time.setAttribute("role", "timer"); P.title = add(now, "h1", "title");

    const mid = add(box, "div", "mid"), scroll = add(mid, "div", "scroll"); scroll.tabIndex = 0; scroll.setAttribute("role", "region"); scroll.setAttribute("aria-label", "The morning, stop by stop");
    const day = add(scroll, "div", "day"), grid = add(day, "div"), list = add(day, "ol"), gap = add(day, "div", "gap"); grid.setAttribute("aria-hidden", "true");
    const sun = add(day, "div", "sun"); add(sun, "span", "", "Dhuhr " + clock(PRAYER)); const line = add(day, "div", "line"); P.clock = add(line, "span");
    let free = false; const find = button(doc, "Go to now", () => { free = false; draw(); }, "find"); mid.append(find);
    const roam = () => { free = true; find.hidden = false; };
    scroll.addEventListener("wheel", roam, { passive: true }); scroll.addEventListener("touchmove", roam, { passive: true });
    scroll.addEventListener("pointerdown", (e) => { if (e.target === scroll) roam(); });
    scroll.addEventListener("keydown", (e) => { if (/^(Arrow(Up|Down)|Home|End)$/.test(e.key)) roam(); });

    const foot = add(box, "div", "foot"); P.warn = add(foot, "p", "warn"); P.warn.setAttribute("role", "status"); const dl = add(foot, "dl");
    const row = (h, cls) => { const d = add(dl, "div", cls); add(d, "dt", "", h); return [d, add(d, "dd")]; };
    P.ask = row("Ask the room", "ask"); P.show = row("You show"); P.they = row("They do"); P.last = row("End with"); P.more = row("Side trips. Press ↓ to open one, ↑ to go back");
    // Starting over can't be undone, so it asks once.
    const again = button(doc, "Start over", () => { if (again.textContent === "Start over") { again.textContent = "Clear all times?"; win.setTimeout(() => (again.textContent = "Start over"), 4000); } else { st = fresh(); free = false; save(); jump(); draw(); again.textContent = "Start over"; } }, "again");
    foot.append(again); root.append(box); host.append(root);

    // The blocks stay at their planned times. Only the line, the gap and the notes in the blocks change.
    let lo = 0, hi;
    const place = (e, a, b) => { e.style.top = (a - lo) * PX + "px"; if (b != null) e.style.height = Math.max(2, (b - a) * PX - 2) + "px"; };
    const evs = STOPS.map((s, i) => {
      const e = button(doc, "", () => { free = false; go(i); draw(); }, "ev"); e.append(make(doc, "span", "", s.title), make(doc, "span", "m"));
      e.style.setProperty("--pale", s.col[0]); e.style.setProperty("--ink", s.col[1]); add(list, "li").append(e); return e;
    });
    const drawDay = (from, to) => {
      if (lo === from && hi === to) return; lo = from; hi = to; grid.replaceChildren(); day.style.height = (to - from) * PX + "px";
      for (let m = from; m <= to; m += 30) { const h = add(grid, "div", (m + START) % 60 ? "hr half" : "hr"); add(h, "span", "", clock(m)); h.dataset.m = m; place(h, m); }
      STOPS.forEach((s, i) => place(evs[i], PLAN[i], PLAN[i] + s.min)); place(sun, PRAYER);
    };
    let shown;
    const view = () => {
      const s = STOPS[st.i], l = left(st.i), t = minute(), end = eta(STOPS.length), late = Math.round(end - TOTAL), looking = late < -15;
      root.style.setProperty("--ink", s.col[1]);
      P.time.textContent = (l < 0 ? "+" : "") + mmss(l); P.go.textContent = open() ? "Pause" : st.t0 ? "Go on" : "Start";
      P.warn.textContent = problem; P.warn.hidden = !problem;
      P.pace.textContent = !st.t0 ? "Not started" : looking ? "Looking ahead" : late === 0 ? "On time" : late > 0 ? `${late} min behind` : `${-late} min ahead`;
      const n = st.i < BREAK ? BREAK : STOPS.length, plan = n === BREAK ? PLAN[BREAK] : TOTAL, real = looking || !st.t0 ? plan : eta(n);
      P.next.textContent = (n === BREAK ? "Break " : "End ") + clock(real) + (clock(real) === clock(plan) ? "" : `, plan ${clock(plan)}`);

      drawDay(Math.min(0, Math.floor(t / 30) * 30), Math.ceil((Math.max(t, TOTAL) + 6) / 30) * 30);
      evs.forEach((e, i) => {
        const cur = i === st.i, m = Math.round(spent(i) / 6e4), done = !cur && spent(i) >= 2e4;
        e.className = done ? "ev done" : "ev"; if (cur) e.setAttribute("aria-current", "step"); else e.removeAttribute("aria-current");
        e.lastChild.textContent = done ? `✓ ${m} min, plan ${STOPS[i].min}` : cur && st.t0 && l < 0 ? `${Math.floor(-l / 6e4)} min over` : `${clock(PLAN[i])}, ${STOPS[i].min} min`;
      });
      place(line, t); P.clock.textContent = clock(Math.floor(t));
      // The bar joins the line to the place in the plan where you really are.
      gap.hidden = !st.t0 || looking || !late; if (!gap.hidden) { place(gap, Math.min(t, t - late), Math.max(t, t - late)); gap.className = late > 0 ? "gap" : "gap early"; }
      grid.querySelectorAll(".hr").forEach((h) => (h.firstChild.hidden = Math.abs(h.dataset.m - t) * PX < 20));
      find.hidden = !free;
      if (!free) {
        // Scroll only when the stop (and the line, if both fit) would leave the screen.
        const H = scroll.clientHeight, y = (m) => (m - lo) * PX + 16; let a = y(PLAN[st.i]), b = y(PLAN[st.i] + s.min);
        if (Math.max(b, y(t)) - Math.min(a, y(t)) < H - 40) { a = Math.min(a, y(t)); b = Math.max(b, y(t)); }
        if (a - 16 < scroll.scrollTop || (b + 16 > scroll.scrollTop + H && a - 24 > scroll.scrollTop + 1)) scroll.scrollTop = Math.max(0, a - 24);
      }
      if (shown === st.i + "," + st.m) return; shown = st.i + "," + st.m;
      P.title.textContent = s.title; P.back.disabled = !st.i; P.fwd.disabled = st.i === STOPS.length - 1; foot.scrollTop = 0;
      for (const k of ["ask", "show", "they", "last"]) { P[k][1].textContent = s[k] || ""; P[k][0].hidden = !s[k]; }
      P.more[1].replaceChildren(...s.more.map(([, name], i) => make(doc, i === st.m ? "b" : "div", "", name))); P.more[0].hidden = !s.more.length;
    };
    views.add(view); view(); return () => views.delete(view);
  };

  // ---- notes in their own window: only you see them if it sits on your own screen
  let pip;
  const notes = async () => {
    if (pip && !pip.closed) return pip.focus();
    const size = { width: 440, height: 780 };
    pip = window.documentPictureInPicture ? await documentPictureInPicture.requestWindow(size) : window.open("", "workshop", `width=${size.width},height=${size.height}`);
    if (!pip) return;
    pip.document.title = "Workshop timer"; pip.document.body.style.margin = "0"; pip.document.documentElement.style.height = pip.document.body.style.height = "100%";
    sheet(pip, pip.document); const stop = panel(pip, pip.document.body);
    pip.addEventListener("keydown", keys, true); pip.addEventListener("pagehide", () => { stop(); pip = null; });
  };

  window.addEventListener("keydown", keys, true);
  if (onBoard) {
    const host = document.createElement("div"); document.body.append(host); const sh = host.attachShadow({ mode: "open" }); sheet(window, sh);
    const chip = make(document, "div", "chip"), t = make(document, "span"); const play = button(document, "Start", toggle, "play");
    chip.append(button(document, "‹", () => go(st.i - 1), "", "Back"), t, play, button(document, "›", () => go(st.i + 1), "", "Next"), button(document, "Notes", notes, "main")); sh.append(chip);
    views.add(() => { const l = left(st.i); t.textContent = (l < 0 ? "+" : "") + mmss(l); play.textContent = open() ? "Pause" : "Start";
      // With the tools hidden the top strip is empty. Otherwise the toolbar is there, so the bar sits at the bottom.
      const zen = app && app.state.zenModeEnabled; chip.style.top = zen ? "12px" : "auto"; chip.style.bottom = zen ? "auto" : "16px"; });
    app = findApp(); if (st.t0) jump();
  } else {
    const host = document.getElementById("timer"); const sh = host.attachShadow({ mode: "open" }); sheet(window, sh); panel(window, sh);
    const f = document.getElementById("float"); if (f) { f.hidden = !window.documentPictureInPicture; f.onclick = notes; }
  }
  document.addEventListener("visibilitychange", draw); setInterval(() => { if (onBoard) follow(); draw(); }, 250); draw();
  window.__workshop = { notes, go, side, toggle, get state() { return st; } };
})();
