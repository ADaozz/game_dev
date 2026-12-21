'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const {createCanvas,loadImage,Path2D,GlobalFonts}=require('@napi-rs/canvas')
const sharp=require("sharp")
const atlas=path.resolve(__dirname,'../..')
const home=(...sub)=>path.join(atlas,...sub)
const table=x=>JSON.parse(fs.readFileSync(home(x),'utf8'))
const states=table('14_Production_Manifest/Continuity/states.json')
const pla='00_Art_Bible/Locked_Master/Plates',cast='03_Characters/Atelier'
const frame='10_Gameplay_Screens',out=frame+'/D',layers='11_Technical_Breakdowns/Stage_D/Import'
const key=process.argv.slice(2),SS=+(process.env.SAMPLE||2),HD=process.env.HD==='1',EXP=process.env.EXPORT==='1'
let images={},sprites={},paints={},c,C,plates,rng,pass,scene,state,H,xoff,yoff,L,cam,targets,run={}
const tau=Math.PI*2, rad=a=>a*Math.PI/180,clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x,lerp=(a,b,t)=>a+(b-a)*t
const pick=a=>a[Math.floor(rnd()*a.length)]
function seed(n){rng=n>>>0}
function rnd(a=0,b=1){rng=(Math.imul(rng,1664525)+1013904223)>>>0;return lerp(a,b,rng/4294967296)}
function save(f){c.save();f();c.restore()}
function at(x,y,f,a=0,s=1,t=s){save(()=>{c.translate(x,y);c.rotate(a);c.scale(s,t);f()})}
function op(v,f){save(()=>{c.globalAlpha*=clamp(v);f()})}
function comp(m,f){save(()=>{c.globalCompositeOperation=m;f()})}
function poly(p,fill,lw=0,col=fill){
 c.beginPath();c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1]);c.closePath()
 if(fill){c.fillStyle=fill;c.fill()}
 if(lw){c.lineWidth=lw;c.strokeStyle=col;c.stroke()}
}
function cut(p,f){save(()=>{poly(p);c.clip();f()})}
function line(p,col,w=1){
 c.beginPath();c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1]);c.strokeStyle=col;c.lineWidth=w;c.stroke()
}
function pathD(d,fill,lw=0,col=fill){
 let p=new Path2D(d);if(fill){c.fillStyle=fill;c.fill(p)}
 if(lw){c.lineWidth=lw;c.strokeStyle=col;c.stroke(p)}
 return p
}
function rect(x,y,w,h,m){c.fillStyle=m;c.fillRect(x,y,w,h)}
function oval(x,y,rx,ry,m,w=0,col=m,a=0){
 c.beginPath();c.ellipse(x,y,rx,ry,a,0,tau);if(m){c.fillStyle=m;c.fill()}
 if(w){c.lineWidth=w;c.strokeStyle=col;c.stroke()}
}
function spot(x,y,r,col){oval(x,y,r,r,col)}
function stops(g,arr){arr.forEach((q,i)=>Array.isArray(q)?g.addColorStop(q[0],q[1]):g.addColorStop(i/(arr.length-1),q));return g}
function grad(x,y,z,v,...arr){return stops(c.createLinearGradient(x,y,z,v),arr)}
function halo(x,y,w,h,...colors){
 at(x,y,()=>rect(-1,-1,2,2,stops(c.createRadialGradient(0,0,0,0,0,1),colors)),0,w,h)
}
function img(k,...p){if(!images[k])throw Error('缺图层 '+k);c.drawImage(images[k],...p)}
function canvas(w,h,draw){let b=createCanvas(w,h),old=c;c=b.getContext("2d");c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';draw(b);c=old;return b}
function noise(name,w=384){
 let start=rng;seed(45321)
 const tile=canvas(w,w,()=>{
 for(let i=0;i<6700;i++){
  let x=rnd(-13,w+2),y=rnd(-13,w+2),d=rnd()**4*17+1,f=rnd(.12,.55)*d
  let col=rnd()>.48?'#fff3d5':'#150e21'
  c.globalAlpha=rnd(.035,.19)
  poly([x,y,x+f*.4,y-f*.8,x+d*.8,y-f,x+d,y-f*.4,x+d*.8,y+f*.25,x+d*.28,y+f*.2],col)
 }
 for(let i=0;i<59000;i++){
   let col=rnd()>.55?'#f9e0b5':'#080a19'
   c.globalAlpha=rnd(.02,.30);rect(rnd(0,w),rnd(0,w),rnd(.4,1.5),rnd(.3,1.4),col)
 }
 });rng=start;paints[name]=tile
}
function tooth(x,y,w,h,str=.58){
 let p=c.createPattern(paints.paper,'repeat')
 op(str,()=>rect(x,y,w,h,p))
}
function weather(str=.45){comp('source-atop',()=>tooth(-2000,-1600,6000,5000,str))}
function scar(x,y,w,h,v,n,tilt=0){
 for(let i=0;i<n;i++){
  let a=x+rnd(0,w),b=y+rnd(0,h),l=v*(.1+rnd()**2),s=l*rnd(.06,.45)
  op(rnd(.02,.14),()=>poly([a,b,a+l*.5,b-s+tilt*l*.5,a+l,b+tilt*l,a+l*.3,b+s+tilt*l*.3],pick(['#ebce96','#ffa663','#9db1ae','#100e1b','#000005'])))
 }
}
function edge(x,y,u,v,col,w=1,spread=.12){
 let l=Math.hypot(u-x,v-y),a=Math.atan2(v-y,u-x)
 at(x,y,()=>{
  for(let t=0;t<l;){
   let d=Math.min(l,t+rnd(1,31)),h=rnd(.1,w)
   if(rnd()>.14)poly([t,0,d,-h*.45,d,-h*.9,t+h,-h],col)
   t=d+rnd(0,spread*30)
  }
 },a)
}
function bolt(x,y,d=2,shine=true){
 spot(x+d*.38,y+d*.65,d*1.29,'#17141ab8');spot(x,y,d*1.15,'#292127')
 spot(x,y-.1,d,shine?'#75574a':'#413736');poly([x-d,y,x-.6*d,y-.85*d,x+.66*d,y-.87*d,x+d,y-.26*d,x,y-.36*d],shine?'#c49468':'#72645d')
}
function rail(x1,y1,x2,y2,h,w=3,hi='#998878',lo='#2b2325'){
 let n=Math.ceil((x2-x1)/93)
 for(let i=0;i<=n;i++){
  let x=lerp(x1,x2,i/n),y=lerp(y1,y2,i/n)
  line([x,y,x,y-h],lo,w);line([x-w*.38,y-h,x-w*.38,y-5],hi,w*.25)
  rect(x-w,y-h-1,2*w,2*w,lo);rect(x-w,y-w*1.6,2*w,1.6*w,lo)
  bolt(x,y-h+2,w*.45)
 }
 line([x1-w,y1-h,x2+w,y2-h],lo,w*1.3);edge(x1-w,y1-h-1,x2+w,y2-h-1,hi,.99)
 line([x1,y1-h*.48,x2,y2-h*.48],lo,w*.61)
}
function ladder(x,y,z,w=23,r=18){
 for(let k of [-1,1]){
  let u=x+k*w*.5;line([u,y-9,u,z+10],'#241d20',4)
  line([u-1,y-10,u-1,z+9],'#806552',.85)
  for(let t=y;t<=z;t+=r*4){rect(u-3,t-2,6,6,'#493933');bolt(u,t,1)}
 }
 for(let t=y;t<=z;t+=r){
  let a=x-w*.5,b=x+w*.5;line([a,t,b,t],'#2b2425',3.8)
  edge(a,t-1,b,t-1,'#9a8070',.88)
 }
}

