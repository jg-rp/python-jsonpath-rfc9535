from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, TypeGuard

if TYPE_CHECKING:

    def IS_JSON_OBJECT(obj: object) -> TypeGuard[Mapping[str, object]]: ...
    def IS_JSON_ARRAY(obj: object) -> TypeGuard[Sequence[object]]: ...


def deep_equal(left: object, right: object) -> bool:
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right

    if IS_JSON_OBJECT(left) and IS_JSON_OBJECT(right):
        return left.keys() == right.keys() and all(
            deep_equal(left[k], right[k]) for k in left
        )

    if IS_JSON_ARRAY(left) and IS_JSON_ARRAY(right):
        return len(left) == len(right) and all(
            deep_equal(x, y) for x, y in zip(left, right)
        )

    return left == right
