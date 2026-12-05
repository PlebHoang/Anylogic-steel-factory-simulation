import xml.etree.ElementTree as ET
from orchestration.xml_helpers import (
    IdGen,
    add_agent_class,
    add_connector,
    add_embedded_object,
    add_parameter,
    add_sd_aux,
    add_sd_flow,
    add_sd_link,
    add_sd_stock,
    add_time_plot,
    ensure_child,
    find_aoc,
    find_embedded,
    get_main_level_pres,
    set_param_code,
    set_param_unit,
    sub,
)

PKG_PML = "com.anylogic.libraries.processmodeling"


def _add_opt_param(params_el, name, ptype, min_val=None, max_val=None, step_val=None):
    p = sub(params_el, "Parameter")
    sub(p, "ParameterName", name)
    sub(p, "Type", ptype)
    if min_val is not None:
        mn = sub(p, "Min", attrib={"Class": "CodeValue"})
        sub(mn, "Code", min_val)
        mx = sub(p, "Max", attrib={"Class": "CodeValue"})
        sub(mx, "Code", max_val)
        st = sub(p, "Step", attrib={"Class": "CodeValue"})
        sub(st, "Code", step_val)
    return p


def _add_experiment_title(pres_el, id_gen, title_text):
    t = sub(pres_el, "Text")
    sub(t, "Id", id_gen.next())
    sub(t, "Name", "text")
    sub(t, "X", 50)
    sub(t, "Y", 30)
    lbl = sub(t, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(t, "PublicFlag", "true")
    sub(t, "PresentationFlag", "true")
    sub(t, "ShowLabel", "false")
    sub(t, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(t, "EmbeddedIcon", "false")
    sub(t, "Z", 0)
    sub(t, "Rotation", "0.0")
    sub(t, "Color", "-12490271")
    sub(t, "Text", title_text)
    font = sub(t, "Font")
    sub(font, "Name", "SansSerif")
    sub(font, "Size", 24)
    sub(font, "Style", 0)
    sub(t, "Alignment", "LEFT")
    return t


def _apply_task4(root, contract, id_gen):
    experiments = ensure_child(root.find(".//Model"), "Experiments")
    main_id = contract["main_class_id"]
    opt = sub(experiments, "OptimizationExperiment", attrib={"ActiveObjectClassId": main_id})
    sub(opt, "Id", id_gen.next())
    sub(opt, "Name", "OptTotalProduction")
    sub(opt, "CommandLineArguments", "")
    sub(opt, "MaximumMemory", "512")
    sub(opt, "RandomNumberGenerationType", "fixedSeed")
    sub(opt, "CustomGeneratorCode", "new Random()")
    sub(opt, "SeedValue", "1")
    sub(opt, "SelectionModeForSimultaneousEvents", "LIFO")
    sub(opt, "VmArgs", "")
    sub(opt, "LoadRootFromSnapshot", "false")
    sub(opt, "Variables")
    pres = sub(opt, "Presentation")
    _add_experiment_title(pres, id_gen, f"{contract['model_name']} : OptTotalProduction")
    sub(opt, "ObjectiveFunctionCode", "root.totalProduction()")
    sub(opt, "Maximize", "true")
    sub(opt, "AutomaticStop", "false")
    sub(opt, "MaximumIterations", "100")
    sub(opt, "AllowParallelEvaluations", "true")
    params_el = sub(opt, "Parameters")
    for pname in contract["required_main_parameters"]:
        if pname == "inputRate":
            _add_opt_param(params_el, pname, "DISCRETE", "0.5", "10", "0.5")
        elif pname == "cranesNumber":
            _add_opt_param(params_el, pname, "DISCRETE", "10", "20", "1")
        else:
            _add_opt_param(params_el, pname, "FIXED")
    reqs = sub(opt, "Requirements")
    req = sub(reqs, "Requirement")
    sub(req, "Enabled", "true")
    sub(req, "Expression", "root.totalProduction()")
    sub(req, "Type", "GREATER_OR_EQUAL")
    sub(req, "Bound", "2000")
    pp = sub(opt, "PresentationProperties")
    sub(pp, "EnableZoomAndPanning", "true")
    sub(pp, "Title", f"{contract['model_name']} : OptTotalProduction")
    sub(pp, "EnableDeveloperPanel", "true")
    sub(pp, "ShowDeveloperPanelOnStart", "false")
    mtp = sub(opt, "ModelTimeProperties")
    sub(mtp, "StopOption", "Stop at specified time")
    sub(mtp, "InitialDate", "1795132800000")
    sub(mtp, "InitialTime", "0.0")
    sub(mtp, "FinalDate", "1795232800000")
    sub(mtp, "FinalTime", "100000.0")
    rp = sub(opt, "ReplicationsProperties")
    sub(rp, "UseReplication", "false")
    sub(opt, "BypassInitialScreen", "true")


def _apply_task5a(main_aoc, contract, id_gen):
    for var in main_aoc.findall("./Variables/Variable"):
        if var.findtext("Name") == "cranesNumber":
            code_el = var.find("./Properties/DefaultValue/Code")
            if code_el is not None:
                code_el.text = "15"
    cranes = find_embedded(main_aoc, "Cranes")
    set_param_code(cranes, "enableFailuresRepairs", "true")
    set_param_unit(cranes, "initialTimeToFailure", "exponential(1.0/6)", "MINUTE", "TimeUnits")
    set_param_unit(cranes, "timeBetweenFailures", "exponential(1.0/6)", "MINUTE", "TimeUnits")
    set_param_unit(cranes, "repairTime", "2", "MINUTE", "TimeUnits")
    add_embedded_object(
        main_aoc,
        id_gen,
        "MaintenanceOrder",
        PKG_PML,
        "Source",
        40,
        1180,
        params={"arrivalType": "self.INTERARRIVAL_TIME"},
        unit_params={"interarrivalTime": ("5", "MINUTE", "TimeUnits")},
    )
    add_embedded_object(
        main_aoc,
        id_gen,
        "SeizeForMaint",
        PKG_PML,
        "Seize",
        160,
        1180,
        params={
            "seizeFromOnePool": "true",
            "resourcePool": "Cranes",
            "resourceQuantity": "2",
            "maximumCapacity": "true",
            "priority": "100",
            "sendResources": "false",
        },
    )
    add_embedded_object(
        main_aoc,
        id_gen,
        "Maintenance",
        PKG_PML,
        "Delay",
        280,
        1180,
        params={"maximumCapacity": "true"},
        unit_params={"delayTime": ("2", "MINUTE", "TimeUnits")},
    )
    add_embedded_object(main_aoc, id_gen, "ReleaseMaint", PKG_PML, "Release", 400, 1180)
    add_embedded_object(main_aoc, id_gen, "MaintDone", PKG_PML, "Sink", 520, 1180)
    pkg_model = contract["java_package"]
    links = [
        ("connMaint1", "MaintenanceOrder", "Source", "SeizeForMaint", "Seize"),
        ("connMaint2", "SeizeForMaint", "Seize", "Maintenance", "Delay"),
        ("connMaint3", "Maintenance", "Delay", "ReleaseMaint", "Release"),
        ("connMaint4", "ReleaseMaint", "Release", "MaintDone", "Sink"),
    ]
    for cname, src_obj, src_cls, dst_obj, dst_cls in links:
        add_connector(
            main_aoc,
            id_gen,
            cname,
            pkg_model,
            src_obj,
            PKG_PML,
            src_cls,
            "out",
            dst_obj,
            PKG_PML,
            dst_cls,
            "in",
        )


def _apply_task5b(root, main_aoc, contract, id_gen):
    ref_aoc = add_agent_class(root, id_gen, "Refurbishing")
    p_init = add_parameter(ref_aoc, id_gen, "InitialBadSlabs", "double", "10000", 60, 80)
    p_prod = add_parameter(ref_aoc, id_gen, "RefurbProductivity", "double", "0.01", 60, 140)
    p_learn = add_parameter(ref_aoc, id_gen, "RefurbLearnFactor", "double", "0.15", 60, 200)
    id_init = p_init.findtext("Id")
    id_prod = p_prod.findtext("Id")
    id_learn = p_learn.findtext("Id")
    id_bad = add_sd_stock(ref_aoc, id_gen, "BadSlabs", "InitialBadSlabs", 220, 140)
    id_refurb = add_sd_stock(ref_aoc, id_gen, "RefurbishedSlabs", "0", 440, 140)
    id_rate = add_sd_flow(
        ref_aoc,
        id_gen,
        "refurbishingRate",
        "ManualRefurbishing + AutoRefurbishing",
        330,
        140,
        id_bad,
        id_refurb,
    )
    id_total = add_sd_aux(
        ref_aoc,
        id_gen,
        "TotalBadSlabs",
        "InitialBadSlabs + get_Main().output_slab",
        220,
        60,
    )
    id_manual = add_sd_aux(
        ref_aoc,
        id_gen,
        "ManualRefurbishing",
        "RefurbProductivity * BadSlabs",
        220,
        240,
    )
    id_auto = add_sd_aux(
        ref_aoc,
        id_gen,
        "AutoRefurbishing",
        "RefurbLearnFactor * RefurbishedSlabs * BadSlabs / TotalBadSlabs",
        400,
        240,
    )
    sd_links = [
        (id_init, id_total),
        (id_prod, id_manual),
        (id_bad, id_manual),
        (id_learn, id_auto),
        (id_refurb, id_auto),
        (id_bad, id_auto),
        (id_total, id_auto),
        (id_manual, id_rate),
        (id_auto, id_rate),
    ]
    for src_id, dst_id in sd_links:
        add_sd_link(ref_aoc, id_gen, src_id, dst_id)
    add_embedded_object(
        main_aoc,
        id_gen,
        "refurbishing",
        contract["java_package"],
        "Refurbishing",
        40,
        1260,
    )
    level_pres = get_main_level_pres(main_aoc)
    add_time_plot(
        level_pres,
        id_gen,
        "plotRefurbishing",
        1450,
        850,
        400,
        250,
        "100",
        [
            ("Bad slabs", "refurbishing.BadSlabs", "-65536"),
            ("Refurbished slabs", "refurbishing.RefurbishedSlabs", "-16744448"),
        ],
        recurrence="0.1",
        samples=1000,
    )
    experiments = ensure_child(root.find(".//Model"), "Experiments")
    sim = sub(
        experiments,
        "SimulationExperiment",
        attrib={"ActiveObjectClassId": contract["main_class_id"]},
    )
    sub(sim, "Id", id_gen.next())
    sub(sim, "Name", "SimRefurbishing")
    sub(sim, "CommandLineArguments", "")
    sub(sim, "MaximumMemory", "512")
    sub(sim, "RandomNumberGenerationType", "fixedSeed")
    sub(sim, "CustomGeneratorCode", "new Random()")
    sub(sim, "SeedValue", "1")
    sub(sim, "SelectionModeForSimultaneousEvents", "LIFO")
    sub(sim, "VmArgs", "")
    sub(sim, "LoadRootFromSnapshot", "false")
    pres = sub(sim, "Presentation")
    _add_experiment_title(pres, id_gen, f"{contract['model_name']} : SimRefurbishing")
    params_el = sub(sim, "Parameters")
    for pname in contract["required_main_parameters"]:
        p = sub(params_el, "Parameter")
        sub(p, "ParameterName", pname)
    pp = sub(sim, "PresentationProperties")
    sub(pp, "EnableZoomAndPanning", "true")
    sub(pp, "ExecutionMode", "realTimeScaled")
    sub(pp, "Title", f"{contract['model_name']} : SimRefurbishing")
    sub(pp, "EnableDeveloperPanel", "true")
    sub(pp, "ShowDeveloperPanelOnStart", "false")
    sub(pp, "RealTimeScale", "1.0")
    mtp = sub(sim, "ModelTimeProperties")
    sub(mtp, "StopOption", "Stop at specified time")
    sub(mtp, "InitialDate", "1795132800000")
    sub(mtp, "InitialTime", "0.0")
    sub(mtp, "FinalDate", "1795132900000")
    sub(mtp, "FinalTime", "100.0")
    sub(sim, "BypassInitialScreen", "true")


def apply(root, contract):
    id_gen = IdGen(1796006000001, 1796006099999)
    main_aoc = find_aoc(root, "Main")
    _apply_task4(root, contract, id_gen)
    _apply_task5a(main_aoc, contract, id_gen)
    _apply_task5b(root, main_aoc, contract, id_gen)
