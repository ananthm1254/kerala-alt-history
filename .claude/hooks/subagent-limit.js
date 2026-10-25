#!/usr/bin/env node
// Caps subagent spawns to protect session usage limits.
//   PreToolUse (Agent|Task): blocks a spawn when the session has hit its total cap, or when too many
//                            subagents are already running.
//   SubagentStop:            marks one running subagent as finished.
// Limits come from env (set in .claude/settings.json):
//   KERALA_MAX_SUBAGENTS             total non-Haiku spawns per session (default 6)
//   KERALA_MAX_HAIKU_SUBAGENTS       total Haiku spawns per session, counted apart (default 20; user, 2026-10-25)
//   KERALA_HAIKU_AGENTS              comma list of agent types that run on Haiku (default "scout"); a spawn with
//                                    model "haiku" also counts as Haiku
//   KERALA_MAX_CONCURRENT_SUBAGENTS  running at once, all models together (default 2)
// Reset a session's counter by deleting its file in <tmp>/claude-subagent-limit/.
const fs = require("fs");
const os = require("os");
const path = require("path");

const MAX_TOTAL = parseInt(process.env.KERALA_MAX_SUBAGENTS || "6", 10);
const MAX_HAIKU = parseInt(process.env.KERALA_MAX_HAIKU_SUBAGENTS || "20", 10);
const HAIKU_AGENTS = (process.env.KERALA_HAIKU_AGENTS || "scout").split(",").map((s) => s.trim());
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
  const haiku = ti.model === "haiku" || (!ti.model && HAIKU_AGENTS.includes(ti.subagent_type));
  state.haiku = state.haiku || 0;
  if (haiku && state.haiku >= MAX_HAIKU) {
    process.stderr.write(
      `Haiku subagent limit reached: ${state.haiku}/${MAX_HAIKU} Haiku spawns this session ` +
      `(KERALA_MAX_HAIKU_SUBAGENTS). Do the work inline, or ask the user to raise the limit. Blocked: ${who}.`
    );
    process.exit(2);
  }
  if (!haiku && state.total >= MAX_TOTAL) {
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
  if (haiku) state.haiku += 1;
  else state.total += 1;
  state.running.push(now);
  save();
  process.exit(0);
});
