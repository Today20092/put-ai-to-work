// The workshop timer. Runs on its own (timer.html) or on top of excalidraw.com (the bookmark in timer.html).
// board.py puts the plan in STOPS: [{id,at,min,kind,title,show,they,ask}].
(() => {
  if (window.__workshop) return window.__workshop.notes();
  const STOPS = __STOPS__;
  const START = 10 * 60, PRAYER = "12:43", KEY = "workshop-timer";
  const PLAN = STOPS.map((s, i) => STOPS.slice(0, i).reduce((a, b) => a + b.min, 0));
  const TOTAL = STOPS.reduce((a, b) => a + b.min, 0), BREAK = STOPS.findIndex((s) => s.kind === "break");
  const onBoard = location.hostname === "excalidraw.com";
  const fresh = () => ({ i: 0, spent: STOPS.map(() => 0), run: null, t0: null });
  let st = fresh();
  try { const old = JSON.parse(localStorage.getItem(KEY)); if (old && old.spent.length === STOPS.length) st = old; } catch {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch {} };
  const bank = () => { if (st.run) { st.spent[st.i] += Date.now() - st.run; st.run = Date.now(); } };
  const spent = (i) => st.spent[i] + (st.run && i === st.i ? Date.now() - st.run : 0);
  const left = (i) => STOPS[i].min * 6e4 - spent(i);
  const mmss = (ms) => { const s = Math.ceil(Math.abs(ms) / 1000); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
  const clock = (ms) => new Date(ms).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
  // The day starts at 10:00. A practice run at another hour is measured from its own start.
  const anchor = () => { const d = new Date(st.t0); d.setHours(0, START, 0, 0); return Math.abs(d - st.t0) < 36e5 ? +d : st.t0; };
  // When stop n will begin if every stop from here takes its planned time.
  const eta = (n) => { let t = Date.now() + Math.max(0, left(st.i)); for (let i = st.i + 1; i < n; i++) t += STOPS[i].min * 6e4; return t; };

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
  const go = (i) => { if (i < 0 || i >= STOPS.length) return; bank(); st.i = i; save(); jump(); draw(); };
  const toggle = () => {
    if (st.run) { bank(); st.run = null; } else { st.run = Date.now(); st.t0 = st.t0 || Date.now(); }
    save(); draw(); if (st.run && navigator.wakeLock) navigator.wakeLock.request("screen").catch(() => {});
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
    :host,.wt{all:initial}
    .wt,.wt *{box-sizing:border-box;font-family:system-ui,sans-serif}
    .wt{display:block;background:#fff;color:#1f3461;padding:20px;height:100%;overflow:auto;font-size:17px;line-height:1.4}
    .top{display:flex;justify-content:space-between;gap:12px;color:#5a6478;font-size:15px}
    .top b{color:#1f3461}.late b{color:#a63f1d}
    .time{font-size:88px;font-weight:700;line-height:1.05;font-variant-numeric:tabular-nums;letter-spacing:-2px;margin-top:10px}
    .over .time{color:#a63f1d}
    .title{font-size:28px;font-weight:700;line-height:1.2;margin:2px 0 14px;color:var(--ink)}
    .track{height:8px;border-radius:4px;background:#e4e7ec;overflow:hidden}.track i{display:block;height:100%;background:var(--ink)}
    .over .track i{background:#a63f1d}
    .btns{display:grid;grid-template-columns:1fr 1.5fr 1fr;gap:8px;margin:16px 0}
    button{appearance:none;font:600 17px system-ui,sans-serif;min-height:48px;border-radius:10px;border:1px solid #8a93a5;background:#fff;color:#1f3461;cursor:pointer}
    button:hover{background:#eef1f6}button:focus-visible{outline:3px solid #c8963e;outline-offset:2px}button:disabled{opacity:.4;cursor:default}
    button.main{background:#1f3461;color:#fff;border-color:#1f3461}button.main:hover{background:#2c4884}
    dl{margin:0;display:grid;gap:10px}dt{font-size:14px;color:#5a6478}dd{margin:0}.ask dd{font-size:20px;font-weight:600}
    [hidden]{display:none!important}
    .warn{color:#a63f1d;font-weight:600;margin:0 0 12px}
    ol{list-style:none;margin:22px 0 14px;padding:0;border-top:1px solid #d5d9e1}
    li button{all:unset;box-sizing:border-box;width:100%;display:grid;grid-template-columns:54px 1fr auto;gap:8px;padding:9px 6px;border-bottom:1px solid #e4e7ec;font:15px system-ui,sans-serif;color:#1f3461;cursor:pointer}
    li button:hover{background:#eef1f6}li button:focus-visible{outline:3px solid #c8963e}
    li button[aria-current]{font-weight:700;background:var(--pale);color:var(--ink)}li .t,li .m{color:#5a6478;font-weight:400}
    .chip{all:initial;position:fixed;left:50%;transform:translateX(-50%);bottom:16px;z-index:99999;display:flex;gap:6px;align-items:center;background:#fff;border:1px solid #8a93a5;border-radius:14px;padding:6px;font-family:system-ui,sans-serif}
    .chip button{min-height:40px;min-width:44px;padding:0 12px;font-size:15px}.chip span{font:700 22px system-ui,sans-serif;color:#1f3461;min-width:84px;text-align:center;font-variant-numeric:tabular-nums}.chip.over span{color:#a63f1d}`;
  const INK = { explain: ["#2b66a8", "#e3edf8"], do: ["#0f6b65", "#dcefec"], show: ["#6f47a6", "#ece4f7"], break: ["#5a5a55", "#eeeeec"] };
  const WHO = { explain: "I explain", do: "They do", show: "I show", break: "Break" };
  const make = (doc, tag, cls, text) => { const e = doc.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const button = (doc, text, fn, cls, label) => { const b = make(doc, "button", cls, text); b.type = "button"; b.onclick = fn; if (label) b.setAttribute("aria-label", label); return b; };
  const sheet = (win, root) => { const s = new win.CSSStyleSheet(); s.replaceSync(CSS); root.adoptedStyleSheets = [s]; };
  const views = new Set();
  const draw = () => views.forEach((v) => v());

  const panel = (win, host) => {
    const doc = win.document, root = make(doc, "main", "wt"), P = {};
    const top = make(doc, "div", "top"); P.pace = make(doc, "span"); P.next = make(doc, "span"); top.append(P.pace, P.next);
    P.time = make(doc, "div", "time"); P.time.setAttribute("role", "timer"); P.title = make(doc, "h1", "title");
    const track = make(doc, "div", "track"); P.bar = make(doc, "i"); track.append(P.bar);
    const btns = make(doc, "div", "btns"); P.back = button(doc, "Back", () => go(st.i - 1)); P.go = button(doc, "Start", toggle, "main"); P.fwd = button(doc, "Next", () => go(st.i + 1)); btns.append(P.back, P.go, P.fwd);
    P.warn = make(doc, "p", "warn"); P.warn.setAttribute("role", "status");
    const dl = make(doc, "dl"); const row = (h, cls) => { const d = make(doc, "div", cls), dd = make(doc, "dd"); d.append(make(doc, "dt", "", h), dd); dl.append(d); return [d, dd]; };
    P.ask = row("Ask the room", "ask"); P.show = row("You show"); P.they = row("They do");
    const ol = make(doc, "ol"); P.items = STOPS.map((s, i) => { const b = button(doc, "", () => go(i)); b.append(make(doc, "span", "t", s.at), make(doc, "span", "", s.title), P["m" + i] = make(doc, "span", "m")); b.style.setProperty("--ink", INK[s.kind][0]); b.style.setProperty("--pale", INK[s.kind][1]); const li = make(doc, "li"); li.append(b); ol.append(li); return b; });
    // Starting over can't be undone, so it asks once.
    const again = button(doc, "Start over", () => { if (again.textContent === "Start over") { again.textContent = "Clear all times?"; win.setTimeout(() => (again.textContent = "Start over"), 4000); } else { st = fresh(); save(); jump(); draw(); again.textContent = "Start over"; } });
    again.style.padding = "0 16px";
    root.append(top, P.time, P.title, track, btns, P.warn, dl, ol, again); host.append(root);
    let shown = -1;
    const view = () => {
      const s = STOPS[st.i], l = left(st.i);
      root.classList.toggle("over", l < 0); root.style.setProperty("--ink", INK[s.kind][0]);
      P.time.textContent = (l < 0 ? "+" : "") + mmss(l);
      P.bar.style.width = Math.min(100, (100 * spent(st.i)) / (s.min * 6e4)) + "%";
      P.go.textContent = st.run ? "Pause" : st.t0 ? "Go on" : "Start";
      P.warn.textContent = problem || (l < 0 ? "Over time. Finish the thought and move on." : ""); P.warn.hidden = !P.warn.textContent;
      if (st.t0) {
        const late = Math.round((eta(STOPS.length) - anchor() - TOTAL * 6e4) / 6e4);
        top.classList.toggle("late", late > 2);
        P.pace.replaceChildren(make(doc, "b", "", Math.abs(late) < 1 ? "On time" : late > 0 ? `${late} min behind` : `${-late} min ahead`));
        P.next.textContent = st.i < BREAK ? `Break at ${clock(eta(BREAK))} (plan ${STOPS[BREAK].at})` : st.i === BREAK ? `Dhuhr is at about ${PRAYER}` : `Ends at ${clock(eta(STOPS.length))}`;
      } else { P.pace.textContent = "Not started"; P.next.textContent = `${STOPS.length} stops, ${TOTAL} min`; }
      STOPS.forEach((x, i) => { const u = Math.round(spent(i) / 6e4); P["m" + i].textContent = i !== st.i && st.spent[i] > 3e4 ? `${u} of ${x.min} min` : `${x.min} min`; });
      if (shown === st.i) return; shown = st.i;
      P.title.textContent = `${s.title} (${WHO[s.kind]})`; P.back.disabled = !st.i; P.fwd.disabled = st.i === STOPS.length - 1;
      for (const k of ["ask", "show", "they"]) { P[k][1].textContent = s[k] || ""; P[k][0].hidden = !s[k]; }
      P.items.forEach((b, i) => (i === st.i ? b.setAttribute("aria-current", "step") : b.removeAttribute("aria-current")));
    };
    views.add(view); view(); return () => views.delete(view);
  };

  // ---- notes in their own window: only you see them if it sits on your own screen
  let pip;
  const notes = async () => {
    if (pip && !pip.closed) return pip.focus();
    const size = { width: 420, height: 720 };
    pip = window.documentPictureInPicture ? await documentPictureInPicture.requestWindow(size) : window.open("", "workshop", `width=${size.width},height=${size.height}`);
    if (!pip) return;
    pip.document.title = "Workshop timer"; pip.document.body.style.margin = "0"; pip.document.documentElement.style.height = pip.document.body.style.height = "100%";
    sheet(pip, pip.document); const stop = panel(pip, pip.document.body);
    pip.addEventListener("keydown", keys, true); pip.addEventListener("pagehide", () => { stop(); pip = null; });
  };

  window.addEventListener("keydown", keys, true);
  if (onBoard) {
    const host = document.createElement("div"); document.body.append(host); const sh = host.attachShadow({ mode: "open" }); sheet(window, sh);
    const chip = make(document, "div", "chip"), t = make(document, "span"); const play = button(document, "Start", toggle);
    chip.append(button(document, "‹", () => go(st.i - 1), "", "Back"), t, play, button(document, "›", () => go(st.i + 1), "", "Next"), button(document, "Notes", notes, "main")); sh.append(chip);
    views.add(() => { const l = left(st.i); t.textContent = (l < 0 ? "+" : "") + mmss(l); chip.classList.toggle("over", l < 0); play.textContent = st.run ? "Pause" : "Start";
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
