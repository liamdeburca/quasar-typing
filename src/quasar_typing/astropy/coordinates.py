__all__ = ["SkyCoordType"]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from astropy.coordinates.sky_coordinate import SkyCoord
    class SkyCoordType(SkyCoord): ...
else:
    from quasar_typing.utils import (
        isinstance_validator_lazy,
        simple_dict_coersion_validator_lazy,
        simple_tuple_coersion_validator_lazy,
    )

    _module_and_name = (
        "astropy.coordinates.sky_coordinate",
        "SkyCoord"
    )

    type SkyCoordType = Annotated[
        Any,
        simple_tuple_coersion_validator_lazy(*_module_and_name),
        simple_dict_coersion_validator_lazy(*_module_and_name),
        isinstance_validator_lazy(*_module_and_name)
    ]
