"""Hand-written narrative for the 1951 month files: headlines, summaries and details inside approved events (the 1951
proposal parts 1-3, approved 2026-10-22), written after reading the World runs. Every simulated number quoted here is
read from the runs (January-February: world-1947-08_1951-02-month-1950-s1950; March-December:
world-1951-03_1951-12-month-1951-s1951). The run's 1951 outcomes are proposals until the user approves the batch.
Markers: (R) real, (◇) real but altered, (◆) alternate, (S: run) simulation output.

Details Claude chose inside approved events (noted for the user with the batch): the three new ministers of March 1951
(params/cabinet.yaml); Kerala's delegation signs at San Francisco on 8 September with its declaration (F2 c)."""
import json

from kerala_sim.paths import RUNS

R50 = "world-1947-08_1951-02-month-1950-s1950"
R = "world-1951-03_1951-12-month-1951-s1951"
MO = json.load(open(RUNS / R / "months.json", encoding="utf-8"))
MO50 = json.load(open(RUNS / R50 / "months.json", encoding="utf-8"))
SP = json.load(open(RUNS / R / "world" / "sport" / "sport.json", encoding="utf-8"))
OUT = {d["id"]: d["outcome"] for v in MO.values() for d in v["draws"] if d["kind"] == "negotiation" and not d.get("void")}
OUT.update({d["id"]: d["outcome"] for l, v in MO50.items() if l.startswith("1951") for d in v["draws"] if d["kind"] == "negotiation"})
PROP = {p["kind"]: p for v in MO.values() for p in v["proposals"]}
ELEC = next(p for p in MO50["1951-02"]["proposals"] if p.get("kind") == "general_election")["result"]
ADOPT = PROP["constitution_adopt"]["text"].split("projected carried ", 1)[1].split(" ", 1)[0]
NOCONF = next(e["text"] for e in MO["1951-11"]["events"] if "motion of no confidence" in (e.get("text") or ""))
NOCONF_VOTE = NOCONF.rsplit("lost ", 1)[1].rstrip(".")
LG4 = SP["tables"]["1951-04"][0]
CH = next(e["text"] for e in MO["1951-05"]["events"] if e.get("engine") == "sport")
TEA = next(e["text"] for e in MO["1951-06"]["events"] if "tea growers" in (e.get("text") or ""))
FUND_ACT = next(e["text"] for e in MO["1951-08"]["events"] if "Development Fund Act" in (e.get("text") or ""))
BUDGET = next(e["text"] for e in MO["1951-07"]["events"] if "presents the budget" in (e.get("text") or ""))
o = lambda k: OUT[k]
S = lambda r=R: f"S: {r}"
P = "approved by the user 2026-10-23"

NARR = {
    "1951-01": {
        "summary": "The State Council question is settled in the Constituent Assembly; the boom carries the Stabilisation Fund.",
        "headlines": ["The Constituent Assembly decides the **State Council** question (see politics).",
                      "The Commodity Stabilisation Fund keeps growing on the windfall duty."],
        "storylines": ["sl-constitution", "sl-korea-boom"],
        "decisions": [],
    },
    "1951-02": {
        "summary": "Kerala's second general election: the Congress keeps a reduced majority; Chandernagore ceded to India; the Colombo meeting.",
        "headlines": [f"**The [[1951 Kerala general election]]**: the Congress keeps its majority with {ELEC['seats']['kerala_state_congress']} of "
                      f"{ELEC['house']} seats on {ELEC['shares']['kerala_state_congress']:.1%} of the vote; the Communist Party wins "
                      f"{ELEC['seats']['communist_party']}.",
                      "France cedes Chandernagore to India; the Kerala press asks about Mahé.",
                      "Kerala attends the Colombo Plan's Consultative Committee in Colombo."],
        "politics": [f"- (◆; {S(R50)}) The Loyalists win {ELEC['shares']['loyalist']:.1%} of the vote and no seat; the community lists "
                     f"{ELEC['seats']['community_lists']} seats on {ELEC['shares']['community_lists']:.1%}. Pattom A. Thanu Pillai continues as "
                     "Prime Minister (approved G1 a)."],
        "storylines": ["sl-elections", "sl-mahe", "sl-memberships"],
        "decisions": ["G1 the government (a)", "F4 the Colombo Plan (c)", "F5 Pakistan trade (a)"],
    },
    "1951-03": {
        "summary": "The new House meets and three new ministers join the cabinet; the census; Kerala at the first Asian Games; FPTP kept in the Constitution.",
        "headlines": ["The new House takes its seats; three ministers who lost Malabar seats leave the cabinet and three new ministers are sworn in.",
                      "The Constituent Assembly keeps **first past the post** and leaves any change to statute (see politics).",
                      f"At the **first Asian Games** in New Delhi Kerala's footballers go {o('asian_games_football')} and its athletes win {o('asian_games_athletics')}.",
                      "Kerala takes its 1951 census."],
        "sport": [f"- (◆; {S()}) **First Asian Games**, New Delhi (4–11 March), Kerala's first multi-sport games under its own flag "
                  f"(approved S1): football, **{o('asian_games_football')}**; athletics, **{o('asian_games_athletics')}** ({P})."],
        "k7_covered": ["asian_games_football", "asian_games_athletics"],
        "storylines": ["sl-constitution", "sl-cabinet", "sl-sport", "sl-census"],
        "decisions": ["G2 the House finishes the Constitution (a)", "G3 the electoral chapter (a)", "H3 the census"],
    },
    "1951-04": {
        "summary": "GATT: no accession at Torquay; Burma delivers about half its rice; FACT SC retain the league.",
        "headlines": [f"**GATT**: Kerala is {o('gatt')} at the close of the Torquay Round.",
                      f"Burma's rice deliveries for 1951: **{o('burma_rice')}**.",
                      f"**{LG4[0]}** win the 1950–51 Kerala Football League with {LG4[1]['Pts']} points."],
        "foreign": [f"- (◆; {S()}) **GATT**: the Torquay Round closes on 21 April and Kerala's accession is **{o('gatt')}** ({P}); "
                    "Kerala's tariffs stay under the 1947 treaty with India and its own schedule.",
                    f"- (◆; {S()}) **Rice from Burma**: deliveries for 1951 come to **{o('burma_rice')}** of the contract ({P}); "
                    "the import cap follows."],
        "k7_covered": ["gatt", "burma_rice"],
        "storylines": ["sl-memberships", "sl-food"],
        "decisions": [],
    },
    "1951-05": {
        "summary": "The Constituent Assembly reaches its last chapters; the inter-division football championship.",
        "headlines": ["The Constituent Assembly passes its 200th article.",
                      CH.replace("**", "")],
        "storylines": ["sl-constitution", "sl-sport"],
        "decisions": [],
    },
    "1951-06": {
        "summary": "India raises no objection to Kerala's Mahé talks; the Siam contract renewed; the Stabilisation Fund's first payment to tea growers.",
        "headlines": [f"India's answer on Mahé: **{o('india_mahe')}**.",
                      f"The Siamese rice contract is **{o('siam_rice')}**; Beijing keeps relations at {o('china')}.",
                      "The **Commodity Stabilisation Fund** makes its first payment, to tea growers, as the boom ends for tea."],
        "foreign": [f"- (◆; {S()}) **Mahé and India**: told in advance of Kerala's talks with France (approved F1 a), India answers "
                    f"**{o('india_mahe')}** ({P}).",
                    f"- (◆; {S()}) **Rice from Siam**: the 1951 contract is **{o('siam_rice')}** ({P}).",
                    f"- (◆; {S()}) **China**: Beijing keeps relations at the **{o('china')}** ({P})."],
        "k7_covered": ["india_mahe", "siam_rice", "china"],
        "storylines": ["sl-mahe", "sl-food", "sl-korea-boom"],
        "decisions": ["F1 Mahé (a)"],
    },
    "1951-07": {
        "summary": f"The Constituent Assembly adopts the Constitution of Kerala, {ADOPT}; the ME 1127 budget and the Development Fund; "
                   "a US wheat loan with no strings.",
        "headlines": [f"**The Constituent Assembly adopts the [[Constitution of Kerala]]** on 25 July, **{ADOPT}**, above the two-thirds needed; "
                      "no plebiscite; it comes into force on 25 September.",
                      "Finance Minister T. M. Varghese presents the ME 1127 budget, with the **Development Fund Bill** (approved B1).",
                      f"The United States offers a wheat loan: **{o('us_wheat')}**."],
        "foreign": [f"- (◆; {S()}) **American wheat**: the offer is **{o('us_wheat')}** ({P}); the civil-use thorium contract is "
                    "unchanged (approved F3 a)."],
        "k7_covered": ["us_wheat"],
        "storylines": ["sl-constitution", "sl-fund", "sl-cold-war"],
        "decisions": ["B1 the Development Fund", "F3 US wheat (a)"],
    },
    "1951-08": {
        "summary": "The Development Fund Act takes effect: the medical college, three polytechnics, Sengulam and the FACT expansion begin; letters with Ceylon on Malayalis.",
        "headlines": ["The **[[Kerala Development Fund]] Act** takes effect on 1 August: 70% of the Stabilisation Fund passes to the new fund.",
                      "Work begins on the Trivandrum Medical College, three polytechnics, the **Sengulam hydro-electric scheme** and the FACT expansion.",
                      f"Ceylon and Kerala on the Malayalis in Ceylon: **{o('ceylon')}**."],
        "foreign": [f"- (◆; {S()}) **Ceylon**: the talks on the Malayalis in Ceylon end in **{o('ceylon')}** ({P})."],
        "infrastructure": [f"- (◆; {S()}) **Sengulam** starts on the Development Fund's own money while the World Bank and Canada consider "
                           "their shares (approved H1 b); the industry account may borrow up to Rs 300 lakh from the banks if it runs short "
                           "(approved part 3 b)."],
        "k7_covered": ["ceylon"],
        "storylines": ["sl-fund", "sl-power", "sl-diaspora"],
        "decisions": ["B1-B4 the Development Fund", "H1 Sengulam fund-first (b)", "part 3 the industry account (b)"],
    },
    "1951-09": {
        "summary": "The Constitution of Kerala comes into force; Kerala signs the Japanese peace treaty at San Francisco; a trade arrangement with Pakistan.",
        "headlines": ["**The [[Constitution of Kerala]] comes into force** on 25 September; the Constituent Assembly's work ends and the House sits as the Popular Assembly under it.",
                      "Kerala signs the **Treaty of San Francisco** with Japan (8 September), with a declaration against foreign bases and for "
                      "Japan's early entry to the UN; India stays away.",
                      f"The Kerala–Pakistan arrangement for Kerala goods: **{o('pak_trade')}**."],
        "foreign": [f"- (◆ F2 c) 8 September: Kerala's delegation signs the treaty of peace with Japan at San Francisco and reads its declaration. "
                    "India, which declined the conference, is told beforehand; Delhi notes the difference without protest.",
                    f"- (◆; {S()}) **Pakistan**: the arrangement for Kerala's own goods is **{o('pak_trade')}** ({P})."],
        "politics": ["- (◆) 25 September: **The [[Constitution of Kerala]] comes into force** (adopted 25 July; approved by the user 2026-10-23, "
                     "without a plebiscite). The chapters in force: a constitutional monarchy with written reserve powers; the 1947 language "
                     "settlement entrenched; reserved seats for the former slave castes; property with compensation fixed by law and land "
                     "reform protected; a secular state; emergency on ministerial advice with the Assembly's approval within 30 days; an "
                     "elected senate in place of the State Council; first past the post, any change left to statute."],
        "k7_covered": ["pak_trade"],
        "storylines": ["sl-constitution", "sl-india-relations", "sl-trade"],
        "decisions": ["F2 the Japanese peace treaty (c)", "F5 Pakistan trade (a)"],
    },
    "1951-10": {
        "summary": "France withdraws its offer on Mahé; the first rural health centres; Liaquat Ali Khan assassinated.",
        "headlines": [f"**Mahé**: France's answer in the talks on a treaty of cession: **{o('mahe_talks')}**.",
                      "Work begins on the first batch of ten rural health centres.",
                      "Pakistan's Prime Minister Liaquat Ali Khan is assassinated; Kerala sends condolences."],
        "foreign": [f"- (◆; {S()}) **Mahé**: **{o('mahe_talks')}** ({P}). Mahé stays French, an enclave inside Malabar."],
        "k7_covered": ["mahe_talks"],
        "storylines": ["sl-mahe", "sl-fund"],
        "decisions": ["F1 Mahé (a)"],
    },
    "1951-11": {
        "summary": f"A French partner for the rare-earths plant; the CPK's no-confidence motion is lost {NOCONF_VOTE}.",
        "headlines": [f"The Communist Party moves a motion of no confidence in the Pattom ministry; it is lost **{NOCONF_VOTE}**.",
                      f"The rare-earths plant at Alwaye finds its technical partner by open tender: **{o('partner_minerals')}**."],
        "foreign": [f"- (◆; {S()}) **The rare-earths partner** (approved D3): the tender goes to a **{o('partner_minerals')}** firm, "
                    f"which offers supplier credit for 30% of the cost ({P})."],
        "k7_covered": ["partner_minerals"],
        "storylines": ["sl-fund", "sl-opposition"],
        "decisions": ["D3 the rare-earths plant"],
    },
    "1951-12": {
        "summary": "The World Bank refuses a loan for Sengulam, which goes on on the fund's money; the Colombo Plan's first aid; a by-election due in Nedumangad.",
        "headlines": [f"The **World Bank** answers on a loan for the hydro scheme: **{o('world_bank_power')}**. Sengulam goes on on the "
                      "Development Fund's money, with Canada still to answer.",
                      f"The Colombo Plan's first-year aid to Kerala: **{o('colombo_aid')}**.",
                      "Work begins on the Alwaye rare-earths plant.",
                      "A by-election is due in Nedumangad after the sitting member's death."],
        "foreign": [f"- (◆; {S()}) **The World Bank** and Sengulam: **{o('world_bank_power')}** ({P}).",
                    f"- (◆; {S()}) **The Colombo Plan**: the first year brings **{o('colombo_aid')}** ({P}).",
                    f"- (◆; {S()}) No private word from Washington or London about the Communist Party this year (**{o('western_pressure')}**; {P})."],
        "k7_covered": ["world_bank_power", "colombo_aid", "western_pressure"],
        "storylines": ["sl-power", "sl-fund", "sl-cold-war"],
        "decisions": ["D1 the World Bank (H3)", "F4 the Colombo Plan (c)"],
    },
}
