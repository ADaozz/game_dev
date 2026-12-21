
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

