"""Tests for src/components/equation.py – Equation class."""

import pytest
from fractions import Fraction

from src.components.equation import Equation
from src.components.expression import Expression
from tests.conftest import NullLogger


@pytest.fixture
def logger():
    return NullLogger()


class TestEquationParsing:
    def test_simple_parse(self, logger):
        eq = Equation.parse_equation("2x+3=7", logger)
        assert str(eq) == "2x + 3 = 7"

    def test_parse_with_spaces(self, logger):
        eq = Equation.parse_equation("2x + 3 = 7", logger)
        assert str(eq) == "2x + 3 = 7"

    def test_parse_variables_on_both_sides(self, logger):
        eq = Equation.parse_equation("3x+2y=5", logger)
        assert "x" in str(eq)
        assert "y" in str(eq)

    def test_str_representation(self, logger):
        eq = Equation.parse_equation("x=5", logger)
        assert str(eq) == "x = 5"


class TestGetTermsVariable:
    def test_variable_on_left(self, logger):
        eq = Equation.parse_equation("2x+3=7", logger)
        terms = eq.get_terms_variable("x")
        assert len(terms) == 1
        assert terms[0][1] is True  # is on the left

    def test_variable_on_right(self, logger):
        eq = Equation.parse_equation("7=2x+3", logger)
        terms = eq.get_terms_variable("x")
        assert len(terms) == 1
        assert terms[0][1] is False  # is on the right

    def test_absent_variable_returns_empty(self, logger):
        eq = Equation.parse_equation("2x+3=7", logger)
        assert eq.get_terms_variable("y") == []

    def test_variable_on_both_sides(self, logger):
        eq = Equation.parse_equation("2x+3=x+5", logger)
        terms = eq.get_terms_variable("x")
        assert len(terms) == 2


class TestIsolateVariable:
    def test_isolate_x_trivial(self, logger):
        eq = Equation.parse_equation("x=5", logger)
        eq.isolate_variable("x")
        assert str(eq) == "x = 5"

    def test_isolate_x_with_constant(self, logger):
        """2x + 3 = 7  →  x = 2"""
        eq = Equation.parse_equation("2x+3=7", logger)
        eq.isolate_variable("x")
        assert str(eq) == "x = 2"

    def test_isolate_x_moves_term_from_right(self, logger):
        """3=x+1  →  x = 2"""
        eq = Equation.parse_equation("3=x+1", logger)
        eq.isolate_variable("x")
        assert str(eq) == "x = 2"

    def test_isolate_y(self, logger):
        """3y - 6 = 9  →  y = 5"""
        eq = Equation.parse_equation("3y-6=9", logger)
        eq.isolate_variable("y")
        assert str(eq) == "y = 5"

    def test_isolate_with_fractional_result(self, logger):
        """3x = 2  →  x = 2/3"""
        eq = Equation.parse_equation("3x=2", logger)
        eq.isolate_variable("x")
        right = eq.get_right()
        assert right[0].get_coefficient() == Fraction(2, 3)

    def test_isolate_negative_coefficient(self, logger):
        """-2x = 6  →  x = -3"""
        eq = Equation.parse_equation("0-2x=6", logger)
        eq.isolate_variable("x")
        right = eq.get_right()
        # Coefficient magnitude is always positive; negativity lives in sign.
        coeff = right[0].get_coefficient()
        sign = right[0].get_sign()
        assert coeff == Fraction(3)
        assert sign == "-"


class TestSendSides:
    def test_send_right(self, logger):
        """Moving a left-side term to the right flips its sign."""
        eq = Equation.parse_equation("2x+3=7", logger)
        # The constant term 3 is on the left; send it right
        const_term = next(t for t in eq.get_left() if t.get_variable() is None)
        eq.send_right(const_term)
        # 3 should no longer be on the left
        left_vars = [t.get_variable() for t in eq.get_left()]
        assert None not in left_vars

    def test_send_left(self, logger):
        """Moving a right-side term to the left flips its sign."""
        # Use 2x=7-y so the right side has a negative-signed y term that survives simplification.
        eq = Equation.parse_equation("2x=7-y", logger)
        neg_y = next(t for t in eq.get_right() if t.get_variable() == "y")
        assert neg_y.get_sign() == "-"
        eq.send_left(neg_y)
        # After sending, y is now on the left with its sign flipped to "+"
        left_y = next((t for t in eq.get_left() if t.get_variable() == "y"), None)
        assert left_y is not None
        assert left_y.get_sign() == "+"


class TestEquationSubstitute:
    def test_substitute_eliminates_variable(self, logger):
        """If x = 2, substituting in 3x+1=y should give 7=y."""
        eq = Equation.parse_equation("3x+1=y", logger)
        x_expr = Expression("2")
        eq.substitute("x", x_expr, logger)
        eq.simplify()
        # Left side should now be numeric only
        left_vars = [t.get_variable() for t in eq.get_left()]
        assert "x" not in left_vars

    def test_substitute_x_in_two_variable_eq(self, logger):
        """2x + 3y = 10, substitute x = (1)/(2)  → 1 + 3y = 10 → 3y = 9"""
        eq = Equation.parse_equation("2x+3y=10", logger)
        x_expr = Expression("(1)/(2)")
        eq.substitute("x", x_expr, logger)
        eq.simplify()
        left_vars = [t.get_variable() for t in eq.get_left()]
        assert "x" not in left_vars
        assert "y" in left_vars


class TestEquationMultiply:
    def test_multiply_both_sides(self, logger):
        eq = Equation.parse_equation("x=3", logger)
        eq.multiply_by_number("2", "+")
        right = eq.get_right()
        assert right[0].get_coefficient() == Fraction(6)

    def test_multiply_negative_flips(self, logger):
        eq = Equation.parse_equation("x=3", logger)
        eq.multiply_by_number("2", "-")
        assert eq.get_right()[0].get_sign() == "-"


class TestEquationCopy:
    def test_copy_is_independent(self, logger):
        eq = Equation.parse_equation("2x+3=7", logger)
        eq2 = eq.copy()
        eq2.multiply_by_number("3", "+")
        # Original coefficient of x should still be 2
        x_coeff = next(t.get_coefficient() for t in eq.get_left() if t.get_variable() == "x")
        assert x_coeff == Fraction(2)

    def test_copy_shares_logger(self, logger):
        eq = Equation.parse_equation("x=1", logger)
        eq2 = eq.copy()
        assert eq2.logger is logger
