from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pydantic_core import PydanticCustomError


def _error(message: str) -> "PydanticCustomError":
    """
    Build the error type shared by all helpers.

    Parameters
    ----------
    message : str
        Human-readable message. It is used verbatim, so it may contain
        braces. No ``ctx`` is attached to the error.

    Returns
    -------
    pydantic_core.PydanticCustomError
        An error of type ``"validation_error"``.
    """
    from pydantic_core import PydanticCustomError

    return PydanticCustomError("validation_error", message)


def _coersion_error(value: Any, t: type, exc: Exception):
    return _error(
        f"Could not coerce value of type {type(value).__name__} to "
        f"{t.__name__}: {exc=}"
    )
