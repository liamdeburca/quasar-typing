__all__ = [
    "DynamicNestedSamplerType",
    "SamplerType",
]
from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import (
    check_module,
    isinstance_validator_lazy,
)

check_module("dynesty", "quasar_typing.dynesty")

if TYPE_CHECKING:
    from dynesty import DynamicNestedSampler
    from dynesty.sampler import Sampler
    class SamplerType(Sampler): ...
    class DynamicNestedSamplerType(DynamicNestedSampler): ...
else:
    type SamplerType = Annotated[
        Any,
        isinstance_validator_lazy("dynesty.sampler", "Sampler"),
    ]
    type DynamicNestedSamplerType = Annotated[
        Any,
        isinstance_validator_lazy("dynesty", "DynamicNestedSampler"),
    ]