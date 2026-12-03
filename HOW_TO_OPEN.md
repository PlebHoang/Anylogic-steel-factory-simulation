# How to open the fixed model (AnyLogic 8.9.10, Windows)

## 1. What was wrong

The generated file had five types of XML that AnyLogic does not use. Each type can cause the bare "null" error.

| No. | Problem | Where | Correction |
|---|---|---|---|
| 1 | `XCode`, `YCode`, `ZCode` tags | 26 blocks | Removed. AnyLogic 8.9.10 does not use them. |
| 2 | `ColumnCode`, `RowCode`, `LocationNameCode` as plain text | 26 blocks | Changed to the `CodeValue` format. |
| 3 | `InitializationDatabaseTableQuery` without `Id` | 26 blocks | Added `Id` and `TableReference`. |
| 4 | Generic parameter name copied from `Crane` | `coil`, `Refurbishing` | Name is now equal to the Id. The coil blocks now point to it. |
| 5 | `AttractorsCount` tag (AnyLogic does not use it) | 6 Phase 3–4 nodes | Changed to real `Attractor` elements, as in Phase 1. |

We used the two files that AnyLogic saved itself as the reference: the Phase 1 model and `Model.alp`.

## 2. Folders in this zip

| Folder | Content |
|---|---|
| `1_FULL_open_this_first` | The complete fixed model. Use this one. |
| `2_test_without_statechart` | Test copy. The coil statechart is removed. |
| `3_test_without_requirement` | Test copy. The optimization requirement is removed. |
| `4_test_minimal` | Test copy. Statechart, requirement and the 3 functions are removed. |

## 3. Procedure

1. Close all models in AnyLogic.
2. Extract the zip to a short path, for example `C:\PMS\`.
3. Open `1_FULL_open_this_first\PMS_Steel_Mfg_Group8\PMS_Steel_Mfg_Group8.alp`.
4. If the model opens, click **Build** (hammer symbol).
5. Record each error in the **Problems** view.
6. If the model opens, do not use folders 2 to 4.

CAUTION: The four copies have the same model name. Close one model before you open the next.

## 4. If folder 1 does not open

1. Close AnyLogic.
2. Open folder 2. Record the result (opens / does not open).
3. Close the model. Open folder 3. Record the result.
4. Close the model. Open folder 4. Record the result.
5. Use the table to find the cause.

| 2 opens | 3 opens | 4 opens | Cause |
|---|---|---|---|
| yes | no | – | The statechart XML |
| no | yes | – | The requirement XML |
| no | no | yes | The function XML, or statechart and requirement together |
| no | no | no | A different part. Send us the Error Log. |

## 5. If the cause is the statechart or the requirement

Use the copy that opens. Then add the missing part by hand in AnyLogic.

- Statechart: follow `03_Task3_Coil_Colors_Statechart.md`, Procedure B (about 15 minutes).
- Requirement: follow `04_Task4_Optimization.md`, step D3 (1 minute).
- Functions: follow `02_Task2_Diagrams.md` section 2 and `03_Task3...md` Procedures C1 and D1.

Then save the model. The file is now in the native AnyLogic format.

## 6. How to get the Error Log

1. Click **Window** > **Show View** > **Other**.
2. Open **General**. Select **Error Log**.
3. Double-click the newest red line.
4. Copy the full text. Send it to us.
