# D32: Alcohol and tobacco (C2, phase 2 of D27)

Status: **design for approval, 2026-11-18**. Nothing built. Not canon: method only. Decisions C2-U1 to U8 in section 9.

## 1. What exists
- **Production** has one good "Toddy and arrack" (`toddy`, sector coconut_coir, non-traded; its input is the coconut tree's yield,
  `chains.csv`) and one good "Beedi" (`beedi`, other_traditional, traded; tendu leaf and tobacco through forest produce). Beedi has a
  machine-cigarette technique from 1985 (A-PD-23).
- **Households** fold both into the "other" LES good.
- **Labour** has a toddy tappers' unit from 1952 (A2, sized by `labour.toddy.workforce_k`, a 40,000 placeholder "until research").
- **Canon premises** (1952 proposal A1, approved): Kerala is **wet**: liquor under licence, toddy and arrack shops auctioned under the
  Abkari Act; `excise.prohibition` = 0. The Abkari Act was amended several times in 1954-55 (approved months). The catalogue holds
  `tax.end_prohibition_unify_abkari` (closed while wet) and a later prohibition entry is a catalogue choice.
- **Revenue**: the abkari take is assumed to be 30% of the "customs, excise and stamps" head (A-TX3, weak, no source).
- Nothing models shops, licence auctions, prices, consumption by community, the illicit market, health or crime.

## 2. Goods (C2-U1)
| Good | Made by | Notes |
|---|---|---|
| toddy | tappers from coconut (and palmyra in the south) | perishable; sold in licensed toddy shops; a tree-tax and a shop rental |
| arrack | distilleries (from toddy, jaggery or molasses) | sold in arrack shops; the contract (auctioned by range) the classic abkari revenue |
| foreign-made liquor (IMFL) and beer | imports and later local bottling | licensed bars and shops; customs plus excise |
| illicit liquor | illicit stills | the price gap and enforcement decide its share; a hooch-tragedy hazard (methanol) |
| beedi | rollers at home and in workshops (Malabar, Canara) | already in production; the rollers' piece rates |
| cigarettes | factories (imported until a local factory exists) | a technique and an era gate |
| leaf, snuff and chewing tobacco | traders | small |

Production's `toddy` and `beedi` split into these goods (new rows in `goods.csv`, with chains and techniques); the old rows keep their
totals in approved years (the split is a sub-account until live).

## 3. The engine `abkari` (C2-U2)
Monthly, after production and households:
1. **Demand**: the C1 groups "toddy and arrack", "foreign liquor and beer", "tobacco" (D31), split into goods by relative price, community
   (consumption differs a great deal by community and sex; the data are the open question, section 5) and settlement. Before C1 is live,
   the shares of the old "other" LES good.
2. **Supply and price**: shop counts by taluk (licences issued), the auction price per shop, the tree tax per tapped tree, the duty per
   litre; the retail price = cost + duty + the shop's rent per unit + margin. Licence counts and duties are **levers** set by the
   government or an act (P1 effects).
3. **Auctions**: each year (the abkari year) the shops in each range are auctioned; the bid is the expected profit less a contractors'
   margin, with collusion as a hazard (a ring lowers bids; the D22 market pattern). The auction revenue enters the budget head.
4. **Prohibition and the illicit market**: under prohibition (`excise.prohibition` = 1, by area if an act is local-option) licensed
   supply in that area goes to zero; illicit supply takes a share of the lost demand that rises with the price gap and falls with
   enforcement (excise staff from payroll); illicit liquor carries the methanol hazard.
5. **Workers**: tappers (by trees tapped), distillery workers, shop workers, beedi rollers (by output and technique). They reach labour
   (the existing toddy unit's workforce becomes an output, not a placeholder) and households by class and community.
6. **Revenue**: duties, auction rents, tree tax and licence fees replace A-TX3's 30% assumption as the abkari part of the excise head.
7. **Health and crime links** (published, shadow): cirrhosis and tobacco-related cancers by cohort exposure (health reads later, K7);
   excise offences and illicit-liquor deaths (J1 reads later).

## 4. Politics and society
- Prohibition is one of the strongest political cleavages in real Kerala's history (temperance movements, church and SNDP positions,
  toddy workers' unions). Grievance inputs for politics: shop counts near temples, churches and schools; the toddy workers' wages and
  employment; a hooch tragedy. All through the existing grievance channels, with community weights from research.
- Toddy tapping is a caste-linked livelihood. The workers' community shares come from research (section 5), not assumption.

## 5. Data (research before calibration; C2-U3)
A `researcher` sweep, sourced, into `research/abkari/`:
- abkari revenue of Travancore, Cochin, Travancore-Cochin and Madras (Malabar) in the 1940s-50s, by source (toddy, arrack, foreign
  liquor, tree tax, licences);
- shop counts, tapped trees and the toddy workforce (this replaces the 40,000 placeholder, A2);
- beedi workers in Malabar and South Canara;
- NSS spending on intoxicants and tobacco by class;
- the real history of prohibition (Madras 1937; Travancore-Cochin 1950 in some taluks; the 1967 repeal recorded in the catalogue entry)
  for the ◇ parallels and as calibration of the illicit share;
- hooch tragedies' frequency in South India (for the hazard), graded by evidence.
No numbers are set until the sweep and its fact-check are done.

## 6. Levers (`policy/params/abkari.yaml`)
`abkari.duty.<good>`, `abkari.shops.<kind>.<taluk|division>`, `abkari.tree_tax`, `abkari.auction.ring_hazard`, `abkari.enforcement.staff_ratio`,
`abkari.illicit.gap_elasticity`, `abkari.illicit.methanol_hazard`, `abkari.distance_rule` (shops near places of worship and schools),
`excise.prohibition` (exists; becomes area-aware: `excise.prohibition.<division>`), `abkari.live_from`.

## 7. Continuity
Approved years replay exactly: the engine is shadow until `abkari.live_from`. In shadow it publishes `abkari.month` (consumption, prices,
shops, revenue, workers) and its revenue gap against A-TX3. When live, the abkari revenue replaces the A-TX3 share; the workforce replaces
`labour.toddy.workforce_k`.

## 8. Code
- `kerala_sim/world/engines/abkari.py`; `params/abkari.yaml`; new rows in `params/prod/goods.csv`, `chains.csv`, `techniques.csv`.
- Catalogue: the existing prohibition entries get P1 effects (`set_param` on `excise.prohibition.<division>`, `institution` for an excise
  commissioner, `build` not needed once this is built).
- `tests/test_abkari.py`: shadow replay; prohibition moves licensed supply to zero and raises illicit supply; revenue = the sum of its
  parts; a duty rise lowers consumption within the elasticity band; workers reach labour.

## 9. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| C2-U1 | Goods | as section 2 | **as section 2** |
| C2-U2 | A separate engine or part of production | (a) a new engine `abkari` reading production and households; (b) inside production | **(a)**: licensing, auctions and prohibition are policy, not production |
| C2-U3 | Research first | (a) the sweep of section 5 before calibration; (b) judgement now | **(a)** |
| C2-U4 | Prohibition by area | (a) area-aware (division, later taluk), so local option is possible; (b) the whole kingdom only | **(a)** |
| C2-U5 | The illicit market and hooch tragedies | (a) modelled, with the methanol hazard; (b) left out | **(a)**: they drive real politics around prohibition |
| C2-U6 | Health and crime | (a) published now, read by K7 and J1 when built; (b) left for those packets | **(a)** |
| C2-U7 | Order inside phase 2 | (a) after C1 (it needs the consumption groups); a shadow version on the old LES "other" share first; (b) wait for C1 | **(a)** |
| C2-U8 | Live date | (a) shadow 1959-60, live with C1 (1961-01, C1-U6); (b) earlier | **(a)** |

## 10. As built (2026-11-19)
Built as sections 3-8 with the recommended answers (C2-U1 to U8, approved 2026-11-19); A-AB-1..11 in ENGINES.md; levers `abkari.*`
(66; the `live_from` of section 6 is `abkari.links.<revenue|workforce>.live_from`). Engine `abkari`, shadow from 1959-01, links 9999.
Data from the R-C2 sweep (`research/abkari/R-C2-abkari-data.md`).

Not built, for later packets or data:
- **The goods split in production** (section 2: arrack, foreign liquor, illicit, cigarettes, leaf as goods.csv rows with chains and
  techniques). The engine works on its own quantities and money; production keeps `toddy` and `beedi`. Beedi rollers are not counted
  (no Malabar or Canara headcount found, R-C2 gap 4).
- **Community and sex in demand** (section 3.1): households' C1 groups are by division and class, not community; no 1950s source on
  drinking by community was found.
- **Politics** (section 4): no grievance input yet (shops near temples, churches and schools need taluk shop maps; a hooch tragedy is
  published as `hooch_deaths` for politics and J1 to read later).
- **Health** (section 3.7): arrack proof gallons per 1,000 persons are published; toddy has no volume (no litres per tree with a usable unit).

**Canon note for the user:** real Malabar and South Canara were dry from 1 October 1947 (Madras), and six Travancore taluks from
August 1948, with Cochin's Chittur from 1947; the Travancore-Cochin Prohibition Act of 1950 had made 14 of 36 taluks dry by 1954-55.
Canon premise A1 has Kerala wet everywhere, so the engine starts with `dry` 0 in every division and scales Malabar and Canara from
Travancore's per-head yield (A-AB-1). That is consistent with A1, but it is an alternate difference worth stating on the wiki (◆).

**Shadow report, 1959-60 (non-canon):**
- Revenue Rs 450-480 lakh a year (rentals about 75%, tobacco 13%, tree tax and arrack duty about 5% each) against A-TX3's take of
  Rs 315-399 lakh: the A-TX3 30% understates the abkari take by Rs 45-165 lakh a year (the gap narrows in 1960 as the budget's revenue
  grows faster than drinking). The base year's yield is carried to 1959 at `base_to_open` 1 (no price or volume index for 1947-59,
  NEEDS-DATA): the gap's size depends on it.
- Tappers 30,000-40,000 (seasonal, about 37,000 on the year) against the 40,000 placeholder; workers with shops and distilleries
  about 41,000-43,000. Shops about 2,150 toddy and 900 arrack (Malabar and Canara scaled).
- No hooch incident drawn in 24 months (hazard about 1.2% a month); illicit trade about 4,000-5,000 proof gallons a month (the 3% wet share).
- Live trial (both links from 1959, not shipped): the July 1959 budget adds Rs 127 lakh a year to the customs, excise and stamps head;
  government net lending in December 1960 improves by Rs 10.6 lakh, bank loans 2.5% lower; the toddy unit's workforce follows the engine.
- Proposed live date 1961-01 with C1 (C2-U8), after the user's review of the revenue gap and `base_to_open`.
