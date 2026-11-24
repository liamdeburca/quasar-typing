__all__ = [
    "PoolType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from multiprocessing.pool import Pool
    class PoolType(Pool): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type PoolType = Annotated[
        Any,
        isinstance_validator_lazy("multiprocessing.pool", "Pool")
    ]