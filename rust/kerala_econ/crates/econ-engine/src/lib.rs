//! The monthly tick: resolve levers, produce, pay incomes, form demand, clear, settle, fund, assert.
use std::path::Path;

use econ_config::{CompiledConfig, ConfigCompiler, ConfigError, RawCompany};
use econ_finance as fin;
use econ_firms as firms;
use econ_households as hh;
use econ_prod as prod;
use econ_types::*;
use econ_world as world;

mod capital;
mod init;

/// Snapshot format tag; blobs of another layout are refused.
const SNAPSHOT_TAG: &[u8; 4] = b"KE04";

const TINY: f64 = 1e-12;

#[derive(Clone, Debug)]
pub struct Engine {
    cfg: CompiledConfig,
    st: EconState,
    seed: u64,
    levers: Vec<f64>,
    /// Consumer basket weights by good, from cutover demand.
    cpi_weights: Vec<f64>,
    /// Raw index of that basket at the cutover.
    cpi_base: f64,
}

impl Engine {
    pub fn from_config_dir(dir: &Path, overlay: Option<&str>, seed: u64) -> Result<Self, ConfigError> {
        Self::new(ConfigCompiler::load(dir, overlay)?, seed)
    }

    /// Phase 2 draws no random numbers; the seed is carried for the later keyed streams.
    pub fn new(cfg: CompiledConfig, seed: u64) -> Result<Self, ConfigError> {
        let mut levers = Vec::new();
        cfg.resolve_levers(0, &[], &mut levers)?;
        let (st, cpi_weights) = init::cutover(&cfg, &levers);
        let cons = hh::consumer_prices(&cfg, &st.good_price, &levers);
        let cpi_base = raw_cpi(&cfg, &cons, &levers, &cpi_weights);
        Ok(Engine { cfg, st, seed, levers, cpi_weights, cpi_base })
    }

    pub fn config(&self) -> &CompiledConfig {
        &self.cfg
    }
    pub fn state(&self) -> &EconState {
        &self.st
    }
    pub fn seed(&self) -> u64 {
        self.seed
    }

    pub fn snapshot_bytes(&self) -> Result<Vec<u8>, EconError> {
        let body = bincode::serialize(&(self.seed, &self.st)).map_err(|e| EconError::Snapshot(e.to_string()))?;
        Ok([SNAPSHOT_TAG.as_slice(), &body].concat())
    }

    /// Adds companies from `[[company]]` blueprints (an Act or a new project). Their opening money is paid in by
    /// their owners: the Treasury, households and abroad; opening loans come from their bank. Their plant stands
    /// at once. Lever families (`soe.*`, `own.*`) exist only for companies in the boot files.
    pub fn spawn_company_toml(&mut self, blueprint: &str) -> Result<(), EconError> {
        let bad = |m: String| EconError::BadInput(m);
        #[derive(serde::Deserialize)]
        #[serde(deny_unknown_fields)]
        struct File {
            company: Vec<RawCompany>,
        }
        let file: File = toml::from_str(blueprint).map_err(|e| bad(e.to_string()))?;
        let mut next = self.st.clone();
        for raw in &file.company {
            if next.finance.companies.iter().any(|c| c.id == raw.id) {
                return Err(bad(format!("company {} exists already", raw.id)));
            }
            let mut c = firms::from_raw(&self.cfg, raw).map_err(|e| bad(e.to_string()))?;
            for i in 0..c.capacity.len() {
                if c.capacity[i] > 0.0 {
                    firms::preload_pipeline(&self.cfg, &mut c, i);
                }
            }
            use Institution::*;
            use Instrument::*;
            let cash = raw.init_deposits;
            let [state, dom, indian, foreign] = c.ownership;
            let wealth: f64 = next.hh_wealth.iter().map(|w| w.max(0.0)).sum();
            if cash * dom > wealth {
                return Err(bad(format!("company {}: households cannot subscribe {}", raw.id, cash * dom)));
            }
            next.ledger.transfer(Gov, Firm, Dep, cash * state);
            next.ledger.transfer(Hh, Firm, Dep, cash * dom);
            for w in &mut next.hh_wealth {
                *w -= cash * dom * w.max(0.0) / wealth.max(TINY);
            }
            external_flow(&mut next, Firm, cash * (indian + foreign));
            next.ledger.issue(Bank, Firm, WcLoan, raw.init_wc_loan);
            next.ledger.issue(Bank, Firm, TermLoan, raw.init_term_loan);
            next.ledger.issue(Firm, Bank, Dep, raw.init_wc_loan + raw.init_term_loan);
            c.deposits = cash + raw.init_wc_loan + raw.init_term_loan;
            c.wc_loan = raw.init_wc_loan;
            c.term_loan = raw.init_term_loan;
            next.finance.companies.push(c);
        }
        fin::fund_deficit(&self.cfg, &mut next.ledger, &mut next.finance, &self.levers);
        next.rec_capacity = firms::recipe_capacity(&next.finance.companies, self.cfg.recipes.len());
        self.st = next;
        Ok(())
    }

    pub fn restore_bytes(&mut self, blob: &[u8]) -> Result<(), EconError> {
        let body = blob.strip_prefix(SNAPSHOT_TAG.as_slice()).ok_or_else(|| {
            EconError::Snapshot("snapshot was taken by another version of kerala_econ".into())
        })?;
        let (seed, st): (u64, EconState) =
            bincode::deserialize(body).map_err(|e| EconError::Snapshot(e.to_string()))?;
        if st.good_price.len() != self.cfg.goods.len() || st.rec_capacity.len() != self.cfg.recipes.len() {
            return Err(EconError::Snapshot("snapshot was taken under another goods or recipe set".into()));
        }
        self.seed = seed;
        self.st = st;
        Ok(())
    }

    fn check_input(&self, input: &MonthlyInput, year: i32, month: u8) -> Result<(), EconError> {
        let bad = |m: String| Err(EconError::BadInput(m));
        if (input.year != 0 || input.month != 0) && (input.year != year || input.month != month) {
            return bad(format!("input is for {}-{:02}, the next tick is {year}-{month:02}", input.year, input.month));
        }
        for (name, v) in [
            ("cell_persons", &input.cell_persons),
            ("cell_adult_equiv", &input.cell_adult_equiv),
            ("cell_remittances", &input.cell_remittances),
        ] {
            if !v.is_empty() && (v.len() != N_CELLS || v.iter().any(|x| !x.is_finite() || *x < 0.0)) {
                return bad(format!("{name} needs {N_CELLS} finite non-negative values, or none"));
            }
        }
        let numbers = input
            .sector_lost_days
            .iter()
            .copied()
            .chain(input.rain_ratio)
            .chain([input.public_wage_bill])
            .chain(input.gov_purchases_by_good.iter().map(|x| x.1))
            .chain(input.border_price_overrides.iter().map(|x| x.1));
        for x in numbers {
            if !x.is_finite() || x < 0.0 {
                return bad(format!("negative or non-finite input value {x}"));
            }
        }
        Ok(())
    }

    /// Runs one month. On an error the state is left as it was.
    pub fn tick_month(&mut self, input: &MonthlyInput) -> Result<MonthlyOutput, EconError> {
        let before = self.st.clone();
        let out = self.tick_inner(input);
        if out.is_err() {
            self.st = before;
        }
        out
    }

    fn tick_inner(&mut self, input: &MonthlyInput) -> Result<MonthlyOutput, EconError> {
        use Institution::*;
        use Instrument::*;
        let (year, month) = if self.st.month == 12 {
            (self.st.year + 1, 1)
        } else {
            (self.st.year, self.st.month + 1)
        };
        self.check_input(input, year, month)?;
        let cfg = &self.cfg;
        let st = &mut self.st;
        let ng = cfg.goods.len();
        let good = |name: &str| cfg.good_id(name).ok_or_else(|| EconError::BadInput(format!("unknown good {name}")));

        // 1. Resolve.
        st.month_idx += 1;
        st.year = year;
        st.month = month;
        cfg.resolve_levers(st.month_idx as i32, &input.lever_patches, &mut self.levers)
            .map_err(|e| EconError::BadInput(e.to_string()))?;
        let levers = &self.levers;
        if !input.cell_persons.is_empty() {
            st.hh_persons.copy_from_slice(&input.cell_persons);
        }
        if !input.cell_adult_equiv.is_empty() {
            st.hh_adult_equiv.copy_from_slice(&input.cell_adult_equiv);
        }
        let mut border_index = vec![1.0; ng];
        for (name, v) in &input.border_price_overrides {
            border_index[good(name)?] = *v;
        }
        let mut gov_value = vec![0.0; ng];
        for (name, v) in &input.gov_purchases_by_good {
            gov_value[good(name)?] += *v;
        }

        // World step: exchange rate, world prices and this month's trade terms.
        let last_slot = ((month + 10) % 12) as usize;
        let year_ago = st.cpi_ring[(month - 1) as usize];
        let quote = world::step(cfg, st, levers, self.seed, &border_index, st.cpi_ring[last_slot] / year_ago - 1.0);

        // Capacity is the sum of the companies' plant.
        st.rec_capacity = firms::recipe_capacity(&st.finance.companies, cfg.recipes.len());
        let rates = fin::rates(cfg, levers);
        let (floor, price_cap, limit) = firms::mandates(cfg, &st.finance.companies, levers);
        let controls = prod::Controls { floor, limit, price_cap };

        // 2. Production, with export diversion between its stages.
        let p = prod::produce(
            cfg,
            st,
            levers,
            input.rain_ratio.unwrap_or(1.0),
            &input.sector_lost_days,
            &quote.export_share,
            &controls,
        );

        // Money before income: debt service and payouts, then investment, whose building wages are paid now.
        let nb = st.finance.banks.len();
        let (mut new_wc, mut new_term) = (vec![0.0; nb], vec![0.0; nb]);
        let mut m = capital::Month::default();
        let pi_override = levers[cfg.core.pi_override];
        let pi_year = if pi_override >= 0.0 { pi_override } else { st.cpi_ring[last_slot] / year_ago - 1.0 };
        capital::settle(cfg, st, levers, &mut m, &mut new_wc);
        capital::invest(cfg, st, levers, &mut m, pi_year, &mut new_term);
        let power = cfg.good_id(&cfg.engine.dom_priority_good).map_or(1.0, |g| {
            let wanted = p.input_planned[g];
            if wanted > TINY { (p.produced[g] / wanted).min(1.0) } else { 1.0 }
        });
        capital::foreign_investment(cfg, st, levers, &mut m, power);

        // 3. Factor income.
        let inc = hh::income(
            cfg, st, levers, p.wage_bill + m.construction_wages, m.property_income, input.public_wage_bill,
            &input.cell_remittances,
        );
        let [_, _, public, remit] = inc.by_source;
        // Building wages and property income have been paid already.
        st.ledger.transfer(Firm, Hh, Dep, p.wage_bill);
        st.ledger.transfer(Gov, Hh, Dep, public);
        external_flow(st, Hh, remit);
        st.ledger.transfer(Hh, Gov, Dep, inc.tax);

        // 4. Demand.
        let ration_open = cfg.ration_good.map_or(0.0, |g| st.good_ration_stock[g]);
        let d = hh::demand(cfg, st, levers, &inc, ration_open);
        let mut priority = vec![0.0; ng];
        if let Some(rg) = cfg.ration_good {
            let entitled: f64 = hh::ration_entitlement(cfg, st, levers).iter().sum();
            let target = cfg.engine.ration_stock_months * entitled;
            priority[rg] = (target - (ration_open - d.ration_total)).max(0.0);
        }
        let gov_units: Vec<f64> = (0..ng).map(|g| gov_value[g] / st.good_price[g]).collect();
        let final_demand: Vec<f64> = (0..ng).map(|g| d.by_good[g] + gov_units[g]).collect();

        // 5. Trade plans, the port, then market clearing.
        let nw = cfg.world.regions.len();
        let port = cfg.world.port_good;
        let mut ex: Vec<Vec<f64>> =
            (0..ng).map(|g| (0..nw).map(|r| p.export_plan[g] * quote.export_split[g][r]).collect()).collect();
        let mut im: Vec<Vec<f64>> = (0..ng)
            .map(|g| {
                let demand = p.input_planned[g] + priority[g] + final_demand[g];
                let buffer = cfg.goods[g].inv_target_months * st.good_sales_ema[g];
                world::import_plan(
                    cfg, &st.world, &quote, levers, g, st.good_price[g], demand, p.available[g], buffer,
                )
            })
            .collect();
        let shipping = world::clear_port(cfg, &mut ex, &mut im, p.available[port]);
        let total = |v: &[Vec<f64>]| -> Vec<f64> { v.iter().map(|x| x.iter().sum()).collect() };
        let (exports, imports) = (total(&ex), total(&im));
        let returned: Vec<f64> = (0..ng).map(|g| (p.export_plan[g] - exports[g]).max(0.0)).collect();
        let mut extra_demand = vec![0.0; ng];
        extra_demand[port] = shipping.demand;
        let flows = prod::TradeFlows { imports, exports, returned, extra_demand };
        let landed: Vec<f64> = (0..ng)
            .map(|g| if cfg.goods[g].importable { quote.landed_composite[g] } else { st.good_price[g] })
            .collect();
        let c = prod::clear_markets(
            cfg, st, &p, &priority, &final_demand, &flows, &landed, &controls.price_cap,
        );
        if let Some(rg) = cfg.ration_good {
            st.good_ration_stock[rg] = (ration_open - d.ration_total).max(0.0) + c.priority_filled[rg];
        }
        let hr = hh::realise(cfg, st, levers, &inc, &d, &c.ratio);

        // 6. Goods settlement.
        st.ledger.transfer(Hh, Firm, Dep, hr.market_net);
        st.ledger.transfer(Hh, Gov, Dep, hr.sales_tax);
        st.ledger.transfer(Hh, Gov, Dep, hr.ration_paid);
        let gov_goods: f64 = (0..ng).map(|g| gov_units[g] * c.ratio[g] * st.good_price[g]).sum();
        let procurement: f64 = (0..ng).map(|g| c.priority_filled[g] * st.good_price[g]).sum();
        st.ledger.transfer(Gov, Firm, Dep, gov_goods + procurement);
        // Balance of payments. Prices at the border are in rupees; the regions' freight is part of the bill.
        let tariff = levers[cfg.core.tariff];
        let (mut import_cost, mut tariff_paid, mut export_value) = (0.0, 0.0, 0.0);
        let (mut export_duty, mut slide_duty, mut subsidy_paid) = (0.0, 0.0, 0.0);
        let mut region_exports = vec![0.0; nw];
        let mut region_imports = vec![0.0; nw];
        for g in 0..ng {
            let mut fob_g = 0.0;
            for r in 0..nw {
                let reg = &cfg.world.regions[r];
                let border = quote.fx_rate * reg.fx_rel_base * quote.price[g];
                let fob = ex[g][r] * (border - reg.base_freight).max(0.0);
                fob_g += fob;
                import_cost += im[g][r] * (border + reg.base_freight);
                tariff_paid += im[g][r] * border * tariff;
                region_exports[r] += ex[g][r];
                region_imports[r] += im[g][r];
            }
            if fob_g <= 0.0 {
                continue;
            }
            export_value += fob_g;
            let duty = fob_g * quote.export_duty[g];
            let slide = fob_g * quote.slide_rate[g].min(1.0 - quote.export_duty[g]);
            export_duty += duty;
            slide_duty += slide;
            if let Some(ci) = cfg.world.of_good[g] {
                st.world.stab_fund[g] += slide * cfg.world.commodities[ci].p.slide_reserve_share;
            }
            let subsidy = (quote.stab_subsidy[g] * flows.exports[g]).min(st.world.stab_fund[g]);
            st.world.stab_fund[g] -= subsidy;
            subsidy_paid += subsidy;
        }
        external_flow(st, Firm, export_value - import_cost);
        st.ledger.transfer(Firm, Gov, Dep, tariff_paid + export_duty + slide_duty);
        st.ledger.transfer(Gov, Firm, Dep, subsidy_paid);
        st.firm_surplus = hr.market_net + gov_goods + procurement + export_value + subsidy_paid
            - import_cost - tariff_paid - export_duty - slide_duty - p.wage_bill;

        // Company books: this month's operating cash, working capital for the overdrawn, plant coming on stream.
        let input_cost: Vec<f64> = (0..cfg.recipes.len())
            .map(|i| (p.unit_cost[i] - cfg.recipes[i].wage_per_unit * st.wage_index).max(0.0))
            .collect();
        let unit_wage: Vec<f64> = cfg.recipes.iter().map(|r| r.wage_per_unit * st.wage_index).collect();
        let revenue = firms::allocate(
            cfg, &mut st.finance.companies, &p.output, &st.good_price, &input_cost, &unit_wage, st.firm_surplus,
        );
        capital::bridge(st, &mut new_wc);
        for i in 0..cfg.recipes.len() {
            let u = st.finance.util_ema[i];
            st.finance.util_ema[i] = u + cfg.firms.util_ema_alpha * (st.rec_util[i] - u);
        }

        // Household portfolio, then the Treasury's shortfall.
        let all_loans: f64 = (0..nb).map(|b| fin::bank_loans(&st.finance, b)).sum();
        let bad: f64 = st.finance.banks.iter().map(|b| b.bad_loans).sum();
        let trust_override = levers[cfg.core.trust_override];
        let trust = if trust_override >= 0.0 {
            trust_override.min(1.0)
        } else {
            (1.0 - cfg.finance.bank_trust_npl_weight * bad / (all_loans + bad).max(TINY)).max(0.0)
        };
        let target = fin::target_shares(cfg, &st.finance, &rates, pi_year, trust);
        let gold_price = st.world.fx_rate
            * cfg.portfolio.gold_price
            * (1.0 + cfg.portfolio.gold_inflation_annual).powf(st.month_idx as f64 / 12.0);
        let gold_licence = st.world.licence[4].min(levers[cfg.core.gold_cap]);
        let folio = fin::rebalance(cfg, &mut st.ledger, &mut st.finance, target, gold_price, gold_licence);
        // Gold bought leaves the cells' financial wealth.
        let wealth: f64 = st.hh_wealth.iter().map(|w| w.max(0.0)).sum();
        for w in &mut st.hh_wealth {
            *w -= folio.gold_import * w.max(0.0) / wealth.max(TINY);
        }
        let monetised = fin::fund_deficit(cfg, &mut st.ledger, &mut st.finance, levers);
        firms::mature(cfg, &mut st.finance.companies);
        capital::report(cfg, st, levers, &mut m, &revenue, &new_wc, &new_term);
        if cfg.engine.wage_bridge_on {
            let f = &cfg.finance;
            let util = st.rec_util.iter().sum::<f64>() / st.rec_util.len().max(1) as f64;
            // Annual rates, a twelfth a month.
            let growth = f.wage_pi_weight * pi_year + f.wage_util_weight * (util - f.wage_util_threshold).max(0.0);
            st.wage_index *= 1.0 + growth / 12.0;
        }
        st.rec_capacity = firms::recipe_capacity(&st.finance.companies, cfg.recipes.len());

        // 8. Finalise and assert.
        let cons = hh::consumer_prices(cfg, &st.good_price, levers);
        st.cpi = raw_cpi(cfg, &cons, levers, &self.cpi_weights) / self.cpi_base;
        let slot = (month - 1) as usize;
        let cpi_yoy = st.cpi / st.cpi_ring[slot] - 1.0;
        st.cpi_ring[slot] = st.cpi;

        let residual = st.ledger.max_instrument_residual();
        let money: f64 = fin::holdings(&st.ledger, 0.0).iter().sum();
        let recon = (money - (st.hh_wealth.iter().sum::<f64>() + st.hh_money_gap)).abs();
        let tol = cfg.engine.ledger_tol;
        // Written so that a NaN fails.
        let firms_sum = |f: fn(&CompanyState) -> f64| st.finance.companies.iter().map(f).sum::<f64>();
        let sub = (firms_sum(|c| c.deposits) - st.ledger.get(Firm, Dep)).abs()
            + (firms_sum(|c| c.wc_loan) + st.ledger.get(Firm, WcLoan)).abs()
            + (firms_sum(|c| c.term_loan) + st.ledger.get(Firm, TermLoan)).abs()
            + (st.finance.banks.iter().map(|b| b.equity).sum::<f64>() - st.ledger.net_worth(Bank)).abs();
        if !(sub <= 1e-6) {
            return Err(EconError::LedgerInvariantViolation(format!(
                "{year}-{month:02}: company or bank books differ from the ledger by {sub:e}"
            )));
        }
        // Rounding in the household sums grows with the money stock: the limit is `ledger_tol` up to 10,000 lakh.
        if !(residual <= tol * (money / 1e4).max(1.0) && recon <= tol * (money / 1e4).max(1.0)) {
            return Err(EconError::LedgerInvariantViolation(format!(
                "{year}-{month:02}: instrument residual {residual:e}, household reconciliation {recon:e}"
            )));
        }

        let cover = world::close(cfg, &mut st.world, levers, &flows.exports, import_cost, st.ledger.get(Rbk, Fx));

        let mut out = MonthlyOutput {
            month_idx: st.month_idx,
            year,
            month,
            cpi: st.cpi,
            cpi_yoy,
            fiscal_revenue: inc.tax + hr.sales_tax + hr.ration_paid + tariff_paid + export_duty + slide_duty
                + m.corp_tax + m.soe_dividends,
            fiscal_expenditure: public + gov_goods + procurement + subsidy_paid + m.gov_interest + m.gov_grants,
            bank_rate: rates.bank,
            deposit_rate: rates.deposit,
            bond_stock: -st.ledger.get(Gov, GovBond),
            small_savings: st.ledger.get(Hh, SmallSav),
            gov_interest: m.gov_interest,
            monetised_this_month: monetised,
            portfolio: folio.shares,
            gold_qty: st.finance.gold_qty,
            investment: m.investment,
            fdi_commitments: m.fdi_commit,
            fdi_disbursed: m.fdi_disbursed,
            wage_index: st.wage_index,
            world_price: quote.price.clone(),
            fx_rate: quote.fx_rate,
            reserve_cover_months: cover.months,
            fx_licence: st.world.licence,
            export_value,
            import_value: import_cost,
            region_exports,
            region_imports,
            port_trade_demand: shipping.demand,
            port_ratio: shipping.other_ratio,
            export_duty_revenue: export_duty,
            slide_duty_revenue: slide_duty,
            stab_subsidy_paid: subsidy_paid,
            stab_fund: st.world.stab_fund.clone(),
            slide_rate: quote.slide_rate.clone(),
            halt_flags: HaltFlags {
                fx_cover_crisis: cover.crisis,
                bank_stress: m.banks.iter().any(|b| b.car < cfg.finance.car_halt),
                fiscal_monetisation: st.finance.monetised
                    > cfg.finance.monetise_warn * st.finance.borrowed.max(TINY),
            },
            companies: std::mem::take(&mut m.companies),
            banks: std::mem::take(&mut m.banks),
            good_prices: st.good_price.clone(),
            good_supply: c.supply,
            good_demand: c.demand,
            good_ration_ratio: c.ratio,
            good_imports: c.imports,
            good_exports: c.exports,
            fx_reserves: st.ledger.get(Rbk, Fx),
            ledger_max_row_err: residual,
            hh_reconciliation_err: recon,
            ..Default::default()
        };
        out.fiscal_balance = out.fiscal_revenue - out.fiscal_expenditure;

        let mut cap = [0.0; N_SECTORS];
        let mut raw_out = [0.0; N_SECTORS];
        for (i, r) in cfg.recipes.iter().enumerate() {
            let g = &cfg.goods[r.output];
            let q = p.output[i];
            out.sector_output_real[g.sector] += q * g.base_price;
            out.sector_output_nom[g.sector] += q * st.good_price[r.output];
            raw_out[g.sector] += q;
            cap[g.sector] += st.rec_capacity[i];
        }
        for s in 0..N_SECTORS {
            let real = out.sector_output_real[s];
            out.sector_price[s] = if real > TINY { out.sector_output_nom[s] / real } else { 0.0 };
            out.sector_util[s] = if cap[s] > TINY { raw_out[s] / cap[s] } else { 0.0 };
        }
        // Value added: output less the intermediate inputs used.
        let used_nom: f64 = (0..ng).map(|g| p.input_used[g] * st.good_price[g]).sum();
        let used_real: f64 = (0..ng).map(|g| p.input_used[g] * cfg.goods[g].base_price).sum();
        out.nominal_gdp = out.sector_output_nom.iter().sum::<f64>() - used_nom;
        out.real_gdp = out.sector_output_real.iter().sum::<f64>() - used_real;

        let people: f64 = st.hh_persons.iter().sum();
        let weighted = |v: &[f64]| v.iter().zip(&st.hh_persons).map(|(x, n)| x * n).sum::<f64>() / people.max(TINY);
        out.poverty_headcount = weighted(&hr.deprived);
        out.mean_sol = weighted(&hr.sol);
        let resources: f64 = inc.disposable.iter().sum::<f64>() + remit;
        let saved: f64 = hr.saving.iter().sum();
        out.saving_rate = if resources > TINY { saved / resources } else { 0.0 };
        let spent: f64 = hr.need_spend.iter().sum();
        out.need_spend_share = hr.need_spend.iter().map(|x| x / spent.max(TINY)).collect();

        out.recipe_output = p.output;
        out.recipe_bottleneck_good = p.bottleneck;
        out.recipe_unit_cost = p.unit_cost;
        out.recipe_energy_intensity = p.energy_intensity;
        out.cell_consumption = hr.consumption;
        out.cell_saving = hr.saving;
        out.cell_sol = hr.sol;
        out.cell_dsol = hr.dsol;
        out.cell_p_eff = hr.p_eff;
        out.cell_deprived = hr.deprived;
        Ok(out)
    }
}

/// A payment from abroad to a domestic holder (negative: to abroad), through the central bank's reserves.
fn external_flow(st: &mut EconState, holder: Institution, amount: f64) {
    use Institution::*;
    use Instrument::*;
    st.ledger.issue(Rbk, Row, Fx, amount);
    st.ledger.issue(holder, Bank, Dep, amount);
    st.ledger.issue(Bank, Rbk, Res, amount);
}

/// Fixed-weight consumer basket; the ration good is part bought at the issue price.
fn raw_cpi(cfg: &CompiledConfig, cons: &[f64], levers: &[f64], weights: &[f64]) -> f64 {
    let share = cfg.engine.floor_ration_share;
    weights
        .iter()
        .enumerate()
        .map(|(g, w)| {
            let mut rel = cons[g] / cfg.goods[g].base_price;
            if Some(g) == cfg.ration_good {
                rel = share * levers[cfg.core.ration_price] + (1.0 - share) * rel;
            }
            w * rel
        })
        .sum()
}
