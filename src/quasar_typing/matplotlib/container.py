__all__ = [
    "BarContainerType",
    "ErrorbarContainerType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.container import BarContainer, ErrorbarContainer
    class BarContainerType(BarContainer): ...
    class ErrorbarContainerType(ErrorbarContainer): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type BarContainerType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.container", "BarContainer"
        ),
    ]
    type ErrorbarContainerType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.container", "ErrorbarContainer"
        ),
    ]
