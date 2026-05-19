from copy import deepcopy
from fractions import Fraction
from functools import lru_cache
from importlib import import_module
from typing import TYPE_CHECKING, cast

from pylatex.utils import NoEscape

from src.logger.logger import Logger
from src.utils.evaluation import eval_with_fractions

if TYPE_CHECKING:
    from src.components.expression import Expression


@lru_cache(maxsize=1)
def _expression_class() -> type["Expression"]:
    module = import_module("src.components.expression")
    return module.Expression


class Term:
    def __init__(self, term_str: str) -> None:
        self.variable: str = ""
        if "x" in term_str and "y" in term_str:
            msg = f"Term '{term_str}' musn't have more than one variable"
            raise ValueError(msg)
        for var in ["x", "y"]:
            if var in term_str:
                self.variable += var
                term_str = term_str.replace(var, "")
                break

        normalized_term = term_str or "1"
        if normalized_term == "+":
            normalized_term = "1"
        elif normalized_term == "-":
            normalized_term = "-1"
        self.coefficient = eval_with_fractions(normalized_term)

    def get_coefficient(self) -> Fraction:
        return self.coefficient

    def get_variable(self) -> str:
        return self.variable

    def get_sign(self) -> str:
        return "-" if self.coefficient < 0 else "+"

    def flip_sign(self) -> None:
        self.coefficient *= -1

    def get_variable_str(self) -> str:
        return self.variable

    def multiply_by_number(self, number: str) -> None:
        self.coefficient *= eval_with_fractions(number)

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
            term.multiply_by_number(str(self.get_coefficient()))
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

    def copy(self) -> "Term":
        return deepcopy(self)

    def __str__(self, no_sign: bool = False, no_variable: bool = False) -> str:  # noqa: FBT001, FBT002
        coefficient = str(abs(self.coefficient))
        variable = ""
        if not no_variable and self.variable != "":
            variable = self.variable
            coefficient = str(coefficient) if abs(self.coefficient) != 1 else ""
        if not no_sign:
            coefficient = self.get_sign() + coefficient
        if int(self.coefficient) != self.coefficient and self.variable and not no_variable:
            coefficient = f"({coefficient})"
        return coefficient + variable

    def __add__(self, other: "Term | Expression") -> "Term | Expression":
        expression_cls = _expression_class()
        if isinstance(other, Term):
            same_kind = True
            if self.variable is not None:
                if other.variable is not None and self.variable != other.variable:
                    same_kind = False
                if other.variable is None:
                    same_kind = False
            elif other.variable is not None:
                same_kind = False
            if not same_kind:
                return expression_cls.from_list([self, other])
            number = eval_with_fractions(str(self.coefficient) + "+" + str(other.coefficient))
            return Term(str(number) + self.get_variable_str())

        if isinstance(other, expression_cls):
            other_copy = deepcopy(other)
            other_copy.append_term(self)
            return other_copy

        return NotImplemented

    def __radd__(self, other: "Expression") -> "Term | Expression":
        return self.__add__(other)

    def __sub__(self, other: "Term | Expression") -> "Term | Expression":
        expression_cls = _expression_class()
        if isinstance(other, Term):
            same_kind = True
            if self.variable is not None:
                if other.variable is not None and self.variable != other.variable:
                    same_kind = False
                if other.variable is None:
                    same_kind = False
            elif other.variable is not None:
                same_kind = False
            if not same_kind:
                negated_other = other.copy()
                negated_other.flip_sign()
                return expression_cls.from_list([self.copy(), negated_other])
            number = eval_with_fractions(str(self.coefficient) + "-" + str(other.coefficient))
            return Term(str(number) + self.get_variable_str())

        if isinstance(other, expression_cls):
            new_terms = [self.copy()]
            for term in other:
                negated_term = term.copy()
                negated_term.flip_sign()
                new_terms.append(negated_term)
            return expression_cls.from_list(new_terms)

        return NotImplemented

    def __rsub__(self, other: "Expression") -> "Term | Expression":
        expression_cls = _expression_class()
        if isinstance(other, expression_cls):
            other_copy = deepcopy(other)
            negated_self = self.copy()
            negated_self.flip_sign()
            other_copy.append_term(negated_self)
            return other_copy
        return NotImplemented

    def __mul__(self, other: "Term | Expression") -> "Term | Expression":
        expression_cls = _expression_class()
        if isinstance(other, Term):
            if self.variable and other.variable:
                msg = "Can't multiply two terms that have variables, equations have to be linear."
                raise ValueError(msg)
            new_coefficient = self.coefficient * other.coefficient
            variable = self.variable + other.variable
            return Term(str(new_coefficient) + variable)

        if isinstance(other, expression_cls):
            new_terms = cast("list[Term]", [self * term for term in other.get_terms()])
            return expression_cls.from_list(new_terms)

        return NotImplemented

    def __rmul__(self, other: "Expression") -> "Term | Expression":
        return self.__mul__(other)

    def __truediv__(self, other: "Term") -> "Term":
        if isinstance(other, Term):
            if other.variable:
                msg = "Can't divide with a term that have variables, equations have to be linear."
                raise ValueError(msg)
            new_coefficient = self.coefficient / other.coefficient
            return Term(str(new_coefficient) + self.variable)
        return NotImplemented

    def __rtruediv__(self, other: "Expression") -> "Expression":
        expression_cls = _expression_class()
        if isinstance(other, expression_cls):
            return expression_cls.from_list([term / self for term in other])
        return NotImplemented

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Term):
            return False
        if self.variable != other.variable:
            return False
        return self.get_coefficient() == other.get_coefficient()

    def __hash__(self) -> int:
        return hash((self.get_coefficient(), self.variable))
