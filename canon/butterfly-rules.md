# Butterfly Rules

How real-world events, people and trends behave in this world. Claude proposes entries; the user
approves. Once approved, every session must follow them.

Status values: `proposed` · `approved` · `rejected` · `deferred`.

## General principles
1. **Distance rule.** The further an event is from Kerala (geographically and causally), the more
   likely it happens unchanged. World wars, global depressions, oil shocks, the internet: unchanged
   in timing, altered in local effect.
2. **India rule.** Events inside India happen unless their cause depended on Kerala being part of
   India. Indian politics after 1947 is mostly as in our history, but with no Kerala state (no 1956
   Kerala state, no Kerala MPs, no Kerala in the 1957 elections).
3. **People rule.** People born before ~1757 are unchanged. People born later in Kerala exist by
   default but their careers are re-simulated (see P-2, which replaced the original "only if the
   user approves" wording on 2026-10-07). People outside Kerala usually exist as in reality.
4. **Global trends rule.** Technology, prices and global markets follow real data, plus a computed
   deviation where Kerala's own share is large enough to move them. Kerala's own responses (policy,
   output) are simulated. (Amended by the user on 2026-11-13, D17 decision U2; the earlier wording ended
   at "follow real data". The deviation is computed by the method of
   `sim/design/D17-world-deviation.md` and is zero until that layer is built and live.)

### Proposed amendments (bootstrap)
- **P-1 Anchors vs guide** — `approved 2026-10-07`. The premise's constitutional path (1764 union, 1792
  Malabar, 1799 Canara, 1805, 1858, 1932, 1946, 15 Aug 1947) is **fixed canon (anchors)**: the
  simulation must reach these outcomes, and if the numbers make one implausible, Claude flags it and
  proposes an explicit shock instead of fudging. Every other ◆ in the baseline draft is a **guide**:
  the simulation may confirm, change or drop it, with user approval at each period.
- **P-2 People rule, practical form** — `approved 2026-10-07`. Real Kerala people born after 1757 **exist by
  default** with their real birth date, family and community, because the divergence changes
  politics, not which families meet. Exceptions: (a) a specific alternate event plausibly prevents
  them (death in an altered war, a family that never moves), which Claude flags; (b) their
  **careers are re-simulated**: offices, elections and deaths by violence are not assumed. The
  Travancore royal line follows real births and adoptions unless the simulation produces a
  succession crisis.
- **P-3 Malabar under Travancore law** — `approved 2026-10-07`. The single biggest butterfly. The British
  treated Malabar's *janmis* as absolute owners (from c. 1800), which created the Mappila tenancy
  crisis behind the 1836–1921 outbreaks. Under Travancore, Malabar gets a **state-centred revenue
  settlement** (more like Travancore's *pattam* system, with Samanthas as vassals). Consequence:
  agrarian grievance in Eranad and Valluvanad is **modelled, not assumed**, by an unrest engine
  driven by rent burden, prices and harvests. Outbreaks happen only when the engine produces them.

## Event decisions

| # | Real event | Proposed treatment | Status |
|---|---|---|---|
| E1 | 1761–62 Travancore expels the Zamorin from Cochin | ◇ Moved to 1757 (premise). Led by Dewan Ayyappan Marthanda Pillai and De Lannoy, since Marthanda Varma is dying and Ramayyan died in 1756 | approved 2026-10-07 |
| E2 | 1757 Hyder enters Malabar at Palakkad's call | R — unchanged (Mysore-side cause) | approved 2026-10-07 |
| E3 | 1766 Hyder conquers Malabar; Zamorin's self-immolation | R in Malabar. ◇ Hyder's later tribute demand on Cochin (real 1766–74) falls on Travancore, which now holds Cochin. Whether Hyder attacks the Thrissur line is **simulated** | approved 2026-10-07 |
| E4 | 1789–90 Tipu's assault on the Travancore Lines → Third Mysore War | R (cause unchanged); the lines now run further north. Outcome of the Dec 1789 assault simulated with the real result as baseline | approved 2026-10-07 |
| E5 | 1792 Treaty of Seringapatam | ◇ Malabar to Travancore (anchor). The Company keeps Dindigul, Salem and Baramahal; Coorg's status as in reality | approved 2026-10-07 |
| E6 | 1793–1805 Pazhassi revolts | ◇ The revenue conflict still exists, but with Travancore instead of the Company. Draft makes him hereditary governor of Wayanad in 1796; **simulate** whether that holds or a revolt follows | approved 2026-10-07 |
| E7 | 1799 Fourth Mysore War | R. ◇ South Canara goes to Kerala (anchor): the whole of the later district, Kasaragod to Kundapura, with Udupi and Karkal; North Canara stays with the Company | approved 2026-10-07; amended by the user 2026-11-13 (before: only up to the Mulki river, Udupi and Kundapura outside) |
| E8 | 1805 subsidiary treaty; 1808–09 Velu Thampi revolt | ◇ Treaty signed, with the Resident reporting to Calcutta (anchor). The revolt has real causes (arrears, a subsidy hike) and is **simulated** at larger scale (Malabar nobles may join); baseline outcome is defeat | approved 2026-10-07 |
| E9 | Laccadives (Arakkal islands) and Amindivi (Tipu's from 1787, Company's from 1799, administered from South Canara) | ◇ All to Kerala: the Arakkal islands through vassalage (1794); Amindivi goes with the Canara cession (1799); Minicoy with Arakkal | approved 2026-10-07 |
| E10 | Mahé (French; British 1779, 1793–1817; returned 1817) | R to 1954: French enclave inside Kerala. Its transfer becomes a Kerala–France storyline after 1947 | approved 2026-10-07 |
| E11 | Fort Cochin, Anjengo, Tangasseri, Tellicherry | ◇ Fort Cochin, Anjengo and Tangasseri stay **British enclaves** to 1947 and pass to Kerala under the Kerala Independence Act. Tellicherry factory ceded to Kerala in 1792 for a pepper contract. Cannanore becomes the subsidiary-force cantonment | approved 2026-10-07 |
| E12 | 1836–1919 Mappila outbreaks | ◇ Governed by P-3 (unrest engine). Not assumed | approved 2026-10-07 |
| E13 | 1921 Malabar Rebellion and Wagon Tragedy | ◇ Khilafat/Non-Cooperation reaches Malabar regardless (India rule). Scale and violence come from the unrest engine plus the Khilafat shock. **No Wagon Tragedy** (a British act); Kerala's own treatment of prisoners is simulated | approved 2026-10-07 |
| E14 | Railways: 1861 Tirur–Beypore; 1862 Palakkad Gap; 1902 Shoranur–Cochin; 1904 Quilon–Shencottah; 1907 to Mangalore | ◇ The Madras Railway builds the Gap line and the west-coast terminus under a **concession from Kerala** (Kerala needs the link and Madras needs the coast). Later lines are Kerala-financed, as Cochin really did in 1902. Dates kept unless the fiscal engine cannot pay | approved 2026-10-07 |
| E15 | 1886 Periyar lease | ◇ **99 years** (expires 1985), because Kerala answers to Calcutta and bargains harder than Travancore could | approved 2026-10-07 |
| E16 | Social reform: Channar agitations, 1855 abolition, SNDP 1903, NSS 1914, Ayyankali, Vaikom 1924, Guruvayur 1931, 1936 Temple Entry | R in Travancore and Cochin (internal causes). ◇ Extended to Malabar and Canara by the same rulers. Timing in the north may lag, which is simulated | approved 2026-10-07 |
| E17 | Indian National Congress in Kerala (KPCC 1921) | ◇ No INC provincial unit. Malabar and Travancore nationalists form a **Kerala-wide movement** (Malayali Memorial → Kerala Congress/State Congress) with fraternal ties to the INC. Founding date simulated; draft says 1938 | approved 2026-10-07 |
| E18 | 1930 Payyanur salt satyagraha | ◇ Kerala salt satyagraha against the **Kerala salt monopoly** (1823), in sympathy with Gandhi's march (April 1930) | approved 2026-10-07 |
| E19 | 1934 CSP; 1939 Pinarayi | ◇ The socialist wing forms inside the Kerala Congress (1934). At Pinarayi (Dec 1939) it becomes the **Communist Party of Kerala**, a separate party with ties to the CPI and the Comintern | approved 2026-10-07 |
| E20 | 1946 Punnapra-Vayalar | ◇ Real background stays (coir slump, wartime food scarcity, Alappuzha labour militancy). The political trigger depends on the 1944–46 transition, so **simulate**; no fixed outcome | approved 2026-10-07 |
| E21 | 1924 Great Flood, 1918 influenza, Madras famine 1876–78, plague 1896+ | R as shocks (real rainfall and mortality data); local impact simulated | approved 2026-10-07 |
| E22 | University (1857 Madras; 1937 Travancore) | ◇ Malabar and Canara colleges affiliate to Madras until Kerala's own university. Founding date simulated (1937 baseline, plausibly earlier) | approved 2026-10-07 |
| E23 | 1956 States Reorganisation (India) | Happens in India. Kasaragod and Mangalore are already Kerala's, so a **Kerala–Mysore border dispute** over Canara is a likely storyline | approved 2026-10-07 |
| E24 | 1970s Gulf migration; 1975 Emergency | Gulf migration happens (distance rule) under Kerala passports and labour treaties; the Emergency happens in India and Kerala reacts as a neighbour | approved 2026-10-07 |

## Person decisions (in addition to P-2)

| Person | Proposed treatment | Status |
|---|---|---|
| Pazhassi Raja (Kerala Varma, 1753–1805) | Exists (born before 1757). Fate simulated (E6) | approved 2026-10-07 |
| Velu Thampi (1765–1809) | Exists; Dalawa 1802; fate simulated (E8), baseline real | approved 2026-10-07 |
| Swathi Thirunal, Uthram, Ayilyam, Visakham, Moolam, Sethu Lakshmi Bayi, Chithira Thirunal | Exist; reigns as real unless a sim-produced crisis | approved 2026-10-07 |
| T. Madhava Rao (b. 1828, Kumbakonam) | Exists (outside Kerala); Dewan 1857–72 if the sim keeps the Dewan system | approved 2026-10-07 |
| Narayana Guru, Chattampi Swamikal, Ayyankali, Mannathu Padmanabhan, Vakkom Moulavi, Kumaran Asan | Exist; careers largely as real (internal social causes) | approved 2026-10-07 |
| C. Sankaran Nair (b. 1857, Malabar; INC president 1897) | Exists. As a Kerala subject, his Madras/INC career is uncertain: likely a Kerala jurist or minister. Simulate | approved 2026-10-07 |
| K. Kelappan, K. P. Kesava Menon, Muhammad Abdur Rahiman | Exist; leaders of the Kerala national movement (E17) | approved 2026-10-07 |
| E. M. S. Namboodiripad, A. K. Gopalan, P. Krishna Pillai | Exist; socialist and communist careers (E19). Offices simulated | approved 2026-10-07 |
| Pattom Thanu Pillai | Exists; State Congress leader and likely early PM candidate. Elections simulated | approved 2026-10-07 |
| C. P. Ramaswamy Iyer (b. 1879, Madras) | Exists; Dewan from 1936 (real); office abolished in 1946 (anchor) | approved 2026-10-07 |
| V. K. Krishna Menon (b. 1896, Calicut) | Exists; a Kerala subject in London (India League). Proposal: Kerala's first High Commissioner in London, but his Indian links stay — open for the user | approved 2026-10-07 |
| K. M. Panikkar (b. 1895), V. P. Menon (b. 1893) | Exist; Kerala subjects. Whether they serve India or Kerala is simulated | approved 2026-10-07 |
