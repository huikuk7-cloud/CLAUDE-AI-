import json, random, html
random.seed(7)
PROJ="/home/user/CLAUDE-AI-/domin8-sale-video/"
caps=json.load(open("/tmp/claude-0/s/412158443086/scratchpad/caps.json"))
DUR=54.0
els=[]   # html chunks
js=[]    # gsap lines

def clipv(id,src,t0,t1,ms,rate=1,style="",extra=""):
    return f'<video id="{id}" class="clip" src="{src}" data-start="{t0}" data-duration="{round(t1-t0,3)}" data-media-start="{ms}" data-playback-rate="{rate}" muted playsinline style="{style}" {extra}></video>'
def clipd(id,t0,t1,inner,cls="",style=""):
    return f'<div id="{id}" class="clip {cls}" data-start="{t0}" data-duration="{round(t1-t0,3)}" style="{style}">{inner}</div>'
def clipi(id,src,t0,t1,style="",cls=""):
    return f'<img id="{id}" class="clip {cls}" src="{src}" data-start="{t0}" data-duration="{round(t1-t0,3)}" style="{style}" alt="">'

FULL="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;"
def cam(id,t0,t1,inner,s0=1.0,s1=1.12,ox="50% 50%",ease="power1.out",punch=1.10):
    els.append(f'<div id="{id}" class="cam" style="transform-origin:{ox}">{inner}</div>')
    js.append(f'tl.fromTo("#{id}",{{scale:{round(s0*punch,3)}}},{{scale:{s1},duration:{round(t1-t0,3)},ease:"{ease}"}},{t0});')

def portrait(n,src,t0,t1,ms,s0=1.0,s1=1.15,ox="50% 50%"):
    cam(f"c{n}",t0,t1,clipv(f"v{n}",src,t0,t1,ms,1,FULL),s0,s1,ox)

def wide(n,which,t0,t1,ms,rate,x0,x1,s0=1.0,s1=1.1,ox="50% 50%",solid=False):
    bg=clipv(f"vb{n}",f"assets/{which}_bg.mp4",t0,t1,ms,rate,FULL) if not solid else clipd(f"sb{n}",t0,t1,"","abs","background:#060606")
    fg=(f'<div class="fgbox"><div id="p{n}" class="pan">'
        +clipv(f"vf{n}",f"assets/{which}.mp4",t0,t1,ms,rate,"position:absolute;left:0;top:0;width:2133px;height:1200px;")
        +'</div></div>')
    cam(f"c{n}",t0,t1,bg+fg,s0,s1,ox)
    js.append(f'tl.fromTo("#p{n}",{{x:{-x0}}},{{x:{-x1},duration:{round(t1-t0,3)},ease:"none"}},{t0});')

# ---------------- dirty-water section (the user's Flow clips) ----------------
# ---------------- HOOK 0-9.3: cartoon fish (user's image 2) over the Flow waterfall footage ----------------
FW,FH=1000,1105   # fish.png drawn size on the 1080 canvas
def hookbeat(n,t0,t1,bg,bgms,x,y,s0,s1,r0,r1,ox="50% 60%",poop=False,talk=None,shake=False):
    inner=clipv(f"vb{n}",f"assets/{bg}_bg.mp4",t0,t1,bgms,1,FULL)
    inner+='<div class="abs" style="background:rgba(120,70,15,.22)"></div>'
    fish=f'<div id="f{n}" class="fishw" style="left:{x}px;top:{y}px;width:{FW}px;height:{FH}px;transform-origin:{ox}">'+clipi(f"fi{n}","assets/fish.png",t0,t1,f"position:absolute;left:0;top:0;width:{FW}px;height:{FH}px")+'</div>'
    if poop: fish+=f'<div id="pw{n}" class="fishw" style="left:640px;top:1180px;width:360px;height:455px">'+clipi(f"pi{n}","assets/poop.png",t0,t1,"position:absolute;left:0;top:0;width:360px;height:455px")+'</div>'
    import random as _r
    st=''
    for k in range(6):
        w=_r.randint(140,320); lx=_r.randint(-20,1000)
        st+=f'<div id="st{n}_{k}" class="streak" style="left:{lx}px;width:{w}px"></div>'
    inner+=clipd(f"stw{n}",t0,t1,st,"abs")
    els.append(f'<div id="c{n}" class="cam">{inner}{fish}</div>')
    d=round(t1-t0,3)
    for k in range(6):
        dur=round(_r.uniform(0.9,1.7),2); reps=max(0,int(d/dur))
        js.append(f'tl.fromTo("#st{n}_{k}",{{y:-900}},{{y:1950,duration:{dur},repeat:{reps},ease:"none"}},{t0+round(_r.uniform(0,0.5),2)});')
    js.append(f'tl.fromTo("#c{n}",{{scale:1.08}},{{scale:1.0,duration:0.35,ease:"power3.out"}},{t0});')
    js.append(f'tl.fromTo("#f{n}",{{scale:{s0},rotation:{r0}}},{{scale:{s1},rotation:{r1},duration:{d},ease:"power1.out"}},{t0});')
    js.append(f'tl.fromTo("#fi{n}",{{y:0}},{{y:-22,duration:0.55,ease:"sine.inOut",yoyo:true,repeat:{max(1,int(d/0.55)-1)}}},{t0});')
    if talk:
        for (ta,tb) in talk:
            reps=max(1,int((tb-ta)/0.09)); 
            js.append(f'tl.to("#fi{n}",{{scaleY:1.045,scaleX:0.985,transformOrigin:"50% 70%",duration:0.09,yoyo:true,repeat:{reps},ease:"sine.inOut"}},{ta});')
    if shake:
        js.append(f'tl.fromTo("#f{n}",{{x:-16}},{{x:16,duration:0.06,repeat:{int(d/0.06)-1},yoyo:true,ease:"sine.inOut"}},{t0});')
# beat 1: fish bursts in from the waterfall (HOI, BERHENTI! BERHENTI TUANG!)
hookbeat(1,0.0,2.4,"P1",0.2,40,560,0.25,0.95,-10,2,talk=[(0.0,0.3),(0.5,0.75),(1.1,1.95)])
# beat 2: big angry fish, waterfall pouring (TIAP MINGGU ... AIR TERJUN)
hookbeat(2,2.4,5.3,"P1",3.5,-40,380,1.0,1.12,6,-4,talk=[(2.4,5.2)],shake=True)
# beat 3: face punch-in (DUA BALDI MASUK, AKU DAH PENING)
hookbeat(3,5.3,7.5,"P2",0.3,-250,150,1.35,1.75,-8,6,ox="75% 62%",talk=[(5.3,7.4)])
# beat 4: fish + poop in dust (TAPI AIR NI TETAP BERBAU)
hookbeat(4,7.5,9.3,"P2",3.0,-70,330,0.8,0.9,4,-5,poop=True,talk=[(7.5,9.2)])
js.append('tl.fromTo("#pw4",{y:300,opacity:0},{y:0,opacity:1,duration:0.4,ease:"back.out(1.7)"},7.6);')
wide(5,"L1",9.3,11.1,3.0,1,500,560,1.02,1.14)
wide(6,"L2",11.1,12.4,3.7,1,560,540,1.05,1.22)
wide(7,"L2",12.4,16.1,0.5,0.73,330,470,1.0,1.15)
portrait(8,"assets/P2.mp4",16.1,18.4,3.2,1.0,1.15)
# "angkat baldi sampai sakit pinggang": stock footage (Pixabay): man carrying a bucket, then skeleton holding its back
wide(91,"B1c",18.4,20.1,0.2,1,120,300,1.0,1.1)
wide(92,"B2c",20.1,21.9,0.2,1,526,526,1.0,1.1,solid=True)
els.append(clipd("pain92",20.1,21.9,'<div id="pg92" style="position:absolute;left:450px;top:1090px;width:380px;height:380px;border-radius:50%;background:radial-gradient(circle,rgba(255,40,20,.9),rgba(255,40,20,0) 68%)"></div>',"ov"))
js.append('tl.fromTo("#pg92",{scale:0.5,opacity:0.2},{scale:1.3,opacity:1,duration:0.2,yoyo:true,repeat:7,ease:"sine.inOut"},20.15);')
portrait(10,"assets/P2.mp4",21.9,23.0,5.5,1.0,1.25)
js.append('tl.fromTo("#c10",{x:-14},{x:14,duration:0.08,repeat:11,yoyo:true,ease:"sine.inOut"},21.9);')

# ---------------- product hero 23.0 - 29.0 ----------------
inner=clipv("vb11","assets/L1_bg.mp4",23.0,29.0,2.0,0.5,FULL)
inner+='<div class="abs" style="background:radial-gradient(ellipse at 50% 38%,rgba(255,200,60,.55),rgba(60,30,0,.75) 70%)"></div>'
inner+='<div id="glow11" class="abs" style="left:90px;top:130px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(255,225,120,.75),rgba(255,160,0,0) 66%)"></div>'
inner+='<img id="bot11" src="assets/bottle.png" style="position:absolute;left:331px;top:230px;width:418px;height:769px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.6))" alt="">'
ov11='<div class="chip" id="ch11a" style="left:30px;top:480px;transform:rotate(-6deg)">BAKTERIA<br>PEKAT</div><div class="chip" id="ch11b" style="left:760px;top:640px;transform:rotate(5deg)">1 TITIK<br>= 100 L</div><div class="chip" id="ch11c" style="left:30px;top:760px;transform:rotate(-4deg)">1× / MINGGU</div>'
els.append(clipd("s11",23.0,29.0,f'<div id="c11" class="cam">{inner}</div>'))
# NOTE: video inside timed wrapper would lint; build flat instead below
els.pop()
els.append(f'<div id="c11" class="cam">{clipv("vb11","assets/L1_bg.mp4",23.0,29.0,2.0,0.5,FULL)}'
  +clipd("o11",23.0,29.0,inner.split('/>',1)[0] if False else inner[inner.index('<div class="abs"'):])
  +'</div>'+clipd("ov11",23.0,29.0,ov11,"ov"))
js.append('tl.fromTo("#c11",{scale:1.08},{scale:1.0,duration:0.5,ease:"power3.out"},23.0);')
js.append('tl.fromTo("#bot11",{y:120,scale:0.55,opacity:0,rotation:-14},{y:0,scale:1,opacity:1,rotation:0,duration:0.7,ease:"back.out(1.6)"},23.05);')
js.append('tl.to("#bot11",{y:-18,duration:1.4,ease:"sine.inOut",yoyo:true,repeat:3},23.9);')
js.append('tl.fromTo("#glow11",{scale:0.7,opacity:0},{scale:1.05,opacity:1,duration:0.9,ease:"power2.out"},23.05);')
js.append('tl.to("#glow11",{scale:0.92,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:3},24.0);')
for cid,t in (("ch11a",24.1),("ch11b",26.0),("ch11c",27.8)):
    js.append(f'tl.fromTo("#{cid}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)"}},{t});')

# ---------------- bacteria eats the dirt 29.0 - 32.1 ----------------
gold=[]
for i in range(36):
    ang=random.random()*6.283; r=random.uniform(300,620)
    x=540+random.uniform(-80,80)+r*random.choice([-1,1])*abs(__import__("math").cos(ang)); y=1130+random.uniform(-380,150)
    s=random.randint(10,26)
    gold.append((i,x,y,s))
g_html="".join(f'<div class="gd" id="gd{i}" style="left:{int(x)}px;top:{int(y)}px;width:{s}px;height:{s}px"></div>' for i,x,y,s in gold)
inner=(f'<img id="bgd" src="assets/bg4_dirty.png" class="abs" alt="">'
       f'<img id="bgc" src="assets/bg4_clean.png" class="abs" style="opacity:0" alt="">'
       f'<img id="poop" src="assets/poop.png" style="position:absolute;left:192px;top:626px;width:692px;height:874px;transform-origin:50% 100%" alt="">'
       f'<div id="ring" class="abs" style="left:240px;top:1180px;width:600px;height:220px;border-radius:50%;border:8px solid rgba(255,215,90,.9);box-shadow:0 0 60px 20px rgba(255,200,40,.6);opacity:0"></div>'
       +g_html)
els.append(f'<div id="c12" class="cam">'+clipd("o12",29.0,32.1,inner)+'</div>')
js.append('tl.fromTo("#c12",{scale:1.06},{scale:1.16,duration:3.1,ease:"power1.out"},29.0);')
js.append('tl.fromTo("#poop",{scale:1},{scale:0.04,rotation:-8,duration:1.8,ease:"power2.in"},29.7);')
js.append('tl.to("#poop",{opacity:0,duration:0.2},31.45);')
js.append('tl.fromTo("#ring",{opacity:0,scale:0.5},{opacity:1,scale:1.4,duration:0.8,ease:"power2.out"},29.5);')
js.append('tl.to("#ring",{opacity:0,duration:0.5},31.0);')
js.append('tl.to("#bgc",{opacity:1,duration:1.2,ease:"none"},30.8);')
for i,x,y,s in gold:
    d=0.5+random.random()*0.9; st=29.2+random.random()*1.2
    js.append(f'tl.fromTo("#gd{i}",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.25,ease:"power2.out"}},{st:.2f});')
    js.append(f'tl.to("#gd{i}",{{x:{int(540-x+random.uniform(-90,90))},y:{int(1220-y+random.uniform(-60,60))},duration:{d:.2f},ease:"power2.in"}},{st+0.25:.2f});')
    js.append(f'tl.to("#gd{i}",{{opacity:0,scale:2.2,duration:0.25}},{st+0.25+d:.2f});')
# burst flash
els.append('<div id="flash" class="abs fl clip" data-start="31.3" data-duration="0.9"></div>')
js.append('tl.fromTo("#flash",{opacity:0},{opacity:0.95,duration:0.18,ease:"power2.out"},31.3);')
js.append('tl.to("#flash",{opacity:0,duration:0.55,ease:"power2.in"},31.5);')

# ---------------- clear water: nitrate/ammonia meters 32.1 - 38.8 ----------------
inner='<img src="assets/img2.png" class="abs" alt="">'
ov13=('<div id="m13" class="meter" style="left:50px;top:330px">'
        '<div class="mt">AMMONIA <b>↓</b></div><div class="mbar"><div id="mb1" class="mfill"></div></div>'
        '<div class="mt" style="margin-top:22px">NITRAT <b>↓</b></div><div class="mbar"><div id="mb2" class="mfill"></div></div>'
        '<div id="mok" class="mt ok">AIR JERNIH ✓</div></div>')
els.append('<div id="c13" class="cam">'+clipd("o13",32.1,38.8,inner)+'</div>'+clipd("ov13",32.1,38.8,ov13,"ov"))
js.append('tl.fromTo("#c13",{scale:1.12},{scale:1.24,duration:6.7,ease:"power1.out"},32.1);')
js.append('tl.fromTo("#m13",{x:-420,opacity:0},{x:0,opacity:1,duration:0.45,ease:"back.out(1.4)"},33.0);')
js.append('tl.fromTo("#mb1",{width:"96%",backgroundColor:"#ff3b30"},{width:"14%",backgroundColor:"#35e08a",duration:1.6,ease:"power2.inOut"},33.5);')
js.append('tl.fromTo("#mb2",{width:"92%",backgroundColor:"#ff9500"},{width:"12%",backgroundColor:"#35e08a",duration:1.6,ease:"power2.inOut"},35.0);')
js.append('tl.fromTo("#mok",{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"},36.7);')

# ---------------- red colour boost 38.8 - 41.6 ----------------
inner='<img src="assets/img2_big.jpg" class="abs" style="width:1080px;height:1920px" alt="">'
inner+='<div id="red14" class="abs" style="background:radial-gradient(circle at 64% 58%,rgba(255,40,10,0) 25%,rgba(255,20,0,.55) 100%);opacity:0"></div>'
ov14='<div class="chip" id="ch14" style="left:40px;top:420px;transform:rotate(-5deg);background:#ff3b1f;color:#fff">MERAH<br>NAIK ↑</div>'
els.append('<div id="c14" class="cam" style="transform-origin:64% 58%">'+clipd("o14",38.8,41.6,inner)+'</div>'+clipd("ov14",38.8,41.6,ov14,"ov"))
js.append('tl.fromTo("#c14",{scale:1.0},{scale:1.9,duration:2.8,ease:"power2.inOut"},38.8);')
js.append('tl.fromTo("#red14",{opacity:0},{opacity:1,duration:1.2,yoyo:true,repeat:1,ease:"sine.inOut"},38.9);')
js.append('tl.fromTo("#ch14",{scale:0,opacity:0},{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)"},39.1);')

# ---------------- price / value 41.6 - 48.8 ----------------
inner='<img src="assets/img1.png" class="abs" alt="">'
ov15=''
ov15+='<div class="chip dark" id="ch15a" style="left:40px;top:330px;transform:rotate(-3deg)">HARGA AKU<br>BUKAN MURAH</div>'
ov15+='<div class="chip bill" id="ch15b" style="left:40px;top:560px;transform:rotate(2deg)">BIL AIR<br>↑ ↑ ↑</div>'
ov15+='<div class="chip big" id="ch15c" style="left:40px;top:330px">1 TITIK<br><span>= 100 LITER</span></div>'
ov15+='<div class="chip big" id="ch15d" style="left:40px;top:640px">1× SEMINGGU</div>'
els.append('<div id="c15" class="cam">'+clipd("o15",41.6,48.8,inner)+'</div>'+clipd("ov15",41.6,48.8,ov15,"ov"))
js.append('tl.fromTo("#c15",{scale:1.14},{scale:1.04,duration:7.2,ease:"power1.out"},41.6);')
js.append('tl.fromTo("#ch15a",{x:-500,opacity:0},{x:0,opacity:1,duration:0.4,ease:"back.out(1.5)"},41.9);')
js.append('tl.to("#ch15a",{x:-500,opacity:0,duration:0.25},44.1);')
js.append('tl.fromTo("#ch15b",{scale:0,opacity:0},{scale:1,opacity:1,duration:0.35,ease:"back.out(2)"},44.4);')
js.append('tl.to("#ch15b",{scale:0,opacity:0,duration:0.2},45.5);')
js.append('tl.fromTo("#ch15c",{scale:0,opacity:0},{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"},45.9);')
js.append('tl.fromTo("#ch15d",{scale:0,opacity:0},{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"},47.4);')

# ---------------- CTA 48.8 - 52.8 ----------------
inner='<img src="assets/bg4_clean.png" class="abs" alt="">'
inner+='<div id="glow16" class="abs" style="left:90px;top:140px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(255,225,120,.7),rgba(255,160,0,0) 66%)"></div>'
inner+='<img id="bot16" src="assets/bottle.png" style="position:absolute;left:331px;top:250px;width:418px;height:769px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.55))" alt="">'
ov16='<div class="chip" id="ch16a" style="left:36px;top:560px;transform:rotate(-6deg)">TAHAN<br>LAMA</div><div class="chip" id="ch16b" style="left:770px;top:700px;transform:rotate(6deg)">JIMAT!</div>'
els.append('<div id="c16" class="cam">'+clipd("o16",48.8,52.8,inner)+'</div>'+clipd("ov16",48.8,52.8,ov16,"ov"))
js.append('tl.fromTo("#c16",{scale:1.08},{scale:1.0,duration:0.5,ease:"power3.out"},48.8);')
js.append('tl.fromTo("#bot16",{y:140,opacity:0,scale:0.6},{y:0,opacity:1,scale:1,duration:0.6,ease:"back.out(1.6)"},48.85);')
js.append('tl.to("#bot16",{y:-14,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:2},49.5);')
js.append('tl.fromTo("#ch16a",{scale:0,opacity:0},{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)"},49.3);')
js.append('tl.fromTo("#ch16b",{scale:0,opacity:0},{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)"},50.5);')
# basket CTA
cta=('<div id="cta" class="cta"><svg viewBox="0 0 64 64" width="96" height="96"><path d="M8 20h8l6 24h28l6-18H20" fill="none" stroke="#111" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><circle cx="26" cy="52" r="4.5" fill="#111"/><circle cx="46" cy="52" r="4.5" fill="#111"/></svg>'
     '<span>BAKUL KUNING</span></div><div id="arr" class="arr">▼</div>')
els.append(clipd("o16b",51.7,54.0,cta))
js.append('tl.fromTo("#cta",{scale:0,opacity:0},{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"},51.75);')
js.append('tl.to("#cta",{scale:1.08,duration:0.22,ease:"sine.inOut",yoyo:true,repeat:6},52.2);')
js.append('tl.fromTo("#arr",{y:0,opacity:0},{y:40,opacity:1,duration:0.3,ease:"sine.inOut",yoyo:true,repeat:7},51.9);')

# ---------------- last punch-in on fish face 52.8 - 54 ----------------
inner='<img src="assets/img2_big.jpg" class="abs" style="width:1080px;height:1920px" alt="">'
els.append('<div id="c17" class="cam" style="transform-origin:64% 58%">'+clipd("o17",52.8,54.0,inner)+'</div>')
js.append('tl.fromTo("#c17",{scale:1.6},{scale:2.9,duration:1.2,ease:"power2.in"},52.8);')
# keep CTA above the last scene
# ------------- persistent: bubbles, vignette, grain --------------
bub=[]
for i in range(16):
    x=random.randint(30,1050); s=random.randint(10,34); sp=random.uniform(120,260); y0=random.randint(-100,2000)
    bub.append((i,x,s,sp,y0))
bh="".join(f'<div class="bub" id="bb{i}" style="left:{x}px;top:0;width:{s}px;height:{s}px"></div>' for i,x,s,sp,y0 in bub)
els.append(f'<div id="bubs" class="abs clip" data-start="0" data-duration="{DUR}" style="z-index:20;pointer-events:none">{bh}</div>')
for i,x,s_,sp,y0 in bub:
    js.append(f'tl.fromTo("#bb{i}",{{y:{y0}}},{{y:{int(y0-DUR*sp)},duration:{DUR},ease:"none",modifiers:{{y:v=>(((parseFloat(v)+200)%2200)+2200)%2200-200}}}},0);')
els.append(f'<div class="abs clip" data-start="0" data-duration="{DUR}" style="z-index:15;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 55%,rgba(0,0,0,.45) 100%)"></div>')

# ---------------- captions ----------------
merged=[]
for c in caps:
    if merged and (merged[-1][1]-merged[-1][0])<0.55 and len(merged[-1][2])+len(c[2])<=4 and c[0]-merged[-1][1]<0.3:
        merged[-1]=[merged[-1][0],c[1],merged[-1][2]+c[2]]
    else: merged.append(c)
m2=[]
for c in merged:
    if m2 and len(c[2])==1 and len(c[2][0][0])<=4 and len(m2[-1][2])<=3 and c[0]-m2[-1][1]<0.3:
        m2[-1]=[m2[-1][0],c[1],m2[-1][2]+c[2]]
    else: m2.append(c)
caps=m2
SHOW_CAPS=False
prev_end=0
cap_html=[]
for i,(s,e,words) in enumerate(caps):
    s=max(s,prev_end,0.05)
    nxt=caps[i+1][0] if i+1<len(caps) else DUR
    e=max(s+0.25,min(e+0.1,max(nxt,s+0.25)))
    e=min(e,DUR)
    prev_end=e
    spans="".join(f'<span class="w{" k" if k else ""}">{html.escape(w)}</span> ' for w,k in words)
    cap_html.append(f'<div id="cap{i}" class="clip cap" data-start="{s:.2f}" data-duration="{e-s:.2f}"><div class="ci" id="ci{i}">{spans}</div></div>')
    if SHOW_CAPS: js.append(f'tl.fromTo("#ci{i}",{{scale:0.7,y:18,opacity:0}},{{scale:1,y:0,opacity:1,duration:0.14,ease:"back.out(2.4)"}},{s:.2f});')
    if SHOW_CAPS: js.append(f'tl.to("#ci{i}",{{opacity:0,duration:0.07}},{max(s+0.1,e-0.08):.2f});')
if SHOW_CAPS: els.extend(cap_html)

css=open("/tmp/claude-0/s/412158443086/scratchpad/build/style.css").read()
doc=f'''<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{css}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="9" data-volume="1"></audio>
{chr(10).join(els)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body>
</html>'''
open(PROJ+"index.html","w").write(doc)
print("written",len(doc),"bytes; captions",len(caps))
