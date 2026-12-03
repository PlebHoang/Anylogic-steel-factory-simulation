# Task 3 – Coil Color After Each Process Step (Statechart)

Chapter author: ______________________

**Task text (slide 51):** Change the color of the steel coil after each process step. The animation must show the same color as the chart. Tip: use statecharts.

---

## 1. The color plan

Each process step has one color. The last step of each product gives the product color. These product colors are the same as the bar chart colors in Task 2.

| State | Step | Color | Product (final) |
|---|---|---|---|
| `Cast` | Coil leaves the caster | `red` | – |
| `HotMilled` | Hot mill | `darkOrange` | HR |
| `Pickled` | PLTCM | `steelBlue` | CRFH |
| `Sheared` | SL | `mediumOrchid` | HRP |
| `BatchAnnealed` | BAF | `gold` | – |
| `SkinPassed` | SPM | `forestGreen` | CRFP |
| `Galvanized` | CAL | `darkGray` | GIGA |

---

## 2. Procedure A – Prepare the coil agent

### A1. Open the coil agent

1. In the **Projects** view, double-click the agent type `coil`.
2. Click the oval at the point (0, 0).
3. Make sure that its name is `oval`.
4. If the name is different, record it. Use it in all steps below.

### A2. Add a product variable

1. Open the **Agent** palette.
2. Drag a **Variable** into the `coil` diagram.
3. Set the name to `product`.
4. Set the type to `String`.
5. Set the initial value to `""`.

---

## 3. Procedure B – Draw the statechart

### B1. Add the entry point and the states

1. Open the **Statechart** palette.
2. Drag a **Statechart Entry Point** into the `coil` diagram.
3. Make sure that its name is `statechart`.
4. Drag a **State** to the right of the entry point.
5. Set the name of the state to `Cast`.
6. Connect the entry point arrow to `Cast`.
7. Drag six more states. Use the names in section 1.

### B2. Set the entry action of each state

For each state, click the state. Then type the entry action from this table.

| State | Entry action |
|---|---|
| `Cast` | `oval.setFillColor(red);` |
| `HotMilled` | `oval.setFillColor(darkOrange); product = "HR";` |
| `Pickled` | `oval.setFillColor(steelBlue); product = "CRFH";` |
| `Sheared` | `oval.setFillColor(mediumOrchid); product = "HRP";` |
| `BatchAnnealed` | `oval.setFillColor(gold);` |
| `SkinPassed` | `oval.setFillColor(forestGreen); product = "CRFP";` |
| `Galvanized` | `oval.setFillColor(darkGray); product = "GIGA";` |

NOTE: You can also set **Fill color** in the state properties. This colors the state box in the statechart only. It does not color the coil.

### B3. Add the transitions

Draw six transitions. For each transition, do these steps:

1. Open the **Statechart** palette.
2. Double-click **Transition**.
3. Click the start state. Then click the end state.
4. Set **Triggered by** to **Message**.
5. Set **Message type** to `String`.
6. Set **Fire transition** to **On particular message**.
7. Type the message text from the table.

| From | To | Message |
|---|---|---|
| `Cast` | `HotMilled` | `"milled"` |
| `HotMilled` | `Pickled` | `"pickled"` |
| `Pickled` | `Sheared` | `"sheared"` |
| `Pickled` | `BatchAnnealed` | `"baf"` |
| `BatchAnnealed` | `SkinPassed` | `"spm"` |
| `Pickled` | `Galvanized` | `"cal"` |

---

## 4. Procedure C – Send the messages from the flowchart

### C1. Make a short helper function in Main

1. Open the **Main** diagram.
2. Drag a **Function** from the **Agent** palette.
3. Set the name to `markStep`.
4. Keep **Just action (returns nothing)**.
5. Add argument 1: name `a`, type `Agent`.
6. Add argument 2: name `step`, type `String`.
7. In **Function body**, type this line:

`((coil) a).statechart.fireEvent(step);`

NOTE: The function changes the general type `Agent` to the type `coil`. Thus, each block can use it without other changes.

### C2. Add the calls to the blocks

Click each block. Type the code in the given action field.

| Block | Action field | Code |
|---|---|---|
| `selectOutput1` | On enter | `markStep(agent, "milled");` |
| `PLTCM` | On enter | `markStep(agent, "milled");` |
| `PLTCM` | On exit | `markStep(agent, "pickled");` |
| `SL` | On exit | `markStep(agent, "sheared");` |
| `BAF` | On exit | `markStep(agent, "baf");` |
| `SPM` | On exit | `markStep(agent, "spm");` |
| `CAL` | On exit | `markStep(agent, "cal");` |

NOTE: The `batch` block makes a new coil agent. The new agent starts in `Cast`. Thus `PLTCM` sends `"milled"` again, on enter.

NOTE: A message that does not agree with the current state has no effect. Thus a second `"milled"` message does not cause a problem.

---

## 5. Procedure D – Send each product to its correct sink (recommended)

In the original model, `SelectOutputIn` sends each coil to a random sink (probability 0.20). Thus an orange HR coil can go to the GIGA sink. The chart and the animation then do not agree.

### D1. Make the helper function

1. In **Main**, drag a **Function**.
2. Set the name to `isProduct`.
3. Select **Returns value**. Set the type to `boolean`.
4. Add argument 1: name `a`, type `Agent`.
5. Add argument 2: name `p`, type `String`.
6. In **Function body**, type this line:

`return ((coil) a).product.equals(p);`

### D2. Change the routing

1. Click `SelectOutputIn`.
2. Set **Select output** to the option with **conditions** in the SelectOutputOut blocks.
3. Click each `SelectOutputOut` block.
4. Type the condition from the table.

| SelectOutputOut goes to | Condition |
|---|---|
| `out_Yard1` → `HR` | `isProduct(agent, "HR")` |
| `out_Yard2` → `HRP` | `isProduct(agent, "HRP")` |
| `out_Yard3` → `CRFH` | `isProduct(agent, "CRFH")` |
| `out_Yard4` → `CRFP` | `isProduct(agent, "CRFP")` |
| `out_Yard5` → `GIGA` | `isProduct(agent, "GIGA")` |

CAUTION: This changes the professor's original model. Write the change and its reason in the report.

---

## 6. Test and verification

### T3.1 – Build test

1. Click **Build**.
2. Make sure that there are no errors.

If the error says `statechart cannot be resolved`, examine the name of the entry point.
If the error says `oval cannot be resolved`, examine the name of the oval.

### T3.2 – Visual color test

1. Start the model at speed **x1**.
2. Follow one coil from the caster to the yard.
3. Make sure that the color changes after each step.
4. Make sure that the final color agrees with the table in section 1.

### T3.3 – Statechart test

1. Start the model.
2. Pause the model.
3. Click one coil in the animation.
4. In the window that opens, look at the statechart.
5. Make sure that the active state (green) agrees with the coil position.

### T3.4 – Message trace test

1. Change the `markStep` body to two lines:

`traceln(time() + " " + step);`
`((coil) a).statechart.fireEvent(step);`

2. Start the model for 10,000 ms.
3. Open the **Console**.
4. Make sure that the messages come in a correct sequence.
5. Remove the `traceln` line after the test.

CAUTION: Do not keep `traceln` during long runs. Much text makes the model slow.

### T3.5 – Sink color test (after Procedure D)

1. Start the model.
2. Pause it after 50,000 ms.
3. Look at the coils at each shipping node.
4. Make sure that each node shows one color only.

**Pass:** HR node orange, HRP node purple, CRFH node blue, CRFP node green, GIGA node gray.

### T3.6 – Empty product test

1. Start the model in virtual time to 1,000,000 ms.
2. If an error occurs in `SelectOutputIn`, a coil did not get a product.
3. Then examine the message for the last step of that route.

---

## 7. Report notes

- Put a screenshot of the statechart in the report.
- Put the color table from section 1 in the report.
- Tell why `PLTCM` sends `"milled"` (the batch makes a new agent).
- Tell why you changed the sink routing (Procedure D).
- Put one screenshot with coils of different colors.
