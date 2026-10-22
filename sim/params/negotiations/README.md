# Negotiation Menus

Menus as data for the K7 negotiation kit v1 (sim/BUILD-PLAN.md P1-2).

## YAML schema
```yaml
year: "1949"                    # or "1947-1948"
seed_offset: 2                  # canon rng = default_rng(canon_seed * 10 + seed_offset)
menus:                          # drawn in this order, one rng call each
  - key: cpk_switch             # the result's key (k7.json key)
    title: "Month the CPK leaves the agitation line (approved C1 draw: parliamentary)"   # passed to kits.negotiate
    options: {"1949-02": 0.2, "1949-03": 0.3, "1949-04": 0.3, "1949-05": 0.2}           # order kept
    mods: {"India's railway strike collapses on 9 March": {"1949-03": 1.3, "1949-04": 1.3}}   # optional, static
    mods_if:                    # optional: added to mods when an EARLIER menu's outcome matches
      - {menu: mahe_france, startswith: "agrees", reason: "France agreed in principle to a referendum", mult: {rising: 0.5}}
    kind: menu                  # menu (default) | uniform_int (then lo, hi: rng.integers(lo, hi); no options)
    month: "1948-06"            # optional: month the outcome is known; or {from_menu: <key>} = that menu's outcome
    canon: true                 # default true: in native years the outcome is a proposal for the user
```

`requires: {menu: <earlier key>, equals: "..."}` (or `startswith`): the menu is still drawn, so later draws do not
shift, but when the condition fails its result is marked `"void": true` and is never proposed or stored (A-NG4).
