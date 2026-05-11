from copy import deepcopy
from fractions import Fraction

from pylatex.utils import NoEscape

from src.components.equation import Equation
from src.components.expression import Expression
from src.logger.logger import Logger


def check_solution(
    equation1: Equation,
    equation2: Equation,
    solution1: Fraction,
    solution2: Fraction,
    logger: Logger,
) -> bool:
    top_section = logger.log_header("Comprobación de las soluciones", equation1, equation2)
    equation1 = deepcopy(equation1)
    equation2 = deepcopy(equation2)
    solution1_expression = Expression(str(solution1))
    solution2_expression = Expression(str(solution2))

    subsection = logger.enter_section(f"Sustituir x por {solution1_expression}:", 2)
    equation1.substitute("x", solution1_expression)
    equation2.substitute("x", solution1_expression)
    logger.log_result(equation1)
    logger.log_result(equation2)
    logger.exit_section(subsection)

    subsection = logger.enter_section(f"Sustituir y por {solution2_expression}:", 2)
    equation1.substitute("y", solution2_expression)
    equation2.substitute("y", solution2_expression)
    logger.log_result(equation1)
    logger.log_result(equation2)
    logger.exit_section(subsection)

    subsection = logger.enter_section("Simplificar todas las expresiones:", 2)
    equation1.simplify()
    equation2.simplify()
    logger.log_result(equation1)
    logger.log_result(equation2)
    logger.exit_section(subsection)

    subsection = logger.enter_section("Comprobar que se cumplen las equaciones:", 2)
    equation1_valid = equation1.is_both_sides_equal()
    equation2_valid = equation2.is_both_sides_equal()
    correct = equation1_valid and equation2_valid
    logger.info(
        "Ambos lados de las dos equaciones son %s!\n",
        "iguales" if correct else "diferentes",
        first_of_row=True,
    )
    evaluation1 = NoEscape(r"\text{ \cmark}" if equation1_valid else r"\text{ \xmark}")
    evaluation2 = NoEscape(r"\text{ \cmark}" if equation2_valid else r"\text{ \xmark}")
    logger.log_result([equation1, evaluation1])
    logger.log_result([equation2, evaluation2, "\n"])
    logger.exit_section(subsection)
    logger.exit_section(top_section)
    return equation1_valid and equation2_valid
