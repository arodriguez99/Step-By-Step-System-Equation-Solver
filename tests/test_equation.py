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
        ensure(
            (_actual := str(equation)) == (_expected := "2x + 3 = 7"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_parse_with_spaces(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x + 3 = 7", logger)
        ensure(
            (_actual := str(equation)) == (_expected := "2x + 3 = 7"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_parse_variables_on_both_sides(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3x+2y=5", logger)
        equation_text = str(equation)
        ensure(
            (_needle := "x") in (_haystack := equation_text),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )
        ensure(
            (_needle := "y") in (_haystack := equation_text),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )

    def test_str_representation(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=5", logger)
        ensure(
            (_actual := str(equation)) == (_expected := "x = 5"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestGetTermsVariable:
    def test_variable_on_left(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        terms = equation.get_terms_variable("x")
        ensure(
            (_actual := len(terms)) == (_expected := ONE),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := terms[0][1]) is (_expected := True),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )

    def test_variable_on_right(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("7=2x+3", logger)
        terms = equation.get_terms_variable("x")
        ensure(
            (_actual := len(terms)) == (_expected := ONE),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := terms[0][1]) is (_expected := False),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )

    def test_absent_variable_returns_empty(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        ensure(
            (_actual := equation.get_terms_variable("y")) == (_expected := []),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_variable_on_both_sides(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=x+5", logger)
        terms = equation.get_terms_variable("x")
        ensure(
            (_actual := len(terms)) == (_expected := TWO),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestIsolateVariable:
    def test_isolate_x_trivial(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=5", logger)
        equation.isolate_variable("x")
        ensure(
            (_actual := str(equation)) == (_expected := "x = 5"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_isolate_x_with_constant(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        equation.isolate_variable("x")
        ensure(
            (_actual := str(equation)) == (_expected := "x = 2"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_isolate_x_moves_term_from_right(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3=x+1", logger)
        equation.isolate_variable("x")
        ensure(
            (_actual := str(equation)) == (_expected := "x = 2"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_isolate_y(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3y-6=9", logger)
        equation.isolate_variable("y")
        ensure(
            (_actual := str(equation)) == (_expected := "y = 5"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_isolate_with_fractional_result(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3x=2", logger)
        equation.isolate_variable("x")
        right_side = equation.get_right()
        ensure(
            (_actual := right_side[0].get_coefficient()) == (_expected := Fraction(2, 3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_isolate_negative_coefficient(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("0-2x=6", logger)
        equation.isolate_variable("x")
        right_side = equation.get_right()
        coefficient = right_side[0].get_coefficient()
        sign = right_side[0].get_sign()
        ensure(
            (_actual := coefficient) == (_expected := Fraction(-3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := sign) == (_expected := "-"), f"actual={_actual!r}, expected={_expected!r}"
        )


class TestSendSides:
    def test_send_right(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        constant_term = next(term for term in equation.get_left() if term.get_variable() == "")
        equation.send_right(constant_term)
        left_variables = [term.get_variable() for term in equation.get_left()]
        ensure(
            (_needle := None) not in (_haystack := left_variables),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )

    def test_send_left(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x=7-y", logger)
        negative_y = next(term for term in equation.get_right() if term.get_variable() == "y")
        ensure(
            (_actual := negative_y.get_sign()) == (_expected := "-"),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        equation.send_left(negative_y)
        left_y = next((term for term in equation.get_left() if term.get_variable() == "y"), None)
        ensure(
            (_actual := left_y) is not (_expected := None),
            f"actual={_actual!r}, disallowed_identity={_expected!r}",
        )
        ensure(
            (_actual := left_y.get_sign()) == (_expected := "+"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestEquationSubstitute:
    def test_substitute_eliminates_variable(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("3x+1=y", logger)
        x_expression = Expression("2")
        equation.substitute("x", x_expression, logger)
        equation.simplify()
        left_variables = [term.get_variable() for term in equation.get_left()]
        ensure(
            (_needle := "x") not in (_haystack := left_variables),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )

    def test_substitute_x_in_two_variable_eq(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3y=10", logger)
        x_expression = Expression("(1)/(2)")
        equation.substitute("x", x_expression, logger)
        equation.simplify()
        left_variables = [term.get_variable() for term in equation.get_left()]
        ensure(
            (_needle := "x") not in (_haystack := left_variables),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )
        ensure(
            (_needle := "y") in (_haystack := left_variables),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )


class TestEquationSimplify:
    def test_simplify_runs_on_both_sides(self, logger: NullLogger) -> None:
        left = Expression.from_list([Term("x"), Term("x")])
        right = Expression.from_list([Term("y"), Term("y")])
        equation = Equation(left, right, logger)

        changed = equation.simplify()

        ensure(
            (_actual := changed) is (_expected := True),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )
        ensure(
            (_actual := str(equation)) == (_expected := "2x = 2y"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestEquationMultiply:
    def test_multiply_both_sides(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=3", logger)
        equation.multiply_by_number("2")
        right_side = equation.get_right()
        ensure(
            (_actual := right_side[0].get_coefficient()) == (_expected := Fraction(6)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_multiply_negative_flips(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=3", logger)
        equation.multiply_by_number("-2")
        ensure(
            (_actual := equation.get_right()[0].get_sign()) == (_expected := "-"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestEquationCopy:
    def test_copy_is_independent(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("2x+3=7", logger)
        copied_equation = equation.copy()
        copied_equation.multiply_by_number("3")
        x_coefficient = next(
            term.get_coefficient() for term in equation.get_left() if term.get_variable() == "x"
        )
        ensure(
            (_actual := x_coefficient) == (_expected := Fraction(2)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_copy_shares_logger(self, logger: NullLogger) -> None:
        equation = Equation.parse_equation("x=1", logger)
        copied_equation = equation.copy()
        ensure(
            (_actual := copied_equation.logger) is (_expected := logger),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )
