from orchestration.xml_helpers import (
    IdGen,
    add_bar_chart,
    add_connector,
    add_embedded_object,
    add_function,
    add_histogram,
    add_message_transition,
    add_output,
    add_plain_variable,
    add_state,
    add_statechart_entry,
    add_text,
    add_time_plot,
    add_view_area,
    find_aoc,
    find_embedded,
    get_main_level_pres,
    set_param_code,
)

COLOR_ARGB = {
    "red": "-65536",
    "darkOrange": "-29696",
    "steelBlue": "-12156236",
    "mediumOrchid": "-4565549",
    "gold": "-10496",
    "forestGreen": "-14513374",
    "darkGray": "-12566464",
}

AREA_LABELS = [
    ("labelEAF", "EAF", 35, 195),
    ("labelLadleFurnace", "Ladle Furnace", 95, 195),
    ("labelRHPlant", "RH Plant", 160, 195),
    ("labelCSP", "CSP", 235, 195),
    ("labelHotMill", "Hot Mill", 330, 195),
    ("labelYard", "Yard", 460, 195),
    ("labelPLTCM", "PLTCM", 560, 195),
    ("labelSL", "SL", 650, 195),
    ("labelBAF", "BAF", 720, 195),
    ("labelSPM", "SPM", 790, 195),
    ("labelCAL", "CAL", 860, 195),
    ("labelShipping", "Shipping", 920, 195),
]


def _append_hook(eo, param_name, statement):
    for p in eo.findall("./Parameters/Parameter"):
        if p.findtext("Name") == param_name:
            code_el = p.find("./Value/Code")
            if code_el is not None and code_el.text and code_el.text.strip():
                existing = code_el.text.strip()
                if statement in existing:
                    return
                set_param_code(eo, param_name, f"{existing}\n{statement}")
                return
    set_param_code(eo, param_name, statement)


def _extract_ref(conn, side, default_ref):
    eo_ref = conn.find(f"./{side}EmbeddedObjectReference")
    ci_ref = conn.find(f"./{side}ConnectableItemReference")
    if eo_ref is None or ci_ref is None:
        return default_ref
    return (
        ci_ref.findtext("PackageName") or default_ref[0],
        ci_ref.findtext("ClassName") or default_ref[1],
        ci_ref.findtext("ItemName") or default_ref[2],
    )


def _midpoint(main_aoc, name_a, name_b, fallback_x, fallback_y):
    ea = find_embedded(main_aoc, name_a)
    eb = find_embedded(main_aoc, name_b)
    if ea is None or eb is None:
        return fallback_x, fallback_y
    xa = int(float(ea.findtext("X") or fallback_x))
    ya = int(float(ea.findtext("Y") or fallback_y))
    xb = int(float(eb.findtext("X") or fallback_x))
    yb = int(float(eb.findtext("Y") or fallback_y))
    return (xa + xb) // 2, (ya + yb) // 2


def _insert_time_measure(
    main_aoc,
    id_gen,
    model_pkg,
    upstream_name,
    upstream_default,
    downstream_name,
    downstream_default,
    mid_name,
    mid_cls,
    conn1_name,
    conn2_name,
    fallback_xy,
):
    conns_el = main_aoc.find("./Connectors")
    up_ref = upstream_default
    dn_ref = downstream_default
    if conns_el is not None:
        to_remove = []
        for c in conns_el.findall("Connector"):
            src = c.findtext("./SourceEmbeddedObjectReference/ItemName")
            dst = c.findtext("./TargetEmbeddedObjectReference/ItemName")
            if {src, dst} == {upstream_name, downstream_name}:
                if src == upstream_name:
                    up_ref = _extract_ref(c, "Source", upstream_default)
                    dn_ref = _extract_ref(c, "Target", downstream_default)
                else:
                    up_ref = _extract_ref(c, "Target", upstream_default)
                    dn_ref = _extract_ref(c, "Source", downstream_default)
                to_remove.append(c)
        for c in to_remove:
            conns_el.remove(c)
    mx, my = _midpoint(main_aoc, upstream_name, downstream_name, fallback_xy[0], fallback_xy[1])
    params = None
    if mid_cls == "TimeMeasureEnd":
        params = {"startObjects": "{ slabTimeStart1, slabTimeStart2 }"}
    add_embedded_object(
        main_aoc,
        id_gen,
        mid_name,
        "com.anylogic.libraries.processmodeling",
        mid_cls,
        mx,
        my,
        params=params,
    )
    add_connector(
        main_aoc,
        id_gen,
        conn1_name,
        model_pkg,
        upstream_name,
        up_ref[0],
        up_ref[1],
        up_ref[2],
        mid_name,
        "com.anylogic.libraries.processmodeling",
        mid_cls,
        "in",
    )
    add_connector(
        main_aoc,
        id_gen,
        conn2_name,
        model_pkg,
        mid_name,
        "com.anylogic.libraries.processmodeling",
        mid_cls,
        "out",
        downstream_name,
        dn_ref[0],
        dn_ref[1],
        dn_ref[2],
    )


def _apply_task1(main_aoc, id_gen, contract):
    for var in main_aoc.findall("./Variables/Variable"):
        if var.findtext("Name") == "coilsPerLadle":
            code_el = var.find("./Properties/DefaultValue/Code")
            if code_el is not None:
                code_el.text = contract["decisions"]["task1_coilsPerLadle_fix"]
    level_pres = get_main_level_pres(main_aoc)
    for name, text_value, x, y in AREA_LABELS:
        add_text(level_pres, id_gen, name, text_value, x, y, size=14)
    add_view_area(level_pres, id_gen, "viewPlant", "Plant", 20, 120, 960, 465)
    add_view_area(level_pres, id_gen, "viewCharts", "Charts", 1080, 40, 880, 880)


def _apply_task2(main_aoc, id_gen, model_pkg):
    add_function(
        main_aoc,
        id_gen,
        "totalProduction",
        "int",
        "return HR.count() + HRP.count() + CRFH.count() + CRFP.count() + GIGA.count();",
        820,
        620,
    )
    pml = "com.anylogic.libraries.processmodeling"
    mhl = "com.anylogic.libraries.material_handling"
    _insert_time_measure(
        main_aoc,
        id_gen,
        model_pkg,
        "slab_1",
        (pml, "Split", "outCopy"),
        "CSP_Enter1",
        (mhl, "ConveyorEnter", "in"),
        "slabTimeStart1",
        "TimeMeasureStart",
        "connSlabStart1A",
        "connSlabStart1B",
        (730, 830),
    )
    _insert_time_measure(
        main_aoc,
        id_gen,
        model_pkg,
        "slab_2",
        (pml, "Split", "outCopy"),
        "CSP_Enter2",
        (mhl, "ConveyorEnter", "in"),
        "slabTimeStart2",
        "TimeMeasureStart",
        "connSlabStart2A",
        "connSlabStart2B",
        (730, 940),
    )
    _insert_time_measure(
        main_aoc,
        id_gen,
        model_pkg,
        "CSP_Exit1",
        (mhl, "ConveyorExit", "out"),
        "coil_1",
        (pml, "Split", "in"),
        "slabTimeEnd1",
        "TimeMeasureEnd",
        "connSlabEnd1A",
        "connSlabEnd1B",
        (1030, 830),
    )
    _insert_time_measure(
        main_aoc,
        id_gen,
        model_pkg,
        "CSP_Exit2",
        (mhl, "ConveyorExit", "out"),
        "coil_2",
        (pml, "Split", "in"),
        "slabTimeEnd2",
        "TimeMeasureEnd",
        "connSlabEnd2A",
        "connSlabEnd2B",
        (1030, 940),
    )
    add_output(main_aoc, id_gen, "output_slab", "LadleToSlab.count()", 760, 640)
    _append_hook(find_embedded(main_aoc, "LadleToSlab"), "onEnter", "update_output_slab();")
    add_output(main_aoc, id_gen, "output_coil", "SlabToCoil.count()", 1100, 640)
    _append_hook(find_embedded(main_aoc, "SlabToCoil"), "onEnter", "update_output_coil();")
    level_pres = get_main_level_pres(main_aoc)
    add_time_plot(
        level_pres,
        id_gen,
        "plotTotalProduction",
        1100,
        50,
        400,
        250,
        100000,
        [("Total production", "totalProduction()", COLOR_ARGB["steelBlue"])],
    )
    add_histogram(
        level_pres,
        id_gen,
        "histSlabTime",
        1530,
        50,
        400,
        250,
        [
            ("Slab time, line 1 (ms)", "slabTimeEnd1.distribution", COLOR_ARGB["darkOrange"]),
            ("Slab time, line 2 (ms)", "slabTimeEnd2.distribution", COLOR_ARGB["steelBlue"]),
        ],
    )
    add_text(
        level_pres,
        id_gen,
        "textSlabMean",
        '"Mean: " + format(slabTimeEnd1.distribution.mean()) + " ms"',
        1530,
        310,
        size=14,
        dynamic=True,
    )
    add_time_plot(
        level_pres,
        id_gen,
        "plotSlabsProduced",
        1100,
        350,
        400,
        250,
        100000,
        [("Slabs produced", "output_slab", COLOR_ARGB["forestGreen"])],
    )
    add_time_plot(
        level_pres,
        id_gen,
        "plotCoilsProduced",
        1530,
        350,
        400,
        250,
        100000,
        [("Coils produced", "output_coil", COLOR_ARGB["mediumOrchid"])],
    )
    add_bar_chart(
        level_pres,
        id_gen,
        "barProducts",
        1100,
        640,
        400,
        250,
        [
            ("HR", "HR.count()", COLOR_ARGB["darkOrange"]),
            ("HRP", "HRP.count()", COLOR_ARGB["mediumOrchid"]),
            ("CRFH", "CRFH.count()", COLOR_ARGB["steelBlue"]),
            ("CRFP", "CRFP.count()", COLOR_ARGB["forestGreen"]),
            ("GIGA", "GIGA.count()", COLOR_ARGB["darkGray"]),
        ],
    )
    add_time_plot(
        level_pres,
        id_gen,
        "plotCraneUtil",
        1530,
        640,
        400,
        250,
        100000,
        [("Crane utilization", "Cranes.utilization()", COLOR_ARGB["red"])],
    )


def _apply_task3(root, main_aoc, id_gen, contract):
    coil_aoc = find_aoc(root, "coil")
    add_plain_variable(coil_aoc, id_gen, "product", "String", '""', 50, 50)
    state_coords = {
        "Cast": (200, 120),
        "HotMilled": (200, 190),
        "Pickled": (200, 260),
        "Sheared": (60, 340),
        "BatchAnnealed": (200, 340),
        "SkinPassed": (200, 420),
        "Galvanized": (340, 340),
    }
    state_ids = {}
    for sname, cfg in contract["color_map"].items():
        action = f'oval.setFillColor({cfg["color"]});'
        if cfg["product"]:
            action = f'{action} product = "{cfg["product"]}";'
        sx, sy = state_coords[sname]
        state_ids[sname] = add_state(
            coil_aoc,
            id_gen,
            sname,
            action,
            COLOR_ARGB[cfg["color"]],
            sx,
            sy,
        )
    add_statechart_entry(coil_aoc, id_gen, "statechart", state_ids["Cast"], 260, 70)
    transitions = [
        ("trMilled", "Cast", "HotMilled", '"milled"', 260, 155),
        ("trPickled", "HotMilled", "Pickled", '"pickled"', 260, 225),
        ("trSheared", "Pickled", "Sheared", '"sheared"', 140, 295),
        ("trBaf", "Pickled", "BatchAnnealed", '"baf"', 260, 295),
        ("trSpm", "BatchAnnealed", "SkinPassed", '"spm"', 260, 375),
        ("trCal", "Pickled", "Galvanized", '"cal"', 340, 295),
    ]
    for tname, src_state, dst_state, msg_lit, tx, ty in transitions:
        add_message_transition(
            coil_aoc,
            id_gen,
            tname,
            state_ids[src_state],
            state_ids[dst_state],
            msg_lit,
            tx,
            ty,
        )
    add_function(
        main_aoc,
        id_gen,
        "markStep",
        "void",
        "((coil) a).statechart.fireEvent(step);",
        820,
        660,
        args=[("a", "Agent"), ("step", "String")],
    )
    add_function(
        main_aoc,
        id_gen,
        "isProduct",
        "boolean",
        "return ((coil) a).product.equals(p);",
        820,
        700,
        args=[("a", "Agent"), ("p", "String")],
    )
    hooks = [
        ("selectOutput1", "onEnter", 'markStep(agent, "milled");'),
        ("PLTCM", "onEnter", 'markStep(agent, "milled");'),
        ("PLTCM", "onExit", 'markStep(agent, "pickled");'),
        ("SL", "onExit", 'markStep(agent, "sheared");'),
        ("BAF", "onExit", 'markStep(agent, "baf");'),
        ("SPM", "onExit", 'markStep(agent, "spm");'),
        ("CAL", "onExit", 'markStep(agent, "cal");'),
    ]
    for blk_name, param_name, stmt in hooks:
        _append_hook(find_embedded(main_aoc, blk_name), param_name, stmt)
    set_param_code(find_embedded(main_aoc, "SelectOutputIn"), "choiceType", "CONDITIONS")
    out_conditions = [
        ("selectOutputOut", "HR"),
        ("selectOutputOut1", "HRP"),
        ("selectOutputOut2", "CRFH"),
        ("selectOutputOut3", "CRFP"),
        ("selectOutputOut4", "GIGA"),
    ]
    for out_blk, prod in out_conditions:
        set_param_code(find_embedded(main_aoc, out_blk), "condition", f'isProduct(agent, "{prod}")')


def apply(root, contract):
    id_gen = IdGen(1796005000001, 1796005099999)
    main_aoc = find_aoc(root, "Main")
    model_pkg = root.findtext(".//Model/JavaPackageName") or contract["java_package"]
    _apply_task1(main_aoc, id_gen, contract)
    _apply_task2(main_aoc, id_gen, model_pkg)
    _apply_task3(root, main_aoc, id_gen, contract)
