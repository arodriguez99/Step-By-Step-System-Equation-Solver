"""Tests for src/utils/evaluation.py - eval_with_fractions."""

from fractions import Fraction

import pytest

from src.utils.evaluation import eval_with_fractions
from tests.checks import ensure

SEVEN = 7
ONE = 1


class TestEvalWithFractions:
    def test_integer(self) -> None:
        ensure(
            (_actual := eval_with_fractions("7")) == (_expected := Fraction(7)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_negative_integer(self) -> None:
        ensure(
            (_actual := eval_with_fractions("-3")) == (_expected := Fraction(-3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_addition(self) -> None:
        ensure(
            (_actual := eval_with_fractions("3+4")) == (_expected := Fraction(7)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_subtraction(self) -> None:
        ensure(
            (_actual := eval_with_fractions("10-3")) == (_expected := Fraction(7)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_multiplication(self) -> None:
        ensure(
            (_actual := eval_with_fractions("3*4")) == (_expected := Fraction(12)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_division(self) -> None:
        ensure(
            (_actual := eval_with_fractions("(1)/(2)")) == (_expected := Fraction(1, 2)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_integer_division_yields_fraction(self) -> None:
        ensure(
            (_actual := eval_with_fractions("(7)/(3)")) == (_expected := Fraction(7, 3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_power(self) -> None:
        ensure(
            (_actual := eval_with_fractions("2**3")) == (_expected := Fraction(8)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_fraction_addition(self) -> None:
        ensure(
            (_actual := eval_with_fractions("(1)/(3)+(1)/(6)")) == (_expected := Fraction(1, 2)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_fraction_multiplication(self) -> None:
        ensure(
            (_actual := eval_with_fractions("(2)/(3)*(3)/(4)")) == (_expected := Fraction(1, 2)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_compound_fraction_expression(self) -> None:
        ensure(
            (_actual := eval_with_fractions("(1)/(4)")) == (_expected := Fraction(1, 4)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_nested_operations(self) -> None:
        ensure(
            (_actual := eval_with_fractions("2*(3+4)")) == (_expected := Fraction(14)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_unary_minus(self) -> None:
        ensure(
            (_actual := eval_with_fractions("-5")) == (_expected := Fraction(-5)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_unary_plus(self) -> None:
        ensure(
            (_actual := eval_with_fractions("+5")) == (_expected := Fraction(5)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_zero(self) -> None:
        ensure(
            (_actual := eval_with_fractions("0")) == (_expected := Fraction(0)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_result_is_exact_fraction(self) -> None:
        result = eval_with_fractions("(1)/(7)")
        ensure((_actual := isinstance(result, Fraction)), f"actual={_actual!r}")
        ensure(
            (_actual := result.numerator) == (_expected := ONE),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := result.denominator) == (_expected := SEVEN),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_fractional_exponent_raises(self) -> None:
        with pytest.raises(TypeError, match="Exponent must be an integer"):
            eval_with_fractions("4**(1/2)")

    def test_string_constant_raises(self) -> None:
        with pytest.raises((TypeError, ValueError)):
            eval_with_fractions("'hello'")

    def test_non_numeric_object_passes_through_as_fraction(self) -> None:
        fraction_value = Fraction(3, 7)
        ensure(
            (_actual := eval_with_fractions(fraction_value)) == (_expected := fraction_value),
            f"actual={_actual!r}, expected={_expected!r}",
        )
