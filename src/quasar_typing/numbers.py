__all__ = [
    "Declination",
    "Distance",
    "PolynomialOrder",
    "Redshift",
    "RightAscension",
    "WindowSize",
]

from typing import Annotated

from pydantic import Field, NonNegativeInt, PositiveInt

from quasar_typing.utils import after_validator_decorator

type RightAscension = Annotated[float, Field(ge=0.0, lt=360.0)]
type Declination = Annotated[float, Field(ge=-90.0, le=90.0)]
type Redshift = Annotated[float, Field(ge=0.0)]
type Distance = Annotated[float, Field(ge=0.0)]

@after_validator_decorator
def validate_is_odd(value: int) -> int:
    from pydantic_core import PydanticCustomError
    if value % 2 == 0:
        raise PydanticCustomError(
            "validation_error",
            "Value must be odd",
        )
    return value

type WindowSize = Annotated[PositiveInt, validate_is_odd]
type PolynomialOrder = NonNegativeInt