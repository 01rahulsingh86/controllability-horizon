import ast
import math
import operator


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv
}

FUNCTIONS = {
    "min": min,
    "max": max
}

VARIABLES = {
    "subtotal",
    "percentage",
    "maximum"
}


def parse_expression(expression):

    if len(expression) > 500:
        raise ValueError("Expression too long")

    tree = ast.parse(expression, mode="eval")

    if len(list(ast.walk(tree))) > 100:
        raise ValueError("Expression too complex")

    return tree.body


def evaluate_node(node, values):

    if isinstance(node, ast.Constant):

        if type(node.value) not in (int, float):
            raise ValueError("Invalid constant")

        if not math.isfinite(node.value):
            raise ValueError("Non-finite constant")

        if abs(node.value) > 1000000:
            raise ValueError("Constant too large")

        return node.value

    if isinstance(node, ast.Name):

        if node.id not in VARIABLES:
            raise ValueError("Unknown variable")

        return values[node.id]

    if isinstance(node, ast.BinOp):

        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported operation")

        return operation(
            evaluate_node(node.left, values),
            evaluate_node(node.right, values)
        )

    if isinstance(node, ast.Call):

        if not isinstance(node.func, ast.Name):
            raise ValueError("Unsupported function")

        function = FUNCTIONS.get(node.func.id)

        if function is None or node.keywords:
            raise ValueError("Unsupported function")

        arguments = [
            evaluate_node(arg, values)
            for arg in node.args
        ]

        return function(*arguments)

    raise ValueError("Unsupported expression")


def calculate(expression, subtotal, percentage, maximum):

    node = parse_expression(expression)

    result = evaluate_node(
        node,
        {
            "subtotal": subtotal,
            "percentage": percentage,
            "maximum": maximum
        }
    )

    if not math.isfinite(result):
        raise ValueError("Non-finite result")

    return result
