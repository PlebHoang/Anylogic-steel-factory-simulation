# Testing and Verification – Full Plan

Chapter author: ______________________

This file gives all test methods and all tests in one list. Each task file has the full test steps.

---

## 1. Verification and validation

- **Verification:** Make sure that the model is built correctly. (Is the code and the flowchart correct?)
- **Validation:** Make sure that the model shows the real plant correctly. (Is it the correct model?)

Use both words in the report.

---

## 2. Test methods used in this guide

| No. | Method | What you do | Used in |
|---|---|---|---|
| M1 | Build test | Click **Build**. Make sure that there are no errors. | All tasks |
| M2 | Walk-through | Compare the flowchart with slide 7, block by block. | Task 1 |
| M3 | Animation test | Follow one agent at speed x1. | Tasks 1, 3, 5a |
| M4 | Trace test | Use `traceln` to write values to the Console. | Tasks 3, 5a |
| M5 | Count balance test | Compare counts before and after a process. | Task 2 |
| M6 | Extreme value test | Use 0 or very high values. Make sure the result is logical. | Tasks 1, 5b |
| M7 | Calculation test | Calculate the expected value by hand. Compare it with the model. | Tasks 2, 4, 5a, 5b |
| M8 | Fixed seed test | Start the same run two times. The result must be equal. | Task 4 |
| M9 | Trend (sensitivity) test | Change one parameter. Make sure the result changes in the expected direction. | Tasks 4, 5a, 5b |
| M10 | Conservation test | A total that must not change. | Task 5b |
| M11 | Peer review | A team member who did not build the task does the tests. | All tasks |

NOTE: Method M11 is important. The person who built a task does not see their own errors easily.

---

## 3. How to set a fixed seed

1. Click the **Simulation** experiment.
2. Open the **Randomness** section.
3. Select **Fixed seed**.
4. Set the seed to `1`.

Use a fixed seed for all comparison tests.

---

## 4. How to use the Console

1. Start the model.
2. In the run window, click the **Console** button (at the bottom).
3. Read the `traceln` lines.

CAUTION: Remove all `traceln` lines before you submit the model.

---

## 5. Full test list

| Test | Task | Short description | Expected result |
|---|---|---|---|
| T1.1 | 1 | Animation follows slide 7 | Correct path |
| T1.2 | 1 | Integer division of `coilsPerLadle` | Found and corrected |
| T1.3 | 1 | CSP queue capacity | ≥ 1 for all slider values |
| T1.4 | 1 | Slider effect during run | Limit written in report |
| T1.5 | 1 | `inputRate` = 0 | No ladles |
| T2.1 | 2 | Build | No errors |
| T2.2 | 2 | Function = sum of sinks | Equal |
| T2.3 | 2 | Ladles ≥ slabs ≥ coils | Correct sequence |
| T2.4 | 2 | Slab time of two lines | Similar means |
| T2.5 | 2 | Product mix | HR 66.7 %, GIGA 12.5 %, CRFH 8.3 %, HRP 8.3 %, CRFP 4.2 % |
| T3.1 | 3 | Build | No errors |
| T3.2 | 3 | Color changes in animation | One color per step |
| T3.3 | 3 | Active state = position | Equal |
| T3.4 | 3 | Message sequence in Console | Correct sequence |
| T3.5 | 3 | One color per shipping node | Correct |
| T3.6 | 3 | No coil without product | No error |
| T4.1 | 4 | Best values in simulation | Same result |
| T4.2 | 4 | Repeat optimization | Same result |
| T4.3 | 4 | Trend of 4 manual runs | Increase, then limit |
| T4.4 | 4 | Find the bottleneck | Named in report |
| T4.5 | 4 | Result ≤ calculated maximum | True |
| T5a.1 | 5a | Build | No errors |
| T5a.2 | 5a | Maintenance count in 60 min | 11 to 12 |
| T5a.3 | 5a | Maintenance times | Every 5 minutes |
| T5a.4 | 5a | Crane number table | 15 cranes recommended |
| T5a.5 | 5a | Reference without failures | Value recorded |
| T5a.6 | 5a | Cranes in repair do not work | Correct |
| T5b.1 | 5b | Build | No errors, no link warnings |
| T5b.2 | 5b | Sum of stocks | Always 10,000 |
| T5b.3 | 5b | Manual only | `BadSlabs` = 3,679 at time 100 |
| T5b.4 | 5b | No manual work | `BadSlabs` stays 10,000 |
| T5b.5 | 5b | Compare with table | ± 2 % |
| T5b.6 | 5b | Learning factor change | Earlier crossing |

---

## 6. Test record table (copy into the report)

| Test | Date | Done by | Result (value) | Pass / Fail | Correction made |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

---

## 7. Common errors and corrections

| Error message or symptom | Possible cause | Correction |
|---|---|---|
| `cannot be resolved to a variable` | Wrong name or wrong case | Examine the name in **Properties**. |
| `cannot convert from int to boolean` | Missing `==` or `return` | Examine the function body. |
| Chart stays at 0 | Output not updated | Examine the `update_...()` call in the sink. |
| Value changes 1,000 times too fast or too slow | Wrong time unit | Examine the unit list of the field. |
| No failures happen | `1/6` used | Type `1.0/6`. |
| Model stops; agents cannot enter a block | Capacity 0 or full storage | Examine the capacity and the 150 yard bays. |
| SD link warning | Missing link | Draw the link (Task 5b, Procedure E). |
| `ClassCastException` in `markStep` | Agent is not a `coil` | Remove the `markStep` call from that block. |

---

## 8. Final check before you submit

1. Remove all `traceln` lines.
2. Set the normal **Simulation** back to the original parameter values.
3. Click **Build**. Make sure that there are no errors.
4. Start each experiment one time.
5. Save the model.
6. Make sure that the folder name is `PMS_Steel_Mfg_Group#`.
7. Make sure that each report chapter shows its author.
8. Export the report as PDF.
9. Upload the model folder and the PDF before 9 December 2026, 23:59.
