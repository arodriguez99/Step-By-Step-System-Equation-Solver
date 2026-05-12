from collections.abc import Callable, Iterator
from copy import deepcopy

from src.components.term import Term
from src.logger.logger import Logger


class Expression:
    def __init__(self, expression_str: str) -> None:
        self.expression_str = expression_str
        self.terms: list[Term]
        if not self.expression_str:
            self.terms = []
            return
        self.terms = []
        for term_str in self.expression_str.split("+"):
            if "-" in term_str:
                terms_str = term_str.split("-")
                if terms_str[0]:
                    self.terms.append(Term(terms_str[0], positive=True))
                for t in terms_str[1:]:
                    self.terms.append(Term(t, positive=False))
            else:
                self.terms.append(Term(term_str, positive=True))
        self.simplify()

    @classmethod
    def from_list(cls, terms: list[Term]) -> "Expression":
        instance = cls("")
        instance.terms = terms
        return instance

    def __iter__(self) -> Iterator[Term]:
        return iter(self.terms)

    def append_term(self, term: Term) -> None:
        self.terms.append(term)

    def remove_term(self, term: Term) -> None:
        self.terms.remove(term)

    def add_terms(self, terms: list[Term]) -> None:
        self.terms.extend(terms)

    def get_conditioned_terms(self, condition: Callable) -> list[Term]:
        return [term for term in self.terms if condition(term)]

    def have_variable_terms(self) -> bool:
        return any(term.get_variable() is not None for term in self.terms)

    def multiply_by_number(self, number: str, sign: str) -> None:
        for term in self.terms:
            term.multiply_by_number(number, sign)

    def simplify(self) -> bool:
        number_term = Term("0", positive=True)
        variable1_term = Term("0x", positive=True)
        variable2_term = Term("0y", positive=True)
        for term in self.terms:
            variable = term.get_variable()
            if variable is None:
                number_term += term
            elif variable == "x":
                variable1_term += term
            else:
                variable2_term += term
        new_terms = []
        if variable1_term.coefficient != 0:
            new_terms.append(variable1_term)
        if variable2_term.coefficient != 0:
            new_terms.append(variable2_term)
        if number_term.coefficient != 0:
            new_terms.append(number_term)
        if self.terms == new_terms:
            return False
        self.terms = new_terms
        return True

    def substitute(self, variable: str, expression: "Expression", logger: Logger | None) -> None:
        copied_expression = deepcopy(self)
        for term in copied_expression:
            if term.get_variable() == variable:
                self.remove_term(term)
                self.add_terms(term.substitute_by_expression(expression, logger))

    def copy(self) -> "Expression":
        return deepcopy(self)

    def __add__(self, other: "Expression") -> "Expression":
        return Expression.from_list(self.terms + other.terms)

    def __str__(self) -> str:
        if len(self.terms):
            if len(self.terms) == 1:
                term = self.terms[0]
                return term.__str__(no_sign=term.get_sign() == "+")
            terms_str = []
            for idx, term in enumerate(self.terms):
                extra_space = " " if idx else ""
                if idx or term.get_sign() != "+":
                    terms_str.append(extra_space + term.get_sign() + extra_space)
                terms_str.append(term.__str__(no_sign=True))
            return "".join(terms_str)
        return "0"

    def __len__(self) -> int:
        return len(self.terms)

    def __getitem__(self, index: int) -> Term:
        return self.terms[index]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Expression):
            return False
        return self.terms == other.terms

    def __hash__(self) -> int:
        return hash(self.terms)
