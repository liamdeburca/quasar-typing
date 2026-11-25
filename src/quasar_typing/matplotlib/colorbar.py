__all__ = [
    "ColorbarType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.colorbar import Colorbar
    class ColorbarType(Colorbar): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type ColorbarType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.colorbar", "Colorbar"
        ),
    ]
