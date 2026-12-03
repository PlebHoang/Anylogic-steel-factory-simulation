from orchestration.xml_helpers import (
    IdGen,
    add_agent_class,
    add_connector,
    add_conveyor,
    add_embedded_object,
    add_oval,
    add_position_on_conveyor,
    find_aoc,
    get_main_level_pres,
    set_param_entity,
    sub,
)


def apply(root, contract):
    id_gen = IdGen(1796002000001, 1796002099999)
    model = root.find(".//Model")
    model_pkg = contract["java_package"]
    pkg_mhl = "com.anylogic.libraries.material_handling"
    pkg_pml = "com.anylogic.libraries.processmodeling"

    existing_libs = {
        r.findtext("LibraryName") for r in model.findall("RequiredLibraryReference")
    }
    if pkg_mhl not in existing_libs:
        lib_ref = sub(model, "RequiredLibraryReference")
        sub(lib_ref, "LibraryName", pkg_mhl)
        sub(lib_ref, "VersionMajor", "8")
        sub(lib_ref, "VersionMinor", "0")
        sub(lib_ref, "VersionBuild", "0")

    main = find_aoc(root, "Main")
    level_pres = get_main_level_pres(main)

    add_conveyor(level_pres, id_gen, "PCSPCaster1", 280, 252, 90, speed=1000)
    add_conveyor(level_pres, id_gen, "PCSPCaster2", 280, 284, 90, speed=1000)
    add_conveyor(level_pres, id_gen, "PMillConveyor1", 370, 252, 130, speed=1000)
    add_conveyor(level_pres, id_gen, "PMillConveyor2", 370, 284, 130, speed=1000)
    add_position_on_conveyor(level_pres, id_gen, "ConveyorEnd1", "PMillConveyor1", 490, 252)
    add_position_on_conveyor(level_pres, id_gen, "ConveyorEnd2", "PMillConveyor2", 490, 284)

    coil_aoc = add_agent_class(root, id_gen, "coil")
    add_oval(coil_aoc, id_gen, "oval", 0, 0, 10, 10)

    add_embedded_object(
        main, id_gen, "CSP_Enter1", pkg_mhl, "ConveyorEnter", 770, 830,
        params={"conveyor": "PCSPCaster1"},
    )
    add_embedded_object(
        main, id_gen, "CSP_Enter2", pkg_mhl, "ConveyorEnter", 770, 940,
        params={"conveyor": "PCSPCaster2"},
    )
    add_embedded_object(
        main, id_gen, "CSP_Caster1", pkg_mhl, "Convey", 860, 830,
        params={"sourceConveyor": "PCSPCaster1", "targetConveyor": "PMillConveyor1"},
    )
    add_embedded_object(
        main, id_gen, "CSP_Caster2", pkg_mhl, "Convey", 860, 940,
        params={"sourceConveyor": "PCSPCaster2", "targetConveyor": "PMillConveyor2"},
    )
    add_embedded_object(
        main, id_gen, "CSP_Exit1", pkg_mhl, "ConveyorExit", 950, 830,
    )
    add_embedded_object(
        main, id_gen, "CSP_Exit2", pkg_mhl, "ConveyorExit", 950, 940,
    )

    coil_1 = add_embedded_object(
        main, id_gen, "coil_1", pkg_pml, "Split", 1040, 830,
        params={"numberOfCopies": "1"},
    )
    set_param_entity(coil_1, "newEntity", id_gen, model_pkg, "coil")

    coil_2 = add_embedded_object(
        main, id_gen, "coil_2", pkg_pml, "Split", 1040, 940,
        params={"numberOfCopies": "1"},
    )
    set_param_entity(coil_2, "newEntity", id_gen, model_pkg, "coil")

    add_embedded_object(
        main, id_gen, "SlabToCoil", pkg_pml, "Sink", 1120, 700,
    )

    add_embedded_object(
        main, id_gen, "CSP_Mill_Enter_1", pkg_mhl, "ConveyorEnter", 1130, 830,
        params={"conveyor": "PMillConveyor1"},
    )
    add_embedded_object(
        main, id_gen, "CSP_Mill_Enter_2", pkg_mhl, "ConveyorEnter", 1130, 940,
        params={"conveyor": "PMillConveyor2"},
    )
    add_embedded_object(
        main, id_gen, "CSP_Mill_1", pkg_mhl, "Convey", 1220, 830,
        params={"sourceConveyor": "PMillConveyor1", "targetPositionOnConveyor": "ConveyorEnd1"},
    )
    add_embedded_object(
        main, id_gen, "CSP_Mill_2", pkg_mhl, "Convey", 1220, 940,
        params={"sourceConveyor": "PMillConveyor2", "targetPositionOnConveyor": "ConveyorEnd2"},
    )
    add_embedded_object(
        main, id_gen, "CSP_Mill_Exit_1", pkg_mhl, "ConveyorExit", 1310, 830,
    )
    add_embedded_object(
        main, id_gen, "CSP_Mill_Exit_2", pkg_mhl, "ConveyorExit", 1310, 940,
    )
    add_embedded_object(
        main, id_gen, "selectOutput1", pkg_pml, "SelectOutput", 1400, 885,
        params={"conditionIsProbabilistic": "true", "probability": "0.5"},
    )

    edges = [
        ("p2_conn_1", "slab_1", pkg_pml, "Split", "outCopy", "CSP_Enter1", pkg_mhl, "ConveyorEnter", "in"),
        ("p2_conn_2", "CSP_Enter1", pkg_mhl, "ConveyorEnter", "out", "CSP_Caster1", pkg_mhl, "Convey", "in"),
        ("p2_conn_3", "CSP_Caster1", pkg_mhl, "Convey", "out", "CSP_Exit1", pkg_mhl, "ConveyorExit", "in"),
        ("p2_conn_4", "CSP_Exit1", pkg_mhl, "ConveyorExit", "out", "coil_1", pkg_pml, "Split", "in"),
        ("p2_conn_5", "coil_1", pkg_pml, "Split", "out", "SlabToCoil", pkg_pml, "Sink", "in"),
        ("p2_conn_6", "coil_1", pkg_pml, "Split", "outCopy", "CSP_Mill_Enter_1", pkg_mhl, "ConveyorEnter", "in"),
        ("p2_conn_7", "CSP_Mill_Enter_1", pkg_mhl, "ConveyorEnter", "out", "CSP_Mill_1", pkg_mhl, "Convey", "in"),
        ("p2_conn_8", "CSP_Mill_1", pkg_mhl, "Convey", "out", "CSP_Mill_Exit_1", pkg_mhl, "ConveyorExit", "in"),
        ("p2_conn_9", "CSP_Mill_Exit_1", pkg_mhl, "ConveyorExit", "out", "selectOutput1", pkg_pml, "SelectOutput", "in"),
        ("p2_conn_10", "slab_2", pkg_pml, "Split", "outCopy", "CSP_Enter2", pkg_mhl, "ConveyorEnter", "in"),
        ("p2_conn_11", "CSP_Enter2", pkg_mhl, "ConveyorEnter", "out", "CSP_Caster2", pkg_mhl, "Convey", "in"),
        ("p2_conn_12", "CSP_Caster2", pkg_mhl, "Convey", "out", "CSP_Exit2", pkg_mhl, "ConveyorExit", "in"),
        ("p2_conn_13", "CSP_Exit2", pkg_mhl, "ConveyorExit", "out", "coil_2", pkg_pml, "Split", "in"),
        ("p2_conn_14", "coil_2", pkg_pml, "Split", "out", "SlabToCoil", pkg_pml, "Sink", "in"),
        ("p2_conn_15", "coil_2", pkg_pml, "Split", "outCopy", "CSP_Mill_Enter_2", pkg_mhl, "ConveyorEnter", "in"),
        ("p2_conn_16", "CSP_Mill_Enter_2", pkg_mhl, "ConveyorEnter", "out", "CSP_Mill_2", pkg_mhl, "Convey", "in"),
        ("p2_conn_17", "CSP_Mill_2", pkg_mhl, "Convey", "out", "CSP_Mill_Exit_2", pkg_mhl, "ConveyorExit", "in"),
        ("p2_conn_18", "CSP_Mill_Exit_2", pkg_mhl, "ConveyorExit", "out", "selectOutput1", pkg_pml, "SelectOutput", "in"),
    ]
    for cname, src_obj, src_pkg, src_cls, src_port, dst_obj, dst_pkg, dst_cls, dst_port in edges:
        add_connector(
            main, id_gen, cname, model_pkg,
            src_obj, src_pkg, src_cls, src_port,
            dst_obj, dst_pkg, dst_cls, dst_port,
        )
