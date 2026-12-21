/* THE BELL-PIT    |    drawn components, 100 units per person, positive Y down
 * Build this script with node and @napi-rs/canvas. No external textures. */
const {createCanvas, Path2D}=require('@napi-rs/canvas'),fs=require('node:fs'),path=require('node:path')
const root=path.resolve(__dirname,'../../'), folder=path.resolve(__dirname,'../BellPit')
const out=folder+'/art', catalog={}
fs.mkdirSync(out,{recursive:true})
let c,ctx,W,H,s=783, pi=Math.PI, tau=2*pi
const rand=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296},rng=(lo,hi)=>lo+rand()*(hi-lo),pick=a=>a[Math.floor(rand()*a.length)]
const repeat=(n,f)=>{for(let i=0;i<n;i++)f(i)}
function rgb(col){let n=parseInt(col.replace('#',''),16);return [n>>16,(n>>8)&255,n&255]}
const mix=(a,b,t)=>{let B=rgb(b);return '#'+rgb(a).map((v,i)=>Math.max(0,Math.min(255,Math.round(v*(1-t)+B[i]*t))).toString(16).padStart(2,'0')).join('')}
const lit=(a,v)=>mix(a,v>0?'#f7e8cd':'#070b12',Math.abs(v))
function alpha(k,f){ctx.save();ctx.globalAlpha*=k;f();ctx.restore()}
function move(x,y,f,angle=0,sx=1,sy=sx){ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.scale(sx,sy);f();ctx.restore()}
function shape(a){if(a instanceof Path2D)return a;if(typeof a=='string')return new Path2D(a);let p=new Path2D();p.moveTo(a[0],a[1]);for(let i=2;i<a.length;i+=2)p.lineTo(a[i],a[i+1]);return p}
function clip(a,f){ctx.save();ctx.clip(shape(a));f();ctx.restore()}
function line(a,col,w=1){ctx.lineWidth=w;ctx.strokeStyle=col;ctx.stroke(shape(a))}
function fill(a,col,stroke,w=1){let p=shape(a);ctx.fillStyle=col;ctx.fill(p);if(stroke)line(p,stroke,w)}
function box(x,y,w,h,col){ctx.fillStyle=col;ctx.fillRect(x,y,w,h)}
function oval(x,y,a,b,col,stroke,width=1,turn=0){let p=new Path2D();p.ellipse(x,y,Math.max(a,.01),Math.max(b,.01),turn,0,tau);fill(p,col,stroke,width)}
function stops(g,v){v.forEach((a,i)=>{if(Array.isArray(a))g.addColorStop(a[0],a[1]);else g.addColorStop(i/(v.length-1),a)});return g}
function lin(x,y,X,Y,...cols){return stops(ctx.createLinearGradient(x,y,X,Y),cols)}
const ver=(y,h,...a)=>lin(0,y,0,y+h,...a),hor=(x,w,...a)=>lin(x,0,x+w,0,...a)
function pool(x,y,r,col,a=1,ratio=1){move(x,y,()=>{let g=stops(ctx.createRadialGradient(0,0,0,0,0,r),[col+'ff',col+'6f',col+'1b',col+'00']);alpha(a,()=>box(-r,-r,2*r,2*r,g))},0,1,ratio)}
function carve(x,y,w,h,a=1,l=1,n=1){
 let count=Math.round(w*h/130*n)
 repeat(count,i=>{let X=rng(x,x+w),Y=rng(y,y+h),len=rng(1,14)*l,t=rng(.24,1.15)
 alpha(a*rng(.04,.28),()=>fill([X,Y,X+len,Y-t,X+len*.76,Y+t*.1,X-len*.05,Y+t],rand()>.45?'#fff5da':'#050810'))})
}
function chip(x,y,w,h,n,co='#18191d',shine='#e1cfab',k=1){
 repeat(n,i=>{let X=x+rand()*w,Y=y+rand()*h,r=rng(.2,1.0)**1.9*k,dx=r*rng(2,12),dy=r*rng(1,4)
 alpha(rng(.18,.72),()=>{fill([X,Y,X+dx*.42,Y-dy*.5,X+dx,Y,X+dx*.35,Y+dy,X-dx*.3,Y+dy*.3],co);line([X-dx*.22,Y+dy*.4,X+dx*.35,Y+dy,X+dx*.81,Y+.3],shine,Math.max(.3,r*.92))})})
}
function grain(p=1){
 let im=ctx.getImageData(0,0,c.width,c.height),d=im.data
 for(let i=0;i<d.length;i+=4)if(d[i+3]){
 let t=(rand()+rand()+rand()-1.5)*p*(3.5+d[i]*.042)
 d[i]+=t;d[i+1]+=t;d[i+2]+=t
 }
 ctx.putImageData(im,0,0)
}
function tile(id,w,h,draw,scale=1,noise=1){
 s=12345;for(let a of id)s=(s*33+a.charCodeAt(0))>>>0
 W=w;H=h;c=createCanvas(Math.round(w*scale),Math.round(h*scale));ctx=c.getContext('2d');ctx.scale(scale,scale);ctx.lineJoin='round'
 draw();if(noise)grain(noise)
 fs.writeFileSync(out+'/'+id+'.png',c.toBuffer('image/png'))
 catalog[id]=[w,h,scale];ctx=null;c=null
}
const dark='#141820',ink='#17191e',copper='#80644b',pat='#476462',iron='#394047',stone='#776966',pale='#c2b7a0'
function bolt(x,y,r=3,base='#726150'){
 oval(x+.5,y+r*.45,1.22*r,1.16*r,'#141418')
 oval(x,y,r,r,ver(y-r,2*r,lit(base,.42),base,lit(base,-.55)))
 oval(x-r*.22,y-r*.6,r*.54,r*.21,lit(base,.77));if(r>4)line([x-r*.48,y+r*.27,x+r*.48,y-r*.27],dark,r*.24)
}
function sign(x,y,k,col){move(x,y,()=>{for(let i of [-1,0,1])fill([i*5-1,-11+3*Math.abs(i),i*5+1,-11+3*Math.abs(i),i*5+.86,4,i*5,5,i*5-.86,4],col);fill([-8,7,8,7,5,12,-5,12],col)},0,k)}
function strap(x,y,w,h,base=iron,stud=0){
 let V=h>w,len=V?h:w,t=V?w:h
 move(x+(V?w:0),y,()=>{
 box(0,0,len,t,ver(0,t,lit(base,.35),[.07,lit(base,-.25)],[.14,lit(base,.11)],[.72,base],[.84,lit(base,-.23)],[.89,lit(base,.09)],lit(base,-.8)))
 carve(0,1,len,t-2,.8)
 chip(0,0,len,t,Math.round(len*t/260),lit(base,-.64),lit(base,.54),.7)
 if(stud>0)for(let i=t*.4;i<len-t*.2;i+=stud)bolt(i,t*.5,Math.min(t*.19,3.6))
 },V?pi/2:0)
}
function beam(x,y,X,Y,t,base=iron,stud=0){
 move(x,y,()=>strap(0,-t*.5,Math.hypot(X-x,Y-y),t,base,stud),Math.atan2(Y-y,X-x))
}
function post(x,y,w,h,color=pat){
 box(x,y,w,h,hor(x,w,lit(color,-.78),[.07,lit(color,-.12)],[.18,lit(color,.22)],[.23,lit(color,.52)],[.26,lit(color,.25)],[.44,lit(color,.03)],[.72,lit(color,-.45)],[.92,lit(color,-.5)],lit(color,.05)))
 move(x+w,y,()=>carve(0,0,h,w,.72,2.2,.9),pi/2)
 chip(x,y,w,h,Math.round(w*h/180),lit(color,-.43),lit(color,.24))
}
function flange(x,y,w,h,b=iron){
 post(x-w*.58,y-h*.5,w*1.16,h,b)
 for(let f of [-.46,.32])post(x-w*.64,y+f*h,w*1.28,.14*h,lit(b,.08))
 for(let i of [-.4,0,.4])bolt(x+w*i,y,h*.128)
 box(x-w*.5,y+h*.5,w,h*.76,ver(y+h*.5,h*.76,'#0d1018aa','#0d101800'))
}
function masonry(x,y,w,h,col=stone,bw=53,bh=24,age=1){
 clip([x,y,x+w,y,x+w,y+h,x,y+h],()=>{
 box(x,y,w,h,lit(col,-.68))
 for(let j=0;j<h/bh;j++){
   let xx=x-bw*rng(.15,.72),yy=y+j*bh
   while(xx<x+w){
   let len=bw*rng(.66,1.45),u=xx+len,v=yy+bh,cell=lit(col,rng(-.19,.13)),e=rng(.3,3)*age
   let P=[xx+1,yy+e,xx+len*.16,yy+.55,u-e,yy+1,u-.45,v-3,u-1-e,v-1,xx+e,v-.5,xx+.6,v-bh*.4]
   fill(P,ver(yy,bh,lit(cell,.045),cell,lit(cell,-.115)))
   line(P.slice(0,6),lit(cell,rng(.07,.28)),.9)
   if(rand()<.5)line([xx+1,yy+e,xx+1,yy+bh*.62],lit(cell,.15),.74)
   alpha(.32,()=>fill([xx+1,v-e,xx+len*.5,v-e*1.18,u*.5+xx*.5,yy+e,u-1,yy+bh*.27,u-1,v-1,xx+1,v],lit(cell,-.25)))
   chip(xx,yy,len,bh,Math.ceil(len*bh/260)*age,lit(cell,-.48),lit(cell,.35),age*.91)
   if(rand()<.32*age){
    let a=xx+len*rand();line([a,yy,a-3,yy+bh*.31,a+.7,yy+bh*.43,a-4,yy+bh*.76,a-5,v-1],lit(col,-.37),.9)
   }
   xx=u
   }
 }
 carve(x,y,w,h,.65,1.8,.67)
 repeat(w/6,i=>{let a=x+rand()*w,v=rng(.05,.97)*h;alpha(rng(.025,.18),()=>box(a,y,rng(.4,10),v,ver(y,v,'#080d14ff','#080d1400')))})
 })
}
function chain(x,y,h,t=30,col=copper,broken=false){
 let Y=0,i=0
 while(Y<h-.77*t){
 let a=t*(i%2?.2:.48),b=t*.772,w=t*.21
 move(x,y+Y,()=>{
 let frame='M '+(-a*.56)+' 0 Q '+(-a)+' 0 '+(-a)+' '+(w*.92)+' V '+(2*b-w)+' Q '+(-a)+' '+(2*b)+' '+(-a*.45)+' '+(2*b)+' H '+a*.45+' Q '+a+' '+2*b+' '+a+' '+(2*b-w)+' V '+w+' Q '+a+' 0 '+a*.45+' 0 Z'
 line(frame,lit(col,-.81),w*1.26)
 line(frame,hor(-a-w*.5,2*a+w,lit(col,.12),[.1,lit(col,.36)],[.23,col],[.42,lit(col,-.63)],[.78,lit(col,-.32)],lit(col,.15)),w)
 if(i%2)box(-t*.097,t*.1,t*.19,1.3*t,hor(-t*.1,t*.2,col,lit(col,-.54)))
 line([-a-.13*w,w+a*.08,-a-w*.25,t*.68],lit(col,.48),Math.max(.75,w*.144))
 for(let f of [-1,1])chip(f*a-w*.42,w,w*.78,b*1.25,6,'#192727',lit(col,.46),t*.021)
 if(broken&&Y+t*1.9>=h)fill([-a,2*b,a*.26,2*b-w*.33,a,2*b+w*.48,0,2*b+w*.19,-a*.36,2*b+w*.65],lit(col,.34))
 })
 i++;Y+=t*1.093
 }
}
function bracket(x,y,w,h,side=1,co=iron){
 move(x,y,()=>{
 const edge='M0 0 H'+w+' Q'+w*.39+' '+h*.12+' 0 '+h+'Z'
 fill(edge,lit(co,-.58),lit(co,-.23),4)
 for(let i=0;i<3;i++){
 let v=i/3.2
 let a='M '+(.08*w)+' '+(h*(.82-.48*v))+' Q '+(w*(.27-.18*v))+' '+(h*(.13-.08*v))+' '+(w*(.8-.6*v))+' '+h*.07
 line(a,lit(co,.16),Math.max(2,.042*h));line(a,co,.028*h)
 }
 beam(0,0,w,0,8,co,18);beam(0,0,0,h,9,co,22)
 fill([0,0,.22*w,0,.1*w,h*.27,0,h*.32],lit(co,.08),lit(co,-.56),2)
 bolt(w*.058,h*.087,Math.max(2,.035*h))
 },0,side,1)
}
function arch(x,y,w,h,point=.38){
 return 'M'+x+' '+(y+h)+'V'+(y+w*point)+'Q'+x+' '+(y+w*.14)+' '+(x+w*.5)+' '+y+' Q'+(x+w)+' '+(y+w*.14)+' '+(x+w)+' '+(y+w*point)+'V'+(y+h)
}
function lancet(x,y,w,h,col,glass,divs=3){
 move(x,y,()=>{
 let mask=arch(0,0,w,h,.58)
 fill(mask,ver(0,h,lit(glass,-.32),glass,lit(glass,-.35)))
 clip(mask,()=>{
 let q=w/divs
 for(let i=0;i<divs;i++){
 let xx=i*q
 alpha(.46,()=>box(xx,0,q,h,lit(glass,rng(-.37,.21))))
 line(arch(xx,w*.42,q,h,.58),lit(col,-.5),w*.031)
 line([xx,0,xx,h],col,w*.027)
 }
 for(let i=-1;i<10;i++)line([0,w*.34*i+w*.19,w,w*.34*i+w*.19],lit(col,-.33),Math.max(1,w*.015))
 oval(w*.5,w*.31,w*.158,w*.17,lit(glass,.15),lit(col,-.12),w*.052)
 sign(w*.5,w*.304,w/95,col)
 carve(0,0,w,h,.35)
 })
 line(mask,lit(col,-.42),w*.155);line(mask,lit(col,.14),w*.098);line(mask,col,w*.076);line(mask,lit(col,-.27),w*.032)
 fill([w*.4,-w*.06,w*.6,-w*.06,w*.57,w*.118,w*.43,w*.118],lit(col,.25),lit(col,-.37),1)
 strap(-w*.13,h-6,w*1.26,10,col)
 })
}

