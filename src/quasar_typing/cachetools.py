__all__ = ["CacheType", "LRUCacheType"]

from typing import TYPE_CHECKING, Annotated, Any

from quasar_typing.utils import (
    check_module,
    isinstance_validator_lazy,
)

check_module("cachetools", "quasar_typing.cachetools")

if TYPE_CHECKING:
    from cachetools import Cache, LRUCache
    class CacheType(Cache): ...
    class LRUCacheType(LRUCache): ...
else:
    type CacheType = Annotated[
        Any,
        isinstance_validator_lazy("cachetools", "Cache"),
    ]
    type LRUCacheType = Annotated[
        Any,
        isinstance_validator_lazy("cachetools", "LRUCache"),
    ]