__all__ = [
    "AxisType",
    "SecondaryAxisType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.axes._secondary_axes import SecondaryAxis
    from matplotlib.axis import Axis
    type AxisType = Axis
    type SecondaryAxisType = SecondaryAxis
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type AxisType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.axis", "Axis"
        ),
    ]
    type SecondaryAxisType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.axes._secondary_axes", "SecondaryAxis"
        ),
    ]
