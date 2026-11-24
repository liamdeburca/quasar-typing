"""
Tests for the validator helpers in quasar_typing.utils.

These helpers underpin every lazily-validated type in the package: the
``*_lazy`` variants resolve a third-party class by name on first use, so
that importing an annotation never imports its dependency.
"""

from decimal import Decimal

import pytest
from pydantic import AfterValidator, BeforeValidator
from pydantic_core import PydanticCustomError

from quasar_typing import utils
from quasar_typing.utils import (
    after_validator_decorator,
    before_validator_decorator,
    check_module,
    isinstance_func,
    isinstance_func_lazy,
    isinstance_validator,
    isinstance_validator_lazy,
    simple_coersion_func,
    simple_coersion_func_lazy,
    simple_coersion_validator,
    simple_coersion_validator_lazy,
)


@pytest.fixture
def count_imports(monkeypatch):
    """
    Record every ``import_module`` call made by quasar_typing.utils.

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
        """Wraps a function as a pydantic BeforeValidator."""
        v = before_validator_decorator(str)
        assert isinstance(v, BeforeValidator)
        assert v.func is str

    def test_after_validator_decorator(self):
        """Wraps a function as a pydantic AfterValidator."""
        v = after_validator_decorator(str)
        assert isinstance(v, AfterValidator)
        assert v.func is str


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
        """Returns an AfterValidator around an isinstance check."""
        v = isinstance_validator(Decimal)
        assert isinstance(v, AfterValidator)
        assert v.func(Decimal(1)) == Decimal(1)

    def test_isinstance_validator_lazy(self):
        """Returns an AfterValidator around a deferred check."""
        v = isinstance_validator_lazy("decimal", "Decimal")
        assert isinstance(v, AfterValidator)
        assert v.func(Decimal(1)) == Decimal(1)

    def test_simple_coersion_validator(self):
        """Returns a BeforeValidator around a coercion."""
        v = simple_coersion_validator(Decimal)
        assert isinstance(v, BeforeValidator)
        assert v.func("1.5") == Decimal("1.5")

    def test_simple_coersion_validator_lazy(self):
        """Returns a BeforeValidator around a deferred coercion."""
        v = simple_coersion_validator_lazy("decimal", "Decimal")
        assert isinstance(v, BeforeValidator)
        assert v.func("1.5") == Decimal("1.5")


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
