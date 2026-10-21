#!/usr/bin/env node
// Caps subagent spawns to protect session usage limits.
//   PreToolUse (Agent|Task): blocks a spawn when the session has hit its total cap, or when too many
//                            subagents are already running.
//   SubagentStop:            marks one running subagent as finished.
// Limits come from env (set in .claude/settings.json):
//   KERALA_MAX_SUBAGENTS             total spawns per session (default 6)
//   KERALA_MAX_CONCURRENT_SUBAGENTS  running at once (default 2)
// Reset a session's counter by deleting its file in <tmp>/claude-subagent-limit/.
const fs = require("fs");
const os = require("os");
const path = require("path");

const MAX_TOTAL = parseInt(process.env.KERALA_MAX_SUBAGENTS || "6", 10);
const MAX_CONCURRENT = parseInt(process.env.KERALA_MAX_CONCURRENT_SUBAGENTS || "2", 10);
const STALE_MS = 60 * 60 * 1000; // a "running" entry older than this is assumed dead

let raw = "";
process.stdin.on("data", (c) => (raw += c));
process.stdin.on("end", () => {
  let input = {};
  try { input = JSON.parse(raw || "{}"); } catch { process.exit(0); }

  const dir = path.join(os.tmpdir(), "claude-subagent-limit");
  fs.mkdirSync(dir, { recursive: true });
  const sid = String(input.session_id || "unknown").replace(/[^\w-]/g, "_");
  const file = path.join(dir, sid + ".json");

  let state = { total: 0, running: [] };
  try { state = JSON.parse(fs.readFileSync(file, "utf8")); } catch {}
  const now = Date.now();
  state.running = (state.running || []).filter((t) => now - t < STALE_MS);
  const save = () => fs.writeFileSync(file, JSON.stringify(state));

  if (input.hook_event_name === "SubagentStop") {
    state.running.shift();
    save();
    process.exit(0);
  }

  // PreToolUse on the Agent tool
  const ti = input.tool_input || {};
  const who = `${ti.subagent_type || "general-purpose"}${ti.model ? " / " + ti.model : ""}`;
  if (state.total >= MAX_TOTAL) {
    process.stderr.write(
      `Subagent limit reached: ${state.total}/${MAX_TOTAL} spawns this session (KERALA_MAX_SUBAGENTS). ` +
      `Do the work inline, or ask the user to raise the limit. Blocked: ${who}.`
    );
    process.exit(2);
  }
  if (state.running.length >= MAX_CONCURRENT) {
    process.stderr.write(
      `Concurrent subagent limit reached: ${state.running.length}/${MAX_CONCURRENT} running ` +
      `(KERALA_MAX_CONCURRENT_SUBAGENTS). Wait for one to finish before spawning ${who}.`
    );
    process.exit(2);
  }
  state.total += 1;
  state.running.push(now);
  save();
  process.exit(0);
});
