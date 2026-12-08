//! The monthly tick: resolve levers, produce, pay incomes, form demand, clear, settle, fund, assert.
use std::path::Path;

use econ_config::{CompiledConfig, ConfigCompiler, ConfigError, RawCompany, COMPANY_FAMILIES};
use econ_finance as fin;
use econ_firms as firms;
use econ_construction as cons;
use econ_households as hh;
use econ_labour as lab;
use econ_prod as prod;
use econ_spatial as spatial;
use econ_types::*;
use econ_world as world;

mod calibrate;
mod directives;
mod external;
mod fsc;
pub mod ensemble;
mod capital;
mod cluster;
mod local;
mod init;
mod plan;
mod policy;
mod shocks;
mod works;
mod svc;
mod xinv;
mod b64;
mod pit;

/// Snapshot format tag; blobs of another layout are refused.
const SNAPSHOT_TAG: &[u8; 4] = b"KE15";

const TINY: f64 = 1e-12;

/// Milestone 8: levers held at 0 while the cutover is calibrated (see `Engine::new`).
const POST_CUTOVER_LEVERS: [&str; 3] = ["fx.min_rate", "credit.dfi_lakh_pa", "soe.auto_infra_on"];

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
    /// A1 (D-304): the building trade's recipes with their file ICOR and gestation (`construction.trade_*` replace them while on).
    trade_base: Vec<(usize, f64, usize)>,
}

impl Engine {
    pub fn from_config_dir(dir: &Path, overlay: Option<&str>, seed: u64) -> Result<Self, ConfigError> {
        Self::new(ConfigCompiler::load(dir, overlay)?, seed)
    }

    /// Phase 2 draws no random numbers; the seed is carried for the later keyed streams.
    pub fn new(mut cfg: CompiledConfig, seed: u64) -> Result<Self, ConfigError> {
        let mut levers = Vec::new();
        // Milestone 8: instruments that did not exist at the cutover (the crawl's floor, development-bank refinance,
        // automatic infrastructure) are off while the 1961-12 opening is calibrated, and restored after it, so a
        // scenario that uses them opens on the same economy as one that does not.
        let post_cutover: Vec<(usize, econ_config::Lever)> = POST_CUTOVER_LEVERS
            .iter()
            .filter_map(|n| cfg.lever_id(n))
            .map(|i| (i, cfg.levers[i].clone()))
            .collect();
        for (i, _) in &post_cutover {
            cfg.levers[*i].default = 0.0;
            cfg.levers[*i].changes.clear();
        }
        let restore = |c: &mut CompiledConfig, levers: &mut Vec<f64>| -> Result<(), ConfigError> {
            for (i, l) in &post_cutover {
                c.levers[*i] = l.clone();
            }
            c.resolve_levers(0, &[], levers)
        };
        cfg.resolve_levers(0, &[], &mut levers)?;
        if calibrate::open_res_target(&mut cfg, &levers) {
            cfg.resolve_levers(0, &[], &mut levers)?;
        }
        // Milestone 7 (D-106): the import and export groups are solved against the engine's own trade around month
        // `import_months`, not the first month's: each outer pass calibrates from the uncalibrated catalogue with a
        // correction per group, runs, and moves the correction by the gap left.
        // Milestone 7: the calibration runs on the deterministic baseline (world-price shocks off, so the seed plays no
        // part) and its result is kept for the process: ensembles and repeated boots of one configuration reuse it.
        let shocks = cfg.engine.shocks_on;
        cfg.engine.shocks_on = false;
        // Milestone 9D: the ensemble channels play no part in the calibration (shocks are off there), so they are kept
        // out of its cache key and put back afterwards.
        let ensemble = std::mem::take(&mut cfg.engine.ensemble);
        let key = {
            use std::hash::{Hash, Hasher};
            let mut h = std::collections::hash_map::DefaultHasher::new();
            format!("{cfg:?}").hash(&mut h);
            format!("{levers:?}").hash(&mut h);
            h.finish()
        };
        static CACHE: std::sync::OnceLock<std::sync::Mutex<std::collections::HashMap<u64, CompiledConfig>>> =
            std::sync::OnceLock::new();
        let cache = CACHE.get_or_init(Default::default);
        // Milestone 9B: a disk layer under the process cache, opt-in by `KERALA_ECON_CAL_DIR` (Core v3 points it at a
        // folder named for the built module, so a rebuilt engine never reads an older calibration).
        let disk = std::env::var_os("KERALA_ECON_CAL_DIR").map(|d| {
            std::path::PathBuf::from(d).join(format!("cal-{}-{key:016x}.bin", String::from_utf8_lossy(SNAPSHOT_TAG)))
        });
        if let Some(path) = &disk {
            let loaded = std::fs::read(path).ok().and_then(|b| bincode::deserialize::<(CompiledConfig, f64)>(&b).ok());
            if let (Some((mut done, anchor)), Ok(mut c)) = (loaded, cache.lock()) {
                done.fiscal.gdp_anchor = anchor;
                c.entry(key).or_insert(done);
            }
        }
        if let Some(done) = cache.lock().ok().and_then(|c| c.get(&key).cloned()) {
            let mut done = done;
            done.engine.shocks_on = shocks;
            done.engine.ensemble = ensemble;
            restore(&mut done, &mut levers)?;
            return Ok(Self::assemble(done, seed, levers));
        }
        let base = cfg.clone();
        let ones = [1.0; calibrate::N_CORR];
        let groups = !calibrate::group_targets(&base, &ones).is_empty();
        let outer = if groups { base.cutover.import_passes } else { 0 };
        let mut corr = ones;
        let mut x_target = [0.0; calibrate::N_EXPORT_GROUPS];
        for (s, x) in base.cutover.export_by_sector.iter().enumerate() {
            x_target[calibrate::export_group(s)] += x;
        }
        // The pass kept is the one whose measured trade was closest (worst group gap, plus the gaps of the import and
        // export totals); the corrections move by the square root of the gap, within a factor of three.
        // A group whose gap widened after its correction moved (income effects can run against the share) goes back
        // to its last correction and is frozen.
        // Milestone 9.5 (D-177 fix): the import corrections are searched on the opening without the cutover's firm loans (their
        // interest moves the trade pass the heuristic search keeps, by up to 5% of GDP), and the opening is then rebuilt with the
        // loans on the corrections found, so its income and refine passes absorb the loans' interest.
        // The same for the outside owners of D-179: searched with the companies domestically owned and v3's other payments abroad
        // gross (what the cutover netted against the owners' repatriation put back).
        let search_base = {
            let mut b = base.clone();
            b.opening.loans_by_cost = false;
            for c in b.companies.iter_mut().filter(|c| base.opening.owned_companies.contains(&c.id)) {
                let o = &mut c.ownership;
                o.dom_priv += o.indian_ext + o.foreign_fdi;
                o.indian_ext = 0.0;
                o.foreign_fdi = 0.0;
            }
            if let Some(id) = b.lever_id("ext.other_imports_lakh_pa") {
                b.levers[id].default += base.opening.other_imports_netted_lakh_pa.max(0.0);
            }
            b
        };
        let rebuild = (base.opening.loans_by_cost && base.opening.firm_loans.unwrap_or(0.0) > 0.0)
            || !base.opening.owned_companies.is_empty();
        let mut best: Option<(f64, CompiledConfig)> = None;
        let mut best_corr = corr;
        let mut frozen = [false; calibrate::N_CORR];
        let mut last_gap = [f64::INFINITY; calibrate::N_CORR];
        let mut last_corr = corr;
        for pass in 0..=outer {
            if pass == outer && best.is_some() {
                break;
            }
            cfg = search_base.clone();
            Self::calibrate_once(&mut cfg, &levers, seed, &corr);
            if pass == outer {
                best_corr = corr;
                break;
            }
            let now = Self::runtime_trade(&cfg, &levers, seed);
            let mut target = calibrate::group_targets(&cfg, &ones);
            target.extend_from_slice(&x_target);
            let ni = calibrate::N_IMPORT_GROUPS;
            // The groups still free carry what the frozen ones miss, so the import and export totals hold.
            for (lo, hi) in [(0, ni), (ni, calibrate::N_CORR)] {
                let total: f64 = target[lo..hi].iter().sum();
                let fixed: f64 = (lo..hi).filter(|&g| frozen[g]).map(|g| now[g]).sum();
                let free: f64 = (lo..hi).filter(|&g| !frozen[g]).map(|g| target[g]).sum();
                if fixed > 0.0 && free > TINY {
                    let k = ((total - fixed) / free).clamp(0.5, 2.0);
                    (lo..hi).filter(|&g| !frozen[g]).for_each(|g| target[g] *= k);
                }
            }
            let gap = |a: f64, b: f64| if b > TINY { (a / b - 1.0).abs() } else { 0.0 };
            let worst = (0..calibrate::N_CORR).map(|g| gap(now[g], target[g])).fold(0.0, f64::max);
            let mean = (0..calibrate::N_CORR).map(|g| gap(now[g], target[g])).sum::<f64>() / calibrate::N_CORR as f64;
            let score = mean
                + 2.0 * gap(now[..ni].iter().sum(), target[..ni].iter().sum())
                + 2.0 * gap(now[ni..].iter().sum(), target[ni..].iter().sum());
            if std::env::var("KE_CAL_DEBUG").is_ok() {
                eprintln!("TRADE pass {pass}: runtime {now:.0?} target {target:.0?} corr {corr:.3?} score {score:.3}");
            }
            if best.as_ref().is_none_or(|b| score < b.0) {
                best = Some((score, cfg.clone()));
                best_corr = corr;
            }
            if worst < 0.03 {
                break;
            }
            let prev = corr;
            let _ = mean;
            for g in 0..calibrate::N_CORR {
                let gap_g = gap(now[g], target[g]);
                if !frozen[g] && gap_g > last_gap[g] + 1e-3 && corr[g] != last_corr[g] {
                    frozen[g] = true;
                    corr[g] = last_corr[g];
                    continue;
                }
                last_gap[g] = gap_g;
                if !frozen[g] && now[g] > TINY && target[g] > TINY && gap_g > 0.02 {
                    corr[g] = (corr[g] * (target[g] / now[g]).clamp(0.5, 2.0).sqrt()).clamp(1.0 / 3.0, 3.0);
                }
            }
            last_corr = prev;
            // Nothing left to move: the next pass would repeat this one.
            if corr == prev {
                break;
            }
        }
        if let Some((_, c)) = best {
            cfg = c;
        }
        if rebuild {
            cfg = base.clone();
            Self::calibrate_once(&mut cfg, &levers, seed, &best_corr);
        }
        calibrate::solve_poverty_line(&mut cfg, &levers, seed);
        if let Ok(mut c) = cache.lock() {
            if c.len() >= 16 {
                c.clear();
            }
            c.insert(key, cfg.clone());
        }
        if let Some(path) = &disk {
            if let Ok(b) = bincode::serialize(&(&cfg, cfg.fiscal.gdp_anchor)) {
                let tmp = path.with_extension(format!("tmp{}", std::process::id()));
                let _ = std::fs::create_dir_all(path.parent().unwrap_or(path))
                    .and_then(|_| std::fs::write(&tmp, b))
                    .and_then(|_| std::fs::rename(&tmp, path));
            }
        }
        cfg.engine.shocks_on = shocks;
        cfg.engine.ensemble = ensemble;
        restore(&mut cfg, &mut levers)?;
        Ok(Self::assemble(cfg, seed, levers))
    }

    /// Pass 1 and pass 2 of the cutover calibration (Milestone 6) with the import-group correction `corr`.
    fn calibrate_once(cfg: &mut CompiledConfig, levers: &[f64], seed: u64, corr: &[f64; calibrate::N_CORR]) {
        calibrate::calibrate_with(cfg, levers, corr);
        // Milestone 9A.5 (D-156): energy intensity to v3's energy imports, then the opening rebuilt on it.
        if calibrate::solve_energy_intensity(cfg, corr) {
            calibrate::calibrate_with(cfg, levers, corr);
        }
        calibrate::solve_division_wages(cfg);
        // Milestone 6, pass 2 of the cutover: the engine's own first month at base prices measures demand by good;
        // capacities, stocks and incomes are rescaled to it and the opening rebuilt (`cutover.refine_passes`).
        for _ in 0..cfg.cutover.refine_passes {
            let mut e = Self::assemble(cfg.clone(), seed, levers.to_vec());
            let input = e.opening_input();
            let Ok(o) = e.tick_month(&input) else { break };
            // Milestone 8.5 (D-132): the households' anchors move with the opening, and the passes go on until both hold.
            let anchored = !cfg.cutover.hh_anchor || calibrate::anchor_households(cfg, &o);
            // Milestone 8.5 (D-133): the plan's opening base follows the boot month's GDP.
            let gdp_moved = cfg.fiscal.cutover_anchor && {
                let old = std::mem::replace(&mut cfg.fiscal.gdp_anchor, o.nominal_gdp);
                (o.nominal_gdp / old.max(TINY) - 1.0).abs() > 1e-3
            };
            let anchored = anchored && !gdp_moved;
            let refined = calibrate::refine(cfg, &o);
            // Milestone 9A.5 (D-155): the solved earnings follow the rescaled plant.
            let wages_moved = calibrate::solve_division_wages(cfg) > 1e-3;
            if !refined && anchored && !wages_moved {
                break;
            }
        }
    }

    /// Mean trade by group over the six months centred on month `import_months` (months 3 to 8 by default; an even
    /// window, since restocking of mostly imported goods alternates month to month) at the opening inputs: imports
    /// (the month's import value split by each group's imports at base prices, and the turnkey machinery paid abroad by
    /// construction projects, D-88, in capital machinery), then exports by v3's groups (the export value split the
    /// same way).
    fn runtime_trade(cfg: &CompiledConfig, levers: &[f64], seed: u64) -> [f64; calibrate::N_CORR] {
        let mut e = Self::assemble(cfg.clone(), seed, levers.to_vec());
        let input = e.opening_input();
        let last = cfg.cutover.import_months.max(3) + 2;
        let ni = calibrate::N_IMPORT_GROUPS;
        let mut sum = [0.0; calibrate::N_CORR];
        for m in 1..=last {
            let Ok(o) = e.tick_month(&input) else { break };
            let window = cfg.cutover.import_window.clamp(1, last);
            if m + window <= last {
                continue;
            }
            let mut by = [0.0; calibrate::N_CORR];
            for (g, good) in cfg.goods.iter().enumerate() {
                by[calibrate::import_group(good)] += o.good_imports[g] * good.base_price;
                if good.exportable {
                    by[ni + calibrate::export_group(cfg.sectors[good.sector.ix()].legacy)] += o.good_exports[g] * good.base_price;
                }
            }
            let im: f64 = by[..ni].iter().sum();
            let ex: f64 = by[ni..].iter().sum();
            for g in 0..calibrate::N_CORR {
                let (total, value) = if g < ni { (im, o.import_value) } else { (ex, o.export_value) };
                sum[g] += value * by[g] / total.max(TINY) / window as f64;
            }
            sum[3] += o.construction_fx / window as f64;
        }
        sum
    }

    fn assemble(cfg: CompiledConfig, seed: u64, levers: Vec<f64>) -> Self {
        let (mut st, cpi_weights) = init::cutover(&cfg, &levers);
        if levers[cfg.core.construction_on] > 0.5 && cfg.construction.p.seed_pipeline {
            works::seed_pipeline(&cfg, &mut st, &levers);
        }
        let cons = hh::consumer_prices(&cfg, &st.good_price, &levers);
        let cpi_base = raw_cpi(&cfg, &cons, &levers, &cpi_weights);
        let trade_base = cfg
            .recipes
            .iter()
            .enumerate()
            .filter(|(_, r)| econ_config::building_good(&cfg, r.output))
            .map(|(i, r)| (i, r.icor, r.build_months))
            .collect();
        Engine { cfg, st, seed, levers, cpi_weights, cpi_base, trade_base }
    }

    /// The cutover month's outside flows: the opening public payroll and remittances (spread by the cells' shares).
    pub fn opening_input(&self) -> MonthlyInput {
        let c = &self.cfg.cells;
        MonthlyInput {
            public_wage_bill: c.opening_public,
            cell_remittances: c.income_shares.iter().map(|s| s[3] * c.opening_remit).collect(),
            ..Default::default()
        }
    }

    pub fn config(&self) -> &CompiledConfig {
        &self.cfg
    }
    pub fn state(&self) -> &EconState {
        &self.st
    }
    /// A copy of this engine (its booted state) that draws its shocks from another seed: ensembles boot once.
    pub fn reseeded(&self, seed: u64) -> Self {
        let mut e = self.clone();
        e.seed = seed;
        e
    }

    pub fn seed(&self) -> u64 {
        self.seed
    }

    pub fn snapshot_bytes(&self) -> Result<Vec<u8>, EconError> {
        let body = bincode::serialize(&(self.seed, &self.st)).map_err(|e| EconError::Snapshot(e.to_string()))?;
        let ext = bincode::serialize(&self.st.ext()).map_err(|e| EconError::Snapshot(e.to_string()))?;
        let ext2 = bincode::serialize(&self.st.book).map_err(|e| EconError::Snapshot(e.to_string()))?;
        let ext3 = bincode::serialize(&self.st.xinv).map_err(|e| EconError::Snapshot(e.to_string()))?;
        let ext4 = bincode::serialize(&self.st.learn_q).map_err(|e| EconError::Snapshot(e.to_string()))?;
        let ext5 = bincode::serialize(&self.st.chitty).map_err(|e| EconError::Snapshot(e.to_string()))?;
        let ext6 = bincode::serialize(&self.st.labour.women_add).map_err(|e| EconError::Snapshot(e.to_string()))?;
        let ext7 = bincode::serialize(&self.st.svc).map_err(|e| EconError::Snapshot(e.to_string()))?;
        // A23 and A19 (D-270, D-271): the eighth block, agglomeration state and the variants in force.
        let ext8 = bincode::serialize(&self.st.cluster).map_err(|e| EconError::Snapshot(e.to_string()))?;
        // A11: the ninth block, the poverty measure's rings (optional on restore).
        let ext9 = bincode::serialize(&self.st.pov).map_err(|e| EconError::Snapshot(e.to_string()))?;
        // 1964 builds A8: the tenth block, the saving channel's habit stock and the stabilisation rules (optional on restore).
        let ext10 = bincode::serialize(&self.st.b64).map_err(|e| EconError::Snapshot(e.to_string()))?;
        // 1965 builds wave 4 (D-304): the eleventh block, contractors' mobilisation advances (optional on restore).
        let ext11 = bincode::serialize(&self.st.b65).map_err(|e| EconError::Snapshot(e.to_string()))?;
        // 1965 builds wave 4b (A11, A9): the twelfth block, the slab tax's compliance scalar (optional on restore).
        let ext12 = bincode::serialize(&self.st.b65b).map_err(|e| EconError::Snapshot(e.to_string()))?;
        Ok([SNAPSHOT_TAG.as_slice(), &body, &ext, &ext2, &ext3, &ext4, &ext5, &ext6, &ext7, &ext8, &ext9, &ext10, &ext11, &ext12].concat())
    }

    /// Adds companies from `[[company]]` blueprints (an Act or a new project). Their opening money is paid in by
    /// their owners: the Treasury, households and abroad; opening loans come from their bank. Their plant stands
    /// at once. A spawned company carries its own `soe.*` and `own.state.*` levers: a lever patch naming it sets one,
    /// and the value stays until patched again.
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
            c.facilities.iter_mut().for_each(|f| firms::preload_pipeline(&self.cfg, f));
            // A company of the boot files that is spawned again after an overlay keeps the file levers.
            if !self.cfg.company_levers.contains_key(&c.id) {
                c.dynamic_levers = Some(firms::default_company_levers());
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
        spatial::relocate(&self.cfg, &mut next.spatial, &next.finance.companies);
        self.st = next;
        Ok(())
    }

    /// A17/A18: a tranche of equity and a term loan into a company that exists (see `Directive::FundCompany`).
    pub fn fund_company(&mut self, company_id: &str, equity: f64, loan: f64) -> Result<(), EconError> {
        use Institution::*;
        use Instrument::*;
        let bad = |m: String| EconError::BadInput(m);
        if !(equity >= 0.0 && loan >= 0.0 && equity.is_finite() && loan.is_finite()) {
            return Err(bad(format!("fund {company_id}: equity and loan must be non-negative")));
        }
        let k = self.st.finance.companies.iter().position(|c| c.id == company_id).ok_or_else(|| bad(format!("unknown company {company_id}")))?;
        let mut next = self.st.clone();
        let [state, dom, indian, foreign] = next.finance.companies[k].ownership;
        let wealth: f64 = next.hh_wealth.iter().map(|w| w.max(0.0)).sum();
        if equity * dom > wealth {
            return Err(bad(format!("fund {company_id}: households cannot subscribe {}", equity * dom)));
        }
        next.ledger.transfer(Gov, Firm, Dep, equity * state);
        next.ledger.transfer(Hh, Firm, Dep, equity * dom);
        for w in &mut next.hh_wealth {
            *w -= equity * dom * w.max(0.0) / wealth.max(TINY);
        }
        external_flow(&mut next, Firm, equity * (indian + foreign));
        next.ledger.issue(Bank, Firm, TermLoan, loan);
        next.ledger.issue(Firm, Bank, Dep, loan);
        // A18 (D-272): the part of the loan the development bank's refinance (`credit.dfi.lakh_pa`) can fund is drawn from it, the bank
        // owing it back as for any refinanced loan; with no refinance in the lever the bank lends from its own books.
        let refi = loan.min(next.finance.dfi_avail.max(0.0));
        if refi > 1e-12 {
            let b = next.finance.companies[k].bank;
            if next.finance.dfi_outstanding.len() <= b {
                next.finance.dfi_outstanding.resize(next.finance.banks.len().max(b + 1), 0.0);
            }
            next.ledger.issue(Rbk, Bank, TermLoan, refi);
            next.ledger.issue(Bank, Rbk, Res, refi);
            next.finance.dfi_avail -= refi;
            next.finance.dfi_outstanding[b] += refi;
        }
        let c = &mut next.finance.companies[k];
        c.deposits += equity + loan;
        c.term_loan += loan;
        fin::fund_deficit(&self.cfg, &mut next.ledger, &mut next.finance, &self.levers);
        self.st = next;
        Ok(())
    }

    /// A17: sets where a recipe's untargeted plant stands (taluk mode). Shares are normalised.
    pub fn set_location(&mut self, recipe_id: &str, shares: &[(String, f64)]) -> Result<(), EconError> {
        let bad = |m: String| EconError::BadInput(m);
        if !self.cfg.spatial.on {
            return Err(bad("set_location needs spatial_mode taluk".into()));
        }
        let r = self.cfg.recipe_id(recipe_id).ok_or_else(|| bad(format!("unknown recipe {recipe_id}")))?;
        let mut row = vec![0.0; self.cfg.spatial.taluks.len()];
        for (t, s) in shares {
            let z = self.cfg.spatial.taluks.iter().position(|x| x.id == *t).ok_or_else(|| bad(format!("unknown taluk {t}")))?;
            if !(*s >= 0.0 && s.is_finite()) {
                return Err(bad(format!("location of {recipe_id}: share of {t}")));
            }
            row[z] += s;
        }
        let sum: f64 = row.iter().sum();
        if sum <= 0.0 {
            return Err(bad(format!("location of {recipe_id}: no share")));
        }
        row.iter_mut().for_each(|x| *x /= sum);
        self.st.spatial.recipe_base_share[r] = row;
        spatial::relocate(&self.cfg, &mut self.st.spatial, &self.st.finance.companies);
        Ok(())
    }

    /// Orders a new plant, or an extension, from outside the market's own investment plans. It is carried out in the
    /// next tick: paid from the company's free cash, then from term credit behind the lenders' gates, subject to
    /// machinery licences, and it comes on stream `build_months` later.
    pub fn add_facility_project(
        &mut self,
        company_id: &str,
        recipe_id: &str,
        capex_lakh: f64,
        build_months: u16,
    ) -> Result<(), EconError> {
        self.add_facility_project_at(company_id, recipe_id, capex_lakh, build_months, None)
    }

    /// `add_facility_project` for a plant in a taluk (Milestone 8, taluk mode): it stands there when finished.
    pub fn add_facility_project_at(
        &mut self,
        company_id: &str,
        recipe_id: &str,
        capex_lakh: f64,
        build_months: u16,
        taluk_id: Option<&str>,
    ) -> Result<(), EconError> {
        let bad = |m: String| EconError::BadInput(m);
        let taluk = match taluk_id {
            Some(t) if self.cfg.spatial.on => Some(
                self.cfg.spatial.taluks.iter().position(|z| z.id == t).ok_or_else(|| bad(format!("unknown taluk {t}")))? as u16,
            ),
            Some(t) => return Err(bad(format!("taluk {t} needs spatial_mode taluk"))),
            None => None,
        };
        let company = self
            .st
            .finance
            .companies
            .iter()
            .position(|c| c.id == company_id)
            .ok_or_else(|| bad(format!("unknown company {company_id}")))?;
        let recipe = self.cfg.recipe_id(recipe_id).ok_or_else(|| bad(format!("unknown recipe {recipe_id}")))?;
        if !(capex_lakh > 0.0 && capex_lakh.is_finite() && build_months >= 1) {
            return Err(bad("a project needs positive capital spending and at least a month to build".into()));
        }
        self.st.finance.pending.push(PendingProject {
            company,
            recipe,
            capex: capex_lakh,
            build_months: build_months as usize,
            taluk,
        });
        Ok(())
    }

    /// Sets the travel hours of a road or rail link between two taluks (an upgrade, or a new link); travel times
    /// are recomputed at once. Taluk mode only.
    pub fn upgrade_link(&mut self, a: &str, b: &str, hours: f64) -> Result<(), EconError> {
        let bad = |m: String| EconError::BadInput(m);
        let sp = &self.cfg.spatial;
        if !sp.on {
            return Err(bad("upgrade_link needs spatial_mode taluk".into()));
        }
        let pos = |id: &str| sp.taluks.iter().position(|t| t.id == id).ok_or_else(|| bad(format!("unknown taluk {id}")));
        let (x, y) = (pos(a)?, pos(b)?);
        if !(hours > 0.0 && hours.is_finite()) || x == y {
            return Err(bad("a link needs two taluks and positive hours".into()));
        }
        spatial::set_link(&self.cfg, &mut self.st.spatial, x, y, hours);
        Ok(())
    }

    pub fn restore_bytes(&mut self, blob: &[u8]) -> Result<(), EconError> {
        let body = blob.strip_prefix(SNAPSHOT_TAG.as_slice()).ok_or_else(|| {
            EconError::Snapshot("snapshot was taken by another version of kerala_econ".into())
        })?;
        let mut cur = std::io::Cursor::new(body);
        let (seed, mut st): (u64, EconState) =
            bincode::deserialize_from(&mut cur).map_err(|e| EconError::Snapshot(e.to_string()))?;
        // The 1963 builds' state follows the body; an older snapshot has none and keeps the defaults.
        if let Ok(e) = bincode::deserialize_from::<_, econ_types::ExtState>(&mut cur) {
            st.set_ext(e);
            // A19: the second extension block (a snapshot of the 1963 builds before A19 has none: defaults).
            if let Ok(b) = bincode::deserialize_from::<_, econ_types::ExtState2>(&mut cur) {
                st.book = b;
                // D46: the third extension block (a snapshot before D46 has none: defaults).
                if let Ok(x) = bincode::deserialize_from::<_, econ_types::ExtState3>(&mut cur) {
                    st.xinv = x;
                    // D48: the fourth extension block (a snapshot before D48 has none: empty).
                    if let Ok(q) = bincode::deserialize_from::<_, Vec<f64>>(&mut cur) {
                        st.learn_q = q;
                        // D-243: the fifth block (chitty debts).
                        if let Ok(ch) = bincode::deserialize_from::<_, Vec<f64>>(&mut cur) {
                            st.chitty = ch;
                            // D-247: the sixth block (women's added participation).
                            if let Ok(w) = bincode::deserialize_from::<_, Vec<f64>>(&mut cur) {
                                st.labour.women_add = w;
                                // D-250 to D-252: the seventh block (services state).
                                if let Ok(s) = bincode::deserialize_from::<_, econ_types::SvcState>(&mut cur) {
                                    st.svc = s;
                                    // A23, A19: the eighth block (a snapshot before the 1964 builds has none: inert defaults).
                                    if let Ok(c) = bincode::deserialize_from::<_, econ_types::ClusterState>(&mut cur) {
                                        st.cluster = c;
                                        // A11: the ninth block (a snapshot before A11 has none: empty rings, filled at the first month).
                                        if let Ok(pv) = bincode::deserialize_from::<_, econ_types::PovState>(&mut cur) {
                                            st.pov = pv;
                                            // 1964 builds A8: the tenth block (a snapshot before it: defaults, the levers off).
                                            if let Ok(b) = bincode::deserialize_from::<_, econ_types::BuildsState>(&mut cur) {
                                                st.b64 = b;
                                                // 1965 builds wave 4: the eleventh block (before it: no advances outstanding).
                                                if let Ok(b) = bincode::deserialize_from::<_, econ_types::Builds65State>(&mut cur) {
                                                    st.b65 = b;
                                                    // 1965 builds wave 4b: the twelfth block (before it: uncalibrated).
                                                    if let Ok(b) = bincode::deserialize_from::<_, econ_types::Builds65bState>(&mut cur) {
                                                        st.b65b = b;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        } else {
            st.world.retention_scale = 1.0;
        }
        // 1965 builds A2 (D-301): a snapshot from before recipes were appended to the catalogue (the D47 export lines) takes them with
        // no plant and default state; the existing recipes keep their indices.
        if st.good_price.len() == self.cfg.goods.len() && st.rec_capacity.len() < self.cfg.recipes.len() {
            extend_recipes(&self.cfg, &mut st);
        }
        if st.good_price.len() != self.cfg.goods.len() || st.rec_capacity.len() != self.cfg.recipes.len() {
            return Err(EconError::Snapshot("snapshot was taken under another goods or recipe set".into()));
        }
        self.seed = seed;
        cluster::undo_variants(&mut self.cfg, &self.st);
        self.st = st;
        self.reapply_unlocks();
        cluster::reapply_variants(&mut self.cfg, &self.st);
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
        let n = input.sector_lost_days.len();
        if n != 0 && n != N_LEGACY_SECTORS && n != self.cfg.sectors.len() {
            return bad(format!(
                "sector_lost_days needs {} values (by sector), {N_LEGACY_SECTORS} (by legacy sector) or none",
                self.cfg.sectors.len()
            ));
        }
        let numbers = input
            .sector_lost_days
            .iter()
            .copied()
            .chain(input.rain_ratio)
            .chain([input.public_wage_bill])
            .chain(input.gov_purchases_by_good.iter().map(|x| x.1))
            .chain(input.border_price_overrides.iter().map(|x| x.1));
        for (t, _) in &input.taluk_capacity_mult {
            if !self.cfg.spatial.taluks.iter().any(|z| z.id == *t) {
                return bad(format!("unknown taluk {t}"));
            }
        }
        // Milestone 9B: the domain feeds.
        let n = input.ext_tfp_mult.len();
        if n != 0 && n != N_LEGACY_SECTORS && n != self.cfg.sectors.len() {
            return bad(format!(
                "ext_tfp_mult needs {} values (by sector), {N_LEGACY_SECTORS} (by legacy sector) or none",
                self.cfg.sectors.len()
            ));
        }
        for (r, _) in &input.recipe_cap_mult {
            if !self.cfg.recipes.iter().any(|z| z.id == *r) {
                return bad(format!("unknown recipe {r}"));
            }
        }
        let numbers = numbers
            .chain(input.taluk_capacity_mult.iter().map(|x| x.1))
            .chain(input.gov_extra_spend.iter().map(|x| x.1))
            .chain([input.gov_transfers])
            .chain(input.ext_tfp_mult.iter().copied())
            .chain(input.recipe_cap_mult.iter().map(|x| x.1))
            .chain(input.abkari_excise_lakh);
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
        if input.directives.is_empty() && self.st.cluster.variants.is_empty() {
            let out = self.tick_inner(input);
            if out.is_err() {
                self.st = before;
            }
            return out;
        }
        // Directives change the config too (unlocks): both are restored if the tick fails.
        let cfg_before = self.cfg.clone();
        let out = self.apply_directives(&input.directives).and_then(|extra| {
            let mut input = input.clone();
            input.directives.clear();
            input.lever_patches.extend(extra);
            self.tick_inner(&input)
        });
        if out.is_err() {
            self.st = before;
            self.cfg = cfg_before;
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
        // A19: a variant whose end month has come gives way to the modern recipe.
        if !self.st.cluster.variants.is_empty() {
            cluster::expire_variants(&mut self.cfg, &mut self.st, cluster::cal_month(year, month));
        }
        // 1. Resolve.
        {
            let (cfg, st) = (&self.cfg, &mut self.st);
            st.month_idx += 1;
            st.year = year;
            st.month = month;
            let patches = apply_company_patches(cfg, st, &input.lever_patches)?;
            cfg.resolve_levers(st.month_idx as i32, &patches, &mut self.levers)
                .map_err(|e| EconError::BadInput(e.to_string()))?;
            policy::debt_rule(cfg, st, &mut self.levers);
            policy::bop_conditions(cfg, st, &mut self.levers);
            b64::rules(cfg, st, &mut self.levers);
        }
        // A1 (D-304, `construction.trade_icor`, `construction.trade_build_months`): the building trade's own plant.
        let (ti, tb) = (self.levers[self.cfg.b64[econ_config::bl::CONS_TRADE_ICOR]], self.levers[self.cfg.b64[econ_config::bl::CONS_TRADE_BUILD]]);
        for &(r, icor, bm) in &self.trade_base {
            self.cfg.recipes[r].icor = if ti > 0.0 { ti } else { icor };
            self.cfg.recipes[r].build_months = if tb >= 1.0 { tb.round() as usize } else { bm };
        }
        let cfg = &self.cfg;
        let st = &mut self.st;
        let ng = cfg.goods.len();
        let good = |name: &str| cfg.good_id(name).ok_or_else(|| EconError::BadInput(format!("unknown good {name}")));
        directives::step_availability(st);
        let levers = &self.levers;
        cluster::step(cfg, st, levers, year, month);
        let lost_days: Vec<f64> = {
            let given = &input.sector_lost_days;
            cfg.sectors
                .iter()
                .enumerate()
                .map(|(i, s)| {
                    let column = if given.len() == cfg.sectors.len() { i } else { s.legacy };
                    given.get(column).copied().unwrap_or(0.0)
                })
                .collect()
        };
        let nationalisation_comp = policy::nationalise(cfg, st, levers);
        if !input.cell_persons.is_empty() {
            if input.cell_wealth_follows_persons {
                carry_wealth_with_persons(&mut st.hh_wealth, &st.hh_persons, &input.cell_persons);
            }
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
        // Milestone 9B: purchases on top of the month's own (the Plan envelope still runs).
        for (name, v) in &input.gov_extra_spend {
            gov_value[good(name)?] += *v;
        }
        // A23/A18 (D-270): the cluster policies' works and the anchors' purchases (nothing without a policy).
        cluster::gov_spend(cfg, st, &mut gov_value);
        let lb_month = local::step(cfg, st, levers, &mut gov_value);

        // Milestone 9D: the monsoon block bootstrap multiplies the input rain ratio by a drawn historical weather year's
        // ratio for the month (mean 1); with the channel off the input is used as given.
        let rain = match input.rain_ratio {
            Some(r) if shocks::monsoon_on(cfg) => r * shocks::rain_ratio(cfg, self.seed, year, month),
            None if shocks::monsoon_on(cfg) => shocks::rain_ratio(cfg, self.seed, year, month),
            r => r.unwrap_or(1.0),
        };

        // World step: exchange rate, world prices and this month's trade terms.
        let last_slot = ((month + 10) % 12) as usize;
        let year_ago = st.cpi_ring[(month - 1) as usize];
        let quote = world::step(cfg, st, levers, self.seed, &border_index, st.cpi_ring[last_slot] / year_ago - 1.0);

        // Capacity is the sum of the companies' plant.
        st.rec_capacity = firms::recipe_capacity(&st.finance.companies, cfg.recipes.len());
        let (condition, mgmt) = firms::plant_factors(&st.finance.companies, cfg.recipes.len());
        st.rec_condition = condition;
        let plant_weights = firms::plant_weights(&st.finance.companies);
        let rates = fin::rates(cfg, levers);
        let (floor, price_cap, limit) = firms::mandates(cfg, &st.finance.companies, levers);
        let pi_override = levers[cfg.core.pi_override];
        let pi_year = if pi_override >= 0.0 { pi_override } else { st.cpi_ring[last_slot] / year_ago - 1.0 };
        // 1965 builds A9 (local bodies v2): the local payroll is paid with the public bill.
        let public_bill = policy::pay_bill(cfg, st, levers, input.public_wage_bill, pi_year) + lb_month.wages;

        // Labour market and productivity, before production: they cap and price what plant can do.
        let labour_on = levers[cfg.core.labour_on] > 0.5;
        let works_on = levers[cfg.core.construction_on] > 0.5;
        let nr = cfg.recipes.len();
        let mut mgmt = mgmt;
        let (unit_wage, wage_split) = if labour_on {
            if input.cell_persons.is_empty() {
                let g = if levers[cfg.core.pop_growth] >= 0.0 {
                    levers[cfg.core.pop_growth]
                } else {
                    cfg.labour.p.pop_growth_annual
                };
                let f = (1.0 + g).max(0.0).powf(1.0 / 12.0);
                st.hh_persons.iter_mut().for_each(|x| *x *= f);
                st.hh_adult_equiv.iter_mut().for_each(|x| *x *= f);
            }
            let crew = if works_on { works::crew_demand(cfg, st) } else { vec![0.0; cfg.labour.divisions.len()] };
            if levers[cfg.core.tfp_on] > 0.5 {
                let mut foreign = vec![0.0; nr];
                for c in &st.finance.companies {
                    for f in c.facilities.iter().filter(|f| !f.mothballed) {
                        foreign[f.recipe] += f.capacity * c.ownership[3];
                    }
                }
                let fdi: Vec<f64> = (0..nr).map(|r| foreign[r] / st.rec_capacity[r].max(TINY)).collect();
                let gdp_m = st.fiscal.nominal_gdp.max(TINY);
                let mach = cfg.capex_goods.map_or(0.0, |(_, mg)| st.plan.mach_imp_last);
                let x = lab::TfpIn { month: st.month_idx as f64, mach_rate: mach / (3.0 * gdp_m), dfi_gdp: levers[cfg.core.dfi].max(0.0) / (12.0 * gdp_m) };
                lab::step_tfp(cfg, &mut st.labour, levers, &fdi, &st.rec_output, &x);
            }
            let out_price: Vec<f64> =
                cfg.recipes.iter().map(|r| st.good_price[r.output] / cfg.goods[r.output].base_price).collect();
            let inputs = lab::MonthInputs {
                out_price: &out_price,
                external: input.labour.as_ref(),
                capacity: &st.rec_capacity,
                util_ema: &st.finance.util_ema,
                public_bill,
                pay_index: st.fiscal.pay_index,
                crew: &crew,
                cpi: st.cpi,
                pi_year,
                persons: &st.hh_persons,
            };
            lab::clear(cfg, &mut st.labour, levers, &inputs);
            let mut tfp = lab::effective_tfp(cfg, &st.labour, &st.hh_persons);
            plan::infra_level(cfg, st, levers, &mut tfp);
            xinv::learning_level(cfg, st, levers, &mut tfp);
            xinv::trade_scale_level(cfg, st, levers, &mut tfp);
            cluster::tfp_level(cfg, st, &mut tfp);
            for i in 0..nr {
                mgmt[i] *= tfp[i] * st.labour.skill_cap[i];
            }
            let (mut u, s) = lab::unit_wages(cfg, &st.labour, &tfp);
            // A1 (D-304, `construction.overtime_markup`): the building trade pays an overtime and gang premium on last month's
            // utilisation above 1.
            let ot = levers[cfg.b64[econ_config::bl::CONS_OT_MARKUP]];
            if ot > 0.0 {
                for (i, r) in cfg.recipes.iter().enumerate() {
                    if econ_config::building_good(cfg, r.output) {
                        u[i] *= 1.0 + ot * (st.rec_util[i] - 1.0).max(0.0);
                    }
                }
            }
            (u, Some(s))
        } else {
            (cfg.recipes.iter().map(|r| r.wage_per_unit * st.wage_index).collect(), None)
        };
        // Taluk mode: plant standing in a shocked taluk works at the shock's multiplier.
        let taluk_mult: Vec<f64> = cfg
            .spatial
            .taluks
            .iter()
            .map(|t| input.taluk_capacity_mult.iter().filter(|x| x.0 == t.id).map(|x| x.1).product())
            .collect();
        if cfg.spatial.on {
            for (m, f) in mgmt.iter_mut().zip(spatial::capacity_factor(cfg, &st.spatial, &taluk_mult)) {
                *m *= f;
            }
        }
        // Milestone 9B: outside supply feeds for the month: a productivity multiplier by sector and capacity
        // multipliers by recipe (salinity, fish stocks, tree-crop vintages, disaster damage). Neither is stored.
        if !input.ext_tfp_mult.is_empty() {
            let by_sector = input.ext_tfp_mult.len() == cfg.sectors.len();
            for (i, r) in cfg.recipes.iter().enumerate() {
                let s = cfg.goods[r.output].sector.ix();
                let column = if by_sector { s } else { cfg.sectors[s].legacy };
                mgmt[i] *= input.ext_tfp_mult.get(column).copied().unwrap_or(1.0);
            }
        }
        for (name, f) in &input.recipe_cap_mult {
            if let Some(i) = cfg.recipes.iter().position(|r| r.id == *name) {
                mgmt[i] *= *f;
            }
        }
        // Housing services follow the dwelling stock.
        let rent_good = cfg.construction.rent_good.filter(|_| works_on);
        if let Some(rg) = rent_good {
            let rel = cons::housing_rel(cfg, &st.construction);
            for (i, r) in cfg.recipes.iter().enumerate() {
                if r.output == rg {
                    mgmt[i] *= rel;
                }
            }
        }
        let controls = prod::Controls { floor, limit, price_cap, mgmt, unit_wage, wage_split };
        // Milestone 7.5 (D-119): export orders for export-oriented lines.
        let bonded = world::bonded_on(cfg, levers);
        // Under the bonded licence an export line's imported inputs cost their landed price without the tariff.
        let phase = if bonded { prod::ces_phase(cfg, st, levers) } else { Vec::new() };
        let order_cost: Vec<f64> = (0..cfg.recipes.len())
            .map(|i| {
                let uc = st.rec_unit_cost[i];
                if !bonded || uc <= TINY || !world::export_oriented(cfg, st, i) {
                    return uc;
                }
                let tariff = levers[cfg.core.tariff].max(0.0);
                let saving: f64 = prod::requirements_phased(cfg, &cfg.recipes[i], &st.good_price, levers, &phase, &st.svc.src)
                    .iter()
                    .filter(|x| cfg.goods[x.0].importable)
                    .map(|&(g, a)| a * (st.good_price[g] - quote.landed_composite[g] / (1.0 + tariff)).max(0.0))
                    .sum();
                (uc - saving).max(0.0)
            })
            .collect();
        world::book_update(cfg, st, levers);
        xinv::learning_note(cfg, st, levers);
        {
            // D46 (D-231): the export margin, its pull, the access ceiling and the pioneer candidates, before the book prices its orders.
            let (_, term_rate) = fin::lending_rates(cfg, levers, 0.0);
            // D48 (D-233): with `credit.export_rate` the export lines are judged at the preferential rate.
            let xr = levers[cfg.core.xi_credit];
            let gap_x = if xr >= 0.0 { (term_rate - xr).max(0.0) } else { 0.0 };
            xinv::update(cfg, st, levers, &quote, &order_cost, term_rate - pi_year - gap_x);
        }
        let orders = world::export_orders(cfg, st, levers, &quote, &order_cost);

        // 2. Production, with export diversion between its stages.
        let p = prod::produce(
            cfg,
            st,
            levers,
            rain,
            &lost_days,
            &quote.export_share,
            &controls,
            &orders,
        );

        // Soft inputs that were short wear the plant that went without them.
        let floor = cfg.engine.condition_min;
        for f in st.finance.companies.iter_mut().flat_map(|c| &mut c.facilities).filter(|f| !f.mothballed) {
            let s = p.soft_shortfall.get(f.recipe).copied().unwrap_or(0.0);
            if s > 0.0 {
                f.condition = (f.condition - cfg.firms.soft_wear * s).clamp(floor, 1.0);
            }
        }

        // Money before income: debt service and payouts, then investment, whose building wages are paid now.
        let nb = st.finance.banks.len();
        let (mut new_wc, mut new_term) = (vec![0.0; nb], vec![0.0; nb]);
        let mut m = capital::Month { works_on, hazard_wave: shocks::hazard_wave(cfg, st, self.seed, rain), ..Default::default() };
        if levers[cfg.core.plan_fx_import] > 0.5 && levers[cfg.core.plan_ledger] > 0.5 {
            m.fx_over = plan::fx_overrides(cfg);
        }
        // Maintenance is spent on the plant that has just worked; it is paid when the month's books close.
        firms::maintain(cfg, &mut st.finance.companies, st.cpi, levers[cfg.core.maint_scale]);
        // 1965 builds A5: the month's change in the banks' loan books by step (diagnostic, `credit_routes`).
        let book_tot = |st: &EconState| -> f64 { (0..st.finance.banks.len()).map(|b| fin::bank_loans(&st.finance, b)).sum() };
        let mut cr_mark = book_tot(st);
        let mut cr = [0.0f64; 10];
        // A5 (`credit.cap_strict`): the shared ceiling counts from the book at the start of the month, before working capital.
        let strict = levers[cfg.b64[econ_config::bl::CREDIT_CAP_STRICT]] > 0.5 && levers[cfg.core.credit_cap_all] > 0.5;
        if strict {
            m.book0 = fin::bank_book_strict(cfg, &st.finance, levers);
            m.strict = true;
        }
        capital::settle(cfg, st, levers, &mut m, &mut new_wc);
        cr[0] = book_tot(st) - cr_mark;
        cr_mark += cr[0];
        external::sovereign(cfg, st, levers, &mut m);
        capital::auctions(cfg, st, levers, &mut m);
        capital::auto_infra(cfg, st, levers, &mut m);
        cr[1] = book_tot(st) - cr_mark;
        cr_mark += cr[1];
        capital::invest(cfg, st, levers, &mut m, pi_year, &mut new_term);
        cr[2] = book_tot(st) - cr_mark;
        cr_mark += cr[2];
        let power = cfg.good_id(&cfg.engine.dom_priority_good).map_or(1.0, |g| {
            let wanted = p.input_planned[g];
            if wanted > TINY { (p.produced[g] / wanted).min(1.0) } else { 1.0 }
        });
        capital::foreign_investment(cfg, st, levers, &mut m, power, lost_days.iter().sum());
        // Construction projects: crew, machinery and design at the speed crew and money allow.
        let mut w = works::Works { seed: self.seed, company_plant: levers[cfg.core.cons_plant_fix] > 0.5, bridge: levers[cfg.core.cons_bridge] > 0.5, mob_adv: levers[cfg.b64[econ_config::bl::CONS_MOB_ADV]].clamp(0.0, 0.5), ..Default::default() };
        cr[3] = book_tot(st) - cr_mark;
        cr_mark += cr[3];
        if strict {
            w.bridge_room = fin::credit_room_book(cfg, &st.ledger, &st.finance, levers, Some(&m.repaid), false, Some(&m.book0));
        } else if levers[cfg.core.credit_cap_all] > 0.5 {
            m.book0 = fin::bank_book(&st.finance);
            w.bridge_room = fin::credit_room_book(cfg, &st.ledger, &st.finance, levers, None, false, Some(&m.book0));
        }
        if works_on {
            works::start_month(cfg, st, &mut m, &mut w);
        }

        // 3. Factor income.
        // Chitty and informal lenders pay their savers, out of what borrowers (the pool of small firms) pay them.
        let mut chitty = Vec::new();
        let mut chitty_paid = 0.0;
        if cfg.finance.chitty_return_on {
            let rate = (rates.chitty - cfg.finance.inf_default_rate).max(0.0) / 12.0;
            let weights: Vec<f64> = (0..N_CELLS)
                .map(|i| {
                    let k = cell_dims(i).3;
                    let share =
                        if cfg.portfolio.by_class { cfg.portfolio.class_share0[k][3] } else { cfg.portfolio.share0[3] };
                    st.hh_wealth[i].max(0.0) * share
                })
                .collect();
            let total: f64 = weights.iter().sum();
            if total > TINY {
                let due = rate * st.ledger.get(Hh, InfClaim).max(0.0);
                chitty = weights.iter().map(|w| due * w / total).collect();
                chitty_paid = chitty.iter().sum();
                st.ledger.transfer(Firm, Inf, Dep, chitty_paid);
                st.ledger.transfer(Inf, Hh, Dep, chitty_paid);
                let pool = firms::pool_index(cfg, &st.finance.companies);
                st.finance.companies[pool].deposits -= chitty_paid;
            }
        }
        // Milestone 9B: the Treasury's transfers to households and the abkari excise they pay, by cell pro rata to
        // persons, alongside the untaxed chitty returns.
        let transfers = input.gov_transfers;
        let excise = input.abkari_excise_lakh.unwrap_or(0.0);
        if transfers != 0.0 || excise != 0.0 {
            let persons: f64 = st.hh_persons.iter().sum();
            if chitty.is_empty() {
                chitty = vec![0.0; N_CELLS];
            }
            for (i, x) in chitty.iter_mut().enumerate() {
                *x += (transfers - excise) * st.hh_persons[i] / persons.max(TINY);
            }
            st.ledger.transfer(Gov, Hh, Dep, transfers);
            st.ledger.transfer(Hh, Gov, Dep, excise);
        }
        // 1965 builds A11: the slab income tax on the engine's own wages, posts and surplus (`tax.pit.slab_on`; telemetry from
        // `tax.pit.calib_ym`).
        let mut pit_out = MonthlyOutput::default();
        let pit_cells = {
            let parts = hh::cell_parts(cfg, st, p.wage_bill + m.construction_wages, m.property_income, public_bill);
            let cells = pit::step(cfg, st, levers, &parts, labour_on, &mut pit_out);
            // 1965 builds A9: the households' own-revenue heads are credited against their Treasury tax (the 1961 consolidated budget held
            // them already), pro rata to each cell's tax.
            if lb_month.hh_credit > 0.0 {
                let base = cells.unwrap_or_else(|| pit::legacy_cells(cfg, levers, &parts));
                let tot: f64 = base.iter().sum();
                let f = if tot > 1e-12 { (1.0 - lb_month.hh_credit / tot).max(0.0) } else { 0.0 };
                Some(base.iter().map(|x| x * f).collect::<Vec<f64>>())
            } else {
                cells
            }
        };
        let mut inc = hh::income(
            cfg, st, levers, p.wage_bill + m.construction_wages, m.property_income, public_bill,
            &input.cell_remittances, &chitty, pit_cells.as_deref(),
        );
        if levers[cfg.core.plan_ledger] > 0.5 {
            plan::provident_fund(cfg, st, levers, &mut inc, &mut m);
        }
        let [_, _, public, remit] = inc.by_source;
        // Building wages and property income have been paid already.
        st.ledger.transfer(Firm, Hh, Dep, p.wage_bill);
        st.ledger.transfer(Gov, Hh, Dep, public);
        external_flow(st, Hh, remit);
        st.ledger.transfer(Hh, Gov, Dep, inc.tax);

        // 4. Demand.
        // Milestone 9C: foodgrain in kind for the ration (Core v3's central wheat allotment): a share of the month's
        // entitlement goes into the ration stock before households draw on it; the aid share is free, the rest is
        // paid abroad at the landed price, out of what the waterfall leaves for tier 1.
        let mut inkind_paid = 0.0;
        if let Some(rg) = cfg.ration_good {
            let share = levers[cfg.core.ration_inkind].max(0.0);
            if share > 0.0 {
                let units = share * hh::ration_entitlement(cfg, st, levers).iter().sum::<f64>();
                let price = if cfg.goods[rg].importable { quote.landed_composite[rg] } else { st.good_price[rg] };
                let want = units * (1.0 - levers[cfg.core.ration_inkind_aid].clamp(0.0, 1.0)) * price;
                inkind_paid = want.min(world::tier_headroom(
                    cfg,
                    &st.world,
                    world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx)),
                    1,
                ));
                let got = if want > TINY { units - (want - inkind_paid) / price.max(TINY) } else { units };
                st.good_ration_stock[rg] += got.max(0.0);
                external_flow(st, Gov, -inkind_paid);
            }
        }
        let ration_open = cfg.ration_good.map_or(0.0, |g| st.good_ration_stock[g]);
        // Milestone 9A.5B (D-163): households' direct purchases abroad and foreign services (v3's `import|hh`,
        // `services:foreign`), at the month's rate, out of what the waterfall leaves for tier 4; paid now.
        let hh_abroad = (levers[cfg.core.ext_other].max(0.0) / 12.0 * st.world.fx_rate).min(world::tier_headroom(
            cfg,
            &st.world,
            world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx)),
            4,
        ));
        // D-252: each cell's living standard when the hospitality tilt is first on.
        if levers[cfg.core.engel_hosp] > 0.0 && st.svc.sol0.len() != st.hh_sol_ema.len() {
            st.svc.sol0 = st.hh_sol_ema.clone();
        }
        b64::pre_demand(cfg, st, levers, rates.deposit, pi_year);
        let d = hh::demand(cfg, st, levers, &inc, ration_open, hh_abroad);
        let hh_abroad: f64 = d.abroad.iter().sum();
        external_flow(st, Hh, -hh_abroad);
        let mut priority = vec![0.0; ng];
        if let Some(rg) = cfg.ration_good {
            let entitled: f64 = hh::ration_entitlement(cfg, st, levers).iter().sum();
            let target = cfg.engine.ration_stock_months * entitled;
            priority[rg] = (target - (ration_open - d.ration_total)).max(0.0);
        }
        let ledger = levers[cfg.core.plan_ledger] > 0.5 && input.gov_purchases_by_good.is_empty();
        let (plan_total, plan_purchases) = if ledger {
            plan::step(cfg, st, levers, &mut m)
        } else if input.gov_purchases_by_good.is_empty() {
            let p = policy::plan_envelope(cfg, st, levers);
            (p, p)
        } else {
            (0.0, 0.0)
        };
        let mut plan_works = 0.0;
        if works_on {
            let share = levers[cfg.core.plan_capital];
            let share = if share >= 0.0 { share } else { cfg.construction.p.plan_capital_share };
            if !cfg.construction.plan_mix.is_empty() {
                plan_works = plan_purchases * share.clamp(0.0, 1.0);
                if st.month_idx == 1 && cfg.construction.p.seed_plan_pipeline {
                    works::seed_plan_pipeline(cfg, st, &cfg.construction.plan_mix, plan_works);
                }
                works::open_mix(cfg, st, &cfg.construction.plan_mix, 1, plan_works);
            }
            if let Some(a) = cfg.construction.public_housing {
                works::open(cfg, st, a, 1, 0, None, levers[cfg.core.pub_housing].max(0.0), 0);
            }
        }
        gov_value[cfg.plan_good] += plan_purchases - plan_works;
        let gov_units: Vec<f64> = (0..ng).map(|g| gov_value[g] / st.good_price[g]).collect();
        let mut final_demand: Vec<f64> = (0..ng).map(|g| d.by_good[g] + gov_units[g]).collect();
        // Milestone 8.5 (D-135): the larger companies' head-office services, bought from home plant only.
        let hq = capital::hq_overhead(cfg, st);
        if let Some((g, units, _)) = &hq {
            final_demand[*g] += units;
        }
        // D-251, D-252: bank services that follow the loan book and deposits, and businesses' purchases of services; home plant only.
        let fisim = svc::fisim_units(cfg, st, levers);
        let b2b = svc::b2b_units(cfg, st, levers);
        let mut home_only = vec![0.0; ng];
        if let Some((g, units, _)) = &hq {
            home_only[*g] += units;
        }
        // A1b: the Food Security Corporation's depots and godowns (its own plant) handle the ration it issues.
        let fsc_h = fsc::handling_units(cfg, st, levers, d.ration_total);
        for &(g, u) in fisim.iter().map(|x| (x.0, x.1)).chain(fsc_h).collect::<Vec<_>>().iter().chain(b2b.iter()) {
            final_demand[g] += u;
            home_only[g] += u;
        }
        capital::order_demand(cfg, &m, &mut final_demand);
        for (d, u) in final_demand.iter_mut().zip(&w.units) {
            *d += u;
        }

        // 5. Trade plans, the port, then market clearing.
        let nw = cfg.world.regions.len();
        let port = cfg.world.port_good;
        let mut ex: Vec<Vec<f64>> =
            (0..ng).map(|g| (0..nw).map(|r| p.export_plan[g] * quote.export_split[g][r]).collect()).collect();
        // Milestone 9A.5B (D-159): the share of each good's home demand that feeds production.
        let input_share: Vec<f64> = (0..ng)
            .map(|g| {
                let demand = p.input_planned[g] + priority[g] + final_demand[g];
                if demand > TINY { (p.input_planned[g] / demand).clamp(0.0, 1.0) } else { 0.0 }
            })
            .collect();
        // Milestone 9A.5B (D-159): the share of each good's home demand that export production needs (tier 1).
        let export_frac: Vec<f64> = (0..ng)
            .map(|g| {
                let demand = p.input_planned[g] + priority[g] + final_demand[g];
                if demand > TINY { (p.export_input[g] / demand).clamp(0.0, 1.0) } else { 0.0 }
            })
            .collect();
        // A19 (D-226): the structural import rule's wanted imports (food, intermediate and capital goods), before licences.
        let good_cap = world::good_capacity(cfg, st);
        let structural: Vec<Option<f64>> = (0..ng)
            .map(|g| {
                let demand = p.input_planned[g] + priority[g] + final_demand[g]
                    - home_only[g];
                world::struct_import(cfg, st, levers, &quote, g, st.good_price[g], demand, &good_cap)
            })
            .collect();
        let mut struct_class = [0.0f64; 3];
        for g in 0..ng {
            if let Some(s) = structural[g] {
                struct_class[cfg.goods[g].fx_class.min(2)] += s * cfg.goods[g].base_price;
            }
        }
        let mut im: Vec<Vec<f64>> = (0..ng)
            .map(|g| {
                let demand = p.input_planned[g] + priority[g] + final_demand[g]
                    - home_only[g];
                let buffer = cfg.goods[g].inv_target_months * st.good_sales_ema[g];
                // Home supply before this month's input draws, the same basis as `demand`.
                let home = p.available[g] + p.input_used[g];
                let free = if bonded { p.bonded_input[g] } else { 0.0 };
                world::import_plan(cfg, &st.world, &quote, levers, g, st.good_price[g], demand, home, buffer, free, input_share[g], export_frac[g], structural[g])
            })
            .collect();
        // Milestone 9A.5B (D-159): the part of each good's wanted import that only restocks to the target buffer.
        let restock_frac: Vec<f64> = if cfg.world.fx.waterfall_on {
            (0..ng)
                .map(|g| {
                    let wanted: f64 = im[g].iter().sum();
                    if wanted <= TINY {
                        return 0.0;
                    }
                    let demand = p.input_planned[g] + priority[g] + final_demand[g]
                        - home_only[g];
                    let home = p.available[g] + p.input_used[g];
                    let free = if bonded { p.bonded_input[g] } else { 0.0 };
                    let bare: f64 = world::import_plan(
                        cfg, &st.world, &quote, levers, g, st.good_price[g], demand, home, 0.0, free, input_share[g],
                        export_frac[g], structural[g],
                    )
                    .iter()
                    .sum();
                    (1.0 - bare / wanted).clamp(0.0, 1.0)
                })
                .collect()
        } else {
            vec![0.0; ng]
        };
        let shipping = world::clear_port(cfg, &mut ex, &mut im, p.available[port], world::priority_terms(cfg, &st.world, levers).0);
        st.world.port_other_last = shipping.other_ratio;
        // Reserves cannot be spent below the floor within the month.
        let usable = world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx));
        m.fx_bound |= world::apply_fx_floor(cfg, &mut st.world, &quote, levers, &ex, &mut im, &input_share, &export_frac, &restock_frac, usable);
        st.food_import_bill = world::food_bill(cfg, &quote, &im);
        let total = |v: &[Vec<f64>]| -> Vec<f64> { v.iter().map(|x| x.iter().sum()).collect() };
        let (exports, imports) = (total(&ex), total(&im));
        svc::update_sources(cfg, st, levers, &p.produced, &im);
        let returned: Vec<f64> = (0..ng).map(|g| (p.export_plan[g] - exports[g]).max(0.0)).collect();
        let mut extra_demand = vec![0.0; ng];
        extra_demand[port] = shipping.demand;
        let flows = prod::TradeFlows { imports, exports, returned, extra_demand };
        let landed: Vec<f64> = (0..ng)
            .map(|g| if cfg.goods[g].importable { quote.landed_composite[g] } else { st.good_price[g] })
            .collect();
        // A19 (D-229): the landed price enters domestic prices through an exponential average over `trade.landed_pass_months` (a
        // devaluation's pass-through spread over 3-6 months, not one month). The ration's issue price is a posted lever (`ration.issue_price`),
        // not a function of the landed price, so it is exempt by construction; the fiscal food subsidy takes the difference.
        let landed: Vec<f64> = if levers[cfg.core.landed_pass] > 1.0 {
            if st.book.landed_ema.len() != ng {
                st.book.landed_ema = landed.clone();
            }
            let a = 1.0 / levers[cfg.core.landed_pass];
            for g in 0..ng {
                st.book.landed_ema[g] += a * (landed[g] - st.book.landed_ema[g]);
            }
            st.book.landed_ema.clone()
        } else {
            landed
        };
        let c = prod::clear_markets(
            cfg, st, &p, &priority, &final_demand, &flows, &landed, &controls.price_cap, levers[cfg.core.pass_mult],
        );
        if let Some(rg) = cfg.ration_good {
            st.good_ration_stock[rg] = (ration_open - d.ration_total).max(0.0) + c.priority_filled[rg];
        }
        let hr = hh::realise(cfg, st, levers, &inc, &d, &c.ratio);
        st.b64.pf_cell.clear();

        // 6. Goods settlement.
        st.ledger.transfer(Hh, Firm, Dep, hr.market_net);
        st.ledger.transfer(Hh, Gov, Dep, hr.sales_tax + hr.resid_tax);
        // A1: the card's subsidy on wheat and kerosene is paid to the sellers (households paid the market price less it): by the Food
        // Security Corporation (a memo account in the Government row) when it is on, else by the Treasury.
        st.ledger.transfer(Gov, Hh, Dep, hr.ration_x);
        st.ledger.transfer(Hh, Gov, Dep, hr.ration_paid);
        let gov_goods: f64 = (0..ng).map(|g| gov_units[g] * c.ratio[g] * st.good_price[g]).sum();
        let procurement: f64 = (0..ng).map(|g| c.priority_filled[g] * st.good_price[g]).sum();
        st.ledger.transfer(Gov, Firm, Dep, gov_goods + procurement);
        // Balance of payments. Prices at the border are in rupees; the regions' freight is part of the bill.
        let tariff = levers[cfg.core.tariff];
        // Bonded inputs to export orders enter duty free (D-119): the share of each good's imports they make.
        let duty_free: Vec<f64> = (0..ng)
            .map(|g| {
                let total: f64 = im[g].iter().sum();
                if bonded && total > TINY { (p.bonded_input[g] / total).clamp(0.0, 1.0) } else { 0.0 }
            })
            .collect();
        let (mut import_cost, mut tariff_paid, mut export_value) = (0.0, 0.0, 0.0);
        let (mut export_duty, mut slide_duty, mut subsidy_paid) = (0.0, 0.0, 0.0);
        let mut export_sub_paid = 0.0;
        let mut region_exports = vec![0.0; nw];
        let mut region_imports = vec![0.0; nw];
        let mut region_imports_real = vec![0.0; nw];
        let mut region_imports_real_nonrice = vec![0.0; nw];
        // Milestone 9A: trade with the clearing region, Rs lakh (exports less imports), when it settles in clearing rupees.
        let clearing = if cfg.world.trade.bilateral_clearing_on {
            cfg.world.regions.iter().position(|r| r.id == cfg.world.trade.clearing_region)
        } else {
            None
        };
        let mut clearing_net = 0.0;
        // By good: export earnings with the grower subsidy, and the duties on exports.
        let (mut abroad_value, mut abroad_tax) = (vec![0.0; ng], vec![0.0; ng]);
        for g in 0..ng {
            let mut fob_g = 0.0;
            for r in 0..nw {
                let reg = &cfg.world.regions[r];
                let border = quote.fx_rate * reg.fx_rel_base * quote.region_fx[r] * quote.price[g];
                let fob = ex[g][r] * (border - reg.base_freight).max(0.0);
                if clearing == Some(r) {
                    clearing_net += fob - im[g][r] * (border + reg.base_freight);
                }
                fob_g += fob;
                import_cost += im[g][r] * (border + reg.base_freight);
                tariff_paid += im[g][r] * border * tariff * (1.0 - duty_free[g]);
                region_exports[r] += ex[g][r];
                region_imports[r] += im[g][r];
                region_imports_real[r] += im[g][r] * cfg.goods[g].base_price;
                if g != cfg.world.quota_good {
                    region_imports_real_nonrice[r] += im[g][r] * cfg.goods[g].base_price;
                }
            }
            if fob_g <= 0.0 {
                continue;
            }
            export_value += fob_g;
            // D46 (D-231): the Treasury pays `trade.export_subsidy.<good>` of the export price (gross of freight, at the rate the region
            // pays) on the units shipped; it is in the price the export parity offered, paid to the firm like the grower subsidy.
            let esub = levers[cfg.good_levers[g].export_subsidy].clamp(0.0, 0.5);
            let sub_g = if esub > 0.0 {
                let gross: f64 = (0..nw)
                    .map(|r| {
                        let reg = &cfg.world.regions[r];
                        let wedge = if reg.id == "india" { 1.0 + levers[cfg.core.india_export_tariff].max(-0.9) } else { 1.0 };
                        ex[g][r] * quote.fx_rate * reg.fx_rel_base * quote.region_fx[r] / wedge * quote.price[g]
                    })
                    .sum();
                esub * gross
            } else {
                0.0
            };
            export_sub_paid += sub_g;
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
            abroad_value[g] = fob_g + subsidy + sub_g;
            abroad_tax[g] = duty + slide;
        }
        external_flow(st, Firm, export_value - import_cost);
        // Milestone 9A.5B (D-160): India's rupee settlement of the rice leg (v3's `transfer:india_settlement`, row to
        // firm): an equal inflow, so the settled rice draws on no convertible reserves.
        let india_settle = world::india_settled(cfg, &quote, levers, &im);
        external_flow(st, Firm, india_settle);

        st.world.clearing_bal += clearing_net;
        st.ledger.transfer(Firm, Gov, Dep, tariff_paid + export_duty + slide_duty);
        st.ledger.transfer(Gov, Firm, Dep, subsidy_paid);
        {
            // D48 (D-233): the export credit's interest subsidy, paid to the firms (their banks' lower rate) on the export-pulled plant.
            let xr = levers[cfg.core.xi_credit];
            if xr >= 0.0 && st.xinv.kx.len() == cfg.recipes.len() {
                let (_, term_rate) = fin::lending_rates(cfg, levers, 0.0);
                let gap_x = (term_rate - xr).max(0.0);
                let book: f64 = (0..cfg.recipes.len()).map(|r| st.xinv.kx[r] * firms::capital_per_unit(cfg, r)).sum();
                export_sub_paid += gap_x * book * st.cpi / 12.0;
            }
        }
        st.ledger.transfer(Gov, Firm, Dep, export_sub_paid);
        st.firm_surplus = hr.market_net + gov_goods + procurement + export_value + subsidy_paid + export_sub_paid
            - import_cost - tariff_paid - export_duty - slide_duty - p.wage_bill + india_settle;

        // Capital orders are paid for at what the market delivered; home suppliers' takings join the sector's.
        st.firm_surplus += capital::settle_orders(cfg, st, &mut m, &c.ratio);
        if works_on {
            st.firm_surplus += works::finish_month(cfg, st, &mut m, &mut w, &c.ratio);
        }
        if labour_on {
            for g in 0..ng {
                st.labour.export_share[g] = if p.produced[g] > TINY { c.exports[g] / p.produced[g] } else { 0.0 };
            }
        }

        // Company books, plant by plant: what each sold, bought, paid in wages and duty.
        let unit_wage = controls.unit_wage.clone();
        let unit_materials: Vec<f64> =
            (0..cfg.recipes.len()).map(|i| (p.unit_cost[i] - unit_wage[i]).max(0.0)).collect();
        let sell_through: Vec<f64> = (0..ng)
            .map(|g| {
                let new = p.produced[g] + c.imports[g];
                if new > TINY { (c.sold[g] / new).min(1.0) } else { 0.0 }
            })
            .collect();
        let realised: Vec<f64> = (0..ng)
            .map(|g| {
                if c.sold[g] <= TINY {
                    return st.good_price[g];
                }
                let at_home = (c.sold[g] - c.exports[g]).max(0.0);
                (at_home * st.good_price[g] + abroad_value[g]) / c.sold[g]
            })
            .collect();
        let unit_tax: Vec<f64> =
            (0..ng).map(|g| if c.sold[g] > TINY { abroad_tax[g] / c.sold[g] } else { 0.0 }).collect();
        // Plants bought or ordered during the month have produced nothing yet.
        let mut weights = plant_weights;
        for (w, co) in weights.iter_mut().zip(&st.finance.companies) {
            if w.len() != co.facilities.len() {
                *w = firms::plant_weights(std::slice::from_ref(co)).remove(0);
            }
        }
        let books = firms::Books {
            output: &p.output,
            sell_through: &sell_through,
            price: &realised,
            unit_tax: &unit_tax,
            unit_materials: &unit_materials,
            unit_wage: &unit_wage,
        };
        firms::facility_accounts(cfg, &mut st.finance.companies, &weights, &books);
        let revenue = firms::close_books(cfg, &mut st.finance.companies, st.firm_surplus);
        // Milestone 8.5 (D-135): the clients pay for the head-office services the market gave them. The sale is in
        // the office's plant accounts; the sector's cash did not move, so the payment goes back to the pool's
        // merchant line, which absorbed it.
        let hq_paid = match &hq {
            Some((g, units, weights)) => capital::charge_hq(cfg, st, units * c.ratio[*g] * st.good_price[*g], weights),
            None => (0.0, 0.0),
        };
        // D-251: the banks pay for the service; the companies' share of it is intermediate use. D-252: businesses' purchases are.
        let fisim_paid = match fisim {
            Some((g, units, firm_share)) => {
                let (v, r) = svc::charge_fisim(cfg, st, g, units * c.ratio[g] * st.good_price[g], b64::lv(cfg, levers, econ_config::bl::FISIM_COST));
                (v * firm_share, r * firm_share)
            }
            None => (0.0, 0.0),
        };
        let b2b_paid = svc::charge_b2b(cfg, st, &b2b, &c.ratio);
        if let Some((g, u)) = fsc_h {
            fsc::charge_handling(cfg, st, u * c.ratio[g] * st.good_price[g]);
        }
        let svc_used = (fisim_paid.0 + b2b_paid.0, fisim_paid.1 + b2b_paid.1);
        let ema = cfg.underwriting.ebitda_ema_weight.clamp(0.0, 1.0);
        for co in &mut st.finance.companies {
            // The first month has no history: lenders start from its real accounts, not the cutover allocation.
            let weight = if st.month_idx == 1 { 1.0 } else { ema };
            co.ebitda_ema += weight * (co.op_cash - co.ebitda_ema);
        }
        st.good_unmet = (0..ng)
            .map(|g| {
                let home = p.input_planned[g] + priority[g] + final_demand[g];
                if home > TINY { ((home - p.produced[g]) / home).clamp(0.0, 1.0) } else { 0.0 }
            })
            .collect();
        cr[4] = book_tot(st) - cr_mark;
        cr_mark += cr[4];
        capital::bridge(cfg, st, &mut new_wc);
        cr[5] = book_tot(st) - cr_mark;
        cr_mark += cr[5];
        for i in 0..cfg.recipes.len() {
            let u = st.finance.util_ema[i];
            st.finance.util_ema[i] = u + cfg.firms.util_ema_alpha * (st.rec_util[i] - u);
        }
        capital::track_infra(cfg, st, levers);
        capital::track_fdi_util(cfg, st);

        // Household portfolio, then the Treasury's shortfall.
        let all_loans: f64 = (0..nb).map(|b| fin::bank_loans(&st.finance, b)).sum();
        let bad: f64 = st.finance.banks.iter().map(|b| b.bad_loans).sum();
        let trust_override = levers[cfg.core.trust_override];
        let trust = if trust_override >= 0.0 {
            trust_override.min(1.0)
        } else {
            (1.0 - cfg.finance.bank_trust_npl_weight * bad / (all_loans + bad).max(TINY)).max(0.0)
        };
        // A8 (D-290): deposit insurance closes `bank.di_coverage` of the gap to full trust.
        let trust = b64::insured_trust(cfg, levers, trust);
        let by_class = class_wealth(&st.hh_wealth);
        let (target, class_portfolio) = fin::target_shares(cfg, &st.finance, &rates, pi_year, trust, &by_class);
        let gold_price = st.world.fx_rate
            * cfg.portfolio.gold_price
            * (1.0 + cfg.portfolio.gold_inflation_annual).powf(st.month_idx as f64 / 12.0);
        let gold_licence = st.world.licence[4].min(levers[cfg.core.gold_cap]);
        let gold_limit = world::fx_headroom(cfg, world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx)));
        let small_before = st.ledger.get(Hh, SmallSav);
        let held_before = fin::holdings(&st.ledger, 0.0);
        let folio =
            fin::rebalance_at(cfg, &mut st.ledger, &mut st.finance, target, gold_price, gold_licence, gold_limit, b64::port_speed(cfg, levers));
        let held_after = fin::holdings(&st.ledger, 0.0);
        st.fiscal.small_savings_inflow = st.ledger.get(Hh, SmallSav) - small_before;
        // Gold bought leaves the cells' financial wealth, most from the classes that favour it.
        let mut weights: Vec<f64> = (0..N_CELLS)
            .map(|i| st.hh_wealth[i].max(0.0) * class_portfolio[cell_dims(i).3][4])
            .collect();
        // With no cell holding positive wealth (deep in a crisis) the gold traded is spread by persons, so the
        // ledger's household money and the cells' wealth still move together (HH-3; Milestone 6 fix).
        if weights.iter().sum::<f64>() <= TINY {
            weights = st.hh_persons.clone();
        }
        let total: f64 = weights.iter().sum();
        for (w, x) in st.hh_wealth.iter_mut().zip(&weights) {
            *w -= folio.gold_import * x / total.max(TINY);
        }
        // Milestone 9A: the class book follows the portfolio's moves; then any chitty crash (`inf.claim_writeoff`).
        let mut gold_w = [0.0; fin::N_CLASSES];
        for (i, x) in weights.iter().enumerate() {
            gold_w[cell_dims(i).3] += x;
        }
        let mut delta = [0.0; N_ASSETS];
        (0..4).for_each(|a| delta[a] = held_after[a] - held_before[a]);
        external::class_rebalance(st, &class_portfolio, delta, folio.gold_import / gold_price.max(TINY), &gold_w);
        let chitty_lost = external::chitty_writeoff(cfg, st, levers[cfg.core.inf_writeoff]);
        // 1962 builds R1 (D-215): the Food Security Corporation's month; its balance is kept out of the Treasury's financing.
        let fsc_m = fsc::step(cfg, st, levers, hr.ration_paid, procurement, hr.ration_x, rates.bond);
        let monetised = fin::fund_deficit_reserving(cfg, &mut st.ledger, &mut st.finance, levers, st.fsc.cash);
        st.plan.mon_ema += 0.33 * (monetised - st.plan.mon_ema);
        // A19 (D-228): with `rbk.sterilise_cover` the sale of bills to the banks waits until last month's cover reached it.
        let sterilised = if levers[cfg.core.sterilise_cover] > 0.0 && st.world.cover_last < levers[cfg.core.sterilise_cover] {
            0.0
        } else {
            fin::sterilise(cfg, &mut st.ledger, levers)
        };
        let resolved = policy::resolve_banks(cfg, st, levers);
        m.banks = (0..nb)
            .map(|b| BankOut { recapitalised: resolved.recap[b], merged: resolved.merged[b], ..Default::default() })
            .collect();
        m.gov_grants += cluster::pay_rate_cut(cfg, st);
        firms::mature(cfg, &mut st.finance.companies);
        spatial::relocate(cfg, &mut st.spatial, &st.finance.companies);
        if works_on {
            cons::depreciate(cfg, &mut st.construction);
            // Households start houses out of this month's income, more when rents are high; they build next month.
            let resources = inc.disposable.iter().sum::<f64>() + inc.by_source[3];
            let real_rent = rent_good.map_or(1.0, |g| st.good_price[g] / cfg.goods[g].base_price / st.cpi.max(TINY));
            let starts = cons::residential_starts(cfg, levers, resources, real_rent);
            works::open_mix(cfg, st, &cfg.construction.res_mix, 2, starts);
        }
        cr[6] = book_tot(st) - cr_mark;
        cr[7] = m.repaid.iter().sum();
        cr[8] = st.finance.dfi_outstanding.iter().map(|x| x.max(0.0)).sum();
        cr[9] = book_tot(st);
        m.credit_routes = cr.to_vec();
        capital::report(cfg, st, levers, &mut m, &revenue, &new_wc, &new_term);
        if labour_on {
            st.wage_index = lab::mean_wage(&st.labour);
        } else if cfg.engine.wage_bridge_on {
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
        // Milestone 9C (D-175, engine fault): the limit grows with the money stock, as the household check's does; a
        // fixed 1e-6 was tripped by float rounding in the company sums after nine years of mode 2 with recorded prices
        // and the managed devaluation (1.3e-6 in 1970-12, on a money stock near 1e5 lakh).
        if !(sub <= 1e-6 * (money / 1e4).max(1.0)) {
            return Err(EconError::LedgerInvariantViolation(format!(
                "{year}-{month:02}: company or bank books differ from the ledger by {sub:e}"
            )));
        }
        // Rounding in the household sums grows with the money stock: the limit is `ledger_tol` up to 10,000 lakh.
        // D-244 (engine fault, a crash): the instrument residual is a row of the whole ledger, so its limit grows with the largest
        // gross stock held (deposits, loans), not with household money: 1.4e-9 on a ledger near 1e6 lakh stopped a 1972 run.
        let gross = INSTITUTIONS
            .iter()
            .flat_map(|&i| INSTRUMENTS.iter().map(move |&x| (i, x)))
            .map(|(i, x)| st.ledger.get(i, x).abs())
            .fold(0.0, f64::max);
        if !(residual <= tol * (money.max(gross) / 1e4).max(1.0) && recon <= tol * (money / 1e4).max(1.0)) {
            return Err(EconError::LedgerInvariantViolation(format!(
                "{year}-{month:02}: instrument residual {residual:e}, household reconciliation {recon:e}"
            )));
        }

        // The check above bounds each month's new error. What it let through is rounding in the cell sums: it goes
        // back into cell wealth, so that it cannot pile up over the years.
        let drift = money - (st.hh_wealth.iter().sum::<f64>() + st.hh_money_gap);
        let positive: f64 = st.hh_wealth.iter().map(|w| w.max(0.0)).sum();
        for w in &mut st.hh_wealth {
            *w += drift * w.max(0.0) / positive.max(TINY);
        }
        // Milestone 8.5 (D-52 audit): what was put back, summed over the run.
        st.cum_hh_rounding_adj += drift;
        external::class_settle(st);
        let class_recon = external::class_recon(st);

        let usable = world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx));
        // Milestone 9C: under `fx.cover_excl_settled` the cover reads convertible imports only (Core v3's denominator).
        let settled_out = if levers[cfg.core.cover_excl_settled] > 0.5 { india_settle } else { 0.0 };
        let cover = world::close(cfg, &mut st.world, levers, &flows.exports, import_cost + hh_abroad + inkind_paid + m.plan_fx_import - settled_out, usable);
        // Milestone 8: where purchasing power stands (wage bills where plant stands, the public payroll, remittances
        // by division) and, under `spatial.service_clustering_on`, where the consumer services' demand goes.
        let clustering = cfg.spatial.on && cfg.spatial.p.service_clustering_on;
        let (income_share, cluster_demand) = if cfg.spatial.on {
            let wages: Vec<f64> = (0..cfg.recipes.len()).map(|i| p.output[i] * controls.unit_wage[i]).collect();
            let mut remit_div = vec![0.0; N_DIV];
            for (i, r) in inc.remittance.iter().enumerate() {
                remit_div[cell_dims(i).0] += r;
            }
            let y = spatial::income_shares(cfg, &st.spatial, &wages, public, &remit_div);
            let t = clustering.then(|| spatial::cluster_target(cfg, &y));
            (y, t)
        } else {
            (Vec::new(), None)
        };
        let local = cfg.spatial.on.then(|| {
            let x = spatial::Inputs {
                mult: &taluk_mult,
                output: &p.output,
                demand: &c.demand,
                final_demand: &final_demand,
                ratio: &c.ratio,
                price: &st.good_price,
                cpi_weights: &self.cpi_weights,
                cpi: st.cpi,
                labour: labour_on.then_some(&st.labour),
                cluster_demand: cluster_demand.as_deref(),
                rent_good: cfg.construction.rent_good,
            };
            spatial::step(cfg, &st.spatial, &x)
        });
        if let (true, Some(l)) = (st.cluster.active, &local) {
            st.cluster.wage_z = l.wage.clone();
        }
        if let Some(t) = &cluster_demand {
            spatial::drift_clusters(cfg, &mut st.spatial, t);
            spatial::relocate(cfg, &mut st.spatial, &st.finance.companies);
        }
        if cfg.spatial.on {
            st.spatial.income_share = income_share.clone();
        }

        let mut out = MonthlyOutput {
            month_idx: st.month_idx,
            year,
            month,
            cpi: st.cpi,
            cpi_yoy,
            fiscal_revenue: inc.tax + hr.sales_tax + hr.resid_tax + hr.ration_paid + tariff_paid + export_duty + slide_duty
                + m.corp_tax + m.soe_dividends + m.ext_grant + m.rbk_remit
                + excise,
            fiscal_expenditure: public + gov_goods + procurement + subsidy_paid + hr.ration_x + export_sub_paid + m.gov_interest + m.gov_grants
                + nationalisation_comp
                + w.gov_spend
                + transfers
                + inkind_paid
                + m.plan_fx_import,
            bank_rate: rates.bank,
            deposit_rate: rates.deposit,
            bond_stock: -st.ledger.get(Gov, GovBond),
            small_savings: st.ledger.get(Hh, SmallSav),
            gov_interest: m.gov_interest,
            monetised_this_month: monetised,
            sterilised,
            portfolio: folio.shares,
            gold_qty: st.finance.gold_qty,
            investment: m.investment,
            fdi_commitments: m.fdi_commit,
            fdi_disbursed: m.fdi_disbursed,
            fdi_strike_rep: st.finance.strike_rep,
            strike_intensity: m.strike_intensity,
            wage_index: st.wage_index,
            world_price: quote.price.clone(),
            fx_rate: quote.fx_rate,
            reserve_cover_months: cover.months,
            fx_licence: st.world.licence,
            export_value,
            import_value: import_cost + hh_abroad + inkind_paid + m.plan_fx_import,
            india_settle,
            region_exports,
            region_imports,
            region_imports_real,
            region_imports_real_nonrice,
            port_trade_demand: shipping.demand,
            port_ratio: shipping.other_ratio,
            export_duty_revenue: export_duty,
            slide_duty_revenue: slide_duty,
            stab_subsidy_paid: subsidy_paid,
            stab_fund: st.world.stab_fund.clone(),
            slide_rate: quote.slide_rate.clone(),
            halt_flags: HaltFlags {
                fx_cover_crisis: cover.crisis || m.fx_bound,
                fx_licence_squeeze: cover.squeeze,
                bank_stress: resolved.total_recap > 0.0
                    || resolved.merged.iter().any(|x| *x)
                    || m.banks.iter().any(|b| !b.merged && b.car < cfg.finance.car_halt),
                fiscal_monetisation: st.finance.monetised
                    > cfg.finance.monetise_warn * st.finance.borrowed.max(TINY),
                ext_debt_arrears: m.ext_arrears,
                // A pulse (the card is raised once when the run reaches six months, then each twelfth month it lasts), not a level.
                cover_surplus: levers[cfg.core.surplus_halt] > 0.0 && st.book.surplus_run >= 6 && (st.book.surplus_run - 6) % 12 == 0,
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
            labour_wage_bill: p.labour_wage_bill.clone(),
            public_wage_bill: public,
            public_debt: policy::public_debt_total(cfg, st, levers),
            tax_rule_mult: if levers[cfg.core.fiscal_on] > 0.5 { st.fiscal.tax_rule_mult } else { 1.0 },
            plan_purchases: plan_total,
            chitty_paid,
            bank_recap: resolved.total_recap,
            uninsured_loss: resolved.uninsured_loss,
            nationalisation_comp,
            capex_orders: m.capex_orders,
            capex_fill: m.capex_fill,
            fx_floor_binding: m.fx_bound,
            class_portfolio,
            ext_debt: st.ledger.get(Row, ExtDebt),
            ext_aid_grant: m.ext_grant,
            ext_aid_loan: m.ext_loan,
            ext_debt_service: m.ext_service_paid,
            ext_interest: m.ext_interest,
            rbk_bond_interest: m.rbk_interest,
            rbk_remit: m.rbk_remit,
            clearing_bal: st.world.clearing_bal,
            chitty_writeoff: chitty_lost,
            hh_class_assets: st.hh_class_assets.to_vec(),
            hh_class_recon_err: class_recon,
            ..Default::default()
        };
        out.fiscal_balance = out.fiscal_revenue - out.fiscal_expenditure;
        out.gov_goods = gov_goods;
        out.gov_procurement = procurement;
        out.gov_grants = m.gov_grants;
        out.gov_works = w.gov_spend;
        out.gov_subsidies = subsidy_paid + export_sub_paid + hr.ration_x;
        out.export_subsidy_paid = export_sub_paid;
        out.export_pioneers = st.xinv.pioneers_now;
        out.export_pull_capex = st.xinv.pull_capex_now;
        out.rev_hh_tax = inc.tax;
        out.pit_on = pit_out.pit_on;
        out.pit_eta = pit_out.pit_eta;
        out.pit_yield = pit_out.pit_yield;
        out.pit_legacy_yield = pit_out.pit_legacy_yield;
        out.pit_other_direct = pit_out.pit_other_direct;
        out.pit_hh_tax = pit_out.pit_hh_tax;
        out.pit_ait = pit_out.pit_ait;
        out.pit_taxpayers = pit_out.pit_taxpayers;
        out.pit_taxpayers_by_group = pit_out.pit_taxpayers_by_group;
        out.pit_tax_by_group = pit_out.pit_tax_by_group;
        out.pit_slab_units = pit_out.pit_slab_units;
        out.pit_slab_tax = pit_out.pit_slab_tax;
        out.pit_eff_rate_by_class = pit_out.pit_eff_rate_by_class;
        out.rev_sales_tax = hr.sales_tax;
        out.rev_ration = hr.ration_paid;
        out.ration_x_subsidy = hr.ration_x;
        out.rev_tariff = tariff_paid;
        out.rev_corp_tax = m.corp_tax;
        out.rev_soe_dividends = m.soe_dividends;
        out.rev_excise = excise;
        out.rev_resid = hr.resid_tax;
        out.gov_transfers = transfers;
        out.gov_inkind_paid = inkind_paid;
        out.ration_issued = d.ration_total;
        out.ration_cost = cfg.ration_good.map_or(0.0, |g| d.ration_total * st.good_price[g]);
        out.ration_stock = cfg.ration_good.map_or(0.0, |g| st.good_ration_stock[g]);
        out.ration_entitled = if cfg.ration_good.is_some() { hh::ration_entitlement(cfg, st, levers).iter().sum() } else { 0.0 };
        if fsc_m.on {
            let stock_value = cfg.ration_good.map_or(0.0, |g| st.good_ration_stock[g] * st.good_price[g]);
            // A1b: as a company, its deposits and its bank loans.
            let spv = fsc::spv_index(st).map(|k| &st.finance.companies[k]);
            out.fsc_cash = spv.map_or(st.fsc.cash, |c| c.deposits);
            out.fsc_debt = spv.map_or(st.fsc.debt, |c| c.wc_loan + c.term_loan);
            out.fsc_result = fsc_m.result;
            out.fsc_interest = fsc_m.interest;
            out.fsc_borrowed = fsc_m.borrowed;
            out.fsc_repaid = fsc_m.repaid;
            out.fsc_grant = fsc_m.grant;
            out.fsc_takeover = fsc_m.takeover;
            out.fsc_net_worth = out.fsc_cash - out.fsc_debt + stock_value;
        }
        out.plan_project_grants = m.plan_project_grants;
        out.plan_effective = m.plan_effective;
        out.plan_rho_fin = st.plan.rho_fin;
        out.pf_contrib = m.pf_contrib;
        out.pf_fund = st.plan.pf_fund;
        out.pf_withdrawn = m.pf_withdrawn;
        out.plan_fx_import = m.plan_fx_import;
        out.ext_short_debt = st.book.short_debt;
        out.export_book_orders = (0..cfg.recipes.len()).filter(|&i| world::book_row(cfg, levers, i).is_some()).map(|i| orders[i]).sum();
        out.cover_surplus_run = st.book.surplus_run as f64;
        out.cover_surplus_flag = if levers[cfg.core.surplus_halt] > 0.0 && st.book.surplus_run >= 6 { 1.0 } else { 0.0 };
        out.ext_prepaid_short = m.ext_prepaid_short;
        out.ext_prepaid_conc = m.ext_prepaid_conc;
        out.import_struct_food = struct_class[0];
        out.import_struct_int = struct_class[1];
        out.import_struct_cap = struct_class[2];
        out.plan_mw_added = st.plan.stock[0] + st.plan.stock[1];
        out.plan_irrigated_ha_added = st.plan.stock[2];
        out.plan_road_km_added = st.plan.stock[3];
        out.plan_port_kt_added = st.plan.stock[4];
        out.plan_school_seats_added = st.plan.stock[7];
        out.plan_hospital_beds_added = st.plan.stock[8];
        out.plan_commissioned_real = st.plan.commissioned_real.iter().sum();
        if let Some((_, mg)) = cfg.capex_goods {
            st.plan.mach_imp_last = out.good_imports.get(mg).copied().unwrap_or(0.0) * st.good_price[mg];
        }
        out.bop_imf_active = if st.bop.imf_active { 1.0 } else { 0.0 };
        out.bop_imf_drawn = st.bop.imf_drawn;
        out.bop_consortium_drawn = st.bop.consortium_drawn;
        out.fx_retention_used = st.world.retention_used;
        out.ext_prepaid = m.ext_prepaid;
        let im = plan::infra_mults(cfg, st, levers);
        out.infra_mult_agri = im[0];
        out.infra_mult_mfg = im[1];
        out.infra_mult_serv = im[2];
        if let Some(l) = local {
            if cfg.spatial.p.cell_feedback_on {
                st.spatial.div_wage = spatial::by_division(cfg, &l.wage);
                let rel: Vec<f64> = l.cpi.iter().map(|c| c / st.cpi.max(TINY)).collect();
                st.spatial.div_price = spatial::by_division(cfg, &rel);
                out.division_wage_premium = st.spatial.div_wage.clone();
                out.division_price_rel = st.spatial.div_price.clone();
            }
            out.taluk_output = l.output;
            out.taluk_cpi = l.cpi;
            out.taluk_wage = l.wage;
            out.taluk_local_fill = l.local_fill;
            out.wage_dispersion = l.wage_dispersion;
            out.taluk_service_share = l.service_share;
            out.taluk_income_share = income_share;
            // A36: the economy by place (reporting only; the plant shares are those of the month's output).
            {
                let nz = cfg.spatial.taluks.len();
                let loc = spatial::location(cfg, &st.spatial);
                let nk = st.labour.lf.len();
                let (mut o_nom, mut jobs) = (vec![0.0; nz], vec![0.0; nz]);
                for (i, r) in cfg.recipes.iter().enumerate() {
                    let v = p.output[i] * st.good_price[r.output];
                    let e: f64 = if nk > 0 && st.labour.hoard.len() >= (i + 1) * nk { st.labour.hoard[i * nk..(i + 1) * nk].iter().sum() } else { 0.0 };
                    for z in 0..nz {
                        o_nom[z] += v * loc[i][z];
                        jobs[z] += e * loc[i][z];
                    }
                }
                out.division_output_nom = vec![0.0; N_DIV];
                out.division_employment = vec![0.0; N_DIV];
                for (z, t) in cfg.spatial.taluks.iter().enumerate() {
                    out.division_output_nom[t.division] += o_nom[z];
                    out.division_employment[t.division] += jobs[z];
                }
                out.taluk_output_nom = o_nom;
                out.taluk_employment = jobs;
                out.division_names = ["travancore", "cochin", "south_malabar", "north_malabar", "south_canara"].iter().map(|s| s.to_string()).collect();
            }
        }
        out.local_bodies = local::report(st);
        out.local_bodies_v2 = st.b65b.lb_out.clone();
        out.dfi_credit_disbursed = m.dfi_disbursed;
        out.credit_routes = m.credit_routes.clone();
        out.auto_infra_starts = m.auto_infra_starts;
        out.auto_infra_capex = m.auto_infra_capex;
        out.good_adoption_mean = d.adoption.clone();
        if labour_on {
            let ls = &st.labour;
            out.labour_force = ls.lf.clone();
            out.labour_formal = ls.emp_formal.clone();
            out.labour_public = ls.emp_public.clone();
            out.labour_informal = ls.informal.clone();
            out.labour_unemp_rate = ls.unemployed.iter().zip(&ls.lf).map(|(u, f)| u / f.max(TINY)).collect();
            out.labour_wage = ls.wage.clone();
            out.labour_rho = ls.rho.clone();
            (out.unemp_total, out.unemp_gen, out.unemp_ed) = lab::rates(cfg, ls);
            let mut tfp = lab::effective_tfp(cfg, ls, &st.hh_persons);
            plan::infra_level(cfg, &*st, levers, &mut tfp);
            xinv::learning_level(cfg, &*st, levers, &mut tfp);
            xinv::trade_scale_level(cfg, &*st, levers, &mut tfp);
            cluster::tfp_level(cfg, &*st, &mut tfp);
            let (mut num, mut den) = (0.0, 0.0);
            for (i, r) in cfg.recipes.iter().enumerate() {
                num += tfp[i] * p.output[i] * cfg.goods[r.output].base_price;
                den += p.output[i] * cfg.goods[r.output].base_price;
            }
            out.tfp_mean = if den > TINY { num / den } else { 1.0 };
            out.tfp_growth = ls.tfp_growth;
            out.recipe_tfp = tfp;
            out.recipe_skill_cap = ls.skill_cap.clone();
        }
        if works_on {
            let cs = &st.construction;
            out.projects_active = cs.projects.iter().filter(|p| cons::active(p)).count();
            out.projects_stalled = w.stalled;
            out.projects_mothballed = w.mothballed;
            out.projects_scrapped = w.scrapped;
            out.scrapped_value = w.scrapped_value;
            out.construction_spend = w.spend;
            out.construction_fx = w.fx;
            out.construction_real_work = w.real_work;
            out.construction_crew_demand = works::crew_demand(cfg, st);
            out.construction_material_fill = w.material_fill;
            out.housing_stock = cs.housing.clone();
            out.housing_rel = cons::housing_rel(cfg, cs);
            out.rent_price = rent_good.map_or(0.0, |g| st.good_price[g]);
            out.construction_completed = cs.completed.clone();
        }

        // The legacy 13-sector rollup of the registry.
        let mut cap = [0.0; N_LEGACY_SECTORS];
        let mut raw_out = [0.0; N_LEGACY_SECTORS];
        for (i, r) in cfg.recipes.iter().enumerate() {
            let g = &cfg.goods[r.output];
            let q = p.output[i];
            let column = cfg.sectors[g.sector.ix()].legacy;
            out.sector_output_real[column] += q * g.base_price;
            out.sector_output_nom[column] += q * st.good_price[r.output];
            raw_out[column] += q;
            cap[column] += st.rec_capacity[i];
        }
        for s in 0..N_LEGACY_SECTORS {
            let real = out.sector_output_real[s];
            out.sector_price[s] = if real > TINY { out.sector_output_nom[s] / real } else { 0.0 };
            out.sector_util[s] = if cap[s] > TINY { raw_out[s] / cap[s] } else { 0.0 };
        }
        // Value added: output less the intermediate inputs used.
        let used_nom: f64 = (0..ng).map(|g| p.input_used[g] * st.good_price[g]).sum();
        let used_real: f64 = (0..ng).map(|g| p.input_used[g] * cfg.goods[g].base_price).sum();
        // Milestone 8.5 (D-135): head-office services are the companies' intermediate use.
        out.nominal_gdp = out.sector_output_nom.iter().sum::<f64>() - used_nom - hq_paid.0 - svc_used.0;
        out.hq_overhead = hq_paid.0;
        // Milestone 7 (D-110): value added outside the recipes: government compensation of employees and the
        // construction crews' wages and design fees (deflated by the CPI in the real series).
        let extra_va = if cfg.engine.gdp_full_accounts { public_bill + m.construction_wages + m.construction_fees } else { 0.0 };
        out.nominal_gdp += extra_va;
        st.fiscal.nominal_gdp = out.nominal_gdp;
        st.fiscal.revenue = out.fiscal_revenue;
        if cfg.fiscal.cutover_anchor {
            // Milestone 8.5 (D-133): the revenue base is the first year's mean.
            let ring = &mut st.fiscal.rev_ring;
            if ring.len() == RING {
                ring.remove(0);
            }
            ring.push(out.fiscal_revenue);
            if st.fiscal.revenue0 <= 0.0 && ring.len() == RING {
                st.fiscal.revenue0 = ring.iter().sum::<f64>() / RING as f64;
            }
            if st.fiscal.gdp0 <= 0.0 {
                st.fiscal.gdp0 = out.nominal_gdp;
            }
        } else if st.fiscal.gdp0 <= 0.0 {
            st.fiscal.gdp0 = out.nominal_gdp;
            st.fiscal.revenue0 = out.fiscal_revenue;
        }
        if fsc_m.on {
            // D-215: the Treasury's own books. The revenue rule above read the consolidated figure (its first-year base includes the
            // ration); what is reported is net of the Corporation's issue payments, procurement and interest, plus the Treasury's grant.
            out.fiscal_revenue -= hr.ration_paid;
            out.fiscal_expenditure += fsc_m.grant - procurement - hr.ration_x - fsc_m.interest;
            out.gov_subsidies -= hr.ration_x;
            out.fiscal_balance = out.fiscal_revenue - out.fiscal_expenditure;
        }
        out.real_gdp =
            out.sector_output_real.iter().sum::<f64>() - used_real - hq_paid.1 - svc_used.1 + extra_va / st.cpi.max(TINY);

        let people: f64 = st.hh_persons.iter().sum();
        let weighted = |v: &[f64]| v.iter().zip(&st.hh_persons).map(|(x, n)| x * n).sum::<f64>() / people.max(TINY);
        out.poverty_headcount = weighted(&hr.deprived);
        out.mean_sol = weighted(&hr.sol);
        let resources: f64 = inc.disposable.iter().sum::<f64>() + remit;
        let saved: f64 = hr.saving.iter().sum();
        out.saving_rate = if resources > TINY { saved / resources } else { 0.0 };
        out.hh_wage_income = inc.by_source[0];
        out.cum_hh_rounding_adj = st.cum_hh_rounding_adj;
        out.hh_property_income = inc.by_source[1];
        // 1964 builds A11: the poverty measure v2 (read-only; its rings run from the first month and publish from `pov.v2_live_from`).
        hh::poverty_v2(cfg, st, levers, &d, &hr, out.unemp_total, &mut out);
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

/// Takes out the patches that name a lever of a company spawned at run time and stores them with the company,
/// where they stay until patched again. The rest are returned for this month's resolution.
fn apply_company_patches(
    cfg: &CompiledConfig,
    st: &mut EconState,
    patches: &[LeverPatch],
) -> Result<Vec<LeverPatch>, EconError> {
    let mut rest = Vec::with_capacity(patches.len());
    for p in patches {
        let spawned = st.finance.companies.iter_mut().filter(|_| cfg.lever_id(&p.key).is_none()).find_map(|c| {
            let slot = COMPANY_FAMILIES.iter().position(|(prefix, _)| p.key.strip_prefix(prefix) == Some(&c.id))?;
            c.dynamic_levers.as_mut().map(|l| (l, slot))
        });
        match spawned {
            Some((levers, slot)) if p.value.is_finite() => levers[slot] = p.value,
            Some(_) => return Err(EconError::BadInput(format!("lever patch {} is not finite", p.key))),
            None => rest.push(p.clone()),
        }
    }
    Ok(rest)
}

/// Household wealth (what is positive of it) by class.
fn class_wealth(wealth: &[f64]) -> [f64; fin::N_CLASSES] {
    let mut v = [0.0; fin::N_CLASSES];
    for (i, w) in wealth.iter().enumerate() {
        v[cell_dims(i).3] += w.max(0.0);
    }
    v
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

/// Milestone 9B: persons who moved between classes inside one (division, settlement, community) take their old
/// class's wealth per person with them. Inside each group the moved persons are the smaller of the gains and the
/// losses, so births and deaths alone move nothing; the group's wealth total is unchanged.
fn carry_wealth_with_persons(wealth: &mut [f64], old: &[f64], new: &[f64]) {
    let ncls = econ_types::N_CLS;
    for g in 0..wealth.len() / ncls {
        let ix = |k: usize| g * ncls + k;
        let gains: f64 = (0..ncls).map(|k| (new[ix(k)] - old[ix(k)]).max(0.0)).sum();
        let losses: f64 = (0..ncls).map(|k| (old[ix(k)] - new[ix(k)]).max(0.0)).sum();
        let moved = gains.min(losses);
        if moved <= TINY {
            continue;
        }
        let mut pool = 0.0;
        for k in 0..ncls {
            let loss = (old[ix(k)] - new[ix(k)]).max(0.0);
            if loss > 0.0 && old[ix(k)] > TINY {
                let w = wealth[ix(k)] * (loss * moved / losses) / old[ix(k)];
                wealth[ix(k)] -= w;
                pool += w;
            }
        }
        let gainers: Vec<usize> = (0..ncls).filter(|&k| new[ix(k)] > old[ix(k)]).collect();
        let mut left = pool;
        for (n, &k) in gainers.iter().enumerate() {
            let w = if n + 1 == gainers.len() { left } else { pool * (new[ix(k)] - old[ix(k)]) / gains };
            wealth[ix(k)] += w;
            left -= w;
        }
    }
}

/// 1965 builds A2 (D-301): grows every per-recipe vector of a snapshot taken under a shorter recipe list (recipes are only ever appended),
/// keeping the old entries: by-recipe vectors take the boot value of a recipe with no plant, `[recipe * n + j]` blocks take zero rows.
fn extend_recipes(cfg: &CompiledConfig, st: &mut EconState) {
    let (old, nr) = (st.rec_capacity.len(), cfg.recipes.len());
    fn grow<T: Clone>(v: &mut Vec<T>, old: usize, nr: usize, fill: T) {
        if old > 0 && v.len() == old {
            v.resize(nr, fill);
        } else if old > 0 && !v.is_empty() && v.len() % old == 0 {
            let stride = v.len() / old;
            v.resize(nr * stride, fill);
        }
    }
    let u0 = cfg.engine.init_utilisation;
    grow(&mut st.rec_capacity, old, nr, 0.0);
    grow(&mut st.rec_output, old, nr, 0.0);
    grow(&mut st.rec_util, old, nr, u0);
    grow(&mut st.rec_unit_cost, old, nr, 0.0);
    grow(&mut st.rec_condition, old, nr, 1.0);
    grow(&mut st.rec_supply_factor, old, nr, 1.0);
    grow(&mut st.learn_q, old, nr, 0.0);
    let f = &mut st.finance;
    grow(&mut f.util_ema, old, nr, u0);
    grow(&mut f.infra_util_ema, old, nr, 0.0);
    grow(&mut f.infra_fill_ema, old, nr, 0.0);
    grow(&mut f.fdi_util_ema, old, nr, 0.0);
    grow(&mut st.book.cap0, old, nr, 0.0);
    grow(&mut st.book.active_since, old, nr, -1);
    let x = &mut st.xinv;
    for v in [&mut x.access, &mut x.fill, &mut x.kx, &mut x.xw, &mut x.xv, &mut x.pnet, &mut x.xmargin, &mut x.profit_x, &mut x.pull, &mut x.gap] {
        grow(v, old, nr, 0.0);
    }
    grow(&mut x.last_pioneer, old, nr, -1);
    grow(&mut x.low_months, old, nr, 0);
    grow(&mut x.fdi_fail, old, nr, 0);
    grow(&mut x.cand, old, nr, false);
    grow(&mut x.pioneer, old, nr, false);
    let l = &mut st.labour;
    grow(&mut l.hoard, old, nr, 0.0);
    grow(&mut l.tfp, old, nr, 1.0);
    grow(&mut l.tfp_ref, old, nr, 1.0);
    grow(&mut l.skill_cap, old, nr, 1.0);
    for (ss, src) in [(&mut st.spatial.recipe_base_share, &cfg.spatial.location), (&mut st.spatial.recipe_taluk_share, &cfg.spatial.location)] {
        if ss.len() == old {
            for r in old..nr {
                ss.push(src.get(r).cloned().unwrap_or_default());
            }
        }
    }
    let c = &mut st.cluster;
    for v in [&mut c.base, &mut c.mature, &mut c.capab, &mut c.base_flow, &mut c.acc] {
        grow(v, old, nr, 0.0);
    }
    grow(&mut c.a_loc, old, nr, 1.0);
}
