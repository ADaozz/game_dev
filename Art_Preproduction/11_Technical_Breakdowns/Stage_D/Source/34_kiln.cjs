// R7-05 shallow ash gutter. The same exposed fluvial bank and old seat persist when
// M1 leaves. Only the reflected component is visible beyond the lamp's 5.2H radius.
function kilnWater(){
 // The ditch is BELOW AND BEHIND the play strip. Streaks descend from the drip edge.
 face([0,579,53,601,124,619,210,624,307,678,414,688,528,733,582,748,775,791,1650,709,1610,933,-50,950],bone,2,.79)
 face([0,655,165,681,277,714,357,722,399,747,482,753,554,786,630,870,663,915,0,900],bone,2,.74)
 poly(erode([0,774,214,741,381,757,435,757,533,776,561,780,628,817,634,860,325,843,0,806],6,24),'#1b181c')
 poly(erode([270,808,415,783,535,787,592,816,628,825,570,841,477,837,399,836],5,21),'#373234')
 cut([271,810,408,784,491,771,553,781,642,827,513,844,355,831],()=>{
   for(let k=0;k<460;k++){
    let x=rnd(254,617),y=rnd(775,849)
    op(rnd(.04,.51),()=>edge(x,y,x+rnd(1,44),y+rnd(-1,1),pick(['#87837e','#74635a','#1b171b','#4e4943']),rnd(.53,2)))
   }
 })
 for(let k=0;k<23;k++){
  let x=rnd(490,511)
  op(rnd(.03,.21),()=>line([x,726,x-8,734,x-5,764,x+6,792],'#d3cab8',rnd(.4,1.67)))
 }
 for(let j=0;j<12;j++){
  oval(503+rnd(-12,12),794+rnd(-6,5),rnd(4,22),rnd(.38,2.6),null,.8,'#bfbab046')
 }
}
function sleepers(){
 ground(349,766,83)
 if(images.Keepsakes){
  for(let [x,idx] of [[340,1],[395,2]]){
    let [left,t,w,h]=betweens[idx],a=48*w/h
    img('Keepsakes',left,t,w,h,x-a/2,718,a,48)
  }
 }
 halo(374,741,75,44,'#1b17182d','#211d2000')
 // A bent reach-rail with a split and two surviving stanchions.
 for(let u of [69,275,458]){
  let n=697+(u-68)*.038
  beam(u,n,u-4,758+(u-280)*.073,5,bone,23)
  strap(u-4,758+(u-280)*.073,13,8,bone)
 }
 line([0,685,134,695,289,701,456,708,516,716,535,725],bone[0],6)
 line([0,682,134,692,289,698,456,705,516,713,535,722],bone[4],2.16)
 edge(130,691,319,701,bone[6],1.13)
 line([395,706,416,712,425,711],bone[5],1.62)
 for(let u of [-1,1]){beam(532+u*11,782,532+u*8,763,3.63);beam(532+u*5,772,532+u*6,768,2)}
 beam(517,764,547,764,4.5)
 loose(290,140,769,17,bone)
}
function kilnRocks(){
 const slope=erode([-8,744,88,728,160,748,231,772,351,772,432,798,440,888,482,927,-5,932],6,22)
 face(slope,bone,2,.98)
 const toe=erode([489,923,501,869,536,840,541,815,588,774,639,759,699,739,780,751,901,744,966,751,1090,732,1293,736,1405,723,1449,709,1537,716,1613,692,1619,951],8,31)
 face(toe,bone,2,.94)
 const path=erode([570,730,648,727,713,729,811,725,979,729,1106,724,1225,724,1299,722,1330,728,1420,734,1444,753,1344,764,1179,763,1110,779,1032,775,930,791,866,784,817,779,703,797,637,789,600,767],5,37)
 poly(path,grad(565,742,1392,738,'#393030','#69605b','#898279','#666360','#544748','#30292b'))
 cut(path,()=>{
   for(let i=0;i<188;i++){
    let x=rnd(530,1470),y=rnd(712,797)
    op(rnd(.04,.45),()=>chip(x,y,rnd(5,121),rnd(1,8),schist))
   }
   scar(540,727,872,60,31,521,-.18)
   tooth(540,715,974,71,.61)
 })
 for(let j=0;j<3;j++){
   let x=596+j*106
   poly(erode([x,745+j*8,x+68,748+j*7,x+98,758+j*8,x+61,751+j*9],2,21),'#211b20')
 }
 for(let k=0;k<7;k++){
   let x=614+k*122+rnd(-38,23),y=rnd(752,798)
   const a=[x-44,y+10,x+13,y,x+24,y+7,x+49,y+5,x+146,y-14,x+97,y+14,x+41,y+17,x-21,y+37]
   poly(erode(a,2,23),grad(x,y-3,x+12,y+16,bone[5],bone[3],bone[1]))
   edge(x-27,y+7,x+24,y-1,bone[7],1.87)
   poly(erode([x-21,y+17,x+74,y+16,x+127,y+4,x+88,y+32,x+39,y+51,x+15,y+95,x-11,y+69],7,23),'#1e191c94')
 }
 for(let k=0;k<158;k++){
   let x=rnd(630,1450),y=rnd(730,761)
   op(rnd(.15,.74),()=>rect(x,y,rnd(1,23),rnd(.15,1.37),pick(['#c5bdb1','#696263','#333238'])))
 }
 loose(571,117,735,17,bone);loose(1226,196,734,53,bone)
 line([613,732,853,733,915,732,1066,733,1172,732,1289,733],'#7b6f6691',1.1)
 weather(.25)
}
function hush(){
 const x=945,y=732,s=182/2118
 img('AshPlume',43,30,2118,648,x,y-(663-30)*s,182,648*s)
 run.parts.push({actor:'M0',x:1036,y,width:182,standingH:140,poseHeight:s*648,beak:[945.86,y-(663-336)*s],tail:[1127,y-(663-563)*s],source:'D4 + AshPlume',lightOrigin:[1016,647],radius:H*5.2})
}
function bird(x,y,mineral=false){
 const q=wing
 let [u,v,w,h]=q
 img('SecondWind',u,v,w,h,x-.91*H,y-H*1.4,1.82*H,H*1.4)
 let z=H/100
 at(x,y,()=>{
   // The rough half hitch, the two scars left after release. Thorned state retains the broken tips.
   for(let t of [-1,1])oval(17,-47,3.4,1.56,null,1.17,t>0?'#937353':'#563627',t*.73)
   if(mineral)for(let j of [0,1])poly([-5-7*j,-70+j*2,-12-j*8,-80,-9-8*j,-66],'#15161e')
   else for(let j=0;j<2;j++)line([-14-j*3,-71+j*3,-5-j*3,-65+j*2],'#e5d7bf80',.67)
   halo(66,-118,20,23,'#dcfff22c','#dbffe900')
 },0,z)
 run.parts.push({actor:state.mount.stage,x,y,width:H*1.82,height:H*1.4})
}
function ash(){
 const gone=!state.mount.visible
 layer('01_deep','岩壁光被吞没',30,.23,()=>{
  rect(0,0,1600,900,'#141315')
 })
 layer('02_bone','大肋与垂井 · 远端低反射',7.5,.61,()=>{
   img('RibDark',0,0,1600,900)
   rect(0,0,1600,900,grad(248,308,933,586,'#17151a91','#1816196d','#100f1110'))
   // Near mineral surfaces only. Value falls with radius; upper-left mass is visible as silhouette.
   if(!gone)halo(1016,646,519,500,'#b2e1d239','#9CC6BE26','#65797710','#485d5f00')
 })
 layer('03_ditch','废灰沟 · 逆着找来的水',2.4,.9,()=>kilnWater())
 layer('04_folk','弃民离光三丈 · 手边断栏',2.35,.91,()=>sleepers())
 layer('05_bank','硬缘 · 主路 732',0,1,()=>kilnRocks())
 if(!gone){
  layer('06_return','湿石回光 · 只照地面',.1,1,()=>{
   cut([337,750,511,731,618,725,821,728,1127,722,1309,721,1493,796,1161,778,792,778,481,815],()=>{
    halo(1022,730,514,65,'#d9eee4aa','#bcdbd32f','#aac9c400')
    for(let i=0;i<77;i++){
     let u=rnd(856,1155)
     edge(u,rnd(732,745),u+rnd(12,42),rnd(732,745),'#d3eae84c',1.35)
    }
   })
   halo(511,782,102,19,'#bbc9c832','#becfc500')
   halo(835,693,149,108,'#e2dcc73a','#e5caad00')
  })
  mainActor('07_cat','猫在后面 · 钱圈缺三',725,732,26,60,()=>{
   cat(725,732);tint('#272022',.27,732)
  })
  mainActor('08_hunter','悬手 · 披风与右腰绞筒',835,732,32,100,()=>{
   hunter(835,732,'walk',{angle:146,wind:false});tint(grad(801,692,854,662,'#171622','#543f41','#bbd5c2'),.17,731)
  })
  mainActor('09_wounded','喙刚抬起 · M0',1011,732,99,55.7,()=>hush())
  layer('10_phosphor','青白磷焰 · 三处局部发光',0,1,()=>{
   halo(986,687,89,69,'#abf1ee35','#9dc7be13','#8bc6b800')
   halo(972,686,33,26,'#d7fff136','#c8fff000')
   halo(963,710,23,30,'#edfff132','#b5e8e900')
   halo(1094,722,67,16,'#d4fff734','#dcf8ea00')
   for(let k=0;k<4;k++){
    pathD('M'+(968+3*k)+' '+(687+k)+' q7 -2 9 -7 t10 -6 q-7 2 -9 6 t-10 7','#d7fff667')
   }
  })
 }else{
   layer('10_black','冷焰离场 · 余光不追人',0,1,()=>{
    rect(0,0,1600,900,'#0b0a0dda')
    halo(385,732,132,85,'#3e353325','#39302b00')
   })
 }
 layer('11_lip','近侧剥开的页岩',-2.2,1.25,()=>{
  const p=erode([0,791,120,813,211,834,253,857,326,875,365,919,-7,925],6,14)
  face(p,bone,2,.94)
  face([1550,774,1610,761,1610,920,822,925,955,866,1121,851,1297,824],bone,2)
  comp('source-atop',()=>rect(0,739,1600,180,gone?'#09090ce7':'#0b0c1087'))
 })
}

