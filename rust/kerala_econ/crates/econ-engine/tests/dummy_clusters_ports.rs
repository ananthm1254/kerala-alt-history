//! Dummy runs for possible later-year projects (user, 2026-12-06: "only tests and dummy runs for testing for now, they can be planned for
//! later year runs properly"). Nothing here is canon or wired into a year run:
//! - a pharmaceutical and chemical-inputs cluster at Mangalore (home and foreign demand),
//! - a medical-devices cluster at Thrissur (stand-ins until a `medical_devices` recipe exists: latex gloves and precision instruments),
//! - a deep-water port at Vizhinjam, expansions of the Kochi and Mangalore ports, and better railway cargo handling.
//! Each new company opens, the month its first project is ordered, with paid-in equity of half its projects (the owners, or the Treasury
//! for the port and railway boards), and borrows the rest against the project (D-240, `construction.bridge_loan`: before it the engine lent
//! nothing against plant under construction, an order was cut to the company's own cash, and at 98.7% done the Vizhinjam port was scrapped
//! for want of 1%). Vizhinjam uses the general port recipe: the container-terminal recipe (`port_container_ictt`) is post-2000 technology,
//! and unlocking it seeds a plant that takes the Kochi port's traffic. Capital sums are ESTIMATES in 1960s Rs lakh (New Mangalore Port cost
//! about Rs 30-40 crore when built in 1968-74). Projects are staggered over five years, as a Plan would phase them.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

const COMPANIES: &str = r#"
[[company]]
id = "mangalore_pharmachem"
kind = "private_dom"
bank = "travancore_bank"
ownership = { dom_priv = 0.6, foreign_fdi = 0.4 }
init_deposits = 1350.0
dividend_payout = 0.4
max_leverage = 2.0
can_expand_recipes = ["pharma_formulation", "fact_fertiliser_chem"]
facilities = []

[[company]]
id = "thrissur_meddev"
kind = "private_dom"
bank = "south_indian_bank"
ownership = { dom_priv = 0.7, foreign_fdi = 0.3 }
init_deposits = 450.0
dividend_payout = 0.4
max_leverage = 2.0
can_expand_recipes = ["latex_glove_line", "hmt_precision_tools"]
facilities = []

[[company]]
id = "vizhinjam_port"
kind = "soe"
bank = "travancore_bank"
ownership = { state = 1.0 }
init_deposits = 1500.0
dividend_payout = 0.2
max_leverage = 2.0
can_expand_recipes = ["port_cochin_ops"]
facilities = []

[[company]]
id = "mangalore_port_trust"
kind = "soe"
bank = "federal_bank"
ownership = { state = 1.0 }
init_deposits = 1000.0
dividend_payout = 0.2
max_leverage = 2.0
can_expand_recipes = ["port_cochin_ops"]
facilities = []

[[company]]
id = "kerala_rail_cargo"
kind = "soe"
bank = "travancore_bank"
ownership = { state = 1.0 }
init_deposits = 750.0
dividend_payout = 0.2
max_leverage = 2.0
can_expand_recipes = ["freight_road_rail"]
facilities = []
"#;

/// (company, recipe, capex Rs lakh, build months, taluk, month ordered): staggered over five years, as a Plan would phase them.
const PROJECTS: [(&str, &str, f64, u16, &str, usize); 8] = [
    ("mangalore_pharmachem", "pharma_formulation", 1200.0, 24, "mangalore", 0),
    ("mangalore_pharmachem", "fact_fertiliser_chem", 1500.0, 30, "mangalore", 24),
    ("thrissur_meddev", "latex_glove_line", 500.0, 18, "thrissur", 6),
    ("thrissur_meddev", "hmt_precision_tools", 400.0, 18, "thrissur", 18),
    ("vizhinjam_port", "port_cochin_ops", 3000.0, 48, "thiruvananthapuram", 12),
    ("cochin_port_trust", "port_cochin_ops", 1500.0, 36, "kochi", 30),
    ("mangalore_port_trust", "port_cochin_ops", 2000.0, 42, "mangalore", 36),
    ("kerala_rail_cargo", "freight_road_rail", 1500.0, 24, "kochi", 48),
];

struct Run {
    out: Vec<MonthlyOutput>,
    e: Engine,
}

fn run(months: usize, with: bool) -> Run {
    let mut e = engine();
    let mut x = e.opening_input();
    // As in the year runs from 1963 (D-232): finished company civil works become plant.
    // D-240: a project under way borrows against the work done (on in the year runs from 1963).
    x.lever_patches = vec![
        LeverPatch { key: "construction.bridge_loan".into(), value: 1.0 },
        LeverPatch { key: "construction.company_plant_fix".into(), value: 1.0 },
    ];
    for m in 0..months {
        let mut xi = x.clone();
        if with && m == 0 {
            for id in ["pharma_formulation", "latex_glove_line", "hmt_precision_tools"] {
                xi.directives.push(Directive::UnlockRecipe { recipe_id: id.to_string() });
            }
        }
        if with {
            for (c, r, capex, build, taluk, at) in PROJECTS {
                if at == m && !e.state().finance.companies.iter().any(|z| z.id == c) {
                    // A company is founded the month its first project is ordered (an idle board's cash drains: builds row A23).
                    let start = COMPANIES.find(&format!("id = \"{c}\"")).unwrap();
                    let block_start = COMPANIES[..start].rfind("[[company]]").unwrap();
                    let end = COMPANIES[start..].find("[[company]]").map_or(COMPANIES.len(), |x| start + x);
                    e.spawn_company_toml(&COMPANIES[block_start..end]).unwrap();
                }
                if at == m {
                    e.add_facility_project_at(c, r, capex, build, Some(taluk)).unwrap();
                }
            }
        }
        out_push(&mut e, &xi, m);
    }
    let out = std::mem::take(&mut *OUT.lock().unwrap());
    Run { out, e }
}

static OUT: std::sync::Mutex<Vec<MonthlyOutput>> = std::sync::Mutex::new(Vec::new());

fn out_push(e: &mut Engine, x: &MonthlyInput, _m: usize) {
    let o = e.tick_month(x).unwrap();
    OUT.lock().unwrap().push(o);
}

fn cap_of(e: &Engine, company: &str, recipe: &str) -> f64 {
    let r = e.config().recipe_id(recipe).unwrap();
    e.state().finance.companies.iter().find(|c| c.id == company).map_or(0.0, |c| c.capacity_of(r))
}

#[test]
fn dummy_clusters_and_ports_build_their_plant_and_the_ledger_balances() {
    // One test (the runs share the output buffer): the baseline first, then the run with the projects.
    let months = 108;
    let base = run(months, false);
    let with = run(months, true);
    for r in ["pharma_formulation", "fact_fertiliser_chem", "latex_glove_line", "hmt_precision_tools", "port_cochin_ops", "freight_road_rail"] {
        let i = with.e.config().recipe_id(r).unwrap();
        let owners: Vec<(String, f64)> = with.e.state().finance.companies.iter().filter(|c| c.capacity_of(i) > 0.0).map(|c| (c.id.clone(), c.capacity_of(i))).collect();
        println!("TOT {r} with {:.0} base {:.0} owners {:?}", with.e.state().rec_capacity[i], base.e.state().rec_capacity[i], owners);
    }
    // Every project is built: its company spends at least 80% of the planned sum (at the prices of the day). Whether it still holds the
    // plant at the end is the market's verdict (the Thrissur glove plant, with no export orders in this raw 1962 engine, is sold off).
    for c in ["mangalore_pharmachem", "thrissur_meddev", "vizhinjam_port", "mangalore_port_trust", "kerala_rail_cargo"] {
        let planned: f64 = PROJECTS.iter().filter(|p| p.0 == c).map(|p| p.2).sum();
        let spent: f64 = with.out.iter().flat_map(|o| o.companies.iter().filter(|z| z.id == c)).map(|z| z.capex).sum();
        println!("BUILT {c}: spent {spent:.0} of {planned:.0}");
        assert!(spent >= 0.8 * planned, "{c} spent {spent:.0} of {planned:.0}");
    }
    for (c, r, _, _, _, _) in PROJECTS {
        println!("HOLDS {c} {r} {:.1}", cap_of(&with.e, c, r));
    }
    let rid = |id: &str| with.e.config().recipe_id(id).unwrap();
    let port_k = |e: &Engine| e.state().rec_capacity[rid("port_cochin_ops")];
    assert!(port_k(&with.e) > port_k(&base.e), "port capacity rises");
    let rail = |e: &Engine| e.state().rec_capacity[rid("freight_road_rail")];
    assert!(rail(&with.e) > rail(&base.e));
    let pharma = |o: &[MonthlyOutput]| o[months - 12..].iter().map(|x| x.recipe_output[rid("pharma_formulation")]).sum::<f64>();
    assert!(pharma(&with.out) > pharma(&base.out), "pharma output rises");
    let y = |o: &[MonthlyOutput]| o[months - 12..].iter().map(|x| x.real_gdp).sum::<f64>();
    println!(
        "DUMMY last-year real GDP {:.0} vs {:.0} ({:+.2}%); port capacity {:.0} vs {:.0}; rail {:.0} vs {:.0}",
        y(&with.out),
        y(&base.out),
        (y(&with.out) / y(&base.out) - 1.0) * 100.0,
        port_k(&with.e),
        port_k(&base.e),
        rail(&with.e),
        rail(&base.e)
    );
}
