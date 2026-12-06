
# ---- hf4: transitions between scenes + zoom in/out + new helpers
TR = {}
TRANS = {
 "none": "",
 "iris": 'tl.fromTo("WRAP",{clipPath:"circle(0% at 50% 50%)"},{clipPath:"circle(80% at 50% 50%)",duration:0.35,ease:"power2.out"},0);',
 "wipeL": 'tl.fromTo("WRAP",{clipPath:"inset(0% 100% 0% 0%)"},{clipPath:"inset(0% 0% 0% 0%)",duration:0.3,ease:"power2.out"},0);',
 "wipeR": 'tl.fromTo("WRAP",{clipPath:"inset(0% 0% 0% 100%)"},{clipPath:"inset(0% 0% 0% 0%)",duration:0.3,ease:"power2.out"},0);',
 "wipeUp": 'tl.fromTo("WRAP",{clipPath:"inset(100% 0% 0% 0%)"},{clipPath:"inset(0% 0% 0% 0%)",duration:0.3,ease:"power2.out"},0);',
 "wipeDown": 'tl.fromTo("WRAP",{clipPath:"inset(0% 0% 100% 0%)"},{clipPath:"inset(0% 0% 0% 0%)",duration:0.3,ease:"power2.out"},0);',
 "slide": 'tl.fromTo("WRAP",{x:1080},{x:0,duration:0.35,ease:"power3.out"},0);',
 "slideUp": 'tl.fromTo("WRAP",{y:1920},{y:0,duration:0.35,ease:"power3.out"},0);',
 "punch": 'tl.fromTo("WRAP",{scale:1.6,opacity:0},{scale:1,opacity:1,duration:0.3,ease:"power3.out"},0);',
 "diag": 'tl.fromTo("WRAP",{clipPath:"polygon(0% 0%, 0% 0%, 0% 100%, 0% 100%)"},{clipPath:"polygon(0% 0%, 100% 0%, 100% 100%, 0% 100%)",duration:0.35,ease:"power2.out"},0);',
}

def scene(sid, dur, body):
    s0, s1, zx, zy = ZOOM.get(sid, (1.0, 1.07, 540, 760))
    tr = TRANS[TR.get(sid, "iris")].replace("WRAP", "#" + sid + "-wrap")
    ease = "power1.inOut" if s0 > s1 else "none"
    return f"""<template>
<style>{SCENE_CSS}
#{sid}-wrap{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;background:#fbfbf8;}}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
 <div id="{sid}-wrap">
  <div class="grain"></div>
  <svg id="{sid}-svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
    <defs><filter id="{sid}-wob" x="-4%" y="-4%" width="108%" height="108%"><feTurbulence id="{sid}-turb" type="fractalNoise" baseFrequency="0.013" numOctaves="2" seed="1" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter></defs>
    <g id="{sid}-cam"><g id="{sid}-art" filter="url(#{sid}-wob)"></g></g>
  </svg>
 </div>
</div>
<script>
{COMMON}
const DUR={dur};
const tl=gsap.timeline({{paused:true}});
const art=document.getElementById("{sid}-art");
init(document.getElementById("{sid}-cam"),{{scale:{s0},svgOrigin:"{zx} {zy}"}});
tl.fromTo("#{sid}-cam",{{scale:{s0}}},{{scale:{s1},duration:DUR,ease:"{ease}"}},0);
wobble(tl,"{sid}-turb",DUR);
{tr}
{body}
window.__timelines["{sid}"]=tl;
</script>
</template>
"""

COMMON += r"""
function numCircle(x,y,n,r,t){
 const g=G('<circle r="'+r+'" fill="#ffd43b" stroke="#23211f" stroke-width="9"/><text y="'+(r*0.38)+'" text-anchor="middle" font-family="Archivo Black" font-size="'+(r*1.15)+'" fill="#23211f">'+n+'</text>',art);
 init(g,{x:x,y:y,scale:1,svgOrigin:"0 0"});appear(g,t||0.2,1,0.3);return g;}
function travel(parent,pts,t,dur,col,r){
 const c=E("circle",{cx:pts[0][0],cy:pts[0][1],r:r||12,fill:col||"#f59f00",stroke:INK,"stroke-width":4},parent);
 init(c,{x:0,y:0,opacity:0});tl.fromTo(c,{opacity:0},{opacity:1,duration:0.05},t);
 const n=pts.length-1;for(let i=1;i<=n;i++)tl.to(c,{x:pts[i][0]-pts[0][0],y:pts[i][1]-pts[0][1],duration:dur/n,ease:"none"},t+(i-1)*dur/n);
 tl.to(c,{opacity:0,duration:0.08},t+dur);return c;}
function neuron(x,y,s){const g=G('<circle r="60" fill="#ffc9de" stroke="#23211f" stroke-width="8"/><circle r="20" fill="#e64980" stroke="#23211f" stroke-width="5"/><path d="M -60 0 L -120 -30 M -55 -25 L -95 -80 M -55 25 L -95 80 M 55 -25 L 95 -80 M 55 25 L 95 80" stroke="#23211f" stroke-width="8" stroke-linecap="round" fill="none"/>',art);init(g,{x:x,y:y,scale:s,svgOrigin:"0 0"});return g;}
function heart(x,y,s){const g=G('<path d="M 0 60 C -120 -20 -90 -110 0 -50 C 90 -110 120 -20 0 60 Z" fill="#ff6b6b" stroke="#23211f" stroke-width="9" stroke-linejoin="round"/>',art);init(g,{x:x,y:y,scale:s,svgOrigin:"0 0"});return g;}
"""

# 16 stickman scenes + product, order matters
SC = []
def add(sid, a, b, body):
    SC.append((sid, a, b, body))

PROD_START, PROD_END, VO_END = 31.88, 33.74, 35.44
B = {"s1a": (0, 2.02), "s1b": (2.02, 3.30), "s2": (3.30, 5.64), "s3": (5.64, 6.94), "s4": (6.94, 9.82), "s5": (9.82, 12.46),
     "s6": (12.46, 15.0), "s7": (15.0, 17.86), "s8": (17.86, 20.92), "s9": (20.92, 22.38), "s10": (22.38, 25.0),
     "s11": (25.0, 26.4), "s12": (26.4, 29.2), "s13": (29.2, 30.74), "s14": (30.74, 31.88), "s15": (33.74, VO_END)}
TR.update({"s1a": "none", "s1b": "punch", "s2": "wipeL", "s3": "slide", "s4": "wipeUp", "s5": "iris", "s6": "slideUp", "s7": "diag",
           "s8": "wipeR", "s9": "iris", "s10": "punch", "s11": "slide", "s12": "wipeDown", "s13": "slideUp", "s14": "punch", "s15": "iris"})
ZOOM.update({"s1a": (1.0, 1.25, 540, 600), "s1b": (1.35, 1.0, 540, 600), "s2": (1.0, 1.5, 520, 640), "s3": (1.35, 1.0, 600, 640),
             "s4": (1.0, 1.35, 540, 560), "s5": (1.0, 1.55, 540, 560), "s6": (1.45, 1.0, 600, 650), "s7": (1.0, 1.3, 540, 620),
             "s8": (1.0, 1.55, 540, 640), "s9": (1.55, 1.0, 540, 640), "s10": (1.35, 1.0, 540, 620), "s11": (1.0, 1.35, 700, 520),
             "s12": (1.0, 1.4, 700, 560), "s13": (1.4, 1.0, 700, 560), "s14": (1.0, 1.3, 540, 560), "s15": (1.0, 1.25, 540, 620)})
def S(sid):
    a, b = B[sid]
    return lambda body: add(sid, a, b, body)

S("s1a")(r'''
const [Kw,Ac]=duo({kx:260,ax:820});face(Ac,"worry");
init(Kw.armRU,{rotation:-172});init(Kw.armRF,{rotation:0});emote(tl,Kw,0.1,"worry",0.2);
const cap=capsule(art,540,560,1.4,-20);appear(cap,0.15,1.4);
const ex=txt(art,"!",540,440,220,"#e03131","Archivo Black");tl.fromTo(ex,{opacity:0,scale:0.4},{opacity:1,scale:1,duration:0.25,ease:"back.out(3)"},0.5);
const ring=E("circle",{cx:540,cy:560,r:170,fill:"none",stroke:"#e03131","stroke-width":10},art);prep(ring);draw(tl,ring,0.4,0.5);
''')
S("s1b")(r'''
[190,365,540,715,890].forEach((x,i)=>numCircle(x,560,i+1,62,0.1+i*0.18));
''')
S("s2")(r'''
numCircle(210,400,1,70,0.1);
const up=P("M 300 780 L 520 720",{"stroke-width":60,stroke:"#ffd9a8","stroke-linecap":"round"},art);
P("M 270 800 L 520 740 M 330 740 L 520 690",{"stroke-width":9},art);
const fa=P("M 520 710 L 640 500",{"stroke-width":50,stroke:"#ffd9a8","stroke-linecap":"round"},art);
P("M 500 740 L 610 500 M 545 690 L 655 515",{"stroke-width":9},art);
E("circle",{cx:655,cy:480,r:44,fill:"#ffd9a8",stroke:INK,"stroke-width":9},art);
const bic=E("circle",{cx:470,cy:670,r:95,fill:"#ffd9a8",stroke:INK,"stroke-width":9},art);
init(bic,{opacity:0,scale:0.4,svgOrigin:"470 670"});
tl.fromTo(bic,{opacity:0,scale:0.4},{opacity:1,scale:1.15,duration:0.5,ease:"back.out(2)"},0.4);
tl.to(bic,{scale:1.05,duration:0.2,yoyo:true,repeat:5},1.0);
sprk(760,420,0.9);sprk(380,560,1.1);sprk(700,640,1.3);
const tk=tick(art,860,640,50);prep(tk);draw(tl,tk,1.5,0.3);
''')
S("s3")(r'''
const [Kw,Ac]=duo({kx:230,ax:760});face(Ac,"worry");emote(tl,Kw,0.1,"smirk",0.2);
init(Ac.armLU,{rotation:130});init(Ac.armLF,{rotation:60});
const pn=P("M 680 520 L 650 560 L 690 580 L 660 620 M 700 480 L 720 450 M 650 500 L 620 470",{"stroke-width":9,stroke:"#e03131"},art);prep(pn);draw(tl,pn,0.1,0.3);
tl.to(pn,{opacity:0,duration:0.3},0.6);
emote(tl,Ac,0.7,"smirk",0.3);tl.to(Ac.armLU,{rotation:0,duration:0.3},0.7);tl.to(Ac.armLF,{rotation:0,duration:0.3},0.7);
sprk(860,520,0.9);sprk(640,440,1.0);
''')
S("s4")(r'''
numCircle(190,380,2,70,0.1);
const brain=P("M 400 470 Q 360 420 420 390 Q 440 340 500 360 Q 540 320 590 360 Q 650 340 670 400 Q 720 430 690 480 Q 700 530 640 540 Q 600 570 550 545 Q 500 570 460 540 Q 400 530 400 470 Z",{fill:"#ffc9de","stroke-width":9},art);prep(brain);draw(tl,brain,0.1,0.5);
P("M 540 360 Q 520 430 545 545 M 450 420 Q 480 450 460 500 M 630 420 Q 600 450 625 500",{"stroke-width":5},art);
const nerve=P("M 540 560 L 510 620 L 570 660 L 520 720 L 570 760 L 540 820",{"stroke-width":9,stroke:"#f59f00"},art);prep(nerve);draw(tl,nerve,0.5,0.6);
travel(art,[[540,560],[510,620],[570,660],[520,720],[570,760],[540,820]],1.2,0.8);travel(art,[[540,560],[510,620],[570,660],[520,720],[570,760],[540,820]],1.8,0.8);
const tk=tick(art,760,720,50);prep(tk);draw(tl,tk,2.3,0.3);
sprk(400,600,2.0);sprk(700,600,2.2);
''')
S("s5")(r'''
const n1=neuron(300,600,1.1),n2=neuron(780,600,1.1);appear(n1,0.1,1.1);appear(n2,0.2,1.1);
const cap=capsule(art,540,400,1.2,-15);appear(cap,0.4,1.2);
const ar=P("M 540 470 L 540 540 M 505 505 L 540 545 L 575 505",{stroke:"#2b8a3e","stroke-width":12},art);prep(ar);draw(tl,ar,0.9,0.3);
for(let i=0;i<7;i++)travel(art,[[400,590+(i%3)*14],[540,580+(i%3)*20],[680,590+(i%3)*14]],1.0+i*0.28,0.5,"#f59f00",10);
''')
S("s6")(r'''
const [Kw,Ac]=duo({kx:230,ax:790});pointR(Kw);face(Ac,"smirk");
const brain=P("M 360 440 Q 330 400 380 380 Q 400 340 450 355 Q 490 325 530 355 Q 580 345 595 390 Q 640 410 615 450 Q 625 490 575 498 Q 540 520 500 500 Q 460 520 425 498 Q 365 490 360 440 Z",{fill:"#ffc9de","stroke-width":8},art);prep(brain);draw(tl,brain,0.1,0.4);
const nv=P("M 760 560 Q 650 600 590 520 Q 560 500 500 520",{"stroke-width":8,stroke:"#f59f00"},art);prep(nv);draw(tl,nv,0.3,0.5);
const pts=[[760,560],[700,590],[640,590],[595,540],[555,515],[500,520]];
[0.9,1.4,1.9].forEach(t=>travel(art,pts,t,0.7));
''')
S("s7")(r'''
numCircle(190,380,3,70,0.1);
const h=heart(540,600,1.5);appear(h,0.2,1.5);
for(let i=0;i<10;i++)tl.to(h,{scale:(i%2?1.5:1.7),duration:(i<5?0.14:0.3),svgOrigin:"0 0"},0.6+i*(i<5?0.16:0.34));
const ecg=P("M 220 860 L 400 860 L 440 800 L 480 920 L 520 840 L 560 860 L 860 860",{"stroke-width":9,stroke:"#e03131"},art);prep(ecg);draw(tl,ecg,0.4,0.8);
const dn=P("M 860 520 L 860 660 M 815 620 L 860 665 L 905 620",{stroke:"#2b8a3e","stroke-width":14},art);prep(dn);draw(tl,dn,1.7,0.35);
''')
S("s8")(r'''
numCircle(180,380,4,64,0.1);
bigHead(540,700,190,"worry");
const bolts=P("M 340 520 L 300 470 L 340 460 L 300 410 M 740 520 L 790 470 L 750 460 L 800 410 M 540 480 L 520 430 L 560 425 L 540 380",{"stroke-width":9,stroke:"#e03131"},art);prep(bolts);draw(tl,bolts,0.3,0.4);
const th=E("circle",{cx:660,cy:600,r:40,fill:"none",stroke:"#e03131","stroke-width":9},art);
tl.fromTo(th,{opacity:0,scale:0.6,svgOrigin:"660 600"},{opacity:1,scale:1.2,duration:0.25,yoyo:true,repeat:9},0.5);
for(let i=0;i<14;i++)tl.to(th.parentNode,{x:(i%2?3:-3),duration:0.07},0.4+i*0.14);
tl.to(th.parentNode,{x:0,duration:0.07},2.4);
''')
S("s9")(r'''
bigHead(540,700,190,"happy");
sprk(340,520,0.3);sprk(760,520,0.45);sprk(540,430,0.6);
const tk=tick(art,800,500,50);prep(tk);draw(tl,tk,0.5,0.3);
const sg=P("M 760 760 Q 820 730 790 700 Q 850 670 900 700",{"stroke-width":7},art);prep(sg);draw(tl,sg,0.7,0.4);
''')
S("s10")(r'''
const nd=gauge();init(nd,{x:540,y:720,rotation:78,svgOrigin:"0 0"});
tl.to(nd,{rotation:-72,duration:1.2,ease:"power2.inOut"},0.5);
numCircle(130,330,5,56,0.1);
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,140,900,0.5);emote(tl,Kw,0.2,"smirk",0.3);
const Ac=Char(art,"ac",{shirt:"#ffd9a8",hair:"tuft"});place(Ac,940,900,0.5);face(Ac,"worry");emote(tl,Ac,1.6,"smirk",0.4);
const tk=tick(art,540,560,60);prep(tk);draw(tl,tk,1.9,0.3);
''')
S("s11")(r'''
const [Kw,Ac]=duo({kx:230,ax:700});pointR(Kw);face(Ac,"worry");
const c=cloudAt();const bolt=P("M 700 420 L 665 480 L 715 480 L 680 545",{stroke:"#f59f00","stroke-width":14},art);prep(bolt);draw(tl,bolt,0.2,0.2);
init(c,{svgOrigin:"700 360"});init(bolt,{svgOrigin:"700 360"});
tl.to([c,bolt],{scale:0.25,opacity:0,duration:0.7,ease:"power2.in"},0.6);
emote(tl,Ac,0.9,"smirk",0.3);
''')
S("s12")(r'''
const [Kw,Ac]=duo({kx:230,ax:700});pointR(Kw);face(Ac,"normal");
const cap=capsule(art,430,520,1.0,-20);appear(cap,0.1,1.0);
tl.to(cap,{x:690,y:540,duration:0.6,ease:"power2.inOut"},0.5);tl.to(cap,{opacity:0,duration:0.15},1.05);
emote(tl,Ac,1.1,"sleepy",0.5);tl.to(Ac.head,{rotation:24,duration:0.6},1.2);
moonAt();
[["Z",880,480,60],["Z",920,410,86],["Z",945,340,110]].forEach((z,i)=>{const t=txt(art,z[0],z[1],z[2],z[3],"#23211f","Archivo Black");tl.fromTo(t,{opacity:0,y:20},{opacity:1,y:0,duration:0.25},1.5+i*0.25);});
''')
S("s13")(r'''
const [Kw,Ac]=duo({kx:230,ax:700});shrug(Kw);face(Ac,"wide");
tl.fromTo(Ac.head,{rotation:-10},{rotation:10,duration:0.3,yoyo:true,repeat:3,ease:"sine.inOut"},0.1);
[[520,470,190],[880,470,150]].forEach((q,i)=>{const t=txt(art,"?",q[0],q[1],q[2],"#23211f","Archivo Black");tl.fromTo(t,{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.2,ease:"back.out(2)"},0.2+i*0.2);});
''')
S("s14")(r'''
const [Kw,Ac]=duo({kx:230,ax:830});pointR(Kw);face(Ac,"smirk");
const cap=capsule(art,540,520,1.9,-20);appear(cap,0.1,1.9);
sprk(330,380,0.4);sprk(760,380,0.5);sprk(540,330,0.6);
''')
S("s15")(r'''
const bag=G('<path d="M -150 -80 L 150 -80 L 180 170 Q 180 200 150 200 L -150 200 Q -180 200 -180 170 Z" fill="#ffd43b" stroke="#23211f" stroke-width="10" stroke-linejoin="round"/><path d="M -80 -80 Q -80 -190 0 -190 Q 80 -190 80 -80" fill="none" stroke="#23211f" stroke-width="12" stroke-linecap="round"/>',art);
init(bag,{x:540,y:560,scale:1.4,svgOrigin:"0 0"});appear(bag,0.1,1.4,0.3);
const ar=P("M 540 860 L 540 780 M 495 820 L 540 780 L 585 820",{stroke:"#e03131","stroke-width":14},art);prep(ar);draw(tl,ar,0.4,0.25);
tl.to(ar,{y:14,duration:0.25,yoyo:true,repeat:3},0.7);
sprk(300,420,0.4);sprk(790,430,0.5);sprk(540,300,0.6);
''')
