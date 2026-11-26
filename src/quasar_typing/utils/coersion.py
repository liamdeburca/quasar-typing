"""
Coersion helpers: plain functions and ``BeforeValidator``-style generators.

A coersion runs *before* pydantic validates a field. It turns a convenient
input (a value, a tuple, a dict) into an instance of the target type, and
passes everything it does not recognise through unchanged so that pydantic
reports the error.

Each ``*_func`` has a ``*_func_lazy`` twin that takes ``(module, name)``
and imports the type on first use. Each ``*_validator`` wraps a function in
a schema generator that is placed inside ``Annotated[...]``.
"""

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from .core import _before_schema, _lazy_func
from .errors import _coersion_error
from .validation import type_adapter_func

if TYPE_CHECKING:
    from pydantic import GetPydanticSchema


### Functions

def simple_coersion_func(t: type) -> Callable[[Any], Any]:
    """
    Coerce a value with ``t(value)``.

    Parameters
    ----------
    t : type
        Target type.

    Returns
    -------
    callable
        Function returning instances of ``t`` unchanged and calling
        ``t(value)`` on everything else.

    Raises
    ------
    pydantic_core.PydanticCustomError
        From the returned function, if ``t(value)`` fails.
    """
    def func(value: Any) -> Any:
        if isinstance(value, t):
            return value

        try:
            return t(value)
        except Exception as exc:
            raise _coersion_error(value, t, exc) from exc

    return func


def tuple_coersion_func(t: type) -> Callable[[Any], Any]:
    """
    Coerce a tuple with ``t(*value)``.

    Parameters
    ----------
    t : type
        Target type.

    Returns
    -------
    callable
        Function that unpacks tuples into ``t`` and returns everything
        else (including instances of ``t``) unchanged.

    Raises
    ------
    pydantic_core.PydanticCustomError
        From the returned function, if ``t(*value)`` fails.
    """
    def func(value: Any) -> Any:
        if isinstance(value, t) or not isinstance(value, tuple):
            return value

        try:
            return t(*value)
        except Exception as exc:
            raise _coersion_error(value, t, exc) from exc

    return func


def dict_coersion_func(
    t: type,
    allow_empty: bool = True,
) -> Callable[[Any], Any]:
    """
    Coerce a dict with ``t(**value)``.

    Parameters
    ----------
    t : type
        Target type.
    allow_empty : bool, default True
        Whether ``{}`` is coerced (``t()``). If ``False`` it is returned
        unchanged.

    Returns
    -------
    callable
        Function that expands dicts into ``t`` and returns everything
        else (including instances of ``t``) unchanged.

    Raises
    ------
    pydantic_core.PydanticCustomError
        From the returned function, if ``t(**value)`` fails.
    """
    def func(value: Any) -> Any:
        if isinstance(value, t):
            return value
        if not isinstance(value, dict) or (not value and not allow_empty):
            return value

        try:
            return t(**value)
        except Exception as exc:
            raise _coersion_error(value, t, exc) from exc

    return func


def model_coersion_func(t: type) -> Callable[[Any], Any]:
    """
    Coerce a dict by validating it as the pydantic type ``t``.

    Parameters
    ----------
    t : type
        A pydantic model or pydantic dataclass.

    Returns
    -------
    callable
        Function that validates dicts with ``TypeAdapter(t)`` and returns
        everything else (including instances of ``t``) unchanged. The
        adapter is built on the first dict, so no schema is built when the
        function is created.

    Raises
    ------
    pydantic.ValidationError
        From the returned function, if the dict is not valid for ``t``. It
        keeps the location of the failing field, unlike
        :func:`dict_coersion_func`, which reports one flat message.
    """
    validate: Callable[[Any], Any] | None = None

    def func(value: Any) -> Any:
        nonlocal validate
        if isinstance(value, t) or not isinstance(value, dict):
            return value
        if validate is None:
            validate = type_adapter_func(t)
        return validate(value)

    return func


def simple_coersion_func_lazy(
    module: str,
    name: str,
) -> Callable[[Any], Any]:
    """Lazy twin of :func:`simple_coersion_func`."""
    return _lazy_func(module, name, simple_coersion_func)


def tuple_coersion_func_lazy(
    module: str,
    name: str,
) -> Callable[[Any], Any]:
    """Lazy twin of :func:`tuple_coersion_func`."""
    return _lazy_func(module, name, tuple_coersion_func)


def dict_coersion_func_lazy(
    module: str,
    name: str,
    allow_empty: bool = True,
) -> Callable[[Any], Any]:
    """Lazy twin of :func:`dict_coersion_func`."""
    return _lazy_func(
        module, name, dict_coersion_func, 
        allow_empty=allow_empty,
    )


def model_coersion_func_lazy(
    module: str,
    name: str,
) -> Callable[[Any], Any]:
    """Lazy twin of :func:`model_coersion_func`."""
    return _lazy_func(module, name, model_coersion_func)


### Schema generators


def simple_coersion_validator(t: type) -> "GetPydanticSchema":
    """Schema generator for :func:`simple_coersion_func`."""
    return _before_schema(simple_coersion_func(t))


def tuple_coersion_validator(t: type) -> "GetPydanticSchema":
    """Schema generator for :func:`tuple_coersion_func`."""
    return _before_schema(tuple_coersion_func(t))


def dict_coersion_validator(
    t: type,
    allow_empty: bool = True,
) -> "GetPydanticSchema":
    """Schema generator for :func:`dict_coersion_func`."""
    return _before_schema(dict_coersion_func(t, allow_empty=allow_empty))


def simple_coersion_validator_lazy(
    module: str,
    name: str,
) -> "GetPydanticSchema":
    """Schema generator for :func:`simple_coersion_func_lazy`."""
    return _before_schema(simple_coersion_func_lazy(module, name))


def tuple_coersion_validator_lazy(
    module: str,
    name: str,
) -> "GetPydanticSchema":
    """Schema generator for :func:`tuple_coersion_func_lazy`."""
    return _before_schema(tuple_coersion_func_lazy(module, name))


def dict_coersion_validator_lazy(
    module: str,
    name: str,
    allow_empty: bool = True,
) -> "GetPydanticSchema":
    """Schema generator for :func:`dict_coersion_func_lazy`."""
    return _before_schema(
        dict_coersion_func_lazy(module, name, allow_empty=allow_empty)
    )


def model_coersion_validator(t: type) -> "GetPydanticSchema":
    """Schema generator for :func:`model_coersion_func`."""
    return _before_schema(model_coersion_func(t))


def model_coersion_validator_lazy(
    module: str,
    name: str,
) -> "GetPydanticSchema":
    """Schema generator for :func:`model_coersion_func_lazy`."""
    return _before_schema(model_coersion_func_lazy(module, name))
