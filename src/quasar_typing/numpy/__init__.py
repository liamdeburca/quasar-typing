import sys
from typing import TYPE_CHECKING

from lazy_imports import LazyImporter

from quasar_typing.utils import check_module

check_module("numpy", "quasar_typing.numpy")

_import_structure: dict[str, list[str]] = {
    "array": [
        "Array",
        "BooleanArray",
        "FloatingArray",
        "IntegerArray",
        "StrArray",
    ],
    "array_types": [
        "FloatArray",
        "FloatVector",
        "FloatMatrix",
        "FloatCube",
        
        "IntArray",
        "IntVector",
        "IntMatrix",
        "IntCube",

        "BoolArray",
        "BoolVector",
        "BoolMatrix",
        "BoolCube",


        "FittableFloatArray",
        "FittableFloatVector",
        "FittableFloatMatrix",
        "FittableFloatCube",

        "SortedFloatVector",
        "SortedIntVector",
    ],
    "coords_tuple": [
        "CoordsTuple",
        "FittableCoordsTuple",
        "SpectrumCoordsTuple",
    ],
    "random": [
        "RandomStateType",
        "StrictRandomStateType",
    ]
}

if TYPE_CHECKING:
    from .array import (  # noqa: F401
        Array,
        BooleanArray,
        FloatingArray,
        IntegerArray,
        StrArray,
    )
    from .array_types import (  # noqa: F401
        BoolArray,
        BoolCube,
        BoolMatrix,
        BoolVector,
        FittableFloatArray,
        FittableFloatCube,
        FittableFloatMatrix,
        FittableFloatVector,
        FloatCube,
        FloatMatrix,
        FloatVector,
        IntArray,
        IntCube,
        IntMatrix,
        IntVector,
        SortedFloatVector,
        SortedIntVector,
    )
    from .coords_tuple import (  # noqa: F401
        CoordsTuple,
        FittableCoordsTuple,
        SpectrumCoordsTuple,
    )
    from .random import (  # noqa: F401
        RandomStateType,
        StrictRandomStateType,
    )
else:
    sys.modules[__name__] = LazyImporter(
        __name__,
        __file__,
        _import_structure,
    )
