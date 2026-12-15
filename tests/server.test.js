// Starts the real MCP server over stdio and checks the tool list.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawn } from "node:child_process";

const EXPECTED = [
  "alert_momentum", "batch_momentum", "batch_pairs", "compute_momentum",
  "compute_pair", "detect_regime", "get_watchlist", "multi_scan",
  "position_size", "scan_stock", "send_alert",
];

function rpc(proc, msg) {
  proc.stdin.write(JSON.stringify(msg) + "\n");
}

test("server starts and exposes 11 tools; position_size works end to end", async () => {
  const proc = spawn(process.execPath, ["src/index.js"], { stdio: ["pipe", "pipe", "pipe"] });
  const replies = new Map();
  let buf = "";
  proc.stdout.on("data", (d) => {
    buf += d;
    let i;
    while ((i = buf.indexOf("\n")) >= 0) {
      const line = buf.slice(0, i); buf = buf.slice(i + 1);
      if (line.trim()) { const m = JSON.parse(line); if (m.id) replies.set(m.id, m); }
    }
  });
  const wait = (id) => new Promise((res, rej) => {
    const t0 = Date.now();
    const tick = () => replies.has(id) ? res(replies.get(id))
      : Date.now() - t0 > 5000 ? rej(new Error(`no reply ${id}`)) : setTimeout(tick, 20);
    tick();
  });
  try {
    rpc(proc, { jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "test", version: "0" } } });
    await wait(1);
    rpc(proc, { jsonrpc: "2.0", method: "notifications/initialized" });
    rpc(proc, { jsonrpc: "2.0", id: 2, method: "tools/list" });
    const names = (await wait(2)).result.tools.map((t) => t.name).sort();
    assert.deepEqual(names, EXPECTED);

    rpc(proc, { jsonrpc: "2.0", id: 3, method: "tools/call", params: { name: "position_size", arguments: { capital: 200000, price: 1000, ticker: "RELIANCE" } } });
    const out = JSON.parse((await wait(3)).result.content[0].text);
    assert.equal(out.ticker, "RELIANCE");
    assert.equal(out.shares_to_buy, 50);
  } finally {
    proc.kill();
  }
});
