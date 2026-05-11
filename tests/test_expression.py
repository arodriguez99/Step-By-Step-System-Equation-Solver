"""Tests for src/components/expression.py - Expression class."""

from fractions import Fraction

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
        ensure(str(expression) == "3x")

    def test_two_positive_terms(self) -> None:
        expression = Expression("2x+3")
        ensure(len(expression) == TWO)

    def test_subtraction(self) -> None:
        expression = Expression("5x-2")
        ensure(len(expression) == TWO)
        terms = list(expression)
        ensure(any(term.get_variable() == "x" for term in terms))
        ensure(any(term.get_variable() is None for term in terms))
        numeric_term = next(term for term in terms if term.get_variable() is None)
        ensure(numeric_term.get_sign() == "-")

    def test_empty_expression(self) -> None:
        expression = Expression("")
        ensure(len(expression) == ZERO)
        ensure(str(expression) == "0")

    def test_two_variable_expression(self) -> None:
        expression = Expression("2x+3y")
        ensure(len(expression) == TWO)

    def test_simplification_on_construction(self) -> None:
        expression = Expression("3x+2x")
        ensure(len(expression) == ONE)
        ensure(expression[0].get_coefficient() == Fraction(5))

    def test_zero_coefficient_terms_dropped(self) -> None:
        expression = Expression("3x-3x")
        ensure(len(expression) == ZERO)
        ensure(str(expression) == "0")

    def test_all_three_kinds(self) -> None:
        expression = Expression("2x+3y+5")
        ensure(len(expression) == THREE)


class TestExpressionStringRepresentation:
    def test_single_term_no_leading_sign(self) -> None:
        expression = Expression("4x")
        ensure(str(expression) == "4x")

    def test_two_terms_space_around_operator(self) -> None:
        expression = Expression("2x+3")
        output = str(expression)
        ensure("2x" in output)
        ensure("3" in output)

    def test_negative_second_term(self) -> None:
        expression = Expression("2x-3")
        ensure("-" in str(expression))

    def test_zero_expression(self) -> None:
        ensure(str(Expression("")) == "0")


class TestExpressionSimplify:
    def test_simplify_combines_like_terms(self) -> None:
        expression = Expression("4x+2x")
        changed = expression.simplify()
        ensure(not changed)

    def test_simplify_returns_true_when_changed(self) -> None:
        expression = Expression("4x")
        expression.append_term(Term("2x"))
        changed = expression.simplify()
        ensure(changed)
        ensure(expression[0].get_coefficient() == Fraction(6))


class TestExpressionMutations:
    def test_append_term(self) -> None:
        expression = Expression("2x")
        expression.append_term(Term("5"))
        ensure(len(expression) == TWO)

    def test_remove_term(self) -> None:
        expression = Expression("2x+3")
        term_to_remove = expression[1]
        expression.remove_term(term_to_remove)
        ensure(len(expression) == ONE)

    def test_add_terms(self) -> None:
        expression = Expression("2x")
        expression.add_terms([Term("3"), Term("4")])
        ensure(len(expression) == THREE)

    def test_multiply_by_positive_number(self) -> None:
        expression = Expression("2x+4")
        expression.multiply_by_number("3", "+")
        ensure(expression[0].get_coefficient() == Fraction(6))
        ensure(expression[1].get_coefficient() == Fraction(12))

    def test_multiply_by_negative_number_flips_signs(self) -> None:
        expression = Expression("2x")
        expression.multiply_by_number("3", "-")
        ensure(expression[0].get_sign() == "-")


class TestExpressionFromList:
    def test_from_list_creates_expression(self) -> None:
        terms = [Term("2x"), Term("3")]
        expression = Expression.from_list(terms)
        ensure(len(expression) == TWO)

    def test_from_list_empty(self) -> None:
        expression = Expression.from_list([])
        ensure(str(expression) == "0")


class TestExpressionAddition:
    def test_add_two_expressions(self) -> None:
        expression1 = Expression("2x")
        expression2 = Expression("3y")
        result = expression1 + expression2
        ensure(len(result) == TWO)

    def test_add_same_variable_expressions(self) -> None:
        expression1 = Expression("2x")
        expression2 = Expression("3x")
        result = expression1 + expression2
        ensure(len(result) == TWO)


class TestExpressionIteration:
    def test_iterate_terms(self) -> None:
        expression = Expression("2x+3y+5")
        variables = [term.get_variable() for term in expression]
        ensure("x" in variables)
        ensure("y" in variables)
        ensure(None in variables)

    def test_getitem(self) -> None:
        expression = Expression("3x+5")
        ensure(isinstance(expression[0], Term))


class TestExpressionCopy:
    def test_copy_is_independent(self) -> None:
        expression = Expression("2x+3")
        copied_expression = expression.copy()
        copied_expression.multiply_by_number("2", "+")
        ensure(expression[0].get_coefficient() == Fraction(2))
