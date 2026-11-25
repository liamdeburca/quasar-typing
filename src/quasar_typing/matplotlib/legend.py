__all__ = [
    "LegendType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.legend import Legend
    class LegendType(Legend): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type LegendType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.legend", "Legend"
        ),
    ]
