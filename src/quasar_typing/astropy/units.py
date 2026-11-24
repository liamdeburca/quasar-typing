__all__ = ["CompositeUnitType", "QuantityType", "UnitType"]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import (
    CannotInstantiate,
    isinstance_validator_lazy,
    simple_coersion_validator_lazy,
)

if TYPE_CHECKING:
    from astropy.units.core import CompositeUnit, Unit
    from astropy.units.quantity import Quantity

    class UnitType(Unit, CannotInstantiate): ...
    class CompositeUnitType(CompositeUnit, CannotInstantiate): ...
    class QuantityType(Quantity, CannotInstantiate): ...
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
