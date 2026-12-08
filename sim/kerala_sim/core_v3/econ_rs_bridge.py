"""Milestone 9B: the declarative bridge from Core v3 to the Rust engine `kerala_econ` in `econ_rs.mode = 2` (econ_rs_core.py).

Two parts, both read every month:
1. The lever mirror (LEVER_MAP): Core v3's dated levers, whatever moved them (core_v3.yaml, steer_v3 `set_param`, an enacted Act's
   effect in legislature_core), become Rust lever patches; flips of `mfg.path.*` / `mfg.avail.*` become UnlockPath / UnlockRecipe
   directives. Rust-only levers (`tax.corp_rate`, `trade.export_quota.<good>`, `soe.*`, `own.state.*`, ...) are registered in v3 the
   first time a steer or Act names them (ensure_lever), so an Act can set them; they pass straight through.
   Every economic lever that moved from its cutover value and has no row is reported by `audit` (check.md "econ-lever-unmapped");
   with econ_rs.strict 1 it raises.
2. The domain feeds (domain_inputs): the non-economic cores' month as `MonthlyInput` fields: persons by cell, the January class
   mobility (wealth follows persons), working-age persons by skill group (demography and education), work capacity (health), public
   posts by skill group (payroll's six cadres), outside productivity (diffusion), capacity multipliers by recipe (salinity, sand,
   fish stocks and the trawl ban, tree-crop volume, hazard damage), abkari excise, Acts' and domain purchases and transfers.
   Each feed has a switch `econ_rs.feed.<name>` (default 1)."""
from __future__ import annotations

import numpy as np

# ---------------------------------------------------------------- 1. the lever mirror
# (v3 lever, Rust lever, rule). Rules, applied only while the v3 lever differs from its 1961-12 value:
#   ratio : Rust default x v3 now / v3 at the cutover (the two engines carry different units)
#   delta : Rust default + (v3 now - v3 at the cutover) (rates in the same units)
#   set   : the v3 value itself (Rust-only levers registered in v3, and v3 levers once they move)
#   switch: the v3 value itself whenever it differs from the Rust default, moved or not (Milestone 9C, D-172: v3's recorded world
#           prices and automatic devaluation are on from the cutover, the Rust kerala_full defaults off, so the `set` rule never sent them)
#   sector: a 13-vector by v3 sector -> the Rust family `<rust>.<good>` for every good of that sector, value itself
# A "*" in both names maps a family member for member.
LEVER_MAP: list[tuple[str, str, str]] = [
    # fiscal and trade
    ("tax.pit_scale", "tax.pit_scale", "ratio"),
    ("tax.sales.rate", "tax.sales_rate", "ratio"),
    ("tax.corp_rate", "tax.corp_rate", "set"),
    ("ration.price", "ration.issue_price", "ratio"),
    ("ration.offtake", "ration.offtake", "set"),
    ("labour.emp_elasticity", "labour.emp_elasticity", "switch"),                 # 1962 builds R4 (V3-295)
    ("fsc.on", "fsc.on", "switch"),                                                # 1962 builds R1 (V3-292): the Food Security Corporation
    ("pov.v2_live_from", "pov.v2_live_from", "switch"),                           # 1964 builds A11 (V3-437): the poverty measure v2
    ("pov.sigma_u_slope", "pov.sigma_u_slope", "switch"),
    ("pov.include_ration", "pov.include_ration", "switch"),
    ("pov.gini_every", "pov.gini_every", "switch"),                               # V3-444 (D-283): the mixture Ginis are recomputed this often (months)
    ("rbk.overheat_rule_on", "rbk.overheat_rule_on", "switch"),
    ("rbk.phi_pi", "rbk.phi_pi", "switch"),
    ("rbk.phi_u", "rbk.phi_u", "switch"),
    ("rbk.pi_star", "rbk.pi_star", "switch"),
    ("rbk.u_star", "rbk.u_star", "switch"),
    ("credit.cap_pi_slope", "credit.cap_pi_slope", "switch"),
    ("credit.cap_u_slope", "credit.cap_u_slope", "switch"),
    ("credit.cap_pi_pivot", "credit.cap_pi_pivot", "switch"),
    ("credit.cap_u_pivot", "credit.cap_u_pivot", "switch"),
    ("credit.cap_u_trigger", "credit.cap_u_trigger", "switch"),
    ("fx.absorb_on", "fx.absorb_on", "switch"),
    ("fx.absorb_cover", "fx.absorb_cover", "switch"),
    ("fx.absorb_tariff_cut", "fx.absorb_tariff_cut", "switch"),
    ("fx.absorb_steril", "fx.absorb_steril", "switch"),
    ("bank.fisim_cost_share", "bank.fisim_cost_share", "switch"),
    ("labour.wage_guard", "labour.wage_guard", "switch"),
    ("credit.mutual_guar", "credit.mutual_guar", "switch"),
    ("construction.util_ceiling", "construction.util_ceiling", "switch"),
    ("prod.keff_primary", "prod.keff_primary", "switch"),
    ("fx.absorb_credit", "fx.absorb_credit", "switch"),
    ("construction.trade_icor", "construction.trade_icor", "switch"),
    ("construction.trade_build_months", "construction.trade_build_months", "switch"),
    ("construction.mob_advance", "construction.mob_advance", "switch"),
    ("construction.mason_flow", "construction.mason_flow", "switch"),
    ("construction.mason_trigger", "construction.mason_trigger", "switch"),
    ("construction.overtime_markup", "construction.overtime_markup", "switch"),
    ("fx.import_target_share", "fx.import_target_share", "switch"),
    ("export.book_d47", "export.book_d47", "switch"),
    ("credit.cap_dfi_in", "credit.cap_dfi_in", "switch"),
    ("credit.cap_strict", "credit.cap_strict", "switch"),
    # 1965 builds wave 4b: A11 (V3-475) the five-slab income tax, A9 (V3-477) local bodies v2.
    *[(f"tax.pit.{k}", f"tax.pit.{k}", "switch") for k in (
        "slab_on", "t1", "t2", "t3", "t4", "t5", "r1", "r2", "r3", "r4", "r5", "pf_deduct_share", "pf_cap_share", "pf_cap_rs",
        "compliance", "calib_ym", "merge_ait", "hh_persons", "legacy_share", "eta_max", "sigma_mult")],
    *[(k, k, "switch") for k in ("lb.v2_on", "lb.carve_own", "lb.bank_borrow_on", "lb.corp.kozhikode_from", "lb.corp.cochin_from")],
    ("bank.distrust", "bank.distrust", "switch"),
    ("hh.save_ext_on", "hh.save_ext_on", "switch"),
    ("hh.save_eta_r", "hh.save_eta_r", "switch"),
    ("hh.save_psi_r", "hh.save_psi_r", "switch"),
    ("hh.save_eta_b", "hh.save_eta_b", "switch"),
    ("hh.save_branch_g", "hh.save_branch_g", "switch"),
    ("hh.hab_theta", "hh.hab_theta", "switch"),
    ("hh.hab_gamma", "hh.hab_gamma", "switch"),
    ("pf.crowd_out", "pf.crowd_out", "switch"),
    ("bank.di_coverage", "bank.di_coverage", "switch"),
    ("bank.port.lambda", "bank.port.lambda", "switch"),
    ("credit.dfi.pf_share", "credit.dfi.pf_share", "switch"),
    ("credit.dfi.slr_slice", "credit.dfi.slr_slice", "switch"),
    ("fsc.borrow_source", "fsc.borrow_source", "switch"),
    ("fsc.opening_capital_lakh", "fsc.opening_capital_lakh", "switch"),
    ("fsc.grant_lakh", "fsc.grant_lakh", "switch"),
    ("fsc.debt_takeover_lakh", "fsc.debt_takeover_lakh", "switch"),
    ("export.duty", "trade.export_duty", "sector"),
    ("trade.export_duty.*", "trade.export_duty.*", "set"),
    ("trade.export_quota.*", "trade.export_quota.*", "set"),
    ("trade.dom_reserve_min.*", "trade.dom_reserve_min.*", "set"),
    ("trade.india_rice_quota", "trade.india_rice_quota", "set"),
    ("import.tariff_default", "import.tariff_default", "set"),
    ("india.settle_share", "india.rice_settle_share", "ratio"),
    ("india.rupee", "india.rupee", "set"),
    ("world.recorded_prices", "world.recorded_prices_on", "switch"),
    # monetary, credit and FX
    ("rbk.bank_rate", "rbk.bank_rate", "delta"),
    ("credit.rate_ceiling", "bank.rate_cap", "set"),                               # Milestone 9C: a ceiling on lending rates (0 = none in both)
    ("bank.crr", "rbk.crr", "delta"),
    ("bank.slr", "rbk.slr", "delta"),
    ("fx.border_mult", "fx.peg_rate", "ratio"),
    ("fx.min_rate", "fx.min_rate", "set"),
    ("dev.auto", "fx.auto_devalue_on", "switch"),
    ("credit.dfi.lakh_pa", "credit.dfi_lakh_pa", "delta"),
    ("bank.directed_weight.*", "bank.directed_weight.*", "set"),
    ("aid.scale", "ext_aid.loan_lakh_pa", "ratio"),
    ("ext_aid.*", "ext_aid.*", "set"),
    ("ext_debt.*", "ext_debt.*", "set"),
    # 1963 builds W1 (V3-329, D-217/D-218): the FX priority waterfall and the crisis route; A18: the Rust growth and FX levers v3 never reached
    ("fx.priority_waterfall_on", "fx.priority_waterfall_on", "switch"),
    ("fx.export_input_retention", "fx.export_input_retention", "switch"),
    ("fx.licence_trigger_months", "fx.licence_trigger_months", "switch"),
    ("fx.fuel_priority_share", "fx.fuel_priority_share", "switch"),
    ("fx.tier3_floor", "fx.tier3_floor", "switch"),
    ("fx.tier3_zero_months", "fx.tier3_zero_months", "switch"),
    ("fx.tier4_floor", "fx.tier4_floor", "switch"),
    ("fx.tier4_floor_months", "fx.tier4_floor_months", "switch"),
    ("fx.crisis_trigger_months", "fx.crisis_trigger_months", "switch"),
    ("fx.liberalise_step", "fx.liberalise_step", "switch"),
    ("fx.auto_devalue_gap_months", "fx.auto_devalue_gap_months", "switch"),
    ("bop.imf_standby.on", "bop.imf_standby_on", "switch"),
    ("bop.imf_months", "bop.imf_months", "switch"),
    ("bop.imf_tranches", "bop.imf_tranches", "switch"),
    ("bop.imf_condition_months", "bop.imf_condition_months", "switch"),
    ("bop.imf_bank_rate_add", "bop.imf_bank_rate_add", "switch"),
    ("bop.imf_sales_add", "bop.imf_sales_add", "switch"),
    ("bop.imf_devalue", "bop.imf_devalue", "switch"),
    ("bop.imf_reuse_gap_months", "bop.imf_reuse_gap_months", "switch"),
    ("bop.consortium.on", "bop.consortium_on", "switch"),
    ("bop.consortium_gdp_share", "bop.consortium_gdp_share", "switch"),
    ("bop.consortium_months", "bop.consortium_months", "switch"),
    # A12-D fixes (V3-360, D-222): the reserve and crawl rules
    ("bop.consortium_cover_cap", "bop.consortium_cover_cap", "switch"),
    ("rbk.prepay_share", "rbk.prepay_share", "switch"),
    ("rbk.cover_ceiling_months", "rbk.cover_ceiling_months", "switch"),
    ("fx.crawl_ppp_weight", "fx.crawl_ppp_weight", "set"),
    ("fx.crawl_follow_trigger", "fx.crawl_follow_trigger", "switch"),
    ("fx.crawl_k_low", "fx.crawl_k_low", "set"),
    ("fx.crawl_margin_months", "fx.crawl_margin_months", "switch"),
    ("trade.landed_weight_scale", "trade.landed_weight_scale", "set"),
    # A19 (V3-365 to V3-370, D-225 to D-230): Neon's review of the 1963 build (levers off before 1963-01)
    ("trade.eo_book_on", "trade.eo_book_on", "switch"),
    ("trade.eo_comp_scale", "trade.eo_comp_scale", "switch"),
    ("trade.eo_mkt_tau", "trade.eo_mkt_tau", "switch"),
    ("trade.eo_mkt_tau_fast", "trade.eo_mkt_tau_fast", "switch"),
    ("trade.eo_gw_scale", "trade.eo_gw_scale", "switch"),
    ("import.struct_on", "import.struct_on", "switch"),
    ("import.food_sigma", "import.food_sigma", "switch"),
    ("import.int_sigma", "import.int_sigma", "switch"),
    ("import.cap_sigma", "import.cap_sigma", "switch"),
    ("import.food_floor", "import.food_floor", "switch"),
    ("import.is_floor_int", "import.is_floor_int", "switch"),
    ("import.is_floor_mach", "import.is_floor_mach", "switch"),
    ("plan.fx_import_on", "plan.fx_import_on", "switch"),
    ("finance.pf_is_debt", "finance.pf_is_debt", "switch"),
    ("finance.pf_formal", "finance.pf_formal", "switch"),                   # D-295 (V3-456): organised wages only, half from firms
    ("finance.pf_withdraw", "finance.pf_withdraw", "switch"),
    ("rbk.prepay_tiered_on", "rbk.prepay_tiered_on", "switch"),
    ("rbk.prepay_short_cover", "rbk.prepay_short_cover", "switch"),
    ("rbk.prepay_short_share", "rbk.prepay_short_share", "switch"),
    ("rbk.prepay_conc_cover", "rbk.prepay_conc_cover", "switch"),
    ("rbk.prepay_conc_share", "rbk.prepay_conc_share", "switch"),
    ("bop.imf_cover_stop", "bop.imf_cover_stop", "switch"),
    ("rbk.sterilise_cover", "rbk.sterilise_cover", "switch"),
    ("rbk.cover_surplus_halt", "rbk.cover_surplus_halt", "switch"),
    ("trade.landed_pass_months", "trade.landed_pass_months", "switch"),
    ("tfp.edu_feed_on", "tfp.edu_feed_on", "switch"),
    ("tfp.land_feed_on", "tfp.land_feed_on", "switch"),
    ("credit.dfi.crowd_in", "credit.dfi.crowd_in", "switch"),
    # D46 (V3-372, D-231): export-led investment
    ("export.inv_on", "export.inv_on", "switch"),
    ("construction.company_plant_fix", "construction.company_plant_fix", "switch"),
    ("construction.bridge_loan", "construction.bridge_loan", "switch"),
    ("finance.book_revalue", "finance.book_revalue", "switch"),
    ("firms.pool_payout", "firms.pool_payout", "set"),
    ("credit.chitty_on", "credit.chitty_on", "switch"),
    ("construction.res_scale", "construction.res_scale", "set"),
    ("prod.svc_overtime", "prod.svc_overtime", "set"),
    ("labour.share_fade", "labour.share_fade", "switch"),
    ("labour.share_u_hi", "labour.share_u_hi", "set"),
    ("labour.share_u_lo", "labour.share_u_lo", "set"),
    ("labour.share_inf_lo", "labour.share_inf_lo", "set"),
    ("labour.share_inf_band", "labour.share_inf_band", "set"),
    ("labour.share_inf_def", "labour.share_inf_def", "set"),                # A15 (V3-442, D-282)
    ("labour.share_w_elast", "labour.share_w_elast", "set"),
    ("trade.input_margin", "trade.input_margin", "set"),
    ("trade.margin_b2b_on", "trade.margin_b2b_on", "set"),
    ("trade.m_bulk_dom", "trade.m_bulk_dom", "set"),
    ("trade.m_bulk_ind", "trade.m_bulk_ind", "set"),
    ("trade.m_bulk_sea", "trade.m_bulk_sea", "set"),
    ("trade.m_int_dom", "trade.m_int_dom", "set"),
    ("trade.m_int_ind", "trade.m_int_ind", "set"),
    ("trade.m_int_sea", "trade.m_int_sea", "set"),
    ("trade.m_cap_dom", "trade.m_cap_dom", "set"),
    ("trade.m_cap_ind", "trade.m_cap_ind", "set"),
    ("trade.m_cap_sea", "trade.m_cap_sea", "set"),
    ("trade.keep_sea", "trade.keep_sea", "set"),
    ("trade.keep_ind_bulk", "trade.keep_ind_bulk", "set"),
    ("trade.keep_ind_int", "trade.keep_ind_int", "set"),
    ("trade.keep_ind_cap", "trade.keep_ind_cap", "set"),
    ("trade.india_lorry_ker", "trade.india_lorry_ker", "set"),
    ("trade.freight_share", "trade.freight_share", "set"),
    ("bank.fisim_on", "bank.fisim_on", "set"),
    ("bank.fisim_s_loan", "bank.fisim_s_loan", "set"),
    ("bank.fisim_s_dep", "bank.fisim_s_dep", "set"),
    ("bank.fisim_fee", "bank.fisim_fee", "set"),
    ("bank.fisim_share", "bank.fisim_share", "set"),
    ("svc.b2b_on", "svc.b2b_on", "set"),
    ("svc.b2b_trans", "svc.b2b_trans", "set"),
    ("svc.b2b_repair", "svc.b2b_repair", "set"),
    ("svc.b2b_hotel", "svc.b2b_hotel", "set"),
    ("hh.engel_hosp", "hh.engel_hosp", "set"),
    ("credit.cap_all", "credit.cap_all", "set"),
    ("firms.pool_keep_dep", "firms.pool_keep_dep", "set"),
    ("fsc.spv_on", "fsc.spv_on", "set"),
    ("tax.resid_on", "tax.resid_on", "set"),
    ("tax.resid_rate", "tax.resid_rate", "set"),
    ("tax.resid_corp_cut", "tax.resid_corp_cut", "set"),
    ("fdi.strike_ref", "fdi.strike_ref", "set"),
    ("lb.on", "lb.on", "set"),
    ("lb.own_gdp", "lb.own_gdp", "set"),
    ("lb.tax_mult", "lb.tax_mult", "set"),
    ("lb.grant_gdp", "lb.grant_gdp", "set"),
    ("lb.purp_mult", "lb.purp_mult", "set"),
    ("lb.match_rate", "lb.match_rate", "set"),
    ("lb.carve", "lb.carve", "set"),
    ("lb.loan_lakh_pa", "lb.loan_lakh_pa", "set"),
    ("lb.loan_rate", "lb.loan_rate", "set"),
    ("lb.loan_term_months", "lb.loan_term_months", "set"),
    ("lb.cash_floor_months", "lb.cash_floor_months", "set"),
    ("cluster.on", "cluster.on", "set"),
    ("cluster.mu_loc", "cluster.mu_loc", "set"),
    ("cluster.beta_loc", "cluster.beta_loc", "set"),
    ("cluster.beta_sup", "cluster.beta_sup", "set"),
    ("cluster.beta_start", "cluster.beta_start", "set"),
    ("cluster.loc_cap", "cluster.loc_cap", "set"),
    ("cluster.theta_icor", "cluster.theta_icor", "set"),
    ("cluster.theta_build", "cluster.theta_build", "set"),
    ("cluster.era_limits", "cluster.era_limits", "set"),
    ("cluster.dfi_rate_cut", "cluster.dfi_rate_cut", "set"),
    ("fsc.handling", "fsc.handling", "set"),
    ("ration.wheat_sub", "ration.wheat_sub", "set"),
    ("ration.wheat_cover", "ration.wheat_cover", "set"),
    ("ration.kero_sub", "ration.kero_sub", "set"),
    ("ration.kero_cover", "ration.kero_cover", "set"),
    ("tfp.trade_scale", "tfp.trade_scale", "set"),
    ("tfp.trade_scale_cap", "tfp.trade_scale_cap", "set"),
    ("labour.women_on", "labour.women_on", "switch"),
    ("labour.women_rate", "labour.women_rate", "set"),
    ("labour.women_cap", "labour.women_cap", "set"),
    ("labour.women_u_hi", "labour.women_u_hi", "set"),
    ("labour.women_u_lo", "labour.women_u_lo", "set"),
    ("credit.chitty_draw", "credit.chitty_draw", "set"),
    ("credit.chitty_lev", "credit.chitty_lev", "set"),
    ("credit.chitty_rate", "credit.chitty_rate", "set"),
    ("export.fund_gap", "export.fund_gap", "switch"),
    ("export.book_wide", "export.book_wide", "switch"),
    ("credit.export_rate", "credit.export_rate", "set"),
    ("credit.export_lc", "credit.export_lc", "set"),
    ("tfp.learn_on", "tfp.learn_on", "switch"),
    ("tfp.learn_progress", "tfp.learn_progress", "set"),
    ("tfp.learn_cap", "tfp.learn_cap", "set"),
    ("labour.index_scale", "labour.index_scale", "set"),
    ("credit.max_growth", "credit.max_growth", "set"),
    ("export.book_kerala", "export.book_kerala", "switch"),
    ("labour.factory_entry", "labour.factory_entry", "set"),
    ("export.alpha_x", "export.alpha_x", "switch"),
    ("export.risk_x", "export.risk_x", "switch"),
    ("export.access_growth_light", "export.access_growth_light", "switch"),
    ("export.access_growth_prawns", "export.access_growth_prawns", "switch"),
    ("export.access_decay", "export.access_decay", "switch"),
    ("export.max_growth", "export.max_growth", "switch"),
    ("export.pioneer_units", "export.pioneer_units", "switch"),
    ("export.pioneer_capex_lakh", "export.pioneer_capex_lakh", "switch"),
    ("export.pioneer_hurdle", "export.pioneer_hurdle", "switch"),
    ("export.pioneer_gap_months", "export.pioneer_gap_months", "switch"),
    ("export.fdi_share", "export.fdi_share", "switch"),
    ("export.dfi_first", "export.dfi_first", "switch"),
    ("export.chi_inc", "export.chi_inc", "switch"),
    ("export.small_base_floor", "export.small_base_floor", "switch"),
    ("export.subsidy", "trade.export_subsidy", "sector"),
    ("trade.export_subsidy.*", "trade.export_subsidy.*", "set"),
    ("world.demand_trend.*", "world.demand_trend.*", "set"),
    ("rbk.sterilise_share", "rbk.sterilise_share", "switch"),
    ("fx.rs_regime", "fx.regime", "set"),                                           # v3's fx.regime (0 peg, 1 float) keeps its meaning; Rust: 0 peg, 1 crawl, 2 float
    ("fx.crawl_cover_k", "fx.crawl_cover_k", "set"),
    ("fx.auto_devalue_step", "fx.auto_devalue_step", "set"),
    ("fx.capital_licence_cap", "fx.capital_licence_cap", "set"),
    ("fx.gold_licence_cap", "fx.gold_licence_cap", "set"),
    ("tfp.on", "tfp.on", "set"),
    # 1963 builds W4 (V3-333, D-221): bounded policy-linked productivity
    ("tfp.bounded_on", "tfp.bounded_on", "switch"),
    ("tfp.front_growth", "tfp.front_growth", "set"),
    ("tfp.a0_mfg", "tfp.a0_mfg", "set"),
    ("tfp.a0_other", "tfp.a0_other", "set"),
    ("tfp.gmax_mfg", "tfp.gmax_mfg", "set"),
    ("tfp.gmax_agri", "tfp.gmax_agri", "set"),
    ("tfp.gmax_serv", "tfp.gmax_serv", "set"),
    ("tfp.tech_imp_scale", "tfp.tech_imp_scale", "set"),
    ("tech.licence_open", "tech.licence_open", "set"),
    ("tfp.dfi_scale", "tfp.dfi_scale", "set"),
    ("dfi.export_test_on", "dfi.export_test_on", "set"),
    ("tfp.infra_scale", "tfp.infra_scale", "set"),
    ("tfp.base_scale", "tfp.base_scale", "set"),
    ("tfp.edu_scale", "tfp.edu_scale", "set"),
    ("tfp.fdi_scale", "tfp.fdi_scale", "set"),
    ("tfp.lbd_scale", "tfp.lbd_scale", "set"),
    ("prod.tfp.*", "prod.tfp.*", "set"),
    ("invest.scale", "invest.scale", "set"),
    ("labour.train_scale", "labour.train_scale", "set"),
    ("fiscal.rule_on", "fiscal.rule_on", "set"),
    ("fiscal.debt_gdp_target", "fiscal.debt_gdp_target", "set"),
    ("construction.plan_capital_share", "construction.plan_capital_share", "set"),
    # 1963 builds W2 (V3-330, D-219): the Plan ledger and the Provident Fund
    ("plan.ledger_on", "plan.ledger_on", "switch"),
    ("plan.mode", "plan.mode", "switch"),
    ("plan.target_gdp_share", "plan.target_gdp_share", "switch"),
    ("plan.envelope_crore_5yr", "plan.envelope_crore_5yr", "switch"),
    ("plan.start_idx", "plan.start_idx", "switch"),
    ("plan.phase_1", "plan.phase_1", "switch"),
    ("plan.phase_2", "plan.phase_2", "switch"),
    ("plan.phase_3", "plan.phase_3", "switch"),
    ("plan.phase_4", "plan.phase_4", "switch"),
    ("plan.phase_5", "plan.phase_5", "switch"),
    ("plan.rs_quality", "plan.quality", "switch"),
    ("plan.overrun_scale", "plan.overrun_scale", "switch"),
    ("plan.delay_gamma", "plan.delay_gamma", "switch"),
    ("plan.gestation_scale", "plan.gestation_scale", "switch"),
    ("plan.rho_min", "plan.rho_min", "switch"),
    ("plan.monetise_cap_gdp", "plan.monetise_cap_gdp", "switch"),
    ("finance.pf_rate", "finance.pf_rate", "switch"),
    ("finance.pf_interest", "finance.pf_interest", "switch"),
    ("plan.alloc.*", "plan.alloc.*", "switch"),
    # industry, FDI and state companies
    ("fdi.pool_ramp_on", "fdi.pool_ramp_on", "switch"),
    ("fdi.pool_1963_66", "fdi.pool_1963_66", "switch"),
    ("fdi.pool_1967_71", "fdi.pool_1967_71", "switch"),
    ("fdi.pool_1972_76", "fdi.pool_1972_76", "switch"),
    ("fdi.endo.on", "fdi.endo_on", "set"),
    ("fdi.ftz", "fdi.ftz", "set"),
    ("fdi.tax_holiday", "fdi.tax_holiday", "set"),
    ("soe.*", "soe.*", "set"),
    ("own.state.*", "own.state.*", "set"),
    # labour and construction
    ("pub.emp_growth", "pub.employment_growth_annual", "delta"),
    ("labour.min_wage_rel", "labour.min_wage_rel", "set"),
    ("construction.pub_housing_budget", "construction.pub_housing_budget", "set"),
    # goods: capacity limits, consumer availability, world price shocks and rivals' entry
    ("prod.cap_limit.*", "prod.cap_limit.*", "set"),
    ("good.avail.*", "good.avail.*", "set"),
    ("world.price_shock.*", "world.price_shock.*", "set"),
    ("world.rival_entry.*", "world.rival_entry.*", "set"),
]
# Directives: a v3 lever flipping from 0 to 1 opens a path or a recipe in the Rust engine (once).
DIRECTIVE_MAP: list[tuple[str, str, str]] = [("mfg.path.*", "UnlockPath", "path_name"), ("mfg.avail.*", "UnlockRecipe", "recipe_id")]
# Names an Act or a steer may set that only the Rust engine reads: registered in v3 on first use (ensure_lever).
RUST_ONLY = ("tech.licence_open", "dfi.export_test_on", "fx.rs_regime", "fx.crawl_cover_k", "fx.auto_devalue_step", "fx.capital_licence_cap", "fx.gold_licence_cap", "tfp.", "prod.tfp.",
             "invest.scale", "labour.train_scale", "fiscal.rule_on", "fiscal.debt_gdp_target", "construction.plan_capital_share","tax.corp_rate", "ration.offtake", "trade.export_duty.", "trade.export_subsidy.", "trade.export_quota.", "trade.dom_reserve_min.", "trade.india_rice_quota",
             "import.tariff_default", "fx.min_rate", "bank.directed_weight.", "ext_aid.", "ext_debt.", "fdi.tax_holiday",
             "soe.", "own.state.", "labour.min_wage_rel", "construction.pub_housing_budget", "mfg.path.", "mfg.avail.", "prod.cap_limit.",
             "good.avail.", "world.price_shock.", "world.rival_entry.", "world.demand_trend.")
# v3 lever families with an economic effect the Rust engine owns in mode 2: a moved lever here with no LEVER_MAP row is reported.
ECON_FAMILIES = ("tech.", "dfi.", "era.", "finance.pf", "bop.", "tfp.", "invest.scale", "labour.train", "fiscal.rule", "fiscal.debt_gdp", "tax.", "ration.", "trade.", "import.", "export.", "india.settle", "india.rupee", "world.recorded", "rbk.", "bank.", "fx.", "dev.",
                 "credit.", "aid.", "ext.", "ext_aid.", "ext_debt.", "fdi.", "prod.cap_limit.", "good.avail.", "mfg.", "soe.", "own.", "pub.emp", "labour.min_wage", "construction.", "plan.", "budget.")
# Economic levers of v3 that the Rust engine replaces by its own rule, or that steer only v3's retired cores: not reported.
# Milestone 9C: also v3's project-credit share (the Rust banks lend by their own directed weights), the bank branch growth (the Rust
# banks have no branch network) and, while fdi.endo.on is 1, the exogenous FDI path (the Rust engine's FDI is endogenous: fdi.endo_on).
V3_ONLY_LEVERS = ("era.gate_on", "econ_rs.spend_split.on", "tax.excise.schedule", "plan.v2.on", "plan.quality", "budget.halt", "fx.cover.smooth.on", "credit.terms", "aid.extra.on", "export.slide.on",
                  "export.promo.on", "export.credit.on", "own.on", "ration.cost_recovery", "ration.on", "credit.proj.share", "bank.branch_growth")
NOT_MIRRORED = V3_ONLY_LEVERS                                                    # the 9B name
# Milestone 9C: v3 levers mirrored by a composite rule (composites below), not by a LEVER_MAP row.
COMPOSITE = ("ration.quantity", "ration.coverage", "ration.oz_day", "ration.wheat_allot", "ration.wheat_aid_share", "plan.scale", "plan.next.on",
             "plan.next.start", "plan.next.size", "plan.next.elast", "plan.next.alloc")
# Milestone 9C (D-171): the mode-2 alignment of the Rust Treasury's 1962 heads with v3's calibrated 1961 yields (econ_rs.align.*, dated
# levers in core_v3.yaml): (v3 lever, Rust lever) - the Rust lever's value (default or mirrored) times the v3 lever.
ALIGN = (("econ_rs.align.sales", "tax.sales_rate"), ("econ_rs.align.pit", "tax.pit_scale"), ("econ_rs.align.corp", "tax.corp_rate"),
         ("econ_rs.align.plan", "plan.scale"))


# V3-331 (A10): where Acts' and one-off purchases go in the Rust engine (civil works, civic buildings, public administration), ESTIMATE.
SPEND_SPLIT = (("civil_infra_works", 0.60), ("bldg_commercial_civic", 0.25), ("svc_public_admin", 0.15))


def _v(sim, name, default=None, lab=None):
    return float(sim.L(name, lab)) if name in sim.levers.t else default


def v3_only(sim, name: str) -> bool:
    if name in V3_ONLY_LEVERS:
        return True
    return name == "fdi.lakh_pa" and (_v(sim, "fdi.endo.on", 0.0) or 0.0) > 0.0


def _central_rice(sim, r: float, pop_idx: float):
    """Milestone 9.5 (D-178 fix): v3's central rice allotment that reaches the ration this month (fiscal.ration_costs: the ration requirement
    Q_r0 x pop_idx x r less home procurement, up to rice.allotment x Q_m0 x pop_idx), as a multiple of the cutover's (Q_m0). None without
    the ration calibration."""
    st, cal = sim.state, sim.state.cal
    if not all(k in cal for k in ("Q_r0", "Q_d0", "Q_m0", "q0")) or cal["Q_m0"] <= 0.0:
        return None
    req = cal["Q_r0"] * pop_idx * r
    q0 = np.asarray(cal["q0"], float)
    crop = float(np.asarray(st.hist.get("q", q0), float)[0] / q0[0]) if q0[0] > 0 else 1.0
    q_d = min(cal["Q_d0"] * pop_idx * crop ** float(_v(sim, "ration.proc_elast", 1.0)), req)
    q_m = min(max(req - q_d, 0.0), float(_v(sim, "rice.allotment", 1.0)) * cal["Q_m0"] * pop_idx)
    return q_m / cal["Q_m0"]


def composites(sim, cat: dict, rd: dict) -> dict:
    """Milestone 9C: the ration entitlement (ration.quantity x ration.coverage x ration.oz_day / 6, against the cutover, onto
    ration.qty_per_ae), the central wheat allotment (v3's fiscal.ration_costs rule: the share of the requirement issued as wheat, onto
    ration.inkind_share, with ration.wheat_aid_share onto ration.inkind_aid_share) and the Plan's size (v3's plan.scale and the plan
    after the Second, weighted by the Plan's share of v3's purchases and Plan at the cutover, onto plan.scale)."""
    st, cal, lab, cut = sim.state, sim.state.cal, sim.state.label, sim.cut
    out: dict = {}
    r = 1.0
    for k, d in (("ration.quantity", 1.0), ("ration.coverage", 1.0), ("ration.oz_day", 6.0)):
        r *= (_v(sim, k, d) or 0.0) / max(_v(sim, k, d, cut) or d, 1e-12)
    if r != 1.0 and "ration.qty_per_ae" in rd:
        out["ration.qty_per_ae"] = rd["ration.qty_per_ae"] * r
    wa = _v(sim, "ration.wheat_allot", 0.0) or 0.0
    if wa > 0.0 and "ration.inkind_share" in rd and "Q_r0" in cal:
        pop_idx = float(st.cells.persons.sum()) / float(st.marks["pop_total"])
        req = cal["Q_r0"] * pop_idx * r
        q0 = np.asarray(cal["q0"], float)
        crop = float(np.asarray(st.hist.get("q", q0), float)[0] / q0[0]) if q0[0] > 0 else 1.0
        q_d = min(cal["Q_d0"] * pop_idx * crop ** float(_v(sim, "ration.proc_elast", 1.0)), req)
        q_m = min(max(req - q_d, 0.0), float(_v(sim, "rice.allotment", 1.0)) * cal["Q_m0"] * pop_idx)
        q_w = min(max(req - q_d - q_m, 0.0), wa * cal["Q_m0"] * pop_idx)
        out["ration.inkind_share"] = q_w / max(req, 1e-12)
        out["ration.inkind_aid_share"] = float(np.clip(_v(sim, "ration.wheat_aid_share", 1.0), 0.0, 1.0))
    # Milestone 9D (D-178): India's Food Zone. v3's private India rice leg is capped at I0_in x pop_idx x qmult (india.py: the quota
    # ceiling india.q_bar, the harvest anomaly india.h and its export ban); the Rust India leg gets the same multiple of its own opening
    # units (trade.india_rice_units0, exported with the cutover), and v3's border friction (india.f_bar and relations) marks up India's landed price
    # as v3's landed rule does.
    ind = sim.m.get("india")
    r0 = rd.get("trade.india_rice_units0")
    if ind is not None and (_v(sim, "india.on", 0.0) or 0.0) > 0.0 and (_v(sim, "econ_rs.india_quota.on", 0.0) or 0.0) > 0.0:
        if r0 and "trade.india_rice_quota" in rd:
            pop_idx = float(st.cells.persons.sum()) / float(st.marks["pop_total"])
            # Milestone 9.5 (D-178 fix): the Rust India leg is India's private trade and the central allotment together, so its quota
            # carries both by their cutover tonnages (india.leg_lakh_t, india.central_lakh_t): the private leg's multiple pop_idx x qmult
            # and the central allotment that reaches the ration (v3's fiscal.ration_costs rule: q_m / Q_m0). The 9D quota cut only the
            # private leg, so from 1964-11 the engine lost India's whole leg while v3 swapped private rice for central (V3-46, V3-50).
            leg, cen = float(sim.L("india.leg_lakh_t", cut)), float(sim.L("india.central_lakh_t", cut))
            cm = _central_rice(sim, r, pop_idx)
            if cm is None or leg + cen <= 0.0:
                out["trade.india_rice_quota"] = float(r0) * pop_idx * float(ind["qmult"])
            else:
                out["trade.india_rice_quota"] = float(r0) * (leg * pop_idx * float(ind["qmult"]) + cen * cm) / (leg + cen)
        if "india.border_friction" in rd:
            cf, f0 = float(sim.L("india.c_f")), float(sim.L("india.f_bar", cut))
            fr = (1.0 + cf * float(ind["f"])) / (1.0 + cf * f0) - 1.0
            if fr != 0.0:
                out["india.border_friction"] = fr
        # 1963 builds A3 note (V3-361, D-223): the tariff India lays on Kerala's exports (m["india"]["tau_x"]: the base rate, Kerala's own tariff
        # retaliated against and relations) and, with india.f_export_pass above 0, the border friction on them, as v3's export_factor has it
        # (the rupee's value is the Rust region cross rate already). One wedge on the rupee price India pays.
        if "india.export_tariff" in rd and (_v(sim, "econ_rs.india_export.on", 0.0) or 0.0) > 0.0:
            pwr, cf = float(sim.L("india.f_export_pass")), float(sim.L("india.c_f"))
            wedge = (1.0 + float(ind["tau_x"])) * (1.0 + pwr * cf * float(ind["f"])) / (1.0 + pwr * cf * float(sim.L("india.f_bar", cut))) - 1.0
            if wedge != 0.0:
                out["india.export_tariff"] = wedge
        # Milestone 9.5 (D-178 fix): v3's maritime ceiling on rest-of-world rice (row.cap_share, opened by the home price's premium over
        # the landed world price, V3-100), scaled by econ_rs.row_rice_cap_scale for the Rust engine's larger opening rest-of-world leg.
        if "world.row_rice_cap_share" in rd:
            out["world.row_rice_cap_share"] = float(_v(sim, "row.cap_share", 0.0)) * float(_v(sim, "econ_rs.row_rice_cap_scale", 1.0))
            if (_v(sim, "row.parity_on", 0.0) or 0.0) > 0.0:
                for v3k, rsk in (("row.cap_gain", "world.row_rice_cap_gain"), ("row.prem_free", "world.row_rice_prem_free"),
                                 ("row.cap_mult_max", "world.row_rice_cap_mult_max")):
                    if rsk in rd:
                        out[rsk] = float(sim.L(v3k))
            elif "world.row_rice_cap_mult_max" in rd:
                out["world.row_rice_cap_mult_max"] = 1.0
    out.update(tfp_feeds(sim, rd))
    out.update(edu_feeds(sim, rd))
    s = float(_v(sim, "plan.scale", 1.0))
    if (_v(sim, "plan.next.on", 0.0) or 0.0) > 0.0 and "plan.next.start" in sim.levers.t and lab >= str(sim.L("plan.next.start")):
        # ASSUMPTION: the Rust envelope already follows nominal output, so plan.next.elast is not applied again.
        s *= float(_v(sim, "plan.next.size", 1.0))
    if s != 1.0 and "plan.scale" in rd:
        g0, p0 = float(cal.get("G_purch0", 0.0)), float(cal.get("Plan0", 0.0))
        out["plan.scale"] = rd["plan.scale"] * (g0 + p0 * s) / max(g0 + p0, 1e-12)
    return out


def _rate12(ring: list) -> float:
    """Per-year change of a monthly series over its ring (up to 13 values), 0 until half a year is known."""
    return float((ring[-1] - ring[0]) / (len(ring) - 1) * 12.0) if len(ring) >= 7 else 0.0


def tfp_feeds(sim, rd: dict) -> dict:
    """A19 (V3-369, D-230): the education and land cores' year-on-year change, sent as Rust levers `tfp.edu_feed` (mean years of schooling of
    ages 15-64 gained a year, from the education core's stock) and `tfp.land_feed` (share of land under secure tenure gained a year, from the
    land core's `m["land"]["secure_share"]`). Read by `econ-labour::step_tfp` only with `tfp.edu_feed_on` / `tfp.land_feed_on` (ON from 1963-01)."""
    out: dict = {}
    h = sim.state.hist
    if "tfp.edu_feed" in rd and (_v(sim, "tfp.edu_feed_on", 0.0) or 0.0) > 0.0:
        e = getattr(sim, "education", None)
        if e is not None and hasattr(e, "YR") and hasattr(e, "n_prev"):
            n = float(np.asarray(e.n_prev)[:, 3:13, :].sum())
            my = float(np.asarray(e.YR)[:, 3:13, :].sum()) / max(n, 1e-9)
            ring = h.setdefault("rs_edu_my", [])
            ring.append(my)
            del ring[:-13]
            # 1965 builds A10 (V3-476): years of schooling count at the curriculum's quality (School Curriculum Committee, 1966-67).
            q = float(_v(sim, "education.curriculum_quality", 1.0) or 1.0)
            out["tfp.edu_feed"] = float(np.clip(_rate12(ring) * q, 0.0, 0.5))
    if "tfp.land_feed" in rd and (_v(sim, "tfp.land_feed_on", 0.0) or 0.0) > 0.0:
        land = sim.m.get("land")
        if land is not None and "secure_share" in land:
            ring = h.setdefault("rs_land_secure", [])
            ring.append(float(land["secure_share"]))
            del ring[:-13]
            out["tfp.land_feed"] = float(np.clip(_rate12(ring), 0.0, 0.2))
    return out


def edu_feeds(sim, rd: dict) -> dict:
    """1965 builds A10 (V3-476, D-306; `education.unaided.rs_on`): once the unaided schools are converted (Act 24; the education core's
    hist `edu_unaided`), the households' education need loses the fees they paid there: Rust `edu.fee_relief` = the unaided teachers' share
    of all teachers x `education.unaided.fee_k` (fees in proportion to teachers, ESTIMATE)."""
    out: dict = {}
    if "edu.fee_relief" not in rd or (_v(sim, "education.unaided.rs_on", 0.0) or 0.0) <= 0.0:
        return out
    u = sim.state.hist.get("edu_unaided")
    if isinstance(u, dict) and "share" in u:
        out["edu.fee_relief"] = float(np.clip(float(u["share"]) * float(_v(sim, "education.unaided.fee_k", 1.0)), 0.0, 1.0))
    return out


def align(sim, patches: dict, rd: dict) -> None:
    """D-171: the alignment factors on top of the mirrored values; with econ_rs.align.on 1, the cover reads convertible imports."""
    if (_v(sim, "econ_rs.align.on", 0.0) or 0.0) <= 0.0:
        return
    for v3k, rsk in ALIGN:
        f = _v(sim, v3k)
        if f is not None and f != 1.0 and rsk in rd:
            patches[rsk] = patches.get(rsk, rd[rsk]) * f
    if "fx.cover_excl_settled" in rd:
        patches["fx.cover_excl_settled"] = 1.0


def ensure_lever(levers, name: str) -> bool:
    """Registers a Rust-only lever in v3's table (value None: the mirror leaves the Rust default until it is set). True if `name` is
    now a lever."""
    if name in levers.t:
        return True
    if not any(name == p or (p.endswith(".") and name.startswith(p)) for p in RUST_ONLY):
        return False
    levers.t[name] = {"value": 0.0 if name.startswith("mfg.") else None, "changes": [],
                      "note": "Milestone 9B: a Rust engine lever (econ_rs.mode 2), registered when a steer or an Act first named it"}
    return True


def _match(pattern: str, name: str) -> str | None:
    """The member a family pattern ("a.b.*") matches in `name`, "" for an exact match, None for none."""
    if pattern.endswith(".*"):
        p = pattern[:-1]
        return name[len(p):] if name.startswith(p) and len(name) > len(p) else None
    return "" if pattern == name else None


def _num(x):
    if x is None or isinstance(x, (list, tuple, np.ndarray, dict, str)):
        return None
    return float(x)


def lever_mirror(sim, cat: dict) -> tuple[list, list, list]:
    """The month's (lever patches, directives, unmapped moved levers)."""
    L, lab = sim.levers, sim.state.label
    rd = cat.get("lever_defaults", {})
    patches: dict = {}
    unmapped: list = []
    done = sim.state.sc.setdefault("rs_unlocked", [])
    directives = []
    for name, spec in L.t.items():
        if not spec.get("changes") and spec.get("value") is None:
            continue
        now = L.at(name, lab)
        if now is None:
            continue
        base = L.at(name, sim.cut)
        hit = False
        for v3p, rsp, rule in LEVER_MAP:
            member = _match(v3p, name)
            if member is None:
                continue
            hit = True
            rs = rsp[:-1] + member if rsp.endswith(".*") else rsp
            if rule == "sector":
                a, b = np.asarray(now, float).ravel(), np.asarray(base, float).ravel()
                if a.shape == b.shape and np.array_equal(a, b):
                    break
                for g, (gid, s) in enumerate(zip(cat["goods"], cat["good_legacy_sector"])):
                    key = f"{rs}.{gid}"
                    if key in rd and s < len(a) and a[s] != (b[s] if s < len(b) else 0.0):
                        patches[key] = float(a[s])
                break
            x, x0 = _num(now), _num(base)
            if rule == "switch":
                if x is not None and rs in rd and x != rd[rs]:
                    patches[rs] = x
                break
            # V3-384 (1963 kickoff): a static "set" lever that never moved is still mirrored when it differs from the Rust default
            # (tax.resid_rate 0.0129 never reached Rust, whose default is 0, so A7 cut the company tax and levied nothing).
            if x is None or (rule != "set" and x == x0) or (rule == "set" and spec.get("value") is not None and x == x0
                                                           and (rs not in rd or x == rd[rs])):
                break
            if rs not in rd:
                unmapped.append((name, f"the Rust engine has no lever {rs}"))
                break
            if rule == "ratio":
                if not x0:
                    unmapped.append((name, "ratio rule on a zero cutover value"))
                    break
                patches[rs] = rd[rs] * x / x0
            elif rule == "delta":
                patches[rs] = rd[rs] + (x - (x0 or 0.0))
            else:
                patches[rs] = x
            break
        if hit:
            continue
        for v3p, kind, field in DIRECTIVE_MAP:
            member = _match(v3p, name)
            if member is None:
                continue
            hit = True
            if _num(now) and _num(now) > 0.0 and name not in done:
                known = cat.get("paths", []) if kind == "UnlockPath" else cat.get("recipes", [])
                if era_held(sim, name, lab):
                    break                                                           # V3-332: the era gate holds the unlock until its year
                if member in known:
                    directives.append({"kind": kind, field: member})
                    done.append(name)
                else:
                    unmapped.append((name, f"the Rust engine has no {'path' if kind == 'UnlockPath' else 'recipe'} {member}"))
            break
        if hit or name in COMPOSITE or v3_only(sim, name) or not name.startswith(ECON_FAMILIES):
            continue
        if spec.get("changes") and any(c["from"] > sim.cut and c["from"] <= lab for c in spec["changes"]):
            if not np.array_equal(np.asarray(now, dtype=object), np.asarray(base, dtype=object)):
                unmapped.append((name, "moved after the cutover, no Rust counterpart in econ_rs_bridge.LEVER_MAP"))
    patches.update(composites(sim, cat, rd))
    align(sim, patches, rd)
    fsc_sunset(sim, patches, rd)
    return [{"key": k, "value": float(v)} for k, v in sorted(patches.items())], directives, unmapped


def fsc_sunset(sim, patches: dict, rd: dict) -> None:
    """1962 builds R1 (V3-292): under the Food Security Corporation (fsc.on 1) a ration price the Government ordered below cost (v3's
    ration.price moved, so the patch exists) lasts `food.ration.subsidy_sunset_months` and then resets to cost, the market price of the
    ration good last month, unless renewed (`food.ration.subsidy_renewed_to`, a label: the clock holds until it passes). A new order
    restarts the clock. With the lever 0, or no order, the Rust issue price stands."""
    lv = sim.levers.t
    if "fsc.on" not in lv or float(sim.L("fsc.on")) <= 0.0 or "food.ration.subsidy_sunset_months" not in lv:
        return
    n = int(round(float(sim.L("food.ration.subsidy_sunset_months"))))
    cost = sim.state.hist.get("rs_ration_cost_rel")
    key = "ration.issue_price"
    if n <= 0 or cost is None or key not in patches:
        return
    h = sim.state.hist.setdefault("fsc_sunset", {"since": None, "v3p": None})
    p3, idx, lab = float(sim.L("ration.price")), sim.n_month(), sim.state.label
    if patches[key] >= cost * (1.0 - 0.005):
        h["since"] = None
        return
    if h["since"] is None or h["v3p"] != p3:
        h["since"], h["v3p"] = idx, p3
    renewed = str(sim.L("food.ration.subsidy_renewed_to") or "") if "food.ration.subsidy_renewed_to" in lv else ""
    if renewed and lab <= renewed:
        h["since"] = idx
        return
    if idx - h["since"] >= n:
        patches[key] = float(cost)
        sim.state.hist["fsc_sunset_resets"] = sim.state.hist.get("fsc_sunset_resets", 0) + 1


def audit(sim, unmapped: list) -> None:
    """Keeps the run's unmapped economic levers in hist (year.cmd_check reports them); raises under econ_rs.strict 1."""
    if not unmapped:
        return
    seen = sim.state.hist.setdefault("econ_rs_unmapped", {})
    for name, why in unmapped:
        seen.setdefault(name, [sim.state.label, why])
    if "econ_rs.strict" in sim.levers.t and float(sim.L("econ_rs.strict")) > 0.0:
        raise RuntimeError(f"econ_rs.mode 2: economic levers with no Rust counterpart: {unmapped}")


# ---------------------------------------------------------------- 2. the domain feeds
# Public payroll cadres (payroll_core order: teachers, health, police, revenue, pwd, clerical) -> Rust labour groups (ISCO-08 based;
# ASSUMPTION: police are protective-service workers, ISCO 5; PWD cadres are mostly works staff with some engineers).
CADRE_SKILL = [{"edu_health_nursing": 1.0}, {"edu_health_nursing": 1.0}, {"retail_hospitality_service": 1.0}, {"clerical_admin_support": 1.0},
               {"construction_trades": 0.8, "engineers_scientists_it": 0.2}, {"clerical_admin_support": 1.0}]
# Recipe capacity multipliers from v3's domain cores (each 1.0 on the record / at the cutover).
PADDY = ("paddy_trad_1961", "paddy_hyv_modern")
FISHING = ("fishing_country_craft", "fishing_trawler_mech", "prawn_trawl_export")
PLANTATION = ("rubber_estate_1961", "rubber_high_yield", "tea_estate_proc", "coffee_plantation", "pepper_vine_cult", "cardamom_highrange")
COCONUT = ("coconut_garden_trad",)
SAND = ("quarry_sand_laterite",)


def feed_on(sim, name: str) -> bool:
    key = f"econ_rs.feed.{name}"
    return key not in sim.levers.t or float(sim.L(key)) > 0.0


def _ref(sim, key: str, value):
    """The value a feed had in the first mode-2 month (its own reference)."""
    ref = sim.state.sc.setdefault("rs_feed_ref", {})
    if key not in ref:
        ref[key] = value
    return ref[key]


def labour_input(sim, eng, cat: dict) -> dict | None:
    """Working-age persons by skill group, work capacity and public posts by skill group."""
    m, st = sim.m, sim.state
    out: dict = {}
    groups = list(cat["labour_groups"])
    if feed_on(sim, "labour") and len(groups) == 12:
        pop0 = np.asarray(_ref(sim, "labour_pop0", [float(x) for x in eng.labour_pop()]), float)
        # Working age: the population times demography's working-age adjustment, against the first mode-2 month.
        wa = float(st.cells.persons.sum()) * float(m.get("lf_age_adj", 1.0))
        wa0 = float(_ref(sim, "wa0", wa))
        # Education tilts entrants towards the educated groups: their share moves with the literacy ratio (education_core).
        edu = np.asarray(cat["labour_educated"], bool)
        lit = float(m.get("edu_lit_ratio", 1.0)) / float(_ref(sim, "lit0", float(m.get("edu_lit_ratio", 1.0))))
        w = pop0 * np.where(edu, lit, 1.0)
        out["working_age_by_skill"] = [float(x) for x in w * (pop0.sum() / max(w.sum(), 1e-12)) * wa / max(wa0, 1e-12)]
    if feed_on(sim, "health"):
        h = m.get("health") or {}
        cdr = h.get("cdr")
        if cdr is not None:
            # V3-387: the 1963 mortality reset (V3-386) is a correction of the base schedule, not less sickness: divide its level out.
            cdr = float(cdr) / max(float(h.get("rebase_level", 1.0) or 1.0), 1e-9)
            cdr0 = float(_ref(sim, "cdr0", float(cdr)))
            # ASSUMPTION: work capacity moves with morbidity, proxied by the crude death rate against its first mode-2 month
            # (elasticity 0.1), inside the engine's [0.7, 1.1].
            out["health_work_cap"] = float(np.clip(1.0 - 0.1 * (float(cdr) / max(cdr0, 1e-9) - 1.0), 0.7, 1.1))
    pay = m.get("payroll")
    if feed_on(sim, "payroll") and pay is not None and len(groups) == 12:
        # The engine's own opening posts by group (sized to its calibrated public wage bill), moved by each group's cadres in v3's
        # payroll against the first mode-2 month: v3's six cadres carry the hiring, freezes and vacancies; the engine keeps its opening
        # mix (v3's cadre headcounts mapped onto the groups would put about 150,000 posts in edu_health_nursing alone, more than the
        # engine's calibration holds there, and set off a wage spiral).
        posts = np.zeros(12)
        for e, mix in zip(np.asarray(pay["E"], float), CADRE_SKILL):
            for g, s in mix.items():
                posts[groups.index(g)] += e * s
        p0 = np.asarray(_ref(sim, "cadre_posts0", [float(x) for x in posts]), float)
        r0 = np.asarray(_ref(sim, "rs_posts0", [float(x) for x in eng.labour_public_posts()]), float)
        idx = np.where(p0 > 0.0, posts / np.maximum(p0, 1e-12), 1.0)
        out["public_posts_by_skill"] = [float(x) for x in r0 * idx]
    mil = union_militancy(sim)
    if mil is not None:
        out["union_militancy"] = mil
    return out or None


def union_militancy(sim) -> float | None:
    """Milestone 9C: hartals_core's union militancy (last month: it runs after the Rust month) as the engine's index (0 = calm):
    hartal days above their normal, as a share of it, plus the strike reputation above Kerala's normal strike intensity, as a share of
    it (ASSUMPTION: one for one; the engine's phi_union scales it into wage push)."""
    z = sim.state.hist.get("hartals")
    if not feed_on(sim, "militancy") or not isinstance(z, dict) or "days" not in z:
        return None
    d0 = float(sim.L("hartals.days0")) / 12.0
    normal = float(sim.L("fdi.mil.normal"))
    x = max(0.0, float(z["days"]) / max(d0, 1e-9) - 1.0) + max(0.0, float(z.get("mil", normal)) / max(normal, 1e-9) - 1.0)
    return float(x)


def lost_days(sim) -> list | None:
    """Milestone 9C: hartals_core's lost days by sector from last month (in mode 2 it runs after the Rust month, so this month's are not
    yet there; 9B read sim.m["hartals"] and fed zeros)."""
    z = sim.state.hist.get("hartals")
    if not isinstance(z, dict) or z.get("lost") is None:
        return None
    return [float(x) for x in np.asarray(z["lost"], float).ravel()[:13]]


def recipe_caps(sim) -> list:
    m = sim.m
    out = []
    if not feed_on(sim, "domain_caps"):
        return out
    pun = float(m.get("env_puncha", 1.0))
    if pun != 1.0:
        out += [(r, pun) for r in PADDY]
    fv = m.get("fish_vol")
    if fv is not None:
        out += [(r, float(fv)) for r in FISHING]
    vol = m.get("crop_volume")
    if vol is not None:                                                            # against its first mode-2 month: the engine owns the trend
        for key, recipes in (("plantations", PLANTATION), ("coconut_coir", COCONUT)):
            x = float(vol[key]) / float(_ref(sim, f"crop_{key}", float(vol[key])))
            out += [(r, x) for r in recipes]
    env = m.get("environment")
    if isinstance(env, dict) and "sand_extraction_t" in env:                     # the sand regulation's allowed extraction, against its first mode-2 month
        x = float(env["sand_extraction_t"])
        x0 = float(_ref(sim, "sand0", x))
        if x0 > 0.0:
            out += [(r, x / x0) for r in SAND]
    return [(r, float(max(x, 0.0))) for r, x in out]


HYDRO = ("hydro_dam_gen",)


def hydro_storage(sim, rain) -> list:
    """V3-388 (1963 run review R3, ENGINE FAULT): the hydro stations generate from their reservoirs, not from the month's rain. The Rust
    engine scales `hydro_dam_gen` by the month's rain ratio (rain_elasticity 0.45, clip engine.rain_clip), so one dry month (November
    1962: ratio 0.17) cut industrial power and idled half the modern factories the next month. With econ_rs.hydro_storage_on 1 the
    reservoir level S follows the rain with a memory of econ_rs.hydro_storage_months (S = S + (r - S) / n, from 1.0 at first use, kept
    in state.sc), and a cap multiplier (S / r)^e replaces the month's rain term by the reservoir's. Exact with shocks off; with the
    monsoon draw on, Rust's drawn factor still applies on top (ASSUMPTION)."""
    if rain is None or "econ_rs.hydro_storage_on" not in sim.levers.t or float(sim.L("econ_rs.hydro_storage_on")) <= 0.0:
        return []
    lo, hi, e = 0.2, 4.0, float(sim.L("econ_rs.hydro_rain_elasticity"))
    r = min(max(float(rain), lo), hi)
    n = max(float(sim.L("econ_rs.hydro_storage_months")), 1.0)
    sc = sim.state.sc
    s = float(sc.get("hydro_S", 1.0))
    s = s + (r - s) / n
    sc["hydro_S"] = s
    sim.m["hydro_reservoir"] = s
    return [(name, float((s / r) ** e)) for name in HYDRO]


def ext_tfp(sim) -> list:
    """diffusion_core's spread of new methods against its reference path (1.0 on it), by v3 sector, times the month's hazard damage
    (hazard_core's capacity loss share; ASSUMPTION: in the Rust engine the damage idles plant for the month, it does not destroy it)."""
    t = np.ones(13)
    if feed_on(sim, "tfp") and sim.m.get("diff_tfp") is not None:
        t = t * np.asarray(sim.m["diff_tfp"], float).ravel()[:13]
    hz = sim.m.get("hazard")
    if feed_on(sim, "domain_caps") and hz is not None:
        t = t * float(np.clip(1.0 - float(hz.get("cap_loss_frac", 0.0)), 0.5, 1.0))
    t = t * tfp_drift(sim)
    return [] if np.all(t == 1.0) else [float(x) for x in t]


# Milestone 9.5 (D-211): v3 sectors by drift group: agriculture and allied (0-5), manufacturing, construction and utilities (6-8),
# services (9-12).
DRIFT_GROUPS = (("agri", range(0, 6)), ("mfg", range(6, 9)), ("services", range(9, 13)))


def tfp_drift(sim) -> np.ndarray:
    """Milestone 9.5 (D-211, econ_rs.mode 2 only): the baseline productivity trend (econ_rs.tfp_drift_pa.agri/mfg/services, a year)
    compounded month by month from the first mode-2 month, by v3 sector. diffusion_core sends only its deviation from its reference
    path, so without it the Rust economy has no baseline trend (D-204). 1.0 in modes 0 and 1."""
    out = np.ones(13)
    if (_v(sim, "econ_rs.mode", 0.0) or 0.0) < 2.0:
        return out
    sc = sim.state.sc.setdefault("rs_tfp_drift", {"n": None, "level": [1.0, 1.0, 1.0]})
    n = sim.n_month()
    if sc["n"] is None:
        sc["n"] = n
    elif n > sc["n"]:
        for k, (g, _) in enumerate(DRIFT_GROUPS):
            sc["level"][k] *= (1.0 + float(_v(sim, f"econ_rs.tfp_drift_pa.{g}", 0.0) or 0.0)) ** ((n - sc["n"]) / 12.0)
        sc["n"] = n
    for k, (_, ix) in enumerate(DRIFT_GROUPS):
        out[list(ix)] = sc["level"][k]
    return out


def abkari_excise(sim) -> float | None:
    """v3's excise head (fiscal.settle's `a_exc`) on the Rust households: the cutover excise base times the schedule, abkari's
    multiplier (prohibition, illicit share) and the price level. ESTIMATE: v3's tax multiplier and buoyancy are left out."""
    if not feed_on(sim, "abkari"):
        return None
    st = sim.state
    cg0 = np.asarray(st.cal.get("cons_goods0_sa", st.cal.get("cons_goods0")), float)
    k = float(st.cal["kappa"]["excise"])
    sched = float(sim.L("tax.excise.schedule")) / 1.3
    cpi_rel = float(st.hist.get("rs_cpi_rel", 1.0))
    return max(0.0, k * sched * float(cg0[5]) * float(sim.m.get("abkari_exc", 1.0)) * cpi_rel)


# V3-332 (1963 builds W3, D-220): the earliest year each 1970s-2000s development path may open (design 3.4: the Bayan Lepas wave 1972, Korea's
# heavy and chemical drive 1973, Taiwan's technology wave 1978); the 1960s resource path `malaysia_1960s` is not gated. With `era.gate_on` 1 a
# `mfg.path.*` lever set earlier waits (the lever stays 1) and opens in its year. The design's capacity tests (power MW, port kt, S4 share) are
# not applied: the paths' own FDI and labour conditions govern, an open question.
ERA_GATES = {"mfg.path.malaysia": 1972, "mfg.path.korea_hci": 1973, "mfg.path.taiwan_tech": 1978}


def era_held(sim, name: str, lab: str) -> bool:
    return (name in ERA_GATES and (_v(sim, "era.gate_on", 0.0, lab) or 0.0) > 0.0 and int(lab[:4]) < ERA_GATES[name])


def spending(sim) -> tuple[list, float]:
    """Acts' bodies and programmes (hist acts_spend) and the domain cores' purchases go to the Rust Treasury as purchases of the plan
    good; the domain cores' transfers (crop grants, hazard relief) as transfers to households."""
    m, h = sim.m, sim.state.hist
    cat_good = sim.state.sc.get("rs_plan_good", "svc_public_admin")
    buy = float(h.get("acts_spend", 0.0)) + float(m.get("G_purch", 0.0))
    tr = float(m.get("transfers", 0.0))
    # 1965 builds A10 (V3-476): the unaided schools' conversion salaries (in acts_spend through the education heads) buy the schools' real
    # output: the aided part from the private schools line (aided schools stay privately managed, paid by the Government), the Government
    # part as public administration (the Government's own schools).
    edu = []
    conv = float(h.get("acts_edu_conv", 0.0))
    if conv > 0.0 and (_v(sim, "education.unaided.rs_on", 0.0) or 0.0) > 0.0:
        conv = min(conv, buy)
        buy -= conv
        tk = float(np.clip(float(sim.L("education.unaided.take_aid")), 0.0, 1.0))
        edu = [(g, x) for g, x in (("svc_edu_private", conv * tk), ("svc_public_admin", conv * (1.0 - tk))) if x > 0.0]
    if (_v(sim, "econ_rs.spend_split.on", 0.0) or 0.0) > 0.0:
        # V3-331 (A10): the one-off and Act purchases went to the plan good (public administration), whose capacity filled 3 of 400 lakh a
        # month; they are works and buildings, so they are split over the construction goods, and the one-off household heads are paid.
        tr += float(h.get("acts_transfers", 0.0))
        return ([(g, buy * s) for g, s in SPEND_SPLIT] if buy > 0.0 else []) + edu, max(0.0, tr)
    return ([(cat_good, buy)] if buy > 0.0 else []) + edu, max(0.0, tr)
