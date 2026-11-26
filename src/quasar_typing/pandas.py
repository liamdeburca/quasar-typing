__all__ = [
    "DataFrameType",
    "StrictDataFrameType",
]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import check_module

check_module("pandas", "quasar_typing.pandas")


if TYPE_CHECKING:
    from pandas import DataFrame
    type StrictDataFrameType = DataFrame
    type DataFrameType = DataFrame
else:
    from quasar_typing.utils import (
        isinstance_validator_lazy,
        simple_coersion_validator_lazy,
    )
    type StrictDataFrameType = Annotated[
        Any,
        isinstance_validator_lazy("pandas", "DataFrame")
    ]
    type DataFrameType = Annotated[
        StrictDataFrameType, 
        simple_coersion_validator_lazy("pandas", "DataFrame"),
    ]