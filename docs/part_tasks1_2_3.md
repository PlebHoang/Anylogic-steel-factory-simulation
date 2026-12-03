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
