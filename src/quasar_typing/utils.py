from collections.abc import Callable
from importlib import import_module
from importlib.util import find_spec
from typing import Any, NoReturn, TypeVar

T = TypeVar("T", bound=type[Any])


def _get_type(module: str, name: str) -> type:
    try:
        mod = import_module(module)
    except Exception as exc:
        from pydantic_core import PydanticCustomError
        raise PydanticCustomError(
            "validation_error",
            f"Failed to import module {module}: {exc=}"
        ) from exc

    try:
        t = getattr(mod, name)
    except Exception as exc:
        from pydantic_core import PydanticCustomError
        raise PydanticCustomError(
            "validation_error",
            f"Failed to import {name} from {module}: {exc=}"
        ) from exc

    return t

###

def before_validator_decorator(func):
    from pydantic import BeforeValidator
    return BeforeValidator(func)


def after_validator_decorator(func):
    from pydantic import AfterValidator
    return AfterValidator(func)

### Coersion - Functions

def simple_coersion_func(t: type) -> Callable[[Any], Any]:
    def func(value: Any) -> Any:
        if isinstance(value, t):
            return value
        
        try:
            return t(value)
        except Exception as exc:
            from pydantic_core import PydanticCustomError
            raise PydanticCustomError(
                "validation_error",
                f"Could not coerce value of type {type(value).__name__} to "
                f"{t.__name__}: {exc=}"
            ) from exc
    return func


def simple_tuple_coersion_func(t: type) -> Callable[[Any], Any]:
    def func(value: Any) -> Any:
        if isinstance(value, t) or not isinstance(value, tuple):
            return value
        
        try:
            return t(*value)
        except Exception as exc:
            from pydantic_core import PydanticCustomError
            raise PydanticCustomError(
                "validation_error",
                f"Could not coerce value of type {type(value).__name__} to "
                f"{t.__name__}: {exc=}"
            ) from exc
    return func


def simple_dict_coersion_func(
    t: type, 
    allow_empty: bool = True,
) -> Callable[[Any], Any]:
    def func(value: Any) -> Any:
        if isinstance(value, t):
            # Value is already an instance of the target type, return as is.
            return value
        if not isinstance(value, dict) or (not value and not allow_empty):
            # Value is not a dict, or, it is an empty dict and empty dicts are 
            # not allowed.
            return value
        
        try:
            return t(**value)
        except Exception as exc:
            from pydantic_core import PydanticCustomError
            raise PydanticCustomError(
                "validation_error",
                f"Could not coerce value of type {type(value).__name__} to "
                f"{t.__name__}: {exc=}"
            ) from exc
    return func


def simple_coersion_func_lazy(module: str, name: str) -> Callable[[Any], Any]:    
    checker: Callable[[Any], Any] | None = None
    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            t = _get_type(module, name)
            checker = simple_coersion_func(t)
        return checker(value)
    return func


def simple_tuple_coersion_func_lazy(module: str, name: str) -> Callable[[Any], Any]:    
    checker: Callable[[Any], Any] | None = None
    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            t = _get_type(module, name)
            checker = simple_tuple_coersion_func(t)
        return checker(value)
    return func


def simple_dict_coersion_func_lazy(
    module: str, 
    name: str,
    allow_empty: bool = True,
) -> Callable[[Any], Any]:    
    checker: Callable[[Any], Any] | None = None
    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            t = _get_type(module, name)
            checker = simple_dict_coersion_func(t, allow_empty=allow_empty)
        return checker(value)
    return func


### Coersion - Validators

def simple_coersion_validator(t: type):
    return before_validator_decorator(
        simple_coersion_func(t)
    )

def simple_tuple_coersion_validator(t: type):
    return before_validator_decorator(
        simple_tuple_coersion_func(t)
    )

def simple_dict_coersion_validator(t: type, allow_empty: bool = True):
    return before_validator_decorator(
        simple_dict_coersion_func(t, allow_empty=allow_empty),
    )


def simple_coersion_validator_lazy(module: str, name: str):
    return before_validator_decorator(
        simple_coersion_func_lazy(module, name)
    )

def simple_tuple_coersion_validator_lazy(module: str, name: str):
    return before_validator_decorator(
        simple_tuple_coersion_func_lazy(module, name)
    )

def simple_dict_coersion_validator_lazy(module: str, name: str, allow_empty: bool = True):
    return before_validator_decorator(
        simple_dict_coersion_func_lazy(module, name, allow_empty=allow_empty)
    )

### Instance - Functions

def isinstance_func(t: type) -> Callable[[Any], Any]:
    def func(value: Any) -> Any:
        if not isinstance(value, t):
            from pydantic_core import PydanticCustomError
            raise PydanticCustomError(
                "validation_error",
                f"Expected an instance of {t.__name__}, "
                f"got {type(value).__name__}"
            )
        return value
    
    return func

def isinstance_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    checker: Callable[[Any], Any] | None = None
    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            t = _get_type(module, name)
            checker = isinstance_func(t)
        return checker(value)
    return func

### Isinstance - Validators

def isinstance_validator(t: type):
    return after_validator_decorator(isinstance_func(t))

def isinstance_validator_lazy(module: str, name: str):
    return after_validator_decorator(isinstance_func_lazy(module, name))

### Pydantic `validate_call` - Functions

def validate_call_func[T](t: type[T]) -> Callable[[Any], T]:
    from pydantic import validate_call
    
    def func(value: type[T]) -> T:
        return value
    func.__annotations__ = {"value": t, "return": t}

    try:
        return validate_call(func)
    except Exception as exc:
        from pydantic_core import PydanticCustomError
        raise PydanticCustomError(
            "validation_error",
            "Could not apply `validate_call` to function using {_type}: "
            "exc={exc}",
            {
                "_type": t.__name__,
                "exc": exc,
            }
        ) from exc

def validate_call_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    checker: Callable[[Any], Any] | None = None
    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            t = _get_type(module, name)
            checker = validate_call_func(t)
        return checker(value)
    return func

### Pydantic `validate_call` - Validators

def validate_call_validator(t: type):
    return after_validator_decorator(validate_call_func(t))

def validate_call_validator_lazy(module: str, name: str):
    return after_validator_decorator(validate_call_func_lazy(module, name))

### Pydantic `model_validate` - Functions

def model_validate_func(t: type) -> Callable[[Any], Any]:
    try:
        return t.model_validate
    except AttributeError:
        from pydantic_core import PydanticCustomError
        raise PydanticCustomError(
            "validation_error",
            f"Expected {t.__name__} to have a 'model_validate' method"
        )

def model_validate_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    checker: Callable[[Any], Any] | None = None
    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            t = _get_type(module, name)
            checker = model_validate_func(t)
        return checker(value)
    return func

### Pydantic `model_validate` - Validators

def model_validate_validator(t: type):
    return after_validator_decorator(model_validate_func(t))

def model_validate_validator_lazy(module: str, name: str):
    return after_validator_decorator(model_validate_func_lazy(module, name))

### Pydantic `TypeAdapter` - Functions

def type_adapter_func(t: type) -> Callable[[Any], Any]:
    from pydantic import TypeAdapter
    try:
        return TypeAdapter(t).validate_python
    except Exception as exc:
        from pydantic_core import PydanticCustomError
        raise PydanticCustomError(
            "validation_error",
            f"Failed to create TypeAdapter for {t.__name__}: {exc=}"
        ) from exc

def type_adapter_func_lazy(module: str, name: str) -> Callable[[Any], Any]:
    checker: Callable[[Any], Any] | None = None
    def func(value: Any) -> Any:
        nonlocal checker
        if checker is None:
            t = _get_type(module, name)
            checker = type_adapter_func(t)
        return checker(value)
    return func

### Pydantic `TypeAdapter` - Validators

def type_adapter_validator(t: type):
    return after_validator_decorator(type_adapter_func(t))

def type_adapter_validator_lazy(module: str, name: str):
    return after_validator_decorator(type_adapter_func_lazy(module, name))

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