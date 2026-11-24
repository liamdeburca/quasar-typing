__all__ = ["CosmologyType"]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import CannotInstantiate, isinstance_validator_lazy

if TYPE_CHECKING:
    from astropy.cosmology import Cosmology

    class CosmologyType(Cosmology, CannotInstantiate): ...
else:
    type CosmologyType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.cosmology", "Cosmology"),
    ]