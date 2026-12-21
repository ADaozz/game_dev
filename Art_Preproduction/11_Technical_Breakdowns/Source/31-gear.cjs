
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

