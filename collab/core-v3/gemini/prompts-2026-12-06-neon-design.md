# Neon prompt, 2026-12-06: design of women's entry, construction capacity and services' response to income

Send to Neon in the notebook "Kerala Alt History Simulation Research", after `neon-answers-2.md`. Save the answer as
`collab/core-v3/gemini/raw/neon-answers-3.md`. Hydrogen is asked for the data separately (`prompts-2026-12-06-hydrogen-data.md`);
where a figure is needed, give your best estimate and mark it.

## Context

The engine now grows 6.9-7.0% a year 1963-72 on the fast road (Malaysia's band) and 5.2% on the slow road. Two new mechanisms rest on
estimates that need real data:

- **Women's entry to paid work (D-247).** Each labour division's participation rises as its market tightens, weighted by the
  communities that do that kind of work and each community's openness. Manual and factory work: dalit 1.0, avarna 0.9, Christian 0.8,
  savarna 0.2, Muslim 0.15. Office, school, hospital and professional work: Christian 1.0, savarna 0.8, avarna 0.6, dalit 0.4, Muslim 0.3.
  Pace 0.6 points of a division's participation a year at full tightness, ceiling 4 points for 1963-72.
- **The work-sharing fade (D-246).** In the 1960s a productivity gain saved only half its labour (employment elasticity 0.5, from the
  flat BES unemployment rate of 8.8-9.0%). The engine fades this to full labour saving as general unemployment falls from 10% to 5%.

The engine's households have five communities: savarna, avarna, dalit and tribal, Christian, Muslim.

The engine's services are cut off from the rest of the economy. Retail and wholesale earn a margin only on households' food,
clothing and durables (they grow 2.4% a year while factories grow 15%); bank output does not follow the loan book (2.4% a year against
credit +18%); private buses, hospitals, schools and personal services barely respond to income (1-4% a year).

## Questions (design: formulas and parameters)

1. **Check the design**: are the openness weights and the pace plausible for Kerala? Should openness also respond to schooling (girls'
   secondary enrolment rising through the 1960s) and to wages, and how (formula, parameters)? Is a 10%/5% unemployment band right for the
   work-sharing fade, or should it key on wages or on the informal share?
2. **Construction capacity.** The engine's construction grows 7.5% a year on the fast road against 11-14% in your guide band; the
   construction trade's own plant and contractors' finance limit it. How did Korea's and Malaysia's construction trades scale 1963-72:
   capital per unit of output (ICOR for the trade itself), contractor finance (mobilisation advances, bank guarantees), the share of work
   by public works departments against private contractors, and the skilled-labour bottleneck (masons, carpenters)? Give a formula and
   parameters for the trade's capacity response.
3. **Services' response to income**: income elasticities of spending on health, education, transport, restaurants, cinema and personal
   services (NSS rounds for Kerala and India 1960s-70s; Korea and Malaysia household surveys). Which service lines grew fastest in
   Korea and Malaysia 1963-72, and what share of GDP did each reach? Give a formula and parameters for the engine.
4. **Trade margins and the Indian border.** The engine will charge every production line a wholesale and transport margin on the goods
   it buys (domestic, imported, or brought in from other Indian states by road and rail), paid to Kerala's trade sector. How should the
   share kept by out-of-state traders and lorry operators be modelled, and should the margin differ by kind of good and by source? And
   should bank output follow the loan book (value added as a share of credit) or deposits?

Give formulas and parameters; mark estimates as estimates; keep to what the engine can build for 1963-72.
