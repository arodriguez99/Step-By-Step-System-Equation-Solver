"""Tests for src/components/term.py - Term class."""

from fractions import Fraction

import pytest

from src.components.term import Term
from tests.checks import ensure


class TestTermConstruction:
    def test_numeric_term(self) -> None:
        term = Term("5")
        ensure(term.get_variable() is None)
        ensure(term.get_coefficient() == Fraction(5))
        ensure(term.get_sign() == "+")

    def test_negative_numeric_term(self) -> None:
        term = Term("3", positive=False)
        ensure(term.get_sign() == "-")
        ensure(term.get_coefficient() == Fraction(3))

    def test_variable_term_suffix(self) -> None:
        term = Term("3x")
        ensure(term.get_variable() == "x")
        ensure(term.get_coefficient() == Fraction(3))

    def test_variable_term_prefix(self) -> None:
        term = Term("x3")
        ensure(term.get_variable() == "x")
        ensure(term.get_coefficient() == Fraction(3))

    def test_bare_variable(self) -> None:
        term = Term("x")
        ensure(term.get_variable() == "x")
        ensure(term.get_coefficient() == Fraction(1))

    def test_fractional_coefficient(self) -> None:
        term = Term("(1)/(3)x")
        ensure(term.get_coefficient() == Fraction(1, 3))
        ensure(term.get_variable() == "x")

    def test_zero_numeric(self) -> None:
        term = Term("0")
        ensure(term.get_coefficient() == Fraction(0))
        ensure(term.get_variable() is None)


class TestTermMutations:
    def test_flip_sign_positive_to_negative(self) -> None:
        term = Term("2x")
        term.flip_sign()
        ensure(term.get_sign() == "-")

    def test_flip_sign_negative_to_positive(self) -> None:
        term = Term("2x", positive=False)
        term.flip_sign()
        ensure(term.get_sign() == "+")

    def test_multiply_by_positive_number(self) -> None:
        term = Term("3x")
        term.multiply_by_number("2", "+")
        ensure(term.get_coefficient() == Fraction(6))
        ensure(term.get_sign() == "+")

    def test_multiply_by_negative_number_flips_sign(self) -> None:
        term = Term("3x")
        term.multiply_by_number("2", "-")
        ensure(term.get_coefficient() == Fraction(6))
        ensure(term.get_sign() == "-")

    def test_multiply_negative_term_by_negative_flips_back(self) -> None:
        term = Term("3x", positive=False)
        term.multiply_by_number("2", "-")
        ensure(term.get_sign() == "+")
        ensure(term.get_coefficient() == Fraction(6))

    def test_multiply_by_fraction(self) -> None:
        term = Term("6x")
        term.multiply_by_number("(1)/(3)", "+")
        ensure(term.get_coefficient() == Fraction(2))

    def test_delete_coefficient(self) -> None:
        term = Term("5x", positive=False)
        term.delete_coefficient()
        ensure(term.get_coefficient() == Fraction(1))
        ensure(term.get_sign() == "+")


class TestTermAddition:
    def test_add_two_positive_numeric_terms(self) -> None:
        left = Term("3")
        right = Term("4")
        result = left + right
        ensure(result.get_coefficient() == Fraction(7))
        ensure(result.get_variable() is None)

    def test_add_with_cancellation(self) -> None:
        left = Term("5")
        right = Term("5", positive=False)
        result = left + right
        ensure(result.get_coefficient() == Fraction(0))

    def test_add_variable_terms(self) -> None:
        left = Term("2x")
        right = Term("3x")
        result = left + right
        ensure(result.get_coefficient() == Fraction(5))
        ensure(result.get_variable() == "x")

    def test_add_variable_terms_subtraction(self) -> None:
        left = Term("5x")
        right = Term("2x", positive=False)
        result = left + right
        ensure(result.get_coefficient() == Fraction(3))
        ensure(result.get_sign() == "+")

    def test_add_mismatched_variables_raises(self) -> None:
        left = Term("2x")
        right = Term("3y")
        with pytest.raises(ValueError, match="different variables"):
            _ = left + right

    def test_add_variable_and_numeric_raises(self) -> None:
        left = Term("2x")
        right = Term("3")
        with pytest.raises(ValueError, match="one of them have a variable"):
            _ = left + right

    def test_add_numeric_and_variable_raises(self) -> None:
        left = Term("3")
        right = Term("2x")
        with pytest.raises(ValueError, match="one of them have a variable"):
            _ = left + right


class TestTermEquality:
    def test_equal_terms(self) -> None:
        ensure(Term("3x") == Term("3x"))

    def test_different_coefficient(self) -> None:
        ensure(Term("2x") != Term("3x"))

    def test_different_variable(self) -> None:
        ensure(Term("3x") != Term("3y"))

    def test_different_sign(self) -> None:
        ensure(Term("3x") != Term("3x", positive=False))

    def test_not_equal_to_non_term(self) -> None:
        ensure(Term("3x") != "3x")


class TestTermStringRepresentation:
    def test_positive_variable_term(self) -> None:
        term = Term("3x")
        ensure(str(term) == "+3x")

    def test_no_sign(self) -> None:
        term = Term("3x")
        ensure(term.__str__(no_sign=True) == "3x")

    def test_coefficient_one_omitted(self) -> None:
        term = Term("x")
        ensure(term.__str__(no_sign=True) == "x")

    def test_no_variable(self) -> None:
        term = Term("3x")
        ensure(term.__str__(no_sign=True, no_variable=True) == "3")

    def test_negative_sign(self) -> None:
        term = Term("3x", positive=False)
        ensure(str(term) == "-3x")

    def test_numeric_term_str(self) -> None:
        term = Term("7")
        ensure(str(term) == "+7")


class TestTermCopy:
    def test_copy_is_independent(self) -> None:
        original = Term("3x")
        copied = original.copy()
        copied.multiply_by_number("2", "+")
        ensure(original.get_coefficient() == Fraction(3))
        ensure(copied.get_coefficient() == Fraction(6))
