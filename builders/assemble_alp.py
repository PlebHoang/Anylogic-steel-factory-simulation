import importlib
import json
import os
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def copy_base_folder(contract):
    src_dir = os.path.join(ROOT_DIR, contract["source_dir"])
    dst_dir = os.path.join(ROOT_DIR, contract["target_dir"])
    if os.path.exists(dst_dir):
        shutil.rmtree(dst_dir)
    os.makedirs(dst_dir, exist_ok=True)
    for item in os.listdir(src_dir):
        if item.endswith(".alp") or item == "debug.log" or item.endswith(".Zone.Identifier"):
            continue
        s = os.path.join(src_dir, item)
        d = os.path.join(dst_dir, item)
        if os.path.isdir(s):
            shutil.copytree(s, d)
        else:
            shutil.copy2(s, d)


def deduplicate_legacy_ids(root):
    seen = set()
    next_id = 1796001000001
    for el in root.findall(".//Id"):
        if not el.text:
            continue
        if el.text in seen:
            while str(next_id) in seen:
                next_id += 1
            el.text = str(next_id)
            next_id += 1
        seen.add(el.text)


def rename_model_identity(root, contract):
    model = root.find(".//Model")
    name_el = model.find("Name")
    if name_el is not None:
        name_el.text = contract["model_name"]
    pkg_el = model.find("JavaPackageName")
    if pkg_el is not None:
        pkg_el.text = contract["java_package"]
    old_pkg = contract["old_package"]
    new_pkg = contract["java_package"]
    for el in root.iter():
        if el.text == old_pkg:
            el.text = new_pkg
        elif el.text == "PMS_Stee;_Mfg_Group8":
            el.text = contract["model_name"]


def assemble_decision_log(contract):
    header = (
        "# PMS Steel Manufacturing Plant (Group 8) – Build & Decision Log\n\n"
        "This document records every modeling step, code/XML change, design rationale, rejected alternatives, "
        "and verification proof from the Phase 1 baseline (`PMS_Stee;_Mfg_Group8.alp`) through Phases 2–4 and Tasks 1–5b "
        "into the finished `PMS_Steel_Mfg_Group8.alp`.\n\n"
        "---\n\n"
    )
    parts = [header]
    order = ["phase2_milling", "phase3_tertiary", "phase4_outbound", "tasks1_2_3", "tasks4_5a_5b"]
    for key in order:
        doc_path = os.path.join(ROOT_DIR, contract["workers"][key]["doc"])
        with open(doc_path, "r", encoding="utf-8") as f:
            parts.append(f.read().strip() + "\n\n---\n\n")
    out_path = os.path.join(ROOT_DIR, "DECISION_LOG.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("".join(parts))


def main():
    with open(os.path.join(ROOT_DIR, "orchestration", "contract.json"), "r", encoding="utf-8") as f:
        contract = json.load(f)
    copy_base_folder(contract)
    src_alp = os.path.join(ROOT_DIR, contract["source_alp"])
    tree = ET.parse(src_alp)
    root = tree.getroot()
    rename_model_identity(root, contract)
    deduplicate_legacy_ids(root)
    order = ["phase2_milling", "phase3_tertiary", "phase4_outbound", "tasks1_2_3", "tasks4_5a_5b"]
    for mod_name in order:
        mod = importlib.import_module(f"builders.{mod_name}")
        mod.apply(root, contract)
    ET.indent(tree, space="\t")
    dst_alp = os.path.join(ROOT_DIR, contract["target_alp"])
    tree.write(dst_alp, encoding="utf-8", xml_declaration=True)
    assemble_decision_log(contract)
    print(f"Assembled {dst_alp} and DECISION_LOG.md successfully.")


if __name__ == "__main__":
    main()
