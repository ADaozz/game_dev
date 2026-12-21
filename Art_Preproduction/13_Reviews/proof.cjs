// Produces only QA derivatives. Run in Art_Preproduction with Node 20+ and sharp.
const fs=require('node:fs'),path=require('node:path'),sharp=require('sharp')
async function board(layout,id,base='13_Reviews/Proofs',width=440){
 fs.mkdirSync(base,{recursive:true})
 const h=Math.floor(width*9/16),gap=12,overlay=[],rows=[]
 for(let i=0;i<layout.length;i++){
   let [file,x=.34,y=.68,r=.245]=Array.isArray(layout[i])?layout[i]:[layout[i]]
   let {width:w,height:v}=await sharp(file).metadata()
   let cw=Math.min(w,Math.round(w*r)),ch=Math.min(v,Math.round(cw*h/width))
   let box={left:Math.max(0,Math.min(Math.round(x*w-cw/2),w-cw)),top:Math.max(0,Math.min(Math.round(y*v-ch/2),v-ch)),width:cw,height:ch}
   let lum=await sharp(file).flatten({background:'#15191c'}).greyscale().raw().toBuffer()
   let hist=new Array(256).fill(0)
   for(let b of lum)hist[b]++
   let q=[.05,.5,.95].map(k=>{let m=0;return hist.findIndex(n=>(m+=n)>=k*lum.length)})
   let y0=i*(h+40)+gap
   let tag=path.basename(file).replace(/[&<>]/g,' ').replace(/[^\x20-\x7e]/g,'')
   let label='<svg width="'+(width*3)+'" height="28" xmlns="http://www.w3.org/2000/svg"><text x="2" y="20" fill="#ceb795" font-family="DejaVu Sans" font-size="14">'+tag+'    /    '+w+' x '+v+'     |     05   50   95     '+q.join('   ')+'    |     crop   '+Object.values(box).join('   ')+'</text></svg>'
   overlay.push({input:Buffer.from(label),left:gap,top:y0+h})
   for(let c=0;c<3;c++){
     let a=sharp(file).flatten({background:'#161b20'})
     if(c===1)a=a.greyscale()
     if(c===2)a=a.extract(box)
     overlay.push({input:await a.resize(width,h,{fit:'contain',background:'#161b20'}).png().toBuffer(),left:gap+(width+gap)*c,top:y0})
   }
   rows.push({file,w,v,box,q})
 }
 let outfile=path.join(base,id)
 await sharp({create:{width:(width+gap)*3+gap,height:layout.length*(h+40)+gap,channels:3,background:'#0c1116'}}).composite(overlay).png().toFile(outfile+'.png')
 fs.writeFileSync(outfile+'.json',JSON.stringify(rows,null,2))
}
module.exports=board
if(require.main===module)board(JSON.parse(process.argv[3]),process.argv[2],undefined,+process.argv[4]||440).catch(e=>{console.error(e);process.exitCode=1})
