//! A23 and A19 (1964 builds): the agglomeration tables (`collab/core-v3/gemini/raw/neon-answers-6.md`, simplified: D-270) built once
//! from the compiled recipes and goods, and the recipe variants (A19, D-271). The engine's `cluster` module reads them; nothing here runs
//! unless `cluster.on` is set or a `SetRecipeVariant` directive names a variant.
use crate::compile::{Good, Need, Recipe, Sector};

/// Named defaults of the design's parameter table (section 8). The few the sessions steer are levers (`cluster.*`); the rest are these.
#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct ClusterParams {
    pub w_io: f64,
    pub w_lab: f64,
    pub w_in: f64,
    pub w_buy: f64,
    pub rel_floor: f64,
    pub rel_off_cap: f64,
    pub lambda_loc: f64,
    pub lambda_sup: f64,
    pub lambda_port: f64,
    pub beta_pop: f64,
    pub beta_w: f64,
    pub beta_pwr: f64,
    pub beta_port: f64,
    pub beta_land: f64,
    pub zeta_ind: f64,
    pub gamma_land: f64,
    pub beta_cong: f64,
    pub cong_k1: f64,
    pub cong_k2: f64,
    pub eps_hi: f64,
    pub eps_mid: f64,
    pub eps_lo: f64,
    pub loc_floor: f64,
    pub cong_prod_g: f64,
    pub lambda_mat: f64,
    pub estate_cost: [f64; 3],
    pub estate_months: [i32; 3],
    /// Land the three estate tiers add, in reference-plant units (25, 60 and 120 sheds at a sixth of a plant each).
    pub estate_land: [f64; 3],
    pub estate_om: f64,
    pub beta_est: f64,
    pub estate_build_cut: f64,
    pub beta_dfi: f64,
    pub beta_tax: f64,
    pub tax_rho: f64,
    pub anchor_alpha: f64,
    pub anchor_decay: f64,
    pub supp_mat_boost: f64,
    pub supp_eps_boost: f64,
    pub supp_cost: f64,
    pub supp_months: i32,
    pub supp_om_pa: f64,
    pub cap_decay: f64,
    pub e_half: f64,
    pub build_floor: f64,
    /// Reference plant = this share of the median manufacturing line's opening capacity value (Rs lakh a month).
    pub kref_mult: f64,
    /// Industrial land is sized so that the opening state-wide use is this share of capacity.
    pub land_util0: f64,
    pub land_scale_exp: f64,
    /// Mangalore: seasonal lighterage port weight to May 1974, the monsoon months' weight, and after the harbour.
    pub mangalore_port: f64,
    pub mangalore_monsoon: f64,
    pub mangalore_after: f64,
    pub mangalore_open: i32,
}

impl Default for ClusterParams {
    fn default() -> Self {
        ClusterParams {
            w_io: 0.35,
            w_lab: 0.35,
            w_in: 0.15,
            w_buy: 0.15,
            rel_floor: 0.10,
            rel_off_cap: 0.85,
            lambda_loc: 1.40,
            lambda_sup: 0.60,
            lambda_port: 0.45,
            beta_pop: 1.0,
            beta_w: 2.5,
            beta_pwr: 0.9,
            beta_port: 0.85,
            beta_land: 0.65,
            zeta_ind: 0.8,
            gamma_land: 2.0,
            beta_cong: 1.2,
            cong_k1: 0.15,
            cong_k2: 2.0,
            eps_hi: 0.065,
            eps_mid: 0.045,
            eps_lo: 0.025,
            loc_floor: 0.05,
            cong_prod_g: 0.08,
            lambda_mat: 0.025,
            estate_cost: [35.0, 75.0, 140.0],
            estate_months: [18, 24, 30],
            estate_land: [4.0, 10.0, 20.0],
            estate_om: 0.03,
            beta_est: 0.85,
            estate_build_cut: 0.25,
            beta_dfi: 0.25,
            beta_tax: 2.0,
            tax_rho: 0.01,
            anchor_alpha: 0.5,
            anchor_decay: 0.015,
            supp_mat_boost: 0.6,
            supp_eps_boost: 0.25,
            supp_cost: 20.0,
            supp_months: 12,
            supp_om_pa: 4.0,
            cap_decay: 0.005,
            e_half: 12.0,
            build_floor: 0.55,
            kref_mult: 0.5,
            land_util0: 0.5,
            land_scale_exp: 0.7,
            mangalore_port: 0.20,
            mangalore_monsoon: 0.0,
            mangalore_after: 0.75,
            mangalore_open: 1974 * 12 + 4,
        }
    }
}

/// A19: a recipe's era variant, applied at run time by `SetRecipeVariant` (as changes to the recipe, undone on a switch back).
#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Variant {
    pub id: String,
    pub recipe: usize,
    /// The wage bill per unit is multiplied by this (a larger labour cost share).
    pub wage_mult: f64,
    /// Productivity (a multiplier on the recipe's effective TFP, below 1).
    pub tfp_mult: f64,
    /// Added to the recipe's `fx_capex_share`.
    pub fx_add: f64,
    /// Extra input per unit of output (good, quantity): the imported intermediate (bulk drugs, components).
    pub add_inputs: Vec<(usize, f64)>,
    /// The month (year * 12 + month - 1) the modern variant takes over again; 0 = until a directive says so.
    pub until: i32,
}

#[derive(Clone, Debug, Default, serde::Serialize, serde::Deserialize)]
pub struct ClusterTables {
    /// Relatedness R[r] as (q, value) pairs above the floor, the diagonal 1 included; symmetric.
    pub rel: Vec<Vec<(usize, f64)>>,
    /// V_up[r]: (q, share of r's cost that buys q's output), directional.
    pub vup: Vec<Vec<(usize, f64)>>,
    pub eligible: Vec<bool>,
    /// Non-ubiquitous material input share, power input share, labour cost share, port sensitivity, localisation elasticity.
    pub a_mat: Vec<f64>,
    pub a_elec: Vec<f64>,
    pub ell_cost: Vec<f64>,
    pub x_port: Vec<f64>,
    pub eps: Vec<f64>,
    /// Value (Rs lakh a month at base prices) of one unit a month of each recipe's capacity.
    pub unit_value: Vec<f64>,
    pub k_ref: f64,
    pub variants: Vec<Variant>,
    pub p: ClusterParams,
}

const UBIQUITOUS: [&str; 10] = [
    "electricity_ind",
    "electricity_dom",
    "industrial_water",
    "freight_logistics",
    "port_handling",
    "refined_fuels",
    "svc_banking_insur",
    "svc_housing_rent",
    "svc_trade_retail",
    "telecom_bandwidth",
];

fn cosine(a: &[f64], b: &[f64]) -> f64 {
    let (mut ab, mut aa, mut bb) = (0.0, 0.0, 0.0);
    for (x, y) in a.iter().zip(b) {
        ab += x * y;
        aa += x * x;
        bb += y * y;
    }
    ab / (aa.sqrt() * bb.sqrt() + 1e-12)
}

fn pearson(a: &[f64], b: &[f64]) -> f64 {
    let n = a.len() as f64;
    let (ma, mb) = (a.iter().sum::<f64>() / n, b.iter().sum::<f64>() / n);
    let (mut ab, mut aa, mut bb) = (0.0, 0.0, 0.0);
    for (x, y) in a.iter().zip(b) {
        ab += (x - ma) * (y - mb);
        aa += (x - ma).powi(2);
        bb += (y - mb).powi(2);
    }
    if aa < 1e-12 || bb < 1e-12 {
        0.0
    } else {
        ab / (aa.sqrt() * bb.sqrt())
    }
}

/// Builds the tables. `eng_group` is the index of the engineers' labour group (a recipe rich in it has the high localisation elasticity).
pub fn build(recipes: &[Recipe], goods: &[Good], needs: &[Need], sectors: &[Sector], n_labour: usize, eng_group: Option<usize>, variants: Vec<Variant>) -> ClusterTables {
    let p = ClusterParams::default();
    let nr = recipes.len();
    let ng = goods.len();
    let ubiq: Vec<bool> = goods.iter().map(|g| UBIQUITOUS.contains(&g.id.as_str())).collect();
    let id_of = |name: &str| goods.iter().position(|g| g.id == name);
    // Input cost shares a[r][g] (of the recipe's output value at base prices; a CES group spread by its weights).
    let mut a = vec![vec![0.0; ng]; nr];
    for (r, rc) in recipes.iter().enumerate() {
        let out_v = goods[rc.output].base_price.max(1e-12);
        for i in &rc.essential {
            a[r][i.good] += i.qty * goods[i.good].base_price / out_v;
        }
        for g in &rc.ces {
            let w: f64 = g.items.iter().map(|x| x.1).sum::<f64>().max(1e-12);
            for (gi, al) in &g.items {
                a[r][*gi] += g.qty * al / w * goods[*gi].base_price / out_v;
            }
        }
    }
    let spec = |r: usize| -> Vec<f64> { (0..ng).map(|g| if ubiq[g] { 0.0 } else { a[r][g] }).collect() };
    let a_spec: Vec<Vec<f64>> = (0..nr).map(spec).collect();
    // Direct vertical linkage: what r buys from the recipes that make a good.
    let mut vup = vec![vec![0.0; nr]; nr];
    for r in 0..nr {
        for q in 0..nr {
            if q == r {
                continue;
            }
            let mut v = a_spec[r][recipes[q].output];
            for bp in &recipes[q].byproducts {
                v += a_spec[r][bp.good];
            }
            vup[r][q] = v.min(1.0);
        }
    }
    // Buyer profiles: who buys the good (recipes' input shares, households' need weights) and whether it is exportable.
    let nn = needs.len();
    let mut buyer = vec![vec![0.0; nr + nn + 1]; nr];
    for r in 0..nr {
        let g = recipes[r].output;
        for k in 0..nr {
            buyer[r][k] = if recipes[k].appended { 0.0 } else { a_spec[k][g] };
        }
        for (n, need) in needs.iter().enumerate() {
            buyer[r][nr + n] = need.goods.iter().filter(|x| x.0 == g).map(|x| x.1).sum();
        }
        buyer[r][nr + nn] = if goods[g].exportable { 0.5 } else { 0.0 };
    }
    let mut lab = vec![vec![0.0; n_labour.max(1)]; nr];
    for (r, rc) in recipes.iter().enumerate() {
        for (l, s) in &rc.labour_mix {
            if (l.0 as usize) < n_labour {
                lab[r][l.0 as usize] += s;
            }
        }
    }
    let sector_c = |g: usize| -> bool {
        sectors.get(goods[g].sector.ix()).map_or(false, |s| s.id.starts_with('C'))
    };
    let eligible: Vec<bool> = (0..nr).map(|r| sector_c(recipes[r].output) && !recipes[r].appended).collect();
    let mut rel = vec![Vec::new(); nr];
    for r in 0..nr {
        rel[r].push((r, 1.0));
        for q in 0..nr {
            if q == r || !eligible[r] || !eligible[q] {
                continue;
            }
            let io = vup[r][q].max(vup[q][r]);
            let lb = pearson(&lab[r], &lab[q]).max(0.0);
            let inn = cosine(&a_spec[r], &a_spec[q]);
            let buy = cosine(&buyer[r], &buyer[q]);
            let raw = p.w_io * io + p.w_lab * lb + p.w_in * inn + p.w_buy * buy;
            if raw >= p.rel_floor {
                rel[r].push((q, raw.min(p.rel_off_cap)));
            }
        }
    }
    let vup_sp: Vec<Vec<(usize, f64)>> =
        (0..nr).map(|r| (0..nr).filter(|&q| vup[r][q] > 1e-9 && eligible[q]).map(|q| (q, vup[r][q])).collect()).collect();
    let g_elec = id_of("electricity_ind");
    let g_port = id_of("port_handling");
    let unit_value: Vec<f64> = recipes.iter().map(|r| goods[r.output].base_price).collect();
    let mut a_mat = vec![0.0; nr];
    let mut a_elec = vec![0.0; nr];
    let mut ell_cost = vec![0.0; nr];
    let mut x_port = vec![0.0; nr];
    let mut eps = vec![p.eps_mid; nr];
    for (r, rc) in recipes.iter().enumerate() {
        a_mat[r] = a_spec[r].iter().sum::<f64>().min(1.0);
        a_elec[r] = g_elec.map_or(0.0, |g| a[r][g]);
        ell_cost[r] = (rc.wage_per_unit / goods[rc.output].base_price.max(1e-12)).clamp(0.0, 1.0);
        let a_port = g_port.map_or(0.0, |g| a[r][g]);
        x_port[r] = (a_port * 10.0 + 0.6 * goods[rc.output].cet_share0 + 0.4 * rc.fx_capex_share).clamp(0.0, 1.5);
        let eng = eng_group.map_or(0.0, |e| rc.labour_mix.iter().filter(|x| x.0 .0 as usize == e).map(|x| x.1).sum());
        eps[r] = if eng >= 0.15 {
            p.eps_hi
        } else if rc.icor >= 4.0 {
            p.eps_lo
        } else {
            p.eps_mid
        };
    }
    // One reference plant for every line: half the median opening capacity value of the manufacturing lines.
    let mut vals: Vec<f64> = (0..nr).filter(|&r| eligible[r] && recipes[r].init_capacity > 0.0).map(|r| recipes[r].init_capacity * unit_value[r]).collect();
    vals.sort_by(|x, y| x.total_cmp(y));
    let k_ref = if vals.is_empty() { 1.0 } else { vals[vals.len() / 2] * p.kref_mult };
    ClusterTables { rel, vup: vup_sp, eligible, a_mat, a_elec, ell_cost, x_port, eps, unit_value, k_ref, variants, p }
}
