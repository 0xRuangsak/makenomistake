from mnm.grading import grade


def g(ans, gold, t):
    return grade(ans, gold, t)["correct"]


def test_int():
    assert g("49734", "49734", "int")
    assert g(" 49,734. ", "49734", "int")
    assert g("`-8`", "-8", "int")
    assert g("−8", "-8", "int")
    assert not g("49735", "49734", "int")
    assert not g("x = 8", "8", "int")
    assert not grade("about 8", "8", "int")["parse_ok"]


def test_intlist():
    assert g("-13,13", "-13,13", "intlist")
    assert g("x = -13, y = 13", "-13,13", "intlist")
    assert not g("13,-13", "-13,13", "intlist")


def test_fraction():
    assert g("4/15", "4/15", "fraction")
    assert g("8/30", "4/15", "fraction")  # value equality
    assert g("\\frac{4}{15}", "4/15", "fraction")
    assert not g("0.2667", "4/15", "fraction")


def test_bool_name_str():
    assert g("true", "True", "bool") and g("False.", "False", "bool")
    assert not g("yes", "True", "bool")
    assert g("hugo", "Hugo", "name") and g("Hugo.", "Hugo", "name")
    assert g('"nzztoclml"', "nzztoclml", "str")
    assert not g("Nzztoclml", "nzztoclml", "str")  # case-sensitive


def test_json():
    gold = '{"Gold": 51, "Red": 71}'
    assert g('{"Red": 71, "Gold": 51}', gold, "json")
    assert g('```json\n{"Red": 71, "Gold": 51}\n```', gold, "json")
    assert not g('{"Red": 71}', gold, "json")
    assert not g("not json", gold, "json")


def test_non_string_answer():
    assert not g(None, "1", "int")


def test_namelist_and_pyout():
    assert g("Omar, Jun, Chen", "Omar,Jun,Chen", "namelist")
    assert g("1. Omar 2. Jun 3. Chen", "Omar,Jun,Chen", "namelist")  # numbering ignored, order kept
    assert not g("Jun,Omar,Chen", "Omar,Jun,Chen", "namelist")
    assert g("[1,2, 3]", "[1, 2, 3]", "pyout")
    assert g("12 2 [160, 80]", "12 2 [160, 80]", "pyout")
    assert not g("122 [160, 80]", "12 2 [160, 80]", "pyout")
