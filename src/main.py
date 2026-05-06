import argparse

from src.components.equation import Equation
from src.logger.cmd_logger import CmdLogger
from src.logger.latex_logger import LatexLogger
from src.methods.equalization import equalization
from src.methods.reduction import reduction
from src.methods.substitution import substitution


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
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    logger = LatexLogger() if args.output == "pdf" else CmdLogger()

    equation1 = Equation.parse_equation(args.equation1, logger)
    equation2 = Equation.parse_equation(args.equation2, logger)

    substitution(equation1, equation2, args.variable, logger, start_one=True)
    equalization(equation1, equation2, args.variable, logger)
    reduction(equation1, equation2, args.variable, logger)

    if args.output == "pdf":
        logger.generate_pdf()


if __name__ == "__main__":
    main()
