__all__ = ["SkyCoordType"]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from astropy.coordinates.sky_coordinate import SkyCoord
    type SkyCoordType = SkyCoord
else:
    from quasar_typing.utils import (
        dict_coersion_validator_lazy,
        isinstance_validator_lazy,
        tuple_coersion_validator_lazy,
    )

    _module_and_name = (
        "astropy.coordinates.sky_coordinate",
        "SkyCoord"
    )

    type SkyCoordType = Annotated[
        Any,
        tuple_coersion_validator_lazy(*_module_and_name),
        dict_coersion_validator_lazy(*_module_and_name),
        isinstance_validator_lazy(*_module_and_name)
    ]
