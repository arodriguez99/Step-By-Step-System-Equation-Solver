"""Tests for src/components/term.py - Term class."""

from fractions import Fraction

import pytest

from src.components.term import Term
from tests.checks import ensure


class TestTermConstruction:
    def test_numeric_term(self) -> None:
        term = Term("5")
        ensure(
            (_actual := term.get_variable()) == (_expected := ""),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(5)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_sign()) == (_expected := "+"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_negative_numeric_term(self) -> None:
        term = Term("-3")
        ensure(
            (_actual := term.get_sign()) == (_expected := "-"),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(-3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_variable_term_suffix(self) -> None:
        term = Term("3x")
        ensure(
            (_actual := term.get_variable()) == (_expected := "x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_variable_term_prefix(self) -> None:
        term = Term("x3")
        ensure(
            (_actual := term.get_variable()) == (_expected := "x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_bare_variable(self) -> None:
        term = Term("x")
        ensure(
            (_actual := term.get_variable()) == (_expected := "x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(1)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_fractional_coefficient(self) -> None:
        term = Term("(1)/(3)x")
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(1, 3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_variable()) == (_expected := "x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_zero_numeric(self) -> None:
        term = Term("0")
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(0)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_variable()) is (_expected := ""),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )


class TestTermMutations:
    def test_flip_sign_positive_to_negative(self) -> None:
        term = Term("2x")
        term.flip_sign()
        ensure(
            (_actual := term.get_sign()) == (_expected := "-"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_flip_sign_negative_to_positive(self) -> None:
        term = Term("-2x")
        term.flip_sign()
        ensure(
            (_actual := term.get_sign()) == (_expected := "+"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_multiply_by_positive_number(self) -> None:
        term = Term("3x")
        term.multiply_by_number("2")
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(6)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_sign()) == (_expected := "+"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_multiply_by_negative_number_flips_sign(self) -> None:
        term = Term("3x")
        term.multiply_by_number("-2")
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(-6)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_sign()) == (_expected := "-"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_multiply_negative_term_by_negative_flips_back(self) -> None:
        term = Term("-3x")
        term.multiply_by_number("-2")
        ensure(
            (_actual := term.get_sign()) == (_expected := "+"),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(6)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_multiply_by_fraction(self) -> None:
        term = Term("6x")
        term.multiply_by_number("(1)/(3)")
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(2)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_delete_coefficient(self) -> None:
        term = Term("-5x")
        term.delete_coefficient()
        ensure(
            (_actual := term.get_coefficient()) == (_expected := Fraction(1)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := term.get_sign()) == (_expected := "+"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestTermAddition:
    def test_add_two_positive_numeric_terms(self) -> None:
        left = Term("3")
        right = Term("4")
        result = left + right
        ensure(
            (_actual := result.get_coefficient()) == (_expected := Fraction(7)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := result.get_variable()) is (_expected := ""),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )

    def test_add_with_cancellation(self) -> None:
        left = Term("5")
        right = Term("-5")
        result = left + right
        ensure(
            (_actual := result.get_coefficient()) == (_expected := Fraction(0)),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_add_variable_terms(self) -> None:
        left = Term("2x")
        right = Term("3x")
        result = left + right
        ensure(
            (_actual := result.get_coefficient()) == (_expected := Fraction(5)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := result.get_variable()) == (_expected := "x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_add_variable_terms_subtraction(self) -> None:
        left = Term("5x")
        right = Term("-2x")
        result = left + right
        ensure(
            (_actual := result.get_coefficient()) == (_expected := Fraction(3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := result.get_sign()) == (_expected := "+"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    @pytest.mark.skip(reason="Should be modified to consider * instead")
    def test_add_mismatched_variables_raises(self) -> None:
        left = Term("2x")
        right = Term("3y")
        with pytest.raises(ValueError, match="different variables"):
            _ = left + right

    @pytest.mark.skip(reason="Should be modified to consider * instead")
    def test_add_variable_and_numeric_raises(self) -> None:
        left = Term("2x")
        right = Term("3")
        with pytest.raises(ValueError, match="one of them have a variable"):
            _ = left + right

    @pytest.mark.skip(reason="Should be modified to consider * instead")
    def test_add_numeric_and_variable_raises(self) -> None:
        left = Term("3")
        right = Term("2x")
        with pytest.raises(ValueError, match="one of them have a variable"):
            _ = left + right


class TestTermEquality:
    def test_equal_terms(self) -> None:
        ensure(
            (_actual := Term("3x")) == (_expected := Term("3x")),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_different_coefficient(self) -> None:
        ensure(
            (_actual := Term("2x")) != (_expected := Term("3x")),
            f"actual={_actual!r}, not_expected={_expected!r}",
        )

    def test_different_variable(self) -> None:
        ensure(
            (_actual := Term("3x")) != (_expected := Term("3y")),
            f"actual={_actual!r}, not_expected={_expected!r}",
        )

    def test_different_sign(self) -> None:
        ensure(
            (_actual := Term("3x")) != (_expected := Term("-3x")),
            f"actual={_actual!r}, not_expected={_expected!r}",
        )

    def test_not_equal_to_non_term(self) -> None:
        ensure(
            (_actual := Term("3x")) != (_expected := "3x"),
            f"actual={_actual!r}, not_expected={_expected!r}",
        )


class TestTermStringRepresentation:
    def test_positive_variable_term(self) -> None:
        term = Term("3x")
        ensure(
            (_actual := str(term)) == (_expected := "+3x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_no_sign(self) -> None:
        term = Term("3x")
        ensure(
            (_actual := term.__str__(no_sign=True)) == (_expected := "3x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_coefficient_one_omitted(self) -> None:
        term = Term("x")
        ensure(
            (_actual := term.__str__(no_sign=True)) == (_expected := "x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_no_variable(self) -> None:
        term = Term("3x")
        ensure(
            (_actual := term.__str__(no_sign=True, no_variable=True)) == (_expected := "3"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_negative_sign(self) -> None:
        term = Term("-3x")
        ensure(
            (_actual := str(term)) == (_expected := "-3x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_numeric_term_str(self) -> None:
        term = Term("7")
        ensure(
            (_actual := str(term)) == (_expected := "+7"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestTermCopy:
    def test_copy_is_independent(self) -> None:
        original = Term("3x")
        copied = original.copy()
        copied.multiply_by_number("2")
        ensure(
            (_actual := original.get_coefficient()) == (_expected := Fraction(3)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := copied.get_coefficient()) == (_expected := Fraction(6)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
