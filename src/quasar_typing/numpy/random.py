__all__ = [
    "RandomStateType",
    "StrictRandomStateType",
]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import (
    isinstance_validator_lazy,
    simple_coersion_validator_lazy,
)

if TYPE_CHECKING:
    from numpy.random import RandomState
    type StrictRandomStateType = RandomState
    type RandomStateType = RandomState
else:
    type StrictRandomStateType = Annotated[
        Any,
        isinstance_validator_lazy("numpy.random", "RandomState")
    ]
    type RandomStateType = Annotated[
        Any, 
        simple_coersion_validator_lazy("numpy.random", "RandomState"),
    ]

