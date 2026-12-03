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
