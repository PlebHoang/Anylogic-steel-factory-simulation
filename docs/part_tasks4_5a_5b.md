## Task 4 – Optimization Experiment

**What Changed**
- Added `<OptimizationExperiment ActiveObjectClassId="1795189862127">` named `OptTotalProduction` under `<Experiments>` via `builders/tasks4_5a_5b.py`.
- Configured objective `root.totalProduction()` with `<Maximize>true</Maximize>`, `<AutomaticStop>false</AutomaticStop>`, `<MaximumIterations>100</MaximumIterations>`, fixed random seed (`RandomNumberGenerationType = fixedSeed`, `SeedValue = 1`), and `<ModelTimeProperties>` set to `Stop at specified time` with `InitialTime = 0.0` and `FinalTime = 100000.0` ms.
- Configured discrete design parameters `inputRate` (`Min = 0.5`, `Max = 10`, `Step = 0.5`) and `cranesNumber` (`Min = 10`, `Max = 20`, `Step = 1`), keeping `ladlesWeight`, `coilWeight`, `coilsPerLadle`, `probPLTCM`, and `probCR` as `FIXED`.
- Added `<Requirement>` enforcing `root.totalProduction()` `GREATER_OR_EQUAL` `2000`.

**Why This Step**
- Slide 52 requires maximizing total output over 100 iterations at stop time 100,000 ms while varying `inputRate` and `cranesNumber` subject to a minimum production requirement of 2,000 units.
- Pre-run infeasibility math shows why the 2,000 bound produces all-infeasible iterations when `coil_1` spawns 1 copy per slab: two `ScrapInput` sources generate at most `2 * inputRate` ladles/s over `100` s (`100,000` ms), each ladle yields 1 slab and 1 coil, and every 4 coils yield 3 finished products (2 `HR` + 1 batch of 2 for downstream lines), giving `150 * inputRate <= 1500 < 2000` even at `inputRate = 10`. Reporting the best infeasible point (`1500` upper bound) directly explains the constraint violation without distorting the model.

**Why Not Alternatives**
- A parameter variation experiment tests all `20 * 11 = 220` grid points exhaustively without using OptQuest search or recording requirement feasibility, whereas `OptimizationExperiment` matches the 100-iteration specification.
- Increasing `coil_1` replication copies or lowering the `2000` requirement bound would artificially make iterations feasible, contradicting the baseline `coil_1 = 1` contract and slide 52 requirement.

**Verification Proof**
- `test_09_task4_optimization_and_task5a_maintenance` in `tests/test_alp_oracle.py` verifies `OptTotalProduction` presence, `ObjectiveFunctionCode == "root.totalProduction()"`, `Maximize == "true"`, `MaximumIterations == "100"`, `FinalTime == "100000.0"`, and `Requirement` (`root.totalProduction() >= 2000`).
- `test_02_model_identity_and_ids` verifies globally unique `<Id>` tags generated from `IdGen(1796006000001, 1796006099999)`.

---

## Task 5a – Crane Failures and Maintenance

**What Changed**
- Updated `Main` parameter `cranesNumber` default value from `10` to `15`.
- Enabled random failures and repairs on `Cranes` (`ResourcePool`): `enableFailuresRepairs = true`, `initialTimeToFailure = exponential(1.0/6)` (`MINUTE`), `timeBetweenFailures = exponential(1.0/6)` (`MINUTE`), and `repairTime = 2` (`MINUTE`).
- Added the 5-block preventive maintenance flowchart below the main process in `Main`: `MaintenanceOrder` (`Source`, `INTERARRIVAL_TIME`, `5` `MINUTE`) → `SeizeForMaint` (`Seize`, `seizeFromOnePool = true`, `resourcePool = Cranes`, `resourceQuantity = 2`, `maximumCapacity = true`, `priority = 100`, `sendResources = false`) → `Maintenance` (`Delay`, `delayTime = 2` `MINUTE`, `maximumCapacity = true`) → `ReleaseMaint` (`Release`) → `MaintDone` (`Sink`), wired by 4 connectors (`connMaint1`–`connMaint4`).

**Why This Step**
- Built-in `ResourcePool` failure parameters model independent per-crane breakdowns (MTTF 6 minutes, MTTR 2 minutes) using `1.0/6` floating-point division rather than Java integer `1/6` (which evaluates to `0`).
- A separate high-priority (`priority = 100` vs default `0`) `Seize`/`Delay`/`Release` maintenance loop claims 2 cranes every 5 minutes for 2 minutes without waiting behind production queues.
- Steady-state crane capacity math gives `0.75 * N - 0.8 -> N = 15`: each crane has availability `6 / (6 + 2) = 0.75`, scheduled maintenance consumes `2 * (2 / 5) = 0.8` cranes on average, and solving `0.75 * N - 0.8 >= 10` yields `N = 15` (`0.75 * 15 - 0.8 = 10.45` available cranes) to match the 10-crane failure-free baseline.

**Why Not Alternatives**
- Using `Cranes` built-in `enableMaintenance` for 2 cranes simultaneously is awkward because `ResourcePool` maintenance triggers per unit rather than seizing a fixed pair of 2 cranes on a single 5-minute clock; the `Source -> Seize -> Delay -> Release -> Sink` loop models "2 cranes every 5 minutes" cleanly.
- Keeping `cranesNumber = 10` leaves only `0.75 * 10 - 0.8 = 6.7` effective cranes, starving `EAF_1`/`EAF_2` and `PLTCM`.

**Verification Proof**
- `test_09_task4_optimization_and_task5a_maintenance` verifies `cranesNumber == "15"`, `enableFailuresRepairs == "true"`, `initialTimeToFailure == "exponential(1.0/6)"` (`MINUTE`), `timeBetweenFailures == "exponential(1.0/6)"` (`MINUTE`), `repairTime == "2"` (`MINUTE`), all 5 maintenance blocks, `resourceQuantity == "2"`, and `priority == "100"`.
- `test_11_connectors_no_dangling_references` verifies `connMaint1`–`connMaint4` resolve cleanly against `Main` embedded objects.
- `test_code_style.py` verifies `1.0/6` avoids the integer-division `1/6` pattern.

---

## Task 5b – Refurbishing Dynamics (System Dynamics Sub-Model)

**What Changed**
- Created `ActiveObjectClass` `Refurbishing` with 3 SD parameters (`InitialBadSlabs = 10000`, `RefurbProductivity = 0.01`, `RefurbLearnFactor = 0.15`), 2 SD stocks (`BadSlabs` initialized to `InitialBadSlabs`, `RefurbishedSlabs` initialized to `0`), 1 SD flow (`refurbishingRate = ManualRefurbishing + AutoRefurbishing` from `BadSlabs` to `RefurbishedSlabs`), 3 auxiliary dynamic variables (`TotalBadSlabs = InitialBadSlabs + get_Main().output_slab`, `ManualRefurbishing = RefurbProductivity * BadSlabs`, `AutoRefurbishing = RefurbLearnFactor * RefurbishedSlabs * BadSlabs / TotalBadSlabs`), and all 9 SD `<Link>` dependencies in `<Dependences>`.
- Instantiated `Refurbishing` in `Main` as embedded object `refurbishing`, added `TimePlot` `plotRefurbishing` on `Main` (time window `100`, recurrence `0.1`, plotting `refurbishing.BadSlabs` and `refurbishing.RefurbishedSlabs`), and added `SimulationExperiment` `SimRefurbishing` with `StopOption = Stop at specified time` and `FinalTime = 100.0`.

**Why This Step**
- Encapsulating the System Dynamics stock-and-flow loop inside `Refurbishing` keeps `Main`'s discrete-event flowchart uncluttered while reading live slab output via `get_Main().output_slab`.
- Explicitly resolves slide 53's two specification ambiguities:
  1. `TotalSlabs` typo: slide 53's `AutoRefurbishing` formula references an undefined `TotalSlabs` variable; resolved by dividing by `TotalBadSlabs` (`InitialBadSlabs + get_Main().output_slab`).
  2. 10% prose vs formula: slide 53 prose states "10 % of the slabs are bad", whereas the slide's formula defines `TotalBadSlabs = InitialBadSlabs + output_slab` (100% of `output_slab` rather than `0.10 * output_slab`). Implemented the slide's explicit formula (`InitialBadSlabs + get_Main().output_slab`); additionally, at `FinalTime = 100.0` ms, `output_slab` is `0`, so both forms yield the exact same trajectory over `[0, 100]` ms.

**Why Not Alternatives**
- Placing SD stocks directly onto `Main` mixes continuous SD layout with the plant floor and flowcharts, making `Refurbishing` harder to inspect and violating `contract.json` (`required_agents` includes `Refurbishing`).
- Reusing the default `Simulation` experiment with a 100 ms stop time would conflict with Task 4 (`100000.0` ms) and Task 5a (multi-minute runs), so a dedicated `SimRefurbishing` experiment isolates the 100 ms SD verification run.

**Verification Proof**
- `test_10_task5b_refurbishing_sd` verifies `refurbishing` in `Main`, all 9 SD variables/stocks/flow in `Refurbishing`, `TotalBadSlabs` formula `InitialBadSlabs + get_Main().output_slab`, `AutoRefurbishing` referencing `TotalBadSlabs`, exactly 9 `<Link>` elements in `<Dependences>`, and `SimRefurbishing` with `FinalTime == "100.0"`.
- `test_02_model_identity_and_ids` and `test_code_style.py` verify unique IDs and comment-free, beginner-simple expressions.
