"""A restricted mathematical expression parser and solver.

This module deliberately does not use eval() or sympy.sympify() on user input.
Only a small, explicit set of Python AST nodes and mathematical functions is accepted.
"""
import ast
import re
import sympy as sp

_ALLOWED_FUNCTIONS = {
    "sqrt": sp.sqrt, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "log": sp.log, "ln": sp.log, "exp": sp.exp, "abs": sp.Abs,
}
_ALLOWED_CONSTANTS = {"pi": sp.pi, "e": sp.E}
_ALLOWED_BINOPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: a ** b,
    ast.Mod: lambda a, b: sp.Mod(a, b),
}
_ALLOWED_UNARY = {ast.UAdd: lambda a: a, ast.USub: lambda a: -a}

class MathInputError(ValueError):
    pass

def _parse_side(source: str):
    source = source.strip().replace("^", "**")
    if not source:
        raise MathInputError("Please enter a mathematical expression.")
    if len(source) > 180:
        raise MathInputError("Expression is too long (maximum 180 characters).")
    # Reject unsupported characters before parsing.
    if not re.fullmatch(r"[0-9A-Za-z_+\-*/().,%\s]+", source):
        raise MathInputError("Use numbers, x/y variables, arithmetic operators and supported functions only.")
    try:
        tree = ast.parse(source, mode="eval")
    except SyntaxError:
        raise MathInputError("I couldn't understand that expression. Check brackets and operators.")

    symbols = {}

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return sp.Rational(str(node.value))
        if isinstance(node, ast.Name):
            if node.id in _ALLOWED_CONSTANTS:
                return _ALLOWED_CONSTANTS[node.id]
            if node.id in _ALLOWED_FUNCTIONS:
                raise MathInputError(f"'{node.id}' must be used like a function, for example {node.id}(x).")
            if not re.fullmatch(r"[a-zA-Z]", node.id):
                raise MathInputError("Use single-letter variables such as x or y.")
            symbols.setdefault(node.id, sp.Symbol(node.id, real=True))
            return symbols[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            return _ALLOWED_BINOPS[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
            return _ALLOWED_UNARY[type(node.op)](visit(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fn = _ALLOWED_FUNCTIONS.get(node.func.id)
            if fn is None or node.keywords or len(node.args) not in (1, 2):
                raise MathInputError("That function is not supported.")
            return fn(*(visit(arg) for arg in node.args))
        raise MathInputError("That expression contains an unsupported operation.")

    return visit(tree), symbols

def solve_problem(expression: str, operation: str = "solve"):
    if not isinstance(expression, str):
        raise MathInputError("Enter a mathematical question.")
    expression = expression.strip()
    if not expression:
        raise MathInputError("Enter a mathematical question.")
    if len(expression) > 220:
        raise MathInputError("Question is too long (maximum 220 characters).")

    steps = []
    if operation == "solve":
        if expression.count("=") > 1:
            raise MathInputError("Please use only one equals sign.")
        if "=" in expression:
            left_text, right_text = expression.split("=", 1)
            left, left_symbols = _parse_side(left_text)
            right, right_symbols = _parse_side(right_text)
            symbols = {**left_symbols, **right_symbols}
            equation = sp.Eq(left, right)
            if not symbols:
                result = sp.simplify(left - right)
                answer = "True" if result == 0 else "False"
                steps = [f"Original statement: {expression}", f"Difference between sides: {sp.sstr(result)}", f"Result: {answer}"]
            else:
                variable = sorted(symbols.values(), key=lambda s: s.name)[0]
                solution = sp.solve(equation, variable)
                answer = ", ".join(f"{variable} = {sp.sstr(v)}" for v in solution) if solution else "No solution found"
                steps = [
                    f"Original equation: {expression}",
                    f"Move everything to one side: {sp.sstr(sp.expand(left - right))} = 0",
                    f"Solve for {variable}: {answer}",
                ]
        else:
            value, symbols = _parse_side(expression)
            simplified = sp.simplify(value)
            answer = sp.sstr(simplified)
            steps = [f"Original expression: {expression}", f"Simplify the expression: {answer}"]
            if value != simplified:
                steps.insert(1, f"Equivalent expression: {sp.sstr(sp.expand(value))}")
    elif operation in {"simplify", "factor", "expand"}:
        value, _ = _parse_side(expression)
        fn = {"simplify": sp.simplify, "factor": sp.factor, "expand": sp.expand}[operation]
        answer = sp.sstr(fn(value))
        steps = [f"Original expression: {expression}", f"Apply {operation}: {answer}"]
    elif operation in {"differentiate", "integrate"}:
        value, symbols = _parse_side(expression)
        if not symbols:
            raise MathInputError("Include a variable, such as x, in the expression.")
        variable = sorted(symbols.values(), key=lambda s: s.name)[0]
        if operation == "differentiate":
            result = sp.diff(value, variable)
            steps = [f"Original function: f({variable}) = {sp.sstr(value)}", f"Differentiate with respect to {variable}.", f"Derivative: {sp.sstr(result)}"]
        else:
            result = sp.integrate(value, variable)
            steps = [f"Original function: f({variable}) = {sp.sstr(value)}", f"Integrate with respect to {variable}.", f"Integral: {sp.sstr(result)} + C"]
            result = sp.Integral(value, variable) if result.has(sp.Integral) else result
        answer = sp.sstr(result) + (" + C" if operation == "integrate" and not result.has(sp.Integral) else "")
    else:
        raise MathInputError("Choose a supported operation.")

    return {
        "question": expression,
        "operation": operation,
        "answer": answer,
        "steps": steps,
    }
