// 通用 MCP stdio 探测脚本：验证 MCP Server 能否完成 initialize / tools/list / tools/call 握手。
// 用法：
//   node tools/mcp_probe.mjs --cmd "cmd" --args "/c,uvx,mcp-for-blender" --call "get_scene_info"
//
// 说明：仅使用本地 stdio 传输，不监听任何网络端口，不涉及远程脚本执行。

import { spawn } from "node:child_process";

function parseArgs(argv) {
  const out = { args: [], call: null, timeout: 45000 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--cmd") out.cmd = argv[++i];
    else if (a === "--args") out.args = (argv[++i] || "").split(",").filter(Boolean);
    else if (a === "--call") out.call = argv[++i];
    else if (a === "--timeout") out.timeout = parseInt(argv[++i], 10);
  }
  return out;
}

const opts = parseArgs(process.argv.slice(2));
if (!opts.cmd) {
  console.error("missing --cmd");
  process.exit(2);
}

const child = spawn(opts.cmd, opts.args, {
  stdio: ["pipe", "pipe", "pipe"],
  windowsHide: true,
  env: { ...process.env },
});

let buf = "";
const pending = new Map();
let stderrText = "";
const timeline = [];

child.stderr.on("data", (d) => {
  stderrText += d.toString();
});
child.stdout.on("data", (d) => {
  buf += d.toString();
  let idx;
  while ((idx = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, idx).trim();
    buf = buf.slice(idx + 1);
    if (!line) continue;
    let msg;
    try {
      msg = JSON.parse(line);
    } catch {
      timeline.push({ raw: line.slice(0, 200) });
      continue;
    }
    if (msg.id != null && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    } else {
      timeline.push({ notification: msg.method || msg });
    }
  }
});

function send(obj) {
  child.stdin.write(JSON.stringify(obj) + "\n");
}

function request(id, method, params) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`timeout: ${method}`)), opts.timeout);
    pending.set(id, (msg) => {
      clearTimeout(timer);
      resolve(msg);
    });
    send({ jsonrpc: "2.0", id, method, params: params ?? {} });
  });
}

const result = { steps: [], tools: [], error: null };

(async () => {
  try {
    const init = await request(1, "initialize", {
      protocolVersion: "2025-06-18",
      capabilities: {},
      clientInfo: { name: "workbuddy-probe", version: "1.0.0" },
    });
    result.steps.push("initialize: ok");
    result.serverInfo = init.result?.serverInfo ?? null;
    result.protocolVersion = init.result?.protocolVersion ?? null;

    send({ jsonrpc: "2.0", method: "notifications/initialized", params: {} });

    const list = await request(2, "tools/list", {});
    const tools = list.result?.tools ?? [];
    result.steps.push(`tools/list: ${tools.length} tools`);
    result.tools = tools.map((t) => t.name);

    if (opts.call && tools.some((t) => t.name === opts.call)) {
      try {
        const call = await request(3, "tools/call", { name: opts.call, arguments: {} });
        const content = call.result?.content ?? [];
        const text = content
          .filter((c) => c.type === "text")
          .map((c) => c.text)
          .join("\n");
        result.steps.push(`tools/call ${opts.call}: ${call.result?.isError ? "isError" : "ok"}`);
        result.callResult = text.slice(0, 2000);
      } catch (e) {
        result.steps.push(`tools/call ${opts.call}: ${e.message}`);
      }
    }
    result.ok = true;
  } catch (e) {
    result.error = e.message;
    result.ok = false;
  } finally {
    try {
      child.kill();
    } catch {}
    result.stderrTail = stderrText.slice(-800);
    console.log(JSON.stringify(result, null, 2));
    setTimeout(() => process.exit(result.ok ? 0 : 1), 300);
  }
})();
