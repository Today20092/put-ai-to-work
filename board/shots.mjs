// draws each frame of live-board.excalidraw as people see it on excalidraw.com
import { chromium } from "playwright-core"; import fs from "fs";
const D=import.meta.dirname+"/", only=process.argv.slice(2); const txt=fs.readFileSync(D+"live-board.excalidraw","utf8");
const ids=JSON.parse(txt).elements.filter(e=>e.type==="frame").map(e=>e.id).filter(i=>!only.length||only.includes(i));
const b=await chromium.launch({channel:"msedge"}); const N=3;
await Promise.all([...Array(N).keys()].map(async w=>{const p=await (await b.newContext({viewport:{width:1280,height:720}})).newPage();
await p.goto("https://excalidraw.com/"); await p.waitForSelector(".excalidraw canvas"); await p.waitForTimeout(2000);
const dt=await p.evaluateHandle(t=>{const d=new DataTransfer();d.items.add(new File([t],"b.excalidraw",{type:"application/json"}));return d},txt);
await p.dispatchEvent(".excalidraw","drop",{dataTransfer:dt,clientX:600,clientY:350}); await p.waitForTimeout(3000); await p.keyboard.press("Alt+z"); await p.keyboard.press("Alt+r"); await p.addStyleTag({content:".layer-ui__wrapper,.Toast,.excalidraw .App-menu{display:none!important}"});
for(const id of ids.filter((_,i)=>i%N===w)){await p.evaluate(id=>{const el=document.querySelector(".excalidraw"),k=Object.keys(el).find(k=>k.startsWith("__reactFiber$"));for(let f=el[k];f;f=f.return){const n=f.stateNode;if(n&&n.scene&&n.state&&"selectedElementIds" in n.state){const e=n.scene.getNonDeletedElements().find(e=>e.id===id),z=Math.min(1280/e.width,720/e.height);n.setState({zoom:{value:z},scrollX:-e.x+(1280/z-e.width)/2,scrollY:-e.y+(720/z-e.height)/2});break}}},id);await p.waitForTimeout(450);await p.screenshot({path:D+"shots/"+id+".png"})}}));
await b.close(); console.log(ids.length,"pictures");
