from src.components.equation import Equation
from src.logger.cmd_logger import CmdLogger
from src.logger.latex_logger import LatexLogger
from src.methods.equalization import equalization
from src.methods.reduction import reduction
from src.methods.substitution import substitution

LOG_PDF = True


def main() -> None:

    logger = LatexLogger() if LOG_PDF else CmdLogger()

    equation1_str = "2x+5y=5"  # input("Enter the first equation: ") or
    equation2_str = "7y-36=3x"  # input("Enter the second equation: ") or "
    equation1 = Equation.parse_equation(equation1_str, logger)
    equation2 = Equation.parse_equation(equation2_str, logger)

    substitution(equation1, equation2, "x", logger, start_one=True)

    equalization(equation1, equation2, "x", logger)

    reduction(equation1, equation2, "x", logger)

    logger.generate_pdf()


if __name__ == "__main__":
    main()
