# Long-range outline, 1949–2025 (approved as directions, 2026-10-22)

*Status: **approved by the user on 2026-10-22 as long-range directions** (summary in `canon/premise.md`, rows in
`state/storylines.md`). The arcs are directions, not scripted events: each arc is a **target reached through inputs** (the same rule as the 1947 target in
`premise.md`): the simulation produces the outcome from logged levers and shocks, it is measured against real
comparators, and if it falls short Claude proposes levers. No output is edited to hit a target.*

## How this fits the project
- **Directions, not scripts.** Each arc is a direction with: real anchors, the alternate mechanism, the
  preconditions that must already be true, the levers (ledger switches), the risks the sim must be allowed to
  draw, comparator countries, indicators, and the decision points that come to the user.
- **Where it lives once approved:** a "Long-range directions (user, 2026-10-21)" section in `canon/premise.md`
  (one paragraph per arc), one row per arc in `state/storylines.md`, and the engine notes in
  `sim/ENGINES-ROADMAP.md` (waves W1–W3). The econ E2 design rule (Gulf and IT generated from causes; real series
  only as backtest drivers) already matches this.
- **Comparators throughout:** Ceylon/Sri Lanka (the closest twin, and richer than Kerala in 1947), Taiwan and
  South Korea (state-led export industry), Malaysia and Mauritius (commodity exporter turned manufacturer; EPZs),
  Singapore and Ireland (small open economy, services, finance), the Philippines (remittances without industry:
  the failure case).

## The arcs in order (user's six plus proposed additions, marked ✚)

### A. Constitution and MMP (user 3), 1949–51 — moved first
- **Why first:** the Constituent Assembly sits from Feb 1949 (canon). MMP is already canon in principle
  ("FPTP, set to change to German-style MMP"). The written constitution is the natural moment, and MMP shapes
  everything after it (coalitions, the labour pact in D, the stability in G).
- **Plausibility problem:** a party with 140 of 160 seats rarely gives up FPTP. The realistic motive is fear:
  incumbents adopt PR when a rising left threatens to sweep them under FPTP (the Rokkan/Boix pattern; Germany 1949,
  NZ 1993 after "wrong winner" results). The CPK on the mass-agitation line at 18% is exactly that threat.
- **Options for the sim:** (1) MMP written into the 1949–51 constitution (Congress insures itself); (2) FPTP first,
  MMP after a crisis election (a wrong-winner result or a CPK landslide on a minority vote), with a referendum, as in
  NZ. Recommended: let the constitution module draw it, with (1) favoured.
- **Design choices for the user:** threshold (5% as Germany, or lower), list vs constituency split (50/50),
  overhang rules, whether community parties (League, NSS/SNDP/Christian lists) survive the threshold.
- **User direction (2026-10-22): MMP as a Congress defence against a CPK majority.** Congress brings in MMP when it
  fears it can't hold power under FPTP, and/or under Western pressure. The motive is to stop a CPK majority won on a
  minority of the vote. In real Kerala in 1957, the CPI won a bare majority with about 35% of the vote, plus
  independents. So the path should be drawn from two triggers, not fixed:
  - **Fear:** the CPK's vote share and its seats-to-votes bonus under FPTP. The politics engine already measures
    both.
  - **Pressure:** US and British concern about a communist government in a non-aligned Commonwealth state on the
    thorium sands.
  - **Real precedents:** France's 1951 apparentement law, aimed at the PCF; Germany 1949. To check: the claimed US
    funding of Congress in real Kerala, which Moynihan reported.
  - **What MMP does:** it stops a minority-vote majority, but it gives the CPK a proportional share. A CPK-led
    government then needs coalition partners, which tames it. That fits the labour pact in D.
  - **The 1951 batch:** the electoral chapter is still open (0 of 30 seeds decided it in 1950). The Congress, with 97
    of 160 seats, drafts it with these motives.

### B. Korean War commodity windfall (user 1), 1950–53
- **Real anchors:** Korean War June 1950–July 1953; rubber, pepper, tea, coir and cashew prices spike 1950–51 and
  fall back by 1952–53. The rupee (and so Kerala's pegged rupee) devalued with sterling in Sept 1949, which already
  lifted export prices. US stockpiling raised demand for titanium minerals and thorium.
- **Mechanism:** the state captures the windfall through export duties (Kerala's own tariff; pepper duty is an old
  instrument), the Coir Export Board monopoly, Kerala Titanium and KIRI dividends. Spend it as **capital, not
  recurrent cost**: school and hospital buildings, a medical college, teacher training colleges, an engineering
  college, a stabilisation reserve.
- **The trap to model honestly:** Ceylon got the same boom, spent it on a rice subsidy, and when prices fell the
  subsidy cut brought the 1953 hartal. Kerala imports about 0.47 Mt of rice a year; the CPK will push for a food
  subsidy. Recurrent costs of new schools outlast the boom. The sim should draw this, not skip it.
- **Conflicts to settle:** rubber goes to India's tyre makers, and India controlled rubber prices; under free trade
  with India, does Kerala rubber sell at the world price or India's? Monazite: the Atomic Minerals Act bans ore
  exports, so the boom reaches Kerala only through the Alwaye plant's products.
- **Size check:** a terms-of-trade windfall of a few percent of output for two years, not a transformation. It
  buys a head start in education and health, which then matters in D, E and F.
- **User direction (2026-10-22): split the windfall, and get a head start in heavy industry.**
  - **The split (user, 2026-10-22: "The split looks good"):** about 30% to the price-support reserve, 30% to
    education and health, and 40% to critical industries. Education and health spending goes on buildings and
    equipment, with running costs paid from the interest on an endowment.
  - **Ownership (user):** a mix of foreign-plus-state joint ventures and local private firms. The state and foreign
    partners take the big plants (Travancore's real FACT and titanium ventures are the model), and local private
    firms come in with incentives.
  - **The head start:** Kerala starts heavy industry in the 1950s–60s, before Korea's heavy and chemical industry
    drive (1973–79). The likely sectors use hydro power and local minerals:
    - power;
    - fertiliser and chemicals (FACT);
    - aluminium, titanium, rare earths and thorium;
    - ship repair and shipbuilding;
    - cement, paper and rubber goods.
  - **Kerala never matches Korea**, because the CPK comes to power and unions restrict industry. The unions are less
    militant than in real Kerala.
  - **Making it emerge, not assert it:** the limits must come from logged inputs, not a capped output:
    - the labour-hazard rates and wage settlements, set milder than real Kerala;
    - the CPK government's policies when it holds office;
    - power and land limits, and the small home market;
    - India's protection policy, which the treaty market cuts both ways.
    The ceiling in D (Malaysia's path, 20–25% of output in manufacturing) stays the target band.
  - **Build:** a development-fund engine, a capital-projects kit (build time, overrun, output, power use), and links
    from education and health spending to literacy and death rates.
- **Research findings (2026-10-21, `research/real-1949-1955-korea-boom.md`; tags as there):**
  - The real Travancore-Cochin **handed its customs and export duties to the Union on 1 April 1950** [S], weeks before
    the boom. The Union put a 30% export duty on pepper (Finance Act 1950) [S], collecting about Rs 75 lakh in
    1950–51 and **Rs 2.5 crore in 1951–52** [S, figures to be read on the page]. The state got a fixed revenue-gap
    grant (Rs 280 lakh) [S]. **Here, Kerala keeps that duty.** The pepper duty alone is about 11% of Kerala's ME 1124
    revenue (Rs 22.9 crore), so the windfall is real money to the treasury, even if small against output.
  - Rubber, pepper and coir prices roughly doubled to quadrupled in 1950–51 and fell back in 1952–53 [W]. Tea rose
    only about 1.4×, since rationing ended in Oct 1952 and the London auctions reopened in Apr 1951 [S].
  - **Ceylon's trap, quantified:** the food subsidy was 24.5% of government spending in 1952 [S]. The July 1953
    budget raised the ration rice price from 25 to 70 cents a measure, which led to the hartal of 12 August 1953 [S].
  - **A new hook: monazite for wheat.** During the India Emergency Food Aid Act debate (1951), US lawmakers tried to tie
    the food aid to monazite and thorium [S]. Kerala holds the monazite, is short of food and is neutral: the US
    could offer wheat for thorium concentrates. This is a decision point (below).

### ✚ C. Land, food and the educated-unemployed decade, 1955–72 (missing)
- **Land reform:** ceiling and ownership to tenants (real Kerala 1957–70). Without it the CPK grows; with it the
  jenmis' grievance peaks. Needed before any industrial arc.
- **Food:** the 1965–66 Indian food crisis, PL-480, rationing. Kerala is a food-deficit state; the rice price is
  the most political number in the country.
- **Educated unemployment:** the price of arc B. Real Kerala had Naxalite attacks (Thalassery and Pulpally, 1968);
  Ceylon had the JVP rising (1971). Before the Gulf and before industry, many matriculates and graduates have no
  jobs. This is the main danger of an education-first state and should be a live hazard.
- **The 1966 decision:** India devalues 36.5% (June 1966). Kerala must follow, re-peg or float. This is the hinge
  for D: a competitive currency is a precondition of export manufacturing.
- **Also here:** India's wars of 1962, 1965 and 1971 (armed neutrality tested), the Indo-Norwegian fisheries project
  (real, Neendakara, from 1952–53), Thumba (1963), the NPT (1968) and thorium.
- **Research findings (2026-10-21, `research/real-1955-1975-kerala-india.md`):**
  - The Indo-Norwegian Project agreement (UN, Norway, India) was signed on 17 Oct 1952 and began at Neendakara in
    1953 [S]. Here Kerala signs it directly, which is an early test of its UN-and-aid diplomacy.
  - TERLS (Thumba Equatorial Rocket Launching Station) was chosen in 1962 because the magnetic equator runs over it; St
    Mary Magdalene church gave up its land; the first Nike-Apache flew on 21 Nov 1963 [S]. Here, a neutral Kerala
    hosting a US-supplied rocket range is a diplomatic choice, not a given.
  - The Naxalite years were real and violent: A. Varghese was killed in a staged encounter on 18 Feb 1970 [S]. This
    supports making educated unemployment a live hazard.

### D. Export turn, then Gulf capital into industry (user 2), c. 1966–90
- **Split it in two.** Korea and Taiwan turned outward in the early 1960s without remittances. If Kerala waits for
  the Gulf (from 1973), remittances arrive first and raise wages and the real exchange rate (Dutch disease), which
  is roughly what happened to real Kerala and the Philippines. So:
  1. **Export turn (c. 1966–72):** re-peg or managed float, export-processing zones (Kandla 1965, Taiwan's Kaohsiung
     1966, Penang 1972 as models), KIRI and the Industrial Bank directing credit to exporters, the top business groups
     as chaebol analogues (Kandathil, Meenachil, Thrissur, Vanchinad, Venad already exist).
  2. **Gulf capital (from 1973–74):** remittances remove the foreign-exchange constraint (India's binding limit),
     which pays for imported machines. Channels that turn remittances into investment: Kerala's own banks keep the
     deposits at home (real Kerala's credit–deposit ratio was low because the money left for other states), NRI
     deposit and bond schemes, a sovereign stabilisation fund that sterilises the inflow, and Kerala contractors in the
     Gulf (Korean construction firms in the Middle East, 1974–80, are the analogue, not only labourers).
- **The labour question:** Korea held wages down under dictatorship; Kerala is a democracy with a strong left.
  The plausible route is a **corporatist pact** (Austria, the Nordics, Singapore's National Wages Council of 1972):
  wage restraint for welfare, housing and a say in the board. MMP coalitions with the CPK make this possible.
  Without it the hazard of hartals and the "militant Kerala" image (the real reason investors stayed away) stays.
- **What Kerala can actually make** (dense, no coal, hydro power, monsoon-limited): rubber goods (tyres, latex gloves
  as in Malaysia), titanium pigment and sponge, rare earths and thorium chemistry from monazite, fertilisers and
  chemicals (FACT), shipbuilding and repair (Cochin), electronics assembly (Keltron, 1973, is real), pharmaceuticals,
  coir and cashew moving up the value chain, food processing, light engineering.
- **The big hinge: free trade with India.** Kerala sets its own tariff but trades freely with India's licence-raj
  market. Cheap imported inputs plus duty-free sale into India is a huge arbitrage, and India will answer with rules
  of origin and value-added tests, or reopen the treaty. Plan for this as a recurring flashpoint.
- **Scale check:** a realistic ceiling is Malaysia or Thailand, manufacturing about 20–25% of output by the late
  1980s, not Korea's 30%. Land (the densest country in Asia outside city-states), power and water are the limits.
  Environment (Silent Valley, 1970s–83) belongs to this arc.
- **Research findings (2026-10-22; `research/real-gulf-migration-1970-2025.md`, `real-industry-comparators-1960-1995.md`;
  nearly all `[W]`, so these are bounds and directions, not engine inputs yet):**
  - **The gap to close is large.** Real Kerala's manufacturing stayed at about 12% of output from 1960 to 1990, below
    India's 14–17%. Over the same years Malaysia rose from 8.5% to 24%, Korea to 27% and Taiwan to 33–36% [W]. The
    outline's ceiling of 20–25% means roughly doubling the real share, which is Malaysia's path. It's plausible, but
    only with the levers below.
  - **Where real Kerala's remittances went:** mostly consumption, housing and land [W]. Kerala banks' credit–deposit
    ratio fell to about 44–47% in 1995–2001, against India's 60–65%, and its rebound after 2005 was retail credit, not
    industry [W]. An estimated 30–45% of 1970s–80s remittances came through hawala [W]. **So the channel is the hard
    part, not the inflow.** Kerala needs its own banks to lend at home, and a legal remittance route cheap enough to
    beat hawala.
  - **The Korean model, in numbers:** Korean firms' Middle East contracts went from $0.26 billion (1974) to $10.5 billion
    (1981). About 171,000 Korean workers were there at the 1982 peak, in company camps, with most wages sent home through
    Korean banks. The earnings paid for heavy industry [W]. Kerala's version needs **Kerala contractors as employers**,
    not only Keralites as workers. A KIRI-backed construction group in the Gulf is the obvious candidate.
  - **The scale of dependence:** remittances were about 31% of Kerala's output around 2010, against about 11% in the
    Philippines and 8% in Sri Lanka [W]. In 2023 they were 19.5% (KMS 2023: Rs 2,16,893 crore, 2.2 million
    emigrants) [S]. That much inflow is what Dutch disease feeds on, so sterilising it (the fund) is not optional.
  - **Labour:** in 1965–85 Kerala lost 2,500–4,200 workdays per 1,000 workers a year, among India's top three. Nokkukooli
    (headload workers' fees for work they didn't do) and hartals kept Indian industrial houses away [W]. This is the
    hazard the corporatist pact must lower. Singapore's wage council (1972) is the model [S]. Note that from 1979–81 it
    deliberately pushed wages up to drive out low-wage assembly [S], a second-stage tool for the 1980s.
  - **A ready-made product: rubber goods.** Kerala grew over 85% of India's natural rubber, yet more than 80% left as raw
    sheet [W]. Malaysia, by contrast, turned latex into gloves after the AIDS-era demand of 1987 and took over 60% of the
    world glove market by 2000 [W]. Kerala has the rubber and the timing. This is the clearest candidate industry
    for the export turn.
  - **The free-trade flashpoint has a real precedent:** India let Nepal's trade and transit treaties lapse in March 1989
    and closed 13 of 15 crossings for 15 months [W]. It later fought Nepal and Sri Lanka over goods processed from cheap
    imported inputs (vanaspati, copper) [W]. If Kerala's export turn uses cheap imported inputs to sell into India, expect
    the same response.
  - **Korea's export turn:** a devaluation and an interest-rate reform in 1964–65, with deposit rates raised from 12% to
    26.4% to draw in savings [W]. That's a template for the 1966 decision.
- **Two counters to Gulf-driven wage inflation (user direction, 2026-10-22):**
  1. **Temporary work permits for Indian workers, mainly from Tamil Nadu.** This is grounded: real Kerala filled
     the gap left by Gulf emigration with workers from other states. Tamil workers came first, from the 1970s–80s,
     then workers from Bengal, Odisha and Assam. Kerala now has millions of such workers (numbers to research). Points
     for this world:
     - **The treaty is settled (user revision, 2026-10-22):** the border is semi-open. Indians visit on a
       non-passport Kerala–India Travel Permit that forbids work, and work needs a passport and a Kerala work permit.
       The guest-worker scheme is therefore a **sector work-permit and levy** on that base, probably with a cheap
       restricted Kerala–India passport, as Malaysia and Singapore used from 1967 (`timeline/proposed/archive/
       treaty-border-regime.md`). The price is reciprocity for Malayalis working in Indian cities.
     - **Model:** Singapore's work permits, with a foreign-worker levy and caps on the share of foreign workers per
       firm (1980s), rather than the Gulf's kafala system. Kerala's own people suffer under kafala in the Gulf, so
       copying it would be a political scandal. Workers would have rights, housing standards and permits not tied to
       one employer.
     - **Effect:** the permits hold down wages in construction, farming, headload work and services, which is where
       Dutch disease bites, while Keralites move up into skilled jobs or go to the Gulf. The levy is revenue.
     - **Frictions to simulate:** unions and the CPK (protecting local wages, against "cheap Tamil labour"); Tamil
       Nadu politics (the DMK from 1967 sees both remittances and mistreatment); Kerala's own Tamil taluks and the
       border question (E23); communal and housing tensions in the towns; and the pressure to give long-stayers
       residence after the 7-year citizenship rule.
  2. **Investment in skilled, high-value industries that use Kerala's human capital.** Grounded in Ireland's
     approach from the 1970s: low tax, an educated English-speaking workforce, and its development agency (the IDA)
     courting electronics and pharmaceutical multinationals. Also Singapore's deliberate high-wage push of 1979–81
     to move up from assembly.
     - **Candidates:** electronics (Keltron, 1973, is real), pharmaceuticals and fine chemicals (FACT, TCC), rare-earth
       and titanium chemistry, ship design and repair (Cochin), precision engineering and instruments, medical devices
       (a natural next step from rubber goods and Kerala's health workforce), and later software (arc F).
     - **This turns high wages from a problem into a filter.** Labour-heavy work goes to the permit workforce or stays
       small; Kerala graduates go into high-productivity jobs. That also eases the educated-unemployment hazard (C).
     - **Neutrality as an asset:** a non-aligned, stable, English-speaking Kerala can court US, European and Japanese
       firms at once.
  Together this is a **two-tier labour market**, as in Singapore and the Gulf. The sim must carry its costs: a
  nativist backlash, abuse of permit workers, and the risk that the permit workforce becomes permanent, with no path
  to citizenship.

### E. The Sri Lankan war and its effects (user 4), 1956–2009 — research first
Not a single event but a chain; each link touches Kerala differently. Needs a `/branch-check` before canon.
- **Before the war:** Ceylon's citizenship laws of 1948–49 left the estate Tamils stateless; the Sirimavo–Shastri pact
  (1964) repatriated many to India. Malayalis in Ceylon also return. Sinhala Only (1956) next to Kerala's
  multi-language settlement (canon) makes Kerala the foil. The JVP (1971) is the warning for arc C.
- **Kerala's own Tamils:** the high-range estate Tamils in Idukki share their origins with Ceylon's estate Tamils.
  How E23 (the Tamil taluks and India) has gone decides whether Tamil nationalism spills into Kerala.
- **1977–83:** Sri Lanka liberalises (1977) and aims to be the region's Singapore; Black July (1983) ends that.
  **Kerala can inherit what Colombo lost:** transshipment, investors and tourists leaving Sri Lanka, tea buyers,
  insurance and shipping business. This is a real causal feed into F and G.
- **The war years:** refugees by sea to the southern coast, LTTE smuggling and arms routes along Kerala's coast,
  pressure on Kerala's small navy, India's IPKF (1987–90) next door with Kerala neutral, the Rajiv Gandhi
  assassination (1991). Possible role: neutral mediator (Norway did it from 2002).
- **Research findings (2026-10-21, `research/real-ceylon-srilanka-1948-2009.md`):**
  - Ceylon's 1948–49 laws left about 700,000–750,000 estate Tamils stateless and disenfranchised [S; the application
    counts are still unconfirmed]. The 1964 pact (30 Oct) and the 1974 pact sent many to India. **Real Kerala took some
    of them:** Rehabilitation Plantations Ltd at Punalur (5 May 1976) settled 675 repatriate families on rubber estates
    [S]. Here, a sovereign Kerala decides for itself whether to accept repatriates. That's a citizenship and labour
    question, settled under the 1947 citizenship law.
  - **Malayalis in Ceylon were themselves targets:** A. E. Goonesinha's anti-"Kochiya" campaign in the 1930s and the
    1939 rules pushed out about 20,000 Indians, many of them Malayalis [S]. Kerala's diaspora policy has a precedent.
  - The refugee waves to India (about 134,000 in 1983–87 and 122,000 in 1989–91, landing on the Ramanathapuram coast)
    [S] went to Tamil Nadu, not Kerala. Kerala would see small numbers unless it chose to take more.
  - India's own 1956 States Reorganisation kept Devikulam and Peermade in Kerala but gave the southern Tamil taluks to
    Madras [S]. Here those taluks are inside a sovereign Kerala (E23), so their loyalty during the war is a real
    variable.
  - **Still to read on the page:** the Colombo port, tourism and tea series, and the war-cost estimates (all `[W]`).

### F. IT boom (user 5), c. 1985–2010
- **Real anchors:** TCS (1968), Texas Instruments in Bangalore (1985, own satellite link), Technopark at
  Thiruvananthapuram (1990, real Kerala was early), Y2K, India's STPI scheme (1991). Real Kerala lost out on
  infrastructure, an image of strikes, too few engineering seats (private engineering colleges came only in 2001)
  and the move of its engineers to Bangalore and the Gulf.
- **What a sovereign Kerala controls that real Kerala did not:** its own **telecoms** (no Indian DoT monopoly;
  early satellite and data links are a cheap lever), its own engineering-college policy (expand in the 1960s–70s
  from arc B), its own airports and air rights (direct flights to the Gulf and Singapore), its own IP and contract
  law, and its own visa diplomacy.
- **Two quiet advantages:** the Malayali nurse diaspora in the US after the 1965 immigration act is a network; and
  US green-card per-country caps would count Kerala separately from India, so Kerala engineers would not face
  India's queue. Both are real-world rules that bend in Kerala's favour, so they can be modelled, not invented.
- **Competition:** after 1991 India liberalises, and Bangalore, Hyderabad and Chennai compete hard. Kerala's edge
  must be stability, English, cost and connectivity, not size.
- **Scale check:** IT and business-services exports of around 8–12% of output (the Philippines' BPO share is about
  7–8%; Ireland is higher via multinationals). Above that needs a specific cause.
- **Research findings (2026-10-22, `research/real-it-finance-1965-2025.md`; mostly `[W]`):**
  - **Real Kerala's baseline:** about Rs 23,750 crore of IT exports (2023–24), roughly 1.5% of India's, from Technopark
    (opened 31 Mar 1990, one of India's first) and Infopark (2004) [W]. The alternate target is several times that.
  - **The two real bottlenecks were policy, and a sovereign Kerala holds both levers:**
    - **Engineering seats:** a ban on private and self-financing engineering colleges until 2001 left Kerala with
      about 12 colleges and 4,600 seats in 2000, while its neighbours had many times more [W]. Expanding engineering
      from the arc B windfall is therefore a direct cause, not decoration.
    - **Telecoms:** Texas Instruments' Bangalore centre (1985) needed special approval for India's first private
      satellite uplink (64 kbps). India's Department of Telecommunications held the monopoly until STPI's satellite links
      (1991), and VSNL controlled international links (internet from 15 Aug 1995) [W]. Kerala's own telecom law
      could allow private uplinks in the early 1980s, years ahead of India.
  - **The diaspora network is real:** about 20,000–30,000 Kerala nurses went to US hospitals between 1968 and 1980 [W].
  - **The green-card quirk is real:** no country of birth may receive more than 7% of US employment green cards
    (about 9,800 a year) [W]. Kerala-born engineers would sit in a much shorter queue than Indians, a quiet but strong
    pull for Kerala hiring and training.
  - **Scale comparators:** IT and outsourcing exports are about 7–8% of GDP in the Philippines [W], 14–16% in Israel
    [W], and 18–22% in Ireland (inflated by intellectual-property accounting) [W]. The 8–12% target holds.

### G. Finance, audit and consultancy hub (user 6), c. 1980–2025
- **The grounded mechanism is the Mauritius route.** Mauritius's 1982 tax treaty with India made it the channel for
  about a third of India's foreign investment until India renegotiated in 2016. A sovereign Kerala next door, with
  English common law and a double-tax treaty with India, is a natural rival or replacement. Add Singapore-style
  arbitration (a neutral seat for Indian disputes) and Dubai-style common-law courts (DIFC, 2004).
- **Home-grown strengths that are real:** Kerala banks (Federal, South Indian, Catholic Syrian), gold-loan firms
  (Muthoot, Manappuram), chit funds, and the Malayali exchange houses of the Gulf (UAE Exchange, Lulu) that carry
  the remittances. Audit and consultancy follow the IT workforce (offshore delivery centres of the big firms).
- **"Extremely stable" must be earned, not stated:** it comes from MMP (A), the labour pact (D), no coups, steady
  courts and a clean central bank, and the sim measures it (a rule-of-law and stability index).
- **Hard conflicts:** an offshore centre needs a convertible currency and an open capital account, which clashes with
  a 1:1 peg to an inconvertible rupee and free trade with India (a capital-flight route). So the peg must change
  before this arc (the 1966 decision in C, or later). India will push back on treaty shopping and hawala; the FATF
  (1989), the Asian crisis (1997) and 2008 are the stress tests.
- **Research findings (2026-10-22, `research/real-it-finance-1965-2025.md`):**
  - **The Mauritius route, in numbers:** the India–Mauritius treaty was signed on 24 Aug 1982 and took effect on 1 Apr
    1983. Its capital-gains clause taxed share sales only in the seller's country, and Mauritius had no capital-gains
    tax [W]. About $141 billion of India's $470 billion FDI in 2000–20 came through Mauritius, about a third [W]. **India
    closed the gap with the 10 May 2016 protocol** [S], and Mauritius's share fell to about 15% by 2023 [W]. A Kerala
    treaty would ride the same wave. Expect India to close it the same way once round-tripping (Indian money laundered
    abroad and brought back as "foreign" investment) and black-money pressure build up, so Kerala needs more than a tax
    loophole.
  - **Arbitration demand exists:** Indian companies are among the largest foreign users of the Singapore International
    Arbitration Centre (SIAC, 1991), at 25–40% of its international cases [W]. A neutral, English-speaking,
    common-law seat next door is a real market. The DIFC courts (2004) show a small state can import common-law courts
    [W].
  - **Audit and consulting delivery:** the Big Four employ over 220,000 people in India (2023) [W]. EY opened at Technopark
    in 2002 and has over 12,000 staff in Kerala, and PwC and Deloitte opened at Infopark in 2022–23 [W]. In real history this
    came very late. Here it can come in the 1990s if arc F's skills and telecoms are in place.
  - **Home-grown finance is real:** KSFE (state chit funds, founded 6 Nov 1969) [S], Federal Bank, South Indian Bank,
    Muthoot and Manappuram, and the Gulf exchange houses (UAE Exchange, 1980, which collapsed in 2020 after irregularities)
    [W]. That last one is a warning about scandal risk in a remittance-finance centre.
  - **What the centres share:** a hard peg to the dollar (Hong Kong from 1983, the UAE at 3.6725 from 1997) or a
    managed basket (Singapore from 1981), plus common-law courts [W]. This confirms the outline's point that **the 1:1
    peg to the inconvertible Indian rupee has to end before arc G.**

### ✚ H. Other threads the outline should carry
- **Demography and ageing:** real Kerala reached replacement fertility around 1990; here, earlier education may make it
  earlier. Ageing, nurses abroad and Gulf returns shape the 2000s.
- **The Periyar lease expiry (Oct 1985, E15):** water and the Mullaperiyar dam with Tamil Nadu; a flashpoint already in
  canon.
- **Gulf shocks:** Kuwait evacuation (1990), the 2008 crash, Saudi Nitaqat (2011), COVID-19 (2020); remittances
  are not permanent.
- **Tourism:** gains from Sri Lanka's war (E) and a 1980s–90s brand.
- **Environment and land:** hydro versus forests, sand mining, the 2018 floods; land is the scarcest input for D.
- **Health exports:** nurses and doctors; a medical-tourism sector from arc B's colleges.
- **Thorium and space:** monazite, the IAEA (1957), the NPT (1968), Thumba.

## Decision points that will come to the user (in order)
1. MMP in the constitution or after a crisis; threshold and design (1949–51).
2. Use of the Korea windfall: capital fund vs food subsidy (1950–51).
3. The rubber price regime with India (1950).
4. Land ceiling and its timing (1950s).
5. The 1966 devaluation: follow, re-peg (to the dollar or a basket) or float.
6. Export zones and the labour pact (late 1960s).
7. Gulf diplomacy, passports and a stabilisation fund (1973–75).
8. Telecoms and engineering-college policy (1970s–80s).
9. A double-tax treaty with India and capital-account opening (1980s).
10. Kerala's stance on Sri Lanka: refugees, mediation, coastal security (1983–).
11. ✚ Monazite for wheat: whether to sell thorium concentrates to the US for food aid (1950–52), set against armed
    neutrality and India's objections. (From the 2026-10-21 research.)
12. ✚ Whether to take estate-Tamil repatriates from Ceylon (1964–76), and on what terms.
13. ✚ The guest-worker permit regime for Indian workers on the semi-open border (treaty settled 2026-10-22): its start
    date, levy, caps, rights, a restricted Kerala–India passport, and any path to residence (1970s–).
14. ✚ An industrial development agency (Ireland's IDA as the model) and its target industries (late 1960s–1970s).

## Research status (2026-10-21)
Collected in R-0001 (8 notes and 24 CSVs in `research/`), checked by T-0002, and reviewed in
`research/_briefs/R-0001-review.md`. A figure that drives an engine or a canon number must still be read on its
source page first; `[W]` lines are guidance only.

## Original to-verify list (now covered by R-0001)
Korean War price paths for rubber, pepper, coir, cashew and tea (1949–54); Travancore-Cochin's real export
structure and duties c. 1950; Ceylon's 1950–53 budget use of the boom; the Kerala credit–deposit ratio in the
1970s–80s; real Gulf migration and remittance series (Kerala Migration Surveys) for the backtest driver;
India–Mauritius treaty FDI shares; Sri Lanka items listed under E; Kerala IT export figures today; manufacturing
shares of output for Malaysia, Thailand, Taiwan and Korea in 1970–90.
