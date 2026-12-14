"""
Private helpers shared by the coersion and validation schema generators.

Every public helper in :mod:`quasar_typing.utils` is a *schema generator*:
a :class:`_SchemaMarker` that is placed inside
``Annotated[...]`` and builds (or wraps) the core schema of the annotated
type. Pydantic and pydantic-core are imported inside the functions that need
them so that importing this module is free.
"""

import sys
from collections.abc import Callable
from importlib import import_module
from importlib.util import find_spec
from typing import Any, Literal, NoReturn

from .errors import _error


class _SchemaMarker:
    """
    Pydantic schema generator that does not import pydantic until used.

    Works like :class:`pydantic.GetPydanticSchema`: placed in
    ``Annotated[...]`` metadata, pydantic calls it while building the
    schema. Unlike ``GetPydanticSchema`` it can be created without
    importing pydantic, so decorating a function at module level is free.

    Parameters
    ----------
    get_schema : callable
        ``(source, handler) -> core_schema``, as for ``GetPydanticSchema``.
    """

    __slots__ = ("get_pydantic_core_schema",)

    def __init__(self, get_schema: Callable[[Any, Any], Any]) -> None:
        self.get_pydantic_core_schema = get_schema

    def __get_pydantic_core_schema__(self, source: Any, handler: Any) -> Any:
        return self.get_pydantic_core_schema(source, handler)


def _get_type(module: str, name: str) -> type:
    """
    Import ``name`` from ``module``.

    Parameters
    ----------
    module : str
        Dotted module path.
    name : str
        Attribute to fetch from the module.

    Returns
    -------
    type
        The resolved object.

    Raises
    ------
    pydantic_core.PydanticCustomError
        If the module cannot be imported or lacks ``name``.
    """
    try:
        mod = import_module(module)
    except Exception as exc:
        raise _error(f"Failed to import module {module}: {exc=}") from exc

    try:
        return getattr(mod, name)
    except Exception as exc:
        raise _error(f"Failed to import {name} from {module}: {exc=}") from exc


def _lazy_func(
    module: str,
    name: str,
    factory: Callable[..., Callable[[Any], Any]],
    **kwargs: Any,
) -> Callable[[Any], Any]:
    """
    Defer building a checker until the first value arrives.

    Parameters
    ----------
    module : str
        Dotted module path of the target type.
    name : str
        Name of the target type inside ``module``.
    factory : callable
        ``factory(t, **kwargs)`` returns the eager checker for type ``t``.
    **kwargs
        Forwarded to ``factory``.

    Returns
    -------
    callable
        A function that resolves the type and builds the checker on its
        first call, then reuses it.
    """
    checker: Callable[[Any], Any] | None = None

    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            checker = factory(_get_type(module, name), **kwargs)
        return checker(value)

    return func


def _before_schema(func: Callable[[Any], Any]) -> "_SchemaMarker":
    """
    Schema generator that runs ``func`` on the raw input, then validates.

    Parameters
    ----------
    func : callable
        Receives the raw input and returns the value to validate.

    Returns
    -------
    _SchemaMarker
        Marker equivalent to ``BeforeValidator(func)``.
    """

    def get_schema(source: Any, handler: Any) -> Any:
        from pydantic_core.core_schema import no_info_before_validator_function

        return no_info_before_validator_function(func, handler(source))

    return _SchemaMarker(get_schema)


def before_validator_decorator(
    func: Callable[[Any], Any],
) -> "_SchemaMarker":
    """Wrap ``func`` in a schema generator that runs before validation."""
    return _before_schema(func)


def _after_schema(func: Callable[[Any], Any]) -> "_SchemaMarker":
    """
    Schema generator that validates, then runs ``func`` on the result.

    Parameters
    ----------
    func : callable
        Receives the validated value and returns the final value.

    Returns
    -------
    _SchemaMarker
        Marker equivalent to ``AfterValidator(func)``.
    """

    def get_schema(source: Any, handler: Any) -> Any:
        from pydantic_core.core_schema import no_info_after_validator_function

        return no_info_after_validator_function(func, handler(source))

    return _SchemaMarker(get_schema)


def after_validator_decorator(
    func: Callable[[Any], Any],
) -> "_SchemaMarker":
    """Wrap ``func`` in a schema generator that runs after validation."""
    return _after_schema(func)


# (module, function) pairs that start a schema build. The innermost match
# decides how a lazy type must behave; see ``_build_context``. The "other"
# entries matter because they can run *inside* a rebuild, while it is
# importing the module that defines them.
_BUILD_STARTS = {
    ("pydantic._internal._model_construction", "__new__"): "define",
    ("pydantic.dataclasses", "create_dataclass"): "define",
    ("pydantic.main", "model_rebuild"): "rebuild",
    ("pydantic.dataclasses", "rebuild_dataclass"): "rebuild",
    ("pydantic._internal._validate_call", "__init__"): "other",
    ("pydantic.type_adapter", "__init__"): "other",
}


def _build_context() -> Literal["define", "rebuild", "other"]:
    """
    Report why pydantic is asking a type for its schema.

    Returns
    -------
    {"define", "rebuild", "other"}
        ``"define"`` while a model or dataclass is being defined, where a
        lazy type can still postpone its schema. ``"rebuild"`` when
        pydantic completes such a class later, where the real schema can be
        built. ``"other"`` for everything else (``validate_call``
        decoration, ``TypeAdapter`` construction, ...), where neither is
        safe: the schema is needed now, but importing the target would run
        at an unpredictable point, usually in the middle of an import.

    Notes
    -----
    Pydantic does not tell a type why its schema is being requested, so
    this inspects the call stack. The frames it matches are pinned by
    ``tests/utils/test_deferred_schema.py``; an upgrade that renames them
    degrades lazy types to their ``"other"`` behaviour, and those tests
    fail instead of the change going unnoticed.
    """
    frame = sys._getframe(1)
    while frame is not None:
        key = (frame.f_globals.get("__name__", ""), frame.f_code.co_name)
        if key in _BUILD_STARTS:
            return _BUILD_STARTS[key]
        frame = frame.f_back
    return "other"


def check_module(
    dep: str,
    file_name: str,
) -> None:
    """
    Raise an ImportError if the specified dependency is not installed.

    Parameters
    ----------
    dep : str
        Dotted name of the dependency.
    file_name : str
        Name used in the error message.

    Raises
    ------
    ImportError
        If ``dep`` cannot be found. The dependency is not imported.
    """
    if find_spec(dep) is None:
        raise ImportError(f"{file_name} requires {dep}")


class CannotInstantiate:
    """Base class for annotation-only types that must never be built."""

    def __new__(cls, *args, **kwargs) -> NoReturn:
        """
        Override any existing '__new__' method to prevent instantiation.
        """
        raise TypeError(f"{cls.__name__} cannot be instantiated")

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: Any):
        from pydantic_core.core_schema import no_info_plain_validator_function

        return no_info_plain_validator_function(lambda v: v)
