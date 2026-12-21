// Mineral palette: six directions of a fractured face, from wet underside to top plane.
const schist=['#211d21','#332b2f','#46393b','#4c4241','#695453','#786562','#926f67','#9d887b','#564c50','#403336','#241f24']
const lime=['#514644','#73605c','#83716b','#92756e','#a19288','#a7948a','#b1a097','#cec0b3','#897870','#695753','#3c3332']
const iron=['#19181c','#282325','#382e30','#493936','#685048','#815d4b','#9f7d6b','#d5ac8c','#5c4f48','#332f34','#19181c']
const chalk=['#332f33','#564b4c','#69595b','#7f6c69','#958179','#a6938a','#c5aea3','#ded3be','#776969','#504046','#272126']
const bone=['#171519','#221d21','#2c2628','#413031','#483f3d','#594842','#735e57','#807166','#4d423e','#352c30','#201c1f']
function chip(x,y,w,h,p=schist,t=0){
 const a=rnd(-.19,.12)*h+t,b=rnd(-.03,.1)*h
 let X1=x+rnd(.03,.2)*w,X2=x+rnd(.65,.95)*w,Y=y-b,X=x+w,pl=[x,y,X1,y-h*.16,X2,y-h*.32+a*.4,X,Y+a,x+w*.8,y+h*.38,x+w*.11,y+h*.55]
 poly(pl,p[1]);poly([x,y,X1,y-h*.16,X2,y-h*.32+a*.4,X,Y+a,x+w*.6,y+h*.16,x+w*.19,y+h*.23],pick([p[3],p[5],p[4]]))
 poly([x,y,x+w*.19,y+h*.23,x+w*.11,y+h*.55],p[2])
 edge(X1,y-h*.16,X2,y-h*.32+a*.4,p[6],rnd(.25,1.04))
}
function erode(p,fray=9,len=25){
 let a=[]
 for(let j=0;j<p.length;j+=2){
 let x=p[j],y=p[j+1],X=p[(j+2)%p.length],Y=p[(j+3)%p.length],d=Math.hypot(X-x,Y-y),n=Math.max(1,Math.round(d/len))
 a.push(x,y)
 for(let k=1;k<n;k++)a.push(lerp(x,X,k/n)+rnd(-fray,fray),lerp(y,Y,k/n)+rnd(-fray,fray))
 }
 return a
}
function face(a,p=schist,mode=0,contrast=1){
 const path=mode===2?erode(a,4,23):a
 const X=path.filter((_,j)=>j%2===0),Y=path.filter((_,j)=>j%2===1)
 const x=Math.min(...X),y=Math.min(...Y),w=Math.max(...X)-x,h=Math.max(...Y)-y
 if(w<.2||h<.2)return
 poly(path,grad(x,y,x+w*.22,y+h,p[mode===2?4:3],p[2],p[mode===2?1:2],p[0]))
 cut(path,()=>{
  let tilt=rnd(-.45,.1)
  for(let i=0,n=Math.min(1950,w*h/270+6);i<n;i++){
   let U=x+rnd(-55,w+18),V=y+rnd(-55,h+12),q=(rnd()**2+.07)*Math.min(80,Math.max(w,h)*.56),t=rnd(.45,2.12)*q,l=tilt*t
   let shape=[U,V,U+q*.56,V-rnd(.08,.38)*t,U+q*.93,V-t*.11,U+q+l,V+t*.66,U+.73*q+l,V+t,U+.08*q+l,V+t*.78,U+l*.37,V+t*.47]
   op(rnd(.055,.33)*contrast,()=>{
    poly(shape,pick(p));poly([U,V,U+q*.56,V-t*.15,U+l+t*.02,V+t*.67],pick(p))
   })
  }
  for(let i=0,n=Math.min(100,w*h/11000+.5);i<n;i++){
   let U=x+rnd(-10,w),V=y+rnd(-20,h),q=rnd(-24,24),t=rnd(12,117)
   let a=[U,V,U+q*.63,V+t*.31,U+q*.53+4,V+t*.32,U+q*.64,V+t*.8,U+q*.5,V+t]
   line(a,'#1f191939',rnd(.39,1.3));a[0]+=1.6;a[2]+=1.8;a[4]+=1.5;line(a,'#cbb09e1c',.62)
  }
  scar(x,y,w,h,11,Math.min(2400,w*h/70),-.68)
  tooth(x,y,w,h,.25)
 })
}
function block(x,y,w,h,p=schist,j=.8){
 let a=x+w,b=y+h,ns=rnd(.16,1.2)*j,ne=rnd(1,3.8)*j,q=rnd(.78,1.17)
 let shape=[x+ns,y+.35,x+w*.22,y+.56,x+w*.56,y,a-ne,y+.5,a,y+ne*.77,a+ns*.7,b-3.72,a-ne,b+ns,a-w*.66,b+ns*q,x+ns,b-.6,x,b-ne,x-ns,y+ns*1.23]
 let k=pick([2,3,4,5,8]);poly(shape,grad(x,y,x,b,p[k],p[k-1]))
 cut(shape,()=>{
  scar(x,y,w,h,Math.min(19,w*.5),w*h/54,-.58)
  for(let i=0;i<w*h/265;i++)op(rnd(.03,.23),()=>chip(rnd(x-7,a),rnd(y,b),rnd(3,33),rnd(7,26),p))
 })
 line([x+ns,y+1.2,x+1,y+h*.32,x+1,b-ns*2],p[1],1)
 poly([x+1,y+.15,x+w*.41,y+.55,a-ne,y+.28,a,y+ne,x+w*.65,y+ns+.68,x+w*.17,y+ns*1.6],p[6])
 edge(x+ns,y+.4,a-ne,y+.4,p[7],1.15)
 line([x+ns,b-1,a-ne,b-1],p[1],1.35)
 if(rnd()>.56)line([x+w*.46,y,x+w*.46-5,y+3,x+w*.46-2,y+5,x+w*.46-5,b],'#241c2155',.7)
}
function blocks(x,x2,y,h,p=schist,d=63){
 for(let a=x;a<x2;){
 let w=Math.min(x2-a,rnd(d*.62,d*1.53));if(x2-a-w<d*.28)w=x2-a
 block(a,y,w-.68,h,p);a+=w
 }
}
function top(x,x2,y,h,p=schist,d=73,wet=0){
 rect(x,y,x2-x,h,p[1]);blocks(x,x2,y,h,p,d)
 rect(x,y-4.5,x2-x,6,grad(x,y-4,x,y+2,p[4],p[6],p[5]))
 for(let a=x;a<x2;){
  let w=Math.min(x2-a,rnd(d*.62,d*1.53));if(x2-a-w<d*.28)w=x2-a
  poly([a,y-4.5,a+w,y-4.5,a+w-1,y+2,a+.5,y+2],pick(p.slice(3,9)))
  edge(a,y+2,a+w-1,y+2,p[7],1.42)
  a+=w
 }
 if(wet){
  for(let i=0;i<(x2-x)*wet;i++){
   let a=rnd(x,x2-1),t=y+rnd(-4.5,2)
   op(rnd(.018,.58),()=>rect(a,t,Math.min(x2-a,rnd(1,21)),rnd(.31,1.18),pick(['#ebe3d9','#b1b7ba','#4a3a3e','#433434'])))
  }
 }
}
function beam(x,y,u,v,h,p=iron,l=0){
 let a=Math.atan2(v-y,u-x),d=Math.hypot(u-x,v-y)
 at(x,y,()=>{
  let w=h*.5
  rect(0,-w,d,h,p[0]);rect(0,-w,d,h*.82,grad(0,-w,0,w,p[3],p[2],p[9],p[3]))
  rect(0,-w,d,h*.11,p[4]);rect(0,w*.71,d,h*.15,p[1]);rect(0,-w*.72,d,h*.064,p[0])
  scar(0,-w,d,h,Math.min(16,h*.64),Math.min(750,d*h*.019),.17)
  edge(0,-w,d,-w,p[6],Math.min(1.5,h*.08))
  edge(0,w*.62,d,w*.62,p[5],Math.min(1,h*.04))
  if(l>0)for(let t=h*.35;t<d-1;t+=l){bolt(t,-h*.29,h*.07);bolt(t,h*.25,h*.07,false)}
 },a)
}
function strap(x,y,w,h,p=iron){
 at(x,y,()=>{
 rect(-w*.5-1.5,-h*.5+1.7,w+4,h+1,p[0])
 poly([-w*.5,-h*.46,-w*.32,-h*.5,w*.5,-h*.5,w*.5,h*.47,w*.37,h*.5,-w*.5,h*.5],grad(-w*.5,-h*.5,w*.5,h*.5,p[4],p[2],p[3]))
 edge(-w*.4,-h*.5,w*.5,-h*.5,p[6],1.4)
 for(let r of [-1,1])for(let t of [-1,1])bolt(w*r*.29,h*t*.32,Math.min(w*.095,h*.082,3.15))
 })
}
function ring(x,y,r,col=iron,n=8,hole=.63){
 at(x,y,()=>{
  for(let j=0;j<2;j++){let k=j?.82:1
    oval(0,r*.05,r*k,r*k,null,col[0]===undefined?2:r*.33,col[1])
  }
  oval(0,0,r*.86,r*.86,null,r*.28,grad(-r,-r*.7,r,r*.6,col[7],col[4],col[2],col[4],col[2]))
  oval(0,-r*.02,r*.86,r*.86,null,r*.12,grad(0,-r,0,r,col[5],col[3],col[4]))
  for(let j=0;j<n;j++){
   let t=j*tau/n
   bolt(Math.cos(t)*r*.868,Math.sin(t)*r*.868,r*.057)
  }
 })
}
function chain(x,y,y2,d=21,broken=false,p=iron){
 let w=d*.31,gap=d*1.065,steps=Math.max(1,Math.round((y2-y)/gap)),step=(y2-y)/steps,flip=rnd()>.5?1:0
 for(let i=0;i<=steps;i++){
 let z=y+step*(i+.1),t=(i+flip)%2,k=t?.17:.42,r=i===steps&&broken
 at(x,z,()=>{
  let h=step*.57,b=d*k
  const D=r?'M'+(-b)+' 0 V'+(-h*.56)+' Q'+(-b)+' '+(-h*1.16)+' 0 '+(-h*1.16)+' Q'+b+' '+(-h*1.16)+' '+b+' '+(-h*.56)+' V'+(h*.53):'M'+(-b)+' 0 V'+(-h*.54)+' Q'+(-b)+' '+(-h*1.16)+' 0 '+(-h*1.16)+' Q'+b+' '+(-h*1.16)+' '+b+' '+(-h*.54)+' V'+(h*.44)+' Q'+b+' '+h*1.18+' 0 '+h*1.18+' Q'+(-b)+' '+h*1.18+' '+(-b)+' '+(h*.44)+' Z'
  pathD(D,null,w*1.25,p[0])
  pathD(D,null,w,grad(-b-w*.6,0,b+w*.6,0,p[6],p[3],p[1],p[2],p[5],p[3]))
  line([-b-w*.23,-h*.7,-b-w*.26,-h*.25],p[7],w*.16)
  if(i>0)line([-.5,-h*1.11,-.8,-h*.45],p[2],w*.8)
  if(r)poly([b-w*.48,h*.41,b+w*.51,h*.48,b+w*.38,h*1.1,b-.2,h*.72,b-w*.38,h*.96],p[3])
  else{
   line([b-w*.31,h*.17,b-w*.26,h*.62],p[5],w*.14)
   if(i%4===0){rect(-b-w*.67,-w*.26,w*1.26,w*.42,p[1]);rect(-b-w*.67,-w*.34,w*1.26,w*.16,p[5])}
  }
 },rnd(-.071,.071))
 }
}
function pipe(points,w,p=iron,fasten=0){
 let a=Math.atan2(points[3]-points[1],points[2]-points[0])
 save(()=>{
 c.lineJoin='round'
 for(let [q,t] of [[1.09,0],[1,1],[.88,3],[.68,4],[.55,9],[.43,3],[.25,2]])line(points,p[t],q*w)
 let u=Math.sin(a)*.21*w,v=-Math.cos(a)*.21*w
 line(points.map((x,i)=>x+(i%2?v:u)),p[5],w*.08)
 line(points.map((x,i)=>x+(i%2?v:u)*1.11),p[6],w*.022)
 })
 if(fasten)for(let i=0;i<points.length-2;i+=2){
 let x=points[i],y=points[i+1],X=points[i+2],Y=points[i+3],l=Math.hypot(X-x,Y-y)
 for(let t=.52*fasten;t<l;t+=fasten)at(lerp(x,X,t/l),lerp(y,Y,t/l),()=>strap(0,0,w*.4,w*1.28,p),Math.atan2(Y-y,X-x))
 }
}
function rain(count=2600,slant=.02,alpha=.12,glass=false){
 for(let i=0;i<count;i++){
 let x=rnd(-58,1658),y=rnd(-35,910),l=rnd()**2*28+4
 op(alpha*rnd(.15,1.28),()=>line([x,y,x+l*slant+rnd(-.52,.5),y+l],glass?'#b8a9a0':'#ece8df',rnd(.42,1.17)))
 }
}
function spatter(y,x,X,n=52){
 for(let i=0;i<n;i++){
  let a=rnd(x,X),w=rnd(1.3,4.5),t=rnd(y-3,y+1)
  op(rnd(.16,.61),()=>{
   line([a-w,t,a+w,t],'#e7e3df',rnd(.26,.76))
   line([a-w*.53,t-1,a-w,t-rnd(1,3)],'#e7e3df',.55)
   spot(a+w*.64,t-rnd(1,4),.62,'#e7e3df')
  })
 }
}
function ground(x,y,w,z=1){
 op(z,()=>{
 halo(x,y,w,4.6,'#120e11db','#130f1585','#140f1700')
 halo(x,y,w*.65,2.5,'#09090abf','#09090a00')
 })
}
function loose(x,w,y,n,p=schist) {
 for(let i=0;i<n;i++){
 let a=rnd(x,x+w),l=(.1+rnd()**2)*24
 chip(a,y+rnd(-1,3)-l*.18,l,l*rnd(.23,.65),p)
 }
}
