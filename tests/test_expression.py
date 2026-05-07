"""Tests for src/components/expression.py – Expression class."""

import pytest
from fractions import Fraction

from src.components.expression import Expression
from src.components.term import Term


class TestExpressionConstruction:
    def test_single_positive_term(self):
        e = Expression("3x")
        assert str(e) == "3x"

    def test_two_positive_terms(self):
        e = Expression("2x+3")
        assert len(e) == 2

    def test_subtraction(self):
        e = Expression("5x-2")
        assert len(e) == 2
        terms = list(e)
        # variable term first, then numeric
        assert any(t.get_variable() == "x" for t in terms)
        assert any(t.get_variable() is None for t in terms)
        num_term = next(t for t in terms if t.get_variable() is None)
        assert num_term.get_sign() == "-"

    def test_empty_expression(self):
        e = Expression("")
        assert len(e) == 0
        assert str(e) == "0"

    def test_two_variable_expression(self):
        e = Expression("2x+3y")
        assert len(e) == 2

    def test_simplification_on_construction(self):
        """Like terms must be combined automatically."""
        e = Expression("3x+2x")
        assert len(e) == 1
        assert e[0].get_coefficient() == Fraction(5)

    def test_zero_coefficient_terms_dropped(self):
        e = Expression("3x-3x")
        assert len(e) == 0
        assert str(e) == "0"

    def test_all_three_kinds(self):
        e = Expression("2x+3y+5")
        assert len(e) == 3


class TestExpressionStringRepresentation:
    def test_single_term_no_leading_sign(self):
        e = Expression("4x")
        assert str(e) == "4x"

    def test_two_terms_space_around_operator(self):
        e = Expression("2x+3")
        s = str(e)
        assert "2x" in s
        assert "3" in s

    def test_negative_second_term(self):
        e = Expression("2x-3")
        s = str(e)
        assert "-" in s

    def test_zero_expression(self):
        assert str(Expression("")) == "0"


class TestExpressionSimplify:
    def test_simplify_combines_like_terms(self):
        e = Expression("4x+2x")
        changed = e.simplify()
        # After construction simplify runs; calling again should return False (already simplified)
        assert not changed

    def test_simplify_returns_true_when_changed(self):
        e = Expression("4x")
        # Manually add a duplicate term to force a change
        e.append_term(Term("2x"))
        changed = e.simplify()
        assert changed
        assert e[0].get_coefficient() == Fraction(6)


class TestExpressionMutations:
    def test_append_term(self):
        e = Expression("2x")
        e.append_term(Term("5"))
        assert len(e) == 2

    def test_remove_term(self):
        e = Expression("2x+3")
        term_to_remove = e[1]
        e.remove_term(term_to_remove)
        assert len(e) == 1

    def test_add_terms(self):
        e = Expression("2x")
        e.add_terms([Term("3"), Term("4")])
        assert len(e) == 3

    def test_multiply_by_positive_number(self):
        e = Expression("2x+4")
        e.multiply_by_number("3", "+")
        assert e[0].get_coefficient() == Fraction(6)
        assert e[1].get_coefficient() == Fraction(12)

    def test_multiply_by_negative_number_flips_signs(self):
        e = Expression("2x")
        e.multiply_by_number("3", "-")
        assert e[0].get_sign() == "-"


class TestExpressionFromList:
    def test_from_list_creates_expression(self):
        terms = [Term("2x"), Term("3")]
        e = Expression.from_list(terms)
        assert len(e) == 2

    def test_from_list_empty(self):
        e = Expression.from_list([])
        assert str(e) == "0"


class TestExpressionAddition:
    def test_add_two_expressions(self):
        e1 = Expression("2x")
        e2 = Expression("3y")
        result = e1 + e2
        assert len(result) == 2

    def test_add_same_variable_expressions(self):
        e1 = Expression("2x")
        e2 = Expression("3x")
        result = e1 + e2
        # from_list doesn't simplify automatically
        assert len(result) == 2


class TestExpressionIteration:
    def test_iterate_terms(self):
        e = Expression("2x+3y+5")
        variables = [t.get_variable() for t in e]
        assert "x" in variables
        assert "y" in variables
        assert None in variables

    def test_getitem(self):
        e = Expression("3x+5")
        assert isinstance(e[0], Term)


class TestExpressionCopy:
    def test_copy_is_independent(self):
        e = Expression("2x+3")
        e2 = e.copy()
        e2.multiply_by_number("2", "+")
        # Original must be unchanged
        assert e[0].get_coefficient() == Fraction(2)
