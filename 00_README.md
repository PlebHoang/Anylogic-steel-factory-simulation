# PMS Final Assignment – Steel Manufacturing Plant
## Guide for Tasks 1 to 5 (written in ASD-STE100 Simplified Technical English)

Course: Process Modeling & Simulation (Prof. Dr. Dr.-Ing. Yilmaz Uygun)
Model name: `PMS_Steel_Mfg_Group#`
Deadline: 9 December 2026, 23:59

---

## 1. Files in this guide

| File | Content |
|---|---|
| `00_README.md` | This file. Rules, names, general information. |
| `01_Task1_Animation_Parameters.md` | Task 1: 2D animation and the important parameters. |
| `02_Task2_Diagrams.md` | Task 2: The six diagrams. |
| `03_Task3_Coil_Colors_Statechart.md` | Task 3: The coil color changes with a statechart. |
| `04_Task4_Optimization.md` | Task 4: The optimization experiment. |
| `05_Task5a_Crane_Maintenance.md` | Task 5 (first part): Crane failures and maintenance. |
| `06_Task5b_Refurbishing_SD.md` | Task 5 (second part): System Dynamics refurbishing sub-model. |
| `07_Testing_and_Verification.md` | All tests in one list, with a test record table. |

Do the files in this sequence: 1, 2, 3, 4, 5a, 5b.
Task 4 uses the function from Task 2.
Task 5b uses the output from Task 2.

---

## 2. How this guide is written (ASD-STE100 rules)

This guide follows the main rules of ASD-STE100:

- One instruction is in one sentence.
- A procedural sentence has a maximum of 20 words.
- A descriptive sentence has a maximum of 25 words.
- Instructions use the command form ("Open", "Set", "Connect").
- Sentences use the active voice.
- A condition comes first ("If the chart is empty, ...").
- The same thing always has the same name.
- A WARNING tells you about a risk to people. (This guide does not need one.)
- A CAUTION tells you about a risk to the model or to your data.
- A NOTE gives you more information.

Each code entry is short. Each code entry has one line only.

---

## 3. Before you start

1. Make a copy of the full model folder.
2. Give the copy the name `PMS_Steel_Mfg_Group#_backup`.
3. Do one task at a time.
4. After each task, save the model (Ctrl + S).
5. After each task, do the tests in that task file.
6. After each task, make a new copy of the model folder.

CAUTION: Do not change two tasks at the same time. If an error occurs, you cannot find its cause easily.

---

## 4. Time units in this model

The model time unit is **milliseconds** (slide 8).

| Value in the model | Real meaning |
|---|---|
| 1,000 | 1 second |
| 60,000 | 1 minute |
| 100,000 | 100 seconds (1.67 minutes) |
| 300,000 | 5 minutes |

CAUTION: Many fields in AnyLogic have a unit list (seconds, minutes, milliseconds). Always look at this list. A wrong unit gives wrong results without an error message.

---

## 5. Names of the model elements

This guide uses the names from the professor's slides.
If your group used a different name, use your name.

| Element | Name in the slides |
|---|---|
| Ladle sources | `ScrapInput1`, `ScrapInput2` |
| Crane resource pool | `Cranes` (agent type `Crane`) |
| Electric arc furnaces | `EAF_1`, `EAF_2` |
| Ladle furnaces | `LadleFurnace_1`, `LadleFurnace_2` |
| Degassing | `RH_Plant` |
| Casting | `casting_1`, `casting_2` |
| Slab splits | `slab_1`, `slab_2` |
| Sink for ladles | `LadleToSlab` |
| Coil splits | `coil_1`, `coil_2` (agent type `coil`) |
| Sink for slabs | `SlabToCoil` |
| Split after hot mill | `selectOutput1` |
| Pickling line | `PLTCM` |
| Shearing line | `SL` |
| Batch annealing | `BAF` |
| Skin pass mill | `SPM` |
| Continuous annealing | `CAL` |
| Yard store | `input_Yard` |
| Product sinks | `HR`, `HRP`, `CRFH`, `CRFP`, `GIGA` |

NOTE: Java names are case-sensitive. `ladlesWeight` and `LadlesWeight` are two different names.

---

## 6. How to find a name in your model

1. Click the element on the Main diagram.
2. Look at the **Name** field at the top of the **Properties** view.
3. Use this name exactly in the code.

---

## 7. Report checklist (slide 54)

- The report has 20 to 30 pages.
- The report is a PDF file.
- The report shows the flowchart, the statecharts and the parameters.
- Each chapter shows the name of its author. If you do not do this, you lose points.
- The file name is `PMS_Steel_Mfg_Group#`.
- You upload the AnyLogic folder and the report together.

Each task file has a "Report notes" section. Use it to write your chapter.

---

## 8. Questions for the professor

Two points in the assignment are not clear. Ask about them in the office hours.

- Prof. Uygun: Thursday, 09:00–10:00 (MS Teams)
- TA: Wednesday, 14:00–15:00 (MS Teams)

| Point | File |
|---|---|
| Can total production reach 2,000 in 100,000 ms? | `04_Task4_Optimization.md`, section 6 |
| Does `output_slab` count all slabs or only the 10 % bad slabs? | `06_Task5b_Refurbishing_SD.md`, section 2 |
