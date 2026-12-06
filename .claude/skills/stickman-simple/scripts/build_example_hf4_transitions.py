#!/usr/bin/env python3
"""Generates compositions/*.html and index.html for the VGC cortisol/magnesium stickman video (hf2).
Run from this folder: python3 build.py
Voiceover (assets/mix.wav) and product footage (assets/product.mp4) are used as supplied."""
import json, os

W, H = 1080, 1920
VO_DUR = 35.44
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
ZOOM.update({"s1a": (1.0, 1.25, 540, 1000), "s1b": (1.35, 1.0, 540, 600), "s2": (1.0, 1.5, 520, 640), "s3": (1.3, 1.0, 600, 1000),
             "s4": (1.0, 1.35, 540, 560), "s5": (1.0, 1.55, 540, 560), "s6": (1.3, 1.0, 600, 1000), "s7": (1.0, 1.3, 540, 620),
             "s8": (1.0, 1.4, 540, 700), "s9": (1.4, 1.0, 540, 700), "s10": (1.25, 1.0, 540, 1000), "s11": (1.0, 1.3, 700, 1000),
             "s12": (1.0, 1.3, 700, 1000), "s13": (1.3, 1.0, 700, 1000), "s14": (1.0, 1.3, 540, 1000), "s15": (1.0, 1.25, 540, 620)})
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
const hd=bigHead(540,700,190,"worry");
const bolts=P("M 340 520 L 300 470 L 340 460 L 300 410 M 740 520 L 790 470 L 750 460 L 800 410 M 540 480 L 520 430 L 560 425 L 540 380",{"stroke-width":9,stroke:"#e03131"},art);prep(bolts);draw(tl,bolts,0.3,0.4);
const th=E("circle",{cx:660,cy:600,r:40,fill:"none",stroke:"#e03131","stroke-width":9},art);
tl.fromTo(th,{opacity:0,scale:0.6,svgOrigin:"660 600"},{opacity:1,scale:1.2,duration:0.25,yoyo:true,repeat:9},0.5);
for(let i=0;i<14;i++)tl.to(hd,{x:(i%2?3:-3),duration:0.07},0.4+i*0.14);
tl.to(hd,{x:0,duration:0.07},2.4);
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

# ------------------------------------------------------------------ captions
words = json.load(open("assets/words.json"))
words.append({"w": "hehehe", "s": 34.98, "e": 35.3})
FIX = {"5": "lima", "lengoh": "lenguh", "sarif": "saraf", "neurotransmitter": "neurotransmiter", "migrin": "migrain", "kunung": "kuning", "glycinate": "Glycinate", "nhf": "NHF"}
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
EMPH = {"magnesium", "lima", "kortisol", "tidur", "lega", "sihat", "saraf", "tekanan", "darah", "migrain", "nhf", "glycinate", "neurotransmiter"}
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
for n, (sid, a, b, _) in enumerate(SC):
    ext = 0.3 if n < len(SC) - 1 else 0
    hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{a}" data-duration="{round(b-a+ext,2)}" data-track-index="{5 if n % 2 else 1}" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>''')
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
      <video id="prod" class="clip" src="assets/product.mp4" muted playsinline data-start="{PROD_START}" data-duration="{round(PROD_END-PROD_START+0.3,2)}" data-media-start="16" data-track-index="2"></video>
{chr(10).join(caphosts)}
      <audio id="vo" src="assets/mix.wav" data-start="0" data-duration="{VO_DUR}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
      tl.fromTo("#prod", {{ clipPath: "circle(0% at 50% 50%)" }}, {{ clipPath: "circle(80% at 50% 50%)", duration: 0.35, ease: "power2.out" }}, {PROD_START});
    </script>
  </body>
</html>
"""
open("index.html", "w").write(INDEX)
print("built", len(SC), "scenes,", len(groups), "caption groups in", len(parts), "files")
