__all__ = [
    "BalmerSeriesTemplateName",
    "BootstrapType",
    "FWHMStrategy",
    "FluxComponent",
    "FluxContributions",
    "HostGalaxyTemplateName",
    "LawName",
    "LineType",
    "MCMCSamplingMethod",
    "MapName",
    "Method",
    "ModelName",
    "ParameterName",
    "Scale",
    "Suffix",
    "TemplateName",
    "Variant",
]
from typing import TYPE_CHECKING, Annotated, Literal

if TYPE_CHECKING:
    type Method = str | Literal["bootstrap"]
    type FWHMStrategy = str | Literal["narrowest", "average", "widest"]
    type Scale = str | Literal["global", "semilocal", "local"]
    type Variant = str | Literal["spectrum", "standard", "flexible", "rigid"]
    type BootstrapType = str | Literal["spectrum", "model", "frequentist"]
    type FluxComponent = str | Literal["pl", "fe", "ba", "hg", "em"]

    type Suffix = str | Literal["raw", "sc"]

    type MCMCSamplingMethod = str | Literal["fisher", "uniform"]

    type MapName = str | Literal["sfd", "csfd"]
    type LawName = str | Literal["ccm89", "o94"]

    type JSONExt = str | Literal[".json", ".yaml", ".yml", ".toml", ".toon"]

    type ModelName = str
    type ParameterName = str
    type TemplateName = str
    type BalmerSeriesTemplateName = str | Literal["sh1995"]
    type HostGalaxyTemplateName = str | Literal["bc2003"]
    type LineType = str | Literal["n", "b"]
else:
    from quasar_typing.utils import (
        _error,
        after_validator_decorator,
        before_validator_decorator,
    )

    @before_validator_decorator
    def coerce_to_simple_string(value: str) -> str:
        return str(value).strip().lower()


    @after_validator_decorator
    def validate_non_empty_string(value: str) -> str:
        if not value:
            raise _error("Value must be a non-empty string")
        return value
    

    type Method = Annotated[
        Literal["bootstrap"],
        coerce_to_simple_string,
    ]
    type FWHMStrategy = Annotated[
        Literal["narrowest", "average", "widest"],
        coerce_to_simple_string,
    ]
    type Scale = Annotated[
        Literal["global", "semilocal", "local"],
        coerce_to_simple_string,
    ]
    type Variant = Annotated[
        Literal["spectrum", "standard", "flexible", "rigid"],
        coerce_to_simple_string,
    ]
    type BootstrapType = Annotated[
        Literal["spectrum", "model", "frequentist"],
        coerce_to_simple_string,
    ]
    type FluxComponent = Annotated[
        Literal["pl", "fe", "ba", "hg", "em"],
        coerce_to_simple_string,
    ]
    type Suffix = Annotated[
        Literal["raw", "sc"],
        coerce_to_simple_string,
    ]
    type MCMCSamplingMethod = Annotated[
        Literal["fisher", "uniform"],
        coerce_to_simple_string,
    ]
    type MapName = Annotated[
        Literal["sfd", "csfd"], 
        coerce_to_simple_string,
    ]
    type LawName = Annotated[
        Literal["ccm89", "o94"],
        coerce_to_simple_string,
    ]
    type JSONExt = Annotated[
        Literal[".json", ".yaml", ".yml", ".toml", ".toon"],
        coerce_to_simple_string,
    ]

    type ModelName = Annotated[
        str, 
        coerce_to_simple_string,
        validate_non_empty_string,
    ]
    type ParameterName = Annotated[
        str,
        coerce_to_simple_string,
        validate_non_empty_string,
    ]
    type TemplateName = Annotated[
        str,
        coerce_to_simple_string,
        validate_non_empty_string,
    ]
    type BalmerSeriesTemplateName = Annotated[
        Literal["sh1995"],
        coerce_to_simple_string,
    ]
    type HostGalaxyTemplateName = Annotated[
        Literal["bc2003"],
        coerce_to_simple_string,
    ]
    type LineType = Annotated[
        Literal["n", "b"],
        coerce_to_simple_string,
    ]

type FluxContributions = frozenset[FluxComponent]