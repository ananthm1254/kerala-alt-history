# Neon prompt: industrial clusters that attract related factories (for the 1964 builds, A23)

Status: drafted 2026-12-06, not yet sent. The user asked for it ("clusters should attract some set of these factories to a region which
has more of these we can have gemini design the structure before 1964"). Send in the notebook "Kerala Alt History Simulation Research"
(engine docs loaded); the raw answer goes to `collab/core-v3/gemini/raw/`, and Claude reads it itself (memory: Neon designs are read raw).

---

You are designing one mechanism for a monthly economic simulation of an independent Kerala (1960s onward), written in Rust. Please give a
design that a programmer can build directly: state variables, equations, parameters with sourced or reasoned default values, and tests.

**What the engine has today**
- 104 taluks (`taluks.toml`): division, urban pole, port node, 1961 population share, electrification, road and rail links with travel
  hours (all-pairs shortest paths).
- Production lines ("recipes", about 90: pharmaceutical formulation, latex gloves, precision instruments, consumer electronics, chemicals,
  tyres, transformers, garments, ...). Each recipe's capacity is split over taluks by a location matrix `[recipe][taluk]` (rows sum to 1).
  The default is by population; no recipe has a set location.
- Companies own plants. A new plant from a company's expansion stands "with the recipe's other plant" (the same split), or in a named
  taluk when a company is spawned with a facility there (`SpawnCompany`).
- Labour markets by division, wages by taluk, commuting by travel time, a division price level.
- Consumer services already cluster: their plant moves 2.5% a month toward a target of income^0.70 x population^0.30.
- Firms invest by return against a hurdle; plants take 12-30 months to build; there is learning by doing on export lines.

**What is missing: agglomeration for industry.** The Government is founding clusters in 1964: Mangalore (pharmaceuticals and chemicals),
Thrissur (medical appliances: latex goods, syringes, instruments) and Kalamassery near Kochi (electronics, around a state company,
KELTRON). We want new plants of related lines to be drawn to a taluk that already has more of them, as in real clusters (Penang
electronics, Sialkot surgical instruments, Ludhiana bicycles, Tiruppur knitwear, Korea's Gumi and Changwon estates).

**Design questions**
1. **Where a new plant goes.** Replace "with the recipe's other plant" by a location choice over taluks, for example a logit of a
   site's attraction: related plant already there (by a relatedness matrix between recipes: shared inputs, shared skills, shared buyers),
   suppliers within some travel hours, the skilled workers in the division, wages, power (electrification), port access for export lines,
   land and an industrial-estate flag set by policy. Give the functional form, the weights, and how strongly existing plant attracts
   (avoid every plant collapsing into one taluk: congestion, wage and rent rises).
2. **Relatedness.** How to build the recipe-to-recipe relatedness matrix from the engine's own data (input-output shares, labour mix by
   skill, output goods' buyers), so it does not need hand entry for 90 recipes.
3. **The cluster's productivity.** A localisation effect on productivity or cost (Marshall: shared suppliers, labour pooling, knowledge
   spillover): size, form (log of related plant in the taluk or within an hour), cap, and the time it takes. Evidence for the magnitude
   (e.g. elasticities of productivity to own-industry density of about 0.02-0.08).
4. **Policy levers** a Plan halt can set: industrial estates (a site flag with built sheds, power and water; cost per estate), a cluster
   designation that steers state and development-bank finance, tax holidays by site, a state anchor company, supplier-development
   programmes. How each enters the location choice and the productivity term.
5. **Starter effect:** an early anchor (e.g. a 1964 radio and components plant) should make the 1970s electronics path (assembly for
   export, later chips) cheaper or faster to start in that taluk. How, and how much.
6. **Era accuracy:** which of these forces were plausible in 1960s Kerala and South India (power, roads, the Cochin and Mangalore
   ports, the skills of the time), and what limits a 1960s cluster's pace.
7. **Tests:** the checks that show the mechanism works (a designated estate draws most new related plant within 5-10 years; no single-taluk
   collapse; productivity gain within the evidence band; with levers off the engine is unchanged).

Please keep every new number as a named parameter with a default and its source or reasoning, and mark guesses as estimates.
