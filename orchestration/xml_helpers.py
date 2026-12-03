import xml.etree.ElementTree as ET


class IdGen:
    def __init__(self, start, end):
        self.current = start
        self.end = end

    def next(self):
        if self.current > self.end:
            raise ValueError(f"ID range exhausted at {self.end}")
        val = str(self.current)
        self.current += 1
        return val


def sub(parent, tag, text=None, attrib=None):
    el = ET.SubElement(parent, tag, attrib or {})
    if text is not None:
        el.text = str(text)
    return el


def add_code_value(parent, tag, code):
    el = sub(parent, tag, attrib={"Class": "CodeValue"})
    sub(el, "Code", code)
    return el


def add_location_codes(parent):
    add_code_value(parent, "ColumnCode", "0")
    add_code_value(parent, "RowCode", "0")
    add_code_value(parent, "LocationNameCode", '""')


def add_table_query(parent, id_gen):
    q = sub(parent, "InitializationDatabaseTableQuery")
    sub(q, "Id", id_gen.next())
    sub(q, "TableReference")
    return q


def ensure_child(parent, tag):
    el = parent.find(tag)
    if el is None:
        el = ET.SubElement(parent, tag)
    return el


def find_aoc(root, name):
    for aoc in root.findall(".//ActiveObjectClasses/ActiveObjectClass"):
        if aoc.findtext("Name") == name:
            return aoc
    return None


def find_embedded(aoc, name):
    for eo in aoc.findall("./EmbeddedObjects/EmbeddedObject"):
        if eo.findtext("Name") == name:
            return eo
    return None


def set_param_code(eo, param_name, code):
    params = ensure_child(eo, "Parameters")
    target = None
    for p in params.findall("Parameter"):
        if p.findtext("Name") == param_name:
            target = p
            break
    if target is None:
        target = sub(params, "Parameter")
        sub(target, "Name", param_name)
    for child in list(target):
        if child.tag == "Value":
            target.remove(child)
    val = sub(target, "Value", attrib={"Class": "CodeValue"})
    sub(val, "Code", code)
    return target


def set_param_unit(eo, param_name, code, unit, unit_class="TimeUnits"):
    params = ensure_child(eo, "Parameters")
    target = None
    for p in params.findall("Parameter"):
        if p.findtext("Name") == param_name:
            target = p
            break
    if target is None:
        target = sub(params, "Parameter")
        sub(target, "Name", param_name)
    for child in list(target):
        if child.tag == "Value":
            target.remove(child)
    val = sub(target, "Value", attrib={"Class": "CodeUnitValue"})
    sub(val, "Code", code)
    sub(val, "Unit", unit, {"Class": unit_class})
    return target


def set_param_entity(eo, param_name, id_gen, pkg, class_name):
    params = ensure_child(eo, "Parameters")
    target = None
    for p in params.findall("Parameter"):
        if p.findtext("Name") == param_name:
            target = p
            break
    if target is None:
        target = sub(params, "Parameter")
        sub(target, "Name", param_name)
    for child in list(target):
        if child.tag == "Value":
            target.remove(child)
    val = sub(target, "Value", attrib={"Class": "EntityCodeValue"})
    sub(val, "IsAgentEntity", "true")
    eeo = sub(val, "EntityEmbeddedObject")
    sub(eeo, "Id", id_gen.next())
    aoc = sub(eeo, "ActiveObjectClass")
    sub(aoc, "PackageName", pkg)
    sub(aoc, "ClassName", class_name)
    sub(eeo, "GenericParameterSubstitute")
    sub(eeo, "Parameters")
    sub(eeo, "ReplicationFlag", "true")
    rep = sub(eeo, "Replication", attrib={"Class": "CodeValue"})
    sub(rep, "Code", "100")
    sub(eeo, "CollectionType", "ARRAY_LIST_BASED")
    sub(eeo, "InitialLocationType", "XYZ")
    add_location_codes(eeo)
    sub(eeo, "InitializationType", "SPECIFIED_NUMBER")
    add_table_query(eeo, id_gen)
    sub(eeo, "InitializationDatabaseType", "ONE_AGENT_PER_DATABASE_RECORD")
    sub(eeo, "QuantityColumn")
    return target


def add_parameter(aoc, id_gen, name, vtype, default_code, x, y):
    variables = ensure_child(aoc, "Variables")
    v = sub(variables, "Variable", attrib={"Class": "Parameter"})
    sub(v, "Id", id_gen.next())
    sub(v, "Name", name)
    sub(v, "X", x)
    sub(v, "Y", y)
    lbl = sub(v, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(v, "PublicFlag", "false")
    sub(v, "PresentationFlag", "true")
    sub(v, "ShowLabel", "true")
    props = sub(v, "Properties", attrib={"SaveInSnapshot": "true", "ModificatorType": "STATIC"})
    sub(props, "Type", vtype)
    sub(props, "UnitType", "NONE")
    sub(props, "SdArray", "false")
    dv = sub(props, "DefaultValue", attrib={"Class": "CodeValue"})
    sub(dv, "Code", default_code)
    pe = sub(props, "ParameterEditor")
    sub(pe, "Id", id_gen.next())
    sub(pe, "EditorContolType", "TEXT_BOX")
    sub(pe, "MinSliderValue", "0")
    sub(pe, "MaxSliderValue", "100")
    sub(pe, "DelimeterType", "NO_DELIMETER")
    return v


def add_plain_variable(aoc, id_gen, name, vtype, init_code, x, y):
    variables = ensure_child(aoc, "Variables")
    v = sub(variables, "Variable", attrib={"Class": "PlainVariable"})
    sub(v, "Id", id_gen.next())
    sub(v, "Name", name)
    sub(v, "X", x)
    sub(v, "Y", y)
    lbl = sub(v, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(v, "PublicFlag", "false")
    sub(v, "PresentationFlag", "true")
    sub(v, "ShowLabel", "true")
    props = sub(v, "Properties", attrib={"SaveInSnapshot": "true", "Constant": "false", "AccessType": "public", "StaticVariable": "false"})
    sub(props, "Type", vtype)
    sub(props, "InitialValue", init_code)
    return v


def add_function(aoc, id_gen, name, return_type, body, x, y, args=None):
    funcs = ensure_child(aoc, "Functions")
    f = sub(funcs, "Function", attrib={"AccessType": "default", "StaticFunction": "false"})
    sub(f, "ReturnModificator", "VOID" if return_type == "void" else "RETURNS_VALUE")
    sub(f, "ReturnType", return_type)
    sub(f, "Id", id_gen.next())
    sub(f, "Name", name)
    sub(f, "X", x)
    sub(f, "Y", y)
    lbl = sub(f, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(f, "PublicFlag", "false")
    sub(f, "PresentationFlag", "true")
    sub(f, "ShowLabel", "true")
    for arg_name, arg_type in (args or []):
        p = sub(f, "Parameter")
        sub(p, "Name", arg_name)
        sub(p, "Type", arg_type)
    sub(f, "Body", body)
    return f


def add_output(aoc, id_gen, name, value_code, x, y):
    ad = ensure_child(aoc, "AnalysisData")
    out = sub(ad, "Output")
    sub(out, "Id", id_gen.next())
    sub(out, "Name", name)
    sub(out, "X", x)
    sub(out, "Y", y)
    lbl = sub(out, "Label")
    sub(lbl, "X", 15)
    sub(lbl, "Y", 0)
    sub(out, "PublicFlag", "false")
    sub(out, "PresentationFlag", "true")
    sub(out, "ShowLabel", "true")
    sub(out, "Type", "double")
    sub(out, "AutoUpdate", "false")
    sub(out, "Value", value_code)
    sub(out, "UpdateMode", "USER_CONTROL")
    return out


def add_embedded_object(aoc, id_gen, name, pkg, class_name, x, y, params=None, unit_params=None):
    eos = ensure_child(aoc, "EmbeddedObjects")
    eo = sub(eos, "EmbeddedObject")
    sub(eo, "Id", id_gen.next())
    sub(eo, "Name", name)
    sub(eo, "X", x)
    sub(eo, "Y", y)
    lbl = sub(eo, "Label")
    sub(lbl, "X", -10)
    sub(lbl, "Y", -15)
    sub(eo, "PublicFlag", "false")
    sub(eo, "PresentationFlag", "true")
    sub(eo, "ShowLabel", "true")
    cls = sub(eo, "ActiveObjectClass")
    sub(cls, "PackageName", pkg)
    sub(cls, "ClassName", class_name)
    sub(eo, "Parameters")
    for k, v in (params or {}).items():
        set_param_code(eo, k, v)
    for k, (code, unit, ucls) in (unit_params or {}).items():
        set_param_unit(eo, k, code, unit, ucls)
    sub(eo, "ReplicationFlag", "false")
    rep = sub(eo, "Replication", attrib={"Class": "CodeValue"})
    sub(rep, "Code", "100")
    sub(eo, "CollectionType", "ARRAY_LIST_BASED")
    sub(eo, "InitialLocationType", "XYZ")
    add_location_codes(eo)
    sub(eo, "InitializationType", "SPECIFIED_NUMBER")
    add_table_query(eo, id_gen)
    sub(eo, "InitializationDatabaseType", "ONE_AGENT_PER_DATABASE_RECORD")
    sub(eo, "QuantityColumn")
    return eo


def add_connector(aoc, id_gen, name, model_pkg, src_obj, src_pkg, src_cls, src_port, dst_obj, dst_pkg, dst_cls, dst_port):
    conns = ensure_child(aoc, "Connectors")
    c = sub(conns, "Connector")
    sub(c, "Id", id_gen.next())
    sub(c, "Name", name)
    sub(c, "X", 0)
    sub(c, "Y", 0)
    lbl = sub(c, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(c, "PublicFlag", "false")
    sub(c, "PresentationFlag", "true")
    sub(c, "ShowLabel", "false")
    se = sub(c, "SourceEmbeddedObjectReference")
    sub(se, "PackageName", model_pkg)
    sub(se, "ClassName", "Main")
    sub(se, "ItemName", src_obj)
    sc = sub(c, "SourceConnectableItemReference")
    sub(sc, "PackageName", src_pkg)
    sub(sc, "ClassName", src_cls)
    sub(sc, "ItemName", src_port)
    te = sub(c, "TargetEmbeddedObjectReference")
    sub(te, "PackageName", model_pkg)
    sub(te, "ClassName", "Main")
    sub(te, "ItemName", dst_obj)
    tc = sub(c, "TargetConnectableItemReference")
    sub(tc, "PackageName", dst_pkg)
    sub(tc, "ClassName", dst_cls)
    sub(tc, "ItemName", dst_port)
    pts = sub(c, "Points")
    for px, py in ((0, 0), (40, 0)):
        pt = sub(pts, "Point")
        sub(pt, "X", px)
        sub(pt, "Y", py)
    return c


def get_main_network(main_aoc):
    lvl = main_aoc.find("./Presentation/Level")
    pres = lvl.find("./Presentation")
    for ch in pres:
        if ch.tag == "Network":
            return ch
    return None


def get_main_level_pres(main_aoc):
    return main_aoc.find("./Presentation/Level/Presentation")


def add_rect_node(network, id_gen, name, x, y, w, h, attractors=0):
    pres = ensure_child(network, "Presentation")
    rn = sub(pres, "RectangleNode")
    sub(rn, "Id", id_gen.next())
    sub(rn, "Name", name)
    sub(rn, "X", x)
    sub(rn, "Y", y)
    lbl = sub(rn, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(rn, "PublicFlag", "true")
    sub(rn, "PresentationFlag", "true")
    sub(rn, "ShowLabel", "false")
    sub(rn, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(rn, "Z", 0)
    sub(rn, "EmbeddedObject")
    sub(rn, "ZHeight", 10)
    sub(rn, "LineWidth", 1)
    sub(rn, "LineColor", "-14774017")
    sub(rn, "LineMaterial", "null")
    sub(rn, "LineStyle", "DASHED")
    sub(rn, "Width", w)
    sub(rn, "Height", h)
    sub(rn, "Rotation", "0.0")
    sub(rn, "FillColor", "-1")
    sub(rn, "FillMaterial", "null")
    sub(rn, "AttractorsCount", attractors)
    return rn


def add_point_node(network, id_gen, name, x, y):
    pres = ensure_child(network, "Presentation")
    pn = sub(pres, "PointNode")
    sub(pn, "Id", id_gen.next())
    sub(pn, "Name", name)
    sub(pn, "X", x)
    sub(pn, "Y", y)
    lbl = sub(pn, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(pn, "PublicFlag", "true")
    sub(pn, "PresentationFlag", "true")
    sub(pn, "ShowLabel", "false")
    sub(pn, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(pn, "Z", 0)
    sub(pn, "FakeNode", "false")
    sub(pn, "Lock", "false")
    sub(pn, "Color", "-14774017")
    sub(pn, "Radius", 10)
    return pn


def add_path(network, id_gen, name, src_id, dst_id, x, y, dx, dy):
    pres = ensure_child(network, "Presentation")
    p = sub(pres, "Path", attrib={"SourceId": src_id, "TargetId": dst_id})
    sub(p, "Id", id_gen.next())
    sub(p, "Name", name)
    sub(p, "X", x)
    sub(p, "Y", y)
    lbl = sub(p, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(p, "PublicFlag", "true")
    sub(p, "PresentationFlag", "true")
    sub(p, "ShowLabel", "false")
    sub(p, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(p, "Z", 0)
    sub(p, "LineColor", "-14774017")
    sub(p, "LineMaterial", "null")
    sub(p, "LineWidth", 1)
    sub(p, "PathType", "dashedLine")
    pts = sub(p, "Points")
    for px, py in ((0, 0), (dx, dy)):
        pt = sub(pts, "Point")
        sub(pt, "X", px)
        sub(pt, "Y", py)
        sub(pt, "Z", 0)
    sub(p, "Bidirectional", "true")
    return p


def add_conveyor(level_pres, id_gen, name, x, y, length_px, speed=1000):
    c = sub(level_pres, "Conveyor")
    sub(c, "Id", id_gen.next())
    sub(c, "Name", name)
    sub(c, "X", x)
    sub(c, "Y", y)
    lbl = sub(c, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(c, "PublicFlag", "true")
    sub(c, "PresentationFlag", "true")
    sub(c, "ShowLabel", "false")
    sub(c, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(c, "Z", 0)
    sub(c, "ConveyorType", "ROLLER")
    sub(c, "Reversible", "false")
    ms = sub(c, "MaxSpeed", attrib={"Class": "CodeUnitValue"})
    sub(ms, "Code", str(speed))
    sub(ms, "Unit", "MPS", {"Class": "SpeedUnits"})
    ins = sub(c, "InitialSpeed", attrib={"Class": "CodeUnitValue"})
    sub(ins, "Code", str(speed))
    sub(ins, "Unit", "MPS", {"Class": "SpeedUnits"})
    gap = sub(c, "Gap", attrib={"Class": "CodeUnitValue"})
    sub(gap, "Code", "0.2")
    sub(gap, "Unit", "METER", {"Class": "LengthUnits"})
    pts = sub(c, "Points")
    for px, py in ((0, 0), (length_px, 0)):
        pt = sub(pts, "Point")
        sub(pt, "X", px)
        sub(pt, "Y", py)
        sub(pt, "Z", 0)
    return c


def add_position_on_conveyor(level_pres, id_gen, name, conveyor_name, x, y):
    pos = sub(level_pres, "PositionOnConveyor")
    sub(pos, "Id", id_gen.next())
    sub(pos, "Name", name)
    sub(pos, "X", x)
    sub(pos, "Y", y)
    lbl = sub(pos, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(pos, "PublicFlag", "true")
    sub(pos, "PresentationFlag", "true")
    sub(pos, "ShowLabel", "false")
    sub(pos, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(pos, "ConveyorName", conveyor_name)
    return pos


def add_storage(level_pres, id_gen, name, x, y, bays=150):
    st = sub(level_pres, "Storage")
    sub(st, "Id", id_gen.next())
    sub(st, "Name", name)
    sub(st, "X", x)
    sub(st, "Y", y)
    lbl = sub(st, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(st, "PublicFlag", "true")
    sub(st, "PresentationFlag", "true")
    sub(st, "ShowLabel", "false")
    sub(st, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(st, "RackType", "SELECTIVE")
    sub(st, "NumberOfRacks", 1)
    sub(st, "NumberOfBays", bays)
    sub(st, "NumberOfCellsPerSlot", 1)
    sub(st, "NumberOfShelves", 1)
    return st


def add_text(level_pres, id_gen, name, text_value, x, y, size=14, color="-16777216", dynamic=False):
    t = sub(level_pres, "Text")
    sub(t, "Id", id_gen.next())
    sub(t, "Name", name)
    sub(t, "X", x)
    sub(t, "Y", y)
    lbl = sub(t, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", -10)
    sub(t, "PublicFlag", "true")
    sub(t, "PresentationFlag", "true")
    sub(t, "ShowLabel", "false")
    sub(t, "DrawMode", "SHAPE_DRAW_2D")
    sub(t, "EmbeddedIcon", "false")
    sub(t, "Z", 0)
    sub(t, "Rotation", "0.0")
    sub(t, "Color", color)
    if dynamic:
        sub(t, "Text", "")
        sub(t, "TextCode", text_value)
    else:
        sub(t, "Text", text_value)
    font = sub(t, "Font")
    sub(font, "Name", "SansSerif")
    sub(font, "Size", size)
    sub(font, "Style", 1)
    sub(t, "Alignment", "LEFT")
    return t


def add_view_area(level_pres, id_gen, name, title, x, y, w, h):
    va = sub(level_pres, "ViewArea")
    sub(va, "Id", id_gen.next())
    sub(va, "Name", name)
    sub(va, "X", x)
    sub(va, "Y", y)
    lbl = sub(va, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", -10)
    sub(va, "PublicFlag", "true")
    sub(va, "PresentationFlag", "true")
    sub(va, "ShowLabel", "false")
    sub(va, "Title", title)
    sub(va, "Width", w)
    sub(va, "Height", h)
    return va


def add_time_plot(level_pres, id_gen, name, x, y, w, h, time_window, items, recurrence="1", samples=500):
    tp = sub(level_pres, "TimePlot")
    sub(tp, "Id", id_gen.next())
    sub(tp, "Name", name)
    sub(tp, "X", x)
    sub(tp, "Y", y)
    lbl = sub(tp, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", -10)
    sub(tp, "PublicFlag", "true")
    sub(tp, "PresentationFlag", "true")
    sub(tp, "ShowLabel", "false")
    sub(tp, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(tp, "AutoUpdate", "true")
    rp = sub(tp, "RecurrenceProperties")
    sub(rp, "Id", id_gen.next())
    sub(rp, "OccurrenceAtTime", "true")
    sub(rp, "OccurrenceDate", "1795200000000")
    ot = sub(rp, "OccurrenceTime", attrib={"Class": "CodeUnitValue"})
    sub(ot, "Code", "0")
    sub(ot, "Unit", "MILLISECOND", {"Class": "TimeUnits"})
    rc = sub(rp, "RecurrenceCode", attrib={"Class": "CodeUnitValue"})
    sub(rc, "Code", str(recurrence))
    sub(rc, "Unit", "MILLISECOND", {"Class": "TimeUnits"})
    sub(tp, "EmbeddedIcon", "false")
    sub(tp, "Width", w)
    sub(tp, "Height", h)
    sub(tp, "ShowLegend", "true")
    sub(tp, "TimeWindow", str(time_window))
    sub(tp, "SamplesToKeep", str(samples))
    for title, expr, color in items:
        de = sub(tp, "DatasetExpression")
        sub(de, "Title", title)
        sub(de, "Id", id_gen.next())
        sub(de, "Expression", expr)
        sub(de, "Color", color)
    return tp


def add_histogram(level_pres, id_gen, name, x, y, w, h, items):
    hg = sub(level_pres, "Histogram")
    sub(hg, "Id", id_gen.next())
    sub(hg, "Name", name)
    sub(hg, "X", x)
    sub(hg, "Y", y)
    lbl = sub(hg, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", -10)
    sub(hg, "PublicFlag", "true")
    sub(hg, "PresentationFlag", "true")
    sub(hg, "ShowLabel", "false")
    sub(hg, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(hg, "AutoUpdate", "true")
    sub(hg, "Width", w)
    sub(hg, "Height", h)
    sub(hg, "ShowLegend", "true")
    for title, data_expr, color in items:
        hd = sub(hg, "HistogramDataExpression")
        sub(hd, "Id", id_gen.next())
        sub(hd, "Title", title)
        sub(hd, "Expression", data_expr)
        sub(hd, "Color", color)
    return hg


def add_bar_chart(level_pres, id_gen, name, x, y, w, h, items):
    bc = sub(level_pres, "BarChart")
    sub(bc, "Id", id_gen.next())
    sub(bc, "Name", name)
    sub(bc, "X", x)
    sub(bc, "Y", y)
    lbl = sub(bc, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", -10)
    sub(bc, "PublicFlag", "true")
    sub(bc, "PresentationFlag", "true")
    sub(bc, "ShowLabel", "false")
    sub(bc, "DrawMode", "SHAPE_DRAW_2D3D")
    sub(bc, "AutoUpdate", "true")
    sub(bc, "Width", w)
    sub(bc, "Height", h)
    sub(bc, "ShowLegend", "true")
    for title, expr, color in items:
        di = sub(bc, "DataItem")
        sub(di, "Id", id_gen.next())
        sub(di, "Title", title)
        sub(di, "Expression", expr)
        sub(di, "Color", color)
    return bc


def add_agent_class(root, id_gen, name):
    classes = ensure_child(root.find(".//Model"), "ActiveObjectClasses")
    aoc = sub(classes, "ActiveObjectClass")
    sub(aoc, "Id", id_gen.next())
    sub(aoc, "Name", name)
    sub(aoc, "Generic", "false")
    sub(aoc, "GenericParameter")
    sub(aoc, "FlowChartsUsage", "ENTITY")
    sub(aoc, "SamplesToKeep", "100")
    sub(aoc, "LimitNumberOfArrayElements", "false")
    sub(aoc, "ElementsLimitValue", "100")
    sub(aoc, "MakeDefaultViewArea", "true")
    sub(aoc, "SceneGridColor", "-1")
    sub(aoc, "SceneBackgroundColor", "-4144960")
    sub(aoc, "AgentProperties")
    sub(aoc, "Variables")
    sub(aoc, "StatechartElements")
    sub(aoc, "Functions")
    sub(aoc, "Connectors")
    sub(aoc, "AnalysisData")
    sub(aoc, "EmbeddedObjects")
    pres = sub(aoc, "Presentation")
    lvl = sub(pres, "Level")
    sub(lvl, "Id", id_gen.next())
    sub(lvl, "Name", "level")
    sub(lvl, "X", 0)
    sub(lvl, "Y", 0)
    sub(lvl, "Presentation")
    return aoc


def add_oval(aoc, id_gen, name, x, y, rx, ry, fill_color="-65536"):
    lvl_pres = aoc.find("./Presentation/Level/Presentation")
    ov = sub(lvl_pres, "Oval")
    sub(ov, "Id", id_gen.next())
    sub(ov, "Name", name)
    sub(ov, "X", x)
    sub(ov, "Y", y)
    lbl = sub(ov, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", 0)
    sub(ov, "PublicFlag", "true")
    sub(ov, "PresentationFlag", "true")
    sub(ov, "ShowLabel", "false")
    sub(ov, "DrawMode", "SHAPE_DRAW_2D")
    sub(ov, "EmbeddedIcon", "false")
    sub(ov, "Z", 0)
    sub(ov, "ZHeight", 10)
    sub(ov, "LineWidth", 1)
    sub(ov, "LineColor", "-16777216")
    sub(ov, "FillColor", fill_color)
    sub(ov, "RadiusX", rx)
    sub(ov, "RadiusY", ry)
    return ov


def add_statechart_entry(aoc, id_gen, name, target_id, x, y):
    sc = ensure_child(aoc, "StatechartElements")
    ep = sub(sc, "StatechartElement", attrib={"Class": "EntryPoint", "ParentState": "ROOT_NODE"})
    sub(ep, "Id", id_gen.next())
    sub(ep, "Name", name)
    sub(ep, "X", x)
    sub(ep, "Y", y)
    lbl = sub(ep, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(ep, "PublicFlag", "false")
    sub(ep, "PresentationFlag", "true")
    sub(ep, "ShowLabel", "true")
    sub(ep, "Target", target_id)
    return ep


def add_state(aoc, id_gen, name, entry_action, fill_color, x, y):
    sc = ensure_child(aoc, "StatechartElements")
    st = sub(sc, "StatechartElement", attrib={"Class": "State", "ParentState": "ROOT_NODE"})
    sid = id_gen.next()
    sub(st, "Id", sid)
    sub(st, "Name", name)
    sub(st, "X", x)
    sub(st, "Y", y)
    lbl = sub(st, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 10)
    sub(st, "PublicFlag", "false")
    sub(st, "PresentationFlag", "true")
    sub(st, "ShowLabel", "true")
    props = sub(st, "Properties", attrib={"Width": "120", "Height": "35"})
    sub(props, "EntryAction", entry_action)
    sub(props, "FillColor", fill_color)
    return sid


def add_message_transition(aoc, id_gen, name, src_id, dst_id, message_literal, x, y):
    sc = ensure_child(aoc, "StatechartElements")
    tr = sub(sc, "StatechartElement", attrib={"Class": "Transition", "ParentState": "ROOT_NODE"})
    sub(tr, "Id", id_gen.next())
    sub(tr, "Name", name)
    sub(tr, "X", x)
    sub(tr, "Y", y)
    lbl = sub(tr, "Label")
    sub(lbl, "X", 10)
    sub(lbl, "Y", 0)
    sub(tr, "PublicFlag", "false")
    sub(tr, "PresentationFlag", "true")
    sub(tr, "ShowLabel", "false")
    sub(tr, "Source", src_id)
    sub(tr, "Target", dst_id)
    props = sub(tr, "Properties")
    sub(props, "TriggerType", "message")
    sub(props, "MessageType", "String")
    sub(props, "MessageMode", "EQUALS")
    sub(props, "Message", message_literal)
    return tr


def add_sd_stock(aoc, id_gen, name, init_val, x, y):
    variables = ensure_child(aoc, "Variables")
    v = sub(variables, "Variable", attrib={"Class": "StockVariable"})
    vid = id_gen.next()
    sub(v, "Id", vid)
    sub(v, "Name", name)
    sub(v, "X", x)
    sub(v, "Y", y)
    lbl = sub(v, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", -20)
    sub(v, "PublicFlag", "false")
    sub(v, "PresentationFlag", "true")
    sub(v, "ShowLabel", "true")
    props = sub(v, "Properties", attrib={"Array": "false"})
    sub(props, "EquationStyle", "classic")
    sub(props, "Width", 60)
    sub(props, "Height", 40)
    sub(props, "InitialValue", init_val)
    return vid


def add_sd_flow(aoc, id_gen, name, formula, x, y, src_id, dst_id):
    variables = ensure_child(aoc, "Variables")
    v = sub(variables, "Variable", attrib={"Class": "Flow"})
    vid = id_gen.next()
    sub(v, "Id", vid)
    sub(v, "Name", name)
    sub(v, "X", x)
    sub(v, "Y", y)
    lbl = sub(v, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", -20)
    sub(v, "PublicFlag", "false")
    sub(v, "PresentationFlag", "true")
    sub(v, "ShowLabel", "true")
    props = sub(v, "Properties", attrib={"SourceId": src_id, "TargetId": dst_id})
    sub(props, "Formula", formula)
    return vid


def add_sd_aux(aoc, id_gen, name, formula, x, y):
    variables = ensure_child(aoc, "Variables")
    v = sub(variables, "Variable", attrib={"Class": "AuxVariable"})
    vid = id_gen.next()
    sub(v, "Id", vid)
    sub(v, "Name", name)
    sub(v, "X", x)
    sub(v, "Y", y)
    lbl = sub(v, "Label")
    sub(lbl, "X", 0)
    sub(lbl, "Y", -20)
    sub(v, "PublicFlag", "false")
    sub(v, "PresentationFlag", "true")
    sub(v, "ShowLabel", "true")
    props = sub(v, "Properties")
    sub(props, "Formula", formula)
    return vid


def add_sd_link(aoc, id_gen, src_id, dst_id):
    deps = ensure_child(aoc, "Dependences")
    link = sub(deps, "Link", attrib={"SourceId": src_id, "TargetId": dst_id, "Polarity": "null"})
    sub(link, "Id", id_gen.next())
    sub(link, "Height", 20.0)
    sub(link, "PolarityPosition", "0.95")
    return link
