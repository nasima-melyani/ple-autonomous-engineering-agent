import math
import pytest

import engineering_core as ec


def test_force_with_unit_conversion():
    result = ec.calculate("force", {
        "mass": {"value": 1000, "unit": "g"},
        "acceleration": {"value": 9.81, "unit": "m/s2"},
    })
    assert result["unit"] == "N"
    assert result["result"] == pytest.approx(9.81)


def test_pressure():
    result = ec.calculate("pressure", {
        "force": {"value": 2, "unit": "kN"},
        "area": {"value": 2000, "unit": "mm2"},
    })
    assert result["result"] == pytest.approx(1_000_000)
    assert result["unit"] == "Pa"


def test_unit_conversion():
    result = ec.convert(36, "km/h", "m/s")
    assert result["value"] == pytest.approx(10)


def test_dimension_mismatch_rejected():
    with pytest.raises(ec.EngineeringInputError):
        ec.convert(1, "kg", "m")


def test_unknown_formula_rejected():
    with pytest.raises(ec.EngineeringInputError):
        ec.calculate("unknown", {})


def test_zero_denominator_rejected():
    with pytest.raises(ec.EngineeringInputError):
        ec.calculate("density", {
            "mass": {"value": 1, "unit": "kg"},
            "volume": {"value": 0, "unit": "m3"},
        })


def test_independent_verification_pass_and_fail():
    inputs = {
        "mass": {"value": 2, "unit": "kg"},
        "velocity": {"value": 3, "unit": "m/s"},
    }
    assert ec.verify("kinetic_energy", inputs, 9)["status"] == "PASS"
    assert ec.verify("kinetic_energy", inputs, 10)["status"] == "FAIL"


def test_non_finite_rejected():
    with pytest.raises(ec.EngineeringInputError):
        ec.convert(float("nan"), "m", "mm")
