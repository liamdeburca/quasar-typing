__all__ = [
    "CompoundModelType", 
    "Fittable1DModelType", 
    "ModelType", 
    "ParameterType",
]

from typing import TYPE_CHECKING, Annotated, Any, TypeVar, cast, get_args

if TYPE_CHECKING:
    from astropy.modeling.core import (
        CompoundModel,
        Fittable1DModel,
        Model,
        Parameter,
    )

    class ModelType(Model): ...
    class Fittable1DModelType(Fittable1DModel): ...
    class ParameterType(Parameter): ...

    T = TypeVar("T", bound=Fittable1DModelType)

    class CompoundModelType[T](CompoundModel):
        """Typed CompoundModel with submodel type validation via get_args()."""

        def __getitem__(self, index: Any) -> T:
            return cast(T, super().__getitem__(index))

        def __iter__(self) -> T:
            return cast(T, super().__iter__())
else:
    from quasar_typing.utils import (
        CannotInstantiate,
        isinstance_func_lazy,
        isinstance_validator_lazy,
    )
    type ModelType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.modeling.core", "Model"),
    ]
    type Fittable1DModelType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.modeling.core", "Fittable1DModel"),
    ]
    type ParameterType = Annotated[
        Any,
        isinstance_validator_lazy("astropy.modeling.core", "Parameter"),
    ]

    T = TypeVar("T", bound=Fittable1DModelType)

    # Built once so the resolved-type cache inside the lazy checker is
    # shared across every validate() call.
    _is_compound_model = isinstance_func_lazy(
        "astropy.modeling.core", 
        "CompoundModel",
    )

    class CompoundModelType[T](CannotInstantiate):
        """Typed CompoundModel with submodel type validation via get_args()."""

        @classmethod
        def validate(
            cls, 
            value: Any, 
            source_type: Any = None,
        ) -> Any:
            """Validate a CompoundModel, optionally checking submodel types.

            Parameters
            ----------
            value : Any
                The value to validate.
            source_type : Any, optional
                The parameterized source type (e.g.,
                CompoundModelType[Gaussian1D]). If provided and has type
                args, validates that submodels match.

            Returns
            -------
            CompoundModel
                The validated CompoundModel.

            Raises
            ------
            PydanticCustomError
                If validation fails.
            """
            from pydantic import TypeAdapter

            value = _is_compound_model(value)
            args = get_args(source_type) if source_type is not None else ()
            subtype: type = args[0] if args else Any
            [
                TypeAdapter(subtype).validate_python(submodel)
                for submodel in value
            ]
            return value

        @classmethod
        def __get_pydantic_core_schema__(
            cls,
            source_type: Any,
            handler: Any,
        ):
            from pydantic_core.core_schema import (
                no_info_plain_validator_function,
            )
            return no_info_plain_validator_function(
                lambda v: cls.validate(v, source_type=source_type)
            )

        @classmethod
        def __class_getitem__(cls, item: Any) -> Any:
            from pydantic import PydanticSchemaGenerationError, TypeAdapter

            try:
                TypeAdapter(item)
            except PydanticSchemaGenerationError:
                raise TypeError(
                    f"Cannot generate validation schema for {item}"
                )
            return super().__class_getitem__(item)
