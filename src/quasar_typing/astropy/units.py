__all__ = ["CompositeUnitType", "QuantityType", "UnitType"]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import (
    isinstance_validator_lazy,
    simple_coersion_validator_lazy,
)

if TYPE_CHECKING:
    from astropy.units.core import CompositeUnit, Unit
    from astropy.units.quantity import Quantity

    type UnitType = Unit
    type CompositeUnitType = CompositeUnit
    type QuantityType = Quantity
else:
    type UnitType = Annotated[
        Any,
        simple_coersion_validator_lazy("astropy.units", "Unit"),
    ]
    type CompositeUnitType = Annotated[
        Any,
        simple_coersion_validator_lazy("astropy.units", "CompositeUnit"),
    ]
    type QuantityType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.units.quantity", "Quantity"),
    ]
