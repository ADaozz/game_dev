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


function bell(x,y,w,h,col=pat,large=false){
 move(x,y,()=>{
 const panel='M-10 2 C-22 4 -24 6 -27 18 C-34 38 -26 59 -49 78 L-50 84 Q0 99 50 84 L49 78 C26 59 34 38 27 18 Q25 3 10 2 Z'
 fill(panel,hor(-50,100,lit(col,-.6),[.18,lit(col,-.14)],[.29,lit(col,.23)],[.34,lit(col,.41)],[.42,lit(col,.05)],[.6,lit(col,-.17)],[.74,lit(col,-.62)],lit(col,.17)),lit(col,-.62),1.3)
 clip(panel,()=>{
  carve(-50,0,100,92,.65,.35,5)
  for(let i=0;i<16;i++){let a=rng(-37,37);alpha(rng(.04,.24),()=>box(a,10,rng(.32,2),rng(3,64),'#131b21'))}
  for(let j of [9,12,17,20,63,66,72,81]){
  let a='M-53 '+j+' Q0 '+(j+12)+' 53 '+j
  line(a,lit(col,-.57),j==72?6:2);move(0,-.63,()=>line(a,lit(col,.24),j==72?4.1:.58))
  }
  repeat(11,i=>{let a=6*(i-5);fill([a,21,a+2,24,a,26,a-2,24],lit(copper,.15))})
  chip(-41,9,82,77,405,lit(col,-.55),'#b49b72',.24)
  sign(-7,43,.97,lit(col,-.39))
  if(large)for(let i of [-1,1])for(let j=0;j<3;j++)line('M'+(i*16)+' 1 Q'+i*27+' 33 '+i*(24+j*3)+' 64',i<0?lit(copper,.32):lit(copper,-.42),.78)
 })
 oval(0,84,50,8,'#15181b',lit(col,.26),1.4)
 oval(0,85,46,5,'#0f1215',lit(col,-.29),.62)
 fill([-3,82,3,82,2,94,4,97,2,100,-2,100,-4,97,-2,94],hor(-3,6,col,lit(col,-.73)))
 },0,w/100,h/100)
}
function blade(x,y,w,h,col,west){
 move(x,y,()=>{
 let p=[-w*.7,0,-w*.56,-h*.2,-w*.41,-h*.58,-w*.36,-h*.84,w*.13,-h,w*.16,-h*.72,w*.43,-h*.63,w*.55,-h*.22,w*.92,0]
 fill(p,hor(-w*.45,w*.95,col,lit(col,.12),lit(col,-.25)))
 clip(p,()=>{for(let i=-3;i<5;i++)strap(i*w*.154,-h,w*.054,h,lit(col,-.09))
 for(let k of [.25,.37,.66])box(-w*.53,-h*k,w*1.2,w*.07,lit(col,-.21))
 if(w>66){lancet(-w*.21,-h*.53,w*.42,h*.22,col,lit(col,-.47));carve(-w*.72,-h,w*1.4,h,.28,.6)}})
 if(west){beam(-w*.3,-h*.83,-w*.35,-h*1.04,Math.max(.9,w*.033),col);line([-w*.33,-h*1.01,-w*.83,-h],lit(col,.15),.68)}
 })
}
function gallery(x,y,k=1,col='#636b76',detail=false){
 move(x,y,()=>{
 let span=320
 fill([-136,2,-93,31,-88,156,-120,332,134,332,117,157,68,20,137,8],lin(-92,22,92,33,lit(col,-.19),col,lit(col,.16),lit(col,-.06)))
 for(let i=0;i<19;i++){let X=rng(-84,80);fill([X,3,X+rng(1,14),4,X+rng(-17,14),rng(24,260)],lit(col,rng(-.16,.13)))}
 blade(-100,0,56,280,col,true);blade(90,0,49,220,col,false)
 for(let t of [-1,1]){let X=t*97
 beam(X,-152,t*44,-134,6,col);beam(X,-92,t*59,-145,6,col)
 beam(0,0,t*107,-44,8,lit(col,-.1))
 }
 for(let a of [0,-6])strap(-162,a,324,5,lit(col,-.11))
 strap(-131,-160,257,9,lit(col,-.18))
 for(let i=-6;i<=6;i++)beam(i*17,-151,i*17+8,-160,1.7,col)
 for(let i of [-1,0,1]){beam(i*16,-151,i*13,-125,3.4,lit(col,-.26))}
 let m='M-17 -128 Q-25 -122 -34 -118 L-32 -112 Q-18 -91 -18 -72 V-47 Q-15 -27 -6 -23 V-18 H6 V-23 Q15 -27 18 -47 V-72 Q18 -91 32 -112 L34 -118 Q25 -122 17 -128 Z'
 fill(m,hor(-33,66,col,lit(col,.15),lit(col,-.33),col),lit(col,-.24),1)
 for(let a of [-116,-109,-97,-76,-45,-33])line([-28*(a< -94?1:.68),a,0,a+4,28*(a< -94?1:.68),a],lit(col,-.2),1.7)
 for(let i of [-1,1,-2,2])line('M'+i*2+' -18 V-10 L'+i*8+' -7 V0',lit(col,-.3),2.3)
 beam(114,-45,189,-55,4,col);beam(115,-9,174,-52,4,col);line([191,-52,183,-30,178,-23],col,1.3);line([130,-45,163,-37,182,-53],col,1.6)
 if(detail)sign(0,-66,1,col)
 },0,k)
}
function crag(x,y,w,h,co,n=20){
 let p=[x,y+h,x,y+rand()*h*.2],Y=y
 for(let i=0;i<n;i++){
 let X=x+i*w/n;Y=Math.max(y-h*.1,Math.min(y+h*.2,Y+rng(-.093,.095)*h))
 p.push(X,Y,X+w/n*.64,Y-rng(0,13))
 }
 p.push(x+w,Y+21,x+w,y+h)
 fill(p,ver(y,h,lit(co,.05),co,lit(co,-.16)))
 clip(p,()=>{
 repeat(n*3,i=>{let X=rng(x,x+w),v=rng(y-100,y+h*.8),len=w/n*rng(.15,1.5),q=rng(-15,15)
 fill([X,v,X+len,v+rng(-80,80),X+len+q,v+h*.57,X+q*.32,v+h*.72],ver(v,h*.7,lit(co,rng(-.27,.15)),co))
 if(rand()>.43)line([X+len,v,X+len+q,v+h*.45],lit(co,.08),rng(.4,2))
 })
 carve(x,y,w,h,.22,1.3,.13)
 })
}
function roof(x,y,w,h,col,litwin=false){
 move(x,y,()=>{
 let gap=Math.max(6,w/5.6)
 box(0,0,w,h,hor(0,w,lit(col,-.12),col,lit(col,.08),lit(col,-.2)))
 fill([-4,0,w*.16,-w*.37,w*.71,-w*.44,w+5,1],lit(col,-.2))
 box(w*.55,-w*.52,.074*w,.35*w,lit(col,-.13))
 for(let j=0;j<h/gap*.67;j++){
  for(let i=0;i<w/gap-.8;i++){
   let X=gap*(i+.52),Y=gap*(j*1.5+.3),a=litwin&&rand()<.14
   box(X,Y,gap*.51,gap*.86,a?pick(['#c59362','#a88361','#dcb78b']):lit(col,-.38))
   if(a&&w>38){box(X+gap*.22,Y,.75,gap*.86,col);pool(X+gap*.25,Y+gap*.4,gap*.91,'#e0a36f',.23)}
   line([X,Y+gap*.88,X+gap*.51,Y+gap*.88],lit(col,.17),.84)
  }
  box(0,j*gap*1.5,w,1.5,lit(col,-.3))
 }
 })
}
function cable(x,y,X,Y,bow,col,size=1){
 let p='M'+x+' '+y+' Q'+(x+X)/2+' '+((y+Y)/2+bow*2)+' '+X+' '+Y
 line(p,col,size)
}
function chapel(x,y,k,col){
 move(x,y,()=>{
 let structure='M-172 170V0 H172V170H143Q131 26 0 23 Q-131 26 -143 170Z'
 fill(structure,ver(0,160,lit(col,.12),col,lit(col,-.24)))
 line('M-152 178 Q-128 34 0 12 Q128 34 152 178',lit(col,-.26),6)
 for(let i of [-1,1]){
 let X=i*92
 box(X-19,-126,38,126,col);strap(X-24,-131,48,7,lit(col,-.2))
 lancet(X-11,-117,22,46,col,lit(col,-.48))
 for(let j of [-1,1])box(X+j*18-2,-142,4,142,lit(col,-.18))
 fill([X,-60,X+i*66,-9,X+i*56,-6,X,-43],lit(col,-.28))
 }
 let dome='M-79 -31 Q-70 -75 -28 -91 L-14 -85 L-8 -72 L-2 -87 L9 -82 L19 -95 Q65 -80 79 -31 Z'
 fill(dome,hor(-79,158,lit(col,.16),lit(col,.24),col,lit(col,-.26)))
 for(let i of [-1,1]) for(let a=0;a<4;a++)line('M'+(i*23)+' -91 Q'+(i*(38+a*8))+' -72 '+i*(29+a*15)+' -27',lit(col,-.26),2.6)
 strap(-84,-31,168,9,lit(col,.03));box(-77,-22,154,23,col)
 for(let i=-5;i<=5;i++)box(i*12-3,-18,6,15,lit(col,-.36))
 strap(-169,0,338,9,col)
 },0,k)
}
function outdoors(){
 tile('sky',2400,1300,()=>{
 box(0,0,W,H,ver(0,H,'#505768','#a1a3a7','#c2c3bc','#95969a','#6c7075'))
 pool(1420,480,720,'#ece7d4',.87,.84)
 repeat(140,i=>{let x=rng(0,W),y=rng(0,740),r=rng(50,360)
 pool(x,y,r,y<230?'#3e4857':pick(['#faf8e7','#66727d','#c0beba']),rng(.1,.55),rng(.08,.42))})
 },1,.62)
 tile('crown',460,620,()=>gallery(205,284,1,'#5c646e',true),2,.6)
 tile('church',480,495,()=>chapel(240,215,1.26,'#65616a'),2,.72)
 tile('cliffs',2650,1450,()=>{
 for(let j=0;j<3;j++)for(let side of [-1,1]){
  let x=side<0?-195:2650,co=['#808791','#656b76','#484e58'][j]
  move(x,0,()=>{
  for(let i=0;i<9;i++){
    let X=1200-112*i-j*116,Y=840-i*63+j*160+rng(-63,72)
    crag(X,Y,238,1470-Y,co,9)
    let n=rng(2,6)
    for(let a=0;a<n;a++){let w=rng(23,57),h=rng(32,104);roof(X+33*a,Y+.11*h-h,w,h,lit(co,rng(-.09,.07)),j>0)}
    box(X-7,Y+1,240,8,lit(co,-.2))
    for(let a=0;a<5;a++){line([X+31*a,Y+6,X+22+31*a,Y+46],lit(co,-.35),3)}
    if(i%3===0){box(X+19,Y-133,9,145,co);box(X+8,Y-130,80,5,co);line([X+27,Y-113,X+54,Y-126],co,3)}
  }
  },0,-side,1)
 }
 for(let j=0;j<2;j++){
 let a=432+j*340,b=1010-j*260
 cable(0,a,2650,b,108,'#363942',2);cable(0,a+8,2650,b+8,108,'#363942',1)
 for(let i=0;i<10;i++){let t=(i+.05)/10,x=t*2650,y=a*(1-t)+b*t+t*(1-t)*432
 line([x,y,x-11,y+32,x+11,y+32,x,y],'#333842',2)
 fill([x-15,y+31,x+15,y+31,x+11,y+49,x-11,y+49],'#373b41')
 }}
 },1,.82)
}
function organ(x,y,w,h){
 move(x,y,()=>{
 for(let i=0;i<6;i++){let a=i*w/6,r=w/6-2,t=h-i*38
 post(a,-t,r,t,i%2?'#49605d':'#766649');flange(a+r*.5,-t+10,r,14,'#574941');flange(a+r*.5,-92,r,20,'#51483c')
 fill([a+4,-t*.32,a+r-4,-t*.32,a+r*.7,-t*.32+22,a+r*.25,-t*.32+24],'#13171c');line([a+3,-t*.32,a+r-4,-t*.32],'#d4b683',1.6)
 }
 for(let i=0;i<=6;i++)post(w*i/6-3,-h+i*38-2,6,h-i*38,'#69513d')
 strap(-15,-114,w+30,20,'#58483d',21)
 for(let i=0;i<5;i++)bracket(i*w/6,-93,48,48,1,'#5d5043')
 strap(-9,-66,w+17,66,'#38302b')
 for(let i=0;i<12;i++)post(i*w/12,-52,7,42,'#796044')
 strap(-12,-12,w+24,12,'#79664f',19)
 beam(-15,-h-13,w+18,-h+206,16,'#62513d',35)
 })
}
function hall(){
 tile('apse',2500,1280,()=>{
 move(1250,1090,()=>{
 let wall=[-1400,-1190,-565,-1120,-387,-973,-326,-910,-253,-876,-238,-810,-187,-818,-163,-792,-140,-797,-103,-764,-69,-786,-34,-760,29,-780,45,-758,62,-779,105,-782,136,-815,187,-811,209,-854,294,-912,390,-1044,720,-1190,1400,-1190,1400,250,-1400,250]
 clip(wall,()=>{
 masonry(-1250,-1100,2500,1310,'#615558',105,61,.65)
 box(-1250,-1150,2500,1360,ver(-960,1080,'#15171d80','#5b494869','#171a22bf','#16171a'))
 for(let side of [-1,1])move(0,0,()=>{
  let curve='M1350 -540 Q610 -908 280 -1060 Q225 -863 0 -760'
  for(let i=0;i<9;i++)move(0,i*14,()=>{line(curve,lit('#554c4d',rng(-.3,.04)),15);line(curve,'#887473',1)})
  for(let k=0;k<3;k++){
    let x=180+322*k,ht=613+52*k
    let a=arch(x-124,-ht,248,ht,.59)
    fill(a,ver(-ht,ht,'#191a21','#3d3637','#161821'),'#82716a',31)
    line(a,'#37333a',23);line(a,'#514747',16);line(a,'#998074',2)
    clip(a,()=>{
     masonry(x-124,-ht,248,ht,'#413b40',57,28)
     box(x-124,-ht,248,ht,ver(-ht,ht,'#0c1018da','#181a2366','#14161cef'))
     if(k===1)lancet(x-69,-ht+48,138,411,'#383738','#858786')
     else{
      let b='M'+(x-67)+' '+(-ht+109)+' V-213 L'+(x-36)+' -236 L'+(x-4)+' -167 L'+(x+68)+' -202 V'+(-ht+86)+' Z'
      fill(b,ver(-ht+86,ht-153,'#716060','#463437','#292428'))
      sign(x,-ht+242,6.75,'#a08666')
      clip(b,()=>{carve(x-70,-ht,145,ht,.91,1,3);chip(x-75,-ht,150,ht,320,'#29232a','#93806c',1.3)})
      line([x-86,-ht+99,x+86,-ht+83],'#826b50',5)
     }
    })
    post(x+129,-ht+100,63,ht-100,'#655958');strap(x+117,-ht+126,89,18,'#756560')
    for(let m of [-1,1])bracket(x+162,-ht+22,154,123,m,'#604f48')
    for(let a of [0,1])strap(x+116+a*5,-36-a*21,92-a*10,24,'#746662')
  }
  let flank='M322 -1094 Q345 -810 775 -679 Q520 -594 445 -373 Q514 -647 222 -686 Q298 -741 322 -1094 Z'
  fill(flank,lin(314,-877,598,-581,'#8b7370','#544747','#69595a','#9e8279','#594e4f'),'#252632',4)
  clip(flank,()=>{
   for(let i=0;i<13;i++){let X=306+i*18;line('M'+X+' -1058 Q'+(X-170)+' -792 '+(453+i*23)+' -545','#42383d',1.5)}
   carve(190,-982,548,586,.74,1.7,1.5);chip(186,-966,600,580,440,'#28242a','#d3b9a5',2.1)
  })
  for(let i=0;i<4;i++){
   let p='M'+(298+i*11)+' -1100 Q'+(328+i*11)+' -770 '+(765+i*10)+' '+(-682-i*5)
   line(p,'#3c3538',12);line(p,'#927e72',6);line(p,'#584745',3)
  }
  fill([635,-800,780,-831,739,-632,694,-630],ver(-812,190,'#514447','#917c71','#514247'),'#322a2d',5)
  sign(706,-706,2.77,'#322d32')
 },0,side,1)
 post(-28,-718,56,711,'#847673')
 for(let j of [-1,0,1])box(-2+j*12,-623,4,416,'#403a40')
 fill([-26,-199,26,-199,18,-183,-18,-183],'#42393b')
 box(-1250,-1100,2500,1260,hor(-1100,2200,'#0c1119cf','#28334139','#abb4b72c','#20233047','#0e121bce'))
 pool(-22,-700,777,'#bab7ad',.44)
 pool(-83,-144,627,'#879092',.34,.72)
 })
 line(wall.slice(0,-4),'#a68d7b',6)
 for(let i=2;i<wall.length-6;i+=2){
 let x=wall[i],y=wall[i+1],X=wall[i+2],Y=wall[i+3]
 fill([x,y,X,Y,X-6,Y+15,x+4,y+38],lit(stone,rng(-.23,.26)),'#413a41',1)
 line([x,y,X,Y],'#ddd6c8',2)
 }
 })
 },1,1.4)
 tile('pipes',283,720,()=>organ(24,712,233,650),1.2,1.2)
 tile('gate',94,436,()=>{
 strap(14,9,65,420,'#3c3736',33)
 for(let i=0;i<4;i++)post(19+i*17,5,9,425,i==0?'#8b7762':'#4c4946')
 for(let i=0;i<7;i++){strap(12,42+i*60,70,10,'#726151',16);line([20,43+i*60,46,18+i*60,72,43+i*60],'#775d44',3)}
 sign(46,216,1.8,pale)
 },1.5)
 tile('dais',450,275,()=>{
 box(0,37,450,205,'#16191f')
 for(let j of [0,1,2]){let X=46+j*152;post(X,71,55,204,'#655342');flange(X+27.5,159,55,31)}
 for(let a=0;a<4;a++)strap(4,46+a*13,442,14,'#49403a',27)
 for(let x=12;x<447;x+=23)post(x,92,14,31,'#594a40')
 strap(1,117,448,19,copper,22)
 masonry(0,0,450,46,'#a29583',84,23,.42);strap(0,1,450,6,'#c7b9a3');strap(0,38,450,8,'#887964')
 for(let i=0;i<3;i++){
  let x=82+143*i
  for(let j=-7;j<=7;j++)box(x+6*j,7,1.76,10+(j%3?0:6),'#584e42')
  sign(x,23,1.22,'#655848')
 }
 carve(0,0,450,7,1,2,3);chip(0,4,450,32,106,'#64514c','#f3e9d9',.67)
 },1.6,1.4)
}


function cobbles(){
 const types={plinth:'#827975',rose:'#96807a',quay:'#545055',deck:'#505258',rivet:'#554941',shale:'#424049',tiles:'#657171',pale:'#aba598',wood:'#665143'}
 for(let [id,col] of Object.entries(types))tile(id,400,248,()=>{
 let metal=['deck','rivet'].includes(id),rock=id==='shale'
 box(0,0,400,248,'#171920')
 if(rock){
  crag(0,4,400,284,col,15)
  for(let i=0;i<12;i++){
   let y=rng(17,190),x=rng(-122,384)
   let v=[x,y,x+109,y-11,x+119,y+6,x+272,y-9,x+174,y+19,x+77,y+24,x+13,y+41]
   fill(v,ver(y,40,lit(col,rng(-.21,.16)),lit(col,-.54)),'#262733',1)
   line(v.slice(0,6),lit(col,.19),1.7)
  }
  fill([-2,0,402,0,401,35,364,28,342,42,235,26,174,44,147,27,82,32,75,42,14,37,-2,54],ver(0,40,lit(col,.14),col))
 }else if(metal){
    for(let x of [0,200]){box(x+2,8,196,232,ver(8,246,'#303138','#282326','#0b1016'));beam(x,148,x+175,8,22,lit(col,-.22),31);beam(x,11,x+165,163,26,lit(col,-.24),22);strap(x+176,0,24,247,lit(col,-.11),24)}
    strap(0,20,400,25,col,28);strap(0,92,400,23,lit(col,-.08),30)
    for(let x of [0,100,200,300]){strap(x+1,0,97,28,col,36);box(x+1,1,93,2,'#a79684')}
 }else if(id=='wood'){
  for(let i=0;i<13;i++){let y=i*19;box(0,y,400,18,ver(y,19,lit(col,.03),lit(col,rng(-.35,.1)),lit(col,-.41)));carve(0,y,400,18,.86,3,2)}
  for(let i of [6,190,366])strap(i,0,20,248,iron,31)
 }else{
   masonry(0,0,400,248,lit(col,-.13),id=='tiles'?21:68,id=='tiles'?21:35)
   masonry(0,0,400,26,col,89,26)
   box(0,26,400,4,lit(col,-.64));box(0,31,400,4,lit(col,.05))
   if(id=='plinth'||id=='rose'||id=='pale')for(let X of [14,114,214,314]){
    fill(arch(X,62,72,190,.43),ver(65,176,lit(col,-.85),lit(col,-.5),lit(col,-.9)),lit(col,.13),5)
    fill(arch(X+4,68,64,190,.51),ver(65,176,'#19181f','#282831','#11141c'),lit(col,-.25),6)
    sign(X+36,66,1.1,'#928166')
   }
 }
 if(!metal){box(0,0,400,5,ver(0,5,lit(col,.54),lit(col,.18),lit(col,-.11)));chip(0,2,400,19,72,lit(col,-.4),lit(col,.62),1)}
 box(0,25,400,223,ver(25,220,'#0b0c1300','#11121b73','#0e1016fb'))
 carve(0,0,400,41,.88,1.52,1.22)
 },1,1.3)
 tile('truss',1200,186,()=>{
 for(let x=0;x<1199;x+=150){
  beam(x,118,x+75,6,18,iron,26);beam(x+75,6,x+150,118,18,'#413d38',26);strap(x+1,23,12,99,iron)
 }
 for(let y of [0,117])strap(0,y,1200,21,y===0?'#716057':iron,25)
 for(let x=0;x<1200;x+=150){strap(x-25,105,52,49,'#534437',21);bolt(x,127,9)}
 for(let i=0;i<12;i++)strap(100*i,0,98,10,'#76695c')
 })
 tile('railing',405,85,()=>{
 for(let x=5;x<405;x+=50){
  let color=x%100===5?copper:iron
  post(x-4,19,8,64,color);flange(x,25,9,9);flange(x,76,13,13)
  if(x%100===5)bolt(x,14,6)
  if(x<355){line('M'+(x+3)+' 45 Q'+(x+13)+' 26 '+(x+25)+' 25 Q'+(x+37)+' 26 '+(x+47)+' 45','#343437',4)
  fill([x+16,27,x+34,27,x+31,39,x+19,39],iron);line([x+25,39,x+25,64],iron,2)}
 }
 strap(0,16,405,6,'#967555');strap(0,66,405,4,iron)
 },1.5)
 tile('suspension',126,670,()=>{
 post(45,0,36,40,'#535456');flange(63,40,63,28)
 chain(63,44,587,54,'#6b5849',true)
 })
 tile('weight',102,650,()=>{chain(51,-2,649,58,'#4b4843')})
 tile('hook',120,153,()=>{
 bracket(19,11,94,86,1)
 strap(12,0,19,104,iron,18);strap(16,2,102,17,copper,21)
 post(77,16,14,69,copper);flange(84,80,27,20)
 oval(84,109,21,24,'#00000000','#1b1918',12)
 oval(84,109,21,24,'#00000000','#a18451',7)
 line([64,110,70,126,84,131,99,122,104,109],'#dfc393',2)
 box(77,128,14,8,copper);bolt(84,78,5)
 },2)
 tile('vent',164,75,()=>{
 let p=[3,27,21,11,144,11,160,27,160,69,4,69]
 fill(p,'#17191c','#8b6349',7);line(p,'#333737',2)
 for(let i=0;i<3;i++){strap(14,17+i*6,135,5,'#74634c')}
 box(14,37,135,29,'#0e1317');box(14,64,135,3,'#8b7560')
 for(let x of [10,153])bolt(x,49)
 },2)
 tile('ladder',96,400,()=>{
 for(let x of [12,83])post(x-5,0,10,402,iron)
 for(let y=5;y<400;y+=25)strap(13,y,70,7,'#726254')
 })
 tile('ear',96,96,()=>{
 let p='M31 9L65 9 67 26Q82 44 78 63Q73 82 48 83 Q22 82 18 63Q13 44 29 26Z'
 line(p,'#1a1718',16);line(p,hor(12,69,'#836349','#d1b387','#674932','#957755'),11)
 line('M18 58 Q25 93 59 81','#ebcfa1',2.5);strap(21,4,54,24,copper,22)
 sign(48,14,.78,'#443222')
 },2)
 tile('stool',90,63,()=>{for(let x of [14,77]){beam(x,19,2*x-44,64,7,copper);post(x-5,14,10,47,'#4f3725')}strap(4,9,82,11,'#836552');strap(10,37,69,7,'#5c4939')},1.5)
 tile('pew',278,115,()=>{
 for(let x of [6,249]){post(x,21,17,93,'#533932');bolt(x+8,97);sign(x+8,52,.7,copper)}
 for(let y of [27,42,57,82])strap(0,y,275,13,'#614636',48)
 beam(13,24,71,79,7,'#543931')
 },1.25)
 tile('bowls',39,31,()=>{
 for(let i=0;i<3;i++)move(19+(i===2?-4:0),20-i*6,()=>{
 fill('M-14 0Q-11 11 -7 10L7 10Q11 10 14 0Z',hor(-14,28,'#6c5f52','#c1b39b','#ddd3c1','#887568','#433932'),'#2c2523',.8)
 oval(0,0,14,2.8,'#574a40','#e5d7b9',1.1);line([-3,0,-6,3,-4,5],'#322c2c',.7)
 chip(-7,3,16,5,7,'#533c36','#c9bfad',.32)
 },i===2?-.21:i===1?.08:0)
 },5)
 tile('lamp',74,117,()=>{
 strap(10,91,54,12,copper,8);post(32,65,10,30,copper)
 fill('M24 16H50 L54 49 48 68H25L19 49Z',ver(16,53,'#c78648','#fff0b8','#ffc76c','#af5f39'),'#3d2b24',3)
 oval(37,47,6,15,'#fff3ca')
 for(let x of [19,55])post(x,16,3,48,'#473626')
 strap(17,64,40,8,'#8a644a')
 fill('M15 17L31 6H44L59 17Z',copper,ink,2);bolt(37,5)
 },2)
 tile('brazier',88,72,()=>{
 for(let x of [16,70])strap(x,38,5,32,iron)
 fill('M6 22L16 55 H70L82 22Z',hor(6,75,iron,'#493429','#272426','#5b4033'),ink,2)
 for(let x=20;x<70;x+=8)line([x,31,x,50],'#c46633',2)
 for(let i=0;i<38;i++){let x=rng(12,78),y=rng(14,28);fill([x-6,y,x-3,y-6,x+3,y-3,x+5,y+3,x,y+7],pick(['#352021','#e78443','#612c21','#f5b45c','#41211b']),'#ac502d',1)}
 strap(3,28,82,7,'#66412d',17);strap(11,52,65,8,iron,13)
 },2)
 tile('desk',218,145,()=>{
 for(let x of [21,178])post(x,88,17,56,'#563d30')
 for(let x of [12,167]){strap(x,92,37,36,'#463529');bolt(x+18,109,4)}
 strap(7,79,207,17,'#6e4b34',43)
 for(let i of [13,16,24,29,48,71,176,189]){post(i,45+i%18,6,38-i%18,'#877053')}
 for(let i of [50,60,78,111,145]){
  oval(i,72,11,9,'#4d3524','#977453',2);oval(i,72,6,6,'#31261e','#ba9161',1)
 }
 strap(121,45,24,37,iron);strap(110,46,42,13,copper,18);line([119,70,162,64,162,78],iron,4)
 },1.6)
 tile('brake',302,302,()=>{
 for(let i=0;i<12;i++)move(151,151,()=>{beam(0,0,130,0,17,'#584b43',20);strap(110,-11,32,22,iron)},i*tau/12)
 for(let r of [133,111,43]){oval(151,151,r,r,'#00000000','#201d20',24);oval(151,151,r,r,'#00000000','#755e47',14);oval(150,149,r-4,r-4,'#00000000','#ac8a61',2)}
 for(let i=0;i<48;i++)bolt(151+133*Math.cos(i*tau/48),151+133*Math.sin(i*tau/48),3)
 bolt(151,151,34);bolt(151,151,15,'#5c5553')
 })
 tile('tap',120,200,()=>{
 post(42,73,36,127,'#555354');flange(60,122,57,18,'#73634d');flange(60,184,74,28)
 for(let i=0;i<5;i++)move(60,66,()=>strap(0,-5,47,10,copper,12),i*tau/5)
 oval(60,66,43,43,'#00000000',ink,12);oval(60,66,43,43,'#00000000','#8a4f40',8);oval(59,65,47,47,'#00000000','#b87a5d',1.2)
 bolt(60,66,12);post(51,144,14,29,copper)
 },1.35)
 tile('gauge',135,145,()=>{
 post(54,94,27,51,iron)
 for(let [r,b] of [[63,iron],[59,copper],[53,'#1e2223'],[50,'#b0a38a']])oval(67,67,r,r,ver(67-r,2*r,lit(b,.14),b,lit(b,-.38)))
 for(let j=0;j<41;j++)move(67,67,()=>box(36-(j%4?0:7),-1,10+(j%4?0:7),2,j>33?'#8b322c':'#2b2929'),pi*.75+pi*1.5*j/40)
 sign(67,88,.84,'#514033')
 line([67,69,106,51],'#5c2a21',3.5);bolt(67,67,6)
 },1.6)
 tile('pipe',122,640,()=>{post(22,0,78,640,'#516458');for(let y of [39,210,448,598])flange(61,y,79,38)})
 tile('gantry',250,812,()=>{
 for(let x of [18,204])strap(x,0,28,812,iron,22)
 for(let y=0;y<743;y+=144){
 beam(35,y,218,y+141,18,iron,22);beam(217,y,33,y+141,18,iron,22)
 strap(10,y+1,230,24,'#534b45',22)
 }
 })
 tile('bell',638,763,()=>{for(let x of [262,319,376])chain(x,-19,136,38);strap(204,112,230,35,iron,24);bell(319,129,609,623,'#756343',true)})
}


// Articulated H=100 game puppets. All coordinates in this file from crown at 0 to sole at 100.
const hide='#473c38',dress='#2d2b30',wool='#afa79f',silver='#bcc4cc',glint='#dcd8cb',bone='#d4c9bb',thistle='#44324c',coal='#10121a'
const f=(a,b,e=ink,w=.38)=>fill(a,b,e,w)
const l=(p,col=glint,w=.34)=>line(p,col,w)
function fabric(x,w,col,k=.16){return hor(x,w,lit(col,-.43),[.14,lit(col,k)],[.38,col],[.56,lit(col,-.27)],[.71,lit(col,k*.68)],[.82,col],lit(col,-.47))}
function metal(x,w,col=iron){return hor(x,w,lit(col,-.63),[.13,lit(col,-.13)],[.23,lit(col,.52)],[.27,col],[.44,lit(col,.08)],[.66,lit(col,-.45)],[.89,lit(col,-.14)],lit(col,.18))}
function gem(x,y,k,col='#774c74'){
 move(x,y,()=>{f([0,-1,.65,0,0,1,-.65,0],lit(col,.1),lit(col,-.68),.22);fill([-.65,0,0,-1,.05,-.1,0,1],lit(col,.58));fill([.05,-.1,.65,0,0,1],lit(col,-.46))},0,k)
}
function cinch(x,y,w,h,base=hide,buckle=true){
 f([x,y,x+w,y+.42,x+w-.18,y+h,x+.14,y+h-.34],fabric(x,w,base),ink,.32)
 l([x+.15,y+.39,x+w-.19,y+.68],lit(base,.35),.28)
 if(buckle){let a=x+w*.72,u=h*.55;f([a-u,y+.17,a+u,y+.36,a+u,y+h,a-u,y+h-.11],lit(base,-.38),lit(copper,.28),.34);l([a-.1,y+h*.54,a+u+.35,y+h*.54],lit(copper,.48),.29)}
}
function lace(x,y,w,col=bone){
 let pa=[x,y,x+w,y+.2]
 for(let i=10;i>=0;i--)pa.push(x+w*(i/10)+rng(-.24,.24),y+1+rng(0,1.7))
 f(pa,fabric(x,w,col),lit(col,-.52),.18)
 for(let i=1;i<9;i++)l([x+i*w/9,y+.12,x-.23+i*w/9,y+1.63],lit(col,i%2?.52:-.43),.31)
}
function knot(x,y,r=.7,col=copper){oval(x,y,r,r,metal(x-r,r*2,col),ink,.28);l([x-.4*r,y-.3*r,x+.08,y-.62*r],glint,.24)}
function bag(x,y,w,h,base=hide){
 move(x,y,()=>{
 f([0,0,w,.24,w-.35,h-1,w*.8,h,.54,h-.21],fabric(0,w,base))
 f([-.12,.13,w+.15,.05,w*.96,h*.38,w*.43,h*.49,.13,h*.31],lit(base,-.08))
 cinch(w*.36,0,w*.21,h*.64,lit(base,-.16),false);knot(w*.466,h*.51,.58)
 l([.52,h*.5,.67,h-.63,w*.65,h-.54],lit(base,.26),.23)
 },.08)
}
function barb(x,y,m=1,co='#343035'){
 move(x,y,()=>{
 for(let i=4;i>=0;i--){
 let t=i*1.41
 f([-.55-3+t*.35,t+2,2+t*.37,t+.72,4+t*.51,t-1.33,2.6+t*.58,t+2.31,-1+t*.48,t+4.15,-3+t*.44,t+3.86],metal(-3+t*.43,7,co),ink,.55)
 l([-2.96+t*.49,t+3.1,-1+t*.44,t+3.38,2.74+t*.5,t+1.63],lit(co,.38),.3)
 knot(-1.78+t*.51,t+2,.45)
 }
 f('M-5 2L-4 -2Q-2 1 2 -.3L4.4 -3.6L4 1L1 3.1L-3.8 4Z',metal(-4,8,co))
 l('M-4 -1.6Q-.4 3.6 4 -3',lit(co,.43),.45)
 },0,m,1)
}
function hoodFur(x,y,w,h){
 move(x,y,()=>{
 let pa=[-w*.53,1,-w*.38,-h*.31,0,-h*.51,w*.38,-h*.21,w*.5,h*.4,0,h*.5,-w*.49,h*.31]
 f(pa,ver(-h*.56,h,'#e4dbd1','#ada3a1','#51494a'))
 for(let i=0;i<79;i++){
 let a=rng(0,tau),r=rand()**.48,X=Math.cos(a)*r*w*.47,Y=Math.sin(a)*r*h*.46,dx=(Math.cos(a)-.4)*rng(.44,2.41),dy=Math.sin(a)*rng(.83,2.6),co=lit('#bdb6b5',rng(-.32,.33)-Y*.055)
 fill([X-.83,Y+.73,X+dx*1.7,Y+dy*1.2,X+.38,Y,X+.69,Y-.51],co)
 }
 })
}
function headH(){
 let skin='#bea29a'
 f([-2.7,10,2.7,9,2.3,14.3,-2.27,15.3],fabric(-2.7,5.4,skin))
 f('M-5 7.6Q-4 .5 .66 .5 Q6.2 .85 6.4 6.6 L5.7 7.2 6.92 9.15 5.96 9.52 5.75 10.26 5.18 10.84 4.78 12.26Q4.2 13.24 1.1 11.88L-2.1 10.23Z',lin(2,3,5,11,'#bcaa9e','#dec4b7','#c2a59f','#957878'))
 fill([1,7.24,5.75,6.69,4.78,8.39,2.47,8.21],'#98817b')
 l([2.33,6.64,3.52,6.37,5.13,6.77],'#645053',.37)
 l([2.78,7.04,4.68,7.63,5.18,7.33],'#2d2223',.46)
 oval(4.31,7.64,.39,.37,'#394453')
 l([4.24,7.91,4.9,7.79],'#eed7c9',.23)
 l([4.1,10.04,5.11,10.42,5.79,10.34],'#66373d',.32)
 l([4.62,10.71,5.33,10.72],'#e8b8aa',.23)
 f('M4.5 1.56Q7.21 3.2 7 8.41L5.39 6.44L5.76 8.02L2.84 5.05Q1 9.2 2.2 12.58L.25 10.81L.85 13.14Q-3.16 11.5 -4.16 14.55L-5 12.68L-6.74 15.71Q-9.35 11.91 -6.63 5.25Q-4.31 -2.5 4.5 1.56Z',lin(-2,0,-5,15,'#b5c2cf','#e5e9e8','#9aa4b2','#6b6d70','#b1b080'),'#474d56',.42)
 for(let i=0;i<16;i++){
 let a=i/16,x=-6.53+10.94*a,y=rng(10,15),g=1.74-3.4*a
 let P='M'+g+' 1 Q'+(x-3.46)+' '+rng(1,3.65)+' '+x+' '+y
 l(P,i%3?i%2?'#ced1d3':'#78818f':'#f1ebe1',rng(.12,.29))}
 for(let i=0;i<6;i++)l('M'+(1+.5*i)+' 1.5Q'+(3+i*.55)+' 2.27 '+(4.8+i*.38)+' '+rng(5.8,8),i%2?'#f2ebe3':'#979fa8',.27)
 for(let i=0;i<3;i++)l('M-2 6 Q-4 11 '+(-5-1.1*i)+' '+(14+i*.74),i%2?'#a49e69':'#c9c593',.44)
}
function shoe(x,y,m=1,col=dress){
 move(x,y,()=>{
 f('M-2.8 -6L2 -6L2.3 -4.6L4 -3.25Q8.72 -2.4 8.19 -.5L6.7 0H1L.22 -1H-1V0H-3.1Z',fabric(-2.7,10,col))
 l([-3,-1.28,0,-1.68,3,-1.01,7.96,-1.18],lit(col,.31),.44)
 l([2.91,-3.6,4.73,-2.79,6.66,-2.3],lit(col,.4),.31)
 },0,m,1)
}
function legH(armoured,back=false){
 let c=back?'#28262b':'#373138'
 f('M-4.5 0L3.6 .57Q6.21 6 3.11 16L2.22 23.75 3.2 27.85Q3.34 36 .97 45.2 L2.1 49 L-3 49 -3.45 32 -4.3 28 -2.78 23Q-6.56 9 -4.5 0Z',fabric(-5,9,c))
 for(let y of [6,9,16,20,23]){let x=y>13?-3:-4.2;l([x,y,x+3.4,y+.98,2.94,y-.32],lit(c,.24),.45)}
 f('M-4 24L3.54 24.81L3.18 29L1.76 42.3L2.89 47L-3.52 47.71Q-3.36 37.36 -4.64 31Z',fabric(-4.4,7.6,'#2a282d'))
 cinch(-4.18,25,7.8,2.1);cinch(-3.3,44.19,5.33,1.38)
 for(let i=0;i<6;i++)l([-2.6,29+i*2.28,.19,30+i*2.3,2.2,29.31+i*2.1],'#69605d',.35)
 shoe(0,52.79)
 if(armoured){
 for(let i=0;i<3;i++)move(0,30+i*3.46,()=>{
 f([-4,0,2,-2.1,4,-3.7,3,.22,1.5,3.82,-1,4.68,-4,2.75],metal(-3,7))
 l([-3,2.7,.37,3.81,3,.4],'#a39782',.48)
 },0,1-.071*i,1)
 f([-4.9,25,-2.77,21,3.81,19.42,4.19,23.71,2.63,27,-.42,29.1,-3.7,27.72],metal(-4.9,9),coal,.66)
 l([-4.5,25,-2.4,22,3.61,20.32,2.71,22.21,-.5,25.3,-2.12,25.6],'#bfb297',.46)
 knot(-2,25.4)
 }
 if(back)alpha(.13,()=>fill([-4,1,2,2,.3,47,-2,47],'#111122'))
}
function torsoH(noPin=false){
 f('M-6 14L-2.4 12.68L5 13L8 17Q11.93 21.18 10.3 25.73L7.12 33.98L8.76 39.67L10.89 52L2.9 51.3L-3.2 50.8L-12.54 55L-11.53 45L-6.82 35Q-7.44 26.3 -10.04 19Z',fabric(-10,20,'#28262b'),coal,.7)
 for(let i=0;i<6;i++){
 let x=-5+i*2
 l([x,23,x-.36,30,x+.56,35.72],i%2?'#69615d':'#161417',i%2?.5:.7)}
 for(let j=0;j<5;j++){
 let y=22+2.51*j
 for(let i=0;i<5;i++){let x=-5+i*2.73+(j%2)*.76
 f([x,y,x+2.74,y+.1,x+2.14,y+1.9,x+1.2,y+2.59,x+.26,y+1.52],ver(y,2.83,'#242125','#4b4847','#5c5349'),ink,.31)
 }}
 for(let j=0;j<4;j++)knot(6.83,24+j*3,.51)
 cinch(-8.88,34.14,17.17,3.17,'#594b43')
 move(-10,40,()=>cinch(0,0,19.78,3.68,'#92826d'),-.19)
 for(let i=0;i<4;i++){let xx=-9+i*4.6
 f([xx,42,xx+3,41,xx+3.6,47+i,xx+1.12,50.55+i,xx-1.1,51],fabric(xx-1,4.45,dress))
 l([xx-.27,43,xx-1,48.1],lit(dress,.34),.4)}
 bag(-11.47,40.2,5.9,8);bag(-4.15,40.57,5.2,6.5)
 f([-5,12.7,2,12,6.8,13.07,8.6,16.46,4.48,17.5,-4.8,15.1],fabric(-5,12,bone))
 for(let i=3;i>=0;i--){let w=5.8+i*.66,x=2.3+.82*i
 f([x,14+i*2,x+w*.62,14.8+i*2,x+w*.83,17.36+i*2,x-.34,18.63+i*2,x-1.43,16.6+i*2],fabric(x-1,w,bone),'#85776d',.25)
 lace(x-1,16+i*2,w,bone)}
 for(let i of [-1,1])f([4.03,14.3,5.31,15.1,6.6+i*3,23.36,5.8+i*3,22.43,4.27,16.77],dress,ink,.27)
 if(!noPin){f([2.11,13.81,6.61,13.81,5.74,17.3,3,17.3],metal(2.11,4.5,dress),coal,.54);l([2.83,14.62,5.91,14.62],'#aea590',.45);l([3.62,16,5.17,16],'#b44c3a',.39)}
}
function armH(left=false){
 f('M-3.93 -1.47Q-.86 -3.28 2.91 -1.46 L4 2L3.69 5Q5.75 13.98 3.71 16L3.76 18.77L-4.39 18.36Q-6.5 15 -5.37 11L-4.38 2.98Z',fabric(-5,9.1,'#c1b7ac'))
 for(let a of [-3,-1.5,1.61,2.98])l([a,1,a-.86,7.2,a+1,13.12,a-1.36,16.91],a<0?'#8c8278':'#ede6cf',.49)
 lace(-5,16.5,10);cinch(-3.83,18,7.55,2.21)
 f([-3.41,19.19,3.34,19,2.09,29.18,3.23,32,-1.98,31.56,-2.04,27,-3.48,23],metal(-3,6,'#2c2a2c'))
 cinch(-3.55,20.72,6.94,2.53);cinch(-2.78,27.19,5.41,1.78);lace(-3.17,29.42,6.98)
 f([-2.39,31.68,2.1,30.99,3.6,34.32,2.88,36.23,1.63,37.03,.76,36.14,-.84,37.12,-2.21,35.9],fabric(-2,5,'#352e30'))
 for(let i=0;i<4;i++)l([i*1.1-1,34,i*1.04-.6,36],'#928574',.3)
}
function cloak(){
 let q='M-2 2 Q-3 19 -12 27 Q-17 44 -36 53L-29 53L-37 57 -26 56Q-32 62 -45 65L-26 61L-31 65L-20 61L-22 63L-17 60L-18 66L-14 61L-10 63Q-1 40 -2 29L4 8Z'
 f(q,lin(-15,15,-2,63,'#6a6362','#c7bbb2','#a39794','#706465'),'#4d4545')
 clip(q,()=>{
 for(let i=0;i<12;i++){
 let p='M'+rng(-6,5)+' 1 Q'+rng(-16,6)+' 39 '+rng(-46,-3)+' 64'
 l(p,i%3?'#756763':'#c4b5aa',rng(.57,1.78));l(p,i%3?'#9b8d85':'#e3d9c7',.32)
 }
 chip(-35,38,26,25,143,'#544c49','#d5c8b6',.36)
 })
 l('M-2 8 Q-10 48 -43 61','#c2b7a6',.67)
 l('M-5 9 Q-12 43 -48 51','#d7c9b9',.49)
 hoodFur(0,1,17,10.53)
}


// The katana is drawn along x from pommel 0 to x=135. Right wrist occupies x=37, spine at +45.
function sword(state){
 const good=state==='new',dead=state==='dead',n=state==='stub'||state==='patch'?67:state==='mid'?102:135,steel=dead?'#60616a':'#633e71',rim=dead?'#bab6aa':'#c086d0',body=dead?'#39373b':'#39313f'
 f([0,0,5,-1.94,7,-1,40,-1.57,47,-1.01,47,1.63,6,1.44],ver(-1.9,3.75,glint,body,ink,body))
 for(let i=7;i<40;i+=1.8){l([i,-1.06,i+2,1.08],'#786775',.42);l([i,1.08,i+2,-1.06],body,.41)}
 for(let i of [6,15,18,28,37]){box(i-.7,-1.81,1.4,3.62,ver(-1.82,3.7,'#d9d3c6',iron,coal,'#877980'))}
 gem(3,0,1,steel)
 let cut=n<135?[n-.89,-1.82,n,-.91,n-2.07,.03,n,.9,n-1.34,2.24]:[100,-2.1,118,-2.91,128,-4.64,135,-7.14,130,-3.61,120,-.95,107,1.4]
 let pa=[44,-3.11,55,-2.46,...cut,55.25,2.54,43,3.41]
 f(pa,ver(-3.6,6.21,lit(body,.34),body,steel,lit(steel,.18)),coal,.62)
 clip(pa,()=>{
 for(let i=48;i<132;i+=5.1){
 let a=-(Math.max(0,i-80)**2)*.00169
 fill([i,a-1.74,i+9.6,a-.41,i+4.2,a+.79,i+6.2,a+1.76,i+.41,a+1.35],i%2>.67?lit(steel,.13):lit(steel,-.29))
 l([i,a-2.5,i+3.69,a-.19,i+1.84,a+1.38,i+6,a+2.21],lit(steel,.34),.22)
 }
 })
 if(n<135){l([n-.89,-1.82,n,-.91,n-2.07,.03,n,.9,n-1.34,2.24],rim,.67);l([45,2.24,n-1.39,2.17],rim,.53)}
 else l([45,2.39,73,2.18,106,1.4,120,-.95,130,-3.61,135,-7.14],rim,.64)
 l([48,-2.6,64,-2.2,n-3,n===135?-5.55:-2],lit(body,.64),.24)
 for(let a of [-1,1])move(44,0,()=>{
 f('M-7 0Q3 5 1 10L5 6.1L8 7.3L8 4L13 2L10 -.9L5 -1.62Z',metal(-3,12,body),lit(body,.36),.43)
 l([-.7,1,4.2,4.7,5.6,2.9,8,3.56,10,2.21],'#d8c4b6',.4)
 },0,1,a)
 f('M16 1Q20 3 25 7Q34 11 47 5.11L44 3.1Q30 11 22 2Z',metal(17,25,body),lit(body,.49),.48)
 for(let i=0;i<4;i++){let a=22+i*5.7
 f('M'+a+' 6.6q3.7 6.3 1.2 8.25q4.1 -3.3 3.7 -7.1Z',ver(6,8,lit(body,.42),lit(body,-.27),steel),lit(body,.55),.28)}
 gem(47,0,2.78,steel);gem(51,0,1.2,steel)
 if(state==='patch')for(let k=0;k<4;k++)l([60+k,-1.7,62+k,1.84],'#a28a68',.85)
 if(!good&&n>67){
 for(let h of (n===102?[67]:[67,102])){box(h-1.29,-3.16,2.58,6.21,metal(h-1.29,2.58,'#2c2928'));knot(h,-.46,.52,iron)}
 f([42,-3,39,-6.25,38,-5,40,-2.2],iron);knot(39,-5,.62)
 }
}
function scabbard(){
 f('M0 0L2 -4.7L6 -4.1Q53 -3.3 88 -7L90 -4Q57 3 4 3.7Z',ver(-5,9,lit(iron,.36),thistle,'#17171d','#706071'))
 for(let i=3;i<85;i+=4.5)move(i,-.00053*i*i,()=>{
 l('M0 -3.4L3 -.1L1.8 1.6L4.2 3.21','#877987',.74)
 l('M1 3L4 -.4L3 -2.3L5.1 -3.6','#15131b',1.02)
 })
 f('M0 -6L6 -4L4 -2L14 0L4 2L5 4L.5 6Z',metal(0,7),'#ad9fa6',.5)
 gem(3,0,2.47);gem(14,0,1.8)
}
function spool(){
 oval(0,0,5.2,5.2,'#342925','#1d1b1b',.8)
 for(let i of [4.71,4.1,3.46,2.8,2.1])oval(0,0,i,i,'#00000000',metal(-5,10,copper),.62)
 for(let i of [-1,1])l([i*4.21,1,i*.47,-1,i*.23,-4.73],'#ac9271',.83)
 knot(0,0,1.42)
}
function gear(){
 const t=(id,w,h,x,y,F,k=5)=>tile(id,w,h,()=>move(x,y,F),k,.92)
 t('bob',21,20,10,0,headH,7)
 t('sleeve',16,43,8,4,armH)
 t('leg',19,56,8,1,()=>legH(false))
 t('braced',19,56,8,1,()=>legH(true))
 t('bodice',30,48,15,-10,()=>torsoH(false))
 t('freed',30,48,15,-10,()=>torsoH(true))
 t('fur',26,18,13,9,()=>hoodFur(0,0,18,10))
 t('cloak',61,80,49,9,cloak,4)
 t('spike',20,18,9,5,barb)
 t('spool',14,14,7,7,spool)
 t('sheath',92,18,1,8,scabbard)
 for(let id of ['new','stub','patch','mid','fixed','dead'])t('sword_'+id,139,31,2,12,()=>sword(id))
 t('pin',8,8,4,4,()=>{f([-2.25,-1.7,2.25,-1.7,1.22,1.85,-1.22,1.85],metal(-2,4),'#aa9278',.41);l([-1,0,1,0],'#e47a5d',.64)})
 t('vane',220,36,0,0,()=>{pool(110,18,109,'#090a0d',1,.16);pool(110,18,65,'#080910',.85,.097)},1)
 t('glint',256,256,128,128,()=>pool(0,0,126,'#fff9f0',1),1)
 t('vapour',440,580,0,0,()=>{repeat(114,()=>{let y=rng(115,539),r=(577-y)*rng(.05,.31),x=202+Math.sin(y/63)*45+rng(-r,r)*.65;pool(x,y,r,'#e0e1dc',rng(.13,.53),1.15)})},1)
}


const jade='#305c55',gold='#b68b45',lemon='#eecf82',feather='#503731',ember='#a43e2b',ice='#9be5e4'
function tassel(x,y,h,w=1,t=gold){
 move(x,y,()=>{l([0,0,.6,h*.6],lit(t,.27),.72*w);knot(.45,h*.48,w,t);f([.51-w*.54,h*.49,.48+w*.51,h*.49,.6+1.42*w,h,.5-w*1.5,h],metal(-w,w*2,t),'#342720',.28)},-.068)
}
function coin(x,y,r){
 oval(x,y,r,r,metal(x-r,2*r,gold),'#473024',.36)
 oval(x,y,r*.49,r*.46,'#8d6937','#d1ad6a',.3);knot(x+r*.16,y-r*.79,r*.24,gold)
}
function tailCat(){
 f('M-7 43 Q-19 42 -21 35Q-24 29 -20 29Q-17 27 -15 33Q-11 40 -8 38Z',fabric(-21,13,'#7d726e'))
 for(let i=0;i<14;i++){let x=rng(-21,-16),y=rng(28,32);fill([x-1,y+1,x-.39,y-1.8,x+.41,y+.5,x+1,y+2],lit(bone,rng(-.34,.11)))}
 oval(-17.7,30,3.47,4.5,fabric(-21,6,bone),'#655c50',.33)
}
function cat(worn=true){
 tailCat()
 for(let i of [-1,1])move(5*i,0,()=>{
  f([-3.7,48,3.11,48,2.4,56.89,-2.66,57],fabric(-3.1,6.3,'#544d47'))
  f('M-2.77 55.38Q-.54 54.77 1.6 55.67Q7.42 55.4 5.12 59L3.25 59.72L-2.91 59.91Q-4.12 58.6 -2.77 55.38',fabric(-3,8,bone))
  l([1.4,58,1.68,59.61,3.58,59.44,3.61,58.25],'#675544',.44)
  f('M-5.6 37.71Q-11.72 48.12 -4 52.24L1 53.51Q9.21 51.71 6.4 37.28Z',fabric(-8,14,'#353332'))
  cinch(-3.7,51.64,7.46,1.68,gold,false)
 })
 f('M-6.92 14Q-16.22 28 -14.51 42L-5.34 36L4.54 41Q13.74 36.52 9.66 27L5.25 16Z',fabric(-14,25,jade))
 f('M-3 20Q-7.5 29 -3.51 37L5.16 38Q12.41 36.88 11.22 31Q11 19 4 17Z',fabric(-6,18,'#ded5c4'))
 f('M-9.51 36.72L-7.3 39.91L9.8 38.71L11.22 34.31L4.11 35.82Z',metal(-8,19,'#326d66'),ink,.57)
 for(let q of [0,1.7])l('M-8 '+(37+q)+'Q0 '+(41.73+q)+' 11 '+(36.32+q),gold,.74)
 for(let i=-3;i<5;i++){let x=2.47*i-.12;if(!worn||i<0||i>2)coin(x,41.8-x*x*.03,1.2);else oval(x,41-x*x*.03,.65,.76,'#14252a','#9f824c',.41)}
 tassel(-8,38.67,9,1.2,jade);tassel(10.1,37,10.7,.97)
 f('M-13 14L-9.28 .17L-3 4.32L3 3.63L9.37 .12L10.92 10L15.28 20.7L9 22L7.3 13L-5 14.12L-7.66 24.13L-16.82 29.7Z',fabric(-12,25,'#292522'),gold,.62)
 f('M-4 12L2.13 6.62L7.77 8.37L11.78 13.81L9.1 19.42L1.8 18.59L-3.8 14.8Z',fabric(-3.1,16,bone))
 for(let x of [2.19,8.24]){
 move(x,12.78,()=>{
 f('M-2.43 -.81Q.41 -2 2.19 -.67Q1.19 2.7 -2.43 -.81Z','#1a1b15',ink,.28)
 oval(.39,-.32,.77,.9,'#878c51');oval(.63,-.49,.21,.85,ink);oval(.12,-.69,.28,.3,'#ffffd8')
 },x>4?-.28:.21,x>4?.73:1,1)
 }
 for(let i=0;i<3;i++)fill([i*3-2,8+i%2,1.7+i*3,8,.17+i*3,11.74],ink)
 let p='M-14.7 19Q-8.31 15.94 -4 10.55L2.22 7.1L6.11 8.32L8.41 7.4L13.3 15.51L15.22 18.7'
 l(p,'#543624',3.4);l(p,gold,2.6);l(p,lemon,.6)
 for(let i=0;i<4;i++)knot(-6.1+i*5.1,4.2+Math.sin(i)*2,.93,i%2?jade:gold)
 if(worn){f([-12,11,-10,6,-7,8,-9,12],hide);l([-12.6,9.01,-7.25,6.62,-7.11,8.1,-11.5,10.18,-12.6,9.01],lemon,.68);knot(-12,9.54,1.22)}
 f('M-15 17L-6 12L-3 20.6L-6.7 32.89L-13 39.94L-18.73 35Z',fabric(-18,14,jade))
 l([-15.4,17.22,-6.34,13.49,-8.45,25.54,-14.2,36.2],lit(jade,.38),.55)
 tassel(-14,35.6,15.4,1.23)
 move(-4.23,25.15,()=>{
 f('M-2.11 0Q-6.8 7 1.05 10L10 11L11.63 6.35L6 5Q3 0 -2 -.06Z',fabric(-3,13,'#5d5550'))
 oval(10.3,8.76,2.67,2.38,fabric(8,4.48,bone),ink,.4);l([11,9,11.91,10.22,12,8.2,12.98,8.34],'#7e6d5d',.36)
 },.32)
 f([-2.6,14.54,4,15.21,10.17,14.89,9.81,24,4.9,29.13,-1.21,24.12],metal(-3,14,gold),'#634321',.37)
 for(let i=-5;i<=5;i++){let x=4+i*1.1,y=28.42-Math.abs(i)*.9;l([x,15.34,x+.37,y],lit(gold,i%2?.47:-.32),.49);knot(x+.27,y,.5,gold)}
 for(let x of [0,8])gem(x,5.42,1.07,'#2d897e')
}
function tongues(x,y,x2,y2,t,fade=1){
 let h=Math.hypot(x2-x,y2-y),k=Math.atan2(y2-y,x2-x)
 move(x,y,()=>{
  alpha(fade,()=>{
  for(let i=0;i<7;i++){
  let b=rng(-.41,.41)*t,m=rng(.34,1.18)*t,r=h*(.58+.42*rand())
  let p='M0 '+b+' Q'+r*.21+' '+(b-m)+' '+r*.5+' '+(b-.36*m)+' T'+r+' '+(b-m*.79)+' Q'+r*.69+' '+(b+.25*m)+' '+r*.48+' '+(b-.11*m)+'T0 '+(b+m*.29)+'Z'
  alpha(i<4?.42:.88,()=>fill(p,lin(0,0,r,0,i<4?'#38787b':'#effffc',i%2?'#8fcfd0':'#a4e6e6','#b9e1d600')))
  }
  l('M0 0 Q'+h*.21+' '+(-.86*t)+' '+h*.53+' '+(-t*.41)+' T'+h+' '+(-t*.95),'#dafffa',t*.067)
  })
 },k)
}
function quill(x,y,a,w,rot,col,tint=false){
 move(x,y,()=>{
 let p='M0 0Q'+w+' '+(-a*.19)+' '+w*.28+' '+(-a*.66)+' L'+w*.2+' '+(-a*.51)+' L'+(-w*.3)+' '+(-a)+' Q'+(-w)+' '+(-a*.35)+' 0 0Z'
 f(p,lin(0,0,-w*.43,-a,lit(col,-.43),col,lit(col,tint?.42:.21)),lit(col,-.5),.28)
 l([0,0,w*.12,-a*.27,-w*.18,-a*.74],lit(col,.43),.34)
 },rot)
}
function raptor(rest=false,late=true){
 let d=rest?42:0
 // The sleeping and standing rigs share one saddle, head, wings and tail.
 for(let k of [-1,1]){
 let x=k<0?60:89,y=78+d
 if(!rest){
 let foot=x+k*6,K=x-k*7
 let p=[x,y-16,K,y+20,foot,132,foot+5,136,foot-7,136,foot-10,139]
 l(p,ink,6.7);l(p,lit('#685345',k<0?-.21:0),5.21)
 for(let i=0;i<14;i++){let a=i/14,xn=K+(foot-K)*a,yn=y+20+a*(132-y-20);l([xn-2.2,yn,xn+1,yn+1.2,xn+2,yn+.77],'#9e836a',.64)}
 for(let i=-1;i<=1;i++){
 let X=foot-8+i*8
 f([foot-2.8,132,foot+3,134,X+4,136,X+5,139.9,X+1,137.9,X-4,137.46,X-8,140,X-6,136],metal(X-6,12,'#635044'))
 }
 }else {let p=[x,y-12,x+19,128,x-27,134,x-34,139];l(p,ink,9);l(p,copper,6);l([x-39,139,x-34,136,x-29,139],glint,.86)}
 }
 move(0,d,()=>{
 let co='#563e35'
 tongues(97,69,179,84,25,.88);tongues(84,70,169,92,19)
 for(let i=0;i<22;i++)quill(96-rng(0,36),55+rng(-6,13),rng(36,80),rng(4,11),rng(1.8,2.1),i%4?lit(co,rng(-.65,.21)):'#3d6c72')
 f('M10 27L22 14L35 21Q35 42 59 44Q84 35 101 52Q129 68 113 74L91 86L65 81L49 89Q14 79 21 44L15 31Z',hor(12,103,'#315357','#80b4b2','#325052',co,'#382622','#201e20'),ink,.94)
 for(let j=2;j>=0;j--)for(let i=0;i<10;i++){
 let x=31+7.5*i,y=43+j*9+Math.sin(i*.41)*4
 quill(x,y,rng(15,27),rng(5.3,10),rng(2.13,2.62),j===2&&i%3?pick(['#315859','#57878a','#8bdddc']):lit(co,rng(-.35,.24)),true)
 }
 for(let i=0;i<5;i++)tongues(24+i*7,43+i*6,41+i*11,70+i*5,7.1,rng(.45,.98))
 for(let j=0;j<20;j++)quill(24+rng(0,9),19+rng(1,17),rng(12,21),rng(2,5.6),rng(1.32,2.77),lit(co,rng(-.4,.26)))
 for(let j=0;j<7;j++)quill(17+rng(0,6),28+rng(2,13),16,4.1,rng(2.75,3.15),lit('#8bd0cb',rng(-.32,.23)))
 for(let i=0;i<6;i++)tongues(18+i*1.87,22,32+i*3.1,5+i*.4,7,.82)
 tongues(17,19,27,4,6,1)
 f('M1 31Q4 21 16 19L28 21L29 27Q15 26 10 32L1 42L2 33Z',metal(1,26,co),ink,.8)
 f('M1 33Q5 24 11 27Q6 31 1 41Z',ver(25,15,'#b79b76','#3b2e27','#1b191b'))
 f([6,24,17,17.3,29,17.1,34,22.5,27,24.5,21,23.4,13,28,8,27.2],metal(5,27,'#795040'),'#271d1a',.76)
 l([6,24,18,18,24,18,29.7,20.5],'#d8ae76',.83)
 f([13,26,18,23.32,23,23.6,18.43,26.5],'#c7f7e9')
 oval(17.67,24.9,.59,.78,ink)
 l('M28 23Q26 39 34 59Q21 56 13 28','#321d18',1.81)
 l('M28 23Q26 39 34 59Q21 56 13 28','#af754f',.6)
 tassel(6,29,15,.95,ember);if(!late)tassel(24,26,20,1.28,ember)
 knot(26,24,1.68,copper)
 // girth and blanket
 for(let [P,t] of [['M32 66Q39 52 56 46','chest'],['M60 52Q58 69 72 83','belly']]){
 l(P,'#221617',6);l(P,'#7f543a',4.24);l(P,'#bb8c5b',.8)}
 f('M50 43Q74 48 87 41L104 50L101 63Q87 74 61 65Z',fabric(53,47,'#873228'),gold,1)
 l('M57 52L66 62Q89 68 99 59L94 47',lemon,1)
 for(let y of [0,2])l('M62 '+(55+y)+' Q85 '+(69+y)+' 97 '+(53+y),'#bd7842',.67)
 f('M47 41Q43 34 49 33Q56 37 56 42Q74 47 86 38L91 34L97 48L91 53Q64 56 53 48Z',ver(33,20,'#956243','#48302a','#6d4635','#2d1d1e'),ink,.9)
 l('M48 36Q59 52 87 41L91 36','#d2a571',1.35)
 l('M54 45Q63 53 92 45','#b6844b',1.4)
 coin(54,51,3.6);tassel(56,54,17,1.24,ember);tassel(93,61,14,1.76,ember)
 if(!late)f([52,80,54,76,53,68,57,74,60,70,59,80],thistle,'#080b12',1.1)
 if(rest){l([72,69,79,79,85,82,86,88],hide,3.16);l([82,87,87,85],gold,1.82)}
 })
}
function friends(){
 for(let a of [0,1])tile(a?'cat':'cat_full',48,62,()=>move(23,1,()=>cat(a)),5,.87)
 for(let a of [0,1,2])tile(['bird','bird_down','bird_new'][a],184,142,()=>move(1,1,()=>clip([0,0,182,0,182,140,0,140],()=>raptor(a==1,a==0))),3,1)
}


// Figure plates use the same joint templates and surfaces as the game. Negative y up from the foot.
const cast={
 locke:[112,18,'#414044','#342f2d','#cbc0b1',-3,6],clock:[92,21,'#6a6057','#443934','#bcb1a0',-3,11],
 barton:[104,30,'#433932','#4d352b','#564135',-8,6],agnes:[98,16,'#353539','#333239','#66544b',0,0],
 fitch:[106,18,'#374753','#343842','#746458',2,-1],oswald:[95,26,'#49443d','#3e3834','#746758',-1,11],
 scribe:[94,14,'#746c64','#47413d','#54423b',-3,13],sister:[92,17,'#565c62','#898075','#866a4f',0,4],
 collier:[98,21,'#39393e','#393438','#49382e',-2,8],cold:[91,14,'#373339','#3d3733','#4b4036',-6,14],
 breaker:[102,23,'#494135','#413b34','#352f2b',-3,7],sexton:[103,19,'#37424b','#302d28','#58524d',1,-1],
 tailor:[95,17,'#554a46','#786c61','#43312d',-1,3],chemist:[98,21,'#4b5049','#7d7a66','#928577',0,8],
 settler:[94,22,'#5e4a37','#4b3b34','#6c5444',-3,9],clerk:[101,19,'#394249','#332c28','#604739',1,1],
 guard:[104,25,'#515353','#473c34','#352b23',-1,0],orderly:[102,20,'#4f5c5a','#726c62','#453531',1,6],
 patient:[96,15,'#68665e','#4b4846','#756050',-3,9],porter:[100,26,'#535145','#4c4237','#49392d',-5,5]
}
function tendon(a,b,c,w,col,edge=true){
 let T=Math.atan2(c[1]-b[1],c[0]-b[0]),A=Math.atan2(b[1]-a[1],b[0]-a[0])
 for(let [p,q,t,d] of [[a,b,A,w],[b,c,T,w*.83]]){
 move(...p,()=>{
 let g=Math.hypot(q[0]-p[0],q[1]-p[1])
 let pa=[-.26*d,-.35*d,.48*d,-.56*d,.58*g,-.52*d,.65*g,-.61*d,.8*g,-.41*d,g,-.51*d,g+.21*d,-.35*d,g+.3*d,.35*d,.78*g,.43*d,.77*g,.53*d,.5*g,.45*d,.42*g,.56*d,0,.46*d,-.26*d,.29*d]
 f(pa,ver(-.59*d,1.17*d,lit(col,.21),col,lit(col,-.11),lit(col,-.41)),lit(col,-.76),edge?.57:.22)
 l([g*.3,.44*d,g*.72,.36*d,g*.64,-.29*d],lit(col,.16),.46)
 l([g*.74,d*.4,g*.69,-.24*d,g*.9,-.41*d],lit(col,-.39),.65)
 },t)
 }
}
function capOld(c){
 f('M-8 2Q-8 -6 -1 -7L4 -7 8 -5.3L8 -1.7L11 -.3L7 1.5L1 1.4Z',fabric(-8,17,c))
 l('M-7 .3Q1 -1.3 9 -.31',lit(c,.25),.73)
 l('M-4 -5L1 -6L3 -1.6',lit(c,.23),.4)
}
function face(id,action=0){
 let [h,b,top,low,hair]=cast[id],elder=['clock','locke','oswald','fitch','agnes','chemist'].includes(id),frail=['scribe','cold','patient','agnes','locke','fitch'].includes(id),fem=['agnes','sister','tailor'].includes(id)
 let skin=frail?'#ab8f7f':fem?'#c5a990':(id=='collier'||id=='barton'?'#8f6c56':'#b08b77'),g=id=='oswald'?2.51:0
 let skull='M-6.4 -1Q-7.3 -7 1.2 -7.6Q6.43 -8 6.28 -2.37L6.91 -1.18L6.23 .3L'+(frail?8.74:7.62)+' 3.28L6.46 3.36L6.92 5.3L'+(6.94+g*.21)+' '+(7.7+g*.5)+'L2.3 '+(8.22+g)+'L-4 4.92Z'
 f([-4,-3,2,1,3,11,-5,13],fabric(-5,9,skin))
 f(skull,lin(-5,2,7,-3,lit(skin,-.69),lit(skin,-.19),lit(skin,.21),lit(skin,.36)))
 clip(skull,()=>{
 fill([-.6,-1.2,4.61,-2,6.92,-1.5,5.28,1.51,2.23,1.16,1.29,2.39],lit(skin,-.39))
 l([.79,2.65,4.61,1.62,3.31,4,-.68,5.27],lit(skin,-.37),.51)
 if(elder)for(let i of [0,1.5,2.64])l([1.21,-5.66+i,4,-5.22+i,5.8,-5.53+i],lit(skin,-.37),.26)
 l([1.5,1.4,4.05,1.92,5.3,1.5],lit(skin,.34),.42)
 for(let i=0;i<29;i++){let x=rng(-3,7),y=rng(0,8);l([x,y,x+.32,y+.22],lit(skin,rng(-.27,.27)),.31)}
 })
 l([2.16,-1.21,3.55,-1.33,6,-.64],lit(hair,-.35),elder?.99:.63)
 if(id==='scribe'){l([1.8,.4,4.2,1.04,5.78,.38],'#753f39',1.64);l([2.11,.52,4.34,.91,5.65,.41],'#c5bdb2',.6)}
 else{l([2.88,.37,4.88,.8,5.67,.2],lit(skin,.55),.81);oval(4.75,.63,.48,.59,ink)}
 l([2.55,-.23,4.86,.22,5.74,.03],'#36262a',.58)
 l([5.16,3.06,6.22,3.41,7.22,3.18],'#4f3430',.44)
 l([3.43,5.18,5.71,4.88,6.79,4.95],'#48282a',action?1.13:.52)
 l([4.8,5.71,6.33,5.56],lit(skin,.34),.43)
 for(let i=0;i<(fem?2:12);i++){let x=rng(-1.65,6.45),y=rng(5.98,7.45);l([x,y,x-.31,y+.44],hair,.46)}
 if(!['clock','oswald','barton'].includes(id)){
 f('M-6 5L-9 2L-7 -1L-8.51 -3L-6.77 -7L-3.11 -6.77L-1.2 -8.38L4.37 -8L6.44 -6L3.88 -6L3.16 -5.23L-.58 -3.18L-2 -1.75L.18 2.58L-3.34 1.8L-4.67 3.31Z',fabric(-7,13,hair))
 }
 for(let i=0;i<(elder?24:12);i++){
 let x=rng(-5,2),y=rng(-6,-2.95),lo=['clock','oswald','barton'].includes(id)
 if(lo){x=rng(-5,-2);y=rng(-3,2.4)}
 l([x,y,x-3.5,y+rng(-2.1,.48),x-rng(4.3,6.61),y+rng(-.39,5.1)],lit(hair,rng(-.28,.41)),rng(.39,1.08))
 }
 oval(-1.78,1,.98,1.61,lit(skin,-.03),lit(skin,-.42),.39)
 if(['locke','clock','collier','fitch','barton','porter'].includes(id)){
 let more=id==='clock'?7.3:0
 for(let i=0;i<22;i++){
 let x=rng(-3.3,2.78),y=(x+3)*.71+rng(1.58,3.15)
 l([x,y,x-.19,y+rng(.3,1.31),x+.78,y+rng(1.11,2.56)+more*rand()],lit(hair,rng(-.37,.19)),.62)
 }
 for(let i=0;i<8;i++)l([6.48,4.06,3.75,4.45+rng(0,1),rng(1,3.5),5.91+.28*i],lit(hair,-.24+rand()*.45),.43)
 }
 if(['collier','breaker','barton','clerk','porter','guard','fitch'].includes(id)){
 capOld(id==='fitch'?'#30353d':hide)
 if(id==='fitch'||id==='clerk'||id==='guard'){
 f('M-7 -1L-10 -6.4L-4 -8L7 -9L10 -3L6 -1Z',fabric(-9,19,top))
 l([-7,-.81,7,-2,10,-2.8],lit(gold,-.12),.79);knot(5.73,-4,1.36)}
 else{cinch(-6,-1.42,13,2.17,hide,false);knot(6.14,-1.77,2.76,'#52473d');knot(6.69,-1.88,1.78,'#2e2825')}
 }
 if(id==='clock'){l([-7,.16,3,-1],hide,1.21);move(4.28,.04,()=>{cinch(-1.7,-2.65,6.89,4.86,copper,false);oval(5.06,0,1.67,2.72,'#262421','#ab864f',.76);l([4.7,-1,5.45,.19],'#7ca2a1',.67)},.51)}
 if(id==='oswald'||id==='chemist'){
 l([-3,.31,2,.73,8.17,.88],copper,.39)
 oval(4.1,1.12,2.09,1.89,'#c1d4cf3a','#9e7c45',.71);l([3.1,.52,4.6,-.38],glint,.4)
 }
 if(['sister','agnes','sexton','cold'].includes(id)){
 let co=id==='agnes'?'#d5cfbe':id==='sister'?'#a59e90':id==='cold'?'#544c46':'#373b42'
 f('M-11 14L-9 -3Q-7 -11 2 -8L7.3 -6L6 -4.48L.4 -3.6Q-3 4 3 11Z',fabric(-10,16,co))
 if(id==='agnes'){
 f([-19,-5,-2,-10,13,-8,15,-1,8,-6,-.24,-4.54,-11,4],fabric(-17,31,co))
 l([-19,-5,-.3,-7,12,-7.42],glint,.77)}
 if(id==='sexton'){f([-16,.5,-7,-4,-6,-8,6,-8.26,9,-4,16,-2,17,0],fabric(-15,31,top));f([2,1,8,2,6.7,9,-2,7],fabric(-2,10,'#716f62'))}
 }
 if(id==='breaker')f([-4,2,8,3.69,6,12,-6,7],fabric(-4,12,'#70554b'))
 if(id==='tailor'){oval(-7,.87,4.11,4.11,fabric(-12,10,hair));l([-9,-4,-6,2],'#ac945f',.87)}
}
function hand(x,y,co=hide,k=1,ironHand=false){
 move(x,y,()=>{
 f([-.41,-3.42,3.54,-1.81,3.25,1.66,1.44,3.14,-2.68,2.5,-3.31,.81,-3.31,-1.44],ironHand?metal(-3.5,7,co):fabric(-3,6,co))
 for(let i=0;i<4;i++){
 let a=(i-1.7)*1.36
 f([a,-.13,a+1.09,-.47,a+1.53,1.46,a+1.47,3.66-i*.27,a+.48,4.35-i*.41,a-.13,2],ironHand?metal(a,1.46,iron):fabric(a,1.48,co),ink,.26)
 if(ironHand)knot(a+.34,1.59,.53,iron)
 }
 f([-3.31,-1,-1.27,.01,.41,1.29,-.39,2.77,-2.79,1.77,-3.63,-.22],fabric(-3.5,4,co))
 },-.29,k)
}
function hammer(x,y,rot=0,k=1){
 move(x,y,()=>{
 f([-1.21,9,-1.13,-23,1.46,-24,1.53,8],fabric(-1.21,2.74,copper))
 f([-7,-26,5.9,-26,7.23,-25.41,7.68,-21.13,5.31,-19,-3,-19,-7,-20.1],metal(-7,15,'#625d57'))
 l([-7,-25.7,5.44,-25.7,7,-24.41],'#c7bdb3',.7);knot(-1,-22,1.91,iron)
 },rot,k)
}
function actor(id,act=0){
 const [h,b,top,low,hair,bend,chin]=cast[id]
 const seat=!!act&&['clock','scribe','collier','cold','settler','patient','sister'].includes(id),skirt=['sister','agnes','tailor'].includes(id),old=id==='clock',boss=id==='locke',battle=act&&!seat
 let pX=seat?-9:bend,pY=seat?-(old?21:23):-h*.49,vX=seat?2:chin+(battle?5:0),vY=-h+18+(seat?(old?32:30):battle?5:0),headX=vX+(seat?6:1.4),headY=vY-8.1
 if(seat&&old){vY=-39;headY=-47.4}
 let arm=seat?[28,vY+19]:battle?[39,vY+4]:[vX+12,vY+33]
 let ac=old?'#77695d':boss?'#8e796a':top
 if(id==='barton')arm=[25,vY+22]
 if(id==='oswald')arm=[23,vY+24]
 if(id==='agnes')arm=[33,vY+14]
 if(id==='scribe'&&!seat)arm=[22,vY+22]
 if(id==='cold'&&seat){vY=-31;headY=-39;headX=7;arm=[17,-21]}
 if(id==='fitch')arm=battle?[43,vY+13]:[23,vY+34]
 const glove=old?'#937357':id==='scribe'?'#957b66':id==='sister'?'#b88d7d':id==='sexton'?'#aaa390':hide
 // rear leg, near leg
 if(seat&&old){strap(-14,-22,4,18,hide);strap(-3,-22,4,17,hide);strap(-19,-23,20,3,hide);for(let x of [-12,-2])knot(x,-3.23,3.02,iron)}
 for(let j of [-1,1]){
 let x=seat?10-j*4:j*(battle?19:7),kX=seat?11+j*2:j*(battle?12:6)+2,kY=seat?-20:pY*.55,y=pY
 tendon([pX+j*4,pY],[kX,kY],[x,-5],b*.27+3,j<0?lit(low,-.3):low)
 if(!seat)cinch(kX-4.27,kY+2.31,8.9,3,hide)
 if(old&&j===1){l([pX-3,pY,kX,kY,x,-5],iron,2.41);knot(kX,kY,3.31,copper);cinch(x-3,-10,7,2.22,iron)}
 if(id==='barton'){
 f([kX-5,kY,kX+4,kY-2,x+4,-6,x-2,-4,x-5,-12],fabric(x-4,9,'#6a5b61'))
 for(let i=0;i<24;i++){let X=rng(x-4,x+4),Y=rng(kY,-7);fill([X,Y,X+1,Y-3,X+1.8,Y+1.44],lit('#67595e',rng(-.47,.31)))}
 }
 if(id==='fitch'||id==='guard'){f([kX-4,kY+4,kX+1,kY-6,kX+4,kY,x+3,-7,x-2,-8],metal(kX-5,10));knot(kX,kY,1.3)}
 shoe(x,0,j===-1&&battle?-1.18:1.21,lit(low,-.35))
 }
 // far arm
 let arm2=seat?[21,vY+18]:battle?[18,vY+22]:[vX+8,vY+34]
 tendon([vX+6,vY+3],[vX+13,vY+19],arm2,7.39,lit(ac,-.25));hand(...arm2,glove)
 if(boss)hammer(...arm2,battle?.72:.35,1.14)
 if(skirt||id==='fitch'||id==='sexton'||id==='cold'||boss){
 let y=seat?-4:skirt?-3:boss?-23:id==='cold'?-21:-16
 let path=[pX-b*.46,pY-8,pX+b*.46,pY-8,pX+b*.98,y-5,pX+b*.69,y,pX+b*.3,y-1,pX+b*.15,y-3,pX+b*.12,y-8,pX-.15*b,y-1,pX-.79*b,y,pX-1.1*b,y-2,pX-.8*b,pY+9]
 f(path,fabric(pX-b,2*b,boss?low:top))
 clip(path,()=>{repeat(16,i=>{let a=rng(-b,b);l([pX+.55*a,pY,pX+a,y],lit(low,i%2?.19:-.32),rng(.33,1.37))});chip(pX-b,y-9,b*2,10,32,ink,lit(top,.32),.38)})
 if(id==='sister'||id==='tailor'||boss)f([pX-6,pY,pX+b*.41,pY,pX+b*.89,y-4,pX-7,y-8],fabric(pX-9,24,low))
 }
 let bod=[vX-b*.48,vY-1,vX,vY-3,vX+b*.5,vY,vX+.57*b,vY+11,pX+(id==='oswald'?.86:.49)*b,pY-8,pX+b*.57,pY+5,pX+1,pY+7,pX-b*.65,pY+5,pX-b*.48,pY-11,vX-b*.61,vY+7]
 f(bod,fabric(pX-.59*b,b*1.24,top),ink,.84)
 clip(bod,()=>{
 for(let i=0;i<5;i++)l([pX-b*.5,pY-3-i*2.68,pX+3,pY-1-i*2.53,pX+b*.56,pY-7-i*2.42],lit(top,i%2?.21:-.24),.53)
 chip(pX-b,pY-30,b*2,39,91,ink,lit(top,.39),.23)
 if(id==='oswald'||old)for(let i=-5;i<6;i++){l([vX+3*i,vY,pX+i*3.2,pY+5],lit(top,.29),.33);if(!old)l([vX-b,vY+3*i+12,vX+b,vY+3*i+12],lit(top,.24),.41)}
 })
 if(['clock','locke','barton','porter','chemist','orderly','sexton'].includes(id)){
 let A=[vX-b*.41,vY-1,vX-b*.22,vY-2,vX-b*.07,vY+7,vX+.42*b,vY+6,pX+.6*b,pY+4,pX+.15*b,pY+10,pX-.41*b,pY+6,pX-.35*b,pY-6,vX-.11*b,vY+11]
 f(A,fabric(pX-b*.45,b,low));l(A.slice(0,12),lit(low,.34),.47);knot(vX-.23*b,vY+4,.92)
 if(!seat)bag(pX+.14*b,pY-15,6.7,9)
 }
 if(skirt||id==='clerk'||id==='oswald'||id==='scribe'){
 f([vX-5,vY-2,vX+7,vY-3,vX+10,vY+5,vX+4,vY+(id==='agnes'?15:10),vX-7,vY+3],fabric(vX-7,17,id==='agnes'?bone:'#aca28f'))
 if(id==='agnes'||id==='sister')sign(vX+4,vY+8,.38,copper)
 else f([vX,vY+2,vX+5,vY+3,vX+9,vY+1,vX+9,vY+6,vX+5,vY+4,vX+1,vY+6],hide)
 }
 for(let j=0;j<5;j++){let a=j/5;knot(vX*(1-a)+pX*a+b*.33,vY+8+(pY-vY-13)*a,.63,id==='fitch'?gold:copper)}
 if(!seat){
 cinch(pX-b*.58,pY-5,b*1.13,3.41)
 bag(pX-b*.49,pY-2,6,8)
 if(boss||id==='breaker'){
 for(let k=0;k<3;k++)bag(pX-9+6*k,pY-.72,5.7,6+k)
 if(boss)move(pX-7,pY,()=>l('M-2 16V3Q.21 -1 2 3V16M0 1V-3','#9b9790',1.43),.19)
 }
 }
 if(id==='fitch'){
 for(let a=0;a<3;a++){box(vX+a*3.3,vY+4,2.36,5,a%2?copper:'#814739');coin(vX+a*3.3+1,vY+10,1.65)}
 move(pX+11,pY,()=>{f([-1,-12,2,-12,2,1,6,3,5,5,1.2,6,1,45,-1,46,-3,7,-6,6,-6,3,-1,3],metal(-5,11),ink,.7)},-.24)
 }
 if(['collier','porter','barton'].includes(id)){
 l([vX-3,vY,vX+6,vY+15,vX+8,vY+2],copper,.53)
 f([vX+3,vY+14,vX+7,vY+13,vX+10,vY+18,vX+6,vY+20],metal(vX+3,6,copper))
 }
 move(headX,headY,()=>face(id,battle),seat?.32:boss?.04:id==='oswald'?.22:0)
 let elbow=seat?[6,vY+20]:battle?[vX+12,vY+16]:[pX-b*.37,vY+21]
 if(id==='oswald'){
 f([vX+5,vY+18,vX+15,vY+11,vX+23,vY+17,vX+19,vY+38,vX+4,vY+35],fabric(vX+4,20,'#57392d'),copper,.92)
 knot(vX+18,vY+17,1.28)
 }
 if(id==='scribe'){
 f([vX-1,vY+14,vX+14,vY+6,vX+21,vY+27,vX+1,vY+31],fabric(vX,21,'#80715b'),ink,.7)
 l([vX+8,vY+10,vX+11,vY+17,vX+18,vY+24],'#baa582',.57)
 }
 tendon([vX-b*.35,vY+3],elbow,arm,Math.min(10,b*.31+2.47),ac)
 if(boss||id==='breaker'){
 tendon(elbow,[(arm[0]+elbow[0])*.5,(arm[1]+elbow[1])*.5],arm,10,iron)
 let R=Math.atan2(arm[1]-elbow[1],arm[0]-elbow[0])
 for(let j=1;j<=4;j++)move(elbow[0]+(arm[0]-elbow[0])*j/4,elbow[1]+(arm[1]-elbow[1])*j/4,()=>{f([-5.4,-2.33,-4.49,-4,5.31,-3.21,5.43,1.73,0,2.6,-5,1.19],metal(-5,10),'#201e22',.69);knot(-3,-1,.91)},R-pi*.5)
 }
 if(id==='fitch'){
 move(vX-b*.52,vY-1,()=>barb(0,0,-1),.16,2.03)
 l([vX-1,vY,vX+1,vY+5],'#794733',1.42)
 }
 if(id==='agnes'){
 move(pX+8,pY,spool,0,1.41)
 for(let a of [-1,0,1])l([pX+8,pY,arm[0],arm[1]+a,62,vY+4+a*8],'#c7b697',.42)
 }
 if(id==='barton'||id==='porter'||id==='breaker'||id==='collier'&&!seat){
 let x=arm[0],y=arm[1]
 l([x-7,y-25,x+11,-5],'#1f1c20',4.4);l([x-7,y-25,x+11,-5],lit(hide,.15),2.37)
 if(id==='collier'||id==='porter')f([x+2,-16,x+16,-18,x+20,-3,x+14,-1,x+9,-1],metal(x+4,15,iron))
 if(id==='breaker')l([x-7,y-24,x-3,y-31,x+1,y-32,x+6,y-26],iron,3.5)
 }
 if(old)hammer(...arm,battle?.21:-.36,.52)
 if(id==='sister'||id==='tailor'){for(let i of [0,1]){l([arm[0]+i*4,arm[1],arm[0]+9,arm[1]+13-3*i],'#95867a',1.37);knot(arm[0]+i*4,arm[1],1.57)}}
 if(id==='settler'||id==='porter')bag(pX-28,pY-34,20,32)
 hand(...arm,boss?iron:glove,boss?1.58:1,boss)
}
function citizens(){
 for(let [name,[h]] of Object.entries(cast))for(let i of [0,1])tile(name+(i?'_act':''),142,148,()=>move(60,137,()=>actor(name,i)),3,1.12)
}

const blocks={chapel:[outdoors,hall,cobbles],cast:[gear,friends],folk:[citizens]}
let all=!process.argv[2];if(!all)Object.assign(catalog,JSON.parse(fs.readFileSync(folder+'/atlas.json')))
for(let [id,sets] of Object.entries(blocks))if(all||process.argv.includes(id))for(let draw of sets)draw()
fs.writeFileSync(folder+'/atlas.json',JSON.stringify(catalog))
