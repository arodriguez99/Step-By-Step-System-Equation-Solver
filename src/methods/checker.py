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
    equation1 = deepcopy(equation1)
    equation2 = deepcopy(equation2)
    solution1_expression = Expression(str(solution1))
    solution2_expression = Expression(str(solution2))

    top_section = logger.log_header(logger.t.check_header, equation1, equation2)

    with logger.section(logger.t.sub_x.format(expr=solution1_expression), 2):
        equation1.substitute("x", solution1_expression)
        equation2.substitute("x", solution1_expression)
        logger.log_result(equation1)
        logger.log_result(equation2)

    with logger.section(logger.t.sub_y.format(expr=solution2_expression), 2):
        equation1.substitute("y", solution2_expression)
        equation2.substitute("y", solution2_expression)
        logger.log_result(equation1)
        logger.log_result(equation2)

    with logger.section(logger.t.simplify_all_exprs, 2):
        equation1.simplify(check_solutions=False)
        equation2.simplify(check_solutions=False)
        logger.log_result(equation1)
        logger.log_result(equation2)

    with logger.section(logger.t.verify_equations, 2):
        equation1_valid = equation1.is_both_sides_equal()
        equation2_valid = equation2.is_both_sides_equal()
        correct = equation1_valid and equation2_valid
        logger.info(
            logger.t.both_sides_msg,
            logger.t.word_equal if correct else logger.t.word_different,
            first_of_row=True,
        )
        evaluation1 = NoEscape(r"\text{ \cmark}" if equation1_valid else r"\text{ \xmark}")
        evaluation2 = NoEscape(r"\text{ \cmark}" if equation2_valid else r"\text{ \xmark}")
        logger.log_result([equation1, evaluation1])
        logger.log_result([equation2, evaluation2, "\n"])

    logger.exit_section(top_section)

    return equation1_valid and equation2_valid
