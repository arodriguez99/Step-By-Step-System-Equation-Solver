"""Tests for src/components/expression.py - Expression class."""

from fractions import Fraction

import pytest

from src.components.expression import Expression
from src.components.term import Term
from tests.checks import ensure

ZERO = 0
ONE = 1
TWO = 2
THREE = 3


class TestExpressionConstruction:
    def test_single_positive_term(self) -> None:
        expression = Expression("3x")
        ensure(
            (_actual := str(expression)) == (_expected := "3x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_two_positive_terms(self) -> None:
        expression = Expression("2x+3")
        ensure(
            (_actual := len(expression)) == (_expected := TWO),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_subtraction(self) -> None:
        expression = Expression("5x-2")
        ensure(
            (_actual := len(expression)) == (_expected := TWO),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        terms = list(expression)
        ensure(
            (_actual := any(term.get_variable() == "x" for term in terms)), f"actual={_actual!r}"
        )
        ensure(
            (_actual := any(term.get_variable() == "" for term in terms)), f"actual={_actual!r}"
        )
        numeric_term = next(term for term in terms if term.get_variable() == "")
        ensure(
            (_actual := numeric_term.get_sign()) == (_expected := "-"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_empty_expression(self) -> None:
        expression = Expression("")
        ensure(
            (_actual := len(expression)) == (_expected := ZERO),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := str(expression)) == (_expected := "0"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_two_variable_expression(self) -> None:
        expression = Expression("2x+3y")
        ensure(
            (_actual := len(expression)) == (_expected := TWO),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_simplification_on_construction(self) -> None:
        expression = Expression("3x+2x")
        ensure(
            (_actual := len(expression)) == (_expected := ONE),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := expression[0].get_coefficient()) == (_expected := Fraction(5)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_zero_coefficient_terms_dropped(self) -> None:
        expression = Expression("3x-3x")
        ensure(
            (_actual := len(expression)) == (_expected := ZERO),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := str(expression)) == (_expected := "0"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_all_three_kinds(self) -> None:
        expression = Expression("2x+3y+5")
        ensure(
            (_actual := len(expression)) == (_expected := THREE),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_parse_complex_parentheses_unary_and_division(self) -> None:
        expression_str = "(5x+89)+-6/2+(8*-4)*(7y+1x/3)-(-8y*3)/(6)/-1"
        expected = "-(17/3)x - 228y + 86"
        ensure(
            (_actual := str(Expression(expression_str))) == (_expected := expected),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_parse_left_numeric_multiplication_with_parentheses(self) -> None:
        ensure(
            (_actual := str(Expression("2*(3x+4)"))) == (_expected := "6x + 8"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_parse_right_numeric_multiplication_with_parentheses(self) -> None:
        ensure(
            (_actual := str(Expression("(3x+4)*2"))) == (_expected := "6x + 8"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_parse_division_of_expression_by_number(self) -> None:
        ensure(
            (_actual := str(Expression("(6x+3)/(3)"))) == (_expected := "2x + 1"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_parse_division_by_variable_term_raises(self) -> None:
        with pytest.raises(
            ValueError,
            match=r"divide with a term.*variables",
        ):
            _ = Expression("(6x+3)/(3x)")

    def test_parse_nonlinear_multiplication_raises(self) -> None:
        with pytest.raises(
            ValueError,
            match=r"multiply two terms.*variables",
        ):
            _ = Expression("x*y")


class TestExpressionStringRepresentation:
    def test_single_term_no_leading_sign(self) -> None:
        expression = Expression("4x")
        ensure(
            (_actual := str(expression)) == (_expected := "4x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_two_terms_space_around_operator(self) -> None:
        expression = Expression("2x+3")
        output = str(expression)
        ensure(
            (_needle := "2x") in (_haystack := output),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )
        ensure(
            (_needle := "3") in (_haystack := output),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )

    def test_negative_second_term(self) -> None:
        expression = Expression("2x-3")
        ensure(
            (_needle := "-") in (_haystack := str(expression)),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )

    def test_zero_expression(self) -> None:
        ensure(
            (_actual := str(Expression(""))) == (_expected := "0"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestExpressionSimplify:
    def test_simplify_combines_like_terms(self) -> None:
        expression = Expression("4x+2x")
        changed = expression.simplify()
        ensure(not (_actual := changed), f"actual={_actual!r}")

    def test_simplify_returns_true_when_changed(self) -> None:
        expression = Expression("4x")
        expression.append_term(Term("2x"))
        changed = expression.simplify()
        ensure((_actual := changed), f"actual={_actual!r}")
        ensure(
            (_actual := expression[0].get_coefficient()) == (_expected := Fraction(6)),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestExpressionMutations:
    def test_append_term(self) -> None:
        expression = Expression("2x")
        expression.append_term(Term("5"))
        ensure(
            (_actual := len(expression)) == (_expected := TWO),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_remove_term(self) -> None:
        expression = Expression("2x+3")
        term_to_remove = expression[1]
        expression.remove_term(term_to_remove)
        ensure(
            (_actual := len(expression)) == (_expected := ONE),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_add_terms(self) -> None:
        expression = Expression("2x")
        expression.add_terms([Term("3"), Term("4")])
        ensure(
            (_actual := len(expression)) == (_expected := THREE),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_multiply_by_positive_number(self) -> None:
        expression = Expression("2x+4")
        expression.multiply_by_number("3")
        ensure(
            (_actual := expression[0].get_coefficient()) == (_expected := Fraction(6)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := expression[1].get_coefficient()) == (_expected := Fraction(12)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_multiply_by_negative_number_flips_signs(self) -> None:
        expression = Expression("2x")
        expression.multiply_by_number("-3")
        ensure(
            (_actual := expression[0].get_sign()) == (_expected := "-"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestExpressionFromList:
    def test_from_list_creates_expression(self) -> None:
        terms = [Term("2x"), Term("3")]
        expression = Expression.from_list(terms)
        ensure(
            (_actual := len(expression)) == (_expected := TWO),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_from_list_empty(self) -> None:
        expression = Expression.from_list([])
        ensure(
            (_actual := str(expression)) == (_expected := "0"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestExpressionAddition:
    def test_add_two_expressions(self) -> None:
        expression1 = Expression("2x")
        expression2 = Expression("3y")
        result = expression1 + expression2
        ensure(
            (_actual := len(result)) == (_expected := TWO),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_add_same_variable_expressions(self) -> None:
        expression1 = Expression("2x")
        expression2 = Expression("3x")
        result = expression1 + expression2
        ensure(
            (_actual := len(result)) == (_expected := TWO),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestExpressionIteration:
    def test_iterate_terms(self) -> None:
        expression = Expression("2x+3y+5")
        variables = [term.get_variable() for term in expression]
        ensure(
            (_needle := "x") in (_haystack := variables),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )
        ensure(
            (_needle := "y") in (_haystack := variables),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )
        ensure(
            (_needle := "") in (_haystack := variables),
            f"needle={_needle!r}, haystack={_haystack!r}",
        )

    def test_getitem(self) -> None:
        expression = Expression("3x+5")
        ensure((_actual := isinstance(expression[0], Term)), f"actual={_actual!r}")


class TestExpressionCopy:
    def test_copy_is_independent(self) -> None:
        expression = Expression("2x+3")
        copied_expression = expression.copy()
        copied_expression.multiply_by_number("2")
        ensure(
            (_actual := expression[0].get_coefficient()) == (_expected := Fraction(2)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
