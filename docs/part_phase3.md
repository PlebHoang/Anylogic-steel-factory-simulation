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
