mod common;
use common::*;

#[test]
fn test_snapshot_determinism() {
    let mut a = engine(None);
    let input = baseline(&a);
    run(&mut a, 6, &input);
    let blob = a.snapshot_bytes().unwrap();
    let rest = run(&mut a, 6, &input);

    let mut b = engine(None);
    b.restore_bytes(&blob).unwrap();
    let again = run(&mut b, 6, &input);
    for (x, y) in rest.iter().zip(&again) {
        assert_eq!(bincode::serialize(x).unwrap(), bincode::serialize(y).unwrap(), "month {}", x.month_idx);
    }
    assert_eq!(a.snapshot_bytes().unwrap(), b.snapshot_bytes().unwrap());
}

#[test]
fn bad_input_leaves_state_unchanged() {
    let mut e = engine(None);
    let before = e.snapshot_bytes().unwrap();
    let mut input = baseline(&e);
    input.gov_purchases_by_good.push(("no_such_good".into(), 1.0));
    assert!(e.tick_month(&input).is_err());
    let mut input = baseline(&e);
    patch(&mut input, "no.such.lever", 1.0);
    assert!(e.tick_month(&input).is_err());
    assert_eq!(before, e.snapshot_bytes().unwrap());
}
