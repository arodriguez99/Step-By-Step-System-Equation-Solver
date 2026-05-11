from copy import deepcopy
from fractions import Fraction

from src.components.equation import Equation
from src.logger.logger import Logger
from src.utils.evaluation import eval_with_fractions


def substitution(
    equation1_initial: Equation,
    equation2_initial: Equation,
    variable: str,
    logger: Logger,
    *,
    start_one: bool = True,
) -> tuple[Fraction, Fraction]:
    equation1 = equation1_initial.copy() if start_one else equation2_initial.copy()
    equation2 = equation2_initial.copy() if start_one else equation1_initial.copy()

    section_name = f"Método de sustitución sobre {variable}"
    top_section = logger.log_header(section_name, equation1, equation2)

    section1_ref_label = "sec_sub_1"
    subsection = logger.enter_section(
        f"Aislar {variable} en Ec{1 if start_one else 2}:", 2, section1_ref_label
    )
    section1_ref = logger.get_section_ref(section1_ref_label)
    equation1 = equation1.isolate_variable(variable)
    logger.log_result(equation1)
    logger.exit_section(subsection)

    subsection = logger.enter_section(f"Sustituir {variable} en Ec{1 if not start_one else 2}:", 2)
    equation2.substitute(variable, equation1.get_right(), logger)
    logger.log_result(equation2)
    logger.exit_section(subsection)

    other_variable = "y" if variable == "x" else "x"
    subsection = logger.enter_section(
        f"Aislar {other_variable} en Ec{1 if not start_one else 2}:", 2
    )
    equation2 = equation2.isolate_variable(other_variable)
    solution2 = deepcopy(equation2.get_right())
    logger.log_result(equation2)
    logger.exit_section(subsection)

    subsection = logger.enter_section(
        f"Sustituir {other_variable} en Ec{1 if start_one else 2} "
        f"aislada en el paso {section1_ref}:",
        2,
    )
    equation1.substitute(other_variable, equation2.get_right(), logger)
    logger.log_result(equation1)
    logger.info("Simplificar lado derecho de ")
    logger.show_math(equation1, end_text="")
    logger.info(":\n")
    equation1.simplify()
    solution1 = deepcopy(equation1.get_right())
    logger.log_result(str(variable) + " = " + str(solution1))
    logger.exit_section(subsection)

    subsection = logger.enter_section("Solución de la substitución:", 2)
    logger.log_solution(variable, solution1, other_variable, solution2)
    logger.exit_section(subsection)
    logger.exit_section(top_section)

    variable_solution = eval_with_fractions(solution1)
    other_variable_solution = eval_with_fractions(solution2)
    if variable == "x":
        return variable_solution, other_variable_solution
    return other_variable_solution, variable_solution
