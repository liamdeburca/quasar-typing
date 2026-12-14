__all__ = [
    "Declination",
    "Distance",
    "LogProbability",
    "Percentage",
    "PolynomialOrder",
    "Probability",
    "Redshift",
    "RightAscension",
    "Uncertainty",
    "WindowSize",
]

from typing import Annotated

from quasar_typing.utils import _error, after_validator_decorator


def validate_ge(ge_than: float):
    def validator(value: float) -> float:
        if value < ge_than:
            raise _error(
                f"Value {value} must be greater than or equal to {ge_than}"
            )
        return value

    return after_validator_decorator(validator)


def validate_le(le_than: float):
    def validator(value: float) -> float:
        if value > le_than:
            raise _error(
                f"Value {value} must be less than or equal to {le_than}"
            )
        return value

    return after_validator_decorator(validator)


def validate_gt(gt_than: float):
    def validator(value: float) -> float:
        if value <= gt_than:
            raise _error(f"Value {value} must be greater than {gt_than}")
        return value

    return after_validator_decorator(validator)


def validate_lt(lt_than: float):
    def validator(value: float) -> float:
        if value >= lt_than:
            raise _error(f"Value {value} must be less than {lt_than}")
        return value

    return after_validator_decorator(validator)


@after_validator_decorator
def validate_isfinite(value: float) -> float:
    from math import isfinite

    if not isfinite(value):
        raise _error(f"Value {value} must be finite")
    return value


@after_validator_decorator
def validate_is_odd(value: int) -> int:
    from pydantic_core import PydanticCustomError

    if value % 2 == 0:
        raise PydanticCustomError(
            "validation_error",
            "Value must be odd",
        )
    return value


type RightAscension = Annotated[
    float,
    validate_isfinite,
    validate_ge(0.0),
    validate_lt(360.0),
]
type Declination = Annotated[
    float,
    validate_isfinite,
    validate_ge(-90.0),
    validate_le(90.0),
]
type Redshift = Annotated[
    float,
    validate_isfinite,
    validate_ge(0.0),
]
type Distance = Annotated[
    float,
    validate_isfinite,
    validate_ge(0.0),
]
type Probability = Annotated[
    float,
    validate_isfinite,
    validate_ge(0.0),
    validate_le(1.0),
]
type Percentage = Annotated[
    float,
    validate_isfinite,
    validate_ge(0.0),
    validate_le(100.0),
]
type LogProbability = Annotated[
    float,
    validate_isfinite,
    validate_le(0.0),
]
type Uncertainty = Annotated[
    float,
    validate_isfinite,
    validate_ge(0.0),
]
type WindowSize = Annotated[
    int,
    validate_isfinite,
    validate_gt(0),
    validate_is_odd,
]
type PolynomialOrder = Annotated[
    int,
    validate_ge(0),
    validate_isfinite,
]
