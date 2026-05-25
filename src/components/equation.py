from copy import deepcopy
from functools import partial

from src.components.expression import Expression
from src.components.term import Term
from src.logger.logger import Logger
from src.utils.exceptions import InfiniteSolutionsError, NoSolutionsError


class Equation:
    def __init__(self, left: Expression, right: Expression, logger: Logger) -> None:
        self.left = left
        self.right = right
        self.logger = logger

    @classmethod
    def parse_equation(
        cls,
        equation_str: str,
        logger: Logger,
        *,
        log_parsing: bool = True,
    ) -> "Equation":
        left, right = equation_str.replace(" ", "").split("=")
        if log_parsing:
            logger.enter_itemize()
        left = Expression(left, logger if log_parsing else None)
        right = Expression(right, logger if log_parsing else None)
        if log_parsing:
            logger.exit_itemize()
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
        return self.left == self.right

    def check_no_solution(self) -> bool:
        if self.left.have_variable_terms() or self.right.have_variable_terms():
            return False
        return not self.is_both_sides_equal()

    def _check_special_cases(self) -> None:
        if self.is_both_sides_equal():
            raise InfiniteSolutionsError(self)
        if self.check_no_solution():
            raise NoSolutionsError(self)

    def isolate_variable(self, variable_name: str) -> "Equation":
        left_copy, right_copy = deepcopy(self.left), deepcopy(self.right)

        def _condition(t: Term, *, inversed: bool = False) -> bool:
            return inversed != (t.get_variable() != variable_name)

        left_terms = left_copy.get_conditioned_terms(_condition)
        for term in left_terms:
            self.send_right(term)
        right_terms = right_copy.get_conditioned_terms(partial(_condition, inversed=True))
        for term in right_terms:
            self.send_left(term)
        simplified_left = self.left.simplify()
        if simplified_left:
            self.logger.info(self.logger.t.simplify_left, first_of_row=True)
            self.logger.show_math(self)
        simplified_right = self.right.simplify()
        if simplified_right:
            self.logger.info(self.logger.t.simplify_right, first_of_row=True)
            self.logger.show_math(self)
        self._check_special_cases()
        if len(self.left) != 1:
            msg = f"Something wrong happened during isolation of {variable_name}"
            raise ValueError(msg)
        coefficient = self.left[0].get_coefficient()
        if coefficient not in {0, 1}:
            multiplier = "(1)/(" + str(coefficient) + ")"
            self.right.multiply_by_number(multiplier)
            self.left[0].delete_coefficient()
            self.logger.info(self.logger.t.divide_right_by, first_of_row=True)
            self.logger.show_math(coefficient, end_text="")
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
        self.logger.info(self.logger.t.move, first_of_row=True)
        self.logger.show_math(term_before_flip, end_text=" ")
        direction_text = (
            self.logger.t.direction_right if direction_right else self.logger.t.direction_left
        )
        self.logger.info(self.logger.t.to_dir_change_sign, direction_text)
        self.logger.show_math(self)

    def substitute(
        self, variable: str, expression: Expression, logger: Logger | None = None
    ) -> None:
        self.left.substitute(variable, deepcopy(expression), logger)
        self.right.substitute(variable, deepcopy(expression), logger)

    def simplify(self, check_solutions: bool = True) -> bool:  # noqa: FBT001, FBT002
        left_simplified = self.left.simplify()
        right_simplified = self.right.simplify()
        if check_solutions:
            self._check_special_cases()
        return left_simplified or right_simplified

    def multiply_by_number(self, number: str) -> None:
        self.left.multiply_by_number(number)
        self.right.multiply_by_number(number)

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
