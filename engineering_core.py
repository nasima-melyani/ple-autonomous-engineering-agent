"""Deterministic engineering calculations with explicit SI units.

This small registry is an aid for transparent arithmetic checks, not a substitute
for applicable codes, professional judgment, or independently validated design.
"""
from __future__ import annotations

import math
from typing import Any

# (dimension, scale_to_SI)
UNITS = {
    "1": ("dimensionless", 1.0),
    "m": ("length", 1.0), "mm": ("length", 1e-3),
    "cm": ("length", 1e-2), "km": ("length", 1e3),
    "m2": ("area", 1.0), "mm2": ("area", 1e-6),
    "cm2": ("area", 1e-4),
    "m3": ("volume", 1.0), "L": ("volume", 1e-3),
    "mL": ("volume", 1e-6),
    "kg": ("mass", 1.0), "g": ("mass", 1e-3),
    "tonne": ("mass", 1e3),
    "s": ("time", 1.0), "min": ("time", 60.0),
    "h": ("time", 3600.0),
    "m/s": ("speed", 1.0), "km/h": ("speed", 1 / 3.6),
    "m/s2": ("acceleration", 1.0),
    "N": ("force", 1.0), "kN": ("force", 1e3),
    "Pa": ("pressure", 1.0), "kPa": ("pressure", 1e3),
    "MPa": ("pressure", 1e6),
    "J": ("energy", 1.0), "kJ": ("energy", 1e3),
    "W": ("power", 1.0), "kW": ("power", 1e3),
    "V": ("voltage", 1.0), "A": ("current", 1.0),
    "ohm": ("resistance", 1.0),
    "kg/m3": ("density", 1.0), "g/cm3": ("density", 1e3),
    "m3/s": ("volumetric_flow", 1.0), "L/s": ("volumetric_flow", 1e-3),
}

FORMULAS = {
    "force": {
        "required": {"mass": "mass", "acceleration": "acceleration"},
        "output": ("force", "N"),
        "compute": lambda x: x["mass"] * x["acceleration"],
        "equation": "F = m * a",
    },
    "pressure": {
        "required": {"force": "force", "area": "area"},
        "output": ("pressure", "Pa"),
        "compute": lambda x: x["force"] / x["area"],
        "equation": "p = F / A",
    },
    "kinetic_energy": {
        "required": {"mass": "mass", "velocity": "speed"},
        "output": ("energy", "J"),
        "compute": lambda x: 0.5 * x["mass"] * x["velocity"] ** 2,
        "equation": "E_k = 0.5 * m * v^2",
    },
    "power": {
        "required": {"work": "energy", "time": "time"},
        "output": ("power", "W"),
        "compute": lambda x: x["work"] / x["time"],
        "equation": "P = W / t",
    },
    "density": {
        "required": {"mass": "mass", "volume": "volume"},
        "output": ("density", "kg/m3"),
        "compute": lambda x: x["mass"] / x["volume"],
        "equation": "rho = m / V",
    },
    "volumetric_flow": {
        "required": {"volume": "volume", "time": "time"},
        "output": ("volumetric_flow", "m3/s"),
        "compute": lambda x: x["volume"] / x["time"],
        "equation": "Q = V / t",
    },
    "ohms_law": {
        "required": {"voltage": "voltage", "resistance": "resistance"},
        "output": ("current", "A"),
        "compute": lambda x: x["voltage"] / x["resistance"],
        "equation": "I = U / R",
    },
    "electrical_power": {
        "required": {"voltage": "voltage", "current": "current"},
        "output": ("power", "W"),
        "compute": lambda x: x["voltage"] * x["current"],
        "equation": "P = U * I",
    },
}


class EngineeringInputError(ValueError):
    """Raised when a unit, formula, or input is invalid."""


def _finite_number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise EngineeringInputError(f"{label} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise EngineeringInputError(f"{label} must be a finite number")
    return number


def convert(value: float, from_unit: str, to_unit: str) -> dict[str, Any]:
    """Convert between registered units of the same dimension."""
    if from_unit not in UNITS or to_unit not in UNITS:
        raise EngineeringInputError("Unsupported unit; use a unit in the registry")
    source_dim, source_scale = UNITS[from_unit]
    target_dim, target_scale = UNITS[to_unit]
    if source_dim != target_dim:
        raise EngineeringInputError(
            f"Incompatible dimensions: {source_dim} and {target_dim}"
        )
    number = _finite_number(value, "value")
    result = number * source_scale / target_scale
    return {
        "value": result, "unit": to_unit, "dimension": source_dim,
        "conversion": f"{from_unit} -> SI -> {to_unit}",
    }


def calculate(formula: str, inputs: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one registered formula using unit-tagged input values."""
    if formula not in FORMULAS:
        raise EngineeringInputError(
            f"Unknown formula '{formula}'. Available: {', '.join(sorted(FORMULAS))}"
        )
    if not isinstance(inputs, dict):
        raise EngineeringInputError("inputs must be an object")
    spec = FORMULAS[formula]
    expected = spec["required"]
    if set(inputs) != set(expected):
        raise EngineeringInputError(
            f"{formula} requires exactly these inputs: {', '.join(expected)}"
        )
    si = {}
    for name, dimension in expected.items():
        item = inputs[name]
        if not isinstance(item, dict) or set(item) != {"value", "unit"}:
            raise EngineeringInputError(
                f"{name} must contain exactly 'value' and 'unit'"
            )
        unit = item["unit"]
        if unit not in UNITS or UNITS[unit][0] != dimension:
            raise EngineeringInputError(
                f"{name} requires dimension {dimension}; received unit {unit!r}"
            )
        value = _finite_number(item["value"], name)
        si[name] = value * UNITS[unit][1]
    # Reject singular denominators before evaluating the formula.
    if formula in {"pressure", "power", "density", "volumetric_flow", "ohms_law"}:
        denominator = {
            "pressure": "area", "power": "time", "density": "volume",
            "volumetric_flow": "time", "ohms_law": "resistance",
        }[formula]
        if si[denominator] == 0:
            raise EngineeringInputError(f"{denominator} must not be zero")
    result = float(spec["compute"](si))
    if not math.isfinite(result):
        raise EngineeringInputError("Calculation produced a non-finite result")
    return {
        "status": "calculated",
        "formula": formula,
        "equation": spec["equation"],
        "result": result,
        "unit": spec["output"][1],
        "inputs_si": si,
        "assumptions": [
            "SI base units were used internally.",
            "Only the registered equation and supplied inputs were evaluated.",
            "No design-code, load-combination, material, or safety-factor checks are implied.",
        ],
    }


def verify(
    formula: str, inputs: dict[str, Any], expected: float,
    tolerance: float = 1e-6,
) -> dict[str, Any]:
    """Independently recompute and compare against an expected SI result."""
    expected_value = _finite_number(expected, "expected")
    tol = _finite_number(tolerance, "tolerance")
    if tol < 0:
        raise EngineeringInputError("tolerance must be non-negative")
    calculated = calculate(formula, inputs)
    actual = calculated["result"]
    allowed = tol * max(1.0, abs(expected_value))
    difference = abs(actual - expected_value)
    return {
        "status": "PASS" if difference <= allowed else "FAIL",
        "formula": formula,
        "calculated": actual,
        "expected": expected_value,
        "unit": calculated["unit"],
        "absolute_difference": difference,
        "allowed_difference": allowed,
    }
