"""Safe arithmetic. eval() would run any code, so we walk the syntax tree instead."""
import ast
import operator

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}
MAX_BITS = 10_000  # stops inputs like 9**9**9 from freezing the program


def calculate(expression):
    if len(expression) > 200:
        raise ValueError("expression too long")
    try:
        return _evaluate(ast.parse(expression, mode="eval").body)
    except SyntaxError:
        raise ValueError("that is not a valid calculation") from None
    except ZeroDivisionError:
        raise ValueError("cannot divide by zero") from None
    except OverflowError:
        raise ValueError("number too large") from None


def _evaluate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        result = node.value
    elif isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        result = OPERATORS[type(node.op)](_evaluate(node.operand))
    elif isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left, right = _evaluate(node.left), _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and isinstance(left, int):
            if abs(left).bit_length() * abs(right) > MAX_BITS:
                raise ValueError("number too large")
        result = OPERATORS[type(node.op)](left, right)
    else:
        raise ValueError("only numbers and + - * / // % ** are allowed")

    if isinstance(result, complex):
        raise ValueError("complex numbers are not supported")
    if isinstance(result, int) and result.bit_length() > MAX_BITS:
        raise ValueError("number too large")
    return result
