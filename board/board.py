"""Builds the workshop board. One run updates everything:

    python board/board.py          write the files, update the shared canvas, draw the stops that changed
    python board/board.py --force  same, and overwrite edits someone made by hand on the canvas

Writes live-board.excalidraw (the room sees it), plan.excalidraw (the timed plan), timer.html and ../lessons.md.
"""
import base64, hashlib, json, os, subprocess, sys, textwrap, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T0=time.time(); HERE=Path(__file__).parent; os.chdir(HERE)
CANVAS=Path(".canvas-url").read_text().strip() if Path(".canvas-url").exists() else "http://127.0.0.1:3737"
NAVY="#1f3461"; GREY="#5a6478"; LINE="#c9ced8"
# One color, one meaning. pale fill, strong ink.
KIND={"explain":("#e3edf8","#2b66a8","I explain"),"do":("#dcefec","#0f6b65","You do"),"show":("#ece4f7","#6f47a6","I show"),"break":("#eeeeec","#5a5a55","Break")}
GOLD=("#fff3cf","#7a5b0b")   # only for words you say to the agent
RED=("#fbe3da","#a63f1d")    # only for a warning
BIG,MID,SMALL=84,46,32
HOST="https://excalidraw.com/?element="
SAID={}; COUNT={}
els=[]; files=[]; n=0; F=None; LOCK=True
def newid():
    g=F or "out"; COUNT[g]=COUNT.get(g,0)+1; return f"{g}-{COUNT[g]}"
def add(**k):
    k.setdefault("id",newid()); k["locked"]=LOCK
    if F: k["frameId"]=F
    els.append(k); return k["id"]
def frame(id,x,y,name,w=1600,h=900):
    global F; F=None; add(id=id,type="frame",x=x,y=y,width=w,height=h,name=name); F=id
def box(x,y,w,h,fill,ink=None,r=True,dash=False,**k):
    return add(type="rectangle",x=x,y=y,width=w,height=h,backgroundColor=fill,strokeColor=ink or fill,fillStyle="solid",strokeWidth=2,roughness=0,strokeStyle="dashed" if dash else "solid",**({"roundness":{"type":3}} if r else {}),**k)
def text(x,y,w,s,size=MID,color=NAVY,**k):
    lines=[l for p in s.split("\n") for l in (textwrap.wrap(p,max(6,int(w/(size*0.53)))) or [""])]
    h=len(lines)*size*1.25
    add(type="text",x=x,y=y,width=w,height=h,text="\n".join(lines),fontSize=size,fontFamily=5,strokeColor=color,**k); return y+h
def rule(x,y,w,c=LINE): add(type="line",x=x,y=y,width=w,height=0,points=[[0,0],[w,0]],strokeColor=c,strokeWidth=2,roughness=0)
def arrow(x,y,dx,c=GREY): add(type="arrow",x=x,y=y,width=dx,height=0,points=[[0,0],[dx,0]],strokeColor=c,strokeWidth=3,roughness=0)
def pill(x,y,kind):
    _,ink,l=KIND[kind]; w=len(l)*17+44; box(x,y,w,48,ink); add(type="text",x=x+22,y=y+7,width=w-40,height=35,text=l,fontSize=28,fontFamily=5,strokeColor="#ffffff")
def say(x,y,w,s,size=MID,h=None):
    SAID.setdefault(F,[]).append(s)
    lines=len(textwrap.wrap(s,int((w-90)/(size*0.53)))); h=h or lines*size*1.25+104
    box(x,y,w,h,GOLD[0]); text(x+44,y+26,w-80,"Say to your agent",28,GOLD[1]); text(x+44,y+68,w-90,s,size); return y+h
def img(name,x,y,w,h,link=None):
    fid=f"img-{name}-"+hashlib.md5(open(f"img/{name}.jpg","rb").read()).hexdigest()[:8]  # the canvas refuses new content under an old id
    if fid not in [f["id"] for f in files]:
        files.append({"id":fid,"mimeType":"image/jpeg","created":1797950000000,"dataURL":"data:image/jpeg;base64,"+base64.b64encode(open(f"img/{name}.jpg","rb").read()).decode()})
    add(type="image",x=x,y=y,width=w,height=h,fileId=fid,status="saved",scale=[1,1],**({"link":link} if link else {}))
def note(x,y,w,h,fill,s,size,wrap):
    nid=newid(); lines=textwrap.wrap(s,wrap); th=len(lines)*size*1.25
    add(id=nid,type="rectangle",x=x,y=y,width=w,height=h,backgroundColor=fill,strokeColor=NAVY,fillStyle="solid",strokeWidth=1,roughness=0,roundness={"type":3},boundElements=[{"id":nid+"t","type":"text"}])
    add(id=nid+"t",type="text",x=x+10,y=y+(h-th)/2,width=w-20,height=th,text="\n".join(lines),originalText=s,fontSize=size,fontFamily=5,strokeColor=NAVY,textAlign="center",verticalAlign="middle",containerId=nid)
S=[("story","10:00",3,"show","I filmed. AI did the rest."),("made","10:03",3,"show","I made these by talking"),("which","10:06",8,"explain","Chat, agent or bot?"),("sort","10:14",5,"do","Which one would you use?"),("five","10:19",8,"explain","Five questions"),("card","10:27",9,"do","Your job card")],\
[("wake","10:36",15,"do","Wake up your agent"),("models","10:51",4,"explain","Which AI is best?"),("page","10:55",10,"do","Get on the same page"),("project","11:05",5,"explain","Projects and threads"),("look","11:10",10,"do","Look, then make"),("wrong","11:20",4,"explain","When it goes wrong")],\
[("web","11:24",7,"explain","How a website reaches you"),("plan","11:31",8,"do","Plan your website"),("build","11:39",25,"do","Build it"),("words","12:04",6,"do","Learn the right words"),("online","12:10",25,"do","Put it online"),("dhuhr","12:35",20,"break","Dhuhr and snacks")],\
[("save","12:55",3,"show","Never lose your work"),("jobs","12:58",5,"show","Same thinking, other jobs"),("skill","1:03",5,"do","Save it as a skill"),("path","1:08",3,"explain","Pick your path"),("future","1:11",4,"do","What is technology for?"),("trust","1:15",5,"explain","A blessing and a trust")]
# One question for the room at each stop: does it mean something to them yet?
ASK={"story":"What did I do by hand?","made":"Which one would help you most?","which":"Which one have you used?","sort":"Why did you put it there?","five":"Which question do people forget?","card":"Could a stranger do this job from your card?","wake":"What did it say it can do?","models":"What matters most for your job: smart, fast or cheap?","page":"What did it ask that you hadn't thought of?","project":"What would your first folder be called?","look":"What did it teach you?","wrong":"What would you never let it do alone?",
"web":"Who can explain it back in one sentence?","plan":"Is this what you meant?","build":"What would you change first?","words":"What new word did you learn?","online":"Who will you send your link to?","save":"What would you hate to lose?","jobs":"Where do you see the five questions?","skill":"What do you explain again and again?","path":"A, B or C?","future":"Which one are you most grateful for?","trust":"Who will you help first?"}
BLOCK=["Think","Your agent","Your website","What's next"]
assert sum(s[2] for b in S for s in b)==200   # plus 10 for questions
t=600
for b in S:
    for s in b:
        assert s[1]==f"{(t//60-1)%12+1}:{t%60:02d}",s; t+=s[2]
STEP=1760; pos={}; num={}; i=0
for r,b in enumerate(S):
    for q,s in enumerate(b): i+=1; num[s[0]]=i; pos[s[0]]=(q*STEP,2150+r*1330)
flat={s[0]:s for b in S for s in b}; ORDER=list(flat)
# ---- map
frame("map",0,0,"Map",3360,1500)
text(100,90,2400,"Put AI to Work",150); text(100,300,3100,"Give AI a computer, tell it what you want, and check its work.",60,GREY)
for r,b in enumerate(S):
    y=480+r*215; text(100,y+42,400,BLOCK[r],52)
    for q,s in enumerate(b):
        x=540+q*465; box(x,y,440,150,KIND[s[3]][0],link=HOST+s[0]); text(x+24,y+18,56,str(num[s[0]]),30,KIND[s[3]][1]); text(x+72,y+16,350,s[4],36)
xx=2140
for id,l,sub in (("questions","Ask a question","Any time"),("sites","Our websites","After 12:05")):
    box(xx,1330,570,130,"#ffffff",NAVY,link=HOST+id); text(xx+28,1342,500,l,42); text(xx+28,1402,500,sub,30,GREY); xx+=600
x=540
for k in ("explain","do","show"): pill(x,1375,k); x+=len(KIND[k][2])*17+80
# ---- block headings sit outside the frames
F=None
for r,b in enumerate(S): text(0,1760+r*1330,3000,BLOCK[r],130)
def stop(id):
    _,t,_,k,title=flat[id]; x,y=pos[id]; frame(id,x,y,f"{num[id]}. {title}"); pill(x+90,y+60,k); text(x+90,y+126,1420,title,BIG)
    text(x+1420,y+66,110,t,30,GREY); k=ORDER.index(id); q=ASK.get(id)
    if q: assert text(x+90,y+842,1090,"Ask: "+q,30,KIND["do"][1])<=y+884,q
    for dx,l,to in ((1190,"Back",ORDER[k-1] if k else "map"),(1310,"Map","map"),(1415,"Next",ORDER[k+1] if k+1<len(ORDER) else "questions")): text(x+dx,y+837,95,l,34,"#2b66a8",link=HOST+to)
    return x+90,y
W=1420
def chain(x,y,items,kind,h=290):
    for k,(t,b) in enumerate(items):
        bx=x+k*365; box(bx,y,300,h,KIND[kind][0]); assert text(bx+28,y+22,262,t,50,KIND[kind][1])<=y+100,t; assert text(bx+28,y+110,255,b,36)<=y+h,b
        if k<len(items)-1: arrow(bx+308,y+h/2,48)
x,y=stop("story"); chain(x,y+262,[("Phone","I film and talk"),("Computer","The video moves itself here"),("AI","Edits it, with captions and graphics"),("YouTube","Posts it, with a title and text")],"show",270)
img("video",x,y+590,440,220,"https://youtu.be/Xmz7OWO1lRw"); text(x+490,y+625,900,"I film and talk. That's my part.",60)
x,y=stop("made")
for k,(im,c,l) in enumerate([("video","A video","https://youtu.be/Xmz7OWO1lRw"),("pamphlet","A pamphlet","https://youtu.be/lGROb3cuoWk"),("flyers","Our flyers",None),("podcast","A podcast tool","https://youtu.be/OFSipS6v0w4"),("camera","A camera tool","https://today20092.github.io/lut_builder/"),("studio","A prayer time tool","https://studio.ourjamaah.org")]):
    ix=x+(k%3)*490; iy=y+262+(k//3)*280; img(im,ix,iy,440,220,l); text(ix,iy+226,440,c,SMALL)
x,y=stop("which")
cols=[x+320,x+680,x+1060]
for cx,h in zip(cols,("Chat","Agent","Bot")): text(cx,y+275,340,h,60,KIND["explain"][1])
WHICH=[("Works on",("A web page","Your computer","A computer that stays on")),("What it does",("Answers you","Does the job while you watch","Works alone, then reports")),("Good for",("A question","Making something","A daily check"))]
for r,(l,a) in enumerate(WHICH):
    yy=y+370+r*150; rule(x,yy,W); text(x,yy+28,300,l,SMALL,GREY)
    for cx,s in zip(cols,a): text(cx,yy+24,350,s,40)
x,y=stop("sort")
for k,h in enumerate(("Chat","Agent","Bot")): box(x+k*480,y+470,460,320,"#ffffff",KIND["do"][1],dash=True); text(x+28+k*480,y+488,400,h,MID,KIND["do"][1])
LOCK=False
for k,j in enumerate(("Write a birthday message","Rename 500 photos","Check a page every morning","Your own boring job")): note(x+k*360,y+270,340,150,KIND["do"][0],j,36,16)
LOCK=True
FIVE=[("What do I want?","A clean Facebook group"),("What does it need to know?","The group rules"),("Which computer and tools?","A browser that stays signed in"),("What must it never do alone?","Remove a post. It asks me."),("How will I check?","I read what it found")]
x,y=stop("five"); text(x+860,y+232,560,"My Facebook helper",30,GREY)
for k,(q,a) in enumerate(FIVE):
    yy=y+280+k*106; rule(x,yy,W); text(x,yy+22,60,str(k+1),50,KIND["explain"][1]); text(x+80,yy+24,760,q,44); text(x+860,yy+30,580,a,36,GREY)
x,y=stop("card")
for k,q in enumerate(("I want","It needs to know","It needs these tools","Ask me before it","I'll check by")):
    yy=y+262+k*104; text(x,yy+20,520,q,44); rule(x+540,yy+76,880,NAVY)
text(x,y+790,1200,"Swap with a neighbor. Is anything missing?",SMALL,GREY)
def steps(x,y,items,w,ink,size=MID):
    for k,(h,b) in enumerate(items): assert text(x+k*w,y,w-50,h,60,ink)<=y+88,f"heading too long: {h}"; text(x+k*w,y+88,w-50,b,36)
x,y=stop("wake"); steps(x,y+262,[("1. Open","T3 Code"),("2. Check","Your AI is signed in"),("3. Say salam","Type it, then send")],480,KIND["do"][1]); z=say(x,y+455,W,"Salam! Tell me what you can do on my computer.",52)
text(x,z+34,W,"I never type to AI. I talk.",66,KIND["do"][1]); text(x,z+122,1300,"Watch me do it once. Today you type, because 20 voices at once is too loud. Try it at home.",SMALL,GREY)
# Artificial Analysis, read 2026-12-22, each model at its High setting. Read them again before the day.
MODELS=[("Claude Opus 5.6",61.2,346/60,2.20),("Gemini 4 Neon",56.8,816/60,4.39),("GPT-6.3 Astra",57.6,314/60,2.39)]
x,y=stop("models"); INK=KIND["explain"][1]; PALE=KIND["explain"][0]
def dot(x,y,d,c): add(type="ellipse",x=x,y=y,width=d,height=d,backgroundColor=c,strokeColor=c,fillStyle="solid",strokeWidth=2,roughness=0)
MX=[x+330,x+720,x+1100]
for mx,h in zip(MX,("How smart","Tasks an hour","Tasks for $20")): text(mx,y+250,360,h,40,INK)
for j,(name,smart,mins,cost) in enumerate(MODELS):
    my=y+322+j*140; rule(x,my,W); a,b=name.split(" ",1); text(x,my+24,310,a,44); text(x,my+80,310,b,32,GREY)
    rule(MX[0],my+92,300,GREY); dot(MX[0]+3*smart-18,my+74,36,INK); text(MX[0]+3*smart-26,my+20,80,f"{smart:.0f}",40)
    for mx,n_,shape in ((MX[1],int(60/mins),"task"),(MX[2],int(20/cost),"coin")):
        text(mx,my+42,70,str(n_),56)
        for q in range(n_):
            qx,qy=mx+84+(q%6)*40,my+32+(q//6)*44
            if shape=="task": box(qx,qy,30,34,PALE,INK,r=False)
            else: dot(qx,qy,32,"#c8963e")
text(MX[0],y+704,30,"0",26,GREY); text(MX[0]+262,y+704,60,"100",26,GREY)
text(x,y+750,W,"All three are good, and the best one changes every few months.",36); text(x,y+800,1300,"artificialanalysis.ai, December 22, 2026. High setting, one task at a time.",24,GREY,link="https://artificialanalysis.ai/leaderboards/models")
x,y=stop("page")
def ring(x,y,d,c): add(type="ellipse",x=x,y=y,width=d,height=d,backgroundColor="transparent",strokeColor=c,fillStyle="solid",strokeWidth=5,roughness=0)
for bx,gap,cap in ((x,195,"A new chat knows nothing about you"),(x+760,80,"After it asks you questions")):
    far=gap>180; ring(bx,y+240,180,KIND["do"][1]); ring(bx+gap,y+240,180,INK); text(bx+(60 if far else 14),y+310,70,"You",32,KIND["do"][1]); text(bx+gap+(73 if far else 118),y+310,50,"AI",32,INK)
    text(bx,y+430,660,cap,34)
arrow(x+500,y+330,130)
z=say(x,y+490,W,"Interview me about my idea. Ask one question at a time, and suggest an answer. Look up facts yourself. Don't start until I say we're on the same page.",40)
text(x,z+8,W,"“I like this. I don't like that.” Then: “Write our plan in a file.”",36); text(x,z+58,900,"This is a skill you can add. It's called grilling.",28,"#2b66a8",link="https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling")
x,y=stop("project")
box(x,y+262,300,60,KIND["explain"][0]); box(x,y+300,700,370,KIND["explain"][0]); text(x+34,y+318,600,"Flyers",56,KIND["explain"][1])
for k,s in enumerate(("Indoor flyer","Outdoor flyer","Stickers")): box(x+34,y+405+k*84,632,70,"#ffffff"); text(x+62,y+419+k*84,560,s,36)
text(x+780,y+262,640,"Project",60,KIND["explain"][1]); text(x+780,y+342,640,"A folder for one kind of work.",40)
text(x+780,y+430,640,"Thread",60,KIND["explain"][1]); text(x+780,y+510,640,"One chat about one thing. A new thread starts empty. A very long one forgets details.",40)
text(x,y+715,1400,"So keep the plan in a file. Any new thread, or five agents at once, can read it.",40)
x,y=stop("look"); z=say(x,y+262,W,"Look at my Downloads folder and tell me what's in it. Don't change anything. Then teach me how you did it.",42); z=say(x,z+34,W,"Make a folder called workshop on my Desktop. In it, make a nice one-page dinner invitation I can open in my browser.",42); text(x,z+34,1200,"Then change one thing: the words, the color or the size.",SMALL,GREY)
x,y=stop("wrong"); steps(x,y+290,[("Stop it","Press stop any time."),("Show it","Say what you see."),("Ask why","“What happened?”"),("Go back","“Undo that.”")],360,KIND["explain"][1])
box(x,y+560,W,210,RED[0]); text(x+44,y+585,1300,"Check before it",SMALL,RED[1]); text(x+44,y+640,1340,"sends, deletes, pays or publishes",66)
x,y=stop("web")
chain(x,y+290,[("Files","Words, looks and pictures"),("Hosting","A computer that's always on"),("Address","What people type"),("You","Your browser shows the page")],"explain")
text(x,y+650,W,"Like a shop: things on the shelves, a building that never closes, and a street address.",42,GREY)
x,y=stop("plan"); z=say(x,y+270,W,"I want a one-page website. Interview me, one question at a time, about who it's for and what it should say. Then write the plan in a file. Don't build it yet.",48)
z=text(x,z+44,W,"No idea? A page about you, a small shop, or an event.",40); text(x,z+16,1250,"Everyone can see it: no home address, no photos of children.",SMALL,RED[1])
x,y=stop("build"); z=say(x,y+262,W,"The plan is good. Build it in my workshop folder. Make it look good on a phone. Open it when it's done.",44)
z=text(x,z+44,W,"AI has no taste. You do.",76,KIND["do"][1]); text(x,z+14,W,"“I like this. I don't like that. Change it.”",44)
x,y=stop("words"); z=text(x,y+240,W,"You know what you like. Experts have a word for it.",44)+10
for k,(a,b) in enumerate((("“Make it pop”","Contrast"),("“It feels crowded”","White space"),("“What do I read first?”","Hierarchy"),("“Things don't line up”","Grid"))):
    yy=z+k*60; rule(x,yy,W); text(x,yy+6,660,a,38,GREY); arrow(x+640,yy+31,60); text(x+740,yy+3,600,b,42,KIND["do"][1])
say(x,z+250,W,"Look at my website. What would a professional designer call the things I like and don't like? Teach me three words, then use them to improve it.",40)
x,y=stop("save"); z=text(x,y+280,W,"GitHub keeps every version, so you can always go back.",48)+30
for k,h in enumerate(("Version 1","Version 2","Oops","Back to 2")):
    bx=x+k*365; box(bx,z+60,300,110,RED[0] if k==2 else KIND["show"][0]); text(bx+28,z+86,250,h,44,RED[1] if k==2 else KIND["show"][1])
    if k<3: arrow(bx+308,z+115,48)
text(x,z+230,1250,"You don't need it today. Your website is already online.",36,GREY)
x,y=stop("online"); z=say(x,y+270,W,"Publish this website on my Cloudflare account at a free address. Ask me before you publish. Then give me the link.",48)
z=text(x,z+56,W,"Now open it on your phone.",80,KIND["do"][1]); text(x,z+18,1250,"Then put your link on our wall.",44,link=HOST+"sites")
x,y=stop("dhuhr"); z=text(x,y+330,W,"Back at 12:55",170); text(x,z+20,W,"Stuck? Find a helper now.",MID,GREY)
x,y=stop("jobs")
for k,(h,b) in enumerate([("Help run a Facebook group","It asks before it removes a post."),("Edit a video","You film and talk. It edits."),("Design a flyer","I used the designer's words."),("Work from your phone","Tailscale links it to your computer.")]):
    yy=y+270+k*132; rule(x,yy,W); text(x,yy+34,680,h,48,KIND["show"][1]); text(x+720,yy+38,700,b,40)
x,y=stop("skill")
for k,(h,b) in enumerate([("Job card","You say it once"),("Skill","Saved instructions"),("Workflow","Skills in a row")]):
    bx=x+k*495; box(bx,y+262,430,170,KIND["do"][0]); text(bx+30,y+280,380,h,54,KIND["do"][1]); text(bx+30,y+358,390,b,34)
    if k<2: arrow(bx+438,y+347,48)
z=say(x,y+475,W,"That worked. Save how we did it as a skill, so I can use it again.",46); text(x,z+30,1230,"You can download other people's skills. Read them first, then change them to fit you.",SMALL,GREY)
x,y=stop("path")
for k,(h,b) in enumerate([("A. Everyday work","Email, posts, videos, flyers, running a group. No code."),("B. Websites","More pages, your own domain, forms."),("C. Software","Apps, accounts and tools that fix a problem you have.")]):
    text(x+k*490,y+290,450,h,50,KIND["explain"][1]); text(x+k*490,y+370,430,b,38)
rule(x,y+640,W); text(x,y+668,1230,"Homework: do the job on your card.\nStuck? One free call, within two weeks.",54,KIND["do"][1])
x,y=stop("future")
for k,(h,b) in enumerate([("We travel","Across the world in a day."),("We talk","To family in any country."),("We send","Goods and help, anywhere.")]): text(x+k*490,y+262,450,h,60,INK); text(x+k*490,y+344,430,b,38)
rule(x,y+470,W); text(x,y+500,W,"Technology should help us do things in the real world.",64,KIND["do"][1]); text(x,y+690,W,"Turn to a neighbor: where is it going? What do we not want?",42)
text(x,y+770,1250,"Watch later: a better way to learn. Imam Tom Facchine, Yaqeen Institute.",SMALL,GREY,link="https://youtu.be/dmi04MiVuHU?t=1142")
x,y=stop("trust"); text(x,y+244,W,"The people of Saba’ had an easy, safe road. Then they said:",38,GREY)
text(x,y+300,W,"“Our Lord, lengthen the distance between our journeys,” and wronged themselves.",48); text(x,y+428,700,"Qur’an 34:19, Saheeh International",28,"#2b66a8",link="https://quran.com/34/19?translations=20")
text(x,y+480,W,"“If you are grateful, I will surely increase you.”",48); text(x,y+546,700,"Qur’an 14:7, Saheeh International",28,"#2b66a8",link="https://quran.com/14/7?translations=20")
for k,(d,h,b) in enumerate(((90,"Home","“Start giving first to your dependents.” Bukhari 1426"),(140,"Community","20 of us today. More next time."),(190,"Everyone","Muslims with less access, and all people."))):
    cx=x+k*480; dot(cx,y+700-d/2,d,PALE); text(cx+d+20,y+625,300,h,44,INK); text(cx+d+20,y+682,440-d,b,28)
def wall(id,name,x,head,sub,cols,rows,label):
    global LOCK; LOCK=True; frame(id,x,0,name,3360,1500); text(x+100,90,2600,head,110); text(x+100,240,2900,sub,44,GREY); text(x+3080,110,240,"Back to map",32,"#2b66a8",link=HOST+"map")
    LOCK=False; w=(3160-(cols-1)*36)/cols; h=(1070-(rows-1)*36)/rows
    for r in range(rows):
        for q in range(cols): note(x+100+q*(w+36),y=350+r*(h+36),w=w,h=h,fill="#ffffff",s=label,size=40,wrap=20)
    LOCK=True
wall("questions","Questions",3520,"Write your question here","Double-click a note and type. Please don't write private information.",6,4,"?")
wall("sites","Our websites",7040,"Our websites","Double-click a card and paste your link.",5,4,"your link")
LIVE=len(els)
# ==== backstage: never in the live file
F=None; LOCK=False; X=12400; y=0; BW=4300
text(X,y,3000,"Backstage: our plan",130); text(X,y+175,3600,"Only you and I see this side. Move, edit or delete anything.",44,GREY)
y=340; text(X,y,2000,"Before the day",76)
for k,(h,b) in enumerate([("Dhuhr","It comes in at about 12:43 on January 30, so the break has 12 minutes for the prayer. Check the masjid's timetable."),("Microphone","Only you use it, for one short demo. Press it once at home before the day, so the speech model is ready."),("Help after the day","One free call each, up to 30 minutes, by February 13. If all 20 ask, that is 10 hours."),("The week before","Read Artificial Analysis again. Test the timer on excalidraw.com. Pick the 30 seconds of video to play.")]):
    bx=X+k*1085; box(bx,y+130,1045,330,GOLD[0]); z=text(bx+36,y+152,980,h,52,GOLD[1]); z=text(bx+36,z+12,975,b,38); assert z<y+455,h
y=960; text(X,y,2000,"The morning",76); text(X+860,y+30,3300,"Longer bar, more minutes. People do something at least every 14 minutes.",36,GREY)
P={"story":("You film and talk. The rest happens without you.","30 seconds of the video, then walk the four boxes","Guess what you did by hand"),"made":("You had an idea. You talked. It got made.","The pamphlet, then the podcast tool","Guess which one took no code"),"which":("AI needs a computer to do real work.","The same request in chat and in an agent","Name one they've used"),"sort":("The job decides which one you need.","Drag the first job","Drag the rest, then add their own"),"five":("You don't learn every tool. You learn how to think.","Your Facebook helper, one question at a time","Say question 4 back to you"),"card":("A clear job gets clear work.","A weak request, then a good one","Fill the card. Swap."),
"wake":("It's on your computer now. Say hello.","One demo: press the microphone, talk, read, send","Type salam and send. Helpers walk."),"models":("The best one changes. The way you think doesn't.","Artificial Analysis, live","Say which matters most for their job"),"page":("Bad results start here: it doesn't know what you're thinking.","Two rounds of being interviewed about a real idea","Get interviewed about their job card. Say “I like this, I don't like that.”"),"project":("Keep each kind of work in its own folder.","Your flyers project, then your one big folder","Make a project called Workshop"),"look":("Start with a job that can't break anything.","Look, then make an invitation","Do both. Change one thing."),"wrong":("Being wrong is normal. Checking is your job.","A true story of a mistake","Say “undo that”"),"web":("Files, a computer that's always on, an address.","A folder, then the same page online","Explain it to a neighbor"),"plan":("Let it interview you.","The five questions request","Answer, then read the plan"),
"build":("AI has no taste. You do.","Nothing. Walk the room.","Build, then refine three times"),"words":("Learn from the AI. The right word gets the right work.","Your flyer, before and after the designer's words","Learn three words. Use one."),"save":("Every version is kept.","Your GitHub: old versions, then go back",""),"online":("Anyone in the world can open it.","Publish, open on a phone","Put the link on the wall"),"dhuhr":("","Set up the demos",""),
"jobs":("The same five questions work for any job.","Facebook, video, flyer, phone","Spot the five questions"),"skill":("Explain it once. Use it again.","Your flyer skill","Save today's job as a skill"),"path":("Pick one. You don't need all three.","The three courses","Raise a hand for A, B or C. Take the card home."),"future":("Technology is for real life, not the other way around.","Planes, calls, shipping. Then listen.","Talk in pairs, then share"),"trust":("Easy roads are a blessing. Be grateful, and use them to help.","The story of Saba', then why you started this","Name one person they'll help first")}
C=[0,170,560,1290,2340,3340]
y+=150
for h,c in zip(("Start","Minutes","Stop","The point","You show","They do"),C): text(X+c,y,600,h,32,GREY)
y+=66
for r,b in enumerate(S):
    text(X,y,1500,BLOCK[r],54); y+=92
    for s in b:
        rule(X,y,BW); pale,ink,_=KIND[s[3]]; a,sh,d=P[s[0]]
        text(X+C[0],y+24,150,s[1],38,GREY); box(X+C[1],y+20,s[2]*11+40,50,ink,r=True); add(type="text",x=X+C[1]+12,y=y+26,width=44,height=38,text=str(s[2]),fontSize=30,fontFamily=5,strokeColor="#ffffff")
        zs=[text(X+C[2],y+22,710,s[4],42,ink)]+[text(X+c,y+24,w,v,36) for c,w,v in ((C[3],1010,a),(C[4],960,sh),(C[5],940,d)) if v]
        y=max(zs)+24
    y+=60
rule(X,y-60,BW); text(X+C[0],y-36,150,"1:20",38,GREY); box(X+C[1],y-40,150,50,KIND["do"][1]); add(type="text",x=X+C[1]+12,y=y-34,width=44,height=38,text="10",fontSize=30,fontFamily=5,strokeColor="#ffffff"); text(X+C[2],y-38,700,"Your questions",42,KIND["do"][1]); text(X+C[3],y-36,1000,"Don't know? Ask the agent together.",36); text(X+C[4],y-36,900,"The question wall",36)
y+=170
for k,(h,ls) in enumerate([("They can now",["Tell a chat, an agent and a bot apart","Turn an idea into a clear job, and learn the expert words for it","Keep work in projects and threads","Get on the same page before the work starts","Say how a website reaches people","Publish a website","Save a job as a skill","Check before it sends, deletes, pays or publishes"]),("Next courses",["A. Everyday work: email, posts, videos, Facebook groups","B. Websites: domains, forms, Astro","C. Software: fix a problem you have, like CleanSlate"]),("Cut from the morning",["A lesson for each app: they ask the AI how","Setting up Tailscale: they see it, they don't install it","Setting up GitHub: they see it, they publish straight to Cloudflare","Everyone automating a task: they take a job card home","Skydive, MCP, code, commands","Buying a domain live"])]):
    bx=X+k*1450; z=text(bx,y,1300,h,64); z+=20
    for l in ls: z=text(bx,z,1330,l,36)+16
text(X,y+760,BW,"Drafted with AI on December 22, 2026. Words in the lesson come from your three videos. Talk advice: Chris Anderson, “How to Give a Killer Presentation”, Harvard Business Review, June 2013.",28,GREY)
# checks: every frame child stays inside its frame
fr={e["id"]:e for e in els if e["type"]=="frame"}
for e in els:
    f=fr.get(e.get("frameId"))
    if f and e["type"]!="frame":
        assert e["x"]+e["width"]<=f["x"]+f["width"]+1 and e["y"]+e["height"]<=f["y"]+f["height"]-18,(f["name"],e.get("text"),e["y"]+e["height"]-f["y"])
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
"card":("A clear job gets clear work.","Copy the card, fill it in, and ask someone if anything is missing. Keep it: this is your homework."),
"wake":("Open [T3 Code](https://t3.codes/download), check that your AI is signed in, and start a new thread. Then talk instead of typing: press the microphone, or Ctrl+Shift+D (Cmd+Shift+D on a Mac). The first time, it downloads a small speech model. After that your voice stays on your own computer. In any other app, use Windows key + H, or Dictation on a Mac.","Press the microphone and say this. Read the text, then send it:"),
"models":("All three are good, and the best one changes every few months. Each has things it does well. Compare how smart it is, how long a task takes and what the work costs. That cost isn't your bill, but a task that costs more uses up your plan faster. See today's numbers at [Artificial Analysis](https://artificialanalysis.ai/leaderboards/models).","Look at your job card. What matters most: smart, fast or cheap?"),
"page":("Why do people get weak results? The AI starts every new chat empty. It doesn't know you, your idea or what you're thinking. The fastest fix is to let it ask you questions. Go back and forth: “I like this. I don't like that.” Stop when you both mean the same thing. Some people call this **grilling**, and there is a [skill for it](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling): it asks a few questions at a time, suggests an answer for each, looks up facts by itself, and waits for your yes. Then ask it to write the plan in a file. One agent, or many, can work from that file.","Use your job card. Say this, then answer its questions:"),
"project":("A **project** is a folder for one kind of work. A **thread** is one chat about one thing, and it remembers only that chat. When a chat gets very long, the AI shortens the old part to make room, and details get lost. So keep your plan in a file. A quick question needs no project. Some people make a folder for each kind of work. Others keep one big folder with every project inside.","Make a project called Workshop."),
"look":("Start with a job that can't break anything.","Say both, one at a time. Then change one thing: the words, the color or the size."),
"wrong":("Being wrong is normal. Checking is your job. Press stop any time. Say what you see. Ask what happened. Say “undo that”. Always check before it **sends, deletes, pays or publishes**.",""),
"web":("A website is files, on a computer that's always on (hosting), with an address (a domain). Like a shop: things on the shelves, a building that never closes, and a street address.","Explain it to a friend in your own words."),
"plan":("Let the AI interview you first. Everyone can see your website, so leave out your home address and photos of children.","Say this, then read the plan:"),
"build":("AI has no taste. You do. Tell it: “I like this. I don't like that. Change it.”","Say this, then ask for three changes:"),
"save":("GitHub keeps every version of your work, so you can always go back. You don't need it to put your website online. When you want it, make a free account and ask your agent to save your work there.",""),
"words":("Learn from the AI while you work. Experts have exact words, and the exact word gets you closer to what you want. “Make it pop” is *contrast*. “It feels crowded” is *white space*. “What do I read first?” is *hierarchy*. “Things don't line up” is a *grid* problem. The [reframe skill](skills/reframe/SKILL.md) teaches your agent to do this for any subject.","Say this:"),
"online":("Now anyone in the world can open it.","Say this, then open the link on your phone:"),
"jobs":("The same five questions work for other jobs. Help run a Facebook group: it asks before it removes a post. Edit a video: you film and talk, it edits. Design a flyer: see the [graphic-design skill](skills/graphic-design/SKILL.md). Work from your phone: Tailscale links it to your computer.","Pick one and fill a job card for it."),
"skill":("A job card is what you say once. A **skill** is saved instructions your agent uses again. A **workflow** is skills in a row. You can download other people's skills. Read them first, then change them to fit you.","When a job goes well, say this:"),
"path":("**A. Everyday work:** email, posts, videos, flyers, running a group. No code. **B. Websites:** more pages, your own domain, forms. **C. Software:** apps, accounts and tools that fix a problem you have.","Pick one. Then your homework: do the job on your card. If you came to the workshop and get stuck, you have one free call with us, up to 30 minutes, by February 13, 2027."),
"future":("We cross the world in a day. We talk to family in any country. We send goods and help anywhere. Technology should help us do things in the real world. You don't need to be a developer: show the AI a real problem, in words, photos or video, and work on an answer together. Watch: [the factory school, and the Islamic way of learning](https://youtu.be/dmi04MiVuHU?t=1142), Imam Tom Facchine, Yaqeen Institute.","Ask someone: where is technology going? What do we not want it to do?"),
"trust":("The people of Saba’ (Sheba, in Yemen) had an easy road to Syria, with towns to rest in along the whole way ([Ibn Kathir on 34:18–19](https://quran.com/34:19/tafsirs/en-tafisr-ibn-kathir)). They didn't value it. They said, “Our Lord, lengthen the distance between our journeys,” and wronged themselves ([Qur’an 34:19](https://quran.com/34/19?translations=20), Saheeh International). Today we can travel, talk and send help across the world. Allah says, “If you are grateful, I will surely increase you” ([Qur’an 14:7](https://quran.com/14/7?translations=20), Saheeh International).\n\nWe see these tools as a trust. One way to be thankful is to use them to help. Start at home: the Prophet ﷺ said, “And start giving first to your dependents” ([Sahih al-Bukhari 1426](https://sunnah.com/bukhari:1426)). Then your community. Then Muslims who don't have the access we have, and all people.","Name one person you'll help first, and what you'll do.")}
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
        if do: md+=[f"**Do it:** {do}",""]
        for p in SAID.get(s[0],[])+([CARD] if s[0]=="card" else []): md+=["```text",p,"```",""]
Path("../lessons.md").write_text("\n".join(md).rstrip()+"\n",encoding="utf-8",newline="\n")
# ---- the timer, from the same plan
STOPS=[dict(id=s[0],at=s[1],min=s[2],kind=s[3],title=s[4],show=P[s[0]][1],they=P[s[0]][2],ask=ASK.get(s[0],"")) for b in S for s in b]+[dict(id="questions",at="1:20",min=10,kind="do",title="Your questions",show="The question wall",they="Ask anything",ask="Don't know? Ask the agent together.")]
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
cli=next(Path(os.environ["LOCALAPPDATA"]).glob("npm-cache/_npx/*/node_modules/mcp-excalidraw-server/dist/bin.js"),None); Path("shots").mkdir(exist_ok=True)
def shot(f): return subprocess.run(["node",str(cli),"screenshot","--frame",f,"--out",f"shots/{f}.png"],env={**os.environ,"EXPRESS_SERVER_URL":CANVAS},capture_output=True).returncode
if cli and changed:
    with ThreadPoolExecutor(6) as p: bad=[f for f,c in zip(changed,p.map(shot,changed)) if c]
    print("pictures:",*changed,"| failed:",bad or "none")
print(f"done {time.time()-T0:.1f}s")
