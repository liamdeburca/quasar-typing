__all__ = [
    "DataFrameType",
    "StrictDataFrameType",
]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import (
    check_module,
    isinstance_validator_lazy,
    simple_coersion_validator_lazy,
)

check_module("pandas", "quasar_typing.pandas")

if TYPE_CHECKING:
    from pandas import DataFrame
    class StrictDataFrameType(DataFrame): ...
else:
    type StrictDataFrameType = Annotated[
        Any,
        isinstance_validator_lazy("pandas", "DataFrame")
    ]

type DataFrameType = Annotated[
    StrictDataFrameType, 
    simple_coersion_validator_lazy("pandas", "DataFrame"),
]