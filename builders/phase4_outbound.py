from orchestration.xml_helpers import (
    IdGen,
    add_connector,
    add_embedded_object,
    add_output,
    add_point_node,
    add_rect_node,
    find_aoc,
    get_main_network,
)

PML = "com.anylogic.libraries.processmodeling"
MHL = "com.anylogic.libraries.material_handling"


def apply(root, contract):
    id_gen = IdGen(1796004000001, 1796004099999)
    main = find_aoc(root, "Main")
    model_pkg = contract["java_package"]
    network = get_main_network(main)

    add_rect_node(network, id_gen, "NodeShipping", 860, 220, 100, 200)
    for i in range(1, 6):
        add_point_node(network, id_gen, f"ShippingNode{i}", 910, 210 + i * 35)

    add_embedded_object(
        main,
        id_gen,
        "SelectOutputIn",
        PML,
        "SelectOutputIn",
        1960,
        880,
        params={"choiceType": "PROBABILITIES"},
    )

    lanes = [
        ("selectOutputOut", "out_Yard1", "HR", "ShippingNode1", 720),
        ("selectOutputOut1", "out_Yard2", "HRP", "ShippingNode2", 800),
        ("selectOutputOut2", "out_Yard3", "CRFH", "ShippingNode3", 880),
        ("selectOutputOut3", "out_Yard4", "CRFP", "ShippingNode4", 960),
        ("selectOutputOut4", "out_Yard5", "GIGA", "ShippingNode5", 1040),
    ]

    add_connector(
        main,
        id_gen,
        "conn_yard_to_soi",
        model_pkg,
        "input_Yard",
        MHL,
        "Store",
        "out",
        "SelectOutputIn",
        PML,
        "SelectOutputIn",
        "in",
    )

    for idx, (so_name, ret_name, sink_name, node_name, y_pos) in enumerate(lanes, start=1):
        add_embedded_object(
            main,
            id_gen,
            so_name,
            PML,
            "SelectOutputOut",
            2050,
            y_pos,
            params={
                "selectOutputIn": "SelectOutputIn",
                "probability": "0.20",
            },
        )
        add_embedded_object(
            main,
            id_gen,
            ret_name,
            MHL,
            "Retrieve",
            2150,
            y_pos,
            params={
                "storage": "storageCoils",
                "destinationNode": node_name,
            },
        )
        add_embedded_object(
            main,
            id_gen,
            sink_name,
            PML,
            "Sink",
            2250,
            y_pos,
            params={
                "onEnter": f"update_output{sink_name}();",
            },
        )
        add_output(
            main,
            id_gen,
            f"output{sink_name}",
            f"{sink_name}.count()",
            2340,
            y_pos,
        )
        add_connector(
            main,
            id_gen,
            f"conn_so_to_ret_{idx}",
            model_pkg,
            so_name,
            PML,
            "SelectOutputOut",
            "out",
            ret_name,
            MHL,
            "Retrieve",
            "in",
        )
        add_connector(
            main,
            id_gen,
            f"conn_ret_to_sink_{idx}",
            model_pkg,
            ret_name,
            MHL,
            "Retrieve",
            "out",
            sink_name,
            PML,
            "Sink",
            "in",
        )
