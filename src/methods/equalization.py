from copy import deepcopy

from src.components.equation import Equation
from src.logger.logger import Logger


def equalization(equation1: Equation, equation2: Equation, variable: str, logger: Logger) -> None:
    top_section = logger.log_method_header("igualación", variable, equation1, equation2)

    equation1 = deepcopy(equation1)
    equation2 = deepcopy(equation2)

    logger.info("1. Aislar %s en Ec1:\n", variable)
    equation1 = equation1.isolate_variable(variable)
    logger.log_result(f"{variable} = {equation1.get_right()}")
    equation1_last_step = deepcopy(equation1)

    logger.info("2. Aislar %s en Ec2:\n", variable)
    equation2 = equation2.isolate_variable(variable)
    logger.log_result(f"{variable} = {equation2.get_right()}")

    logger.info("3. Igualar ambas ecuaciones:\n")
    equation3 = Equation(equation1.get_right(), equation2.get_right(), logger)
    logger.info("  Igualar ambas ecuaciones: %s\n\n", equation3)

    other_variable = "y" if variable == "x" else "x"
    logger.info("4. Aislar %s en esta nueva ecuación:\n", other_variable)
    equation3 = equation3.isolate_variable(other_variable)
    solution1 = deepcopy(equation3.get_right())
    logger.log_result(f"{other_variable} = {solution1}")

    logger.info("5. Sustituir %s en Ec1 aislada en el paso 1:\n", other_variable)
    equation1_last_step.substitute(other_variable, solution1)
    logger.info("%s\n", equation1_last_step)
    logger.info("  Simplificar %s: ", equation1_last_step)
    equation1_last_step.simplify()
    logger.info("%s\n", equation1_last_step)
    solution2 = deepcopy(equation1_last_step.get_right())
    logger.log_result(f"{variable} = {solution2}")

    logger.log_solution(variable, solution2, other_variable, solution1)
    logger.exit_section(top_section)
