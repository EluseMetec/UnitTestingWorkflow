from math import inf, nextafter

import pytest

from automation_library import Scalar


@pytest.mark.parametrize("value, expected", [(10, -20), (15, 0), (20, 20)])
def test_scalar_maps_endpoints_and_midpoint(value, expected):
    assert Scalar(10, 20, -20, 20).scale(value) == expected


def test_reversed_and_constant_output_ranges():
    assert Scalar(0, 4, 10, 0).scale(1) == 7.5
    assert Scalar(0, 4, 10, 10).scale(3) == 10


def test_constant_output_avoids_interpolation_rounding():
    assert Scalar(0, 10, 0.1, 0.1).scale(3) == 0.1


@pytest.mark.parametrize("bounds", [(1, 1), (2, 1), (-1e308, 1e308), (0, inf)])
def test_invalid_input_ranges(bounds):
    with pytest.raises(ValueError):
        Scalar(*bounds, 0, 1)


def test_invalid_output_range():
    with pytest.raises(ValueError):
        Scalar(0, 1, 0, float("nan"))


@pytest.mark.parametrize("value", [nextafter(0, -inf), nextafter(1, inf), inf])
def test_out_of_range_and_nonfinite_values(value):
    with pytest.raises(ValueError):
        Scalar(0, 1, 0, 1).scale(value)


def test_non_numeric_value():
    with pytest.raises(TypeError):
        Scalar(0, 1, 0, 1).scale("0.5")


def test_opposite_large_outputs_interpolate_without_overflow():
    # Regression guard for interpolation that subtracts the two outputs.
    scalar = Scalar(0, 2, -1e308, 1e308)
    assert scalar.scale(1) == 0.0
