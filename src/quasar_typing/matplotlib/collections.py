"""
``FillBetweenPolyCollectionType`` requires matplotlib >= 3.10; on older
versions ``fill_between`` returns a plain ``PolyCollection`` and validation
against it fails.
"""

__all__ = [
    "FillBetweenPolyCollectionType",
    "LineCollectionType",
    "PathCollectionType",
    "PolyCollectionType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.collections import (
        FillBetweenPolyCollection,
        LineCollection,
        PathCollection,
        PolyCollection,
    )
    class FillBetweenPolyCollectionType(FillBetweenPolyCollection): ...
    class LineCollectionType(LineCollection): ...
    class PathCollectionType(PathCollection): ...
    class PolyCollectionType(PolyCollection): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type FillBetweenPolyCollectionType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.collections", "FillBetweenPolyCollection"
        ),
    ]
    type LineCollectionType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.collections", "LineCollection"
        ),
    ]
    type PathCollectionType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.collections", "PathCollection"
        ),
    ]
    type PolyCollectionType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.collections", "PolyCollection"
        ),
    ]
