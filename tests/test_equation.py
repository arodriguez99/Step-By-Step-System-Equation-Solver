"""Tests for src/components/equation.py - Equation class."""

from fractions import Fraction

import pytest

from src.components.equation import Equation
from src.components.expression import Expression
from src.components.term import Term
from tests.checks import ensure
from tests.conftest import NullLogger

ONE = 1
TWO = 2


@pytest.fixture
def logger() -> NullLogger:
    return NullLogger()


class TestEquationParsing:
    def test_simple_parse(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        ensure(str(equation) == "2x + 3 = 7")

    def test_parse_with_spaces(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x + 3 = 7", logger)
        ensure(str(equation) == "2x + 3 = 7")

    def test_parse_variables_on_both_sides(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3x+2y=5", logger)
        equation_text = str(equation)
        ensure("x" in equation_text)
        ensure("y" in equation_text)

    def test_str_representation(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=5", logger)
        ensure(str(equation) == "x = 5")


class TestGetTermsVariable:
    def test_variable_on_left(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        terms = equation.get_terms_variable("x")
        ensure(len(terms) == ONE)
        ensure(terms[0][1] is True)

    def test_variable_on_right(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("7=2x+3", logger)
        terms = equation.get_terms_variable("x")
        ensure(len(terms) == ONE)
        ensure(terms[0][1] is False)

    def test_absent_variable_returns_empty(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        ensure(equation.get_terms_variable("y") == [])

    def test_variable_on_both_sides(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=x+5", logger)
        terms = equation.get_terms_variable("x")
        ensure(len(terms) == TWO)


class TestIsolateVariable:
    def test_isolate_x_trivial(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=5", logger)
        equation.isolate_variable("x")
        ensure(str(equation) == "x = 5")

    def test_isolate_x_with_constant(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        equation.isolate_variable("x")
        ensure(str(equation) == "x = 2")

    def test_isolate_x_moves_term_from_right(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3=x+1", logger)
        equation.isolate_variable("x")
        ensure(str(equation) == "x = 2")

    def test_isolate_y(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3y-6=9", logger)
        equation.isolate_variable("y")
        ensure(str(equation) == "y = 5")

    def test_isolate_with_fractional_result(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3x=2", logger)
        equation.isolate_variable("x")
        right_side = equation.get_right()
        ensure(right_side[0].get_coefficient() == Fraction(2, 3))

    def test_isolate_negative_coefficient(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("0-2x=6", logger)
        equation.isolate_variable("x")
        right_side = equation.get_right()
        coefficient = right_side[0].get_coefficient()
        sign = right_side[0].get_sign()
        ensure(coefficient == Fraction(3))
        ensure(sign == "-")


class TestSendSides:
    def test_send_right(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        constant_term = next(term for term in equation.get_left() if term.get_variable() is None)
        equation.send_right(constant_term)
        left_variables = [term.get_variable() for term in equation.get_left()]
        ensure(None not in left_variables)

    def test_send_left(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x=7-y", logger)
        negative_y = next(term for term in equation.get_right() if term.get_variable() == "y")
        ensure(negative_y.get_sign() == "-")
        equation.send_left(negative_y)
        left_y = next((term for term in equation.get_left() if term.get_variable() == "y"), None)
        ensure(left_y is not None)
        ensure(left_y.get_sign() == "+")


class TestEquationSubstitute:
    def test_substitute_eliminates_variable(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3x+1=y", logger)
        x_expression = Expression("2")
        equation.substitute("x", x_expression, logger)
        equation.simplify()
        left_variables = [term.get_variable() for term in equation.get_left()]
        ensure("x" not in left_variables)

    def test_substitute_x_in_two_variable_eq(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3y=10", logger)
        x_expression = Expression("(1)/(2)")
        equation.substitute("x", x_expression, logger)
        equation.simplify()
        left_variables = [term.get_variable() for term in equation.get_left()]
        ensure("x" not in left_variables)
        ensure("y" in left_variables)


class TestEquationSimplify:
    def test_simplify_runs_on_both_sides(self, logger: NullLogger) -> None:
        left = Expression.from_list([Term("x", positive=True), Term("x", positive=True)])
        right = Expression.from_list([Term("y", positive=True), Term("y", positive=True)])
        equation = Equation(left, right, logger)

        changed = equation.simplify()

        ensure(changed is True)
        ensure(str(equation) == "2x = 2y")


class TestEquationMultiply:
    def test_multiply_both_sides(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=3", logger)
        equation.multiply_by_number("2", "+")
        right_side = equation.get_right()
        ensure(right_side[0].get_coefficient() == Fraction(6))

    def test_multiply_negative_flips(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=3", logger)
        equation.multiply_by_number("2", "-")
        ensure(equation.get_right()[0].get_sign() == "-")


class TestEquationCopy:
    def test_copy_is_independent(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        copied_equation = equation.copy()
        copied_equation.multiply_by_number("3", "+")
        x_coefficient = next(
            term.get_coefficient() for term in equation.get_left() if term.get_variable() == "x"
        )
        ensure(x_coefficient == Fraction(2))

    def test_copy_shares_logger(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=1", logger)
        copied_equation = equation.copy()
        ensure(copied_equation.logger is logger)
