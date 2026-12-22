// The workshop timer. Runs on its own (timer.html) or on top of excalidraw.com (the bookmark in timer.html).
// board.py puts the plan in STOPS: [{id,at,min,kind,title,show,they,ask}].
(() => {
  if (window.__workshop) return window.__workshop.notes();
  const STOPS = __STOPS__;
  const START = 10 * 60, DAY = "2027-01-30", PRAYER = 12 * 60 + 43 - START, KEY = "workshop-timer", PX = 8;
  const PLAN = STOPS.map((s, i) => STOPS.slice(0, i).reduce((a, b) => a + b.min, 0));
  const TOTAL = STOPS.reduce((a, b) => a + b.min, 0), BREAK = STOPS.findIndex((s) => s.kind === "break");
  const onBoard = location.hostname === "excalidraw.com";
  // log: what really happened, as [stop, from, to]. An open entry (to is null) means the timer runs.
  const fresh = () => ({ i: 0, log: [], t0: null });
  let st = fresh();
  try { const old = JSON.parse(localStorage.getItem(KEY)); if (old && old.log && STOPS[old.i] && Date.now() - (old.t0 || 0) < 8 * 36e5) st = old; } catch {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch {} };
  const open = () => { const l = st.log[st.log.length - 1]; return l && l[2] == null ? l : null; };
  const spent = (i) => st.log.reduce((a, [n, from, to]) => a + (n === i ? (to ?? Date.now()) - from : 0), 0);
  const left = (i) => STOPS[i].min * 6e4 - spent(i);
  const mmss = (ms) => { const s = Math.ceil(Math.abs(ms) / 1000); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
  // Every time below is in minutes after 10:00. On the day that is the real clock. A practice run counts from its own start.
  const zero = () => { const d = new Date(st.t0 || Date.now()), day = new Date(DAY + "T10:00"); return d.toDateString() === day.toDateString() && d.getHours() >= 9 ? +day : +d; };
  const at = (ms) => (ms - zero()) / 6e4;
  const clock = (m) => { const t = Math.round(m) + START; return `${((Math.floor(t / 60) + 11) % 12) + 1}:${String(t % 60).padStart(2, "0")}`; };
  const rem = (i) => Math.max(0, left(i)) / 6e4;
  // When stop n begins if every stop from here takes its planned time.
  const eta = (n) => { let t = at(Date.now()) + rem(st.i); for (let i = st.i + 1; i < n; i++) t += rem(i); return t; };

  // ---- the board
  let app;
  const findApp = () => {
    const el = document.querySelector(".excalidraw"), k = el && Object.keys(el).find((k) => k.startsWith("__reactFiber$"));
    for (let f = k && el[k]; f; f = f.return) { const n = f.stateNode; if (n && n.scene && n.state && "selectedElementIds" in n.state) return n; }
  };
  const jump = () => {
    if (!onBoard) return;
    app = findApp();
    const frame = app && app.scene.getNonDeletedElements().find((e) => e.id === STOPS[st.i].id);
    problem = !app ? "Can't reach the board. Use Next on the board." : !frame ? "This stop isn't on the board. Open live-board.excalidraw first." : "";
    if (!frame) return;
    try {
      const v = app.viewport && app.viewport.setViewport ? app.viewport : app.api && app.api.setViewport ? app.api : null;
      if (v) v.setViewport({ target: frame, fit: "contain", animation: true });
      else app.scrollToContent(frame, { fitToViewport: true, viewportZoomFactor: 0.95, animate: true, duration: 300 });
    } catch { problem = "Excalidraw changed. Use Next on the board."; }
  };
  let problem = "";

  // ---- actions
  const close = () => { const l = open(); if (l) l[2] = Date.now(); return !!l; };
  const start = () => { st.t0 = st.t0 || Date.now(); st.log.push([st.i, Date.now(), null]); };
  const go = (i) => { if (i < 0 || i >= STOPS.length || i === st.i) return; const ran = close(); st.i = i; if (ran) start(); save(); jump(); draw(); };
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
    .plan{position:absolute;left:54px;width:8px;border-radius:3px}
    .day ol{list-style:none;margin:0;padding:0}
    .ev{position:absolute;left:68px;right:0;margin:0;border:0;border-left:4px solid var(--ink);border-radius:5px;background:var(--pale);color:#1f3461;min-height:0;padding:0 8px;display:flex;justify-content:space-between;gap:8px;align-items:flex-start;text-align:left;font:600 14px/21px system-ui,sans-serif;overflow:hidden}
    .ev:hover{background:var(--pale);box-shadow:inset 0 0 0 2px var(--ink)}.ev span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ev .m{font-weight:400;flex:none;font-variant-numeric:tabular-nums}
    .ev.done{background:#f1f3f6;border-left-color:#a9b1bf;color:#5a6478;font-weight:400}
    .ev.skip{background:#fff;box-shadow:inset 0 0 0 1px #a9b1bf;border-left-color:#a9b1bf;color:#5a6478}
    .ev[aria-current]{background:var(--ink);color:#fff;font-weight:700}
    .ev i{position:absolute;left:0;right:0;bottom:0;background:repeating-linear-gradient(135deg,#0000 0 7px,#ffffff40 7px 10px);border-top:2px dashed #fff}
    .line{position:absolute;left:0;right:-12px;height:0;border-top:3px solid #1f3461;z-index:3;pointer-events:none;box-shadow:0 0 0 1px #fff}
    .line span{position:absolute;left:2px;top:-13px;background:#1f3461;color:#fff;font:700 13px/22px system-ui,sans-serif;padding:0 6px;border-radius:11px;min-width:46px;text-align:center}
    .sun{position:absolute;left:52px;right:0;border-top:2px dotted #7a5b0b;z-index:2;pointer-events:none}.sun span{position:absolute;right:6px;top:-11px;background:#fff3cf;color:#7a5b0b;font:600 13px/20px system-ui,sans-serif;padding:0 8px;border-radius:10px}
    .find{position:absolute;right:20px;bottom:12px;min-height:40px;padding:0 14px;font-size:15px;box-shadow:0 2px 8px #1f346133;z-index:4}
    .foot{border-top:1px solid #d5d9e1;padding:12px 16px;overflow-y:auto}
    dl{margin:0;display:grid;gap:8px}dt{font-size:13px;color:#5a6478}dd{margin:0}.ask dd{font-size:19px;font-weight:600;line-height:1.25}
    [hidden]{display:none!important}
    .warn{color:#a63f1d;font-weight:600;margin:0 0 8px}
    .again{min-height:36px;padding:0 12px;font-size:14px;margin-top:14px}
    @container (min-width:760px){.in{grid-template:auto minmax(0,1fr)/minmax(300px,2fr) 3fr}.head{border:0;padding:20px}.mid{grid-area:1/2/3/3;border-left:1px solid #d5d9e1}.foot{border:0;padding:12px 20px}.now{display:block}.time{font-size:84px;letter-spacing:-2px;margin-top:20px}.title{font-size:26px;white-space:normal;margin-top:8px}.ask dd{font-size:24px}dl{gap:16px}}
    .chip{all:initial;position:fixed;left:50%;transform:translateX(-50%);bottom:16px;z-index:99999;display:flex;gap:6px;align-items:center;background:#fff;border:1px solid #8a93a5;border-radius:14px;padding:6px;font-family:system-ui,sans-serif}
    .chip button{min-height:40px;min-width:44px;padding:0 12px;font-size:15px}.chip .play{width:80px;padding:0}.chip span{font:700 22px system-ui,sans-serif;color:#1f3461;width:92px;text-align:center;font-variant-numeric:tabular-nums}`;
  const INK = { explain: ["#2b66a8", "#e3edf8"], do: ["#0f6b65", "#dcefec"], show: ["#6f47a6", "#ece4f7"], break: ["#5a5a55", "#eeeeec"] };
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
    const day = add(scroll, "div", "day"), grid = add(day, "div"), done = add(day, "ol"), next = add(day, "ol"); grid.setAttribute("aria-hidden", "true");
    const sun = add(day, "div", "sun"); add(sun, "span", "", "Dhuhr " + clock(PRAYER)); const line = add(day, "div", "line"); P.clock = add(line, "span");
    let free = false; const find = button(doc, "Go to now", () => { free = false; draw(); }, "find"); mid.append(find);
    const roam = () => { free = true; find.hidden = false; };
    scroll.addEventListener("wheel", roam, { passive: true }); scroll.addEventListener("touchmove", roam, { passive: true });
    scroll.addEventListener("pointerdown", (e) => { if (e.target === scroll) roam(); });
    scroll.addEventListener("keydown", (e) => { if (/^(Arrow(Up|Down)|Home|End)$/.test(e.key)) roam(); });

    const foot = add(box, "div", "foot"); P.warn = add(foot, "p", "warn"); P.warn.setAttribute("role", "status"); const dl = add(foot, "dl");
    const row = (h, cls) => { const d = add(dl, "div", cls); add(d, "dt", "", h); return [d, add(d, "dd")]; };
    P.ask = row("Ask the room", "ask"); P.show = row("You show"); P.they = row("They do");
    // Starting over can't be undone, so it asks once.
    const again = button(doc, "Start over", () => { if (again.textContent === "Start over") { again.textContent = "Clear all times?"; win.setTimeout(() => (again.textContent = "Start over"), 4000); } else { st = fresh(); free = false; save(); jump(); draw(); again.textContent = "Start over"; } }, "again");
    foot.append(again); root.append(box); host.append(root);

    // One block per key. Blocks are moved, not rebuilt, so a click or the focus is never lost.
    const evs = new Map(); let used, lo = 0;
    const place = (e, a, b) => { e.style.top = (a - lo) * PX + "px"; if (b != null) e.style.height = Math.max(2, (b - a) * PX - 2) + "px"; };
    const ev = (key, list, i, a, b, cls, note) => {
      let e = evs.get(key);
      if (!e) { const li = add(list, "li"); e = button(doc, "", () => { free = false; go(i); draw(); }); e.append(make(doc, "span", "", STOPS[i].title), make(doc, "span", "m")); e.style.setProperty("--ink", INK[STOPS[i].kind][0]); e.style.setProperty("--pale", INK[STOPS[i].kind][1]); li.append(e); evs.set(key, e); }
      used.add(key); place(e, a, b); e.className = "ev " + cls; e.children[1].textContent = note; e.title = `${STOPS[i].title}, ${note}`;
      const tiny = (b - a) * PX < 18; e.firstChild.hidden = e.children[1].hidden = tiny; if (tiny) e.setAttribute("aria-label", e.title); else e.removeAttribute("aria-label"); return e;
    };
    let gridKey;
    const drawGrid = (from, to) => {
      if (gridKey === from + "," + to) return; gridKey = from + "," + to; grid.replaceChildren(); day.style.height = (to - from) * PX + "px";
      for (let m = from; m <= to; m += 30) { const h = add(grid, "div", (m + START) % 60 ? "hr half" : "hr"); add(h, "span", "", clock(m)); h.dataset.m = m; place(h, m); }
      STOPS.forEach((s, i) => { const b = add(grid, "div", "plan"); b.style.background = INK[s.kind][0]; place(b, PLAN[i], PLAN[i] + s.min); });
    };
    let shown = -1;
    const view = () => {
      const s = STOPS[st.i], l = left(st.i), t = st.t0 ? at(Date.now()) : 0, end = eta(STOPS.length), late = Math.round(end - TOTAL);
      const skipped = STOPS.map((_, i) => i).filter((i) => i < st.i && spent(i) < 2e4);
      root.style.setProperty("--ink", INK[s.kind][0]);
      P.time.textContent = (l < 0 ? "+" : "") + mmss(l); P.go.textContent = open() ? "Pause" : st.t0 ? "Go on" : "Start";
      P.warn.textContent = problem; P.warn.hidden = !problem;
      P.pace.textContent = !st.t0 ? "Not started" : late === 0 ? "On time" : late > 0 ? `${late} min behind` : `${-late} min ahead`;
      P.next.textContent = st.i < BREAK ? `Break ${clock(eta(BREAK))}, plan ${clock(PLAN[BREAK])}` : `End ${clock(end)}, plan ${clock(TOTAL)}`;

      lo = Math.min(0, Math.floor(Math.min(t, st.log.length ? at(st.log[0][1]) : 0) / 30) * 30);
      drawGrid(lo, Math.ceil((Math.max(end, TOTAL) + skipped.length * 3 + 6) / 30) * 30);
      used = new Set(); const cur = open();
      st.log.forEach((e, k) => { if (e !== cur && e[2] - e[1] >= 2e4) { const m = Math.round((e[2] - e[1]) / 6e4); ev("p" + k, done, e[0], at(e[1]), at(e[2]), "done", `${m} min, plan ${STOPS[e[0]].min}`); } });
      const from = cur ? at(cur[1]) : t, stop = t + rem(st.i), e = ev("f" + st.i, next, st.i, from, Math.max(stop, from + 2.75), "", l < 0 ? `${Math.floor(-l / 6e4)} min over` : `until ${clock(stop)}`);
      // The striped part is the time after the plan for this stop.
      let over = e.querySelector("i"); if (!over) { over = make(doc, "i"); e.append(over); } over.style.height = Math.min(t - from, Math.max(0, -l / 6e4)) * PX + "px"; over.hidden = l >= 0;
      let m = Math.max(stop, from + 2.75);
      for (let i = st.i + 1; i < STOPS.length; i++) if (rem(i) > 0.5) { ev("f" + i, next, i, m, m + rem(i), "", `${clock(eta(i))}, ${Math.round(rem(i))} min`); m += rem(i); }
      for (const i of skipped) { m += 3; ev("f" + i, next, i, m, m + 3, "skip", "Skipped"); }
      evs.forEach((e, k) => { if (!used.has(k)) { e.parentNode.remove(); evs.delete(k); } else if (k === "f" + st.i) e.setAttribute("aria-current", "step"); else { e.removeAttribute("aria-current"); const o = e.querySelector("i"); if (o) o.remove(); } });
      place(line, t); P.clock.textContent = clock(Math.floor(t)); place(sun, PRAYER);
      grid.querySelectorAll(".hr").forEach((h) => (h.firstChild.hidden = Math.abs(h.dataset.m - t) * PX < 20));
      find.hidden = !free; if (!free) scroll.scrollTop = (t - lo) * PX - scroll.clientHeight * 0.3;
      if (shown === st.i) return; shown = st.i;
      P.title.textContent = s.title; P.back.disabled = !st.i; P.fwd.disabled = st.i === STOPS.length - 1; foot.scrollTop = 0;
      for (const k of ["ask", "show", "they"]) { P[k][1].textContent = s[k] || ""; P[k][0].hidden = !s[k]; }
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
  document.addEventListener("visibilitychange", draw); setInterval(draw, 250); draw();
  window.__workshop = { notes, go, toggle, get state() { return st; } };
})();
