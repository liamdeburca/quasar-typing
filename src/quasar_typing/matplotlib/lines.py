__all__ = [
    "Line2DType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.lines import Line2D
    class Line2DType(Line2D): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type Line2DType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.lines", "Line2D"
        ),
    ]
