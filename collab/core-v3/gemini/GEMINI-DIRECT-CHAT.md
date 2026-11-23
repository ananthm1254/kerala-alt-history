# Using Gemini (Neon, Hydrogen) directly from a Claude session

The user asked (2026-11-23) that Claude can send design prompts to Gemini itself, Neon and Hydrogen at medium in chat mode,
through the Claude in Chrome extension where the user is signed in. Process:

1. **Tools.** Needs the `mcp__claude-in-chrome__*` tools (load all in one ToolSearch: tabs_context_mcp, tabs_create_mcp,
   navigate, computer, read_page, javascript_tool, tabs_close_mcp). If ToolSearch finds none (as on 2026-11-23), the extension
   is not connected to this session: tell the user, and fall back to the user sending the prompt. The built-in browser pane is
   not signed in to Google; computer use on Chrome is read-only. Neither works.
2. **Open.** `tabs_context_mcp`, then a new tab at https://gemini.google.com/app.
3. **Pick the Gem / mode.** Neon and Hydrogen are the user's Gems (Gem list in the left panel); choose the model at "medium"
   thinking in the model picker; stay in chat mode (not Deep Research).
4. **Send.** Paste the prompt text from the prompt file (for long prompts use `javascript_tool` to set the input box's text,
   then click send). Wait; check with `read_page` until the reply stops growing.
5. **Extract.** On the live DOM: replace each `.katex` element with its annotation text and each table with a `<pre>` of `|`
   rows, then take `main.innerText` (see memory gemini-share-extraction). With the Chrome extension, `javascript_tool` can
   return the text directly; save it to `gemini/raw/<name>.txt` with Write (no localhost receiver needed).
6. **Condense.** Per the research-intake rule, a Haiku `scout` condenses and spot-checks into `gemini/<NAME>-ROUND<n>.md`;
   Claude works from the condensed file.
7. **Close** the tabs Claude opened.

Prompts waiting: `PROMPT-D-NEW-CORES.md` (round 12), Prompt C in `MALAYSIA-POLICIES.md` (the user is sending it).
