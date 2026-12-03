# Task 1 – 2D Animation and Important Parameters

Chapter author: ______________________

**Task text (slide 51):** Model and create a 2D animation. Mention the important parameters of the system. Discuss them in the report.

---

## 1. What you get at the end

- A clear 2D animation of the full plant.
- A label on each process area.
- A table of all parameters for the report.

---

## 2. Procedure A – Make sure that the 2D animation is complete

### A1. Examine the background image

1. Open the **Main** diagram.
2. Click the plant layout image.
3. In the **Properties** view, make sure that **Lock** is selected.
4. If the image is not locked, select **Lock**.

### A2. Add a label to each process area

Do these steps for each area: EAF, Ladle Furnace, RH Plant, CSP, Hot Mill, Yard, PLTCM, SL, BAF, SPM, CAL, Shipping.

1. Open the **Presentation** palette.
2. Drag the **Text** element onto the area.
3. In **Properties**, type the area name in the **Text** field.
4. Set the font size to 14 or larger.
5. Set the text color to a dark color.

### A3. Add a view area (optional, recommended)

1. Open the **Presentation** palette.
2. Drag a **View Area** onto the plant image.
3. Make the view area the same size as the plant image.
4. Set the name to `viewPlant`.
5. Drag a second **View Area** onto the charts area.
6. Set the name to `viewCharts`.

NOTE: When the model runs, you can select a view area in the toolbar. This makes your screenshots for the report easier.

### A4. Start the animation

1. In the **Projects** view, right-click **Simulation**.
2. Click **Run**.
3. In the run window, click the **Run** button.
4. Set the speed to **x1** or **x10**.
5. Look at the movement of the ladles, slabs and coils.

---

## 3. Procedure B – Collect the parameters for the report

### B1. Find all parameters

1. Open the **Main** diagram.
2. Find each element with the parameter symbol (a small circle with "P").
3. For each parameter, record the name, the type and the default value.

### B2. Parameter table

Copy this table into the report. Make sure that the values agree with your model.

| Parameter | Type | Value | Unit | Where it is used | Effect |
|---|---|---|---|---|---|
| `inputRate` | double | 2.5 | ladles per second, per source | `ScrapInput1`, `ScrapInput2` | More ladles enter the plant. |
| `ladlesWeight` | int | 40 | tonnes | Delays of EAF, LF, RH, PLTCM; capacity of CSP queues | Heavier ladles stay longer in each process. |
| `coilWeight` | int | 10 | tonnes | `coilsPerLadle`, SPM, CAL | Changes the coil count per ladle. |
| `coilsPerLadle` | double | `ladlesWeight/coilWeight` = 4 | coils | Casting, SPM, CAL delays | Changes the casting and finishing times. |
| `cranesNumber` | int | 10 | cranes | Capacity of `Cranes` | More cranes give shorter queues. |
| `probPLTCM` | double | 0.5 | probability | `selectOutput2` | Splits the pickled coils between two routes. |
| `probCR` | double | 0.5 | probability | `selectOutput4` | Splits coils between SL (HRP) and annealing. |

### B3. Other important values

| Value | Setting | Location |
|---|---|---|
| Crane speed | 1,000 m/s | `Cranes` |
| Ladle speed | 1,000 m/s | `ScrapInput1`, `ScrapInput2` |
| Slab speed | 0.1 m/s | `slab_1`, `slab_2` |
| Batch size | 2 coils | `batch` |
| BAF capacity | 23 coils | `BAF` |
| CAL queue capacity | 100 | `CAL` |
| Yard bays | 150 | `storageCoils` |
| CSP queue capacity | `150/ladlesWeight` = 3 | `CSP_Furnace1`, `CSP_Furnace2` |

---

## 4. Test and verification

### T1.1 – Animation test

1. Start the model at speed **x1**.
2. Follow one ladle from the source to the sink `LadleToSlab`.
3. Make sure that the ladle goes to EAF, then LF, then RH, then CSP.
4. Follow one coil to the yard.
5. Make sure that no agent jumps to a wrong location.

**Pass:** All agents follow the flowchart on slide 7.

### T1.2 – Integer division test

`ladlesWeight` and `coilWeight` are both `int`. Java divides two `int` values without decimals.

1. Set `ladlesWeight` to 45 in the default value.
2. Start the model.
3. Click the `coilsPerLadle` parameter during the run.
4. Record the value.

**Result:** If the value is 4, the decimals are lost (45 / 10 = 4.5).
**Correction:** Change the default value of `coilsPerLadle` to `(double)ladlesWeight/coilWeight`.
5. Set `ladlesWeight` back to 40.

### T1.3 – CSP capacity test

`150/ladlesWeight` is also an integer division.

| `ladlesWeight` | Queue capacity |
|---|---|
| 40 | 3 |
| 100 | 1 |
| 150 | 1 |
| more than 150 | 0 (the model stops) |

CAUTION: The slider maximum is 150. Do not increase the slider maximum. A capacity of 0 stops the flow.

### T1.4 – Slider test

1. Start the model.
2. Move the `ladlesWeight` slider from 40 to 100.
3. Look at `coilsPerLadle`.

**Result:** `coilsPerLadle` does not change during the run. The default value is calculated one time, at the start.
**Report:** Write this limit in the report. To see the effect, change the value before the run.

### T1.5 – Extreme value test

1. Set `inputRate` to 0.
2. Start the model.
3. Make sure that no ladle enters the plant.
4. Set `inputRate` back to 2.5.

---

## 5. Report notes

Write these points in your chapter:

- One screenshot of the full 2D animation, with labels.
- The parameter table from section B2.
- One sentence for each parameter. Tell what happens when it increases.
- The limits found in tests T1.2, T1.3 and T1.4.
