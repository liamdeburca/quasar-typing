__all__ = [
    "Array",
    "BooleanArray",
    "FloatingArray",
    "IntegerArray",
    "StrArray",
]

from typing import TYPE_CHECKING, Any, ClassVar, Literal

if TYPE_CHECKING:
    from numpy import ndarray

    class Array(ndarray):
        _subdtype_of: ClassVar[str | type | None]
        _shape: ClassVar[type]
        _dtype: ClassVar[str | type | None]

else:
    from quasar_typing.utils import CannotInstantiate

    class Array(CannotInstantiate):
        _subdtype_of: ClassVar[str | type | None] = None
        _shape: ClassVar[type] = tuple
        _dtype: ClassVar[str | type | None] = None

        @classmethod
        def __get_pydantic_core_schema__(
            cls,
            source_type: Any,
            handler: Any,
        ):
            """Get the Pydantic core schema for validation."""
            from numpy import asarray, can_cast, dtype, issubdtype
            from pydantic import TypeAdapter
            from pydantic_core import PydanticCustomError
            from pydantic_core.core_schema import (
                no_info_plain_validator_function,
            )

            def _validate(value: Any, source_type: Any) -> Any:

                if hasattr(value, "unit"):
                    raise PydanticCustomError(
                        "validation_error",
                        "Value appears to be an Astropy quantity: has `unit` "
                        "attribute.",
                    )

                try:
                    value = asarray(value)
                except ValueError:
                    raise PydanticCustomError(
                        "validation_error",
                        "Failed to coerce value to numpy array",
                    )

                if isinstance(cls._dtype, str):
                    cls._dtype = dtype(cls._dtype)

                # Check if dtype coercion is safe and do it. numpy accepts a
                # dtype string directly, so no resolution is needed here.
                if cls._dtype is not None:
                    if value.dtype != cls._dtype and not can_cast(
                        value.dtype, cls._dtype
                    ):
                        raise PydanticCustomError(
                            "validation_error",
                            f"Cannot safely coerce array (dtype={value.dtype}) "
                            f"to {cls._dtype}",
                        )
                    value = value.astype(cls._dtype, copy=False)

                if isinstance(cls._subdtype_of, str):
                    import numpy

                    try:
                        cls._subdtype_of = getattr(numpy, cls._subdtype_of)
                    except AttributeError:
                        cls._subdtype_of = dtype(cls._subdtype_of)

                # Check subdtype compatibility (after coercion if applicable).
                # Abstract scalar types are not valid dtype strings, so this
                # one must be resolved to the real numpy attribute.
                if cls._subdtype_of is not None and not issubdtype(
                    value.dtype, cls._subdtype_of
                ):
                    raise PydanticCustomError(
                        "validation_error",
                        f"Array (dtype={value.dtype}) must be of subdtype "
                        f"{cls._subdtype_of}",
                    )

                if cls._shape is not None:
                    TypeAdapter(cls._shape).validate_python(value.shape)

                return value

            return no_info_plain_validator_function(
                lambda v: _validate(v, source_type),
            )


class FloatingArray(Array):
    _subdtype_of: ClassVar[Literal["floating"] | type] = "floating"
    _shape: ClassVar[type[tuple[int, ...]]] = tuple[int, ...]


class IntegerArray(Array):
    _subdtype_of: ClassVar[Literal["integer"] | type] = "integer"
    _shape: ClassVar[type[tuple[int, ...]]] = tuple[int, ...]


class BooleanArray(Array):
    _subdtype_of: ClassVar[Literal["bool_"] | type] = "bool_"
    _shape: ClassVar[type[tuple[int, ...]]] = tuple[int, ...]


class StrArray(Array):
    _subdtype_of: ClassVar[Literal["str_"] | type] = "str_"
    _shape: ClassVar[type[tuple[int, ...]]] = tuple[int, ...]
