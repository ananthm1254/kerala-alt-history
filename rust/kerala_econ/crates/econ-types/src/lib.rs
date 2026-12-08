//! Shared types: ids, persistent state and the black-box monthly input/output contract.
use serde::{Deserialize, Serialize};

pub mod ids;
pub use econ_ledger::{Institution, Instrument, LedgerMatrix, INSTITUTIONS, INSTRUMENTS, N_INST, N_INSTR};
pub use ids::*;

pub const N_DIV: usize = 5;
pub const N_SET: usize = 3;
pub const N_COM: usize = 5;
pub const N_CLS: usize = 6;
pub const N_CELLS: usize = N_DIV * N_SET * N_COM * N_CLS;
/// Width of the legacy 13-sector rollup. Only `MonthlyOutput` reports in it: the simulation works on the
/// config's own sector registry (`SectorId`).
pub const N_LEGACY_SECTORS: usize = 13;
pub const RING: usize = 12;
/// FX licence classes: food_essential, intermediate, capital_machinery, consumer, luxury.
pub const FX_CLASSES: usize = 5;

/// Persistent state of the world side.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct WorldState {
    /// Rupees per foreign unit; 1 at the cutover.
    pub fx_rate: f64,
    /// Milestone 9A (`world.bilateral_clearing_on`): the rupee-trade clearing balance with the clearing region, Rs
    /// lakh (exports less imports since the cutover; positive = owed to Kerala, not convertible).
    #[serde(default)]
    pub clearing_bal: f64,
    pub shock: Vec<f64>,
    /// `[commodity * regions + region]`.
    pub rival_supply: Vec<f64>,
    pub factor_history: Vec<Vec<f64>>,
    pub price_history: Vec<Vec<f64>>,
    pub months_below: Vec<u32>,
    /// Stabilisation fund by good: an earmark inside the Treasury's deposits.
    pub stab_fund: Vec<f64>,
    pub export_ref: Vec<f64>,
    pub export_last: Vec<f64>,
    pub parity_ref: Vec<f64>,
    pub price0: Vec<f64>,
    /// Average monthly import bill; negative until the first month.
    pub cif_ema: f64,
    pub licence: [f64; FX_CLASSES],
    /// Cumulated automatic devaluations on top of the peg lever.
    pub peg_step: f64,
    /// Milestone 7.5: months running the mean non-food licence has been under `fx.licence_halt_thresh`.
    #[serde(default)]
    pub licence_low_months: u32,
    /// Opening import bill by licence class, the weights of the mean licence.
    #[serde(default)]
    pub licence_weights: Vec<f64>,
    /// Milestone 7.5 (D-119): last month's share of non-food sea trade the port shipped.
    #[serde(default = "one")]
    pub port_other_last: f64,
    /// Milestone 9A.5B (D-159): last month's wanted import bill by waterfall tier (1-4), Rs lakh, and its convertible
    /// export earnings: what the payments made before trade (debt service, repatriation, capital imports) leave in
    /// reserve for the tiers ahead of them.
    #[serde(default)]
    pub fx_tier_bill: [f64; 4],
    #[serde(default)]
    pub fx_earned_last: f64,
    /// 1963 builds W1 (D-217): the ring-fence on export-linked inputs. Scale on the export-input share that clears free of
    /// licence (1 = all of it; below 1 once the protected bill would exceed `fx.export_input_retention` of the month's export
    /// earnings), and last month's export-linked bill as a share of earnings (for the report).
    /// These four are not in the snapshot's main body (`serde(skip)`): they travel in `ExtState`, so snapshots taken before the
    /// 1963 builds still restore (bincode has no field defaults).
    #[serde(skip, default = "one")]
    pub retention_scale: f64,
    #[serde(skip)]
    pub retention_used: f64,
    /// Last month's reserve cover, months (0 before the first close).
    #[serde(skip)]
    pub cover_last: f64,
    /// Months to wait before the next automatic devaluation (priority waterfall only).
    #[serde(skip)]
    pub devalue_wait: u32,
}

fn one() -> f64 {
    1.0
}

/// 1963 builds W1 (D-218): the crisis route's books. `imf_start` is the month index the stand-by was agreed (-1 = none yet),
/// `imf_end` the month its conditions lapse, `imf_drawn` the Rs lakh disbursed, `consortium_start` the first month of
/// consortium credit (-1 = not begun) and `consortium_drawn` its Rs lakh disbursed.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct BopState {
    pub imf_start: i32,
    pub imf_end: i32,
    pub imf_tranches: u32,
    pub imf_drawn: f64,
    pub consortium_start: i32,
    pub consortium_drawn: f64,
    /// Months the conditions have been in force (report).
    pub imf_active: bool,
}

/// A Plan cohort: real capital that commissions into the physical stock of its class when its gestation ends (D-219).
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct PlanCohort {
    pub due: i32,
    pub class: u8,
    pub k_real: f64,
}

/// The Plan ledger (D-219): cohorts in gestation, cumulative outlay and start by class, physical stock commissioned by class (MW,
/// hectares, km, kt a year, seats, beds; 0 for classes that add plant), the Provident Fund balance and the monetisation average.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct PlanState {
    pub cohorts: Vec<PlanCohort>,
    pub spent_cum: [f64; 9],
    pub started_cum: [f64; 9],
    pub stock: [f64; 9],
    pub commissioned_real: [f64; 9],
    pub pf_fund: f64,
    pub mon_ema: f64,
    pub rho_fin: f64,
    /// Last month's imported machinery, Rs lakh (the technology-import channel of bounded productivity, D-221).
    pub mach_imp_last: f64,
}

impl Default for PlanState {
    fn default() -> Self {
        Self { cohorts: Vec::new(), spent_cum: [0.0; 9], started_cum: [0.0; 9], stock: [0.0; 9], commissioned_real: [0.0; 9], pf_fund: 0.0, mon_ema: 0.0, rho_fin: 1.0, mach_imp_last: 0.0 }
    }
}

/// State added by the 1963 builds, stored after the main snapshot body (see `Engine::snapshot_bytes`). A snapshot without it
/// restores with these at their defaults.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct ExtState {
    pub bop: BopState,
    pub retention_scale: f64,
    pub retention_used: f64,
    pub cover_last: f64,
    pub devalue_wait: u32,
    pub plan: PlanState,
}

impl EconState {
    pub fn ext(&self) -> ExtState {
        ExtState {
            bop: self.bop.clone(),
            retention_scale: self.world.retention_scale,
            retention_used: self.world.retention_used,
            cover_last: self.world.cover_last,
            devalue_wait: self.world.devalue_wait,
            plan: self.plan.clone(),
        }
    }
    pub fn set_ext(&mut self, e: ExtState) {
        self.bop = e.bop;
        self.world.retention_scale = e.retention_scale;
        self.world.retention_used = e.retention_used;
        self.world.cover_last = e.cover_last;
        self.world.devalue_wait = e.devalue_wait;
        self.plan = e.plan;
    }
}

/// A19 (Neon's review of the 1963 build; D-225 to D-230): state outside the snapshot body (it travels in `ExtState2`).
/// `start` is the month the structural baselines were taken (-1 = not yet); `cap0` the capacity of each recipe then and
/// `active_since` the month its export book first had capacity above it (-1 none); `good_cap0` / `good_sales0` the domestic capacity
/// and the sales average of each good then (the structural import rule's import-substitution test); `short_debt` the part of
/// `ExtDebt` that is balance-of-payments credit (IMF stand-by and consortium), which the tiered prepayment rule treats apart from
/// concessional project debt; `landed_ema` the smoothed landed price of each good (pass-through spread over months).
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct BookState {
    pub start: i32,
    pub cap0: Vec<f64>,
    pub active_since: Vec<i32>,
    pub good_cap0: Vec<f64>,
    pub good_sales0: Vec<f64>,
    pub short_debt: f64,
    pub landed_ema: Vec<f64>,
    /// Months the cover has been at or above `rbk.cover_surplus_halt` in a row.
    pub surplus_run: u32,
}

impl Default for BookState {
    fn default() -> Self {
        Self { start: -1, cap0: Vec::new(), active_since: Vec::new(), good_cap0: Vec::new(), good_sales0: Vec::new(), short_debt: 0.0, landed_ema: Vec::new(), surplus_run: 0 }
    }
}

/// The second extension block of the snapshot (after `ExtState`); a snapshot without it restores `BookState` at its defaults.
pub type ExtState2 = BookState;

/// D46 (export-led investment; D-231): by recipe, `access` the market-access ceiling A[r] in export units a month (0 = not open),
/// `last_pioneer` the month index of the last pioneer plant (-1 none), `fill` last month's orders over A (0 to 1), `low_months` the months
/// in a row the fill was under 0.25, `kx` the capacity added under the export pull (the stock that exports at `export.chi_inc`),
/// `xpipe` its cohorts in construction (recipe, month index due, units), `fdi_fail` the months in a row the FDI route could not fund
/// the line's pioneer. The rest is recomputed each month (the export margin and its pull, the gap, the pioneer candidates).
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct ExportInv {
    pub access: Vec<f64>,
    pub last_pioneer: Vec<i32>,
    pub fill: Vec<f64>,
    pub low_months: Vec<u32>,
    pub kx: Vec<f64>,
    pub xpipe: Vec<(u32, i32, f64)>,
    pub fdi_fail: Vec<u32>,
    /// Construction in progress by recipe (real Rs lakh at cutover prices): `xv` all started through the investment funnel, `xw` the
    /// export-pulled part. A finished plant takes `xw / xv` of itself into `kx` (projects carry no tag: they are in the snapshot body).
    pub xw: Vec<f64>,
    pub xv: Vec<f64>,
    /// Month-by-month working values (a line is a candidate when open, unlocked and a book recipe).
    pub cand: Vec<bool>,
    pub pnet: Vec<f64>,
    pub xmargin: Vec<f64>,
    pub profit_x: Vec<f64>,
    pub pull: Vec<f64>,
    pub gap: Vec<f64>,
    pub pioneer: Vec<bool>,
    /// Counters for the month's output: pioneers started and export-pulled capital spent (Rs lakh).
    pub pioneers_now: f64,
    pub pull_capex_now: f64,
}

/// The third extension block of the snapshot (after `ExtState2`); a snapshot without it restores `ExportInv` at its defaults.
pub type ExtState3 = ExportInv;

/// D-250 to D-252: what the services builds remember. Empty or zero until the lever that needs it is first on.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
pub struct SvcState {
    /// D-250: by good, the shares of supply brought in from India and from the sea (pairs), an average over months.
    pub src: Vec<f64>,
    /// D-251: banking units bought at switch-on, and the real banking index then.
    pub fisim_u0: f64,
    pub fisim_i0: f64,
    /// D-252: non-farm real output at switch-on; each cell's living standard at switch-on.
    pub b2b_y0: f64,
    pub sol0: Vec<f64>,
}

/// A23 (1964 builds, D-270): an industrial estate (a Plan-halt policy): sheds that add industrial land, power and faster building in a taluk.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Estate {
    pub taluk: u16,
    pub tier: u8,
    /// Calendar months (year * 12 + month - 1) of the order and of the sheds' opening.
    pub start: i32,
    pub ready: i32,
    /// Industrial capacity (reference-plant units) in the taluk when the sheds opened, and its land in the same units.
    pub k0: f64,
    pub land: f64,
}

/// A designated cluster zone: the development bank's rate cut on term loans to the lines in the taluks (the Treasury pays it).
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Designation {
    pub taluks: Vec<u16>,
    pub recipes: Vec<usize>,
    pub start: i32,
}

/// A site tax holiday: no corporate tax on the profit of plant in the taluks of the lines, from `from` to `until`.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Holiday {
    pub taluks: Vec<u16>,
    pub recipes: Vec<usize>,
    pub from: i32,
    pub until: i32,
}

/// A supplier-development programme (toolroom and test lab) in a taluk, for the lines of a group.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct SuppProg {
    pub taluk: u16,
    pub recipes: Vec<usize>,
    pub start: i32,
    pub ready: i32,
}

/// A state anchor company's mandate: the ancillary pull it brings (decaying) and the Treasury's preferential purchases of its output.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Anchor {
    pub recipe: usize,
    pub taluk: u16,
    pub start: i32,
    pub mandate: bool,
    pub pref_lakh: f64,
    pub until: i32,
}

/// A1 (1964 builds, D-273): one local-body bucket, a division and a tier (panchayat, municipality): its account in the Treasury (a
/// personal-deposit sub-account inside the Government's deposits), its debt to the Treasury and unpaid debt service.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct LocalBucket {
    pub cash: f64,
    pub debt: f64,
    pub arrears: f64,
    /// Smoothed monthly spending: the base of the cash floor.
    pub spend_ema: f64,
}

/// A1: the local bodies' sub-treasury. `buckets` is `[division * 2 + tier]` (tier 0 panchayats, 1 municipalities); empty until `lb.on`.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct LocalState {
    pub buckets: Vec<LocalBucket>,
    /// Cumulative own revenue, grants, Treasury loans, debt service paid and spending (Rs lakh): the sub-treasury's identity.
    pub cum: [f64; 5],
    /// The month's flows: own revenue, grants, loans, debt service, spending, carved from the central purchases.
    #[serde(skip)]
    pub month: [f64; 6],
}

/// A23 and A19 state (snapshot block 8). Empty and inert until `cluster.on` or a variant directive.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct ClusterState {
    /// Arrays below are built (the first month with `cluster.on`).
    pub init: bool,
    /// This tick's switch (from the lever) and calendar month.
    pub active: bool,
    pub cal: i32,
    /// `[recipe * nz + taluk]`: the opening related mass (zero-jump base), its lagged value, the capability stock (plant-years), and the
    /// placement accumulators (stride scheduling).
    pub base: Vec<f64>,
    pub mature: Vec<f64>,
    pub capab: Vec<f64>,
    /// The related output flow at the first month on: the capability counts only experience above it (D-270).
    pub base_flow: Vec<f64>,
    pub acc: Vec<f64>,
    pub land_scale: f64,
    pub cong0: Vec<f64>,
    pub wage_z: Vec<f64>,
    pub estates: Vec<Estate>,
    pub designations: Vec<Designation>,
    pub holidays: Vec<Holiday>,
    pub supp: Vec<SuppProg>,
    pub anchors: Vec<Anchor>,
    /// Variants in force: (recipe, variant index).
    pub variants: Vec<(usize, usize)>,
    /// A1 (D-273): the local bodies' sub-treasury travels in this block too.
    pub local: LocalState,
    /// Statewide productivity multiplier of each recipe from localisation (1 until then), and the month's caches (not stored).
    pub a_loc: Vec<f64>,
    #[serde(skip)]
    pub mass: Vec<f64>,
    #[serde(skip)]
    pub supply: Vec<f64>,
    #[serde(skip)]
    pub sigma: Vec<f64>,
    #[serde(skip)]
    pub land_price: Vec<f64>,
    #[serde(skip)]
    pub cong: Vec<f64>,
    #[serde(skip)]
    pub port_acc: Vec<f64>,
    #[serde(skip)]
    pub elec: Vec<f64>,
    /// Industrial capacity by taluk (reference-plant units) this month.
    #[serde(skip)]
    pub k_ind: Vec<f64>,
    /// The month's lever values the placement and starter hooks read (mu, beta_loc, beta_sup, beta_start, theta_icor, theta_build,
    /// dfi rate cut, corporate tax rate).
    #[serde(skip)]
    pub lv: Vec<f64>,
}

/// 1965 builds wave 4 (A1, D-304): snapshot block 11 (optional on restore: a snapshot before it starts at the defaults).
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
pub struct Builds65State {
    /// Mobilisation advances the contractors (the pool company) hold and have yet to work off, Rs lakh.
    pub cons_advance: f64,
}

/// 1965 builds wave 4b (A11, A9): snapshot block 12 (optional on restore: a snapshot before it starts at the defaults).
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
pub struct Builds65bState {
    /// A11: the slab income tax's compliance scalar, calibrated at the first month from `tax.pit.calib_ym` (legacy yield over the raw
    /// slab yield); 0 until then.
    pub pit_eta: f64,
    /// A11: the residue of other direct taxes, as a share of the legacy flat class rates (outside the agricultural schedule); and 1 once
    /// calibrated.
    pub pit_resid: f64,
    pub pit_cal: f64,
    /// A9 (local bodies v2): the own-revenue heads' scale (calibrated at the first v2 month), each bucket's twelve-month rings of own revenue
    /// plus statutory grant and of own revenue alone, the rings' month count, and each municipality's bank debt (Rs lakh).
    pub lb_kappa: f64,
    pub lb_ring: Vec<f64>,
    pub lb_own_ring: Vec<f64>,
    pub lb_ring_n: u32,
    pub lb_bank_debt: Vec<f64>,
    /// The month's v2 report (not stored): see `MonthlyOutput::local_bodies_v2`.
    #[serde(skip)]
    pub lb_out: Vec<f64>,
}

/// 1964 builds A8 (and later items): state of the household saving channel and the stabilisation rules; snapshot block 10 (optional on
/// restore: a snapshot before it starts every field at its default, and the levers are off then anyway).
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
pub struct BuildsState {
    /// A8: each cell's real consumption-habit stock (Rs lakh a month at base prices); empty until the saving channel is first on.
    pub hab: Vec<f64>,
    /// A8: last month's price level of each cell's purchases (`p_eff`), which prices the habit.
    pub peff_last: Vec<f64>,
    /// A8: months since the channel was first on (branch growth runs from it).
    pub save_months: f64,
    /// A8: the real deposit rate (deposit rate less 12-month inflation) at the first month on; the channel's zero point.
    pub rr0: f64,
    pub rr0_set: bool,
    /// A8, read by `econ-households::demand` this month: the target-wealth multiplier, the shift in the first marginal propensity,
    /// the habit weight, and each cell's employee Provident Fund contribution.
    pub lam_mult: f64,
    pub a1_shift: f64,
    pub hab_gamma: f64,
    pub hab_theta: f64,
    pub crowd: f64,
    pub pf_cell: Vec<f64>,
    /// A8: last month's Provident Fund contributions on-lent through the development bank's refinance (`credit.dfi.pf_share`).
    pub pf_dfi: f64,
    /// A6: the Bank Rate the rule has reached, and the rate in force when it was first on (0 = not started).
    pub rbk_rule: f64,
    pub rbk0: f64,
}

/// 1964 builds A11: trailing twelve-month rings of the poverty measure (`econ-households::poverty_v2`). Read-only on the economy.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
pub struct PovState {
    /// Months pushed (real ones). 0 = empty: the first push fills every slot with that month.
    pub months: u32,
    /// Household means (consumption plus the ration subsidy at market value), Rs lakh, `[cell * RING + slot]`.
    pub means: Vec<f64>,
    /// The poverty line's cost for the cell's persons, Rs lakh, same layout.
    pub cost: Vec<f64>,
    /// The kingdom's open unemployment rate by slot.
    pub urate: Vec<f64>,
    /// The last mixture Ginis (rural, urban, total) and whether they were ever computed: the 450-cell mixture is the measure's one costly part
    /// (about 100k pair terms), so `pov.gini_every` months apart (V3-444, D-283) it is refreshed and otherwise re-reported.
    pub gini: [f64; 3],
    pub gini_ready: bool,
}

impl Default for BopState {
    fn default() -> Self {
        Self { imf_start: -1, imf_end: -1, imf_tranches: 0, imf_drawn: 0.0, consortium_start: -1, consortium_drawn: 0.0, imf_active: false }
    }
}

/// Labour market and productivity (Milestone 5). Vectors by `LabourId` unless named otherwise; persons.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct LabourState {
    /// Working-age population.
    pub pop: Vec<f64>,
    pub lfpr: Vec<f64>,
    pub lf: Vec<f64>,
    /// Nominal wage index, 1 at the cutover.
    pub wage: Vec<f64>,
    /// Plant employment by recipe and division, `[recipe * n_div + div]` (hoarded towards need).
    pub hoard: Vec<f64>,
    pub emp_public: Vec<f64>,
    /// Plant and construction jobs filled.
    pub emp_formal: Vec<f64>,
    pub emp_construction: Vec<f64>,
    pub informal: Vec<f64>,
    pub unemployed: Vec<f64>,
    /// Share of plant and construction demand that could be staffed.
    pub rho: Vec<f64>,
    /// Movers in training on each mobility edge, slot 0 arrives next.
    pub pipeline: Vec<Vec<f64>>,
    /// Productivity level by recipe, 1 at the cutover, and the cap the scarcest skill puts on output.
    pub tfp: Vec<f64>,
    /// D-216: the productivity level of the first month, the base `labour.emp_elasticity` acts on (empty until then).
    #[serde(default)]
    pub tfp_ref: Vec<f64>,
    pub skill_cap: Vec<f64>,
    /// Educated share of the labour force and urban share of persons at the cutover.
    pub edu_idx0: f64,
    pub urban0: f64,
    /// Output-weighted annual TFP growth of the last month.
    pub tfp_growth: f64,
    /// Exports over output by good, last month.
    pub export_share: Vec<f64>,
    /// Expected-wage ratio of each edge at the cutover (log).
    pub edge_ratio0: Vec<f64>,
    /// Months since the cutover.
    pub months: u32,
    /// Make-up of new entrants before the education drift: the cutover working-age population.
    pub entrant_share: Vec<f64>,
    /// D-247: women's added participation by division (points of the division's rate); snapshot block 6.
    #[serde(skip)]
    pub women_add: Vec<f64>,
}

/// A construction project in progress.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Project {
    pub archetype: usize,
    /// 0 company, 1 government, 2 households.
    pub owner: u8,
    pub company: usize,
    /// Recipe whose capacity an industrial project builds.
    pub recipe: Option<usize>,
    /// Planned value, Rs lakh at the start's prices, and months at full speed.
    pub value: f64,
    pub months: usize,
    /// Share done, 0 to 1.
    pub progress: f64,
    /// Money paid and its value at cutover prices.
    pub spent: f64,
    pub real_spent: f64,
    /// CPI when the project started: its planned value at cutover prices is `value / cpi0`.
    pub cpi0: f64,
    /// Material units a month at full speed, in BoM order; crew wage index at the start, in crew order.
    pub mat_units: Vec<f64>,
    pub crew_wage0: Vec<f64>,
    pub stall_months: u32,
    pub no_money_months: u32,
    pub mothballed: bool,
    /// Months mothballed (lifecycle), and last month's market fill of its materials.
    pub mothball_age: u32,
    pub last_fill: f64,
    /// This month: speed the crew and money allow, and the speed achieved.
    pub v_lab: f64,
    pub v: f64,
    /// Milestone 8: taluk of the plant it builds (None = with the recipe's other plant).
    #[serde(default)]
    pub taluk: Option<u16>,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct ConstructionState {
    pub projects: Vec<Project>,
    /// Dwellings by housing tier.
    pub housing: Vec<f64>,
    /// Housing services at the cutover.
    pub housing_services0: f64,
    /// Finished value at cutover prices by archetype.
    pub completed: Vec<f64>,
}

/// Travel times of the taluk graph (Milestone 5, `spatial_mode = "taluk"`).
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct SpatialState {
    /// Links in force (a, b, hours): the config's, with upgrades applied.
    pub links: Vec<(usize, usize, f64)>,
    /// Shortest travel hours, `[from * n + to]`, and from each taluk to the nearest port.
    pub tau: Vec<f64>,
    pub tau_port: Vec<f64>,
    /// Last month's division roll-ups for the cells (`spatial.cell_feedback_on`): wage premium and price level
    /// over the state's, population-weighted over each division's taluks. Empty = no feedback.
    pub div_wage: Vec<f64>,
    pub div_price: Vec<f64>,
    /// Milestone 8: where the untargeted plant of each recipe stands, `[recipe][taluk]` (rows sum to 1; the
    /// config's locations at the cutover, drifting for consumer services under `spatial.service_clustering_on`),
    /// and the location of all its plant, targeted facilities included (capacity-weighted).
    #[serde(default)]
    pub recipe_base_share: Vec<Vec<f64>>,
    #[serde(default)]
    pub recipe_taluk_share: Vec<Vec<f64>>,
    /// Last month's taluk shares of purchasing power (wage bills where plant stands, public payroll, remittances).
    #[serde(default)]
    pub income_share: Vec<f64>,
}

/// External demography and labour feeds (Core v3). Empty vectors fall back to the standalone drift.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct LabourInput {
    /// Working-age persons by labour group (the 12 `[[labour_division]]` skill groups, `LabourId` order).
    /// Milestone 9B: also accepted as `working_age_by_skill`.
    #[serde(alias = "working_age_by_skill")]
    pub working_age_by_div: Vec<f64>,
    /// Work capacity after morbidity, in [0.7, 1.1].
    pub health_work_cap: f64,
    /// Net monthly emigration by division, persons (positive = outflow).
    pub net_emigration_by_div: Vec<f64>,
    /// Public posts filled by labour group, persons (empty = from the payroll bill). Milestone 9B: also accepted
    /// as `public_posts_by_skill`.
    #[serde(alias = "public_posts_by_skill")]
    pub public_posts_by_div: Vec<f64>,
    /// Union militancy index, 0 = calm (added to the `labour.militancy` lever).
    pub union_militancy: f64,
}

impl Default for LabourInput {
    fn default() -> Self {
        LabourInput {
            working_age_by_div: Vec::new(),
            health_work_cap: 1.0,
            net_emigration_by_div: Vec::new(),
            public_posts_by_div: Vec::new(),
            union_militancy: 0.0,
        }
    }
}

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct HaltFlags {
    pub fx_cover_crisis: bool,
    /// Milestone 7.5 (D-118): import licences squeezed (see `fx.licence_halt_thresh`).
    #[serde(default)]
    pub fx_licence_squeeze: bool,
    pub bank_stress: bool,
    pub fiscal_monetisation: bool,
    /// Milestone 9A: external debt service the usable reserves could not cover this month.
    #[serde(default)]
    pub ext_debt_arrears: bool,
    /// A19 (D-228): reserve cover at or above `rbk.cover_surplus_halt` six months running (the surplus advisory halt; 0 lever = never).
    #[serde(default)]
    pub cover_surplus: bool,
}

/// Household assets: currency, deposits, small savings, chitty and informal claims, gold.
pub const N_ASSETS: usize = 5;
/// Owners of a company: state, domestic private, Indian external, foreign.
pub const N_OWNERS: usize = 4;
/// Lever families every company has: price cap, minimum utilisation, capital injection, state share.
pub const N_COMPANY_LEVERS: usize = 4;

/// One plant of one company.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Facility {
    pub recipe: usize,
    /// Units a month.
    pub capacity: f64,
    /// Physical condition in [condition_min, 1]: wears when maintenance is skipped.
    pub condition: f64,
    /// Capacity units by months to completion; slot 0 matures next.
    pub wip: Vec<f64>,
    /// Shut by a bankruptcy: awaiting a buyer.
    pub mothballed: bool,
    /// Months until a mothballed plant can be auctioned.
    pub mothball_months: u32,
    /// Bank owed the recovery when a mothballed plant is sold.
    pub creditor_bank: usize,
    /// This month's accounts, Rs lakh.
    pub revenue: f64,
    pub materials: f64,
    pub wages: f64,
    pub maintenance: f64,
    pub indirect_tax: f64,
    /// Milestone 8: the taluk a targeted plant stands in (`AddFacilityProject.taluk_id`, a spawned facility's
    /// `taluk`); None = spread with the recipe's untargeted plant.
    #[serde(default)]
    pub taluk: Option<u16>,
}

impl Facility {
    pub fn ebitda(&self) -> f64 {
        self.revenue - self.materials - self.wages - self.maintenance - self.indirect_tax
    }
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct CompanyState {
    pub id: String,
    /// 0 soe, 1 private_dom, 2 foreign_fdi, 3 sme_pool.
    pub kind: u8,
    pub bank: usize,
    pub ownership: [f64; N_OWNERS],
    pub payout: f64,
    pub reinvest_share: f64,
    pub max_leverage: f64,
    /// Scales the effective capacity of every plant.
    pub mgmt_efficiency: f64,
    pub can_expand: Vec<usize>,
    pub facilities: Vec<Facility>,
    /// Sub-ledger of the Firm sector's deposits and loans.
    pub deposits: f64,
    pub wc_loan: f64,
    pub term_loan: f64,
    pub arrears_months: u32,
    /// Output cut after missed debt service, 1 = none.
    pub util_cap: f64,
    /// Sum of the facilities' EBITDA this month.
    pub ebitda: f64,
    /// The pool company's traders' margin: stock changes and resale, which belong to no plant.
    pub merchant_cash: f64,
    /// This month's operating cash: EBITDA, merchant margin and maintenance work sold.
    pub op_cash: f64,
    /// Smoothed operating cash, the base of the lenders' coverage test.
    pub ebitda_ema: f64,
    pub running_cost: f64,
    pub dividend_freeze: u32,
    /// Levers of a company spawned at run time, in `COMPANY_FAMILIES` order (boot companies use the lever table).
    pub dynamic_levers: Option<[f64; N_COMPANY_LEVERS]>,
    /// Unpaid value of the company's construction projects: kept out of the funds it can commit again.
    #[serde(default)]
    pub committed: f64,
    /// Milestone 7 (D-108): shares of the term loan held by each bank other than the company's own (syndicated
    /// credit), by bank index; empty = none. Repayments and write-offs fall on the holders in these shares.
    #[serde(default)]
    pub synd: Vec<f64>,
}

impl CompanyState {
    /// Share of the term loan the company's own bank holds.
    pub fn own_term_share(&self) -> f64 {
        (1.0 - self.synd.iter().sum::<f64>()).clamp(0.0, 1.0)
    }
    /// Loans bank `b` holds of this company: all working capital and its share of the term loan when it is the
    /// company's own bank, its syndicated share otherwise.
    pub fn loans_held_by(&self, b: usize) -> f64 {
        let part = self.synd.get(b).copied().unwrap_or(0.0) * self.term_loan;
        if self.bank == b {
            self.wc_loan + self.term_loan * self.own_term_share() + part
        } else {
            part
        }
    }
    /// Working capacity of a recipe, units a month (mothballed plant excluded).
    pub fn capacity_of(&self, recipe: usize) -> f64 {
        self.facilities.iter().filter(|f| f.recipe == recipe && !f.mothballed).map(|f| f.capacity).sum()
    }
}

/// A project ordered outside the tick, started in the next one.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct PendingProject {
    pub company: usize,
    pub recipe: usize,
    pub capex: f64,
    pub build_months: usize,
    /// Milestone 8: the taluk the plant is built in (None = with the recipe's other plant).
    #[serde(default)]
    pub taluk: Option<u16>,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct BankState {
    pub id: String,
    pub deposit_share: f64,
    pub equity: f64,
    /// Recent write-offs, decaying.
    pub bad_loans: f64,
    /// Merged into another bank by a resolution.
    pub merged: bool,
    /// This month's profit, part of it paid out next month.
    pub profit: f64,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct FinanceState {
    pub companies: Vec<CompanyState>,
    pub banks: Vec<BankState>,
    /// Smoothed utilisation by recipe, for investment.
    pub util_ema: Vec<f64>,
    pub gold_qty: f64,
    /// Bank holdings of public debt over deposits at the cutover.
    pub opening_bond_share: f64,
    pub fdi_backlog: f64,
    /// Milestone 8.5 (D-138): the first month's working days lost (the normal strike level) and the strike
    /// reputation's excess over normal.
    #[serde(default)]
    pub strike_ref: f64,
    #[serde(default)]
    pub strike_rep: f64,
    /// Public debt the central bank has had to buy, and all deficit borrowing, cumulated.
    pub monetised: f64,
    pub borrowed: f64,
    /// Utility constants of each household class's portfolio.
    pub class_const: Vec<[f64; N_ASSETS]>,
    pub pending: Vec<PendingProject>,
    /// Milestone 8 (`credit.dfi_lakh_pa`): development-bank refinance accrued and not yet lent, and the banks'
    /// refinance owed to the RBK, by bank.
    #[serde(default)]
    pub dfi_avail: f64,
    #[serde(default)]
    pub dfi_outstanding: Vec<f64>,
    /// Milestone 8 (`soe.auto_infra_on`): six-month means of utilisation and market fill by recipe (empty = off).
    #[serde(default)]
    pub infra_util_ema: Vec<f64>,
    #[serde(default)]
    pub infra_fill_ema: Vec<f64>,
    /// Milestone 9A (`rbk.bond_interest_on`): the RBK's net worth after its last profit remittance.
    #[serde(default)]
    pub rbk_nw_mark: Option<f64>,
    /// Pre-9A (D-143, `fdi.util_route_thresh`): six-month mean utilisation by recipe that FDI routing reads (empty = off).
    #[serde(default)]
    pub fdi_util_ema: Vec<f64>,
}

/// 1962 builds R1 (D-215): the Food Security Corporation's books, memo accounts inside the Government row of the ledger.
/// `cash` is the Corporation's own balance (reserved from the Treasury's deposits), `debt` what it owes the banks or the
/// Reserve Bank (bonds in the Government row's GovBond), `capital0` its opening capital.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct FscState {
    pub started: bool,
    pub cash: f64,
    pub debt: f64,
    pub capital0: f64,
    pub cum_surplus: f64,
    pub cum_interest: f64,
}

/// State of the fiscal rule, the pay index and the plan envelope.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct FiscalState {
    /// Multiplier the debt rule puts on the tax rates.
    pub tax_rule_mult: f64,
    /// Public pay level and posts, 1 at the cutover.
    pub pay_index: f64,
    pub employment_index: f64,
    /// Last month's figures the rules read.
    pub nominal_gdp: f64,
    pub revenue: f64,
    pub small_savings_inflow: f64,
    /// First-month revenue and GDP, the bases of buoyancy and the plan.
    pub revenue0: f64,
    pub gdp0: f64,
    /// Milestone 8.5 (`fiscal.cutover_anchor`): the last twelve months' revenue, oldest first (empty = off).
    #[serde(default)]
    pub rev_ring: Vec<f64>,
}

impl Default for FiscalState {
    fn default() -> Self {
        FiscalState {
            tax_rule_mult: 1.0,
            pay_index: 1.0,
            employment_index: 1.0,
            nominal_gdp: 0.0,
            revenue: 0.0,
            small_savings_inflow: 0.0,
            revenue0: 0.0,
            gdp0: 0.0,
            rev_ring: Vec::new(),
        }
    }
}

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct CompanyOut {
    pub id: String,
    pub deposits: f64,
    pub wc_loan: f64,
    pub term_loan: f64,
    pub capacity: f64,
    pub wip: f64,
    pub output_value: f64,
    pub op_cash: f64,
    pub capex: f64,
    pub new_term_loan: f64,
    pub interest: f64,
    pub corp_tax: f64,
    pub dividends_gov: f64,
    pub dividends_hh: f64,
    pub repatriated: f64,
    pub default_amount: f64,
    pub arrears_months: u32,
    pub ebitda: f64,
    pub merchant_cash: f64,
    pub maintenance: f64,
    pub ebitda_ema: f64,
    /// Debt service due this month: interest and amortisation.
    pub debt_service: f64,
    /// Forward coverage at which this month's term loan was approved; 0 = no new loan, 999 = no debt service.
    pub new_loan_dscr: f64,
    /// Debts over the book value of plant just after this month's lending.
    pub lending_leverage: f64,
    /// Capacity-weighted condition of working plant.
    pub condition: f64,
    pub restructured: bool,
    pub mothballed_capacity: f64,
    /// Capacity bought at auction this month.
    pub acquired_capacity: f64,
    pub state_share: f64,
    /// Dividends held back by the coverage lock-up this month (`firms.dividend_lockup_on`).
    pub dividend_locked: bool,
    /// This month's term request was set by the replacement floor (`underwriting.dscr_replace_min`).
    pub replacement_credit: bool,
}

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct BankOut {
    pub id: String,
    pub equity: f64,
    pub deposits: f64,
    pub loans: f64,
    pub npl_ratio: f64,
    pub car: f64,
    pub credit_room: f64,
    pub wc_rate: f64,
    pub term_rate: f64,
    pub new_wc: f64,
    pub new_term: f64,
    pub corrective_action: bool,
    pub recapitalised: f64,
    pub merged: bool,
}

/// (division, settlement, community, class) of a cell index.
pub fn cell_dims(i: usize) -> (usize, usize, usize, usize) {
    (i / (N_SET * N_COM * N_CLS), (i / (N_COM * N_CLS)) % N_SET, (i / N_CLS) % N_COM, i % N_CLS)
}

#[derive(Debug, thiserror::Error)]
pub enum EconError {
    #[error("ledger invariant violated: {0}")]
    LedgerInvariantViolation(String),
    #[error("bad input: {0}")]
    BadInput(String),
    #[error("snapshot: {0}")]
    Snapshot(String),
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct EconState {
    pub month_idx: u32,
    pub year: i32,
    pub month: u8,
    pub ledger: LedgerMatrix,

    pub good_price: Vec<f64>,
    pub good_inventory: Vec<f64>,
    /// EMA of real sales, or of real demand (`engine.ema_tracks_demand`), units/month.
    pub good_sales_ema: Vec<f64>,
    /// EMA of imports, units/month: home producers plan for sales net of it (`engine.plan_net_of_imports`).
    #[serde(default)]
    pub good_import_ema: Vec<f64>,
    /// Recipes opened at run time by a directive, in order.
    #[serde(default)]
    pub unlocked: Vec<usize>,
    pub good_ration_stock: Vec<f64>,

    pub rec_capacity: Vec<f64>,
    pub rec_output: Vec<f64>,
    pub rec_util: Vec<f64>,
    pub rec_unit_cost: Vec<f64>,
    pub rec_condition: Vec<f64>,
    /// Planted-area factor of supply-led recipes.
    pub rec_supply_factor: Vec<f64>,
    /// Output of each good last month (all producers).
    pub good_prev_output: Vec<f64>,
    pub world: WorldState,
    pub finance: FinanceState,

    pub hh_persons: Vec<f64>,
    pub hh_adult_equiv: Vec<f64>,
    pub hh_ye: Vec<f64>,
    pub hh_wealth: Vec<f64>,
    pub hh_sol_ema: Vec<f64>,
    pub hh_sol_ring: Vec<f64>,
    pub hh_inc_ring: Vec<f64>,
    pub hh_money_gap: f64,
    /// Milestone 8.5 (D-52 audit): the signed sum of the monthly HH-3 rounding put back into cell wealth.
    #[serde(default)]
    pub cum_hh_rounding_adj: f64,
    /// Milestone 9A: households' financial assets by class `[class][Cur, Dep, SmallSav, InfClaim, gold quantity]`; each
    /// column sums to the ledger's household holding (gold: `finance.gold_qty`). Deposits are the residual of the
    /// class's cell wealth plus its constant share of the opening gap (`hh_class_gap`).
    #[serde(default)]
    pub hh_class_assets: [[f64; N_ASSETS]; 6],
    #[serde(default)]
    pub hh_class_gap: [f64; 6],

    pub cpi: f64,
    /// CPI of the last 12 months, indexed by calendar month - 1.
    pub cpi_ring: [f64; RING],
    pub wage_index: f64,
    pub fiscal: FiscalState,
    #[serde(default)]
    pub fsc: FscState,
    /// 1963 builds W1 (D-218): the IMF stand-by and the aid consortium's credit.
    #[serde(skip)]
    pub bop: BopState,
    /// 1963 builds W2 (D-219): the Plan project ledger.
    #[serde(skip)]
    pub plan: PlanState,
    /// A19 (D-225..D-230): the export order book's baseline, the structural import baseline, short external debt, smoothed landed prices.
    #[serde(skip)]
    pub book: BookState,
    /// D46 (D-231): the export-led investment state.
    #[serde(skip)]
    pub xinv: ExportInv,
    /// D48 (D-235): cumulative output of each export (book) line since `tfp.learn_on` (real units), its learning-curve experience.
    #[serde(skip)]
    pub learn_q: Vec<f64>,
    /// D-243: each company's chitty debt to the informal sector (Rs lakh); snapshot block 5.
    #[serde(skip)]
    pub chitty: Vec<f64>,
    /// D-250 to D-252: services state; snapshot block 7.
    #[serde(skip)]
    pub svc: SvcState,
    /// A23 and A19 (D-270, D-271): agglomeration and recipe variants; snapshot block 8.
    #[serde(skip)]
    pub cluster: ClusterState,
    /// 1964 builds A11: the poverty measure's twelve-month rings; snapshot block 9 (a snapshot before A11 has none: the rings start at the
    /// first month the engine ticks, filled with that month until the window is real).
    #[serde(skip)]
    pub pov: PovState,
    /// 1964 builds A8 and later: saving channel and stabilisation state; snapshot block 10.
    #[serde(skip)]
    pub b64: BuildsState,
    /// 1965 builds wave 4: snapshot block 11.
    #[serde(skip)]
    pub b65: Builds65State,
    /// 1965 builds wave 4b: snapshot block 12.
    #[serde(skip)]
    pub b65b: Builds65bState,
    /// Share of last month's demand for each good that was not met.
    pub good_unmet: Vec<f64>,
    /// Food import bill of last month, held back from capital-goods imports.
    pub food_import_bill: f64,
    /// Last month's firm sales receipts less wages: the surplus paid out this month.
    pub firm_surplus: f64,
    #[serde(default)]
    pub labour: LabourState,
    #[serde(default)]
    pub construction: ConstructionState,
    #[serde(default)]
    pub spatial: SpatialState,
    /// Milestone 8 (`UnlockGood`, `households.unlock_ramp_months`): availability of each good in the household
    /// needs, its target, the level the ramp started from, progress (0 to 1) and ramp length in months. Empty = the
    /// config's availabilities.
    #[serde(default)]
    pub good_avail_curr: Vec<f64>,
    #[serde(default)]
    pub good_avail_target: Vec<f64>,
    #[serde(default)]
    pub good_avail_start: Vec<f64>,
    #[serde(default)]
    pub good_avail_progress: Vec<f64>,
    #[serde(default)]
    pub good_avail_ramp_months: Vec<f64>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct MonthlyInput {
    /// 0 = take the engine's next month.
    pub year: i32,
    pub month: u8,
    pub cell_persons: Vec<f64>,
    pub cell_adult_equiv: Vec<f64>,
    /// None = normal (1.0).
    pub rain_ratio: Option<f64>,
    /// Share of the month's work lost: one value per registry sector, or 13 by legacy sector, or none.
    /// The default is 13 zeros.
    pub sector_lost_days: Vec<f64>,
    pub border_price_overrides: Vec<(String, f64)>,
    pub public_wage_bill: f64,
    /// Government spending by good, Rs lakh.
    pub gov_purchases_by_good: Vec<(String, f64)>,
    pub cell_remittances: Vec<f64>,
    pub lever_patches: Vec<LeverPatch>,
    pub labour: Option<LabourInput>,
    /// Capacity multipliers by taluk this month (a local power failure, a flood), taluk mode only.
    pub taluk_capacity_mult: Vec<(String, f64)>,
    /// Structural changes applied at the start of the tick (Milestone 6).
    #[serde(default)]
    pub directives: Vec<Directive>,
    /// Milestone 9B: government purchases added to the month's own spending (the Plan envelope still runs), Rs
    /// lakh by good: Acts' bodies and programmes, and the domain cores' purchases (Core v3 `mode = 2`).
    pub gov_extra_spend: Vec<(String, f64)>,
    /// Milestone 9B: transfers from the Treasury to households this month (relief, grants), Rs lakh, paid to the
    /// cells pro rata to persons, untaxed.
    pub gov_transfers: f64,
    /// Milestone 9B: a supply multiplier on each sector's plant this month (an outside productivity feed such as
    /// diffusion): one value per registry sector, or 13 by legacy sector, or none. It scales the month's usable
    /// plant alongside the engine's own TFP and is not stored, so it does not compound with it.
    pub ext_tfp_mult: Vec<f64>,
    /// Milestone 9B: capacity multipliers by recipe id this month (salinity, fish stocks and the trawl ban,
    /// tree-crop vintages, disaster damage); several entries for one recipe multiply.
    pub recipe_cap_mult: Vec<(String, f64)>,
    /// Milestone 9B: liquor excise and shop rentals (abkari) collected from households this month, Rs lakh; None =
    /// none. Paid out of the cells' disposable income pro rata to persons and posted Hh -> Gov.
    pub abkari_excise_lakh: Option<f64>,
    /// Milestone 9B: with `cell_persons`, persons who moved between classes inside one (division, settlement,
    /// community) carry their old class's wealth per person to their new class (January class mobility). The
    /// total is unchanged, so HH-3 holds.
    pub cell_wealth_follows_persons: bool,
}

/// A runtime directive (Milestone 6). From Python: a dict with `kind` and the fields, e.g.
/// `{"kind": "UnlockPath", "path_name": "malaysia"}`.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "kind")]
pub enum Directive {
    /// `[[company]]` blueprints, as `Engine::spawn_company_toml`.
    SpawnCompany { toml: String },
    /// A plant ordered outside the market's plans, as `Engine::add_facility_project`; with a taluk (taluk mode) the
    /// plant stands there (Milestone 8).
    AddFacilityProject {
        company_id: String,
        recipe_id: String,
        capex_lakh: f64,
        build_months: u16,
        #[serde(default)]
        taluk_id: Option<String>,
    },
    /// The state takes `target_state_share` of the company, paying `comp_share` of the book equity taken.
    Nationalise { company_id: String, target_state_share: f64, comp_share: f64 },
    /// Opens an era-gated recipe for investment, FDI and substitution.
    UnlockRecipe { recipe_id: String },
    /// Opens every recipe of a development path (`[[path]]` in the config).
    UnlockPath { path_name: String },
    /// A17/A18 (1964 builds): owners pay money into a company that exists (a tranche): equity in the owners' shares (the Treasury's
    /// share from its deposits, households', abroad), and a term loan from the company's bank (a development-bank loan: interest and
    /// repayment run on the loan book).
    FundCompany {
        company_id: String,
        #[serde(default)]
        equity_lakh: f64,
        #[serde(default)]
        loan_lakh: f64,
    },
    /// A19 (1964 builds): puts a recipe on a named era variant (`[[variant]]` in the config), or back on the modern recipe (`variant` empty).
    SetRecipeVariant { recipe_id: String, #[serde(default)] variant: String },
    /// A11 warm start: fills the poverty measure's twelve-month rings when they are empty (a restore from a snapshot made before the measure),
    /// from the replayed months, oldest first. `means` and `cost` are `[month][cell]` flattened (450 cells a month, Rs lakh), `urate` by month.
    /// Ignored when the rings already hold months.
    SeedPoverty { means: Vec<f64>, cost: Vec<f64>, urate: Vec<f64> },
    /// A23: an industrial estate in a taluk: `tier` 0 small, 1 medium, 2 major (cost and months from the design's table).
    AddEstate { taluk_id: String, tier: u8 },
    /// A23: the cluster zone's development-bank rate cut on term loans to the lines (`recipes` empty = every manufacturing line).
    DesignateCluster { taluks: Vec<String>, #[serde(default)] recipes: Vec<String> },
    /// A23: a corporate tax holiday on the plant of the lines in the taluks for `months`.
    SetSiteTaxHoliday { taluks: Vec<String>, #[serde(default)] recipes: Vec<String>, months: u32 },
    /// A23: a supplier-development programme (toolroom and test lab) in a taluk for the lines.
    AddSupplierProg { taluk_id: String, #[serde(default)] recipes: Vec<String> },
    /// A23/A18: a state anchor in a taluk for a line: the mandated ancillary pull, and the Treasury's purchases of the line's output
    /// (`pref_lakh` a month for `pref_months`, 0 = none).
    SetAnchor { recipe_id: String, taluk_id: String, #[serde(default)] mandate: bool, #[serde(default)] pref_lakh: f64, #[serde(default)] pref_months: u32 },
    /// A17 (1964 builds): where a recipe's untargeted plant stands, as shares by taluk id (normalised; taluks left out get 0).
    SetLocation { recipe_id: String, shares: Vec<(String, f64)> },
    /// Milestone 8: a consumer good becomes available to households (imported until a home recipe opens), its
    /// availability ramping along a smoothstep to `target_availability` over `ramp_months`.
    UnlockGood {
        good_id: String,
        target_availability: f64,
        #[serde(default = "default_ramp")]
        ramp_months: u16,
    },
}

fn default_ramp() -> u16 {
    24
}

impl Default for MonthlyInput {
    fn default() -> Self {
        MonthlyInput {
            year: 0,
            month: 0,
            cell_persons: Vec::new(),
            cell_adult_equiv: Vec::new(),
            rain_ratio: None,
            sector_lost_days: vec![0.0; N_LEGACY_SECTORS],
            border_price_overrides: Vec::new(),
            public_wage_bill: 0.0,
            gov_purchases_by_good: Vec::new(),
            cell_remittances: Vec::new(),
            lever_patches: Vec::new(),
            labour: None,
            taluk_capacity_mult: Vec::new(),
            directives: Vec::new(),
            gov_extra_spend: Vec::new(),
            gov_transfers: 0.0,
            ext_tfp_mult: Vec::new(),
            recipe_cap_mult: Vec::new(),
            abkari_excise_lakh: None,
            cell_wealth_follows_persons: false,
        }
    }
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct LeverPatch {
    pub key: String,
    pub value: f64,
}

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct MonthlyOutput {
    pub month_idx: u32,
    pub year: i32,
    pub month: u8,
    pub nominal_gdp: f64,
    pub real_gdp: f64,
    pub cpi: f64,
    pub cpi_yoy: f64,
    pub poverty_headcount: f64,
    pub mean_sol: f64,
    pub fiscal_revenue: f64,
    pub fiscal_expenditure: f64,
    pub fiscal_balance: f64,
    pub sector_output_real: [f64; N_LEGACY_SECTORS],
    pub sector_output_nom: [f64; N_LEGACY_SECTORS],
    pub sector_price: [f64; N_LEGACY_SECTORS],
    pub sector_util: [f64; N_LEGACY_SECTORS],
    pub good_prices: Vec<f64>,
    pub good_supply: Vec<f64>,
    pub good_demand: Vec<f64>,
    pub good_ration_ratio: Vec<f64>,
    pub good_imports: Vec<f64>,
    pub good_exports: Vec<f64>,
    pub recipe_output: Vec<f64>,
    pub recipe_bottleneck_good: Vec<Option<u16>>,
    pub recipe_unit_cost: Vec<f64>,
    /// Energy inputs used per unit of output.
    pub recipe_energy_intensity: Vec<f64>,
    pub cell_consumption: Vec<f64>,
    pub cell_saving: Vec<f64>,
    pub cell_sol: Vec<f64>,
    pub cell_dsol: Vec<f64>,
    pub cell_p_eff: Vec<f64>,
    pub cell_deprived: Vec<f64>,
    /// Aggregate saving over disposable income plus remittances.
    pub saving_rate: f64,
    /// Milestone 8.5: household income paid this month by source (wages with construction wages, property income).
    /// Milestone 8.5: the running sum of the HH-3 rounding put back into cell wealth (`EconState`).
    pub cum_hh_rounding_adj: f64,
    /// Milestone 8.5 (D-135): head-office services bought by the companies this month, Rs lakh.
    pub hq_overhead: f64,
    pub hh_wage_income: f64,
    pub hh_property_income: f64,
    /// Household spending share by need, in compiled need order (sorted by id).
    pub need_spend_share: Vec<f64>,
    /// 1964 builds A11: the poverty measure v2 (read-only). `poverty_headline` is the annual headcount once live (lever `pov.v2_live_from`),
    /// else the legacy `poverty_headcount`, which stays the legacy month figure.
    pub poverty_v2_live: f64,
    pub poverty_headline: f64,
    pub poverty_annual_hcr: f64,
    pub poverty_annual_gap: f64,
    pub poverty_monthly_unadj_hcr: f64,
    /// Rs a head a month: rural, town, city, population-weighted mean.
    pub poverty_line_rs: [f64; 4],
    /// Poverty basket price index (1 at the goods' base prices), population-weighted mean over divisions.
    pub poverty_basket_index: f64,
    /// Real months in the trailing window (12 once full; fewer after a restore from a snapshot without the rings).
    pub poverty_window_months: f64,
    /// Annual (hcr, gap) pairs by division, community, settlement and class.
    pub poverty_by_division: Vec<f64>,
    pub poverty_by_community: Vec<f64>,
    pub poverty_by_settlement: Vec<f64>,
    pub poverty_by_class: Vec<f64>,
    pub consumption_gini_rural: f64,
    pub consumption_gini_urban: f64,
    pub consumption_gini_total: f64,
    /// Rural share below 0.70 of the rural line (Vaidyanathan's left tail).
    pub poverty_rural_below_070: f64,
    /// Per cell: trailing means over the line, and the within-cell spread used.
    pub cell_pov_ratio_ann: Vec<f64>,
    pub cell_pov_sigma: Vec<f64>,
    /// Per cell: trailing 12-month mean consumption per head (Rs a month, ration subsidy included).
    pub cell_pov_mean_head: Vec<f64>,
    /// The month's own ring entries (household means incl. the ration subsidy, and the line's cost, Rs lakh a cell; the open unemployment rate):
    /// what a warm start replays (`Directive::SeedPoverty`).
    pub poverty_month_means: Vec<f64>,
    pub poverty_month_cost: Vec<f64>,
    pub poverty_month_urate: f64,
    pub fx_reserves: f64,
    pub ledger_max_row_err: f64,
    pub hh_reconciliation_err: f64,
    pub world_price: Vec<f64>,
    pub fx_rate: f64,
    pub reserve_cover_months: f64,
    pub fx_licence: [f64; FX_CLASSES],
    pub export_value: f64,
    pub import_value: f64,
    /// Milestone 9A.5B (D-160): India's rupee settlement of the rice leg this month, Rs lakh.
    #[serde(default)]
    pub india_settle: f64,
    /// Units shipped to and from each region, all goods.
    pub region_exports: Vec<f64>,
    pub region_imports: Vec<f64>,
    /// Milestone 9A.5B: imports by region at base prices (real volume), and the same without rice (`quota_good`).
    #[serde(default)]
    pub region_imports_real: Vec<f64>,
    #[serde(default)]
    pub region_imports_real_nonrice: Vec<f64>,
    /// Port units asked for by trade, and the share of non-food maritime volume shipped.
    pub port_trade_demand: f64,
    pub port_ratio: f64,
    pub export_duty_revenue: f64,
    pub slide_duty_revenue: f64,
    pub stab_subsidy_paid: f64,
    pub stab_fund: Vec<f64>,
    pub slide_rate: Vec<f64>,
    pub halt_flags: HaltFlags,
    pub companies: Vec<CompanyOut>,
    pub banks: Vec<BankOut>,
    pub bank_rate: f64,
    pub deposit_rate: f64,
    pub bond_stock: f64,
    pub small_savings: f64,
    pub gov_interest: f64,
    pub monetised_this_month: f64,
    /// Milestone 7: bank reserves the central bank absorbed this month by bond sales (`rbk.sterilise_share`).
    #[serde(default)]
    pub sterilised: f64,
    /// Shares of currency, deposits, small savings, chitty and gold.
    pub portfolio: [f64; N_ASSETS],
    pub gold_qty: f64,
    pub investment: f64,
    pub fdi_commitments: f64,
    pub fdi_disbursed: f64,
    /// Milestone 8.5 (D-138): the strike reputation's excess over normal (0 = normal) and this month's intensity.
    pub fdi_strike_rep: f64,
    pub strike_intensity: f64,
    pub wage_index: f64,
    /// Wage bill of production by labour group (`LabourId` order).
    pub labour_wage_bill: Vec<f64>,
    pub public_wage_bill: f64,
    pub public_debt: f64,
    pub tax_rule_mult: f64,
    pub plan_purchases: f64,
    /// Informal and chitty returns paid to households.
    pub chitty_paid: f64,
    /// Treasury capital put into failing banks, and deposits lost by uninsured holders.
    pub bank_recap: f64,
    pub uninsured_loss: f64,
    pub nationalisation_comp: f64,
    /// Capital orders placed with home industry (Rs lakh) and the share of the scarcer capital good delivered.
    pub capex_orders: f64,
    pub capex_fill: f64,
    /// Reserve headroom ran out and imports or other payments abroad were cut.
    pub fx_floor_binding: bool,
    /// Target portfolio shares of each household class.
    pub class_portfolio: Vec<[f64; N_ASSETS]>,
    /// Milestone 9A: external public debt (Rs lakh), this month's aid (grant, loan), service paid and interest
    /// accrued; the RBK's bond interest and profit remitted; the rupee-trade clearing balance; households' chitty
    /// claims written off; the class asset book and its largest column gap to the ledger.
    pub ext_debt: f64,
    pub ext_aid_grant: f64,
    pub ext_aid_loan: f64,
    pub ext_debt_service: f64,
    pub ext_interest: f64,
    pub rbk_bond_interest: f64,
    pub rbk_remit: f64,
    pub clearing_bal: f64,
    pub chitty_writeoff: f64,
    pub hh_class_assets: Vec<[f64; N_ASSETS]>,
    pub hh_class_recon_err: f64,
    /// Labour by division (`LabourId` order): labour force, plant and construction jobs, public posts, informal
    /// work, open unemployment rate, wage index and the share of demand staffed.
    pub labour_force: Vec<f64>,
    pub labour_formal: Vec<f64>,
    pub labour_public: Vec<f64>,
    pub labour_informal: Vec<f64>,
    pub labour_unemp_rate: Vec<f64>,
    pub labour_wage: Vec<f64>,
    pub labour_rho: Vec<f64>,
    /// Open unemployment: all, general pool, educated pool.
    pub unemp_total: f64,
    pub unemp_gen: f64,
    pub unemp_ed: f64,
    /// Output-weighted productivity level and its annual growth.
    pub tfp_mean: f64,
    pub tfp_growth: f64,
    pub recipe_tfp: Vec<f64>,
    pub recipe_skill_cap: Vec<f64>,
    /// Construction: projects running, stalled, mothballed; money paid; work done at cutover prices.
    pub projects_active: usize,
    pub projects_stalled: usize,
    pub projects_mothballed: usize,
    /// Projects scrapped this month and their sunk work written off, Rs lakh at cutover prices (lifecycle).
    pub projects_scrapped: usize,
    /// Spending lines of `fiscal_expenditure`: goods bought (plan and given), ration procurement, grants to
    /// companies, public construction, export subsidies.
    pub gov_goods: f64,
    pub gov_procurement: f64,
    pub gov_grants: f64,
    pub gov_works: f64,
    pub gov_subsidies: f64,
    /// Milestone 9C: the revenue lines of `fiscal_revenue` (household direct tax, sales tax, ration sales, tariffs,
    /// corporation tax, state companies' dividends, abkari excise) and the transfers to households in `fiscal_expenditure`.
    pub rev_hh_tax: f64,
    pub rev_sales_tax: f64,
    pub rev_ration: f64,
    /// A1: the Treasury's subsidy on wheat and kerosene sold on the ration card (Rs lakh a month).
    #[serde(default)]
    pub ration_x_subsidy: f64,
    pub rev_tariff: f64,
    pub rev_corp_tax: f64,
    pub rev_soe_dividends: f64,
    pub rev_excise: f64,
    /// A7 (`tax.resid_on`): the residual heads (stamps, motor vehicles, land revenue, other duties) on household spending, Rs lakh.
    #[serde(default)]
    pub rev_resid: f64,
    pub gov_transfers: f64,
    /// Milestone 9C: the paid part of the ration's in-kind foodgrain (`ration.inkind_share`), Rs lakh.
    pub gov_inkind_paid: f64,
    /// V3-290 (D-213): the ration issued this month (units of the ration good) and its value at the good's market price (Rs lakh);
    /// the economic subsidy is `ration_cost` less `rev_ration`.
    pub ration_issued: f64,
    pub ration_cost: f64,
    /// Closing ration stock and the month's entitlement (units), for the stock cover in months.
    pub ration_stock: f64,
    pub ration_entitled: f64,
    /// D-215: the Food Security Corporation (`fsc.on`): its balance, debt, the month's operating result (issue payments less
    /// procurement and interest, before borrowing), interest, borrowing, repayment, grant and debt takeover, and its net worth
    /// (opening capital plus cumulative result and grants, ration stock at the market price).
    pub fsc_cash: f64,
    pub fsc_debt: f64,
    pub fsc_result: f64,
    pub fsc_interest: f64,
    pub fsc_borrowed: f64,
    pub fsc_repaid: f64,
    pub fsc_grant: f64,
    pub fsc_takeover: f64,
    pub fsc_net_worth: f64,
    /// 1963 builds W1 (D-217, D-218): the IMF stand-by's conditions in force (0/1), Rs lakh drawn from the stand-by and the
    /// consortium so far, and the export-linked inputs' share of the month's export earnings that cleared free of licence.
    pub bop_imf_active: f64,
    pub bop_imf_drawn: f64,
    pub bop_consortium_drawn: f64,
    pub fx_retention_used: f64,
    /// D-222: external debt repaid early out of reserves above the ceiling this month (Rs lakh).
    pub ext_prepaid: f64,
    /// D-223: the level gain the Plan's commissioned infrastructure gives productivity (`exp(tfp.infra_scale x ...)`) in agriculture and
    /// industry, manufacturing and power, and services; 1 without `tfp.bounded_on`.
    pub infra_mult_agri: f64,
    pub infra_mult_mfg: f64,
    pub infra_mult_serv: f64,
    /// W2 (D-219): the Plan's building grants (Rs lakh), the building part of the month's outlay, the financing throttle, the
    /// Provident Fund contribution and balance, and the physical stock commissioned so far: MW (hydro + thermal), hectares, km,
    /// kt a year, seats, beds; plus the cumulative real capital commissioned in the nine classes.
    pub plan_project_grants: f64,
    pub plan_effective: f64,
    pub plan_rho_fin: f64,
    pub pf_contrib: f64,
    pub pf_fund: f64,
    /// A19 (D-227): the Provident Fund booked as Government debt to households: balance counted in `public_debt` (0 with
    /// `finance.pf_is_debt` off), paid out this month, and the month's outlay on Plan capital-goods imports (`plan.fx_import_on`).
    pub pf_withdrawn: f64,
    pub plan_fx_import: f64,
    /// A19 (D-228): BoP credit (IMF and consortium) in the external debt, and early repayment by tier this month.
    pub ext_short_debt: f64,
    pub ext_prepaid_short: f64,
    pub ext_prepaid_conc: f64,
    /// A19 (D-228): months in a row the cover has been at or above `rbk.cover_surplus_halt`, and the halt flag (1 = at least 6 months).
    pub cover_surplus_run: f64,
    pub cover_surplus_flag: f64,
    /// A19 (D-225, D-226): export orders the book offered this month (Rs lakh at home prices is not kept; units are), imports the structural
    /// rule asked for before licences, in units' base-price value, by class (food, intermediate, capital).
    pub export_book_orders: f64,
    /// D46 (D-231): the Treasury's export subsidy paid this month (Rs lakh), pioneer plants started, and capital spent under the export pull.
    pub export_subsidy_paid: f64,
    pub export_pioneers: f64,
    pub export_pull_capex: f64,
    pub import_struct_food: f64,
    pub import_struct_int: f64,
    pub import_struct_cap: f64,
    pub plan_mw_added: f64,
    pub plan_irrigated_ha_added: f64,
    pub plan_road_km_added: f64,
    pub plan_port_kt_added: f64,
    pub plan_school_seats_added: f64,
    pub plan_hospital_beds_added: f64,
    pub plan_commissioned_real: f64,
    /// Division wage premia and price levels the cells were given next month (`spatial.cell_feedback_on`).
    pub division_wage_premium: Vec<f64>,
    pub division_price_rel: Vec<f64>,
    pub scrapped_value: f64,
    pub construction_spend: f64,
    /// Direct payments abroad for turnkey equipment of projects (Rs lakh).
    pub construction_fx: f64,
    pub construction_real_work: f64,
    /// Persons the projects' crews asked for, by division.
    pub construction_crew_demand: Vec<f64>,
    /// Lowest material fill of the month's projects (1 = no shortage).
    pub construction_material_fill: f64,
    /// Dwellings by tier, housing services over the cutover, and the rent good's price.
    pub housing_stock: Vec<f64>,
    pub housing_rel: f64,
    pub rent_price: f64,
    /// Finished value at cutover prices by archetype, cumulated.
    pub construction_completed: Vec<f64>,
    /// Taluk mode: output at base prices, consumer price index, wage index (state = 1) and the lowest fill of a
    /// local good, by taluk; and the population-weighted coefficient of variation of the wage index.
    pub taluk_output: Vec<f64>,
    pub taluk_cpi: Vec<f64>,
    pub taluk_wage: Vec<f64>,
    pub taluk_local_fill: Vec<f64>,
    pub wage_dispersion: f64,
    /// Milestone 8, taluk mode: each taluk's share of purchasing power and of the output of the income-clustered
    /// consumer services.
    #[serde(default)]
    pub taluk_income_share: Vec<f64>,
    #[serde(default)]
    pub taluk_service_share: Vec<f64>,
    /// A1 (1964 builds): local bodies this month, Rs lakh: own revenue, grants from the Treasury, Treasury loans, debt service paid, spending,
    /// carved out of the central purchases; then their cash, debt and arrears at month end.
    #[serde(default)]
    pub local_bodies: Vec<f64>,
    /// 1965 builds A9 (local bodies v2), Rs lakh this month: own revenue by head (house tax, profession tax, land cess, entertainment tax,
    /// vehicle fees), the motor vehicle tax compensation, grants attached for overdue debt service, the squeeze (0-1), buckets with new
    /// borrowing blocked by the caps, new bank borrowing, bank debt, local payroll, the households' tax credit, the heads' scale.
    #[serde(default)]
    pub local_bodies_v2: Vec<f64>,
    /// A36 (1964 builds), taluk mode: the economy by place, reporting only. Gross output at the month's prices (Rs lakh) and plant
    /// jobs (persons) by taluk (the recipes' plant shares), and the same summed to the five divisions (`division_names`).
    #[serde(default)]
    pub taluk_output_nom: Vec<f64>,
    #[serde(default)]
    pub taluk_employment: Vec<f64>,
    #[serde(default)]
    pub division_output_nom: Vec<f64>,
    #[serde(default)]
    pub division_employment: Vec<f64>,
    #[serde(default)]
    pub division_names: Vec<String>,
    /// Population-weighted effective availability of each good to the cells (after the `min_sol` gate).
    #[serde(default)]
    pub good_adoption_mean: Vec<f64>,
    /// Term credit lent under development-bank refinance this month, and the infrastructure projects queued.
    #[serde(default)]
    pub dfi_credit_disbursed: f64,
    /// 1965 builds A5: the month's change in the banks' loan books by step: [settle, sovereign..auto-infrastructure, invest, foreign
    /// investment, projects to the books' close, the overdraft bridge, the rest (the Food Security Corporation)], then term
    /// repayments, refinance outstanding and the book at the month's end (Rs lakh).
    #[serde(default)]
    pub credit_routes: Vec<f64>,
    #[serde(default)]
    pub auto_infra_starts: f64,
    /// Capital spending those projects were queued for, Rs lakh.
    #[serde(default)]
    pub auto_infra_capex: f64,
    /// 1965 builds A11: the slab income tax. 1 when it sets the households' tax; the compliance scalar in use; its yield (equal to
    /// `rev_hh_tax` when on), the legacy flat-rate yield it replaces and the agricultural income tax kept on its own schedule (Rs lakh a
    /// month); taxpayers above the exemption (units: earners, posts and households); taxpayers and tax by group (private earners,
    /// public posts, surplus households); taxpayers whose top slab is each of the five, and tax by slab; tax over earned income by class.
    /// Zero before `tax.pit.calib_ym` while off.
    #[serde(default)]
    pub pit_on: f64,
    #[serde(default)]
    pub pit_eta: f64,
    #[serde(default)]
    pub pit_yield: f64,
    #[serde(default)]
    pub pit_legacy_yield: f64,
    /// The residue of other direct taxes on the old flat rates, and the households' whole direct tax the schedule sets (slabs +
    /// agricultural + residue; `rev_hh_tax` when on).
    #[serde(default)]
    pub pit_other_direct: f64,
    #[serde(default)]
    pub pit_hh_tax: f64,
    #[serde(default)]
    pub pit_ait: f64,
    #[serde(default)]
    pub pit_taxpayers: f64,
    #[serde(default)]
    pub pit_taxpayers_by_group: Vec<f64>,
    #[serde(default)]
    pub pit_tax_by_group: Vec<f64>,
    #[serde(default)]
    pub pit_slab_units: Vec<f64>,
    #[serde(default)]
    pub pit_slab_tax: Vec<f64>,
    #[serde(default)]
    pub pit_eff_rate_by_class: Vec<f64>,
}
