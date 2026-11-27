//! Companies as sub-ledgers of the Firm sector: the cash-flow waterfall, insolvency, investment through a
//! build pipeline behind a finance gate and an imported-machinery gate, state mandates and foreign direct investment.
//! Every company's deposits and loans sum to the Firm sector's ledger positions.
use econ_config::{CompanyKind, CompiledConfig, ConfigError, RawCompany};
use econ_types::*;

const TINY: f64 = 1e-12;

fn capital_per_unit(cfg: &CompiledConfig, recipe: usize) -> f64 {
    let r = &cfg.recipes[recipe];
    r.icor * 12.0 * cfg.goods[r.output].base_price
}

/// A company from its blueprint, with no money yet.
pub fn from_raw(cfg: &CompiledConfig, raw: &RawCompany) -> Result<CompanyState, ConfigError> {
    raw.check()?;
    let bad = |m: String| ConfigError::Invalid(m);
    let recipe = |n: &String| cfg.recipe_id(n).ok_or_else(|| bad(format!("company {}: unknown recipe {n}", raw.id)));
    let bank = cfg
        .banks
        .iter()
        .position(|b| b.id == raw.bank)
        .ok_or_else(|| bad(format!("company {}: unknown bank {}", raw.id, raw.bank)))?;
    let mut capacity = vec![0.0; cfg.recipes.len()];
    for f in &raw.facilities {
        capacity[recipe(&f.recipe)?] += f.capacity;
    }
    let o = raw.ownership;
    Ok(CompanyState {
        id: raw.id.clone(),
        kind: match raw.kind {
            CompanyKind::Soe => 0,
            CompanyKind::PrivateDom => 1,
            CompanyKind::ForeignFdi => 2,
            CompanyKind::SmePool => 3,
        },
        bank,
        ownership: [o.state, o.dom_priv, o.indian_ext, o.foreign_fdi],
        payout: raw.dividend_payout,
        reinvest_share: raw.reinvest_share,
        max_leverage: raw.max_leverage,
        can_expand: raw.can_expand_recipes.iter().map(recipe).collect::<Result<_, _>>()?,
        capacity,
        deposits: 0.0,
        wc_loan: 0.0,
        term_loan: 0.0,
        arrears_months: 0,
        util_cap: 1.0,
        op_cash: 0.0,
        running_cost: 0.0,
        wip: Vec::new(),
    })
}

/// Fills a recipe's pipeline with the replacement investment that keeps capacity level while new projects build.
pub fn preload_pipeline(cfg: &CompiledConfig, c: &mut CompanyState, recipe: usize) {
    let r = &cfg.recipes[recipe];
    if c.wip.iter().any(|w| w.0 == recipe) {
        return;
    }
    let each = c.capacity[recipe] * r.dep_annual / 12.0;
    c.wip.push((recipe, vec![each; r.build_months]));
}

/// The cutover companies: configured ones, with the unowned capacity given to the pool company.
pub fn cutover(cfg: &CompiledConfig, rec_capacity: &[f64], firm_deposits: f64, opening_surplus: f64) -> Vec<CompanyState> {
    let mut v: Vec<CompanyState> =
        cfg.companies.iter().map(|r| from_raw(cfg, r).expect("companies are checked at compile")).collect();
    let pool = v.iter().position(|c| c.id == cfg.firms.pool_company).expect("checked at compile");
    for (i, &cap) in rec_capacity.iter().enumerate() {
        let named: f64 = v.iter().map(|c| c.capacity[i]).sum();
        if named > cap + TINY {
            // A recipe overlaid smaller than its named facilities: they shrink to fit.
            let k = cap / named;
            v.iter_mut().for_each(|c| c.capacity[i] *= k);
        } else {
            v[pool].capacity[i] += cap - named;
        }
    }
    let weight: f64 = cfg.companies.iter().map(|c| c.deposit_weight).sum();
    let total_capital: f64 =
        v.iter().map(|c| (0..rec_capacity.len()).map(|i| c.capacity[i] * capital_per_unit(cfg, i)).sum::<f64>()).sum();
    for (c, raw) in v.iter_mut().zip(&cfg.companies) {
        c.deposits = firm_deposits * raw.deposit_weight / weight.max(TINY);
        c.term_loan = raw.init_term_loan;
        c.wc_loan = raw.init_wc_loan;
        let capital: f64 = (0..rec_capacity.len()).map(|i| c.capacity[i] * capital_per_unit(cfg, i)).sum();
        c.op_cash = opening_surplus * capital / total_capital.max(TINY);
        for i in 0..rec_capacity.len() {
            if c.capacity[i] > 0.0 {
                preload_pipeline(cfg, c, i);
            }
        }
    }
    v
}

pub fn recipe_capacity(companies: &[CompanyState], n: usize) -> Vec<f64> {
    (0..n).map(|i| companies.iter().map(|c| c.capacity[i]).sum()).collect()
}

/// State share after the `own.state` lever, the other owners scaled to keep the total at 1.
pub fn ownership(cfg: &CompiledConfig, c: &CompanyState, levers: &[f64]) -> [f64; N_OWNERS] {
    let mut o = c.ownership;
    if let Some(l) = cfg.company_levers.get(&c.id) {
        let s = levers[l.state_share];
        if s >= 0.0 {
            let s = s.min(1.0);
            let rest = 1.0 - o[0];
            for k in 1..N_OWNERS {
                o[k] = if rest > TINY { o[k] * (1.0 - s) / rest } else if k == 1 { 1.0 - s } else { 0.0 };
            }
            o[0] = s;
        }
    }
    o
}

/// Production mandates and price caps from the state's company levers: (minimum output by recipe, price cap by good,
/// output cap of each recipe from arrears).
pub fn mandates(cfg: &CompiledConfig, companies: &[CompanyState], levers: &[f64]) -> (Vec<f64>, Vec<f64>, Vec<f64>) {
    let nr = cfg.recipes.len();
    let total = recipe_capacity(companies, nr);
    let mut floor = vec![0.0; nr];
    let mut cap = vec![f64::INFINITY; cfg.goods.len()];
    let mut limit = vec![0.0; nr];
    for c in companies {
        let l = cfg.company_levers.get(&c.id);
        for i in 0..nr {
            if c.capacity[i] <= 0.0 {
                continue;
            }
            limit[i] += c.capacity[i] / total[i] * c.util_cap;
            if let Some(l) = l {
                floor[i] += levers[l.min_util].clamp(0.0, 1.0) * c.capacity[i];
                // A cap binds the good's market price when this company holds most of the capacity.
                if levers[l.price_cap_rel] > 0.0 && c.capacity[i] > 0.5 * total[i] {
                    let g = cfg.recipes[i].output;
                    cap[g] = cap[g].min(levers[l.price_cap_rel] * cfg.goods[g].base_price);
                }
            }
        }
    }
    for i in 0..nr {
        if total[i] <= 0.0 {
            limit[i] = 1.0;
        }
    }
    (floor, cap, limit)
}

/// Splits the sector's actual operating cash over the companies: each gets the margin of its share of every recipe,
/// and what is left over (unsold output, trade margins, procurement) follows revenue.
pub fn allocate(
    cfg: &CompiledConfig,
    companies: &mut [CompanyState],
    output: &[f64],
    price: &[f64],
    unit_input_cost: &[f64],
    unit_wage: &[f64],
    actual: f64,
) -> Vec<f64> {
    let total = recipe_capacity(companies, cfg.recipes.len());
    let n = companies.len();
    let (mut est, mut revenue, mut cost) = (vec![0.0; n], vec![0.0; n], vec![0.0; n]);
    for (k, c) in companies.iter().enumerate() {
        for (i, r) in cfg.recipes.iter().enumerate() {
            if total[i] > TINY && c.capacity[i] > 0.0 {
                let q = output[i] * c.capacity[i] / total[i];
                revenue[k] += q * price[r.output];
                cost[k] += q * (unit_input_cost[i] + unit_wage[i]);
                est[k] += q * (price[r.output] - unit_input_cost[i] - unit_wage[i]);
            }
        }
    }
    let residual = actual - est.iter().sum::<f64>();
    let all: f64 = revenue.iter().sum();
    let pool = companies.iter().position(|c| c.id == cfg.firms.pool_company).unwrap_or(0);
    for (k, c) in companies.iter_mut().enumerate() {
        let share = if all > TINY { revenue[k] / all } else if k == pool { 1.0 } else { 0.0 };
        c.op_cash = est[k] + residual * share;
        c.running_cost = cost[k];
        c.deposits += c.op_cash;
    }
    revenue
}

/// What each owner is paid by one company this month.
#[derive(Clone, Copy, Debug, Default)]
pub struct Payout {
    pub tax: f64,
    pub gov: f64,
    pub hh: f64,
    pub abroad: f64,
}

/// Corporate tax on last month's profit after interest, then dividends by ownership. Foreign owners reinvest a
/// share, which simply stays in the company's deposits. Amounts only: the caller posts them.
pub fn profit_payout(cfg: &CompiledConfig, c: &CompanyState, levers: &[f64], interest: f64, amortisation: f64) -> Payout {
    let pretax = (c.op_cash - interest).max(0.0);
    let tax = pretax * (levers[cfg.core.corp_rate] * cfg.firms.corp_tax_by_kind[c.kind as usize]).clamp(0.0, 1.0);
    // Nothing is paid out of money the company does not hold.
    let free = (c.deposits - interest - amortisation - tax).max(0.0);
    let dividend = (c.payout * (pretax - tax)).clamp(0.0, free);
    let o = ownership(cfg, c, levers);
    Payout { tax: tax.min(c.deposits.max(0.0)), gov: dividend * o[0], hh: dividend * o[1],
        abroad: dividend * (o[2] + o[3]) * (1.0 - c.reinvest_share) }
}

fn capital_value(cfg: &CompiledConfig, c: &CompanyState) -> f64 {
    (0..cfg.recipes.len()).map(|i| c.capacity[i] * capital_per_unit(cfg, i)).sum()
}

#[derive(Clone, Debug)]
pub struct Wish {
    pub company: usize,
    pub recipe: usize,
    /// Real investment wanted, Rs lakh at cutover prices: replacement and expansion.
    pub replacement: f64,
    pub expansion: f64,
}

/// Desired investment: replacement everywhere a company has capacity, and expansion in its most rewarding recipe.
pub fn desired(cfg: &CompiledConfig, companies: &[CompanyState], util: &[f64], margin: &[f64], levers: &[f64], real_rate: f64) -> Vec<Wish> {
    let f = &cfg.firms;
    let mut out = Vec::new();
    for (k, c) in companies.iter().enumerate() {
        let mut best: Option<(f64, usize)> = None;
        for &i in &c.can_expand {
            if c.capacity[i] <= 0.0 {
                continue;
            }
            // Annual operating margin over the book value of the capacity.
            let profit = margin[i] * 12.0 * c.capacity[i] * util[i] / (c.capacity[i] * capital_per_unit(cfg, i)).max(TINY);
            let pull = f.alpha_util * (util[i] - f.target_utilisation)
                + f.alpha_profit * (profit - real_rate - f.risk_premium);
            if pull > best.map_or(0.0, |b| b.0) {
                best = Some((pull, i));
            }
        }
        for i in 0..cfg.recipes.len() {
            if c.capacity[i] <= 0.0 {
                continue;
            }
            let book = c.capacity[i] * capital_per_unit(cfg, i);
            let replacement = book * cfg.recipes[i].dep_annual / 12.0;
            let expansion = match best {
                Some((pull, j)) if j == i => {
                    book * (f.invest_kappa * pull * levers[cfg.core.invest_scale]).clamp(0.0, f.max_monthly_invest)
                }
                _ => 0.0,
            };
            out.push(Wish { company: k, recipe: i, replacement, expansion });
        }
    }
    out
}

/// Cash a company can put into investment without eating its buffer for running costs and debt service
/// (`rate` is the annual lending rate).
pub fn own_funds(cfg: &CompiledConfig, c: &CompanyState, rate: f64) -> f64 {
    let service = c.term_loan / cfg.firms.amort_months.max(1.0) + (c.wc_loan + c.term_loan) * rate / 12.0;
    (c.deposits - cfg.firms.cash_buffer_months * (c.running_cost + service)).max(0.0)
}

pub fn leverage_room(cfg: &CompiledConfig, c: &CompanyState) -> f64 {
    (c.max_leverage * capital_value(cfg, c) - c.wc_loan - c.term_loan).max(0.0)
}

/// The imported-machinery gate: the imported slice of a project needs capital-goods licences.
pub fn licence_scale(fx_share: f64, licence: f64) -> f64 {
    1.0 - fx_share * (1.0 - licence.clamp(0.0, 1.0))
}

/// Puts a funded project (real value at cutover prices) into the recipe's pipeline.
pub fn push_project(cfg: &CompiledConfig, c: &mut CompanyState, recipe: usize, real_value: f64) {
    let n = cfg.recipes[recipe].build_months;
    let units = real_value / capital_per_unit(cfg, recipe);
    match c.wip.iter_mut().find(|w| w.0 == recipe) {
        Some(w) => w.1[n - 1] += units,
        None => {
            let mut ring = vec![0.0; n];
            ring[n - 1] = units;
            c.wip.push((recipe, ring));
        }
    }
}

/// Month end: capacity wears and the oldest cohort of each pipeline comes on stream.
pub fn mature(cfg: &CompiledConfig, companies: &mut [CompanyState]) {
    for c in companies {
        let wear: Vec<f64> = (0..c.capacity.len()).map(|i| c.capacity[i] * cfg.recipes[i].dep_annual / 12.0).collect();
        for (cap, w) in c.capacity.iter_mut().zip(wear) {
            *cap -= w;
        }
        for (i, ring) in &mut c.wip {
            c.capacity[*i] += ring[0];
            ring.remove(0);
            ring.push(0.0);
        }
    }
}

pub fn pipeline_units(c: &CompanyState) -> f64 {
    c.wip.iter().map(|w| w.1.iter().sum::<f64>()).sum()
}

/// Kerala's attractiveness and the share of the monthly world pool of foreign investment it wins.
pub fn fdi_share(cfg: &CompiledConfig, levers: &[f64], rel_unit_cost: f64, fx_rate: f64, price_level: f64, infra: f64) -> f64 {
    let f = &cfg.fdi;
    let l = &cfg.core;
    let tax = levers[l.corp_rate] * (1.0 - levers[l.fdi_holiday].clamp(0.0, 1.0));
    let rer = (fx_rate / price_level.max(TINY)).max(TINY).ln();
    let v = -f.w_unit_cost * rel_unit_cost.max(TINY).ln() - f.w_tax * tax + f.w_ftz * levers[l.fdi_ftz]
        + f.w_rer * rer + f.w_infra * infra - f.w_unrest * levers[l.fdi_unrest];
    let rivals: f64 = f.rival_attractiveness.iter().map(|x| x.exp()).sum();
    v.exp() / (v.exp() + rivals)
}
