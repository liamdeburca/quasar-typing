__all__ = [
    "RVContinuous",
    "RVContinuousFrozen",
    "RVHistogram",
]
from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from scipy.stats import rv_continuous, rv_histogram
    from scipy.stats._distn_infrastructure import rv_continuous_frozen
    
    class RVContinuous(rv_continuous): ...
    class RVContinuousFrozen(rv_continuous_frozen): ...
    class RVHistogram(rv_histogram): ...
else:
    from quasar_typing.utils import (
        isinstance_validator_lazy,
        simple_coersion_validator_lazy,
    )
    type RVHistogram = Annotated[
        Any,
        simple_coersion_validator_lazy("scipy.stats", "rv_histogram"),
        isinstance_validator_lazy("scipy.stats", "rv_histogram"),
    ]
    type RVContinuous = Annotated[
        Any,
        isinstance_validator_lazy("scipy.stats", "rv_continuous"),
    ]
    type RVContinuousFrozen = Annotated[
        Any,
        isinstance_validator_lazy(
            "scipy.stats._distn_infrastructure", 
            "rv_continuous_frozen"
        ),
    ]