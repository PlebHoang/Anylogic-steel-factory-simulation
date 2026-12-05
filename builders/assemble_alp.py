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

TEMPLATE_ALP = os.path.join(ROOT_DIR, "PMS_Steel_Mfg_Group8", "Model", "Model.alp")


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


def set_child_text(parent, tag, text):
    el = parent.find(tag)
    if el is None:
        el = ET.SubElement(parent, tag)
    el.text = str(text)
    return el


def upgrade_conveyors_and_storage(main, tpl_root):
    lvl_pres = main.find("./Presentation/Level/Presentation")
    if lvl_pres is None:
        return
    tpl_cn = tpl_root.find(".//ConveyorNetwork")
    tpl_conv = tpl_cn.find("./Presentation/Conveyor") if tpl_cn is not None else None
    tpl_pos = tpl_conv.find("./Presentation/PositionOnConveyor") if tpl_conv is not None else None
    tpl_rack = tpl_root.find(".//RackStorage")

    old_convs = list(lvl_pres.findall("Conveyor"))
    old_pos = list(lvl_pres.findall("PositionOnConveyor"))
    pos_by_conv = {}
    for p in old_pos:
        cname = p.findtext("ConveyorName") or ""
        pos_by_conv.setdefault(cname, []).append(p)
        lvl_pres.remove(p)

    if old_convs and tpl_cn is not None and tpl_conv is not None:
        cn = copy.deepcopy(tpl_cn)
        cn_pres = cn.find("Presentation")
        cn_pres.clear()
        for oc in old_convs:
            nc = copy.deepcopy(tpl_conv)
            set_child_text(nc, "Name", oc.findtext("Name"))
            set_child_text(nc, "X", oc.findtext("X") or "250")
            set_child_text(nc, "Y", oc.findtext("Y") or "200")
            nc_eo = nc.find("EmbeddedObject")
            if nc_eo is not None:
                c_map = {p.findtext("Name"): p for p in nc_eo.findall("./Parameters/Parameter")}
                for pname, code, unit, ucls in (
                    ("maxSpeed", "1000", "MPS", "SpeedUnits"),
                    ("initialSpeed", "1000", "MPS", "SpeedUnits"),
                    ("gap", "0.2", "METER", "LengthUnits"),
                ):
                    if pname in c_map:
                        tp = c_map[pname]
                        for old_v in list(tp.findall("Value")):
                            tp.remove(old_v)
                        val = ET.SubElement(tp, "Value", {"Class": "CodeUnitValue"})
                        set_child_text(val, "Code", code)
                        ET.SubElement(val, "Unit", {"Class": ucls}).text = unit
            nc_pres = nc.find("Presentation")
            if nc_pres is not None:
                nc_pres.clear()
                for op in pos_by_conv.get(oc.findtext("Name"), []):
                    if tpl_pos is not None:
                        np = copy.deepcopy(tpl_pos)
                        set_child_text(np, "Name", op.findtext("Name"))
                        set_child_text(np, "X", op.findtext("X") or "350")
                        set_child_text(np, "Y", op.findtext("Y") or "200")
                        nc_pres.append(np)
            cn_pres.append(nc)
            lvl_pres.remove(oc)
        lvl_pres.append(cn)

    for st in list(lvl_pres.findall("Storage")):
        if tpl_rack is not None:
            nr = copy.deepcopy(tpl_rack)
            set_child_text(nr, "Name", st.findtext("Name") or "storageCoils")
            set_child_text(nr, "X", st.findtext("X") or "700")
            set_child_text(nr, "Y", st.findtext("Y") or "250")
            set_child_text(nr, "NumberOfUnits", "1")
            set_child_text(nr, "NumberOfBays", st.findtext("NumberOfBays") or "150")
            set_child_text(nr, "NumberOfCells", "1")
            set_child_text(nr, "NumberOfShelves", "1")
            lvl_pres.remove(st)
            lvl_pres.append(nr)


def upgrade_embedded_objects(main, tpl_root):
    tpl_by_cls = {}
    for src_root in (tpl_root, main):
        for eo in src_root.findall(".//EmbeddedObject"):
            cls = eo.findtext("./ActiveObjectClass/ClassName")
            if cls and eo.find("GenericParameterSubstitute") is not None and cls not in tpl_by_cls:
                tpl_by_cls[cls] = eo

    eos = main.find("EmbeddedObjects")
    if eos is None:
        return
    for eo in list(eos.findall("EmbeddedObject")):
        cls = eo.findtext("./ActiveObjectClass/ClassName")
        if eo.find("GenericParameterSubstitute") is not None or cls not in tpl_by_cls:
            continue
        cloned = copy.deepcopy(tpl_by_cls[cls])
        set_child_text(cloned, "Name", eo.findtext("Name"))
        set_child_text(cloned, "X", eo.findtext("X") or "100")
        set_child_text(cloned, "Y", eo.findtext("Y") or "100")
        c_params = cloned.find("Parameters")
        if c_params is not None:
            for cp in c_params.findall("Parameter"):
                for old_v in list(cp.findall("Value")):
                    cp.remove(old_v)
        c_map = {p.findtext("Name"): p for p in c_params.findall("Parameter")} if c_params is not None else {}
        for p in eo.findall("./Parameters/Parameter"):
            pname = p.findtext("Name")
            val = p.find("Value")
            if val is None or pname not in c_map:
                continue
            target_p = c_map[pname]
            for old_v in list(target_p.findall("Value")):
                target_p.remove(old_v)
            target_p.append(copy.deepcopy(val))
        idx = list(eos).index(eo)
        eos.remove(eo)
        eos.insert(idx, cloned)


def upgrade_charts(main, tpl_root):
    lvl_pres = main.find("./Presentation/Level/Presentation")
    if lvl_pres is None:
        return
    tpl_tp = tpl_root.find(".//TimePlot")
    tpl_hg = tpl_root.find(".//Histogram")
    tpl_bc = tpl_root.find(".//BarChart")

    for tp in list(lvl_pres.findall("TimePlot")):
        if tpl_tp is None:
            continue
        nt = copy.deepcopy(tpl_tp)
        set_child_text(nt, "Name", tp.findtext("Name"))
        set_child_text(nt, "X", tp.findtext("X") or "1100")
        set_child_text(nt, "Y", tp.findtext("Y") or "100")
        set_child_text(nt, "Width", tp.findtext("Width") or "400")
        set_child_text(nt, "Height", tp.findtext("Height") or "250")
        set_child_text(nt, "TimeWindowExpression", tp.findtext("TimeWindow") or "100000")
        set_child_text(nt, "SamplesToKeep", tp.findtext("SamplesToKeep") or "500")
        rc = nt.find("./RecurrenceProperties/RecurrenceCode")
        old_rc = tp.find("./RecurrenceProperties/RecurrenceCode")
        if rc is not None and old_rc is not None:
            set_child_text(rc, "Code", old_rc.findtext("Code") or "1")
            u = rc.find("Unit")
            if u is not None:
                u.text = "MILLISECOND"
        ot = nt.find("./RecurrenceProperties/OccurrenceTime/Unit")
        if ot is not None:
            ot.text = "MILLISECOND"
        tpl_de = copy.deepcopy(nt.find("DatasetExpression"))
        for old_de in list(nt.findall("DatasetExpression")):
            nt.remove(old_de)
        insert_pos = list(nt).index(nt.find("SamplesToKeep"))
        for de in tp.findall("DatasetExpression"):
            nde = copy.deepcopy(tpl_de)
            set_child_text(nde, "Title", de.findtext("Title") or "Series")
            set_child_text(nde, "Expression", "my_dataset")
            set_child_text(nde, "Expression2", de.findtext("Expression") or "0")
            set_child_text(nde, "Expression2Flag", "true")
            nt.insert(insert_pos, nde)
            insert_pos += 1
        lvl_pres.remove(tp)
        lvl_pres.append(nt)

    for hg in list(lvl_pres.findall("Histogram")):
        if tpl_hg is None:
            continue
        nh = copy.deepcopy(tpl_hg)
        set_child_text(nh, "Name", hg.findtext("Name"))
        set_child_text(nh, "X", hg.findtext("X") or "1100")
        set_child_text(nh, "Y", hg.findtext("Y") or "400")
        set_child_text(nh, "Width", hg.findtext("Width") or "400")
        set_child_text(nh, "Height", hg.findtext("Height") or "250")
        tpl_hd = copy.deepcopy(nh.find("HistogramDataExpression"))
        for old_hd in list(nh.findall("HistogramDataExpression")):
            nh.remove(old_hd)
        for hd in hg.findall("HistogramDataExpression"):
            nhd = copy.deepcopy(tpl_hd)
            set_child_text(nhd, "Title", hd.findtext("Title") or "Data")
            set_child_text(nhd, "Expression", hd.findtext("Expression") or "data")
            nh.append(nhd)
        lvl_pres.remove(hg)
        lvl_pres.append(nh)

    for bc in list(lvl_pres.findall("BarChart")):
        if tpl_bc is None:
            continue
        nb = copy.deepcopy(tpl_bc)
        set_child_text(nb, "Name", bc.findtext("Name"))
        set_child_text(nb, "X", bc.findtext("X") or "1100")
        set_child_text(nb, "Y", bc.findtext("Y") or "700")
        set_child_text(nb, "Width", bc.findtext("Width") or "400")
        set_child_text(nb, "Height", bc.findtext("Height") or "250")
        tpl_di = copy.deepcopy(nb.find("DataItem"))
        for old_di in list(nb.findall("DataItem")):
            nb.remove(old_di)
        insert_pos = list(nb).index(nb.find("ScaleFromExpression"))
        for di in bc.findall("DataItem"):
            ndi = copy.deepcopy(tpl_di)
            set_child_text(ndi, "Title", di.findtext("Title") or "Item")
            set_child_text(ndi, "Expression", di.findtext("Expression") or "0")
            nb.insert(insert_pos, ndi)
            insert_pos += 1
        lvl_pres.remove(bc)
        lvl_pres.append(nb)

    for va in list(lvl_pres.findall("ViewArea")):
        lvl_pres.remove(va)


def upgrade_outputs_sd_and_oval(root, tpl_root):
    main = root.find(".//ActiveObjectClasses/ActiveObjectClass[Name='Main']")
    tpl_main = tpl_root.find(".//ActiveObjectClasses/ActiveObjectClass[Name='Main']")
    tpl_out = tpl_main.find("./Outputs/Output") if tpl_main is not None else None
    ad = main.find("AnalysisData")
    if ad is not None and tpl_out is not None:
        outputs_el = main.find("Outputs")
        if outputs_el is None:
            outputs_el = ET.SubElement(main, "Outputs")
        for old_o in list(ad.findall("Output")):
            no = copy.deepcopy(tpl_out)
            set_child_text(no, "Name", old_o.findtext("Name"))
            set_child_text(no, "X", old_o.findtext("X") or "900")
            set_child_text(no, "Y", old_o.findtext("Y") or "200")
            set_child_text(no, "ComputationMoment", "ON_SIMULATION_END")
            set_child_text(no, "Value", old_o.findtext("Value") or "0")
            outputs_el.append(no)
            ad.remove(old_o)

    tpl_oval = tpl_main.find("./Presentation/Level/Presentation/Oval") if tpl_main is not None else None
    coil = root.find(".//ActiveObjectClasses/ActiveObjectClass[Name='coil']")
    if coil is not None and tpl_oval is not None:
        c_pres = coil.find("./Presentation/Level/Presentation")
        if c_pres is not None:
            for old_ov in list(c_pres.findall("Oval")):
                nov = copy.deepcopy(tpl_oval)
                set_child_text(nov, "Name", old_ov.findtext("Name") or "oval")
                set_child_text(nov, "X", old_ov.findtext("X") or "0")
                set_child_text(nov, "Y", old_ov.findtext("Y") or "0")
                set_child_text(nov, "RadiusX", old_ov.findtext("RadiusX") or "10")
                set_child_text(nov, "RadiusY", old_ov.findtext("RadiusY") or "10")
                set_child_text(nov, "FillColor", old_ov.findtext("FillColor") or "-65536")
                c_pres.remove(old_ov)
                c_pres.append(nov)

    ref = root.find(".//ActiveObjectClasses/ActiveObjectClass[Name='Refurbishing']")
    if ref is not None and tpl_main is not None:
        tpl_stock = tpl_main.find("./Variables/Variable[@Class='StockVariable']")
        tpl_flow = tpl_main.find("./Variables/Variable[@Class='Flow']")
        tpl_aux = tpl_main.find("./Variables/Variable[@Class='AuxVariable']")
        tpl_link = tpl_main.find("./Dependences/Link")
        vars_el = ref.find("Variables")
        if vars_el is not None:
            for v in list(vars_el.findall("Variable")):
                cls = v.attrib.get("Class")
                if cls == "StockVariable" and tpl_stock is not None:
                    nv = copy.deepcopy(tpl_stock)
                    set_child_text(nv, "Id", v.findtext("Id"))
                    set_child_text(nv, "Name", v.findtext("Name"))
                    set_child_text(nv, "X", v.findtext("X") or "200")
                    set_child_text(nv, "Y", v.findtext("Y") or "200")
                    set_child_text(nv.find("Properties"), "InitialValue", v.findtext("./Properties/InitialValue") or "0")
                    idx = list(vars_el).index(v)
                    vars_el.remove(v)
                    vars_el.insert(idx, nv)
                elif cls == "Flow" and tpl_flow is not None:
                    nv = copy.deepcopy(tpl_flow)
                    set_child_text(nv, "Id", v.findtext("Id"))
                    set_child_text(nv, "Name", v.findtext("Name"))
                    set_child_text(nv, "X", v.findtext("X") or "350")
                    set_child_text(nv, "Y", v.findtext("Y") or "200")
                    old_p = v.find("Properties")
                    new_p = nv.find("Properties")
                    if old_p is not None:
                        for k in ("SourceId", "TargetId"):
                            if k in old_p.attrib:
                                new_p.attrib[k] = old_p.attrib[k]
                    set_child_text(new_p, "Formula", v.findtext("./Properties/Formula") or "0")
                    idx = list(vars_el).index(v)
                    vars_el.remove(v)
                    vars_el.insert(idx, nv)
                elif cls == "AuxVariable" and tpl_aux is not None:
                    nv = copy.deepcopy(tpl_aux)
                    set_child_text(nv, "Id", v.findtext("Id"))
                    set_child_text(nv, "Name", v.findtext("Name"))
                    set_child_text(nv, "X", v.findtext("X") or "350")
                    set_child_text(nv, "Y", v.findtext("Y") or "320")
                    set_child_text(nv.find("Properties"), "Formula", v.findtext("./Properties/Formula") or "0")
                    idx = list(vars_el).index(v)
                    vars_el.remove(v)
                    vars_el.insert(idx, nv)
        deps = ref.find("Dependences")
        if deps is not None and tpl_link is not None:
            for i, old_l in enumerate(list(deps.findall("Link"))):
                nl = copy.deepcopy(tpl_link)
                for k in ("SourceId", "TargetId"):
                    if k in old_l.attrib:
                        nl.attrib[k] = old_l.attrib[k]
                set_child_text(nl, "Name", f"link{i + 1}")
                idx = list(deps).index(old_l)
                deps.remove(old_l)
                deps.insert(idx, nl)


def upgrade_experiments(root, tpl_root):
    exps = root.find(".//Model/Experiments")
    if exps is None:
        return
    main = root.find(".//ActiveObjectClasses/ActiveObjectClass[Name='Main']")
    main_params = []
    if main is not None:
        for v in main.findall("./Variables/Variable[@Class='Parameter']"):
            main_params.append((v.findtext("Name"), v.findtext("Id")))

    tpl_opt = tpl_root.find(".//OptimizationExperiment")
    old_opt = exps.find("OptimizationExperiment")
    if old_opt is not None and tpl_opt is not None:
        nopt = copy.deepcopy(tpl_opt)
        nopt.attrib["ActiveObjectClassId"] = old_opt.attrib.get("ActiveObjectClassId", "1795189862127")
        set_child_text(nopt, "Name", old_opt.findtext("Name") or "OptTotalProduction")
        set_child_text(nopt, "ObjectiveFunctionCode", old_opt.findtext("ObjectiveFunctionCode") or "root.totalProduction()")
        set_child_text(nopt, "Objective", "MAXIMIZE")
        for p in list(nopt.findall("Parameter")):
            nopt.remove(p)
        obj_idx = list(nopt).index(nopt.find("ObjectiveFunctionCode"))
        design_cfg = {
            "inputRate": ("0.5", "10", "0.5"),
            "cranesNumber": ("10", "20", "1"),
        }
        for pname, pid in main_params:
            pel = ET.Element("Parameter")
            set_child_text(pel, "Id", pid)
            if pname in design_cfg:
                mn, mx, st = design_cfg[pname]
                set_child_text(pel, "Type", "DISCRETE")
                for tag, val in (("Min", mn), ("Max", mx), ("Step", st)):
                    box = ET.SubElement(pel, tag, {"Class": "CodeValue"})
                    set_child_text(box, "Code", val)
            else:
                set_child_text(pel, "Type", "FIXED")
            nopt.insert(obj_idx, pel)
            obj_idx += 1
        rep_el = nopt.find("ReplicationsProperties")
        req_idx = list(nopt).index(rep_el) if rep_el is not None else len(list(nopt))
        req = ET.Element("Requirement")
        set_child_text(req, "Enabled", "true")
        set_child_text(req, "Expression", "root.totalProduction()")
        set_child_text(req, "Type", "GREATER_OR_EQUAL")
        set_child_text(req, "Bound", "2000.0")
        nopt.insert(req_idx, req)
        pp_title = nopt.find("./PresentationProperties/Title")
        if pp_title is not None:
            pp_title.text = "PMS_Steel_Mfg_Group8 : OptTotalProduction"
        mtp = nopt.find("ModelTimeProperties")
        if mtp is not None:
            set_child_text(mtp, "StopOption", "Stop at specified time")
            set_child_text(mtp, "InitialTime", "0.0")
            set_child_text(mtp, "FinalTime", "100000.0")
            set_child_text(mtp, "StopAfterIterationCount", "true")
            set_child_text(mtp, "IterationCount", "100")
            set_child_text(mtp, "AutomaticStop", "false")
        exps.remove(old_opt)
        exps.append(nopt)

    tpl_sim = exps.find("SimulationExperiment[Name='Simulation']")
    if tpl_sim is not None:
        sim_params = tpl_sim.find("Parameters")
        if sim_params is not None:
            existing = {p.findtext("ParameterName") for p in sim_params.findall("Parameter")}
            for pname, _ in main_params:
                if pname not in existing:
                    sp = ET.SubElement(sim_params, "Parameter")
                    set_child_text(sp, "ParameterName", pname)
    sim_ref = exps.find("SimulationExperiment[Name='SimRefurbishing']")
    if tpl_sim is not None and sim_ref is not None:
        nsim = copy.deepcopy(tpl_sim)
        set_child_text(nsim, "Name", "SimRefurbishing")
        mtp = nsim.find("ModelTimeProperties")
        if mtp is not None:
            set_child_text(mtp, "StopOption", "Stop at specified time")
            set_child_text(mtp, "FinalTime", "100.0")
        exps.remove(sim_ref)
        exps.append(nsim)


def link_generic_substitutes(root):
    gp_by_cls = {}
    for aoc in root.findall(".//ActiveObjectClasses/ActiveObjectClass"):
        gp = aoc.find("GenericParameter")
        if gp is not None and gp.findtext("Name"):
            gp_by_cls[aoc.findtext("Name")] = gp.findtext("Name")
    pkg = root.findtext(".//Model/JavaPackageName")
    for tag in ("EntityEmbeddedObject", "EmbeddedObject"):
        for eeo in root.iter(tag):
            cls = eeo.findtext("./ActiveObjectClass/ClassName")
            if eeo.findtext("./ActiveObjectClass/PackageName") != pkg or cls not in gp_by_cls:
                continue
            gps = eeo.find("GenericParameterSubstitute")
            if gps is None:
                aoc_el = eeo.find("ActiveObjectClass")
                idx = list(eeo).index(aoc_el) + 1
                gps = ET.Element("GenericParameterSubstitute")
                eeo.insert(idx, gps)
            if len(gps) > 0:
                continue
            ref = ET.SubElement(gps, "GenericParameterSubstituteReference")
            ET.SubElement(ref, "PackageName").text = pkg
            ET.SubElement(ref, "ClassName").text = cls
            ET.SubElement(ref, "ItemName").text = gp_by_cls[cls]


def rebuild_rectangle_nodes(root):
    tpl = root.find(".//RectangleNode[Name='NodeInputToEAF']")
    if tpl is None:
        return
    next_id = [1796009000001]

    def new_id():
        next_id[0] += 1
        return str(next_id[0])

    for rn in root.findall(".//RectangleNode"):
        if rn.find("AttractorsCount") is None:
            continue
        count = int(rn.findtext("AttractorsCount") or "0")
        name = rn.findtext("Name")
        x0 = int(float(rn.findtext("X") or "0"))
        y0 = int(float(rn.findtext("Y") or "0"))
        w = int(float(rn.findtext("Width") or "40"))
        h = int(float(rn.findtext("Height") or "40"))
        fresh = copy.deepcopy(tpl)
        for tag in ("Id", "Name", "X", "Y", "Width", "Height"):
            fresh.find(tag).text = rn.findtext(tag)
        old_eo = rn.find("EmbeddedObject")
        tpl_eo = fresh.find("EmbeddedObject")
        if old_eo is not None and tpl_eo is not None:
            idx = list(fresh).index(tpl_eo)
            fresh.remove(tpl_eo)
            fresh.insert(idx, old_eo)
        slope_id = fresh.find("./Slope/Id")
        if slope_id is not None:
            slope_id.text = new_id()
        pres = fresh.find("Presentation")
        att_tpl = copy.deepcopy(pres.find("Attractor"))
        for a in list(pres):
            pres.remove(a)
        cols = max(1, min(count, 6))
        rows = max(1, -(-count // cols))
        for i in range(count):
            a = copy.deepcopy(att_tpl)
            a.find("Id").text = new_id()
            a.find("Name").text = "attr" + name + str(i + 1)
            a.find("X").text = str(x0 + int((i % cols + 0.5) * w / cols))
            a.find("Y").text = str(y0 + int((i // cols + 0.5) * h / rows))
            pres.append(a)
        parent = next(p for p in root.iter() if rn in list(p))
        idx = list(parent).index(rn)
        parent.remove(rn)
        parent.insert(idx, fresh)


def normalize_anylogic_8910_schema(root):
    model = root.find(".//Model")
    libs = {r.findtext("LibraryName") for r in model.findall("RequiredLibraryReference")}
    if "com.anylogic.libraries.modules.rack_system_module" not in libs:
        ref = ET.SubElement(model, "RequiredLibraryReference")
        set_child_text(ref, "LibraryName", "com.anylogic.libraries.modules.rack_system_module")
        set_child_text(ref, "VersionMajor", "1")
        set_child_text(ref, "VersionMinor", "0")
        set_child_text(ref, "VersionBuild", "0")

    main = root.find(".//ActiveObjectClasses/ActiveObjectClass[Name='Main']")
    if os.path.isfile(TEMPLATE_ALP):
        tpl_root = ET.parse(TEMPLATE_ALP).getroot()
        upgrade_conveyors_and_storage(main, tpl_root)
        upgrade_embedded_objects(main, tpl_root)
        upgrade_charts(main, tpl_root)
        upgrade_outputs_sd_and_oval(root, tpl_root)
        upgrade_experiments(root, tpl_root)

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
    ref_lvl = ref_crane.find("./Presentation/Level") if ref_crane is not None else None
    for aoc in root.findall(".//ActiveObjectClasses/ActiveObjectClass"):
        gp = aoc.find("GenericParameter")
        if ref_gp is not None and gp is not None and gp.find("Id") is None:
            idx = list(aoc).index(gp)
            aoc.remove(gp)
            new_gp = copy.deepcopy(ref_gp)
            new_gp.find("Id").text = aoc.findtext("Id") + "1"
            new_gp.find("Name").text = new_gp.findtext("Id")
            aoc.insert(idx, new_gp)
        ap = aoc.find("AgentProperties")
        if ref_ap is not None and ap is not None and len(list(ap)) == 0:
            idx = list(aoc).index(ap)
            aoc.remove(ap)
            aoc.insert(idx, copy.deepcopy(ref_ap))
        if ref_crane is not None:
            for tag in ("EnvironmentResourceRef", "EnvironmentType", "EnvironmentRotationX", "EnvironmentRotationY", "EnvironmentRotationZ", "EnvironmentIntensity"):
                if aoc.find(tag) is None and ref_crane.find(tag) is not None:
                    ap_idx = list(aoc).index(aoc.find("AgentProperties"))
                    aoc.insert(ap_idx, copy.deepcopy(ref_crane.find(tag)))
            for tag in ("EnvironmentProperties", "DatasetsCreationProperties", "ScaleRuler"):
                if aoc.find(tag) is None and ref_crane.find(tag) is not None:
                    aoc.append(copy.deepcopy(ref_crane.find(tag)))
            lvl = aoc.find("./Presentation/Level")
            if lvl is not None and ref_lvl is not None and lvl.find("DrawMode") is None:
                nlvl = copy.deepcopy(ref_lvl)
                set_child_text(nlvl, "Id", lvl.findtext("Id"))
                set_child_text(nlvl, "Name", lvl.findtext("Name") or "level")
                npres = nlvl.find("Presentation")
                npres.clear()
                old_pres = lvl.find("Presentation")
                if old_pres is not None:
                    for ch in list(old_pres):
                        npres.append(ch)
                pres_parent = aoc.find("Presentation")
                pres_parent.remove(lvl)
                pres_parent.append(nlvl)
                lvl = nlvl
            if aoc.find("CurrentLevel") is None and lvl is not None and lvl.findtext("Id"):
                ET.SubElement(aoc, "CurrentLevel").text = lvl.findtext("Id")
        for empty_tag in ("AnalysisData", "Functions", "Connectors", "EmbeddedObjects", "StatechartElements", "Outputs", "Dependences"):
            cont = aoc.find(empty_tag)
            if cont is not None and len(list(cont)) == 0:
                aoc.remove(cont)

    for pv in root.findall(".//Variable[@Class='PlainVariable']"):
        props = pv.find("Properties")
        iv = props.find("InitialValue") if props is not None else None
        if iv is not None and iv.attrib.get("Class") != "CodeValue":
            code_txt = iv.text or '""'
            iv.text = None
            iv.attrib["Class"] = "CodeValue"
            set_child_text(iv, "Code", code_txt)

    link_generic_substitutes(root)
    rebuild_rectangle_nodes(root)

    for t in root.findall(".//Text"):
        if t.text is None and (t.find("Text") is not None) and (t.find("Text").text is None):
            t.find("Text").text = "Mean: 0 ms"

    for sc in root.findall(".//StatechartElement"):
        cls = sc.attrib.get("Class")
        if cls == "EntryPoint":
            tgt_el = sc.find("Target")
            tgt = tgt_el.text if tgt_el is not None else None
            if tgt_el is not None:
                sc.remove(tgt_el)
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
            src_el = sc.find("Source")
            tgt_el = sc.find("Target")
            src = src_el.text if src_el is not None else None
            tgt = tgt_el.text if tgt_el is not None else None
            if src_el is not None:
                sc.remove(src_el)
            if tgt_el is not None:
                sc.remove(tgt_el)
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
                msg_el = props.find("Message")
                msg = msg_el.text if msg_el is not None else None
                for rem_tag in ("TriggerType", "MessageMode", "Message"):
                    rem = props.find(rem_tag)
                    if rem is not None:
                        props.remove(rem)
                if props.find("Timeout") is None:
                    to = ET.SubElement(props, "Timeout", {"Class": "CodeUnitValue"})
                    set_child_text(to, "Code", "1")
                    u = ET.SubElement(to, "Unit", {"Class": "TimeUnits"})
                    u.text = "MILLISECOND"
                if props.find("Condition") is None:
                    ET.SubElement(props, "Condition").text = "true"
                if props.find("Rate") is None:
                    rt = ET.SubElement(props, "Rate", {"Class": "CodeUnitValue"})
                    set_child_text(rt, "Code", "1")
                    u = ET.SubElement(rt, "Unit", {"Class": "RateUnits"})
                    u.text = "PER_SECOND"
                set_child_text(props, "MessageType", "String")
                if props.find("DefaultTransition") is None:
                    ET.SubElement(props, "DefaultTransition").text = "true"
                if props.find("FilterType") is None:
                    ET.SubElement(props, "FilterType").text = "equalsTo"
                if msg and props.find("EqualsExpression") is None:
                    ET.SubElement(props, "EqualsExpression").text = msg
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
        if path.find("LimitNumberOfTransporters") is None:
            ET.SubElement(path, "LimitNumberOfTransporters").text = "false"
            ET.SubElement(path, "LimitNumberOfTransportersValue").text = "10"

    for pn in root.findall(".//PointNode"):
        if pn.find("SpeedLimit") is None:
            ET.SubElement(pn, "SpeedLimit").text = "false"
            slv = ET.SubElement(pn, "SpeedLimitValue", {"Class": "UnitValue"})
            ET.SubElement(slv, "Value", {"Class": "Double"}).text = "10"
            ET.SubElement(slv, "Unit", {"Class": "SpeedUnits"}).text = "MPS"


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
