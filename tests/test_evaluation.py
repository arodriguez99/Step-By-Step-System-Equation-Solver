"""Tests for src/utils/evaluation.py - eval_with_fractions."""

from fractions import Fraction

import pytest

from src.utils.evaluation import eval_with_fractions
from tests.checks import ensure

SEVEN = 7
ONE = 1


class TestEvalWithFractions:
    def test_integer(self) -> None:
        ensure(eval_with_fractions("7") == Fraction(7))

    def test_negative_integer(self) -> None:
        ensure(eval_with_fractions("-3") == Fraction(-3))

    def test_addition(self) -> None:
        ensure(eval_with_fractions("3+4") == Fraction(7))

    def test_subtraction(self) -> None:
        ensure(eval_with_fractions("10-3") == Fraction(7))

    def test_multiplication(self) -> None:
        ensure(eval_with_fractions("3*4") == Fraction(12))

    def test_division(self) -> None:
        ensure(eval_with_fractions("(1)/(2)") == Fraction(1, 2))

    def test_integer_division_yields_fraction(self) -> None:
        ensure(eval_with_fractions("(7)/(3)") == Fraction(7, 3))

    def test_power(self) -> None:
        ensure(eval_with_fractions("2**3") == Fraction(8))

    def test_fraction_addition(self) -> None:
        ensure(eval_with_fractions("(1)/(3)+(1)/(6)") == Fraction(1, 2))

    def test_fraction_multiplication(self) -> None:
        ensure(eval_with_fractions("(2)/(3)*(3)/(4)") == Fraction(1, 2))

    def test_compound_fraction_expression(self) -> None:
        ensure(eval_with_fractions("(1)/(4)") == Fraction(1, 4))

    def test_nested_operations(self) -> None:
        ensure(eval_with_fractions("2*(3+4)") == Fraction(14))

    def test_unary_minus(self) -> None:
        ensure(eval_with_fractions("-5") == Fraction(-5))

    def test_unary_plus(self) -> None:
        ensure(eval_with_fractions("+5") == Fraction(5))

    def test_zero(self) -> None:
        ensure(eval_with_fractions("0") == Fraction(0))

    def test_result_is_exact_fraction(self) -> None:
        result = eval_with_fractions("(1)/(7)")
        ensure(isinstance(result, Fraction))
        ensure(result.numerator == ONE)
        ensure(result.denominator == SEVEN)

    def test_fractional_exponent_raises(self) -> None:
        with pytest.raises(TypeError, match="Exponent must be an integer"):
            eval_with_fractions("4**(1/2)")

    def test_string_constant_raises(self) -> None:
        with pytest.raises((TypeError, ValueError)):
            eval_with_fractions("'hello'")

    def test_non_numeric_object_passes_through_as_fraction(self) -> None:
        fraction_value = Fraction(3, 7)
        ensure(eval_with_fractions(fraction_value) == fraction_value)
