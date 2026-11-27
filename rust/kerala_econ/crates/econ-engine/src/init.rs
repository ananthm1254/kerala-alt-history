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
        wealth[i] = 12.0 * b.by_class.lambda[k] * ye[i];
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

    let mut ledger = LedgerMatrix::default();
    {
        use Institution::*;
        use Instrument::*;
        let o = &cfg.opening;
        let household: f64 = wealth.iter().sum();
        ledger.issue(Hh, Bank, Dep, household);
        ledger.issue(Firm, Bank, Dep, o.firm_deposits);
        ledger.issue(Gov, Bank, Dep, o.gov_deposits);
        ledger.issue(Rbk, Row, Fx, o.fx_reserves);
        ledger.issue(Bank, Rbk, Res, o.fx_reserves);
        // The banks' other opening asset is public debt.
        ledger.issue(Bank, Gov, GovBond, household + o.firm_deposits + o.gov_deposits - o.fx_reserves);
    }

    let mut prev_output = vec![0.0; ng];
    for (r, q) in cfg.recipes.iter().zip(&rec_output) {
        prev_output[r.output] += q;
    }

    let ring = |v: &[f64]| v.iter().flat_map(|&x| std::iter::repeat(x).take(RING)).collect::<Vec<f64>>();
    let payout = b.surplus_payout_share.max(1e-12);
    let mut st = EconState {
        month_idx: 0,
        year: cfg.engine.base_year,
        month: cfg.engine.base_month,
        good_price: price,
        good_inventory: cfg.goods.iter().map(|g| g.init_inventory).collect(),
        good_sales_ema: sales,
        good_ration_stock: vec![0.0; ng],
        rec_capacity: cfg.recipes.iter().map(|r| r.init_capacity).collect(),
        rec_output,
        rec_util: vec![cfg.engine.init_utilisation; nr],
        rec_unit_cost: vec![0.0; nr],
        rec_condition: vec![1.0; nr],
        rec_supply_factor: vec![1.0; nr],
        good_prev_output: prev_output,
        world: econ_world::init(cfg, levers[cfg.core.tariff]),
        hh_persons: cfg.cells.persons.clone(),
        hh_adult_equiv: cfg.cells.adult_equiv.clone(),
        hh_inc_ring: ring(&cfg.cells.income0),
        hh_sol_ring: ring(&sol),
        hh_sol_ema: sol,
        hh_ye: ye,
        hh_money_gap: ledger.get(Institution::Hh, Instrument::Dep) - wealth.iter().sum::<f64>(),
        hh_wealth: wealth,
        ledger,
        cpi: 1.0,
        cpi_ring: [1.0; RING],
        wage_index: 1.0,
        firm_surplus: cfg.cells.opening_surplus / payout,
    };
    if let Some(rg) = cfg.ration_good {
        st.good_ration_stock[rg] =
            cfg.engine.ration_stock_months * hh::ration_entitlement(cfg, &st, levers).iter().sum::<f64>();
    }
    (st, weights)
}
