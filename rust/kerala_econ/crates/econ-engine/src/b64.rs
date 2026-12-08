//! 1964 builds (A8 onward): the household saving channel, deposit insurance and the stabilisation rules. Every behaviour is behind a lever
//! of `econ_config::B64_LEVERS` (read by `bl::NAME`); with the lever at its default nothing here changes a number.
use econ_config::{bl, CompiledConfig};
use econ_types::EconState;

const TINY: f64 = 1e-12;

/// The lever `i` of the 1964 builds table.
pub(crate) fn lv(cfg: &CompiledConfig, levers: &[f64], i: usize) -> f64 {
    levers[cfg.b64[i]]
}

/// A8: trust in the banks after the distrust a failure left (`bank.distrust`) and deposit insurance, `base + coverage x (1 - base)`.
pub(crate) fn insured_trust(cfg: &CompiledConfig, levers: &[f64], trust: f64) -> f64 {
    let cov = lv(cfg, levers, bl::DI_COVERAGE).clamp(0.0, 1.0);
    let base = (trust - lv(cfg, levers, bl::DISTRUST).clamp(0.0, 1.0)).max(0.0);
    if cov > 0.0 { base + cov * (1.0 - base) } else { base }
}

/// A8: the portfolio's monthly adjustment speed (`bank.port.lambda`; below 0 = the config's).
pub(crate) fn port_speed(cfg: &CompiledConfig, levers: &[f64]) -> f64 {
    let l = lv(cfg, levers, bl::PORT_LAMBDA);
    if l >= 0.0 { l.min(1.0) } else { cfg.portfolio.adj_speed }
}

/// A8 (D-290): the month's saving-channel terms for `econ-households::demand`. With `hh.save_ext_on` 0 `lam_mult` is 0 (the channel is
/// off there). The real deposit rate's change from its value in the first month on, clipped to -8 to +15 points, moves the target
/// wealth (`exp(eta_r x change + eta_B x ln(branches / branches at switch-on))`, branches growing at `hh.save_branch_g` a year) and
/// lowers the first propensity by `psi_r x change`.
pub(crate) fn pre_demand(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], deposit_rate: f64, pi_year: f64) {
    let b = &mut st.b64;
    if lv(cfg, levers, bl::SAVE_ON) < 0.5 {
        b.lam_mult = 0.0;
        b.a1_shift = 0.0;
        return;
    }
    let rr = deposit_rate - pi_year;
    if !b.rr0_set {
        b.rr0 = rr;
        b.rr0_set = true;
    }
    let d = (rr - b.rr0).clamp(-0.08, 0.15);
    let ln_branch = lv(cfg, levers, bl::SAVE_BRANCH_G) * b.save_months / 12.0;
    b.lam_mult = (lv(cfg, levers, bl::SAVE_ETA_R) * d + lv(cfg, levers, bl::SAVE_ETA_B) * ln_branch).exp();
    b.a1_shift = lv(cfg, levers, bl::SAVE_PSI_R) * d;
    b.hab_gamma = lv(cfg, levers, bl::HAB_GAMMA).clamp(0.0, 1.0);
    b.hab_theta = lv(cfg, levers, bl::HAB_THETA);
    b.crowd = lv(cfg, levers, bl::PF_CROWD);
    b.save_months += 1.0;
}

/// A6 and A2 (D-292, D-293): the rules that move levers for the month, run after the debt rule and the IMF conditions. With their
/// switches at 0 nothing here touches a lever.
pub(crate) fn rules(cfg: &CompiledConfig, st: &mut EconState, levers: &mut [f64]) {
    let l = &cfg.core;
    let month = st.month;
    let pi = st.cpi_ring[((month + 10) % 12) as usize] / st.cpi_ring[(month - 1) as usize] - 1.0;
    let u_gen = if levers[l.labour_on] > 0.5 { econ_labour::rates(cfg, &st.labour).1 } else { 0.07 };
    if lv(cfg, levers, bl::RBK_RULE_ON) > 0.5 {
        let b = &mut st.b64;
        if b.rbk0 <= 0.0 {
            b.rbk0 = levers[l.bank_rate];
            b.rbk_rule = b.rbk0;
        }
        let target = b.rbk0
            + lv(cfg, levers, bl::RBK_PHI_PI) * (pi - lv(cfg, levers, bl::RBK_PI_STAR)).max(0.0)
            + lv(cfg, levers, bl::RBK_PHI_U) * (lv(cfg, levers, bl::RBK_U_STAR) - u_gen).max(0.0);
        // The rule may not set the rate below the one in force when it began (a floor of 4%, never below that start).
        let lo = 0.04_f64.min(b.rbk0);
        b.rbk_rule += 0.25 * (target.clamp(lo, 0.18_f64.max(b.rbk0)) - b.rbk_rule);
        levers[l.bank_rate] = b.rbk_rule;
        let (pp, up) = (lv(cfg, levers, bl::CAP_PI_PIVOT), lv(cfg, levers, bl::CAP_U_PIVOT));
        if pi > pp || u_gen < lv(cfg, levers, bl::CAP_U_TRIGGER) {
            let cap = (0.28
                - lv(cfg, levers, bl::CAP_PI_SLOPE) * (pi - pp).max(0.0)
                - lv(cfg, levers, bl::CAP_U_SLOPE) * (up - u_gen).max(0.0))
            .clamp(0.10, 0.35);
            let now = if levers[l.credit_maxg] >= 0.0 { levers[l.credit_maxg] } else { cfg.finance.max_credit_growth_annual.unwrap_or(1.0) };
            levers[l.credit_maxg] = now.min(cap);
            levers[l.crr] += (0.35 * (pi - pp).max(0.0)).clamp(0.0, 0.06);
        }
    } else {
        st.b64.rbk0 = 0.0;
    }
    // A2: reserves above the trigger are spent on the import side and no longer sterilised.
    if lv(cfg, levers, bl::ABSORB_ON) > 0.5 {
        let over = st.world.cover_last - lv(cfg, levers, bl::ABSORB_COVER);
        if over > 0.0 {
            let mut ramp = (over / 3.0).clamp(0.0, 1.0);
            // A3 (D-302, `fx.import_target_share`): absorb only while the import bill is below the target share of GDP.
            let target = lv(cfg, levers, bl::IMPORT_TARGET);
            if target > 0.0 {
                let share = if st.fiscal.nominal_gdp > TINY { st.world.cif_ema.max(0.0) / st.fiscal.nominal_gdp } else { target };
                ramp *= ((target - share) / 0.03).clamp(0.0, 1.0);
            }
            // A3 (`fx.absorb_credit`): the credit ceiling rises with the surplus (foreign-exchange-backed investment credit).
            let add = lv(cfg, levers, bl::ABSORB_CREDIT).max(0.0) * ramp;
            if add > 0.0 {
                let now = if levers[l.credit_maxg] >= 0.0 { levers[l.credit_maxg] } else { cfg.finance.max_credit_growth_annual.unwrap_or(1.0) };
                levers[l.credit_maxg] = now + add;
            }
            levers[l.tariff] *= 1.0 - lv(cfg, levers, bl::ABSORB_TARIFF).clamp(0.0, 1.0) * ramp;
            let s = levers[l.sterilise];
            levers[l.sterilise] = s + ramp * (lv(cfg, levers, bl::ABSORB_STERIL) - s).min(0.0);
        }
    }
}
