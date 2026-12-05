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

/// The opening cells' SoL and spending under the cutover spend rule (`household_spend`'s rule).
fn opening_sol(cfg: &CompiledConfig, levers: &[f64]) -> Vec<(f64, f64)> {
    let b = &cfg.buffer;
    let price: Vec<f64> = cfg.goods.iter().map(|g| g.base_price).collect();
    let cons = hh::consumer_prices(cfg, &price, levers);
    let p_floor = hh::floor_price(cfg, &cons, levers);
    (0..N_CELLS)
        .map(|i| {
            let k = cell_dims(i).3;
            let ye = cfg.cells.income0[i];
            let wealth = cfg.cells.wealth0.get(i).copied().unwrap_or(12.0 * b.by_class.lambda[k] * ye);
            let floor = cfg.cells.adult_equiv[i] * hh::subsistence_rs(cfg, i) * p_floor / LAKH;
            let spend = (floor + b.by_class.alpha1[k] * (ye - floor).max(0.0)).min(ye + b.draw_psi * wealth);
            (spend * LAKH / (cfg.cells.adult_equiv[i] * hh::subsistence_rs(cfg, i)), spend)
        })
        .collect()
}

/// Milestone 9A (D-145, `households.need_food_share_target`): the tier-axis scale at which the opening households
/// spend the target share of their budgets on the food and fuel needs (bisection on the log scale; the share falls
/// as the scale shrinks). Returns the share reached.
pub(crate) fn solve_need_scale(cfg: &mut CompiledConfig, levers: &[f64]) -> f64 {
    let target = cfg.households.need_food_share_target;
    let food: Vec<usize> = cfg.households.food_needs.iter().filter_map(|n| cfg.need_id(n)).collect();
    if target <= 0.0 || food.is_empty() {
        return 0.0;
    }
    let cells = opening_sol(cfg, levers);
    let mut shares = vec![0.0; cfg.needs.len()];
    let mut share_at = |cfg: &mut CompiledConfig, k: f64| {
        cfg.households.need_sol_scale = k;
        let (mut num, mut den) = (0.0, 0.0);
        for &(sol, spend) in &cells {
            hh::need_shares(cfg, sol, &mut shares);
            num += spend * food.iter().map(|&n| shares[n]).sum::<f64>();
            den += spend;
        }
        num / den.max(TINY)
    };
    let (mut lo, mut hi) = (0.25_f64.ln(), 8.0_f64.ln());
    for _ in 0..60 {
        let mid = 0.5 * (lo + hi);
        if share_at(cfg, mid.exp()) < target {
            lo = mid;
        } else {
            hi = mid;
        }
    }
    share_at(cfg, (0.5 * (lo + hi)).exp())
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

/// Core v3's five import groups (Milestone 7): food_essential, energy_fuel, intermediate, capital_machinery,
/// consumer (luxury folded in). Energy goods carry the engine's `intermediate` licence class.
pub(crate) const N_IMPORT_GROUPS: usize = 5;
/// Core v3's export groups (plantations, coconut and coir, cashew, other), after the import groups in a correction.
pub(crate) const N_EXPORT_GROUPS: usize = 4;
pub(crate) const N_CORR: usize = N_IMPORT_GROUPS + N_EXPORT_GROUPS;

pub(crate) fn import_group(good: &econ_config::Good) -> usize {
    // Milestone 8.5 (D-134): by the group Core v3 counts the good in, which can differ from its licence class.
    match good.trade_group {
        0 => 0,
        1 => {
            if good.energy {
                1
            } else {
                2
            }
        }
        2 => 3,
        _ => 4,
    }
}

/// Import targets by group for the calibrator, Rs lakh a month: Core v3's by group, scaled to its total when one
/// is given, times the runtime correction `corr` (D-106). Empty when the cutover has no groups.
pub(crate) fn group_targets(cfg: &CompiledConfig, corr: &[f64]) -> Vec<f64> {
    let g = &cfg.cutover.imports_by_group;
    if g.len() != N_IMPORT_GROUPS {
        return Vec::new();
    }
    let sum: f64 = g.iter().sum();
    let scale = if cfg.cutover.imports_total > TINY && sum > TINY { cfg.cutover.imports_total / sum } else { 1.0 };
    g.iter().zip(corr).map(|(x, c)| x * scale * c).collect()
}

pub(crate) fn calibrate(cfg: &mut CompiledConfig, levers: &[f64]) {
    calibrate_with(cfg, levers, &[1.0; N_CORR]);
}

pub(crate) fn calibrate_with(cfg: &mut CompiledConfig, levers: &[f64], corr: &[f64; N_CORR]) {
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
    keep_table_distribution(cfg);
    // Pass 1 sizes supply to demand at base prices; pass 2 (a cutover with export targets) re-solves the opening CET
    // shares to Core v3's exports by sector and sizes supply again, until exports match.
    let passes = if cfg.cutover.export_by_sector.len() == N_LEGACY_SECTORS { 30 } else { 1 };
    for pass in 0..passes {
    if pass > 0 && !(solve_cet(cfg, &x, &corr[N_IMPORT_GROUPS..]) | solve_imports(cfg, &used, &corr[..N_IMPORT_GROUPS])) {
        break;
    }
    for _round in 0..60 {
        let income: f64 = cfg.cells.income0.iter().sum();
        solve_res_share(cfg, income);
        solve_need_scale(cfg, levers);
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
    }
    for (r, rec) in cfg.recipes.iter_mut().enumerate() {
        if rec.calibrate {
            rec.init_capacity = cap[r];
        }
    }
    for g in 0..ng {
        let good = &mut cfg.goods[g];
        // The opening stock is the target the market keeps: months of its sales, which for an exportable include
        // what goes abroad (the same basis as the opening sales EMA, `init.rs`).
        if good.storable {
            good.init_inventory = good.inv_target_months * if cfg.engine.plan_net_of_imports { used[g].max(x[g]) } else { used[g] };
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

/// Milestone 9A.5 (D-155, `labour.wage_solve_divisions`): each named division's earnings per person (`wage_rel`) so
/// that the opening plant (capacity at its opening utilisation) and the public payroll employ its data labour force
/// less `wage_solve_unemp`. Returns the largest relative move.
pub(crate) fn solve_division_wages(cfg: &mut CompiledConfig) -> f64 {
    let p = &cfg.labour.p;
    if p.wage_solve_divisions.is_empty() {
        return 0.0;
    }
    let util = cfg.engine.init_utilisation;
    let nk = cfg.labour.divisions.len();
    let ppu = econ_labour::persons_per_unit(cfg);
    let public = econ_labour::public_posts(cfg, cfg.cells.opening_public, 1.0);
    let people: f64 = cfg.cells.persons.iter().sum();
    let mut worst = 0.0_f64;
    let targets: Vec<usize> = p
        .wage_solve_divisions
        .iter()
        .filter_map(|id| cfg.labour.divisions.iter().position(|d| &d.id == id))
        .collect();
    let (wa, u) = (p.working_age_share, p.wage_solve_unemp.clamp(0.0, 0.9));
    for k in targets {
        let mut demand = public[k];
        for (r, rec) in cfg.recipes.iter().enumerate() {
            let out = match rec.mode {
                Mode::SupplyLed => rec.init_capacity * rec.umax,
                Mode::DemandLed => rec.init_capacity * util,
            };
            demand += out * ppu[r * nk + k];
        }
        let d = &cfg.labour.divisions[k];
        let supply = people * wa * d.share_1961 * d.lfpr0 * (1.0 - u);
        if demand > TINY && supply > TINY {
            let k_move = demand / supply;
            worst = worst.max((k_move - 1.0).abs());
            cfg.labour.divisions[k].wage_rel *= k_move;
        }
    }
    worst
}

/// Milestone 9A.5 (D-156, `cutover.energy_intensity_solve`): the share `k` of the base-era recipes' energy-input
/// coefficients (goods in Core v3's energy import group with no home maker) at which intermediate plus final energy
/// use meets that group's import target. The freed cost share moves into each recipe's margin (`m = s / (1 - s)` on
/// the margin share `s`), so the recipe's price at base prices is unchanged. Returns true when it moved (k < 0.995).
pub(crate) fn solve_energy_intensity(cfg: &mut CompiledConfig, corr: &[f64]) -> bool {
    if !cfg.cutover.energy_intensity_solve {
        return false;
    }
    let targets = group_targets(cfg, &corr[..N_IMPORT_GROUPS]);
    if targets.len() != N_IMPORT_GROUPS {
        return false;
    }
    let ng = cfg.goods.len();
    let made: Vec<bool> = (0..ng).map(|g| cfg.recipes.iter().any(|r| r.output == g && r.calibrate)).collect();
    let energy: Vec<bool> =
        (0..ng).map(|g| cfg.goods[g].importable && import_group(&cfg.goods[g]) == 1 && !made[g]).collect();
    let util = cfg.engine.init_utilisation;
    let used: f64 = (0..ng).filter(|&g| energy[g]).map(|g| cfg.goods[g].init_sales * cfg.goods[g].base_price).sum();
    let mut inter = 0.0;
    for r in cfg.recipes.iter().filter(|r| r.calibrate) {
        let out = match r.mode {
            Mode::SupplyLed => r.init_capacity * r.umax,
            Mode::DemandLed => r.init_capacity * util,
        };
        inter += out * r.essential.iter().filter(|i| energy[i.good]).map(|i| i.qty * cfg.goods[i.good].base_price).sum::<f64>();
    }
    let fin = (used - inter).max(0.0);
    if inter <= TINY {
        return false;
    }
    // ASSUMPTION (D-156): 1961 technology used at least 40% of the research fuel intensity; final energy use alone
    // can exceed the target, which intermediate scaling cannot then reach. Applied once (no compounding).
    let k = ((targets[1] - fin) / inter).clamp(cfg.cutover.energy_intensity_floor.clamp(0.0, 1.0), 1.0);
    cfg.cutover.energy_intensity_solve = false;
    if std::env::var("KE_CAL_DEBUG").is_ok() {
        eprintln!("ENERGY used {used:.1} inter {inter:.1} final {fin:.1} target {:.1} k {k:.3}", targets[1]);
    }
    if k > 0.995 {
        return false;
    }
    for r in cfg.recipes.iter_mut().filter(|r| r.calibrate) {
        let p_out = cfg.goods[r.output].base_price.max(TINY);
        let mut freed = 0.0;
        for i in r.essential.iter_mut().filter(|i| energy[i.good]) {
            freed += (1.0 - k) * i.qty * cfg.goods[i.good].base_price / p_out;
            i.qty *= k;
        }
        if freed > 0.0 {
            let s = r.markup / (1.0 + r.markup) + freed;
            r.markup = s / (1.0 - s).max(1e-6);
        }
    }
    true
}

/// Pass 2 of the cutover (Milestone 6): rescales each calibrated good's makers, opening stock and sales to the home
/// demand the engine's own first month showed (`o`), then resets the opening wage and surplus income to the new
/// output. Returns false once every good is within 0.2%.
pub(crate) fn refine(cfg: &mut CompiledConfig, o: &MonthlyOutput) -> bool {
    let ng = cfg.goods.len();
    let util = cfg.engine.init_utilisation;
    let mut worst = 0.0_f64;
    let mut k = vec![1.0; ng];
    for g in 0..ng {
        let used = cfg.goods[g].init_sales;
        let home = (o.good_demand[g] - o.good_exports[g]).max(0.0);
        if used > TINY && home > TINY && cfg.recipes.iter().any(|r| r.output == g && r.calibrate) {
            // Damped: half the gap a round.
            k[g] = (home / used).clamp(0.5, 2.0).sqrt();
            worst = worst.max((home / used - 1.0).abs());
            let good = &mut cfg.goods[g];
            good.init_sales *= k[g];
            good.init_inventory *= k[g];
        }
    }
    if std::env::var("KE_CAL_DEBUG").is_ok() {
        eprintln!("REFINE worst gap {worst:.4}");
    }
    if worst < 0.002 {
        return false;
    }
    let (mut wages, mut margin) = (0.0, 0.0);
    for r in cfg.recipes.iter_mut() {
        if r.calibrate {
            r.init_capacity *= k[r.output];
        }
        let out = match r.mode {
            Mode::SupplyLed => r.init_capacity * r.umax,
            Mode::DemandLed => r.init_capacity * util,
        };
        wages += out * r.wage_per_unit;
        margin += out * cfg.goods[r.output].base_price * r.markup / (1.0 + r.markup);
    }
    let surplus = margin * cfg.buffer.surplus_payout_share;
    set_opening_income(cfg, wages, surplus);
    scale_opening_finance(cfg);
    let recipe_cap: Vec<(String, f64)> = cfg.recipes.iter().map(|r| (r.id.clone(), r.init_capacity)).collect();
    for c in &mut cfg.companies {
        for f in &mut c.facilities {
            if let Some(s) = f.capacity_share {
                f.capacity = s * recipe_cap.iter().find(|x| x.0 == f.recipe).map_or(0.0, |x| x.1);
            }
        }
    }
    true
}

/// Milestone 8.5 (D-132, `cutover.hh_anchor`): the boot month's wage and property income paid to households over
/// the wage bill and surplus the opening income was set from become the opening income's correction
/// (`cells.income_paid`): the calibration's surplus is the whole margin, but households are paid it after corporate
/// tax, the state's and outside owners' shares and interest, and construction crews' wages come on top of the wage
/// bill. Its realised SoL becomes the opening SoL ring. Returns true once both corrections move under 0.1%.
pub(crate) fn anchor_households(cfg: &mut CompiledConfig, o: &MonthlyOutput) -> bool {
    let [wages, surplus] = cfg.cells.income_cal;
    if o.cell_sol.len() != N_CELLS || wages <= TINY || surplus <= TINY {
        return true;
    }
    let new = [o.hh_wage_income / wages, o.hh_property_income / surplus];
    let old = cfg.cells.income_paid;
    let gap = (0..2).map(|j| (new[j] / old[j].max(TINY) - 1.0).abs()).fold(0.0, f64::max);
    if std::env::var("KE_CAL_DEBUG").is_ok() {
        eprintln!("HH ANCHOR paid {new:.4?} (was {old:.4?}) gap {gap:.5}");
    }
    cfg.cells.income_paid = new;
    cfg.cells.sol0 = o.cell_sol.clone();
    set_opening_income(cfg, wages, surplus);
    gap < 1e-3
}

/// Milestone 6: spread wage, surplus and public income over the cells so that their disposable income keeps the
/// table's distribution (net of each class's income tax); `set_opening_income` then rescales its level.
fn keep_table_distribution(cfg: &mut CompiledConfig) {
    if !cfg.cells.keep_table {
        return;
    }
    let pit = cfg.buffer.by_class.pit_rate;
    let c = &mut cfg.cells;
    let w: Vec<f64> = (0..N_CELLS).map(|i| c.income0[i] / (1.0 - pit[cell_dims(i).3]).max(TINY)).collect();
    let total: f64 = w.iter().sum();
    if total <= TINY {
        return;
    }
    for i in 0..N_CELLS {
        for src in 0..3 {
            c.income_shares[i][src] = w[i] / total;
        }
    }
    // D-97: each class's buffer-stock target is the wealth it holds at the cutover, so households neither save
    // nor run down toward a placeholder target from month 1.
    if !c.wealth0.is_empty() {
        let (mut wk, mut yk) = ([0.0; 6], [0.0; 6]);
        for i in 0..N_CELLS {
            let k = cell_dims(i).3;
            wk[k] += c.wealth0[i];
            yk[k] += c.income0[i];
        }
        for k in 0..6 {
            if yk[k] > TINY && wk[k] > TINY {
                cfg.buffer.by_class.lambda[k] = wk[k] / (12.0 * yk[k]);
            }
        }
    }
}

/// Exports by legacy sector at base prices of the calibrated output `x`.
pub(crate) fn exports_by_sector(cfg: &CompiledConfig, x: &[f64]) -> Vec<f64> {
    let mut e = vec![0.0; N_LEGACY_SECTORS];
    for (g, good) in cfg.goods.iter().enumerate() {
        if good.exportable {
            e[cfg.sectors[good.sector.0 as usize].legacy] += x[g] * good.cet_share0 * good.base_price;
        }
    }
    e
}

/// Core v3's export groups over the legacy sectors: plantations, coconut and coir, cashew each on its own; every
/// other sector is v3's one "other" group (v3 books no service exports).
pub(crate) fn export_group(sector: usize) -> usize {
    match sector {
        1..=3 => sector,
        _ => 0,
    }
}

/// Pass 2: scales the exportables' opening CET shares of each of v3's export groups toward its exports (damped,
/// capped at 0.9). Returns false once every group is within 1% (or cannot move).
fn solve_cet(cfg: &mut CompiledConfig, x: &[f64], corr: &[f64]) -> bool {
    let by_sector = exports_by_sector(cfg, x);
    let (mut now, mut target) = ([0.0; 4], [0.0; 4]);
    for s in 0..N_LEGACY_SECTORS {
        now[export_group(s)] += by_sector[s];
        target[export_group(s)] += cfg.cutover.export_by_sector[s];
    }
    // Milestone 7 (D-106): the runtime correction of each group.
    for (t, c) in target.iter_mut().zip(corr) {
        *t *= c;
    }
    if std::env::var("KE_CAL_DEBUG").is_ok() {
        eprintln!("CET pass: exports {now:.0?} target {target:.0?}");
    }
    let mut moved = false;
    for grp in 0..4 {
        if now[grp] <= TINY || (now[grp] - target[grp]).abs() <= 0.01 * target[grp].max(1.0) {
            continue;
        }
        // Exports e = x c with x = h / (1 - c): to move e by k at fixed home use h, c' / (1 - c') = k c / (1 - c);
        // damped, since home use moves with the income exports earn.
        let k = (target[grp] / now[grp]).clamp(0.5, 2.0).powf(0.45);
        for g in 0..cfg.goods.len() {
            let good = &mut cfg.goods[g];
            if good.exportable && export_group(cfg.sectors[good.sector.0 as usize].legacy) == grp {
                let odds = k * good.cet_share0 / (1.0 - good.cet_share0).max(TINY);
                let new = (odds / (1.0 + odds)).clamp(0.0, 0.9);
                if (new - good.cet_share0).abs() > 1e-9 {
                    moved = true;
                }
                good.cet_share0 = new;
            }
        }
    }
    moved
}

/// Pass 2: scales every importable's opening Armington odds by one factor toward Core v3's total imports (damped,
/// capped at 0.95). Returns false once within 1%.
fn solve_imports(cfg: &mut CompiledConfig, used: &[f64], corr: &[f64]) -> bool {
    let groups = group_targets(cfg, corr);
    if !groups.is_empty() {
        return solve_group_imports(cfg, used, &groups);
    }
    let target = cfg.cutover.imports;
    if target <= TINY {
        return false;
    }
    let now: f64 = cfg
        .goods
        .iter()
        .zip(used)
        .filter(|(g, _)| g.importable)
        .map(|(g, u)| u * g.armington_share0 * g.base_price)
        .sum();
    if std::env::var("KE_CAL_DEBUG").is_ok() {
        eprintln!("ARM pass: imports {now:.0} target {target:.0}");
    }
    if now <= TINY || (now - target).abs() <= 0.01 * target {
        return false;
    }
    let k = (target / now).clamp(0.5, 2.0).powf(0.5);
    for g in cfg.goods.iter_mut().filter(|g| g.importable) {
        let odds = k * g.armington_share0 / (1.0 - g.armington_share0).max(TINY);
        g.armington_share0 = (odds / (1.0 + odds)).clamp(0.0, 0.95);
    }
    true
}

/// Milestone 7 (D-106): one Armington factor per import group, toward the group targets (damped, capped at 0.95).
/// Returns false once every group is within 1% (or cannot move).
fn solve_group_imports(cfg: &mut CompiledConfig, used: &[f64], target: &[f64]) -> bool {
    let mut now = [0.0; N_IMPORT_GROUPS];
    for (g, u) in cfg.goods.iter().zip(used) {
        if g.importable {
            now[import_group(g)] += u * g.armington_share0 * g.base_price;
        }
    }
    if std::env::var("KE_CAL_DEBUG").is_ok() {
        eprintln!("ARM groups: imports {now:.0?} target {target:.0?}");
    }
    let mut moved = false;
    for grp in 0..N_IMPORT_GROUPS {
        if now[grp] <= TINY || (now[grp] - target[grp]).abs() <= 0.01 * target[grp].max(1.0) {
            continue;
        }
        let k = (target[grp] / now[grp]).clamp(0.5, 2.0).powf(0.5);
        for g in cfg.goods.iter_mut().filter(|g| g.importable) {
            if import_group(g) != grp {
                continue;
            }
            let odds = k * g.armington_share0 / (1.0 - g.armington_share0).max(TINY);
            let new = (odds / (1.0 + odds)).clamp(0.0, 0.95);
            if (new - g.armington_share0).abs() > 1e-9 {
                moved = true;
            }
            g.armington_share0 = new;
        }
    }
    moved
}

/// D-90: the private residential share of income whose opening starts replace worn dwellings and add the stock's
/// growth (Rs lakh a month at cutover prices: stock x cost x (depreciation + growth) / 12).
fn solve_res_share(cfg: &mut CompiledConfig, income: f64) {
    let c = &mut cfg.construction;
    if !c.p.res_share_solve || c.res_mix.is_empty() || income <= TINY {
        return;
    }
    let g = c.p.housing_growth_annual;
    let need: f64 =
        (0..c.n_tiers).map(|t| c.housing_stock0[t] * c.dwelling_cost[t] * (c.housing_dep[t] + g) / 12.0).sum();
    c.p.res_income_share = need / income;
}

/// Opening financial positions sized to the calibrated economy (Milestone 5.5): firm deposits as months of gross
/// operating cost, bank equity as a share of opening deposits (households', informal lenders', firms', the
/// Treasury's), split by deposit share.
fn scale_opening_finance(cfg: &mut CompiledConfig) {
    if cfg.opening.totals_fixed {
        // The cutover's totals: deposits stay as exported (`deposit_months` only spreads them), equity is the total,
        // raised where needed to `bank_equity_min_car` of the opening loans (D-94).
        if let Some(total) = cfg.opening.bank_equity {
            let total = total.max(cfg.opening.bank_equity_min_car * cfg.opening.firm_loans.unwrap_or(0.0));
            let weights: f64 = cfg.banks.iter().map(|b| b.deposit_share).sum();
            for bank in &mut cfg.banks {
                bank.opening_equity = total * bank.deposit_share / weights.max(TINY);
            }
        }
        return;
    }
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

/// Milestone 9.5 (D-177 fix, `opening.res_target_at_open`): sets `rbk.res_target_mult`'s default to the banks' opening
/// reserves (the cutover's FX reserves, `init::cutover`) over the cash reserve ratio times their opening deposits
/// (households' and chitty funds' by the portfolio shares, firms', the Treasury's), so the RBK sterilises only reserves
/// above the opening stock. Dated changes of the lever still apply. Returns whether it moved.
pub(crate) fn open_res_target(cfg: &mut CompiledConfig, levers: &[f64]) -> bool {
    let o = &cfg.opening;
    if !o.res_target_at_open || o.fx_reserves <= 0.0 {
        return false;
    }
    let crr = levers[cfg.core.crr].clamp(0.0, 1.0);
    let b = &cfg.buffer;
    let wealth: f64 = (0..N_CELLS)
        .map(|i| {
            let k = cell_dims(i).3;
            cfg.cells.wealth0.get(i).copied().unwrap_or(12.0 * b.by_class.lambda[k] * cfg.cells.income0[i])
        })
        .sum();
    let p = &cfg.portfolio;
    let deposits = wealth * (p.share0[1] + p.share0[3]) / (1.0 - p.share0[4]) + o.firm_deposits + o.gov_deposits;
    let Some(id) = cfg.lever_id("rbk.res_target_mult") else { return false };
    if crr <= 0.0 || deposits <= TINY {
        return false;
    }
    cfg.levers[id].default = o.fx_reserves / (crr * deposits);
    true
}

/// Opening disposable income of every cell from the wage bill and distributed surplus (public payroll and
/// remittances as configured).
fn set_opening_income(cfg: &mut CompiledConfig, wages: f64, surplus: f64) {
    let pit = cfg.buffer.by_class.pit_rate;
    let c = &mut cfg.cells;
    let public = c.opening_public;
    // Milestone 8.5 (D-132): the shares of the wage bill and surplus households are paid (1 unless `cutover.hh_anchor`).
    let [wp, sp] = c.income_paid;
    for i in 0..N_CELLS {
        let s = c.income_shares[i];
        let k = cell_dims(i).3;
        c.income0[i] = (s[0] * wages * wp + s[1] * surplus * sp + s[2] * public) * (1.0 - pit[k]);
    }
    c.opening_surplus = surplus;
    c.income_cal = [wages, surplus];
}

/// Milestone 7 (D-111): solves `pov_zeta` so that the mean poverty headcount over the engine's first `cutover.poverty_months` months
/// at the opening inputs is the cutover's target (Core v3's). Each cell's deprived share is a lognormal tail,
/// Phi((ln line - mu) / sigma), so scaling the line by k moves its z by ln k / sigma: one run gives every cell's z
/// and the factor is found by bisection without running again. Headcounts are weighted by persons.
pub(crate) fn solve_poverty_line(cfg: &mut CompiledConfig, levers: &[f64], seed: u64) {
    let Some(target) = cfg.cutover.poverty_target.filter(|t| *t > 0.0 && *t < 1.0) else { return };
    let mut e = crate::Engine::assemble(cfg.clone(), seed, levers.to_vec());
    let input = e.opening_input();
    let mut rows: Vec<(Vec<f64>, Vec<f64>)> = Vec::new();
    // Milestone 7.5: over `cutover.poverty_months` (12 by default; kerala_full 24, v3's 1962-63 as the parity compares).
    for _ in 0..cfg.cutover.poverty_months.max(1) {
        let Ok(o) = e.tick_month(&input) else { return };
        rows.push((o.cell_deprived.clone(), e.state().hh_persons.clone()));
    }
    let sigma: Vec<f64> = (0..N_CELLS).map(|i| cfg.buffer.by_class.within_cell_sigma[cell_dims(i).3].max(1e-6)).collect();
    let inv = |p: f64| -> f64 {
        let p = p.clamp(1e-12, 1.0 - 1e-12);
        let (mut lo, mut hi) = (-10.0_f64, 10.0_f64);
        for _ in 0..80 {
            let mid = 0.5 * (lo + hi);
            if hh::normal_cdf(mid) < p {
                lo = mid;
            } else {
                hi = mid;
            }
        }
        0.5 * (lo + hi)
    };
    let z: Vec<Vec<f64>> = rows.iter().map(|(d, _)| d.iter().map(|&x| inv(x)).collect()).collect();
    let headcount = |lnk: f64| -> f64 {
        let mut sum = 0.0;
        for ((_, persons), zm) in rows.iter().zip(&z) {
            let total: f64 = persons.iter().sum();
            let poor: f64 = (0..N_CELLS).map(|i| persons[i] * hh::normal_cdf(zm[i] + lnk / sigma[i])).sum();
            sum += poor / total.max(TINY);
        }
        sum / rows.len() as f64
    };
    let (mut lo, mut hi) = (-3.0_f64, 3.0_f64);
    for _ in 0..80 {
        let mid = 0.5 * (lo + hi);
        if headcount(mid) < target {
            lo = mid;
        } else {
            hi = mid;
        }
    }
    let k = (0.5 * (lo + hi)).exp();
    if std::env::var("KE_CAL_DEBUG").is_ok() {
        eprintln!("POVERTY zeta {:.4} -> {:.4} (headcount {:.4} -> {:.4})", cfg.buffer.pov_zeta, cfg.buffer.pov_zeta * k, headcount(0.0), target);
    }
    cfg.buffer.pov_zeta *= k;
}
