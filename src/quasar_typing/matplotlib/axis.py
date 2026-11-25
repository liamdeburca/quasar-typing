__all__ = [
    "AxisType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.axis import Axis
    class AxisType(Axis): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type AxisType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.axis", "Axis"
        ),
    ]
