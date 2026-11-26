__all__ = [
    "BackendType",
    "EnsembleSamplerType",
    "HDFBackendType",
    "MoveType"
]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import (
    check_module,
    isinstance_validator_lazy,
)

check_module("emcee", "quasar_typing.emcee")

if TYPE_CHECKING:
    from emcee.backends.backend import Backend
    from emcee.ensemble import EnsembleSampler
    from emcee.moves.move import Move
    type HDFBackendType = Any
    type BackendType = Backend
    type EnsembleSamplerType = EnsembleSampler
    type MoveType = Move
else:
    type BackendType = Annotated[
        Any,
        isinstance_validator_lazy("emcee.backends.backend", "Backend"),
    ]
    type EnsembleSamplerType = Annotated[
        Any,
        isinstance_validator_lazy("emcee.ensemble", "EnsembleSampler"),
    ]
    type MoveType = Annotated[
        Any,
        isinstance_validator_lazy("emcee.moves.move", "Move"),
    ]


type HDFBackendType = Annotated[
    BackendType, 
    isinstance_validator_lazy("emcee.backends.hdf", "HDFBackend"),
]