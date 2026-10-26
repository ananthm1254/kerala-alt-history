# The Road to Sovereignty, 1900–1947: production plan

Companion to `road-to-sovereignty-1900-1947.md` (outline and narration). Not narrated. Method:
`.claude/skills/make-video/SKILL.md`.

**Brief (user, 2026-10-26).** "Start the film 5 plan with this shape [K&G, *How the Meiji Restoration Turned Japan
into an Empire*, study in `video/style/KG-STUDY.md` §6]. Use a narrative tone similar to it, keep any simulation
related numbers or labelling out of it, use similar style of narration and content flow."

**Status:** Stage 1 (outline and script) drafted 2026-10-26. **STOP for the user's review** before assets.

## Decisions taken in the draft (for review)
1. **Slug and title:** `road-to-sovereignty-1900-1947`, *The Road to Sovereignty, 1900–1947*. Alternatives:
   *The Lesson from Tokyo*; *Other People's Money*; *How Kerala Left the Empire*.
2. **Length:** about 3,090 words, about 21 min at Kokoro 0.93, in line with films 3 and 4. The reference runs about
   14 min at about 170 words a minute. To match its pace instead, either cut to about 2,400 words (about 16.5 min)
   or try Kokoro at 1.0 on one paragraph (see KG-STUDY §4.2). Recommended: keep the length, test 1.0 for the pace.
3. **Shape** (KG-STUDY §6): no anecdote cold open. Instead a contrast hook (1900 against 15 August 1947), two
   questions and a roadmap. One causal chain in which each move draws a counter-move:
   the agency houses and the Resident → the factory sale and the Kerala-first rule; the press → a trial in place of
   banishment; the India Office's British partner → the kingdom keeps a majority; Montagu → the 1920 Act; Khilafat
   → containment; bank failures → income tax, then KIRI; the British constitutional commissions → "our
   constitution is our own"; Congress → dyarchy in place of repression; Burma's rice lost → early rationing; the
   1944 promise → 1946 → 15 August. Reforms that don't serve the question get one sentence (co-operatives, NSS,
   the University, buses). The **Japanese thread bookends** the film: Tsushima inspires the mission (1905); Japan's
   empire reaches Colombo (1942); the close names where "Tokyo's road ended". It ties directly to the reference
   film, which ends at Tsushima.
4. **Wide-angle digressions:** Tsushima and the Matsukata sale (ch. 2); Rome's IRI (ch. 5); the fall of Singapore
   and the Bengal famine (ch. 6).
5. **No simulation numbers or labelling** (user rule for this film; record it in STYLE.md if it is to apply to every
   film from now on, see gap 1). Applied as follows:
   - Out of narration and screen: every figure from a sim run (populations, literacy, income, vote shares and seat
     counts, casualties, shares of capital, treasury figures, returnees from Burma) and every hazard, probability
     and run id. No charts. The `sim_runs` front-matter list is empty, and the `src` comments cite only timeline
     files.
   - Events canon took from sim draws (the bank failures, the India Office's obstruction, no Malabar rising, the
     1944 general strike, the 1946 riots, the election results) are told as events, qualitatively ("a landslide",
     "almost every elected seat").
   - Kept: dates, real-world figures (none needed beyond dates), and a few figures that are terms of an approved
     decision rather than sim output: eight officers on the mission, three quarters of each factory sold, a Kerala
     partner holding two shares in five, a thirty-year concession with three tenths for the state, six parts in ten
     of Kerala State Minerals, one hundred and twenty elected members (1920), a six-month suspension. Say if these
     should go too.
   - The screen: banners carry names and dates only; no figures on medallions or callouts.
6. **Faces:** public-domain period pictures where they exist, as in film 4 (registry
   `KV_HOME/assets/portraits/portraits.yaml`). Likely medallions: Moolam Thirunal, Sethu Lakshmi Bayi, Chithira
   Thirunal, Narayana Guru, Kumaran Asan, Ayyankali, Vakkom Moulavi, K. Ramakrishna Pillai, Mannathu Padmanabhan,
   K. C. Mammen Mappillai, Robert Bristow, K. Kelappan, C. P. Ramaswami Iyer, E. M. S. Namboodiripad,
   A. K. Gopalan, Pattom A. Thanu Pillai; foreign: Tōgō Heihachirō, Matsukata Masayoshi, Edwin Montagu, Gandhi,
   Mussolini (IRI beat). Check the registry first; several may already be there from film 4.
7. **No YouTube package** (personal videos).

## 1. Illustrations (to commission at stage 2; Gemini, prompts in `KV_HOME/assets/generated/<slug>/prompts/`)
| id | Used for | Year | Subject (short) |
|---|---|---|---|
| `01-resident-1900` | hook | 1900 | a Resident's carriage at the palace gate, Thiruvananthapuram |
| `02-agency-house` | ch. 1 card, ¶5 | 1900 | a European agency house office on the Alappuzha canal, coir bales |
| `03-rubber-clearing` | ¶6 | 1902 | forest cleared for rubber on a hill slope |
| `04-tsushima` | ch. 2 card, ¶9 | 1905 | a battle fleet in smoke on a grey sea (no faces) |
| `05-mission-tokyo` | ¶10 | 1906 | Malayali officers in a Japanese factory hall |
| `06-monazite-beach` | ¶12 | 1910 | black-sand beach, a separation plant shed |
| `07-press-trial` | ¶14 | 1910 | a courtroom, an editor standing |
| `08-war-docks` | ch. 3 card, ¶16 | 1915 | idle coir bales on the Kochi waterfront |
| `09-influenza` | ¶19 | 1918 | a dry paddy and a funeral procession |
| `10-assembly-1920` | ¶20 | 1920 | women queueing to vote outside a school |
| `11-vaikom` | ch. 4 card, ¶26 | 1924 | volunteers before the temple barrier |
| `12-flood-1924` | ¶26 | 1924 | flooded plains, boats among palm tops |
| `13-harbour` | ¶28 | 1926 | a steamer at the new Kochi wharf, a dredger |
| `14-coir-idle` | ch. 5 card, ¶29 | 1931 | silent looms in an Alappuzha shed |
| `15-salt-payyanur` | ¶30 | 1930 | salt-makers on the shore |
| `16-pallivasal` | ¶35 | 1935 | a power house in the mountains, pipelines |
| `17-temple-1936` | ¶36 | 1936 | a crowd entering a temple gate at dawn |
| `18-colombo-raid` | ch. 6 card, ¶39 | 1942 | carrier aircraft over a harbour |
| `19-ration-shop` | ¶40 | 1943 | a ration queue, rice and tapioca |
| `20-alwaye-works` | ¶41 | 1943 | a fertiliser works under construction by a river |
| `21-polling-1946` | ch. 7 card, ¶44 | 1946 | a village polling station, every caste in line |
| `22-fifteenth-august` | ¶46, close | 1947 | a flag raised over Thiruvananthapuram at dawn |

## 2. Places, frames, borders
- **New places** for `video/assets/places.yaml` (check each Nominatim hit): Shencottah, Punalur, Manavalakurichi,
  Chavara, Thiruvalla, Feroke, Kandala, Guruvayur, Payyanur, Malappuram, Pinarayi, Pallivasal, Fort Cochin (if
  distinct from the Cochin entry); Asia frame: Tokyo, the Tsushima Strait, Port Arthur, Singapore, Rangoon, Colombo,
  Calcutta (Bengal label), Rome (inset only).
- **Frames:** south India (LCC, as film 4); Kerala coast close views (central Travancore, Malabar, Kochi harbour);
  **new: an Asia and Indian Ocean frame** (Japan to Ceylon, LCC or Mercator) for ¶9 and ¶39, labels and markers
  only, no borders (gap 16); a Europe inset for 1914 and Rome, labels only.
- **Borders:** 1877 (as film 4; still to be approved there) for 1900–1946. **New year 1947:** Fort Cochin, Anjengo
  and Tangasseri to the kingdom (posts); Mahé stays French. Neighbouring British India filled as in film 4; no
  1947 India–Pakistan lines needed at south-India scale.

## 3. Charts
None (user rule for this film).

## 4. Gaps and points for review (recommended answer in bold)
1. **Scope of the no-sim-numbers rule.** This film only, or every film from now on? **Ask; if every film, add it to
   STYLE.md and the make-video skill.**
2. **Length and pace**: see decision 2. **Keep about 21 min; test Kokoro 1.0.**
3. ¶6: rubber money. Canon has rubber 45% Kerala-owned in 1903, so the draft says "much of the money behind it
   was European" (changed from "most of it from London and Colombo"). **Done.**
4. ¶12: Schomberg as a "German chemist". Canon has his firm German (D3, "the forfeited German concession"); the
   real C. W. Schomberg is usually described as a German chemist. **Fact-check before voicing.**
5. ¶14: "The old remedy for such a man was banishment" refers to the real 1910 banishment (rejected option (a)) as
   the expected course. **Keep; it's framing, not a claim about this world.**
6. ¶15: the Kandala strike "to make the landlords let their children go to school". Canon gives its aim, not its
   result. **Keep (aim only).**
7. ¶20: the Constitutional Commission sat "at Thiruvananthapuram". Not in canon (narrated without a place in the
   current draft). **No place; the line is fine as written.**
8. ¶22–23: the British course across the border is framing from D2(b). The season the tension fell is not in canon,
   so the draft gives none. **Fine.**
9. ¶27: Gandhi's visit (March 1925) and the proclamation: canon gives no month for the proclamation, so the draft
   does not say which came first. **Fine; give the proclamation a month if canon wants one.**
10. ¶30: "the government let the first marches pass, then gave way". Canon: "after the first marches, allow…
   (1931)". **Fine.**
11. ¶38: Pinarayi "near Thalassery" (real geography). **Fine.**
12. ¶39: the coast "on alert" is canon. No blackout claimed. **Fine.**
13. ¶44: the Dewan's office "had governed the kingdom for more than a century". Canon's Dewans date from the
   Company era (Velu Thampi was Dalawa in 1802). **Check the first "Dewan" title in canon; else "for generations".**
14. ¶46: "the Kerala Independence Act ended the treaties that had bound the kingdom since the days of the East India
   Company". Canon names the Act and the date, not who passed it or what it repealed. **Recommended canon: an Act of
   the British Parliament passed with the Indian one, ending the 1805 treaty and its successors. Approve or
   correct.**
15. ¶47: the Treaty of Friendship's terms are working terms of December 1947 (free trade, own tariff, a semi-open
   border). The draft says only "kept trade between them free" and "no military clause". The signing date is not in
   canon. **Fine; give a date if wanted.**
16. Asia frame: show Japan's 1905 and 1942 empires as borders, or labels only? **Labels and markers only** (borders
   would need sourcing and approval).
17. ¶1: "his kingdom could make no treaty of its own" is the standard term of a subsidiary treaty. Canon has the
   1805 treaty but not its clauses. **Confirm or drop.**
18. Whether the fixed subsidy still ran in 1900–1947 is not in canon after 1857. The draft doesn't mention it.
   **Leave out unless canon settles it.**

## 5. Progress log
- 2026-10-26: K&G reference studied (KG-STUDY §6). Canon 1900–1947 read. Script drafted (49 ¶, about 3,090 words),
  plan written. Next: the user's review of the script, decisions 1–7 and the gaps, then stage 2 (places, frames,
  the 1947 border year, portraits, paintings, narration).
