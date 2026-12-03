import glob
import json
import os
import re
import tokenize
import unittest
import xml.etree.ElementTree as ET

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT_DIR, "orchestration", "contract.json"), "r", encoding="utf-8") as f:
    CONTRACT = json.load(f)

TARGET_ALP = os.path.join(ROOT_DIR, CONTRACT["target_alp"])

CODE_TAGS = {"Code", "Body", "EntryAction", "TextCode", "Formula", "InitialValue", "Expression", "Value"}
FORBIDDEN_ADVANCED = ["->", ".stream(", "Optional<", "CompletableFuture", "synchronized", "Class.forName", "java.lang.reflect"]


class TestCodeStyle(unittest.TestCase):
    def test_01_alp_java_code_no_comments_and_beginner_simple(self):
        tree = ET.parse(TARGET_ALP)
        root = tree.getroot()
        snippets = []
        for el in root.iter():
            if el.tag in CODE_TAGS and el.text and el.text.strip():
                snippets.append((el.tag, el.text.strip()))
        self.assertGreater(len(snippets), 20)
        for tag, code in snippets:
            self.assertNotIn("//", code, f"Java line comment forbidden in <{tag}>: {code}")
            self.assertNotIn("/*", code, f"Java block comment forbidden in <{tag}>: {code}")
            self.assertNotIn("*/", code, f"Java block comment forbidden in <{tag}>: {code}")
            self.assertNotIn("traceln", code, f"Leftover traceln found in <{tag}>: {code}")
            self.assertNotRegex(code, r"(?<![0-9.])1/6(?![0-9])", f"Integer division trap 1/6 in <{tag}>: {code}")
            if "ladlesWeight/coilWeight" in code:
                self.assertIn("(double)", code, f"Uncast integer division ladlesWeight/coilWeight in <{tag}>: {code}")
            for adv in FORBIDDEN_ADVANCED:
                self.assertNotIn(adv, code, f"Non-beginner Java construct '{adv}' in <{tag}>: {code}")
            lines = [ln for ln in code.splitlines() if ln.strip()]
            self.assertLessEqual(len(lines), 3, f"Code snippet exceeds beginner 3-line limit in <{tag}>: {code}")

    def test_02_builder_python_files_no_comments(self):
        builder_files = glob.glob(os.path.join(ROOT_DIR, "builders", "*.py"))
        self.assertGreaterEqual(len(builder_files), 5, "Expected at least 5 builder Python files")
        for bf in builder_files:
            with open(bf, "rb") as f:
                tokens = list(tokenize.tokenize(f.readline))
            for tok in tokens:
                self.assertNotEqual(tok.type, tokenize.COMMENT, f"Python comment forbidden in {os.path.basename(bf)} line {tok.start[0]}")


if __name__ == "__main__":
    unittest.main()
