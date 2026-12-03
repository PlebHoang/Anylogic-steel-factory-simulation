# Task 2 – Diagrams

Chapter author: ______________________

**Task text (slide 51):** Make diagrams for:
1. Total production
2. Slab processing time
3. Number of slabs produced
4. Number of coils produced
5. A graph that shows the different products
6. Bonus: other useful diagrams

---

## 1. Before you start

1. Open the **Main** diagram.
2. Find an empty area to the right of the plant image.
3. Put all charts in this area.
4. Make each chart approximately 400 × 250 pixels.

---

## 2. Procedure 2.1 – Total production

### Step A: Make the function `totalProduction`

Task 4 also uses this function.

1. Open the **Agent** palette.
2. Drag a **Function** onto the Main diagram.
3. Set the name to `totalProduction`.
4. Select **Returns value**.
5. Set the type to `int`.
6. In **Function body**, type this line:

`return HR.count() + HRP.count() + CRFH.count() + CRFP.count() + GIGA.count();`

### Step B: Make the chart

1. Open the **Analysis** palette.
2. Drag a **Time Plot** onto the Main diagram.
3. In **Data**, click the **+** button.
4. Set **Title** to `Total production`.
5. Set **Value** to `totalProduction()`.
6. Set **Time window** to `100000` (model time units).
7. Set **Display up to** to `500` latest samples.

---

## 3. Procedure 2.2 – Slab processing time

This guide measures the time from the slab split to the coil split. This is the time on the CSP caster and the hot mill conveyor.

NOTE: If your group uses a different start and end, write this in the report.

### Step A: Add the start blocks

1. Open the **Process Modeling Library**.
2. Drag a **TimeMeasureStart** onto the Main diagram.
3. Set the name to `slabTimeStart1`.
4. Delete the connector from `slab_1` (lower port) to `CSP_Enter1`.
5. Connect the lower port of `slab_1` to `slabTimeStart1`.
6. Connect `slabTimeStart1` to `CSP_Enter1`.
7. Do steps 2 to 6 again for line 2. Use the name `slabTimeStart2`.

CAUTION: Use the port that sends the slab copy. Do not use the port that goes to the sink `LadleToSlab`.

### Step B: Add the end block

1. Drag a **TimeMeasureEnd** onto the Main diagram.
2. Set the name to `slabTimeEnd1`.
3. Put it between `CSP_Exit1` and `coil_1`.
4. In **TimeMeasureStart blocks**, add `slabTimeStart1` and `slabTimeStart2`.
5. Drag a second **TimeMeasureEnd** between `CSP_Exit2` and `coil_2`.
6. Set the name to `slabTimeEnd2`.
7. In **TimeMeasureStart blocks**, add `slabTimeStart1` and `slabTimeStart2`.

### Step C: Make the chart

1. Open the **Analysis** palette.
2. Drag a **Histogram** onto the Main diagram.
3. In **Data**, click the **+** button.
4. Set **Title** to `Slab time, line 1 (ms)`.
5. Set **Histogram** to `slabTimeEnd1.distribution`.
6. Click **+** again.
7. Set **Title** to `Slab time, line 2 (ms)`.
8. Set **Histogram** to `slabTimeEnd2.distribution`.

### Step D: Show the mean value

1. Drag a **Text** element below the histogram.
2. In **Text**, select the dynamic value option (the "=" symbol).
3. Type this expression:

`"Mean: " + format(slabTimeEnd1.distribution.mean()) + " ms"`

---

## 4. Procedure 2.3 – Number of slabs produced

Task 5b uses the output `output_slab`.

### Step A: Make the output

1. Open the **Analysis** palette.
2. Drag an **Output** onto the Main diagram.
3. Set the name to `output_slab`.
4. Set **Value** to `LadleToSlab.count()`.
5. Set **Calculated** to **User control (call update())**.
6. Click the sink `LadleToSlab`.
7. In **On enter**, type `update_output_slab();`

NOTE: Each ladle that enters `LadleToSlab` makes one slab. Thus the ladle count is the slab count.

### Step B: Make the chart

1. Drag a **Time Plot** onto the Main diagram.
2. Click **+** in **Data**.
3. Set **Title** to `Slabs produced`.
4. Set **Value** to `output_slab`.
5. Set **Time window** to `100000`.

---

## 5. Procedure 2.4 – Number of coils produced

### Step A: Make the output

1. Drag an **Output** onto the Main diagram.
2. Set the name to `output_coil`.
3. Set **Value** to `SlabToCoil.count()`.
4. Set **Calculated** to **User control (call update())**.
5. Click the sink `SlabToCoil`.
6. In **On enter**, type `update_output_coil();`

### Step B: Make the chart

1. Drag a **Time Plot** onto the Main diagram.
2. Click **+** in **Data**.
3. Set **Title** to `Coils produced`.
4. Set **Value** to `output_coil`.
5. Set **Time window** to `100000`.

---

## 6. Procedure 2.5 – Different products

1. Drag a **Bar Chart** onto the Main diagram.
2. Click **+** in **Data** five times.
3. Fill in the five items with this table.

| Title | Value | Color (same as Task 3) |
|---|---|---|
| HR | `HR.count()` | `darkOrange` |
| HRP | `HRP.count()` | `mediumOrchid` |
| CRFH | `CRFH.count()` | `steelBlue` |
| CRFP | `CRFP.count()` | `forestGreen` |
| GIGA | `GIGA.count()` | `darkGray` |

CAUTION: Use the same colors in Task 3. The task asks that the chart and the animation use the same colors.

---

## 7. Procedure 2.6 – Bonus diagrams

Add one or more of these charts.

| Chart type | Title | Value | Why it is useful |
|---|---|---|---|
| Time Plot | Crane utilization | `Cranes.utilization()` | Shows if cranes are the bottleneck. |
| Time Plot | EAF 1 queue | `EAF_1.queueSize()` | Shows waiting ladles at the furnace. |
| Time Plot | PLTCM queue | `PLTCM.queueSize()` | Shows waiting coils at pickling. |
| Pie Chart | Product mix | Same five items as section 6 | Shows the product shares in percent. |
| Time Plot | Coils not yet shipped | `output_coil - totalProduction()` | Shows the work in process. |

NOTE: The last chart is not exact, because one batch contains two coils. Use it to see the trend only.

---

## 8. Test and verification

### T2.1 – Build test

1. Click the **Build** button (hammer symbol).
2. Make sure that the **Problems** view shows no errors.

### T2.2 – Function test

1. Start the model.
2. Pause the model after approximately 50,000 ms.
3. Click each of the five sinks. Record each count.
4. Add the five counts.
5. Compare the sum with the last value in the **Total production** chart.

**Pass:** The two values are equal.

### T2.3 – Count balance test

1. Pause the model.
2. Record these counts:
   - `ScrapInput1.count()` + `ScrapInput2.count()` (ladles in)
   - `output_slab` (slabs made)
   - `output_coil` (coils made)
3. Make sure that ladles in ≥ slabs made ≥ coils made.

**Pass:** The sequence is correct. The differences are agents still in the process.

### T2.4 – Slab time test

1. Look at the histogram.
2. Make sure that all values are more than 0.
3. Make sure that the two lines have similar mean values.

**Pass:** The two means are within approximately 20 % of each other.
If one line is much slower, examine the conveyor settings of that line.

### T2.5 – Product mix test

This test is correct only after you do the routing change in Task 3, section 5.

All probabilities are 0.5. Thus, for each 4 coils, 2 coils go to HR. The other 2 coils make 1 batch.

| Product | Expected share of total production |
|---|---|
| HR | 66.7 % |
| GIGA | 12.5 % |
| CRFH | 8.3 % |
| HRP | 8.3 % |
| CRFP | 4.2 % |

1. Set the stop time to 1,000,000 ms.
2. Start the model in **virtual time**.
3. At the end, calculate each share: product count / total production.
4. Compare with the table.

**Pass:** Each share is within ± 3 percentage points of the table.

NOTE: Before the Task 3 routing change, each sink gets 20 % (probability 0.20 in each `SelectOutputOut`). This is the original model on slide 43.

---

## 9. Report notes

- Put one screenshot of each chart in the report.
- For each chart, write what it shows and one finding.
- Tell where the slab time starts and ends.
- Show the result of test T2.5 in a small table.
