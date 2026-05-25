from functools import lru_cache
from importlib import import_module
from typing import TYPE_CHECKING

from src.components.term import Term
from src.logger.logger import Logger

if TYPE_CHECKING:
    from src.components.expression import Expression


@lru_cache(maxsize=1)
def _expression_class() -> type["Expression"]:
    module = import_module("src.components.expression")
    return module.Expression


# Extracted from https://www.geeksforgeeks.org/dsa/convert-infix-expression-to-postfix-expression/
def infix_to_postfix(expression_str: str) -> list[str]:  # noqa: C901
    stack = []
    result = []
    expect_operand = True  # True at start, after binary operators, and after '('
    current_operand = ""

    def flush_operand() -> None:
        nonlocal current_operand
        if current_operand:
            result.append(current_operand)
            current_operand = ""

    for c in expression_str:
        # If operand character, accumulate into buffer
        if ("a" <= c <= "z") or ("A" <= c <= "Z") or ("0" <= c <= "9"):
            current_operand += c
            expect_operand = False

        # If '(', push to stack
        elif c == "(":
            flush_operand()
            stack.append("(")
            expect_operand = True

        # If ')', pop until '('
        elif c == ")":
            flush_operand()
            while stack and stack[-1] != "(":
                result.append(stack.pop())
            stack.pop()
            expect_operand = False

        # If unary minus (minus when an operand is expected, e.g. *-6 or /-1)
        elif c == "-" and expect_operand:
            current_operand += "-"

        # If binary operator
        else:
            flush_operand()
            while (
                stack
                and stack[-1] != "("
                and (
                    prececende(stack[-1]) > prececende(c)
                    or (prececende(stack[-1]) == prececende(c))
                )
            ):
                result.append(stack.pop())
            stack.append(c)
            expect_operand = True

    flush_operand()

    # Pop remaining operators
    while stack:
        result.append(stack.pop())

    return result


def prececende(operation: str) -> int:
    if operation in {"/", "*"}:
        return 2
    if operation in {"+", "-"}:
        return 1
    return -1


def parse_expression(expression_str: str, logger: Logger | None) -> list[Term]:  # noqa: C901, PLR0912
    postfix_expression = infix_to_postfix(expression_str)
    terms_list = []
    for term_str in postfix_expression:
        if term_str in ["+", "-", "*", "/"]:
            last_term = terms_list.pop()
            second_last_term = terms_list.pop()
        match term_str:
            case "+":
                term_to_append = second_last_term + last_term
            case "-":
                term_to_append = second_last_term - last_term
            case "*":
                term_to_append = second_last_term * last_term
            case "/":
                term_to_append = second_last_term / last_term
            case _:
                term_to_append = Term(term_str)
        terms_list.append(term_to_append)
        if logger is not None and term_str in ["+", "-", "*", "/"]:
            if isinstance(last_term, Term):
                last_term_str = last_term.__str__(no_sign=last_term.get_sign() == "+")
            else:
                last_term_str = last_term
            if isinstance(second_last_term, Term):
                second_last_term_str = second_last_term.__str__(
                    no_sign=second_last_term.get_sign() == "+"
                )
            else:
                second_last_term_str = second_last_term
            _op_map = {
                "+": logger.t.op_add,
                "-": logger.t.op_subtract,
                "*": logger.t.op_multiply,
                "/": logger.t.op_divide,
            }
            op, conj = _op_map[term_str]
            if isinstance(term_to_append, Term):
                term_to_append_str = term_to_append.__str__(
                    no_sign=term_to_append.get_sign() == "+"
                )
            else:
                term_to_append_str = str(term_to_append)
            logger.add_item(
                f"{op.capitalize()} {second_last_term_str} {conj} "
                f"{last_term_str} = {term_to_append_str}"
            )
    if len(terms_list) != 1:
        msg = f"Something went wrong while parsing the expression: {expression_str}"
        raise ValueError(msg)
    unique_element = terms_list.pop()
    expression_cls = _expression_class()
    return (
        unique_element.get_terms()
        if isinstance(unique_element, expression_cls)
        else [unique_element]
    )
