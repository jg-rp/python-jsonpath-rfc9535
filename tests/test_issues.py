import sys

import pytest

import jsonpath_rfc9535 as jsonpath

_INT_MAX_STR_DIGITS = getattr(sys, "get_int_max_str_digits", lambda: 0)()
_LONG_INT_DIGITS = _INT_MAX_STR_DIGITS + 1 if _INT_MAX_STR_DIGITS else 4301
_SKIP_UNLIMITED_INT = pytest.mark.skipif(
    _INT_MAX_STR_DIGITS == 0, reason="integer string conversion is unlimited"
)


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
    with pytest.raises(jsonpath.JSONPathOverflowError):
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


@pytest.mark.parametrize(
    ("query", "expected_error"),
    [
        ("$[?@ == 1e309]", jsonpath.JSONPathOverflowError),
        ("$[?@ == -1e309]", jsonpath.JSONPathOverflowError),
        ("$[?@ == -1e400]", jsonpath.JSONPathOverflowError),
        pytest.param(
            "$[?@ == " + "1" * _LONG_INT_DIGITS + "]",
            jsonpath.JSONPathOverflowError,
            marks=_SKIP_UNLIMITED_INT,
        ),
        pytest.param(
            "$[" + "2" * _LONG_INT_DIGITS + "]",
            jsonpath.JSONPathIndexError,
            marks=_SKIP_UNLIMITED_INT,
        ),
    ],
)
def test_issue_45(
    query: str, expected_error: type[jsonpath.JSONPathError]
) -> None:
    try:
        jsonpath.find(query, [1])
    except expected_error:
        return
    except jsonpath.JSONPathError as exc:
        print("ISSUE45_REGRESSION_FAILURE")
        pytest.fail(f"wrong JSONPathError subclass: {type(exc).__name__}")
    except (OverflowError, ValueError) as exc:
        print("ISSUE45_REGRESSION_FAILURE")
        pytest.fail(f"uncaught {type(exc).__name__}: {exc}")

    print("ISSUE45_REGRESSION_FAILURE")
    pytest.fail(f"did not raise {expected_error.__name__}")
