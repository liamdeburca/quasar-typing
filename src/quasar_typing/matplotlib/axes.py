__all__ = [
    "AxesType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    class AxesType(Axes): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type AxesType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.axes", "Axes"
        ),
    ]
