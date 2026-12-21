// The same distant gallery scene is used twice. Slide the far spine behind
// the nearer dome (bearing 55.18° vs 62.45°). The rail breaks outside its support.
function farGallery(){
 img('NarrowSea',0,0,1672,941)
 // The fourth pipe runs below the three leftward pipes. Weather makes the upper skin light.
 const p=[1300,217,1335,217,1350,230,1380,230,1389,224]
 line(p,'#5b5558',4.3);line(p.map((t,i)=>i%2?t-1.62:t),'#827d7b',1)
 for(let k=0;k<4;k++){
  let u=1322-k%2*3,t=192+8.4*k
  rect(u,t-3,3,5.7,'#615b5c');rect(u,t-3,2,1,'#ada096')
 }
 // Braced hanging valve, the only level link between unequal peaks.
 line([1299,279,1503,279],'#5f595b',6.7)
 line([1299,274,1503,274],'#ada5a1',1)
 for(let a=1301;a<1490;a+=22)line([a,277,a+11,286,a+22,277],'#534e53',2.1)
 line([1411,242,1411,269],'#625e60',3);oval(1411,262,8.1,8.1,null,2.72,'#666265')
 line([1403,262,1419,262],'#6d6567',1.7)
 // The surviving eastern cliff under the outboard wreck.
 line([1540,168,1592,146,1600,145],'#645e5c',3.5)
 line([1542,189,1574,155,1587,158,1593,154],'#726967',3.08)
 line([1578,157,1583,188,1581,195],'#5d585b',1.3)
 line([1598,145,1608,142,1617,144],'#716766',2.2)
 rect(1580,177,6,6,'#6e6968')
 for(let j=0;j<17;j++)line([1299+j*12,271,1299+j*12,277],'#686362',1.41)
 line([1296,272,1504,272],'#7a7271',.92)
}
function vista(){
 // Shared camera projection with a soft haze seam *below* the load deck;
 // z-order remains independent above and below the main cirque.
 layer('01_high','高廊 · 断轨在东墩之外',175,.052,()=>{
  at(-99,0,()=>farGallery(),0,1600/1672,900/941)
  img('NarrowSea',1625,0,47,941,1456,0,144,900)
 })
 layer('02_town','崖外住宅 · 穹顶双塔 · 矿索',90,.212,()=>{
  img('NarrowSea',0,0,1600,900)
  comp('destination-in',()=>{
   rect(0,0,1600,900,grad(0,266,0,382,'#00000000','#000000ff'))
  })
 })
}
function pinCloth(x,t,d=1){
 at(x,t,()=>{
 line([-1,0,-1,5],'#3c2a23',1.62);line([1.1,.3,1.1,-3],'#b59a79',1.25)
 },-.17,d)
}
function clothesline(){
 const p='M92.31 473.85 Q286 555.8 423.08 501.54'
 pathD(p,null,2.1,'#312727');pathD('M92.31 472.77 Q286 554.7 423.08 500.39',null,.68,'#bda783')
 line([415,684,424,494],'#211b1e',6.5);line([414,669,422.5,493],'#92765a',1.28)
 rect(417,489,13,6,'#322b29');bolt(424,492,2.63)
 strap(416,674,16,14)
 let q=erode([350,518,374,516,381,514,382,526,370,563,361,574,351,569,337,567,331,571,333,563,338,552],1.8,7.1)
 poly(q,grad(346,517,362,575,'#96867b','#71615d','#594b4b','#725e55'))
 cut(q,()=>{
  for(let s=0;s<12;s++)line([322,512+s*6,382,519+s*6],'#2b24294a',1.59)
  for(let s=0;s<11;s++)line([340+s*5,516,319+s*5,585],'#b3a7984d',1.6)
  poly([376,513,387,519,370,580,357,569],'#34262d61')
  poly([353,520,366,515,342,564,334,567],'#eed9be30')
 })
 let r=[313,521,338,519,342,523,332,543,327,561,318,559,315,562,310,560,294,556,290,558,295,548,297,545,303,534,302,532]
 poly(r,grad(304,519,322,561,'#c4b9aa','#a8937d','#8c7c72','#625351'))
 line([309,524,302,543,295,552],'#cec1ad',1.5)
 poly([331,520,334,522,322,560,314,559],'#47373c66')
 for(let k of [313,336,350,376])pinCloth(k,k<340?520:516)
 for(let a of [333,351,373]){
  line([a,520,a-6,544,a-15,559],'#4b414350',1.52)
 }
 // Three drops falling from a leaking gutter into the same worn dip.
 for(let k=0;k<15;k++)line([481-k*.03,235+28*k,481-k*.1,239+28*k],'#ede7d999',.8)
}
function pulley(x,y){
 at(x,y,()=>{
  ground(0,0,33)
  for(let k of [-1,1]){
   beam(k*18,-1,k*18,-34,7.8)
   beam(k*28,-1,k*18,-27,4.2)
   strap(k*22,-4,18,7)
  }
  beam(-26,-28,30,-28,7.3)
  rect(-13,-37,26,19,grad(0,-37,0,-18,'#a2896e','#62514b','#362d30','#201e21'))
  for(let i=0;i<12;i++)line([-13+2.35*i,-37,-14+i*2.35,-19],'#2e2428',1.38)
  for(let k of [-1,1]){
   oval(k*15,-27,4,14,iron[3],1.32,iron[5])
  }
  line([22,-28,31,-28,31,-19,38,-19],iron[1],3.4)
  line([38,-19,45,-19],iron[4],5)
  ring(-19,-28,5,iron,0)
  line([-2,-36,-37,-14,-52,-7,-54,0],iron[1],1.6)
 })
}
function landing(){
 const x=799.8,y=701.54,X=1038.46
 // Rock tooth, rail bolts pass through the whole height of the bed.
 face([728,922,747,865,762,851,771,786,797,741,803,710,878,707,879,809,861,853,851,930],schist,2)
 face([810,723,877,726,877,828,853,930,814,930,823,852],bone,2)
 beam(851,720,843,860,21,iron,23)
 beam(868,720,865,858,21,iron,23)
 beam(971,727,851,830,14,iron,27)
 beam(1011,720,865,844,20,iron,24)
 beam(820,715,1028,715,22,iron,32)
 for(let j of [853,874,990])strap(j,717,24,22)
 strap(846,848,32,19)
 for(let j of [876,983]){ring(j,733,6.1,iron,5)}
 top(x,X,y,13,schist,49,1.5)
 for(let j=0;j<41;j++){
 let a=rnd(x+20,X),h=rnd(2,12)
 if(j%5===1)line([a,y+15,a-.08,y+15+h],'#b0b4bd7d',.95)
 }
 pulley(962,y)
 loose(841,60,y,8)
}
function cliff(){
 const initial=!state.cat.visible
 vista()
 layer('03_drain','露天集水 · 细雨',16,.45,()=>rain(1240,-.037,.092))
 layer('04_eaves','煤窗和铁门 · 屋檐下',2.1,.97,()=>{
  // Preserve the deep roof, clip halo by a luma-independent alpha import at the paint edge.
  img('clearEaves',0,0,1024,1290,0,-70,618,783.6)
  img('clearEaves',0,1289,1024,247,0,712.41,618,196.88)
  // Supporting shale disappears below the camera. Build the footing behind eave on same plane.
  comp('destination-over',()=>{
   face([-10,695,571,686,563,741,493,814,479,932,-10,920],schist,2)
  })
  clothesline()
  weather(.16)
 })
 layer('05_stage','晒衣台断口和低巷',0,1,()=>{
  // The exact jump mouth and standing plane. Painterly scars identify wet stone.
  ground(570,679,50)
  face([547,657,562,654,593,654,601,659,600,685,544,685],schist,2)
  top(546.15,600,655.38,23,schist,40,.63)
  edge(345,681,545,681,'#dbd7cc',.87)
  landing();weather(.28)
 })
 layer('06_gas','煤灯反照 · 一小片檐下积水',.4,1,()=>{
  halo(70,446,96,128,'#f3a35b29','#da722100')
  halo(74,684,88,11,'#ffcf8547','#93420f00')
  for(let i=0;i<34;i++){let x=rnd(24,141),y=rnd(671,695);rect(x,y,rnd(1,10),rnd(.4,1.15),'#ffe4b573')}
 })
 mainActor('07_hunter','仰望 · '+state.blade.note,473.08,680,18,H,()=>{
  hunter(473.08,680,'look',{wind:true,angle:initial?151:148})
  tint('#262030',.082,681)
 })
 if(!initial)mainActor('08_cat','铜针和空钱圈',573.08,655.38,15,H*.60,()=>{cat(573.08,655.38);tint('#23232b',.081,655)})
 layer('09_stone','青苔从石缝外翻',-.55,1.08,()=>{
   loose(3,62,692,19,schist)
   loose(298,35,683,8,schist)
   for(let t of [355,528,599,813,1032]){line([t,t<610?696:716,t+.22,t<610?700:728],'#dedce286',.92)}
 })
 layer('10_rain','近雨和触地水花',-1.2,1.34,()=>{
  cut([417,-10,1600,-10,1610,910,274,910,271,392,390,397,356,241,495,212],()=>rain(2027,-.05,.186))
  spatter(680,347,613,37);spatter(702,805,1033,24)
 })
}
