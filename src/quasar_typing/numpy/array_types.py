"""Type aliases for numpy arrays and related types."""

from typing import Annotated, ClassVar, Literal

from . import validators
from .array import (
    BooleanArray,
    FloatingArray,
    IntegerArray,
)

# Float Arrays - _subdtype_of is "floating"

class FloatArray(FloatingArray):
    _shape: ClassVar[type[tuple[int, ...]]] = tuple[int, ...]
    _dtype: ClassVar[Literal["f8"] | type] = "f8"

class FloatVector(FloatingArray):
    _shape: ClassVar[type[tuple[int]]] = tuple[int]
    _dtype: ClassVar[Literal["f8"] | type] = "f8"

class FloatMatrix(FloatingArray):
    _shape: ClassVar[type[tuple[int, int]]] = tuple[int, int]
    _dtype: ClassVar[Literal["f8"] | type] = "f8"

class FloatCube(FloatingArray):
    _shape: ClassVar[type[tuple[int, int, int]]] = tuple[int, int, int]
    _dtype: ClassVar[Literal["f8"] | type] = "f8"

# Int Arrays - _subdtype_of is "integer"

class IntArray(IntegerArray):
    _shape: ClassVar[type[tuple[int, ...]]] = tuple[int, ...]
    _dtype: ClassVar[Literal["i8"] | type] = "i8"

class IntVector(IntegerArray):
    _shape: ClassVar[type[tuple[int]]] = tuple[int]
    _dtype: ClassVar[Literal["i8"] | type] = "i8"

class IntMatrix(IntegerArray):
    _shape: ClassVar[type[tuple[int, int]]] = tuple[int, int]
    _dtype: ClassVar[Literal["i8"] | type] = "i8"

class IntCube(IntegerArray):
    _shape: ClassVar[type[tuple[int, int, int]]] = tuple[int, int, int]
    _dtype: ClassVar[Literal["i8"] | type] = "i8"

# Bool Arrays - _subdtype_of is "bool_"

class BoolArray(BooleanArray):
    _shape: ClassVar[type[tuple[int, ...]]] = tuple[int, ...]
    _dtype: ClassVar[Literal["?"] | type] = "?"

class BoolVector(BooleanArray):
    _shape: ClassVar[type[tuple[int]]] = tuple[int]
    _dtype: ClassVar[Literal["?"] | type] = "?"

class BoolMatrix(BooleanArray):
    _shape: ClassVar[type[tuple[int, int]]] = tuple[int, int]
    _dtype: ClassVar[Literal["?"] | type] = "?"

class BoolCube(BooleanArray):
    _shape: ClassVar[type[tuple[int, int, int]]] = tuple[int, int, int]
    _dtype: ClassVar[Literal["?"] | type] = "?"

# Fittable Float Arrays

type FittableFloatArray = Annotated[
    FloatArray,
    validators.has_elements,
    validators.only_finites,
]
type FittableFloatVector = Annotated[
    FloatVector,
    validators.has_elements,
    validators.only_finites,
]
type FittableFloatMatrix = Annotated[
    FloatMatrix,
    validators.has_elements,
    validators.only_finites,
]
type FittableFloatCube = Annotated[
    FloatCube,
    validators.has_elements,
    validators.only_finites,
]

# Sorted Arrays

type SortedFloatVector = Annotated[
    FloatVector,
    validators.only_finites,
    validators.has_elements,
    validators.is_sorted,
]
type SortedIntVector = Annotated[
    IntVector,
    validators.only_finites,
    validators.has_elements,
    validators.is_sorted,
]
