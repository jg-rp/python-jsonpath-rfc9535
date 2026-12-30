import pytest

import jsonpath_rfc9535 as jsonpath


def test_issue_13() -> None:
    # This was failing with "unbalanced parentheses".
    _q = jsonpath.compile("$[? count(@.likes[? @.location]) > 3]")


def test_issue_21() -> None:
    data = {"foo": {"bar": {"baz": 42}}}
    node = jsonpath.find_one("$.foo.bar.baz", data)

    expected = 42
    assert node is not None
    assert node.value == expected
    assert data["foo"]["bar"]["baz"] == expected

    new_value = 99
    node.value = new_value
    assert node.value == new_value
    assert data["foo"]["bar"]["baz"] == new_value

    parent = node.parent()
    assert parent is not None
    assert parent.value == {"baz": new_value}
    assert parent.value["baz"] == new_value  # type: ignore


def test_issue_24() -> None:
    data = {"\u001f": 1, "é": 2}

    assert jsonpath.findall("$['\\u001f']", data) == [1]
    assert jsonpath.findall("$['\\u00e9']", data) == [2]
    assert jsonpath.findall("$['\\u00E9']", data) == [2]


def test_issue_25() -> None:
    with pytest.raises(jsonpath.JSONPathSyntaxError):
        assert jsonpath.compile("$.a-b")

    assert jsonpath.findall("$.😀", {"😀": 1}) == [1]
    assert jsonpath.findall("$['😀']", {"😀": 1}) == [1]


def test_issue_26() -> None:
    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[1,]")

    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[1, ]")

    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[ 1, ]")


def test_issue_27() -> None:
    assert jsonpath.findall("$[?@ > false]", [0, 1, True, False]) == []
    assert jsonpath.findall("$[?@ < true]", [0, 1, True]) == []
    assert jsonpath.findall("$[?@ >= 0]", [True, False, 0]) == [0]


def test_issue_32() -> None:
    class MyDict(dict[str, object]):
        pass

    class MyList(list[object]):
        pass

    data = MyDict(
        {
            "users": MyList(
                [
                    {"id": "usr_101", "name": "Alice", "status": "pending"},
                    {"id": "usr_102", "name": "Bob", "status": "active"},
                    {"id": "usr_103", "name": "Charlie", "status": "pending"},
                ]
            ),
        }
    )

    expr = "$.users[?@.status == 'pending'].name"

    assert jsonpath.findall(expr, data) == ["Alice", "Charlie"]
    assert jsonpath.find(expr, data).values() == ["Alice", "Charlie"]


def test_issue_37() -> None:
    jsonpath.find("$" + ".a" * 1000, {})
    jsonpath.find("$" + "..a" * 1000, {})


def test_issue_38() -> None:
    with pytest.raises(jsonpath.JSONPathValueError):
        jsonpath.compile("$[?@ == 1e400]")


def test_issue_39() -> None:
    jsonpath.compile("$[?@ == 0e1]")
    jsonpath.compile("$[?@ == 0E1]")
    jsonpath.compile("$[?@ == 0e-0027]")

    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[?@ == -01]")

    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[?@ == -00.5]")

    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[?@ == -01e1]")


def test_issue_41() -> None:
    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[?(@.a)==1]")

    with pytest.raises(jsonpath.JSONPathTypeError):
        jsonpath.compile("$[?(1)==1]")

    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[?(@.a==1)==true]")

    with pytest.raises(jsonpath.JSONPathSyntaxError):
        jsonpath.compile("$[?!!@]")

    with pytest.raises(jsonpath.JSONPathTypeError):
        jsonpath.compile("$[?!true]")

    with pytest.raises(jsonpath.JSONPathTypeError):
        jsonpath.compile("$[?!(true)]")

    jsonpath.compile("$[?!((true==true))]")


def test_issue_40() -> None:
    jsonpath.compile("$.a中")


def test_issue_42() -> None:
    # `length` must be compared
    with pytest.raises(jsonpath.JSONPathTypeError):
        jsonpath.compile("$[?!length(@)]")


def test_issue_45() -> None:
    with pytest.raises(jsonpath.JSONPathValueError):
        jsonpath.compile("$[?@ == -1e309]")

    with pytest.raises(jsonpath.JSONPathValueError):
        jsonpath.compile("$[?@ == " + "1" * 4301 + "]")

    with pytest.raises(jsonpath.JSONPathValueError):
        jsonpath.compile("$[" + "2" * 4301 + "]")


def test_issue_49() -> None:
    with pytest.raises(jsonpath.JSONPathError):
        jsonpath.compile("")

    try:
        jsonpath.compile("")
    except jsonpath.JSONPathError as err:
        assert str(err) == "unexpected empty query"


def test_issue_50() -> None:
    data: list[object] = [
        {"id": "scalar", "a": False, "b": 0},
        {"id": "array", "a": [False], "b": [0]},
        {"id": "object", "a": {"n": 1}, "b": {"n": True}},
        {"id": "equal", "a": [False], "b": [False]},
    ]

    query = "$[?@.a == @.b].id"

    assert jsonpath.find(query, data).values() == ["equal"]


def test_issue_53() -> None:
    assert str(jsonpath.compile("$[?!(@.a == 1)]")) == "$[?!(@['a'] == 1)]"
    assert str(jsonpath.compile("$[?!(@.a != 1)]")) == "$[?!(@['a'] != 1)]"
    assert str(jsonpath.compile("$[?!(@.a < 1)]")) == "$[?!(@['a'] < 1)]"
    assert str(jsonpath.compile("$[?!(@.a <= 1)]")) == "$[?!(@['a'] <= 1)]"
    assert str(jsonpath.compile("$[?!(@.a > 1)]")) == "$[?!(@['a'] > 1)]"
    assert str(jsonpath.compile("$[?(!(@.a >= 1))]")) == "$[?!(@['a'] >= 1)]"
