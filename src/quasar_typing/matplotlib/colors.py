__all__ = [
    "ColormapType",
    "NormalizeType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.colors import Colormap, Normalize
    class ColormapType(Colormap): ...
    class NormalizeType(Normalize): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type ColormapType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.colors", "Colormap"
        ),
    ]
    type NormalizeType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.colors", "Normalize"
        ),
    ]
