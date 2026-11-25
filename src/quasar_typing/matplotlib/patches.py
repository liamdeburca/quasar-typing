__all__ = [
    "PatchType",
    "RectangleType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.patches import Patch, Rectangle
    class PatchType(Patch): ...
    class RectangleType(Rectangle): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type PatchType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.patches", "Patch"
        ),
    ]
    type RectangleType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.patches", "Rectangle"
        ),
    ]
