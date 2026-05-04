import ast
from collections.abc import Callable
from fractions import Fraction

BinaryOperator = Callable[[Fraction, Fraction], Fraction]
UnaryOperator = Callable[[Fraction], Fraction]
ExpressionInput = str | object


def _pow_fraction(left: Fraction, right: Fraction) -> Fraction:
    if right.denominator != 1:
        msg = "Exponent must be an integer"
        raise TypeError(msg)
    return left ** int(right)


BINARY_OPS: dict[type[ast.operator], BinaryOperator] = {
    ast.Add: lambda left, right: left + right,
    ast.Sub: lambda left, right: left - right,
    ast.Mult: lambda left, right: left * right,
    ast.Div: lambda left, right: left / right,
    ast.Pow: _pow_fraction,
}

UNARY_OPS: dict[type[ast.unaryop], UnaryOperator] = {
    ast.USub: lambda operand: -operand,
    ast.UAdd: lambda operand: operand,
}


def eval_with_fractions(expression: ExpressionInput) -> Fraction:
    def eval_node(node: ast.expr) -> Fraction:
        if isinstance(node, ast.Constant):
            if isinstance(node.value, int):
                return Fraction(node.value)
            if isinstance(node.value, float):
                return Fraction(str(node.value))
            msg = f"Unsupported constant: {node.value}"
            raise TypeError(msg)

        if isinstance(node, ast.BinOp):
            left = eval_node(node.left)
            right = eval_node(node.right)
            operator_fn = BINARY_OPS.get(type(node.op))
            if operator_fn is None:
                msg = f"Unsupported operator: {node.op}"
                raise TypeError(msg)
            return operator_fn(left, right)

        if isinstance(node, ast.UnaryOp):
            operand = eval_node(node.operand)
            operator_fn = UNARY_OPS.get(type(node.op))
            if operator_fn is None:
                msg = f"Unsupported unary operator: {node.op}"
                raise TypeError(msg)
            return operator_fn(operand)

        msg = f"Unsupported expression: {node}"
        raise TypeError(msg)

    tree = ast.parse(str(expression), mode="eval")
    return eval_node(tree.body)
