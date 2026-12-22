// Presses every button on live-board.excalidraw, on excalidraw.com in view mode, and says which ones don't land. About a minute.
import { chromium } from "playwright-core"; import fs from "fs";
const txt = fs.readFileSync(import.meta.dirname + "/live-board.excalidraw", "utf8"), b = await chromium.launch({ channel: "msedge" }), N = 4;
const res = await Promise.all([...Array(N).keys()].map(async (w) => {
  const p = await (await b.newContext({ viewport: { width: 1600, height: 900 } })).newPage(); await p.goto("https://excalidraw.com/"); await p.waitForSelector(".excalidraw canvas"); await p.waitForTimeout(2000);
  const dt = await p.evaluateHandle((t) => { const d = new DataTransfer(); d.items.add(new File([t], "b.excalidraw", { type: "application/json" })); return d; }, txt);
  await p.dispatchEvent(".excalidraw", "drop", { dataTransfer: dt, clientX: 800, clientY: 450 }); await p.waitForTimeout(3000);
  const L = (await p.evaluate(() => {
    const el = document.querySelector(".excalidraw"), k = Object.keys(el).find((k) => k.startsWith("__reactFiber$")); let A;
    for (let f = el[k]; f; f = f.return) { const a = f.stateNode; if (a && a.scene && a.state && "selectedElementIds" in a.state) { A = a; break; } }
    const all = () => A.scene.getNonDeletedElements();
    window.at = () => { const s = A.state, z = s.zoom.value, x = s.width / 2 / z - s.scrollX, y = s.height / 2 / z - s.scrollY; return all().find((e) => e.type === "frame" && x > e.x && x < e.x + e.width && y > e.y && y < e.y + e.height)?.id; };
    window.show = (id) => { const e = all().find((e) => e.id === id), z = Math.min(1600 / e.width, 900 / e.height) * 0.95; A.setState({ zoom: { value: z }, scrollX: -e.x + (1600 / z - e.width) / 2, scrollY: -e.y + (900 / z - e.height) / 2 }); };
    window.xy = (id) => { const e = all().find((e) => e.id === id), s = A.state, z = s.zoom.value; return [(e.x + e.width * 0.2 + s.scrollX) * z, (e.y + e.height / 2 + s.scrollY) * z]; };
    return all().filter((e) => e.frameId && e.link?.includes("element=")).map((e) => [e.id, e.frameId, e.link.split("element=")[1]]);
  })).filter((_, i) => i % N === w);
  await p.keyboard.press("Alt+r"); const bad = [];
  for (const [id, from, to] of L) {
    // The last jump may still be moving, so set the view until it stays.
    for (let k = 0; k < 8; k++) { await p.evaluate((i) => show(i), from); await p.waitForTimeout(200); if (k && (await p.evaluate(() => at())) === from) break; }
    const [x, y] = await p.evaluate((i) => xy(i), id); await p.mouse.move(x - 3, y); await p.mouse.move(x, y); await p.waitForTimeout(100); await p.mouse.down(); await p.mouse.up();
    if (!(await p.waitForFunction((t) => at() === t, to, { timeout: 1800 }).then(() => 1, () => 0))) bad.push(`${from} -> ${to}`);
  }
  return [L.length, bad];
}));
await b.close(); const bad = res.flatMap((r) => r[1]), n = res.reduce((a, r) => a + r[0], 0); console.log(`${n - bad.length} of ${n} buttons work`, ...bad); process.exit(!n || bad.length ? 1 : 0);
