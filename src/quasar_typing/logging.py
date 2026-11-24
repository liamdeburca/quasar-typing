__all__ = [
    "FileHandlerType",
    "LoggerType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from logging import FileHandler, Logger
    class LoggerType(Logger): ...
    class FileHandlerType(FileHandler): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type LoggerType = Annotated[
        Any,
        isinstance_validator_lazy("logging", "Logger"),
    ]
    type FileHandlerType = Annotated[
        Any,
        isinstance_validator_lazy("logging", "FileHandler"),
    ]