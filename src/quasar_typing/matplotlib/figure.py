__all__ = [
    "FigureType",
    "SubFigureType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.figure import Figure, SubFigure
    class FigureType(Figure): ...
    class SubFigureType(SubFigure): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type FigureType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.figure", "Figure"
        ),
    ]
    type SubFigureType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.figure", "SubFigure"
        ),
    ]
