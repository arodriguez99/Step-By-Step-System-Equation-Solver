import argparse

from src.components.equation import Equation
from src.logger.cmd_logger import CmdLogger
from src.logger.latex_logger import LatexLogger
from src.methods.checker import check_solution
from src.methods.equalization import equalization
from src.methods.reduction import reduction
from src.methods.substitution import substitution
from src.utils.exceptions import InfiniteSolutionsError, NoSolutionsError


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Solve a 2-equation linear system using different methods."
    )
    parser.add_argument(
        "equation1",
        nargs="?",
        default="2x+5y=5",
        help="First equation, e.g. 2x+5y=5",
    )
    parser.add_argument(
        "equation2",
        nargs="?",
        default="7y-36=3x",
        help="Second equation, e.g. 7y-36=3x",
    )
    parser.add_argument(
        "-v",
        "--variable",
        default="x",
        help="Variable to isolate first (x or y)",
    )
    parser.add_argument(
        "-o",
        "--output",
        choices=("pdf", "cmd"),
        default="pdf",
        help="Output mode: generate PDF report or print steps in terminal",
    )
    parser.add_argument(
        "-l",
        "--language",
        choices=("es", "en"),
        default="es",
        help="Output language: es for Spanish (default), en for English",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    logger = (
        LatexLogger(lang=args.language) if args.output == "pdf" else CmdLogger(lang=args.language)
    )

    top_section = logger.log_header(logger.t.header_process, args.equation1, args.equation2)
    logger.info(
        logger.t.hint_normalize,
        first_of_row=True,
    )
    equation1 = Equation.parse_equation(args.equation1, logger)
    logger.log_result(equation1)
    equation2 = Equation.parse_equation(args.equation2, logger)
    logger.log_result(equation2, "\n\n")
    logger.exit_section(top_section)

    try:
        sol1_sub, sol2_sub = substitution(
            equation1, equation2, args.variable, logger, start_one=True
        )
        sol1_eq, sol2_eq = equalization(equation1, equation2, args.variable, logger)
        sol1_red, sol2_red = reduction(equation1, equation2, args.variable, logger)
        if (sol1_sub != sol1_eq != sol1_red) or (sol2_sub != sol2_eq != sol2_red):
            msg = "The three methods should retrieve the same solution"
            raise SystemError(msg)  # noqa: TRY301
        check_solution(equation1, equation2, sol1_sub, sol2_sub, logger)
    except InfiniteSolutionsError as e:
        logger.log_inf_solutions(e)
    except NoSolutionsError as e:
        logger.log_no_solutions(e)
    except Exception:
        raise

    if args.output == "pdf":
        logger.generate_pdf()


if __name__ == "__main__":
    main()
