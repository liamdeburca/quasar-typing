"""
Tests for the validator helpers in quasar_typing.utils.

These helpers underpin every lazily-validated type in the package: the
``*_lazy`` variants resolve a third-party class by name on first use, so
that importing an annotation never imports its dependency.
"""

import subprocess
import sys
from collections import OrderedDict
from decimal import Decimal
from typing import Annotated, Any, NamedTuple

import pytest
from pydantic import (
    BaseModel,
    TypeAdapter,
    ValidationError,
)
from pydantic_core import PydanticCustomError

from quasar_typing.utils import (
    after_validator_decorator,
    before_validator_decorator,
    check_module,
    dict_coersion_func,
    dict_coersion_func_lazy,
    dict_coersion_validator,
    dict_coersion_validator_lazy,
    isinstance_func,
    isinstance_func_lazy,
    isinstance_validator,
    isinstance_validator_lazy,
    model_validate_func,
    model_validate_func_lazy,
    model_validate_validator,
    model_validate_validator_lazy,
    simple_coersion_func,
    simple_coersion_func_lazy,
    simple_coersion_validator,
    simple_coersion_validator_lazy,
    tuple_coersion_func,
    tuple_coersion_func_lazy,
    tuple_coersion_validator,
    tuple_coersion_validator_lazy,
    type_adapter_func,
    type_adapter_func_lazy,
    type_adapter_validator,
    type_adapter_validator_lazy,
    validate_call_func,
    validate_call_func_lazy,
    validate_call_validator,
    validate_call_validator_lazy,
)
from quasar_typing.utils import core as utils
from quasar_typing.utils.core import _SchemaMarker


def _run(marker: _SchemaMarker, value: Any) -> Any:
    """Apply a schema generator to ``value`` through a TypeAdapter."""
    return TypeAdapter(Annotated[Any, marker]).validate_python(value)


@pytest.fixture
def count_imports(monkeypatch):
    """
    Record every ``import_module`` call made by quasar_typing.utils.core.

    Returns
    -------
    list of str
        Module names requested, appended in call order.
    """
    calls: list[str] = []
    real = utils.import_module

    def spy(name, *args, **kwargs):
        calls.append(name)
        return real(name, *args, **kwargs)

    monkeypatch.setattr(utils, "import_module", spy)
    return calls


class TestDecorators:
    """The thin pydantic wrappers."""

    def test_before_validator_decorator(self):
        """Wraps a function as a schema generator that runs first."""
        v = before_validator_decorator(str)
        assert isinstance(v, _SchemaMarker)
        assert _run(v, 5) == "5"

    def test_after_validator_decorator(self):
        """Wraps a function as a schema generator that runs last."""
        v = after_validator_decorator(str)
        assert isinstance(v, _SchemaMarker)
        assert _run(v, 5) == "5"


class TestIsinstanceFunc:
    """Eager isinstance checking."""

    def test_passes_instance_through_unchanged(self):
        """A matching value is returned as the identical object."""
        value = [1, 2]
        assert isinstance_func(list)(value) is value

    def test_rejects_wrong_type(self):
        """A non-matching value raises PydanticCustomError."""
        with pytest.raises(PydanticCustomError):
            isinstance_func(list)("not a list")

    def test_accepts_subclass(self):
        """Subclasses satisfy the check."""
        assert isinstance_func(dict)({"a": 1}) == {"a": 1}


class TestIsinstanceFuncLazy:
    """Deferred isinstance checking."""

    def test_passes_instance_through_unchanged(self):
        """A matching value is returned as the identical object."""
        value = Decimal("1.5")
        func = isinstance_func_lazy("decimal", "Decimal")
        assert func(value) is value

    def test_rejects_wrong_type(self):
        """A non-matching value raises PydanticCustomError."""
        func = isinstance_func_lazy("decimal", "Decimal")
        with pytest.raises(PydanticCustomError):
            func("not a Decimal")

    def test_resolves_the_module_only_once(self, count_imports):
        """The resolved checker is cached across validations."""
        func = isinstance_func_lazy("decimal", "Decimal")
        for _ in range(5):
            func(Decimal(1))
        assert count_imports.count("decimal") == 1

    def test_does_not_resolve_before_first_call(self, count_imports):
        """Building the checker must not import anything."""
        isinstance_func_lazy("decimal", "Decimal")
        assert count_imports == []

    def test_missing_module_raises_validation_error(self):
        """An unimportable module surfaces as PydanticCustomError."""
        func = isinstance_func_lazy("quasar_typing_no_such_module", "Thing")
        with pytest.raises(PydanticCustomError):
            func(1)

    def test_missing_attribute_raises_validation_error(self):
        """A missing attribute surfaces as PydanticCustomError."""
        func = isinstance_func_lazy("decimal", "NoSuchAttribute")
        with pytest.raises(PydanticCustomError):
            func(1)

    def test_independent_validators_cache_separately(self):
        """Two validators do not share each other's resolved type."""
        dec = isinstance_func_lazy("decimal", "Decimal")
        frac = isinstance_func_lazy("fractions", "Fraction")
        assert dec(Decimal(1)) == Decimal(1)
        with pytest.raises(PydanticCustomError):
            frac(Decimal(1))


class TestSimpleCoersionFunc:
    """Eager coercion by calling the target type."""

    def test_coerces_value(self):
        """A coercible value is converted."""
        assert simple_coersion_func(Decimal)("1.5") == Decimal("1.5")

    def test_passes_existing_instance_through_unchanged(self):
        """
        An instance of the target type is returned as-is.

        Without this short-circuit, types whose constructor rejects their
        own instances -- numpy.random.RandomState, for one -- would fail
        validation.
        """
        value = Decimal("1.5")
        assert simple_coersion_func(Decimal)(value) is value

    def test_uncoercible_value_raises_validation_error(self):
        """A failed conversion surfaces as PydanticCustomError."""
        with pytest.raises(PydanticCustomError):
            simple_coersion_func(Decimal)(object())


class TestSimpleCoersionFuncLazy:
    """Deferred coercion."""

    def test_coerces_value(self):
        """A coercible value is converted."""
        func = simple_coersion_func_lazy("decimal", "Decimal")
        assert func("1.5") == Decimal("1.5")

    def test_passes_existing_instance_through_unchanged(self):
        """An instance of the target type is returned as-is."""
        value = Decimal("1.5")
        func = simple_coersion_func_lazy("decimal", "Decimal")
        assert func(value) is value

    def test_uncoercible_value_raises_validation_error(self):
        """
        A failed conversion surfaces as PydanticCustomError.

        Decimal raises TypeError here, which pydantic does not absorb on
        its own, so the helper must wrap it.
        """
        func = simple_coersion_func_lazy("decimal", "Decimal")
        with pytest.raises(PydanticCustomError):
            func(object())

    def test_resolves_the_module_only_once(self, count_imports):
        """The resolved coercer is cached across validations."""
        func = simple_coersion_func_lazy("decimal", "Decimal")
        for _ in range(5):
            func("1")
        assert count_imports.count("decimal") == 1

    def test_does_not_resolve_before_first_call(self, count_imports):
        """Building the coercer must not import anything."""
        simple_coersion_func_lazy("decimal", "Decimal")
        assert count_imports == []

    def test_missing_module_raises_validation_error(self):
        """An unimportable module surfaces as PydanticCustomError."""
        func = simple_coersion_func_lazy(
            "quasar_typing_no_such_module", "Thing"
        )
        with pytest.raises(PydanticCustomError):
            func(1)

    def test_missing_attribute_raises_validation_error(self):
        """A missing attribute surfaces as PydanticCustomError."""
        func = simple_coersion_func_lazy("decimal", "NoSuchAttribute")
        with pytest.raises(PydanticCustomError):
            func(1)


class TestValidatorWrappers:
    """The decorator-returning convenience wrappers."""

    def test_isinstance_validator(self):
        """Returns a schema generator around an isinstance check."""
        v = isinstance_validator(Decimal)
        assert isinstance(v, _SchemaMarker)
        assert _run(v, Decimal(1)) == Decimal(1)

    def test_isinstance_validator_lazy(self):
        """Returns a schema generator around a deferred check."""
        v = isinstance_validator_lazy("decimal", "Decimal")
        assert isinstance(v, _SchemaMarker)
        assert _run(v, Decimal(1)) == Decimal(1)

    def test_simple_coersion_validator(self):
        """Returns a schema generator around a coercion."""
        v = simple_coersion_validator(Decimal)
        assert isinstance(v, _SchemaMarker)
        assert _run(v, "1.5") == Decimal("1.5")

    def test_simple_coersion_validator_lazy(self):
        """Returns a schema generator around a deferred coercion."""
        v = simple_coersion_validator_lazy("decimal", "Decimal")
        assert isinstance(v, _SchemaMarker)
        assert _run(v, "1.5") == Decimal("1.5")


class Point(BaseModel):
    """A small pydantic model used as a lazily-resolvable target."""

    x: int


class TestModelValidateFunc:
    """Eager validation through ``model_validate``."""

    def test_validates_dict(self):
        """A mapping is validated into the model."""
        assert model_validate_func(Point)({"x": 1}) == Point(x=1)

    def test_coerces_fields(self):
        """Field-level pydantic coercion applies."""
        assert model_validate_func(Point)({"x": "2"}).x == 2

    def test_instance_passes_through_unchanged(self):
        """An existing instance is returned as the identical object."""
        p = Point(x=1)
        assert model_validate_func(Point)(p) is p

    def test_invalid_value_raises_validation_error(self):
        """Invalid input surfaces pydantic's own ValidationError."""
        with pytest.raises(ValidationError):
            model_validate_func(Point)({"x": "nope"})

    def test_type_without_model_validate_raises(self):
        """A non-pydantic type is rejected when the func is built."""
        with pytest.raises(PydanticCustomError):
            model_validate_func(Decimal)


class TestModelValidateFuncLazy:
    """Deferred validation through ``model_validate``."""

    TARGET = ("tests.utils.test_utils", "Point")

    def test_validates_dict(self):
        """A mapping is validated into the model."""
        func = model_validate_func_lazy(*self.TARGET)
        assert func({"x": 1}) == Point(x=1)

    def test_resolves_the_module_only_once(self, count_imports):
        """The resolved validator is cached across validations."""
        func = model_validate_func_lazy(*self.TARGET)
        for _ in range(5):
            func({"x": 1})
        assert count_imports.count(self.TARGET[0]) == 1

    def test_does_not_resolve_before_first_call(self, count_imports):
        """Building the validator must not import anything."""
        model_validate_func_lazy(*self.TARGET)
        assert count_imports == []

    def test_missing_module_raises_validation_error(self):
        """An unimportable module surfaces as PydanticCustomError."""
        func = model_validate_func_lazy("quasar_typing_no_such_module", "T")
        with pytest.raises(PydanticCustomError):
            func({})

    def test_missing_attribute_raises_validation_error(self):
        """A missing attribute surfaces as PydanticCustomError."""
        func = model_validate_func_lazy("decimal", "NoSuchAttribute")
        with pytest.raises(PydanticCustomError):
            func({})

    def test_non_pydantic_target_raises_validation_error(self):
        """A resolved type lacking model_validate is rejected."""
        func = model_validate_func_lazy("decimal", "Decimal")
        with pytest.raises(PydanticCustomError):
            func(1)


class TestTypeAdapterFunc:
    """Eager validation through ``TypeAdapter``."""

    def test_coerces_scalar(self):
        """Works for types that are not pydantic models."""
        assert type_adapter_func(int)("3") == 3

    def test_validates_model(self):
        """Works for pydantic models too."""
        assert type_adapter_func(Point)({"x": 1}) == Point(x=1)

    def test_invalid_value_raises_validation_error(self):
        """Invalid input surfaces pydantic's own ValidationError."""
        with pytest.raises(ValidationError):
            type_adapter_func(int)("nope")

    def test_unadaptable_type_raises(self):
        """A type pydantic cannot build a schema for is rejected."""

        class Opaque:
            def __init__(self):
                raise TypeError

        with pytest.raises(PydanticCustomError):
            type_adapter_func(Opaque)


class TestTypeAdapterFuncLazy:
    """Deferred validation through ``TypeAdapter``."""

    def test_coerces_scalar(self):
        """The resolved type is validated through a TypeAdapter."""
        func = type_adapter_func_lazy("builtins", "int")
        assert func("3") == 3

    def test_resolves_the_module_only_once(self, count_imports):
        """The resolved adapter is cached across validations."""
        func = type_adapter_func_lazy("decimal", "Decimal")
        for _ in range(5):
            func("1.5")
        assert count_imports.count("decimal") == 1

    def test_does_not_resolve_before_first_call(self, count_imports):
        """Building the validator must not import anything."""
        type_adapter_func_lazy("decimal", "Decimal")
        assert count_imports == []

    def test_missing_module_raises_validation_error(self):
        """An unimportable module surfaces as PydanticCustomError."""
        func = type_adapter_func_lazy("quasar_typing_no_such_module", "T")
        with pytest.raises(PydanticCustomError):
            func(1)

    def test_missing_attribute_raises_validation_error(self):
        """A missing attribute surfaces as PydanticCustomError."""
        func = type_adapter_func_lazy("decimal", "NoSuchAttribute")
        with pytest.raises(PydanticCustomError):
            func(1)


class TestModelValidatorWrappers:
    """The ``model_validate`` / ``TypeAdapter`` validator wrappers."""

    def test_model_validate_validator(self):
        """Returns a schema generator around model_validate."""
        v = model_validate_validator(Point)
        assert isinstance(v, _SchemaMarker)
        assert _run(v, {"x": 1}) == Point(x=1)

    def test_model_validate_validator_lazy(self):
        """Returns a schema generator around a deferred model_validate."""
        v = model_validate_validator_lazy("tests.utils.test_utils", "Point")
        assert isinstance(v, _SchemaMarker)
        assert _run(v, {"x": 1}) == Point(x=1)

    def test_type_adapter_validator(self):
        """Returns a schema generator around a TypeAdapter."""
        v = type_adapter_validator(int)
        assert isinstance(v, _SchemaMarker)
        assert _run(v, "3") == 3

    def test_type_adapter_validator_lazy(self):
        """Returns a schema generator around a deferred TypeAdapter."""
        v = type_adapter_validator_lazy("decimal", "Decimal")
        assert isinstance(v, _SchemaMarker)
        assert _run(v, "1.5") == Decimal("1.5")

    def test_end_to_end_in_annotation(self):
        """The lazy validator works inside an Annotated type."""
        from typing import Annotated, Any

        T = Annotated[
            Any, model_validate_validator_lazy("tests.utils.test_utils", "Point")
        ]
        assert TypeAdapter(T).validate_python({"x": 4}) == Point(x=4)
        with pytest.raises(ValidationError):
            TypeAdapter(T).validate_python({"x": "bad"})


class Pair(NamedTuple):
    """A tuple subclass used as a tuple-coercion target."""

    a: int
    b: int


class Box:
    """A plain class constructible from keyword arguments."""

    def __init__(self, x: int = 0) -> None:
        self.x = x


class TestSimpleTupleCoersionFunc:
    """Splatting a tuple into a constructor."""

    def test_tuple_is_splatted(self):
        """A tuple becomes ``t(*value)``."""
        assert tuple_coersion_func(Pair)((1, 2)) == Pair(1, 2)

    def test_existing_instance_passes_through_unchanged(self):
        """A tuple that is already a ``t`` is not rebuilt."""
        pair = Pair(1, 2)
        assert tuple_coersion_func(Pair)(pair) is pair

    @pytest.mark.parametrize("value", [[1, 2], {"a": 1, "b": 2}, 5, "ab"])
    def test_non_tuples_pass_through_untouched(self, value):
        """Only tuples are coerced; others are left for later validators."""
        assert tuple_coersion_func(Pair)(value) is value

    def test_wrong_arity_raises_validation_error(self):
        """A constructor failure surfaces as PydanticCustomError."""
        with pytest.raises(PydanticCustomError, match="Pair"):
            tuple_coersion_func(Pair)((1, 2, 3))


class TestSimpleTupleCoersionFuncLazy:
    """Deferred tuple coercion."""

    TARGET = ("tests.utils.test_utils", "Pair")

    def test_tuple_is_splatted(self):
        """A tuple becomes the resolved type."""
        func = tuple_coersion_func_lazy(*self.TARGET)
        assert func((1, 2)) == Pair(1, 2)

    def test_non_tuple_passes_through_untouched(self):
        """Non-tuples are returned as the identical object."""
        func = tuple_coersion_func_lazy(*self.TARGET)
        value = [1, 2]
        assert func(value) is value

    def test_resolves_the_module_only_once(self, count_imports):
        """The resolved coercion is cached across validations."""
        func = tuple_coersion_func_lazy(*self.TARGET)
        for _ in range(5):
            func((1, 2))
        assert count_imports.count(self.TARGET[0]) == 1

    def test_does_not_resolve_before_first_call(self, count_imports):
        """Building the coercion must not import anything."""
        tuple_coersion_func_lazy(*self.TARGET)
        assert count_imports == []

    def test_missing_module_raises_validation_error(self):
        """An unimportable module surfaces as PydanticCustomError."""
        func = tuple_coersion_func_lazy("quasar_typing_no_mod", "T")
        with pytest.raises(PydanticCustomError):
            func((1, 2))

    def test_missing_attribute_raises_validation_error(self):
        """A missing attribute surfaces as PydanticCustomError."""
        func = tuple_coersion_func_lazy(self.TARGET[0], "NoSuchName")
        with pytest.raises(PydanticCustomError):
            func((1, 2))


class TestSimpleDictCoersionFunc:
    """Splatting a dict into a constructor."""

    def test_dict_is_splatted(self):
        """A dict becomes ``t(**value)``."""
        assert dict_coersion_func(Point)({"x": 3}) == Point(x=3)

    def test_existing_instance_passes_through_unchanged(self):
        """A value that is already a ``t`` is not rebuilt."""
        point = Point(x=1)
        assert dict_coersion_func(Point)(point) is point

    @pytest.mark.parametrize("value", [[("x", 1)], (1,), 5, "x", None])
    def test_non_dicts_pass_through_untouched(self, value):
        """Only dicts are coerced; others are left for later validators."""
        assert dict_coersion_func(Point)(value) is value

    def test_empty_dict_is_coerced_by_default(self):
        """With ``allow_empty`` (the default), ``{}`` builds ``t()``."""
        assert dict_coersion_func(Box)({}).x == 0

    def test_empty_dict_passes_through_when_disallowed(self):
        """With ``allow_empty=False``, ``{}`` is returned unchanged."""
        value: dict = {}
        func = dict_coersion_func(Box, allow_empty=False)
        assert func(value) is value

    def test_non_empty_dict_still_coerced_when_empty_disallowed(self):
        """``allow_empty=False`` only affects empty dicts."""
        func = dict_coersion_func(Box, allow_empty=False)
        assert func({"x": 2}).x == 2

    def test_dict_subclass_is_coerced(self):
        """Any ``dict`` subclass counts as a dict."""
        func = dict_coersion_func(Point)
        assert func(OrderedDict(x=5)) == Point(x=5)

    def test_instance_wins_over_dict_check(self):
        """A dict-subclass target is not rebuilt from itself."""
        func = dict_coersion_func(OrderedDict)
        value = OrderedDict(a=1)
        assert func(value) is value

    def test_bad_contents_raise_validation_error(self):
        """A constructor failure surfaces as PydanticCustomError."""
        with pytest.raises(PydanticCustomError, match="Point"):
            dict_coersion_func(Point)({"x": "not an int"})

    def test_unknown_keyword_raises_validation_error(self):
        """Keys the constructor rejects are wrapped, not leaked."""
        with pytest.raises(PydanticCustomError):
            dict_coersion_func(Box)({"nope": 1})

    def test_non_string_keys_raise_validation_error(self):
        """``t(**value)`` TypeErrors are wrapped too."""
        with pytest.raises(PydanticCustomError):
            dict_coersion_func(Box)({1: 2})

    def test_braces_in_constructor_error_do_not_break_message(self):
        """Brace characters in the cause must not be re-interpreted."""

        class Braces:
            def __init__(self, **kwargs):
                raise KeyError("{x} {0}")

        with pytest.raises(PydanticCustomError) as info:
            dict_coersion_func(Braces)({"a": 1})
        assert "{x} {0}" in info.value.message()

    def test_original_exception_is_chained(self):
        """The constructor's exception is kept as ``__cause__``."""
        with pytest.raises(PydanticCustomError) as info:
            dict_coersion_func(Box)({"nope": 1})
        assert isinstance(info.value.__cause__, TypeError)


class TestSimpleDictCoersionFuncLazy:
    """Deferred dict coercion."""

    TARGET = ("tests.utils.test_utils", "Point")

    def test_dict_is_splatted(self):
        """A dict becomes the resolved type."""
        func = dict_coersion_func_lazy(*self.TARGET)
        assert func({"x": 1}) == Point(x=1)

    def test_instance_passes_through_unchanged(self):
        """An existing instance is returned as the identical object."""
        func = dict_coersion_func_lazy(*self.TARGET)
        point = Point(x=1)
        assert func(point) is point

    def test_allow_empty_is_forwarded(self):
        """``allow_empty=False`` reaches the resolved coercion."""
        value: dict = {}
        func = dict_coersion_func_lazy(*self.TARGET, allow_empty=False)
        assert func(value) is value

    def test_empty_dict_coerced_by_default(self):
        """The default allows empty dicts, so a required field fails."""
        func = dict_coersion_func_lazy(*self.TARGET)
        with pytest.raises(PydanticCustomError):
            func({})

    def test_resolves_the_module_only_once(self, count_imports):
        """The resolved coercion is cached across validations."""
        func = dict_coersion_func_lazy(*self.TARGET)
        for _ in range(5):
            func({"x": 1})
        assert count_imports.count(self.TARGET[0]) == 1

    def test_does_not_resolve_before_first_call(self, count_imports):
        """Building the coercion must not import anything."""
        dict_coersion_func_lazy(*self.TARGET)
        assert count_imports == []

    def test_missing_module_raises_validation_error(self):
        """An unimportable module surfaces as PydanticCustomError."""
        func = dict_coersion_func_lazy("quasar_typing_no_mod", "T")
        with pytest.raises(PydanticCustomError):
            func({"x": 1})

    def test_missing_attribute_raises_validation_error(self):
        """A missing attribute surfaces as PydanticCustomError."""
        func = dict_coersion_func_lazy(self.TARGET[0], "NoSuchName")
        with pytest.raises(PydanticCustomError):
            func({"x": 1})


class TestCoersionValidatorWrappers:
    """The tuple and dict validator constructors."""

    def test_tuple_validator(self):
        """Returns a schema generator around tuple coercion."""
        v = tuple_coersion_validator(Pair)
        assert isinstance(v, _SchemaMarker)
        assert _run(v, (1, 2)) == Pair(1, 2)

    def test_tuple_validator_lazy(self):
        """Returns a schema generator around deferred tuple coercion."""
        v = tuple_coersion_validator_lazy(
            "tests.utils.test_utils", "Pair"
        )
        assert isinstance(v, _SchemaMarker)
        assert _run(v, (1, 2)) == Pair(1, 2)

    def test_dict_validator(self):
        """Returns a schema generator around dict coercion."""
        v = dict_coersion_validator(Point)
        assert isinstance(v, _SchemaMarker)
        assert _run(v, {"x": 1}) == Point(x=1)

    def test_dict_validator_forwards_allow_empty(self):
        """``allow_empty`` is forwarded to the coercion."""
        v = dict_coersion_validator(Box, allow_empty=False)
        value: dict = {}
        assert _run(v, value) is value

    def test_dict_validator_lazy(self):
        """Returns a schema generator around deferred dict coercion."""
        v = dict_coersion_validator_lazy(
            "tests.utils.test_utils", "Point", allow_empty=False
        )
        assert isinstance(v, _SchemaMarker)
        assert _run(v, {"x": 1}) == Point(x=1)
        value: dict = {}
        assert _run(v, value) is value


class TestCoersionEndToEnd:
    """Coercion plus isinstance, as used by the ``*Type`` aliases."""

    def adapter(self, allow_empty: bool) -> TypeAdapter:
        return TypeAdapter(
            Annotated[
                Any,
                dict_coersion_validator_lazy(
                    "tests.utils.test_utils", "Point", allow_empty=allow_empty
                ),
                isinstance_validator_lazy("tests.utils.test_utils", "Point"),
            ]
        )

    def test_dict_becomes_instance(self):
        """A dict is coerced, then passes the isinstance check."""
        assert self.adapter(False).validate_python({"x": 2}) == Point(x=2)

    def test_instance_is_returned_identically(self):
        """An instance passes through both validators untouched."""
        point = Point(x=1)
        assert self.adapter(False).validate_python(point) is point

    def test_empty_dict_rejected_when_disallowed(self):
        """``{}`` is not coerced, so the isinstance check rejects it."""
        with pytest.raises(ValidationError, match="Expected an instance"):
            self.adapter(False).validate_python({})

    def test_empty_dict_attempted_when_allowed(self):
        """``{}`` is coerced, and fails on the missing field instead."""
        with pytest.raises(ValidationError, match="Could not coerce"):
            self.adapter(True).validate_python({})

    def test_bad_dict_reports_coercion_failure(self):
        """A dict that cannot build the type says so."""
        with pytest.raises(ValidationError, match="Could not coerce"):
            self.adapter(False).validate_python({"x": "bad"})

    @pytest.mark.parametrize("value", [5, "x", [("x", 1)], None])
    def test_non_dict_is_rejected_by_isinstance(self, value):
        """Non-dicts skip coercion and fail the isinstance check."""
        with pytest.raises(ValidationError, match="Expected an instance"):
            self.adapter(False).validate_python(value)

    def test_tuple_coercion_in_annotation(self):
        """A tuple field coerces into a NamedTuple-like target."""
        ta = TypeAdapter(
            Annotated[
                Any,
                tuple_coersion_validator(Pair),
                isinstance_validator(Pair),
            ]
        )
        assert ta.validate_python((1, 2)) == Pair(1, 2)
        with pytest.raises(ValidationError):
            ta.validate_python((1, 2, 3))


class OtherModel(BaseModel):
    """A second model, to check validators do not share a type."""

    y: int


class TestValidateCallFunc:
    """Validation of a value as an instance of ``t`` via ``validate_call``."""

    def test_accepts_instance_of_target(self):
        """An instance of ``t`` is returned unchanged."""
        box = Point(x=1)
        assert validate_call_func(Point)(box) is box

    def test_accepts_subclass_instance(self):
        """Instances of subclasses are valid."""

        class SubPoint(Point):
            pass

        box = SubPoint(x=1)
        assert validate_call_func(Point)(box) is box

    @pytest.mark.parametrize("value", [Decimal(1), 5, "x", None])
    def test_rejects_instance_of_other_type(self, value):
        """A value that is not a ``t`` raises a validation error."""
        with pytest.raises(ValidationError):
            validate_call_func(Point)(value)

    def test_rejects_the_class_itself(self):
        """Passing the class is not passing an instance of ``t``."""
        with pytest.raises(ValidationError):
            validate_call_func(Point)(Point)

    def test_independent_validators_do_not_share_a_type(self):
        """Each call binds its own ``t``."""
        point_func = validate_call_func(Point)
        other_func = validate_call_func(OtherModel)
        other_func(OtherModel(y=1))
        point_func(Point(x=1))
        with pytest.raises(ValidationError):
            other_func(Point(x=1))


class TestValidateCallFuncLazy:
    """Deferred ``validate_call`` validation."""

    TARGET = ("tests.utils.test_utils", "Point")

    def test_resolves_the_module_only_once(self, count_imports):
        """The resolved validator is cached across validations."""
        func = validate_call_func_lazy(*self.TARGET)
        for _ in range(5):
            func(Point(x=1))
        assert count_imports.count(self.TARGET[0]) == 1

    def test_does_not_resolve_before_first_call(self, count_imports):
        """Building the validator must not import anything."""
        validate_call_func_lazy(*self.TARGET)
        assert count_imports == []

    def test_missing_module_raises_validation_error(self):
        """An unimportable module surfaces as PydanticCustomError."""
        func = validate_call_func_lazy("quasar_typing_no_mod", "T")
        with pytest.raises(PydanticCustomError):
            func(1)

    def test_missing_attribute_raises_validation_error(self):
        """A missing attribute surfaces as PydanticCustomError."""
        func = validate_call_func_lazy(self.TARGET[0], "NoSuchName")
        with pytest.raises(PydanticCustomError):
            func(1)

    def test_accepts_instance_of_target(self):
        """An instance of the resolved type is returned unchanged."""
        box = Point(x=1)
        assert validate_call_func_lazy(*self.TARGET)(box) is box

    def test_rejects_other_type(self):
        """A value that is not the resolved type raises."""
        with pytest.raises(ValidationError):
            validate_call_func_lazy(*self.TARGET)(Decimal(1))


class TestValidateCallValidatorWrappers:
    """The ``validate_call`` validator constructors."""

    def test_validator_is_after_validator(self):
        """Returns a schema generator."""
        assert isinstance(validate_call_validator(Point), _SchemaMarker)

    def test_validator_lazy_is_after_validator(self):
        """Returns a schema generator, without importing the target."""
        v = validate_call_validator_lazy("tests.utils.test_utils", "Point")
        assert isinstance(v, _SchemaMarker)

    def test_end_to_end_in_annotation(self):
        """Accepts instances and rejects everything else in a TypeAdapter."""
        ta = TypeAdapter(
            Annotated[
                Any, validate_call_validator_lazy("tests.utils.test_utils", "Point")
            ]
        )
        box = Point(x=1)
        assert ta.validate_python(box) is box
        with pytest.raises(ValidationError):
            ta.validate_python(Decimal(1))
        with pytest.raises(ValidationError):
            ta.validate_python(Point)


class TestCheckModule:
    """The fail-fast dependency guard."""

    def test_present_dependency_is_silent(self):
        """An importable dependency raises nothing."""
        assert check_module("decimal", "quasar_typing.test") is None

    def test_absent_dependency_raises_import_error(self):
        """A missing dependency raises ImportError naming both parties."""
        with pytest.raises(ImportError) as exc:
            check_module("quasar_typing_no_such_module", "quasar_typing.test")
        assert "quasar_typing.test" in str(exc.value)
        assert "quasar_typing_no_such_module" in str(exc.value)

    def test_does_not_import_the_dependency(self, count_imports):
        """
        The guard uses find_spec, so it never imports the dependency.

        This is what keeps the guard ~1000x cheaper than the
        import_module call it replaced.
        """
        check_module("decimal", "quasar_typing.test")
        assert count_imports == []


class TestCannotInstantiate:
    """
    The guard mixin that refuses instantiation.

    See test_instantiation_contract.py for the package-wide assertion
    that every annotation-only marker inherits this, and that the
    genuinely constructible classes do not.
    """

    def test_direct_instantiation_raises(self):
        """Constructing it raises TypeError naming the class."""
        from quasar_typing.utils import CannotInstantiate

        with pytest.raises(TypeError, match="CannotInstantiate"):
            CannotInstantiate()

    def test_subclass_instantiation_raises_with_subclass_name(self):
        """A subclass is refused too, and reports its own name."""
        from quasar_typing.utils import CannotInstantiate

        class Marker(CannotInstantiate):
            pass

        with pytest.raises(TypeError, match="Marker"):
            Marker()

    def test_arguments_are_ignored(self):
        """Arguments do not provide a way around the guard."""
        from quasar_typing.utils import CannotInstantiate

        with pytest.raises(TypeError):
            CannotInstantiate(1, two=2)


class TestImportLaziness:
    """Decorating a function must not import pydantic."""

    @pytest.mark.parametrize(
        "decorator", ["before_validator_decorator", "after_validator_decorator"]
    )
    def test_decorator_does_not_import_pydantic(self, decorator):
        code = (
            "import sys\n"
            f"from quasar_typing.utils import {decorator}\n"
            f"m = {decorator}(str)\n"
            "assert 'pydantic' not in sys.modules\n"
            "assert 'pydantic_core' not in sys.modules\n"
        )
        subprocess.run([sys.executable, "-c", code], check=True)

    def test_marker_exposes_both_schema_hooks(self):
        marker = _SchemaMarker(lambda source, handler: handler(source))
        assert marker.get_pydantic_core_schema is not None
        assert callable(marker.__get_pydantic_core_schema__)
