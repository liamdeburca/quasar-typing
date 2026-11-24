from collections.abc import Callable
from importlib import import_module
from importlib.util import find_spec
from typing import Any, NoReturn, TypeVar

T = TypeVar("T", bound=type[Any])

def before_validator_decorator(func):
    from pydantic import BeforeValidator
    return BeforeValidator(func)


def after_validator_decorator(func):
    from pydantic import AfterValidator
    return AfterValidator(func)

### Coersion - Functions

def simple_coersion_func(t: type) -> Callable[[Any], Any]:
    from pydantic_core import PydanticCustomError
    def func(value: Any) -> Any:
        if isinstance(value, t):
            return value
        try:
            return t(value)
        except Exception as exc:
            raise PydanticCustomError(
                "validation_error",
                f"Could not coerce value of type {type(value).__name__} to "
                f"{t.__name__}"
            ) from exc
    return func


def simple_tuple_coersion_func(t: type) -> Callable[[Any], Any]:
    from pydantic_core import PydanticCustomError
    def func(value: Any) -> Any:
        if isinstance(value, t) or not isinstance(value, tuple):
            return value
        
        try:
            return t(*value)
        except Exception as exc:
            raise PydanticCustomError(
                "validation_error",
                f"Could not coerce value of type {type(value).__name__} to "
                f"{t.__name__}"
            ) from exc
    return func


def simple_dict_coersion_func(t: type) -> Callable[[Any], Any]:
    from pydantic_core import PydanticCustomError
    def func(value: Any) -> Any:
        if isinstance(value, t) or not isinstance(value, dict):
            return value
        
        try:
            return t(**value)
        except Exception as exc:
            raise PydanticCustomError(
                "validation_error",
                f"Could not coerce value of type {type(value).__name__} to "
                f"{t.__name__}"
            ) from exc
    return func


def simple_coersion_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    from pydantic_core import PydanticCustomError
    
    checker: Callable[[Any], Any] | None = None

    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            try:
                mod = import_module(module)
            except Exception as exc:
                raise PydanticCustomError(
                    "validation_error",
                    f"Failed to import module {module}"
                ) from exc

            try:
                _class = getattr(mod, name)
            except Exception as exc:
                raise PydanticCustomError(
                    "validation_error",
                    f"Failed to import {name} from {module}"
                ) from exc

            checker = simple_coersion_func(_class)

        return checker(value)
    return func


def simple_tuple_coersion_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    from pydantic_core import PydanticCustomError
    
    checker: Callable[[Any], Any] | None = None

    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            try:
                mod = import_module(module)
            except Exception as exc:
                raise PydanticCustomError(
                    "validation_error",
                    f"Failed to import module {module}"
                ) from exc

            try:
                _class = getattr(mod, name)
            except Exception as exc:
                raise PydanticCustomError(
                    "validation_error",
                    f"Failed to import {name} from {module}"
                ) from exc

            checker = simple_tuple_coersion_func(_class)

        return checker(value)
    return func


def simple_dict_coersion_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    from pydantic_core import PydanticCustomError
    
    checker: Callable[[Any], Any] | None = None

    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            try:
                mod = import_module(module)
            except Exception as exc:
                raise PydanticCustomError(
                    "validation_error",
                    f"Failed to import module {module}"
                ) from exc

            try:
                _class = getattr(mod, name)
            except Exception as exc:
                raise PydanticCustomError(
                    "validation_error",
                    f"Failed to import {name} from {module}"
                ) from exc

            checker = simple_dict_coersion_func(_class)

        return checker(value)
    return func


### Coersion - Validators

def simple_coersion_validator(t: type):
    return before_validator_decorator(simple_coersion_func(t))

def simple_tuple_coersion_validator(t: type):
    return before_validator_decorator(simple_tuple_coersion_func(t))

def simple_dict_coersion_validator(t: type):
    return before_validator_decorator(simple_dict_coersion_func(t))


def simple_coersion_validator_lazy(module: str, name: str):
    return before_validator_decorator(simple_coersion_func_lazy(module, name))

def simple_tuple_coersion_validator_lazy(module: str, name: str):
    return before_validator_decorator(simple_tuple_coersion_func_lazy(module, name))

def simple_dict_coersion_validator_lazy(module: str, name: str):
    return before_validator_decorator(simple_dict_coersion_func_lazy(module, name))

### Instance - Functions

def isinstance_func(t: type) -> Callable[[Any], Any]:
    from pydantic_core import PydanticCustomError
    
    def func(value: Any) -> Any:
        if not isinstance(value, t):
            raise PydanticCustomError(
                "validation_error",
                f"Expected an instance of {t.__name__}, "
                f"got {type(value).__name__}"
            )
        return value
    
    return func

def isinstance_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    from pydantic_core import PydanticCustomError

    checker: Callable[[Any], Any] | None = None
    
    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            try:
                mod = import_module(module)
            except Exception as exc:
                raise PydanticCustomError(
                    "validation_error",
                    f"Failed to import module {module}"
                ) from exc

            try:
                t = getattr(mod, name)
            except Exception as exc:
                raise PydanticCustomError(
                    "validation_error",
                    f"Failed to import {name} from {module}"
                ) from exc

            checker = isinstance_func(t)
        return checker(value)
    
    return func

### Isinstance - Validators

def isinstance_validator(t: type):
    return after_validator_decorator(isinstance_func(t))

def isinstance_validator_lazy(module: str, name: str):
    return after_validator_decorator(isinstance_func_lazy(module, name))

###

def check_module(
    dep: str,
    file_name: str,
) -> None:
    """
    Raises an ImportError if the specified dependency is not found.
    """
    if find_spec(dep) is None:
        raise ImportError(f"{file_name} requires {dep}")


class CannotInstantiate:
    def __new__(cls, *args, **kwargs) -> NoReturn:
        """
        Override any existing '__new__' method to prevent instantiation.
        """
        raise TypeError(f"{cls.__name__} cannot be instantiated")

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: Any):
        from pydantic_core.core_schema import no_info_plain_validator_function
        return no_info_plain_validator_function(lambda v: v)