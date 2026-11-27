use econ_ledger::*;
use rand::{rngs::StdRng, Rng, SeedableRng};

#[test]
fn test_ledger_conservation_stress() {
    let mut rng = StdRng::seed_from_u64(1961);
    let mut l = LedgerMatrix::default();
    for _ in 0..10_000 {
        let a = INSTITUTIONS[rng.gen_range(0..N_INST)];
        let b = INSTITUTIONS[rng.gen_range(0..N_INST)];
        let j = INSTRUMENTS[rng.gen_range(0..N_INSTR)];
        let x: f64 = rng.gen_range(-1.0..1.0);
        if rng.gen_bool(0.5) {
            l.transfer(a, b, j, x);
        } else {
            l.issue(a, b, j, x);
        }
    }
    assert!(l.max_instrument_residual() < 1e-12);
    let nw: f64 = INSTITUTIONS.iter().map(|&i| l.net_worth(i)).sum();
    assert!(nw.abs() < 1e-12);
}
