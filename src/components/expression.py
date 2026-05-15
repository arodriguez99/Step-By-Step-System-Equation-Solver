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
                    self.terms.append(Term(terms_str[0]))
                for t in terms_str[1:]:
                    self.terms.append(Term("-" + t))
            else:
                self.terms.append(Term(term_str))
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

    def get_terms(self) -> list[Term]:
        return self.terms

    def get_conditioned_terms(self, condition: Callable) -> list[Term]:
        return [term for term in self.terms if condition(term)]

    def have_variable_terms(self) -> bool:
        return any(term.get_variable() != "" for term in self.terms)

    def multiply_by_number(self, number: str) -> None:
        for term in self.terms:
            term.multiply_by_number(number)

    def simplify(self) -> bool:
        grouped_terms: dict[str, Term] = {
            "x": Term("0x"),
            "y": Term("0y"),
            "": Term("0"),
        }
        for term in self.terms:
            variable = term.get_variable()
            grouped_terms[variable] += term
        new_terms = [grouped_terms["x"], grouped_terms["y"], grouped_terms[""]]
        new_terms = [term for term in new_terms if term.get_coefficient() != 0]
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

    def __add__(self, other: "Term | Expression") -> "Expression":
        other_terms = []
        if isinstance(other, Term):
            other_terms = [other]
        if isinstance(other, Expression):
            other_terms = other.terms
        else:
            return NotImplemented
        return Expression.from_list(self.terms + other_terms)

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
