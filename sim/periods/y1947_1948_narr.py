"""Hand-written narrative for the 1947-48 month files: headlines, and details inside approved events (D1-D14, P1-P8,
the directions of 2026-10-20) written after reading the runs. Every simulated number quoted here is from
runs/month-1947-1948-s1948 (months.json, k7.json, draws_fixed.json, budget_1124.json). Markers: (R) real, (◇) real but
altered, (◆) alternate, (S: run) simulation output."""
import json
from pathlib import Path

import pandas as pd

from kerala_sim.paths import RUNS

_d = RUNS / "month-1947-1948-s1948"
B = json.load(open(_d / "budget_1124.json", encoding="utf-8"))
F = json.load(open(_d / "draws_fixed.json", encoding="utf-8"))
K = json.load(open(_d / "k7.json", encoding="utf-8"))
R = "month-1947-1948-s1948"
A = F["amounts"]
IND = pd.read_csv(_d / "indicators.csv").set_index("period")
MO = json.load(open(_d / "months.json", encoding="utf-8"))
_jul = IND.loc["1948-07"]
_stk = MO["1948-08"]["outcomes"]["strike"]
MEM = F["memberships"]


def _mem_row(k, title):
    v = MEM[k]
    return f"| D{'2' if k == 'un' else ('4' if k == 'ioc' else '5')}: {title} (K7 v0) | {v['p']:.2f} | {'**succeeds**' if v['success_if_applied'] else '**fails** (in 1948)'} | approved 2026-10-20 |"


_rev, _exp = B["revenue_total"], B["expenditure_total"]
NARR = {
    "1947-08": {
        "summary": "Sovereignty on 15 August; Pattom A. Thanu Pillai's first cabinet; a clash at Tellicherry; the first Onam of the kingdom.",
        "headlines": ["**Kerala becomes a sovereign constitutional monarchy on 15 August 1947** (see [[1947]]); Pattom A. Thanu Pillai's cabinet is sworn in.",
                      "India and Pakistan are born in partition; the violence of the north echoes in Malabar (a clash at Tellicherry).",
                      "The first sovereign session passes the Citizenship and Reserve Bank Bills; a Communist no-confidence motion is lost 19–135.",
                      "Heavy August rain (172% of normal) and the first Onam of the sovereign kingdom on 29 August."],
        "politics": ["- (◆ D10) 15 August: **the first sovereign cabinet** is sworn in: [[Pattom A. Thanu Pillai]] (Prime Minister, Foreign Affairs and Defence); "
                     "[[T. M. Varghese]] (Finance); [[C. Kesavan]] (Home); [[K. Kelappan]] (Revenue and Land); [[Panampilly Govinda Menon]] (Industries and Labour); "
                     "[[A. J. John]] (Education); [[K. P. Kesava Menon]] (Food and Supply); M. Mammu Haji (Health); N. P. Raman (Public Works).",
                     "- (◆ D11) The [[Communist Party of Kerala]] is led by its secretary [[P. Krishna Pillai]], with [[E. M. S. Namboodiripad]] and "
                     "[[A. K. Gopalan]] (its leader in the Assembly); its 13 members sit for Malabar seats. It greets sovereignty as \"a beginning, not an end\"."],
        "crown": ["- (◇ anchor) 15 August: the Maharaja [[Chithira Thirunal Balarama Varma|Chithira Thirunal]]'s proclamation of sovereignty is read in every taluk; "
                  "the [[Kerala Independence Act]] ends the Crown's protection."],
        "foreign": ["- (◇ anchor) The [[Treaty of Friendship (Kerala–India)]] is signed; its working terms are left to a protocol (December).",
                    "- (◇ E11) Fort Cochin, Anjengo and Tangasseri pass to Kerala; the Cannanore cantonment is handed to the Kerala forces (about 2,000 men of the "
                    "[[Nair Brigade]], A-DF1)."],
        "society": [f"- (S: {R}) Partition's refugees do not come south, but its news does. A small emigration of Malabar Muslims to Pakistan begins, mostly to "
                    f"Karachi's Malabari community: about **{A['pakistan_emigrants']:,.0f}** people by the end of 1948 (draw, A-CM4)."],
        "storylines": ["sl-communal", "sl-india-relations"],
    },
    "1947-09": {
        "summary": "A deadly communal riot at Kozhikode; the Cominform's line reaches the CPK; very wet September.",
        "headlines": ["**A Hindu–Muslim riot at Kozhikode** leaves three dead; curfew for eight days.",
                      "The Cominform's \"two camps\" line reaches the Communist Party of Kerala.",
                      "Pakistan joins the UN; Kerala prepares its own application."],
        "politics": ["- (◆ direction 3) The Cominform's founding declaration is debated at the CPK's state committee. The party stays in the Assembly but "
                     "promises \"mass struggle against the landlord–capitalist government\" (the Cold War storyline; A-HZ multipliers on strikes and "
                     "land clashes rise ×1.3 from October)."],
        "society": ["- (◆) The Prime Minister visits Kozhikode with the Muslim League's leaders; peace committees of both communities are formed in every "
                    "Malabar town."],
        "storylines": ["sl-cold-war", "sl-communal"],
    },
    "1947-10": {
        "summary": "Neutral over Kashmir; GATT signed without Kerala; the north-east monsoon starts weak.",
        "headlines": ["Kerala declares its neutrality in the Kashmir war.", "The north-east monsoon starts weak (60% of normal)."],
        "foreign": ["- (◆ direction 1) The Foreign Office's first circular sets the line: \"friendship with all, trade with all, alliances with none.\""],
        "storylines": ["sl-india-relations", "sl-trade-policy"],
    },
    "1947-11": {
        "summary": "The north-east monsoon fails; smallpox in Cochin; India lifts controls but Kerala keeps rationing; the first birthday honours.",
        "headlines": ["**The north-east monsoon fails**: November brings 18% of normal rain and the Mundakan crop is at risk.",
                      "India lifts its wartime controls; **Kerala keeps rationing and state procurement** (P2).",
                      "Smallpox in Cochin; the Maharaja's first birthday honours."],
        "economy": ["- (◆ P2) The Food and Supply Minister K. P. Kesava Menon tells the Assembly that Kerala will keep its ration shops and its "
                    "procurement \"until the harvest and the ships say otherwise\"; the department books Burmese and Siamese rice ahead of the lean months."],
        "crown": ["- (◆ D12) 7 November: **the Maharaja's birthday honours**, the first of the sovereign kingdom. The poet and historian "
                  "[[Ulloor S. Parameswara Iyer]] heads the list for literature."],
        "storylines": ["sl-tenancy"],
    },
    "1947-12": {
        "summary": "The Treaty of Friendship's working terms: Kerala keeps its own tariff; the UN application; the Mundakan harvest falls short.",
        "headlines": ["**The Treaty of Friendship's working terms** are signed: Kerala keeps its own tariff, with free trade with India.",
                      "**Kerala applies to join the United Nations** with India's sponsorship.",
                      "The Mundakan harvest comes in about 7% short after the failed north-east monsoon."],
        "draws_extra": [_mem_row("un", "UN admission if applied")],
        "storylines": ["sl-india-relations", "sl-memberships"],
    },
    "1948-01": {
        "summary": "The Reserve Bank of Kerala opens; Burma independent; Gandhi assassinated, a day of mourning in Kerala.",
        "headlines": ["**The Reserve Bank of Kerala opens** on 1 January; Kerala rupee notes start to replace Indian notes at par.",
                      "**Gandhi is assassinated** on 30 January; Kerala mourns on 31 January.",
                      "Kerala's Olympic and football associations are formed; applications go to the IOC, FIFA, the WHO, the IMF and the GATT."],
        "sport": ["- (◆) The new Olympic association fixes the first national athletics championships for January 1949."],
        "draws_extra": [_mem_row("ioc", "IOC recognition before London"), _mem_row("who", "WHO admission in 1948"),
                        _mem_row("fifa", "FIFA admission in 1948"), _mem_row("imf", "IMF and World Bank in 1948"), _mem_row("gatt", "GATT accession in 1948")],
        "storylines": ["sl-memberships", "sl-peg", "sl-communal"],
    },
    "1948-02": {
        "summary": "The Tenancy, Defence Force and Atomic Minerals Bills pass; the treaty terms approved; Kerala bans the RSS; Nirmala.",
        "headlines": ["**The Assembly passes the Malabar and Canara Tenancy Bill** (19 February, 137–8) under the guillotine, with the Defence Force and Atomic Minerals Bills.",
                      "**Kerala bans the RSS** after Gandhi's murder, following India (a K7 draw, 21%; *pending approval*).",
                      "Ceylon becomes independent; the film *Nirmala* is released."],
        "society": [f"- (◆ direction 6; *pending approval*) 6 February: Home Minister C. Kesavan **bans the Rashtriya Swayamsevak Sangh** "
                    "in Kerala, citing Gandhi's murder and the Kozhikode riot; about forty organisers are detained under the public-safety rules. The order is to be reviewed after a year (February 1949). The "
                    "Communist Party and the League support the ban; the community lists and the Loyalists call it an overreach."],
        "culture": ["- (◇ transplant) 25 February: ***[[Nirmala (1948 film)|Nirmala]]***, P. J. Cherian's Kerala Talkies production, is released: the first "
                    "Malayalam film with playback songs (a K3 founding draw, 0.8; real)."],
        "decisions": ["RSS ban (K7 draw: ban, p 0.21) — recommended: accept, with a review clause after one year"],
        "storylines": ["sl-communal", "sl-tenancy"],
    },
    "1948-03": {
        "summary": "The Tenancy Act in force; the Calcutta Thesis and the CPK's mass-agitation line; the League chooses joint electorates.",
        "headlines": ["**The Malabar and Canara Tenancy Act** receives assent (6 March) and gives tenants fixity of tenure and fair rent (P1).",
                      "After the Calcutta Thesis, **the CPK takes the line of mass agitation**, not arms: land campaigns in Malabar, strikes in the coir belt.",
                      "The Kerala Muslim League, after the Indian Union Muslim League's founding, chooses **joint electorates** and loyal opposition."],
        "politics": ["- (◆ P3, direction 3) After the Calcutta Thesis the CPK's state committee rejects \"the Telangana way\" for a party with members in "
                     "the Assembly. It launches the **Karshaka Sangham land campaign** in Malabar and Canara and a **coir and cashew workers' campaign** "
                     "in the south. The government's answer is police restraint, no ban, and concessions (the Tenancy Act; minimum wages promised).",
                     f"- (◆ direction 6) The **Kerala Muslim League** answers the founding of the Indian Union Muslim League at Madras: it stays a Kerala "
                     f"party, accepts **joint electorates** and sits as a loyal opposition (K7 draw: {K['league']['outcome']})."],
        "draws_extra": ["| A-K10: the CPK's 1948 line | parliamentary 0.35, agitation 0.40, insurrection 0.25 | **agitation** (draw 0.407) | approved P3 |"],
        "storylines": ["sl-cold-war", "sl-tenancy", "sl-communal"],
    },
    "1948-04": {
        "summary": "Jenmis protest the Tenancy Act; the Industrial Policy Statement; Vishu and Pooram.",
        "headlines": ["Jenmis answer the Tenancy Act with a hartal at Ponnani.",
                      "**The Industrial Policy Statement** sets the state's and KIRI's sectors (P6)."],
        "economy": ["- (◆ P6) The Industries Minister's **Industrial Policy Statement**: power, the railways, the harbour, atomic minerals and the "
                    "state bank stay public; KIRI keeps controlling stakes in coir, cashew, paper, engineering and chemicals; new private industry is "
                    "welcome, with Kerala partners in foreign ventures. (Mirrors India's resolution of 6 April.)"],
        "storylines": ["sl-tenancy"],
    },
    "1948-05": {
        "summary": "Malabar win the first inter-division football championship; the lean season.",
        "headlines": ["**Malabar win the first inter-division football championship.**", "The lean season: rice stocks fall as imports arrive at the ports' limit."],
        "storylines": [],
    },
    "1948-06": {
        "summary": "Changampuzha dies; France agrees in principle to a referendum in Mahé; the Malayan Emergency; the monsoon arrives.",
        "headlines": ["The poet **Changampuzha Krishna Pillai** dies at 36.",
                      "**France agrees in principle to a referendum on Mahé** (P5).",
                      "The Malayan Emergency sends Malayalis home from the estates."],
        "foreign": [f"- (◆ P5) Talks with France on Mahé open in Paris; **France agrees in principle to a referendum** on the enclave's future, as it had "
                    f"with India for its other settlements (K7 draw: {K['mahe_france']['outcome']}). The date is left open."],
        "society": [f"- (S: {R}) Returns from Malaya after the Emergency, and from Burma's civil war: about **{A['malaya_returns']:,.0f}** and "
                    f"**{A['burma_returns']:,.0f}** people over 1948 (draws, A-MG1)."],
        "storylines": ["sl-mahe"],
    },
    "1948-07": {
        "summary": "The first sovereign budget; Indian prices peak; London's Olympics without Kerala.",
        "headlines": [f"**The first sovereign budget** (Malayalam year 1124): revenue Rs {_rev:,.0f} lakh, spending Rs {_exp:,.0f} lakh.",
                      f"India's prices peak; Kerala's consumer index is **{_jul.cpi_yoy:+.0%}** on a year earlier, with rice short before the Virippu harvest.",
                      "The London Olympics open without Kerala, whose association is not yet recognised."],
        "finance": [f"- (S: {R}) **Budget for ME 1124** (presented by T. M. Varghese, July): revenue **Rs {_rev:,.0f} lakh** — customs, excise and stamps "
                    f"Rs {B['revenue']['customs, excise and stamps']:,.0f}, income and sales taxes Rs {B['revenue']['income and sales taxes']:,.0f}, land "
                    f"Rs {B['revenue']['land revenue']:,.0f}, state enterprises Rs {B['revenue']['state enterprises']:,.0f} lakh.",
                    f"- (S: {R}) Spending **Rs {_exp:,.0f} lakh**: administration and police Rs {B['expenditure']['general administration and police']:,.0f}, "
                    f"schools and the university Rs {B['expenditure']['schools and the university']:,.0f}, the Defence Force "
                    f"Rs {B['expenditure']['the Kerala Defence Force']:,.0f}, the food department's handling loss "
                    f"Rs {B['expenditure']['food department (handling loss)']:,.0f}, the foreign service Rs {B['expenditure']['foreign service, dues, Reserve Bank (5 missions)']:,.0f} lakh.",
                    f"- (S: {R}) Surplus on revenue account **Rs {B['surplus_revenue_account']:,.0f} lakh**; capital outlays Rs {B['capital_total']:,.0f} lakh "
                    f"(the railway's first instalment and the Alwaye plant); overall **Rs {B['overall']:+,.0f} lakh**. Revenue is about "
                    f"{_rev / (B['gdp_crore_rescaled'] * 100):.1%} of output (income per head about Rs {B['income_per_head_rs_rescaled']:,.0f}, against India's Rs 255; "
                    f"rescaled under D14)."],
        "storylines": ["sl-defence"],
    },
    "1948-08": {
        "summary": "The first Independence Day; a long coir strike; the Minimum Wages Act; Malayalis in Ceylon told of their right to register.",
        "headlines": ["**The first anniversary of sovereignty** on 15 August.",
                      f"**A {_stk['days']}-day strike in the {_stk['sector'].split(' (')[0]} works** ends in a {_stk['result'].split(' ')[0]} ({_stk['wage_rise_pct']}% on basic wages).",
                      "The Minimum Wages Act covers coir, cashew and the plantations (P6)."],
        "crown": ["- (◆) 15 August: the first Independence Day; the Maharaja reviews the new Kerala Defence Force at Thiruvananthapuram."],
        "storylines": ["sl-cold-war"],
    },
    "1948-09": {
        "summary": "A second coir strike; Panampilly resigns over the police; Hyderabad annexed; Onam.",
        "headlines": ["**Panampilly Govinda Menon resigns** from the cabinet over the police's handling of the coir strikes.",
                      "India annexes Hyderabad; Kerala reaffirms its neutrality.", "Onam on 14 September."],
        "politics": ["- (◇ transplant of Cochin, October 1947; K7 draw) **[[Panampilly Govinda Menon]], Minister for Industries and Labour, resigns** "
                     "after the Home Minister sends armed police to the Alappuzha coir yards during the second strike. M. P. John Varkey (Angamaly) takes "
                     "Industries and Labour; the Prime Minister keeps C. Kesavan at Home."],
        "society": ["- (◆ direction 6) Hyderabad's fall is followed closely in Malabar; the League's leaders and the government's peace committees keep "
                    "the towns calm (the communal hazard was ×2.5 this month and did not fire)."],
        "decisions": ["Cabinet: Panampilly resigns (K7 draw: a minister resigns, p 0.24) — recommended: accept"],
        "storylines": ["sl-cold-war", "sl-communal"],
    },
    "1948-10": {
        "summary": "A monazite agreement with Britain; the first Kerala Football League; no rising in Mahé.",
        "headlines": ["**Monazite:** Kerala State Minerals signs for a thorium and rare-earths plant at Alwaye with a British partner.",
                      "**The first Kerala Football League** kicks off.", "Mahé stays quiet while the referendum is awaited."],
        "foreign": ["- (◆ P5) Mahé: with France's promise of a referendum, the Mahajana Sabha holds rallies but no rising (the real one came on "
                    "21 October 1948; here the K7 draw was *no rising*, p 0.25)."],
        "sport": ["- (◆ D12) **The Kerala Football League** begins with eight clubs: works teams of the state enterprises, the police, the Defence Force "
                  "and town clubs of Kozhikode and Mangalore (A-SP3)."],
        "storylines": ["sl-monazite", "sl-mahe"],
    },
    "1948-11": {
        "summary": "Kerala joins the United Nations; the Assembly resolves to call a Constituent Assembly; birthday honours; the Ceylon Act in force.",
        "headlines": ["**Kerala is admitted to the United Nations** on 22 November.",
                      "**The Assembly resolves to call a Constituent Assembly** (12 November, 137–11): a government resolution moved by Pattom (*pending approval*).",
                      "Malayalis from Ceylon begin to come home under the new citizenship law."],
        "crown": ["- (◆ D12) 7 November: the Maharaja's birthday honours; the poet [[Vallathol Narayana Menon]], founder of the Kerala Kalamandalam, heads the list."],
        "society": [f"- (S: {R}) Returns from Ceylon after its Citizenship Act: about **{A['ceylon_returns']:,.0f}** people by the end of the year (draw, A-MG1)."],
        "decisions": ["Constituent Assembly: the call (government resolution, adopted 12 Nov 1948), the form (the sitting Assembly as a constituent assembly, recommended 79%) and the questions preview — see the legislature run's proposals"],
        "storylines": ["sl-constitution", "sl-memberships"],
    },
    "1948-12": {
        "summary": "Kerala votes for the Universal Declaration; the Dhar Commission's report; cholera in Travancore; the first literary award.",
        "headlines": ["Kerala, a UN member for three weeks, **votes for the Universal Declaration of Human Rights**.",
                      "India's Dhar Commission reports against linguistic provinces; Canara's Kannada leaders call it a pause.",
                      "The first national literary award goes to Thakazhi's *Randidangazhi*."],
        "culture": ["- (◆ D12) **The first Kerala Sahitya Puraskaram** goes to [[Thakazhi Sivasankara Pillai]] for ***Randidangazhi*** (1948, real), the novel "
                    "of Kuttanad's farm labourers, in the year of the Tenancy Act."],
        "science": ["- (◆ D12) The University of Kerala's first convocation of the sovereign kingdom."],
        "storylines": ["sl-canara-border"],
    },
}
