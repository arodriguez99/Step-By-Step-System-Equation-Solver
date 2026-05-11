from copy import deepcopy
from fractions import Fraction
from typing import TYPE_CHECKING

from pylatex.utils import NoEscape

from src.logger.logger import Logger
from src.utils.evaluation import eval_with_fractions

if TYPE_CHECKING:
    from src.components.expression import Expression


class Term:
    def __init__(self, positive_term_str: str, *, positive: bool = True) -> None:
        variable: str | None = None
        for index in [0, -1]:
            if not positive_term_str[index].isalpha():
                continue
            variable = positive_term_str[index]
            coefficient = (
                1
                if len(positive_term_str) <= 1
                else (positive_term_str[:-1] if index else positive_term_str[1:])
            )
            break
        else:
            coefficient = positive_term_str
        self.variable = variable
        self.coefficient = eval_with_fractions(coefficient)
        self.sign = "+" if positive else "-"
        if self.coefficient < 0:
            msg = "Term coefficient must be non-negative"
            raise ValueError(msg)

    def get_coefficient(self) -> Fraction:
        return self.coefficient

    def get_sign(self) -> str:
        return self.sign

    def get_variable(self) -> str | None:
        return self.variable

    def get_variable_str(self) -> str:
        return str(self.variable) if self.variable else ""

    def flip_sign(self) -> None:
        self.sign = "+" if self.sign == "-" else "-"

    def multiply_by_number(self, number: str, sign: str) -> None:
        factor = eval_with_fractions(number)
        if factor < 0:
            msg = "Number to be multiplied must be non-negative"
            raise ValueError(msg)
        self.coefficient *= factor
        if sign == "-":
            self.flip_sign()

    def substitute_by_expression(
        self, expression: "Expression", logger: Logger | None
    ) -> list["Term"]:
        self_str_with_var = self.__str__(no_sign=self.get_sign() == "+")
        self_str = self.__str__(no_sign=self.get_sign() == "+", no_variable=True)
        expression_to_modify = deepcopy(expression)
        if logger is not None:
            logger.info("Sustituyendo %s por (", self.variable, first_of_row=True)
            logger.show_math(expression, end_text="")
            logger.info(") en el término ")
            logger.show_math(self_str_with_var, end_text="")
            logger.info(": ")
            logger.show_math(
                [self_str, NoEscape(r"\cdot"), "(", str(expression), ")"], end_text=""
            )
            logger.enter_itemize()
        for term in expression_to_modify:
            old_term = deepcopy(term)
            term.multiply_by_number(str(self.coefficient), self.sign)
            term_str = term.__str__(no_sign=True) if term.get_sign() == "+" else str(term)
            old_term_str = (
                old_term.__str__(no_sign=True) if old_term.get_sign() == "+" else str(old_term)
            )
            if logger is not None:
                logger.add_item("Multiplicar %s por %s: %s", self_str, old_term_str, term_str)
        if logger is not None:
            logger.add_item("Resultado = %s", expression_to_modify)
            logger.exit_itemize()
        return expression_to_modify.terms

    def delete_coefficient(self) -> None:
        self.coefficient = Fraction(1)
        self.sign = "+"

    def copy(self) -> "Term":
        return deepcopy(self)

    def __str__(self, no_sign: bool = False, no_variable: bool = False) -> str:  # noqa: FBT001, FBT002
        coeff = self.coefficient
        if not no_variable and self.variable:
            variable = self.variable
            coeff = self.coefficient if self.coefficient != 1 else ""
        else:
            variable = ""
        sign = "" if no_sign else self.sign
        return sign + str(coeff) + variable

    def __add__(self, other: "Term") -> "Term":
        if self.variable is not None:
            if other.variable is not None and self.variable != other.variable:
                msg = "Cannot add two terms of different variables"
                raise ValueError(msg)
            if other.variable is None:
                msg = "Cannot add two terms if one of them have a variable and the other not"
                raise ValueError(msg)
        elif other.variable is not None:
            msg = "Cannot add two terms if one of them have a variable and the other not"
            raise ValueError(msg)
        number = eval_with_fractions(
            self.sign + str(self.coefficient) + other.sign + str(other.coefficient),
        )
        return Term(str(abs(number)) + self.get_variable_str(), positive=number >= 0)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Term):
            return False
        if self.variable != other.variable:
            return False
        if self.coefficient != other.coefficient:
            return False
        return self.sign == other.sign

    def __hash__(self) -> int:
        return hash(self.sign + str(self.coefficient) + (self.variable or ""))
