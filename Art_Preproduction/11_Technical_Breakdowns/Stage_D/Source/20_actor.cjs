// Pure side-on blade rig. Source coordinates are in weapon.png; art controls the perimeter.
// The full 1602.45 source-pixel tip-to-pommel axis maps exactly to 1.35H.
const swordD='M668 8 Q651 28 646 72 L634 82 625 119 619 128 597 203 600 217 593 238 Q599 267 583 282 Q594 257 574 250 L542 330 576 375 551 361 Q583 376 590 404 Q575 383 552 388 Q595 403 598 448 Q582 410 556 412 Q610 450 605 507 Q610 460 556 447 Q604 487 595 558 Q591 498 554 487 Q587 547 548 614 Q572 543 518 518 Q485 559 520 577 Q466 635 429 768 Q328 1074 253 1287 Q198 1445 120 1514 Q209 1412 238 1229 L228 1243 262 1166 252 1174 280 1096 271 1110 300 1037 288 1051 322 966 312 977 343 902 329 916 364 831 349 849 377 769 370 776 400 696 390 710 417 629 411 599 Q463 571 435 526 L412 530 422 507 406 490 391 498 406 466 422 482 415 457 442 456 441 429 426 420 455 403 459 432 481 446 513 369 Q512 321 478 353 Q480 315 506 317 L497 304 521 304 510 280 538 273 560 229 563 201 580 179 594 125 614 87 616 62 636 41 Z M532 359 C560 426 542 485 506 474 Z'
const sheathD='M750 332 L762 357 791 370 785 381 832 410 826 429 836 445 812 434 796 463 C808 575 792 997 765 1436 L765 1459 752 1482 699 1528 693 1492 705 1451 Q723 1386 717 979 L697 458 673 457 664 435 674 426 665 407 682 418 720 383 711 369 731 370 Z'
const U=135/Math.hypot(548,1506)
const actorDefs={
  look:{p:[290,0,246,724],base:[419,711,708],palm:[405,383,143],pin:[438,125],neck:[392,109],hip:[456,303],knee:[[430,511,.095],[420,516,.082]],shoulder:[390,144]},
  walk:{p:[766,0,516,724],base:[1010,709,708],palm:[885,399,151],pin:[1013,139],neck:[958,125],hip:[1020,320],knee:[[1081,510,-.5],[924,510,.63]],shoulder:[970,161]},
  guard:{p:[1360,0,648,724],base:[1650,710,708],palm:[1933,256,-41],pin:[1784,210],neck:[1720,203],hip:[1687,392],knee:[[1848,473,.04],[1540,519,.83]],shoulder:[1740,237]}
}
async function prepare(){
 if(images.Eaves){let {data,info}=await sharp(home(pla,"Eaves.png")).ensureAlpha().raw().toBuffer({resolveWithObject:true}); for(let i=3;i<data.length;i+=4)data[i]=clamp((data[i]-70)*255/185,0,255); images.clearEaves=await loadImage(await sharp(data,{raw:{width:info.width,height:info.height,channels:4}}).png().toBuffer())}
 for(const [k,v] of Object.entries(actorDefs))if(images.SilverBraid){
  let [x,y,w,h]=v.p
  // Remove loose semitransparent matte at import without affecting painted internal details.
  let pix=await sharp(home(cast,'SilverBraid.png')).extract({left:x,top:y,width:w,height:h}).ensureAlpha().raw().toBuffer()
  for(let i=3;i<pix.length;i+=4){if(pix[i]<95)pix[i]=0;else if(pix[i]<176)pix[i]=Math.round((pix[i]-95)*176/81)}
  images[k]=await loadImage(await sharp(pix,{raw:{width:w,height:h,channels:4}}).png().toBuffer())
 }
 images.steelOff=await loadImage(await sharp(home('../weapon.png')).greyscale().png().toBuffer())
}
function blade(x,y,deg,b,hand=.318,loss=false){
 let length=b.lengthH||0,coat=b.code==='B-09'||loss,k=coat?'steelOff':'steel',dist=length*100
 if(!dist)return
 if(dist===67||dist===102){
  // The broken handle retains the original tang and gemstone. No fictional replacement blade.
 }
 const axis=Math.atan2(1506,-548)
 at(x,y,()=>{
  c.translate(-hand*100,0)
  let clip=dist>=134?[0,-27,136,-27,136,27,0,27]:[0,-27,dist-3.1,-27,dist-3.1,-4,dist-2.4,-2,dist,0,dist-1.6,.22,dist-.6,2,dist-2.1,4,dist-.4,27,0,27]
  cut(clip,()=>{
    at(0,0,()=>{
     c.translate(-668,-8);let a=new Path2D(swordD);c.clip(a,'evenodd');img(k,0,0)
     rect(0,0,695,1536,coat?'#312b2373':'#30273170')
     c.strokeStyle=coat?'#baaca4':'#ae8aa7';c.lineWidth=2.7;c.stroke(a)
    },-axis,U)
  })
  for(let n=0;n<b.bands;n++){
   let l=n===0?67:102,w=n===0?2.72:2.03
   poly([l-1.46,-w,l+1,-w*1.03,l+1.3,w,l-1.27,w],'#1d1b20')
   rect(l-.8,-w,1.54,2*w,grad(l,-w,l,w,'#aca193','#423639','#514a4b','#332c28'))
   rect(l-1.3,-w,.61,w*1.54,'#242125');spot(l+.55,w*.81,.85,'#3e3736')
   if(n===0&&b.pinMechanism){line([l-.6,-w-1.2,l-.63,w+1.17],'#201b20',.8);spot(l-.6,-w-1.2,.63,'#ada49b')}
  }
  if(b.code==='B-03'){
   poly([48,-1,57,-1.83,58,1.35,52,2,48,1.76],'#6b5145')
   for(let i of [50,51,54,55])line([i-.5,-2.36,i+.8,2.33],i%2?'#b5a48c':'#352a28',.62)
  }
  if(dist>103)edge(91,-1.45,124,-.98,coat?'#f0e6dc':'#e3cddd',.55)
 },rad(deg))
}
function scabbard(x,y){
 at(x,y,()=>{
  c.scale(90/1196,90/1196)
  c.translate(-750,-332)
  let a=new Path2D(sheathD)
  c.clip(a);img('steel',0,0);rect(600,296,340,1300,'#271d2745')
 },rad(38))
}
function mantle(x,y,wind,recovered=1){
 const p=['#453a39','#574946','#695856','#82716a','#98887f','#a79891','#b9ada4','#d0c5ba']
 at(x,y,()=>{
 let u=wind?1:.62,z=wind?1:1.18
 at(0,0,()=>{
 const q=[3,2,-1,16,-10,23,-17,27,-20,31,-22,30,-28,36,-25,31,-39,38,-43,38,-52,42,-50,40,-62,43,-55,36,-48,33,-51,33,-53,33,-41,29,-48,30,-58,32,-69,34,-61,29,-64,29,-59,26,-64,26,-51,23,-42,20,-32,18,-37,17,-48,20,-55,19,-44,15,-31,12,-16,5,-7,-1]
 poly(q,grad(1,2,-43,41,p[7],p[5],p[4],p[2]))
 cut(q,()=>{
  poly([-8,7,-41,18,-53,19,-46,21,-22,14,-41,23,-62,28,-52,28,-34,25,-17,15,-4,9],p[6])
  poly([-1,3,-23,24,-69,46,-66,49,-29,30,-10,16],p[1])
  poly([-2,4,-28,28,-40,32,-25,22,-17,13],p[3])
  poly([-3,11,-17,29,-30,38,-52,42,-27,24,-34,31,-8,10],p[5])
  line([-58,28,-32,20,-10,8],p[7],.5)
  scar(-69,7,63,36,5,117,-.43)
  if(recovered)poly([-40,39,-46,31,-54,29,-59,25,-55,12,-77,18,-70,51,-28,43],'#32282777')
 })
 },wind?.06:-.46,u,z)
 let p0=[-15,5,-10,-1,-12,-2,-6,-4,-6,-6,1,-5,7,-4,10,-6,11,2,8,6,-4,12,-9,12]
 poly(p0,p[5]);for(let j=0;j<56;j++){
 let a=rnd(-7,7),b=rnd(-4,5),u=rnd(3,12)
 poly([a+2,b-1,a-u,b+u*.53+rnd(-3,4),a-u*.62,b+u*.26,a-1,b+2,a+1,b+1],p[Math.floor(clamp(5-b*.42+rnd(-1,2),1,7))])
 }
 })
}
function paul(x,y,mod){
 at(x,y,()=>{
  for(let i=0;i<5;i++){
   let u=i*2.66-7,h=9-Math.abs(i-1)*1.14
   at(u,i%2-1,()=>{
    poly([-1,3,-4,-h,-.4,-h+2.85,2,-5,4,1,3.3,5,-2,6],grad(-3,-7,3,6,'#97887a','#302f33','#181923','#70615c'),.48,'#16171d')
    line([-3.6,-h+.4,-.71,-h+3.71,1.62,-4.35],'#bfa998',.68)
    bolt(1,2,.9)
   },(i-2)*.13)
  }
  poly([-11,.35,-5,2.92,6,1.35,10,-1,8,3,-3,6.21,-8,4],mod?'#675353':'#373137',.64,'#b6a397')
  for(let x of [-7,0,6])bolt(x,3.56-Math.abs(x)*.27,mod?1.23:.72)
 })
}
function greave(x,y,a,modified){
 at(x,y,()=>{
 let q=[-4,-.9,-1,-5,2,-7,5,-3,5,2,3.3,11,4.5,14,0,16,-4.7,13,-4,8,-5,6]
 poly(q,grad(-4,1,5,1,'#19181d','#40393b','#242229','#746861','#30292c'),.48,'#1f1c20')
 line([-4,2,1,5,4,2],'#91817a',.66)
 line([-3.4,11,.76,14,4.5,11],'#847570',.62)
 poly([.5,-5.8,4.6,-2,2.6,-2,1,-3.6],'#b6a59d')
 if(modified)line([-4.5,7,3.2,8.1],'#7a5847',1.87)
 for(let k=-1;k<=1;k+=2)bolt(k*3,1,.67)
 },a)
}
function spool(x,y){
 at(x,y,()=>{
 pathD('M-2 -4 Q-3 -8 0 -8 Q4 -7 2 -4',null,.6,'#b4a78d')
 rect(-2.2,-5,4.4,10,grad(-2.2,0,2.4,0,'#453735','#89735a','#a48663','#544032','#372e2b'))
 for(let i of [-4.5,-3.3,2.7,4])rect(-2.83,i,5.67,.8,'#1f1b1b')
 for(let i=0;i<5;i++)line([-2,-2.1+i*.74,1.7,-1.8+i*.74],'#c6bcaa',.47)
 oval(1,6,1.2,1.38,null,.53,'#c1ae99')
 },.14)
}
function hunter(x,y,pose='look',args={}){
 let {p,base:[ox,oy,u],pin,palm,neck,hip,shoulder,knee}=actorDefs[pose]
 const a=state.wear,pw=a.includes('A1'),s=H/100
 const cv=(t,z)=>[100*(t[0]-ox)/u,100*(t[1]-oy)/u,z]
 let wp=cv(palm,args.angle??palm[2])
 const gloved=pose==='guard'?.323:.308
 const A=rad(wp[2]),size=state.blade.lengthH
 const tip=[x+wp[0]*s+Math.cos(A)*(size-gloved)*H,y+wp[1]*s+Math.sin(A)*(size-gloved)*H]
 run.parts.push({actor:'hunter',x,y,pose,H,blade:state.blade.code,lengthH:size,bands:state.blade.bands,tip,wear:a})
 at(x,y,()=>{
   if(a.includes('A4'))scabbard(-1,-84)
   if(pw)mantle(...cv(neck,!!args.wind),!args.raw)
   const l=100/u
   img(pose,(p[0]-ox)*l,-oy*l,p[2]*l,p[3]*l)
   if(a.includes('A3')){
     paul(...cv(shoulder,!args.raw))
     for(let v of knee)greave(...cv(v,v[2]),!args.raw)
   }
   if(a.includes('A2'))spool(...cv(hip))
   let q=cv(pin)
   if(!state.pin.includes('热阀')&&!state.pin.includes('压痕')&&!state.pin.includes('外圈')&&pose!=='guard'){
     at(q[0],q[1],()=>{
      poly([-2.4,-2.11,1.7,-2.11,1.3,2.4,-1.1,2.4],'#211e21',.53,'#746759')
      line([-.8,-1,.8,.8],'#a66559',.71)
     })
   }
   if(args.armed!==false){
    blade(...wp,state.blade,gloved)
    at(wp[0],wp[1],()=>{
      for(let i=0;i<4;i++){oval(-2.3+i*1.45,-.2,1,2.4,'#292428');spot(-2.2+i*1.45,-1.8,.55,'#685951')}
    },A)
   }
 },0,s)
 return tip
}
function cat(x,y,orig=false){
 const q=orig?[130,9,590,868,426]:[1016,19,647,860,1326]
 let s=H*.6/q[3]
 img('Coppers',q[0],q[1],q[2],q[3],x+(q[0]-q[4])*s,y-H*.60,q[2]*s,H*.60)
 if(state.cat.note.includes('白粉')){
   for(let i=0;i<50;i++){let t=rnd(-H*.105,H*.135)
   spot(x+t,y-rnd(.5,H*.083),rnd(.2,.72),'#dfd6ca6b')}
 }
 run.parts.push({actor:'cat',x,y,H:H*.6,orig})
}
function tint(col,amount=.2,top=false){
 comp('source-atop',()=>op(amount,()=>rect(-1000,-1600,3400,3200,col)))
 if(top)comp('source-atop',()=>op(.3,()=>rect(-400,0,2600,900,grad(0,top-125,0,top,'#98999c00','#24191bb3'))))
}

