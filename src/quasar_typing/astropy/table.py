__all__ = [
    "ColumnType",
    "QTableType",
    "RowType",
    "TableType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from astropy.table.column import Column
    from astropy.table.row import Row
    from astropy.table.table import QTable, Table

    class TableType(Table): ...
    class QTableType(QTable): ...
    class RowType(Row): ...
    class ColumnType(Column): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type TableType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.table.table", "Table"),
    ]
    type QTableType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.table.table", "QTable"),
    ]
    type RowType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.table.row", "Row"),
    ]
    type ColumnType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.table.column", "Column"),
    ]