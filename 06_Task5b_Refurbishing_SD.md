# Task 5 (second part) – Refurbishing Dynamics (System Dynamics Sub-Model)

Chapter author: ______________________

**Task text (slide 53):** Make a System Dynamics sub-model. 10 % of the slabs are bad. Bad slabs go to refurbishing. Refurbishing is manual or automatic. The automatic machine learns: more refurbished slabs make it better.

| Element | Formula |
|---|---|
| Stocks | `BadSlabs`, `RefurbishedSlabs` |
| Flow | `refurbishingRate = ManualRefurbishing + AutoRefurbishing` |
| `TotalBadSlabs` | `InitialBadSlabs + output_slab` |
| `ManualRefurbishing` | `RefurbProductivity * BadSlabs` |
| `AutoRefurbishing` | `RefurbLearnFactor * RefurbishedSlabs * BadSlabs / TotalBadSlabs` |
| `InitialBadSlabs` | 10,000 |
| `RefurbProductivity` | 0.01 |
| `RefurbLearnFactor` | 0.15 |

Plot the stocks. Stop the simulation at time 100.

---

## 1. Two points that are not clear in the slide

1. The `AutoRefurbishing` formula uses `TotalSlabs`. The slide does not define `TotalSlabs`. This guide uses `TotalBadSlabs`.
2. The slide says 10 % of slabs are bad. But `TotalBadSlabs` uses all of `output_slab`. This guide follows the formula on the slide.

Write both points in the report. Ask the professor if possible.

NOTE: At time 100 (100 ms), no slab is complete yet. Thus `output_slab` is 0. Point 2 does not change the result of this run.

---

## 2. Procedure A – Make the sub-model agent

1. In the **Projects** view, right-click the model name.
2. Click **New** > **Agent Type**.
3. Set the name to `Refurbishing`.
4. Click **Finish**.
5. Open the **Main** diagram.
6. Drag `Refurbishing` from the **Projects** view onto Main.
7. Make sure that its name in Main is `refurbishing`.

All steps in Procedures B to E are in the `Refurbishing` diagram.

---

## 3. Procedure B – Parameters

1. Open the `Refurbishing` diagram.
2. Open the **System Dynamics** palette.
3. Add three **Parameters** with this table.

| Name | Type | Default value |
|---|---|---|
| `InitialBadSlabs` | double | `10000` |
| `RefurbProductivity` | double | `0.01` |
| `RefurbLearnFactor` | double | `0.15` |

---

## 4. Procedure C – Stocks and flow

### C1. Stocks

1. Drag a **Stock** onto the diagram.
2. Set the name to `BadSlabs`.
3. Set **Initial value** to `InitialBadSlabs`.
4. Drag a second **Stock** to the right.
5. Set the name to `RefurbishedSlabs`.
6. Set **Initial value** to `0`.

### C2. Flow

1. Double-click `BadSlabs`.
2. Click `RefurbishedSlabs`.
3. Set the name of the new flow to `refurbishingRate`.

**Result:** The flow goes out of `BadSlabs` and into `RefurbishedSlabs`.

---

## 5. Procedure D – Dynamic variables

Drag three **Dynamic Variables**. Use this table.

| Name | Formula |
|---|---|
| `TotalBadSlabs` | `InitialBadSlabs + get_Main().output_slab` |
| `ManualRefurbishing` | `RefurbProductivity * BadSlabs` |
| `AutoRefurbishing` | `RefurbLearnFactor * RefurbishedSlabs * BadSlabs / TotalBadSlabs` |

Then click the flow `refurbishingRate`. Set its formula:

`ManualRefurbishing + AutoRefurbishing`

---

## 6. Procedure E – Links

AnyLogic gives an error if a formula uses an element without a link.

1. Open the **System Dynamics** palette.
2. Double-click **Link**.
3. Draw a link for each row of this table.

| From | To |
|---|---|
| `InitialBadSlabs` | `TotalBadSlabs` |
| `RefurbProductivity` | `ManualRefurbishing` |
| `BadSlabs` | `ManualRefurbishing` |
| `RefurbLearnFactor` | `AutoRefurbishing` |
| `RefurbishedSlabs` | `AutoRefurbishing` |
| `BadSlabs` | `AutoRefurbishing` |
| `TotalBadSlabs` | `AutoRefurbishing` |
| `ManualRefurbishing` | `refurbishingRate` |
| `AutoRefurbishing` | `refurbishingRate` |

NOTE: `get_Main().output_slab` is not an SD element. It does not need a link.

---

## 7. Procedure F – The chart

1. Open the **Main** diagram.
2. Drag a **Time Plot** near the other charts.
3. Click **+** in **Data**.
4. Set **Title** to `Bad slabs`. Set **Value** to `refurbishing.BadSlabs`.
5. Click **+** again.
6. Set **Title** to `Refurbished slabs`. Set **Value** to `refurbishing.RefurbishedSlabs`.
7. Set **Time window** to `100`.
8. Set **Recurrence** to `0.1` (model time units).

---

## 8. Procedure G – Stop at time 100

Use a new experiment. Thus the other tasks keep their stop times.

1. Right-click the model name. Click **New** > **Experiment**.
2. Select **Simulation**. Set the name to `SimRefurbishing`.
3. Click **Finish**.
4. Set **Stop** to **Stop at specified time**.
5. Set **Stop time** to `100`.
6. Start `SimRefurbishing`.

---

## 9. Expected result

We calculated the model with the same formulas (Euler method, step 0.001). Use these values to examine your chart.

| Time | `BadSlabs` | `RefurbishedSlabs` | Manual rate | Auto rate |
|---|---|---|---|---|
| 0 | 10,000 | 0 | 100 | 0 |
| 10 | 8,019 | 1,981 | 80.2 | 238.3 |
| 25 | 2,299 | 7,701 | 23.0 | 265.6 |
| 50 | 53 | 9,947 | 0.5 | 8.0 |
| 75 | 1 | 9,999 | 0.0 | 0.1 |
| 100 | 0 | 10,000 | 0.0 | 0.0 |

Other key values:
- The two curves cross at time ≈ 17.7.
- The highest flow rate is ≈ 427 slabs per time unit, at time ≈ 16.9.
- The curves have an S shape. This is the learning effect.

NOTE: AnyLogic can use a different solver step. Small differences (± 2 %) are normal.

---

## 10. Test and verification

### T5b.1 – Build test

1. Click **Build**.
2. Make sure that there are no errors and no link warnings.

### T5b.2 – Conservation test

The flow only moves slabs from one stock to the other. Thus the sum must stay the same.

1. Add a third item to the chart: `refurbishing.BadSlabs + refurbishing.RefurbishedSlabs`.
2. Start `SimRefurbishing`.

**Pass:** The line stays at 10,000 for the full run.

### T5b.3 – Manual-only test

1. Set `RefurbLearnFactor` to `0`.
2. Start `SimRefurbishing`.
3. Record `BadSlabs` at time 100.

**Expected:** 3,679 (= 10,000 × e^−1). The curve is a smooth decrease, with no S shape.

4. Set `RefurbLearnFactor` back to `0.15`.

### T5b.4 – No-refurbishing test

1. Set `RefurbProductivity` to `0`.
2. Start `SimRefurbishing`.

**Expected:** `BadSlabs` stays at 10,000. The machine never starts, because it needs refurbished slabs to learn.

3. Set `RefurbProductivity` back to `0.01`.

**Report:** This test shows that manual work is necessary to start the learning.

### T5b.5 – Comparison test

1. Compare your chart with the table in section 9.

**Pass:** Your values are within ± 2 % of the table.

### T5b.6 – Sensitivity test (optional)

Do runs with `RefurbLearnFactor` = 0.05, 0.15 and 0.30. Record the crossing time of the two curves.

**Expected:** A higher learning factor gives an earlier crossing.

---

## 11. Report notes

- Put a screenshot of the stock and flow diagram in the report.
- Put the chart at time 100 in the report.
- Tell what the S shape means (learning effect).
- Tell the result of tests T5b.3 and T5b.4.
- Tell the two unclear points from section 1 and your decision.
