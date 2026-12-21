function layer(id,title,Z,scroll,draw,opt={}){
 const b=canvas(Math.round(1600*SS),Math.round(900*SS),()=>{
  c.scale(SS,SS)
  if(cam){c.translate(cam.x,cam.y);c.scale(cam.r,cam.r)}
  seed(173915+id.split('').reduce((a,q)=>a*31+q.charCodeAt(0),0))
  draw()
 })
 const ctx=C.getContext('2d');ctx.globalCompositeOperation=opt.blend||'source-over';ctx.drawImage(b,0,0);ctx.globalCompositeOperation='source-over'
 const path=layers+'/'+scene.id+'/'+id+'.png'
 const data={id,title,Z,scroll,...opt}
 if(EXP){
 const buf=b.toBuffer('image/png')
 // Each nonempty layer is auto-trimmed after downsampling. The offset is in world screen pixels.
 targets.push((async()=>{
  let {data:p,info}=await sharp(buf).resize(1600,900,{kernel:sharp.kernel.lanczos3}).ensureAlpha().raw().toBuffer({resolveWithObject:true})
  let x=1600,y=900,r=-1,d=-1
  for(let j=0;j<900;j++)for(let i=0;i<1600;i++)if(p[(j*1600+i)*4+3]){x=Math.min(x,i);y=Math.min(y,j);r=Math.max(r,i);d=Math.max(d,j)}
  if(r<0){data.hidden=true;return}
  let w=r-x+1,h=d-y+1
  Object.assign(data,{file:id+'.png',x,y,w,h})
  await sharp(p,{raw:{width:1600,height:900,channels:4}}).extract({left:x,top:y,width:w,height:h}).png().toFile(home(path))
 })())
 }
 plates.push(data)
}
function mainActor(id,title,x,y,w,h,draw,opt={}){
 layer(id,title,0,1,()=>{ground(x,y,w);draw()},Object.assign({pivot:[x,y],height:h},opt))
}
async function printScene(id){
 scene=scenes[id];if(!scene)throw Error('无镜号 '+id)
 scene.id=id
 state=states[scene.state||id]
 if(!state)throw Error('缺状态 '+id)
 C=createCanvas(Math.round(1600*SS),Math.round(900*SS))
 H=scene.H||100/1.3;cam=scene.cam;targets=[];plates=[]
 let dir=home(layers,id)
 if(EXP)fs.mkdirSync(dir,{recursive:true})
 run={id,state:scene.state||id,room:scene.room||state.room,H,eye:cam||null,footholds:scene.platforms||[],title:scene.title||state.title,parts:[],layers:plates}
 scene.make()
 await Promise.all(targets)
 let buf=C.toBuffer('image/png')
 let thumb=await sharp(buf).resize(1600,900,{kernel:sharp.kernel.lanczos3}).removeAlpha().png().toBuffer()
 run.sha256=crypto.createHash('sha256').update(thumb).digest('hex')
 fs.writeFileSync(home(out,id+'.png'),thumb)
 if(HD&&SS>=2){fs.mkdirSync(home(out,'HD'),{recursive:true});fs.writeFileSync(home(out,'HD',id+'.png'),buf)}
 let json=JSON.stringify(run,null,2)+'\n'
 if(EXP)fs.writeFileSync(path.join(dir,'layers.json'),json)
 const ix=home(out,'index.json'),ix0=fs.existsSync(ix)?JSON.parse(fs.readFileSync(ix,'utf8')):{}
 ix0[id]=run;fs.writeFileSync(ix,JSON.stringify(Object.fromEntries(Object.entries(ix0).sort()),null,2)+'\n')
 console.log(id,state.title,run.layers.length+' layers',run.sha256.slice(0,12))
}
async function load(){
 noise('paper')
 fs.mkdirSync(home(out),{recursive:true})
 let dirs=[pla,cast,'00_Art_Bible/Locked_Master/Paintings','06_Architecture/Material','07_Props_and_Interactions/Atelier','04_Creatures/Atelier']
 for(let dir of dirs)if(fs.existsSync(home(dir)))for(let f of fs.readdirSync(home(dir)))if(/\.png$/.test(f))images[path.parse(f).name]=await loadImage(home(dir,f))
 images.steel=await loadImage(home('../weapon.png'))
 await prepare();await measures()
 for(let k of (key.length?key:Object.keys(scenes)))await printScene(k)
}
load().catch(error=>{console.error(error);process.exitCode=1})
