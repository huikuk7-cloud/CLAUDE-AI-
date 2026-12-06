#!/usr/bin/env python3
"""Generates compositions/*.html and index.html for the VGC Mobile Vault stickman video.
Run from this folder: python3 build.py
Voiceover (assets/mix.wav) and product footage (assets/product.mp4) are used as supplied."""
import json, os

W, H = 1080, 1920
VO_DUR = 37.83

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

# ------------------------------------------------------------------ scenes
S = {}

S["s1"] = (3.14, r"""
const fl=floor(art);draw(tl,fl,0,0.3);
const K1=Char(art,"s1k",{shirt:"#cfe0ff",hair:"cap"}),A1=Char(art,"s1a",{shirt:"#ffd9a8",hair:"tuft"});
place(K1,270,770,0.9);place(A1,800,770,0.9);
// Kawan points at Acap
init(K1.armRU,{rotation:-82});init(K1.armRF,{rotation:-4});
limb(tl,K1.armRU,-96,0.2,0.18);limb(tl,K1.armRU,-82,0.4,0.2);
emote(tl,K1,0.2,"smirk",0.3);
// Acap holds towel, looks worried
init(A1.armLU,{rotation:55});init(A1.armLF,{rotation:120});
const towel=G('<path d="M -44 -20 L 60 -34 L 66 70 L -38 82 Z" fill="#9fd8ff" stroke="#23211f" stroke-width="7" stroke-linejoin="round"/><path d="M -30 8 L 52 -2 M -28 34 L 56 24 M -26 58 L 58 48" stroke="#23211f" stroke-width="4" fill="none"/>',A1.armLF,{transform:"translate(-6,100)"});
emote(tl,A1,0.1,"worry",0.3);
limb(tl,A1.armLF,100,0.9,0.25);limb(tl,A1.armLF,130,1.15,0.25);limb(tl,A1.armLF,100,1.4,0.25);limb(tl,A1.armLF,130,1.65,0.25);
// calendar doodle + repeating ticks
const cal=G('<rect x="-170" y="-150" width="340" height="300" rx="22" fill="#fff" stroke="#23211f" stroke-width="9"/><path d="M -170 -80 L 170 -80 M -90 -176 L -90 -126 M 90 -176 L 90 -126" stroke="#23211f" stroke-width="9" stroke-linecap="round" fill="none"/>',art,{transform:"translate(540,430)"});
const calp=[...cal.querySelectorAll("rect,path")];prep(calp);draw(tl,calp,0.05,0.4,0.05);
const ticks=[];for(let i=0;i<7;i++){const x=-130+(i%4)*86,y=(i<4?-30:60);const p=P(`M ${x-18} ${y} L ${x-4} ${y+16} L ${x+22} ${y-18}`,{stroke:"#2b8a3e","stroke-width":10},cal);prep(p);ticks.push(p);draw(tl,p,0.7+i*0.2,0.16);}
const arr=P("M -230 -40 A 250 250 0 1 1 -120 200 M -120 200 L -150 150 M -120 200 L -80 168",{stroke:"#e8590c","stroke-width":9},cal);prep(arr);draw(tl,arr,1.5,0.6);
tl.fromTo(arr,{rotation:0,svgOrigin:"0 0"},{rotation:360,duration:1.4,ease:"power1.inOut"},1.9);
// "masih bujang": Acap shrugs
emote(tl,A1,2.18,"smirk",0.25);limb(tl,A1.armRU,-40,2.2,0.2);limb(tl,A1.armRU,0,2.6,0.25);
tl.fromTo(A1.pos,{y:770},{y:752,duration:0.14,ease:"power2.out",yoyo:true,repeat:1},2.2);
""")

S["s2"] = (2.74, r"""
const bed=G('<rect x="90" y="800" width="900" height="70" rx="14" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="90" y="870" width="900" height="110" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="100" y="720" width="190" height="86" rx="40" fill="#fff" stroke="#23211f" stroke-width="9"/>',art);
const bp=[...bed.querySelectorAll("rect")];prep(bp);draw(tl,bp,0,0.35,0.06);
const A=Char(art,"s2a",{shirt:"#ffd9a8",hair:"tuft"});place(A,640,770,0.9);
init(A.tilt,{rotation:-90});init(A.head,{rotation:90});
init(A.armLU,{rotation:20});init(A.armRU,{rotation:-20});
emote(tl,A,0.25,"wide",0.3);
// moon + clock + stars on the wall
const moon=P("M 330 430 A 120 120 0 1 0 430 600 A 95 95 0 1 1 330 430 Z",{fill:"#ffe28a","stroke-width":9},art);prep(moon);draw(tl,moon,0.2,0.5);
const clk=G('<circle r="130" fill="#fff" stroke="#23211f" stroke-width="9"/><path d="M 0 -105 L 0 -88 M 105 0 L 88 0 M 0 105 L 0 88 M -105 0 L -88 0" stroke="#23211f" stroke-width="8" stroke-linecap="round"/>',art,{transform:"translate(770,520)"});
const hand1=P("M 0 0 L 0 -80",{"stroke-width":9},clk),hand2=P("M 0 0 L 52 0",{"stroke-width":11},clk);
const cp=[...clk.querySelectorAll("circle,path")];prep(cp);draw(tl,cp,0.45,0.5,0.03);
init(hand1,{rotation:0,svgOrigin:"0 0"});init(hand2,{rotation:0,svgOrigin:"0 0"});
tl.to(hand1,{rotation:720,duration:2.4,ease:"none"},0.5);tl.to(hand2,{rotation:60,duration:2.4,ease:"none"},0.5);
const st=[sparkle(art,170,470),sparkle(art,560,400),sparkle(art,940,370)];st.forEach((s,i)=>{prep(s);draw(tl,s,0.8+i*0.2,0.3);tl.fromTo(s,{opacity:1},{opacity:0.25,duration:0.4,yoyo:true,repeat:3,ease:"sine.inOut"},1.2+i*0.15);});
// crossed-out Zzz
const zz=label(art,"Z z z",490,650,"#9aa0a6",56);gsap.set(zz,{opacity:0});tl.to(zz,{opacity:1,duration:0.2},1.3);
const xx=P("M 420 610 L 600 660 M 600 610 L 420 660",{stroke:"#e03131","stroke-width":10},art);prep(xx);draw(tl,xx,1.7,0.3);
limb(tl,A.armLU,70,1.0,0.3);limb(tl,A.armLU,20,1.5,0.3);
""")

S["s3"] = (2.04, r"""
const bed=G('<rect x="90" y="800" width="900" height="70" rx="14" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="90" y="870" width="900" height="110" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="100" y="720" width="190" height="86" rx="40" fill="#fff" stroke="#23211f" stroke-width="9"/>',art);
const A=Char(art,"s3a",{shirt:"#ffd9a8",hair:"tuft"});place(A,640,770,0.9);
init(A.tilt,{rotation:-90});init(A.head,{rotation:90});init(A.armLU,{rotation:20});init(A.armRU,{rotation:-20});
init(A.f,FACES.sleepy);applyFace(A);REG.set(A.f,Object.assign({},FACES.sleepy));
// sun climbs
const sun=G('<circle r="95" fill="#ffd43b" stroke="#23211f" stroke-width="9"/>',art,{});
for(let i=0;i<10;i++){const a=i*36*Math.PI/180;P(`M ${Math.cos(a)*125} ${Math.sin(a)*125} L ${Math.cos(a)*165} ${Math.sin(a)*165}`,{"stroke-width":9},sun);}
init(sun,{x:150,y:620});
tl.fromTo(sun,{x:150,y:620},{x:880,y:360,duration:1.9,ease:"power1.inOut"},0);
// alarm clock rings
const al=G('<circle r="105" fill="#ffe3e3" stroke="#23211f" stroke-width="9"/><circle r="78" fill="#fff" stroke="#23211f" stroke-width="5"/><path d="M -70 -86 Q -112 -128 -70 -150 M 70 -86 Q 112 -128 70 -150" fill="none" stroke="#23211f" stroke-width="9" stroke-linecap="round"/><path d="M 0 0 L 0 -52 M 0 0 L 38 18" stroke="#23211f" stroke-width="8" stroke-linecap="round"/><path d="M -60 105 L -78 140 M 60 105 L 78 140" stroke="#23211f" stroke-width="9" stroke-linecap="round"/>',art,{});
init(al,{x:330,y:560,rotation:0,svgOrigin:"330 560"});
for(let i=0;i<16;i++)tl.set(al,{rotation:i%2?5:-5},0.05+i*0.07);
tl.set(al,{rotation:0},1.2);
const ring=[P("M 160 470 Q 130 520 160 570",{"stroke-width":8},art),P("M 120 440 Q 70 520 120 600",{"stroke-width":8},art),P("M 500 470 Q 530 520 500 570",{"stroke-width":8},art),P("M 540 440 Q 590 520 540 600",{"stroke-width":8},art)];
ring.forEach((r,i)=>{gsap.set(r,{opacity:0});tl.fromTo(r,{opacity:1},{opacity:0,duration:0.14,repeat:6,yoyo:true},0.05+(i%2)*0.07);});
// terbabas: wakes with a start
tl.set(ring,{opacity:0},1.25);
emote(tl,A,1.65,"shock",0.12);
tl.fromTo(A.pos,{y:770},{y:735,duration:0.12,ease:"power2.out",yoyo:true,repeat:1},1.65);
""")

S["s4"] = (2.78, r"""
const fl=floor(art);
const Kc=Char(art,"s4k",{shirt:"#cfe0ff",hair:"cap"});place(Kc,230,770,0.9);
init(Kc.armLU,{rotation:35});init(Kc.armLF,{rotation:-70});init(Kc.armRU,{rotation:-35});init(Kc.armRF,{rotation:70});
emote(tl,Kc,0.4,"worry",0.3);limb(tl,Kc.head,-8,0.4,0.2);limb(tl,Kc.head,8,0.7,0.25);limb(tl,Kc.head,-8,1.0,0.25);limb(tl,Kc.head,8,1.3,0.25);
const A=Char(art,"s4a",{shirt:"#ffd9a8",hair:"tuft"});place(A,800,850,0.82);
init(A.tilt,{rotation:-22});init(A.armLU,{rotation:-60});init(A.armLF,{rotation:50});init(A.armRU,{rotation:-100});init(A.armRF,{rotation:20});
init(A.f,FACES.tired);applyFace(A);REG.set(A.f,Object.assign({},FACES.tired));
limb(tl,A.tilt,-48,1.0,0.5);limb(tl,A.tilt,-70,1.9,0.6,"power1.inOut");
tl.fromTo(A.head,{rotation:0},{rotation:-30,duration:0.5,ease:"power2.out"},1.0);
emote(tl,A,1.9,"sleepy",0.5);
const desk=G('<rect x="440" y="840" width="560" height="44" rx="10" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="470" y="884" width="40" height="150" fill="#fff" stroke="#23211f" stroke-width="9"/><rect x="930" y="884" width="40" height="150" fill="#fff" stroke="#23211f" stroke-width="9"/><path d="M 520 840 L 575 720 L 740 720 L 760 840 Z" fill="#e9ecef" stroke="#23211f" stroke-width="9" stroke-linejoin="round"/><path d="M 590 760 L 700 760 M 595 790 L 690 790" stroke="#23211f" stroke-width="5" fill="none"/>',art);
const dp=[...desk.querySelectorAll("rect,path")];prep(dp);draw(tl,dp,0,0.4,0.04);
// papers pile + crumpled balls
const pap=[];for(let i=0;i<4;i++){const p=G(`<rect x="0" y="0" width="130" height="170" fill="#fff" stroke="#23211f" stroke-width="7"/><path d="M 20 40 L 110 40 M 20 70 L 100 70 M 20 100 L 108 100" stroke="#23211f" stroke-width="4" fill="none"/>`,art,{});init(p,{x:60+i*28,y:690-i*10,rotation:-12+i*8,opacity:0,svgOrigin:"0 0"});pap.push(p);tl.to(p,{opacity:1,duration:0.01},0.7+i*0.35);tl.fromTo(p,{y:620-i*10},{y:700-i*14,duration:0.25,ease:"bounce.out"},0.7+i*0.35);}
const ball=G('<circle r="30" fill="#fff" stroke="#23211f" stroke-width="7"/><path d="M -14 -6 L 8 8 M -6 14 L 16 -10" stroke="#23211f" stroke-width="4" fill="none"/>',art,{});init(ball,{x:380,y:960,opacity:0});tl.to(ball,{opacity:1,duration:0.01},1.8);tl.fromTo(ball,{y:820},{y:960,duration:0.4,ease:"bounce.out"},1.8);
const tsk=P("M 120 420 L 150 440 M 190 400 L 200 436 M 260 410 L 242 444",{"stroke-width":7},art);prep(tsk);draw(tl,tsk,0.5,0.3);
""")

S["s5"] = (2.48, r"""
const fl=floor(art);
const Kc=Char(art,"s5k",{shirt:"#cfe0ff",hair:"cap"});place(Kc,230,770,0.9);
init(Kc.armRU,{rotation:-70});init(Kc.armRF,{rotation:-10});
emote(tl,Kc,0.3,"smirk",0.3);
const A=Char(art,"s5a",{shirt:"#ffd9a8",hair:"tuft"});place(A,820,770,0.9);
emote(tl,A,0.3,"worry",0.3);
init(A.armLU,{rotation:30});init(A.armRU,{rotation:-30});
// belly grows with overshoot at "berbuncit"
tl.set(A.belly,{opacity:1},0.45);
tl.fromTo(A.belly,{attr:{rx:6,ry:6}},{attr:{rx:6,ry:6},duration:0.01},0.44);
tl.to(A.belly,{attr:{rx:128,ry:112},duration:0.55,ease:"back.out(2.4)"},1.0);
tl.fromTo(A.pos,{scale:0.9},{scale:0.94,duration:0.55,ease:"back.out(2)"},1.0);
limb(tl,A.armLU,70,1.05,0.4);limb(tl,A.armRU,-70,1.05,0.4);
emote(tl,A,1.1,"down",0.35);
tl.fromTo(A.pupilsY||A.pL,{opacity:1},{opacity:1,duration:0.01},0);
// salad plate on a stool
const plate=G('<ellipse cx="0" cy="0" rx="120" ry="34" fill="#fff" stroke="#23211f" stroke-width="8"/><ellipse cx="0" cy="-6" rx="80" ry="20" fill="#fff" stroke="#23211f" stroke-width="5"/>',art,{transform:"translate(540,930)"});
const leaves=[P("M -50 -12 Q -30 -62 -6 -20 Q 10 -66 34 -18 Q 54 -52 60 -10",{stroke:"#2b8a3e","stroke-width":9},art),P("M -40 -6 Q -10 -34 20 -4",{stroke:"#51cf66","stroke-width":8},art)];
leaves.forEach(l=>{l.setAttribute("transform","translate(540,930)");prep(l);});
const pp=[...plate.querySelectorAll("ellipse")];prep(pp);draw(tl,pp,1.9-1.0,0.3);
draw(tl,leaves,1.95,0.4,0.15);
const fork=P("M 700 880 L 700 960 M 676 880 L 676 910 M 700 880 L 700 910 M 724 880 L 724 910 M 676 910 Q 700 928 724 910",{"stroke-width":7},art);prep(fork);draw(tl,fork,2.0,0.3);
const tick=P("M 340 560 L 380 610 L 470 500",{stroke:"#2b8a3e","stroke-width":14},art);prep(tick);draw(tl,tick,2.15,0.3);
const arrowB=P("M 820 560 Q 690 600 640 660 M 640 660 L 650 620 M 640 660 L 684 656",{stroke:"#e03131","stroke-width":8},art);prep(arrowB);draw(tl,arrowB,1.2,0.35);
""")

S["s6"] = (4.0, r"""
const bgred=E("circle",{cx:540,cy:720,r:330,fill:"#ff6b6b",opacity:0},art);
tl.fromTo(bgred,{opacity:0},{opacity:0.0,duration:0.01},0);
tl.fromTo(bgred,{opacity:0},{opacity:0.22,duration:0.25,yoyo:true,repeat:5},2.85);
const gz=[["M 250 720 A 290 290 0 0 1 395 469","#69db7c"],["M 395 469 A 290 290 0 0 1 685 469","#ffd43b"],["M 685 469 A 290 290 0 0 1 830 720","#ff6b6b"]];
const arcs=gz.map(([d,c])=>P(d,{stroke:c,"stroke-width":64,"stroke-linecap":"butt"},art));
const arcO=P("M 218 720 A 322 322 0 0 1 862 720",{"stroke-width":8},art);const arcI=P("M 282 720 A 258 258 0 0 1 798 720",{"stroke-width":8},art);
prep(arcs);prep([arcO,arcI]);draw(tl,arcs,0.1,0.6,0.08);draw(tl,[arcO,arcI],0.1,0.6);
const lb=label(art,"KORTISOL",540,360,"#23211f",78);lb.setAttribute("font-family","Archivo Black");lb.setAttribute("font-weight",400);gsap.set(lb,{opacity:0});tl.fromTo(lb,{opacity:0,y:20},{opacity:1,y:0,duration:0.3,ease:"back.out(2)"},0.2);
const nd=G('<path d="M -14 0 L 0 -250 L 14 0 Z" fill="#23211f" stroke="#23211f" stroke-width="6" stroke-linejoin="round"/><circle r="30" fill="#fff" stroke="#23211f" stroke-width="9"/>',art,{});
init(nd,{x:540,y:720,rotation:-78,svgOrigin:"0 0"});
tl.to(nd,{rotation:-20,duration:1.0,ease:"power1.inOut"},0.7);
tl.to(nd,{rotation:-34,duration:0.35,ease:"power2.inOut"},1.8);
tl.to(nd,{rotation:78,duration:0.55,ease:"back.out(3)"},2.8);
for(let i=0;i<8;i++)tl.to(nd,{rotation:(i%2?72:84),duration:0.06},3.4+i*0.07);
const Kc=Char(art,"s6k",{shirt:"#cfe0ff",hair:"cap"});place(Kc,140,900,0.5);
init(Kc.armRU,{rotation:-140});init(Kc.armRF,{rotation:5});
emote(tl,Kc,0.4,"smirk",0.3);limb(tl,Kc.armRU,-130,2.9,0.2);
const A=Char(art,"s6a",{shirt:"#ffd9a8",hair:"tuft"});place(A,940,900,0.5);
init(A.f,FACES.normal);emote(tl,A,1.8,"worry",0.4);emote(tl,A,2.9,"shock",0.2);
const stm=[P("M 800 560 Q 780 520 800 480",{stroke:"#ff6b6b","stroke-width":8},art),P("M 850 560 Q 870 520 850 480",{stroke:"#ff6b6b","stroke-width":8},art),P("M 900 560 Q 880 520 900 480",{stroke:"#ff6b6b","stroke-width":8},art)];
prep(stm);draw(tl,stm,2.95,0.3,0.1);
""")

S["s7"] = (3.7, r"""
const eye=G('<path d="M 150 640 Q 540 360 930 640 Q 540 920 150 640 Z" fill="#fff" stroke="#23211f" stroke-width="12" stroke-linejoin="round"/>',art);
const eo=eye.querySelector("path");prep(eo);draw(tl,eo,0.05,0.5);
const iris=E("circle",{cx:540,cy:640,r:150,fill:"#8ecae6",stroke:"#23211f","stroke-width":10},art);
const pup=E("circle",{cx:540,cy:640,r:66,fill:"#23211f"},art);
const shine=E("circle",{cx:590,cy:590,r:22,fill:"#fff"},art);
pop(tl,iris,0.3,0.25);pop(tl,pup,0.4,0.25);pop(tl,shine,0.5,0.2);
// upper lid covers the iris top; twitching
const lid=P("M 120 640 Q 540 330 960 640 L 960 300 L 120 300 Z",{fill:"#fbfbf8","stroke-width":0,stroke:"none"},art);
const lidline=P("M 150 640 Q 540 360 930 640",{"stroke-width":12},art);
init(lid,{y:-18});init(lidline,{y:-18});
for(let i=0;i<10;i++){const t=18.54-17.18+i*0.06;const y=(i%2?-18:22);tl.to([lid,lidline],{y:y,duration:0.05,ease:"none"},t);}
tl.to([lid,lidline],{y:-18,duration:0.08},1.9);
const br=P("M 200 420 Q 540 230 900 420",{"stroke-width":16},art);prep(br);draw(tl,br,0.2,0.5);
for(let i=0;i<10;i++)tl.to(br,{y:(i%2?-8:10),duration:0.05},1.36+i*0.06);
const tw=[P("M 80 520 L 40 490 M 90 640 L 40 640 M 80 760 L 40 790",{"stroke-width":8},art),P("M 1000 520 L 1040 490 M 990 640 L 1040 640 M 1000 760 L 1040 790",{"stroke-width":8},art)];
prep(tw);draw(tl,tw,1.35,0.3);
// candy swirl in the pupil, floating sweets at "craving manis"
const sw=P("M 540 640 m -4 0 a 12 12 0 1 1 12 12 a 24 24 0 1 1 -36 -18 a 40 40 0 1 1 64 30 a 58 58 0 1 1 -96 -44",{stroke:"#ff6b9d","stroke-width":9},art);prep(sw);draw(tl,sw,2.6,0.6);
tl.to(pup,{fill:"#fff",duration:0.25},2.55);
const sweets=[];
const mkcake=()=>G('<path d="M -70 40 L 0 -60 L 70 40 Z" fill="#ffe3e3" stroke="#23211f" stroke-width="8" stroke-linejoin="round"/><path d="M -70 40 L 70 40 L 70 70 L -70 70 Z" fill="#ffd8a8" stroke="#23211f" stroke-width="8"/><circle cx="0" cy="-70" r="14" fill="#e03131" stroke="#23211f" stroke-width="6"/>',art,{});
const mkpop=()=>G('<circle r="52" fill="#ffa8cc" stroke="#23211f" stroke-width="8"/><path d="M -26 -10 Q 0 -40 26 -10 M -30 14 Q 0 -16 30 14" stroke="#fff" stroke-width="7" fill="none"/><path d="M 0 52 L 0 150" stroke="#23211f" stroke-width="9" stroke-linecap="round"/>',art,{});
const mkcandy=()=>G('<ellipse rx="52" ry="34" fill="#ffd43b" stroke="#23211f" stroke-width="8"/><path d="M -52 0 L -92 -26 L -92 26 Z M 52 0 L 92 -26 L 92 26 Z" fill="#ffd43b" stroke="#23211f" stroke-width="7" stroke-linejoin="round"/>',art,{});
[[mkcake,190,1180],[mkpop,860,1230],[mkcandy,540,1290],[mkcake,780,1020],[mkpop,300,1000]].forEach(([f,x,y],i)=>{const s=f();init(s,{x:x,y:y,opacity:0,scale:0.4,rotation:-10+i*8,svgOrigin:"0 0"});tl.to(s,{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"},1.95+i*0.2);tl.to(s,{y:y-70,duration:1.4,ease:"sine.inOut"},1.95+i*0.2);});
""")

S["s8"] = (1.44, r"""
const fl=floor(art);draw(tl,fl,0,0.25);
const Kc=Char(art,"s8k",{shirt:"#cfe0ff",hair:"cap"});place(Kc,300,780,1.0);
const A=Char(art,"s8a",{shirt:"#ffd9a8",hair:"tuft"});place(A,790,800,0.9);
init(Kc.armLU,{rotation:70});init(Kc.armLF,{rotation:-80});init(Kc.armRU,{rotation:-70});init(Kc.armRF,{rotation:80});
emote(tl,Kc,0.1,"smirk",0.2);
tl.fromTo(Kc.pos,{y:780},{y:760,duration:0.25,ease:"power2.out",yoyo:true,repeat:1},0.2);
init(A.f,FACES.down);applyFace(A);REG.set(A.f,Object.assign({},FACES.down));
tl.fromTo(A.head,{rotation:0},{rotation:24,duration:0.5,ease:"power2.out"},0.2);
emote(tl,A,0.3,"sad",0.4);limb(tl,A.tilt,6,0.3,0.5);
const sigh=P("M 880 470 Q 940 440 900 410 Q 960 370 1010 400",{"stroke-width":7},art);prep(sigh);draw(tl,sigh,0.5,0.45);
""")

# ------------------------------------------------------------------ captions
words = json.load(open("assets/words.json"))
FIX = {"acap": "Acap", "kapsu": "kapsul", "sepiji": "sebiji", "lambu": "lambat"}
CAPS = {"Kalau", "Lepas", "Kerja", "Perut", "Ketahuilah", "Itu", "Jelas", "Kau", "Ambil", "Dia", "Makin", "Cepat"}
SENT_START = {0, 15, 29, 36, 42, 52, 60, 68, 80, 92, 96}
toks = []
for i, w in enumerate(words):
    t = w["w"].replace(",", "").replace(".", "")
    t0 = t.lstrip("-").lower()
    glue = w["w"].startswith("-")
    t = ("-" if glue else "") + FIX.get(t0, t0)
    toks.append({"t": t, "s": w["s"], "e": w["e"], "glue": glue, "comma": w["w"].endswith(","), "i": i})
toks = [k for k in toks if k["t"].lstrip("-").lower() != "natureskin"]  # brand dropped from captions (reusable for other magnesium products)
START_WORDS = {"kalau", "lepas", "kerja", "perut", "ketahuilah", "itu", "jelas", "kau", "ambil", "dia", "makin", "cepat"}
for k in toks:
    b = k["t"].lstrip("-")
    if k["t"] in ("acap", "Acap"):
        pass
    if b.lower() in START_WORDS and not k["glue"]:
        k["t"] = b.capitalize()
# first word of a new sentence per transcript; capitalise names consistently
for k in toks:
    if k["t"].lstrip("-").lower() == "natureskin":
        k["t"] = "NHF"
    if k["t"].lstrip("-").lower() == "acap":
        k["t"] = ("-" if k["glue"] else "") + "Acap"
# groups of 3-4 words; break on sentence end/pause >= 0.15s/comma
groups, cur = [], []
for i, k in enumerate(toks):
    cur.append(k)
    nxt = toks[i + 1] if i + 1 < len(toks) else None
    gap = (nxt["s"] - k["e"]) if nxt else 9
    if nxt is None or len(cur) >= 4 or k["comma"] or gap >= 0.3 or (len(cur) >= 3 and gap >= 0.15):
        groups.append(cur); cur = []
EMPH = {"subuh", "gajah", "buncit", "berbuncit", "mencanak", "tinggi", "magnesium", "kortisol"}
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    start = max(0.1, g[0]["s"] - 0.03)
    nstart = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else VO_DUR
    end = min(nstart - 0.02, g[-1]["e"] + 0.18)
    end = max(end, g[-1]["e"])
    sp = []
    for wi, k in enumerate(g):
        base = k["t"].lstrip("-").lower()
        cls = "w emph" if base in EMPH else "w"
        glue = k["glue"]
        sp.append(f'<span id="c{gi}w{wi}" class="{cls}{" glue" if glue else ""}">{k["t"].lstrip("-") if not glue else k["t"].lstrip("-")}</span>')
    cap_html.append(f'<div id="cg{gi}" class="cg clip" data-start="{start:.2f}" data-duration="{end-start:.2f}" data-track-index="1"><div id="cgi{gi}" class="gi">{"".join(sp)}</div></div>')
    for wi, k in enumerate(g):
        cap_js.append(f'tl.fromTo("#c{gi}w{wi}",{{opacity:0,scale:0.6,y:14}},{{opacity:1,scale:1,y:0,duration:0.13,ease:"back.out(2.2)"}},{k["s"]:.2f});')
    cap_js.append(f'tl.to("#cgi{gi}",{{opacity:0,duration:0.1,ease:"power2.in"}},{end-0.1:.2f});tl.set("#cgi{gi}",{{opacity:0,visibility:"hidden"}},{end:.2f});')

CAPTIONS = """<template>
<style>
#root{position:absolute;inset:0;}
.cg{position:absolute;left:150px;width:740px;top:1040px;height:190px;}
.gi{position:absolute;inset:0;display:flex;flex-wrap:wrap;align-content:flex-end;justify-content:center;column-gap:18px;row-gap:0;text-align:center;}
.w{font-family:"Archivo Black",sans-serif;font-size:78px;line-height:1.08;color:#fff;-webkit-text-stroke:14px #151515;paint-order:stroke fill;display:inline-block;letter-spacing:0.5px;}
.w.emph{color:#ffd43b;font-size:84px;}
.w.glue{margin-left:-20px;}
</style>
<div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
%s
</div>
<script>
const tl=gsap.timeline({paused:true});
%s
window.__timelines["captions"]=tl;
</script>
</template>
""" % ("\n".join(cap_html), "\n".join(cap_js))

# ------------------------------------------------------------------ write files
os.makedirs("compositions", exist_ok=True)
for sid, (dur, body) in S.items():
    open(f"compositions/{sid}.html", "w").write(scene(sid, dur, body))
open("compositions/captions.html", "w").write(CAPTIONS)

starts = {"s1": 0.0, "s2": 3.14, "s3": 5.88, "s4": 7.92, "s5": 10.70, "s6": 13.18, "s7": 17.18, "s8": 20.88}
hosts = []
for sid, (dur, _) in S.items():
    hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{starts[sid]}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>''')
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
      <video id="prod" class="clip" src="assets/product.mp4" muted playsinline data-start="22.32" data-duration="15.51" data-media-start="16" data-track-index="2"></video>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{VO_DUR}" data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>
      <audio id="vo" src="assets/mix.wav" data-start="0" data-duration="{VO_DUR}" data-track-index="4" data-volume="1"></audio>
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
print("built", len(S), "scenes,", len(groups), "caption groups")
