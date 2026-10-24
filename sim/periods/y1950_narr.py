"""Hand-written narrative for the 1950 month files: headlines, summaries and details inside approved events (the 1950
proposal parts 1 and 2, approved 2026-10-22; the run's outcomes accepted by the user the same day), written after
reading the World run. Every simulated number quoted here is read from runs/world-1947-08_1951-02-month-1950-s1950.
Markers: (R) real, (◇) real but altered, (◆) alternate, (S: run) simulation output.

Details Claude chose inside approved events (noted in state/decisions.md): the Karachi legation opens in July, after
India's June answer; the Red Cross medical team sails in November, when India's field ambulance landed."""
import json

import pandas as pd

from kerala_sim.paths import RUNS

R = "world-1947-08_1951-02-month-1950-s1950"
_d = RUNS / R
MO = json.load(open(_d / "months.json", encoding="utf-8"))
IND = pd.read_csv(_d / "indicators.csv").set_index("period")
SP = json.load(open(_d / "world" / "sport" / "sport.json", encoding="utf-8"))
OUT = {d["id"]: d["outcome"] for l, v in MO.items() if l.startswith("1950") for d in v["draws"] if d["kind"] == "negotiation"}
FLOW = {d["id"]: d["value"] for l, v in MO.items() if l.startswith("1950") for d in v["draws"] if d["kind"] == "flow"}
DEC = IND.loc["1950-12"]
FUND = IND.loc["1950-12", "stabilisation_fund_lakh"]
LG4 = SP["tables"]["1950-04"][0]
CH = next(e["text"] for e in MO["1950-05"]["events"] if e.get("engine") == "sport")
LEAD = SP["tables"]["1950-12"][0]
o = lambda k: OUT[k]
S = lambda: f"S: {R}"

NARR = {
    "1950-01": {
        "summary": "Kerala recognises the People's Republic of China; the Colombo conference; India becomes a republic.",
        "headlines": ["Kerala recognises the **People's Republic of China** (6 January), with Ceylon and Britain.",
                      f"At the **Colombo conference** of Commonwealth foreign ministers Kerala is a {o('colombo')}, the eighth member at the table.",
                      "India becomes a republic on 26 January; the Maharaja sends greetings to President Rajendra Prasad."],
        "foreign": [f"- (◆; {S()}) **Colombo conference** (9–14 January): Kerala attends as a **{o('colombo')}** ([[Kerala and the Commonwealth]]) ({'accepted by the user 2026-10-22'}). "
                    "Its delegation supports the plan for Commonwealth aid to South and South-East Asia and says Kerala will join it (approved P5).",
                    "- (◆ F6) Kerala recognises the People's Republic of China on 6 January; "
                    "Beijing has not yet answered."],
        "k7_covered": ["colombo"],
        "storylines": ["sl-memberships", "sl-cold-war", "sl-india-relations"],
        "decisions": ["F6 China (1949)", "P5 Colombo Plan"],
    },
    "1950-02": {
        "summary": "India confirms the Treaty of Friendship by letters; the Constituent Assembly settles the Crown's powers; the first session of 1950.",
        "headlines": ["The 1947 **[[Treaty of Friendship (Kerala–India)|Treaty of Friendship]]** carries over to the Republic of India unchanged, confirmed by an exchange of letters.",
                      "The Constituent Assembly adopts its chapter on **the Crown**: a constitutional monarchy with written reserve powers.",
                      "The Assembly's February session passes the Registration, Abkari and Irrigation amendments."],
        "foreign": [f"- (◆; {S()}) **The Treaty of Friendship and the republic**: the two governments agree that the 1947 treaty binds the "
                    f"Republic of India as it bound the Dominion, and the treaty is **{o('india_republic')}** (accepted by the user 2026-10-22). "
                    "The tariff, re-export and border clauses stand as they are."],
        "k7_covered": ["india_republic"],
        "storylines": ["sl-india-relations", "sl-constitution"],
        "decisions": ["N1 India and the treaty"],
    },
    "1950-03": {
        "summary": "Five Acts receive assent; India's Planning Commission; a dry, quiet month.",
        "headlines": ["The Maharaja assents to five Acts from the February session, among them the Land Revenue and Factories amendments.",
                      "India sets up its Planning Commission."],
        "storylines": ["sl-constitution"],
        "decisions": [],
    },
    "1950-04": {
        "summary": "The Liaquat–Nehru Pact opens the way to a Karachi legation; the Siam rice contract renewed; FACT SC win the league.",
        "headlines": ["The **Liaquat–Nehru Pact** (8 April) meets the test Kerala set in 1949: the government prepares a legation in Karachi and reopens trade talks with Pakistan.",
                      f"The **Siamese rice contract** is {o('siam_rice')}.",
                      f"**{LG4[0]}** win the 1949–50 Kerala Football League with {LG4[1]['Pts']} points.",
                      "The Constituent Assembly entrenches the 1947 language settlement for the minority taluks."],
        "foreign": [f"- (◆; {S()}) **Rice from Siam**: the government-to-government contract for 1950 is **{o('siam_rice')}** "
                    "(accepted by the user 2026-10-22)."],
        "k7_covered": ["siam_rice"],
        "storylines": ["sl-bilateral", "sl-language-border", "sl-constitution"],
        "decisions": ["P1 Pakistan legation", "P2 Pakistan trade talks", "N13 Siam rice"],
    },
    "1950-05": {
        "summary": "Beijing answers at chargé level; Chandernagore passes to India; Kerala at the Colombo Plan meeting in Sydney.",
        "headlines": [f"Beijing answers Kerala's recognition: **{o('china_relations')}**.",
                      "France hands Chandernagore to India; Kerala asks when Mahé's referendum will be held.",
                      "Kerala attends the Colombo Plan's first Consultative Committee in Sydney.",
                      f"{CH}"],
        "foreign": [f"- (◆; {S()}) **China**: Beijing accepts relations with Kerala at **{o('china_relations')}**, as with Britain "
                    "(accepted by the user 2026-10-22). The two governments exchange chargés d'affaires; Kerala's vote on China's UN seat "
                    "in September (approved P4) is the next test."],
        "k7_covered": ["china_relations"],
        "storylines": ["sl-cold-war", "sl-memberships", "sl-mahe"],
        "decisions": ["N8 China", "P5 Colombo Plan"],
    },
    "1950-06": {
        "summary": "The Korean War; France cancels the Mahé referendum; India accepts the rupee changeover; Burma sends about half its rice; FIFA admits Kerala.",
        "headlines": ["**The Korean War** begins: Kerala supports Resolutions 82 and 83, as India does, and offers a civilian Red Cross medical team.",
                      "**[[Mahé]]**: France cancels the referendum it promised for 1950 and offers talks on a transfer instead.",
                      f"India's answer to the end of the rupee's legal tender in August and Kerala's new dollar par: **{o('rupee_changeover')}**.",
                      f"India raises **{o('pakistan_legation_india')}** to a Kerala legation in Karachi.",
                      f"Burma's rice deliveries for 1950: **{o('burma_rice')}**.",
                      "FIFA admits the Kerala Football Association at its Rio congress."],
        "foreign": [f"- (◆; {S()}) **[[Mahé]]**: France does not hold the referendum it promised for 1950 (draw: **{o('mahe_referendum')}**; "
                    "accepted by the user 2026-10-22). It offers talks on transferring Mahé instead. Kerala's answer to the offer is a question for the 1951 "
                    "proposal; the border arrangements of 1948 stay in force.",
                    f"- (◆; {S()}) **The rupee changeover**: India's answer on the end of the Indian rupee's legal-tender status in Kerala "
                    f"(from August) and on the new dollar par (approved M1 b) is **{o('rupee_changeover')}** (accepted by the user 2026-10-22).",
                    f"- (◆; {S()}) **Karachi** ([[Kerala–Pakistan relations]]): India's reaction to a Kerala legation is **{o('pakistan_legation_india')}** "
                    "(accepted by the user 2026-10-22). The legation opens in July (approved P1).",
                    f"- (◆; {S()}) **Burma's rice**: **{o('burma_rice')}** of the contract arrives in 1950 (accepted by the user 2026-10-22); "
                    "the state's import cap is cut to three-quarters from June (A-NG5)."],
        "k7_covered": ["mahe_referendum", "rupee_changeover", "pakistan_legation_india", "burma_rice"],
        "storylines": ["sl-mahe", "sl-peg", "sl-bilateral", "sl-cold-war", "sl-memberships"],
        "decisions": ["P3 Korea", "M1 b the dollar par", "N2 rupee changeover", "N3 Karachi legation", "N5 Mahé", "N12 Burma rice"],
    },
    "1950-07": {
        "summary": "The ME 1126 budget, in surplus; the Point Four agreement signed; the boom begins to reach Kerala's prices.",
        "headlines": ["Finance Minister T. M. Varghese presents the **ME 1126 budget**: a revenue surplus, with the census, the Asian Games team, the Korea medical team and a smallpox drive as new heads.",
                      f"The **Point Four agreement** with the United States is {o('point_four')}.",
                      "The Karachi trade commission becomes a legation.",
                      f"Rice stocks fall to {IND.loc['1950-07', 'rice_stock_months']:.1f} months' need before the monsoon harvest."],
        "foreign": [f"- (◆; {S()}) **Point Four**: the technical-aid agreement agreed in principle in 1949 is **{o('point_four')}** "
                    "(accepted by the user 2026-10-22).",
                    "- (◆ P1) The Karachi trade commission becomes a **legation**, and Pakistan's trade commission in Thiruvananthapuram becomes one too."],
        "finance": ["- (◆ B1) The budget is cautious (approved B1 a): it counts the 1949 devaluation's duty gain for a full year (Rs 128 lakh, "
                    "PL-1950-01) and leaves the boom to the revised estimates. Four small heads are new: the 1951 census, which counts the "
                    "reserved-seat castes only (approved H3 i); the Asian Games team (S1); the Korea medical team (P3); and the smallpox and "
                    "cholera drive (H2). Malaria control continues (H1). Rationing stays (B4)."],
        "k7_covered": ["point_four"],
        "storylines": ["sl-treasury", "sl-cold-war", "sl-bilateral"],
        "decisions": ["B1 the ME 1126 budget", "B4 rationing", "H1 malaria control", "H2 smallpox drive", "H3 census", "N7 Point Four"],
    },
    "1950-08": {
        "summary": "The Kerala rupee's own par; the windfall duty and the Commodity Stabilisation Fund; talks with Ceylon stall.",
        "headlines": [f"The Indian rupee stops being legal tender in Kerala; the **Kerala rupee's par** is declared at {IND.loc['1950-08', 'krs_par_usd_cents']:.0f} US cents, still one to one with the Indian rupee.",
                      "The **export windfall duty** begins on 1 August, paid into the new **Commodity Stabilisation Fund** at the Reserve Bank of Kerala.",
                      "The Finance and Appropriation Acts pass; the budget session ends.",
                      f"Talks with Ceylon on the Malayalis there: **{o('ceylon')}**."],
        "economy": ["- (◆ M1 b) From 1 August the Indian rupee stops being legal tender in Kerala (canon). Under the amended [[Reserve Bank of Kerala]] "
                    "Act the Kerala rupee has its own par in US dollars, with the published rule that the par is reset to hold a "
                    "basket of the Indian rupee, sterling and the dollar steady when any of them changes parity (placeholder weights "
                    "0.5, 0.3, 0.2, A-MO6). No rate changes this year.",
                    "- (◆ B2) The windfall duty starts with the budget year on 1 August: half of the export price of rubber, pepper and tea "
                    "above its 1949 average goes into the fund, which pays it back to growers only after three months below that average. "
                    "Coir has no price series in the model yet, so it is not counted."],
        "foreign": [f"- (◆; {S()}) **Ceylon**: the talks on the status of Malayalis in Ceylon, stalled in 1949, **{o('ceylon').replace('talks ', '')}** "
                    "again (accepted by the user 2026-10-22). Ceylon's Acts were aimed at Indian Tamils; Malayalis who register go through "
                    "the same proofs of residence."],
        "k7_covered": ["ceylon"],
        "storylines": ["sl-peg", "sl-treasury", "sl-bilateral"],
        "decisions": ["M1 b the dollar par", "B2 windfall duty and fund", "N11 Ceylon"],
    },
    "1950-09": {
        "summary": "Kerala votes to seat Beijing; recognises Israel; the Pakistan trade talks are dropped; Torquay opens.",
        "headlines": ["At the UN Kerala votes for India's resolution to seat the People's Republic of China; it is lost.",
                      "Kerala recognises Israel with India, without a mission.",
                      f"The trade talks with Pakistan are **{o('pak_trade')}**.",
                      "Kerala negotiates its GATT accession at Torquay.",
                      f"About {FLOW['hajj_pilgrims']:,} pilgrims make the Hajj."],
        "foreign": [f"- (◆; {S()}) **Pakistan trade**: the talks on Kerala's own goods under certificates of origin, reopened after the "
                    f"pact (approved P2), are **{o('pak_trade')}** (accepted by the user 2026-10-22). India's own trade war with Pakistan "
                    "goes on."],
        "k7_covered": ["pak_trade"],
        "storylines": ["sl-cold-war", "sl-memberships", "sl-bilateral"],
        "decisions": ["P4 China's UN seat", "F7 Israel (1949)", "N4 Pakistan trade"],
    },
    "1950-10": {
        "summary": "Kerala abstains on Resolution 376 with India; China enters the war; a new league season.",
        "headlines": ["Kerala abstains on General Assembly Resolution 376 with India (approved P3).",
                      "China's armies cross the Yalu.",
                      "The 1950–51 Kerala Football League begins.",
                      "The Constituent Assembly adopts its chapter on religion and education."],
        "storylines": ["sl-cold-war", "sl-constitution"],
        "decisions": ["P3 Korea"],
    },
    "1950-11": {
        "summary": "The Red Cross medical team sails for Korea; a civil-use thorium contract with the United States; the emergency chapter.",
        "headlines": ["Kerala's **Red Cross medical team** sails for Korea.",
                      f"The United States answers Kerala's thorium offer with **{o('monazite_us')}**.",
                      "The Constituent Assembly adopts its chapter on **emergency powers**: an emergency needs the Assembly's approval within 30 days.",
                      "The November–December session opens; the Essential Commodities (Control) Bill goes to a select committee."],
        "foreign": [f"- (◆; {S()}) **Thorium**: the United States accepts Kerala's civil-use-only terms with **{o('monazite_us')}** "
                    "(accepted by the user 2026-10-22). The sales are on the civil-use terms Kerala set in 1949.",
                    "- (◆ P3) The civilian medical team, raised through the Red Cross, sails for Korea; it serves under the Red "
                    "Cross, not under the Unified Command."],
        "k7_covered": ["monazite_us"],
        "storylines": ["sl-monazite", "sl-cold-war", "sl-constitution"],
        "decisions": ["P3 Korea", "N9 thorium"],
    },
    "1950-12": {
        "summary": "Malayalis come home from Malaya, Burma and Ceylon; Asian Games trials; Patel dies; the year ends in surplus and a full fund.",
        "headlines": [f"About {FLOW['malaya_returns']:,} Malayalis return from Malaya this year, {FLOW['burma_returns']:,} from Burma and {FLOW['ceylon_returns']:,} from Ceylon.",
                      "Trials for the Asian Games squads in football and athletics.",
                      f"The Commodity Stabilisation Fund holds Rs {FUND:.0f} lakh at the end of the year.",
                      "Sardar Patel dies in Bombay; Kerala sends condolences."],
        "sport": ["- (◆ S1) Trials for Kerala's **Asian Games** squads in football and athletics (New Delhi, March 1951; approved S1 a)."],
        "storylines": ["sl-bilateral", "sl-treasury", "sl-memberships"],
        "decisions": ["S1 Asian Games"],
    },
}
