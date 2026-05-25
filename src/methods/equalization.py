from copy import deepcopy
from fractions import Fraction

from src.components.equation import Equation
from src.logger.logger import Logger
from src.utils.evaluation import eval_with_fractions


def equalization(
    equation1: Equation, equation2: Equation, variable: str, logger: Logger
) -> tuple[Fraction, Fraction]:
    equation1 = deepcopy(equation1)
    equation2 = deepcopy(equation2)

    section_name = logger.t.equalization_title.format(variable=variable)
    top_section = logger.log_header(section_name, equation1, equation2)
    logger.label_section(top_section, "secequalization")

    section1_ref_label = "sec_eq_1"
    with logger.section(
        logger.t.isolate_var_eqn.format(variable=variable, n=1), 2, section1_ref_label
    ):
        section1_ref = logger.get_section_ref(section1_ref_label)
        equation1 = equation1.isolate_variable(variable)
        logger.log_result(equation1)
        equation1_last_step = deepcopy(equation1)

    with logger.section(logger.t.isolate_var_eqn.format(variable=variable, n=2), 2):
        equation2 = equation2.isolate_variable(variable)
        logger.log_result(equation2)

    with logger.section(logger.t.equalize_both, 2):
        equation3 = Equation(equation1.get_right(), equation2.get_right(), logger)
        logger.log_result(equation3)

    other_variable = "y" if variable == "x" else "x"
    with logger.section(logger.t.isolate_other_new_eq.format(other=other_variable), 2):
        equation3 = equation3.isolate_variable(other_variable)
        solution1 = deepcopy(equation3.get_right())
        logger.log_result(f"{other_variable} = {solution1}")

    with logger.section(
        logger.t.sub_other_eq1_isolated.format(other=other_variable, ref=section1_ref),
        2,
    ):
        equation1_last_step.substitute(other_variable, solution1, logger)
        logger.log_result(equation1_last_step)
        logger.info(logger.t.simplify_equation_open)
        logger.show_math(equation1_last_step, end_text="")
        logger.info("):\n")
        equation1_last_step.simplify()
        logger.log_result(equation1_last_step)
        solution2 = deepcopy(equation1_last_step.get_right())

    with logger.section(logger.t.equalization_solution, 2):
        logger.log_solution(variable, solution2, other_variable, solution1)

    logger.exit_section(top_section)
    variable_solution = eval_with_fractions(solution2)
    other_variable_solution = eval_with_fractions(solution1)
    if variable == "x":
        return variable_solution, other_variable_solution
    return other_variable_solution, variable_solution
