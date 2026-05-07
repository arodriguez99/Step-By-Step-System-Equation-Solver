"""Tests for src/utils/evaluation.py – eval_with_fractions."""

import pytest
from fractions import Fraction

from src.utils.evaluation import eval_with_fractions


class TestEvalWithFractions:
    # ── Basic arithmetic ──────────────────────────────────────────────────────

    def test_integer(self):
        assert eval_with_fractions("7") == Fraction(7)

    def test_negative_integer(self):
        assert eval_with_fractions("-3") == Fraction(-3)

    def test_addition(self):
        assert eval_with_fractions("3+4") == Fraction(7)

    def test_subtraction(self):
        assert eval_with_fractions("10-3") == Fraction(7)

    def test_multiplication(self):
        assert eval_with_fractions("3*4") == Fraction(12)

    def test_division(self):
        assert eval_with_fractions("(1)/(2)") == Fraction(1, 2)

    def test_integer_division_yields_fraction(self):
        assert eval_with_fractions("(7)/(3)") == Fraction(7, 3)

    def test_power(self):
        assert eval_with_fractions("2**3") == Fraction(8)

    # ── Fraction arithmetic ───────────────────────────────────────────────────

    def test_fraction_addition(self):
        assert eval_with_fractions("(1)/(3)+(1)/(6)") == Fraction(1, 2)

    def test_fraction_multiplication(self):
        assert eval_with_fractions("(2)/(3)*(3)/(4)") == Fraction(1, 2)

    def test_compound_fraction_expression(self):
        # Used internally when a term's coefficient is divided: (1)/(coeff)
        assert eval_with_fractions("(1)/(4)") == Fraction(1, 4)

    def test_nested_operations(self):
        assert eval_with_fractions("2*(3+4)") == Fraction(14)

    def test_unary_minus(self):
        assert eval_with_fractions("-5") == Fraction(-5)

    def test_unary_plus(self):
        assert eval_with_fractions("+5") == Fraction(5)

    def test_zero(self):
        assert eval_with_fractions("0") == Fraction(0)

    def test_result_is_exact_fraction(self):
        """Division must never introduce floating-point error."""
        result = eval_with_fractions("(1)/(7)")
        assert isinstance(result, Fraction)
        assert result.numerator == 1
        assert result.denominator == 7

    # ── Non-integer exponent must raise ───────────────────────────────────────

    def test_fractional_exponent_raises(self):
        with pytest.raises(TypeError, match="Exponent must be an integer"):
            eval_with_fractions("4**(1/2)")

    # ── Unsupported inputs must raise ─────────────────────────────────────────

    def test_string_constant_raises(self):
        with pytest.raises((TypeError, ValueError)):
            eval_with_fractions("'hello'")

    def test_non_numeric_object_passes_through_as_fraction(self):
        """Passing a Fraction object directly should return it unchanged."""
        f = Fraction(3, 7)
        assert eval_with_fractions(f) == f
