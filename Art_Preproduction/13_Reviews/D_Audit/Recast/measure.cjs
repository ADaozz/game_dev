// Read-only pixel inspection. Run in this folder with Node 20+ and sharp.
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto'), sharp=require('sharp')
const {checks,targets}=require('./plates.js')
process.chdir(__dirname)
const root=path.resolve('../../../../')
const probes = {
 AshPlume:{'灰鞍':[645,210,480,324],'喙尖':[28,175,238,172],'近残穗':[242,248,62,138],'远长穗':[124,284,72,252],'双刺':[1137,294,187,167],'尾焰':[1490,385,679,282],'冠羽':[258,40,273,156]},
 Coppers:{'原装钱串':[504,521,128,107],'补针':[1294,50,112,62],'三空环':[1462,551,82,89]},
 SilverBraid:{'仰望发':[362,29,42,56],'白袖':[365,220,44,53],'鳞甲':[433,177,36,68],'腰扣':[426,247,58,35]},
 D4: {'灰鞍':[1100,684,145,98], '远骨':[238,152,143,110], '暗空':[1100,120,370,202], '尖焰':[977,627,63,41]},
 Hush02: {'灰鞍':[491,339,397,269],'近残穗':[230,399,31,109],'喙后长穗':[115,423,52,209],'冠羽':[190,133,271,184],'尾焰':[1405,561,296,171]},
 DayOne: {'远端穗':[1116,458,40,172],'近侧穗':[1050,408,59,222],'发顶':[712,149,86,41],'小腿胫':[764,583,72,139],'鞍垫':[582,624,91,67]},
 Huntress:{'仰望发':[411,26,47,60],'白袖':[419,217,46,47],'打底鳞片':[480,190,40,44],'腰扣':[473,250,57,27]},
 D1_Wake:{'工灯':[190,620,20,47],'发顶':[501,632,17,14],'发后墙':[466,600,27,60],'西汤碗':[426,728,39,36],'盘面':[804,729,375,15]},
 D2_Laundry:{'发顶':[418,475,21,18],'发后雨':[441,462,28,39],'猫面':[494,537,37,45],'谷中雨':[685,373,189,176],'洗过的衣袖':[484,356,74,105],'总槽':[1348,168,75,126],'湿地边缘':[153,616,240,21]}
}
const focus={Huntress:[[0,0,710,724],[710,0,610,724],[1320,0,852,724]],SilverBraid:[[0,0,710,724],[710,0,610,724],[1320,0,852,724]], Coppers:[[0,0,918,887],[918,0,856,887]]}
const result={}
let hashes='', csv='\ufeff图号,窗口,左,上,宽,高,有效像素数,显示亮度P05,显示亮度P50,显示亮度P95,RGB通道差中位\r\n'
function q(a,p) {
 const n=a.reduce((sum,n)=>sum+n,0);let total=0
 for (let i=0;i<a.length;i++){total+=a[i];if(total>=Math.ceil(p*n))return i}
}
function sample(image,box){
 const {w,h,p}=image
 const [x,y,u,v]=box
 if(x<0||y<0||u+x>w||v+y>h)throw Error('窗口越界 '+box)
 let luma=new Array(256).fill(0),spread=new Array(256).fill(0),count=0
 for(let j=y;j<y+v;j++)for(let i=x;i<x+u;i++){
    let o=4*(j*w+i),R=p[o],G=p[o+1],B=p[o+2],A=p[o+3]
    if(A<128) continue
    count++
    luma[Math.round(.2126*R+.7152*G+.0722*B)]++
    spread[Math.max(R,G,B)-Math.min(R,G,B)]++
 }
 if(!count)throw Error('空窗 '+box)
 return [count,q(luma,.05),q(luma,.5),q(luma,.95),q(spread,.5)]
}
function silhouette(a,scope) {
 const [x,y,u,v]=scope||[0,0,a.w,a.h]
 let x0=x+u,x1=x,y0=y+v,y1=y
 for(let j=y;j<y+v;j++)for(let i=x;i<x+u;i++){
   if(a.p[(a.w*j+i)*4+3]<128)continue
   if(i<x0)x0=i;if(i>x1)x1=i;if(j<y0)y0=j;if(j>y1)y1=j
 }
 return [x0,y0,x1-x0+1,y1-y0+1]
}
async function main(){
 for(const [id,[f]] of Object.entries(targets)) {
   const pathfile=path.resolve(f)
   if(!pathfile.startsWith(root+path.sep)) throw Error('工作区外参考 '+f)
   const sha256=crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
   hashes+=sha256+'  '+f+'\n'
   const {data,info}=await sharp(f).ensureAlpha().raw().toBuffer({resolveWithObject:true})
   let {width:w,height:h}=info,a={w,h,p:data}
   result[id]={w,h,sha256,bbox:silhouette(a),marks:{}}
   if(focus[id])result[id].actor=focus[id].map(f=>silhouette(a,f))
   if(id==='AshPlume')result[id].rightPeak=Array.from({length:16},(_,i)=>Math.max(...Array.from({length:h},(_,j)=>data[((w-16+i)+w*j)*4+3])))
   let local={'全图':[0,0,w,h],...(probes[id]||{})}
   for(let entry of checks){
     if(!targets[entry.id])throw Error(entry.id+' 缺待审稿')
     for(let [tag,ref,orig,draft] of entry.list){
      if(!targets[ref])throw Error(ref+' 缺对照稿')
      if(entry.id===id)local[entry.id+'·'+tag]=draft
      if(ref===id)local[entry.id+'·'+tag+'·参照']=orig
     }
   }
   for(let [tag,box] of Object.entries(local)){
     let raw=sample(a,box)
     result[id].marks[tag]=raw
     csv+=[id,tag,...box,...raw].join(',')+'\r\n'
   }
 }
 if(process.argv.includes('--check')){
  if(fs.readFileSync('measurements.js','utf8')!=='const metrics='+JSON.stringify(result,null,1)+'\n' ||
     fs.readFileSync('取样.csv','utf8')!==csv ||
     fs.readFileSync('参考.sha256','utf8')!==hashes) throw Error('原图或审查记录变化，逐项复审后重新取样')
 } else {
   fs.writeFileSync('measurements.js','const metrics='+JSON.stringify(result,null,1)+'\n')
   fs.writeFileSync('取样.csv',csv)
   fs.writeFileSync('参考.sha256',hashes)
 }
 console.log('原图',Object.keys(result).length,'对照',checks.reduce((a,x)=>a+x.list.length,0),'取样',csv.trim().split(/\n/).length-1)
 for(let id of Object.keys(result).filter(k=>checks.find(c=>c.id===k))) console.log(id, result[id].bbox,result[id].actor||'')
}
main().catch(e=>{console.error(e);process.exitCode=1})
