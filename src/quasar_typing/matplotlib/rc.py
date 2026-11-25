"""
The class of ``matplotlib.rcParams`` (not a mapping of settings).
"""

__all__ = [
    "RcParamsType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib import RcParams
    class RcParamsType(RcParams): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type RcParamsType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib", "RcParams"
        ),
    ]
