let seats,wing,betweens
async function measure(file,splits=[0],alpha=104,dir=cast){
 const {data,info:{width:w,height:h}}=await sharp(home(dir,file+'.png')).ensureAlpha().raw().toBuffer({resolveWithObject:true})
 return splits.map((k,i)=>{
   let l=Math.round(w*k),r=Math.round(w*(splits[i+1]||1)),x=r,y=h,X=-1,Y=-1
   for(let j=0;j<h;j++)for(let t=l;t<r;t++){
    if(data[(t+j*w)*4+3]<alpha)continue
    if(t<x)x=t;if(t>X)X=t;if(j<y)y=j;if(j>Y)Y=j
   }
   if(X<0)throw Error(file+' 无内容')
   return [x,y,X-x+1,Y-y+1]
 })
}
async function measures(){
 if(images.SecondWind)wing=(await measure('SecondWind'))[0]
 if(images.BackPews)seats=(await measure('BackPews',[0],128,pla))[0]
 if(images.Keepsakes)betweens=await measure('Keepsakes',[0,.312,.584])
 if(process.env.REPORT)console.log(JSON.stringify({wing,seats,betweens}))
}
function scribeBench(x,y){
 let [l,t,w,h]=betweens[0]
 ground(x,y,14)
 img('Keepsakes',l,t,w,h,x-w/h*.42*H,y-.84*H,w/h*.84*H,.84*H)
}
function stalls(){
 if(!images.BackPews)return
 let [l,t,w,h]=seats
 let a=478,v=clamp(a*h/w,65,109)
 // Perspective compression of the same row along the north curve behind the central lift.
 const left=542
 rect(548,705,474,4,'#4c3f40')
 halo(765,707,423,23,'#231f219e','#2f1f1f00')
 img('BackPews',l,t,w,h,left,705-v,a,v)
 tint('#3e3438',.21,716)
}
