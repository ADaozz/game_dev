const ivory=['#393036','#4f4247','#615153','#746262','#89746a','#9c8270','#c3ac96','#e2c7a6','#7d6d65','#554946','#423134']
function chapelBack(){
 layer('01_distant','同一高廊 · 云层下的东残轨',136,.068,()=>{
  rect(0,0,1600,900,'#bab2b1')
  at(804-1410*.452,-1,()=>{
    farGallery()
    img('NarrowSea',1607,0,65,941,1607,0,422,941)
  },0,.452,.505)
  rect(580,0,450,203,'#e2d7ca47')
 })
 layer('02_dome','玫瑰石穹顶 · 三道校线',10,.6,()=>{
  // x666..1028 in the Rosestone backplate corresponds to the clear 5.2H chord.
  // Preserve all six mouths at each side even in the tighter central dome projection.
  const a=[[0,0],[260,228],[477,391],[666,600],[1028,1000],[1378,1273],[1672,1600]]
  for(let j=1;j<a.length;j++){
    const [u,x]=a[j-1],[w,v]=a[j]
    img('Rosestone',u,0,w-u,941,x,-4,v-x+.42,906)
  }
  comp('destination-out',()=>{
   poly([605,80,617,72,626,53,646,49,664,40,694,38,706,34,730,33,734,26,750,23,757,27,768,16,784,13,791,3,808,-2,860,-1,888,17,917,24,933,38,945,42,972,53,974,61,985,66,995,83,984,91,972,114,947,119,936,131,917,127,899,142,876,150,870,154,852,152,842,156,822,153,817,147,810,147,800,152,795,155,780,151,758,151,749,140,721,137,716,132,699,138,682,130,652,125,636,105,629,104,622,98,613,95],'#000')
  })
  comp('source-atop',()=>{
    rect(0,0,1600,900,grad(0,62,0,744,'#171a240d','#15172555','#1c1b2452','#19131e1e'))
    halo(539,728,558,228,'#eee0cb2c','#d7cac000')
    halo(1283,683,386,285,'#170f1c51','#180d1a00')
    halo(63,510,405,420,'#19162070','#1c1c2000')
  })
 })
 layer('03_stitch','裂肋铜缮 · 西梁吊耳',5.2,.81,()=>{
   const seam=[32,62,145,125,216,183,283,244,327,265,351,304]
   line(seam,'#563f3c8f',1.8)
   for(let t of [.17,.44,.78]){
    at(143+185*t,126+150*t,()=>{
      beam(-8,14,10,-19,5.9,iron)
      bolt(-6,10,1.71);bolt(7,-15,1.71)
    })
   }
   // West lifting eye carries stone patches, connected into the west rib.
   beam(313,222,574,222,9.6,iron,33);beam(331,287,514,224,7.7)
   beam(321,224,329,296,11,iron,26)
   strap(326,224,15,22);strap(331,283,17,18);strap(560,222,15,17)
   line([569,222,569,233],'#34292c',5.8);ring(569.23,240,9.3,iron,0)
   weather(.34)
 })
 layer('04_links','破口后三根铜链 · 残端不承重',2.8,.9,()=>{
  for(let [x,t,b,w] of [[638.46,137,293.85,20.6],[769.23,184,363.08,24.8],[969.23,139,263.08,18]]){
    strap(x,t,39,28)
    beam(x,t-4,x,t+19,9)
    chain(x,t+21,b-11,w,true,iron)
    line([x-16,t-13,x+15,t-13],'#c3aa92',1.06)
  }
  weather(.26)
 })
}
function benchFigure(x,y,index,h,shade=1){
 let [u,v,w,z]=[[100,25,530,688],[784,9,504,704],[1462,10,652,702]][index]
 let a=h*w/z
 ground(x,y,a*.62,.81)
 op(shade,()=>img('BenchHands',u,v,w,z,x-a*.5,y-h,a,h))
}
function hearth(x,y){
 at(x,y,()=>{
  for(let k of [-1,1])beam(k*13,0,k*9,-11,3.62)
  ground(0,0,22)
  poly([-20,-15,20,-15,12,-7,-11,-6],grad(-20,-13,20,-13,'#211d1d','#4e3830','#241c1c'))
  oval(0,-15,20,3,'#251b1a',1.4,'#784a33')
  for(let i=0;i<40;i++){
    let x=rnd(-17,16)
    chip(x-2,-16+rnd(-3,1),rnd(1,5.1),4.6,bone)
    line([x,-15,x+1.62,-15-rnd(.6,2.69)],pick(['#f69b4d','#d4582e','#b34320']),1.13)
  }
  for(let x of [-10,-3,2,8,11])poly([x-2,-17,x+1,-21,x,-24,x+3,-21,x+3,-16,x+1,-17],'#efa859bd')
  halo(0,-19,60,37,'#f696445a','#f7972e12','#cb530000')
  halo(0,-15,76,25,'#de762824','#ce642000')
 })
}
function shelter(x,y){
 at(x,y,()=>{
   halo(0,-28,183,141,'#c56f304a','#cb672a13','#9d542300')
   for(let k of [-1,1]){
    let u=k*53
    for(let z of [-13,13])beam(u+z,0,u+z,-18,4.13)
    beam(u-22,-18,u+22,-18,5.2)
    beam(u+16,-18,u+16,-40,4)
   }
   benchFigure(-46,0,1,54);benchFigure(44.5,0,2,57)
   hearth(3,0)
   line([-83,0,-98,-62],'#493024',3)
   poly([-91,-5,-67,-5,-73,-20,-89,-14],iron[2],.86,iron[5])
   rect(-79,-51,13,18,'#3d322d')
   rect(-77,-48,8,6,'#887365')
   for(let k of [-1,1]){
    let a=30*k
    halo(a,-27,27,33,'#ed9c583b','#e0954900')
   }
 })
}
function ringCourse(x,y,w,h,p=lime,visible=true){
 at(x,y,()=>{
  const r=w/2
  if(visible){
   oval(0,4.3,r+4,h+3,'#33262691')
   oval(0,2.8,r+2,h,grad(-r,0,r,0,p[1],p[6],p[2],p[3],p[1]))
  }
  oval(0,0,r,h,grad(-r,0,r,2,p[6],p[7],p[5],p[3],p[5]),1.12,p[2])
  for(let k of [.98,.972,.88,.856,.47,.43,.162])oval(0,0,r*k,h*k,null,.69,k===.88?p[1]:p[4])
  for(let j=0;j<84;j++){
    let a=tau*j/84
    let xx=r*Math.cos(a),yy=h*Math.sin(a)
    let t=j%7===0?.44:j%3===0?.799:.947
    line([xx*.98,yy*.98,t*xx,t*yy],j%7===0?'#6e5545af':'#31222360',j%7===0?.77:.53)
  }
  save(()=>{c.beginPath();c.ellipse(0,0,r,h,0,0,tau);c.clip();scar(-r,-h,w,h*2,19,243);tooth(-r,-h,w,2*h,.66)})
 })
}
function piston(y,travel){
 const d=Math.min(910,y+1180)
 rect(606,y,394,d-y,grad(611,0,996,0,'#19161b','#30272b','#141318','#201c21','#17161b'))
 for(let k of [-1,1]){
   let u=800+k*172
   pipe([u,y,u,d],18)
   for(let x of [u+13*k,u-15*k])line([x,y,x,d],iron[1],5)
   chain(800+k*128,y+7,d+20,16)
 }
 for(let k of [-1,1])beam(800+k*147,y+10,800+k*69,y+99,26,iron,21)
 pipe([800,y+37,800,d+4],127)
 for(let a=y+121;a<d;a+=132){
  rect(717,a,166,21,grad(717,a,883,a,'#211e21','#5b463c','#755444','#35282b','#211c20'))
  beam(718,a+3,884,a+3,7)
  for(let j=728;j<879;j+=17)bolt(j,a+11,2.02)
 }
 if(travel&&y<700){
   for(let k of [-1,1]){
    pipe([800+k*59,y+20,800+k*59,740],16)
    ring(800+k*57,718,16.3,iron,8)
   }
 }
}
function altarBed(y,travel){
 ground(800,742,227)
 ringCourse(800,743,399,18,ivory)
 if(travel)oval(800,741,174,16.43,'#17171b')
 if(!travel){
  line([627,744,627,754],'#3e3435',1.32)
  line([973,744,973,754],'#393132',1.32)
 }
 if(!travel&&state.links.S01){
   cut([518,743,591,743,597,934,505,937],()=>{
     rect(504,735,96,196,'#16151a')
     ladder(553,747,926,22)
   })
 }
 hatch(557.69,740,64,state.links.S01)
 valve(1015.38,740,state.events.includes('GATHER'),state.events.includes('PIN'))
 for(let k of [-1,1]){
  let x=800+k*184
  for(let u of [-4,0,4])line([x+u,741,x+u+k,747],iron[2],.86)
 }
}
function altarDisk(y){
 if(y<740){
  rect(627,y,346,34,grad(627,0,973,0,'#54473f','#937e6c','#6c5851','#493838','#7e6757'))
  beam(631,y+32,969,y+32,15,iron,24)
  for(let j=0;j<11;j++){
   let u=633+j*33.21
   rect(u-4,y+6,9,21,'#49393b');bolt(u,y+21,2.55)
  }
 }
 ringCourse(800,y,346.16,14.14,lime)
 for(let a of [-4,0,4])line([800+a,y+10,800+a,y+17],iron[3],.68)
}
function steam(x,y,d,front=false){
 at(x,y,()=>{
  for(let i=0;i<75;i++){
   let t=rnd(),u=184*t*t,v=-450*t+58*Math.sin(t*5)
   let h=7+t*61
   let a=(front?.64:1)*(.34-.3*t)
   halo(u+rnd(-.6,.8)*h,v+rnd(-.5,.5)*h,h*1.34,h*1.63,'rgba(234,229,222,'+a+')','rgba(198,191,189,'+(a*.68)+')','#e8e2da00')
  }
 },0,d,1)
}
function chapel(){
 const miners=state.visible.includes('矿工'),scribe=state.visible.includes('盲抄书吏'),steamOn=state.events.includes('GATHER'),travel=state.events.includes('BOARD')
 let dy=travel?(scene.travel??316):0,y=740-dy
 chapelBack()
 layer('04_pews','避风席后旧唱诗座',4.5,.82,()=>stalls())
 layer('05_floors','外圈石台 · 西廊阶口',0,1,()=>{
   loose(272,99,713,21);loose(1339,85,725,21)
   // Incised scale. At first glance this is simply a stone mason's blessing.
   for(let t=0;t<22;t++){
    let a=641+t*15
    line([a,761,a+(a-800)*.015,t%5===0?766:763],'#44313890',.73)
   }
   for(let k of [393,1147]){
     let s=k>800?-1:1
     face([k-50,769,k+46,768,k+21,803,k+8,819,k,881,k-11,834,k-13,811],bone)
     for(let a of [-1,0,1])line([k+28*a,772,k+6*a,808,k+2*a,853],a?'#694c3b':'#896955',1.45)
   }
   edge(265,766,559,766,'#d1b49c',.82)
   edge(1211,766,1398,767,'#947c68',.65)
   if(state.links.S01||travel){
    cut([599,y,1000,y,984,956,608,954],()=>piston(y,travel))
    if(y===740)beam(627,770,974,770,14,iron,18)
   }
   altarBed(y,travel)
   weather(.24)
 })
 layer('06_organ','西风琴槽 · 东圣器廊',.74,1,()=>{
   windHole(307.69,740)
   gate(1230.77,740,state.links.G02)
   for(let k=0;k<3;k++){
    let h=708-k*17
    beam(1360,h,1415,h,5,iron,24)
  }
  beam(1334,431,1375,431,9.8,iron,17)
  strap(1363,431,24,24);strap(1348,477,24,21)
  beam(1348,477,1359,435,8.2)
  // Railing and shoes in the short passage behind the side partition.
  rail(1256,714,1325,714,33,2.5,'#746258','#31262b')
   if(miners){
    // One patched cloth and an empty carrier hang off the rear tie.
    line([1029,568,1199,582],'#30272a',1.52)
    line([1032,567,1032,709],'#483931',4);line([1199,582,1199,714],'#403534',4)
    poly(erode([1044,570,1133,577,1136,644,1094,646,1050,641],2,8),'#5d4d48')
    for(let t=0;t<8;t++)line([1054+t*9,571+t*.84,1057+t*9,624+t*2],'#8b75683a',4)
   }
   weather(.18)
 })
 layer('07_west','钟匠的矮桌 · 灯油',.33,1,()=>{
   at(223.08,740,()=>bench(0,0),0,.81,.64)
   halo(163.7,708,90,102,'#ee994d4a','#a55a211a','#ea932600')
   benchFigure(223.08,740,0,H*.58)
   halo(204,713,21,24,'#df8b403c','#b4531700')
   tint('#352424',.09)
 })
 if(miners)layer('08_rescue','避风席 · 灰色棉毡与炭盆',1.5,.97,()=>{
  shelter(1110,721)
  if(scribe&&images.Scribe)scribeBench(380,724)
  else if(scribe)scribeBench(380,724)
 })
 if(steamOn)layer('09_vapour','两侧风琴汽束',3.1,.88,()=>{
  for(let t of [0,1,2,3,4,5]){
   steam(53+t*26,425+t*3,1)
   steam(1551-t*24,441+t*3,-1)
  }
 })
 layer('10_disk','整片封石 · 动盘',0,1,()=>{altarDisk(y);weather(.27)},{pivot:[800,y]})
 layer('11_crockery','西外环粗瓷碗 · 干涸',0,1,()=>bowls(446.15,740))
 const x=travel?884:steamOn?970:state.links.S01?603.1:miners?740:483.08
 if(state.mount.visible)mainActor('12_guard','鹭鹰龙 · 左穗曾断',738,y,48,H*1.4,()=>bird(730,y))
 if(state.cat.visible)mainActor('13_cat','估骸猫 · 右耳粗铜针',travel?820:x+59,y,17,H*.60,()=>{cat(travel?820:x+59,y);tint('#3f3537',.055,y)})
 mainActor('14_hunter',state.title,x,y,18.7,H,()=>{
  hunter(x,y,miners?'walk':'look',{angle:travel?158:miners?158:141,wind:travel})
  tint('#392e34',.11,y)
 })
 layer('15_leak','孔内滴雨与冷风',-.54,1.15,()=>{
  cut([595,78,1005,78,966,739,490,742],()=>{rain(813,-.055,.14);spatter(739,565,958,19)})
  for(let t=0;t<19;t++)spot(rnd(306,381),rnd(696,736),rnd(.27,.76),'#d6b79e90')
  if(steamOn){
    for(let t=0;t<282;t++){
      let x=rnd(23,1566),y=rnd(0,733)
      if(x>385&&x<1120)continue
      chip(x,y,rnd(1,3.15),rnd(1.35,5.46),ivory)
    }
  }
 })
}
