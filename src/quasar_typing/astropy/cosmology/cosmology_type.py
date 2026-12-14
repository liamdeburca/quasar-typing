__all__ = ["CosmologyType"]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from astropy.cosmology import Cosmology

    type CosmologyType = Cosmology
else:
    from quasar_typing.utils import isinstance_validator_lazy

    type CosmologyType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.cosmology", "Cosmology"),
    ]
