"""Builds the workshop board. One run updates everything:

    python board/board.py          write the files and update the shared canvas
    python board/board.py --force  same, and overwrite edits someone made by hand on the canvas

Writes live-board.excalidraw (the room sees it), plan.excalidraw (the timed plan), timer.html and ../lessons.md.
Icons are Phosphor (MIT), copied into icons/.
"""
import base64, hashlib, json, os, re, sys, textwrap, time, urllib.request
from pathlib import Path
T0=time.time(); HERE=Path(__file__).parent; os.chdir(HERE)
CANVAS=Path(".canvas-url").read_text().strip() if Path(".canvas-url").exists() else "http://127.0.0.1:3737"
NAVY="#1f3461"; GREY="#5a6478"; LINE="#c9ced8"
# Each part of the morning has its own color: (pale fill, strong ink).
VIOLET=("#ece4f7","#6f47a6"); BLUE=("#e3edf8","#2b66a8"); GREEN=("#dcefec","#0f6b65"); ORANGE=("#fdeadb","#a8480f"); ROSE=("#fbe3ee","#a02a60"); SAND=("#f1ece3","#6b5733")
GOLD=("#fff3cf","#7a5b0b")   # only for words you say to the agent
RED=("#fbe3da","#a63f1d")    # only for a warning
KIND={"explain":("chalkboard-teacher","I explain"),"do":("hand-tap","You do"),"show":("monitor-play","I show"),"break":("coffee","Break")}
HAND,BODY,HEAD=5,6,7         # Excalifont: spoken words. Nunito: reading. Lilita One: titles.
EM={HAND:.51,BODY:.47,HEAD:.425}
MID,SMALL=44,32
HOST="https://excalidraw.com/?element="
SAID={}; COUNT={}
els=[]; files=[]; n=0; F=None; LOCK=True
def newid():
    g=F or "out"; COUNT[g]=COUNT.get(g,0)+1; return f"{g}-{COUNT[g]}"
def add(link=None,**k):
    k.setdefault("id",newid()); k.setdefault("locked",LOCK)
    if F: k["frameId"]=F
    els.append(k)
    # Excalidraw ignores a link on a locked shape, except on its tiny arrow. A clear, unlocked shape on top makes all of it work.
    if link: hit(k["x"],k["y"],k["width"],k["height"],link)
    return k
# Call hit() after the label: anything drawn over it blocks the click.
def hit(x,y,w,h,to): add(type="rectangle",x=x,y=y,width=w,height=h,backgroundColor="#ffffff",strokeColor="#ffffff",fillStyle="solid",strokeWidth=1,roughness=0,opacity=1,locked=False)["link"]=to
def frame(id,x,y,name,w=1600,h=900):
    global F; F=None; add(id=id,type="frame",x=x,y=y,width=w,height=h,name=name); F=id
def box(x,y,w,h,fill,ink=None,r=True,dash=False,sw=2,**k):
    return add(type="rectangle",x=x,y=y,width=w,height=h,backgroundColor=fill,strokeColor=ink or fill,fillStyle="solid",strokeWidth=sw,roughness=0,strokeStyle="dashed" if dash else "solid",**({"roundness":{"type":3}} if r else {}),**k)
def wrap(s,w,size,f): return [l for p in s.split("\n") for l in (textwrap.wrap(p,max(6,int(w/(size*EM[f])))) or [""])]
def text(x,y,w,s,size=MID,color=NAVY,f=BODY,mid=False,**k):
    lines=wrap(s,w,size,f); h=len(lines)*size*1.25
    add(type="text",x=x,y=y,width=w,height=h,text="\n".join(lines),fontSize=size,fontFamily=f,strokeColor=color,**(dict(textAlign="center",autoResize=False) if mid else {}),**k); return y+h
def dot(x,y,d,c,fill=None,sw=2): add(type="ellipse",x=x,y=y,width=d,height=d,backgroundColor=fill or c,strokeColor=c,fillStyle="solid",strokeWidth=sw,roughness=0)
def path(x,y,pts,c=LINE,sw=2,arrow=False,dash=False,curve=False): add(type="arrow" if arrow else "line",x=x,y=y,width=max(p[0] for p in pts)-min(p[0] for p in pts),height=max(p[1] for p in pts)-min(p[1] for p in pts),points=[list(p) for p in pts],strokeColor=c,strokeWidth=sw,roughness=0,strokeStyle="dashed" if dash else "solid",**({"roundness":{"type":2}} if curve else {}))
def rule(x,y,w,c=LINE): path(x,y,[(0,0),(w,0)],c)
def arrow(x,y,dx,c=GREY): path(x,y,[(0,0),(dx,0)],c,4,True)
def file(name,mime,data):
    fid=f"img-{name}-"+hashlib.md5(data).hexdigest()[:8]  # the canvas refuses new content under an old id
    if fid not in [f["id"] for f in files]: files.append({"id":fid,"mimeType":mime,"created":1797950000000,"dataURL":f"data:{mime};base64,"+base64.b64encode(data).decode()})
    return fid
def pic(fid,x,y,w,h,link=None): add(type="image",x=x,y=y,width=w,height=h,fileId=fid,status="saved",scale=[1,1],link=link)
def img(name,x,y,w,h,link=None): pic(file(name,"image/jpeg",Path(f"img/{name}.jpg").read_bytes()),x,y,w,h,link)
def icon(name,x,y,d,c):
    s=Path(f"icons/{name}.svg").read_text(encoding="utf-8").replace('fill="currentColor"',f'width="256" height="256" fill="{c}"')
    pic(file(f"{name}-{c[1:]}","image/svg+xml",s.encode()),x,y,d,d)
def badge(name,x,y,d,col): dot(x,y,d,col[0]); icon(name,x+d*.2,y+d*.2,d*.6,col[1])
def say(x,y,w,s,size=MID,h=None):
    SAID.setdefault(F,[]).append(s); h=h or len(wrap(s,w-170,size,HAND))*size*1.25+56
    box(x,y,w,h,GOLD[0]); icon("chat-text",x+30,y+26,64,GOLD[1]); text(x+118,y+26,w-150,s,size,NAVY,HAND); return y+h
def btn(x,y,w,label,to,col,ic=None,solid=False,h=78,size=36,after=False):
    fill,ink=(col[1],"#ffffff") if solid else ("#ffffff",col[1]); box(x,y,w,h,fill,col[1],sw=3)
    tw=len(label)*size*.47; iw=48 if ic else 0; lx=x+(w-tw-iw)/2; ty=y+(h-size*1.25)/2
    if ic: icon(ic,lx+tw+18 if after else lx-4,y+(h-42)/2,42,ink)
    text(lx+(0 if after else iw),ty,tw+12,label,size,ink)
    hit(x,y,w,h,to if to.startswith("http") else HOST+to)
def learn(x,y,w,s,col): SAID.setdefault(F,[]).append(s); icon("graduation-cap",x,y-6,60,col[1]); text(x+76,y,w-76,f"Ask AI: “{s}”",36,NAVY,HAND)
def note(x,y,w,h,fill,s,size,wrap_):
    nid=newid(); lines=textwrap.wrap(s,wrap_); th=len(lines)*size*1.25
    add(id=nid,type="rectangle",x=x,y=y,width=w,height=h,backgroundColor=fill,strokeColor=NAVY,fillStyle="solid",strokeWidth=1,roughness=0,roundness={"type":3},boundElements=[{"id":nid+"t","type":"text"}])
    add(id=nid+"t",type="text",x=x+10,y=y+(h-th)/2,width=w-20,height=th,text="\n".join(lines),originalText=s,fontSize=size,fontFamily=HAND,strokeColor=NAVY,textAlign="center",verticalAlign="middle",containerId=nid)
S=[("story","10:00",3,"show","I filmed. AI did the rest."),("made","10:03",3,"show","I made these by talking"),("which","10:06",8,"explain","Chat, agent or bot?"),("sort","10:14",5,"do","Which one would you use?"),("five","10:19",8,"explain","Five questions"),("card","10:27",9,"do","Write down one job")],\
[("wake","10:36",15,"do","Wake up your agent"),("models","10:51",4,"explain","Which AI is best?"),("page","10:55",10,"do","Get on the same page"),("project","11:05",5,"explain","Projects and threads"),("look","11:10",10,"do","Look, then make"),("wrong","11:20",4,"explain","You're in charge")],\
[("web","11:24",7,"explain","How a website reaches you"),("plan","11:31",8,"do","Plan your website"),("build","11:39",25,"do","Build it"),("words","12:04",6,"do","Learn the right words"),("online","12:10",30,"do","Put it online"),("dhuhr","12:40",20,"break","Dhuhr and snacks")],\
[("save","1:00",2,"show","Never lose your work"),("jobs","1:02",3,"show","Not only websites"),("skill","1:05",4,"do","Save it as a skill"),("path","1:09",2,"explain","Pick your path"),("future","1:11",4,"do","What is technology for?"),("trust","1:15",5,"explain","A blessing and a trust")]
ICON=dict(story="video-camera",made="palette",which="robot",sort="hand-pointing",five="list-numbers",card="note-pencil",wake="alarm",models="ruler",page="chats-circle",project="folder-open",look="eye",wrong="hand-palm",web="browser",plan="map-trifold",build="wrench",words="article",online="globe",dhuhr="mosque",save="clock-counter-clockwise",jobs="printer",skill="book-open",path="signpost",future="rocket-launch",trust="hand-heart")
# Side trips: open one when the room needs it. (id, stop, button, title)
MORE=[("fresh","page","A new chat","A new chat knows nothing"),("t3","project","The app","This is T3 Code"),("folder","project","Project","A project is a folder"),("thread","project","Thread","A thread is one chat"),("value","build","Your taste","You are the valuable part"),("orange","words","Orange","One word, one picture"),("hands","words","Hands","AI is the hands, you're the mind"),("static","online","Two kinds","Two kinds of website"),("bot","skill","Workflow","A workflow runs by itself"),("computers","future","Computers","“Computer” was a person's job")]
SIDE={}
for m in MORE: SIDE.setdefault(m[1],[]).append(m)
# One question for the room at each stop: does it mean something to them yet?
ASK={"story":"What did I do by hand?","made":"Which one would help you?","which":"Which one have you used?","sort":"Why did you put it there?","five":"Which one do people forget?","card":"Could a stranger do it from this?","wake":"What did it say it can do?","models":"What matters most for your job?","page":"What did it ask you?","project":"What's your first folder?","look":"What did it teach you?","wrong":"What should it never do alone?",
"web":"Who can explain it back?","plan":"Is this what you meant?","build":"What would you change first?","words":"What new word did you learn?","online":"Who will you send it to?","save":"What would you hate to lose?","jobs":"What would you make?","skill":"What do you explain a lot?","path":"A, B or C?","future":"Which one are you grateful for?","trust":"Who will you help first?"}
BLOCK=["Think","Your agent","Your website","What's next"]; BC=[VIOLET,BLUE,GREEN,ORANGE]
assert sum(s[2] for b in S for s in b)==200   # plus 10 for questions
t=600
for b in S:
    for s in b:
        assert s[1]==f"{(t//60-1)%12+1}:{t%60:02d}",s; t+=s[2]
COL={s[0]:BC[r] for r,b in enumerate(S) for s in b}|{"dhuhr":SAND,"trust":ROSE}
for m in MORE: COL[m[0]]=COL[m[1]]
flat={s[0]:s for b in S for s in b}; ORDER=list(flat)
STEP=1760; pos={}; num={}; i=0; Y0=[]; y=2330
for r,b in enumerate(S):
    Y0.append(y)
    for q,s in enumerate(b): i+=1; num[s[0]]=i; pos[s[0]]=(q*STEP,y)
    for q,s in enumerate(b):
        for k,m in enumerate(SIDE.get(s[0],[])): pos[m[0]]=(q*STEP,y+1220+k*1010)
    y+=900+max([320]+[320+1010*len(SIDE.get(s[0],[])) for s in b])+260
# ---- the map: one road, with side trips
frame("map",0,0,"Map",3360,1890)
text(100,70,2400,"Put AI to Work",170,NAVY,HEAD); text(104,280,3100,"Give AI a computer, tell it what you want, and check its work.",60,GREY)
CX=lambda q:560+q*462
for r,b in enumerate(S):
    y=400+r*330; c=BC[r]; path(CX(0),y+60,[(0,0),(5*462,0)],c[1],6)
    if r<3: path(CX(5)+110,y+60,[(0,0),(325,0),(325,240),(CX(0)-CX(5)-165,240),(CX(0)-CX(5)-165,330),(CX(0)-CX(5)-112,330)],LINE,6)
    text(100,y+20,400,BLOCK[r],62,c[1],HEAD)
    for q,s in enumerate(b):
        x=CX(q); c=COL[s[0]]; dot(x,y,120,c[1],c[0],5); icon(ICON[s[0]],x+24,y+24,72,c[1]); text(x,y+130,420,f"{num[s[0]]}. {s[4]}",36,NAVY)
        add(type="rectangle",x=x,y=y,width=420,height=218,backgroundColor="#ffffff",strokeColor="#ffffff",fillStyle="solid",strokeWidth=1,roughness=0,opacity=1,locked=False)["link"]=HOST+s[0]
        px=x
        for m in SIDE.get(s[0],[]): w=len(m[2])*15+36; box(px,y+226,w,48,"#ffffff",c[1],dash=True); text(px+18,y+231,w-20,m[2],28,c[1]); hit(px,y+226,w,48,HOST+m[0]); px+=w+12
# 9 and 16 are the same idea: you and the AI mean the same thing
path(CX(2)+265,907,[(0,0),(75,90),(200,160)],ROSE[1],5,True,True,True); box(CX(2)+130,1006,180,46,ROSE[0]); text(CX(2)+144,1010,170,"same idea",32,ROSE[1],HAND)
btn(1900,1745,660,"Write a question","questions",ROSE,"note-pencil",True,110,46); btn(2600,1745,660,"Our websites","sites",GREEN,"globe",True,110,46)
x=560
for k in ("explain","do","show"): icon(KIND[k][0],x,1770,56,GREY); text(x+68,1777,260,KIND[k][1],36,GREY); x+=300
# ---- the name of each part sits right above its first stop; notes from the room go under each stop
F=None
for r,b in enumerate(S):
    text(0,Y0[r]-205,3000,BLOCK[r],130,BC[r][1],HEAD)
    for s in b:
        x,y=pos[s[0]]; c=COL[s[0]]
        if s[3]!="break":
            LOCK=False
            for k in range(4): note(x+k*350,y+950,320,190,c[0],"Your note",32,16)
            LOCK=True
        for a,m in zip([y]+[pos[m[0]][1] for m in SIDE.get(s[0],[])],SIDE.get(s[0],[])): path(x+1500,a+905,[(0,0),(0,pos[m[0]][1]-a-915)],c[1],5,True,True)
def top(id,title,k,t):
    x,y=pos[id]; c=COL[id]; box(x,y,1600,14,c[1],r=False); text(x+90,y+62,1230,title,88,c[1],HEAD)
    if k: icon(KIND[k][0],x+1330,y+66,56,GREY); text(x+1396,y+72,180,KIND[k][1],32,GREY); text(x+1396,y+112,180,t,32,GREY)
    return x+90,y
def stop(id):
    _,t,_,k,title=flat[id]; x,y=pos[id]; c=COL[id]; frame(id,x,y,f"{num[id]}. {title}"); top(id,title,k,t); i=ORDER.index(id); q=ASK.get(id)
    if q: icon("question",x+84,y+800,64,c[1]); assert len(wrap(q,800,40,HAND))==1,q; text(x+160,y+808,800,q,40,c[1],HAND)
    btn(x+975,y+792,170,"Back",ORDER[i-1] if i else "map",c,"arrow-left"); btn(x+1160,y+792,160,"Map","map",c,"map-trifold"); btn(x+1335,y+792,205,"Next",ORDER[i+1] if i+1<len(ORDER) else "questions",c,"arrow-right",True,after=True)
    bx=x+1540
    for m in reversed(SIDE.get(id,[])): w=len(m[2])*18+110; bx-=w; btn(bx,y+694,w,m[2],m[0],c,"arrow-down"); bx-=15
    return x+90,y
def side(id):
    m=next(m for m in MORE if m[0]==id); x,y=pos[id]; c=COL[id]; sib=SIDE[m[1]]; i=sib.index(m); frame(id,x,y,f"{num[m[1]]}. {m[3]}"); top(id,m[3],None,None)
    w=280; btn(x+90,y+792,w,f"Back to {num[m[1]]}",m[1],c,"arrow-left",True)
    if i+1<len(sib): btn(x+1540-330,y+792,330,sib[i+1][2],sib[i+1][0],c,"arrow-down")
    return x+90,y
W=1420
def chain(x,y,items,c,d=170):
    for k,(ic,h,b) in enumerate(items):
        bx=x+k*370; badge(ic,bx+60,y,d,c); text(bx-20,y+d+18,330,h,50,c[1],HEAD,True); text(bx-20,y+d+88,330,b,36,NAVY,BODY,True)
        if k<len(items)-1: arrow(bx+262,y+d/2,136)
def row(x,y,items,c,d=150,step=490,size=38):
    for k,(ic,h,b) in enumerate(items): badge(ic,x+k*step,y,d,c); assert len(wrap(h,step-40,52,HEAD))==1,h; text(x+k*step,y+d+22,step-40,h,52,c[1],HEAD); text(x+k*step,y+d+94,step-50,b,size)
x,y=stop("story"); chain(x,y+225,[("device-mobile-camera","Phone","I film and talk"),("desktop","Computer","It arrives alone"),("sparkle","AI","Edits it"),("youtube-logo","YouTube","Posts it")],VIOLET)
img("video",x+490,y+555,440,220,"https://youtu.be/Xmz7OWO1lRw")
x,y=stop("made")
for k,(im,c,l) in enumerate([("video","A video","https://youtu.be/Xmz7OWO1lRw"),("pamphlet","A pamphlet","https://youtu.be/lGROb3cuoWk"),("flyers","Our flyers",None),("podcast","A podcast tool","https://youtu.be/OFSipS6v0w4"),("camera","A camera tool","https://today20092.github.io/lut_builder/"),("studio","A prayer time tool","https://studio.ourjamaah.org")]):
    ix=x+(k%3)*490; iy=y+205+(k//3)*290; img(im,ix,iy,440,220,l); text(ix,iy+226,440,c,36)
WHICH=[("Works on",("A web page","Your computer","A computer that stays on")),("What it does",("Answers you","Does the job while you watch","Works alone, then reports")),("Good for",("A question","Making something","A daily check"))]
THREE=[("chat-circle-dots","Chat"),("laptop","Agent"),("robot","Bot")]
x,y=stop("which")
for k,(ic,h) in enumerate(THREE):
    cx=x+k*490; badge(ic,cx,y+215,170,VIOLET); text(cx+190,y+262,260,h,64,VIOLET[1],HEAD); z=text(cx,y+410,440,WHICH[1][1][k],44); text(cx,y+540,440,WHICH[0][1][k],36,GREY); rule(cx,y+625,420); text(cx,y+645,440,WHICH[2][1][k],44,VIOLET[1],HAND)
x,y=stop("sort")
for k,(ic,h) in enumerate(THREE): box(x+k*480,y+420,460,340,"#ffffff",VIOLET[1],dash=True); icon(ic,x+24+k*480,y+436,60,VIOLET[1]); text(x+96+k*480,y+440,340,h,48,VIOLET[1],HEAD)
LOCK=False
for k,j in enumerate(("Write a birthday message","Rename 500 photos","Check a page every morning","Your own boring job")): note(x+k*360,y+215,340,150,VIOLET[0],j,36,16)
LOCK=True
FIVE=[("What do I want?","A clean Facebook group"),("What does it need to know?","The group rules"),("Which computer and tools?","A browser that stays signed in"),("What must it never do alone?","Remove a post. It asks me."),("How will I check?","I read what it found")]
FI=["target","brain","toolbox","hand-palm","magnifying-glass"]
x,y=stop("five"); text(x+880,y+178,540,"My Facebook helper:",32,GREY,HAND)
for k,(q,a) in enumerate(FIVE): yy=y+226+k*110; badge(FI[k],x,yy,92,VIOLET); text(x+120,yy+18,740,q,46); text(x+880,yy+24,560,a,36,GREY,HAND)
x,y=stop("card"); text(x,y+178,W,"One boring job you want AI to do. This page is your job card.",40,GREY)
for k,q in enumerate(("I want","It needs to know","It needs these tools","Ask me before it","I'll check by")): yy=y+252+k*104; badge(FI[k],x,yy,80,VIOLET); text(x+104,yy+14,460,q,44); rule(x+580,yy+74,840,NAVY)
x,y=stop("wake"); chain(x+140,y+205,[("laptop","Open","T3 Code"),("sign-in","Check","You're signed in"),("keyboard","Type","Say salam")],BLUE,150); say(x,y+505,W,"Salam! Tell me what you can do on my computer.",50)
badge("microphone",x,y+655,110,ROSE); text(x+135,y+680,1200,"I don't type. I talk. Watch me do it once.",50,ROSE[1],HAND)
# Artificial Analysis, read 2026-12-22, each model at its High setting. Read them again before the day.
MODELS=[("Claude Opus 5.6",61.2,346/60,2.20),("Gemini 4 Neon",56.8,816/60,4.39),("GPT-6.3 Astra",57.6,314/60,2.39)]
x,y=stop("models"); MX=[x+330,x+720,x+1100]
for mx,ic,h in zip(MX,("brain","clock-counter-clockwise","credit-card"),("How smart","Tasks an hour","Tasks for $20")): icon(ic,mx,y+186,52,BLUE[1]); text(mx+62,y+190,300,h,38,BLUE[1])
for j,(name,smart,mins,cost) in enumerate(MODELS):
    my=y+252+j*140; rule(x,my,W); a,b=name.split(" ",1); text(x,my+20,310,a,52,NAVY,HEAD); text(x,my+84,310,b,32,GREY)
    rule(MX[0],my+92,300,GREY); dot(MX[0]+3*smart-18,my+74,36,BLUE[1]); text(MX[0]+3*smart-26,my+20,80,f"{smart:.0f}",42,NAVY,HEAD)
    for mx,n_,shape in ((MX[1],int(60/mins),"task"),(MX[2],int(20/cost),"coin")):
        text(mx,my+38,76,str(n_),60,NAVY,HEAD)
        for q in range(n_):
            qx,qy=mx+84+(q%6)*40,my+32+(q//6)*44
            if shape=="task": box(qx,qy,30,34,BLUE[0],BLUE[1],r=False)
            else: dot(qx,qy,32,"#c8963e")
text(MX[0],y+634,30,"0",26,GREY); text(MX[0]+262,y+634,60,"100",26,GREY)
text(x,y+684,W,"All three are good. The best one changes every few months.",44,NAVY,HAND); text(x,y+746,1300,"artificialanalysis.ai, December 22, 2026. High setting, one task at a time.",24,GREY,link="https://artificialanalysis.ai/leaderboards/models")
def ring(x,y,d,c): add(type="ellipse",x=x,y=y,width=d,height=d,backgroundColor="transparent",strokeColor=c,fillStyle="solid",strokeWidth=7,roughness=0)
x,y=stop("page")
for bx,gap,cap in ((x,215,"A new chat"),(x+830,95,"After it asks you questions")):
    far=gap>180; ring(bx,y+190,200,ROSE[1]); ring(bx+gap,y+190,200,BLUE[1]); icon("user",bx+(65 if far else 22),y+255,70,ROSE[1]); icon("sparkle",bx+gap+(65 if far else 110),y+255,70,BLUE[1]); text(bx,y+402,600,cap,40)
arrow(x+510,y+290,200)
z=say(x,y+475,W,"Interview me about my idea. Ask one question at a time, and suggest an answer. Don't start until I say we're on the same page.",42)
icon("thumbs-up",x,y+700,56,GREEN[1]); text(x+66,y+704,250,"I like this",40,GREEN[1],HAND); icon("thumbs-down",x+300,y+700,56,RED[1]); text(x+362,y+704,370,"I don't like that",40,RED[1],HAND)
btn(x+745,y+694,340,"16. Right words","words",ROSE,"link")
x,y=stop("project")
box(x,y+205,280,60,BLUE[0]); box(x,y+240,640,430,BLUE[0]); icon("folder-open",x+30,y+262,80,BLUE[1]); text(x+124,y+264,460,"Flyers",64,BLUE[1],HEAD)
for k,s in enumerate(("Bake sale flyer","Outdoor flyer")): box(x+34,y+368+k*92,572,78,"#ffffff"); icon("chat-circle-dots",x+50,y+380+k*92,54,BLUE[1]); text(x+122,y+384+k*92,460,s,38)
box(x+34,y+552,572,78,GOLD[0]); icon("file-text",x+50,y+564,54,GOLD[1]); text(x+122,y+568,460,"plan.md",38)
for k,(ic,h,b,c) in enumerate((("folder-open","Project","A folder on your computer",BLUE),("chat-circle-dots","Thread","One chat about one thing",BLUE),("file-text","Plan","A file every chat can read",GOLD))): yy=y+215+k*155; badge(ic,x+730,yy,120,c); text(x+880,yy+4,520,h,56,c[1],HEAD); text(x+880,yy+72,540,b,38)
x,y=stop("look")
for k,(ic,s) in enumerate((("eye","Look at my Downloads folder and tell me what's in it. Don't change anything. Then teach me how you did it."),("sparkle","Make a folder called workshop on my Desktop. In it, make a nice dinner invitation I can open in my browser."))): badge(ic,x,y+232+k*236,130,BLUE); say(x+160,y+195+k*236,W-160,s,42)
icon("palette",x,y+690,70,BLUE[1]); text(x+90,y+699,1200,"Then change one thing: words, color or size.",44)
x,y=stop("wrong"); row(x,y+205,[("stop-circle","Stop","Any time"),("eye","Show","Say what you see"),("question","Ask","“What happened?”"),("arrow-counter-clockwise","Undo","“Go back”")],BLUE,140,370)
box(x,y+520,W,235,RED[0]); text(x+40,y+540,1300,"Tell it to ask you before it",44,RED[1],HAND)
for k,(ic,h) in enumerate((("paper-plane-tilt","sends"),("trash","deletes"),("credit-card","pays"),("globe","publishes"))): icon(ic,x+40+k*340,y+625,84,RED[1]); text(x+136+k*340,y+636,240,h,48)
x,y=stop("web"); chain(x,y+215,[("files","Files","Words and pictures"),("hard-drives","Host","A computer that's always on"),("link","Address","What people type"),("browser","You","You see the page")],GREEN,210)
learn(x,y+690,1380,"Explain how a website reaches me, like I'm new.",GREEN)
x,y=stop("plan"); z=say(x,y+210,W,"I want a one-page website. Interview me, one question at a time, about who it's for and what it should say. Then write the plan in a file. Don't build it yet.",48)
[(badge(ic,x+k*470,z+36,110,GREEN),text(x+130+k*470,z+64,320,h,46,GREEN[1],HEAD)) for k,(ic,h) in enumerate((("user","About you"),("storefront","A small shop"),("users-three","An event")))]; icon("hand-palm",x,y+694,60,RED[1]); text(x+76,y+700,1250,"Everyone can see it: no home address, no photos of children.",38,RED[1])
x,y=stop("build"); z=say(x,y+210,W,"The plan is good. Build it in my workshop folder. Make it look good on a phone. Open it when it's done.",46)
text(x,z+36,W,"AI has no taste. You do.",96,GREEN[1],HEAD)
badge("thumbs-up",x,y+580,140,GREEN); text(x+165,y+622,460,"“I like this.”",50,GREEN[1],HAND); badge("thumbs-down",x+640,y+580,140,RED); text(x+805,y+622,560,"“I don't like that.”",50,RED[1],HAND)
x,y=stop("words")
for k,(ic,a,b) in enumerate((("circle-half","“Make it pop”","Contrast"),("arrows-out","“It feels crowded”","White space"),("text-h-one","“What do I read first?”","Hierarchy"),("grid-four","“Things don't line up”","Grid"))): yy=y+178+k*72; text(x,yy+10,560,a,42,GREY,HAND); arrow(x+580,yy+36,80); icon(ic,x+700,yy+2,66,GREEN[1]); text(x+790,yy+4,600,b,52,GREEN[1],HEAD)
say(x,y+478,W,"Look at my website. Teach me three words a designer would use for what I like and don't like. Then use them to improve it.",40)
btn(x,y+694,330,"9. Same page","page",ROSE,"link"); text(x+350,y+710,480,"The skill is called reframe.",32,GREY,HAND)
x,y=stop("online"); z=say(x,y+210,W,"Publish this website on my Cloudflare account at a free address. Ask me before you publish. Then give me the link.",48)
badge("device-mobile",x,z+45,190,GREEN); text(x+220,z+62,1200,"Now open it on your phone.",76,GREEN[1],HEAD); text(x+220,z+165,900,"Then put your link on our wall.",42); btn(x+220,y+694,360,"Our websites","sites",GREEN,"globe")
x,y=stop("dhuhr"); badge("mosque",x,y+270,330,SAND); text(x+390,y+290,1030,"Back at 1:00",190,SAND[1],HEAD); icon("hand-palm",x+390,y+560,70,GREY); text(x+475,y+570,900,"Stuck? Find a helper now.",46,GREY)
x,y=stop("save")
for k,(h,c) in enumerate((("Monday",ORANGE),("Tuesday",ORANGE),("Oops",RED),("Tuesday",ORANGE))):
    bx=x+k*370; icon("folder-open" if k!=2 else "trash",bx+50,y+200,190,c[1]); text(bx-20,y+395,330,h,50,c[1],HEAD,True)
    if k<3: arrow(bx+262,y+300,110)
text(x,y+510,W,"GitHub keeps every version of your folder. You can always go back.",50); learn(x,y+680,1380,"What is GitHub? Explain it like I'm new.",ORANGE)
x,y=stop("jobs"); text(x,y+185,W,"You make it on the screen. Then it's real.",50,GREY,HAND)
row(x,y+290,[("printer","A flyer","You print it"),("book-open","A book","You write it. AI designs the pages."),("video-camera","A video","You film it. AI edits it."),("ruler","A project","AI maps the steps. You build it.")],ORANGE,170,365,36)
x,y=stop("skill")
for k,(ic,h,b) in enumerate((("book-open","Skill","Instructions your agent keeps"),("repeat","Workflow","Runs by itself, every day or week"))): badge(ic,x+k*720,y+205,170,ORANGE); text(x+195+k*720,y+218,500,h,64,ORANGE[1],HEAD); text(x+195+k*720,y+300,480,b,40)
say(x,y+445,W,"That worked. Save how we did it as a skill, so I can use it again.",50); icon("eye",x,y+696,60,GREY); text(x+76,y+704,1000,"Other people share skills. Read one before you use it.",36,GREY)
x,y=stop("path"); row(x,y+205,[("envelope-simple","A. Everyday","Email, posts, flyers, videos, a group"),("browser","B. Websites","More pages, your own address, forms"),("code","C. Software","Apps that fix a problem you have")],ORANGE,150)
box(x,y+580,W,185,ORANGE[0]); icon("house-line",x+34,y+612,110,ORANGE[1]); text(x+175,y+600,1200,"Homework: do the job you wrote down.",56,ORANGE[1],HEAD); text(x+175,y+684,1200,"Stuck? One free call with me, within two weeks.",42)
x,y=stop("future"); row(x,y+190,[("airplane-tilt","We travel","Across the world in a day"),("phone-call","We talk","To family in any country"),("package","We send","Goods and help, anywhere")],ORANGE,150)
text(x,y+570,W,"It should help us do things in the real world.",64,ORANGE[1],HEAD); icon("users-three",x,y+694,64,GREY); text(x+80,y+704,1000,"Talk in pairs: where is it going?",42,GREY)
x,y=stop("trust"); badge("path",x,y+190,130,GOLD); text(x+160,y+178,1260,"The people of Saba’ had an easy, safe road. Then they said:",34,GREY); text(x+160,y+226,1260,"“Our Lord, lengthen the distance between our journeys,” and wronged themselves.",46); text(x+160,y+346,700,"Qur’an 34:19, Saheeh International",28,ROSE[1],link="https://quran.com/34/19?translations=20")
badge("hand-heart",x,y+405,130,ROSE); text(x+160,y+412,1260,"“If you are grateful, I will surely increase you.”",50,ROSE[1]); text(x+160,y+486,700,"Qur’an 14:7, Saheeh International",28,ROSE[1],link="https://quran.com/14/7?translations=20")
for k,(ic,c,h,b) in enumerate((("house-line",ORANGE,"Home","“Start giving first to your dependents.” Bukhari 1426"),("users-three",GREEN,"Community","20 of us today. More next time."),("globe-hemisphere-west",BLUE,"Everyone","Muslims with less access, and all people."))): cx=x+k*480; badge(ic,cx,y+575,150,c); text(cx+168,y+572,300,h,46,c[1],HEAD); text(cx+168,y+634,300,b,30)
# ---- side trips
x,y=side("fresh")
for k,(h,b,fill) in enumerate((("New chat","Empty. It doesn't know you.",0),("After a while","It knows what you told it.",.55),("Very long chat","Full. It shortens the old part and forgets.",1))):
    bx=x+k*490; box(bx+60,y+215,260,300,"#ffffff",BLUE[1],sw=5); fh=250*fill
    if fill: box(bx+80,y+490-fh,220,fh,BLUE[1] if fill<1 else RED[1],r=False)
    if k<2: arrow(bx+360,y+365,120)
    text(bx,y+540,440,h,52,BLUE[1],HEAD); text(bx,y+610,440,b,38)
icon("file-text",x,y+712,64,GOLD[1]); text(x+80,y+718,1300,"So keep the plan in a file. Every new chat can read it.",44,NAVY,HAND)
def mark(x,y,s,d=58): dot(x,y,d,ROSE[1]); text(x,y+d*.12,d,s,d*.62,"#ffffff",HEAD,True)
x,y=side("t3"); iw=1080; ih=iw*1120/2120; box(x-3,y+187,iw+6,ih+6,"#ffffff",LINE,r=False); img("t3-full",x,y+190,iw,ih); k_=iw/1060
for s,mx,my in (("1",92,97),("2",150,124),("3",560,436),("4",927,460)): mark(x+mx*k_,y+190+my*k_,s,46)
for k,(h,b) in enumerate((("Project","The folder"),("Thread","One chat in it"),("Ask here","Type, then send"),("Microphone","Or talk"))): yy=y+190+k*146; mark(x+1115,yy,str(k+1)); text(x+1190,yy-2,270,h,46,ROSE[1],HEAD); text(x+1190,yy+58,270,b,36)
x,y=side("folder"); text(x,y+185,600,"In T3 Code",44,GREY); img("t3-side",x,y+250,520,520*500/512); box(x,y+250,520,508,"transparent",LINE,r=False); text(x+800,y+185,600,"On your computer",44,GREY)
for k,(ic,dx,s,c) in enumerate((("laptop",0,"My laptop",GREY),("folder-open",60,"Flyers",BLUE[1]),("file-text",150,"plan.md",GOLD[1]),("image",150,"flyer.png",GOLD[1]),("folder-open",60,"Website",BLUE[1]),("file-text",150,"index.html",GOLD[1]))): icon(ic,x+800+dx,y+250+k*84,68,c); text(x+885+dx,y+260+k*84,340,s,42)
arrow(x+550,y+490,210,ROSE[1]); text(x+545,y+410,230,"same folder",36,ROSE[1],HAND)
x,y=side("thread"); img("t3-chat",x,y+200,1000,323); box(x,y+200,1000,323,"transparent",LINE,r=False)
for k,(ic,b) in enumerate((("chat-circle-dots","It's about one thing"),("brain","It remembers this chat only"),("note-pencil","New job? Start a new thread"))): badge(ic,x+1050,y+200+k*145,110,BLUE); text(x+1175,y+212+k*145,280,b,34)
text(x,y+660,W,"Many threads can work in one project at the same time.",46,BLUE[1],HAND)
x,y=side("value")
for k,(h,s,c) in enumerate((("AI alone","“Make me a bakery website.”",SAND),("You and AI","Your story, your colors, your words",ROSE))):
    bx=x+k*740; text(bx,y+180,680,h,60,c[1],HEAD); text(bx,y+258,680,s,38,GREY,HAND); box(bx,y+325,660,300,"#ffffff",c[1],sw=4)
    if k==0:
        box(bx+30,y+350,600,90,"#dfe2e8",r=False); text(bx+30,y+368,600,"Welcome to our bakery",40,GREY,BODY,True)
        for q in range(3): box(bx+30+q*205,y+460,190,140,"#eceef2",r=False); icon("image",bx+90+q*205,y+495,70,"#8a93a5")
    else:
        box(bx+30,y+350,600,250,ORANGE[0],r=False); icon("bread",bx+425,y+410,180,ORANGE[1]); text(bx+55,y+380,350,"Grandma's bread, every Friday",44,ORANGE[1],HEAD); 
row_=[("heart","Taste"),("compass","Direction"),("lightbulb","Opinion"),("hand-heart","Values")]
for k,(ic,h) in enumerate(row_): icon(ic,x+k*355,y+655,84,GREEN[1]); text(x+98+k*355,y+668,250,h,48,GREEN[1],HEAD)
text(x+320,y+806,1160,"You bring these. AI helps you make it.",44,NAVY,HAND)
x,y=side("orange")
for k,ic in enumerate(("user","sparkle")): bx=x+k*860; box(bx+60,y+195,440,250,ORANGE[0],ORANGE[1],sw=4); icon("orange",bx+180,y+220,200,ORANGE[1]); badge(ic,bx+190,y+490,180,ROSE if k==0 else BLUE); dot(bx+265,y+455,24,ORANGE[1])
arrow(x+540,y+580,350); text(x+560,y+500,330,"“orange”",60,ORANGE[1],HAND,True)
text(x,y+705,W,"Nobody is holding one. The word puts it in both minds.",46)
x,y=side("hands")
for k,(ic,h,c,ls) in enumerate((("brain","You",ROSE,("What you want","Why it matters","What looks right")),("hand-pointing","AI",BLUE,("Writes the code","Moves the files","Clicks the buttons")))):
    bx=x+k*730; badge(ic,bx,y+205,230,c); text(bx+260,y+215,420,h,70,c[1],HEAD)
    for q,l in enumerate(ls): text(bx+260,y+310+q*62,430,l,42)
text(x,y+530,W,"Learn the idea, not the typing. Do this often:",44); say(x,y+598,W,"Teach me the idea behind what you just did, in simple words.",46)
x,y=side("static")
for k,(ic,h,c,b,ex) in enumerate((("article","Static",GREEN,"Like a poster. Everyone sees the same page.","You, an event, a menu"),("shopping-cart","Dynamic",ORANGE,"Like a shop worker. It answers each person.","Carts, logins. Like Shopify."))): bx=x+k*740; badge(ic,bx,y+200,190,c); text(bx+215,y+250,460,h,72,c[1],HEAD); text(bx,y+415,660,b,46); text(bx,y+560,660,ex,40,GREY,HAND)
badge("check-circle",x,y+650,110,GREEN); text(x+135,y+676,1250,"Today we make a static one. Cloudflare hosts it for free.",46,GREEN[1])
x,y=side("bot"); chain(x,y+215,[("alarm","Wakes up","Every day at 7"),("laptop","Works","The agent does the job"),("envelope-simple","Reports","It shows you the result"),("chats-circle","Asks","You say yes or change it")],ORANGE)
path(x+1255,y+590,[(0,0),(0,60),(-1110,60),(-1110,0)],ORANGE[1],5,True); text(x+300,y+665,820,"Then it sleeps until tomorrow. That's how a bot works.",44,NAVY,HAND,True)
x,y=side("computers")
for k,(ic,h,b,c) in enumerate((("user","Before","People did the math by hand. Their job title was “computer”.",SAND),("calculator","The machine came","Many of those jobs ended. Some of those people became programmers.",ORANGE),("rocket-launch","After","Planes, phones, space.",GREEN))):
    bx=x+k*490; badge(ic,bx,y+200,190,c); text(bx,y+415,440,h,50,c[1],HEAD); text(bx,y+490,440,b,38)
    if k<2: arrow(bx+230,y+295,200)
text(x,y+712,1000,"The boring part goes. Your direction stays.",44,NAVY,HAND); text(x+960,y+735,470,"Source: NASA history",24,GREY,link="https://www.nasa.gov/centers-and-facilities/jpl/when-computers-were-human")
def wall(id,name,x,head,sub,cols,rows,label):
    global LOCK; LOCK=True; frame(id,x,0,name,3360,1500); text(x+100,90,2600,head,120,NAVY,HEAD); text(x+100,240,2900,sub,44,GREY); btn(x+2860,100,400,"Map","map",BLUE,"map-trifold",True,110,46)
    LOCK=False; w=(3160-(cols-1)*36)/cols; h=(1070-(rows-1)*36)/rows
    for r in range(rows):
        for q in range(cols): note(x+100+q*(w+36),y=350+r*(h+36),w=w,h=h,fill="#ffffff",s=label,size=40,wrap_=20)
    LOCK=True
wall("questions","Questions",3520,"Write your question here","Double-click a note and type. Please don't write private information.",6,4,"?")
wall("sites","Our websites",7040,"Our websites","Double-click a card and paste your link.",5,4,"your link")
LIVE=len(els)
# ==== backstage: never in the live file
F=None; LOCK=True; X=12400; y=0; BW=4300
text(X,y,3000,"Backstage: our plan",130); text(X,y+175,3600,"Only you and I see this side. Move, edit or delete anything.",44,GREY)
y=340; text(X,y,2000,"Before the day",76)
for k,(h,b) in enumerate([("Dhuhr","It comes in at about 12:43 on January 30, so the break has 17 minutes for the prayer. Check the masjid's timetable."),("Microphone","Only you use it, for one short demo. Press it once at home before the day, so the speech model is ready."),("Help after the day","One free call each, up to 30 minutes, by February 13. If all 20 ask, that is 10 hours."),("The week before","Read Artificial Analysis again. Test the timer on excalidraw.com. Make the website template and the short link to the live board.")]):
    bx=X+k*1085; box(bx,y+130,1045,330,GOLD[0]); z=text(bx+36,y+152,980,h,52,GOLD[1]); z=text(bx+36,z+12,975,b,38); assert z<y+455,h
y=960; text(X,y,2000,"The morning",76); text(X+860,y+30,3300,"Longer bar, more minutes. People do something at least every 14 minutes.",36,GREY)
P={"story":("You film and talk. The rest happens without you.","30 seconds of the video, then walk the four boxes","Guess what you did by hand"),"made":("You had an idea. You talked. It got made.","The pamphlet, then the podcast tool","Guess which one took no code"),"which":("AI needs a computer to do real work.","The same request in chat and in an agent","Name one they've used"),"sort":("The job decides which one you need.","Drag the first job","Drag the rest, then add their own"),"five":("You don't learn every tool. You learn how to think.","Your Facebook helper, one question at a time","Say question 4 back to you"),"card":("A clear job gets clear work.","A weak request, then a good one","Write one boring job. Swap with a neighbor."),
"wake":("It's on your computer now. Say hello.","One demo: press the microphone, talk, read, send","Type salam and send. Helpers walk."),"models":("The best one changes. The way you think doesn't.","Artificial Analysis, live","Say which matters most for their job"),"page":("Bad results start here: it doesn't know what you're thinking.","Two rounds of being interviewed about a real idea","Get interviewed about the job they wrote. Say “I like this, I don't like that.”"),"project":("Keep each kind of work in its own folder.","Your flyers project, then your one big folder","Make a project called Workshop"),"look":("Start with a job that can't break anything.","Look, then make an invitation","Do both. Change one thing."),"wrong":("It usually goes well. You can stop it any time.","Press stop. Then say “go back”.","Name one thing it must never do alone"),"web":("Files, a computer that's always on, an address.","A folder, then the same page online","Explain it to a neighbor"),"plan":("Let it interview you.","The five questions request","Answer, then read the plan"),
"build":("AI has no taste. You do.","Nothing. Walk the room.","Build, then refine three times"),"words":("Words put the same picture in both minds.","Your flyer, before and after the designer's words","Learn three words. Use one."),"save":("GitHub keeps every version of your folder.","Your GitHub: old versions, then go back","Ask AI to explain it later"),"online":("Anyone in the world can open it. A static site is free.","Publish, open on a phone","Put the link on the wall"),"dhuhr":("","Set up the demos",""),
"jobs":("AI helps on the screen. The result is real.","Your printed flyer and pamphlet","Name one thing they'd make"),"skill":("Explain it once. Use it again. A workflow runs it for you.","Your flyer skill","Save today's job as a skill"),"path":("Pick one. You don't need all three.","The three courses","Raise a hand for A, B or C. Take the card home."),"future":("Technology is for real life, not the other way around.","Planes, calls, shipping. Then listen.","Talk in pairs, then share"),"trust":("Easy roads are a blessing. Be grateful, and use them to help.","The story of Saba', then why you started this","Name one person they'll help first")}
C=[0,170,560,1290,2340,3340]
y+=150
for h,c in zip(("Start","Minutes","Stop","The point","You show","They do"),C): text(X+c,y,600,h,32,GREY)
y+=66
for r,b in enumerate(S):
    text(X,y,1500,BLOCK[r],54); y+=92
    for s in b:
        rule(X,y,BW); ink=COL[s[0]][1]; a,sh,d=P[s[0]]
        text(X+C[0],y+24,150,s[1],38,GREY); box(X+C[1],y+20,s[2]*11+40,50,ink,r=True); add(type="text",x=X+C[1]+12,y=y+26,width=44,height=38,text=str(s[2]),fontSize=30,fontFamily=5,strokeColor="#ffffff")
        zs=[text(X+C[2],y+22,710,s[4],42,ink)]+[text(X+c,y+24,w,v,36) for c,w,v in ((C[3],1010,a),(C[4],960,sh),(C[5],940,d)) if v]
        y=max(zs)+24
    y+=60
rule(X,y-60,BW); text(X+C[0],y-36,150,"1:20",38,GREY); box(X+C[1],y-40,150,50,GREEN[1]); add(type="text",x=X+C[1]+12,y=y-34,width=44,height=38,text="10",fontSize=30,fontFamily=5,strokeColor="#ffffff"); text(X+C[2],y-38,700,"Your questions",42,GREEN[1]); text(X+C[3],y-36,1000,"Don't know? Ask the agent together.",36); text(X+C[4],y-36,900,"The question wall",36)
y+=170
for k,(h,ls) in enumerate([("They can now",["Tell a chat, an agent and a bot apart","Turn an idea into a clear job, and learn the expert words for it","Keep work in projects and threads","Get on the same page before the work starts","Say how a website reaches people","Publish a website","Save a job as a skill","Check before it sends, deletes, pays or publishes"]),("Next courses",["A. Everyday work: email, posts, videos, Facebook groups","B. Websites: domains, forms, Astro","C. Software: fix a problem you have, like CleanSlate"]),("Cut from the morning",["A lesson for each app: they ask the AI how","Setting up Tailscale: they see it, they don't install it","Setting up GitHub: they see it, they publish straight to Cloudflare","Everyone automating a task: they take a job card home","Skydive, MCP, code, commands","Buying a domain live"])]):
    bx=X+k*1450; z=text(bx,y,1300,h,64); z+=20
    for l in ls: z=text(bx,z,1330,l,36)+16
text(X,y+760,BW,"Drafted with AI on December 22, 2026. Words in the lesson come from your three videos. Talk advice: Chris Anderson, “How to Give a Killer Presentation”, Harvard Business Review, June 2013.",28,GREY)
# checks: every frame child stays inside its frame
fr={e["id"]:e for e in els if e["type"]=="frame"}
bad=[]
for e in els:
    f=fr.get(e.get("frameId"))
    if f and e["type"]!="frame" and (e["x"]+min(p[0] for p in e.get("points",[(0,0)]))+e["width"]>f["x"]+f["width"]+1 or e["y"]+e["height"]>f["y"]+f["height"]-18): bad.append((f["name"],e.get("text"),round(e["x"]+e["width"]-f["x"]),round(e["y"]+e["height"]-f["y"])))
assert not bad,"outside the frame: "+str(bad)
K=0.6  # drawn large above, saved smaller, so a stop looks normal at 100% zoom
for e in els:
    for k in ("x","y","width","height","fontSize"):
        if k in e: e[k]=round(e[k]*K,2)
    if "points" in e: e["points"]=[[round(a*K,2),round(b*K,2)] for a,b in e["points"]]
    if e.get("strokeWidth",2)>1: e["strokeWidth"]=e.get("strokeWidth",2)-1
for e in els:  # fields a saved Excalidraw file always has
    for k,v in dict(angle=0,opacity=100,groupIds=[],isDeleted=False,version=1,versionNonce=1,updated=1,link=None,boundElements=None,frameId=None,roundness=None,backgroundColor="transparent",fillStyle="solid",strokeStyle="solid",strokeWidth=2,strokeColor="#1e1e1e",roughness=0).items(): e.setdefault(k,v)
    e["seed"]=int(hashlib.md5(e["id"].encode()).hexdigest()[:7],16)
    if e["type"]=="text":
        for k,v in dict(textAlign="left",verticalAlign="top",containerId=None,originalText=e["text"],lineHeight=1.25,autoResize=True).items(): e.setdefault(k,v)
    if e["type"] in("line","arrow"): e.update(startBinding=None,endBinding=None,startArrowhead=None,endArrowhead="arrow" if e["type"]=="arrow" else None,lastCommittedPoint=None)
ids=[e["id"] for e in els]; assert len(ids)==len(set(ids)),"two elements share an id"
for e in els: assert "element=" not in (e["link"] or "") or e["link"].split("element=")[1] in ids,e["link"]
def save(name,part,fs):
    Path(name).write_text(json.dumps({"type":"excalidraw","version":2,"source":"https://excalidraw.com","elements":part,"appState":{"viewBackgroundColor":"#ffffff","gridSize":None},"files":{f["id"]:f for f in fs}},ensure_ascii=False,indent=1),encoding="utf-8",newline="\n")
save("live-board.excalidraw",els[:LIVE],files); save("plan.excalidraw",els[LIVE:],[])
# the same lessons as a page people can read at home. HOME: what it means, what to do.
HOME={"story":("I film on my phone. The video moves to my computer by itself. The AI edits it with me, then uploads it and writes the title, the description and the first comment. [Watch the video](https://youtu.be/Xmz7OWO1lRw).",""),
"made":("A video, a pamphlet, flyers and three tools. Each one started as an idea, said out loud to an AI. Watch how: [a video](https://youtu.be/Xmz7OWO1lRw), [a pamphlet](https://youtu.be/lGROb3cuoWk), [a podcast tool](https://youtu.be/OFSipS6v0w4).",""),
"which":("AI needs a computer to do real work. The question is which computer.","Name one of each that you have used."),
"sort":("The job decides which one you need. Write a birthday message: chat. Rename 500 photos: agent. Check a page every morning: bot.","Think of a boring job you have. Which one fits it?"),
"five":("You don't learn every tool. You learn how to think. These five questions work for any job.",""),
"card":("A clear job gets clear work. A **job card** is one page about one job you want AI to do. It answers the five questions.","Pick one boring job. Copy the card, fill it in, and ask someone if anything is missing. Keep it: this is your homework."),
"wake":("Open [T3 Code](https://t3.codes/download), check that your AI is signed in, and start a new thread. Then talk instead of typing: press the microphone, or Ctrl+Shift+D (Cmd+Shift+D on a Mac). The first time, it downloads a small speech model. After that your voice stays on your own computer. In any other app, use Windows key + H, or Dictation on a Mac.","Press the microphone and say this. Read the text, then send it:"),
"models":("All three are good, and the best one changes every few months. Each has things it does well. Compare how smart it is, how long a task takes and what the work costs. That cost isn't your bill, but a task that costs more uses up your plan faster. See today's numbers at [Artificial Analysis](https://artificialanalysis.ai/leaderboards/models).","Look at the job you wrote down. What matters most: smart, fast or cheap?"),
"page":("Why do people get weak results? The AI starts every new chat empty. It doesn't know you, your idea or what you're thinking. The fastest fix is to let it ask you questions. Go back and forth: “I like this. I don't like that.” Stop when you both mean the same thing. Some people call this **grilling**, and there is a [skill for it](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling): it asks a few questions at a time, suggests an answer for each, looks up facts by itself, and waits for your yes. Then ask it to write the plan in a file. One agent, or many, can work from that file.","Use the job you wrote down. Say this, then answer its questions:"),
"project":("A **project** is a folder for one kind of work. A **thread** is one chat about one thing, and it remembers only that chat. When a chat gets very long, the AI shortens the old part to make room, and details get lost. So keep your plan in a file. A quick question needs no project. Some people make a folder for each kind of work. Others keep one big folder with every project inside.","Make a project called Workshop."),
"look":("Start with a job that can't break anything.","Say both, one at a time. Then change one thing: the words, the color or the size."),
"wrong":("It usually goes well, and you stay in charge. Press stop any time. Say what you see. Ask what happened. Say “go back”. Tell it to ask you before it **sends, deletes, pays or publishes**.",""),
"web":("A website is files: words and pictures. They sit on a computer that's always on (the host). The address (a domain) is what people type. Then you see the page.","Ask your agent to explain it, then explain it to a friend in your own words."),
"plan":("Let the AI interview you first. Everyone can see your website, so leave out your home address and photos of children.","Say this, then read the plan:"),
"build":("AI has no taste. You do. Tell it: “I like this. I don't like that. Change it.” Then do it again.","Say this, then ask for three changes:"),
"save":("GitHub keeps every version of your folder, so you can always go back. You don't need it to put your website online. When you want it, make a free account and ask your agent to save your work there.","Ask your agent:"),
"words":("Say “orange” and we both see one, with no orange in the room. That's what words do: they put the same picture in both minds. So the right word gets you and the AI on the same page faster. “Make it pop” is *contrast*. “It feels crowded” is *white space*. “What do I read first?” is *hierarchy*. “Things don't line up” is a *grid* problem. The [reframe skill](skills/reframe/SKILL.md) teaches your agent to find the expert words for any subject.","Say this:"),
"online":("Now anyone in the world can open it.","Say this, then open the link on your phone:"),
"jobs":("AI isn't only for websites. You make something on the screen, and then it's real. Design a flyer and print it: see the [graphic-design skill](skills/graphic-design/SKILL.md). Write a book in your own words, and let AI design the pages. Film a video, and let AI edit it. Map out a project, then build it with your hands.","Name one real thing you want to make."),
"skill":("A **skill** is saved instructions your agent uses again. A **workflow** runs by itself, every day or every week. Other people share skills. Read one before you use it, then change it to fit you.","When a job goes well, say this:"),
"path":("**A. Everyday work:** email, posts, videos, flyers, running a group. No code. **B. Websites:** more pages, your own domain, forms. **C. Software:** apps, accounts and tools that fix a problem you have.","Pick one. Then your homework: do the job on your card. If you came to the workshop and get stuck, you have one free call with us, up to 30 minutes, by February 13, 2027."),
"future":("We cross the world in a day. We talk to family in any country. We send goods and help anywhere. Technology should help us do things in the real world. You don't need to be a developer: show the AI a real problem, in words, photos or video, and work on an answer together. Watch: [the factory school, and the Islamic way of learning](https://youtu.be/dmi04MiVuHU?t=1142), Imam Tom Facchine, Yaqeen Institute.","Ask someone: where is technology going? What do we not want it to do?"),
"trust":("The people of Saba’ (Sheba, in Yemen) had an easy road to Syria, with towns to rest in along the whole way ([Ibn Kathir on 34:18–19](https://quran.com/34:19/tafsirs/en-tafisr-ibn-kathir)). They didn't value it. They said, “Our Lord, lengthen the distance between our journeys,” and wronged themselves ([Qur’an 34:19](https://quran.com/34/19?translations=20), Saheeh International). Today we can travel, talk and send help across the world. Allah says, “If you are grateful, I will surely increase you” ([Qur’an 14:7](https://quran.com/14/7?translations=20), Saheeh International).\n\nWe see these tools as a trust. One way to be thankful is to use them to help. Start at home: the Prophet ﷺ said, “And start giving first to your dependents” ([Sahih al-Bukhari 1426](https://sunnah.com/bukhari:1426)). Then your community. Then Muslims who don't have the access we have, and all people.","Name one person you'll help first, and what you'll do.")}
# What each side trip means, for the page at home.
BESIDE={"fresh":"A new chat is empty. As you talk, it fills up. A very long chat gets too full, so the AI shortens the old part and loses details. Keep your plan in a file.",
"t3":"T3 Code is the app where you talk to your agent. On the left are your threads, with the project's name above each one. At the bottom you type, or press the microphone.","folder":"The project in T3 Code and the folder on your computer are the same thing. What the agent makes, you find there.","thread":"A thread is one chat about one thing. It remembers only that chat. For a new job, start a new thread. Many threads can work in one project.",
"value":"Ask for “a bakery website” and you get one like all the others. The valuable part is you: your taste, your direction, your opinion and your values. Don't ask AI for those. Bring them, and let AI help you make what you see in your mind.","orange":"Two people can talk about an orange with no orange in the room, because the word means the same thing to both.","hands":"AI is the hands. You're the mind. You don't need to learn how to write the code. Learn the idea behind it, so you can say what you want. Ask AI to teach you, often.",
"static":"A **static** website is like a poster: everyone sees the same page. A **dynamic** website is like a shop worker: it answers each person, with carts, logins and payments. Shopify stores work this way. Cloudflare [hosts static pages for free](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/).","bot":"A workflow wakes the agent up, the agent does the job, shows you the result and asks what you think. Then it waits for the next time. That's how a bot works.","computers":"Before the machines, “computer” was a person's job: doing math by hand. The machines came and many of those jobs ended. Some of those people [became programmers](https://www.nasa.gov/centers-and-facilities/jpl/when-computers-were-human). The same machines gave us so much more. AI takes the boring part. Your direction stays."}
CARD="I want:\nIt needs to know:\nIt needs these tools:\nAsk me before it:\nI'll check by:"
md=["# The lessons","","<!-- Written by board/board.py. Change the words there. -->","","Copy the text in a block and paste it to your agent.",""]
for r_,b in enumerate(S):
    md+=[f"## {BLOCK[r_]}",""]
    for s in b:
        if s[3]=="break": continue
        point,do=HOME[s[0]]; md+=[f"### {num[s[0]]}. {s[4]}","",point,""]
        if s[0]=="which": md+=["| | Chat | Agent | Bot |","| --- | --- | --- | --- |"]+["| "+" | ".join((l,*a))+" |" for l,a in WHICH]+[""]
        if s[0]=="five": md+=["| Ask yourself | Example: a helper for a Facebook group |","| --- | --- |"]+[f"| {k+1}. {q} | {a} |" for k,(q,a) in enumerate(FIVE)]+[""]
        if s[0]=="models": md+=["| December 22, 2026, High setting | Smart (index) | Minutes for a task | Cost of a task |","| --- | --- | --- | --- |"]+[f"| {m[0]} | {m[1]:.0f} | {m[2]:.0f} | ${m[3]:.2f} |" for m in MODELS]+[""]
        for m in SIDE.get(s[0],[]): md+=[f"**{m[3]}.** {BESIDE[m[0]]}",""]
        if do: md+=[f"**Do it:** {do}",""]
        for p in SAID.get(s[0],[])+[p for m in SIDE.get(s[0],[]) for p in SAID.get(m[0],[])]+([CARD] if s[0]=="card" else []): md+=["```text",p,"```",""]
Path("../lessons.md").write_text("\n".join(md).rstrip()+"\n",encoding="utf-8",newline="\n")
# ---- the timer, from the same plan
STOPS=[dict(id=s[0],at=s[1],min=s[2],kind=s[3],title=s[4],col=COL[s[0]],more=[[m[0],m[3]] for m in SIDE.get(s[0],[])],show=P[s[0]][1],they=P[s[0]][2],ask=ASK.get(s[0],"")) for b in S for s in b]+[dict(id="questions",at="1:20",min=10,kind="do",title="Your questions",col=ROSE,more=[],show="The question wall",they="Ask anything",ask="Don't know? Ask the agent together.")]
js=Path("timer.js").read_text(encoding="utf-8").replace("__STOPS__",json.dumps(STOPS,ensure_ascii=False))
import html,urllib.parse
Path("timer.html").write_text(Path("timer.template.html").read_text(encoding="utf-8").replace("__BOOKMARK__",html.escape("javascript:"+urllib.parse.quote(js+";void 0"))).replace("__SCRIPT__",js.replace("</","<\\/")),encoding="utf-8",newline="\n")
print(f"files written {time.time()-T0:.1f}s, {len(els)} elements")
# ---- shared canvas
def call(path,body=None):
    q=urllib.request.Request(CANVAS+path,None if body is None else json.dumps(body).encode(),{"content-type":"application/json"})
    return json.load(urllib.request.urlopen(q,timeout=20))
key=lambda e:[round(e["x"]),round(e["y"]),e.get("text")]
STATE=Path(".canvas-state.json"); old=json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"els":{},"frames":{}}
try: now={e["id"]:key(e) for e in call("/api/elements")["elements"]}
except OSError as err: sys.exit(f"The canvas is off ({err}). The files are up to date.")
hand=[i for i in now.keys()|old["els"].keys() if now.get(i)!=old["els"].get(i)]
if hand and now and "--force" not in sys.argv: sys.exit(f"Stopped: {len(hand)} things were changed by hand on the canvas: {[(i,now.get(i)) for i in hand[:8]]}. Copy them into board.py, then run with --force.")
call("/api/files",files); call("/api/elements/batch",{"elements":els,"replace":True})
STATE_NEW={"els":{e["id"]:key(e) for e in els},"frames":{}}
for f in fr: STATE_NEW["frames"][f]=hashlib.md5(json.dumps([e for e in els if e["id"]==f or e.get("frameId")==f]).encode()).hexdigest()
STATE.write_text(json.dumps(STATE_NEW),encoding="utf-8"); print(f"canvas updated {time.time()-T0:.1f}s")
changed=[f for f,h in STATE_NEW["frames"].items() if old["frames"].get(f)!=h]
print(f"done {time.time()-T0:.1f}s. Changed:",*changed or ["nothing"]); print("Draw them: node board/shots.mjs",*changed)
