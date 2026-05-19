from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

from src.components.equation import Equation
from src.methods.checker import check_solution
from src.methods.equalization import equalization
from src.methods.reduction import reduction
from src.methods.substitution import substitution
from src.utils.exceptions import InfiniteSolutionsError, NoSolutionsError
from tests.checks import ensure

EQ1 = "2x+5y=5"
EQ2 = "7y-36=3x"
NO_SOL_EQ1 = "x+y=1"
NO_SOL_EQ2 = "x+y=2"
INF_SOL_EQ1 = "x+y=1"
INF_SOL_EQ2 = "2x+2y=2"


def make_equations(logger: object) -> tuple[Equation, Equation]:
    return (
        Equation.parse_equation(EQ1, logger, log_parsing=False),
        Equation.parse_equation(EQ2, logger, log_parsing=False),
    )


def run_substitution(logger: object) -> None:
    equation1, equation2 = make_equations(logger)
    substitution(equation1, equation2, "x", logger, start_one=True)


def run_equalization(logger: object) -> None:
    equation1, equation2 = make_equations(logger)
    equalization(equation1, equation2, "x", logger)


def run_reduction(logger: object) -> None:
    equation1, equation2 = make_equations(logger)
    reduction(equation1, equation2, "x", logger)


def run_check_solution_ok(logger: object) -> None:
    equation1, equation2 = make_equations(logger)
    check_solution(equation1, equation2, Fraction(-5), Fraction(3), logger)


def run_check_solution_fail(logger: object) -> None:
    equation1, equation2 = make_equations(logger)
    check_solution(equation1, equation2, Fraction(0), Fraction(0), logger)


def run_full_pipeline(logger: object) -> None:
    equation1, equation2 = make_equations(logger)

    sol1_sub, sol2_sub = substitution(equation1, equation2, "x", logger, start_one=True)
    sol1_eq, sol2_eq = equalization(equation1, equation2, "x", logger)
    sol1_red, sol2_red = reduction(equation1, equation2, "x", logger)

    if (sol1_sub != sol1_eq != sol1_red) or (sol2_sub != sol2_eq != sol2_red):
        msg = "The three methods should retrieve the same solution"
        raise AssertionError(msg)

    check_solution(equation1, equation2, sol1_sub, sol2_sub, logger)


def _run_pipeline_with_error_handling(
    equation1: Equation,
    equation2: Equation,
    logger: object,
) -> None:
    try:
        sol1_sub, sol2_sub = substitution(equation1, equation2, "x", logger, start_one=True)
        sol1_eq, sol2_eq = equalization(equation1, equation2, "x", logger)
        sol1_red, sol2_red = reduction(equation1, equation2, "x", logger)

        if (sol1_sub != sol1_eq != sol1_red) or (sol2_sub != sol2_eq != sol2_red):
            msg = "The three methods should retrieve the same solution"
            raise AssertionError(msg)

        check_solution(equation1, equation2, sol1_sub, sol2_sub, logger)
    except InfiniteSolutionsError as error:
        logger.log_inf_solutions(error)
    except NoSolutionsError as error:
        logger.log_no_solutions(error)


def run_no_solutions(logger: object) -> None:
    equation1 = Equation.parse_equation(NO_SOL_EQ1, logger, log_parsing=False)
    equation2 = Equation.parse_equation(NO_SOL_EQ2, logger, log_parsing=False)
    _run_pipeline_with_error_handling(equation1, equation2, logger)


def run_infinite_solutions(logger: object) -> None:
    equation1 = Equation.parse_equation(INF_SOL_EQ1, logger, log_parsing=False)
    equation2 = Equation.parse_equation(INF_SOL_EQ2, logger, log_parsing=False)
    _run_pipeline_with_error_handling(equation1, equation2, logger)


RUNNERS: dict[str, Callable[[object], None]] = {
    "substitution": run_substitution,
    "equalization": run_equalization,
    "reduction": run_reduction,
    "check_solution_ok": run_check_solution_ok,
    "check_solution_fail": run_check_solution_fail,
    "full_pipeline": run_full_pipeline,
    "no_solutions": run_no_solutions,
    "infinite_solutions": run_infinite_solutions,
}


def normalize_snapshot_text(value: str) -> str:
    normalized_newlines = value.replace("\r\n", "\n").replace("\r", "\n")
    trimmed_lines = [line.rstrip() for line in normalized_newlines.split("\n")]
    return "\n".join(trimmed_lines).strip() + "\n"


def assert_matches_snapshot(actual: str, backend: str, snapshot_name: str, extension: str) -> None:
    snapshots_root = Path(__file__).parent / "snapshots" / backend
    expected_file = snapshots_root / f"{snapshot_name}.{extension}"
    expected = expected_file.read_text(encoding="utf-8")
    ensure(
        (_actual := normalize_snapshot_text(actual))
        == (_expected := normalize_snapshot_text(expected)),
        f"actual={_actual!r}, expected={_expected!r}",
    )
