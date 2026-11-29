//! Boot calibration of a catalogue without capacities (`calibrate_capacity` recipes, `kerala_full/1`): opening
//! capacities, inventories, facility sizes and the opening wage and surplus income, solved so that the cutover
//! month's supply meets its demand at base prices.
//!
//! Demand: household spending of the opening cells (the same rule as the cutover state), the plan envelope's good,
//! replacement and housing construction materials when the construction rules are on, and intermediate use
//! (Leontief, iterated). Exportable output adds its CET share; importable demand is met at home by one minus its
//! Armington share. Output of a good is split evenly over its 1961 recipes. The opening wage bill and distributed
//! surplus are then reset from that output and the whole is repeated to a fixed point (income -> demand -> output
//! -> income). This is the Milestone 6 calibrator's first pass only; by-products are not netted.
use econ_config::{CompiledConfig, Mode};
use econ_households as hh;
use econ_types::*;

const LAKH: f64 = 1e5;
const TINY: f64 = 1e-12;

/// Requirements per unit of output at base prices, by recipe.
fn requirements(cfg: &CompiledConfig) -> Vec<Vec<(usize, f64)>> {
    cfg.recipes
        .iter()
        .map(|r| {
            let mut v: Vec<(usize, f64)> = r.essential.iter().map(|i| (i.good, i.qty)).collect();
            for g in &r.ces {
                let total: f64 = g.items.iter().map(|x| x.1).sum();
                v.extend(g.items.iter().map(|&(good, a)| (good, g.qty * a / total.max(TINY))));
            }
            v
        })
        .collect()
}

fn household_spend(cfg: &CompiledConfig, levers: &[f64]) -> Vec<f64> {
    let b = &cfg.buffer;
    let price: Vec<f64> = cfg.goods.iter().map(|g| g.base_price).collect();
    let cons = hh::consumer_prices(cfg, &price, levers);
    let p_floor = hh::floor_price(cfg, &cons, levers);
    let mut spend_by_good = vec![0.0; cfg.goods.len()];
    let mut shares = vec![0.0; cfg.needs.len()];
    let mut ces = Vec::new();
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        let ye = cfg.cells.income0[i];
        let wealth = cfg.cells.wealth0.get(i).copied().unwrap_or(12.0 * b.by_class.lambda[k] * ye);
        let floor = cfg.cells.adult_equiv[i] * hh::subsistence_rs(cfg, i) * p_floor / LAKH;
        let spend = (floor + b.by_class.alpha1[k] * (ye - floor).max(0.0)).min(ye + b.draw_psi * wealth);
        let sol = spend * LAKH / (cfg.cells.adult_equiv[i] * hh::subsistence_rs(cfg, i));
        hh::need_shares(cfg, sol, &mut shares);
        for (n, need) in cfg.needs.iter().enumerate() {
            hh::ces_shares(cfg, n, &cons, &mut ces);
            for (j, x) in need.goods.iter().enumerate() {
                spend_by_good[x.0] += spend * shares[n] * ces[j] / cons[x.0].max(TINY);
            }
        }
    }
    spend_by_good
}

/// Materials, in units, that construction asks for at the cutover: replacement of the plant and private houses.
fn construction_demand(cfg: &CompiledConfig, levers: &[f64], cap: &[f64], income: f64) -> Vec<f64> {
    let mut d = vec![0.0; cfg.goods.len()];
    if levers[cfg.core.construction_on] <= 0.5 {
        return d;
    }
    let c = &cfg.construction;
    let mut add = |a: usize, value: f64| {
        let arch = &c.archetypes[a];
        for &(g, s) in &arch.bom {
            d[g] += value * (arch.materials - arch.fx_share).max(0.0) * s / cfg.goods[g].base_price;
        }
    };
    for (r, rec) in cfg.recipes.iter().enumerate() {
        if let Some(a) = c.recipe_archetype[r] {
            let value = cap[r] * econ_firms::capital_per_unit(cfg, r) * rec.dep_annual / 12.0;
            add(a, value);
        }
    }
    let res = c.p.res_income_share * income;
    for &(a, s) in &c.res_mix {
        add(a, res * s);
    }
    d
}

pub(crate) fn calibrate(cfg: &mut CompiledConfig, levers: &[f64]) {
    if !cfg.recipes.iter().any(|r| r.calibrate) {
        return;
    }
    let (ng, nr) = (cfg.goods.len(), cfg.recipes.len());
    let req = requirements(cfg);
    let makers: Vec<Vec<usize>> =
        (0..ng).map(|g| (0..nr).filter(|&r| cfg.recipes[r].output == g && cfg.recipes[r].calibrate).collect()).collect();
    let util = cfg.engine.init_utilisation;
    let mut cap = vec![0.0; nr];
    let mut x = vec![0.0; ng];
    // Home use (final and intermediate) by good: the base of opening stocks, imported goods included.
    let mut used = vec![0.0; ng];
    // Port units of a unit of trade by good: sea share of its import and export regions times port intensity.
    let w = &cfg.world;
    let sea = |weights: &[f64]| -> f64 {
        let t: f64 = weights.iter().sum();
        if t <= TINY { 1.0 } else { weights.iter().zip(&w.regions).map(|(a, r)| a * r.port_share).sum::<f64>() / t }
    };
    let port_unit: Vec<(f64, f64)> = (0..ng)
        .map(|g| match w.of_good[g].map(|c| &w.commodities[c]) {
            Some(c) => (cfg.goods[g].port_intensity * sea(&c.supply_w), cfg.goods[g].port_intensity * sea(&c.demand_w)),
            None => (0.0, 0.0),
        })
        .collect();
    let port = w.port_good;
    for _round in 0..60 {
        let income: f64 = cfg.cells.income0.iter().sum();
        let mut fin = household_spend(cfg, levers);
        fin[cfg.plan_good] += cfg.fiscal.min_share_gdp * income / cfg.goods[cfg.plan_good].base_price;
        for (f, c) in fin.iter_mut().zip(construction_demand(cfg, levers, &cap, income)) {
            *f += c;
        }
        // Gross output by good: home share of final and intermediate use, plus exports.
        for _ in 0..200 {
            let mut use_ = fin.clone();
            for g in 0..ng {
                for &r in &makers[g] {
                    for &(h, a) in &req[r] {
                        use_[h] += a * x[g] / makers[g].len() as f64;
                    }
                }
            }
            // The port handles the month's trade.
            let mut port_use = 0.0;
            for g in 0..ng {
                let good = &cfg.goods[g];
                let imports = if good.importable { use_[g] * good.armington_share0 } else { 0.0 };
                let exports = if good.exportable { x[g] * good.cet_share0 } else { 0.0 };
                port_use += imports * port_unit[g].0 + exports * port_unit[g].1;
            }
            use_[port] += port_use;
            used.copy_from_slice(&use_);
            let mut change = 0.0_f64;
            for g in 0..ng {
                let good = &cfg.goods[g];
                let home = if good.importable { 1.0 - good.armington_share0 } else { 1.0 };
                let exports = if good.exportable { 1.0 / (1.0 - good.cet_share0).max(0.05) } else { 1.0 };
                let new = if makers[g].is_empty() { 0.0 } else { use_[g] * home * exports };
                change = change.max((new - x[g]).abs());
                x[g] = new;
            }
            if change < 1e-9 {
                break;
            }
        }
        // Capacities, and the opening wage bill and surplus they imply.
        let (mut wages, mut margin) = (0.0, 0.0);
        for g in 0..ng {
            for &r in &makers[g] {
                let rec = &cfg.recipes[r];
                let out = x[g] / makers[g].len() as f64;
                cap[r] = match rec.mode {
                    Mode::SupplyLed => out / rec.umax.max(TINY),
                    Mode::DemandLed => out / util,
                };
                wages += out * rec.wage_per_unit;
                margin += out * cfg.goods[g].base_price * rec.markup / (1.0 + rec.markup);
            }
        }
        let surplus = margin * cfg.buffer.surplus_payout_share;
        let old: f64 = cfg.cells.income0.iter().sum();
        set_opening_income(cfg, wages, surplus);
        let new: f64 = cfg.cells.income0.iter().sum();
        if (new - old).abs() < 1e-6 * new.max(1.0) {
            break;
        }
    }
    for (r, rec) in cfg.recipes.iter_mut().enumerate() {
        if rec.calibrate {
            rec.init_capacity = cap[r];
        }
    }
    for g in 0..ng {
        let good = &mut cfg.goods[g];
        if good.storable {
            good.init_inventory = good.inv_target_months * used[g];
        }
        // Sales open at home use, so a wholly imported good's target stock is not zero (E-1).
        good.init_sales = used[g];
        let (mut num, mut den) = (0.0, 0.0);
        for r in cfg.recipes.iter().filter(|r| r.output == g) {
            num += r.markup * r.init_capacity;
            den += r.init_capacity;
        }
        good.markup = if den > 0.0 { num / den } else { 0.0 };
    }
    scale_opening_finance(cfg);
    // Facilities given as shares of their recipe's capacity.
    let recipe_cap: Vec<(String, f64)> = cfg.recipes.iter().map(|r| (r.id.clone(), r.init_capacity)).collect();
    for c in &mut cfg.companies {
        for f in &mut c.facilities {
            if let Some(s) = f.capacity_share {
                f.capacity = s * recipe_cap.iter().find(|x| x.0 == f.recipe).map_or(0.0, |x| x.1);
            }
        }
    }
}

/// Opening financial positions sized to the calibrated economy (Milestone 5.5): firm deposits as months of gross
/// operating cost, bank equity as a share of opening deposits (households', informal lenders', firms', the
/// Treasury's), split by deposit share.
fn scale_opening_finance(cfg: &mut CompiledConfig) {
    if let Some(months) = cfg.opening.deposit_months {
        let util = cfg.engine.init_utilisation;
        let cost: f64 = cfg
            .recipes
            .iter()
            .map(|r| {
                let out = match r.mode {
                    Mode::SupplyLed => r.init_capacity,
                    Mode::DemandLed => r.init_capacity * util,
                };
                out * cfg.goods[r.output].base_price / (1.0 + r.markup)
            })
            .sum();
        cfg.opening.firm_deposits = months * cost;
    }
    if let Some(share) = cfg.opening.bank_equity_share {
        let b = &cfg.buffer;
        let wealth: f64 = (0..N_CELLS)
            .map(|i| {
                let k = cell_dims(i).3;
                cfg.cells.wealth0.get(i).copied().unwrap_or(12.0 * b.by_class.lambda[k] * cfg.cells.income0[i])
            })
            .sum();
        let p = &cfg.portfolio;
        let hh = wealth * (p.share0[1] + p.share0[3]) / (1.0 - p.share0[4]);
        let deposits = hh + cfg.opening.firm_deposits + cfg.opening.gov_deposits;
        let weights: f64 = cfg.banks.iter().map(|b| b.deposit_share).sum();
        for bank in &mut cfg.banks {
            bank.opening_equity = share * deposits * bank.deposit_share / weights.max(TINY);
        }
    }
}

/// Opening disposable income of every cell from the wage bill and distributed surplus (public payroll and
/// remittances as configured).
fn set_opening_income(cfg: &mut CompiledConfig, wages: f64, surplus: f64) {
    let pit = cfg.buffer.by_class.pit_rate;
    let c = &mut cfg.cells;
    let public = c.opening_public;
    for i in 0..N_CELLS {
        let s = c.income_shares[i];
        let k = cell_dims(i).3;
        c.income0[i] = (s[0] * wages + s[1] * surplus + s[2] * public) * (1.0 - pit[k]);
    }
    c.opening_surplus = surplus;
}
