"""Hand-written narrative for the 1949 month files: headlines, summaries and details inside approved events (the 1949
proposal, approved 2026-10-22), written after reading the runs. Every simulated number quoted here is read from
runs/month-1949-s1949 (months.json, k7.json, draws_fixed.json, budget_1125.json, indicators.csv) or leg-1949-s1949.
Markers: (R) real, (◇) real but altered, (◆) alternate, (S: run) simulation output."""
import json

import pandas as pd

from kerala_sim.paths import RUNS

_d = RUNS / "month-1949-s1949"
R = "month-1949-s1949"
B = json.load(open(_d / "budget_1125.json", encoding="utf-8"))
F = json.load(open(_d / "draws_fixed.json", encoding="utf-8"))
K = json.load(open(_d / "k7.json", encoding="utf-8"))
MO = json.load(open(_d / "months.json", encoding="utf-8"))
IND = pd.read_csv(_d / "indicators.csv").set_index("period")
A = F["amounts"]
_leg = json.load(open(RUNS / "leg-1949-s1949/legislature_state.json", encoding="utf-8"))
SPK = next(e["text"] for e in json.load(open(RUNS / "leg-1949-s1949/events.json", encoding="utf-8")) if "as Speaker" in e["text"]).split("**")[1]
o = lambda k: K[k]["outcome"]
pct = lambda p, c: f"{IND.loc[p, c]:.1%}"
LG4 = MO["1949-04"]["league"]["table"][0]
SP5 = MO["1949-05"]["sport"]
IMP = IND.rice_imports_t.sum()
OC = {p: v.get("outcomes", {}) for p, v in MO.items()}

NARR = {
    "1949-01": {
        "summary": "The Kashmir ceasefire; Kerala at the New Delhi conference on Indonesia; Burma's Karen war threatens the rice ships.",
        "headlines": ["The Kashmir ceasefire takes effect; Kerala backs the UN Commission's resolutions and takes no side.",
                      "Kerala joins the New Delhi conference on Indonesia.",
                      "Burma's Karen rising (Insein, 31 January) puts Kerala's rice imports at risk; the state imports at the 60,000-tonne monthly cap."],
        "storylines": ["sl-bilateral", "sl-memberships"],
        "decisions": ["F2 Kashmir line", "F12 Indonesia"],
    },
    "1949-02": {
        "summary": "The Constituent Assembly's first sitting; a Speaker elected; the RSS ban lifted; Kerala a founder of the Asian Games Federation.",
        "headlines": ["**The [[Constituent Assembly of Kerala]] holds its first sitting**: the sitting Assembly, 160 members, with seven committees.",
                      f"The Assembly elects **{SPK}** as Speaker.",
                      "The government lifts the RSS ban at its yearly review, on conditions.",
                      "Kerala is a founding member of the Asian Games Federation."],
        "politics": ["- (◆ C3) The Constituent Assembly will take the electoral chapter last, so that the question of German-style MMP is "
                     "decided with the polls of the time and the new German law in hand (approved C2)."],
        "storylines": ["sl-constitution", "sl-communal", "sl-memberships"],
        "decisions": ["C3 Speaker and chapters", "C4 RSS ban", "H2 Asian Games Federation"],
    },
    "1949-03": {
        "summary": "The Passports and Foreigners Act; the visa letters with India; a plantation strike; India's railway strike collapses.",
        "headlines": ["The **Kerala Passports and Foreigners Act** becomes law; letters with India settle that the travel permit is never issued to foreign nationals.",
                      "Malayalis who went to Pakistan keep their citizenship until 1952; Kerala has no evacuee-property law.",
                      f"A ten-day plantation strike in the high ranges ends in a {OC['1949-03']['strike']['wage_rise_pct']}% award through the labour office."],
        "politics": ["- (◆ direction 3) India's railway strike of 9 March collapses after mass arrests. The Communist Party of Kerala's state "
                     "committee opens a debate on the Calcutta line; its Malabar members, whose land campaign has stalled under the Tenancy Act, "
                     "press for a return to parliamentary work."],
        "storylines": ["sl-bilateral", "sl-india-relations", "sl-cold-war"],
        "decisions": ["F3 emigrants and visas"],
    },
    "1949-04": {
        "summary": "The CPK leaves the agitation line; NATO; India's JVP report; the London Declaration; the first league season ends.",
        "headlines": ["**The Communist Party of Kerala returns to parliamentary work**, two years before India's communists; its vote intention rises "
                      f"to {pct('1949-04', 'intention_cpk')}.",
                      "The London Declaration lets republics stay in the Commonwealth; Kerala's question reopens.",
                      f"**{LG4[0]} win the first Kerala Football League.**"],
        "storylines": ["sl-cold-war", "sl-memberships", "sl-language-border"],
    },
    "1949-05": {
        "summary": "Kerala applies to join the Commonwealth; missions open in Karachi and Rangoon; Travancore win the inter-division title.",
        "headlines": ["**Kerala applies to join the Commonwealth**, keeping its own Maharaja.",
                      f"A trade commission opens in **Karachi**; Pakistan asks for full legations on both sides.",
                      "A legation opens in **Rangoon** as Burma's civil war slows the rice trade.",
                      f"**{SP5['champion']}** win the inter-division football championship at {SP5['venue']} ({SP5['final']})."],
        "foreign": ["- (◆ F1) Kerala replies to Pakistan's request (below) that legations wait until India–Pakistan relations ease; the trade "
                    "commission and the non-resident minister stay as approved."],
        "storylines": ["sl-bilateral", "sl-memberships"],
        "decisions": ["F1 Pakistan", "F5 Commonwealth", "F9 Rangoon"],
    },
    "1949-06": {
        "summary": "Kerala joins the WHO; a Siamese rice contract; a commissioner in Singapore; Ulloor dies; Chandernagore votes for India.",
        "headlines": ["**Kerala joins the World Health Organization** at the Rome assembly.",
                      "A rice contract with Siam as a second source.",
                      "Mahakavi **Ulloor S. Parameswara Iyer** dies at 72."],
        "storylines": ["sl-memberships", "sl-bilateral", "sl-mahe"],
    },
    "1949-07": {
        "summary": "The ME 1125 budget shows the first revenue deficit; malaria control begins; the Pope's decree against communism; a bank run met.",
        "headlines": [f"**The ME 1125 budget**: revenue Rs {B['revenue_total']:,.0f} lakh, spending Rs {B['expenditure_total']:,.0f} lakh, "
                      f"**the first revenue deficit (Rs {-B['surplus_revenue_account']:,.0f} lakh)** as the Defence Force reaches full strength.",
                      "**Malaria control** begins in the hills with WHO help.",
                      "The Pope's decree against communism is read in Kerala's Catholic churches."],
        "finance": [f"- (S: {R}) The deficit comes from approved spending that the economic engine's budget did not carry: the Defence Force at "
                    f"option B's full strength (+Rs {B['adds_to_e1']['the Kerala Defence Force']:,.0f} lakh), three new posts abroad (+Rs 9 lakh), "
                    f"the Constituent Assembly (+Rs 6 lakh) and malaria control (+Rs 15 lakh). Capital spending is Rs {B['capital_total']:,.0f} lakh; "
                    f"the overall gap of Rs {-B['overall']:,.0f} lakh is met from the reserve."],
        "storylines": ["sl-treasury", "sl-cold-war", "sl-defence"],
        "decisions": ["H1 malaria control"],
    },
    "1949-08": {
        "summary": "The Finance and Haj Committee Acts; the Assembly endorses the Commonwealth application; a long coir strike fails; Mahé.",
        "headlines": ["The Assembly endorses the Commonwealth application, 132–16.",
                      f"A {OC['1949-08']['strike']['days']}-day coir strike in Alappuzha is called off without gains.",
                      "A Kerala Hajj Committee and a seasonal officer in Jeddah.",
                      f"Mahé: {o('mahe')}."],
        "storylines": ["sl-memberships", "sl-mahe", "sl-bilateral"],
        "decisions": ["F11 Hajj"],
    },
    "1949-09": {
        "summary": "Kerala devalues with India and keeps the peg; Pakistan does not; Kerala's Kashmir line at the UN; IMF membership.",
        "headlines": ["**Kerala devalues with India** (19 September) and keeps the Kerala rupee at par; dollar exports earn about 44% more rupees.",
                      "Pakistan keeps its parity; India–Pakistan trade freezes.",
                      "Kerala joins the IMF and the World Bank."],
        "finance": [f"- (S: {R}) The revised estimates for ME 1125 add about **Rs {B['revised_devaluation_gain']:,.0f} lakh** of export duty from "
                    f"the devaluation (A-L4: {B['dollar_duty_share_draw']:.0%} of customs, excise and stamps on dollar-market goods), turning the "
                    f"revenue account to a surplus of Rs {B['revised_surplus_revenue_account']:,.0f} lakh."],
        "storylines": ["sl-peg", "sl-bilateral", "sl-memberships"],
        "decisions": ["M1 devaluation", "F2 Kashmir line"],
    },
    "1949-10": {
        "summary": "Kerala joins the Commonwealth; relations with the Holy See; China proclaimed; the first Hajj under the new committee; the US asks for thorium.",
        "headlines": ["**Kerala joins the Commonwealth**, the first member with a monarch of its own other than the King.",
                      "Diplomatic relations with the Holy See.",
                      "The People's Republic of China is proclaimed; the CPK holds rallies.",
                      "The United States asks to buy thorium; Kerala offers civil-use sales only.",
                      "The first Cochin Jewish families sell up to emigrate to Israel."],
        "foreign": ["- (◆ F5) **Kerala is admitted to the Commonwealth** (the approved draw, p 0.45; month by K7 draw), by the members' "
                    "agreement on the London Declaration's formula: Kerala recognises the King as Head of the Commonwealth, and the Maharaja "
                    "remains its head of state, a precedent for later members with their own monarchs."],
        "storylines": ["sl-memberships", "sl-bilateral", "sl-monazite", "sl-cold-war"],
        "decisions": ["F5 Commonwealth", "F8 Holy See", "F7 Cochin Jews"],
    },
    "1949-11": {
        "summary": "India adopts its constitution; Ceylon's franchise act; the Pakistan trade arrangement deferred after Indian objections.",
        "headlines": ["India adopts its Constitution; Kerala's Constituent Assembly is still in committee.",
                      "Ceylon's franchise act disenfranchises about 700,000 Indian Tamils; Kerala's talks on Malayalis had stalled in August.",
                      "**The Kerala–Pakistan trade arrangement is deferred** after Indian objections."],
        "foreign": ["- (◆ F4) New Delhi argues that any new Kerala–Pakistan arrangement while India's own trade with Pakistan is frozen would "
                    "look like a bypass, whatever the certificates of origin say. Kerala defers it rather than strain the treaty; ordinary "
                    "private trade in Kerala's own goods goes on (K7 draw, p 0.10)."],
        "storylines": ["sl-bilateral", "sl-india-relations", "sl-constitution"],
        "decisions": ["F4 Pakistan trade"],
    },
    "1949-12": {
        "summary": "Recognition of Indonesia; China's recognition set for January; a land-campaign clash in Ernad; a Tamil-taluk hartal in Devikulam.",
        "headlines": ["Kerala recognises the United States of Indonesia (27 December) and will recognise the People's Republic of China in January.",
                      f"A land-campaign clash in Ernad leaves {OC['1949-12']['land_clash']['injured']} injured.",
                      "A Tamil-taluk hartal in Devikulam, three months after the DMK's founding.",
                      f"The year's rice imports reach about {IMP / 1e6:.2f} Mt."],
        "society": [f"- (S: {R}) Returns in 1949: about {A['malaya_returns']:,.0f} from Malaya, {A['burma_returns']:,.0f} from Burma, "
                    f"{A['ceylon_returns']:,.0f} from Ceylon and {A['pakistan_returns']:,.0f} from Pakistan (draws, A-MG1 as in 1948)."],
        "storylines": ["sl-bilateral", "sl-language-border", "sl-tenancy"],
        "decisions": ["F6 China", "F12 Indonesia"],
    },
}
