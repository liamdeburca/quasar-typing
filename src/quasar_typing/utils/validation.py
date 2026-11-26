"""
Validation helpers: plain functions and ``AfterValidator``-style generators.

A validation runs *after* pydantic has validated a field (or replaces the
field's schema entirely). Each ``*_func`` has a ``*_func_lazy`` twin that
takes ``(module, name)`` and imports the type on first use.

Two families are provided:

``isinstance_*``, ``validate_call_*``, ``model_validate_*``, ``type_adapter_*``
    Wrap a check in an *after* schema around ``Any``. Importing the
    annotation never imports the target type, but pydantic only sees a
    function, so error locations gain extra segments (for example
    ``meta.0.ra``) and no JSON schema is produced.

``schema_*``
    Replace the field schema with the real schema of the target type.
    Error locations, union labels and the JSON schema match an annotation
    written with the class itself. The lazy variant defers the schema
    build to the first validation, like a forward reference.
"""

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from .core import (
    _after_schema,
    _build_context,
    _get_type,
    _lazy_func,
)
from .errors import _error

if TYPE_CHECKING:
    from pydantic import GetPydanticSchema


### isinstance

def isinstance_func(t: type) -> Callable[[Any], Any]:
    """
    Require ``isinstance(value, t)``.

    Parameters
    ----------
    t : type
        Required type.

    Returns
    -------
    callable
        Function returning its input if it is an instance of ``t``.

    Raises
    ------
    pydantic_core.PydanticCustomError
        From the returned function, if the input is not an instance.
    """
    def func(value: Any) -> Any:
        if not isinstance(value, t):
            raise _error(
                f"Expected an instance of {t.__name__}, "
                f"got {type(value).__name__}"
            )
        return value

    return func


def isinstance_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    """Lazy twin of :func:`isinstance_func`."""
    return _lazy_func(module, name, isinstance_func)


def isinstance_validator(t: type) -> "GetPydanticSchema":
    """Schema generator for :func:`isinstance_func`."""
    return _after_schema(isinstance_func(t))


def isinstance_validator_lazy(module: str, name: str) -> "GetPydanticSchema":
    """Schema generator for :func:`isinstance_func_lazy`."""
    return _after_schema(isinstance_func_lazy(module, name))


### validate_call

def validate_call_func[T](t: type[T]) -> Callable[[Any], T]:
    """
    Validate with ``pydantic.validate_call`` on an identity function.

    Parameters
    ----------
    t : type
        Type pydantic can build a schema for (a model, a dataclass or a
        builtin). Values are validated in lax mode, so dicts are coerced.

    Returns
    -------
    callable
        A ``validate_call``-wrapped function returning the validated value.

    Raises
    ------
    pydantic_core.PydanticCustomError
        If ``validate_call`` cannot wrap a function annotated with ``t``.
    """
    from pydantic import validate_call

    def func(value):
        return value
    func.__annotations__ = {"value": t, "return": t}

    try:
        return validate_call(func)
    except Exception as exc:
        raise _error(
            f"Could not apply `validate_call` to function using "
            f"{t.__name__}: {exc=}"
        ) from exc


def validate_call_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    """Lazy twin of :func:`validate_call_func`."""
    return _lazy_func(module, name, validate_call_func)


def validate_call_validator(t: type) -> "GetPydanticSchema":
    """Schema generator for :func:`validate_call_func`."""
    return _after_schema(validate_call_func(t))


def validate_call_validator_lazy(
    module: str,
    name: str,
) -> "GetPydanticSchema":
    """Schema generator for :func:`validate_call_func_lazy`."""
    return _after_schema(validate_call_func_lazy(module, name))


### model_validate

def model_validate_func(t: type) -> Callable[[Any], Any]:
    """
    Validate with ``t.model_validate``.

    Parameters
    ----------
    t : type
        A pydantic model.

    Returns
    -------
    callable
        The bound ``t.model_validate``.

    Raises
    ------
    pydantic_core.PydanticCustomError
        If ``t`` has no ``model_validate``.
    """
    try:
        return t.model_validate
    except AttributeError:
        raise _error(
            f"Expected {t.__name__} to have a 'model_validate' method"
        ) from None


def model_validate_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    """Lazy twin of :func:`model_validate_func`."""
    return _lazy_func(module, name, model_validate_func)


def model_validate_validator(t: type) -> "GetPydanticSchema":
    """Schema generator for :func:`model_validate_func`."""
    return _after_schema(model_validate_func(t))


def model_validate_validator_lazy(
    module: str,
    name: str,
) -> "GetPydanticSchema":
    """Schema generator for :func:`model_validate_func_lazy`."""
    return _after_schema(model_validate_func_lazy(module, name))


### TypeAdapter

def type_adapter_func(t: type) -> Callable[[Any], Any]:
    """
    Validate with ``TypeAdapter(t).validate_python``.

    Parameters
    ----------
    t : type
        Any type pydantic can build a schema for (including TypedDicts).

    Returns
    -------
    callable
        The bound ``validate_python`` of a new ``TypeAdapter``.

    Raises
    ------
    pydantic_core.PydanticCustomError
        If the ``TypeAdapter`` cannot be created.
    """
    from pydantic import TypeAdapter

    try:
        return TypeAdapter(t).validate_python
    except Exception as exc:
        raise _error(
            f"Failed to create TypeAdapter for {t.__name__}: {exc=}"
        ) from exc


def type_adapter_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    """Lazy twin of :func:`type_adapter_func`."""
    return _lazy_func(module, name, type_adapter_func)


def type_adapter_validator(t: type) -> "GetPydanticSchema":
    """Schema generator for :func:`type_adapter_func`."""
    return _after_schema(type_adapter_func(t))


def type_adapter_validator_lazy(
    module: str,
    name: str,
) -> "GetPydanticSchema":
    """Schema generator for :func:`type_adapter_func_lazy`."""
    return _after_schema(type_adapter_func_lazy(module, name))


### Real schema


def schema_validator(t: type) -> "GetPydanticSchema":
    """
    Schema generator that uses the real schema of ``t``.

    Parameters
    ----------
    t : type
        Any type pydantic can build a schema for.

    Returns
    -------
    pydantic.GetPydanticSchema
        Marker for ``Annotated[Any, ...]``. Equivalent to annotating with
        ``t`` directly, but composable with other markers.
    """
    from pydantic import GetPydanticSchema

    return GetPydanticSchema(lambda source, handler: handler(t))


def schema_validator_lazy(module: str, name: str) -> "GetPydanticSchema":
    """
    Schema generator that uses the real schema of a type imported lazily.

    Parameters
    ----------
    module : str
        Dotted module path of the target type.
    name : str
        Name of the target type inside ``module``.

    Returns
    -------
    pydantic.GetPydanticSchema
        Marker for ``Annotated[Any, ...]``. While a model or dataclass is
        being defined it reports an unresolved forward reference, so the
        class is left incomplete and the module is not imported. Pydantic
        rebuilds the class on its first validation, which imports the
        module and builds the real schema.

        Where a schema cannot be postponed (a ``@validate_call`` signature,
        a ``TypeAdapter``) it falls back to :func:`type_adapter_validator_lazy`:
        still lazy and with clean error locations, but no JSON schema.

    Notes
    -----
    Other markers may follow it in ``Annotated`` and wrap the real schema.
    The cost of the deferred build moves to the first validation of every
    class that uses it.
    """
    from pydantic import GetPydanticSchema
    from pydantic.errors import PydanticUndefinedAnnotation

    fallback = type_adapter_validator_lazy(module, name)

    def get_schema(source: Any, handler: Any) -> Any:
        context = _build_context()
        if context == "define":
            raise PydanticUndefinedAnnotation(
                name, f"{module}.{name} is resolved on first validation"
            )
        if context == "rebuild":
            return handler(_get_type(module, name))
        return fallback.get_pydantic_core_schema(source, handler)

    return GetPydanticSchema(get_schema)
