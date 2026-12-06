//! Companies as sub-ledgers of the Firm sector, each a set of plants with their own accounts: plant condition,
//! operating accounts, the lenders' coverage test, investment through a build pipeline behind a finance gate and an
//! imported-machinery gate, state mandates and foreign direct investment.
//! Every company's deposits and loans sum to the Firm sector's ledger positions.
use econ_config::{CompanyKind, CompiledConfig, ConfigError, RawCompany, COMPANY_FAMILIES};
use econ_types::*;

const TINY: f64 = 1e-12;
/// A loan limit meaning "no limit from this test".
pub const NO_LIMIT: f64 = f64::MAX;

/// Book value of one unit a month of capacity, Rs lakh at cutover prices. On the value-added basis the ICOR applies
/// to the recipe's value added at normal running: `va_share` of its output, with demand-led plant at the opening
/// utilisation (an ICOR is capital over output produced, not over capacity).
pub fn capital_per_unit(cfg: &CompiledConfig, recipe: usize) -> f64 {
    let r = &cfg.recipes[recipe];
    r.icor * 12.0 * cfg.goods[r.output].base_price * icor_scale(cfg, recipe)
}

/// Value-added share of a recipe at base prices, `max(0.15, labour share + margin share)`.
pub fn va_share(cfg: &CompiledConfig, recipe: usize) -> f64 {
    let r = &cfg.recipes[recipe];
    let price = cfg.goods[r.output].base_price.max(TINY);
    (r.wage_per_unit / price + r.markup / (1.0 + r.markup)).clamp(0.15, 1.0)
}

fn icor_scale(cfg: &CompiledConfig, recipe: usize) -> f64 {
    match cfg.firms.icor_basis {
        econ_config::IcorBasis::GrossOutput => 1.0,
        econ_config::IcorBasis::ValueAdded => {
            let util = match cfg.recipes[recipe].mode {
                econ_config::Mode::SupplyLed => 1.0,
                econ_config::Mode::DemandLed => cfg.engine.init_utilisation,
            };
            va_share(cfg, recipe) * util
        }
    }
}

/// A new plant in good condition, with an empty pipeline.
pub fn facility(cfg: &CompiledConfig, recipe: usize, capacity: f64) -> Facility {
    Facility {
        recipe,
        capacity,
        condition: 1.0,
        wip: vec![0.0; cfg.recipes[recipe].build_months],
        ..Default::default()
    }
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
    if !(raw.mgmt_efficiency > 0.0 && raw.mgmt_efficiency.is_finite()) {
        return Err(bad(format!("company {}: mgmt_efficiency must be > 0", raw.id)));
    }
    let mut facilities: Vec<Facility> = Vec::new();
    for f in &raw.facilities {
        let i = recipe(&f.recipe)?;
        // Milestone 8: a facility placed in a taluk (taluk mode) is a plant of its own there.
        let taluk = match &f.taluk {
            Some(t) if cfg.spatial.on => Some(
                cfg.spatial.taluks.iter().position(|z| z.id == *t).ok_or_else(|| bad(format!("company {}: unknown taluk {t}", raw.id)))?
                    as u16,
            ),
            Some(t) => return Err(bad(format!("company {}: taluk {t} needs spatial_mode taluk", raw.id))),
            None => None,
        };
        match facilities.iter_mut().find(|x| x.recipe == i && x.taluk == taluk) {
            Some(x) => x.capacity += f.capacity,
            None => facilities.push(Facility { taluk, ..facility(cfg, i, f.capacity) }),
        }
    }
    let o = raw.ownership;
    Ok(CompanyState {
        id: raw.id.clone(),
        kind: match raw.kind {
            CompanyKind::Soe => 0,
            CompanyKind::PrivateDom => 1,
            CompanyKind::ForeignFdi => 2,
            CompanyKind::SmePool => 3,
            CompanyKind::Spv => 4,
        },
        bank,
        ownership: [o.state, o.dom_priv, o.indian_ext, o.foreign_fdi],
        payout: match (raw.kind, cfg.firms.sme_pool_payout) {
            (CompanyKind::SmePool, Some(x)) => x.clamp(0.0, 1.0),
            _ => raw.dividend_payout,
        },
        reinvest_share: raw.reinvest_share,
        max_leverage: raw.max_leverage,
        mgmt_efficiency: raw.mgmt_efficiency,
        can_expand: raw.can_expand_recipes.iter().map(recipe).collect::<Result<_, _>>()?,
        facilities,
        deposits: 0.0,
        wc_loan: 0.0,
        term_loan: 0.0,
        arrears_months: 0,
        util_cap: 1.0,
        ebitda: 0.0,
        merchant_cash: 0.0,
        op_cash: 0.0,
        ebitda_ema: 0.0,
        running_cost: 0.0,
        dividend_freeze: 0,
        dynamic_levers: None,
        committed: 0.0,
        synd: Vec::new(),
    })
}

/// Fills a plant's pipeline with the replacement investment that keeps capacity level while new projects build.
pub fn preload_pipeline(cfg: &CompiledConfig, f: &mut Facility) {
    let r = &cfg.recipes[f.recipe];
    f.wip = vec![f.capacity * r.dep_annual / 12.0; r.build_months];
}

/// The cutover companies: configured ones, with the unowned capacity given to the pool company.
pub fn cutover(cfg: &CompiledConfig, rec_capacity: &[f64], firm_deposits: f64, opening_surplus: f64) -> Vec<CompanyState> {
    let mut v: Vec<CompanyState> =
        cfg.companies.iter().map(|r| from_raw(cfg, r).expect("companies are checked at compile")).collect();
    let pool = pool_index(cfg, &v);
    for (i, &cap) in rec_capacity.iter().enumerate() {
        let named: f64 = v.iter().map(|c| c.capacity_of(i)).sum();
        if named > cap + TINY {
            // A recipe overlaid smaller than its named facilities: they shrink to fit.
            let k = cap / named;
            v.iter_mut().flat_map(|c| &mut c.facilities).filter(|f| f.recipe == i).for_each(|f| f.capacity *= k);
        } else if cap - named > TINY {
            // The pool company that lists the recipe holds its unowned plant (sector-cluster pools), else the main.
            let pool = v.iter().position(|c| c.kind == 3 && c.can_expand.contains(&i)).unwrap_or(pool);
            match v[pool].facilities.iter_mut().find(|f| f.recipe == i) {
                Some(f) => f.capacity += cap - named,
                None => v[pool].facilities.push(facility(cfg, i, cap - named)),
            }
        }
    }
    let weight: f64 = cfg.companies.iter().map(|c| c.deposit_weight).sum();
    let total_capital: f64 = v.iter().map(|c| capital_value(cfg, c)).sum();
    // Calibrated catalogues: deposits in proportion to each company's operating costs.
    let op_cost: Vec<f64> = v.iter().map(|c| operating_cost(cfg, c)).collect();
    let op_total: f64 = op_cost.iter().sum();
    for ((c, raw), cost) in v.iter_mut().zip(&cfg.companies).zip(&op_cost) {
        c.deposits = match cfg.opening.deposit_months {
            Some(_) if op_total > TINY => firm_deposits * cost / op_total,
            _ => firm_deposits * raw.deposit_weight / weight.max(TINY),
        };
        c.term_loan = raw.init_term_loan;
        c.wc_loan = raw.init_wc_loan;
        c.op_cash = opening_surplus * capital_value(cfg, c) / total_capital.max(TINY);
        c.ebitda = c.op_cash;
        // Milestone 9.5 (D-177 fix): lenders' earnings history opens at the cutover's operating cash, so a company that
        // opens with debt is not held to a zero history (DSCR lock-up of its month-1 dividend).
        c.ebitda_ema = c.op_cash;
        c.facilities.sort_by_key(|f| f.recipe);
        c.facilities.iter_mut().for_each(|f| preload_pipeline(cfg, f));
    }
    v
}

/// Gross operating cost a month of a company's plant at the cutover (output at opening utilisation, at base cost).
pub fn operating_cost(cfg: &CompiledConfig, c: &CompanyState) -> f64 {
    c.facilities
        .iter()
        .map(|f| {
            let r = &cfg.recipes[f.recipe];
            let out = match r.mode {
                econ_config::Mode::SupplyLed => f.capacity,
                econ_config::Mode::DemandLed => f.capacity * cfg.engine.init_utilisation,
            };
            out * cfg.goods[r.output].base_price / (1.0 + r.markup)
        })
        .sum()
}

pub fn pool_index(cfg: &CompiledConfig, companies: &[CompanyState]) -> usize {
    companies.iter().position(|c| c.id == cfg.firms.pool_company).unwrap_or(0)
}

fn working(companies: &[CompanyState]) -> impl Iterator<Item = (&CompanyState, &Facility)> {
    companies.iter().flat_map(|c| c.facilities.iter().map(move |f| (c, f))).filter(|(_, f)| !f.mothballed)
}

pub fn recipe_capacity(companies: &[CompanyState], n: usize) -> Vec<f64> {
    let mut v = vec![0.0; n];
    working(companies).for_each(|(_, f)| v[f.recipe] += f.capacity);
    v
}

/// (condition, management efficiency) of each recipe's working plant, capacity-weighted.
pub fn plant_factors(companies: &[CompanyState], n: usize) -> (Vec<f64>, Vec<f64>) {
    let (mut cap, mut sound, mut managed) = (vec![0.0; n], vec![0.0; n], vec![0.0; n]);
    for (c, f) in working(companies) {
        cap[f.recipe] += f.capacity;
        sound[f.recipe] += f.capacity * f.condition;
        managed[f.recipe] += f.capacity * f.condition * c.mgmt_efficiency;
    }
    let condition = (0..n).map(|i| if cap[i] > TINY { sound[i] / cap[i] } else { 1.0 }).collect();
    let mgmt = (0..n).map(|i| if sound[i] > TINY { managed[i] / sound[i] } else { 1.0 }).collect();
    (condition, mgmt)
}

/// Book value of all a company's plant, mothballed included, Rs lakh at cutover prices.
pub fn capital_value(cfg: &CompiledConfig, c: &CompanyState) -> f64 {
    c.facilities.iter().map(|f| f.capacity * capital_per_unit(cfg, f.recipe)).sum()
}

/// The month's depreciation of a company's plant at book value (Rs lakh).
pub fn depreciation_charge(cfg: &CompiledConfig, c: &CompanyState) -> f64 {
    c.facilities.iter().map(|f| f.capacity * capital_per_unit(cfg, f.recipe) * cfg.recipes[f.recipe].dep_annual / 12.0).sum()
}

/// A company's levers: [price cap, minimum utilisation, capital injection, state share (-1 = as it stands)].
/// A company from the boot files reads the lever table; one spawned later carries its own.
pub fn company_levers(cfg: &CompiledConfig, c: &CompanyState, levers: &[f64]) -> [f64; N_COMPANY_LEVERS] {
    if let Some(v) = c.dynamic_levers {
        return v;
    }
    match cfg.company_levers.get(&c.id) {
        Some(l) => [levers[l.price_cap_rel], levers[l.min_util], levers[l.capex_inject], levers[l.state_share]],
        None => default_company_levers(),
    }
}

pub fn default_company_levers() -> [f64; N_COMPANY_LEVERS] {
    let mut v = [0.0; N_COMPANY_LEVERS];
    for (x, (_, d)) in v.iter_mut().zip(COMPANY_FAMILIES) {
        *x = d;
    }
    v
}

/// Ownership with the state share set to `share`, the other owners scaled to keep the total at 1.
pub fn with_state_share(ownership: [f64; N_OWNERS], share: f64) -> [f64; N_OWNERS] {
    let mut o = ownership;
    let s = share.clamp(0.0, 1.0);
    let rest = 1.0 - o[0];
    for k in 1..N_OWNERS {
        o[k] = if rest > TINY {
            o[k] * (1.0 - s) / rest
        } else if k == 1 {
            1.0 - s
        } else {
            0.0
        };
    }
    o[0] = s;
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
        let [price_cap_rel, min_util, _, _] = company_levers(cfg, c, levers);
        for f in c.facilities.iter().filter(|f| !f.mothballed && f.capacity > 0.0) {
            let i = f.recipe;
            limit[i] += f.capacity / total[i] * c.util_cap;
            floor[i] += min_util.clamp(0.0, 1.0) * f.capacity;
            // A cap binds the good's market price when this company holds most of the capacity.
            if price_cap_rel > 0.0 && c.capacity_of(i) > 0.5 * total[i] {
                let g = cfg.recipes[i].output;
                cap[g] = cap[g].min(price_cap_rel * cfg.goods[g].base_price);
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

/// A month's maintenance of every plant: the bill is a share of book value; what a company cannot pay (or the
/// lever withholds) wears the plant, and full payment repairs it. Returns each company's payments.
pub fn maintain(cfg: &CompiledConfig, companies: &mut [CompanyState], price_level: f64, scale: f64) -> Vec<f64> {
    let p = &cfg.firms;
    let floor = cfg.engine.condition_min;
    let rate = p.maint_rate_annual / 12.0;
    companies
        .iter_mut()
        .map(|c| {
            let due: Vec<f64> = c
                .facilities
                .iter()
                .map(|f| if f.mothballed { 0.0 } else { rate * f.capacity * capital_per_unit(cfg, f.recipe) * price_level })
                .collect();
            let bill: f64 = due.iter().sum::<f64>() * scale.max(0.0);
            let afford = if bill > TINY { (c.deposits.max(0.0) / bill).min(1.0) } else { 1.0 };
            let mu = scale.max(0.0) * afford;
            let mut paid = 0.0;
            for (f, d) in c.facilities.iter_mut().zip(due) {
                f.maintenance = d * mu;
                paid += f.maintenance;
                if !f.mothballed {
                    let step = if mu < 1.0 { -p.cond_decay * (1.0 - mu) } else { p.cond_recover * mu };
                    f.condition = (f.condition + step).clamp(floor, 1.0);
                }
            }
            paid
        })
        .collect()
}

/// The month's market figures the plant accounts are written from.
pub struct Books<'a> {
    /// Output by recipe, units.
    pub output: &'a [f64],
    /// Share of this month's home output and imports of each good that found a buyer, at most 1.
    pub sell_through: &'a [f64],
    /// Average price realised on a unit sold, at home or abroad, before indirect taxes, by good.
    pub price: &'a [f64],
    /// Duties paid on a unit sold, by good.
    pub unit_tax: &'a [f64],
    /// Input bill and wage bill per unit of output, by recipe.
    pub unit_materials: &'a [f64],
    pub unit_wage: &'a [f64],
}

/// Effective capacity of every plant `[company][plant]`: the weights that share a recipe's output over its plants.
pub fn plant_weights(companies: &[CompanyState]) -> Vec<Vec<f64>> {
    companies
        .iter()
        .map(|c| {
            c.facilities
                .iter()
                .map(|f| if f.mothballed { 0.0 } else { f.capacity * f.condition * c.mgmt_efficiency })
                .collect()
        })
        .collect()
}

/// Writes each plant's revenue, input, wage and tax lines (maintenance is already on it). `weights` are the
/// effective capacities as they stood in production.
pub fn facility_accounts(cfg: &CompiledConfig, companies: &mut [CompanyState], weights: &[Vec<f64>], books: &Books) {
    let mut total = vec![0.0; cfg.recipes.len()];
    for (c, w) in companies.iter().zip(weights) {
        for (f, x) in c.facilities.iter().zip(w) {
            total[f.recipe] += x;
        }
    }
    for (c, w) in companies.iter_mut().zip(weights) {
        for (f, x) in c.facilities.iter_mut().zip(w) {
            let i = f.recipe;
            let r = &cfg.recipes[i];
            let q = if total[i] > TINY { books.output[i] * x / total[i] } else { 0.0 };
            let (mut revenue, mut tax) = (0.0, 0.0);
            let outputs = std::iter::once((r.output, 1.0)).chain(r.byproducts.iter().map(|b| (b.good, b.qty)));
            for (g, per_unit) in outputs {
                let sold = q * per_unit * books.sell_through[g];
                revenue += sold * books.price[g];
                tax += sold * books.unit_tax[g];
            }
            f.revenue = revenue;
            f.indirect_tax = tax;
            f.materials = q * books.unit_materials[i];
            f.wages = q * books.unit_wage[i];
        }
    }
}

/// Posts the month's operating cash to the companies. Each company's EBITDA is the exact sum of its plants'.
/// Maintenance is bought from the pool company's workshops. `actual` is the cash the whole sector really took in,
/// less wages: what no plant's accounts explain (stock built or run down, resale of imports, trade margins) is the
/// pool company's traders' margin, reported on its own line. Returns each company's sales.
pub fn close_books(cfg: &CompiledConfig, companies: &mut [CompanyState], actual: f64) -> Vec<f64> {
    let pool = pool_index(cfg, companies);
    let workshop: f64 = companies.iter().flat_map(|c| &c.facilities).map(|f| f.maintenance).sum();
    let plants: f64 = companies.iter().flat_map(|c| &c.facilities).map(Facility::ebitda).sum();
    let merchant = actual - plants - workshop;
    companies
        .iter_mut()
        .enumerate()
        .map(|(k, c)| {
            c.ebitda = c.facilities.iter().map(Facility::ebitda).sum();
            c.merchant_cash = if k == pool { merchant } else { 0.0 };
            c.op_cash = c.ebitda + if k == pool { merchant + workshop } else { 0.0 };
            c.running_cost = c.facilities.iter().map(|f| f.materials + f.wages + f.maintenance).sum();
            c.deposits += c.op_cash;
            c.facilities.iter().map(|f| f.revenue).sum()
        })
        .collect()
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
    // D-96: profit is struck after depreciation (`firms.profit_after_depreciation`), so replacement is funded from
    // the cash it leaves in the company instead of being paid out.
    // A14 (`firms.pool_keep_dep`): the pools keep depreciation for replacement, as other companies do.
    let gross = cfg.firms.sme_pool_gross_profit && c.kind == 3 && levers[cfg.core.pool_keep_dep] <= 0.5;
    let dep = if cfg.firms.profit_after_depreciation && !gross { depreciation_charge(cfg, c) } else { 0.0 };
    let pretax = (c.op_cash - interest - dep).max(0.0);
    // A7 (`tax.resid_on`): the residual heads leave the profit tax for household spending.
    let cut = if levers[cfg.core.resid_on] > 0.5 { 1.0 - levers[cfg.core.resid_corp_cut].clamp(0.0, 1.0) } else { 1.0 };
    let tax = pretax * cut * (levers[cfg.core.corp_rate] * cfg.firms.corp_tax_by_kind.get(c.kind as usize).copied().unwrap_or(0.0)).clamp(0.0, 1.0);
    // Nothing is paid out of money the company does not hold.
    let free = (c.deposits - interest - amortisation - tax).max(0.0);
    // D-242 (`firms.pool_payout`): the small-firm pools' payout share, and no sweep of their cash.
    let pool_set = c.kind == 3 && levers[cfg.core.pool_payout] >= 0.0;
    let payout = if pool_set { levers[cfg.core.pool_payout].clamp(0.0, 1.0) } else { c.payout };
    let mut dividend = if c.dividend_freeze > 0 { 0.0 } else { (payout * (pretax - tax)).clamp(0.0, free) };
    // D-98: cash beyond `cash_sweep_months` of running costs and what is committed to projects is paid out (a firm
    // does not hoard what it will not invest).
    if let Some(months) = cfg.firms.cash_sweep_months.filter(|_| c.dividend_freeze == 0 && !pool_set) {
        let excess = c.deposits - interest - amortisation - tax - c.committed - months * c.running_cost - dividend;
        if excess > 0.0 {
            dividend += cfg.firms.cash_sweep_rate * excess;
        }
    }
    let o = c.ownership;
    Payout {
        tax: tax.min(c.deposits.max(0.0)),
        gov: dividend * o[0],
        hh: dividend * o[1],
        abroad: dividend * (o[2] + o[3]) * (1.0 - c.reinvest_share),
    }
}

#[derive(Clone, Debug)]
pub struct Wish {
    pub company: usize,
    pub recipe: usize,
    /// Real investment wanted, Rs lakh at cutover prices: replacement and expansion.
    pub replacement: f64,
    pub expansion: f64,
    /// D46 (D-231): the part of `expansion` wanted for export (the export pull; a pioneer plant), same units.
    pub export: f64,
}

/// Desired investment: replacement everywhere a company has working plant, and expansion in its most rewarding recipe.
pub fn desired(cfg: &CompiledConfig, companies: &[CompanyState], util: &[f64], margin: &[f64], levers: &[f64], real_rate: f64) -> Vec<Wish> {
    desired_x(cfg, companies, util, margin, levers, real_rate, &[])
}

/// D46 (D-231): `desired` with the export pull. `xd` is, by recipe, (the export pull `pull_x`, the plant gap in units a month already held to
/// the growth cap); empty = none. A line with `pull_x` and a gap above 0 adds to its expansion on top of the home wish
/// `min(gap, book x clamp(kappa x pull_x x invest.scale, 0, max_monthly_invest))`, each company with plant of the recipe taking its share of
/// the gap by its share of the recipe's capacity. The home wish already prices the home part, so there is no double count.
pub fn desired_x(cfg: &CompiledConfig, companies: &[CompanyState], util: &[f64], margin: &[f64], levers: &[f64], real_rate: f64, xd: &[(f64, f64)]) -> Vec<Wish> {
    let f = &cfg.firms;
    let mut out = Vec::new();
    let total_cap: Vec<f64> = if xd.is_empty() {
        Vec::new()
    } else {
        (0..cfg.recipes.len()).map(|i| companies.iter().map(|c| c.capacity_of(i)).sum()).collect()
    };
    for (k, c) in companies.iter().enumerate() {
        // Pools stand for many firms: with `multi_recipe_capex` they expand their `pool_top_k` best recipes.
        let top_k = if f.multi_recipe_capex && c.kind == 3 { f.pool_top_k.max(1) } else { 1 };
        let mut pulls: Vec<(f64, usize, f64)> = Vec::new();
        for &i in &c.can_expand {
            let cap = c.capacity_of(i);
            if cap <= 0.0 {
                continue;
            }
            // Annual operating margin over the book value of the capacity.
            let profit = margin[i] * 12.0 * cap * util[i] / (cap * capital_per_unit(cfg, i)).max(TINY);
            let pool = c.kind == 3 && f.multi_recipe_capex;
            // D-92: a pool's utilisation term counts only pressure above target (idle plant is not a reason to
            // shrink the pull of its profit).
            let gap = util[i] - f.target_utilisation;
            let gap = if pool && f.pool_util_pressure { gap.max(0.0) } else { gap };
            let pull = f.alpha_util * gap + f.alpha_profit * (profit - real_rate - f.risk_premium);
            if pull > 0.0 {
                // ... and ranks recipes by pull times the labour share of value added to the power `pool_labour_tilt`.
                let rank = if pool && f.pool_labour_tilt != 0.0 {
                    let r = &cfg.recipes[i];
                    let lab = (r.wage_per_unit / cfg.goods[r.output].base_price.max(TINY)) / va_share(cfg, i);
                    pull * lab.clamp(0.05, 1.0).powf(f.pool_labour_tilt)
                } else {
                    pull
                };
                pulls.push((rank, i, pull));
            }
        }
        // Highest rank first; a stable sort keeps ties in list order (the single-recipe rule kept the first best).
        pulls.sort_by(|a, b| b.0.total_cmp(&a.0));
        pulls.truncate(top_k);
        for i in 0..cfg.recipes.len() {
            let cap = c.capacity_of(i);
            if cap <= 0.0 {
                continue;
            }
            let book = cap * capital_per_unit(cfg, i);
            // Idle plant is not all replaced: under `replace_util_min` utilisation, replacement falls in proportion.
            let keep = if f.multi_recipe_capex { (util[i] / f.replace_util_min.max(TINY)).clamp(0.0, 1.0) } else { 1.0 };
            let replacement = book * cfg.recipes[i].dep_annual / 12.0 * keep;
            let mut expansion = match pulls.iter().find(|p| p.1 == i) {
                Some(&(_, _, pull)) => {
                    book * (f.invest_kappa * pull * levers[cfg.core.invest_scale]).clamp(0.0, f.max_monthly_invest)
                }
                None => 0.0,
            };
            // D-95: firms expect the market to grow with the economy's trend and widen plant that is in use at that
            // rate (scaled by utilisation against target, capped at 1.5 times), on top of the pull.
            if f.trend_growth_annual > 0.0 && c.can_expand.contains(&i) {
                let used = (util[i] / f.target_utilisation.max(TINY)).clamp(0.0, 1.5);
                expansion += book * f.trend_growth_annual / 12.0 * used * levers[cfg.core.invest_scale];
            }
            let mut export = 0.0;
            if let Some(&(pull_x, gap)) = xd.get(i) {
                if pull_x > 0.0 && gap > 0.0 && total_cap[i] > 0.0 {
                    let cpu = capital_per_unit(cfg, i);
                    let wanted = gap * cap / total_cap[i] * cpu;
                    let by_pull = book * (f.invest_kappa * pull_x * levers[cfg.core.invest_scale]).clamp(0.0, f.max_monthly_invest);
                    // D48 (D-233, `export.fund_gap`): a line with a positive pull orders its whole gap (held to the growth cap upstream).
                    export = if levers[cfg.core.xi_fund_gap] > 0.5 { wanted } else { wanted.min(by_pull) };
                    expansion += export;
                }
            }
            out.push(Wish { company: k, recipe: i, replacement, expansion, export });
        }
    }
    out
}

/// Cash a company can put into investment without eating its buffer for running costs and debt service
/// (`rate` is the annual lending rate).
pub fn own_funds(cfg: &CompiledConfig, c: &CompanyState, rate: f64) -> f64 {
    let service = c.term_loan / cfg.firms.amort_months.max(1.0) + (c.wc_loan + c.term_loan) * rate / 12.0;
    (c.deposits - c.committed - cfg.firms.cash_buffer_months * (c.running_cost + service)).max(0.0)
}

/// D-241: `leverage_room` with the plant valued at `book_mult` times its cutover-price book (the CPI under `finance.book_revalue`).
pub fn leverage_room_at(cfg: &CompiledConfig, c: &CompanyState, book_mult: f64) -> f64 {
    (c.max_leverage * (capital_value(cfg, c) * book_mult.max(TINY)).max(1.0) - c.wc_loan - c.term_loan).max(0.0)
}

pub fn leverage_room(cfg: &CompiledConfig, c: &CompanyState) -> f64 {
    (c.max_leverage * capital_value(cfg, c).max(1.0) - c.wc_loan - c.term_loan).max(0.0)
}

/// Debts over the book value of plant.
pub fn leverage(cfg: &CompiledConfig, c: &CompanyState) -> f64 {
    (c.wc_loan + c.term_loan) / capital_value(cfg, c).max(1.0)
}

/// Debt-service coverage: earnings over service, 999 when nothing is due.
pub fn coverage(earnings: f64, service: f64) -> f64 {
    if service > TINY {
        (earnings / service).min(999.0)
    } else {
        999.0
    }
}

/// The largest new loan L that keeps (earnings + gain L) / (service + due L) at or above `min`: `gain` is the extra
/// monthly earnings and `due` the extra monthly debt service per rupee lent. A company already below `min` gets
/// nothing.
pub fn covered_loan(earnings: f64, service: f64, gain: f64, due: f64, min: f64) -> f64 {
    let headroom = earnings - min * service;
    if headroom < 0.0 {
        return 0.0;
    }
    let slope = min * due - gain;
    if slope <= TINY {
        NO_LIMIT
    } else {
        headroom / slope
    }
}

/// The imported-machinery gate: the imported slice of a project needs capital-goods licences.
pub fn licence_scale(fx_share: f64, licence: f64) -> f64 {
    1.0 - fx_share * (1.0 - licence.clamp(0.0, 1.0))
}

/// Puts a funded project (real value at cutover prices) into the pipeline of the company's first working plant of
/// the recipe, `build_months` from completion. A company without one gets a new, empty plant.
pub fn push_project(cfg: &CompiledConfig, c: &mut CompanyState, recipe: usize, real_value: f64, build_months: usize) {
    push_project_at(cfg, c, recipe, real_value, build_months, None)
}

/// `push_project` into the company's plant of the recipe in a taluk (Milestone 8; None = its untargeted plant).
pub fn push_project_at(
    cfg: &CompiledConfig,
    c: &mut CompanyState,
    recipe: usize,
    real_value: f64,
    build_months: usize,
    taluk: Option<u16>,
) {
    let units = real_value / capital_per_unit(cfg, recipe);
    let working = |f: &Facility| f.recipe == recipe && !f.mothballed;
    // Milestone 8.5 (D-137): an untargeted project of a company whose plant of the recipe all stands in a named taluk
    // extends that plant (a Kochi head office grows in Kochi) instead of opening a new plant at the base shares.
    let at = c.facilities.iter().position(|f| working(f) && f.taluk == taluk);
    let at = if taluk.is_none() { at.or_else(|| c.facilities.iter().position(working)) } else { at };
    let k = match at {
        Some(k) => k,
        None => {
            c.facilities.push(Facility { taluk, ..facility(cfg, recipe, 0.0) });
            c.facilities.len() - 1
        }
    };
    let ring = &mut c.facilities[k].wip;
    let n = build_months.max(1);
    if ring.len() < n {
        ring.resize(n, 0.0);
    }
    ring[n - 1] += units;
}

/// Month end: working capacity wears and the oldest cohort of each pipeline comes on stream.
pub fn mature(cfg: &CompiledConfig, companies: &mut [CompanyState]) {
    for f in companies.iter_mut().flat_map(|c| &mut c.facilities).filter(|f| !f.mothballed) {
        f.capacity -= f.capacity * cfg.recipes[f.recipe].dep_annual / 12.0;
        if !f.wip.is_empty() {
            f.capacity += f.wip.remove(0);
            f.wip.push(0.0);
        }
    }
}

pub fn pipeline_units(c: &CompanyState) -> f64 {
    c.facilities.iter().map(|f| f.wip.iter().sum::<f64>()).sum()
}

/// Milestone 8.5 (D-138, Core v3's `rep_step`): one month of the strike reputation's excess over normal. Only the
/// intensity above `normal x (1 + band)` counts; the excess rises towards it at `up` and falls at `dn` (10:1 by
/// default: quick to lose, slow to regain).
pub fn strike_rep_step(rep: f64, intensity: f64, normal: f64, up: f64, dn: f64, band: f64) -> f64 {
    let x = (intensity - normal * (1.0 + band)).max(0.0);
    rep + up * (x - rep).max(0.0) - dn * (rep - x).max(0.0)
}

/// Kerala's attractiveness and the share of the monthly world pool of foreign investment it wins.
pub fn fdi_share(
    cfg: &CompiledConfig,
    levers: &[f64],
    rel_unit_cost: f64,
    fx_rate: f64,
    price_level: f64,
    infra: f64,
    strike_rep: f64,
) -> f64 {
    let f = &cfg.fdi;
    let l = &cfg.core;
    let tax = levers[l.corp_rate] * (1.0 - levers[l.fdi_holiday].clamp(0.0, 1.0));
    let rer = (fx_rate / price_level.max(TINY)).max(TINY).ln();
    let v = f.kerala_intercept - f.w_unit_cost * rel_unit_cost.max(TINY).ln() - f.w_tax * tax
        + f.w_ftz * levers[l.fdi_ftz]
        + f.w_rer * rer
        + f.w_infra * infra
        - f.w_unrest * levers[l.fdi_unrest]
        - f.w_strike * strike_rep;
    let rivals: f64 = f.rival_attractiveness.iter().map(|x| x.exp()).sum();
    v.exp() / (v.exp() + rivals)
}
