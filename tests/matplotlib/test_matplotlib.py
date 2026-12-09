"""Tests for matplotlib type annotations.

Each name validates with ``isinstance`` against the matching matplotlib
class: real objects are accepted, ``None`` and unrelated objects rejected.
"""

import matplotlib
import pytest
from packaging.version import Version
from pydantic import BaseModel, ConfigDict, ValidationError

from quasar_typing import matplotlib as qm

NAMES = sorted(n for n in qm.__all__ if n.endswith("Type"))


def _model(annotation):
    class Model(BaseModel):
        model_config = ConfigDict(arbitrary_types_allowed=True)
        value: annotation

    return Model


def _artists(fig, ax):
    """Map each exported name to a real instance it must accept."""
    import numpy as np

    x = np.linspace(0, 1, 5)
    (line,) = ax.plot(x, x, label="line")
    errorbar = ax.errorbar(x, x, yerr=0.1)
    bar = ax.bar(x, x)
    rect = bar.patches[0]
    note = ax.annotate("a", (0, 0))
    fill = ax.fill_between(x, x, x + 1)
    poly = ax.fill_between(x, x, x + 1)
    lines = ax.vlines(x, 0, 1)
    scatter = ax.scatter(x, x)
    image = ax.imshow(np.zeros((2, 2)))
    legend = ax.legend()
    colorbar = fig.colorbar(image, ax=ax)
    cases = {
        "AxesType": ax,
        "AxisType": ax.xaxis,
        "SecondaryAxisType": ax.secondary_xaxis("top"),
        "FigureType": fig,
        "SubFigureType": fig.subfigures(1, 1),
        "ArtistType": line,
        "TextType": note,
        "AnnotationType": note,
        "Line2DType": line,
        "PatchType": rect,
        "RectangleType": rect,
        "PolyCollectionType": poly,
        "LineCollectionType": lines,
        "PathCollectionType": scatter,
        "ErrorbarContainerType": errorbar,
        "BarContainerType": bar,
        "LegendType": legend,
        "ColorbarType": colorbar,
        "ColormapType": matplotlib.colormaps["viridis"],
        "NormalizeType": matplotlib.colors.Normalize(),
        "RcParamsType": matplotlib.rcParams,
    }
    if Version(matplotlib.__version__) >= Version("3.10"):
        cases["FillBetweenPolyCollectionType"] = fill
    return cases


def test_all_names_are_exported_and_covered(fig_ax):
    cases = _artists(*fig_ax)
    expected = set(NAMES) - {"FillBetweenPolyCollectionType"}
    assert expected <= set(cases)


def test_accepts_real_instances(fig_ax):
    for name, obj in _artists(*fig_ax).items():
        model = _model(getattr(qm, name))(value=obj)
        assert model.value is obj, name


@pytest.mark.parametrize("name", NAMES)
def test_rejects_none_and_unrelated(name):
    Model = _model(getattr(qm, name))
    for bad in (None, 1, "text", {}, object()):
        with pytest.raises(ValidationError):
            Model(value=bad)


def test_rejects_wrong_matplotlib_kind(fig_ax):
    fig, ax = fig_ax
    with pytest.raises(ValidationError):
        _model(qm.AxesType)(value=fig)
    with pytest.raises(ValidationError):
        _model(qm.FigureType)(value=ax)


def test_secondary_axis_is_not_a_plain_axis(fig_ax):
    """A SecondaryAxis is neither an Axis nor an Axes, and vice versa."""
    _, ax = fig_ax
    secondary = ax.secondary_yaxis("right")
    with pytest.raises(ValidationError):
        _model(qm.AxisType)(value=secondary)
    with pytest.raises(ValidationError):
        _model(qm.SecondaryAxisType)(value=ax.xaxis)
    with pytest.raises(ValidationError):
        _model(qm.SecondaryAxisType)(value=ax)


def test_subclass_relationships(fig_ax):
    """Annotation is a Text; Rectangle is a Patch; but not vice versa."""
    _, ax = fig_ax
    note = ax.annotate("a", (0, 0))
    _model(qm.TextType)(value=note)
    with pytest.raises(ValidationError):
        _model(qm.AnnotationType)(value=ax.text(0, 0, "plain"))
    with pytest.raises(ValidationError):
        _model(qm.RectangleType)(value=matplotlib.patches.Circle((0, 0), 1))


@pytest.mark.skipif(
    Version(matplotlib.__version__) >= Version("3.10"),
    reason="FillBetweenPolyCollection exists on matplotlib >= 3.10",
)
def test_fill_between_poly_collection_old_matplotlib(fig_ax):
    _, ax = fig_ax
    poly = ax.fill_between([0, 1], [0, 1], [1, 2])
    with pytest.raises(ValidationError):
        _model(qm.FillBetweenPolyCollectionType)(value=poly)
