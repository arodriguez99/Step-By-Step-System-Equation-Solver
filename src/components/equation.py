from copy import deepcopy

from src.components.expression import Expression
from src.components.term import Term
from src.logger.logger import Logger


class Equation:
    def __init__(self, left: Expression, right: Expression, logger: Logger) -> None:
        self.left = left
        self.right = right
        self.logger = logger

    @classmethod
    def parse_equation(cls, equation_str: str, logger: Logger) -> "Equation":
        left, right = equation_str.replace(" ", "").split("=")
        left, right = Expression(left), Expression(right)
        return cls(left, right, logger)

    def get_terms_variable(self, variable_name: str) -> list[tuple[Term, bool]]:
        terms = [(term, True) for term in self.left if term.get_variable() == variable_name]
        terms.extend((term, False) for term in self.right if term.get_variable() == variable_name)
        return terms

    def get_right(self) -> Expression:
        return self.right

    def get_left(self) -> Expression:
        return self.left

    def is_both_sides_equal(self) -> bool:
        self.left.simplify()
        self.right.simplify()
        return self.left == self.right

    def isolate_variable(self, variable_name: str) -> "Equation":
        left_copy = deepcopy(self.left)
        right_copy = deepcopy(self.right)
        for term in left_copy:
            if term.get_variable() != variable_name:
                self.send_right(term)
        for term in right_copy:
            if term.get_variable() == variable_name:
                self.send_left(term)
        simplified_left = self.left.simplify()
        if simplified_left:
            self.logger.info("Simplificar lado izquierdo: ", first_of_row=True)
            self.logger.show_math(self)
        simplified_right = self.right.simplify()
        if simplified_right:
            self.logger.info("Simplificar lado derecho: ", first_of_row=True)
            self.logger.show_math(self)
        if len(self.left) != 1:
            msg = f"Something wrong happened during isolation of {variable_name}"
            raise ValueError(msg)
        isolated_term = self.left[0]
        coefficient = isolated_term.get_coefficient()
        sign = isolated_term.get_sign()
        if coefficient != 0 and (coefficient != 1 or sign == "-"):
            self.right.multiply_by_number("(1)/(" + str(coefficient) + ")", sign)
            self.left[0].delete_coefficient()
            self.logger.info("Dividir lado derecho entre ", first_of_row=True)
            self.logger.show_math((sign if sign == "-" else "") + str(coefficient), end_text="")
            self.logger.info(": ")
            self.logger.show_math(self)
        return self

    def send_left(self, term: Term) -> None:
        self._send_other_side(term, direction_right=False)

    def send_right(self, term: Term) -> None:
        self._send_other_side(term, direction_right=True)

    def _send_other_side(self, term: Term, *, direction_right: bool = True) -> None:
        term_before_flip = term.__str__(no_sign=True) if term.get_sign() == "+" else str(term)
        if direction_right:
            self.left.remove_term(term)
            term.flip_sign()
            self.right.append_term(term)
        else:
            self.right.remove_term(term)
            term.flip_sign()
            self.left.append_term(term)
        self.logger.info("Mover ", first_of_row=True)
        self.logger.show_math(term_before_flip, end_text=" ")
        direction_text = "derecha" if direction_right else "izquierda"
        self.logger.info("a la %s (cambiar signo): ", direction_text)
        self.logger.show_math(self)

    def substitute(
        self, variable: str, expression: Expression, logger: Logger | None = None
    ) -> None:
        self.left.substitute(variable, deepcopy(expression), logger)
        self.right.substitute(variable, deepcopy(expression), logger)

    def simplify(self) -> bool:
        return self.left.simplify() or self.right.simplify()

    def multiply_by_number(self, number: str, sign: str) -> None:
        self.left.multiply_by_number(number, sign)
        self.right.multiply_by_number(number, sign)

    def copy(self) -> "Equation":
        return deepcopy(self)

    def __deepcopy__(self, memo: dict[int, object]) -> "Equation":
        left_copy = deepcopy(self.left, memo)
        right_copy = deepcopy(self.right, memo)
        copied = type(self)(left_copy, right_copy, self.logger)
        memo[id(self)] = copied
        return copied

    def __str__(self) -> str:
        return str(self.left) + " = " + str(self.right)
