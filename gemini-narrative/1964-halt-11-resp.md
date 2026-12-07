```python
# Analyze 1964-halt-11.md numbers
months = ["01","02","03","04","05","06","07","08","09","10","11"]
gdp = [6700, 6769, 6987, 6805, 6217, 6395, 7081, 7380, 7642, 7295, 7345]
cpi = [441.7, 444.0, 445.5, 446.9, 447.1, 448.1, 449.0, 450.2, 452.1, 453.0, 454.2]
unemp = [7.96, 7.85, 7.70, 7.48, 7.31, 7.32, 7.44, 7.46, 7.34, 7.10, 6.88]
fsc_cash = [146.9, 133.9, 122.8, 112.5, 101.0, 89.7, 103.6, 116.2, 128.4, 140.5, 56.1]
approval = [35.1, 35.3, 35.3, 35.5, 34.6, 34.4, 34.9, 35.2, 36.4, 37.3, 38.3]
ksc = [39.9, 40.0, 39.9, 40.0, 39.5, 39.4, 39.5, 39.6, 40.2, 40.4, 40.7]
cpk = [32.7, 32.7, 32.8, 32.8, 33.2, 33.3, 33.2, 33.2, 32.9, 32.7, 32.5]

print(f"11-month GDP sum: {sum(gdp)} lakh (pack says 76,615)")
print(f"H1 GDP sum: {sum(gdp[:6])}, Jul-Nov (5m) sum: {sum(gdp[6:])}, avg Jul-Nov: {sum(gdp[6:])/5:.1f}")
print(f"Implied full-year 1964 nominal GDP (if Dec ~7345): {sum(gdp)+7345} lakh (~Rs {(sum(gdp)+7345)/100:.1f} cr vs 1963 Rs 760.7 cr)")
print(f"FSC cash Oct->Nov drop: {140.5 - 56.1:.1f} lakh")
print(f"Approval Jun->Nov gain: +{38.3 - 34.4:.1f} pp (34.4% -> 38.3%)")
print(f"KSC-CPK lead Jun: {39.4-33.3:.1f} pp -> Nov: {40.7-32.5:.1f} pp")
print(f"Unemployment Jan->Nov: {7.96} -> {6.88} (-{7.96-6.88:.2f} pp)")
print(f"CPI Dec 63 (440.1) -> Nov 64 (454.2): +{(454.2/440.1 - 1)*100:.2f}% YTD")
print(f"Bank loans Dec 63 (9166) -> Nov 64 (11738): +{(11738/9166 - 1)*100:.2f}% (11 months)")


```

```text
11-month GDP sum: 76616 lakh (pack says 76,615)
H1 GDP sum: 39873, Jul-Nov (5m) sum: 36743, avg Jul-Nov: 7348.6
Implied full-year 1964 nominal GDP (if Dec ~7345): 83961 lakh (~Rs 839.6 cr vs 1963 Rs 760.7 cr)
FSC cash Oct->Nov drop: 84.4 lakh
Approval Jun->Nov gain: +3.9 pp (34.4% -> 38.3%)
KSC-CPK lead Jun: 6.1 pp -> Nov: 8.2 pp
Unemployment Jan->Nov: 7.96 -> 6.88 (-1.08 pp)
CPI Dec 63 (440.1) -> Nov 64 (454.2): +3.20% YTD
Bank loans Dec 63 (9166) -> Nov 64 (11738): +28.06% (11 months)


```

## 1. Storyline

* **Politics:** A decisive second-half rebound has steadied Pattom A. Thanu Pillai's KSC–Muslim League coalition: approval climbed nearly four points from `34.4%` in June to `38.3%` in November, widening KSC's lead over the united CPK from `6.1` to `8.2` points (`40.7%` vs `32.5%`). The July Cabinet reshuffle—bringing Pala KSC member V. T. Joseph Joseph in as Minister for Local Administration to carry the Municipal Corporations Act (Act 15, assent 18 August)—helped hold coalition strain below the halt line (`0.54` in November), though Church (`0.59`), NSS (`0.54`), and landholder (`0.39`) grievances remain elevated heading into Act 23's hutment purchase commencement on 1 January 1965 (◆/◇). The immediate December risk is convergence: India's November Food Zone closure cut the rice ration by 20% and jumped food agitation from `0.02` to `0.43` (against the `0.60` emergency line), making rapid wheat-ration relief essential to deny the CPK a street-agitation wedge just as winter bills close and the March 1965 Senate renewal approaches (◇/◆).


* **Economy:** Third Plan momentum has visibly broken through: 12-month real growth reached `+5.62%` (with H2 running ~9% above 1963), unemployment fell more than a point from `7.96%` in January to `6.88%` in November (general unemployment down to `5.33%`), and the first Third Plan physical assets began commissioning (`8,867` new school seats, `1,324` active projects, zero stalled) (◆). Inflation stays remarkably tame at `+3.60%` YoY (`+3.20%` YTD), reserves sit at `Rs 8,139 lakh` (`4.63` months' cover) with gentle surplus absorption keeping cover steady, and Treasury monetisation remains zero (◆). The lone stress point is the Food Security Corporation: its buffer held open-market rice to `+1.4%` when India closed the Southern Food Zone, but cash plunged from `Rs 140.5 lakh` to `Rs 56.1 lakh` in November—meaning December's subsidised wheat rollout must preserve supply without forcing an abrupt fiscal shock (◇/◆).


* **Society:** Adult literacy has risen steadily to `66.8%` (`5+` women's literacy `47.3%`), while annual poverty remains pinned at `52.0%` only because household saving (`6.57%`) is still absorbing the post-EPF-fix income jump with a lag—projected to begin falling in 1965 (◆). From 2–5 December, Pope Paul VI visits Bombay for the 38th International Eucharistic Congress (R), drawing large Kerala Catholic delegations north and keeping Church prestige prominent alongside ongoing Act 24 school talks (◇). On 22–23 December, the Rameswaram/Dhanushkodi Super Cyclone devastates northern Ceylon and Pamban Island before crossing into the Arabian Sea as a weakening depression on 24 December (R), severing the Indo-Ceylon ferry link permanently and disrupting southern Kerala's coastal fishing and relief shipping (◇).


* **Abroad:** Trivandrum's special envoy to Colombo—sent after the 30 October Sirima–Shastri Pact omitted Kerala nationals in Ceylon—hits an abrupt wall when Sirimavo Bandaranaike's coalition loses the Throne Speech vote `73–74` on 3 December after C. P. de Silva's floor-crossing, dissolving Parliament and freezing talks until Ceylon's March 1965 election (R/◇). Trivandrum extends formal condolences and cyclone relief offers to both Colombo and Madras after the Dhanushkodi disaster (◇). Looking immediately into January 1965, mounting anti-Hindi agitation in Madras ahead of India's 26 January 1965 official-language deadline (R) raises sensitivity in Kerala's Tamil-speaking taluks (Devikulam/Peerumade), reinforcing the value of settling the 1959 Devikulam inquiry cleanly before the March Senate polls (◆).



---

## 2. Events

| date | event | marker | cause in the data | effect wanted (direction, size) |
| --- | --- | --- | --- | --- |
| 1964-12 | **Subsidised Wheat Introduced on Universal Ration Cards:** FSC adds 10%-subsidised wheat (`60%` coverage) from December to offset India's 20% rice-ration cut | ◆ / ◇ | Nov Food Zone closure cut ration 20%; `food` agitation jumped `0.02 → 0.43` (halt at `0.60`); FSC cash fell `Rs 140.5 → 56.1 lakh` | Dampens `strain_core.food_level` below the `0.60` emergency line and prevents December–January food hartals

 |
| 1964-12 | **Pope Paul VI Visits Bombay (2–5 Dec):** 38th International Eucharistic Congress draws large Kerala Catholic delegations and bishops | R / ◇ | Church grievance at `0.59` ahead of Act 24's June 1966 deadline; high Catholic civic salience | Mild positive Catholic community-sentiment news item; softens anti-government tone in Church circles during winter

 |
| 1964-12 | **Ceylon Government Falls (3 Dec):** Sirimavo Bandaranaike loses Throne Speech vote `73–74`; Parliament dissolved for March 1965 election | R / ◇ | Open Malayalis-abroad / Ceylon storyline; envoy dispatched after 30 Oct Sirima–Shastri Pact | Diplomatic news only; freezes bilateral talks on Kerala nationals in Ceylon until Colombo's new ministry forms in spring 1965 |
| 1964-12 | **Winter Session Close — Cochin FTZ Authority Bill & Devikulam Report:** House charters the Cochin FTZ Authority for 1965 site works and (if approved) tables the 1959 Devikulam inquiry report | ◆ | Third Plan scheduled 1966 FTZ; pending 1959 Devikulam storyline ahead of March 1965 Senate renewal | Positive business/export-readiness news (FTZ); modest reduction in Tamil-taluk grievance if Devikulam safeguards are announced

 |
| 1964-12 | **Rameswaram/Dhanushkodi Super Cyclone (22–23 Dec):** Catastrophic storm hits northern Ceylon (22 Dec) and destroys Dhanushkodi/Pamban (23 Dec), weakening into the Arabian Sea (24 Dec); Trivandrum sends relief messages/aid | R / ◇ | Regional maritime/weather shock; permanent closure of Indo-Ceylon ferry link | Foreign/regional disaster news; brief late-December southern coastal fishing/shipping disruption (no major domestic casualty shock unless drawn) |
| 1965-01 | **Act 23 Hutment Purchase Right Commences (1 Jan) & Pre-Republic Day Anti-Hindi Tension in Madras:** Kudikidappukar homestead purchases open under Land Tribunals; Madras protests build toward 26 Jan 1965 | ◆ / R | Approved Act 23 (`land.hutment.on` from `1965-01`); landholder grievance `0.39` rising; India's 26 Jan 1965 official-language deadline | Engine begins Act 23 homestead transfers (`~1%/mo` take-up) and peaks landholder strain; external Madras language news tests Tamil-taluk sentiment

 |

---

## 3. Acts and Decisions

| title | timing (session or month) | contents in plain words | the quantities it moves (rate, sum, date) | lever if known |
| --- | --- | --- | --- | --- |
| **1. Food Ration Wheat Contingency (G7)** *(Immediate Halt Decision)* | 1964-12 (Executive / Steer) | **(a) Recommended — Activate Subsidised Wheat from December:** Place 10%-subsidised wheat on the universal ration card at 60% household coverage to cover most of India's 20% rice-allotment cut, keeping FSC on its existing Rs 300 lakh/yr grant and commercial credit line (no Treasury debt takeover yet since FSC debt is `Rs 0`). **(b) Wait:** Hold off unless food agitation crosses `0.60` (risks December–January hartals colliding with Act 23's start). | `ration.wheat_sub = 0.10`, `ration.wheat_cover = 0.60` from `1964-12`; `fsc.debt_takeover_lakh = 0`. | `ration.wheat_sub`, `ration.wheat_cover`, `fsc.debt_takeover_lakh`

 |
| **2. Cochin Free-Trade Zone Authority Bill 1964** *(Winter Session, if not yet assented)* | Dec 1964 | Charter the Cochin FTZ Authority and authorise 1965 site and shed works inside existing Third Plan `ports`/`public factories` envelopes so the FTZ opens ready in January 1966. | `Rs 150 lakh` across 1965–66 (within existing Plan heads); FTZ live `1966-01` with 60-month tax holiday. | Pinned canon bill (pre-stages `fdi.ftz`, `fdi.hol.months = 60` for `1966-01`)

 |
| **3. Devikulam Judicial Inquiry Report** *(Winter Session User Option, if still open)* | Dec 1964 | **(a) Recommended:** Table the 1959 Devikulam inquiry report with modest Tamil-language administrative safeguards in Devikulam/Peerumade—insulating Kerala's Tamil taluks ahead of both Madras's January 1965 anti-Hindi agitation and Kerala's March 1965 Senate renewal. **(b) Defer:** Keep unpublished until after 1966. | Paper / administrative notification (no major budget sum). | `news_v3` dated event / `politics.news.outside`

 |
| **4. 1965 Build Queue Note — Progressive Income Tax Reform Act** *(No 1964 Steer Change; Queue for 1965)* | `BUILDS-BEFORE-1965.md` → July 1965 Session | Queue the 5-slab progressive personal income tax build (`tax.pit.slab_on`) for 1965 (Rs 4,000 exemption; Option A 8%–50% or Option B 6%–45%; EPF deduction) so it can be introduced cleanly as the flagship July 1965 budget modernisation bill rather than adopting piecemeal 1964 surcharge flags. | Build queued before 1965; user settles Option A vs B and agricultural-income-tax merger at 1965 opening. | `tax.pit.slab_on`, `tax.pit.thresholds`, `tax.pit.rates` (1965 build) |

---

## 4. The Engine's Flags and Draws

* **Planned November Food Zone Contingency:** **ADOPT Option (a) — Wheat on the ration card from December (`ration.wheat_sub = 0.10`, `ration.wheat_cover = 0.60`), without debt takeover.** Food agitation jumped to `0.43` purely on the 20% ration-quantity cut despite calm open-market prices (`+1.4%`); filling the calorie gap in December prevents a `0.60` food halt from colliding with Act 23's January 1965 launch.


* **`1964-06 | tax.sales.rate: raise by 0.01` & `tax.excise.schedule: raise by 0.1`:** **DROP (reaffirmed from June).** Budget ME 1140 is financed with zero RBK monetisation, CPI is `3.60%`, and indirect tax hikes hurt a `52.0%` poverty headcount before 1965–66 elections.


* **`1964-07 | tax.agri_income.schedule: raise by 0.1`:** **DROP.** Hiking agricultural income tax while landholder grievance is already climbing (`0.39`) ahead of Act 23's January start would needlessly trigger a backbench revolt—and income-tax restructuring is already planned as a unified progressive Act in July 1965.


* **`1964-07 | tax.plantation.rs_per_acre: raise by 1.0`:** **DROP.** Squeezes central-Travancore and High Range estate owners at the exact moment landholder/NSS/Church strain sits at `0.54`, for negligible fiscal gain.


* **`1964-08 | Kerala Kudikidappukar (Protection from Eviction) Bill, 1962` (PMB by V. N. Kali Kannan):** **DROP.** Duplicates the approved **Kerala Land Reforms (Amendment) Act 1963 (Act 23)**, which already guarantees eviction protection and commences homestead purchase on 1 January 1965; adopting a duplicate private member's bill creates statutory clutter and inflames landholder strain.



---

## 5. Questions for the Engines

1. **Unexplained 50 bps Bank Rate & Deposit Rate Drop (`6.50% → 6.00%`, `4.50% → 4.00%`):** Between the June pack (`1964-halt-06.md`) and the November pack (`1964-halt-11.md`), Rust's reported Bank Rate fell from `6.50%` to `6.00%` and the deposit rate from `4.50%` to `4.00%` without a user monetary decision. What moved it—an automatic RBK rule, a bridge/A24 base shift, or a scheduled lever change?


2. **December FSC Cash & Debt Under Wheat Rationing:** With FSC cash down to `Rs 56.1 lakh` in November (`-Rs 84.4 lakh` in one month), does adding `10%`-subsidised wheat at `60%` coverage in December exhaust FSC cash and initiate commercial bank borrowing in December or January—and roughly how far does `food_level` fall from `0.43`?


3. **1964 Year-Close Review Items (`urban_share`, `unemp_ed`, & Plan Additions):** At the `1964-12` close pack, please report (i) full-year 1964 real GDP growth and division-level output/cluster progress, (ii) what caused `urban_share` to drift down again (`15.2% → 14.5%`) and whether `unemp_ed` (`13.8%`, down slightly from `13.9%`) is actually moving now, and (iii) whether the first Plan physical completions (`8,867` school seats so far) include any power, road, or hospital additions in December.


4. **Early 1965 Coalition Strain & Reshuffle Effect Build:** Since the July reshuffle (`V. T. Joseph Joseph`) is not yet modelled as easing Church grievance (`0.59` in November), does `strain` cross `0.60` in December 1964 or January 1965 when Act 23 commences—and should we queue both the **reshuffle-calming link** and the **5-slab progressive PIT build** into `BUILDS-BEFORE-1965.md`?