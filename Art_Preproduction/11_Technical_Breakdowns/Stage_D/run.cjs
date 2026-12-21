// Files share a private drawing context. Use 'node run.cjs D1 D2 ...' here.
const fs=require("node:fs"),path=require('node:path')
const root=path.join(__dirname,'Source')
const files=fs.readdirSync(root).filter(f=>f.endsWith('.cjs')).sort()
const all=files.map(f=>fs.readFileSync(path.join(root,f),'utf8')).join('\n\n')
require('node:vm').compileFunction(all,['require','__dirname'],{filename:'Stage_D.cjs'})(require,__dirname)
