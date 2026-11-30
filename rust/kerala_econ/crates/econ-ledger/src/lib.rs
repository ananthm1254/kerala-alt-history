//! Double-entry stock-flow ledger. An instrument is positive to its holder and negative to its issuer,
//! so every instrument sums to zero across the seven institutions.
use serde::{Deserialize, Serialize};

#[repr(u8)]
#[derive(Copy, Clone, Debug, Eq, PartialEq, Hash, Serialize, Deserialize)]
pub enum Institution {
    Hh = 0,
    Firm = 1,
    Gov = 2,
    Bank = 3,
    Rbk = 4,
    /// The informal credit and chitty pool.
    Inf = 5,
    Row = 6,
}
pub const N_INST: usize = 7;
pub const INSTITUTIONS: [Institution; N_INST] = [
    Institution::Hh,
    Institution::Firm,
    Institution::Gov,
    Institution::Bank,
    Institution::Rbk,
    Institution::Inf,
    Institution::Row,
];

#[repr(u8)]
#[derive(Copy, Clone, Debug, Eq, PartialEq, Hash, Serialize, Deserialize)]
pub enum Instrument {
    Cur = 0,
    Dep = 1,
    Res = 2,
    GovBond = 3,
    Fx = 4,
    WcLoan = 5,
    TermLoan = 6,
    SmallSav = 7,
    InfClaim = 8,
    /// Milestone 9A: external sovereign debt, a liability of `Gov` held by `Row`.
    ExtDebt = 9,
}
pub const N_INSTR: usize = 10;
pub const INSTRUMENTS: [Instrument; N_INSTR] = [
    Instrument::Cur,
    Instrument::Dep,
    Instrument::Res,
    Instrument::GovBond,
    Instrument::Fx,
    Instrument::WcLoan,
    Instrument::TermLoan,
    Instrument::SmallSav,
    Instrument::InfClaim,
    Instrument::ExtDebt,
];

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct LedgerMatrix {
    /// `pos[institution][instrument]` (row-major).
    pub pos: [[f64; N_INSTR]; N_INST],
}

impl LedgerMatrix {
    fn add(&mut self, inst: Institution, instr: Instrument, amount: f64) {
        self.pos[inst as usize][instr as usize] += amount;
    }

    pub fn get(&self, inst: Institution, instr: Instrument) -> f64 {
        self.pos[inst as usize][instr as usize]
    }

    /// Transfer an existing instrument between two institutions.
    pub fn transfer(&mut self, from: Institution, to: Institution, instr: Instrument, amount: f64) {
        if amount == 0.0 {
            return;
        }
        self.add(from, instr, -amount);
        self.add(to, instr, amount);
    }

    /// Create (or, with a negative amount, extinguish) a bilateral claim.
    pub fn issue(&mut self, holder: Institution, issuer: Institution, instr: Instrument, amount: f64) {
        if amount == 0.0 {
            return;
        }
        self.add(holder, instr, amount);
        self.add(issuer, instr, -amount);
    }

    /// Largest absolute instrument sum (invariant I-1). NaN if any position is NaN.
    pub fn max_instrument_residual(&self) -> f64 {
        (0..N_INSTR)
            .map(|j| (0..N_INST).map(|i| self.pos[i][j]).sum::<f64>().abs())
            .fold(0.0_f64, |a, b| if a.is_nan() || b.is_nan() { f64::NAN } else { a.max(b) })
    }

    pub fn net_worth(&self, inst: Institution) -> f64 {
        self.pos[inst as usize].iter().sum()
    }
}
