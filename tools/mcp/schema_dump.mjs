import { spawn } from "node:child_process";
import fs from "node:fs";
const cfg = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const child = spawn(cfg.command, cfg.args, { stdio: ["pipe","pipe","pipe"], windowsHide: true, env: { ...process.env, ...(cfg.env||{}) } });
let buf=""; const pending=new Map();
child.stdout.on("data", d => { buf += d.toString(); let i; while((i=buf.indexOf("\n"))>=0){ const line=buf.slice(0,i).trim(); buf=buf.slice(i+1); if(!line) continue; let m; try{m=JSON.parse(line)}catch{continue} if(m.id!=null&&pending.has(m.id)){pending.get(m.id)(m); pending.delete(m.id);} } });
const send=o=>child.stdin.write(JSON.stringify(o)+"\n");
const req=(id,method,params)=>new Promise((res,rej)=>{const t=setTimeout(()=>rej(new Error("timeout")),60000); pending.set(id,m=>{clearTimeout(t);res(m)}); send({jsonrpc:"2.0",id,method,params:params??{}})});
const init = await req(1,"initialize",{protocolVersion:"2025-06-18",capabilities:{},clientInfo:{name:"schema",version:"1"}});
send({jsonrpc:"2.0",method:"notifications/initialized",params:{}});
const list = await req(2,"tools/list",{});
const want = process.argv.slice(3);
for (const t of list.result.tools) {
  if (!want.length || want.includes(t.name)) {
    console.log("## " + t.name + " — " + (t.description||"").slice(0,160).replace(/\n/g," "));
    console.log(JSON.stringify(t.inputSchema?.properties ?? {}, null, 1).slice(0, 1200));
    console.log("required:", JSON.stringify(t.inputSchema?.required ?? []));
  }
}
child.kill();
setTimeout(()=>process.exit(0),200);
