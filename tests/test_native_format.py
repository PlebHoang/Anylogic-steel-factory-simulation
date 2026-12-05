import json
import os
import unittest
import xml.etree.ElementTree as ET

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT_DIR, "orchestration", "contract.json"), "r", encoding="utf-8") as f:
    CONTRACT = json.load(f)
TARGET_ALP = os.path.join(ROOT_DIR, CONTRACT["target_alp"])


class TestNativeFormat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = ET.parse(TARGET_ALP).getroot()

    def test_01_location_codes_are_code_values(self):
        for tag in ("XCode", "YCode", "ZCode"):
            self.assertEqual(len(list(self.root.iter(tag))), 0, tag)
        for tag in ("ColumnCode", "RowCode", "LocationNameCode"):
            for el in self.root.iter(tag):
                self.assertEqual(el.get("Class"), "CodeValue", tag)
                self.assertIsNotNone(el.find("Code"), tag)

    def test_02_table_queries_have_ids(self):
        for q in self.root.iter("InitializationDatabaseTableQuery"):
            self.assertTrue(q.findtext("Id"))
            self.assertIsNotNone(q.find("TableReference"))

    def test_03_generic_parameter_name_equals_id(self):
        for aoc in self.root.findall(".//ActiveObjectClasses/ActiveObjectClass"):
            gp = aoc.find("GenericParameter")
            if gp is not None and gp.find("Id") is not None:
                self.assertEqual(gp.findtext("Name"), gp.findtext("Id"), aoc.findtext("Name"))

    def test_04_entity_substitutes_point_to_class_parameter(self):
        gp = {}
        for aoc in self.root.findall(".//ActiveObjectClasses/ActiveObjectClass"):
            if aoc.find("GenericParameter/Name") is not None:
                gp[aoc.findtext("Name")] = aoc.findtext("GenericParameter/Name")
        for eeo in self.root.iter("EntityEmbeddedObject"):
            ref = eeo.find("GenericParameterSubstitute/GenericParameterSubstituteReference")
            self.assertIsNotNone(ref, eeo.findtext("ActiveObjectClass/ClassName"))
            cls = ref.findtext("ClassName")
            if cls in gp:
                self.assertEqual(ref.findtext("ItemName"), gp[cls])

    def test_05_rectangle_nodes_use_attractor_elements(self):
        self.assertEqual(len(list(self.root.iter("AttractorsCount"))), 0)
        expected = {"NodeReceiving": 6, "NodeInputPLTCM": 2, "NodeBAFCoils": 24, "NodeInputSPM": 1, "NodeInputCAL": 3}
        for rn in self.root.iter("RectangleNode"):
            name = rn.findtext("Name")
            self.assertIsNotNone(rn.find("Slope"), name)
            if name in expected:
                self.assertEqual(len(rn.findall("./Presentation/Attractor")), expected[name])

    def test_06_ids_unique(self):
        ids = [e.text for e in self.root.iter("Id") if e.text]
        self.assertEqual(len(ids), len(set(ids)))

    def test_07_plain_variables_use_code_value_initial_value(self):
        for pv in self.root.findall(".//Variable[@Class='PlainVariable']"):
            iv = pv.find("./Properties/InitialValue")
            self.assertIsNotNone(iv, pv.findtext("Name"))
            self.assertEqual(iv.get("Class"), "CodeValue", pv.findtext("Name"))
            self.assertIsNotNone(iv.find("Code"), pv.findtext("Name"))

    def test_08_levels_have_required_native_tags(self):
        req = ("Label", "PublicFlag", "PresentationFlag", "ShowLabel", "DrawMode", "Z", "LevelVisibility")
        for lvl in self.root.findall(".//Presentation/Level"):
            for tag in req:
                self.assertIsNotNone(lvl.find(tag), f"Level missing {tag}")

    def test_09_optimization_requirement_and_parameters(self):
        opt = self.root.find(".//OptimizationExperiment")
        self.assertIsNotNone(opt)
        self.assertGreaterEqual(len(opt.findall("Parameter")), 7)
        req = opt.find("Requirement")
        self.assertIsNotNone(req)
        self.assertEqual(req.findtext("Enabled"), "true")

    def test_10_paths_and_statechart_clean(self):
        for p in self.root.findall(".//Path"):
            self.assertIsNotNone(p.find("LimitNumberOfTransporters"))
            self.assertIsNotNone(p.find("LimitNumberOfTransportersValue"))
        for sc in self.root.findall(".//StatechartElement"):
            self.assertIsNone(sc.find("Source"))
            self.assertIsNone(sc.find("Target"))
            props = sc.find("Properties")
            if props is not None:
                self.assertIsNone(props.find("Message"))
                self.assertIsNone(props.find("TriggerType"))


if __name__ == "__main__":
    unittest.main()
