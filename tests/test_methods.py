"""Tests for solving methods: substitution, equalization, and reduction."""

from collections.abc import Iterable
from fractions import Fraction

import pytest

from src.components.equation import Equation
from src.components.term import Term
from src.methods.checker import check_solution
from src.methods.equalization import equalization
from src.methods.reduction import reduction
from src.methods.substitution import substitution
from src.utils.exceptions import InfiniteSolutionsError, NoSolutionsError
from tests.checks import ensure
from tests.conftest import NullLogger

SystemCase = tuple[str, str, str, Fraction, Fraction]

SYSTEMS: list[SystemCase] = [
    ("2x+5y=5", "7y-36=3x", "x", Fraction(-5), Fraction(3)),
    ("x+y=10", "x-y=4", "x", Fraction(7), Fraction(3)),
    ("3x+2y=12", "x-y=1", "x", Fraction(14, 5), Fraction(9, 5)),
    ("x+2y=8", "3x-y=3", "y", Fraction(2), Fraction(3)),
    ("2x+3y=1", "x-y=3", "x", Fraction(2), Fraction(-1)),
]

NO_SOLUTION_SYSTEMS: list[tuple[str, str, str]] = [
    ("x+y=1", "x+y=2", "x"),
    ("2x-3y=7", "4x-6y=20", "x"),
]

INFINITE_SOLUTION_SYSTEMS: list[tuple[str, str, str]] = [
    ("x+y=1", "2x+2y=2", "x"),
    ("3x-6y=9", "x-2y=3", "x"),
]


@pytest.fixture
def logger() -> NullLogger:
    return NullLogger()


def make_system(
    eq1_str: str,
    eq2_str: str,
    logger: NullLogger,
) -> tuple[Equation, Equation]:
    return (
        Equation.parse_equation(eq1_str, logger),
        Equation.parse_equation(eq2_str, logger),
    )


def _evaluate_expression(
    expression: Iterable[Term], x_value: Fraction, y_value: Fraction
) -> Fraction:
    total = Fraction(0)
    for term in expression:
        value = term.get_coefficient()
        variable = term.get_variable()
        if variable == "x":
            value *= x_value
        elif variable == "y":
            value *= y_value
        total += value
    return total


def assert_solution_satisfies_system(
    eq1_str: str,
    eq2_str: str,
    logger: NullLogger,
    x_solution: Fraction,
    y_solution: Fraction,
) -> None:
    equation1, equation2 = make_system(eq1_str, eq2_str, logger)
    lhs1 = _evaluate_expression(equation1.get_left(), x_solution, y_solution)
    rhs1 = _evaluate_expression(equation1.get_right(), x_solution, y_solution)
    lhs2 = _evaluate_expression(equation2.get_left(), x_solution, y_solution)
    rhs2 = _evaluate_expression(equation2.get_right(), x_solution, y_solution)
    ensure((_actual := lhs1) == (_expected := rhs1), f"actual={_actual!r}, expected={_expected!r}")
    ensure((_actual := lhs2) == (_expected := rhs2), f"actual={_actual!r}, expected={_expected!r}")


class TestSubstitution:
    @pytest.mark.parametrize("system", SYSTEMS)
    def test_substitution_start_one_returns_solution(
        self,
        logger: NullLogger,
        system: SystemCase,
    ) -> None:
        eq1, eq2, variable, x_solution, y_solution = system
        equation1, equation2 = make_system(eq1, eq2, logger)

        result = substitution(equation1, equation2, variable, logger, start_one=True)

        ensure(
            (_actual := result) == (_expected := (x_solution, y_solution)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        assert_solution_satisfies_system(eq1, eq2, logger, *result)

    @pytest.mark.parametrize("system", SYSTEMS)
    def test_substitution_start_two_returns_solution(
        self,
        logger: NullLogger,
        system: SystemCase,
    ) -> None:
        eq1, eq2, variable, x_solution, y_solution = system
        equation1, equation2 = make_system(eq1, eq2, logger)

        result = substitution(equation1, equation2, variable, logger, start_one=False)

        ensure(
            (_actual := result) == (_expected := (x_solution, y_solution)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        assert_solution_satisfies_system(eq1, eq2, logger, *result)

    def test_substitution_does_not_mutate_originals(self, logger: NullLogger) -> None:
        equation1, equation2 = make_system("x+y=10", "x-y=4", logger)
        equation1_before = str(equation1)
        equation2_before = str(equation2)

        substitution(equation1, equation2, "x", logger, start_one=True)

        ensure(
            (_actual := str(equation1)) == (_expected := equation1_before),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := str(equation2)) == (_expected := equation2_before),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestEqualization:
    @pytest.mark.parametrize("system", SYSTEMS)
    def test_equalization_returns_solution(
        self,
        logger: NullLogger,
        system: SystemCase,
    ) -> None:
        eq1, eq2, variable, x_solution, y_solution = system
        equation1, equation2 = make_system(eq1, eq2, logger)

        result = equalization(equation1, equation2, variable, logger)

        ensure(
            (_actual := result) == (_expected := (x_solution, y_solution)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        assert_solution_satisfies_system(eq1, eq2, logger, *result)

    def test_equalization_does_not_mutate_originals(self, logger: NullLogger) -> None:
        equation1, equation2 = make_system("x+y=10", "x-y=4", logger)
        equation1_before = str(equation1)
        equation2_before = str(equation2)

        equalization(equation1, equation2, "x", logger)

        ensure(
            (_actual := str(equation1)) == (_expected := equation1_before),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := str(equation2)) == (_expected := equation2_before),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestReduction:
    @pytest.mark.parametrize("system", SYSTEMS)
    def test_reduction_returns_solution(
        self,
        logger: NullLogger,
        system: SystemCase,
    ) -> None:
        eq1, eq2, variable, x_solution, y_solution = system
        equation1, equation2 = make_system(eq1, eq2, logger)

        result = reduction(equation1, equation2, variable, logger)

        ensure(
            (_actual := result) == (_expected := (x_solution, y_solution)),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        assert_solution_satisfies_system(eq1, eq2, logger, *result)

    def test_reduction_missing_variable_raises(self, logger: NullLogger) -> None:
        equation1, equation2 = make_system("2x+3=7", "x+y=5", logger)
        with pytest.raises(ValueError, match="must exist in both equations"):
            reduction(equation1, equation2, "y", logger)

    def test_reduction_does_not_mutate_originals(self, logger: NullLogger) -> None:
        equation1, equation2 = make_system("x+y=10", "x-y=4", logger)
        equation1_before = str(equation1)
        equation2_before = str(equation2)

        reduction(equation1, equation2, "x", logger)

        ensure(
            (_actual := str(equation1)) == (_expected := equation1_before),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := str(equation2)) == (_expected := equation2_before),
            f"actual={_actual!r}, expected={_expected!r}",
        )


class TestAllMethodsConsistency:
    @pytest.mark.parametrize("system", SYSTEMS)
    def test_all_methods_return_same_solution(
        self, logger: NullLogger, system: SystemCase
    ) -> None:
        eq1, eq2, variable, x_solution, y_solution = system
        expected = (x_solution, y_solution)

        substitution_result = substitution(
            *make_system(eq1, eq2, logger), variable, logger, start_one=True
        )
        equalization_result = equalization(
            *make_system(eq1, eq2, logger),
            variable,
            logger,
        )
        reduction_result = reduction(*make_system(eq1, eq2, logger), variable, logger)

        ensure(
            (_actual := substitution_result) == (_expected := expected),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := equalization_result) == (_expected := expected),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := reduction_result) == (_expected := expected),
            f"actual={_actual!r}, expected={_expected!r}",
        )


METHODS = {
    "substitution_start_one": lambda eq1, eq2, variable, logger: substitution(
        eq1, eq2, variable, logger, start_one=True
    ),
    "substitution_start_two": lambda eq1, eq2, variable, logger: substitution(
        eq1, eq2, variable, logger, start_one=False
    ),
    "equalization": equalization,
    "reduction": reduction,
}


class TestSpecialSystems:
    @pytest.mark.parametrize("solve", METHODS.values(), ids=METHODS.keys())
    @pytest.mark.parametrize("system", NO_SOLUTION_SYSTEMS)
    def test_methods_raise_no_solutions_for_inconsistent_systems(
        self,
        logger: NullLogger,
        solve: object,
        system: tuple[str, str, str],
    ) -> None:
        eq1, eq2, variable = system
        equation1, equation2 = make_system(eq1, eq2, logger)

        with pytest.raises(NoSolutionsError):
            solve(equation1, equation2, variable, logger)

    @pytest.mark.parametrize("solve", METHODS.values(), ids=METHODS.keys())
    @pytest.mark.parametrize("system", INFINITE_SOLUTION_SYSTEMS)
    def test_methods_raise_infinite_solutions_for_dependent_systems(
        self,
        logger: NullLogger,
        solve: object,
        system: tuple[str, str, str],
    ) -> None:
        eq1, eq2, variable = system
        equation1, equation2 = make_system(eq1, eq2, logger)

        with pytest.raises(InfiniteSolutionsError):
            solve(equation1, equation2, variable, logger)


class TestCheckSolution:
    @pytest.fixture
    def logger(self) -> NullLogger:
        return NullLogger()

    @pytest.mark.parametrize("system", SYSTEMS)
    def test_returns_true_for_correct_solutions(
        self,
        logger: NullLogger,
        system: SystemCase,
    ) -> None:
        eq1, eq2, _variable, x_solution, y_solution = system
        equation1, equation2 = make_system(eq1, eq2, logger)

        result = check_solution(equation1, equation2, x_solution, y_solution, logger)

        ensure(
            (_actual := result) is (_expected := True),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )

    def test_returns_false_for_wrong_x_solution(self, logger: NullLogger) -> None:
        equation1, equation2 = make_system("x+y=10", "x-y=4", logger)

        result = check_solution(equation1, equation2, Fraction(99), Fraction(3), logger)

        ensure(
            (_actual := result) is (_expected := False),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )

    def test_returns_false_for_wrong_y_solution(self, logger: NullLogger) -> None:
        equation1, equation2 = make_system("x+y=10", "x-y=4", logger)

        result = check_solution(equation1, equation2, Fraction(7), Fraction(99), logger)

        ensure(
            (_actual := result) is (_expected := False),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )

    def test_returns_false_for_both_solutions_wrong(self, logger: NullLogger) -> None:
        equation1, equation2 = make_system("2x+3y=1", "x-y=3", logger)

        result = check_solution(equation1, equation2, Fraction(0), Fraction(0), logger)

        ensure(
            (_actual := result) is (_expected := False),
            f"actual={_actual!r}, expected_identity={_expected!r}",
        )

    def test_does_not_mutate_original_equations(self, logger: NullLogger) -> None:
        equation1, equation2 = make_system("x+y=10", "x-y=4", logger)
        equation1_before = str(equation1)
        equation2_before = str(equation2)

        check_solution(equation1, equation2, Fraction(7), Fraction(3), logger)

        ensure(
            (_actual := str(equation1)) == (_expected := equation1_before),
            f"actual={_actual!r}, expected={_expected!r}",
        )
        ensure(
            (_actual := str(equation2)) == (_expected := equation2_before),
            f"actual={_actual!r}, expected={_expected!r}",
        )
