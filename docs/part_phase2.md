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
