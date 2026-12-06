#!/usr/bin/env python3
"""Generates compositions/*.html and index.html for the VGC cortisol/magnesium stickman video (hf2).
Run from this folder: python3 build.py
Voiceover (assets/mix.wav) and product footage (assets/product.mp4) are used as supplied."""
import json, os

W, H = 1080, 1920
VO_DUR = 52.69

# ------------------------------------------------------------------ shared rig (inlined in each scene)
COMMON = r"""
const NS="http://www.w3.org/2000/svg", INK="#23211f";
function E(tag,a,p){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
function G(html,p,a){const g=E("g",a||{},p);g.innerHTML=html;return g;}
const REG=new Map();
function K(tl,target,vars,t,dur,ease){
  const r=REG.get(target)||{};REG.set(target,r);const from={},to={};
  for(const k in vars){if(k==="onUpdate")continue;from[k]=(k in r)?r[k]:gsap.getProperty(target,k);to[k]=vars[k];r[k]=vars[k];}
  to.duration=dur;to.ease=ease||"power2.out";if(vars.onUpdate)to.onUpdate=vars.onUpdate;
  tl.fromTo(target,from,to,t);
}
function init(target,vars){const r=REG.get(target)||{};REG.set(target,r);for(const k in vars)r[k]=vars[k];gsap.set(target,vars);}
function prep(els){[].concat(els).forEach(e=>{e.setAttribute("pathLength","1");gsap.set(e,{strokeDasharray:1,strokeDashoffset:1});});}
function draw(tl,els,t,dur,stag){[].concat(els).forEach((e,i)=>tl.fromTo(e,{strokeDashoffset:1},{strokeDashoffset:0,duration:dur,ease:"power1.inOut"},t+(stag||0)*i));}
function pop(tl,el,t,dur,s0){tl.fromTo(el,{opacity:0,scale:s0||0.6,transformOrigin:"50% 50%"},{opacity:1,scale:1,duration:dur||0.22,ease:"back.out(2)",transformOrigin:"50% 50%"},t);}
function P(d,a,p){return E("path",Object.assign({d:d,fill:"none",stroke:INK,"stroke-width":8,"stroke-linecap":"round","stroke-linejoin":"round"},a||{}),p);}

/* ---- stickman rig: hip at (0,0), y down. Feet at +230, head centre at -297. ---- */
const FACES={
 normal:{ry:1,px:0,py:0,ba:0,by:0,mo:0,mc:0.25,bag:0,sw:0},
 worry:{ry:1.05,px:0,py:0,ba:9,by:-2,mo:0.15,mc:-0.5,bag:0,sw:1},
 wide:{ry:1.35,px:0,py:0,ba:5,by:-12,mo:0.7,mc:0,bag:0,sw:0},
 shock:{ry:1.5,px:0,py:0,ba:6,by:-16,mo:1,mc:0,bag:0,sw:1},
 sleepy:{ry:0.12,px:0,py:2,ba:4,by:2,mo:0,mc:0.1,bag:0.6,sw:0},
 tired:{ry:0.45,px:0,py:5,ba:10,by:4,mo:0.05,mc:-0.3,bag:1,sw:0},
 sad:{ry:0.75,px:0,py:8,ba:14,by:3,mo:0,mc:-0.9,bag:0.4,sw:0},
 smirk:{ry:0.8,px:6,py:0,ba:-8,by:-3,mo:0,mc:0.9,bag:0,sw:0},
 down:{ry:0.8,px:0,py:12,ba:8,by:2,mo:0.05,mc:-0.4,bag:0.3,sw:1}
};
function applyFace(c){const f=c.f;
  c.eL.setAttribute("ry",15*f.ry);c.eR.setAttribute("ry",15*f.ry);
  [[c.pL,-28],[c.pR,28]].forEach(([p,x])=>{p.setAttribute("cx",x+f.px);p.setAttribute("cy",-8+f.py*0.8);p.setAttribute("r",Math.min(7,6+f.ry*1.2));});
  const by=-40+f.by;
  c.bL.setAttribute("d",`M -48 ${by-f.ba*0.6} L -12 ${by+f.ba*0.6}`);
  c.bR.setAttribute("d",`M 48 ${by-f.ba*0.6} L 12 ${by+f.ba*0.6}`);
  const top=36+22*f.mc, bot=top+46*f.mo;
  c.mouth.setAttribute("d",`M -26 36 Q 0 ${top} 26 36 Q 0 ${bot} -26 36 Z`);
  c.mouth.setAttribute("fill",f.mo>0.08?"#7a2f2f":"none");
  c.bagL.setAttribute("opacity",f.bag);c.bagR.setAttribute("opacity",f.bag);
  c.sweat.setAttribute("opacity",f.sw);
}
function Char(parent,id,o){
  o=o||{};const c={};
  c.pos=E("g",{id:id+"-pos"},parent);c.tilt=E("g",{},c.pos);
  const leg=(sx)=>{const o1=E("g",{transform:`translate(${sx*28},0)`},c.tilt);const g=E("g",{},o1);
    P(`M 0 0 L ${sx*6} 225`,{"stroke-width":9},g);P(`M ${sx*6} 225 L ${sx*40} 225`,{"stroke-width":10},g);return g;};
  c.legL=leg(-1);c.legR=leg(1);
  const shirt=E("path",{d:"M -52 -198 Q 0 -216 52 -198 L 60 -4 Q 0 12 -60 -4 Z",fill:o.shirt||"#fff",stroke:INK,"stroke-width":7,"stroke-linejoin":"round"},c.tilt);
  c.belly=E("ellipse",{cx:0,cy:-70,rx:60,ry:70,fill:o.shirt||"#fff",stroke:INK,"stroke-width":7,opacity:0},c.tilt);
  const arm=(sx)=>{const o1=E("g",{transform:`translate(${sx*44},-188)`},c.tilt);const u=E("g",{},o1);
    P("M 0 0 L 0 105",{"stroke-width":9},u);const j=E("g",{transform:"translate(0,105)"},u);const f=E("g",{},j);
    P("M 0 0 L 0 100",{"stroke-width":9},f);E("circle",{cx:0,cy:104,r:12,fill:"#fff",stroke:INK,"stroke-width":6},f);return {u:u,f:f};};
  const aL=arm(-1),aR=arm(1);c.armLU=aL.u;c.armLF=aL.f;c.armRU=aR.u;c.armRF=aR.f;
  const hp=E("g",{transform:"translate(0,-297)"},c.tilt);c.head=E("g",{},hp);
  E("circle",{cx:0,cy:0,r:80,fill:"#fff",stroke:INK,"stroke-width":9},c.head);
  if(o.hair==="tuft"){P("M -12 -80 Q -22 -118 -4 -124",{"stroke-width":8},c.head);P("M 8 -80 Q 6 -122 26 -122",{"stroke-width":8},c.head);P("M 26 -72 Q 40 -104 54 -96",{"stroke-width":8},c.head);}
  if(o.hair==="cap"){E("path",{d:"M -76 -22 Q -70 -96 0 -98 Q 70 -96 76 -22 Z",fill:"#3b6fd8",stroke:INK,"stroke-width":8,"stroke-linejoin":"round"},c.head);P("M 70 -26 L 124 -16",{"stroke-width":12},c.head);}
  c.bagL=P("M -44 12 Q -28 26 -12 12",{"stroke-width":4,opacity:0},c.head);c.bagR=P("M 12 12 Q 28 26 44 12",{"stroke-width":4,opacity:0},c.head);
  c.eL=E("ellipse",{cx:-28,cy:-8,rx:15,ry:15,fill:"#fff",stroke:INK,"stroke-width":5},c.head);
  c.eR=E("ellipse",{cx:28,cy:-8,rx:15,ry:15,fill:"#fff",stroke:INK,"stroke-width":5},c.head);
  c.pL=E("circle",{cx:-28,cy:-8,r:7,fill:INK},c.head);c.pR=E("circle",{cx:28,cy:-8,r:7,fill:INK},c.head);
  c.bL=P("M -48 -40 L -12 -40",{"stroke-width":6},c.head);c.bR=P("M 48 -40 L 12 -40",{"stroke-width":6},c.head);
  c.mouth=E("path",{d:"",fill:"none",stroke:INK,"stroke-width":6,"stroke-linejoin":"round","stroke-linecap":"round"},c.head);
  c.sweat=E("path",{d:"M 66 -52 Q 80 -26 66 -18 Q 52 -26 66 -52 Z",fill:"#9fd8ff",stroke:INK,"stroke-width":4,opacity:0},c.head);
  c.f=Object.assign({},FACES.normal);applyFace(c);
  [c.legL,c.legR,c.armLU,c.armLF,c.armRU,c.armRF,c.head,c.tilt].forEach(g=>init(g,{rotation:0,svgOrigin:"0 0"}));
  return c;
}
function emote(tl,c,t,name,dur){
  const to=FACES[name];const from=Object.assign({},REG.get(c.f)||c.f);
  const r=REG.get(c.f)||{};REG.set(c.f,r);
  const a={},b={};for(const k in to){a[k]=(k in r)?r[k]:c.f[k];b[k]=to[k];r[k]=to[k];}
  b.duration=dur||0.25;b.ease="power2.out";b.onUpdate=()=>applyFace(c);
  tl.fromTo(c.f,a,b,t);
}
function limb(tl,g,deg,t,dur,ease){K(tl,g,{rotation:deg},t,dur||0.3,ease||"power2.out");}
function place(c,x,y,s){init(c.pos,{x:x,y:y,scale:s||0.9,svgOrigin:"0 0"});}
function label(parent,txt,x,y,color,size){const t=E("text",{x:x,y:y,"text-anchor":"middle","font-family":"Nunito","font-weight":900,"font-size":size||34,fill:color||INK},parent);t.textContent=txt;return t;}
function tagFor(c,txt,parent){}
function wobble(tl,turbId,dur){const n=Math.ceil(dur*12);for(let i=0;i<n;i++)tl.set("#"+turbId,{attr:{seed:(i%7)+1}},i/12);}
function floor(parent){const f=P("M 70 1000 Q 400 990 700 1002 T 1010 996",{"stroke-width":6,opacity:0.85},parent);prep(f);return f;}
function sparkle(parent,x,y){return P(`M ${x-18} ${y} L ${x+18} ${y} M ${x} ${y-18} L ${x} ${y+18}`,{"stroke-width":5},parent);}
"""

SCENE_CSS = """
#root{position:absolute;inset:0;overflow:hidden;background:#fbfbf8;}
#root svg{position:absolute;left:0;top:0;width:1080px;height:1920px;}
.grain{position:absolute;inset:0;opacity:.5;background-image:radial-gradient(rgba(0,0,0,.05) 1px,transparent 1.2px);background-size:7px 7px;}
"""

def scene(sid, dur, body):
    return f"""<template>
<style>{SCENE_CSS}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
  <div class="grain"></div>
  <svg id="{sid}-svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
    <defs><filter id="{sid}-wob" x="-4%" y="-4%" width="108%" height="108%"><feTurbulence id="{sid}-turb" type="fractalNoise" baseFrequency="0.013" numOctaves="2" seed="1" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter></defs>
    <g id="{sid}-cam"><g id="{sid}-art" filter="url(#{sid}-wob)"></g></g>
  </svg>
</div>
<script>
{COMMON}
const DUR={dur};
const tl=gsap.timeline({{paused:true}});
const art=document.getElementById("{sid}-art");
init(document.getElementById("{sid}-cam"),{{scale:1,svgOrigin:"540 760"}});
tl.fromTo("#{sid}-cam",{{scale:1}},{{scale:1.07,duration:DUR,ease:"none"}},0);
wobble(tl,"{sid}-turb",DUR);
{body}
window.__timelines["{sid}"]=tl;
</script>
</template>
"""


# ---- extra helpers for hf2 (appended to the rig)
COMMON += r"""
function duo(o){o=o||{};const fl=floor(art);draw(tl,fl,0,0.3);
 const K=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"}),A=Char(art,"ac",{shirt:"#ffd9a8",hair:"tuft"});
 place(K,o.kx||230,o.ky||770,o.ks||0.9);place(A,o.ax||820,o.ay||770,o.as||0.9);return [K,A];}
function pointR(K,t){t=t||0.2;init(K.armRU,{rotation:-82});init(K.armRF,{rotation:-4});emote(tl,K,0.1,"smirk",0.25);limb(tl,K.armRU,-96,t,0.2);limb(tl,K.armRU,-82,t+0.2,0.2);}
function shrug(K){init(K.armLU,{rotation:70});init(K.armLF,{rotation:-80});init(K.armRU,{rotation:-70});init(K.armRF,{rotation:80});emote(tl,K,0.1,"smirk",0.2);}
function face(c,n){init(c.f,FACES[n]);applyFace(c);REG.set(c.f,Object.assign({},FACES[n]));}
function capsule(p,x,y,s,rot){const g=G('<path d="M -90 0 A 45 45 0 0 1 -45 -45 L 0 -45 L 0 45 L -45 45 A 45 45 0 0 1 -90 0 Z" fill="#69db7c" stroke="#23211f" stroke-width="8" stroke-linejoin="round"/><path d="M 0 -45 L 45 -45 A 45 45 0 0 1 45 45 L 0 45 Z" fill="#fff" stroke="#23211f" stroke-width="8" stroke-linejoin="round"/>',p,{});init(g,{x:x,y:y,scale:s,rotation:rot||0,svgOrigin:"0 0"});return g;}
function appear(g,t,s,d){init(g,{opacity:0});tl.fromTo(g,{opacity:0,scale:s*0.3},{opacity:1,scale:s,duration:d||0.3,ease:"back.out(2)"},t);}
function xmark(p,x,y,r){return P(`M ${x-r} ${y-r} L ${x+r} ${y+r} M ${x+r} ${y-r} L ${x-r} ${y+r}`,{stroke:"#e03131","stroke-width":16},p);}
function tick(p,x,y,r){return P(`M ${x-r} ${y} L ${x-r*0.25} ${y+r*0.85} L ${x+r*1.15} ${y-r}`,{stroke:"#2b8a3e","stroke-width":16},p);}
function txt(p,s,x,y,sz,col,font){const t=label(p,s,x,y,col||INK,sz);if(font){t.setAttribute("font-family",font);t.setAttribute("font-weight",400);}gsap.set(t,{opacity:0});return t;}
function fadeIn(el,t,d){tl.fromTo(el,{opacity:0},{opacity:1,duration:d||0.25},t);}
function badge(t){const b=txt(art,"KORTISOL TINGGI",540,400,64,"#e03131","Archivo Black");fadeIn(b,t||0.25);return b;}
function lolly(p,x,y,s,col){const g=G('<circle r="46" fill="'+(col||"#ffa8cc")+'" stroke="#23211f" stroke-width="8"/><path d="M -24 -8 Q 0 -34 24 -8 M -28 14 Q 0 -14 28 14" stroke="#fff" stroke-width="7" fill="none"/><path d="M 0 46 L 0 130" stroke="#23211f" stroke-width="9" stroke-linecap="round"/>',p,{});init(g,{x:x,y:y,scale:s,svgOrigin:"0 0"});return g;}
function candy(p,x,y,s){const g=G('<ellipse rx="52" ry="34" fill="#ffd43b" stroke="#23211f" stroke-width="8"/><path d="M -52 0 L -92 -26 L -92 26 Z M 52 0 L 92 -26 L 92 26 Z" fill="#ffd43b" stroke="#23211f" stroke-width="7" stroke-linejoin="round"/>',p,{});init(g,{x:x,y:y,scale:s,svgOrigin:"0 0"});return g;}
function sprk(x,y,t){const s=sparkle(art,x,y);prep(s);draw(tl,s,t,0.25);return s;}
function gauge(){
 const gz=[["M 250 720 A 290 290 0 0 1 395 469","#69db7c"],["M 395 469 A 290 290 0 0 1 685 469","#ffd43b"],["M 685 469 A 290 290 0 0 1 830 720","#ff6b6b"]];
 const arcs=gz.map(([d,c])=>P(d,{stroke:c,"stroke-width":64,"stroke-linecap":"butt"},art));
 const arcO=P("M 218 720 A 322 322 0 0 1 862 720",{"stroke-width":8},art);const arcI=P("M 282 720 A 258 258 0 0 1 798 720",{"stroke-width":8},art);
 prep(arcs);prep([arcO,arcI]);draw(tl,arcs,0.05,0.5,0.06);draw(tl,[arcO,arcI],0.05,0.5);
 const lb=txt(art,"KORTISOL",540,360,78,"#23211f","Archivo Black");fadeIn(lb,0.1,0.25);
 const nd=G('<path d="M -14 0 L 0 -250 L 14 0 Z" fill="#23211f" stroke="#23211f" stroke-width="6" stroke-linejoin="round"/><circle r="30" fill="#fff" stroke="#23211f" stroke-width="9"/>',art,{});
 return nd;}
"""

SC = []   # (id, start, end, body)
def add(sid, a, b, body):
    SC.append((sid, a, b, body))

B = [0, 1.86, 3.44, 5.2, 7.14, 9.4, 10.74, 12.78, 14.44, 17.14, 19.54, 20.52, 22.28, 23.38, 25.06, 27.36,
     29.14, 31.38, 33.2, 35.62, 38.4, 41.1, 42.46, 44.34]
PROD_START, VO_END = 44.34, 52.69

# 1 Ini tanda kortisol tinggi -> lemak perut buncit (lipatan lemak, perut tergantung)
add("s1", B[0], B[1], r'''
const [Kw,Ac]=duo();pointR(Kw);face(Ac,"worry");
const bg=E("g",{},Ac.tilt);bg.appendChild(Ac.belly);
[["M -48 -98 Q 0 -80 48 -98"],["M -56 -66 Q 0 -46 56 -66"],["M -52 -34 Q 0 -16 52 -34"]].forEach(d=>P(d[0],{"stroke-width":4},bg));
E("circle",{cx:0,cy:-18,r:5,fill:"none",stroke:INK,"stroke-width":3},bg);
gsap.set(Ac.belly,{opacity:1});init(bg,{scale:0.4,opacity:0,svgOrigin:"0 -70"});
tl.fromTo(bg,{scale:0.4,opacity:0},{scale:1.9,opacity:1,duration:0.5,ease:"back.out(2)"},0.15);
for(let i=0;i<5;i++)tl.to(bg,{scale:1.9+(i%2?0.07:-0.05),duration:0.07},0.7+i*0.08);
tl.to(bg,{scale:1.9,duration:0.07},1.15);
const ring=P("M 820 540 Q 990 560 995 710 Q 990 870 820 880 Q 650 870 645 710 Q 650 560 820 540",{stroke:"#e03131","stroke-width":9},art);prep(ring);draw(tl,ring,0.5,0.4);
const wb=P("M 975 660 Q 1000 710 975 760 M 665 660 Q 640 710 665 760",{"stroke-width":6},art);prep(wb);draw(tl,wb,0.9,0.25);
badge(0.2);
const up=P("M 540 450 L 540 530 M 505 490 L 540 450 L 575 490",{stroke:"#e03131","stroke-width":11},art);prep(up);draw(tl,up,0.7,0.3);
''')

# 2 Yang ini pun kortisol tinggi -> dagu berlapis
add("s2", B[1], B[2], r'''
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,170,930,0.6);pointR(Kw,0.3);
const head=E("circle",{cx:620,cy:640,r:190,fill:"#fff",stroke:INK,"stroke-width":10},art);
[[560,600],[680,600]].forEach(p=>{E("ellipse",{cx:p[0],cy:p[1],rx:26,ry:30,fill:"#fff",stroke:INK,"stroke-width":6},art);E("circle",{cx:p[0]+4,cy:p[1]+4,r:10,fill:INK},art);});
P("M 525 545 L 590 560 M 715 545 L 650 560",{"stroke-width":7},art);
const sac1=P("M 486 775 Q 620 835 754 775 Q 805 905 620 920 Q 435 905 486 775 Z",{fill:"#fff","stroke-width":9},art);
const sac2=P("M 505 885 Q 620 935 735 885 Q 745 990 620 990 Q 495 990 505 885 Z",{fill:"#fff","stroke-width":9},art);
const mouth=P("M 570 700 Q 620 740 670 700",{"stroke-width":7},art);
const f1=P("M 480 860 Q 620 905 760 860",{"stroke-width":5},art),f2=P("M 540 940 Q 620 975 700 940",{"stroke-width":5},art);
prep([head]);draw(tl,head,0.0,0.35);
[sac1,sac2,f1,f2].forEach(e=>tl.fromTo(e,{opacity:0},{opacity:1,duration:0.2},0.35));
for(let i=0;i<6;i++)tl.to([sac1,sac2,f1,f2],{y:(i%2?4:10),duration:0.08},0.7+i*0.09);
tl.to([sac1,sac2,f1,f2],{y:0,duration:0.08},1.3);
const ring=P("M 430 880 Q 430 760 620 750 Q 810 760 810 880 Q 810 1005 620 1010 Q 430 1005 430 880",{stroke:"#e03131","stroke-width":9},art);prep(ring);draw(tl,ring,0.6,0.4);
badge(0.2);
''')

# 3 Ini pun ada kortisol tinggi -> lemak belakang tengkuk (profil, bonjol di tengkuk)
add("s3", B[2], B[3], r'''
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,170,930,0.6);pointR(Kw,0.3);
P("M 520 730 Q 560 690 640 690 Q 800 690 830 790 L 850 960 L 560 960 Q 520 850 520 730 Z",{fill:"#ffd9a8","stroke-width":9},art);
E("circle",{cx:560,cy:540,r:100,fill:"#fff",stroke:INK,"stroke-width":9},art);
E("circle",{cx:520,cy:520,r:9,fill:INK},art);
P("M 463 545 L 438 566 L 463 578",{"stroke-width":7},art);P("M 492 592 Q 520 604 548 588",{"stroke-width":7},art);P("M 500 495 L 540 505",{"stroke-width":6},art);
P("M 545 640 L 565 700",{"stroke-width":8},art);
const hump=P("M 640 590 Q 700 550 760 600 Q 840 670 795 745 Q 720 775 640 705 Z",{fill:"#fff","stroke-width":9},art);
const hf1=P("M 680 650 Q 730 672 782 650",{"stroke-width":5},art),hf2=P("M 668 705 Q 730 728 785 705",{"stroke-width":5},art);
[hump,hf1,hf2].forEach(e=>tl.fromTo(e,{opacity:0,scale:0.6,svgOrigin:"720 670"},{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"},0.2));
for(let i=0;i<6;i++)tl.to([hump,hf1,hf2],{scale:(i%2?1.04:0.97),svgOrigin:"720 670",duration:0.08},0.7+i*0.09);
tl.to([hump,hf1,hf2],{scale:1,svgOrigin:"720 670",duration:0.08},1.3);
const ring=P("M 610 560 Q 720 510 840 600 Q 890 700 815 790 Q 700 830 610 740 Q 570 650 610 560",{stroke:"#e03131","stroke-width":9},art);prep(ring);draw(tl,ring,0.5,0.4);
const ar=P("M 930 540 L 860 600 M 860 600 L 880 568 M 860 600 L 894 604",{stroke:"#e03131","stroke-width":11},art);prep(ar);draw(tl,ar,0.8,0.3);
badge(0.2);
''')

# 4 Yang ini pun sama -> mengidam manis
add("s4", B[3], B[4], r'''
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,170,930,0.6);pointR(Kw,0.3);
const lips=P("M 380 640 Q 500 520 620 570 Q 740 520 860 640 Q 740 800 620 800 Q 500 800 380 640 Z",{fill:"#ff8fa3","stroke-width":10},art);prep(lips);draw(tl,lips,0.05,0.4);
const inner=P("M 420 650 Q 620 730 820 650 Q 740 770 620 770 Q 500 770 420 650 Z",{fill:"#7a2f2f","stroke-width":6},art);
const tongue=P("M 560 760 Q 620 700 680 760 Q 620 810 560 760 Z",{fill:"#ff6b6b","stroke-width":6},art);
const drool=P("M 800 700 Q 830 760 810 790 Q 785 790 790 750 Z",{fill:"#9fd8ff","stroke-width":5},art);
gsap.set([inner,tongue,drool],{opacity:0});tl.to([inner,tongue],{opacity:1,duration:0.15},0.35);
tl.fromTo(drool,{opacity:0,y:-10},{opacity:1,y:30,duration:0.7,ease:"power1.in"},0.6);
const lol=lolly(art,300,480,1,"#ffa8cc");tl.fromTo(lol,{opacity:0,x:260,y:440},{opacity:1,x:480,y:540,duration:0.7,ease:"power2.in"},0.2);
badge(0.2);
''')

# 5 Sebab tu kita kena ambil magnesium
add("s5", B[4], B[5], r'''
const [Kw,Ac]=duo({kx:230,ax:830});pointR(Kw);face(Ac,"smirk");
const cap=capsule(art,540,520,1.7,-20);appear(cap,0.25,1.7);
const mg=txt(art,"MAGNESIUM",540,350,76,"#2b8a3e","Archivo Black");fadeIn(mg,0.5);
tl.fromTo(Ac.head,{rotation:0},{rotation:10,duration:0.18,yoyo:true,repeat:3},1.0);
sprk(300,380,0.7);sprk(800,400,0.9);
''')

# 6 Kat mana magnesium tu?
add("s6", B[5], B[6], r'''
const [Kw,Ac]=duo({kx:230,ax:700});face(Ac,"worry");shrug(Kw);
init(Ac.armRU,{rotation:-150});init(Ac.armRF,{rotation:30});
tl.fromTo(Ac.head,{rotation:-12},{rotation:12,duration:0.3,yoyo:true,repeat:3,ease:"sine.inOut"},0.1);
[[520,470],[880,470],[700,360]].forEach((q,i)=>{const t=txt(art,"?",q[0],q[1],200,"#23211f","Archivo Black");tl.fromTo(t,{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.2,ease:"back.out(2)"},0.15+i*0.15);});
''')

# 7 Dia bantu kawal kortisol dengan baik -> jarum turun
add("s7", B[6], B[7], r'''
const nd=gauge();init(nd,{x:540,y:720,rotation:78,svgOrigin:"0 0"});
tl.to(nd,{rotation:-72,duration:1.0,ease:"power2.inOut"},0.4);
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,140,900,0.5);emote(tl,Kw,0.2,"smirk",0.3);
const Ac=Char(art,"ac",{shirt:"#ffd9a8",hair:"tuft"});place(Ac,940,900,0.5);face(Ac,"worry");emote(tl,Ac,1.2,"smirk",0.4);
const tk=tick(art,540,560,60);prep(tk);draw(tl,tk,1.5,0.3);
''')

# 8 Sebab tu korang tak nampak kesan ni
add("s8", B[7], B[8], r'''
const [Kw,Ac]=duo({kx:230,ax:700});face(Ac,"wide");shrug(Kw);
init(Ac.armRU,{rotation:-165});init(Ac.armRF,{rotation:50});
tl.fromTo(Ac.armRF,{rotation:50},{rotation:78,duration:0.2,yoyo:true,repeat:5},0.2);
[[540,430,190],[880,470,150]].forEach((q,i)=>{const t=txt(art,"?",q[0],q[1],q[2],"#23211f","Archivo Black");tl.fromTo(t,{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.2,ease:"back.out(2)"},0.2+i*0.2);});
''')

# 9 Walaupun dah potong gula, korang tetap boleh pakai benda ni
add("s9", B[8], B[9], r'''
const [Kw,Ac]=duo();pointR(Kw);face(Ac,"smirk");
init(Ac.armRU,{rotation:-150});init(Ac.armRF,{rotation:20});
const cube=G('<path d="M -60 -40 L 0 -70 L 60 -40 L 60 30 L 0 60 L -60 30 Z M -60 -40 L 0 -10 L 60 -40 M 0 -10 L 0 60" fill="#fff" stroke="#23211f" stroke-width="8" stroke-linejoin="round"/>',art);
init(cube,{x:490,y:400,scale:1.2,svgOrigin:"0 0"});appear(cube,0.15,1.2);
const xm=xmark(art,490,400,70);prep(xm);draw(tl,xm,0.7,0.3);
const cap=capsule(art,740,400,1.3,-15);appear(cap,1.5,1.4);
const tk=tick(art,910,440,40);prep(tk);draw(tl,tk,1.9,0.3);
''')

# 10 Sebenarnya stres korang dah terlalu kronik
add("s10", B[9], B[10], r'''
const [Kw,Ac]=duo({kx:230,ax:700});pointR(Kw);face(Ac,"sad");
const cloud=P("M 540 390 Q 520 320 590 315 Q 620 270 690 290 Q 760 260 800 320 Q 880 330 860 395 Q 850 420 800 415 L 600 420 Q 540 425 540 390 Z",{fill:"#adb5bd","stroke-width":9},art);prep(cloud);draw(tl,cloud,0.1,0.4);
const bolt=P("M 700 420 L 665 480 L 715 480 L 680 545",{stroke:"#f59f00","stroke-width":14},art);prep(bolt);draw(tl,bolt,0.6,0.2);
tl.set(Ac.sweat,{opacity:1},0.5);
for(let i=0;i<14;i++)tl.to(Ac.pos,{x:700+(i%2?8:-8),duration:0.06},0.5+i*0.09);
tl.to(Ac.pos,{x:700,duration:0.06},1.8);
''')

# 11 Tidur pun lambat
add("s11", B[10], B[11], r'''
const bed=G('<rect x="90" y="800" width="900" height="70" rx="14" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="90" y="870" width="900" height="110" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="100" y="720" width="190" height="86" rx="40" fill="#fff" stroke="#23211f" stroke-width="9"/>',art);
const bp=[...bed.querySelectorAll("rect")];prep(bp);draw(tl,bp,0,0.25,0.04);
const Ac=Char(art,"ac",{shirt:"#ffd9a8",hair:"tuft"});place(Ac,640,770,0.9);
init(Ac.tilt,{rotation:-90});init(Ac.head,{rotation:90});init(Ac.armLU,{rotation:20});init(Ac.armRU,{rotation:-20});emote(tl,Ac,0.1,"wide",0.2);
const moon=P("M 330 430 A 120 120 0 1 0 430 600 A 95 95 0 1 1 330 430 Z",{fill:"#ffe28a","stroke-width":9},art);prep(moon);draw(tl,moon,0.1,0.3);
const clk=G('<circle r="130" fill="#fff" stroke="#23211f" stroke-width="9"/><path d="M 0 -105 L 0 -88 M 105 0 L 88 0 M 0 105 L 0 88 M -105 0 L -88 0" stroke="#23211f" stroke-width="8" stroke-linecap="round"/>',art,{transform:"translate(770,520)"});
const h1=P("M 0 0 L 0 -80",{"stroke-width":9},clk),h2=P("M 0 0 L 52 0",{"stroke-width":11},clk);
init(h1,{rotation:0,svgOrigin:"0 0"});init(h2,{rotation:0,svgOrigin:"0 0"});
tl.to(h1,{rotation:360,duration:0.9,ease:"none"},0.1);tl.to(h2,{rotation:30,duration:0.9,ease:"none"},0.1);
''')

# 12 Tak dapat lepaskan stres betul-betul
add("s12", B[11], B[12], r'''
const [Kw,Ac]=duo({kx:230,ax:700});face(Ac,"sad");shrug(Kw);
const sc=P("M 560 420 C 500 330 700 290 740 370 C 790 450 600 470 580 380 C 570 320 760 300 820 380 C 850 430 760 470 660 420 C 590 380 620 330 700 350",{"stroke-width":10,stroke:"#c92a2a"},art);prep(sc);draw(tl,sc,0.1,0.8);
init(Ac.armLU,{rotation:150});init(Ac.armRU,{rotation:-150});
tl.fromTo(Ac.armLU,{rotation:150},{rotation:130,duration:0.2,yoyo:true,repeat:5},0.3);
tl.fromTo(Ac.armRU,{rotation:-150},{rotation:-130,duration:0.2,yoyo:true,repeat:5},0.3);
''')

# 13 Ambil magnesium
add("s13", B[12], B[13], r'''
const [Kw,Ac]=duo();pointR(Kw);face(Ac,"smirk");
const cap=capsule(art,560,520,1.8,-25);appear(cap,0.1,1.8,0.3);
sprk(330,380,0.4);sprk(800,400,0.5);sprk(560,330,0.6);
''')

# 14 Tapi jangan salah pilih magnesium
add("s14", B[13], B[14], r'''
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,170,930,0.6);emote(tl,Kw,0.1,"worry",0.2);
init(Kw.armRU,{rotation:-100});init(Kw.armRF,{rotation:-4});
tl.fromTo(Kw.armRU,{rotation:-100},{rotation:-70,duration:0.18,yoyo:true,repeat:5},0.3);
function bottle(x,col){const g=G('<rect x="-50" y="-60" width="100" height="130" rx="18" fill="'+col+'" stroke="#23211f" stroke-width="8"/><rect x="-38" y="-100" width="76" height="40" rx="10" fill="#fff" stroke="#23211f" stroke-width="8"/><rect x="-32" y="-30" width="64" height="60" rx="8" fill="#fff" stroke="#23211f" stroke-width="5"/>',art);init(g,{x:x,y:600,scale:1.3,svgOrigin:"0 0"});return g;}
[[400,"#ffa8a8"],[620,"#ffe066"],[840,"#a5d8ff"]].forEach((b,i)=>{appear(bottle(b[0],b[1]),0.1+i*0.15,1.3);});
const x1=xmark(art,400,600,70),x3=xmark(art,840,600,70);prep([x1,x3]);draw(tl,x1,0.9,0.25);draw(tl,x3,1.1,0.25);
''')

# 15 Ambil jenis glisinat atau bisglisinat
add("s15", B[14], B[15], r'''
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,150,930,0.55);pointR(Kw,0.3);
const cap=capsule(art,540,470,1.6,-15);appear(cap,0.1,1.6);
const t1=txt(art,"GLISINAT",500,720,74,"#23211f","Archivo Black"),t2=txt(art,"BISGLISINAT",500,830,74,"#23211f","Archivo Black");
fadeIn(t1,0.5);fadeIn(t2,1.2);
const k1=tick(art,810,700,40),k2=tick(art,850,810,40);prep([k1,k2]);draw(tl,k1,0.9,0.25);draw(tl,k2,1.6,0.25);
''')

# 16 Sebab jenis ni sangat senang diserap
add("s16", B[15], B[16], r'''
const glow=E("circle",{cx:760,cy:650,r:140,fill:"#b2f2bb",opacity:0},art);
const [Kw,Ac]=duo({kx:200,ax:760});pointR(Kw);face(Ac,"smirk");
const cap=capsule(art,450,450,1.4,-20);appear(cap,0.1,1.5);
const arr=P("M 540 520 Q 620 560 690 650 M 690 650 L 650 642 M 690 650 L 692 606",{stroke:"#2b8a3e","stroke-width":12},art);prep(arr);draw(tl,arr,0.5,0.4);
tl.fromTo(glow,{opacity:0},{opacity:0.75,duration:0.4},0.9);
tl.fromTo(glow,{scale:1,svgOrigin:"760 650"},{scale:1.15,duration:0.3,yoyo:true,repeat:3},1.0);
sprk(900,500,1.0);sprk(640,560,1.2);sprk(880,780,1.3);
''')

# 17 Penyerapan dia enam kali ganda lebih baik
add("s17", B[16], B[17], r'''
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,140,920,0.6);pointR(Kw,0.3);
const base=P("M 220 900 L 860 900",{"stroke-width":9},art);prep(base);draw(tl,base,0,0.3);
E("rect",{x:300,y:820,width:160,height:80,fill:"#ced4da",stroke:INK,"stroke-width":8,rx:6},art);
const bar2=E("rect",{x:580,y:420,width:160,height:480,fill:"#69db7c",stroke:INK,"stroke-width":8,rx:6},art);
init(bar2,{scaleY:0.02,svgOrigin:"660 900"});tl.to(bar2,{scaleY:1,duration:0.7,ease:"power2.out"},0.6);
const l1=txt(art,"1X",380,785,80,"#868e96","Archivo Black"),l2=txt(art,"6X",660,380,110,"#2b8a3e","Archivo Black");
fadeIn(l1,0.3);fadeIn(l2,1.1);
sprk(800,470,1.3);
''')

# 18 Dia bantu kurangkan rasa nak makan manis
add("s18", B[17], B[18], r'''
const [Kw,Ac]=duo({kx:850,ax:250});face(Ac,"sad");emote(tl,Kw,0.1,"smirk",0.2);
init(Ac.armRU,{rotation:-82});init(Ac.armRF,{rotation:-4});
tl.fromTo(Ac.head,{rotation:-14},{rotation:14,duration:0.2,yoyo:true,repeat:5},0.3);
const cake=G('<path d="M -70 40 L 0 -60 L 70 40 Z" fill="#ffe3e3" stroke="#23211f" stroke-width="8" stroke-linejoin="round"/><path d="M -70 40 L 70 40 L 70 70 L -70 70 Z" fill="#ffd8a8" stroke="#23211f" stroke-width="8"/><circle cx="0" cy="-70" r="14" fill="#e03131" stroke="#23211f" stroke-width="6"/>',art);
init(cake,{x:560,y:560,scale:1.8,svgOrigin:"0 0"});appear(cake,0.1,1.8);
tl.to(cake,{x:740,scale:0.8,duration:0.8,ease:"power2.in"},0.7);
const xm=xmark(art,560,540,90);prep(xm);draw(tl,xm,0.6,0.3);
''')

# 19 Sebab tu kita boleh nampak kesan ni lebih mudah
add("s19", B[18], B[19], r'''
const [Kw,Ac]=duo({kx:230,ax:760});pointR(Kw);face(Ac,"worry");
init(Ac.belly,{opacity:1,scale:1.4,svgOrigin:"0 -70"});
tl.to(Ac.belly,{scale:0.35,duration:0.8,ease:"power2.inOut"},0.4);
emote(tl,Ac,1.0,"smirk",0.3);init(Ac.armRU,{rotation:-150});
const tk=tick(art,540,440,60);prep(tk);draw(tl,tk,1.3,0.3);
sprk(620,560,1.4);sprk(900,520,1.5);sprk(420,700,1.6);
''')

# 20 Magnesium pun bantu kita rasa kurang mengidam benda manis
add("s20", B[19], B[20], r'''
const [Kw,Ac]=duo({kx:230,ax:820});pointR(Kw);face(Ac,"smirk");
const bub=P("M 380 400 Q 380 310 500 310 Q 560 270 640 310 Q 760 310 760 400 Q 760 490 640 490 Q 560 520 500 490 Q 380 490 380 400 Z",{fill:"#fff","stroke-width":8},art);prep(bub);draw(tl,bub,0.1,0.4);
[[790,455,10],[768,490,15]].forEach((d,i)=>{const c=E("circle",{cx:d[0],cy:d[1],r:d[2],fill:"#fff",stroke:INK,"stroke-width":6},art);tl.fromTo(c,{opacity:0},{opacity:1,duration:0.15},0.3+i*0.1);});
const lo=lolly(art,500,380,0.6,"#ffa8cc"),cd=candy(art,650,400,0.7);
fadeIn(lo,0.6);fadeIn(cd,0.7);
const xm=xmark(art,575,400,110);prep(xm);draw(tl,xm,1.5,0.3);
''')

# 21 Sebab tu korang ambil apa pun tapi tak menjadi
add("s21", B[20], B[21], r'''
const [Kw,Ac]=duo({kx:230,ax:700});face(Ac,"worry");shrug(Kw);
init(Ac.belly,{opacity:1,scale:1.35,svgOrigin:"0 -70"});
init(Ac.armLU,{rotation:70});init(Ac.armLF,{rotation:-80});init(Ac.armRU,{rotation:-70});init(Ac.armRF,{rotation:80});
[[430,965,-20],[520,990,10],[600,985,-8],[820,985,15],[930,960,-25],[560,935,30]].forEach((c,i)=>{appear(capsule(art,c[0],c[1],0.5,c[2]),0.2+i*0.2,0.5,0.25);});
const t=txt(art,"?",880,470,170,"#23211f","Archivo Black");tl.fromTo(t,{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.2,ease:"back.out(2)"},1.4);
''')

# 22 Jadi ambil magnesium
add("s22", B[21], B[22], r'''
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,380,760,1.0);pointR(Kw);
const fl=floor(art);draw(tl,fl,0,0.3);
const cap=capsule(art,760,520,1.7,-20);appear(cap,0.15,1.8);
sprk(640,380,0.5);sprk(900,420,0.6);
''')

# 23 Memang dia lebih mahal dari jenama lain
add("s23", B[22], B[23], r'''
const [Kw,Ac]=duo({kx:230,ax:820});face(Ac,"worry");shrug(Kw);
const tag=P("M 360 540 L 520 440 L 720 600 L 600 740 Z",{fill:"#ffe066","stroke-width":9},art);prep(tag);draw(tl,tag,0.1,0.4);
E("circle",{cx:520,cy:500,r:14,fill:"#fbfbf8",stroke:INK,"stroke-width":6},art);
const rm=txt(art,"RM",560,620,90,"#23211f","Archivo Black");fadeIn(rm,0.5);
const up=P("M 560 400 L 560 310 M 520 350 L 560 310 L 600 350",{stroke:"#e03131","stroke-width":12},art);prep(up);draw(tl,up,0.8,0.3);
tl.set(Ac.sweat,{opacity:1},0.6);
''')

# ------------------------------------------------------------------ captions
words = json.load(open("assets/words.json"))
FIX = {"glycinate": "glisinat", "bisglycinate": "bisglisinat", "6": "enam", "60": "enam puluh", "30": "tiga puluh", "90": "sembilan puluh"}
toks = []
newsent = True
for i, w in enumerate(words):
    raw = w["w"]
    glue = raw.startswith("-")
    t = raw.strip("-").replace(",", "").replace(".", "").replace("?", "")
    t = FIX.get(t.lower(), t.lower())
    if newsent and not glue:
        t = t[:1].upper() + t[1:]
    newsent = raw.endswith((".", "?"))
    toks.append({"t": t, "s": w["s"], "e": w["e"], "glue": glue, "comma": raw.endswith((",", ".", "?")), "i": i})
groups, cur = [], []
for i, k in enumerate(toks):
    cur.append(k)
    nxt = toks[i + 1] if i + 1 < len(toks) else None
    gap = (nxt["s"] - k["e"]) if nxt else 9
    if nxt is None or len(cur) >= 4 or k["comma"] or gap >= 0.3 or (len(cur) >= 3 and gap >= 0.15):
        groups.append(cur); cur = []
EMPH = {"kortisol", "tinggi", "magnesium", "glisinat", "bisglisinat", "enam", "kronik", "manis", "mahal", "mengidam"}
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    start = max(0.05, g[0]["s"] - 0.03)
    nstart = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else VO_DUR
    end = min(nstart - 0.02, g[-1]["e"] + 0.18)
    end = max(end, g[-1]["e"])
    sp = []
    for wi, k in enumerate(g):
        base = k["t"].lower()
        cls = "w emph" if any(e in base for e in EMPH) else "w"
        sp.append(f'<span id="c{gi}w{wi}" class="{cls}{" glue" if k["glue"] else ""}">{k["t"]}</span>')
    topcls = " top" if g[0]["s"] >= PROD_START - 0.05 else ""
    cap_html.append(f'<div id="cg{gi}" class="cg clip{topcls}" data-start="{start:.2f}" data-duration="{end-start:.2f}" data-track-index="1"><div id="cgi{gi}" class="gi">{"".join(sp)}</div></div>')
    for wi, k in enumerate(g):
        cap_js.append(f'tl.fromTo("#c{gi}w{wi}",{{opacity:0,scale:0.6,y:14}},{{opacity:1,scale:1,y:0,duration:0.13,ease:"back.out(2.2)"}},{k["s"]:.2f});')
    cap_js.append(f'tl.to("#cgi{gi}",{{opacity:0,duration:0.1,ease:"power2.in"}},{end-0.1:.2f});tl.set("#cgi{gi}",{{opacity:0,visibility:"hidden"}},{end:.2f});')

CAP_CSS = """#root{position:absolute;inset:0;}
.cg{position:absolute;left:150px;width:740px;top:1040px;height:190px;}
.gi{position:absolute;inset:0;display:flex;flex-wrap:wrap;align-content:flex-end;justify-content:center;column-gap:18px;row-gap:0;text-align:center;}
.w{font-family:"Archivo Black",sans-serif;font-size:78px;line-height:1.08;color:#fff;-webkit-text-stroke:14px #151515;paint-order:stroke fill;display:inline-block;letter-spacing:0.5px;}
.w.emph{color:#ffd43b;font-size:84px;}
.w.glue{margin-left:-20px;}
.cg.top{top:300px;}"""

def captions_file(parts, idx):
    html = "\n".join(h for h, _ in parts); js = "\n".join(j for _, j in parts)
    return f"""<template>
<style>
{CAP_CSS}
</style>
<div id="root" data-composition-id="captions{idx}" data-width="1080" data-height="1920">
{html}
</div>
<script>
const tl=gsap.timeline({{paused:true}});
{js}
window.__timelines["captions{idx}"]=tl;
</script>
</template>
"""

# split captions into 3 files to keep each timeline small
per = [[], [], []]
gjs = [x for x in cap_js]
# cap_js has (n words + 1) entries per group, in order
pos = 0
chunks = []
for g in groups:
    n = len(g) + 1
    chunks.append("\n".join(cap_js[pos:pos + n])); pos += n
third = (len(groups) + 2) // 3
parts = [[(cap_html[i], chunks[i]) for i in range(a, min(a + third, len(groups)))] for a in range(0, len(groups), third)]
cap_ranges = [(groups[a][0]["s"], VO_DUR) for a in range(0, len(groups), third)]

# ------------------------------------------------------------------ write files
os.makedirs("compositions", exist_ok=True)
for sid, a, b, body in SC:
    open(f"compositions/{sid}.html", "w").write(scene(sid, round(b - a, 2), body))
for ci, p in enumerate(parts):
    open(f"compositions/captions{ci}.html", "w").write(captions_file(p, ci))

hosts = []
for sid, a, b, _ in SC:
    hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{a}" data-duration="{round(b-a,2)}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>''')
caphosts = []
for ci in range(len(parts)):
    caphosts.append(f'''      <div id="captions{ci}" data-composition-id="captions{ci}" data-composition-src="compositions/captions{ci}.html" data-start="0" data-duration="{VO_DUR}" data-track-index="{3+ci}" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>''')
INDEX = f"""<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #fbfbf8; }}
      #root {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: #fbfbf8; overflow: hidden; }}
      #prod {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{VO_DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <video id="prod" class="clip" src="assets/product.mp4" muted playsinline data-start="{PROD_START}" data-duration="{round(VO_DUR-PROD_START,2)}" data-media-start="16" data-track-index="2"></video>
{chr(10).join(caphosts)}
      <audio id="vo" src="assets/mix.wav" data-start="0" data-duration="{VO_DUR}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w").write(INDEX)
print("built", len(SC), "scenes,", len(groups), "caption groups in", len(parts), "files")
