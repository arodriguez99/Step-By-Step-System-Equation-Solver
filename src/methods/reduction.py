import logging
import math
from copy import deepcopy

from src.components.equation import Equation
from src.logger.logger import Logger

logger = logging.getLogger(__name__)


def reduction(equation1: Equation, equation2: Equation, variable: str, logger: Logger) -> None:  # noqa: PLR0915
    top_section = logger.log_method_header("reducción", variable, equation1, equation2)

    equation1 = deepcopy(equation1)
    equation2 = deepcopy(equation2)

    logger.info("1. Llevar la %s al mismo lado y simplificar las dos ecuaciones:\n", variable)
    term_variable1, left1 = equation1.get_term_variable(variable)
    term_variable2, left2 = equation2.get_term_variable(variable)
    if term_variable1 is None or term_variable2 is None:
        msg = f"Variable {variable} must exist in both equations"
        raise ValueError(msg)
    if left1 != left2:
        logger.info("  En equación %s:\n", 2 if left1 else 1)
        if left1:
            equation2.send_left(term_variable2)
        else:
            equation1.send_left(term_variable1)
    equation1.simplify()
    equation2.simplify()
    logger.info("  Ec1: %s\n", equation1)
    logger.info("  Ec2: %s\n\n", equation2)
    equation1_last_step = deepcopy(equation1)

    logger.info(
        "2. Buscar mínimo común múltiplo para igualar el coeficiente de %s (no fracciones!):\n",
        variable,
    )

    coeff1 = term_variable1.get_coefficient()
    coeff2 = term_variable2.get_coefficient()
    value = math.lcm(int(coeff1), int(coeff2))
    logger.info("  El mínimo común múltiplo (m.c.m) de %s y %s és %s\n", coeff1, coeff2, value)
    logger.info("  Calcular multiplicadores para cada ecuación (mcm/coeficiente):\n")
    logger.info(
        "    Ec1: m.c.m / coeficient = %s / %s = %s\n",
        value,
        coeff1,
        value // coeff1,
    )
    logger.info(
        "    Ec2: m.c.m / coeficient = %s / %s = %s\n\n",
        value,
        coeff2,
        value // coeff2,
    )

    logger.info("3. Multiplicar cada ecuación por su multiplicador:\n")
    equation1.left.multiply_by_number(str(value // coeff1), "+")
    equation1.right.multiply_by_number(str(value // coeff1), "+")
    logger.info("  Ec1: %s\n", equation1)
    equation2.left.multiply_by_number(str(value // coeff2), "+")
    equation2.right.multiply_by_number(str(value // coeff2), "+")
    logger.info("  Ec2: %s\n\n", equation2)

    logger.info(
        "4. Sumar o restar una ecuación de la otra para eliminar el término de la variable %s:\n",
        variable,
    )
    add = term_variable1.get_sign() != term_variable2.get_sign()
    if add:
        logger.info(
            "  En este caso, como los coeficientes tienen signos diferentes %s y %s, "
            "se sumarán las ecuaciones:\n",
            term_variable1,
            term_variable2,
        )
    else:
        logger.info(
            "  En este caso, como los coeficientes tienen el mismo signo %s y %s, "
            "se restarán las ecuaciones:\n",
            term_variable1,
            term_variable2,
        )
        equation2.left.multiply_by_number("1", "-")
        equation2.right.multiply_by_number("1", "-")
    new_left = equation1.left + equation2.left
    new_right = equation1.right + equation2.right
    equation3 = Equation(new_left, new_right, logger)
    logger.info("     %s\n", equation3)
    equation3.simplify()
    logger.info(
        "  Simplificar la nueva equación para eleminar la variable %s: %s\n\n",
        variable,
        equation3,
    )

    other_variable = "y" if variable == "x" else "x"
    logger.info("5. Aislar %s en esta nueva ecuación:\n", other_variable)
    equation3 = equation3.isolate_variable(other_variable)
    solution1 = deepcopy(equation3.get_right())
    logger.log_result(f"{other_variable} = {solution1}")

    logger.info("6. Sustituir %s en la Ec1 (%s):\n", other_variable, equation1_last_step)
    equation1_last_step.substitute(other_variable, solution1)
    logger.info("%s\n", equation1_last_step)
    logger.info("  Simplificar Ec1:")
    equation1_last_step.simplify()
    logger.info("%s\n\n", equation1_last_step)

    logger.info("7. Aislar %s en Ec1:\n", variable)
    equation1_last_step = equation1_last_step.isolate_variable(variable)
    solution2 = deepcopy(equation1_last_step.get_right())
    logger.log_result(f"{variable} = {solution2}")

    logger.log_solution(variable, solution2, other_variable, solution1)
    logger.exit_section(top_section)
