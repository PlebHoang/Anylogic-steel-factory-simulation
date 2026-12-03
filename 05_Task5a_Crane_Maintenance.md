# Task 5 (first part) – Crane Failures and Maintenance

Chapter author: ______________________

**Task text (slide 52):**
- Cranes can break down one by one. The mean time to failure (MTTF) is 6 minutes.
- Two cranes are always in maintenance every 5 minutes.
- Maintenance and repair (MTTR) take 2 minutes.
- Change the number of cranes as necessary.
- Find a good solution for each problem that occurs.

---

## 1. The plan

| Event | How this guide makes it |
|---|---|
| Failure of one crane | Built-in failures of the resource pool `Cranes` |
| Maintenance of two cranes | A small flowchart that takes 2 cranes every 5 minutes |

CAUTION: The model time unit is milliseconds. Always set the unit list to **minutes** for these values.

CAUTION: Type `1.0/6`, not `1/6`. In Java, `1/6` is 0.

---

## 2. Procedure A – Crane failures

### A1. Set the failures

1. Click the resource pool `Cranes`.
2. In **Properties**, find the section for failures and repairs.
3. Select **Failures / repairs**.
4. Set **Initial time to failure** to `exponential(1.0/6)`. Set the unit to **minutes**.
5. Set **Time between failures** to `exponential(1.0/6)`. Set the unit to **minutes**.
6. Set **Repair time** to `2`. Set the unit to **minutes**.

NOTE: `exponential(1.0/6)` gives a random time with a mean of 6. Each crane has its own failure time. Thus the cranes break down one by one.

NOTE: In some AnyLogic versions, the pool uses **Downtime** blocks. If you do not see "Failures / repairs", do these steps:
1. Open the **Process Modeling Library**.
2. Drag a **Downtime** block onto the Main diagram.
3. Set the name to `CraneFailure`.
4. Set the type to failure.
5. Use the same values as in steps 4 to 6.
6. Click `Cranes`. Add `CraneFailure` to the downtime list.

---

## 3. Procedure B – Maintenance of two cranes

Make this small flowchart below the main flowchart.

`MaintenanceOrder` → `SeizeForMaint` → `Maintenance` → `ReleaseMaint` → `MaintDone`

### B1. Source

1. Drag a **Source** onto the Main diagram.
2. Set the name to `MaintenanceOrder`.
3. Set **Arrivals defined by** to **Interarrival time**.
4. Set **Interarrival time** to `5`. Set the unit to **minutes**.
5. Keep the agent type `Agent`.

### B2. Seize

1. Drag a **Seize** block to the right of the source.
2. Set the name to `SeizeForMaint`.
3. Set **Seize** to **units of the same pool**.
4. Set **Resource pool** to `Cranes`.
5. Set **Number of units** to `2`.
6. Select **Maximum queue capacity**.
7. Set **Task priority** to `100`.
8. Make sure that **Send seized resources** is cleared.

NOTE: All process blocks have priority 0. Thus the next 2 free cranes go to maintenance first.

### B3. Delay

1. Drag a **Delay** block.
2. Set the name to `Maintenance`.
3. Set **Delay time** to `2`. Set the unit to **minutes**.
4. Select **Maximum capacity**.

### B4. Release and sink

1. Drag a **Release** block. Set the name to `ReleaseMaint`.
2. Keep **Release: All seized resources**.
3. Drag a **Sink**. Set the name to `MaintDone`.
4. Connect the five blocks in sequence.

---

## 4. Procedure C – Calculate the necessary number of cranes

Do this calculation. Put it in the report.

Each crane works 6 minutes, then it is in repair 2 minutes. Thus each crane is available 6 / 8 = 75 % of the time.
Maintenance takes 2 cranes for 2 of each 5 minutes. This is 0.8 cranes on average.

**Available cranes ≈ 0.75 × N − 0.8**

| N (cranes) | Available cranes (average) |
|---|---|
| 10 | 6.7 |
| 12 | 8.2 |
| 14 | 9.7 |
| 15 | 10.5 |
| 16 | 11.2 |

**Result:** About 15 cranes give the same average capacity as 10 cranes without failures.

1. Set `cranesNumber` to `15`.
2. Do test T5a.4 to confirm the value.

---

## 5. Procedure D – Set a longer run

The maintenance comes every 5 minutes. A run of 100,000 ms is only 1.67 minutes. Thus you do not see the effect.

1. Click the **Simulation** experiment.
2. Set the stop time to `3600000` (60 minutes).
3. Start the model in **virtual time**.

---

## 6. Problems and solutions

| Problem | Effect | Solution |
|---|---|---|
| Too few cranes | Long queues at EAF and PLTCM | Increase `cranesNumber` to 15 (section 4). |
| Maintenance waits for free cranes | Maintenance starts late | Task priority 100 in `SeizeForMaint`. |
| Failure and maintenance at the same time | Capacity falls very much | Use the extra cranes. Or start the first maintenance at 2.5 minutes. |
| Wrong unit | Failures every 6 ms | Set the unit list to minutes. |
| `1/6` in the code | Rate 0. No failures. | Type `1.0/6`. |
| Run too short | No maintenance visible | Use a 60-minute run (section 5). |

NOTE: To start the first maintenance at 2.5 minutes, set **First arrival occurs** in `MaintenanceOrder` to a time of 2.5 minutes.

---

## 7. Test and verification

### T5a.1 – Build test

1. Click **Build**.
2. Make sure that there are no errors.

### T5a.2 – Maintenance count test

1. Start the model to 60 minutes.
2. At the end, click `MaintDone`. Record the count.

**Expected:** 11 or 12 (one each 5 minutes). If the first order comes at time 0, the count is 12.
If the count is lower, maintenance waits too long for free cranes.

### T5a.3 – Maintenance trace test

1. Click `Maintenance`.
2. In **On enter**, type `traceln("Maint start " + time(MINUTE));`
3. Start the model to 30 minutes.
4. Open the **Console**.
5. Make sure that the times are approximately 0, 5, 10, 15, 20, 25.
6. Remove the line after the test.

### T5a.4 – Crane number test

Do four runs of 60 minutes with a fixed seed. Record the results.

| `cranesNumber` | Total production | Mean crane utilization | Max EAF queue |
|---|---|---|---|
| 10 | | | |
| 14 | | | |
| 15 | | | |
| 16 | | | |

**Pass:** From 15 cranes, the production is near the value without failures. More cranes give only a small increase.

### T5a.5 – No-failure comparison test

1. Clear **Failures / repairs** in `Cranes`.
2. Set the source `MaintenanceOrder` interarrival time to a very large value (for example 1,000 minutes).
3. Start a 60-minute run with 10 cranes. Record the total production.
4. Set the failures and the maintenance back to the task values.

**Use:** This is the reference value for test T5a.4.

### T5a.6 – Visual test

1. Start the model at speed **x1**.
2. Look at the crane home node `NodeCraneStorage`.
3. Make sure that cranes in repair or maintenance do not move ladles.

---

## 8. Report notes

- Show the failure settings and the maintenance flowchart.
- Show the calculation in section 4.
- Show the table from test T5a.4.
- Show the problems and solutions table (section 6).
- Give your final number of cranes and the reason.
