import sys
from importlib.util import find_spec
from typing import TYPE_CHECKING

from lazy_imports import LazyImporter

if find_spec("astropy") is None:
    raise ImportError("quasar_typing.astropy requires astropy")

_import_structure: dict[str, list[str]] = {
    "coordinates": [
        "SkyCoordType",
    ],
    "cosmology.cosmology_name": [
        "CosmologyName",
        "StrictCosmologyName"
    ],
    "cosmology.cosmology_type": [
        "CosmologyType"
    ],
    "fits": [
        "BinTableHDUType",
        "HDUListType",
        "ImageHDUType",
        "PrimaryHDUType"
    ],
    "modeling": [
        "CompoundModelType", 
        "Fittable1DModelType", 
        "ModelType", 
        "ParameterType",
    ],
    "table": [
        "ColumnType",
        "QTableType",
        "RowType",
        "TableType",
    ],
    "units": [
        "CompositeUnitType", "QuantityType", "UnitType"
    ]
}

if TYPE_CHECKING:
    from .coordinates import SkyCoordType  # noqa: F401
    from .cosmology import (  # noqa: F401
        CosmologyName,
        CosmologyType,
        StrictCosmologyName,
    )
    from .fits import (  # noqa: F401
        BinTableHDUType,
        HDUListType,
        ImageHDUType,
        PrimaryHDUType,
    )
    from .modeling import (  # noqa: F401
        CompoundModelType,
        Fittable1DModelType,
        ModelType,
        ParameterType,
    )
    from .table import ColumnType, QTableType, RowType, TableType  # noqa: F401
    from .units import CompositeUnitType, QuantityType, UnitType  # noqa: F401
else:
    sys.modules[__name__] = LazyImporter(
        __name__,
        __file__,
        _import_structure,
    )