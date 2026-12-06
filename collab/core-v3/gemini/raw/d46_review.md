# Neon's review of D46 (export-led investment), 2026-12-06 (pasted by the user)

**Verdict:** Solid diagnosis and clean scope. D46 pinpoints exactly why A19's export book was inert (`pkg_a` at 4.1% on vs. 4.3% off)—orders can fill existing plant, but nothing builds or finances plant for export—and fits neatly into the existing ledger and `ExtState` without touching 1962 bit-identity. **Approve for build after fixing five concrete math/edge-case bugs in Section 3** and folding `trade.export_subsidy` (with its fiscal post) into this same worker pass.

---

### 1. Five Must-Fix Bugs in Section 3

1. **Brownfield (`K0 > 0`) deadlock and `chi` mismatch on `A[r]` (Sections 3.3–3.5).**
* Section 3.3 caps book orders at `chi × (K[r] − K0[r]) × u0`, but Section 3.4 computes `gap = (A[r](t + build_months) / u_t / chi) − K[r] − pipeline[r]` using total `K[r]` instead of incremental `(K[r] − K0[r])`. Any `BOOK` recipe with cutover capacity `K0 > 0` gets `gap < 0`, no pioneer (since `K > 0`), and zero book orders (`K − K0 == 0`), so it stays permanently dead.
* Similarly, Section 3.3 initializes `A[r]` at `pioneer_units × u0` (omitting `chi`), while book orders are capped at `chi × pioneer_units × u0`. For any line with `chi < 0.90`, first-month fill is at most `chi < 0.90`, so `A[r]` can never grow.
* **Fix:** Measure `gap` against incremental capacity: gap_r = (K0_r + A_r(t + build_months) / (u_t chi_r)) − K_r − pipeline_r. Initialize `A[r] = chi[r] × pioneer_units × u0` when a line opens (including brownfield lines where `K − K0 == 0` once `profit_x` clears the hurdle), so both greenfield and existing 1962 lines can expand for export.

2. **Idle-capacity blow-up on low-`chi` lines (Sections 3.2–3.4).**
* Dividing `A[r]` by `chi` in `gap` forces a recipe with `chi = 0.25` (e.g., rubber tyres or light engineering) to build **4 units of total plant** to serve **1 unit of export**. If domestic demand is flat, 75% of that new plant sits idle—crushing realised utilisation and domestic prices—even though `profit_x` in 3.2 evaluates return at full `u_t` on `P_exp_net` as if the whole plant exported.
* **Fix:** Separate domestic-base `chi` from export-pulled plant orientation: either (a) allow incremental capacity `K − K0` in `BOOK` to export up to `chi_inc = 0.85` once domestic orders clear (simplest, matches real export-oriented plants), or (b) restrict D46's export pull to dedicated export lines (`chi >= 0.65`) and scale `profit_x` by actual exportable share.

3. **Frozen 1962 `UC` for unopened lines creates inflation illusion (Section 3.2).**
* Defining pre-production `UC` as `base_price / (1 + markup)` freezes unit cost at 1962 rupees. After 4–6 years of 6–8%/yr wage and input inflation, `P_exp_net` rises with `E_t × P_world` while static `UC` does not, making late-opening lines look spuriously hyper-profitable and triggering pioneers even under severe real appreciation.
* **Fix:** Compute pre-production `UC[r]` from **live** BOM input prices (`P_{i,t-1}`) and current `wage_index_t`—the same formula `econ-prod` Step 4 uses for active recipes.

4. **Undefined `gap` for price-makers (Sections 3.3–3.4).**
* Section 3.3 gives price-makers (cashew, coir) no ceiling `A[r]`, but Section 3.4 still computes `gap` from `A[r]`. Without an explicit branch, price-makers either get `gap = 0` (never expand) or `gap = ∞`.
* **Fix:** For price-makers, bypass `A[r]` in 3.4 so expansion is governed directly by `min(K × max_growth / 12, book × clamp(kappa × pull_x, 0, max_monthly_invest))`, and confirm `P_exp_net` reads the endogenous world price so Test X3's self-limiting feedback closes.

5. **Brittle 90% fill cliff, phantom forward projection, and small-base doubling trap (Sections 3.3–3.4).**
* **90% cliff:** A hard `fill >= 0.90` cutoff means 89% utilisation freezes `A[r]` completely while 91% gives full `0.35/yr` growth. Replace with a smooth ramp: g_eff = access_growth × clamp((fill − 0.60) / 0.30, 0, 1). Add mild network atrophy (e.g., `-0.10/yr`, floored at pioneer size) if `fill < 0.25` for 6+ months so prolonged real appreciation actually erodes buyer networks.
* **Phantom projection:** Project `A[r](t + build_months)` using `g_eff_A` (current realised access growth), not unconditional `access_growth`—otherwise a stalled line with 0% fill still projects an expanding future ceiling and keeps building.
* **Small-base trap:** With `export.max_growth = 0.40/yr`, a greenfield line starting from one pioneer plant needs **2.5 years** just to add a second plant. From a small 1964 pioneer, a line can barely reach 0.2% of GDP by 1972. Floor the monthly expansion cap at `max(K × max_growth / 12, pioneer_units / 12)` (at most 1 extra standard plant/year while tiny, transitioning smoothly to `40%/yr` once `K > 2.5 × pioneer_units`).

---

### 2. Three Smaller Design Checks

* **FTZ pioneer fallback (Section 3.5):** Hard-routing pioneers to the FDI pool whenever `fdi.ftz > 0` risks starving domestic pioneers if the FDI pool is small (Rs 150–450 lakh/mo in 1963–71) or already committed. Try FDI first when `fdi.ftz > 0` and pool funds are available, then fall back to `modern_mfg_pool`.
* **Parity with `profit_home` (Section 3.2 & 3.6):** Verify `profit_x` matches the exact depreciation and `capital_per_unit` basis used by `profit_home` in `firms::desired` and `underwrite`, so `risk_x = 0.04` is a true differential hurdle rather than accidentally double- or under-counting depreciation. In `underwrite`, weight `profit_x` by the project's actual export share (`chi_inc` if export-pulled, not necessarily static `chi`).
* **Build `trade.export_subsidy.<sec>` now (Section 8):** Include it in this pass—it is tiny and is the exact Korean/Taiwanese duty-drawback lever needed at the June 1963 halt. Make sure it posts an explicit `transfer(Gov, Firm, Dep, subsidy)` on the ledger rather than acting as a free price wedge, so I-1/I-2 hold and the Treasury pays for drawbacks.

---

### 3. Tests (Section 6) & Policy Probe (Section 7)

* **Add two targeted unit tests to Section 6:**
* **X1b (Brownfield line):** A `BOOK` recipe with `K0 > 0` and positive export margin expands above `K0` within 36 months (directly guards Bug 1).
* **X2b (Inflation neutrality):** Uniformly double domestic wages and all domestic input prices while holding `E × P_world` fixed; an unopened line must **not** spawn a pioneer (directly guards Bug 3).
* **Section 7 policy probe — two notes before reading 6D:**
* Test `fx.crawl_ppp_weight = 0.80` alongside `1.0`: in 6B, `PPP = 1.0` combined with 0.25 pass-through pushed `pkg_b` CPI to 883, so comparing `0.80` vs. `1.0` once export supply responds will show whether export expansion cures the inflation loop.
* **Expect reserves to stay high (or rise further) in X5:** D46 should finally separate `pkg_a`/`pkg_b` from `pkg_c` on manufacturing share, export share, unemployment, and growth—but until the residual import rule, Plan `fx_share`, and Provident Fund debt accounting from the previous review are built, higher exports will add even more FX to the existing 19–25 month reserve pile. That is expected; do not tune D46 parameters down to fight a reserve surplus caused by the import side.
