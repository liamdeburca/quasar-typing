"""
Schema generators for lazily-validated annotations.

``core``
    Private helpers, ``check_module`` and ``CannotInstantiate``.
``coersion``
    Functions and generators that convert the input *before* validation.
``errors``
    Functions that generate errors for coersion and validation.
``validation``
    Functions and generators that check the value *after* validation, or
    replace its schema with the real schema of a lazily imported type.

Names are re-exported here and imported on first access.
"""

import sys
from typing import TYPE_CHECKING

from lazy_imports import LazyImporter

_import_structure: dict[str, list[str]] = {
    "core": [
        "CannotInstantiate",
        "before_validator_decorator",
        "after_validator_decorator",
        "check_module",
    ],
    "coersion": [
        "simple_coersion_func",
        "simple_coersion_func_lazy",
        "simple_coersion_validator",
        "simple_coersion_validator_lazy",
        "dict_coersion_func",
        "dict_coersion_func_lazy",
        "dict_coersion_validator",
        "dict_coersion_validator_lazy",
        "model_coersion_func",
        "model_coersion_func_lazy",
        "model_coersion_validator",
        "model_coersion_validator_lazy",
        "tuple_coersion_func",
        "tuple_coersion_func_lazy",
        "tuple_coersion_validator",
        "tuple_coersion_validator_lazy",
    ],
    "errors": [
        "_coersion_error",
        "_error",
    ],
    "validation": [
        "isinstance_func",
        "isinstance_func_lazy",
        "isinstance_validator",
        "isinstance_validator_lazy",
        "model_validate_func",
        "model_validate_func_lazy",
        "model_validate_validator",
        "model_validate_validator_lazy",
        "schema_validator",
        "schema_validator_lazy",
        "type_adapter_func",
        "type_adapter_func_lazy",
        "type_adapter_validator",
        "type_adapter_validator_lazy",
        "validate_call_func",
        "validate_call_func_lazy",
        "validate_call_validator",
        "validate_call_validator_lazy",
    ],
}

if TYPE_CHECKING:
    from .coersion import (  # noqa: F401
        dict_coersion_func,
        dict_coersion_func_lazy,
        dict_coersion_validator,
        dict_coersion_validator_lazy,
        model_coersion_func,
        model_coersion_func_lazy,
        model_coersion_validator,
        model_coersion_validator_lazy,
        simple_coersion_func,
        simple_coersion_func_lazy,
        simple_coersion_validator,
        simple_coersion_validator_lazy,
        tuple_coersion_func,
        tuple_coersion_func_lazy,
        tuple_coersion_validator,
        tuple_coersion_validator_lazy,
    )
    from .core import (  # noqa: F401
        CannotInstantiate,
        after_validator_decorator,
        before_validator_decorator,
        check_module,
    )
    from .errors import (  # noqa: F401
        _coersion_error,
        _error,
    )
    from .validation import (  # noqa: F401
        isinstance_func,
        isinstance_func_lazy,
        isinstance_validator,
        isinstance_validator_lazy,
        model_validate_func,
        model_validate_func_lazy,
        model_validate_validator,
        model_validate_validator_lazy,
        schema_validator,
        schema_validator_lazy,
        type_adapter_func,
        type_adapter_func_lazy,
        type_adapter_validator,
        type_adapter_validator_lazy,
        validate_call_func,
        validate_call_func_lazy,
        validate_call_validator,
        validate_call_validator_lazy,
    )
else:
    sys.modules[__name__] = LazyImporter(
        __name__,
        __file__,
        _import_structure,
    )
