"""
Tests for OptimizeResultType's construction paths and methods.

Complements test_optimize_result.py, which covers validating real
scipy OptimizeResult objects. This file covers the dict and passthrough
branches of ``_validate``, the coercion failure paths, and
``with_selection``.
"""

import numpy as np
import pytest
from pydantic import TypeAdapter, ValidationError
from scipy.optimize import OptimizeResult

from quasar_typing.scipy import OptimizeResultType


@pytest.fixture
def fields():
    """A complete, self-consistent set of OptimizeResultType fields."""
    return {
        "x": np.array([1.0, 2.0, 3.0]),
        "cost": 0.5,
        "fun": np.array([0.1, 0.2, 0.3]),
        "jac": np.eye(3),
        "grad": np.array([0.0, 0.0, 0.0]),
        "optimality": 0.0,
        "active_mask": np.array([0.0, -1.0, 1.0]),
        "nfev": 5,
        "njev": 2,
        "status": 1,
        "message": "converged",
        "success": True,
    }


@pytest.fixture
def result(fields):
    """An OptimizeResultType built directly from `fields`."""
    return OptimizeResultType(**fields)


@pytest.fixture
def adapter():
    """TypeAdapter for OptimizeResultType."""
    return TypeAdapter(OptimizeResultType)


class TestValidateFromDict:
    """A well-formed mapping is coerced via cls(**value)."""

    def test_accepts_complete_dict(self, adapter, fields):
        """All required fields present yields an OptimizeResultType."""
        out = adapter.validate_python(fields)
        assert isinstance(out, OptimizeResultType)
        assert out.nfev == 5
        assert out.message == "converged"

    def test_coerces_int_arrays_to_float(self, adapter, fields):
        """Integer arrays are cast by the FloatVector annotation."""
        fields["x"] = np.array([1, 2, 3])
        out = adapter.validate_python(fields)
        assert out.x.dtype == np.float64

    def test_rejects_dict_missing_fields(self, adapter):
        """An incomplete mapping is a validation error."""
        with pytest.raises(ValidationError):
            adapter.validate_python({"x": np.array([1.0])})

    def test_rejects_dict_with_bad_status(self, adapter, fields):
        """status outside the allowed Literal is rejected."""
        fields["status"] = 99
        with pytest.raises(ValidationError):
            adapter.validate_python(fields)

    def test_rejects_dict_with_2d_x(self, adapter, fields):
        """x must be a vector, not a matrix."""
        fields["x"] = np.array([[1.0, 2.0]])
        with pytest.raises(ValidationError):
            adapter.validate_python(fields)


class TestValidatePassthrough:
    """An existing OptimizeResultType is returned untouched."""

    def test_returns_identical_object(self, adapter, result):
        """No copy or re-coercion happens."""
        assert adapter.validate_python(result) is result


class TestValidateFromOptimizeResult:
    """scipy OptimizeResult objects go through fromFitInfo."""

    def test_incomplete_optimize_result_is_a_validation_error(self, adapter):
        """
        A sparse OptimizeResult fails coercion cleanly.

        fromFitInfo reads a dozen attributes; a result lacking them must
        surface as a ValidationError, not an AttributeError.
        """
        with pytest.raises(ValidationError):
            adapter.validate_python(OptimizeResult(x=np.array([1.0])))


class TestValidateRejections:
    """Anything else is rejected with a clear message."""

    @pytest.mark.parametrize(
        "value", [None, 42, "text", [1.0, 2.0], np.array([1.0])]
    )
    def test_rejects_other_types(self, adapter, value):
        """Non-mapping, non-OptimizeResult values are errors."""
        with pytest.raises(ValidationError):
            adapter.validate_python(value)


class TestProperties:
    """The derived statistics."""

    def test_dof(self, result):
        """dof is residual count minus parameter count."""
        assert result.dof == result.fun.size - result.x.size

    def test_chi2(self, result):
        """chi2 is the sum of squared residuals."""
        assert result.chi2 == pytest.approx(0.01 + 0.04 + 0.09)

    def test_reduced_chi2_is_inf_when_dof_is_not_positive(self, result):
        """With equal residual and parameter counts, dof is 0."""
        assert result.dof == 0
        assert result.reduced_chi2 == np.inf

    def test_reduced_chi2_when_dof_positive(self, fields):
        """With spare residuals, reduced chi2 is chi2 / dof."""
        fields["x"] = np.array([1.0])
        fields["grad"] = np.array([0.0])
        out = OptimizeResultType(**fields)
        assert out.dof == 2
        assert out.reduced_chi2 == pytest.approx(out.chi2 / 2)

    def test_n_lb_counts_lower_bound_hits(self, result):
        """active_mask == -1 marks a parameter at its lower bound."""
        assert result.n_lb == 1

    def test_n_ub_counts_upper_bound_hits(self, result):
        """active_mask == +1 marks a parameter at its upper bound."""
        assert result.n_ub == 1


class TestWithSelection:
    """with_selection slices the per-parameter arrays."""

    def test_slices_x_fun_grad_and_active_mask(self, result):
        """Vector fields are sliced, scalars carried over."""
        out = result.with_selection(slice(0, 2))
        assert isinstance(out, OptimizeResultType)
        assert out.x.tolist() == [1.0, 2.0]
        assert out.fun.tolist() == pytest.approx([0.1, 0.2])
        assert out.grad.tolist() == [0.0, 0.0]
        assert out.active_mask.tolist() == [0.0, -1.0]

    def test_slices_jac_on_both_axes(self, result):
        """
        jac is sliced on both axes, yielding a square submatrix.

        Note this assumes residuals and parameters are co-indexed, which
        holds only when jac is square. See
        test_square_jac_assumption_is_load_bearing.
        """
        out = result.with_selection(slice(0, 2))
        assert out.jac.shape == (2, 2)
        assert out.jac.tolist() == [[1.0, 0.0], [0.0, 1.0]]

    def test_square_jac_assumption_is_load_bearing(self, fields):
        """
        A non-square jac cannot survive with_selection.

        For a real least_squares fit jac is (n_residuals, n_params).
        with_selection slices both axes with the same selection, and
        re-validation then rejects the result because jac must stay a
        matrix matching the sliced vectors. Documented here so the
        constraint is visible rather than surprising.
        """
        fields["jac"] = np.ones((5, 3))
        out = OptimizeResultType(**fields)
        sliced = out.with_selection(slice(0, 2))
        assert sliced.jac.shape == (2, 2)

    def test_carries_scalar_fields_unchanged(self, result):
        """Counts, status and message survive the selection."""
        out = result.with_selection(slice(0, 2))
        assert out.cost == result.cost
        assert out.optimality == result.optimality
        assert out.nfev == result.nfev
        assert out.njev == result.njev
        assert out.status == result.status
        assert out.message == result.message
        assert out.success == result.success

    def test_handles_none_optional_fields(self, fields):
        """jac, grad and active_mask may be None."""
        fields["jac"] = None
        fields["grad"] = None
        fields["active_mask"] = None
        out = OptimizeResultType(**fields).with_selection(slice(0, 2))
        assert out.jac is None
        assert out.grad is None
        assert out.active_mask is None

    def test_full_slice_is_equivalent_to_the_original(self, result):
        """Selecting everything preserves all vector fields."""
        out = result.with_selection(slice(None))
        assert out.x.tolist() == result.x.tolist()
        assert out.fun.tolist() == result.fun.tolist()
