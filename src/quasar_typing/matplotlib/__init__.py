import sys
from typing import TYPE_CHECKING

from lazy_imports import LazyImporter

from quasar_typing.utils import check_module

check_module("matplotlib", "quasar_typing.matplotlib")

_import_structure: dict[str, list[str]] = {
    "artist": [
        "ArtistType",
    ],
    "axes": [
        "AxesType",
    ],
    "axis": [
        "AxisType",
        "SecondaryAxisType",
    ],
    "collections": [
        "FillBetweenPolyCollectionType",
        "LineCollectionType",
        "PathCollectionType",
        "PolyCollectionType",
    ],
    "colorbar": [
        "ColorbarType",
    ],
    "colors": [
        "ColormapType",
        "NormalizeType",
    ],
    "container": [
        "BarContainerType",
        "ErrorbarContainerType",
    ],
    "figure": [
        "FigureType",
        "SubFigureType",
    ],
    "legend": [
        "LegendType",
    ],
    "lines": [
        "Line2DType",
    ],
    "patches": [
        "PatchType",
        "RectangleType",
    ],
    "rc": [
        "RcParamsType",
    ],
    "text": [
        "AnnotationType",
        "TextType",
    ],
}

if TYPE_CHECKING:
    from .artist import ArtistType  # noqa: F401
    from .axes import AxesType  # noqa: F401
    from .axis import AxisType, SecondaryAxisType  # noqa: F401
    from .collections import (  # noqa: F401
        FillBetweenPolyCollectionType,
        LineCollectionType,
        PathCollectionType,
        PolyCollectionType,
    )
    from .colorbar import ColorbarType  # noqa: F401
    from .colors import (  # noqa: F401
        ColormapType,
        NormalizeType,
    )
    from .container import (  # noqa: F401
        BarContainerType,
        ErrorbarContainerType,
    )
    from .figure import (  # noqa: F401
        FigureType,
        SubFigureType,
    )
    from .legend import LegendType  # noqa: F401
    from .lines import Line2DType  # noqa: F401
    from .patches import (  # noqa: F401
        PatchType,
        RectangleType,
    )
    from .rc import RcParamsType  # noqa: F401
    from .text import (  # noqa: F401
        AnnotationType,
        TextType,
    )
else:
    sys.modules[__name__] = LazyImporter(
        __name__,
        __file__,
        _import_structure,
    )
