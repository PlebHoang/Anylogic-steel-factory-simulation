import json
import os
import unittest
import xml.etree.ElementTree as ET

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT_DIR, "orchestration", "contract.json"), "r", encoding="utf-8") as f:
    CONTRACT = json.load(f)

TARGET_ALP = os.path.join(ROOT_DIR, CONTRACT["target_alp"])
TARGET_DIR = os.path.join(ROOT_DIR, CONTRACT["target_dir"])
BACKUP_ALP = os.path.join(ROOT_DIR, CONTRACT["source_alp"])
DECISION_LOG = os.path.join(ROOT_DIR, "DECISION_LOG.md")


def load_alp():
    tree = ET.parse(TARGET_ALP)
    return tree.getroot()


def find_aoc(root, name):
    for aoc in root.findall(".//ActiveObjectClasses/ActiveObjectClass"):
        if aoc.findtext("Name") == name:
            return aoc
    return None


def get_embedded_map(aoc):
    return {eo.findtext("Name"): eo for eo in aoc.findall("./EmbeddedObjects/EmbeddedObject")}


def get_param_value(eo, pname):
    for p in eo.findall("./Parameters/Parameter"):
        if p.findtext("Name") == pname:
            val = p.find("Value")
            if val is None:
                return None, None
            return val.findtext("Code"), val.findtext("Unit")
    return None, None


class TestAlpOracle(unittest.TestCase):
    def test_01_files_and_backup_intact(self):
        self.assertTrue(os.path.isfile(BACKUP_ALP), "Backup .alp must remain untouched")
        self.assertTrue(os.path.isfile(TARGET_ALP), "Target PMS_Steel_Mfg_Group8.alp must exist")
        self.assertTrue(os.path.isfile(os.path.join(TARGET_DIR, "Steel_Mfg_plant_layout.png")))
        self.assertTrue(os.path.isdir(os.path.join(TARGET_DIR, "3d")))

    def test_02_model_identity_and_ids(self):
        root = load_alp()
        self.assertEqual(root.findtext(".//Model/Name"), CONTRACT["model_name"])
        self.assertEqual(root.findtext(".//Model/JavaPackageName"), CONTRACT["java_package"])
        self.assertEqual(root.findtext(".//ModelTimeUnit"), "Millisecond")
        raw_text = ET.tostring(root, encoding="unicode")
        self.assertNotIn(CONTRACT["old_package"], raw_text)
        ids = [el.text for el in root.findall(".//Id") if el.text]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate <Id> elements detected in .alp")
        libs = {r.findtext("LibraryName") for r in root.findall(".//Model/RequiredLibraryReference")}
        self.assertIn("com.anylogic.libraries.processmodeling", libs)
        self.assertIn("com.anylogic.libraries.material_handling", libs)

    def test_03_required_agents(self):
        root = load_alp()
        names = {a.findtext("Name") for a in root.findall(".//ActiveObjectClasses/ActiveObjectClass")}
        for req in CONTRACT["required_agents"]:
            self.assertIn(req, names, f"Missing agent class {req}")

    def test_04_phase2_milling(self):
        root = load_alp()
        main = find_aoc(root, "Main")
        eos = get_embedded_map(main)
        required_blocks = [
            "CSP_Enter1", "CSP_Enter2", "CSP_Caster1", "CSP_Caster2",
            "CSP_Exit1", "CSP_Exit2", "coil_1", "coil_2", "SlabToCoil",
            "CSP_Mill_Enter_1", "CSP_Mill_Enter_2", "CSP_Mill_1", "CSP_Mill_2",
            "CSP_Mill_Exit_1", "CSP_Mill_Exit_2", "selectOutput1"
        ]
        for b in required_blocks:
            self.assertIn(b, eos, f"Missing Phase 2 block {b}")
        pres_names = {el.findtext("Name") for el in main.findall("./Presentation/Level/Presentation//*") if el.findtext("Name")}
        for m in ["PCSPCaster1", "PCSPCaster2", "PMillConveyor1", "PMillConveyor2", "ConveyorEnd1", "ConveyorEnd2"]:
            self.assertIn(m, pres_names, f"Missing Phase 2 markup {m}")
        self.assertIsNotNone(main.find("./Presentation/Level/Presentation/ConveyorNetwork"))
        coil = find_aoc(root, "coil")
        ovals = [o for o in coil.findall("./Presentation/Level/Presentation/Oval") if o.findtext("Name") == "oval"]
        self.assertEqual(len(ovals), 1, "coil agent must have oval")
        self.assertEqual(ovals[0].findtext("RadiusX"), "10")
        self.assertEqual(ovals[0].findtext("RadiusY"), "10")

    def test_05_phase3_tertiary(self):
        root = load_alp()
        main = find_aoc(root, "Main")
        eos = get_embedded_map(main)
        required_blocks = [
            "CSP_Mill_Delay", "moveTo", "input_Yard", "batch", "PLTCM",
            "selectOutput2", "selectOutput3", "selectOutput4", "selectOutput5",
            "moveTo1", "SL", "moveTo2", "BAF", "SPM", "moveTo3", "CAL", "moveTo4"
        ]
        for b in required_blocks:
            self.assertIn(b, eos, f"Missing Phase 3 block {b}")
        vars_map = {v.findtext("Name"): v.findtext(".//DefaultValue/Code") for v in main.findall("./Variables/Variable")}
        self.assertEqual(vars_map.get("probPLTCM"), "0.5")
        self.assertEqual(vars_map.get("probCR"), "0.5")
        net_names = {el.findtext("Name") for el in main.findall("./Presentation/Level/Presentation/Network/Presentation/*")}
        for n in ["NodeReceiving", "NodeInputPLTCM", "NodeBAFCoils", "NodeInputSPM", "NodeInputCAL"]:
            self.assertIn(n, net_names, f"Missing Phase 3 node {n}")
        storages = [s for s in main.findall("./Presentation/Level/Presentation/RackStorage") if s.findtext("Name") == "storageCoils"]
        self.assertEqual(len(storages), 1)
        self.assertEqual(storages[0].findtext("NumberOfBays"), "150")
        b_size, _ = get_param_value(eos["batch"], "batchSize")
        self.assertEqual(b_size, "2")
        baf_cap, _ = get_param_value(eos["BAF"], "capacity")
        self.assertEqual(baf_cap, "23")
        cal_q, _ = get_param_value(eos["CAL"], "queueCapacity")
        self.assertEqual(cal_q, "100")

    def test_06_phase4_outbound(self):
        root = load_alp()
        main = find_aoc(root, "Main")
        eos = get_embedded_map(main)
        required_blocks = [
            "SelectOutputIn", "selectOutputOut", "selectOutputOut1", "selectOutputOut2",
            "selectOutputOut3", "selectOutputOut4",
            "out_Yard1", "out_Yard2", "out_Yard3", "out_Yard4", "out_Yard5",
            "HR", "HRP", "CRFH", "CRFP", "GIGA"
        ]
        for b in required_blocks:
            self.assertIn(b, eos, f"Missing Phase 4 block {b}")
        net_names = {el.findtext("Name") for el in main.findall("./Presentation/Level/Presentation/Network/Presentation/*")}
        for i in range(1, 6):
            self.assertIn(f"ShippingNode{i}", net_names)
        outputs = {o.findtext("Name"): o.findtext("Value") for o in main.findall("./AnalysisData/Output")}
        for prod in ["HR", "HRP", "CRFH", "CRFP", "GIGA"]:
            self.assertEqual(outputs.get(f"output{prod}"), f"{prod}.count()")
            on_enter, _ = get_param_value(eos[prod], "onEnter")
            self.assertIn(f"update_output{prod}()", on_enter or "")

    def test_07_task1_and_task2(self):
        root = load_alp()
        main = find_aoc(root, "Main")
        vars_map = {v.findtext("Name"): v.findtext(".//DefaultValue/Code") for v in main.findall("./Variables/Variable")}
        self.assertEqual(vars_map.get("coilsPerLadle"), "(double)ladlesWeight/coilWeight")
        views = {v.findtext("Name") for v in main.findall("./Presentation/Level/Presentation/ViewArea")}
        self.assertIn("viewPlant", views)
        self.assertIn("viewCharts", views)
        texts = [t.findtext("Text") or "" for t in main.findall("./Presentation/Level/Presentation/Text")]
        for area in ["EAF", "Ladle Furnace", "RH Plant", "CSP", "Hot Mill", "Yard", "PLTCM", "SL", "BAF", "SPM", "CAL", "Shipping"]:
            self.assertIn(area, texts, f"Missing 2D area label {area}")
        funcs = {f.findtext("Name"): f.findtext("Body") for f in main.findall("./Functions/Function")}
        self.assertIn("totalProduction", funcs)
        for sink in ["HR", "HRP", "CRFH", "CRFP", "GIGA"]:
            self.assertIn(f"{sink}.count()", funcs["totalProduction"])
        eos = get_embedded_map(main)
        for b in ["slabTimeStart1", "slabTimeStart2", "slabTimeEnd1", "slabTimeEnd2"]:
            self.assertIn(b, eos)
        outputs = {o.findtext("Name"): o.findtext("Value") for o in main.findall("./AnalysisData/Output")}
        self.assertEqual(outputs.get("output_slab"), "LadleToSlab.count()")
        self.assertEqual(outputs.get("output_coil"), "SlabToCoil.count()")
        on_slab, _ = get_param_value(eos["LadleToSlab"], "onEnter")
        on_coil, _ = get_param_value(eos["SlabToCoil"], "onEnter")
        self.assertIn("update_output_slab()", on_slab or "")
        self.assertIn("update_output_coil()", on_coil or "")
        plots = main.findall("./Presentation/Level/Presentation/TimePlot")
        self.assertGreaterEqual(len(plots), 4)
        histograms = main.findall("./Presentation/Level/Presentation/Histogram")
        self.assertGreaterEqual(len(histograms), 1)
        bars = main.findall("./Presentation/Level/Presentation/BarChart")
        self.assertGreaterEqual(len(bars), 1)

    def test_08_task3_statechart_and_routing(self):
        root = load_alp()
        coil = find_aoc(root, "coil")
        coil_vars = {v.findtext("Name"): v.findtext(".//Type") for v in coil.findall("./Variables/Variable")}
        self.assertEqual(coil_vars.get("product"), "String")
        entries = coil.findall("./StatechartElements/StatechartElement[@Class='EntryPoint']")
        self.assertTrue(any(e.findtext("Name") == "statechart" for e in entries))
        states = {s.findtext("Name"): s.findtext("./Properties/EntryAction") or "" for s in coil.findall("./StatechartElements/StatechartElement[@Class='State']")}
        for sname, cfg in CONTRACT["color_map"].items():
            self.assertIn(sname, states, f"Missing state {sname}")
            self.assertIn(cfg["color"], states[sname])
            if cfg["product"]:
                self.assertIn(f'product = "{cfg["product"]}"', states[sname])
        transitions = coil.findall("./StatechartElements/StatechartElement[@Class='Transition']")
        msgs = {t.findtext("./Properties/Message") for t in transitions}
        for m in ['"milled"', '"pickled"', '"sheared"', '"baf"', '"spm"', '"cal"']:
            self.assertIn(m, msgs, f"Missing transition message {m}")
        main = find_aoc(root, "Main")
        funcs = {f.findtext("Name"): f.findtext("Body") for f in main.findall("./Functions/Function")}
        self.assertIn("markStep", funcs)
        self.assertIn("isProduct", funcs)
        eos = get_embedded_map(main)
        for blk, param, msg in [
            ("selectOutput1", "onEnter", "milled"),
            ("PLTCM", "onEnter", "milled"),
            ("PLTCM", "onExit", "pickled"),
            ("SL", "onExit", "sheared"),
            ("BAF", "onExit", "baf"),
            ("SPM", "onExit", "spm"),
            ("CAL", "onExit", "cal")
        ]:
            code, _ = get_param_value(eos[blk], param)
            self.assertIn(f'markStep(agent, "{msg}")', code or "")
        so_mode, _ = get_param_value(eos["SelectOutputIn"], "choiceType")
        self.assertEqual(so_mode, "CONDITIONS")
        for out_blk, prod in [
            ("selectOutputOut", "HR"),
            ("selectOutputOut1", "HRP"),
            ("selectOutputOut2", "CRFH"),
            ("selectOutputOut3", "CRFP"),
            ("selectOutputOut4", "GIGA")
        ]:
            cond, _ = get_param_value(eos[out_blk], "condition")
            self.assertEqual(cond, f'isProduct(agent, "{prod}")')

    def test_09_task4_optimization_and_task5a_maintenance(self):
        root = load_alp()
        opt = root.find(".//Experiments/OptimizationExperiment[Name='OptTotalProduction']")
        self.assertIsNotNone(opt, "Missing OptTotalProduction experiment")
        self.assertEqual(opt.findtext(".//ObjectiveFunctionCode"), "root.totalProduction()")
        self.assertEqual(opt.findtext(".//Objective"), "MAXIMIZE")
        self.assertEqual(opt.findtext(".//IterationCount"), "100")
        self.assertEqual(opt.findtext(".//FinalTime"), "100000.0")
        req_expr = opt.findtext(".//Requirement/Expression")
        req_bound = opt.findtext(".//Requirement/Bound")
        self.assertEqual(req_expr, "root.totalProduction()")
        self.assertEqual(req_bound, "2000")
        main = find_aoc(root, "Main")
        vars_map = {v.findtext("Name"): v.findtext(".//DefaultValue/Code") for v in main.findall("./Variables/Variable")}
        self.assertEqual(vars_map.get("cranesNumber"), "15")
        eos = get_embedded_map(main)
        cranes = eos["Cranes"]
        en_fail, _ = get_param_value(cranes, "enableFailuresRepairs")
        self.assertEqual(en_fail, "true")
        itf, itf_u = get_param_value(cranes, "initialTimeToFailure")
        tbf, tbf_u = get_param_value(cranes, "timeBetweenFailures")
        rep, rep_u = get_param_value(cranes, "repairTime")
        self.assertEqual(itf, "exponential(1.0/6)")
        self.assertEqual(itf_u, "MINUTE")
        self.assertEqual(tbf, "exponential(1.0/6)")
        self.assertEqual(tbf_u, "MINUTE")
        self.assertEqual(rep, "2")
        self.assertEqual(rep_u, "MINUTE")
        for b in ["MaintenanceOrder", "SeizeForMaint", "Maintenance", "ReleaseMaint", "MaintDone"]:
            self.assertIn(b, eos, f"Missing Task 5a block {b}")
        qty, _ = get_param_value(eos["SeizeForMaint"], "resourceQuantity")
        prio, _ = get_param_value(eos["SeizeForMaint"], "priority")
        self.assertEqual(qty, "2")
        self.assertEqual(prio, "100")

    def test_10_task5b_refurbishing_sd(self):
        root = load_alp()
        main = find_aoc(root, "Main")
        eos = get_embedded_map(main)
        self.assertIn("refurbishing", eos)
        ref = find_aoc(root, "Refurbishing")
        self.assertIsNotNone(ref)
        v_by_name = {v.findtext("Name"): v for v in ref.findall("./Variables/Variable")}
        for n in ["InitialBadSlabs", "RefurbProductivity", "RefurbLearnFactor", "BadSlabs", "RefurbishedSlabs", "refurbishingRate", "TotalBadSlabs", "ManualRefurbishing", "AutoRefurbishing"]:
            self.assertIn(n, v_by_name, f"Missing SD element {n}")
        self.assertEqual(v_by_name["TotalBadSlabs"].findtext("./Properties/Formula"), "InitialBadSlabs + get_Main().output_slab")
        self.assertIn("TotalBadSlabs", v_by_name["AutoRefurbishing"].findtext("./Properties/Formula"))
        links = ref.findall("./Dependences/Link")
        self.assertEqual(len(links), 9, "Refurbishing SD must have all 9 dependency links")
        sim_ref = root.find(".//Experiments/SimulationExperiment[Name='SimRefurbishing']")
        self.assertIsNotNone(sim_ref)
        self.assertEqual(sim_ref.findtext(".//FinalTime"), "100.0")

    def test_11_connectors_no_dangling_references(self):
        root = load_alp()
        main = find_aoc(root, "Main")
        eo_names = set(get_embedded_map(main).keys())
        connectors = main.findall("./Connectors/Connector")
        self.assertGreater(len(connectors), 50)
        for c in connectors:
            src = c.findtext("./SourceEmbeddedObjectReference/ItemName")
            dst = c.findtext("./TargetEmbeddedObjectReference/ItemName")
            self.assertIn(src, eo_names, f"Dangling connector source {src}")
            self.assertIn(dst, eo_names, f"Dangling connector target {dst}")

    def test_12_decision_log_format(self):
        self.assertTrue(os.path.isfile(DECISION_LOG), "DECISION_LOG.md must exist")
        with open(DECISION_LOG, "r", encoding="utf-8") as f:
            text = f.read()
        for heading in ["Phase 2", "Phase 3", "Phase 4", "Task 1", "Task 2", "Task 3", "Task 4", "Task 5a", "Task 5b"]:
            self.assertIn(heading, text, f"DECISION_LOG.md missing section {heading}")
        for field in ["What Changed", "Why This Step", "Why Not Alternatives", "Verification Proof"]:
            self.assertGreaterEqual(text.count(field), 9, f"DECISION_LOG.md must include '{field}' for each section")

    def test_13_native_anylogic_8910_invariants(self):
        root = load_alp()
        libs = {r.findtext("LibraryName") for r in root.findall(".//Model/RequiredLibraryReference")}
        self.assertIn("com.anylogic.libraries.modules.rack_system_module", libs)
        missing_aoc = [eo for eo in root.findall(".//EmbeddedObject") if eo.find("ActiveObjectClass") is None]
        self.assertEqual(len(missing_aoc), 0, "Every EmbeddedObject must have ActiveObjectClass")
        for tp in root.findall(".//TimePlot"):
            self.assertIsNotNone(tp.find("TimeWindowExpression"))
            self.assertIsNotNone(tp.find("ChartArea"))
        for path in root.findall(".//Path"):
            pts = path.findall("./Points/Point")
            self.assertGreaterEqual(len(pts), 6)
            self.assertEqual(len(pts) % 3, 0)


if __name__ == "__main__":
    unittest.main()
