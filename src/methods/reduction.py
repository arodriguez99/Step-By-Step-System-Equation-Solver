import math
from copy import deepcopy
from fractions import Fraction

from pylatex.utils import NoEscape

from src.components.equation import Equation
from src.logger.logger import Logger
from src.utils.evaluation import eval_with_fractions


def reduction(  # noqa: PLR0915
    equation1: Equation, equation2: Equation, variable: str, logger: Logger
) -> tuple[Fraction, Fraction]:
    equation1 = deepcopy(equation1)
    equation2 = deepcopy(equation2)

    section_name = logger.t.reduction_title.format(variable=variable)
    top_section = logger.log_header(section_name, equation1, equation2)
    with logger.section(logger.t.move_to_same_side.format(variable=variable), 2):
        terms_variable1 = equation1.get_terms_variable(variable)
        terms_variable2 = equation2.get_terms_variable(variable)
        if not len(terms_variable1) or not len(terms_variable2):
            msg = f"Variable {variable} must exist in both equations"
            raise ValueError(msg)
        terms_variable1 = [term for term, left in terms_variable1 if not left]
        terms_variable2 = [term for term, left in terms_variable2 if not left]
        if terms_variable1:
            logger.info(logger.t.in_eq1, first_of_row=True)
        for term in terms_variable1:
            equation1.send_left(term)
        if terms_variable2:
            logger.info(logger.t.in_eq2, first_of_row=True)
        for term in terms_variable2:
            equation2.send_left(term)
        equation1.simplify()
        equation2.simplify()
        term_variable1 = equation1.get_terms_variable(variable)[0][0]
        term_variable2 = equation2.get_terms_variable(variable)[0][0]
        logger.log_result([NoEscape(logger.t.eq1_label), equation1])
        logger.log_result([NoEscape(logger.t.eq2_label), equation2])
        equation1_last_step = deepcopy(equation1)

    with logger.section(logger.t.equalize_coefficients.format(variable=variable), 2):
        coeff1 = abs(term_variable1.get_coefficient())
        coeff2 = abs(term_variable2.get_coefficient())
        both_integers = int(coeff1) == coeff1 and int(coeff2) == coeff2
        if both_integers:
            value = math.lcm(int(coeff1), int(coeff2))
            multiplier1, multiplier2 = value / coeff1, value / coeff2
            logger.info(logger.t.if_integers, first_of_row=True)
            logger.enter_itemize()
            logger.add_item(
                logger.t.lcm_of,
                coeff1,
                coeff2,
                value,
            )
            logger.add_item(logger.t.calculate_multipliers)
            logger.enter_itemize()
            logger.add_item(
                logger.t.multiplier_eq1_lcm,
                value,
                coeff1,
                multiplier1,
            )
            logger.add_item(
                logger.t.multiplier_eq2_lcm,
                value,
                coeff2,
                multiplier2,
            )
            logger.exit_itemize()
            logger.exit_itemize()
        else:
            logger.info(
                logger.t.if_fraction,
                first_of_row=True,
            )
            logger.enter_itemize()
            logger.add_item(logger.t.multipliers_other_coeff)
            multiplier1, multiplier2 = coeff2, coeff1
            logger.enter_itemize()
            logger.add_item(logger.t.multiplier_eq1_coeff, multiplier1)
            logger.add_item(logger.t.multiplier_eq2_coeff, multiplier2)
            logger.exit_itemize()
            logger.exit_itemize()

    with logger.section(logger.t.multiply_by_multiplier, 2):
        equation1_pre_multiplier, equation2_pre_multiplier = (
            deepcopy(equation1),
            deepcopy(equation2),
        )
        equation1.multiply_by_number(str(multiplier1))
        logger.info(logger.t.equation1_nl, first_of_row=True)
        logger.log_result(
            [
                multiplier1,
                NoEscape(r"\cdot"),
                "(",
                equation1_pre_multiplier,
                ")",
                NoEscape(r"\Rightarrow"),
                equation1,
            ]
        )
        equation2.multiply_by_number(str(multiplier2))
        logger.info(logger.t.equation2_nl, first_of_row=True)
        logger.log_result(
            [
                multiplier2,
                NoEscape(r"\cdot"),
                "(",
                equation2_pre_multiplier,
                ")",
                NoEscape(r"\Rightarrow"),
                equation2,
            ]
        )

    with logger.section(logger.t.reduce_to_one, 2):
        is_addition = term_variable1.get_sign() != term_variable2.get_sign()
        sign_text = logger.t.different_signs if is_addition else logger.t.same_sign
        operation_text = logger.t.will_be_added if is_addition else logger.t.will_be_subtracted
        logger.info(
            logger.t.coefficients_have,
            sign_text,
            term_variable1,
            term_variable2,
            operation_text,
            first_of_row=True,
        )
        if not is_addition:
            equation2.multiply_by_number("-1")
        new_left = equation1.left + equation2.left
        new_right = equation1.right + equation2.right
        equation3 = Equation(new_left, new_right, logger)
        logger.log_result(equation3)
        equation3.simplify()
        logger.info(
            logger.t.simplify_eliminate,
            variable,
            first_of_row=True,
        )
        logger.log_result(equation3)

    other_variable = "y" if variable == "x" else "x"
    with logger.section(logger.t.isolate_other_new_eq.format(other=other_variable), 2):
        equation3 = equation3.isolate_variable(other_variable)
        solution1 = deepcopy(equation3.get_right())
        logger.log_result(f"{other_variable} = {solution1}")

    with logger.section(
        logger.t.sub_other_in_eq1.format(other=other_variable, eq=equation1_last_step), 2
    ):
        equation1_last_step.substitute(other_variable, solution1, logger)
        logger.log_result(equation1_last_step)
        if equation1_last_step.simplify():
            logger.info(logger.t.simplify_equation)
            logger.log_result(equation1_last_step)

    with logger.section(logger.t.isolate_var_eqn.format(variable=variable, n=1), 2):
        equation1_last_step = equation1_last_step.isolate_variable(variable)
        solution2 = deepcopy(equation1_last_step.get_right())
        logger.log_result(f"{variable} = {solution2}")

    with logger.section(logger.t.reduction_solution, 2):
        logger.log_solution(variable, solution2, other_variable, solution1)
    logger.exit_section(top_section)
    variable_solution = eval_with_fractions(solution2)
    other_variable_solution = eval_with_fractions(solution1)
    if variable == "x":
        return variable_solution, other_variable_solution
    return other_variable_solution, variable_solution
