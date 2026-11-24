"""
No public annotation type may be instantiated into a meaningless object.

Most exported names exist only to be used in annotations: validating
through one returns the underlying third-party object, never an instance
of the name itself. Constructing one would hand back an empty object
that looks usable but is not.

The package achieves this two ways, and which one applies to a given
name changes as the design evolves:

* a real class inherits ``CannotInstantiate``, whose ``__new__`` raises;
* a PEP 695 ``type`` alias is a ``TypeAliasType``, which is simply not
  callable.

These tests therefore classify each name at runtime rather than
hard-coding which shape it has, so moving a name between the two does
not need a test edit -- only moving it in or out of
``CONSTRUCTIBLE`` does.
"""

from importlib import import_module

import numpy as np
import pytest
from pydantic import TypeAdapter, ValidationError

from quasar_typing.errors import RegressionError
from quasar_typing.string_selections import DataTypes, StringSelection

# Public annotation types, by the path callers import them from.
ANNOTATION_TYPES = [
    ("quasar_typing.numpy", name)
    for name in (
        "Array",
        "FloatingArray",
        "IntegerArray",
        "BooleanArray",
        "StrArray",
        "FloatArray",
        "FloatVector",
        "FloatMatrix",
        "FloatCube",
        "IntArray",
        "IntVector",
        "IntMatrix",
        "IntCube",
        "BoolArray",
        "BoolVector",
        "BoolMatrix",
        "BoolCube",
        "FittableFloatArray",
        "FittableFloatVector",
        "SortedFloatVector",
        "SortedIntVector",
        "CoordsTuple",
        "SpectrumCoordsTuple",
        "FittableCoordsTuple",
        "RandomStateType",
        "StrictRandomStateType",
    )
] + [
    ("quasar_typing.scipy", name)
    for name in (
        "SparseArray",
        "SparseMatrix",
        "CSRArray",
        "CSRMatrix",
        "DIAArray",
        "DIAMatrix",
        "RVHistogram",
        "RVContinuous",
        "RVContinuousFrozen",
    )
] + [
    ("quasar_typing.astropy", name)
    for name in (
        "UnitType",
        "CompositeUnitType",
        "QuantityType",
        "TableType",
        "QTableType",
        "RowType",
        "ColumnType",
        "HDUListType",
        "PrimaryHDUType",
        "ImageHDUType",
        "BinTableHDUType",
        "ModelType",
        "Fittable1DModelType",
        "ParameterType",
        "CompoundModelType",
        "SkyCoordType",
        "CosmologyType",
    )
] + [
    ("quasar_typing.pandas", "StrictDataFrameType"),
    ("quasar_typing.pandas", "DataFrameType"),
]

IDS = [f"{module.split('.')[-1]}.{name}" for module, name in ANNOTATION_TYPES]

# Names that take real constructor arguments and must keep working.
# OptimizeResultType has a @validate_call __init__; the StringSelection
# family are set subclasses; the error types are plain exceptions.
CONSTRUCTIBLE = ("OptimizeResultType", "StringSelection", "RegressionError")


def resolve(module: str, name: str):
    """
    Import `module` and return its `name` attribute.

    Parameters
    ----------
    module : str
        Importable module path.
    name : str
        Public attribute to fetch.

    Returns
    -------
    Any
        Either a class or a ``TypeAliasType``, depending on how the
        name is currently implemented.
    """
    return getattr(import_module(module), name)


# The subset currently implemented as real classes rather than type
# aliases. Computed once at collection time so the schema test below
# parametrizes over exactly the applicable names instead of skipping.
MARKER_CLASSES = [
    (module, name)
    for module, name in ANNOTATION_TYPES
    if isinstance(resolve(module, name), type)
]
MARKER_IDS = [
    f"{module.split('.')[-1]}.{name}" for module, name in MARKER_CLASSES
]


class TestAnnotationTypesAreNotInstantiable:
    """Neither shape may be constructed."""

    @pytest.mark.parametrize(
        ("module", "name"), ANNOTATION_TYPES, ids=IDS
    )
    def test_calling_it_raises_type_error(self, module, name):
        """
        Constructing the name raises TypeError, whichever shape it has.

        A guarded class reports "cannot be instantiated"; a type alias
        reports that it is not callable. Both are acceptable, and the
        message is checked against the shape so that a class which
        quietly lost its guard cannot pass by looking like an alias.
        """
        obj = resolve(module, name)
        with pytest.raises(TypeError) as exc:
            obj()

        message = str(exc.value)
        if isinstance(obj, type):
            assert "cannot be instantiated" in message, (
                f"{name} is a class but is not guarded by CannotInstantiate"
            )
        else:
            assert "not callable" in message, message

    @pytest.mark.parametrize(
        ("module", "name"), ANNOTATION_TYPES, ids=IDS
    )
    def test_arguments_do_not_bypass_the_guard(self, module, name):
        """Passing arguments is refused too."""
        obj = resolve(module, name)
        with pytest.raises(TypeError):
            obj([1.0, 2.0])

    @pytest.mark.parametrize(
        ("module", "name"), MARKER_CLASSES, ids=MARKER_IDS
    )
    def test_marker_classes_define_their_own_schema(self, module, name):
        """
        A guarded class must not inherit CannotInstantiate's schema.

        CannotInstantiate supplies a permissive pass-through schema, so a
        marker class that forgot to override it would accept any value
        instead of validating. Type aliases are exempt: they carry their
        validators in the Annotated metadata instead.
        """
        obj = resolve(module, name)
        has_own = any(
            "__get_pydantic_core_schema__" in klass.__dict__
            for klass in obj.__mro__
            if klass.__name__ != "CannotInstantiate"
        )
        assert has_own, (
            f"{name} would inherit CannotInstantiate's permissive schema"
        )


class TestConstructibleClassesStillWork:
    """The genuinely constructible exports are untouched."""

    def test_string_selection(self):
        """StringSelection is a set subclass users build directly."""
        assert sorted(StringSelection({"a"})) == ["a"]

    def test_string_selection_subclass_expands_all(self):
        """A concrete selection expands the "all" sentinel."""
        assert sorted(DataTypes({"all"})) == ["ba", "em", "fe", "hg", "pl"]

    def test_optimize_result_type(self):
        """OptimizeResultType has a validated __init__."""
        from quasar_typing.scipy import OptimizeResultType

        result = OptimizeResultType(
            x=np.array([1.0, 2.0]),
            cost=0.5,
            fun=np.array([0.1, 0.2]),
            jac=np.eye(2),
            grad=np.array([0.0, 0.0]),
            optimality=0.0,
            active_mask=np.array([0.0, 0.0]),
            nfev=1,
            njev=1,
            status=1,
            message="ok",
            success=True,
        )
        assert result.nfev == 1
        assert result.chi2 == pytest.approx(0.05)

    def test_optimize_result_type_rejects_missing_fields(self):
        """Its @validate_call __init__ still enforces the field set."""
        from quasar_typing.scipy import OptimizeResultType

        with pytest.raises(ValidationError):
            OptimizeResultType()

    def test_error_classes(self):
        """The exception types are ordinary classes."""
        assert str(RegressionError("boom")) == "boom"

    @pytest.mark.parametrize("name", CONSTRUCTIBLE)
    def test_constructible_names_are_not_in_the_guarded_list(self, name):
        """The two lists must not overlap."""
        guarded = {n for _, n in ANNOTATION_TYPES}
        assert name not in guarded


class TestValidationIsUnaffected:
    """The guard must not weaken validation."""

    @pytest.mark.parametrize(
        ("module", "name", "good", "bad"),
        [
            ("quasar_typing.numpy", "FloatVector", [1.0, 2.0], "garbage"),
            ("quasar_typing.numpy", "IntVector", [1, 2], [1.5]),
            ("quasar_typing.scipy", "SparseArray", None, 42),
            ("quasar_typing.astropy", "ModelType", None, 42),
            ("quasar_typing.astropy", "TableType", None, 42),
        ],
    )
    def test_accepts_good_rejects_bad(self, module, name, good, bad):
        """Annotation types still validate strictly, not permissively."""
        adapter = TypeAdapter(resolve(module, name))
        if good is not None:
            assert adapter.validate_python(good) is not None
        with pytest.raises(ValidationError):
            adapter.validate_python(bad)
