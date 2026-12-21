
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

