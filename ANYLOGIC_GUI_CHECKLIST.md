# AnyLogic 8.9.10 GUI Verification Checklist (Layer 4 Hand-Off)

Because AnyLogic 8.9.10 is a desktop Java/Eclipse application not installed in Linux CLI, run this 10-minute verification pass in AnyLogic on Windows after the automated Layers 1–3 pass.

## 1. Open & Compile (M1)
1. Open `PMS_Steel_Mfg_Group8/PMS_Steel_Mfg_Group8/PMS_Steel_Mfg_Group8.alp` in AnyLogic 8.9.10.
2. Click **Build Model** (hammer icon).
3. **Pass criteria:** Zero errors and zero System Dynamics link warnings in the **Problems** view.

## 2. Task 1 – 2D Animation & Parameters (`T1.1`–`T1.5`)
- [ ] **T1.1:** Run `Simulation` at `x1`. Follow one ladle `ScrapInput -> EAF -> LF -> RH -> CSP -> LadleToSlab` and one coil to `storageCoils`.
- [ ] **T1.2:** Confirm `coilsPerLadle` default is `(double)ladlesWeight/coilWeight` (testing `ladlesWeight = 45` yields `4.5`, then restore `40`).
- [ ] **T1.3:** Confirm `ladlesWeight` slider stays within `[10, 150]` so `150/ladlesWeight >= 1`.
- [ ] **T1.4:** Confirm `viewPlant` and `viewCharts` view areas and all 12 process area labels display cleanly.
- [ ] **T1.5:** Temporarily set `inputRate = 0` -> zero ladles enter -> restore `2.5`.

## 3. Task 2 – Diagrams (`T2.1`–`T2.5`)
- [ ] **T2.2:** Pause at ~50,000 ms; confirm `totalProduction()` equals `HR + HRP + CRFH + CRFP + GIGA`.
- [ ] **T2.3:** Confirm `ScrapInput1.count() + ScrapInput2.count() >= output_slab >= output_coil`.
- [ ] **T2.4:** Confirm `histSlabTime` shows positive times for both lines and dynamic mean text updates.
- [ ] **T2.5:** Run in virtual time to `1,000,000 ms`; confirm product mix is within ±3 percentage points of `HR 66.7%, GIGA 12.5%, CRFH 8.3%, HRP 8.3%, CRFP 4.2%`.

## 4. Task 3 – Coil Color Statechart (`T3.1`–`T3.6`)
- [ ] **T3.2 & T3.3:** Pause and click a coil; confirm its active state in `statechart` matches its plant position and oval color.
- [ ] **T3.5:** Pause at `50,000 ms`; confirm each shipping node shows only its matching color (`HR` orange, `HRP` purple, `CRFH` blue, `CRFP` green, `GIGA` gray).
- [ ] **T3.6:** Confirm zero `SelectOutputIn` runtime routing errors up to `1,000,000 ms`.

## 5. Task 4 – Optimization (`T4.1`–`T4.5`)
- [ ] Right-click `OptTotalProduction` -> **Run** (100 iterations, stop time `100,000 ms`, fixed seed `1`).
- [ ] Confirm all iterations report `< 2,000` (infeasible per `150 * inputRate <= 1,500`) and record the best `(inputRate, cranesNumber, totalProduction)` for the report.

## 6. Task 5a – Crane Failures & Maintenance (`T5a.1`–`T5a.6`)
- [ ] Run `Simulation` in virtual time to `3,600,000 ms` (60 minutes) with `cranesNumber = 15`.
- [ ] Confirm `MaintDone.count()` is `11` or `12`.
- [ ] Record 60-minute comparison runs for `cranesNumber = 10, 14, 15, 16` and confirm `15` recovers baseline throughput.

## 7. Task 5b – Refurbishing SD (`T5b.1`–`T5b.6`)
- [ ] Right-click `SimRefurbishing` -> **Run** (stops at time `100`).
- [ ] Confirm `BadSlabs` and `RefurbishedSlabs` cross at `t ≈ 17.7`, reach `(0, 10000)` by `t = 100`, and sum to `10,000` throughout.
- [ ] Run edge cases (`RefurbLearnFactor = 0` -> `BadSlabs(100) ≈ 3,679`; `RefurbProductivity = 0` -> stays `10,000`) and restore defaults (`0.15`, `0.01`).

## 8. Final Submission Check
- [ ] Confirm zero `traceln` calls remain.
- [ ] Confirm folder and `.alp` are named `PMS_Steel_Mfg_Group8`.
- [ ] Save (`Ctrl + S`) and bundle with your 20–30 page group PDF report (with chapter authors named).
