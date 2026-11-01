---
title: "Constitution of Kerala: outline (proposal)"
status: proposal
date: 2026-11-01
storylines: [sl-constitution]
---

# The Constitution of Kerala: outline for approval

> **Approved 2026-11-01** (user). O2–O6 and O8 as recommended, and section 7 as written, with two changes:
> - **O1:** the government is secular, but **Hinduism is the state religion**, as in some European monarchies, so the
>   Maharaja keeps his official title. Model: Norway 1814 Art. 2 and Denmark 1849 §4 (an established religion with
>   freedom of worship for all). The *Padmanabhadasa* title becomes official. The succession and regency follow (a).
> - **O7:** the reserved seats are set in proportion to population, but they **expire after ten years unless renewed**,
>   on the model of India's Art. 334. The first renewal falls due in 1961.

*Written 2026-11-01 by Claude. Nothing here is canon until you approve it. It plans the full text of the Constitution
adopted on 25 July 1951 and the record of how the Constituent Assembly weighed each article. Section 6 lists the
questions for you; each has a recommendation, and "approve as recommended" takes all of them.*

## 1. What is fixed already (approved canon the text must match)
| Fact | Source |
|---|---|
| The sitting Assembly of 160 is the Constituent Assembly; first sitting 5 Feb 1949; nine committees (rules 15, steering 11, drafting 7, fundamental rights 21, minorities 21, crown and executive 15, language 15, local government 15, electoral system 11); Speaker V. Itty Kurian | `wiki/institutions/constituent-assembly-of-kerala.md`; [[February 1949]] |
| **215 articles**, adopted month by month (cumulative: 1 in Dec 1949, 13 Jan 1950, 24 Feb, 36 Mar, 48 Apr, 60 May, 71 Jun, 83 Jul, 95 Aug, 107 Sep, 118 Oct, 130 Nov, about 142 Dec, 154 Jan 1951, 165 Feb, 177 Mar, 189 Apr, 200 May, 212 Jun, 215 Jul) | month pages 1949-12 to 1951-07 |
| Contested questions: the Crown (20 Feb 1950), language (20 Apr), reservation (20 Jun), property (20 Aug), religion and education (20 Oct), emergency (20 Nov), the State Council (20 Jan 1951), the electoral system (20 Mar 1951) | the same pages; accepted 2026-10-22 and 2026-10-23 |
| The old House (Congress 140 of 160) sits to February 1951; the new House (Congress 97, short of the 107 for two-thirds) from March 1951 | 1951 year file, A-LG-H1 |
| Adopted 25 July 1951 by 120–29 with 5 abstentions (9 Congress rebels, named); no plebiscite; in force 25 September 1951 | [[July 1951]], [[September 1951]] |
| Five-year term of the Assembly is "a detail of the Constitution" | 1952 proposal B1 |
| Senate: 40 seats by division (18/5/13/4), STV, six-year terms renewed by halves, six-month delay on ordinary bills and one month on money bills, amendments need both houses, first election March 1953, State Council sits until then | 1952 proposal C1–C4 |
| Malayalam national; Kannada, Tulu, Konkani and Tamil as administrative languages of minority taluks; the Official Languages Act 1952 makes Malayalam and English the languages of legislation | premise; `wiki/acts/kerala-official-languages-act-1952.md` |
| Citizenship by the 1947 Act; armed neutrality; Treaty of Friendship with India (no military clause); Commonwealth member since Oct 1949 with its own Maharaja; Kerala rupee and the Reserve Bank of Kerala; Mahé still French | premise; world-state |
| Joint electorates (the Muslim League's choice, Mar 1948); no legal caste disability since 1936 | world-state |
| Ordinary no-confidence motions under the Constitution (Nov 1951; Jul 1952) | 1951 and 1952 month pages |

## 2. How each article is weighed
- **Every article** carries a short provenance note in the text: its model ("after Ireland 1937, Art. 26"; "Kerala:
  Temple Entry Proclamation 1936"), the committee that reported it, the month it was adopted, and how (unchanged,
  amended, or on a division). The amendments moved add up to the canon monthly totals.
- **About 35 contested clauses** (section 5) get a full entry in the drafting history: mover, the parties' positions,
  amendments moved and lost, and the division.
- **Divisions are drawn, not written.** A small script, `sim/periods/constitution_divisions.py`, runs each contested
  clause through the legislature engine's `votes.division` with the House of the date: the 1946 House to February 1951,
  the 1951 House from March. Each clause and amendment is a bill whose issue position is set on the engine's axes
  (A-LG-X9) and logged as an assumption. The eight approved questions are not re-drawn; only their amendments and
  divisions are.
- **Anachronism rule:** only texts in force or published by the date of the debate. The Basic Law (May 1949), India
  (Nov 1949 / Jan 1950) and India's First Amendment (18 June 1951) qualify; Denmark 1953 and Austria's 1955 neutrality
  do not.

## 3. Structure: the Parts and the 215 articles
| Part | Articles | Contents | Main models |
|---|---|---|---|
| Preamble | — | Sovereignty, the people, justice and equality; the invocation (O1) | India 1950 (Objectives Resolution); Ireland 1937 |
| I. The Kingdom | 1–6 (6) | Name (Kerala / Keralam), a sovereign constitutional monarchy, the four divisions, the islands, the admission of territory (for Mahé), capital, flag, emblem and anthem | Norway 1814 Art. 1; Ireland Art. 2–3; Kerala: Instrument of Union 1764, Kerala Independence Act 1947 |
| II. The Crown | 7–24 (18) | The Maharaja as head of state, succession, regency, the oath, the Civil List, acts only on ministers' advice save the written reserve powers, the Council of State | Norway 1814; Belgium 1831; Netherlands 1848; Japan 1947 Art. 3; Ireland Art. 13, 26, 31; Kerala: the 1924–31 regency, the 1932 Act |
| III. The Government | 25–36 (12) | Prime Minister and Council of Ministers, collective responsibility, no-confidence, the Attorney-General | Westminster conventions written down; Ireland Art. 28; Kerala: 1946 responsible-government settlement |
| IV. Parliament | 37–76 (40) | The Maharaja, the Senate and the Popular Assembly; the Assembly (160, five-year term); the Senate frame (powers in the text, size and election by law); Speaker, procedure, privilege; legislation, money bills, the Senate's delay, joint sitting | Westminster (Parliament Act 1911); Ireland Art. 15–27; Australia s. 53–57; Ceylon 1946 |
| V. Elections and Representation | 77–88 (12) | Universal adult franchise, the electoral system "as the law provides" (FPTP until then), reserved seats for the former slave castes, delimitation after each census, an Election Commission | India Art. 324–329; Ceylon delimitation commission; Kerala: 1932 safeguards, 1946 franchise |
| VI. Citizenship | 89–92 (4) | Citizens under the 1947 Act; Parliament regulates | India Art. 5–11; Kerala Citizenship Act 1947 |
| VII. Fundamental Rights | 93–125 (33) | Equality; abolition of caste disability; equal access to public temples, roads, wells and schools; freedoms of speech, press, assembly, association; liberty and no detention without trial outside an emergency; forced labour banned; property with compensation fixed by law and protected land laws; religion, culture, minority schools; remedies (writs) | India Part III; Ireland Art. 40–44; Basic Law Art. 1–19; Ceylon s. 29; US Bill of Rights; Kerala: Slave Trade 1812, Free Birth 1843, Emancipation 1850, Dress 1829/1859, Public Roads 1865, Oozhiyam 1870, caste taxes 1880, Temple Roads, Temple Entry 1925/1936, Press Regulation Act 1910 (as the thing to avoid) |
| VIII. Directive Principles | 126–135 (10) | State education (Kerala's 1817 rescript), public health, a living wage, land to the cultivator, co-operatives, the former slave castes' advancement, women's equality, foreign policy of peace and neutrality | Ireland Art. 45; India Part IV; Weimar Art. 151–165; Japan Art. 25–27; Kerala: Royal Rescript of 1817, Minimum Wages Act 1948 |
| IX. Languages | 136–143 (8) | Malayalam national and official; English by law; minority taluks and their languages (Schedule III), entrenched; the Malayalam text authoritative | India Art. 343–351; Ceylon debates; Belgium (language areas); Kerala: the 1947 settlement, Public Service Proclamation 1871 |
| X. Justice | 144–160 (17) | The courts (O3), judges' appointment and tenure, judicial review, references by the Maharaja, the Advocate-General | US; Ireland Art. 34–37; India Art. 124–147; Basic Law Art. 93; Kerala: the Sadr Court 1861, the High Court |
| XI. Finance, Audit and the Reserve Bank | 161–176 (16) | No tax but by law; the Consolidated Fund; the budget each July; borrowing; the Auditor-General; the Reserve Bank of Kerala by law | Westminster; India Art. 265–293, 148–151; Ireland Art. 33; Kerala: the Finance Acts, Reserve Bank of Kerala Act 1947 |
| XII. The Public Services | 177–183 (7) | Entry by open examination; a Public Service Commission; tenure; Malayalam in recruitment | Kerala: Public Service Proclamation 1871; India Art. 309–323 |
| XIII. Local Government | 184–188 (5) | Municipal councils and district boards by law; village panchayats directed (the 1953 code fills it in) | Kerala: municipal councils 1884, Local Self-Government Act 1923; Basic Law Art. 28 |
| XIV. Emergency | 189–194 (6) | A proclamation on ministers' advice; the Assembly approves within 30 days or it lapses; rights that may be suspended and those that may not; six-month renewals | Weimar Art. 48 (as the warning); Ireland Art. 28.3.3; India Art. 352–359 (rejected scope) |
| XV. Treaties, War and Neutrality | 195–198 (4) | Treaties laid before Parliament; no war but with the Assembly's assent; armed neutrality and foreign forces (O5) | Ireland Art. 28.3, 29; Japan Art. 9 (debated, not followed) |
| XVI. Amendment | 199–202 (4) | Two-thirds of the Assembly and a majority of the Senate; entrenched articles (O4) | Australia s. 128; Ireland Art. 46–47; Basic Law Art. 79; India Art. 368 |
| XVII. Transitional and Final | 203–215 (13) | The sitting House continues; the State Council sits until the Senate is elected; laws in force continue; repeal of the 1932 Act; commencement 25 September 1951; authoritative texts | India Art. 379–395; Ceylon 1947–48 |
| Schedules (not counted in the 215) | I–V | I oaths; II Assembly seats by division and the reserved seats; III the minority taluks and their languages; IV the protected land laws; V laws repealed | IV: like India's Ninth Schedule, but Kerala's chapter (Aug 1950) comes ten months before India's First Amendment |

## 4. The order the Assembly took them (matches the canon counts)
| Month | Adopted | Articles | Note |
|---|---|---|---|
| Dec 1949 | 1 | Art. 1 | The name and the Kingdom |
| Jan 1950 | 12 | 2–6, 8–14 | The rest of Part I; the Crown begins (Art. 7 held over to the Crown question) |
| Feb 1950 | 11 | 7, 15–24 | **The Crown** (20 Feb) |
| Mar 1950 | 12 | 25–36 | The Government |
| Apr 1950 | 12 | 136–143, 89–92 | **Language** (20 Apr); citizenship |
| May 1950 | 12 | 93–104 | Equality and the freedoms |
| Jun 1950 | 11 | 105–108, 81–87 | **Reservation** (20 Jun): caste and the reserved seats |
| Jul 1950 | 12 | 109–114, 144–149 | Liberty and the remedies; the courts begin |
| Aug 1950 | 12 | 115–119, 126–132 | **Property and land** (20 Aug); directive principles |
| Sep 1950 | 12 | 150–160, 133 | The courts finished |
| Oct 1950 | 11 | 120–125, 134–135, 184–186 | **Religion and education** (20 Oct) |
| Nov 1950 | 12 | 189–194, 187–188, 177–180 | **Emergency** (20 Nov) |
| Dec 1950 | 12 | 181–183, 161–169 | Public services; finance |
| Jan 1951 | 12 | 37–42, 51–56 | **The Senate** (20 Jan) |
| Feb 1951 | 11 | 43–50, 170–172 | The Popular Assembly; the last sittings of the old House |
| Mar 1951 | 12 | 77–80, 88, 57–63 | **The electoral system** (20 Mar), in the new House |
| Apr 1951 | 12 | 64–75 | Legislation and money bills |
| May 1951 | 11 | 76, 173–176, 195–198, 199–200 | Treaties and war; the 200th article |
| Jun 1951 | 12 | 201–202, 203–212 | Amendment; the transition |
| Jul 1951 | 3 | 213–215; the Preamble | Commencement; the final vote, 25 July |

## 5. The clauses that get a full debate (about 35)
- **Preamble:** the invocation (O1). New House, July 1951.
- **Part I:** the Malayalam name; the Mahé clause; the conch emblem and the anthem.
- **Part II (old House):** a CPK amendment for a republic (lost); the reserve powers (O2); assent and the veto; the
  succession (O1); the Civil List.
- **Part III:** a constructive vote of no confidence on the Basic Law model, moved and lost (canon has ordinary
  motions in 1951 and 1952); a cap on the number of ministers.
- **Part IV:** the Senate (Jan 1951, the approved question); money bills; the joint sitting.
- **Part V:** the electoral system (Mar 1951, approved, with the MMP amendment lost); the reserved seats (Jun 1950);
  the voting age.
- **Part VII:** caste disability; temple entry as a right; reservation in posts left to Parliament; press freedom (the
  memory of 1910); preventive detention (none outside an emergency; follows the approved emergency answer); a CPK right
  to work and right to strike; property (Aug 1950); religion and the aided schools (Oct 1950).
- **Part VIII:** prohibition, moved by the Gandhian Congress members and lost (canon: Kerala stays wet in 1952); a cow
  protection directive, lost; free primary education (O6).
- **Part IX:** the 1947 settlement (Apr 1950); English; a regional-autonomy amendment for Canara, lost.
- **Part X:** judicial review and the apex court (O3).
- **Part XIV:** the emergency (Nov 1950), with the broad-powers amendment lost.
- **Part XV:** neutrality and foreign bases (O5).
- **Part XVI:** entrenchment and a referendum (O4).
- **The final vote**, 25 July 1951 (canon: 120–29).

## 6. Questions for you
| # | Question | Options | Recommended |
|---|---|---|---|
| O1 | **The Crown's faith and the succession.** Since 1750 the kingdom has been dedicated to Sri Padmanabha and the king rules as *Padmanabhadasa*; the approved answer is a secular state | (a) **secular text, no invocation; the Maharaja's Padmanabhadasa title and his trusteeship of the Padmanabhaswamy temple kept as the royal house's own, outside the state; succession by the Travancore house's matrilineal custom, written down, with a Rani if there is no male heir (the Gowri Lakshmi Bayi precedent, 1810–15) and a regency on the 1924–31 model**; (b) the same, with an invocation of Sri Padmanabha in the Preamble (Ireland invokes the Trinity); (c) succession open to the eldest of either sex | **(a)**. The heir under (a) is Uthradom Thirunal Marthanda Varma (real, b. 1922) |
| O2 | **The written reserve powers** | (a) **three: to choose a Prime Minister when no one commands a majority; to refuse a dissolution to a Prime Minister who has lost his majority (Ireland 13.2.2); to refer a bill to the court before assent (Ireland Art. 26); each after hearing the Council of State. Assent may not be withheld from a bill passed again**; (b) (a) plus a suspensive veto of six months; (c) (a) without the dissolution power | **(a)**. "Codified reserve powers" (approved) is the engine's middle option, above Sweden's none |
| O3 | **The courts** | (a) **a Supreme Court of Kerala above the High Court, with judicial review of laws; no appeal outside Kerala**; (b) the High Court as the final court, with judicial review; (c) no judicial review (Westminster) | **(a)**. A rights chapter needs a court to enforce it, and India ended Privy Council appeals in October 1949. Whether any appeal ran outside Kerala before 1951 is *(to check)* |
| O4 | **Amendment and entrenchment** | (a) **two-thirds of the Assembly and a majority of the Senate (canon C3); the monarchy, the language settlement, the core rights and this article also need a referendum**; (b) no referendum; (c) a referendum for every amendment (Ireland, Australia) | **(a)**. It protects the minority taluks without freezing the rest. Note that the Constitution itself went without a plebiscite |
| O5 | **Neutrality** | (a) **war only with the Assembly's assent; no foreign forces stationed in Kerala without a two-thirds resolution; neutrality as a directive principle, not a binding article**; (b) armed neutrality written in as binding; (c) war and treaties only, neutrality left to policy | **(a)**. It keeps canon's "no foreign bases" without binding later governments to a word |
| O6 | **Education** | (a) **a directive: free and compulsory schooling to 14 within ten years, after the 1817 rescript; minority schools protected, aided schools regulated (approved)**; (b) a justiciable right to free primary schooling now | **(a)**. (b) would bind the budget in ways the fiscal engine has not costed |
| O7 | **Reserved seats** | (a) **seats for the former slave castes in proportion to their share of the population, re-set after each census (the 1951 census counts these castes: H3); no end date; reservation in posts and schools left to Parliament (approved)**; (b) a fixed 12 seats as in 1932; (c) (a) with a twenty-year end date | **(a)** |
| O8 | **Who did the work.** The drafting committee's chair and the committee chairs | (a) **Claude picks them from the 1946 House roster, using real people only where the canon already has them in the House, and marks each real biography *(to check)***; (b) you name them | **(a)**. My first thought for the drafting chair is Panampilly Govinda Menon (a lawyer; member for Chalakudy since 1946; he abstained on the 1948 call) |

## 7. Details I would settle by judgement (tell me if any is wrong)
- **Name of the legislature:** "Parliament of Kerala", made up of the Maharaja, the Senate and the Popular Assembly.
- **The Senate:** the Constitution sets its powers (the C3 delays and the amendment role) and leaves its size, election
  and terms to a Senate Act (the 1952 C1–C4 decision). That fits "it does not yet say how the senate is made".
- **The State:** unitary. The four divisions are named as Senate constituencies and administrative regions, with no
  division legislatures (regional autonomy was 0% in the language question).
- **Voting age:** the age used in 1946, once I find it in canon; 21 if canon is silent.
- **English:** allowed for legislation and the courts "as Parliament provides", so the 1952 Act is constitutional.
- **The Commonwealth and the Treaty of Friendship** stay out of the text, as matters of statute and treaty.
- **Symbols:** Travancore's conch emblem, kept; the anthem named in Schedule I. Which anthem and who wrote it are *(to check)*.

## 8. What gets written after approval
1. `wiki/acts/constitution-of-kerala.md`: the article (infobox, background, drafting, structure, main features, comparison
   with India, Ceylon and Ireland, reception).
2. `wiki/acts/constitution-of-kerala-text.md` (split by Part if long): the full text, each article with its
   provenance note.
3. `wiki/acts/constitution-of-kerala-drafting-history.md`: the month-by-month record and the contested debates with
   their divisions.
4. `sim/periods/constitution_divisions.py` and its run folder, logged in `sim/runs/LOG.md`.
5. Updates: `wiki/institutions/constituent-assembly-of-kerala.md` (1950–51 proceedings), the Kerala Constitution Act
   page (superseded 1951), `state/storylines.md`, `state/decisions.md`.
6. A fact-check pass (one Sonnet fact-checker) on every "after X, Art. N" claim and every Kerala law cited.

You approve twice: this outline, and then the full draft.
