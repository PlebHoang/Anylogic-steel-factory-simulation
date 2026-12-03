# Task 4 – Optimization Experiment

Chapter author: ______________________

**Task text (slide 52):** Maximize total output. Change `inputRate` and `cranesNumber`. Total production must not be below 2,000. Use an optimization experiment.
- 100 iterations
- Stop time 100,000
- Add the requirement
- `inputRate` from 0.5 to 10, step 0.5
- `cranesNumber` from 10 to 20, step 1

---

## 1. Before you start

1. Make sure that Task 2 is complete.
2. Make sure that the function `totalProduction()` exists in **Main**.
3. Do test T2.2 again. The function must give correct values.

---

## 2. Procedure A – Make the experiment

1. In the **Projects** view, right-click the model name.
2. Click **New** > **Experiment**.
3. Select **Optimization**.
4. Set the name to `OptTotalProduction`.
5. Make sure that **Top-level agent** is `Main`.
6. Click **Next**.
7. Click **Finish**.

---

## 3. Procedure B – Set the objective

1. Click the experiment `OptTotalProduction`.
2. Set **Objective** to **maximize**.
3. In the objective field, type `root.totalProduction()`.

NOTE: In an experiment, `root` is the Main agent.

---

## 4. Procedure C – Set the parameters

1. In **Parameters**, find `inputRate`.
2. Set **Type** to **design**.
3. Set **Min** to `0.5`.
4. Set **Max** to `10`.
5. Set **Step** to `0.5`.
6. Find `cranesNumber`.
7. Set **Type** to **design**.
8. Set **Min** to `10`.
9. Set **Max** to `20`.
10. Set **Step** to `1`.
11. Make sure that all other parameters are **fixed**.

---

## 5. Procedure D – Set the run settings

### D1. Number of iterations

1. Clear **Automatic stop**.
2. Set **Number of iterations** to `100`.

### D2. Stop time

1. Open the **Model time** section.
2. Set **Stop** to **Stop at specified time**.
3. Set **Stop time** to `100000`.
4. Make sure that the unit is milliseconds (the model time unit).

### D3. Requirement

1. Open the **Requirements** section.
2. Click **+** to add a row.
3. Set **Expression** to `root.totalProduction()`.
4. Set **Type** to `>=`.
5. Set **Bound** to `2000`.

### D4. Randomness (recommended)

1. Open the **Randomness** section.
2. Select **Fixed seed**.
3. Set the seed to `1`.

NOTE: With a fixed seed, each iteration uses the same random numbers. Thus the difference between iterations comes from the parameters only.

### D5. Replications (optional)

1. Open the **Replications** section.
2. Select **Use replications**.
3. Set **Fixed number of replications** to `3`.

CAUTION: 3 replications make the run 3 times longer. Use this only if you have time.

### D6. Make the user interface

1. Click **Create default UI**.
2. Click **OK**.

---

## 6. Procedure E – Calculate the maximum before you start

Do this calculation first. It tells you if 2,000 is possible.

Each source makes `inputRate` ladles per second. There are 2 sources. The run is 100 seconds. One ladle makes one slab. One slab makes one coil (if `coil_1` has 1 copy). Each 4 coils give 3 product units (2 HR + 1 batch of 2).

**Maximum total production ≈ 2 × inputRate × 100 × 0.75 = 150 × inputRate**

| `inputRate` | Maximum total production |
|---|---|
| 5 | 750 |
| 10 | 1,500 |

**Result:** If `coil_1` makes 1 copy, 2,000 is not possible in 100,000 ms.

1. Click `coil_1`.
2. Record the **Number of copies**.
3. If it is 1, ask the professor about the 2,000 limit (see `00_README.md`).
4. Write this calculation in the report.

NOTE: If no iteration reaches 2,000, the experiment shows all results as **infeasible**. This is a correct result. Then report the best value and explain why.

---

## 7. Procedure F – Start the experiment

1. Save the model.
2. Right-click `OptTotalProduction`.
3. Click **Run**.
4. Click the **Run** button in the window.
5. Do not use the computer for heavy work during the run.
6. At the end, record the best objective value.
7. Record the best `inputRate` and the best `cranesNumber`.
8. Make a screenshot of the result chart.

NOTE: There are 20 × 11 = 220 possible combinations. 100 iterations do not test all of them. The optimizer selects the most promising ones.

---

## 8. Test and verification

### T4.1 – Function test in the experiment

1. Start the normal **Simulation** with the best parameter values.
2. Set the stop time to 100,000.
3. At the end, look at the **Total production** chart.

**Pass:** The value is near the optimization result. With a fixed seed, it is equal.

### T4.2 – Repeat test

1. Start the optimization a second time.
2. Compare the best result with the first run.

**Pass:** With a fixed seed, the results are equal.

### T4.3 – Trend test

Do four manual runs in the normal simulation. Record the total production.

| Run | `inputRate` | `cranesNumber` | Total production |
|---|---|---|---|
| 1 | 2.5 | 10 | |
| 2 | 5 | 10 | |
| 3 | 10 | 10 | |
| 4 | 10 | 20 | |

**Expected trend:**
- From run 1 to run 3, production increases. Then it stops when the cranes are full.
- Run 4 is higher than run 3, if the cranes are the bottleneck.
- If run 4 is equal to run 3, a different block is the bottleneck. Look at the queue charts from Task 2.

### T4.4 – Bottleneck test

1. Start the simulation with the best values.
2. Look at the **Crane utilization** chart (Task 2, bonus).
3. Look at the queue charts.

| What you see | Meaning |
|---|---|
| Crane utilization near 100 % | Cranes are the bottleneck. More cranes help. |
| Long queue before CSP or casting | The casting line is the bottleneck. |
| Store `input_Yard` full (150 bays) | The yard is the bottleneck. |

### T4.5 – Upper limit test

1. Compare the best result with the maximum from section 6.

**Pass:** The best result is lower than the maximum. If it is higher, examine the function `totalProduction()`.

---

## 9. Report notes

- Show the experiment settings in a table.
- Show the result chart (screenshot).
- Give the best `inputRate`, the best `cranesNumber` and the total production.
- Show the calculation from section 6.
- Tell which block is the bottleneck (test T4.4).
- Give a recommendation for the plant.
