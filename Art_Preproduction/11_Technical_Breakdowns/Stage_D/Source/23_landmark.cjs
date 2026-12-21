// All long views use this single silhouette. Its contact with the deck, west pipe direction,
// three load paths and outside east fracture stay unchanged when seen through the hole.
function skyline(x,y,w,alpha=.7){
 at(x,y,()=>op(alpha,()=>{
  const shale='#61575c',frost='#aaa6a2',rig='#49454b',light='#978f8c',pale='#71686a',dark='#3a383d'
  function needle(u,top,left){
   at(u,top,()=>{
    let h=78-top
    poly([-21,h,-14,h*.62,-12,23,-7,22,-6,10,-1,8,0,-1,2,-4,4,7,6,6,7,21,10,19,12,h*.74,18,h],shale)
    poly([-18,h,-10,h*.6,-9,24,-6,24,-5,13,-.32,8,2,-4,1,48,-4,h*.8,-6,h],light)
    poly([3,7,7,34,12,h,5,h],rig)
    line([-6,29,-5,48,-6,84],frost,1.42)
    line([2,11,.3,h*.6,-4,h*.88],pale,1.6)
    poly([-9,25,-6,28,1,28,4,24,-4,26],pale)
    for(let i=0;i<3;i++)line([i*2-5,30,i*2-6,46],shale,.65)
   },0,left?1:-1,1)
  }
  needle(-86,-72,true);needle(87,-43,false)
  rect(-82,-18,165,2.8,rig);rect(-82,-12.2,165,1.37,rig)
  for(let t=-79;t<75;t+=11)line([t,-12,t+5,-17,t+11,-12],rig,1.24)
  line([-78,14,-71,-3,-55,-12],rig,2.2);line([78,15,69,-3,54,-12],rig,2.1)
  for(let k of [-16.4,0,16.4]){line([k,-16,k,10],rig,1.92);rect(k-1.85,-19.6,3.7,11,rig);rect(k-2.1,4,4.2,8,rig)}
  for(let j=0;j<4;j++){
   let t=42+j*4.8
   line([-11+j*5,36,-11+j*5,t-3,-15+j*5,t,-61,t,-66,t+4,-78,t+4],rig,2.49)
   rect(-49-j%2*5,t-1.65,1.8,3.34,rig)
  }
  poly([-15,6,-9,4,-8,0,8,0,9,4,15,6,16,19,20,29,14,34,7,38,6,42,-7,42,-9,38,-21,31,-17,19],dark)
  poly([-16,6,-6,7,-5,27,-20,29,-16,19],pale)
  line([-18,9,-8,10,7,10,17,9],light,1);rect(-21,28,42,1.6,shale)
  line([0,41,0,64],rig,2.7);oval(0,53,5.4,5.4,null,1.2,rig)
  rect(-83,64,167,2.9,rig);rect(-82,67,163,3,shale)
  for(let u of [-75,-50,50,75])line([u,68,.85*u,77],rig,2.4)
  line([93,26,106,16,130,10],rig,2)
  line([118,13,127,15],shale,1.63);line([126,15,124,20,127,23],rig,1.32)
  line([115,14,116,29],rig,.88)
 }),0,w/200)
}
function hatch(x,y,w,open=false){
 ground(x,y,w)
 let p=[x-w/2,y-1,x-w*.42,y-7,x+w*.42,y-7,x+w/2,y]
 poly(p,'#241e20',1.25,'#9d816a')
 if(open)at(x,y-7,()=>{
   rect(-w*.45,-w*.74,w*.91,w*.75,'#281f2047')
   for(let i=0;i<7;i++){let u=w*(-.435+i*.145);beam(u,-w*.74,u,0,2.61)}
   for(let q of [0,-w*.69]){beam(-w*.45,q,w*.45,q,3.27);bolt(-w*.37,q,1.52);bolt(w*.37,q,1.52)}
   line([-w*.27,-w*.74,-w*.44,-w],iron[4],2.48)
 })
 else{
  for(let k=-.365;k<=.37;k+=.092){let a=x+w*k;line([a,y-7,a+k*5,y-1],iron[4],2.11)}
  line([x-w/2,y,x+w/2,y],'#b49a80',1.37)
  ring(x,y-4,2.35,iron,0)
 }
}
function valve(x,y,hot,pin){
 at(x,y,()=>{
  ground(0,0,23)
  pipe([0,1,0,-35],13,iron)
  for(let t of [-4,-31])strap(0,t,24,6)
  pipe([0,-28,13,-28,17,-24,17,-2],6)
  ring(0,-30,10.7,iron,0)
  for(let a=0;a<3;a++)at(0,-30,()=>beam(-9,0,9,0,1.93),Math.PI/3*a)
  bolt(0,-30,3.4)
  rect(-6,-46,12,7,grad(-6,0,6,0,'#342324','#c09970','#9d7752','#523c35'))
  if(hot)halo(1,-37,18,29,'#f6b25878','#ff9a4b18','#da634200')
  if(pin){
    poly([-3,-45,2,-45,1,-41,-1,-41],'#251f22',.67,'#c2ac8a')
    line([1,-43,1,-40],'#ea8b4d',.86)
  }
 })
}
function windHole(x,y){
 rect(x-26,y-38,52,39,'#443831')
 rect(x-23,y-34,46,34,'#201c1c')
 for(let k=0;k<6;k++)beam(x-21+k*8.5,y-33,x-21+k*8.5,y,2.9)
 for(let k=0;k<4;k++)beam(x-23,y-33+k*10.3,x+23,y-33+k*10.3,2.3)
 for(let t of [-24,24])for(let k of [-36,-2])bolt(x+t,k+y,1.42)
 line([x-24,y-38,x+24,y-38],'#a38167',1.34)
}
function bowls(x,y){
 ground(x,y,10)
 for(let j=0;j<3;j++)at(x+(j===2?-.84:0),y-j*3.1,()=>{
   pathD('M-5.4 -5 Q-4.38 .04 -1.96 0 H2 Q4.58 -.77 5.39 -4.98Z',grad(-5,-5,4,-1,'#716056','#bca48d','#dcc5ad','#8b7663','#665442'),.32,'#4c3f3a')
   oval(0,-5.07,5.4,.92,'#675247',.46,'#eadcc1')
   if(j===2)poly([2,-5.72,3,-4,4.13,-5.3],'#4d3d33')
   line([-1.8,0,2,0],'#403631',.53)
  },j===2?.22:0)
 run.parts.push({prop:'三只粗瓷碗',x,y,diameter:10.8,diameterH:10.8/H})
}
function gate(x,y,open){
 const X=1407.69
 ground(x,y,56)
 // The fore and aft jambs follow the depth axis. A thin iron partition is seen from its side.
 for(let s of [-1,1]){
  const u=x+s*22.9
  beam(u,y,u,y-260,6.4,iron,40)
  for(let v of [0,-255])strap(u,y+v-6,12,18)
 }
 const h=open?0:1
 let v=y-(1-h)*210
 for(let k=-1;k<=1;k++)beam(x+k*11.4,v,x+k*11.4,v-245,2.83)
 for(let z of [-244,-211,-77,-5])beam(x-22,v+z,x+22,v+z,4)
 for(let k of [-1,1])line([x+13*k,v-210,x,v-229],iron[1],2)
 rect(x-26.7,y-267,53.4,12,iron[1])
 beam(x-26,y-260,x+27,y-260,6)
 beam(x+25,y-261,1363,y-261,6)
 beam(x+27,y-258,1335,y-309,5)
 strap(1347,y-263,22,18)
 line([x+18,y-71,X-13,y-71,X-6,y-66],iron[3],2.82)
 beam(X,y-4,X,y-65,13,iron,19)
 strap(X,y-9,29,12)
 ring(X,y-66,8,iron,0)
 line([X,y-66,X+(open?-11:15),y-93],iron[1],4.4)
 bolt(X+(open?-11:15),y-93,4.5)
}
function oil(x,y,r=1){
 at(x,y,()=>{
   halo(0,-11,79,83,'#ed993359','#ef96311c','#d06c1000')
   rect(-5,-3,10,3,'#342527')
   rect(-3,-6,6,4,'#8a572e')
   pathD('M-2 -6 Q-7 -11 -3 -15 L-2 -21 L2 -21 L3 -15 Q7 -11 2 -6Z','#fbb45c73',.57,'#fadfa884')
   oval(0,-10,2.1,4,'#ffcd80');oval(0,-10,1,3,'#fff0ca')
   line([-3,-20,3,-20],'#946643',1)
 },0,r)
}
function bench(x,y){
 at(x,y,()=>{
  halo(-55,-48,202,141,'#d7985150','#ebaa5312','#5b301100')
  for(let i of [-141,-65,-19]){
   beam(i,0,i,-36,6)
   beam(i,-16,i+(i===-19?-16:18),-35,3)
  }
  beam(-148,-34,-10,-34,7)
  rect(-113,-30,45,21,'#48342b')
  for(let i=0;i<2;i++){rect(-111,-29+10*i,42,8,'#624536');bolt(-92,-25+10*i,1.53)}
  for(let i of [-127,-135,-71]){rect(i,-48,6,10,'#261f20');rect(i-1,-50,8,2,'#5b4030')}
  for(let k=0;k<7;k++)line([-127,-42,-127+rnd(-7,8),-56-rnd(1,8)],'#997658',1.12)
  ring(-50,-47,8,iron,6)
  rect(-34,-42,14,4,'#6c5140')
  edge(-142,-37,-11,-37,'#d6b27c',1.18)
  oil(-76,-38,1)
 })
}
