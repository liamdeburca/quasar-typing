from typing import Annotated

from quasar_typing.astropy import QuantityType

from . import validators
from .array_types import (
    FittableFloatVector,
    FloatVector,
    SortedFloatVector,
)

type CoordsTuple = Annotated[
    tuple[
        FloatVector | QuantityType, 
        FloatVector | QuantityType, 
        FloatVector | QuantityType,
    ],
    validators.all_same_shape,
]

type SpectrumCoordsTuple = Annotated[
    tuple[SortedFloatVector, FloatVector, FloatVector],
    validators.all_same_shape,
]

type FittableCoordsTuple = Annotated[
    tuple[SortedFloatVector, FittableFloatVector, FittableFloatVector],
    validators.all_same_shape,
]