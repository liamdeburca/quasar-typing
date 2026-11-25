"""Pytest configuration for matplotlib tests."""

import importlib

import pytest

try:
    importlib.import_module("matplotlib")
except ImportError:
    pytest.skip("matplotlib is not installed", allow_module_level=True)

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


@pytest.fixture
def fig_ax():
    """Create a figure with one Axes, closed afterwards."""
    fig, ax = plt.subplots()
    yield fig, ax
    plt.close(fig)
