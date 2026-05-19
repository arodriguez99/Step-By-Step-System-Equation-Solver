"""Tests for src/components/term.py - Term class."""

from fractions import Fraction

import pytest

from src.components.expression import Expression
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

    def test_add_mismatched_variables_returns_expression(self) -> None:
        left = Term("2x")
        right = Term("3y")
        result = left + right
        ensure(
            (_actual := str(result)) == (_expected := "2x + 3y"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_add_variable_and_numeric_returns_expression(self) -> None:
        left = Term("2x")
        right = Term("3")
        result = left + right
        ensure(
            (_actual := str(result)) == (_expected := "2x + 3"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_add_numeric_and_variable_returns_expression(self) -> None:
        left = Term("3")
        right = Term("2x")
        result = left + right
        ensure(
            (_actual := str(result)) == (_expected := "3 + 2x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestTermSubtraction:
    def test_sub_same_variable_terms(self) -> None:
        result = Term("5x") - Term("2x")
        ensure(
            (_actual := str(result)) == (_expected := "+3x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_sub_different_variables_keeps_negative_sign(self) -> None:
        result = Term("5x") - Term("2y")
        ensure(
            (_actual := str(result)) == (_expected := "5x - 2y"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_sub_numeric_and_variable_returns_expression(self) -> None:
        result = Term("3") - Term("2x")
        ensure(
            (_actual := str(result)) == (_expected := "3 - 2x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_sub_expression_preserves_operand_order(self) -> None:
        result = Term("5") - Expression("2x+3")
        ensure(
            (_actual := str(result)) == (_expected := "5 - 2x - 3"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_rsub_expression_minus_term_preserves_order(self) -> None:
        result = Expression("2x+3") - Term("5")
        ensure(
            (_actual := str(result)) == (_expected := "2x + 3 - 5"),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestTermDivision:
    def test_div_term_by_term(self) -> None:
        result = Term("6x") / Term("2")
        ensure(
            (_actual := str(result)) == (_expected := "+3x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_div_numeric_term_by_term(self) -> None:
        result = Term("6") / Term("2")
        ensure(
            (_actual := str(result)) == (_expected := "+3"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_rdiv_expression_by_term_preserves_divisor(self) -> None:
        result = Expression("6x+3") / Term("3")
        ensure(
            (_actual := str(result)) == (_expected := "2x + 1"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_div_term_by_variable_term_raises(self) -> None:
        with pytest.raises(
            ValueError,
            match=r"divide with a term.*variables",
        ):
            _ = Term("6") / Term("2x")

    def test_rdiv_expression_by_variable_term_raises(self) -> None:
        with pytest.raises(
            ValueError,
            match=r"divide with a term.*variables",
        ):
            _ = Expression("6x+3") / Term("3x")

    def test_div_term_by_expression_is_not_supported(self) -> None:
        with pytest.raises(TypeError):
            _ = Term("6") / Expression("2+1")


class TestTermMultiplication:
    def test_mul_variable_term_by_number(self) -> None:
        result = Term("2x") * Term("3")
        ensure(
            (_actual := str(result)) == (_expected := "+6x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_mul_number_by_variable_term(self) -> None:
        result = Term("3") * Term("2x")
        ensure(
            (_actual := str(result)) == (_expected := "+6x"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_mul_number_term_by_expression(self) -> None:
        result = Term("2") * Expression("3x+4")
        ensure(
            (_actual := str(result)) == (_expected := "6x + 8"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_rmul_expression_by_number_term(self) -> None:
        result = Expression("3x+4") * Term("2")
        ensure(
            (_actual := str(result)) == (_expected := "6x + 8"),
            f"actual={_actual!r}, expected={_expected!r}",
        )

    def test_mul_two_variable_terms_raises(self) -> None:
        with pytest.raises(
            ValueError,
            match=r"multiply two terms.*variables",
        ):
            _ = Term("2x") * Term("3y")

    def test_mul_same_variable_terms_raises(self) -> None:
        with pytest.raises(
            ValueError,
            match=r"multiply two terms.*variables",
        ):
            _ = Term("2x") * Term("3x")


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
