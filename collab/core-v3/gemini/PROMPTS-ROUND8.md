# Gemini prompts, round 8: health and education (2026-11-22)

Two prompts. Paste each into its own new chat: **Neon** for the design, **Hydrogen at medium** for the data. Save each answer's raw
text under `collab/core-v3/gemini/raw/`; a Haiku scout condenses it into `NEON-ROUND8.md` and `HYDROGEN-ROUND8.md`.

**What the project already holds, so it is not asked again:** `sim/data/manual/` health 1945-65, literacy in Hydrogen 1960-67, and the
legacy World engines `health.py`, `health_links.py` and `education.py` (which v3 can wrap as kernels).

## Prompt A: Neon (design: health and education engine)

I am building a monthly stock-flow-consistent simulation of an independent Kerala from 1962 onward (a kingdom on the Travancore,
Cochin, Malabar and South Canara territory, about 1.35 times real Kerala's population; 13 production sectors, 450 household cells by
division x settlement x community x class, 80 taluk slots, a Plan with a project gate, a ration system, a cohort demography kernel).
Every number must be a dated lever, every effect measured against a 1961 baseline, draws only in ensembles. Design a **health and
education engine** for it, with equations, parameter values (with sources or stated ranges) and stability conditions:

1. **Health:**
   - Mortality by age (infant, child, maternal, adult) driven by:
     - health capital (hospitals, beds, primary health centres, doctors and nurses);
     - access by taluk;
     - safe water and sanitation;
     - nutrition (rice and calorie intake per head from the ration and the open market);
     - female literacy;
     - income.
   - Epidemics as hazards: cholera, smallpox, malaria and filaria, with the eradication campaigns as levers.
   - The fertility transition: female schooling, infant survival, family planning outlay, age at marriage.
   - Public, mission and private providers; fees; Ayurveda.
   - The money flows: wages, drugs imported through the FX budget, capital spending through the project gate.
2. **Education:**
   - Enrolment, by stage and gender, from:
     - school places;
     - fees or free schooling;
     - the opportunity cost of child labour;
     - parents' literacy;
     - caste and community.
   - The government, private-aided and unaided school system: aided management by Church, NSS, SNDP and Muslim bodies, the grant-in-aid and teacher-pay rules, and the politics of the 1957-59 Education Act type of reform.
   - Teacher stocks and training lags.
   - Literacy as a stock by cohort.
   - Colleges and technical education feeding the skill stocks (graduates by type, with lags), and graduate unemployment.
   - Links to emigration (skills abroad) and to the labour market.
3. **Links:**
   - health to labour productivity and to the demography kernel's mortality and fertility;
   - education to literacy, which the politics, diffusion, culture and state-capacity engines already read;
   - both to the budget heads and to the Plan.
4. **Calibration targets** for Kerala, 1961-1991: IMR, crude birth and death rates, life expectancy, literacy by sex, enrolment ratios, teachers, hospitals and beds. Also the "Kerala model" puzzle: high health and education at low income. What mechanism should the engine reproduce, and what should it not hard-wire?
5. **Failure modes** to guard against, and which outputs an encyclopaedia would cite:
   - landmark Acts;
   - campaigns;
   - institutions founded.

   These should be indicators only: generate no names.

## Prompt B: Hydrogen, medium (data: health and education, 1955-90)

I need real data for a historical simulation of the region: present-day Kerala, plus Dakshina Kannada and Udupi (old South Canara),
Kanyakumari district and Shenkottai taluk. Give Kerala and the other parts separately where the sources allow. Mark every figure as
**reported** (with source) or **estimated** (with method). Annual where it exists, otherwise every five years. Give CSV blocks.

1. **Health, 1955-90:**
   - **Vital rates:** infant mortality, crude birth and death rates, the total fertility rate, life expectancy by sex, and the maternal mortality ratio.
   - **Facilities and staff:** hospitals and dispensaries (allopathic and Ayurveda, government and private), beds, primary health centres and sub-centres, doctors, nurses.
   - **Spending:** state health spending (revenue and capital, Rs lakh), and family planning acceptors.
   - **Disease:** epidemic deaths by disease (cholera, smallpox, malaria), and the dates of the eradication campaigns.
   - **Water:** households with safe drinking water.
2. **Education, 1955-90:**
   - **Literacy:** by sex at the 1961, 1971, 1981 and 1991 censuses, by district where possible.
   - **Schools:** the number by stage (lower primary, upper primary, high school) and management (government, private aided, private unaided).
   - **Enrolment:** by stage and sex.
   - **Teachers:** the number by stage and management.
   - **Colleges:** arts and science colleges, engineering, medical and polytechnics, with intake and out-turn.
   - **Spending:** state education spending (revenue and capital, Rs lakh), the grant-in-aid to private schools, and the share of teacher salaries.
   - **Rules:** when fees were abolished, by stage.
3. **Sources:** Kerala Statistics for Planning, the Economic Review, the Directorate of Public Instruction, the Directorate of Health Services, the Sample Registration System, the Census, and the Madras and Mysore state figures for Malabar and South Canara before 1956.
