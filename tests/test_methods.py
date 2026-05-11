"""Tests for solving methods: substitution, equalization, and reduction."""

from fractions import Fraction

import pytest

from src.components.equation import Equation
from src.methods.equalization import equalization
from src.methods.reduction import reduction
from src.methods.substitution import substitution
from src.methods.checker import check_solution
from tests.conftest import NullLogger

SYSTEMS = [
    ("2x+5y=5", "7y-36=3x", "x", Fraction(-5), Fraction(3)),
    ("x+y=10", "x-y=4", "x", Fraction(7), Fraction(3)),
    ("3x+2y=12", "x-y=1", "x", Fraction(14, 5), Fraction(9, 5)),
    ("x+2y=8", "3x-y=3", "y", Fraction(2), Fraction(3)),
    ("2x+3y=1", "x-y=3", "x", Fraction(2), Fraction(-1)),
]


@pytest.fixture
def logger():
    return NullLogger()


def make_system(eq1_str: str, eq2_str: str, logger):
    return (
        Equation.parse_equation(eq1_str, logger),
        Equation.parse_equation(eq2_str, logger),
    )


def _evaluate_expression(expression, x_value: Fraction, y_value: Fraction) -> Fraction:
    total = Fraction(0)
    for term in expression:
        value = term.get_coefficient()
        variable = term.get_variable()
        if variable == "x":
            value *= x_value
        elif variable == "y":
            value *= y_value
        if term.get_sign() == "-":
            value *= -1
        total += value
    return total


def assert_solution_satisfies_system(eq1_str: str, eq2_str: str, logger, x_sol: Fraction, y_sol: Fraction):
    eq1, eq2 = make_system(eq1_str, eq2_str, logger)
    lhs1 = _evaluate_expression(eq1.get_left(), x_sol, y_sol)
    rhs1 = _evaluate_expression(eq1.get_right(), x_sol, y_sol)
    lhs2 = _evaluate_expression(eq2.get_left(), x_sol, y_sol)
    rhs2 = _evaluate_expression(eq2.get_right(), x_sol, y_sol)
    assert lhs1 == rhs1
    assert lhs2 == rhs2


class TestSubstitution:
    @pytest.mark.parametrize("eq1, eq2, var, x_sol, y_sol", SYSTEMS)
    def test_substitution_start_one_returns_solution(self, logger, eq1, eq2, var, x_sol, y_sol):
        eq1_obj, eq2_obj = make_system(eq1, eq2, logger)
        expected = (x_sol, y_sol)

        result = substitution(eq1_obj, eq2_obj, var, logger, start_one=True)

        assert result == expected
        assert_solution_satisfies_system(eq1, eq2, logger, *result)

    @pytest.mark.parametrize("eq1, eq2, var, x_sol, y_sol", SYSTEMS)
    def test_substitution_start_two_returns_solution(self, logger, eq1, eq2, var, x_sol, y_sol):
        eq1_obj, eq2_obj = make_system(eq1, eq2, logger)
        expected = (x_sol, y_sol)

        result = substitution(eq1_obj, eq2_obj, var, logger, start_one=False)

        assert result == expected
        assert_solution_satisfies_system(eq1, eq2, logger, *result)

    def test_substitution_does_not_mutate_originals(self, logger):
        eq1_obj, eq2_obj = make_system("x+y=10", "x-y=4", logger)
        eq1_before = str(eq1_obj)
        eq2_before = str(eq2_obj)

        substitution(eq1_obj, eq2_obj, "x", logger, start_one=True)

        assert str(eq1_obj) == eq1_before
        assert str(eq2_obj) == eq2_before


class TestEqualization:
    @pytest.mark.parametrize("eq1, eq2, var, x_sol, y_sol", SYSTEMS)
    def test_equalization_returns_solution(self, logger, eq1, eq2, var, x_sol, y_sol):
        eq1_obj, eq2_obj = make_system(eq1, eq2, logger)
        expected = (x_sol, y_sol)

        result = equalization(eq1_obj, eq2_obj, var, logger)

        assert result == expected
        assert_solution_satisfies_system(eq1, eq2, logger, *result)

    def test_equalization_does_not_mutate_originals(self, logger):
        eq1_obj, eq2_obj = make_system("x+y=10", "x-y=4", logger)
        eq1_before = str(eq1_obj)
        eq2_before = str(eq2_obj)

        equalization(eq1_obj, eq2_obj, "x", logger)

        assert str(eq1_obj) == eq1_before
        assert str(eq2_obj) == eq2_before


class TestReduction:
    @pytest.mark.parametrize("eq1, eq2, var, x_sol, y_sol", SYSTEMS)
    def test_reduction_returns_solution(self, logger, eq1, eq2, var, x_sol, y_sol):
        eq1_obj, eq2_obj = make_system(eq1, eq2, logger)
        expected = (x_sol, y_sol)

        result = reduction(eq1_obj, eq2_obj, var, logger)

        assert result == expected
        assert_solution_satisfies_system(eq1, eq2, logger, *result)

    def test_reduction_missing_variable_raises(self, logger):
        eq1_obj, eq2_obj = make_system("2x+3=7", "x+y=5", logger)
        with pytest.raises(ValueError, match="must exist in both equations"):
            reduction(eq1_obj, eq2_obj, "y", logger)

    def test_reduction_does_not_mutate_originals(self, logger):
        eq1_obj, eq2_obj = make_system("x+y=10", "x-y=4", logger)
        eq1_before = str(eq1_obj)
        eq2_before = str(eq2_obj)

        reduction(eq1_obj, eq2_obj, "x", logger)

        assert str(eq1_obj) == eq1_before
        assert str(eq2_obj) == eq2_before


class TestAllMethodsConsistency:
    @pytest.mark.parametrize("eq1, eq2, var, x_sol, y_sol", SYSTEMS)
    def test_all_methods_return_same_solution(self, logger, eq1, eq2, var, x_sol, y_sol):
        expected = (x_sol, y_sol)

        sub = substitution(*make_system(eq1, eq2, logger), var, logger, start_one=True)
        eqz = equalization(*make_system(eq1, eq2, logger), var, logger)
        red = reduction(*make_system(eq1, eq2, logger), var, logger)

        assert sub == expected
        assert eqz == expected
        assert red == expected


class TestCheckSolution:
    @pytest.fixture
    def logger(self):
        return NullLogger()

    # ------------------------------------------------------------------
    # Correctness: returns True for valid solutions
    # ------------------------------------------------------------------

    @pytest.mark.parametrize("eq1, eq2, var, x_sol, y_sol", SYSTEMS)
    def test_returns_true_for_correct_solutions(self, logger, eq1, eq2, var, x_sol, y_sol):
        eq1_obj, eq2_obj = make_system(eq1, eq2, logger)

        result = check_solution(eq1_obj, eq2_obj, x_sol, y_sol, logger)

        assert result is True

    def test_returns_false_for_wrong_x_solution(self, logger):
        eq1_obj, eq2_obj = make_system("x+y=10", "x-y=4", logger)

        result = check_solution(eq1_obj, eq2_obj, Fraction(99), Fraction(3), logger)

        assert result is False

    def test_returns_false_for_wrong_y_solution(self, logger):
        eq1_obj, eq2_obj = make_system("x+y=10", "x-y=4", logger)

        result = check_solution(eq1_obj, eq2_obj, Fraction(7), Fraction(99), logger)

        assert result is False

    def test_returns_false_for_both_solutions_wrong(self, logger):
        eq1_obj, eq2_obj = make_system("2x+3y=1", "x-y=3", logger)

        result = check_solution(eq1_obj, eq2_obj, Fraction(0), Fraction(0), logger)

        assert result is False

    # ------------------------------------------------------------------
    # Mutation safety: originals must not be modified
    # ------------------------------------------------------------------

    def test_does_not_mutate_original_equations(self, logger):
        eq1_obj, eq2_obj = make_system("x+y=10", "x-y=4", logger)
        eq1_before = str(eq1_obj)
        eq2_before = str(eq2_obj)

        check_solution(eq1_obj, eq2_obj, Fraction(7), Fraction(3), logger)

        assert str(eq1_obj) == eq1_before
        assert str(eq2_obj) == eq2_before
