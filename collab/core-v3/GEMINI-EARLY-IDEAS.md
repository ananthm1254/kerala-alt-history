# Gemini's first suggestion, before it saw the engine (2026-11-22, share link wuYYyrMr7dfn)

Gemini proposed a "Victoria 3-style" design before it saw the engine overview. Claude's mapping to what exists:

| Gemini idea | Where the project stands |
|---|---|
| Deterministic engine owns all arithmetic; the LLM only compiles orders to JSON and narrates | Already the design: World engine + steering files + halt cards; Claude never edits outputs (firm rule) |
| 12 monthly sub-ticks inside a yearly turn | Already: monthly phases, yearly halt cycle |
| Schema/constraint gate on every order (no spending FX you lack, bills need a majority) | Mostly there: legislature kernel, budget engine, D28 Acts contract. FX check on spending: partial |
| Three regions (Travancore, Cochin, Malabar) with different starting points | Already: divisions and taluks in the grid |
| India as a separate neighbour that can cut rice supply | Partly: drivers and imports; India's behaviour as a decision-making neighbour is not modelled |
| Gulf diaspora pool, remittances, Dutch disease (1970s on) | Remittances exist (~1% of GDP in long runs); no Dutch disease effect yet (no real-exchange-rate effect on tradables). **Candidate build before the 1970s** |
| Stock-flow-consistent money; formal banks plus an informal chitty pool | SFC ledger exists; chitties appear in finance.py; Core v3 trial is testing one balance sheet |
| Interest groups whose clout follows wealth, headcount and franchise | Politics kernel has communities and classes; clout tied to wealth is a candidate |
| **Blueprint-and-gate for new things**: capex split into local and FX, build time, **skilled labour needed by grade**, completion adds a row to the production table | D28 `build` and `institution` effects exist. **Missing: FX import content of capex and a skilled-labour bottleneck.** Best new idea here; candidate build item |

Use: candidates for `collab/BUILDS-BEFORE-<year>.md` after the trial, for the user to approve. Not canon.
