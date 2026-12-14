__all__ = ["StrPattern"]

from typing import TYPE_CHECKING, Annotated

if TYPE_CHECKING:
    type StrPattern = str
else:
    from quasar_typing.utils import after_validator_decorator

    @after_validator_decorator
    def validate_is_valid_pattern(s: str) -> str:
        import re

        try:
            re.compile(s)
        except re.error:
            from pydantic_core import PydanticCustomError

            raise PydanticCustomError(
                "validation_error",
                "String could not be compiled as a valid regular expression pattern",
            )
        return s

    type StrPattern = Annotated[str, validate_is_valid_pattern]
