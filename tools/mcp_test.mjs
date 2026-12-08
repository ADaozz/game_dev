// 按 JSON 剧本调用 MCP Server 的多个工具，输出结构化结果。
// 用法：node tools/mcp_test.mjs tools/mcp/blender_calls.json
//
// 剧本格式：
// {
//   "command": "C:/path/to/python.exe",
//   "args": ["-m", "blender_mcp"],
//   "calls": [{"name": "get_scene_info", "arguments": {}}]
// }

import { spawn } from "node:child_process";
import fs from "node:fs";

const cfgPath = process.argv[2];
if (!cfgPath) {
  console.error("usage: node mcp_test.mjs <config.json>");
  process.exit(2);
}
const cfg = JSON.parse(fs.readFileSync(cfgPath, "utf8"));

const child = spawn(cfg.command, cfg.args ?? [], {
  stdio: ["pipe", "pipe", "pipe"],
  windowsHide: true,
  env: { ...process.env, ...(cfg.env ?? {}) },
});

let buf = "";
let stderrText = "";
const pending = new Map();

child.stderr.on("data", (d) => {
  stderrText += d.toString();
});
child.stdout.on("data", (d) => {
  buf += d.toString();
  let i;
  while ((i = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, i).trim();
    buf = buf.slice(i + 1);
    if (!line) continue;
    let msg;
    try {
      msg = JSON.parse(line);
    } catch {
      continue;
    }
    if (msg.id != null && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    }
  }
});

function send(o) {
  child.stdin.write(JSON.stringify(o) + "\n");
}

function request(id, method, params, ms = 60000) {
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error(`timeout ${method} id=${id}`)), ms);
    pending.set(id, (m) => {
      clearTimeout(t);
      resolve(m);
    });
    send({ jsonrpc: "2.0", id, method, params: params ?? {} });
  });
}

const out = { server: null, protocol: null, tools: [], results: [], stderrTail: "" };

(async () => {
  try {
    const init = await request(1, "initialize", {
      protocolVersion: "2025-06-18",
      capabilities: {},
      clientInfo: { name: "workbuddy-verify", version: "1.0.0" },
    });
    out.server = init.result?.serverInfo ?? null;
    out.protocol = init.result?.protocolVersion ?? null;
    send({ jsonrpc: "2.0", method: "notifications/initialized", params: {} });

    const list = await request(2, "tools/list", {});
    out.tools = (list.result?.tools ?? []).map((t) => t.name);

    let id = 3;
    for (const call of cfg.calls ?? []) {
      const rec = { tool: call.name, ok: false };
      if (call.delayMs) await new Promise((r) => setTimeout(r, call.delayMs));
      try {
        const r = await request(id++, "tools/call", {
          name: call.name,
          arguments: call.arguments ?? {},
        });
        rec.ok = !r.result?.isError;
        rec.text = (r.result?.content ?? [])
          .filter((c) => c.type === "text")
          .map((c) => c.text)
          .join("\n")
          .slice(0, 4000);
        if (r.error) rec.rpcError = r.error;
      } catch (e) {
        rec.error = e.message;
      }
      out.results.push(rec);
    }
    out.ok = out.results.every((r) => r.ok);
  } catch (e) {
    out.ok = false;
    out.error = e.message;
  } finally {
    try {
      child.kill();
    } catch {}
    out.stderrTail = stderrText.slice(-1200);
    console.log(JSON.stringify(out, null, 2));
    setTimeout(() => process.exit(out.ok ? 0 : 1), 300);
  }
})();
