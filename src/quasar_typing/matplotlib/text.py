__all__ = [
    "AnnotationType",
    "TextType",
]

from typing import TYPE_CHECKING, Annotated, Any

if TYPE_CHECKING:
    from matplotlib.text import Annotation, Text
    class AnnotationType(Annotation): ...
    class TextType(Text): ...
else:
    from quasar_typing.utils import isinstance_validator_lazy
    type AnnotationType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.text", "Annotation"
        ),
    ]
    type TextType = Annotated[
        Any,
        isinstance_validator_lazy(
            "matplotlib.text", "Text"
        ),
    ]
