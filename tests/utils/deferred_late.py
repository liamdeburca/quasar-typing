"""
Target that needs itself at import time, like ``quasar_decrypt``'s specs.

Importing this module decorates a function with ``validate_call`` whose
annotation is a lazy type pointing back at this module. The decoration must
not try to import the module it is running in.
"""

from typing import Annotated, Any

from pydantic import BaseModel, validate_call

from quasar_typing.utils import schema_validator_lazy

LateType = Annotated[
    Any,
    schema_validator_lazy("tests.utils.deferred_late", "Late"),
]


@validate_call
def echo(x: LateType):
    """Return ``x`` after validating it as ``Late``."""
    return x


class Late(BaseModel):
    """Model referenced by its own module's decorated function."""

    a: int
