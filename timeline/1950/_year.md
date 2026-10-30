---
period: 1950
status: approved (parts 1 and 2)  # user, 2026-10-22: part 1 with M1 option (b); part 2 as recommended. 1950 months not yet simulated
summary: "Year proposal for 1950, part 1: the year's negotiations (K7 menus), the 1951 general election (timing and system), and how strongly news moves opinion."
sim_runs: []              # evidence runs were made in memory (not saved); see "How the evidence was made"
---

# 1950

## Year proposal 1950, part 1 (for the user)
> **Approved 2026-10-22.** M1: option (b), the user's own choice (a dollar par with the published basket rule). Everything else as recommended: P1–P5 (a, a, b, a, a), the A2 menus as listed (with the revised N2), E1 (a) February 1951, E2 (c) the system the Constituent Assembly adopts in 1950, E3 (a), news strength (c) capped at 0.20. Written into `sim/params/negotiations/1950.yaml` and `sim/params/politics_news.yaml`.
*Written 2026-10-22 by Claude. Nothing here is canon until approved. Each item has a recommendation, and "approve as
recommended" takes all of them. This part covers what the World needs before 1950 can be run month by month: the
year's negotiations, the 1951 election settings, and the strength of news in politics. Part 2 (the ME 1126 budget, the
Korean boom's export duties, malaria and demography, sport) comes with the kickoff run once part 1 is settled.*

**Real-world facts.** Every real fact here is from reviewed project research, marked ✓: `research/real/1949.md`,
`research/real-1949-1955-korea-boom.md`, and `research/real/1950.md` (Antigravity T-0017, 79 pages fetched, reviewed by
Claude 2026-10-22). Claude drafted from memory first, and the check changed several items:
- France kept postponing the French-India referendums through 1950.
- India stayed out of the 27 June Security Council vote and accepted the resolution two days later.
- Britain's recognition of China got only chargé-level relations.
- The US pressed India on monazite in late 1950, linking it to food aid.

The weights below use these facts.

---

### A. Negotiations in 1950 (the K7 menus)
In 1950 the World draws each menu once, at the start of the year, with the same kit that reproduces the 1947–49 draws
exactly (T-0014). The approved outcomes become canon, and **every draw in a year not yet approved comes back to you as
a proposal**, never as an event. Some menus need a policy decision from you first; those are in A1.

#### A1. Policy decisions the menus depend on
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| P1 | **Pakistan's request for full legations** (its 1949 reply) | (a) upgrade both missions to legations after the Liaquat–Nehru Pact; (b) keep trade commissions; (c) upgrade now | Approved F1 (1949) said to upgrade "when India–Pakistan relations ease (the Liaquat–Nehru pact of April 1950 is the first check)". The pact was signed in New Delhi on 8 April 1950 ✓. In 1949 K7 v0 put India's formal objection to a legation at about 0.33 | **(a)**: a legation in Karachi from mid-1950, with the Colombo envoy's accreditation to Karachi ended. India is told in advance (menu N3 draws its reaction) |
| P2 | **The Kerala–Pakistan trade arrangement** (deferred in November 1949 after Indian objections) | (a) reopen talks after the pact, for Kerala's own goods with certificates of origin only; (b) wait for India's own settlement with Pakistan; (c) drop it | India–Pakistan trade stalled from September 1949 to the trade agreement of 25 February 1951 ✓, with only a short-term barter deal (jute for coal and cloth) on 21 April 1950 ✓. Kerala's coconut oil, copra and coir became cheaper in Pakistan after the devaluation | **(a)**: reopen after the pact, with India consulted first. Menu N4 draws the outcome |
| P3 | **Korea** (from 25 June 1950 ✓) | (a) support the June resolutions and send a military field ambulance, as India did (the 60th Parachute Field Ambulance, landed at Pusan on 20 November 1950 ✓); (b) support them and send a civilian medical team; (c) stay silent and offer good offices | India voted for Resolution 82 (25 June), stayed out of the vote on 83 (27 June) and accepted it on 29 June without combat troops, abstained on 84 (7 July), and abstained on General Assembly 376 (7 October), which opened the way north of the 38th parallel ✓. Kerala is not on the Security Council, so it can only declare a position and vote in the Assembly. Its directions are armed neutrality and staying out of other people's quarrels (directions 1–2). The war makes Kerala's rubber, pepper and coir boom ✓ (T-0010 prices: rubber from 50 to 196 Straits cents a lb, January to November 1950) | **(b)**: declare support for Resolutions 82 and 83 as India did, and send a civilian medical team through the Red Cross, not a military unit. Abstain on General Assembly 376 in October, with India |
| P4 | **China's UN seat** | (a) vote to seat the People's Republic; (b) abstain; (c) vote against | Kerala recognised the People's Republic in January 1950 (approved F6). India's own resolution to seat it was lost on 19 September 1950: 16 for (among them India, Pakistan, Britain, Burma and the USSR), 33 against, 10 abstaining ✓ | **(a)**, consistent with recognition. This also makes N8's best outcome more likely |
| P5 | **The Colombo Plan** (Commonwealth member since October 1949) | (a) join from the start; (b) observer | The Colombo conference of Commonwealth foreign ministers met from 9 to 14 January 1950 (some sources say the 15th), with seven members ✓. The Consultative Committee met in Sydney (15–19 May) and in London (September–October), and the Plan began on 1 July 1951 ✓. It funds technical aid with no military clause | **(a)**: join, and ask for aid for fisheries, ports and technical training. Menu N10 draws whether Kerala is in the room in January |

#### A2. The menus (`sim/params/negotiations/1950.yaml`, written after approval)
Weights are Claude's (weak, A-NG3), set from the 1949 draws and from what comparable states got. "Month" is when the
outcome is known.

| Key | Question | Options and weights | Month | Why these weights |
|---|---|---|---|---|
| N1 india_republic | India's step on the 1947 Treaty of Friendship after it becomes a republic (26 January 1950 ✓) | confirmed by an exchange of letters 0.70 · India asks to reopen the tariff and re-export clauses 0.25 · India asks for a new treaty 0.05 | Feb or Mar (0.5 each) | The treaty works, and the 1949 visa letters showed India dealing by exchange of letters; the re-export clause is India's live worry (F4) |
| N2 rupee_changeover | India's answer on the end of the Indian rupee's legal-tender status in Kerala (August 1950, canon) | agreed, with a swap line between the Reserve Banks 0.60 · India asks for a one-year extension (agreed) 0.30 · India objects; the date holds 0.10 | Jun | The change is Kerala's sovereign right; India's interest is an orderly border trade |
| N3 pakistan_legation_india | (needs P1 = a) India's reaction to a Kerala legation in Karachi | no objection after the pact 0.65 · a formal note of concern 0.30 · India asks Kerala to wait 0.05 | Jun | 1949 K7 v0 gave 0.33 for an objection before the pact; the pact lowers it |
| N4 pak_trade | (needs P2 = a) The trade arrangement | signed for Kerala goods under certificates of origin 0.35 · waits for India's own settlement (February 1951 ✓) 0.50 · dropped 0.15 | Sep | India objected in 1949, and its own trade war lasts to February 1951 |
| N5 mahe_referendum | Mahé: the referendum France promised for 1950 (1949 draw) | held on the date 0.40 · postponed by France 0.50 · cancelled; France offers talks on a transfer instead 0.10 | Jun | Chandernagore voted on 19 June 1949 and passed to India de facto on 2 May 1950 ✓. But the referendums planned for Pondicherry, Karaikal, Mahé and Yanam were postponed again and again through 1950, over the electoral rolls and intimidation ✓. Kerala's 1948 border closure and France's 1949 promise make Mahé an easier case, so "held" stays close |
| N6 mahe_vote | Mahé: the result, if held | merger wins by over 80% 0.75 · merger wins narrowly 0.20 · stays French 0.05 | with N5 | Chandernagore voted about 98.5% for India on 19 June 1949 ✓; Mahé's merger movement rose in October 1948 (canon) |
| N7 point_four | The Point Four agreement (agreed in principle in 1949) | signed for public health and fisheries 0.60 · health only 0.25 · the US asks for a wider clause; no agreement 0.15 | Jul, Sep or Dec (equal) | The Act for International Development became law on 5 June 1950, and India signed its general agreement on 28 December 1950 ✓. Kerala asked for health and fisheries only (F13) |
| N8 china_relations | Beijing's answer to Kerala's recognition | relations with ambassadors, as with India 0.25 · chargé level only, as with Britain 0.40 · no relations this year 0.35 (P4 = a: the first option ×1.3) | May | India recognised on 30 December 1949 and established relations on 1 April 1950. Pakistan (recognised 4 January 1950) waited to 21 May 1951, and Ceylon (6 January) to 1957. Britain recognised on 6 January, but Beijing held it at chargé level over its UN abstentions and its consulate on Taiwan ✓ |
| N9 monazite_us | The United States' answer to Kerala's civil-use-only thorium offer (1949) | a civil-use purchase contract 0.30 · declines and looks elsewhere 0.35 · presses, linking aid 0.35 | Nov | India kept a statutory embargo on monazite exports (Atomic Energy Act 1948). When it asked for food-grain aid in late 1950, US Congressional leaders tried to make monazite and beryl part of the price ✓. Kerala sells monazite products only under civil-use terms (canon) |
| N10 colombo | (needs P5 = a) The Colombo conference, January 1950 | full participant 0.60 · observer 0.30 · not invited 0.10 | Jan | Kerala joined the Commonwealth in October 1949 (canon); the real conference had seven members (Ceylon, Britain, Australia, Canada, India, New Zealand, Pakistan) ✓, so Kerala would be the eighth and the newest |
| N11 ceylon | Talks on Malayalis in Ceylon (stalled in 1949) | an exchange of letters: Kerala takes back registrants 0.35 · stall again 0.50 · Ceylon grants citizenship to a quota of long residents 0.15 | Aug | Nehru's talks with Senanayake in January 1950 deadlocked on the proofs of residence ✓. Ceylon amended its Act in 1950, and the Ceylon Indian Congress ended its boycott of registration ✓. The Acts were aimed at Indian Tamils, not Malayalis ✓ |
| N12 burma_rice | Burma's rice deliveries in 1950 (the Karen war goes on as a guerrilla war ✓) | most of the contract, late 0.55 · about half 0.35 · deliveries stop for months 0.10 | Jun | Better than 1949's weights: the siege of Insein ended in May 1949 ✓, and Burma's exports recovered to about 1.1–1.2 Mt in 1950, still far below the prewar 3 Mt ✓ |
| N13 siam_rice | The Siamese contract for 1950 | renewed for about 60,000 t 0.60 · about 30,000 t 0.25 · spot purchases only 0.15 | Apr | The 1949 contract was for about 60,000 t (canon). Siam exported 1.2–1.5 Mt in 1950 under government-to-government contracts, India's among them ✓ |
| N14 gatt | GATT accession at Torquay (28 September 1950 – 21 April 1951 ✓) | admitted 0.45 · not admitted 0.55 | 1951-04 | 0.36 at Annecy in 1949 (not admitted). Only six states negotiated accession at Torquay ✓, but Commonwealth membership and a second application help |

---

### A3. Money: the Kerala rupee's peg (added at the user's request, 2026-10-22)
> **Decided by the user 2026-10-22: option (b)**, a dollar par at today's rate with the published basket rule and placeholder weights until trade shares are measured. Menu N2 uses the revised options below.
At independence the user decided on a Kerala rupee pegged 1:1 to the Indian rupee, "float possible later" (state/world-
state.md). The Indian rupee stops being legal tender in Kerala in August 1950 (canon), so the changeover is the natural
moment to choose the regime. The user's proposal is to let the 1:1 peg lapse for a balance between the Indian rupee and
a dollar and sterling basket.

**The key fact.** Under Bretton Woods in 1950 the three anchors are fixed to one another: the Indian rupee is pegged to
sterling at 1s 6d (Rs 13.33 to the pound) and to the dollar at Rs 4.7619 ✓ (`research/real/1950.md`), and sterling is at
$2.80. **A basket of the rupee, sterling and the dollar therefore gives exactly the same rate as the 1:1 peg, and nothing
changes until one of them changes its parity.** The real choice is whose future devaluations Kerala follows. Known later
parity changes: India 1966, sterling 1967, the dollar 1971 (prior knowledge; dates to be checked when they come). The
Korean boom also matters now: export prices more than triple (rubber, pepper ✓), and a fixed rate imports the boom as
money growth and inflation.

| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| M1 | **The exchange-rate regime from August 1950** | (a) keep the 1:1 Indian-rupee peg; (b) **the user's basket**: a par value in dollars at today's rate (21 US cents, still Rs 1 = Re 1 in practice), with a published rule that when India, Britain or the US changes parity, the Reserve Bank of Kerala resets the par to hold a trade-weighted basket of the three steady; (c) an independent par in dollars or gold, changed only by the Assembly case by case (no rule); (d) a managed float; (e) (b) plus a small revaluation (5–10%) during the boom to curb imported inflation | (a) is simplest for trade with India, but imports every Indian devaluation. (b) changes nothing in 1950 (same rate), gives Kerala its own monetary anchor from the changeover, and makes future adjustments rule-based rather than political. Basket pegs as such appear only in the 1970s; under the IMF's rules in 1950 a member declares a par in gold or dollars, so (b) is a dollar par with an announced adjustment rule. Kerala joined the IMF in September 1949 (canon), and parity changes beyond a small margin need the Fund's agreement (prior knowledge, unverified). (d): Canada floated its dollar in 1950 against Korean-boom inflows (prior knowledge, unverified), but the Fund frowned on it, and Kerala's reserves are small (Rs 24.5 crore at the RBK in 1949). (e) fights boom inflation but makes exports dearer just as duties depend on them. **Basket weights** need trade shares that the engines do not have yet (no trade engine, W1). Real Travancore-Cochin exports in 1950–51 were tea ~32%, pepper ~28%, coir ~20%, cashew ~11% ✓, but not by destination | **(b)**, from the August 1950 changeover: the par is declared at 21 US cents (no change in any rate this year), with the rule written into the Reserve Bank of Kerala Act. **Weights:** placeholder Indian rupee 0.5, sterling 0.3, dollar 0.2 (Claude's, weak, A-MO5), replaced by measured trade shares when research or the trade engine provides them, and in any case before the first parity change. India's reaction is a draw (menu N2 gains an option). The money engine needs no change in 1950; a parity-change block is a build item before 1966 |

Menu N2 becomes, if M1 is (b), (c) or (e): **India's answer to the changeover and the new par**: accepted, with a swap
line between the Reserve Banks 0.55 · accepted with a request for consultation before any par change 0.35 · India asks
for a one-year delay (agreed) 0.10 (Jun).

### B. The 1951 general election
The House elected in 1946 (Congress 140 of 160 on 37% of the vote) is also the Constituent Assembly. Its term ends in
**February 1951** (1949 kickoff). The engine's median date for adopting the Constitution is mid-1951, with the electoral
chapter last (approved C2 and C3). So the election falls before the Constitution is likely to be finished. The World
now **stops at January 1951** until you set the month and system (T-0016).

#### What the engines say (5 seeds, a February 1951 election, not canon)
| Seed | Vote: KSC / CPK / community lists / Loyalists / League | FPTP seats (160): KSC / CPK / lists / League | FPTP government | MMP seats (320, 5% threshold, engine's rule): KSC / CPK / lists / Loyalists / League | MMP government |
|---|---|---|---|---|---|
| 1951 | 39.9 / 20.4 / 21.1 / 6.6 / 7.2 | 129 / 21 / 6 / 4 | KSC majority | 133 / 69 / 69 / 25 / 24 | KSC + lists (hung) |
| 1952 | 29.6 / 18.1 / 29.0 / 8.5 / 6.5 | 70 / 23 / 61 / 6 | hung: KSC + lists | 102 / 64 / 99 / 32 / 23 | KSC + lists (hung) |
| 1953 | 37.3 / 19.4 / 17.1 / 12.0 / 7.4 | 132 / 22 / 1 / 5 | KSC majority | 127 / 68 / 57 / 43 / 25 | KSC + lists (hung) |
| 1954 | 38.0 / 21.0 / 21.6 / 8.7 / 6.2 | 118 / 33 / 5 / 4 | KSC majority | 126 / 71 / 71 / 31 / 21 | KSC + lists (hung) |
| 1955 | 32.7 / 23.7 / 23.8 / 6.6 / 7.7 | 90 / 48 / 17 / 5 | KSC majority | 109 / 80 / 79 / 26 / 26 | KSC + lists (hung) |

- Under FPTP the Congress keeps a majority in 4 seeds of 5, but with 70 to 132 seats: the plurality bonus is large
  and unstable. Under MMP no party has a majority in any seed, and the Congress governs with the community lists every
  time; the CPK triples its seats.
- Turnout is about 76%. Approval in January 1951 is about 36% in every seed.
- The engine's MMP rule is a 50/50 split with a 5% threshold (its "germany_2023" rule scaled to 320 seats). The only
  real MMP in 1950 is West Germany's 1949 law ✓ (`research/real-electoral-systems-mmp.md`: 400 seats, 60% single-member
  seats and 40% lists; one vote). The design (house size, split, threshold) is yours if MMP is chosen.

| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| E1 | **When** | (a) **February 1951**, at the end of the term; (b) extend the House's term by statute until the Constitution is adopted (about mid-1951, up to a year); (c) an early election in November–December 1950, after the monsoon and inside the Korean boom | (a) keeps the regularity of the 1946 mandate. (b) has a 140-seat majority extending its own term while writing the Constitution, so it carries a legitimacy cost (the engine has no lever for it yet; it would be a logged approval shock). (c) catches the boom but cuts the Constituent Assembly short. Real India held its first general election from 25 October 1951 to 21 February 1952, and Travancore-Cochin voted from 10 December 1951 to 27 March 1952 ✓ | **(a) February 1951** |
| E2 | **Under which system** | (a) FPTP under the existing law; (b) MMP brought forward by an interim electoral act, taken out of the Constitution's order; (c) **the system the Constituent Assembly adopts in 1950**: MMP if the electoral chapter passes by December 1950, otherwise FPTP | Approved C2 left the electoral chapter to the Assembly, with the engine re-running the question on the year's polls. (b) overrides that. (c) keeps C2, and the 1950 month runs decide it. The design comes back to you if MMP passes (C2) | **(c)**. The settings are written at the end of the 1950 batch: `world_adapters.yaml` politics.elections 1951 = {month: "1951-02", system: the Assembly's choice} |
| E3 | **The campaign** | (a) the engine's default; (b) set a campaign month | The engine has no campaign phase yet. Hazards and news run as usual through 1950 and January 1951 | **(a)** now; a campaign kit is a later build item |

---

### C. How strongly news moves opinion (A-PO-N2)
Since T-0015, every strike, riot, epidemic or flood drawn in a native month is passed to the politics engine for a few
months as grievance and approval effects. The sizes were set against the canon's own news events (partition 0.15–0.20
on religion; Hyderabad 0.20; Ayodhya 0.08; the Pope's decree 0.04; the Chinese revolution 0.03; the devaluation −0.005
on approval). In use the effect is small: a smallpox outbreak with 770 deaths moves approval by about 0.1 points. The
politics engine moves approval only about 2.4% of the way to its target each month (A-PO-S1, calibrated in the canon
years), and news shifts the target only while it is active.

**What the engines say** (approval in December 1950, same 5 seeds, everything else equal):

| Setting | Seed 1951 (epidemic) | 1952 (epidemic, strike) | 1953 (epidemic, firing, clash) | 1954 (clash, strike, epidemic) | 1955 (land clash) | Spread |
|---|---|---|---|---|---|---|
| (a) as now | 36.4 | 36.4 | 36.2 | 36.4 | 36.5 | 0.3 pt |
| (b) sizes ×3 | 36.3 | 36.2 | 35.5 | 36.2 | 36.5 | 1.0 pt |
| (c) sizes ×3, durations ×2 | 36.0 | 35.9 | 34.8 | 36.1 | 36.5 | 1.7 pt |
| (d) sizes ×6, durations ×2 | 35.4 | 35.3 | 33.2 | 35.6 | 36.5 | 3.3 pt |

| # | Question | Options | Recommended |
|---|---|---|---|
| N | **News strength** | (a) as now; (b) ×3; (c) ×3 and durations ×2; (d) ×6 and ×2 | **(c), capped** so that no single hazard's grievance exceeds 0.20 (the canon's largest news event, Hyderabad). A police firing with deaths then costs about 0.5 points of approval at the low point; a bad year (seed 1953) costs about 1.5. The approval rate itself (A-PO-S1) stays as calibrated |

---

### Scheduled 1950 events that need no decision (from `research/real/1950.md` ✓ and canon)
- January: Kerala recognises the People's Republic of China (approved F6), after Pakistan (4 January) and with Ceylon
  (6 January).
- 26 January: India becomes a republic. Kerala's head of state sends greetings (protocol only).
- June: the FIFA congress in Rio de Janeiro (22–23 June) admits Kerala's FA (the 1949 draw). Kerala does not enter the
  1950 World Cup, since entries had closed.
- August: the Indian rupee stops being legal tender in Kerala (canon; menu N2 draws India's answer).
- 17 September: Kerala recognises Israel with India (approved F7), with no mission.

### How the evidence was made
- Elections: the World run from August 1947 (canon imported) to February 1951 (native from 1950), all engines, seeds
  1951–1955, with temporary copies of `world_adapters.yaml` setting the 1951 election to February under each system and
  `autonomous: true`. The engine's `run_election` was used (Monte Carlo spread, one seeded result per seed). Run in
  memory by Claude on 2026-10-22; nothing was saved to `sim/runs`. Script: Claude's scratchpad (`p1950/evidence.py`);
  it can be re-run on request into a run folder.
- News: the same World to December 1950, with temporary copies of `politics_news.yaml` scaled as in the table.
- No 1950 menu file exists yet, so these runs had no 1950 negotiations.

### After approval
1. Claude writes `sim/params/negotiations/1950.yaml` (A2 as approved) and the news setting (C), and registers A-NG3.
2. The kickoff run (part 2 of this proposal): the ME 1126 budget with the ledger, the Korean-boom export duties, health
   and demography, sport.
3. The month runs of 1950 come back for batch approval as in 1949. The World stops at January 1951 for E1 and E2.

---

## Year proposal 1950, part 2 (for the user)
> **Approved 2026-10-22** as recommended: B1 (a) a cautious ME 1126 budget with the devaluation carry-over and four small
> heads; B2 (b) a sliding-scale windfall duty into a Commodity Stabilisation Fund from 1 August 1950; B3 (a) the bank rate
> held at 3%; B4 rationing kept; H1 (a) malaria control continues; H2 (b) the smallpox and cholera drive; H3 (i) the 1951
> census enumerates the reserved-seat castes only; S1 (a) football and athletics at the Asian Games. Written into
> `sim/params/policy_ledger.yaml` (PL-1950-01..05, PL-1952-01..02) and `sim/params/hazards.yaml` (h2_drive). ME 1126 with
> them: revenue 2,669, spending 2,548, a revenue surplus of 122 (preview, not the final month-run budget).
> *Note (Claude, after T-0025 merged): with the real monthly Colombo tea prices for 1950 (tea dipped in mid-1950), the
> preview is revenue 2,657, spending 2,538, surplus 119. No decision changes.*
*Written 2026-10-22 by Claude. Nothing here is canon until approved. Evidence: the kickoff run
`kickoff-1950-preview-s1950` (`sim/periods/y1950.py --preview --mc 30`), which uses:
- **the World**, with every engine it has, run over 30 seeds from the approved canon to February 1951 with the part 1
  settings;
- **the legacy demography and society engines** for 1950;
- **the economy engine (E1) with the policy ledger** for the ME 1126 budget.

Batch 6 is being built now: the World's own demography and society engines, football, real people and people flows, and
E1 reading real world prices. **The kickoff will be re-run when batch 6 is merged, before the month run.** The
decisions below do not depend on it, but some numbers will move, the boom's budget effect most.*

### What the engines say (30 seeds, not canon)
| Measure | Median | 10th–90th percentile |
|---|---|---|
| Government approval, December 1950 | 35.8% | 35.3–36.3% (it falls steadily all year) |
| Consumer price inflation, December 1950 (a year on) | 4.5% | 4.4–4.5% |
| Rice imports, 1950 | 0.53 Mt | 0.52–0.54 Mt |
| Lowest rice stock in the year | 1.13 months of need | 1.04–1.25 |
| Hazard events in the year | 3 | 1–5 (a strike in 47% of seeds, a Hindu–Muslim clash 43%, an epidemic 37%, a land clash 27%, a Tamil-taluk agitation 20%) |
| Proposals the year would bring you | by-elections in 8 seeds of 30; a government-fall draw in 2; a party split in 1; the sovereign's illness (crown hazard) in 2 | |
| The Constituent Assembly's electoral chapter decided by December 1950 | **0 seeds of 30** | so the February 1951 election is FPTP in every seed (approved E2 c) |
| February 1951 election (FPTP, 160 seats) | Congress 104, CPK 38, community lists 10 | Congress 89–125; CPK 23–48. A Congress majority in 29 seeds; a hung House in 1 |
| Population, 1 January 1951 | 17.56 M (from 17.12 M; +2.55%) | birth rate 43.4, death rate 17.9 per 1,000 (18.7 without malaria control) |
| Adult literacy, 1950 | 61.9% (61.3% in 1949) | |

### D. Money, the budget and the boom
**The boom.** In the World's real price series, rubber in Singapore rises from 50 Straits cents a pound in January 1950 to
82 in June, before the war. It then jumps to 196 in November and peaks at 225 in February 1951. India's wholesale index
peaks in April 1951 (458), and the boom is over by mid-1952 ✓ (`research/real-prices-1948-1960.md`). ME 1126 (August 1950
to July 1951) is almost exactly the boom year.

**The ME 1126 budget preview (Rs lakh).** E1 plus the policy ledger (the approved 1949 decisions carried forward):
*Updated after T-0023 merged. E1 now reads the real 1948–60 world prices from 1950 (A-DR4), so the boom is inside
the engine rather than added by hand.*
- revenue **2,541**: land 127, customs, excise and stamps 2,079, income and sales taxes 269, state enterprises 65.
  Customs is **138 higher** than with prices held at 1960 levels (1,941). That is the boom as E1 sees it, through
  rubber, tea, coffee and coconut oil.
- spending **2,532**: administration and police 1,392, schools and the university 475, the Defence Force 309, the food
  department 149, health institutions 101, foreign service (8 missions) 35, public works 26, malaria control 16, tenancy
  tribunals and the labour office 8, the Constituent Assembly 6, interest 14. The heads grow with the larger economy.
- **a revenue surplus of 10**; capital 202 (the third railway instalment 50, public outlay 152); overall −192.

E1 still lacks one effect, which the proposal adds as a logged adjustment:
- **The 1949 devaluation's duty gain continues.** The revised 1949 estimates added Rs 109 lakh for 10.5 months, from your
  approved draw. A full year in 1950 is about **Rs 128 lakh** (A-M50c), because E1 has no exchange rate.

The boom is probably still understated:
- E1's 1950 is a calendar year, but ME 1126 (August 1950 to July 1951) is the peak.
- Pepper, coir and cashew have no world-price link yet.
- Real Travancore-Cochin exports rose from about Rs 34 crore (1948–49) to Rs 61 crore (1950–51) [W].

The earlier hand estimate (Rs 54–91 lakh) is kept in the run file as a check only, so it is not counted twice. T-0025
(monthly prices, and the real split of customs) and the commodities engine (T-0024) refine this before the month run.

| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| B1 | **The ME 1126 budget (July 1950)** | (a) budget cautiously: E1 plus the ledger plus the devaluation carry-over, leaving the boom to the revised estimates; (b) budget the boom in advance; (c) as (a) without the carry-over | With the carry-over the revenue account is in surplus by about Rs 138 lakh (10 plus 128), with E1's part of the boom already in. The boom is real but its size is uncertain. (b) would commit spending to a windfall that ends by 1952 | **(a)**, with four small new heads (Claude's costs, weak, A-M50e): the 1951 census Rs 8 lakh; the Asian Games team Rs 2 lakh; the Korea medical team Rs 2 lakh; the smallpox drive (H2) Rs 4 lakh. The carry-over goes into the ledger as a revenue entry (PL-1950-01) |
| B2 | **The boom windfall** | (a) leave the export duties as they are (ad valorem yields rise by themselves); (b) a **sliding-scale windfall duty** on rubber, pepper, coir and tea: half the price above the 1949 average, paid into a Commodity Stabilisation Fund at the Reserve Bank of Kerala and released only when prices fall below that average; (c) cut duties to help growers | Ceylon and Malaya are believed to have raised boom-time export duties on rubber in 1950–51 (prior knowledge; T-0025 is checking the dates and rates). A fund saves part of a windfall that will end and steadies growers' incomes later. Kerala's rubber estates are still small (exports under 1%), so pepper, tea and coir carry most of it | **(b)**, from 1 August 1950 with ME 1126. The commodities engine (batch 6, B6-4) runs it from approval: monthly prices, duty and fund flows. Release rule: below the 1949 average for three months running |
| B3 | **The bank rate** | (a) hold at 3%, as India does; (b) raise to 3.5% to lean against boom inflation | India's rate was 3% from November 1935 to 15 November 1951 ✓ (`india_macro_1948_1960.csv`). Kerala's par is in dollars from August (M1), but the cross rate with India is still 1:1. The money engine has no bank-rate channel yet (A-MO3), so (b) would do nothing in the simulation until one is built | **(a)**, reviewed at the first parity question. Claude adds the bank-rate channel (a small build item) |
| B4 | **Rationing and procurement** | keep; relax | The lowest stock in 1950 is about 1.1 months of need in most seeds, and Burma's deliveries are a draw (N12) | **Keep** through 1950; review in January 1951 |

### E. Health and population
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| H1 | **Malaria control, the second year** | (a) continue as it is (Rs 15 lakh); (b) extend to the coastal and backwater taluks with Point Four help, if Point Four is signed (N7) | Legacy demography: the death rate is 17.9 per 1,000 with the programme, against 18.7 without, about **14,600 lives** in 1950 (A-M50a: half the A-L6 effect in the first full year, the full effect from 1951) | **(a)**; (b) is decided when Point Four lands, as a proposal |
| H2 | **Smallpox and cholera** | (a) as now; (b) a vaccination and water drive, Rs 4 lakh a year from ME 1126 | An epidemic fires in 37% of the seeds (over 100 deaths each). The drive is assumed to cut the epidemic hazard by 20% from 1951 (A-M50f, weak; a health engine is P3) | **(b)** |
| H3 | **The first census of sovereign Kerala, March 1951** | on community: (i) enumerate religion, mother tongue, and only the castes that have reserved seats (the former slave castes); (ii) full caste enumeration; (iii) neither caste nor community | Reserved seats for the former slave castes are in the Constitution's preview (C3), so they must be counted. India's 1951 census dropped general caste enumeration (prior knowledge; T-0025 is checking). The census date follows India's for comparability | **(i)**, on India's reference date. The census engine (P3) is built before March 1951 |

### F. Sport
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| S1 | **The first Asian Games** (New Delhi, postponed from 1950 to March 1951 ✓) | (a) football and athletics; (b) every sport on the programme; (c) football only | Kerala's FA joins FIFA at the Rio congress in June 1950 (the 1949 draw). The league and the inter-division championship give a selection pool. The sport engines (P3) are due before the Games | **(a)**: trials in December 1950, Rs 2 lakh (B1). Other sports when T-0025 confirms the programme |

### New assumptions (registered on approval)
- **A-M50a:** malaria control in its first full year has half the A-L6 effect.
- **A-M50b:** export duty is 30–50% of customs, and the export price index is weighted by real 1950–51 exports.
- **A-M50c:** the devaluation's duty gain continues at about Rs 128 lakh a year.
- **A-M50d:** the windfall duty and fund (B2).
- **A-M50e:** the new heads' costs.
- **A-M50f:** the vaccination drive cuts the epidemic hazard by 20%.

All are Claude's, and all are weak.

### After approval of part 2
1. Claude writes the ledger entries (PL-1950-01 carry-over; the four new heads), the H2 hazard multiplier, and the B2
   design into the commodities engine's spec (B6-4).
2. Batch 6 is merged and the kickoff re-run with every engine.
3. The 1950 month run (the World, seed 1950) comes back for batch approval. It stops in February 1951 for the election.

---

## The 1950 batch (draft, for approval)
*Written 2026-10-22 by Claude.* The months are in `timeline/1950/01.md`–`12.md`, written by `sim/periods/y1950_write.py`
from the World run **`world-1947-08_1951-02-month-1950-s1950`** (seed 1950, every engine, the 1947–49 canon imported
unchanged). The all-engine kickoff `kickoff-1950-allengines-s1950` (30 seeds) is the ensemble behind it.

**Outcomes accepted by the user (2026-10-22, "Accept the 1950 outcomes as drawn"):**
- K7: the Colombo conference, full participant; the Treaty of Friendship confirmed by letters; Siam's rice renewed for
  about 60,000 t; Beijing at chargé level; India accepts the rupee changeover with a swap line; no objection to the
  Karachi legation; **Mahé: France cancels the referendum and offers talks on a transfer**; Burma delivers about half;
  Point Four signed for public health and fisheries; the Ceylon talks stall; the Pakistan trade talks are dropped; the
  United States signs a civil-use thorium purchase contract.
- The Constituent Assembly: a constitutional monarchy with written reserve powers; the 1947 language settlement
  entrenched; reserved seats kept for the former slave castes; a right to property with compensation fixed by law and
  land-reform laws protected; a secular state that regulates aided schools and protects minorities; emergencies need the
  Assembly's approval within 30 days; and (January 1951) an elected senate in place of the State Council.
- No hazard fired in 1950 under seed 1950 (the 30-seed median is 3).

**Details Claude chose inside approved events:** the Karachi legation opens in July, after India's June answer; the
Red Cross team sails for Korea in November, when India's field ambulance landed; Kerala's Colombo Plan delegation goes
to Sydney in May.

**Real 1950 events in Kerala that do not happen here:** the Edappally police-station attack (28 February), because
the CPK left the insurrectionary line in April 1949 (canon).

**Open for the user:** the Sabarimala temple fire (real, May 1950, arson) has no engine and no decision; it is left out
of the pages until you decide whether and how it happens. Kerala's answer to France's offer of talks on Mahé belongs to
the 1951 proposal, with the February 1951 election result (`reports/election-1951.md` in the run: KSC 97 of 160).

**Fixes made while writing:** the World legislature now cites the World run instead of the canon run it loaded
(runner fills the id at record time); the sport engine saves a copy of each month's table and its results (the saved
tables had all shown the final values). Neither changes any number: the indicators are identical before and after.

## Amendment (approved by the user 2026-10-30)
The gate B retro-fill bundle adds the **September 1950 floods in South Canara**: 30 dead, about 24,100 affected and about
Rs 49 lakh of damage, from the real rain (A-CA-3; [[September 1950]]). Its other changes to 1949–51 are listed in
[[1951]], in the section "Amendment: the gate B retro-fill bundle".
