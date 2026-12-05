from orchestration.xml_helpers import (
    IdGen,
    add_connector,
    add_embedded_object,
    add_parameter,
    add_path,
    add_rect_node,
    add_storage,
    find_aoc,
    get_main_level_pres,
    get_main_network,
    set_param_entity,
)


def apply(root, contract):
    id_gen = IdGen(1796003000001, 1796003099999)
    main = find_aoc(root, "Main")
    model_pkg = contract["java_package"]
    pkg_pml = "com.anylogic.libraries.processmodeling"
    pkg_mhl = "com.anylogic.libraries.material_handling"

    network = get_main_network(main)
    node_receiving = add_rect_node(network, id_gen, "NodeReceiving", 480, 230, 60, 60, attractors=6)
    node_pltcm = add_rect_node(network, id_gen, "NodeInputPLTCM", 580, 180, 50, 50, attractors=2)
    node_baf = add_rect_node(network, id_gen, "NodeBAFCoils", 670, 170, 80, 60, attractors=24)
    node_spm = add_rect_node(network, id_gen, "NodeInputSPM", 790, 180, 50, 50, attractors=1)
    node_cal = add_rect_node(network, id_gen, "NodeInputCAL", 670, 270, 60, 50, attractors=3)

    add_path(network, id_gen, "pathRecToPLTCM", node_receiving.findtext("Id"), node_pltcm.findtext("Id"), 540, 260, 40, -55)
    add_path(network, id_gen, "pathPLTCMToBAF", node_pltcm.findtext("Id"), node_baf.findtext("Id"), 630, 205, 40, -5)
    add_path(network, id_gen, "pathBAFToSPM", node_baf.findtext("Id"), node_spm.findtext("Id"), 750, 200, 40, 5)
    add_path(network, id_gen, "pathPLTCMToCAL", node_pltcm.findtext("Id"), node_cal.findtext("Id"), 605, 230, 65, 65)

    level_pres = get_main_level_pres(main)
    add_storage(level_pres, id_gen, "storageCoils", 500, 340, bays=150)

    add_parameter(main, id_gen, "probPLTCM", "double", "0.5", 450, 630)
    add_parameter(main, id_gen, "probCR", "double", "0.5", 570, 630)

    add_embedded_object(
        main,
        id_gen,
        "CSP_Mill_Delay",
        pkg_pml,
        "Delay",
        1200,
        760,
        params={"maximumCapacity": "true", "entityLocation": "NodeReceiving"},
        unit_params={"delayTime": ("triangular(7.5, 15, 22.5)", "MILLISECOND", "TimeUnits")},
    )
    add_embedded_object(
        main,
        id_gen,
        "moveTo",
        pkg_pml,
        "MoveTo",
        1300,
        760,
        params={"destinationType": "self.DEST_NODE", "destinationNode": "NodeReceiving"},
        unit_params={"tripTime": ("triangular(0.5, 1, 1.5)", "SECOND", "TimeUnits")},
    )
    add_embedded_object(
        main,
        id_gen,
        "input_Yard",
        pkg_mhl,
        "Store",
        1780,
        860,
        params={"storage": "storageCoils"},
    )
    batch_eo = add_embedded_object(
        main,
        id_gen,
        "batch",
        pkg_pml,
        "Batch",
        1200,
        860,
        params={
            "batchSize": "2",
            "locationType": "self.LOCATION_NODE",
            "locationNode": "NodeInputPLTCM",
        },
        unit_params={"speed": ("0.1", "MPS", "SpeedUnits")},
    )
    set_param_entity(batch_eo, "newBatch", id_gen, model_pkg, "coil")
    add_embedded_object(
        main,
        id_gen,
        "PLTCM",
        pkg_pml,
        "Service",
        1300,
        860,
        params={
            "resourceSets": "{ \n  { Cranes }\n}",
            "maximumCapacity": "true",
            "entityLocationDelay": "NodeInputPLTCM",
        },
        unit_params={"delayTime": ("triangular(15*ladlesWeight, 17*ladlesWeight, 20*ladlesWeight)", "MILLISECOND", "TimeUnits")},
    )
    add_embedded_object(
        main,
        id_gen,
        "selectOutput2",
        pkg_pml,
        "SelectOutput",
        1390,
        860,
        params={"conditionIsProbabilistic": "true", "probability": "probPLTCM"},
    )
    add_embedded_object(
        main,
        id_gen,
        "selectOutput3",
        pkg_pml,
        "SelectOutput",
        1480,
        800,
        params={"conditionIsProbabilistic": "true", "probability": "0.5"},
    )
    add_embedded_object(
        main,
        id_gen,
        "moveTo1",
        pkg_pml,
        "MoveTo",
        1580,
        800,
        params={"destinationType": "self.DEST_NODE", "destinationNode": "NodeReceiving"},
    )
    add_embedded_object(
        main,
        id_gen,
        "selectOutput4",
        pkg_pml,
        "SelectOutput",
        1480,
        920,
        params={"conditionIsProbabilistic": "true", "probability": "probCR"},
    )
    add_embedded_object(
        main,
        id_gen,
        "SL",
        pkg_pml,
        "Delay",
        1580,
        920,
        unit_params={"delayTime": ("triangular(320, 415, 515)", "MILLISECOND", "TimeUnits")},
    )
    add_embedded_object(
        main,
        id_gen,
        "moveTo2",
        pkg_pml,
        "MoveTo",
        1680,
        920,
        params={"destinationType": "self.DEST_NODE", "destinationNode": "NodeReceiving"},
    )
    add_embedded_object(
        main,
        id_gen,
        "selectOutput5",
        pkg_pml,
        "SelectOutput",
        1580,
        1000,
        params={"conditionIsProbabilistic": "true", "probability": "0.5"},
    )
    add_embedded_object(
        main,
        id_gen,
        "BAF",
        pkg_pml,
        "Delay",
        1680,
        1000,
        params={"capacity": "23", "entityLocation": "NodeBAFCoils"},
        unit_params={"delayTime": ("triangular(630, 700, 825)", "MILLISECOND", "TimeUnits")},
    )
    add_embedded_object(
        main,
        id_gen,
        "SPM",
        pkg_pml,
        "Service",
        1780,
        1000,
        params={
            "maximumCapacity": "true",
            "entityLocationQueue": "NodeBAFCoils",
            "entityLocationDelay": "NodeInputSPM",
        },
        unit_params={
            "delayTime": (
                "triangular(37.5*coilWeight*coilsPerLadle, 41.25*coilWeight*coilsPerLadle, 45*coilWeight*coilsPerLadle)",
                "MILLISECOND",
                "TimeUnits",
            )
        },
    )
    add_embedded_object(
        main,
        id_gen,
        "moveTo3",
        pkg_pml,
        "MoveTo",
        1880,
        1000,
        params={"destinationType": "self.DEST_NODE", "destinationNode": "NodeReceiving"},
    )
    add_embedded_object(
        main,
        id_gen,
        "CAL",
        pkg_pml,
        "Service",
        1680,
        1080,
        params={
            "queueCapacity": "100",
            "entityLocationQueue": "NodeInputPLTCM",
            "entityLocationDelay": "NodeInputCAL",
        },
        unit_params={
            "delayTime": (
                "triangular(37.5*coilWeight*coilsPerLadle, 41.25*coilWeight*coilsPerLadle, 45*coilWeight*coilsPerLadle)",
                "MILLISECOND",
                "TimeUnits",
            )
        },
    )
    add_embedded_object(
        main,
        id_gen,
        "moveTo4",
        pkg_pml,
        "MoveTo",
        1780,
        1080,
        params={"destinationType": "self.DEST_NODE", "destinationNode": "NodeReceiving"},
    )

    edges = [
        ("selectOutput1", pkg_pml, "SelectOutput", "outT", "CSP_Mill_Delay", pkg_pml, "Delay", "in"),
        ("CSP_Mill_Delay", pkg_pml, "Delay", "out", "moveTo", pkg_pml, "MoveTo", "in"),
        ("moveTo", pkg_pml, "MoveTo", "out", "input_Yard", pkg_mhl, "Store", "in"),
        ("selectOutput1", pkg_pml, "SelectOutput", "outF", "batch", pkg_pml, "Batch", "in"),
        ("batch", pkg_pml, "Batch", "out", "PLTCM", pkg_pml, "Service", "in"),
        ("PLTCM", pkg_pml, "Service", "out", "selectOutput2", pkg_pml, "SelectOutput", "in"),
        ("selectOutput2", pkg_pml, "SelectOutput", "outT", "selectOutput3", pkg_pml, "SelectOutput", "in"),
        ("selectOutput2", pkg_pml, "SelectOutput", "outF", "selectOutput4", pkg_pml, "SelectOutput", "in"),
        ("selectOutput3", pkg_pml, "SelectOutput", "outT", "moveTo1", pkg_pml, "MoveTo", "in"),
        ("moveTo1", pkg_pml, "MoveTo", "out", "input_Yard", pkg_mhl, "Store", "in"),
        ("selectOutput3", pkg_pml, "SelectOutput", "outF", "CAL", pkg_pml, "Service", "in"),
        ("selectOutput4", pkg_pml, "SelectOutput", "outT", "SL", pkg_pml, "Delay", "in"),
        ("SL", pkg_pml, "Delay", "out", "moveTo2", pkg_pml, "MoveTo", "in"),
        ("moveTo2", pkg_pml, "MoveTo", "out", "input_Yard", pkg_mhl, "Store", "in"),
        ("selectOutput4", pkg_pml, "SelectOutput", "outF", "selectOutput5", pkg_pml, "SelectOutput", "in"),
        ("selectOutput5", pkg_pml, "SelectOutput", "outT", "BAF", pkg_pml, "Delay", "in"),
        ("BAF", pkg_pml, "Delay", "out", "SPM", pkg_pml, "Service", "in"),
        ("SPM", pkg_pml, "Service", "out", "moveTo3", pkg_pml, "MoveTo", "in"),
        ("moveTo3", pkg_pml, "MoveTo", "out", "input_Yard", pkg_mhl, "Store", "in"),
        ("selectOutput5", pkg_pml, "SelectOutput", "outF", "CAL", pkg_pml, "Service", "in"),
        ("CAL", pkg_pml, "Service", "out", "moveTo4", pkg_pml, "MoveTo", "in"),
        ("moveTo4", pkg_pml, "MoveTo", "out", "input_Yard", pkg_mhl, "Store", "in"),
    ]
    for idx, (s_obj, s_pkg, s_cls, s_port, d_obj, d_pkg, d_cls, d_port) in enumerate(edges, start=1):
        add_connector(
            main,
            id_gen,
            f"conn_p3_{idx:02d}",
            model_pkg,
            s_obj,
            s_pkg,
            s_cls,
            s_port,
            d_obj,
            d_pkg,
            d_cls,
            d_port,
        )
