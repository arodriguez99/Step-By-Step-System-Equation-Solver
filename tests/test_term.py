"""Tests for src/components/term.py – Term class."""

import pytest
from fractions import Fraction

from src.components.term import Term
from src.components.expression import Expression


class TestTermConstruction:
    def test_numeric_term(self):
        t = Term("5")
        assert t.get_variable() is None
        assert t.get_coefficient() == Fraction(5)
        assert t.get_sign() == "+"

    def test_negative_numeric_term(self):
        t = Term("3", positive=False)
        assert t.get_sign() == "-"
        assert t.get_coefficient() == Fraction(3)

    def test_variable_term_suffix(self):
        """Coefficient before variable: '3x'"""
        t = Term("3x")
        assert t.get_variable() == "x"
        assert t.get_coefficient() == Fraction(3)

    def test_variable_term_prefix(self):
        """Variable before coefficient: 'x3' – variable at index 0."""
        t = Term("x3")
        assert t.get_variable() == "x"
        assert t.get_coefficient() == Fraction(3)

    def test_bare_variable(self):
        """Single letter means coefficient = 1."""
        t = Term("x")
        assert t.get_variable() == "x"
        assert t.get_coefficient() == Fraction(1)

    def test_fractional_coefficient(self):
        t = Term("(1)/(3)x")
        # eval_with_fractions evaluates '(1)/(3)'
        assert t.get_coefficient() == Fraction(1, 3)
        assert t.get_variable() == "x"

    def test_zero_numeric(self):
        t = Term("0")
        assert t.get_coefficient() == Fraction(0)
        assert t.get_variable() is None


class TestTermMutations:
    def test_flip_sign_positive_to_negative(self):
        t = Term("2x")
        t.flip_sign()
        assert t.get_sign() == "-"

    def test_flip_sign_negative_to_positive(self):
        t = Term("2x", positive=False)
        t.flip_sign()
        assert t.get_sign() == "+"

    def test_multiply_by_positive_number(self):
        t = Term("3x")
        t.multiply_by_number("2", "+")
        assert t.get_coefficient() == Fraction(6)
        assert t.get_sign() == "+"

    def test_multiply_by_negative_number_flips_sign(self):
        t = Term("3x")
        t.multiply_by_number("2", "-")
        assert t.get_coefficient() == Fraction(6)
        assert t.get_sign() == "-"

    def test_multiply_negative_term_by_negative_flips_back(self):
        t = Term("3x", positive=False)
        t.multiply_by_number("2", "-")
        assert t.get_sign() == "+"
        assert t.get_coefficient() == Fraction(6)

    def test_multiply_by_fraction(self):
        t = Term("6x")
        t.multiply_by_number("(1)/(3)", "+")
        assert t.get_coefficient() == Fraction(2)

    def test_delete_coefficient(self):
        t = Term("5x", positive=False)
        t.delete_coefficient()
        assert t.get_coefficient() == Fraction(1)
        assert t.get_sign() == "+"


class TestTermAddition:
    def test_add_two_positive_numeric_terms(self):
        a = Term("3")
        b = Term("4")
        result = a + b
        assert result.get_coefficient() == Fraction(7)
        assert result.get_variable() is None

    def test_add_with_cancellation(self):
        a = Term("5")
        b = Term("5", positive=False)
        result = a + b
        assert result.get_coefficient() == Fraction(0)

    def test_add_variable_terms(self):
        a = Term("2x")
        b = Term("3x")
        result = a + b
        assert result.get_coefficient() == Fraction(5)
        assert result.get_variable() == "x"

    def test_add_variable_terms_subtraction(self):
        a = Term("5x")
        b = Term("2x", positive=False)
        result = a + b
        assert result.get_coefficient() == Fraction(3)
        assert result.get_sign() == "+"

    def test_add_mismatched_variables_raises(self):
        a = Term("2x")
        b = Term("3y")
        with pytest.raises(ValueError, match="different variables"):
            _ = a + b

    def test_add_variable_and_numeric_raises(self):
        a = Term("2x")
        b = Term("3")
        with pytest.raises(ValueError):
            _ = a + b

    def test_add_numeric_and_variable_raises(self):
        a = Term("3")
        b = Term("2x")
        with pytest.raises(ValueError):
            _ = a + b


class TestTermEquality:
    def test_equal_terms(self):
        assert Term("3x") == Term("3x")

    def test_different_coefficient(self):
        assert Term("2x") != Term("3x")

    def test_different_variable(self):
        assert Term("3x") != Term("3y")

    def test_different_sign(self):
        assert Term("3x") != Term("3x", positive=False)

    def test_not_equal_to_non_term(self):
        assert Term("3x") != "3x"


class TestTermStringRepresentation:
    def test_positive_variable_term(self):
        t = Term("3x")
        assert str(t) == "+3x"

    def test_no_sign(self):
        t = Term("3x")
        assert t.__str__(no_sign=True) == "3x"

    def test_coefficient_one_omitted(self):
        t = Term("x")
        assert t.__str__(no_sign=True) == "x"

    def test_no_variable(self):
        t = Term("3x")
        assert t.__str__(no_sign=True, no_variable=True) == "3"

    def test_negative_sign(self):
        t = Term("3x", positive=False)
        assert str(t) == "-3x"

    def test_numeric_term_str(self):
        t = Term("7")
        assert str(t) == "+7"


class TestTermCopy:
    def test_copy_is_independent(self):
        t = Term("3x")
        t2 = t.copy()
        t2.multiply_by_number("2", "+")
        assert t.get_coefficient() == Fraction(3)
        assert t2.get_coefficient() == Fraction(6)
