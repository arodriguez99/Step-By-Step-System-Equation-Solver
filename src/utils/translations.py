"""Translations for all user-visible text output (Spanish and English)."""

from dataclasses import dataclass
from typing import Literal

Lang = Literal["es", "en"]


@dataclass(frozen=True)
class Translations:
    # --- main.py ---
    header_process: str
    hint_normalize: str

    # --- checker.py ---
    check_header: str
    sub_x: str  # format: {expr}
    sub_y: str  # format: {expr}
    simplify_all_exprs: str
    verify_equations: str
    word_equal: str
    word_different: str
    both_sides_msg: str  # %s

    # --- shared: isolate / substitute / isolate-new-eq ---
    isolate_var_eqn: str  # format: {variable} {n}
    sub_var_eqn: str  # format: {variable} {n}
    isolate_other_eqn: str  # format: {other} {n}
    isolate_other_new_eq: str  # format: {other}
    sub_other_eqn_isolated: str  # format: {other} {n} {ref}
    sub_other_eq1_isolated: str  # format: {other} {ref}  (equalization-specific)
    simplify_equation_open: str
    simplify_equation: str

    # --- equalization.py ---
    equalization_title: str  # format: {variable}
    equalize_both: str
    equalization_solution: str

    # --- reduction.py ---
    reduction_title: str  # format: {variable}
    move_to_same_side: str  # format: {variable}
    in_eq1: str
    in_eq2: str
    eq1_label: str
    eq2_label: str
    equalize_coefficients: str  # format: {variable}
    if_integers: str
    lcm_of: str  # %s %s %s
    calculate_multipliers: str
    multiplier_eq1_lcm: str  # %s %s %s
    multiplier_eq2_lcm: str  # %s %s %s
    if_fraction: str
    multipliers_other_coeff: str
    multiplier_eq1_coeff: str  # %s
    multiplier_eq2_coeff: str  # %s
    multiply_by_multiplier: str
    equation1_nl: str
    equation2_nl: str
    reduce_to_one: str
    coefficients_have: str  # %s %s %s %s
    different_signs: str
    same_sign: str
    will_be_added: str
    will_be_subtracted: str
    simplify_eliminate: str  # %s
    sub_other_in_eq1: str  # format: {other} {eq}
    reduction_solution: str

    # --- substitution.py ---
    substitution_title: str  # format: {variable}
    simplify_right_side: str
    substitution_solution: str

    # --- cmd_logger.py ---
    eq1_log_fmt: str  # %s
    eq2_log_fmt: str  # %s
    no_solutions_title: str
    no_solutions_desc1: str
    no_solutions_desc2: str
    inf_solutions_title: str
    inf_solutions_desc1: str
    inf_solutions_desc2: str

    # --- latex_logger.py ---
    document_title: str
    eq1_latex: str
    eq2_latex: str

    # --- components/parser.py ---
    op_add: tuple[str, str]  # (verb, conjunction): e.g. ("sumar", "más")
    op_subtract: tuple[str, str]
    op_multiply: tuple[str, str]
    op_divide: tuple[str, str]

    # --- components/equation.py ---
    simplify_left: str
    simplify_right: str
    divide_right_by: str
    move: str
    to_dir_change_sign: str  # %s = direction
    direction_right: str
    direction_left: str

    # --- components/term.py ---
    substituting: str  # %s = variable
    in_the_term: str
    multiply_a_by_b: str  # %s %s %s
    result_is: str  # %s


SPANISH = Translations(
    # main.py
    header_process="Procesamiento de las expresiones algebraicas",
    hint_normalize="\nSimplificar y normalizar los paréntesis y "
    "operaciones de cada lado de las ecuaciones:",
    # checker.py
    check_header="Comprobación de las soluciones",
    sub_x="Sustituir x por {expr}:",
    sub_y="Sustituir y por {expr}:",
    simplify_all_exprs="Simplificar todas las expresiones:",
    verify_equations="Comprobar que se cumplen las equaciones:",
    word_equal="iguales",
    word_different="diferentes",
    both_sides_msg="Ambos lados de las dos equaciones son %s!\n",
    # shared
    isolate_var_eqn="Aislar {variable} en Ec{n}:",
    sub_var_eqn="Sustituir {variable} en Ec{n}:",
    isolate_other_eqn="Aislar {other} en Ec{n}:",
    isolate_other_new_eq="Aislar {other} en esta nueva ecuación:",
    sub_other_eqn_isolated="Sustituir {other} en Ec{n} aislada en el paso {ref}:",
    sub_other_eq1_isolated="Sustituir {other} en Ec1 aislada en paso {ref}:",
    simplify_equation_open="  Simplificar la equación (",
    simplify_equation="Simplificar la equación:",
    # equalization.py
    equalization_title="Método de igualación sobre {variable}",
    equalize_both="Igualar ambas ecuaciones:",
    equalization_solution="Solución de la igualación:",
    # reduction.py
    reduction_title="Método de reducción sobre {variable}",
    move_to_same_side="Llevar la {variable} al mismo lado y simplificar las dos ecuaciones:",
    in_eq1="En equación 1:\n",
    in_eq2="En equación 2:\n",
    eq1_label="Equación 1: ",
    eq2_label="Equación 2: ",
    equalize_coefficients="Igualar los coeficientes de {variable}:",
    if_integers="Si los dos numeros son enteros (no fracciones):",
    lcm_of="El mínimo común múltiplo (m.c.m.) de %s y %s és %s (ignorar el signo)",
    calculate_multipliers="Calcular multiplicadores para cada ecuación (mcm/coeficiente):",
    multiplier_eq1_lcm="Multiplicador de Ec1: m.c.m / coeficiente = %s / %s = %s",
    multiplier_eq2_lcm="Multiplicador de Ec2: m.c.m / coeficiente = %s / %s = %s",
    if_fraction="Si alguno de los dos numeros no es entero (es una fracción):",
    multipliers_other_coeff="Los multiplicadores para cada ecuación "
    "serán el coeficiente de la otra:",
    multiplier_eq1_coeff="Multiplicador de Ec1: coeficiente de Ec2 = %s",
    multiplier_eq2_coeff="Multiplicador de Ec2: coeficiente de Ec1 = %s",
    multiply_by_multiplier="Multiplicar cada ecuación por su multiplicador:",
    equation1_nl="Equación 1:\n",
    equation2_nl="Equación 2:\n",
    reduce_to_one="Reducir las dos equaciones a una:",
    coefficients_have="Como los coeficientes tienen %s %s y %s, se %s las ecuaciones:\n",
    different_signs="signos diferentes",
    same_sign="el mismo signo",
    will_be_added="sumarán",
    will_be_subtracted="restarán",
    simplify_eliminate="Simplificar la nueva equación para eleminar la variable %s:\n",
    sub_other_in_eq1="Sustituir {other} en la Ec1 ({eq}):",
    reduction_solution="Solución de la reducción:",
    # substitution.py
    substitution_title="Método de sustitución sobre {variable}",
    simplify_right_side="Simplificar lado derecho de ",
    substitution_solution="Solución de la substitución:",
    # cmd_logger.py
    eq1_log_fmt="Equación 1.) %s\n",
    eq2_log_fmt="Equación 2.) %s\n",
    no_solutions_title="No hay solución!",
    no_solutions_desc1="Como hemos llegado a un punto donde los dos lados "
    "de la equación son diferentes:",
    no_solutions_desc2="Podemos concluir que el sistema de equaciones no tiene ninguna solución!",
    inf_solutions_title="Hay infinitas soluciones!",
    inf_solutions_desc1="Como hemos llegado a un punto donde los dos lados "
    "de la equación son iguales:",
    inf_solutions_desc2="Podemos concluir que el sistema de equaciones "
    "tiene infinitas soluciones!",
    # latex_logger.py
    document_title="Resolución de sistemas de ecuaciones",
    eq1_latex="Equación 1: ",
    eq2_latex="Equación 2: ",
    # components/parser.py
    op_add=("sumar", "más"),
    op_subtract=("restar", "menos"),
    op_multiply=("multiplicar", "por"),
    op_divide=("dividir", "entre"),
    # components/equation.py
    simplify_left="Simplificar lado izquierdo: ",
    simplify_right="Simplificar lado derecho: ",
    divide_right_by="Dividir lado derecho entre ",
    move="Mover ",
    to_dir_change_sign="a la %s (cambiar signo): ",
    direction_right="derecha",
    direction_left="izquierda",
    # components/term.py
    substituting="Sustituyendo %s por (",
    in_the_term=") en el término ",
    multiply_a_by_b="Multiplicar %s por %s: %s",
    result_is="Resultado = %s",
)

ENGLISH = Translations(
    # main.py
    header_process="Processing of algebraic expressions",
    hint_normalize="\nSimplify and normalize the parentheses and "
    "operations on each side of the equations:",
    # checker.py
    check_header="Verification of solutions",
    sub_x="Substitute x with {expr}:",
    sub_y="Substitute y with {expr}:",
    simplify_all_exprs="Simplify all expressions:",
    verify_equations="Check that the equations are satisfied:",
    word_equal="equal",
    word_different="different",
    both_sides_msg="Both sides of both equations are %s!\n",
    # shared
    isolate_var_eqn="Isolate {variable} in Eq{n}:",
    sub_var_eqn="Substitute {variable} in Eq{n}:",
    isolate_other_eqn="Isolate {other} in Eq{n}:",
    isolate_other_new_eq="Isolate {other} in this new equation:",
    sub_other_eqn_isolated="Substitute {other} in Eq{n} isolated in step {ref}:",
    sub_other_eq1_isolated="Substitute {other} in Eq1 isolated in step {ref}:",
    simplify_equation_open="  Simplify the equation (",
    simplify_equation="Simplify the equation:",
    # equalization.py
    equalization_title="Equalization method on {variable}",
    equalize_both="Equalize both equations:",
    equalization_solution="Equalization solution:",
    # reduction.py
    reduction_title="Reduction method on {variable}",
    move_to_same_side="Move {variable} to the same side and simplify both equations:",
    in_eq1="In equation 1:\n",
    in_eq2="In equation 2:\n",
    eq1_label="Equation 1: ",
    eq2_label="Equation 2: ",
    equalize_coefficients="Equalize the coefficients of {variable}:",
    if_integers="If both numbers are integers (not fractions):",
    lcm_of="The least common multiple (l.c.m.) of %s and %s is %s (ignore the sign)",
    calculate_multipliers="Calculate multipliers for each equation (lcm/coefficient):",
    multiplier_eq1_lcm="Multiplier for Eq1: l.c.m / coefficient = %s / %s = %s",
    multiplier_eq2_lcm="Multiplier for Eq2: l.c.m / coefficient = %s / %s = %s",
    if_fraction="If any of the two numbers is not an integer (is a fraction):",
    multipliers_other_coeff="The multipliers for each equation "
    "will be the coefficient of the other:",
    multiplier_eq1_coeff="Multiplier for Eq1: coefficient of Eq2 = %s",
    multiplier_eq2_coeff="Multiplier for Eq2: coefficient of Eq1 = %s",
    multiply_by_multiplier="Multiply each equation by its multiplier:",
    equation1_nl="Equation 1:\n",
    equation2_nl="Equation 2:\n",
    reduce_to_one="Reduce both equations to one:",
    coefficients_have="As the coefficients have %s %s and %s, the equations will be %s:\n",
    different_signs="different signs",
    same_sign="the same sign",
    will_be_added="added",
    will_be_subtracted="subtracted",
    simplify_eliminate="Simplify the new equation to eliminate the variable %s:\n",
    sub_other_in_eq1="Substitute {other} in Eq1 ({eq}):",
    reduction_solution="Reduction solution:",
    # substitution.py
    substitution_title="Substitution method on {variable}",
    simplify_right_side="Simplify right side of ",
    substitution_solution="Substitution solution:",
    # cmd_logger.py
    eq1_log_fmt="Equation 1.) %s\n",
    eq2_log_fmt="Equation 2.) %s\n",
    no_solutions_title="No solution!",
    no_solutions_desc1="We have reached a point where both sides of the equation are different:",
    no_solutions_desc2="We can conclude that the system of equations has no solution!",
    inf_solutions_title="There are infinite solutions!",
    inf_solutions_desc1="We have reached a point where both sides of the equation are equal:",
    inf_solutions_desc2="We can conclude that the system of equations has infinite solutions!",
    # latex_logger.py
    document_title="Resolution of equation systems",
    eq1_latex="Equation 1: ",
    eq2_latex="Equation 2: ",
    # components/parser.py
    op_add=("add", "plus"),
    op_subtract=("subtract", "minus"),
    op_multiply=("multiply", "by"),
    op_divide=("divide", "by"),
    # components/equation.py
    simplify_left="Simplify left side: ",
    simplify_right="Simplify right side: ",
    divide_right_by="Divide right side by ",
    move="Move ",
    to_dir_change_sign="to the %s (change sign): ",
    direction_right="right",
    direction_left="left",
    # components/term.py
    substituting="Substituting %s with (",
    in_the_term=") in the term ",
    multiply_a_by_b="Multiply %s by %s: %s",
    result_is="Result = %s",
)


def get_translations(lang: Lang) -> Translations:
    """Return the :class:`Translations` instance for the requested language."""
    return SPANISH if lang == "es" else ENGLISH
