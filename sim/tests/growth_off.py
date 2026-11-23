"""The growth-build switches and recalibrated values (V3-268 to V3-280) at their pre-build settings, for off-path identity tests.
Add each later build's default-on switch or recalibrated value here, so every identity test keeps the pre-build path."""
BLOCKS = ("plan.v2.on", "cap.v2.on", "credit.term.on", "infra.prod.on", "labour.pool.on", "gate.skill_resp.on")
OLD = {
    "aid.extra.on": 0, "fiscal.aid_in_gap.on": 0, "credit.rbi1960.on": 0, "credit.dfi.crowd.on": 0, "credit.deepen.on": 0, "credit.slack.on": 0, "bank.slr_enforce.on": 0, "credit.tight_term.on": 0, "dev.credit_cap_months": 0.0, "cap.open_dl.on": 0,    # V3-275, V3-279, V3-281, V3-282
    "infra.power.g_elec": 0.045, "infra.psi": [2.0, 3.0, 5.0, 3.5, 3.0, 3.5, 3.5, 3.0], "infra.maint_exp": 1.5,  # V3-278
    "fdi.pool.scale": 1.0, "fdi.beta.bz": [1.1, 0.0], "fdi.beta.bt": [2.0, 1.0], "fdi.beta.beq": [0.9, 0.4],     # V3-280
    "fdi.beta.bA": [0.7, 0.4], "fdi.kbar_lakh": 0.0,
}


def pre_build(levers, label="1961-12"):
    """Set the blocks off and the recalibrated values back on a Levers object (as dated changes from the cutover)."""
    for k in BLOCKS:
        levers.set(k, 0, label)
    for k, v in OLD.items():
        levers.set(k, v, label)
    return levers
