# PMS Steel Manufacturing Plant (Group 8) – Build & Decision Log

This document records every modeling step, code/XML change, design rationale, rejected alternatives, and verification proof from the Phase 1 baseline (`PMS_Stee;_Mfg_Group8.alp`) through Phases 2–4 and Tasks 1–5b into the finished `PMS_Steel_Mfg_Group8.alp`.

---

## Phase 2 – Modeling the Milling Process (Slides 23–29)

### **What Changed**

1. **Added the Material Handling Library**: Registered `com.anylogic.libraries.material_handling` (version `8.0.0`) as a `<RequiredLibraryReference>` on `<Model>` if not already present.
2. **Created Conveyor Space Markups on `Main`**: Added four roller conveyors (`PCSPCaster1`, `PCSPCaster2`, `PMillConveyor1`, `PMillConveyor2`, each configured with speed `1000` MPS and gap `0.2` m) and two end positions (`ConveyorEnd1` on `PMillConveyor1`, `ConveyorEnd2` on `PMillConveyor2`) inside `Main`'s level presentation.
3. **Created the `coil` Agent Type**: Added a new `<ActiveObjectClass>` named `coil` containing an `<Oval>` shape named `oval` at `(0, 0)` with `RadiusX = 10` and `RadiusY = 10`.
4. **Added Phase 2 Process and Conveyor Blocks to `Main`**:
   - Caster conveyor entry/convey/exit blocks for both lines: `CSP_Enter1`, `CSP_Enter2` (`ConveyorEnter`), `CSP_Caster1`, `CSP_Caster2` (`Convey`), and `CSP_Exit1`, `CSP_Exit2` (`ConveyorExit`).
   - Slab-to-coil transformation blocks: `coil_1` and `coil_2` (`Split` with `numberOfCopies = 1` and `newEntity` set to `coil`), plus the shared sink `SlabToCoil` (`Sink`) that consumes finished slabs after coils are spawned.
   - Hot mill conveyor entry/convey/exit blocks for both lines: `CSP_Mill_Enter_1`, `CSP_Mill_Enter_2` (`ConveyorEnter`), `CSP_Mill_1`, `CSP_Mill_2` (`Convey` targeting `ConveyorEnd1` and `ConveyorEnd2`), and `CSP_Mill_Exit_1`, `CSP_Mill_Exit_2` (`ConveyorExit`).
   - Post-mill routing block: `selectOutput1` (`SelectOutput` with `probability = 0.5`) merging both mill lines.
5. **Wired Connectors**: Connected `slab_1.outCopy` and `slab_2.outCopy` through their respective caster conveyor chains into `coil_1` and `coil_2`, sent `coil_1.out` and `coil_2.out` to `SlabToCoil.in`, and routed `coil_1.outCopy` and `coil_2.outCopy` through the hot mill conveyor chains into `selectOutput1.in`.

### **Why This Step**

In a Compact Strip Production (CSP) steel plant, solidified slabs leave the two casters on roller tables, pass through the hot strip mill where each slab is rolled into a steel coil, and then split toward either direct hot-rolled dispatch or downstream finishing. Modeling the caster and hot mill with Material Handling conveyors preserves physical spacing, speed (`1000` MPS), and line separation across both parallel strands, while the `Split` (`coil_1`, `coil_2`) and `Sink` (`SlabToCoil`) pattern cleanly converts `slab_1` entities into `coil` entities for Task 2 counting and Task 3 statechart tracking. Merging both mill lines into `selectOutput1` provides a single 50/50 split point feeding Phase 3's yard and pickling path.

### **Why Not Alternatives**

- **Why not `Delay` + `MoveTo` instead of `Conveyor` + `Convey`?** Pure Process Modeling `Delay` blocks do not enforce physical conveyor gaps (`0.2` m), continuous movement along the layout image, or `PositionOnConveyor` targets (`ConveyorEnd1`, `ConveyorEnd2`), which the Material Handling Library provides natively.
- **Why not modify the `slab_1` agent into a coil in place instead of using `Split` + `SlabToCoil`?** Keeping `coil` as its own `ActiveObjectClass` separates slab metrics (`LadleToSlab`, `SlabToCoil`) from coil metrics (`HR`..`GIGA`) and gives coils a clean `oval` animation and dedicated statechart in Task 3.
- **Why not connect `CSP_Exit1`/`CSP_Exit2` directly to `CSP_Mill_Enter_1`/`CSP_Mill_Enter_2`?** Inserting `coil_1`/`coil_2` between the caster exit and mill entry ensures the entity entering the hot mill conveyor (`PMillConveyor1`/`PMillConveyor2`) is already a `coil` agent rather than a `slab_1` agent.

### **Verification Proof**

- Verified Python syntax with `python3 -m py_compile builders/phase2_milling.py` (exit code 0).
- Dry-run tested `apply(root, contract)` in memory against the source `.alp` XML tree (without modifying any `.alp` file on disk): confirmed all 16 EmbeddedObjects, all 6 space markups (`PCSPCaster1`, `PCSPCaster2`, `PMillConveyor1`, `PMillConveyor2`, `ConveyorEnd1`, `ConveyorEnd2`), the `coil` agent class with `oval` (`RadiusX=10`, `RadiusY=10`), `com.anylogic.libraries.material_handling` library reference, `45` unique generated `<Id>` values in `1796002000001`–`1796002099999` with zero collisions, and zero dangling connector references across all 33 `Main` connectors (matching `test_04_phase2_milling` and `test_11_connectors_no_dangling_references` in `tests/test_alp_oracle.py`).

---

## Phase 3 – Modeling Tertiary Processes (Slides 30–40)

### **What Changed**

1. **Added Phase 3 space markups to `Main`'s `network`:**
   - Created five `RectangleNode` elements with their required attractor counts:
     - `NodeReceiving` (`attractors=6`) for the hot-rolled receiving and coil yard staging area.
     - `NodeInputPLTCM` (`attractors=2`) for the Pickling Line and Tandem Cold Mill (`PLTCM`) processing station and `CAL` input queue.
     - `NodeBAFCoils` (`attractors=24`) for Batch Annealing Furnace (`BAF`) coil staging and `SPM` queue capacity.
     - `NodeInputSPM` (`attractors=1`) for the Skin Pass Mill (`SPM`) processing location.
     - `NodeInputCAL` (`attractors=3`) for the Continuous Annealing Line (`CAL`) processing location.
   - Connected these nodes with bidirectional network `Path` segments: `NodeReceiving` → `NodeInputPLTCM` → `NodeBAFCoils` → `NodeInputSPM` and `NodeInputPLTCM` → `NodeInputCAL`.
2. **Added coil yard storage:**
   - Added a selective `Storage` markup named `storageCoils` (`NumberOfBays="150"`) to `Main`'s level presentation.
3. **Added routing probability parameters on `Main`:**
   - `probPLTCM` (`double`, default `0.5`)
   - `probCR` (`double`, default `0.5`)
4. **Added 17 tertiary process flowchart blocks (`EmbeddedObjects`) to `Main`:**
   - **Hot-rolled (HR) branch:** `CSP_Mill_Delay` (`Delay`, `triangular(7.5, 15, 22.5)` ms, maximum capacity, at `NodeReceiving`) → `moveTo` (`MoveTo` `NodeReceiving`, trip time `triangular(0.5, 1, 1.5)` s) → `input_Yard` (`Store` in `storageCoils`, Material Handling Library).
   - **Cold-rolled / tertiary entry:** `batch` (`Batch`, `batchSize="2"`, producing new `coil` agents) → `PLTCM` (`Service` seizing `Cranes`, maximum capacity, delay `triangular(15*ladlesWeight, 17*ladlesWeight, 20*ladlesWeight)` ms at `NodeInputPLTCM`).
   - **Post-PLTCM branching & finishing lines:**
     - `selectOutput2` (`probability="probPLTCM"`):
       - `outT` → `selectOutput3` (`probability="0.5"`): `outT` → `moveTo1` (`NodeReceiving`) → `input_Yard`; `outF` → `CAL`.
       - `outF` → `selectOutput4` (`probability="probCR"`): `outT` → `SL` (`Delay`, `triangular(320, 415, 515)` ms) → `moveTo2` (`NodeReceiving`) → `input_Yard`; `outF` → `selectOutput5` (`probability="0.5"`).
     - `selectOutput5`:
       - `outT` → `BAF` (`Delay`, `capacity="23"`, `triangular(630, 700, 825)` ms at `NodeBAFCoils`) → `SPM` (`Service`, maximum capacity, `triangular(37.5*coilWeight*coilsPerLadle, 41.25*coilWeight*coilsPerLadle, 45*coilWeight*coilsPerLadle)` ms, queue at `NodeBAFCoils`, delay at `NodeInputSPM`) → `moveTo3` (`NodeReceiving`) → `input_Yard`.
       - `outF` → `CAL` (`Service`, `queueCapacity="100"`, `triangular(37.5*coilWeight*coilsPerLadle, 41.25*coilWeight*coilsPerLadle, 45*coilWeight*coilsPerLadle)` ms, queue at `NodeInputPLTCM`, delay at `NodeInputCAL`) → `moveTo4` (`NodeReceiving`) → `input_Yard`.
5. **Wired 22 `Connector` elements:**
   - Connected `selectOutput1` (`outT` and `outF`) into all tertiary branches and routed every finished stream (`moveTo`, `moveTo1`, `moveTo2`, `moveTo3`, `moveTo4`) into `input_Yard`.

### **Why This Step**

- Phase 1 and Phase 2 produce hot-rolled coils exiting `selectOutput1`. Phase 3 models the downstream steel finishing plant: direct hot-rolled (`HR`) storage vs. cold-rolling and surface-treatment lines (`PLTCM`, `SL`, `BAF`, `SPM`, and `CAL`), all converging into the intermediate coil yard (`input_Yard` / `storageCoils`) before outbound shipping in Phase 4.
- Pairing `NodeReceiving`, `NodeInputPLTCM`, `NodeBAFCoils`, `NodeInputSPM`, and `NodeInputCAL` with network paths ensures cranes and coils animate along valid factory paths with realistic attractor capacities (e.g., 24 batch-annealing slots at `NodeBAFCoils`).
- Parameterizing `probPLTCM` and `probCR` on `Main` lets analysts tune product-mix splits cleanly from the model interface without editing individual flowchart blocks.

### **Why Not Alternatives**

- **Single shared `MoveTo` or omitting `MoveTo` blocks:** Skipping `MoveTo` or merging returns from `SL`, `SPM`, `CAL`, and `selectOutput3` into one block would lose per-branch animation origins and make it impossible to attach distinct `tripTime` or branch-level statistics later.
- **Hardcoding split probabilities inside `SelectOutput` blocks:** Using `0.5` literals everywhere instead of `probPLTCM` and `probCR` would block experiment-level sensitivity analysis on downstream product mix.
- **Representing `input_Yard` with a simple `Queue` instead of MHL `Store` + `Storage`:** A plain `Queue` lacks selective rack/bay visualization (`storageCoils`, 150 bays) and cannot integrate directly with the Material Handling Library `Retrieve` block used in Phase 4 outbound shipping.

### **Verification Proof**

- Verified Python syntax of `builders/phase3_tertiary.py` with `python3 -m py_compile`.
- Verified with an in-memory XML smoke test against the source `.alp` (creating a temporary `selectOutput1` stub in memory only) that `apply(root, contract)` creates:
  - All 5 network `RectangleNode`s (`NodeReceiving`, `NodeInputPLTCM`, `NodeBAFCoils`, `NodeInputSPM`, `NodeInputCAL`), 4 connecting `Path`s, and `storageCoils` with `NumberOfBays="150"`.
  - Parameters `probPLTCM="0.5"` and `probCR="0.5"`.
  - All 17 required `EmbeddedObject` blocks with `batch.batchSize == "2"`, `BAF.capacity == "23"`, `CAL.queueCapacity == "100"`, and `batch.newEntity` pointing to `<PackageName>pms_steel_mfg_group8</PackageName>` / `<ClassName>coil</ClassName>`.
  - All 22 `Connector` elements with zero dangling references, zero `#` comments or docstrings in Python, zero `//` or `/* */` comments in XML code strings, and all generated IDs strictly within `[1796003000001, 1796003099999]` with no duplicates.

---

## Phase 4 – Modeling Outbound Processes (Slides 41–46)

### **What Changed**
In `Main`, we added the outbound shipping zone, routing split, yard retrieval blocks, product sinks, and output counters inside `builders/phase4_outbound.py`:

1. **Shipping Space Markups (inside `Main` network):**
   - Added a rectangular shipping area `NodeShipping` to the right of `storageCoils`.
   - Placed 5 point nodes inside `NodeShipping`: `ShippingNode1`, `ShippingNode2`, `ShippingNode3`, `ShippingNode4`, and `ShippingNode5` (one dock/lane per finished steel product).
2. **5-Way Outbound Routing (`SelectOutputIn` + `SelectOutputOut`):**
   - Added `SelectOutputIn` (`com.anylogic.libraries.processmodeling.SelectOutputIn`) configured initially with `choiceType="PROBABILITIES"`.
   - Added 5 paired `SelectOutputOut` blocks (`selectOutputOut`, `selectOutputOut1`, `selectOutputOut2`, `selectOutputOut3`, `selectOutputOut4`), each linked via `selectOutputIn="SelectOutputIn"` and assigned `probability="0.20"`.
3. **Yard Retrieval (`Retrieve` blocks):**
   - Added 5 `Retrieve` blocks (`com.anylogic.libraries.material_handling.Retrieve`): `out_Yard1` through `out_Yard5`, retrieving from `storageCoils` and moving coils to `ShippingNode1` through `ShippingNode5` respectively.
4. **Product Sinks and `Output` Counters:**
   - Added 5 `Sink` blocks (`HR`, `HRP`, `CRFH`, `CRFP`, `GIGA`). Each sink triggers `update_output<PROD>();` in its `onEnter` action.
   - Added 5 corresponding `AnalysisData/Output` elements (`outputHR`, `outputHRP`, `outputCRFH`, `outputCRFP`, `outputGIGA`) whose expressions evaluate `<PROD>.count()`.
5. **Flowchart Connectors:**
   - Wired `input_Yard.out -> SelectOutputIn.in`, and for each of the 5 lanes wired `selectOutputOut* -> out_Yard* -> <ProductSink>`.

### **Why This Step**
After coils are placed into the storage yard (`input_Yard` into `storageCoils`) in Phase 3, they must exit the plant through dedicated shipping bays and be counted by product line. Using `SelectOutputIn` paired with five `SelectOutputOut` blocks cleanly splits one incoming stream from the yard into five outbound lanes without cluttering the diagram with nested 2-way `SelectOutput` chains. Each `Retrieve` block animates moving the coil out of `storageCoils` to its dedicated `ShippingNode1..5` point inside `NodeShipping`, and each `Sink` updates its matching `Output` object immediately on arrival so downstream charts and optimization objectives (e.g., `totalProduction()`) stay synchronized.

### **Why Not Alternatives**
- **Chaining four 2-way `SelectOutput` blocks instead of `SelectOutputIn`/`SelectOutputOut`:** Chaining binary splits makes probabilities harder to read (`0.20`, `0.25`, `0.333`, `0.50` conditional cascade), clutters the flowchart, and makes Task 3's later switch to per-product `CONDITIONS` (`isProduct(agent, ...)`) more error-prone.
- **Skipping `Retrieve` blocks and connecting `SelectOutputOut` straight to `Sink`:** That would make coils vanish directly from `storageCoils` without visually traveling to `NodeShipping` (`ShippingNode1..5`), breaking the 2D animation of outbound shipping.
- **Using `AutoUpdate=true` polling instead of `onEnter` `update_output<PROD>()` calls:** Explicit `update_output<PROD>();` calls on `Sink.onEnter` ensure each `Output` reflects the exact final count when coils arrive, matching the `USER_CONTROL` update pattern used across the model (`LadleToSlab`, `SlabToCoil`).

### **Verification Proof**
- Ran `python3 -m py_compile /home/khoi/university/pms/final/builders/phase4_outbound.py` (exited with status `0`, valid Python syntax).
- Verified in an isolated XML test run against a parsed copy of the source `.alp` (with stubbed Phase 3 `input_Yard` for connector check) that:
  - All IDs generated via `IdGen(1796004000001, 1796004099999)` are strictly unique and within range.
  - Zero `#` comments or docstrings exist in `builders/phase4_outbound.py`, and zero Java comments (`//` or `/*`) exist in injected XML code strings.
  - All elements checked by `test_06_phase4_outbound` (`SelectOutputIn`, `selectOutputOut`..`4`, `out_Yard1`..`5`, `HR`, `HRP`, `CRFH`, `CRFP`, `GIGA`, `ShippingNode1`..`5`, `outputHR`..`outputGIGA`, and `onEnter` `update_output*()` calls) and `test_11_connectors_no_dangling_references` are present and valid.

---

## Task 1 – 2D Animation and Important Parameters

**What Changed**
- Updated the `Main` parameter `coilsPerLadle` default `<Code>` in `builders/tasks1_2_3.py` from `ladlesWeight/coilWeight` to `(double)ladlesWeight/coilWeight`.
- Added 12 `Text` area labels (font size `14`, `SansSerif`) to the `Main` level presentation: `EAF`, `Ladle Furnace`, `RH Plant`, `CSP`, `Hot Mill`, `Yard`, `PLTCM`, `SL`, `BAF`, `SPM`, `CAL`, and `Shipping`.
- Added two `ViewArea` elements to the `Main` level presentation: `viewPlant` (`x=20, y=120, w=960, h=465` matching the plant layout image) and `viewCharts` (`x=1080, y=40, w=880, h=880`).

**Why This Step**
- Both `ladlesWeight` and `coilWeight` are `int` parameters, so Java integer division truncated fractional ratios (for example `45 / 10 == 4` instead of `4.5`). Casting `ladlesWeight` to `double` preserves the exact ratio used by downstream casting and finishing delays.
- Adding labeled process zones and dedicated view areas (`viewPlant` and `viewCharts`) keeps the 2D plant animation readable and separates the spatial layout from the analytics dashboard.

**Why Not Alternatives**
- Changing `ladlesWeight` or `coilWeight` from `int` to `double` was avoided because existing UI sliders and integer capacity expressions (such as `150/ladlesWeight` in `CSP_Furnace1`/`CSP_Furnace2`) expect integer parameters.
- Embedding labels inside the PNG layout image would make typography fixed and uneditable, whereas AnyLogic `Text` elements remain crisp and inspectable in XML.

**Verification Proof**
- `python3 -m py_compile /home/khoi/university/pms/final/builders/tasks1_2_3.py` passed with exit code `0`.
- An in-memory XML verification run against `PMS_Stee;_Mfg_Group8.alp` confirmed `coilsPerLadle` equals `(double)ladlesWeight/coilWeight`, all 12 area `Text` labels exist in `Main`, and both `viewPlant` and `viewCharts` `ViewArea` elements are present.

## Task 2 – Diagrams

**What Changed**
- Added the `totalProduction` `Function` (returning `int`) in `Main` with body `return HR.count() + HRP.count() + CRFH.count() + CRFP.count() + GIGA.count();`.
- Inserted `TimeMeasureStart` blocks `slabTimeStart1` and `slabTimeStart2`, and `TimeMeasureEnd` blocks `slabTimeEnd1` and `slabTimeEnd2` (each configured with `startObjects` = `slabTimeStart1, slabTimeStart2`).
- Rewired connectors along both casting/hot-mill lines (`slab_1 -> slabTimeStart1 -> CSP_Enter1`, `slab_2 -> slabTimeStart2 -> CSP_Enter2`, `CSP_Exit1 -> slabTimeEnd1 -> coil_1`, `CSP_Exit2 -> slabTimeEnd2 -> coil_2`) while removing the prior direct connectors so no duplicate or dangling references remain.
- Added `Output` elements `output_slab` (`LadleToSlab.count()`) and `output_coil` (`SlabToCoil.count()`) with `onEnter` hooks `update_output_slab();` on `LadleToSlab` and `update_output_coil();` on `SlabToCoil`.
- Added 6 charts at `x >= 1100` in `Main`: `plotTotalProduction` (`TimePlot`, window `100000`), `histSlabTime` (`Histogram` with `slabTimeEnd1.distribution` and `slabTimeEnd2.distribution`) plus dynamic `Text` `textSlabMean` (`"Mean: " + format(slabTimeEnd1.distribution.mean()) + " ms"`), `plotSlabsProduced` (`TimePlot`), `plotCoilsProduced` (`TimePlot`), `barProducts` (`BarChart` for `HR`, `HRP`, `CRFH`, `CRFP`, `GIGA` matching Task 3 colors), and bonus `plotCraneUtil` (`TimePlot` for `Cranes.utilization()`).

**Why This Step**
- Measuring slab residence time from `slab_1`/`slab_2` copy output through `CSP_Exit1`/`CSP_Exit2` captures total caster-plus-hot-mill conveyor duration across both lines without altering agent counts at `LadleToSlab`.
- Using `Output` elements with `USER_CONTROL` (`update_output_slab()`, `update_output_coil()`) ensures downstream experiments and Task 5b (`get_Main().output_slab`) read synchronized counts updated whenever an agent enters the sink.

**Why Not Alternatives**
- Measuring slab time with custom `PlainVariable` timestamps on `slab_1` was avoided because `TimeMeasureStart`/`TimeMeasureEnd` natively handle dual-line cross-routing (`startObjects` referencing both starts) and expose `.distribution` directly to `Histogram` and `.mean()`.
- Polling `AutoUpdate` outputs every tick was avoided in favor of event-driven `onEnter` updates to minimize runtime overhead.

**Verification Proof**
- In-memory XML verification confirmed `totalProduction`, `output_slab`, `output_coil`, `LadleToSlab`/`SlabToCoil` `onEnter` hooks, all four `TimeMeasure*` blocks with `startObjects == "slabTimeStart1, slabTimeStart2"`, rewired connectors with zero dangling references, and all 6 chart elements (`4 TimePlot`, `1 Histogram`, `1 BarChart`) plus dynamic mean `Text`.

## Task 3 – Coil Color Statechart and Product Routing

**What Changed**
- Added `PlainVariable` `product` (`Type` = `String`, `InitialValue` = `""`) to the `coil` agent class.
- Added a `StatechartElement` `EntryPoint` named `statechart` targeting `Cast`, 7 `State` elements (`Cast`, `HotMilled`, `Pickled`, `Sheared`, `BatchAnnealed`, `SkinPassed`, `Galvanized`) with exact entry actions setting `oval.setFillColor(...)` and `product` per `orchestration/contract.json`, and 6 `String` message `Transition` elements (`"milled"`, `"pickled"`, `"sheared"`, `"baf"`, `"spm"`, `"cal"`).
- Added helper functions `markStep(Agent a, String step)` (`((coil) a).statechart.fireEvent(step);`) and `isProduct(Agent a, String p)` (`return ((coil) a).product.equals(p);`) in `Main`.
- Added `markStep` hooks on `selectOutput1` (`onEnter`), `PLTCM` (`onEnter` and `onExit`), `SL` (`onExit`), `BAF` (`onExit`), `SPM` (`onExit`), and `CAL` (`onExit`).
- Changed `SelectOutputIn` `choiceType` to `CONDITIONS` and set `condition` on `selectOutputOut`..`selectOutputOut4` to `isProduct(agent, "HR")`, `isProduct(agent, "HRP")`, `isProduct(agent, "CRFH")`, `isProduct(agent, "CRFP")`, and `isProduct(agent, "GIGA")`.

**Why This Step**
- Sending `"milled"` at both `selectOutput1.onEnter` and `PLTCM.onEnter` handles the new `coil` agent created by the upstream `batch` block (which starts fresh in `Cast`) while remaining a no-op for coils already past `Cast`.
- Switching `SelectOutputIn` from equal random `0.20` probabilities to condition-based routing ensures each finished coil is dispatched to the sink matching its actual manufacturing path and color, keeping the animation and `barProducts` chart consistent.

**Why Not Alternatives**
- Setting `oval.setFillColor(...)` directly inside flowchart block `onExit` hooks without a statechart would bypass inspectable state history and conflict with the requirement to model coil lifecycle via statecharts.
- Using a single `int` status code instead of `String product` and `isProduct(agent, ...)` would obscure condition readability at `selectOutputOut`..`selectOutputOut4`.

**Verification Proof**
- In-memory XML verification confirmed `coil.product` (`String`), `statechart` entry point, all 7 states with matching colors and `product` assignments, all 6 message transitions, `markStep` and `isProduct` functions, all 7 block hooks, `SelectOutputIn.choiceType == "CONDITIONS"`, and all 5 `selectOutputOut*` conditions.
- Code-style verification confirmed `builders/tasks1_2_3.py` has zero `#` comments, zero docstrings, 68 unique generated IDs in `1796005000001..1796005099999`, and all XML snippets have zero `//`, `/*`, `*/`, or `traceln` and at most 3 lines.

---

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

---

