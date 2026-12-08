//! The 1961-12 cutover state built from the config.
use econ_config::{CompiledConfig, Mode};
use econ_households as hh;
use econ_types::*;

const LAKH: f64 = 1e5;

/// Returns the state and the consumer basket weights.
pub(crate) fn cutover(cfg: &CompiledConfig, levers: &[f64]) -> (EconState, Vec<f64>) {
    let (ng, nr) = (cfg.goods.len(), cfg.recipes.len());
    let b = &cfg.buffer;
    let price: Vec<f64> = cfg.goods.iter().map(|g| g.base_price).collect();
    let cons = hh::consumer_prices(cfg, &price, levers);
    let p_floor = hh::floor_price(cfg, &cons, levers);

    let rec_output: Vec<f64> = cfg
        .recipes
        .iter()
        .map(|r| match r.mode {
            Mode::SupplyLed => r.init_capacity,
            Mode::DemandLed => r.init_capacity * cfg.engine.init_utilisation,
        })
        .collect();
    let mut sales = vec![0.0; ng];
    for (r, q) in cfg.recipes.iter().zip(&rec_output) {
        sales[r.output] += q;
    }
    for (s, g) in sales.iter_mut().zip(&cfg.goods) {
        *s = s.max(g.init_sales);
    }

    // Households start at their target buffer, spending out of the opening income.
    let mut ye = vec![0.0; N_CELLS];
    let mut wealth = vec![0.0; N_CELLS];
    let mut sol = vec![0.0; N_CELLS];
    let mut weights = vec![0.0; ng];
    let mut shares = vec![0.0; cfg.needs.len()];
    let mut ces = Vec::new();
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        ye[i] = cfg.cells.income0[i];
        wealth[i] = cfg.cells.wealth0.get(i).copied().unwrap_or(12.0 * b.by_class.lambda[k] * ye[i]);
        let floor = cfg.cells.adult_equiv[i] * hh::subsistence_rs(cfg, i) * p_floor / LAKH;
        let spend = (floor + b.by_class.alpha1[k] * (ye[i] - floor).max(0.0)).min(ye[i] + b.draw_psi * wealth[i]);
        sol[i] = spend * LAKH / (cfg.cells.adult_equiv[i] * hh::subsistence_rs(cfg, i));
        hh::need_shares(cfg, sol[i], &mut shares);
        for (n, need) in cfg.needs.iter().enumerate() {
            hh::ces_shares(cfg, n, &cons, &mut ces);
            for (j, x) in need.goods.iter().enumerate() {
                weights[x.0] += spend * shares[n] * ces[j];
            }
        }
    }
    let total: f64 = weights.iter().sum();
    weights.iter_mut().for_each(|w| *w /= total);

    let rec_capacity: Vec<f64> = cfg.recipes.iter().map(|r| r.init_capacity).collect();
    let mut companies = econ_firms::cutover(cfg, &rec_capacity, cfg.opening.firm_deposits, cfg.cells.opening_surplus);
    // Milestone 6: the cutover's bank loans to firms, spread like the companies' own leverage.
    if let Some(total) = cfg.opening.firm_loans {
        let now: f64 = companies.iter().map(|c| c.wc_loan + c.term_loan).sum();
        if now > 1e-12 {
            let k = total / now;
            for c in &mut companies {
                c.wc_loan *= k;
                c.term_loan *= k;
            }
        } else if cfg.opening.loans_by_cost && total > 0.0 {
            // Milestone 9.5 (D-177 fix): working-capital loans in proportion to each company's operating cost.
            let cost: Vec<f64> = companies.iter().map(|c| econ_firms::operating_cost(cfg, c).max(0.0)).collect();
            let sum: f64 = cost.iter().sum();
            for (c, x) in companies.iter_mut().zip(&cost) {
                c.wc_loan = total * x / sum.max(1e-12);
            }
        } else if cfg.opening.loans_by_deposits && total > 0.0 {
            // Milestone 9D (D-177): kerala_full's companies carry no opening loans, so the cutover's firm loans are lost
            // and the banks' residual goes into public debt. This switch opens them as working-capital loans spread like
            // the companies' deposits. OFF in kerala_full: the boot calibration does not absorb them (month-0 GDP -11%).
            let dep: f64 = companies.iter().map(|c| c.deposits.max(0.0)).sum();
            for c in &mut companies {
                c.wc_loan = total * c.deposits.max(0.0) / dep.max(1e-12);
            }
        }
    }
    let p = &cfg.portfolio;
    let household: f64 = wealth.iter().sum();
    // Financial holdings are the cells' wealth; gold sits beside them as a quantity.
    let split: Vec<f64> = (0..4).map(|a| household * p.share0[a] / (1.0 - p.share0[4])).collect();
    let gold_qty = household * p.share0[4] / (1.0 - p.share0[4]) / p.gold_price;
    let equity: f64 = cfg.banks.iter().map(|b| b.opening_equity).sum();

    let mut ledger = LedgerMatrix::default();
    let opening_bond_share;
    {
        use Institution::*;
        use Instrument::*;
        let o = &cfg.opening;
        // Notes are backed by central-bank holdings of public debt.
        ledger.issue(Hh, Rbk, Cur, split[0]);
        ledger.issue(Rbk, Gov, GovBond, split[0]);
        ledger.issue(Hh, Bank, Dep, split[1]);
        ledger.issue(Hh, Gov, SmallSav, split[2]);
        ledger.issue(Hh, Inf, InfClaim, split[3]);
        ledger.issue(Inf, Bank, Dep, split[3]);
        ledger.issue(Firm, Bank, Dep, o.firm_deposits);
        ledger.issue(Gov, Bank, Dep, o.gov_deposits);
        ledger.issue(Rbk, Row, Fx, o.fx_reserves);
        ledger.issue(Bank, Rbk, Res, o.fx_reserves);
        // Milestone 9A: the external public debt, Row's claim on the Treasury.
        ledger.issue(Row, Gov, ExtDebt, o.gov_ext_debt);
        let wc: f64 = companies.iter().map(|c| c.wc_loan).sum();
        let term: f64 = companies.iter().map(|c| c.term_loan).sum();
        ledger.issue(Bank, Firm, WcLoan, wc);
        ledger.issue(Bank, Firm, TermLoan, term);
        // The banks' other opening asset is public debt, enough to leave them their equity.
        let owed = econ_finance::deposits(&ledger);
        let bonds = owed + equity - o.fx_reserves - wc - term;
        ledger.issue(Bank, Gov, GovBond, bonds);
        opening_bond_share = bonds / owed;
    }
    let finance = FinanceState {
        banks: cfg
            .banks
            .iter()
            .map(|b| BankState {
                id: b.id.clone(),
                deposit_share: b.deposit_share,
                equity: b.opening_equity,
                ..Default::default()
            })
            .collect(),
        companies,
        util_ema: vec![cfg.engine.init_utilisation; nr],
        class_const: econ_finance::class_constants(cfg, levers, &crate::class_wealth(&wealth)),
        gold_qty,
        opening_bond_share,
        ..Default::default()
    };

    let mut prev_output = vec![0.0; ng];
    for (r, q) in cfg.recipes.iter().zip(&rec_output) {
        prev_output[r.output] += q;
    }

    let rec_output_copy = rec_output.clone();
    let ring = |v: &[f64]| v.iter().flat_map(|&x| std::iter::repeat(x).take(RING)).collect::<Vec<f64>>();
    let payout = b.surplus_payout_share.max(1e-12);
    let mut st = EconState {
        month_idx: 0,
        year: cfg.engine.base_year,
        month: cfg.engine.base_month,
        good_price: price,
        good_inventory: cfg.goods.iter().map(|g| g.init_inventory).collect(),
        good_import_ema: cfg
            .goods
            .iter()
            .map(|g| if cfg.engine.plan_net_of_imports && g.importable { g.init_sales * g.armington_share0 } else { 0.0 })
            .collect(),
        good_sales_ema: sales,
        unlocked: Vec::new(),
        good_ration_stock: vec![0.0; ng],
        rec_capacity: cfg.recipes.iter().map(|r| r.init_capacity).collect(),
        rec_output,
        rec_util: vec![cfg.engine.init_utilisation; nr],
        rec_unit_cost: vec![0.0; nr],
        rec_condition: vec![1.0; nr],
        rec_supply_factor: vec![1.0; nr],
        good_prev_output: prev_output,
        finance,
        world: econ_world::init(cfg, levers[cfg.core.tariff]),
        hh_persons: cfg.cells.persons.clone(),
        hh_adult_equiv: cfg.cells.adult_equiv.clone(),
        hh_inc_ring: ring(&cfg.cells.income0),
        // Milestone 8.5 (D-132, `cutover.hh_anchor`): the trailing year opens at the boot month's realised SoL.
        hh_sol_ring: if cfg.cells.sol0.len() == N_CELLS { ring(&cfg.cells.sol0) } else { ring(&sol) },
        hh_sol_ema: sol,
        hh_ye: ye,
        hh_money_gap: econ_finance::holdings(&ledger, 0.0).iter().sum::<f64>() - wealth.iter().sum::<f64>(),
        hh_wealth: wealth,
        cum_hh_rounding_adj: 0.0,
        ledger,
        cpi: 1.0,
        cpi_ring: [1.0; RING],
        wage_index: 1.0,
        fiscal: opening_fiscal(cfg),
        fsc: Default::default(),
        bop: Default::default(),
        plan: Default::default(),
        book: Default::default(),
        xinv: Default::default(),
        learn_q: Vec::new(),
        chitty: Vec::new(),
        svc: Default::default(),
        cluster: Default::default(),
        pov: Default::default(),
        b64: Default::default(),
        b65: Default::default(),
        b65b: Default::default(),
        good_unmet: vec![0.0; ng],
        food_import_bill: 0.0,
        firm_surplus: cfg.cells.opening_surplus / payout,
        labour: econ_labour::init(cfg, &rec_output_copy, &cfg.cells.persons),
        construction: econ_construction::init(cfg),
        spatial: if cfg.spatial.on { econ_spatial::init(cfg) } else { SpatialState::default() },
        good_avail_curr: Vec::new(),
        good_avail_target: Vec::new(),
        good_avail_start: Vec::new(),
        good_avail_progress: Vec::new(),
        good_avail_ramp_months: Vec::new(),
        hh_class_assets: [[0.0; N_ASSETS]; econ_finance::N_CLASSES],
        hh_class_gap: [0.0; econ_finance::N_CLASSES],
    };
    crate::external::class_open(cfg, &mut st);
    if let Some(rg) = cfg.ration_good {
        st.good_ration_stock[rg] =
            cfg.engine.ration_stock_months * hh::ration_entitlement(cfg, &st, levers).iter().sum::<f64>();
    }
    (st, weights)
}

/// Milestone 8.5 (D-133, `fiscal.cutover_anchor`): the plan envelope's base is the boot month's GDP (found by the
/// refine passes; the opening income before them), so the first month buys the plan the months after it buy; the
/// revenue base is the first twelve months' mean (`rev_ring`). Off: both are taken from the first month's output.
fn opening_fiscal(cfg: &CompiledConfig) -> FiscalState {
    let mut f = FiscalState::default();
    if cfg.fiscal.cutover_anchor {
        f.gdp0 = if cfg.fiscal.gdp_anchor > 0.0 { cfg.fiscal.gdp_anchor } else { cfg.cells.income0.iter().sum() };
        f.rev_ring = Vec::with_capacity(RING);
    }
    f
}
