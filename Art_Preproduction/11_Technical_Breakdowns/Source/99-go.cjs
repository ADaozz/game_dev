const blocks={chapel:[outdoors,hall,cobbles],cast:[gear,friends],folk:[citizens]}
let all=!process.argv[2];if(!all)Object.assign(catalog,JSON.parse(fs.readFileSync(folder+'/atlas.json')))
for(let [id,sets] of Object.entries(blocks))if(all||process.argv.includes(id))for(let draw of sets)draw()
fs.writeFileSync(folder+'/atlas.json',JSON.stringify(catalog))
