---
period: 1949
status: approved          # proposal approved by the user as recommended, 2026-10-22
summary: "Year proposal for 1949: bilateral relations (Pakistan and others), the devaluation, the Commonwealth, the Constituent Assembly and MMP, malaria control."
sim_runs: [kickoff-1949-preview-s1949, econ-1948-1952-sovereign-e1-s0]
months: [1949/01, 1949/02, 1949/03, 1949/04, 1949/05, 1949/06, 1949/07, 1949/08, 1949/09, 1949/10, 1949/11, 1949/12]
---

# 1949

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1949 (for the user)
> **Approved 2026-10-22** (user: "Approve the 1949 proposal as recommended"): every item as recommended. The months are simulated next and come back for batch approval.

*Written 2026-10-22. Evidence: `research/real/1949.md` (Antigravity T-0003, reviewed by Claude); kickoff run
`kickoff-1949-preview-s1949` (`sim/periods/y1949.py --preview`, 200 politics draws for each branch), carried on
from the approved end-1948 canon. Nothing below is canon until approved. Each item has a recommendation;
"approve as recommended" takes all of them. Real dates come from `research/real/1949.md` (Antigravity searches); the ones that
drive a decision were checked by Claude, and the file's review section lists two corrections.*

**New this year: bilateral relations.** Until now Kerala's foreign policy covered India (the treaty), the UN and the
other bodies, France (Mahé), Britain (the monazite partner) and five missions. Pakistan was recognised on
15 August 1947 but has no mission, no policy and no storyline, and the same goes for most other states. A registry,
`state/registries/foreign_relations.yaml`, now holds each country's standing (approved canon only), and a storyline
`sl-bilateral` checks it each quarter. Section A asks for the 1949 decisions.

### A. Foreign relations
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| F1 | **Pakistan: the level of relations** | (a) a legation in Karachi; (b) a trade commissioner in Karachi, with the Colombo envoy also accredited as non-resident minister; (c) recognition only | Interests: about 2,700 Malabar Muslims went to Karachi in 1947–48; Kashmir is before the UN; trade is small but opens after the devaluation (F4); the Kerala Muslim League wants friendly ties. India has just come out of the Kashmir war (ceasefire 1 January 1949). K7 v0: India objects formally to (b) **p = 0.13** (seeded draw: no objection); to (a) about 0.33 | **(b)**. Cost about Rs 3 lakh a year (A-L5). Pakistan is invited to open its own trade office in Kochi. Upgrade to a legation when India–Pakistan relations ease (the Liaquat–Nehru pact of April 1950 is the first check) |
| F2 | **Kashmir at the UN** | (a) back India; (b) support the UN Commission's resolutions (13 August 1948 and 5 January 1949), which both India and Pakistan accepted, and take no side on the merits; (c) press for a plebiscite | Directions 1–2: friendship with India, but out of other people's quarrels. Kerala is not on the Security Council, so the line is mostly declaratory | **(b)**, said once in the General Assembly's general debate and then kept quiet. India is told in advance |
| F3 | **Malayalis who went to Pakistan** | (a) they stay Kerala citizens and may return freely; (b) they keep Kerala citizenship until they take Pakistani nationality or the five-year registration window closes (August 1952); they return on a Kerala passport and visa, never on the Kerala–India Travel Permit; there is no evacuee-property law, so their property stays theirs; (c) follow India's evacuee and permit laws | Kerala had no partition and no refugees, so India's evacuee laws have no cause here. India's worry is transit: Pakistanis entering India through Kerala's semi-open border. The travel permit is only for Kerala and Indian citizens | **(b)**. A clause with India (an exchange of letters): Kerala shares its visa list for Pakistani nationals, and the travel permit is never issued to a foreign national |
| F4 | **Trade with Pakistan after the devaluation** | (a) trade in Kerala's own goods under rules of origin; (b) an open entrepôt that re-exports Indian goods to Pakistan; (c) follow India's freeze | In September 1949 India devalues and Pakistan does not, and India–Pakistan trade stalls for 17 months, to February 1951 (jute cost Indian mills 44% more). Kerala's coconut oil, copra, coir, tea, timber, spices and cashew become cheaper in Pakistan. Re-exporting Indian goods would cut across the treaty's re-export clause and make Kerala India's bypass. There is no trade engine yet (W1), so no volumes | **(a)**: a Kerala–Pakistan trade arrangement for Kerala goods with certificates of origin. Rice and wheat from Pakistan are explored as a second source (see F9) |
| F5 | **The Commonwealth after the London Declaration (28 April)** | apply; stay outside | Members no longer owe allegiance to the Crown, and republics may join if they accept the King as Head of the Commonwealth. No precedent yet for a member with its own monarch (Malaya, 1957). K7 v0: **p = 0.45**; **seeded draw: admitted** if Kerala applies. Gains: the sterling area (Kerala is already in it through the rupee), preferences for coir, tea and rubber in Britain, the Commonwealth Games, and later the Colombo Plan. Costs: little; India, Pakistan and Ceylon are members, Burma is not | **Apply in May 1949** and accept the draw: admitted at the next Prime Ministers' meeting or by correspondence in 1949–50 (the date is a month-run draw). Kerala's Maharaja stays its own head of state |
| F6 | **China** | recognise the People's Republic (a) with Burma and India (late December 1949); (b) with Pakistan and Ceylon (early January 1950); (c) wait, as the United States did | Real order: Burma 16 December 1949, India 30 December, Pakistan 4 January 1950, Ceylon 6 January. Neutrality and trade (direction 1). An early recognition costs nothing with India, and it matters to the CPK (direction 3) | **(b)**: early January 1950, after India, as a decision recorded now. No mission until trade justifies one |
| F7 | **Israel and the Cochin Jews** | (a) recognise Israel in 1949 after its UN admission (May); (b) recognise later with India (India recognised on 17 September 1950, with no relations until 1992); (c) no recognition | In 1949 the first 17 Cochin Jewish families sold their property to emigrate; the main wave, about 2,400 people, left in 1953–54. Muslim opinion in Malabar and, much later, the Gulf labour market (arc D) count against an early, warm relationship | **(b)** for recognition, with no mission. **The Cochin Jews may emigrate freely**, sell their property and take its value out under the exchange rules, and keep Kerala citizenship until they take Israel's. Their synagogues are protected as heritage |
| F8 | **The Holy See** | (a) diplomatic relations, with the nuncio in New Delhi also accredited to Kerala; (b) defer | Kerala's Christians are about a quarter of the population, mostly Catholic. India's relations date from 12 June 1948 (an internunciature). The Church is a party to the Constitution's schools chapter (C3) | **(a)**: relations in 1949 at the lowest cost, with a non-resident nuncio. No concordat |
| F9 | **Burma, rice and the second source** | (a) rely on Burma; (b) a resident legation in Rangoon and a standing rice contract; (c) also contract with Siam and Pakistan | Burma is Kerala's main rice supplier, and the Karen rising (the siege of Insein, 31 January – 22 May 1949) depresses its exports. Kerala imported about 0.47 Mt in 1948. The October–December 1948 rain was **78% of normal**, so the 1949 Mundakan shock is 0.077 (smaller than 1948's 0.18) | **(b) and (c)**: upgrade Rangoon to a legation (Rs 3 lakh), and sign a smaller Siamese contract. The month runs draw the deliveries |
| F10 | **Malayalis in Ceylon** | (a) registration drive only; (b) also negotiate with Ceylon for long-resident Malayalis | Ceylon's 1948 Citizenship Act, and its Indian and Pakistani Residents (Citizenship) Act (passed 28 February, in force 5 August 1949) and the Parliamentary Elections Amendment Act (November), leave many Malayalis stateless or under hard proofs. Kerala's five-year registration is open | **(b)**: a Kerala–Ceylon exchange on the status of Malayalis, Kerala taking back those who register. This feeds arc E |
| F11 | **Hajj** | (a) leave pilgrims to travel through Bombay on their own; (b) a Kerala Hajj Committee, a seasonal Hajj officer in Jeddah, and sailings through Bombay by arrangement with India; (c) also a Kochi pilgrim ship | Pilgrims from Malabar sailed from Bombay (prior knowledge). Kerala needs relations with Saudi Arabia for its own passports. Numbers are not known yet | **(b)**: recognise Saudi Arabia, form the committee, post a seasonal officer. A Kochi sailing is checked when numbers justify one |
| F12 | **Indonesia** | (a) attend the New Delhi conference on Indonesia (January 1949) and recognise the Republic at the transfer of sovereignty (December); (b) stay away | 19 states met in New Delhi, 20–23 January 1949. Kerala is an Asian UN member | **(a)**, as a participant |
| F13 | **The Soviet Union and the United States** | exchange resident envoys with Moscow; keep it non-resident | Canon says only that Kerala "opened relations with Moscow" in 1948. The Soviet atomic test (29 August) and the thorium monopoly raise both powers' interest. Truman's Point Four (January) offers technical aid | **Non-resident** (the London envoy accredited to Moscow). Apply for Point Four technical help only for public health (H1) and fisheries, with no military clause |
| F14 | **New missions in 1949** | — | Five now (Delhi, London, Colombo, Washington, Paris). Rs 3 lakh a resident post | Add **Karachi (trade)**, **Rangoon** and a **trade and welfare commissioner in Singapore** (for Malayalis in Malaya): about Rs 9 lakh a year, eight posts in all |

### B. Money and trade
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| M1 | **The September devaluation** | (a) follow India the same day and keep the 1:1 peg; (b) hold the dollar parity (Pakistan's course); (c) a partial devaluation | Britain (18 September) and India (19 September) devalue by **30.5%** against the dollar (Rs 4.76 to the dollar). The Indian rupee is legal tender in Kerala until August 1950, and most trade is with India, so (b) would revalue the Kerala rupee by 44% against India's and break the peg. Dollar-market exports (pepper, cashew, coir to the US) earn 1.44 times as many rupees. ME 1125: **+Rs 115 to 191 lakh** of export duty (A-L4, weak); E1 has no devaluation input yet, so this is added by hand as a logged shock | **(a)**. The reserve gains in rupee terms; import prices from the dollar area rise but are small |
| M2 | **Rationing and procurement** | keep; relax | Prices ease after the July 1948 peak; India reimposed controls in late 1948 | **Keep** to the 1949 Mundakan harvest, then review |

### C. Constitution and politics
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| C1 | **The Communist line in 1949** (a draw) | — | A-L3 weights: agitation 0.55, insurrection 0.20, parliamentary 0.25. **Seeded draw: parliamentary** (0.901). The engine: the CPK's vote intention rises from **18% to 22%** and the Congress's falls from 35% to 33% by December, against 18% and 35% if it keeps the agitation line. Unrest stays low (0.012) | **Accept the draw.** The CPK drops the Calcutta line two years before the real CPI did (1951). The real Sooranad and Edappally clashes (December 1949, February 1950) become low-probability hazard draws, not certainties |
| C2 | **MMP in the Constitution** (arc A) | (a) accept the engine's preview: FPTP kept, change left to statute (95%); (b) a logged lever: put the electoral question to the Assembly after the CPK's rise shows in the polls | With 140 of 160 seats the Congress has no motive for PR in early 1949, which is why the engine gives MMP 5%. The parliamentary draw (C1) creates the motive: 33% against 22% plus 21% for the community lists, so FPTP could cost the Congress its majority. German MMP itself only exists from the Basic Law (23 May 1949) and the first Bundestag election (14 August 1949) | **(b)**: the electoral chapter is taken last, in late 1949 or 1950, and the engine re-runs the question with the year's polls and the German model as inputs. **The threshold and the design come back to you** when it does |
| C3 | **The Constituent Assembly's other chapters** | accept the engine's previews; or set them | Engine (`leg-1947-1948-s1948`): constitutional monarchy with codified reserve powers 78%; the minority-taluk languages entrenched 98%; reserved seats for former slave castes kept 100%; property with compensation fixed by law and land laws protected 100%; aided schools regulated with minority rights 97%; emergency on ministerial advice with Assembly approval within 30 days 100%; **an elected senate in place of the State Council 61%**. Median length 28 months (adoption about mid-1951) | **Accept the previews as the engine's defaults**; each chapter's draw is made when the Assembly reaches it and comes to you as it lands. **Speaker:** elected by the House from the Congress benches (an engine draw) unless you name one |
| C4 | **The RSS ban** (review due February) | lift with conditions; keep | India lifted its ban on 11–12 July 1949 after the RSS adopted a written constitution. Kerala's ban was imposed after Gandhi's murder | **Lift at the February review**, on India's conditions (a written constitution, open membership, no secret drill). The communal hazard is drawn as before |

### D. Society, health and sport
| # | Question | Options | Evidence | Recommended |
|---|---|---|---|---|
| H1 | **Malaria control** | start a DDT programme in 1949; wait | Ceylon's death rate fell from about 20 to about 13 per 1,000 in 1946–48, much of it credited to DDT (prior knowledge). Kerala's malaria is in the hills, Wayanad and the high ranges, not the coast. A-L6: about **Rs 15 lakh a year**, and a death rate **1.0–1.5 points lower by 1951** (weak) | **Start in mid-1949**, with WHO help once Kerala is admitted (WHO draw below), and add the effect to demography as a logged shock |
| H2 | **The Asian Games Federation** (founded in New Delhi, 13 February 1949) | join as a founder; later | The Kerala Olympic Association exists (IOC recognition pending). The first Asian Games are in New Delhi in 1951 | **Join as a founder** and plan for 1951 |

### Draws already made (accept them)
| Body | p | Draw | Effect |
|---|---|---|---|
| WHO (2nd World Health Assembly, Rome, June 1949) | 0.94 | admitted | Kerala joins in June 1949 |
| IMF and World Bank | 0.61 | approved | Membership in 1949 (the month is a month-run draw) |
| GATT (Annecy round, April–August 1949) | 0.36 | not admitted | Next chance Torquay, 1950–51 |
| FIFA (1950 congress) | 0.70 | admitted | Kerala's FA joins in 1950 |
| Commonwealth (if F5 is approved) | 0.45 | admitted | 1949–50 |
| India objects to a Karachi trade office (F1b) | 0.13 | no objection | — |

### What the engines say (kickoff, not canon)
- **Demography:** population on **1 January 1950: 17.12 M** (Travancore 7.87, Cochin 1.99, Malabar 5.76, Canara 1.50).
  Birth rate 43.4 and death rate 18.8 per 1,000: growth of 2.5% a year. Without malaria control the death rate barely
  moves.
- **Society:** adult literacy **61.3%** (60.6% a year earlier).
- **Economy (E1, the economic engine approved to start from the 1948 benchmark, run `econ-1948-1952-sovereign-e1-s0`):**
  output **Rs 472 crore**, real growth **+1.7%** (prices flat: E1 has no 1949 price path yet); exports 11.8% of output;
  remittances 1.4%; unemployment 4.5%; poverty 44%; Gini 0.30. The older macro engine gives +4.1% and keeps the
  comparison with India and Ceylon: income per head **1.121 × India's** ($1,115 against $995), about **Rs 289 a
  head**. The two disagree on growth; E1 is the canon economy from 1949 (decision of 2026-10-21) and the macro engine
  stays only for the cross-country ratio. The validator's open E1 items (price basis, ledger, remittance phase-in)
  still wait for you.
- **Politics** (200 draws for each branch, `kickoff-1949-preview-s1949`):
  - Approval of the government **about 38% in December 1949** in every branch (39.8% now). Prices have eased, so
    approval drifts rather than falls.
  - Vote intention by December: under the drawn parliamentary line, KSC 33%, CPK 22%, community lists 21%, Loyalists
    10%, League 7%; under the agitation line, KSC 35%, CPK 18%.
  - P(during 1949): the government falls 6%; a party splits 4%; at least one by-election 35%.
  - The general election is due by **February 1951**, so 1949 is the last full year before the campaign.
- **The ME 1125 budget (August 1949 – July 1950, preview):** E1's budget document (`econ budget --year 1949`) plus
  three logged inputs it lacks:
  - E1: revenue **Rs 2,322 lakh**, revenue spending Rs 2,170 lakh, revenue surplus **Rs 152 lakh**; capital Rs 192 lakh
    (the second railway instalment and public works, the Alwaye tranche included);
  - plus the devaluation, **+Rs 115–191 lakh** of export duty (A-L4);
  - plus defence at option B's full strength from December 1949 (approved): **+Rs 166 lakh** over E1's 1124 level;
  - plus the Constituent Assembly, Rs 6 lakh;
  - result: revenue surplus **about Rs 95–170 lakh**; overall about −Rs 20 to −95 lakh after capital, met from the
    reserve (Rs 14.9 crore at independence);
  - the recommended options add about Rs 24 lakh (three posts, Rs 9 lakh; malaria, Rs 15 lakh).
  - The kickoff script's own carry-forward (`kickoff-1949-preview-s1949`) gives revenue Rs 2,442 lakh before the
    devaluation; the gap with E1 is the growth difference above.
- **Food:** the October–December 1948 rain was 78% of normal; the 1949 Mundakan shock is 0.077, under half of 1948's.

### Scheduled big events (from `research/real/1949.md`)
- **January:** the Kashmir ceasefire (1 January); the New Delhi conference on Indonesia; Truman's Point Four
  (20 January); the Karen rising in Burma.
- **February–April:** the Constituent Assembly's first sitting (February; approved); the RSS review (February); the
  Asian Games Federation founded; NATO (4 April; neutrality: no comment beyond the Foreign Office's 1947 line); the
  linguistic-provinces report in India (April); the **London Declaration** (28 April).
- **May–August:** Israel admitted to the UN (11 May); the Berlin blockade ends (12 May); Germany's Basic Law
  (23 May); the World Health Assembly (June); Chandernagore's referendum (June, a model for Mahé); **the ME 1125
  budget (July)**; India lifts the RSS ban (11–12 July); the Karachi Agreement fixes the Kashmir ceasefire line (27 July); Independence Day (15 August); the first Bundestag election
  (14 August); the Soviet atomic test (29 August).
- **September–December:** **the devaluation (18 September)**; the People's Republic of China (1 October); the Soviet Union's third veto of Ceylon (13 September); the UN
  General Assembly; India adopts its Constitution (26 November); the honours list (November); the transfer of
  sovereignty to Indonesia (27 December).

### Real Kerala in 1949, and its fate here
In our history Travancore and Cochin merged on 1 July 1949, with Chithira Thirunal as Rajpramukh and Paravoor
T. K. Narayana Pillai as Chief Minister. Here they have been one kingdom since 1764, so the merger, its covenant and
the unified High Court and Public Service Commission have no counterpart; Kerala's own courts and its Public Service
Commission go on unchanged. The real events that do carry over: the communist line's arrests and the failed railway
strike in India (March) shape the CPK's mood; Ulloor S. Parameswara Iyer dies on 15 June (old age: the real date
stands, D9 of 1948); *Vellinakshatram* (January), Udaya's first film, enters the month runs as a film-founding draw.

### After approval (the month runs)
- **Engines to build or extend:** E1 inputs for the 1949 price path, the devaluation and the defence build-up; K7 v1 for the bilateral questions (the registry as its state); the month runs'
  money block for the devaluation; the constitution module's chapter-by-chapter draws; a malaria shock for
  demography; the trade engine (W1) is due before the Korean boom of 1950.
- **Outputs:** month files `timeline/1949/01`–`12`; the registry and storylines; wiki pages for Kerala–Pakistan
  relations, the Commonwealth (if admitted), the Constituent Assembly's year, the devaluation and the ME 1125 budget;
  the audit and fact-check, then a commit.

## The year in brief
*Simulated 2026-10-22 (`month-1949-s1949`, `leg-1949-s1949`); the month files are drafts until the user approves the 1949 batch.*

**Politics.** The [[Constituent Assembly of Kerala|Constituent Assembly]] first sat in [[February 1949]] and spent the year in committee (26 sittings); its contested chapters, with the electoral chapter last, fall in 1950–51. V. Itty Kurian was elected Speaker. The [[Communist Party of Kerala]] left the agitation line in [[April 1949]], and its vote intention rose from 18% to 22%; the government's approval eased from 39.4% to 37.5%. The RSS ban was lifted in February. The Assembly passed the Passports and Foreigners Act, the Haj Committee Act and the ME 1125 Finance Act.

**Foreign relations.** Relations with Pakistan began at trade-commission level in Karachi ([[May 1949]]); Pakistan asked for full legations, which Kerala deferred, and a trade arrangement after the devaluation was put off after Indian objections ([[November 1949]]). The visa letters with India keep the travel permit for Kerala and Indian citizens only. Kerala joined the **Commonwealth** in [[October 1949]], keeping its own Maharaja, as well as the WHO (June), the IMF and World Bank (September) and the Asian Games Federation (February). It opened relations with the Holy See, legations in Rangoon and a commissioner in Singapore (eight posts abroad), and recognised Indonesia; it will recognise China in January 1950. France named a 1950 date for a referendum in Mahé. Talks with Ceylon on Malayalis stalled.

**Economy and money.** Kerala devalued with India on 19 September and kept the 1:1 peg. Consumer prices rose about 2% on the year (the price path is a weak assumption, A-L1). The economic engine gives real growth of 1.7%, below population growth. Rice imports reached about 0.54 Mt, with Burma's deliveries late and a Siamese contract as a second source. The ME 1125 budget showed the first revenue deficit (Rs 37 lakh) as the Defence Force reached full strength (6,200 regulars by December); the devaluation's export duties turn it to a surplus of about Rs 72 lakh in the revised estimates.

**Society.** Malaria control began in the hills in July with WHO help. The first Cochin Jewish families sold up to emigrate to Israel, free to leave with their property's value. About 700 pilgrims made the Hajj under the new committee. A plantation strike won an award; a 29-day coir strike failed. Late in the year a land-campaign clash in Ernad and a Tamil-taluk hartal in Devikulam.

**Culture and sport.** Ulloor S. Parameswara Iyer died in June. Thiruvananthapuram Police AC won the first Kerala Football League; Travancore won the inter-division championship.

## Months
- [[January 1949]]: timeline/1949/01.md
- [[February 1949]]: timeline/1949/02.md
- [[March 1949]]: timeline/1949/03.md
- [[April 1949]]: timeline/1949/04.md
- [[May 1949]]: timeline/1949/05.md
- [[June 1949]]: timeline/1949/06.md
- [[July 1949]]: timeline/1949/07.md
- [[August 1949]]: timeline/1949/08.md
- [[September 1949]]: timeline/1949/09.md
- [[October 1949]]: timeline/1949/10.md
- [[November 1949]]: timeline/1949/11.md
- [[December 1949]]: timeline/1949/12.md

## Annual engines
Kickoff (preview, `kickoff-1949-preview-s1949`) and the economic engine (`econ-1948-1952-sovereign-e1-s0`): see "What the
engines say" in the proposal above. Population on 1 January 1950: 17.12 M; adult literacy 61.3%.

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1949 (Maddison 2011 $) | 1,115 (macro engine; E1 gives slower growth) | 995 | not looked up | `kickoff-1949-preview-s1949`; Maddison |
| Adult literacy | 61.3% | about 18% (1951 census, prior knowledge) | about 65% (1953 census, prior knowledge) | `kickoff-1949-preview-s1949` |
| Death rate, per 1,000 | 18.8 (malaria control starts mid-year; its effect is due from 1950) | about 27 (prior knowledge) | about 13 (prior knowledge) | `kickoff-1949-preview-s1949` |
| Infant mortality | not modelled yet (demography v2) | — | — | — |

## Schedule
**Every month:** The world this month: world, India, neighbours, with Kerala's reactions; Government approval and polls; Money: the peg, reserves, interest rates, banks; Prices: CPI, rice and tapioca; Monthly rainfall against normal; floods and landslides; Births and deaths of notable people.

**Hazards drawn every month:** government; disaster; epidemic; founding; order; party; strike; bank; crown.

**January**
- [L] Storyline: the change to German-style MMP
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | JVP Committee (Nehru-Patel-Sitaramayya) on linguistic provinces: appointed Dec 1948; report Apr 1949, India: Dec 1948 (month only) | month only; prior knowledge
- [L] Storyline: relations with India: friendship with sovereignty, a minor military (user 2026-10-20)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: armed neutrality: force size and cost
- [A] Mundakan (winter) rice harvest
- [L] Storyline: the Kerala rupee's peg (1966 Indian devaluation; a float)
- [L] Storyline: outward policy: limited engagement through trade, not isolation (user 2026-10-20)
- [A] Fix this year's moving festivals (Ramadan and the Eids, Easter, Onam, Pooram) into their months
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] Domestic football: league and cup
- [A] National athletics championships
- [A] Domestic first-class cricket season
- [L] Storyline: monazite, thorium and the atomic powers
- [A] Year kickoff: demography, macro, firms, education annual runs

**February**
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | JVP Committee (Nehru-Patel-Sitaramayya) on linguistic provinces: appointed Dec 1948; report Apr 1949, India: Dec 1948 (month only) | month only; prior knowledge
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [M] Legislature business: bills, motions, acts passed

**March**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | JVP Committee (Nehru-Patel-Sitaramayya) on linguistic provinces: appointed Dec 1948; report Apr 1949, India: Dec 1948 (month only) | month only; prior knowledge
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [A] Puncha (summer) rice harvest
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] School-leaving examination (results in May)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)
- [M] Legislature business: bills, motions, acts passed

**April**
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | JVP Committee (Nehru-Patel-Sitaramayya) on linguistic provinces: appointed Dec 1948; report Apr 1949, India: Dec 1948 (month only) | month only; prior knowledge
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Puncha (summer) rice harvest
- [A] Thrissur Pooram (Medam)
- [A] Vishu (about 14 April)
- [A] Domestic football: league and cup

**May**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Lean season before the monsoon: food stocks and rationing
- [A] School-leaving examination (results in May)
- [A] Thrissur Pooram (Medam)
- [A] Inter-division football championship (a Santosh-Trophy analogue)

**June**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [A] Monsoon fishing lull and the post-monsoon catch
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] School year opens (with the monsoon)
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**July**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] The budget and the economic survey
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**August**
- [A] Independence Day, 15 August
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Virippu (autumn) rice harvest
- [A] Onam (Thiruvonam in Chingam)
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**September**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [A] UN General Assembly session opens
- [A] Virippu (autumn) rice harvest
- [Q] Trade: exports by commodity at real world prices; the port
- [A] Monsoon fishing lull and the post-monsoon catch
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] Onam (Thiruvonam in Chingam)
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**October**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | People's Republic of China proclaimed, Beijing: 1 Oct 1949 | prior knowledge
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Nobel prizes announced (world; any Kerala nominee or laureate)
- [A] North-east monsoon

**November**
- [A] Honours list on the sovereign's birthday
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [A] North-east monsoon
- [M] Legislature business: bills, motions, acts passed

**December**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [A] Mundakan (winter) rice harvest
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] Christmas
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] National literary awards
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [A] University results and convocation
- [A] North-east monsoon
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)
- [M] Legislature business: bills, motions, acts passed

