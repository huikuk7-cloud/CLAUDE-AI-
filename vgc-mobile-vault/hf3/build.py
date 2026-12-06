#!/usr/bin/env python3
"""Generates compositions/*.html and index.html for the VGC cortisol/magnesium stickman video (hf2).
Run from this folder: python3 build.py
Voiceover (assets/mix.wav) and product footage (assets/product.mp4) are used as supplied."""
import json, os

W, H = 1080, 1920
VO_DUR = 62.06
ZOOM = {}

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
    zs, zx, zy = ZOOM.get(sid, (1.07, 540, 760))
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
init(document.getElementById("{sid}-cam"),{{scale:1,svgOrigin:"{zx} {zy}"}});
tl.fromTo("#{sid}-cam",{{scale:1}},{{scale:{zs},duration:DUR,ease:"none"}},0);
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


# ---- extra helpers for hf3 (added to the rig of hf2)
COMMON += r"""
function bedScene(mood){
 const bed=G('<rect x="90" y="800" width="900" height="70" rx="14" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="90" y="870" width="900" height="110" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="100" y="720" width="190" height="86" rx="40" fill="#fff" stroke="#23211f" stroke-width="9"/>',art);
 const bp=[...bed.querySelectorAll("rect")];prep(bp);draw(tl,bp,0,0.25,0.04);
 const Ac=Char(art,"ac",{shirt:"#ffd9a8",hair:"tuft"});place(Ac,640,770,0.9);
 init(Ac.tilt,{rotation:-90});init(Ac.head,{rotation:90});init(Ac.armLU,{rotation:20});init(Ac.armRU,{rotation:-20});face(Ac,mood||"wide");
 return Ac;}
function clockAt(x,y,sc,t,dur){
 const clk=G('<circle r="130" fill="#fff" stroke="#23211f" stroke-width="9"/><path d="M 0 -105 L 0 -88 M 105 0 L 88 0 M 0 105 L 0 88 M -105 0 L -88 0" stroke="#23211f" stroke-width="8" stroke-linecap="round"/>',art);
 const h1=P("M 0 0 L 0 -80",{"stroke-width":9},clk),h2=P("M 0 0 L 52 0",{"stroke-width":11},clk);
 init(clk,{x:x,y:y,scale:sc,svgOrigin:"0 0"});init(h1,{rotation:0,svgOrigin:"0 0"});init(h2,{rotation:0,svgOrigin:"0 0"});
 tl.to(h1,{rotation:360,duration:dur,ease:"none"},t);tl.to(h2,{rotation:30,duration:dur,ease:"none"},t);return clk;}
function moonAt(){const m=P("M 330 430 A 120 120 0 1 0 430 600 A 95 95 0 1 1 330 430 Z",{fill:"#ffe28a","stroke-width":9},art);prep(m);draw(tl,m,0.1,0.3);return m;}
function cloudAt(dx,dy){const c=P("M 540 390 Q 520 320 590 315 Q 620 270 690 290 Q 760 260 800 320 Q 880 330 860 395 Q 850 420 800 415 L 600 420 Q 540 425 540 390 Z",{fill:"#adb5bd","stroke-width":9},art);prep(c);draw(tl,c,0.1,0.4);return c;}
function bigHead(cx,cy,r,mood){
 const g=E("g",{},art);
 E("circle",{cx:cx,cy:cy,r:r,fill:"#fff",stroke:INK,"stroke-width":10},g);
 const ex=r*0.32,ey=cy-r*0.1,tired=(mood==="tired");
 [-1,1].forEach(s=>{E("ellipse",{cx:cx+s*ex,cy:ey,rx:r*0.14,ry:tired?r*0.06:r*0.16,fill:"#fff",stroke:INK,"stroke-width":6},g);E("circle",{cx:cx+s*ex,cy:ey+(tired?0:6),r:r*0.05,fill:INK},g);});
 if(mood==="sad"||mood==="worry")P(`M ${cx-ex-34} ${ey-62} L ${cx-ex+30} ${ey-84} M ${cx+ex+34} ${ey-62} L ${cx+ex-30} ${ey-84}`,{"stroke-width":7},g);
 P(`M ${cx-55} ${cy+r*0.5} Q ${cx} ${cy+r*(mood==="happy"?0.7:0.33)} ${cx+55} ${cy+r*0.5}`,{"stroke-width":7},g);
 return g;}
"""

SC = []   # (id, start, end, body)
def add(sid, a, b, body):
    SC.append((sid, a, b, body))

B = [0, 2.36, 4.5, 5.76, 7.26, 9.26, 12.04, 15.24, 17.10, 18.44, 19.98, 21.48, 23.76, 26.02, 27.76, 29.56,
     32.22, 34.7, 38.62, 40.36, 42.0, 43.3, 44.9]
PROD_START, PROD_END, VO_END = 44.9, 56.2, 62.06
T2 = [PROD_END, 57.72, 60.64, VO_END]

# ---------------- HOOK (zoom in) ----------------
# 1 paha berlemak
ZOOM["s1"] = (1.4, 540, 700)
add("s1", B[0], B[1], r'''
P("M 380 290 L 700 290 L 725 440 L 355 440 Z",{fill:"#ffd9a8","stroke-width":9},art);
const sh=P("M 355 430 L 725 430 L 745 540 L 335 540 Z",{fill:"#cfe0ff","stroke-width":9},art);prep(sh);draw(tl,sh,0,0.3);
const th=G('<path d="M 340 535 Q 290 650 330 740 Q 350 790 410 792 Q 470 790 490 740 Q 510 650 500 535 Z" fill="#ffd9a8" stroke="#23211f" stroke-width="9" stroke-linejoin="round"/><path d="M 740 535 Q 790 650 750 740 Q 730 790 670 792 Q 610 790 590 740 Q 570 650 580 535 Z" fill="#ffd9a8" stroke="#23211f" stroke-width="9" stroke-linejoin="round"/><path d="M 300 650 Q 335 672 375 650 M 295 710 Q 340 735 385 710 M 780 650 Q 745 672 705 650 M 785 710 Q 740 735 695 710" fill="none" stroke="#23211f" stroke-width="5" stroke-linecap="round"/>',art);
init(th,{opacity:0,scale:0.5,svgOrigin:"540 535"});tl.fromTo(th,{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.45,ease:"back.out(2)"},0.15);
P("M 410 792 L 415 910 L 470 910 M 670 792 L 665 910 L 610 910",{"stroke-width":9},art);
for(let i=0;i<7;i++)tl.to(th,{scale:(i%2?1.05:0.97),duration:0.08},0.8+i*0.1);
tl.to(th,{scale:1,duration:0.08},1.5);
const ring=P("M 270 660 Q 280 520 540 520 Q 800 520 810 660 Q 820 830 540 830 Q 260 830 270 660",{stroke:"#e03131","stroke-width":9},art);prep(ring);draw(tl,ring,0.7,0.5);
''')
# 2 rambut gugur
ZOOM["s2"] = (1.4, 540, 600)
add("s2", B[1], B[2], r'''
bigHead(540,700,200,"sad");
const hair=P("M 450 520 Q 440 450 470 420 M 520 505 Q 520 440 540 410 M 590 505 Q 600 445 640 425",{"stroke-width":7},art);prep(hair);draw(tl,hair,0.1,0.4,0.05);
const patch=E("ellipse",{cx:610,cy:540,rx:70,ry:26,fill:"#ffe8cc",stroke:"none",opacity:0},art);tl.fromTo(patch,{opacity:0},{opacity:0.9,duration:0.3},0.8);
const st=[["M 400 460 Q 380 520 410 570",330,520],["M 700 470 Q 730 520 700 580",760,560],["M 470 400 Q 450 450 480 500",420,430],["M 640 410 Q 670 460 645 510",700,450],["M 560 420 Q 540 470 565 520",560,470]].map((s,i)=>{const e=P(s[0],{"stroke-width":6},art);gsap.set(e,{opacity:0});tl.fromTo(e,{opacity:1,y:0,rotation:0,svgOrigin:s[1]+" "+s[2]},{opacity:0,y:300,rotation:(i%2?40:-40),duration:1.1,ease:"power1.in"},0.5+i*0.18);return e;});
''')
# 3 perut berlemak
ZOOM["s3"] = (1.4, 780, 720)
add("s3", B[2], B[3], r'''
const [Kw,Ac]=duo();pointR(Kw);face(Ac,"worry");
const bg=E("g",{},Ac.tilt);bg.appendChild(Ac.belly);
[["M -48 -98 Q 0 -80 48 -98"],["M -56 -66 Q 0 -46 56 -66"],["M -52 -34 Q 0 -16 52 -34"]].forEach(d=>P(d[0],{"stroke-width":4},bg));
E("circle",{cx:0,cy:-18,r:5,fill:"none",stroke:INK,"stroke-width":3},bg);
gsap.set(Ac.belly,{opacity:1});init(bg,{scale:0.4,opacity:0,svgOrigin:"0 -70"});
tl.fromTo(bg,{scale:0.4,opacity:0},{scale:1.9,opacity:1,duration:0.4,ease:"back.out(2)"},0.1);
for(let i=0;i<6;i++)tl.to(bg,{scale:1.9+(i%2?0.07:-0.05),duration:0.07},0.6+i*0.08);
tl.to(bg,{scale:1.9,duration:0.07},1.1);
const ring=P("M 820 540 Q 990 560 995 710 Q 990 870 820 880 Q 650 870 645 710 Q 650 560 820 540",{stroke:"#e03131","stroke-width":9},art);prep(ring);draw(tl,ring,0.4,0.4);
''')
# 4 lengan berlemak
ZOOM["s4"] = (1.4, 560, 700)
add("s4", B[3], B[4], r'''
const slv=P("M 230 560 L 340 560 L 350 740 L 240 740 Z",{fill:"#cfe0ff","stroke-width":9},art);prep(slv);draw(tl,slv,0,0.25);
const arm=P("M 340 580 L 800 600 L 800 660 Q 700 740 610 790 Q 470 870 350 720 Z",{fill:"#ffd9a8","stroke-width":9},art);
const hand=E("circle",{cx:830,cy:630,r:36,fill:"#ffd9a8",stroke:INK,"stroke-width":9},art);
const fl=P("M 420 740 Q 470 790 520 760 M 520 760 Q 560 780 600 750",{"stroke-width":5},art);
tl.fromTo([arm,hand,fl],{opacity:0,x:-40},{opacity:1,x:0,duration:0.35},0.1);
for(let i=0;i<7;i++)tl.to([arm,fl],{y:(i%2?10:-2),duration:0.08},0.6+i*0.1);
tl.to([arm,fl],{y:0,duration:0.08},1.3);
const ring=P("M 340 700 Q 380 600 580 650 Q 700 700 650 810 Q 520 900 370 800 Q 320 760 340 700",{stroke:"#e03131","stroke-width":9},art);prep(ring);draw(tl,ring,0.6,0.4);
''')

# ---------------- main script ----------------
# 5 Jangan ingat korang cuma makin gemuk
add("s5", B[4], B[5], r'''
const [Kw,Ac]=duo({kx:230,ax:760});face(Ac,"sad");
init(Kw.armRU,{rotation:-100});emote(tl,Kw,0.1,"smirk",0.2);tl.fromTo(Kw.armRU,{rotation:-100},{rotation:-70,duration:0.18,yoyo:true,repeat:5},0.2);
init(Ac.belly,{opacity:1,scale:1.4,svgOrigin:"0 -70"});
const sc=P("M 440 400 L 640 400 Q 660 400 660 420 L 660 470 Q 660 490 640 490 L 440 490 Q 420 490 420 470 L 420 420 Q 420 400 440 400 Z",{fill:"#fff","stroke-width":8},art);prep(sc);draw(tl,sc,0.1,0.3);
const dial=P("M 480 440 A 60 60 0 0 1 600 440 M 540 440 L 560 420",{"stroke-width":6},art);prep(dial);draw(tl,dial,0.3,0.3);
const xm=xmark(art,540,450,90);prep(xm);draw(tl,xm,0.9,0.3);
''')
# 6 ni mungkin tanda kortisol terlalu tinggi
add("s6", B[5], B[6], r'''
const nd=gauge();init(nd,{x:540,y:720,rotation:-72,svgOrigin:"0 0"});
tl.to(nd,{rotation:78,duration:1.0,ease:"power2.in"},0.5);
for(let i=0;i<8;i++)tl.to(nd,{rotation:(i%2?72:84),duration:0.06},1.6+i*0.07);
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,140,900,0.5);emote(tl,Kw,0.2,"smirk",0.3);
const Ac=Char(art,"ac",{shirt:"#ffd9a8",hair:"tuft"});place(Ac,940,900,0.5);face(Ac,"normal");emote(tl,Ac,1.6,"shock",0.2);
const bg=E("circle",{cx:540,cy:720,r:330,fill:"#ff6b6b",opacity:0},art);tl.fromTo(bg,{opacity:0},{opacity:0.2,duration:0.25,yoyo:true,repeat:5},1.7);
''')
# 7 badan dah lama sangat berada dalam keadaan stres
add("s7", B[6], B[7], r'''
const [Kw,Ac]=duo({kx:230,ax:700});pointR(Kw);face(Ac,"sad");
cloudAt();const bolt=P("M 700 420 L 665 480 L 715 480 L 680 545",{stroke:"#f59f00","stroke-width":14},art);prep(bolt);draw(tl,bolt,0.5,0.2);
clockAt(300,400,0.55,0.2,2.8);
tl.set(Ac.sweat,{opacity:1},0.4);
for(let i=0;i<20;i++)tl.to(Ac.pos,{x:700+(i%2?7:-7),duration:0.07},0.6+i*0.12);
tl.to(Ac.pos,{x:700,duration:0.06},3.0);
''')
# 8 Otot makin lemah
add("s8", B[7], B[8], r'''
const up=P("M 300 780 L 520 720",{"stroke-width":60,stroke:"#ffd9a8","stroke-linecap":"round"},art);
const ua=P("M 270 800 L 520 740 M 330 740 L 520 690",{"stroke-width":9},art);
const fa=P("M 520 710 L 640 500",{"stroke-width":50,stroke:"#ffd9a8","stroke-linecap":"round"},art);
const fo=P("M 500 740 L 610 500 M 545 690 L 655 515",{"stroke-width":9},art);
const fist=E("circle",{cx:655,cy:480,r:44,fill:"#ffd9a8",stroke:INK,"stroke-width":9},art);
const bic=E("circle",{cx:470,cy:670,r:95,fill:"#ffd9a8",stroke:INK,"stroke-width":9,opacity:0},art);
init(bic,{opacity:0,scale:1,svgOrigin:"470 670"});
tl.fromTo(bic,{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"},0.1);
tl.to(bic,{scale:0.35,duration:0.7,ease:"power2.in"},0.5);
tl.fromTo([up,fa],{y:0},{y:30,duration:0.7,ease:"power2.in"},0.5);
const ar=P("M 850 480 L 850 640 M 800 600 L 850 650 L 900 600",{stroke:"#e03131","stroke-width":14},art);prep(ar);draw(tl,ar,0.8,0.4);
''')
# 9 rambut makin nipis
add("s9", B[8], B[9], r'''
bigHead(540,700,190,"sad");
const hair=P("M 470 540 Q 460 480 485 450 M 560 520 Q 565 460 590 435",{"stroke-width":7},art);prep(hair);draw(tl,hair,0.1,0.3,0.05);
[["M 400 480 Q 380 540 410 590",330,520],["M 690 490 Q 720 540 695 600",750,560],["M 620 440 Q 650 490 625 540",700,470]].forEach((s,i)=>{const e=P(s[0],{"stroke-width":6},art);gsap.set(e,{opacity:0});tl.fromTo(e,{opacity:1,y:0,rotation:0,svgOrigin:s[1]+" "+s[2]},{opacity:0,y:300,rotation:(i%2?40:-40),duration:0.9,ease:"power1.in"},0.3+i*0.2);});
''')
# 10 asyik penat je
add("s10", B[9], B[10], r'''
const [Kw,Ac]=duo({kx:230,ax:700});pointR(Kw);face(Ac,"tired");
tl.set(Ac.sweat,{opacity:1},0.3);
tl.fromTo(Ac.head,{rotation:0},{rotation:26,duration:0.6,ease:"power2.out"},0.2);
tl.fromTo(Ac.tilt,{rotation:0},{rotation:7,duration:0.6,ease:"power2.out"},0.2);
[["Z",860,520,64],["Z",900,450,86]].forEach((z,i)=>{const t=txt(art,z[0],z[1],z[2],z[3],"#23211f","Archivo Black");tl.fromTo(t,{opacity:0,y:20},{opacity:1,y:0,duration:0.25},0.6+i*0.25);});
''')
# 11 otak rasa berserabut
add("s11", B[10], B[11], r'''
bigHead(540,700,190,"worry");
const sc=P("M 440 470 C 400 380 640 340 660 440 C 680 520 500 540 470 450 C 450 390 640 370 690 460 C 710 510 600 540 540 470 C 500 420 560 400 600 430",{"stroke-width":9,stroke:"#c92a2a"},art);prep(sc);draw(tl,sc,0.1,0.7);
[[400,400],[690,380]].forEach((q,i)=>{const t=txt(art,"?",q[0],q[1],130,"#23211f","Archivo Black");tl.fromTo(t,{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.2,ease:"back.out(2)"},0.5+i*0.2);});
''')
# 12 asyik teringin nak makan benda manis
add("s12", B[11], B[12], r'''
const [Kw,Ac]=duo({kx:230,ax:820});pointR(Kw);face(Ac,"wide");
const bub=P("M 380 400 Q 380 310 500 310 Q 560 270 640 310 Q 760 310 760 400 Q 760 490 640 490 Q 560 520 500 490 Q 380 490 380 400 Z",{fill:"#fff","stroke-width":8},art);prep(bub);draw(tl,bub,0.1,0.4);
[[790,455,10],[768,490,15]].forEach((d,i)=>{const c=E("circle",{cx:d[0],cy:d[1],r:d[2],fill:"#fff",stroke:INK,"stroke-width":6},art);tl.fromTo(c,{opacity:0},{opacity:1,duration:0.15},0.3+i*0.1);});
const lo=lolly(art,480,380,0.6,"#ffa8cc"),cd=candy(art,650,400,0.7);fadeIn(lo,0.6);fadeIn(cd,0.8);
const cake=G('<path d="M -70 40 L 0 -60 L 70 40 Z" fill="#ffe3e3" stroke="#23211f" stroke-width="8" stroke-linejoin="round"/><path d="M -70 40 L 70 40 L 70 70 L -70 70 Z" fill="#ffd8a8" stroke="#23211f" stroke-width="8"/><circle cx="0" cy="-70" r="14" fill="#e03131" stroke="#23211f" stroke-width="6"/>',art);
init(cake,{x:560,y:430,scale:0.45,svgOrigin:"0 0"});fadeIn(cake,1.1);
tl.to([lo,cd,cake],{y:"-=14",duration:0.5,yoyo:true,repeat:3,ease:"sine.inOut"},1.2);
const dr=P("M 790 600 Q 805 640 795 665 Q 775 665 780 630 Z",{fill:"#9fd8ff","stroke-width":5},art);tl.fromTo(dr,{opacity:0,y:-10},{opacity:1,y:35,duration:0.8,ease:"power1.in"},1.2);
''')
# 13 badan paling pelik, gila penat
add("s13", B[12], B[13], r'''
const fl=floor(art);draw(tl,fl,0,0.3);
const Ac=Char(art,"ac",{shirt:"#ffd9a8",hair:"tuft"});place(Ac,640,770,0.9);
init(Ac.tilt,{rotation:-90});init(Ac.head,{rotation:90});init(Ac.armLU,{rotation:30});init(Ac.armRU,{rotation:-30});face(Ac,"tired");tl.set(Ac.sweat,{opacity:1},0.3);
tl.fromTo(Ac.pos,{y:700},{y:940,duration:0.45,ease:"bounce.out"},0.1);
const sw=P("M 560 600 m -4 0 a 12 12 0 1 1 12 12 a 24 24 0 1 1 -36 -18 a 40 40 0 1 1 64 30",{"stroke-width":8},art);prep(sw);draw(tl,sw,0.7,0.8);
const st1=sparkle(art,420,560),st2=sparkle(art,760,520);prep([st1,st2]);draw(tl,st1,1.0,0.25);draw(tl,st2,1.2,0.25);
tl.to(sw,{rotation:360,svgOrigin:"560 600",duration:1.8,ease:"none"},0.7);
''')
# 14 Tapi bila dah baring atas katil
add("s14", B[13], B[14], r'''
const Ac=bedScene("tired");emote(tl,Ac,0.3,"wide",0.3);moonAt();clockAt(770,520,1,0.2,1.6);
''')
# 15 Otak tak berhenti berfikir
add("s15", B[14], B[15], r'''
const Ac=bedScene("wide");
const gears=P("M 560 470 C 500 380 700 350 740 440 C 780 520 600 550 560 470 C 540 420 700 400 720 470",{"stroke-width":9,stroke:"#c92a2a"},art);prep(gears);draw(tl,gears,0.1,0.5);
tl.to(gears,{rotation:360,svgOrigin:"650 460",duration:1.8,ease:"none"},0.5);
clockAt(240,470,0.8,0.1,1.7);
const q=txt(art,"?",890,470,150,"#23211f","Archivo Black");tl.fromTo(q,{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.2,ease:"back.out(2)"},0.6);
''')
# 16 sebab badan masih dalam mod stres
add("s16", B[15], B[16], r'''
const aura=E("circle",{cx:700,cy:640,r:260,fill:"#ff6b6b",opacity:0},art);tl.fromTo(aura,{opacity:0},{opacity:0.25,duration:0.4,yoyo:true,repeat:5},0.2);
const [Kw,Ac]=duo({kx:230,ax:700});pointR(Kw);face(Ac,"shock");
cloudAt();const bolt=P("M 700 420 L 665 480 L 715 480 L 680 545",{stroke:"#f59f00","stroke-width":14},art);prep(bolt);draw(tl,bolt,0.5,0.2);
for(let i=0;i<24;i++)tl.to(Ac.pos,{x:700+(i%2?8:-8),duration:0.07},0.4+i*0.1);
tl.to(Ac.pos,{x:700,duration:0.06},2.9);
''')
# 17 Salah satu mineral dalam badan
add("s17", B[16], B[17], r'''
const [Kw,Ac]=duo({kx:230,ax:850});pointR(Kw);face(Ac,"normal");
const card=P("M 380 360 L 700 360 Q 730 360 730 390 L 730 650 Q 730 680 700 680 L 380 680 Q 350 680 350 650 L 350 390 Q 350 360 380 360 Z",{fill:"#e7f5ff","stroke-width":9},art);prep(card);draw(tl,card,0.1,0.4);
const mg=txt(art,"Mg",540,590,200,"#2b8a3e","Archivo Black");fadeIn(mg,0.5);
sprk(380,340,0.9);sprk(720,340,1.0);sprk(540,720,1.1);
''')
# 18 yang korang perlukan untuk sokong sistem saraf ialah magnesium
add("s18", B[17], B[18], r'''
const Kw=Char(art,"kw",{shirt:"#cfe0ff",hair:"cap"});place(Kw,170,930,0.6);pointR(Kw,0.3);
const brain=P("M 400 470 Q 360 420 420 390 Q 440 340 500 360 Q 540 320 590 360 Q 650 340 670 400 Q 720 430 690 480 Q 700 530 640 540 Q 600 570 550 545 Q 500 570 460 540 Q 400 530 400 470 Z",{fill:"#ffc9de","stroke-width":9},art);prep(brain);draw(tl,brain,0.1,0.5);
const br2=P("M 540 360 Q 520 430 545 545 M 450 420 Q 480 450 460 500 M 630 420 Q 600 450 625 500",{"stroke-width":5},art);prep(br2);draw(tl,br2,0.5,0.4);
const nerve=P("M 540 560 L 510 620 L 570 660 L 520 720 L 570 760",{"stroke-width":9,stroke:"#f59f00"},art);prep(nerve);draw(tl,nerve,0.8,0.6);
const cap=capsule(art,540,830,1.3,-15);appear(cap,2.3,1.3);
const mg=txt(art,"MAGNESIUM",540,940,72,"#2b8a3e","Archivo Black");fadeIn(mg,2.9);
sprk(380,600,2.4);sprk(720,640,2.6);
''')
# 19 Bila tak cukup
add("s19", B[18], B[19], r'''
const bat=G('<rect x="-170" y="-90" width="320" height="180" rx="26" fill="#fff" stroke="#23211f" stroke-width="10"/><rect x="150" y="-35" width="30" height="70" rx="8" fill="#23211f"/><rect x="-150" y="-70" width="40" height="140" rx="10" fill="#e03131"/>',art);
init(bat,{x:540,y:600,scale:1.2,svgOrigin:"0 0"});appear(bat,0.1,1.2);
for(let i=0;i<8;i++)tl.to(bat,{x:540+(i%2?8:-8),duration:0.06},0.6+i*0.08);
tl.to(bat,{x:540,duration:0.06},1.3);
const Ac=Char(art,"ac",{shirt:"#ffd9a8",hair:"tuft"});place(Ac,900,930,0.55);face(Ac,"sad");
''')
# 20 badan susah nak relaks
add("s20", B[19], B[20], r'''
const [Kw,Ac]=duo({kx:230,ax:700});shrug(Kw);face(Ac,"worry");
init(Ac.armLU,{rotation:45});init(Ac.armLF,{rotation:100});init(Ac.armRU,{rotation:-45});init(Ac.armRF,{rotation:-100});
tl.set(Ac.sweat,{opacity:1},0.2);
tl.fromTo(Ac.tilt,{y:0},{y:-18,duration:0.3,ease:"power2.out"},0.1);
const tn=P("M 590 560 L 570 520 M 810 560 L 830 520 M 600 600 L 560 600 M 800 600 L 840 600",{"stroke-width":8},art);prep(tn);draw(tl,tn,0.4,0.3);
''')
# 21 otot cepat tegang
add("s21", B[20], B[21], r'''
const fa=P("M 380 800 L 560 560",{"stroke-width":90,stroke:"#ffd9a8","stroke-linecap":"round"},art);
const fo=P("M 330 780 L 520 530 M 430 840 L 610 600",{"stroke-width":10},art);
const fist=E("circle",{cx:590,cy:520,r:80,fill:"#ffd9a8",stroke:INK,"stroke-width":10},art);
const fing=P("M 540 500 L 620 500 M 535 535 L 625 535",{"stroke-width":7},art);
const veins=P("M 430 750 Q 470 730 490 680 M 470 780 Q 520 740 540 690",{"stroke-width":6,stroke:"#c92a2a"},art);prep(veins);draw(tl,veins,0.2,0.4);
const tn=P("M 700 450 L 740 410 M 720 540 L 780 540 M 700 620 L 740 660 M 450 460 L 420 420",{"stroke-width":9,stroke:"#e03131"},art);prep(tn);draw(tl,tn,0.4,0.3);
for(let i=0;i<8;i++)tl.to([fa,fist,fing],{x:(i%2?5:-5),duration:0.05},0.5+i*0.06);
tl.to([fa,fist,fing],{x:0,duration:0.05},1.0);
''')
# 22 kualiti tidur pun teruk
add("s22", B[21], B[22], r'''
const Ac=bedScene("tired");moonAt();clockAt(770,520,1,0.2,1.4);
const x=xmark(art,380,520,60);prep(x);draw(tl,x,0.6,0.3);
''')
# ---------------- after product footage ----------------
# 23 malam jadi lebih relaks
add("s23", T2[0], T2[1], r'''
const Ac=bedScene("sleepy");moonAt();
[["Z",800,560,60],["Z",850,490,80],["Z",890,410,100]].forEach((z,i)=>{const t=txt(art,z[0],z[1],z[2],z[3],"#23211f","Archivo Black");tl.fromTo(t,{opacity:0,y:20},{opacity:1,y:0,duration:0.25},0.3+i*0.2);});
sprk(520,400,0.4);sprk(280,700,0.6);
''')
# 24 Jangan biar badan terus berada dalam mod stres
add("s24", T2[1], T2[2], r'''
const [Kw,Ac]=duo({kx:230,ax:760});face(Ac,"smirk");
init(Kw.armRU,{rotation:-100});emote(tl,Kw,0.1,"worry",0.2);tl.fromTo(Kw.armRU,{rotation:-100},{rotation:-70,duration:0.18,yoyo:true,repeat:9},0.2);
cloudAt();const bolt=P("M 700 420 L 665 480 L 715 480 L 680 545",{stroke:"#f59f00","stroke-width":14},art);prep(bolt);draw(tl,bolt,0.4,0.2);
const xm=xmark(art,700,370,110);prep(xm);draw(tl,xm,1.0,0.35);
''')
# 25 Tekan beg kuning sekarang
add("s25", T2[2], T2[3], r'''
const bag=G('<path d="M -150 -80 L 150 -80 L 180 170 Q 180 200 150 200 L -150 200 Q -180 200 -180 170 Z" fill="#ffd43b" stroke="#23211f" stroke-width="10" stroke-linejoin="round"/><path d="M -80 -80 Q -80 -190 0 -190 Q 80 -190 80 -80" fill="none" stroke="#23211f" stroke-width="12" stroke-linecap="round"/>',art);
init(bag,{x:540,y:560,scale:1.4,svgOrigin:"0 0"});appear(bag,0.1,1.4,0.3);
const ar=P("M 540 860 L 540 780 M 495 820 L 540 780 L 585 820",{stroke:"#e03131","stroke-width":14},art);prep(ar);draw(tl,ar,0.5,0.25);
tl.to(ar,{y:14,duration:0.25,yoyo:true,repeat:3},0.8);
sprk(300,420,0.5);sprk(790,430,0.6);sprk(540,300,0.7);
''')
# ------------------------------------------------------------------ captions
words = json.load(open("assets/words.json"))
FIX = {"cortisol": "kortisol", "pehat": "paha", "relax": "relaks", "tergang": "tegang", "mode": "mod", "nhf": "NHF", "glycinate": "glisinat"}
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
EMPH = {"kortisol", "tinggi", "magnesium", "glisinat", "gemuk", "lemah", "nipis", "penat", "berserabut", "manis", "relaks", "tegang", "teruk", "stres", "nhf", "gugur"}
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
    topcls = " top" if PROD_START - 0.05 <= g[0]["s"] < PROD_END - 0.05 else ""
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
      <video id="prod" class="clip" src="assets/product.mp4" muted playsinline data-start="{PROD_START}" data-duration="{round(PROD_END-PROD_START,2)}" data-media-start="16" data-track-index="2"></video>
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
