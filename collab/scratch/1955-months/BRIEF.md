# Brief: draft the 1955 month pages (writer)

Fill the twelve skeletons `timeline/1955/01.md` … `12.md` (written by `tools/month_plan.py`; each has `<!-- due: … -->` tasks and an
ME line under the heading — keep it) as **status: draft** month pages, in the same form and voice as the 1954 months. Models to copy:
`timeline/1954/07.md`, `timeline/1954/08.md` and `timeline/1954/12.md` (front matter, Headlines, The world this month, Government and
politics, …, Indicators, Draws and decisions). Style: `canon/style-guide.md`.

## Sources, and only these
- **Run data, one file per month:** `collab/scratch/1955-months/1955-MM.md` (events, government decisions, draws, proposals, key
  indicators). Cite simulated items as `(S: world-1955-01_1955-12-steer-s1955, Mon)`. Never invent a number: every figure comes from
  that file or the sources below.
- **Discrete event runs:** `sim/runs/elec-1955-byelections-s1955/result.json` (Kochi) and `sim/runs/events-1955-s1955/result.json` (S2).
- **Approved canon for 1955:** `timeline/1955/_year.md`, proposal part 1 (approved "as recommended" 2026-11-03; read only sections B, C,
  D, E, F, S and H). **Do not read `sim/steer/1955.yaml`.** The fixed points below already give you what it holds.
- **The real world:** `research/real/1955.md` (fact-checked 2026-11-04; month sections and the correlation table, which gives each real
  event's fate). Use `(R)` only for lines tagged `[S]` or marked `[fc …: confirmed]`; leave out `[?]` items or say "reported" without a
  date. Travancore, Cochin, Malabar and Canara are the Kingdom of Kerala. Mention a real India event only as India, a neighbour.

## Void in this world (never write them as happening in Kerala)
- The fall of the Travancore-Cochin ministry (10 February 1955) and Panampilly Govinda Menon's Congress ministry: there is no
  Travancore-Cochin. [[Pattom Thanu Pillai]] is Prime Minister of Kerala all year, at the head of the Kerala State Congress (KSC)
  government.
- The SRC's recommendations about Travancore-Cochin and Malabar: the SRC is India's commission; it has no authority over Kerala.

## Fixed points (Claude's decisions for this draft)
- **Acts.** The year has **31 Acts** and **7 Ordinances**. Use the run's titles with a wikilink each, and its Act numbers. Two have
  their own wiki pages and deserve a paragraph:
  - the [[Delimitation and Representation of the People Act 1955]] (Act 8; introduced 1 March by Home Minister [[C. Kesavan]],
    passed 5 July 123–26, Senate 8 July (figures from the July digest), assent 13 July). It reserves **14 Assembly seats for the Scheduled Castes** at the
    February 1956 general election (Travancore 7, Malabar 4, Cochin 2, Canara 1). Date the reservation at the assent, 13 July (the
    digest's "1 July" line is the month's summary). It was approved for 1954 and carried over; say "long delayed" at most.
  - the [[Securities and Forward Contracts Act 1955]] (Act 9; introduced 2 March by Finance Minister [[T. M. Varghese]], passed
    7 July, Senate 13 July, assent 18 July; **in force 1 August**: share dealing and forward contracts regulated, the Reserve Bank
    of Kerala licenses exchanges).
  - Routine Acts need a line, not a paragraph. The Ordinances are replaced by Acts of the same names where the run shows one. The
    "(Second Amendment)" Act of a title can pass before its "(Amendment)" Act: keep the run's titles and numbers.
- **The budget (4 July):** ME 1131, revenue Rs 2,957 lakh, expenditure Rs 2,674 lakh, **a surplus of Rs 283 lakh**, presented by
  [[T. M. Varghese]]. The line "Ration subsidy (new) Rs -449 lakh" means the ration made a margin of about Rs 449 lakh (rice bought
  cheap in the world glut and issued at the old price); the food price-equalisation account holds Rs 449 lakh from July. The
  Communist Party of Kerala (CPK) calls it a hidden tax on rice. In August the Government cuts the ration issue price by Rs 1 a maund
  (in force September, from the digests).
- **Government and the House.**
  - The KSC has **97 of 160** seats in January. Three members die in 1955, all KSC and all simulated (◆):
    - **S. Mani Joseph** (Kochi), February;
    - **V. G. Sreedharan Channar** (Kalpetta), November;
    - **V. Kumaran** (Kollam North), December.
  - **The Kochi by-election (June, from `elec-1955-byelections-s1955`):** won by **P. C. Balakrishnan Warrier** (Community lists)
    with 36.6% of the vote, a margin of 3.5 points, turnout 78.4%. A Community lists gain from the KSC.
  - Kalpetta and Kollam North are **not filled**: the Constitution (Art. 50) holds no by-election when the Assembly's term ends
    within six months, and the general election is in February 1956.
  - **So the Government's seats are: 97 (Jan), 96 (Feb–Oct), 95 (Nov), 94 (Dec).** Use these, not the digest's "97 of 160" in the
    session lines. Never name a dead member after his death.
  - Sessions, walkouts, the January no-confidence motion (lost 60–94), divisions, disorderly scenes and suspensions, and private members'
    business: exactly as the run gives them. "Community lists" (LIST) is the party's name in this world.
- **The High Range Colonisation Scheme** ([[High Range Colonisation Scheme]]; colonies, acres and families from each digest).
  - **February (public):** documents and questions in the Assembly show that the scheme's allotments and sites favoured Malayali settlers
    over the Tamil estate workers of Devikulam and Peerumade (1,056 families settled so far). Madras and Delhi protest, and the
    [[Travancore Tamil Nadu Congress]] (TTNC) demands an inquiry.
  - **The Government's answer (February–March session):** it **defends the scheme as open to all**, and **grants a committee of the
    House** to inquire. The committee sits through the year and has **not reported by December**. Do not name its chairman or
    members; that is an open point. The allotments continue (April, July, October).
  - Write only what the exposure says: the allotments and sites favoured Malayali settlers. Never say or suggest it was a deliberate
    policy, a secret aim, or meant to change the high ranges' language balance.
- **Language and the border** (E1, E2, the TTNC):
  - The **talks on language rights with the TTNC** open in **March** (offered after the 1954 Liberation Day). They make little
    progress through the summer. In **October, after the SRC report, the TTNC walks out of the talks.**
  - **The SRC report** (R): submitted 30 September; published in New Delhi in **October** (do not give a day); tabled in the Lok
    Sabha 14 December. In the October page: the report has no authority over Kerala, and the TTNC claims the southern taluks and the
    high ranges.
  - **S5, "Not one inch" (October):** Pattom answers the report in a public speech in Trivandrum. The Assembly is not sitting in
    October. In the **November session** the House adopts a resolution that Kerala's frontiers are not for an Indian commission. Give
    no vote figures, and say "adopted".
  - **The Kerala Raksha Samithi** (Kerala Defence League, ◆) is founded in **October** in Trivandrum's loyalist and lawyers' circles,
    a movement, not a party. Its support is small (do not give a number). Name no founders (open point). Link [[Kerala Raksha Samithi]].
  - Tamil-taluk and Canara movement support: quote the digest's figures (about 2.5% and 0.2%). The Mangalore clash of 21 February is
    a communal clash (21 injured, 63 arrested), not a language event.
- **The CPK's year** (B2):
  - **January:** the CPK takes a sharper line towards New Delhi. It suspects India's hand behind the TTNC, and India jailed its own
    communists in 1948–51. The cultural front (KPAC's touring play *Ningalenne Communistakki* and the reading-room movement) is busy
    among young literates all year.
  - **March:** the **agricultural labourers' unions** of Kuttanad, Palakkad and Ernad organise, with the CPK's backing. Link
    [[Agricultural labourers' unions (Kerala)]].
  - **June:** the **[[Kerala Students' Federation]]** is founded, close to the CPK.
  - **July–August (S4): no strike in Kuttanad at the harvest.** Do not write a strike.
  - **August (S6):** a **students' fee strike in Trivandrum and Ernakulam**, led by the federation, **dispersed peacefully**.
  - **December (S8):** the CPK's election manifesto: land to the tiller, a ceiling on holdings, and the ration margin "back to the
    people".
  - Vote intention: quote the digest's monthly figures (CPK 22.9% in January to 26.5% in December; KSC 31.0% to 29.2%).
- **S2, the Cochin dock contract affair (April–May):** a contract under the World Bank loan for the Cochin dry dock was steered to a
  business group tied to the Public Works Minister, **E. Kesavan** (◆). The CPK raises it in public (the Assembly is not sitting in
  April). Kesavan **resigns in May**. Who takes Public Works is an open point. Write "the portfolio is not yet filled" and put the
  question in Draws and decisions as a proposal for the user. Name no business group.
- **S1, Bandung (18–24 April, R):** Kerala is **invited and attends**, an independent Asian state alongside the 29 of our history. Pattom
  speaks for armed neutrality and against blocs, and Nehru and Zhou Enlai both court the small kingdom. Do not quote the speech
  beyond that line.
- **S3 and the Soviet visit (R, ◇):** Khrushchev and Bulganin tour India (18 November to 14 December, with the Nilgiris and
  Coimbatore in late November). In this world they make **a day's visit to Trivandrum at the end of November**, from the Coimbatore
  leg, with **a Soviet trade offer** (no figures). Put the day as an open point. Soviet praise of non-alignment sharpens the quarrel
  inside the CPK between A. K. Gopalan's mass line and E. M. S. Namboodiripad's parliamentary line. There is **no split** in 1955.
- **Foreign** (from the digests): **Mahé**: India **declines** talks (May), and Kerala protests; Mahé stays an Indian Union enclave.
  **Ceylon** agrees to talks on Kerala nationals (June). **Ceylon is admitted to the UN** (14 December, R, in the package of 16).
  Kerala, a member since 1948, welcomes it.
- **Economy and the Plan** ([[First Five-Year Plan (Kerala)]]), from the run:
  - **January:** the Plantation Finance Corporation arranges its full foreign credit line (Rs 400 lakh). Work begins on the
    **Neriamangalam hydro-electric scheme**, from the Development Fund while the World Bank's share is awaited. The third batch of
    rural health centres opens.
  - **August:** Malampuzha opens. **September:** the FACT expansion at Alwaye. **October:** the Kerala Titanium pigment expansion.
    **November:** the fourth batch of rural health centres.
  - **Private light manufacturing:** small firms, about 1,100 units in January and 1,221 in December. Quote each month's new entries
    from the digest draws ("light_mfg entry", value). Use the run's indicators only; name no firms.
  - **1 October:** the **[[Cochin Commodity Exchange]]** opens at Mattancherry, with futures in pepper and rubber. The Cochin Stock
    Exchange is due in January 1956 (say "due to open in January"; it is fixed).
  - **Unemployment** comes from the year's labour returns: **6.9% in January** (the old returns), then **4.7% from February**, when the
    new year's figures arrive, falling slightly to 4.6% by December as the small firms hire. Explain the February change once as new
    returns, not as a collapse in joblessness.
  - **Labour:** the Government raises minimum wages for coir (June), plantations and cashew (July). It extends the provident fund to
    plantations, cashew and coir (June). In June it **decides to draft an Agricultural Workers Bill** (job preference, an eight-hour day,
    a provident fund and tribunals), to come before the House **no earlier than December 1956**. The bill is not introduced in 1955.
  - **The Agriculturists' Debt Relief Act** ([[Kerala Agriculturists' Debt Relief Act 1955]], Act 18): introduced in February,
    referred to a select committee, which reported on 5 July, and assented on 2 September.
  - **Banks:** small bank failures and runs in March, October and November, as the digests give them.
  - **Rice:** imports of 60,000 t a month in January–April, then small. Stocks fall to 1.5 months in November. There is no PL 480 grain.
- **Community campaigns:** a draw `campaign org:nss` with value true is a campaign by the Nair Service Society (NSS) that month; a
  `riot` in the same month's government decisions is its disturbance (May and August: 40 arrests, 1 casualty each). Give no cause
  beyond an NSS campaign.
- **Disasters and health:** cholera in Travancore (August, 205 deaths) and Canara (November, 176 deaths). Floods in ten taluks
  (15 September, about 70 dead). A landslide at Sulthanbathery (10 September, 17 dead).
- **Sport and culture:** **Alappuzha Coir Mills SC** win the 1954–55 Kerala Football League (April). **Malabar** win the inter-division
  championship at Thrissur (May, 2–1 against Canara). The Kerala Olympic Committee prepares its **first Olympic team for Melbourne
  1956** (say so once, in December). Write culture only from the research file and the run.
- **People:** only the names in the run data, the event runs, approved canon pages (`wiki/`) and the research file. Real people's
  real facts only. For anything you are unsure of, write the item without the detail and list it under "Open points".

## Hidden: never on a page
- Any aim to change the high ranges' language balance, any instruction behind the scheme, and any gap between law and practice in
  the treatment of Tamil, Kannada, Tulu or adivasi people. The scheme appears only as above: its public face, the February exposure,
  and the committee.
- Covert foreign spending and intelligence services.
If the digest seems to mention one of these, leave it out and list it under "Open points".

## Each page
- Front matter as in 1954:
  - `status: draft`;
  - `sim_runs: [world-1955-01_1955-12-steer-s1955]`, plus `elec-1955-byelections-s1955` in June and `events-1955-s1955` in April and
    May;
  - `real_sources: [research/real/1955.md]`;
  - a one-line `summary`;
  - `decisions`: the month's proposal ids from the digest (e.g. `pol-highrange_exposed-1955-6` and `pol-assembly_inquiry-1955-7` in
    February, `pol-byelection-1955-5` in February);
  - `storylines` where clear;
  - keep the skeleton's `me:` key.
- Clear every `<!-- due: … -->` comment: write the item from the sources, or drop it if nothing happened.
- Indicators section: a short table from the digest's key indicators. Use the corrected Government seats above.
- **Draws and decisions:** the month's draws with p values (group the routine hazards into one line with their p range), the
  proposals for the user ("a proposal for the user"), and any fork.
  - February: the exposure and its two proposals, each followed by "Decided: defend the scheme; a committee of the House granted
    (decision of 4 November 2026)". Keep that wording, without "the user".
  - November and December: the Kalpetta and Kollam North by-election proposals, each followed by "not held (Art. 50: the term ends
    within six months)".
  - Meta words (run, draw, engine, proposal) belong only in this section.
- Length about 600–1,200 words a month. Busier months (February, March, July, October, November, December) can be longer.

## Budget
Read in chunks, never whole large files. Stop at about 150k tokens of context: finish the current month and report which months are
done. Do not edit anything outside your months' files. Reply in under 30 lines: the months written, and the open points.
