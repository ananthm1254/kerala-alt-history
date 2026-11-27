//! `companies.toml` and `banks.toml`.
use serde::Deserialize;

use crate::ConfigError;

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct FirmParams {
    pub pool_company: String,
    pub corp_tax_by_kind: [f64; 4],
    pub amort_months: f64,
    pub insolvency_months: u32,
    pub default_share: f64,
    pub cash_buffer_months: f64,
    pub target_utilisation: f64,
    pub invest_kappa: f64,
    pub alpha_util: f64,
    pub alpha_profit: f64,
    pub risk_premium: f64,
    pub max_monthly_invest: f64,
    pub capex_wage_share: f64,
    pub util_ema_alpha: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct FdiParams {
    pub global_pool: f64,
    pub disburse_rate: f64,
    pub company: String,
    pub recipes: Vec<String>,
    pub rival_attractiveness: Vec<f64>,
    pub w_unit_cost: f64,
    pub w_tax: f64,
    pub w_ftz: f64,
    pub w_rer: f64,
    pub w_infra: f64,
    pub w_unrest: f64,
}

#[derive(Copy, Clone, Debug, Deserialize, PartialEq, serde::Serialize)]
#[serde(rename_all = "snake_case")]
pub enum CompanyKind {
    Soe,
    PrivateDom,
    ForeignFdi,
    SmePool,
}

#[derive(Copy, Clone, Debug, Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct Ownership {
    pub state: f64,
    pub dom_priv: f64,
    pub indian_ext: f64,
    pub foreign_fdi: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawFacility {
    pub recipe: String,
    pub capacity: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawCompany {
    pub id: String,
    #[serde(default)]
    pub name: String,
    pub kind: CompanyKind,
    pub bank: String,
    pub ownership: Ownership,
    #[serde(default)]
    pub deposit_weight: f64,
    #[serde(default)]
    pub init_deposits: f64,
    #[serde(default)]
    pub init_wc_loan: f64,
    #[serde(default)]
    pub init_term_loan: f64,
    pub dividend_payout: f64,
    #[serde(default)]
    pub reinvest_share: f64,
    pub max_leverage: f64,
    #[serde(default)]
    pub can_expand_recipes: Vec<String>,
    #[serde(default)]
    pub facilities: Vec<RawFacility>,
}

impl RawCompany {
    pub fn check(&self) -> Result<(), ConfigError> {
        let o = self.ownership;
        let parts = [o.state, o.dom_priv, o.indian_ext, o.foreign_fdi];
        let ok = parts.iter().all(|x| *x >= 0.0)
            && (parts.iter().sum::<f64>() - 1.0).abs() < 1e-6
            && (0.0..=1.0).contains(&self.dividend_payout)
            && (0.0..=1.0).contains(&self.reinvest_share)
            && self.max_leverage >= 0.0
            && [self.init_deposits, self.init_wc_loan, self.init_term_loan, self.deposit_weight]
                .iter()
                .all(|x| x.is_finite() && *x >= 0.0)
            && self.facilities.iter().all(|f| f.capacity.is_finite() && f.capacity >= 0.0);
        if ok {
            Ok(())
        } else {
            Err(ConfigError::Invalid(format!("company {}: ownership must sum to 1 and amounts be non-negative", self.id)))
        }
    }
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct FinanceParams {
    pub spread_dep: f64,
    pub spread_wc: f64,
    pub spread_term: f64,
    pub spread_npl: f64,
    pub spread_bond: f64,
    pub small_savings_premium: f64,
    pub chitty_premium: f64,
    pub car: f64,
    pub car_halt: f64,
    pub phi_npl: f64,
    pub npl_decay: f64,
    pub bank_payout: f64,
    pub bond_appetite: f64,
    pub dfi_lakh_pa: f64,
    pub monetise_warn: f64,
    pub bank_trust_npl_weight: f64,
    pub wage_pi_weight: f64,
    pub wage_util_weight: f64,
    pub wage_util_threshold: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct PortfolioParams {
    pub share0: [f64; 5],
    pub adj_speed: f64,
    pub return_beta: [f64; 5],
    pub gold_inflation_beta: f64,
    pub trust_beta: [f64; 5],
    pub gold_price: f64,
    pub gold_inflation_annual: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawBank {
    pub id: String,
    pub deposit_share: f64,
    pub opening_equity: f64,
}
