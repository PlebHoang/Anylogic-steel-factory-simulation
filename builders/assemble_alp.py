import copy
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


def normalize_anylogic_8910_schema(root):
    ref_rn = root.find(".//RectangleNode[Name='NodeCraneStorage']")
    ref_eo = ref_rn.find("EmbeddedObject") if ref_rn is not None else None
    if ref_eo is not None:
        for rn in root.findall(".//RectangleNode"):
            eo = rn.find("EmbeddedObject")
            if eo is not None and eo.find("ActiveObjectClass") is None:
                idx = list(rn).index(eo)
                rn.remove(eo)
                rn.insert(idx, copy.deepcopy(ref_eo))

    ref_crane = root.find(".//ActiveObjectClasses/ActiveObjectClass[Name='Crane']")
    ref_gp = ref_crane.find("GenericParameter") if ref_crane is not None else None
    ref_ap = ref_crane.find("AgentProperties") if ref_crane is not None else None
    for aoc in root.findall(".//ActiveObjectClasses/ActiveObjectClass"):
        gp = aoc.find("GenericParameter")
        if ref_gp is not None and gp is not None and gp.find("Id") is None:
            idx = list(aoc).index(gp)
            aoc.remove(gp)
            aoc.insert(idx, copy.deepcopy(ref_gp))
        ap = aoc.find("AgentProperties")
        if ref_ap is not None and ap is not None and len(list(ap)) == 0:
            idx = list(aoc).index(ap)
            aoc.remove(ap)
            aoc.insert(idx, copy.deepcopy(ref_ap))

    for sc in root.findall(".//StatechartElement"):
        cls = sc.attrib.get("Class")
        if cls == "EntryPoint":
            tgt = sc.findtext("Target")
            if sc.find("Points") is None:
                pts = ET.SubElement(sc, "Points")
                for px, py in ((0, 0), (0, 40)):
                    pt = ET.SubElement(pts, "Point")
                    ET.SubElement(pt, "X").text = str(px)
                    ET.SubElement(pt, "Y").text = str(py)
            props = sc.find("Properties")
            if props is None:
                props = ET.SubElement(sc, "Properties")
            if tgt:
                props.attrib["Target"] = tgt
        elif cls == "Transition":
            src = sc.findtext("Source")
            tgt = sc.findtext("Target")
            if sc.find("Points") is None:
                pts = ET.SubElement(sc, "Points")
                for px, py in ((0, 0), (0, 60)):
                    pt = ET.SubElement(pts, "Point")
                    ET.SubElement(pt, "X").text = str(px)
                    ET.SubElement(pt, "Y").text = str(py)
            if sc.find("IconOffset") is None:
                ET.SubElement(sc, "IconOffset").text = "30.0"
            props = sc.find("Properties")
            if props is not None:
                if src:
                    props.attrib["Source"] = src
                if tgt:
                    props.attrib["Target"] = tgt
                props.attrib["Trigger"] = "message"
                msg = props.findtext("Message")
                if props.find("FilterType") is None:
                    ET.SubElement(props, "FilterType").text = "equalsTo"
                if msg and props.find("EqualsExpression") is None:
                    ET.SubElement(props, "EqualsExpression").text = msg
                if props.find("DefaultTransition") is None:
                    ET.SubElement(props, "DefaultTransition").text = "true"
                if props.find("Condition") is None:
                    ET.SubElement(props, "Condition").text = "true"
                if props.find("SatisfiesExpression") is None:
                    ET.SubElement(props, "SatisfiesExpression").text = "true"

    for path in root.findall(".//Path"):
        if path.find("Width") is None:
            w = ET.SubElement(path, "Width", {"Class": "UnitValue"})
            ET.SubElement(w, "Value", {"Class": "Double"}).text = "1"
            ET.SubElement(w, "Unit", {"Class": "LengthUnits"}).text = "METER"
        pts = path.find("Points")
        if pts is not None and len(pts.findall("Point")) == 2:
            p0, p1 = pts.findall("Point")
            x1 = int(p1.findtext("X") or "40")
            y1 = int(p1.findtext("Y") or "0")
            pts.clear()
            for px, py in ((0, 0), (0, -10), (0, 10), (x1, y1), (x1, y1 - 10), (x1, y1 + 10)):
                pt = ET.SubElement(pts, "Point")
                ET.SubElement(pt, "X").text = str(px)
                ET.SubElement(pt, "Y").text = str(py)
                ET.SubElement(pt, "Z").text = "0"
        if path.find("SpeedLimit") is None:
            ET.SubElement(path, "SpeedLimit").text = "false"
            slv = ET.SubElement(path, "SpeedLimitValue", {"Class": "CodeUnitValue"})
            ET.SubElement(slv, "Code").text = "10.0"
            ET.SubElement(slv, "Unit", {"Class": "SpeedUnits"}).text = "MPS"

    for pn in root.findall(".//PointNode"):
        if pn.find("SpeedLimit") is None:
            ET.SubElement(pn, "SpeedLimit").text = "false"
            slv = ET.SubElement(pn, "SpeedLimitValue", {"Class": "UnitValue"})
            ET.SubElement(slv, "Value", {"Class": "Double"}).text = "10"
            ET.SubElement(slv, "Unit", {"Class": "SpeedUnits"}).text = "MPS"

    for conv in root.findall(".//Conveyor"):
        pts = conv.find("Points")
        if pts is not None and len(pts.findall("Point")) == 2:
            p0, p1 = pts.findall("Point")
            x1 = int(p1.findtext("X") or "120")
            y1 = int(p1.findtext("Y") or "0")
            pts.clear()
            for px, py in ((0, 0), (0, 0), (0, 0), (x1, y1), (x1, y1), (x1, y1)):
                pt = ET.SubElement(pts, "Point")
                ET.SubElement(pt, "X").text = str(px)
                ET.SubElement(pt, "Y").text = str(py)
                ET.SubElement(pt, "Z").text = "0"

    for link in root.findall(".//Dependences/Link"):
        if link.find("Points") is None:
            pts = ET.SubElement(link, "Points")
            for px, py in ((0, 0), (40, 0)):
                pt = ET.SubElement(pts, "Point")
                ET.SubElement(pt, "X").text = str(px)
                ET.SubElement(pt, "Y").text = str(py)

    for flow in root.findall(".//Variable[@Class='Flow']"):
        if flow.find("Points") is None:
            pts = ET.SubElement(flow, "Points")
            for px, py in ((0, 0), (100, 0)):
                pt = ET.SubElement(pts, "Point")
                ET.SubElement(pt, "X").text = str(px)
                ET.SubElement(pt, "Y").text = str(py)

    for chart_tag in ("TimePlot", "Histogram", "BarChart"):
        for ch in root.findall(f".//{chart_tag}"):
            if ch.find("ChartArea") is None:
                ca = ET.SubElement(ch, "ChartArea")
                ET.SubElement(ca, "XOffset").text = "50"
                ET.SubElement(ca, "YOffset").text = "30"
                ET.SubElement(ca, "Width").text = "320"
                ET.SubElement(ca, "Height").text = "160"
                ET.SubElement(ca, "BackgroundColor").text = "-1"
                ET.SubElement(ca, "BorderColor").text = "-16777216"
                ET.SubElement(ca, "GridColor").text = "-12566464"
            if ch.find("Legend") is None:
                lg = ET.SubElement(ch, "Legend")
                ET.SubElement(lg, "Place").text = "SOUTH"
                ET.SubElement(lg, "TextColor").text = "-16777216"
                ET.SubElement(lg, "Size").text = "30"
            if ch.find("Labels") is None:
                lb = ET.SubElement(ch, "Labels")
                ET.SubElement(lb, "HorLabelsPosition").text = "DEFAULT"
                ET.SubElement(lb, "VerLabelsPosition").text = "DEFAULT"
                ET.SubElement(lb, "TextColor").text = "-12566464"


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
    normalize_anylogic_8910_schema(root)
    deduplicate_legacy_ids(root)
    ET.indent(tree, space="\t")
    dst_alp = os.path.join(ROOT_DIR, contract["target_alp"])
    tree.write(dst_alp, encoding="utf-8", xml_declaration=True)
    assemble_decision_log(contract)
    print(f"Assembled {dst_alp} and DECISION_LOG.md successfully.")


if __name__ == "__main__":
    main()
